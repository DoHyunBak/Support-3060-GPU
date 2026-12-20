# 01. Mode Switching & Mutual-Exclusion Matrix

**Language:** English | [한국어](ko/01-mode-switching-matrix.md) | [日本語](ja/01-mode-switching-matrix.md)

| Mode | Coexists With | Stop First (Mutually Exclusive) |
| --- | --- | --- |
| **01 Aux AI Hub** | 02 PEER (recommended), 04B (Embed only) | 03 (`768K`), 05 (port `18995`), 06 (outside Plan A), 08 |
| **02 Basalt MoE PEER** | 01 Aux AI Hub (`peer-reserve 2048`) | 03, 04, 05, 06, 07 |
| **03 30B Dense Split (`768K`)** | **08 CPU Evacuation** | 01, 02, 04, 05, 06, 07 |
| **04 llama.cpp Split** | 04B with Embed only | 02, 03, 05, 06, 07 |
| **05 Qwen3-TTS 1.7B** | Primary Solo LLM | 02 PEER, Mode 01 Supertonic 3 (`18995`), 03, 04, 06, 07 |
| **06 SDXL Image Gen** | Primary Solo LLM, 08, optional Embed | 02 PEER, 03, 04, 05, 07 |
| **07 Fast 4B Worker LLM** | Primary Solo LLM | 02 PEER, 03, 04, 05, 06 |
| **08 CPU Evacuation** | 03, 06, 05 (except port `18995` TTS) | 01, 09 (same ports `18993–18996`) |
| **09 Non-LLM Full-Stack (`S1`–`S10`)** | Primary Solo LLM | 01, 02 PEER (except `S1`), 03, 04, 05, 06, 07, 08 |
| **10 Drafter / `mmproj` / Telemetry** | Primary Solo LLM, 01 Aux AI Hub, 04 llama.cpp split | 02 PEER, 03 (`768K`), 06 full SDXL |

## Four Everyday Presets

1. **Daily Dev & Agents:** **Mode 01 + Mode 02** (`Qwen4-35B-A3B` 5-slot `512K` + 4 aux services, `0` aux errors).
2. **Ultra-Long Dense Coding:** **Mode 08 + Mode 03** (`Muse Glimmer 1.5` `768K` NVFP4, `0 B` RAM offload, `tg struct 158 t/s`).
3. **Voice / Image Creation:** Primary Solo LLM + **Mode 05 (Qwen3-TTS)** or **Mode 06 (SDXL Plan A)**.
4. **Full Non-LLM Coprocessor (`gpu-unlock`):** Primary Solo LLM + **Mode 09** (`S2` HQ Voice+RAG, `S3` original FP16/BF16, `S4` Dual-TTS, or `S9` SDXL offload + 4 aux). See [04-non-llm-12gb-fullstack-matrix.md](04-non-llm-12gb-fullstack-matrix.md).
