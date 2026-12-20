# 04. Non-LLM 12GB Sub-Model Full-Stack Combination Matrix

**Language:** English | [한국어](ko/04-non-llm-12gb-fullstack-matrix.md) | [日本語](ja/04-non-llm-12gb-fullstack-matrix.md)

When your primary GPU handles the LLM solo, the **RTX 3060 12GB (`12,288 MiB`)** becomes a dedicated **Non-LLM AI Coprocessor** covering RAG embeddings, reranking, speech-to-text, TTS, document OCR, vision encoders, upscaling, and SDXL image generation. This document catalogs **every practical combination ("경우의 수")**, honest provenance tags, ready-to-run Mode 09 Compose stacks, and explicit OOM cliffs.

## 1. 12 GB VRAM Anatomy & Provenance Policy

- **Physical VRAM:** `12,288 MiB` (`~11,500 MiB` practical usable pool after driver/display/allocator headroom).
- **Per-container CUDA context overhead:** Each separate CUDA/PyTorch container reserves **`~250–450 MiB`**, so consolidate carefully and cap ONNX sessions with `*_GPU_MEM_LIMIT_MB`.
- **Peak calculation formula (used by [`scripts/vram_combo_planner.py`](../scripts/vram_combo_planner.py)):**
  - `Idle = sum(model.idle_mib)`
  - `Burst Peak = Idle + max(model.peak_mib - model.idle_mib)` (realistic: 1 heaviest inference burst active while sibling services stay resident)
  - `Simultaneous Peak = sum(model.peak_mib)` (worst-case concurrent burst across every container)
- **Provenance tags:**
  - **`[Measured]`:** Recorded directly on our dual-GPU Linux host (`RTX 5070 + RTX 3060`).
  - **`[Estimated]`:** Upstream/community baseline estimates — verify on your own host before reducing margins below `1,024 MiB`.

## 2. Complete Non-LLM Sub-Model Building-Block Catalog (6 Roles)

| Role (`port`) | ID | Precision | Orig? | Idle / Peak MiB | `gpu-unlock` Gain | Provenance |
| --- | --- | --- | :---: | ---: | :---: | :---: |
| Embed (`18993`) | `embed_gemma2_q8` | `q8_0` | No | `760 / 900` | Low | `[Measured]` |
| Embed (`18993`) | `embed_gemma2_fp16` | `original_fp16` | Yes | `1,050 / 1,250` | Medium | `[Estimated]` |
| Embed (`18993`) | `embed_e5_onnx` | `onnx_fp16` | No | `950 / 1,200` | Medium | `[Estimated]` |
| Embed (`18993`) | `embed_bge_m3_fp16` | `original_fp16` | Yes | `1,650 / 1,950` | High | `[Estimated]` |
| Rerank (`18996`) | `rerank_mmarco_fp16` | `onnx_fp16` | Yes | `350 / 500` | Medium | `[Measured]` |
| Rerank (`18996`) | `rerank_bge_v2_m3_fp16` | `original_fp16` | Yes | `1,550 / 1,850` | High | `[Estimated]` |
| STT (`18994`) | `stt_whisper_small_q8` | `q8_0` | No | `888 / 1,050` | Low | `[Measured]` |
| STT (`18994`) | `stt_whisper_turbo_q5` | `q5_0` | No | `1,400 / 1,700` | Low | `[Estimated]` |
| STT (`18994`) | `stt_whisper_turbo_fp16` | `original_fp16` | Yes | `2,300 / 2,650` | High | `[Estimated]` |
| STT (`18994`) | `stt_whisper_large_v3_fp16` | `original_fp16` | Yes | `3,800 / 4,250` | High | `[Estimated]` |
| TTS (`18995`) | `tts_supertonic3_cuda` | `onnx_fp16` | No | `600 / 950` | Low | `[Measured]` |
| TTS (`18995`) | `tts_qwen3_0_6b_bf16` | `original_bf16` | Yes | `2,100 / 2,500` | Medium | `[Estimated]` |
| TTS (`18995`/`18997`) | `tts_qwen3_1_7b_bf16` | `original_bf16` | Yes | `4,232 / 4,850` | High | `[Measured]` |
| Vision/OCR (`18999`) | `vis_silero_vad_diar_fp16` | `original_fp16` | Yes | `1,100 / 1,350` | Medium | `[Estimated]` |
| Vision/OCR (`18999`) | `vis_siglip_so400m_fp16` | `original_fp16` | Yes | `1,500 / 1,850` | High | `[Estimated]` |
| Vision/OCR (`18999`) | `vis_ocr_layout_fp16` | `original_fp16` | Yes | `2,100 / 2,600` | High | `[Estimated]` |
| Vision/OCR (`18999`) | `vis_florence2_large_fp16` | `original_fp16` | Yes | `2,200 / 2,650` | High | `[Estimated]` |
| Vision/OCR (`18999`) | `vis_waifu2x_tiled_fp16` | `original_fp16` | Yes | `850 / 1,300` | Medium | `[Estimated]` |
| Image (`18998`) | `img_sdxl_bf16_full` | `original_bf16` | Yes | `8,704 / 10,240` | High | `[Measured]` |
| Image (`18998`) | `img_sdxl_bf16_offload` | `original_bf16` | Yes | `5,400 / 7,200` | High | `[Estimated]` |
| Image (`18998`) | `img_sdxl_bf16_ipadapter` | `original_bf16` | Yes | `10,000 / 11,300` | High | `[Estimated]` |
| Image (`18998`) | `img_flux_offload` | `quantized_nf4` | No | `9,500 / 11,200` | Medium | `[Estimated]` |

## 3. All 10 Curated Full-Stack Presets (`Combo S1`–`Combo S10`)

### Category A — Voice + RAG Daily & Original-Precision Stacks

| Preset | Stack Contents (Ports) | Idle / Burst Peak | Margin (`12,288`) | Prov | Ready Stack |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S1`** | Embed Q8 + mMARCO + Whisper small Q8 + Supertonic 3 (`18993–18996`) | `2,598 / 2,948 MiB` | **`+9,340 MiB`** | `measured` | [Mode 01](../modes/01-aux-ai-hub/compose.aux-3060-gpu.yml) |
| **`S2`** | Embed Q8 + mMARCO + Whisper small Q8 + **Qwen3-TTS 1.7B BF16** (`18993–18996`) | **`6,230 / 6,848 MiB`** | **`+5,440 MiB`** | **`measured`** | [compose.s2](../modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml) |
| **`S3`** | **BGE-M3 FP16 + BGE-Rerank v2-M3 FP16 + Whisper turbo FP16 + Qwen3-TTS 1.7B BF16** | `9,732 / 10,350 MiB` | `+1,938 MiB` (Tight) | `mixed` | [compose.s3](../modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml) |
| **`S4`** | Embed Q8 + mMARCO + Whisper turbo Q5 + **Supertonic 3 (`18995`) + Qwen3-TTS 1.7B (`18997`)** | `7,342 / 7,960 MiB` | **`+4,328 MiB`** | `mixed` | [compose.s4](../modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml) |

### Category B — Document OCR, Multimodal Vision & Meeting Studios

| Preset | Stack Contents (Ports) | Idle / Burst Peak | Margin (`12,288`) | Prov | Notes |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S5`** | `S2` + Document OCR / Layout FP16 (`18999`) | `8,330 / 8,948 MiB` | **`+3,340 MiB`** | `mixed` | PDF/table extraction + Korean HQ TTS + RAG |
| **`S6`** | `S1` + SigLIP SO400M FP16 + Florence-2 Large FP16 (`18999`, alt port) | `6,298 / 6,748 MiB` | **`+5,540 MiB`** | `mixed` | Serialize caption/index bursts |
| **`S7`** | Whisper large-v3 FP16 + Silero VAD/Diarization FP16 + Qwen3-TTS 1.7B + Embed Q8 + mMARCO | `10,242 / 10,860 MiB` | `+1,428 MiB` (Tight) | `mixed` | Full meeting/podcast studio |

### Category C — Image Generation & Hybrid Offload Stacks

| Preset | Stack Contents (Ports) | Idle / Burst Peak | Margin (`12,288`) | Prov | Notes |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S8`** | SDXL BF16 Full (`18998`) + Embed Q8 + mMARCO (`18993`, `18996`) | `9,814 / 11,350 MiB` | `+938 MiB`* | `measured` | *Below 1,024 MiB strict floor; move mMARCO to CPU for `+1,288 MiB` (Mode 06 Plan A) |
| **`S9`** | **SDXL BF16 (`enable_model_cpu_offload`)** + Full 4-Service Aux (`S1`) | `7,998 / 9,798 MiB` | **`+2,490 MiB`** | `mixed` | [compose.s9](../modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml) — never call `.to("cuda")` first |
| **`S10`** | SDXL BF16 + IP-Adapter + ControlNet (`18998`, Aux on Mode 08 CPU) | `10,000 / 11,300 MiB` | `+988 MiB`* | `estimated` | *Use `--min-margin-mib 768` or disable ControlNet when upscaling |

## 4. Exhaustive Role-by-Role Permutation Decision Matrix

| RAG (Embed + Rerank) | STT | TTS | Extra (OCR / Vision) | Image Gen | Tier (`12,288 MiB`) |
| --- | --- | --- | --- | --- | --- |
| Light (`Q8` + `mMARCO`) | `small Q8` / `turbo Q5` | Supertonic 3 | None | None | **Comfortable** (`~8–9 GiB` free; fits Mode 02 PEER) |
| Light (`Q8` + `mMARCO`) | `small Q8` / `turbo Q5` | Qwen3-TTS `1.7B BF16` | None or `1` Vision/OCR | None | **Comfortable** (`~3–5 GiB` free) |
| Light (`Q8` + `mMARCO`) | `small Q8` | Dual TTS (`18995`+`18997`) | Optional `waifu2x` | None | **Comfortable** (`~3–4 GiB` free) |
| Original (`BGE-M3` + `BGE-Rerank`) | `turbo FP16` | Qwen3-TTS `1.7B BF16` | None | None | **Tight** (`~1.9 GiB` free; `gpu-unlock` shines) |
| Original (`BGE-M3` + `BGE-Rerank`) | `large-v3 FP16` | Qwen3-TTS `1.7B BF16` | None | None | **OOM** (`~11.8 GiB` peak; drop TTS to `0.6B` or STT to `turbo FP16`) |
| Light (`Q8` + `mMARCO`) | `small Q8` | Supertonic 3 | None | SDXL `cpu_offload` | **Comfortable** (`~2.5 GiB` free, **`S9`**) |
| Light (`Q8` alone) | CPU (Mode 08) | CPU (Mode 08) | None | SDXL `BF16 Full` | **Tight** (`~1.3–1.5 GiB` free, Mode 06 Plan A) |
| CPU (Mode 08) | CPU (Mode 08) | CPU (Mode 08) | None | SDXL + IP-Adapter | **Tight** (`~1.0 GiB` free, **`S10`**) |

Compute **every** custom Cartesian permutation live with zero dependencies:

```bash
# List all building blocks and presets S1-S10
python3 scripts/vram_combo_planner.py --list-models
python3 scripts/vram_combo_planner.py --list-presets

# Enumerate all original-precision RAG+STT+TTS+Vision combinations
python3 scripts/vram_combo_planner.py --enumerate --require-roles embed,rerank,stt,tts --original-only --format markdown

# Include SDXL/FLUX image generation and dual-TTS permutations
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts --limit 30

# Validate any custom combo (exit 0 = fits, exit 1 = OOM or port conflict)
python3 scripts/vram_combo_planner.py --check embed_gemma2_q8,rerank_mmarco_fp16,stt_whisper_small_q8,tts_qwen3_1_7b_bf16
```

## 5. Explicit OOM Boundary & Anti-Pattern Table

| Impossible Combination | Est. Idle / Burst Peak | Deficit (`12,288 MiB`) | Remedy |
| --- | ---: | ---: | --- |
| `SDXL Full BF16` + `Qwen3-TTS 1.7B BF16` | `12,936 / 14,472 MiB` | **`-2,184 MiB` (OOM)** | Switch SDXL to `cpu_offload` (`S9`), swap TTS to Supertonic 3, or evacuate TTS to CPU |
| `SDXL Full BF16` + `Whisper large-v3 FP16` | `12,504 / 14,040 MiB` | **`-1,752 MiB` (OOM)** | Move STT to Mode 08 CPU or use `S9` offload |
| `SDXL Full BF16` + Full 4-Service Aux (`S1`) | `11,302 / 12,838 MiB` | **`-550 MiB` (OOM)** | Use **`S9`** (`enable_model_cpu_offload`) or Mode 06 Plan A (Embed only) |
| `BGE-M3 FP16` + `BGE-Rerank FP16` + `large-v3 FP16` + `Qwen3-TTS 1.7B` | `11,232 / 11,850 MiB` | Margin `438 MiB` (Unsafe) | Use `S3` (`turbo FP16`) or move `embed`/`rerank` to CPU |
| `SDXL Full BF16` + `torch.compile` + `5+` CUDA PyTorch containers | Unbounded fragmentation | **Unpredictable OOM** | Set `ENABLE_TORCH_COMPILE=0` with offload and pin `expandable_segments:True,max_split_size_mb:128` |
