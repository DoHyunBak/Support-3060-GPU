# Support-3060-GPU

**언어:** [English](README.md) | 한국어 | [일본어 (JA)](README.ja.md)

**RTX 3060 12GB (`sm_86`)**를 서브 GPU로 **한계까지 알차게 써먹는 10가지 실전 운용 모드**를 모두 정리한 공개 저장소입니다. 가성비 좋은 12GB 서브 카드를 놀리지 않고, 메인 GPU(예: RTX 5070 12GB `sm_120`)와 조합해 **중형 30B~35B 모델, 5슬롯 병렬 추론, `gpu-unlock` 기반 원본 `BF16`/`FP16` 정밀도 가속, 비LLM 12GB 풀세팅 조합(`S1`–`S10`), 전용 `DFlash-2`/`DSpark` 드래프터·`mmproj` 분리, 고품질 TTS, SDXL 이미지 생성**까지 안정적으로 돌리는 설정과 실측 벤치마크를 그대로 담았습니다.

> **하드웨어 현실 안내 (일반 메인보드 PCIe x4 슬롯 기준):** 대부분의 일반 소비자용 메인보드는 보조 GPU 슬롯이 칩셋 경유 **PCIe x4** 레인으로 동작합니다(듀얼 x16·NVLink 없음). 이 저장소의 모든 세팅은 해당 x4 제약을 감안해 구성했습니다. RTX 3060에 메인 LLM 가중치를 올리는 모드(`02`~`04`)는 더 큰 모델을 돌려 보는 **실험적 시도**에 가깝고, 실제 일상 운용에서 **RTX 3060 12GB의 가장 중요하고 실질적인 역할은 독립 서브 모델(모드 `01`, `05`, `06`, `09`, `10`: 임베딩, STT, TTS, 리랭커, 비전·`mmproj`·OCR, 전용 드래프터, SDXL)**을 올려 3060 자체 12GB VRAM(`360 GB/s`) 안에서 PCIe x4 병목 없이 돌리고 메인 x16 GPU는 주 LLM에 100% 집중시키는 것입니다.

## 실물 테스트 시스템 (RTX 5070 12GB + RTX 3060 12GB)

| 정면 구성 (상단: RTX 5070 12GB · 하단: RTX 3060 12GB) | 측면 근접 및 듀얼 GPU 지지대 |
| :---: | :---: |
| ![RTX 5070 12GB + RTX 3060 12GB 정면 사진](assets/rig-5070-3060-front.jpg) | ![RTX 5070 12GB + RTX 3060 12GB 측면 근접 사진](assets/rig-5070-3060-angle.jpg) |

*공개 전 모든 사진의 EXIF·GPS·카메라 메타데이터를 완전히 제거하고 감사 스캐너로 검증했습니다.*

## 10가지 RTX 3060 서브 활용 모드

| 번호 | 모드 | 3060 VRAM 사용 | 핵심 역할 및 실측 수치 | 가이드 |
| :---: | --- | ---: | --- | --- |
| 01 | **보조 AI 허브 상시 배치** | `~1.7–2.59 GiB` | Embedding(`6.5–7.1ms`), STT, Supertonic 3 TTS, Reranker(`4.9–6.0ms`) | [GUIDE.ko.md](modes/01-aux-ai-hub/GUIDE.ko.md) |
| 02 | **Basalt MoE PEER 캐시** | `~7.5–8.0 GiB` | 35B MoE 5슬롯 병렬: 3슬롯 콜드 **`+58.3%`**, 5슬롯 웜 **`338.1 t/s`**, `135/135` NIAH | [GUIDE.ko.md](modes/02-basalt-moe-peer/GUIDE.ko.md) |
| 03 | **30B Dense 혼합 레이어 분할** | **`10,957 MiB`** | `sm_120 + sm_86` `768K`, RAM 오프로드 `0 B`, `pp4096 828 t/s`, `tg struct 158 t/s` | [GUIDE.ko.md](modes/03-dense-30b-split/GUIDE.ko.md) |
| 04 | **llama.cpp 순정 레이어 분할** | 가변 (`9,9` / `36,64`) | 패치 없는 GGUF `256K q4_0` 또는 `128K q8_0 + mmproj` (DFlash-2 포함) | [GUIDE.ko.md](modes/04-llama-cpp-layer-split/GUIDE.ko.md) |
| 05 | **Qwen3-TTS 1.7B 전용** | 전용 점유 | 한국어·다국어 BF16 고음질 TTS (메인 GPU Solo 수업 모드 조합) | [GUIDE.ko.md](modes/05-qwen3-tts-dedicated/GUIDE.ko.md) |
| 06 | **SDXL / Animagine XL 4.0 전용** | `~8.5–10.6 GiB` | Plan A (`Embed` 병행 시에도 `~1.5 GiB` 여유), NVMe 컴파일 캐시 분리 | [GUIDE.ko.md](modes/06-sdxl-image-gen/GUIDE.ko.md) |
| 07 | **고속 4B 워커 LLM (선택·구형)** | `~4 GiB` | 단일 슬롯 메인 LLM 보조용 라우팅/요약(모드 02 전환 시 퇴역 권장) | [GUIDE.ko.md](modes/07-fast-4b-worker-llm/GUIDE.ko.md) |
| 08 | **CPU 무VRAM 대피 모드** | **`0 MiB`** | 보조 4종을 전부 CPU로 빼서 3060 12GB 전체를 모드 03·06에 양보 | [GUIDE.ko.md](modes/08-cpu-aux-evacuation/GUIDE.ko.md) |
| 09 | **비LLM 12GB 풀세팅 (`S1`–`S10`)** | `2.6–11.3 GiB` | `S2` 고음질 음성+RAG(`6,230 MiB` `[실측]`), `S3` 원본 FP16/BF16, `S4` 듀얼 TTS, `S9` SDXL 오프로드 | [GUIDE.ko.md](modes/09-non-llm-fullstack-presets/GUIDE.ko.md) |
| 10 | **드래프터·`mmproj`·ONNX 캡·텔레메트리** | `~0.64–1.8 GiB` | `CUDA1` `DFlash-2`/`DSpark`, `MTMD_BACKEND_DEVICE` 비전 분리, `gpu_mem_limit`, `utility` NVML | [GUIDE.ko.md](modes/10-drafter-vision-telemetry/GUIDE.ko.md) |

## 핵심 설계 문서 및 벤치마크

- [00. GPU UUID 고정과 VRAM 예산 설계](docs/ko/00-gpu-pinning-and-vram-budget.md)
- [01. 모드 전환·상호배타 매트릭스](docs/ko/01-mode-switching-matrix.md)
- [02. 실전 삽질 교훈과 퇴역 기록](docs/ko/02-lessons-and-retirements.md)
- [03. `gpu-unlock`과 원본 정밀도 최대 활용 가이드](docs/ko/03-gpu-unlock-original-precision.md)
- [04. 비LLM 12GB 서브 모델 풀세팅 경우의 수 총정리](docs/ko/04-non-llm-12gb-fullstack-matrix.md)
- [RTX 3060 서브 GPU 실측 벤치마크 총정리](benchmarks/RTX3060_SUB_GPU_BENCHMARKS.ko.md)
- `scripts/bench_3060_tensor_unlock.py` — BF16/FP16/TF32 텐서 코어 언록 판정용 MIT 벤치마크 도구
- `scripts/vram_combo_planner.py` — 의존성 없는 비LLM 12GB 조합 경우의 수 계산·검증기
- `scripts/check_3060_readiness.sh` — UUID 노출 없이 `gpu_unlock`·전원관리·여유 VRAM을 점검하는 진단기
- `scripts/audit_public_sanitization.py` — 공개 푸시 전 개인정보·시크릿·Git 이력 점검 스캐너

## 빠른 시작

1. `docker/.env.example`을 `docker/.env`로 복사해 `GPU_PRIMARY`, `GPU_3060` UUID와 `MODELS_DIR` 경로를 채웁니다.
2. 현재 여유 VRAM과 권장 모드를 점검합니다(UUID 출력 없음):
   ```bash
   bash scripts/check_3060_readiness.sh
   ```
3. 원하는 모드의 Compose 파일을 실행합니다. 예: 모드 01 상시 보조 AI 허브:
   ```bash
   docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
   ```

연관 저장소: [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU) (모드 03 커스텀 Ampere BF16 MMA 패처 및 CUDA 13 빌더).

## 라이선스 및 고지

[MIT 라이선스](LICENSE)로 배포됩니다. 제3자 엔진·모델 고지 및 가중치 비재배포 원칙은 [NOTICE.md](NOTICE.md)를 확인해 주세요.

저작권, 라이선스, 출처 표기 누락이나 개인정보 노출, 보안 취약점을 발견하신 분은 알려 주시면 정말 감사하겠습니다. 저작권·라이선스·출처 관련 제보는 GitHub 이슈로, 보안·개인정보 관련 제보는 저장소의 Security 탭(비공개 취약점 제보)으로 알려 주시면 신속히 확인해 수정하겠습니다. 자세한 내용은 [SECURITY.md](SECURITY.md)를 참고해 주세요.
