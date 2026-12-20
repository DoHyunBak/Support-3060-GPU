# 모드 01: 보조 AI 4종 허브 상시 배치 (RTX 3060)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

RAG 임베딩, 음성 인식(STT), 경량 TTS, 리랭커를 RTX 3060 12GB에 상시 올려 두어 메인 GPU를 LLM 전용으로 깔끔하게 비워 두는 구성입니다. 사용 VRAM은 **`~1.7–2.59 GiB`** 수준이라 **`~9.5 GiB`**가 그대로 남아 모드 02(`basalt` PEER)와 문제없이 공존합니다.

## 1. 서비스 구성 및 실측 지연

| 서비스 | 모델 | 주요 옵션 | 루프백 포트 | 5슬롯 LLM 경합 시 지연 |
| --- | --- | --- | ---: | --- |
| `sub3060-embed` | `embeddinggemma-2-Q8_0.gguf` | `-c 4096 -b 4096 -ub 4096 -ngl 99 -fa on --parallel 4` | `18993` | 평균 `6.5–7.1 ms` (오류 `0`) |
| `sub3060-stt` | `ggml-small-q8_0.bin` | `whisper.cpp` CUDA, `-t 4 -l auto -nf` | `18994` | 오류 `0` |
| `sub3060-tts` | Supertonic 3 ONNX | `TTS_DEVICE=cuda`, `TTS_GPU_MEM_LIMIT_MB=1024` | `18995` | PEER 병행 오류 `0` |
| `sub3060-rerank` | mMARCO Reranker ONNX | `RERANK_DEVICE=cuda`, `RERANK_GPU_MEM_LIMIT_MB=1024` | `18996` | 평균 `4.9–6.0 ms` (오류 `0`) |

## 2. 실행 방법

[docker/.env.example](../../docker/.env.example)을 `docker/.env`로 복사해 `GPU_3060`, `MODELS_DIR`을 채운 뒤 실행합니다.

```bash
docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
```

모드 03(`768K` 분할)이나 모드 06(SDXL)에 3060 VRAM 전체를 양보해야 할 때는 [모드 08](../08-cpu-aux-evacuation/GUIDE.ko.md)로 전환하세요. 전체 VRAM 예산은 [00-gpu-pinning-and-vram-budget.md](../../docs/ko/00-gpu-pinning-and-vram-budget.md), 비LLM 풀세팅 조합은 [04-non-llm-12gb-fullstack-matrix.md](../../docs/ko/04-non-llm-12gb-fullstack-matrix.md), 상세 벤치마크는 [RTX3060_SUB_GPU_BENCHMARKS.ko.md](../../benchmarks/RTX3060_SUB_GPU_BENCHMARKS.ko.md)를 참고하세요.
