# Mode 01: Permanent 4-Service Aux AI Hub (RTX 3060)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Offload RAG embeddings, STT, lightweight TTS, and reranking onto an RTX 3060 12GB so the primary GPU stays clean for your main LLM. Total steady VRAM sits around **`1.7–2.59 GiB`**, leaving **`~9.5 GiB` free** for Mode 02 (`basalt` PEER) coexistence.

## 1. Service Matrix & Measured Latency

| Service | Model | Runtime Key Flags | Loopback Port | Latency Under 5-Slot LLM Load |
| --- | --- | --- | ---: | --- |
| `sub3060-embed` | `embeddinggemma-2-Q8_0.gguf` | `-c 4096 -b 4096 -ub 4096 -ngl 99 -fa on --parallel 4` | `18993` | `6.5–7.1 ms` avg (`0` errors) |
| `sub3060-stt` | `ggml-small-q8_0.bin` | `whisper.cpp` CUDA, `-t 4 -l auto -nf` | `18994` | `0` errors |
| `sub3060-tts` | Supertonic 3 ONNX | `TTS_DEVICE=cuda`, `TTS_GPU_MEM_LIMIT_MB=1024` | `18995` | Steady (`0` errors with PEER) |
| `sub3060-rerank` | mMARCO Reranker ONNX | `RERANK_DEVICE=cuda`, `RERANK_GPU_MEM_LIMIT_MB=1024` | `18996` | `4.9–6.0 ms` avg (`0` errors) |

## 2. Launch

Copy [docker/.env.example](../../docker/.env.example) to `docker/.env`, fill in `GPU_3060` and `MODELS_DIR`, and run:

```bash
docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
```

All containers enforce `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, `noexec` tmpfs, and loopback-only bindings. Need 100% of the RTX 3060 for Mode 03 (`768K` split) or Mode 06 (SDXL)? Switch to [Mode 08](../08-cpu-aux-evacuation/GUIDE.md).

See full VRAM budgets in [00-gpu-pinning-and-vram-budget.md](../../docs/00-gpu-pinning-and-vram-budget.md), non-LLM full-stack combinations in [04-non-llm-12gb-fullstack-matrix.md](../../docs/04-non-llm-12gb-fullstack-matrix.md), and benchmark tables in [RTX3060_SUB_GPU_BENCHMARKS.md](../../benchmarks/RTX3060_SUB_GPU_BENCHMARKS.md).
