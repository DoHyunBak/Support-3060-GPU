# Support-3060-GPU

**Language:** English | [한국어](README.ko.md) | [日本語](README.ja.md)

Ten production-verified ways to put an **RTX 3060 12GB (`sm_86`)** to work as a secondary GPU alongside a primary card (tested with RTX 5070 12GB `sm_120`). Don't let an affordable 12GB card sit idle: use it for **30B–35B dual-GPU inference, 5-slot MoE expert caching, `gpu-unlock` original-precision `BF16`/`FP16` Tensor throughput, exhaustive non-LLM 12GB full-stack presets (`S1`–`S10`), dedicated `DFlash-2`/`DSpark` drafters & `mmproj` vision offload, high-quality BF16 TTS, or local SDXL image generation**.

> **Hardware Reality (Standard Consumer PCIe x4 Slot):** Most consumer motherboards wire the secondary GPU slot as a chipset **PCIe x4** lane (no dual x16 or NVLink), and every setup here is tuned with that x4 constraint in mind. Placing main LLM weights onto the RTX 3060 (Modes `02`–`04`) is closer to an **experimental stretch** to unlock larger models; in day-to-day reality, the **most important and practical role of an RTX 3060 12GB is hosting independent sub-models** (Modes `01`, `05`, `06`, `09`, `10`: Embedding, STT, TTS, Reranker, Vision/`mmproj`/OCR, dedicated drafters, SDXL), which execute locally inside the 3060's 12GB VRAM (`360 GB/s`) with negligible PCIe x4 overhead while keeping the primary x16 GPU 100% free for the main LLM.

## Reference Dual-GPU Rig (RTX 5070 12GB + RTX 3060 12GB)

| Front View (Top: RTX 5070 12GB / Bottom: RTX 3060 12GB) | Close-Up & Dual-GPU Support Bracket |
| :---: | :---: |
| ![RTX 5070 12GB and RTX 3060 12GB dual-GPU rig front view](assets/rig-5070-3060-front.jpg) | ![RTX 5070 12GB and RTX 3060 12GB dual-GPU rig angled close-up](assets/rig-5070-3060-angle.jpg) |

*All photos are re-encoded pixel-only with EXIF, GPS, XMP, and camera metadata stripped and verified by the sanitization scanner.*

## 10 Secondary-GPU Modes for RTX 3060 12GB

| # | Mode | 3060 VRAM | Headline Role & Measured Result | Guide |
| :---: | --- | ---: | --- | --- |
| 01 | **Permanent Aux AI Hub** | `~1.7–2.59 GiB` | Embed (`6.5–7.1ms`), STT, Supertonic 3 TTS, Rerank (`4.9–6.0ms`) | [GUIDE.md](modes/01-aux-ai-hub/GUIDE.md) |
| 02 | **Basalt MoE PEER Cache** | `~7.5–8.0 GiB` | 35B MoE 5-slot: 3-slot cold **`+58.3%`**, 5-slot warm **`338.1 t/s`**, `135/135` NIAH | [GUIDE.md](modes/02-basalt-moe-peer/GUIDE.md) |
| 03 | **30B Dense Mixed Split** | **`10,957 MiB`** | `sm_120 + sm_86` `768K`, `0 B` RAM offload, `pp4096 828 t/s`, `tg struct 158 t/s` | [GUIDE.md](modes/03-dense-30b-split/GUIDE.md) |
| 04 | **llama.cpp Layer Split** | Flexible (`9,9` / `36,64`) | Unpatched GGUF `256K q4_0` or `128K q8_0 + mmproj` (with DFlash-2) | [GUIDE.md](modes/04-llama-cpp-layer-split/GUIDE.md) |
| 05 | **Qwen3-TTS 1.7B Dedicated** | Dedicated | Korean/multilingual BF16 TTS paired with primary Solo LLM | [GUIDE.md](modes/05-qwen3-tts-dedicated/GUIDE.md) |
| 06 | **SDXL / Animagine XL 4.0** | `~8.5–10.6 GiB` | Plan A (`~1.5 GiB` margin with Embed), NVMe compiler cache split | [GUIDE.md](modes/06-sdxl-image-gen/GUIDE.md) |
| 07 | **Fast 4B Worker LLM (Legacy)** | `~4 GiB` | Offloads routing/summaries from slow single-slot main LLM | [GUIDE.md](modes/07-fast-4b-worker-llm/GUIDE.md) |
| 08 | **Zero-VRAM CPU Evacuation** | **`0 MiB`** | Moves all 4 aux services to CPU to hand 100% of 3060 VRAM to Mode 03 or 06 | [GUIDE.md](modes/08-cpu-aux-evacuation/GUIDE.md) |
| 09 | **Non-LLM 12GB Full-Stack (`S1`–`S10`)** | `2.6–11.3 GiB` | `S2` HQ Voice+RAG (`6,230 MiB` `[Measured]`), `S3` FP16/BF16, `S4` Dual-TTS, `S9` SDXL offload | [GUIDE.md](modes/09-non-llm-fullstack-presets/GUIDE.md) |
| 10 | **Drafter, `mmproj`, ONNX Cap & Telemetry** | `~0.64–1.8 GiB` | `CUDA1` `DFlash-2`/`DSpark`, `MTMD_BACKEND_DEVICE` vision, `gpu_mem_limit`, `utility` NVML | [GUIDE.md](modes/10-drafter-vision-telemetry/GUIDE.md) |

## Docs, Benchmarks & Tools

- [00. GPU UUID Pinning & VRAM Budgeting](docs/00-gpu-pinning-and-vram-budget.md)
- [01. Mode Switching & Mutual-Exclusion Matrix](docs/01-mode-switching-matrix.md)
- [02. Field Lessons & Retired Setups](docs/02-lessons-and-retirements.md)
- [03. `gpu-unlock` & Original-Precision Guide](docs/03-gpu-unlock-original-precision.md)
- [04. Non-LLM 12GB Full-Stack Matrix (`S1`–`S10`)](docs/04-non-llm-12gb-fullstack-matrix.md)
- [RTX 3060 Secondary GPU Benchmark Compendium](benchmarks/RTX3060_SUB_GPU_BENCHMARKS.md)
- `scripts/bench_3060_tensor_unlock.py` — MIT PyTorch GEMM verifier for BF16/FP16/TF32 Tensor Core rates (`--self-test`)
- `scripts/vram_combo_planner.py` — zero-dependency enumerator & validator for non-LLM 12GB combinations
- `scripts/check_3060_readiness.sh` — checks `gpu_unlock`, Runtime PM, free VRAM & fitting modes without printing GPU UUIDs
- `scripts/audit_public_sanitization.py` — reusable pre-push privacy, secret, and Git-history scanner

## Quick Start

1. Copy `docker/.env.example` to `docker/.env` and set `GPU_PRIMARY`, `GPU_3060`, and `MODELS_DIR`.
2. Inspect readiness and free VRAM (zero UUID output):
   ```bash
   bash scripts/check_3060_readiness.sh
   ```
3. Launch a mode, e.g. Mode 01 Permanent Aux AI Hub:
   ```bash
   docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
   ```

Companion repository: [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU) (custom Ampere BF16 MMA patcher & CUDA 13 builder for Mode 03).

## License & Notices

Released under the [MIT License](LICENSE). See [NOTICE.md](NOTICE.md) for third-party engine and model attributions.

If you spot any copyright, license, attribution, privacy, or security issue, **we would sincerely appreciate it if you let us know**. Please open a GitHub Issue for copyright, license, or attribution concerns, or use the repository **Security** tab (**Report a vulnerability**) for private security or privacy reports. Details: [SECURITY.md](SECURITY.md).
