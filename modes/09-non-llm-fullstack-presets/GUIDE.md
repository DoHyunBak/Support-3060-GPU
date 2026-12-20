# Mode 09: Non-LLM 12GB Full-Stack Presets (`S1`–`S10`)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Four hardened, ready-to-launch multi-service Compose stacks implementing the flagship non-LLM presets from [04. Non-LLM 12GB Full-Stack Matrix](../../docs/04-non-llm-12gb-fullstack-matrix.md). Pair them with [`gpu-unlock`](../../docs/03-gpu-unlock-original-precision.md) when running unquantized `BF16`/`FP16` weights.

## 1. Included Ready-to-Run Compose Stacks

| Preset | File | Services | Ports (`127.0.0.1`) | Idle / Burst Peak |
| :---: | --- | :---: | --- | ---: |
| **`S2`** | [compose.s2-voice-rag-hq.yml](compose.s2-voice-rag-hq.yml) | Embed Q8, Whisper small Q8, **Qwen3-TTS 1.7B BF16**, mMARCO | `18993–18996` | **`6,230 / 6,848 MiB`** `[Measured]` |
| **`S3`** | [compose.s3-original-fp16-rag-voice.yml](compose.s3-original-fp16-rag-voice.yml) | Original FP16 Embed, Whisper turbo, **Qwen3-TTS 1.7B BF16**, FP16 Rerank | `18993–18996` | `9,732 / 10,350 MiB` `[Mixed]` |
| **`S4`** | [compose.s4-dual-tts-studio.yml](compose.s4-dual-tts-studio.yml) | Embed Q8, Whisper turbo Q5, **Supertonic 3 + Qwen3-TTS 1.7B**, mMARCO | `18993–18997` | `7,342 / 7,960 MiB` `[Mixed]` |
| **`S9`** | [compose.s9-sdxl-offload-plus-aux.yml](compose.s9-sdxl-offload-plus-aux.yml) | **SDXL BF16 (`model_cpu_offload`)** + 4-Service Aux Hub | `18993–18996, 18998` | `7,998 / 9,798 MiB` `[Mixed]` |

Other curated presets reuse existing stacks: `S1` = [Mode 01](../01-aux-ai-hub/GUIDE.md), `S8`/`S10` = [Mode 06](../06-sdxl-image-gen/GUIDE.md) + [Mode 08](../08-cpu-aux-evacuation/GUIDE.md).

## 2. Launch Examples

```bash
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml up -d
# Original-precision FP16/BF16 stack (best with gpu-unlock):
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml up -d
# Dual-TTS studio (Supertonic 3 on 18995, Qwen3-TTS 1.7B on 18997):
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml up -d
# SDXL CPU-offload + full 4-service Aux Hub:
docker compose --env-file docker/.env -f modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml up -d
```

> **Important (`S9`):** When enabling `ENABLE_MODEL_CPU_OFFLOAD=1`, the image server entrypoint **must not** call `pipe.to("cuda")` before `pipe.enable_model_cpu_offload()`. Keep `ENABLE_TORCH_COMPILE=0` under offload to avoid recompilation overhead and extra allocator spikes.

## 3. Plan Custom Combinations

```bash
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts
```
