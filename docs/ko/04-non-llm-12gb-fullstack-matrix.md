# 04. 비LLM 12GB 서브 모델 풀세팅 경우의 수 총정리

**언어:** [English](../04-non-llm-12gb-fullstack-matrix.md) | 한국어 | [일본어 (JA)](../ja/04-non-llm-12gb-fullstack-matrix.md)

메인 GPU가 LLM을 단독으로 돌릴 때, **RTX 3060 12GB (`12,288 MiB`)**는 임베딩·리랭커·음성인식·음성합성·문서 OCR·비전 인코더·업스케일러·SDXL 이미지 생성을 통째로 책임지는 **비LLM 전용 AI 코프로세서**가 됩니다. 이 문서는 **실제 장착 가능한 모든 조합("경우의 수")**, 실측 대 추정 출처 구분, 즉시 기동 가능한 모드 09 Compose 4종, 그리고 절대 안 되는 OOM 경계선까지 한 번에 정리합니다.

## 1. 12 GB VRAM 구조와 출처 표기 원칙

- **물리 VRAM:** `12,288 MiB` (드라이버·할당기 오버헤드 제외 실가용 약 `~11,500 MiB`).
- **컨테이너당 CUDA 컨텍스트 비용:** 독립 CUDA/PyTorch 컨테이너마다 약 **`~250–450 MiB`**를 별도 점유하므로, ONNX는 `*_GPU_MEM_LIMIT_MB`로 상한을 걸고 PyTorch는 `expandable_segments:True,max_split_size_mb:128`을 지정합니다.
- **피크 계산식 ([`scripts/vram_combo_planner.py`](../../scripts/vram_combo_planner.py) 동일):**
  - `유휴 합계 = sum(model.idle_mib)`
  - `버스트 피크 = 유휴 합계 + max(model.peak_mib - model.idle_mib)` (현실적 기준: 나머지 상주 + 가장 무거운 1개 추론 동시 폭발)
  - `동시 최악 피크 = sum(model.peak_mib)` (전 서비스가 같은 찰나에 폭발할 때)
- **출처 표기:** **`[실측]`**은 실제 듀얼 GPU 호스트(`RTX 5070 + RTX 3060`) 측정값, **`[추정]`**은 업스트림·커뮤니티 참고치입니다.

## 2. 비LLM 서브 모델 빌딩 블록 전체 카탈로그 (6개 역할)

| 역할 (`포트`) | ID | 정밀도 | 원본? | 유휴 / 피크 MiB | `gpu-unlock` 이득 | 출처 |
| --- | --- | --- | :---: | ---: | :---: | :---: |
| 임베딩 (`18993`) | `embed_gemma2_q8` | `q8_0` | 아니오 | `760 / 900` | 낮음 | `[실측]` |
| 임베딩 (`18993`) | `embed_gemma2_fp16` | `original_fp16` | 예 | `1,050 / 1,250` | 중간 | `[추정]` |
| 임베딩 (`18993`) | `embed_e5_onnx` | `onnx_fp16` | 아니오 | `950 / 1,200` | 중간 | `[추정]` |
| 임베딩 (`18993`) | `embed_bge_m3_fp16` | `original_fp16` | 예 | `1,650 / 1,950` | 높음 | `[추정]` |
| 리랭커 (`18996`) | `rerank_mmarco_fp16` | `onnx_fp16` | 예 | `350 / 500` | 중간 | `[실측]` |
| 리랭커 (`18996`) | `rerank_bge_v2_m3_fp16` | `original_fp16` | 예 | `1,550 / 1,850` | 높음 | `[추정]` |
| STT (`18994`) | `stt_whisper_small_q8` | `q8_0` | 아니오 | `888 / 1,050` | 낮음 | `[실측]` |
| STT (`18994`) | `stt_whisper_turbo_q5` | `q5_0` | 아니오 | `1,400 / 1,700` | 낮음 | `[추정]` |
| STT (`18994`) | `stt_whisper_turbo_fp16` | `original_fp16` | 예 | `2,300 / 2,650` | 높음 | `[추정]` |
| STT (`18994`) | `stt_whisper_large_v3_fp16` | `original_fp16` | 예 | `3,800 / 4,250` | 높음 | `[추정]` |
| TTS (`18995`) | `tts_supertonic3_cuda` | `onnx_fp16` | 아니오 | `600 / 950` | 낮음 | `[실측]` |
| TTS (`18995`) | `tts_qwen3_0_6b_bf16` | `original_bf16` | 예 | `2,100 / 2,500` | 중간 | `[추정]` |
| TTS (`18995`/`18997`) | `tts_qwen3_1_7b_bf16` | `original_bf16` | 예 | `4,232 / 4,850` | 높음 | `[실측]` |
| 비전/OCR (`18999`) | `vis_silero_vad_diar_fp16` | `original_fp16` | 예 | `1,100 / 1,350` | 중간 | `[추정]` |
| 비전/OCR (`18999`) | `vis_siglip_so400m_fp16` | `original_fp16` | 예 | `1,500 / 1,850` | 높음 | `[추정]` |
| 비전/OCR (`18999`) | `vis_ocr_layout_fp16` | `original_fp16` | 예 | `2,100 / 2,600` | 높음 | `[추정]` |
| 비전/OCR (`18999`) | `vis_florence2_large_fp16` | `original_fp16` | 예 | `2,200 / 2,650` | 높음 | `[추정]` |
| 비전/OCR (`18999`) | `vis_waifu2x_tiled_fp16` | `original_fp16` | 예 | `850 / 1,300` | 중간 | `[추정]` |
| 이미지 (`18998`) | `img_sdxl_bf16_full` | `original_bf16` | 예 | `8,704 / 10,240` | 높음 | `[실측]` |
| 이미지 (`18998`) | `img_sdxl_bf16_offload` | `original_bf16` | 예 | `5,400 / 7,200` | 높음 | `[추정]` |
| 이미지 (`18998`) | `img_sdxl_bf16_ipadapter` | `original_bf16` | 예 | `10,000 / 11,300` | 높음 | `[추정]` |
| 이미지 (`18998`) | `img_flux_offload` | `quantized_nf4` | 아니오 | `9,500 / 11,200` | 중간 | `[추정]` |

## 3. 검증·설계 완료 풀세팅 프리셋 10종 (`Combo S1`–`Combo S10`)

### 범주 A — 음성 + RAG 일상 · 원본 정밀도 조합

| 프리셋 | 구성 (루프백 포트) | 유휴 / 버스트 피크 | 여유 (`12,288`) | 출처 | 즉시 실행 파일 |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S1`** | Embed Q8 + mMARCO + Whisper small Q8 + Supertonic 3 (`18993~18996`) | `2,598 / 2,948 MiB` | **`+9,340 MiB`** | `실측` | [모드 01](../../modes/01-aux-ai-hub/compose.aux-3060-gpu.yml) |
| **`S2`** | Embed Q8 + mMARCO + Whisper small Q8 + **Qwen3-TTS 1.7B BF16** (`18993~18996`) | **`6,230 / 6,848 MiB`** | **`+5,440 MiB`** | **`실측`** | [compose.s2](../../modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml) |
| **`S3`** | **BGE-M3 FP16 + BGE-Rerank v2-M3 FP16 + Whisper turbo FP16 + Qwen3-TTS 1.7B BF16** | `9,732 / 10,350 MiB` | `+1,938 MiB` (타이트) | `혼합` | [compose.s3](../../modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml) |
| **`S4`** | Embed Q8 + mMARCO + Whisper turbo Q5 + **Supertonic 3 (`18995`) + Qwen3-TTS 1.7B (`18997`)** | `7,342 / 7,960 MiB` | **`+4,328 MiB`** | `혼합` | [compose.s4](../../modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml) |

### 범주 B — 문서 OCR · 멀티모달 비전 · 회의록 스튜디오

| 프리셋 | 구성 (루프백 포트) | 유휴 / 버스트 피크 | 여유 (`12,288`) | 출처 | 비고 |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S5`** | `S2` + 문서 OCR/레이아웃 FP16 (`18999`) | `8,330 / 8,948 MiB` | **`+3,340 MiB`** | `혼합` | PDF 표 추출 + 한국어 고음질 TTS + RAG |
| **`S6`** | `S1` + SigLIP SO400M FP16 + Florence-2 Large FP16 | `6,298 / 6,748 MiB` | **`+5,540 MiB`** | `혼합` | 캡셔닝·인덱싱 작업 순차 실행 권장 |
| **`S7`** | Whisper large-v3 FP16 + Silero VAD/화자분리 FP16 + Qwen3-TTS 1.7B + Embed Q8 + mMARCO | `10,242 / 10,860 MiB` | `+1,428 MiB` (타이트) | `혼합` | 풀스펙 회의록·팟캐스트 스튜디오 |

### 범주 C — 이미지 생성 · 하이브리드 오프로드 조합

| 프리셋 | 구성 (루프백 포트) | 유휴 / 버스트 피크 | 여유 (`12,288`) | 출처 | 비고 |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S8`** | SDXL BF16 Full (`18998`) + Embed Q8 + mMARCO | `9,814 / 11,350 MiB` | `+938 MiB`* | `실측` | *보수 기준 1,024 MiB 미만; mMARCO CPU 이동 시 `+1,288 MiB` (모드 06 Plan A) |
| **`S9`** | **SDXL BF16 (`enable_model_cpu_offload`)** + 보조 4종 전체 (`S1`) | `7,998 / 9,798 MiB` | **`+2,490 MiB`** | `혼합` | [compose.s9](../../modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml) — 사전 `.to("cuda")` 호출 금지 |
| **`S10`** | SDXL BF16 + IP-Adapter + ControlNet (`18998`, 보조 CPU 대피) | `10,000 / 11,300 MiB` | `+988 MiB`* | `추정` | *`--min-margin-mib 768` 기준 또는 업스케일 시 ControlNet 해제 |

## 4. 역할별 전체 경우의 수 의사결정표 및 계산기 실행

| RAG (임베딩 + 리랭커) | STT | TTS | 추가 (OCR / 비전) | 이미지 생성 | 12 GB 등급 |
| --- | --- | --- | --- | --- | --- |
| 경량 (`Q8` + `mMARCO`) | `small Q8` / `turbo Q5` | Supertonic 3 | 없음 | 없음 | **여유** (`~8~9 GiB` 남음, 모드 02 PEER 공존) |
| 경량 (`Q8` + `mMARCO`) | `small Q8` / `turbo Q5` | Qwen3-TTS `1.7B BF16` | 없음 또는 `1`종 | 없음 | **여유** (`~3~5 GiB` 남음) |
| 경량 (`Q8` + `mMARCO`) | `small Q8` | 듀얼 TTS (`18995`+`18997`) | 선택 `waifu2x` | 없음 | **여유** (`~3~4 GiB` 남음) |
| 원본 (`BGE-M3` + `BGE-Rerank`) | `turbo FP16` | Qwen3-TTS `1.7B BF16` | 없음 | 없음 | **타이트** (`~1.9 GiB` 남음, `gpu-unlock` 최적) |
| 원본 (`BGE-M3` + `BGE-Rerank`) | `large-v3 FP16` | Qwen3-TTS `1.7B BF16` | 없음 | 없음 | **OOM** (`~11.8 GiB` 피크, TTS `0.6B` 또는 `turbo FP16` 권장) |
| 경량 (`Q8` + `mMARCO`) | `small Q8` | Supertonic 3 | 없음 | SDXL `cpu_offload` | **여유** (`~2.5 GiB` 남음, **`S9`**) |
| 경량 (`Q8` 단독) | CPU (모드 08) | CPU (모드 08) | 없음 | SDXL `BF16 Full` | **타이트** (`~1.3~1.5 GiB` 남음, 모드 06 Plan A) |
| CPU (모드 08) | CPU (모드 08) | CPU (모드 08) | 없음 | SDXL + IP-Adapter | **타이트** (`~1.0 GiB` 남음, **`S10`**) |

의존성 없는 표준 라이브러리 계산기로 **전체 데카르트 곱 경우의 수**를 직접 조회·검증할 수 있습니다:

```bash
python3 scripts/vram_combo_planner.py --list-models
python3 scripts/vram_combo_planner.py --list-presets
python3 scripts/vram_combo_planner.py --enumerate --require-roles embed,rerank,stt,tts --original-only --format markdown
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts --limit 30
python3 scripts/vram_combo_planner.py --check embed_gemma2_q8,rerank_mmarco_fp16,stt_whisper_small_q8,tts_qwen3_1_7b_bf16
```

## 5. 절대 불가능한 OOM 경계선 및 안티패턴

| 불가능 조합 | 예상 유휴 / 버스트 피크 | 부족분 (`12,288 MiB`) | 해결 방법 |
| --- | ---: | ---: | --- |
| `SDXL Full BF16` + `Qwen3-TTS 1.7B BF16` | `12,936 / 14,472 MiB` | **`-2,184 MiB` (OOM)** | **`S9`**(`cpu_offload`), Supertonic 3 전환, 또는 TTS CPU 대피 |
| `SDXL Full BF16` + `Whisper large-v3 FP16` | `12,504 / 14,040 MiB` | **`-1,752 MiB` (OOM)** | STT CPU 대피(모드 08) 또는 **`S9`** 사용 |
| `SDXL Full BF16` + 보조 4종 전체 (`S1`) | `11,302 / 12,838 MiB` | **`-550 MiB` (OOM)** | **`S9`**(`enable_model_cpu_offload`) 또는 모드 06 Plan A |
| `BGE-M3 FP16` + `BGE-Rerank FP16` + `large-v3 FP16` + `Qwen3-TTS 1.7B` | `11,232 / 11,850 MiB` | 여유 `438 MiB` (위험) | **`S3`**(`turbo FP16`) 또는 `embed`/`rerank` CPU 이동 |
| `SDXL Full BF16` + `torch.compile` + PyTorch `5+`개 상시 | 단편화 폭주 | **예측 불가 OOM** | 오프로드 시 `ENABLE_TORCH_COMPILE=0` + `expandable_segments:True,max_split_size_mb:128` |
