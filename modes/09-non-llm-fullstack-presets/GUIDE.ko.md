# 모드 09: 비LLM 12GB 풀세팅 프리셋 (`S1`–`S10`)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

[04. 비LLM 12GB 서브 모델 풀세팅 경우의 수 총정리](../../docs/ko/04-non-llm-12gb-fullstack-matrix.md)에서 엄선한 대표 조합 4종을 즉시 실행 가능한 하드닝 Compose 스택으로 제공합니다. 원본 `BF16`/`FP16` 모델을 쓸 때는 [03. `gpu-unlock` 가이드](../../docs/ko/03-gpu-unlock-original-precision.md)를 함께 적용하면 체감 속도가 크게 오릅니다.

## 1. 동봉 Compose 스택 4종

| 프리셋 | 파일 | 서비스 구성 | 루프백 포트 | 유휴 / 버스트 피크 |
| :---: | --- | --- | --- | ---: |
| **`S2`** | [compose.s2-voice-rag-hq.yml](compose.s2-voice-rag-hq.yml) | Embed Q8, Whisper small Q8, **Qwen3-TTS 1.7B BF16**, mMARCO | `18993~18996` | **`6,230 / 6,848 MiB`** `[실측]` |
| **`S3`** | [compose.s3-original-fp16-rag-voice.yml](compose.s3-original-fp16-rag-voice.yml) | 원본 FP16 Embed, Whisper turbo, **Qwen3-TTS 1.7B BF16**, FP16 Rerank | `18993~18996` | `9,732 / 10,350 MiB` `[혼합]` |
| **`S4`** | [compose.s4-dual-tts-studio.yml](compose.s4-dual-tts-studio.yml) | Embed Q8, Whisper turbo Q5, **Supertonic 3 + Qwen3-TTS 1.7B**, mMARCO | `18993~18997` | `7,342 / 7,960 MiB` `[혼합]` |
| **`S9`** | [compose.s9-sdxl-offload-plus-aux.yml](compose.s9-sdxl-offload-plus-aux.yml) | **SDXL BF16 (`model_cpu_offload`)** + 보조 AI 4종 | `18993~18996, 18998` | `7,998 / 9,798 MiB` `[혼합]` |

나머지 프리셋은 기존 모드를 재사용합니다: `S1` = [모드 01](../01-aux-ai-hub/GUIDE.ko.md), `S8`/`S10` = [모드 06](../06-sdxl-image-gen/GUIDE.ko.md) + [모드 08](../08-cpu-aux-evacuation/GUIDE.ko.md).

## 2. 실행 예시

```bash
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml up -d
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml up -d
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml up -d
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml up -d
```

> **주의 (`S9`):** `ENABLE_MODEL_CPU_OFFLOAD=1` 사용 시 이미지 서버 코드에서 `pipe.enable_model_cpu_offload()` 호출 **전에** `pipe.to("cuda")`를 실행하면 안 됩니다. 오프로드 환경에서는 `ENABLE_TORCH_COMPILE=0`을 유지하세요.

## 3. 커스텀 조합 계산기

```bash
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts
```
