# Third-Party Notices

`Support-3060-GPU` provides documentation, hardened Docker Compose templates, readiness diagnostics, and a pre-push sanitization scanner. It does **not** redistribute any third-party source trees, container images, compiled binaries, or model weights.

## Referenced Engines & Runtimes

- **`jesdga95/basalt`** (MIT License, Copyright (c) 2026 Jesús Gulfo) — dual-GPU Expert-Tier PEER and split inference engine (companion patches: https://github.com/DoHyunBak/Basalt-Mixed-GPU).
- **`ggml-org/llama.cpp`** (MIT License) — GGUF layer-split serving, 4B worker LLM, and EmbeddingGemma 2 serving.
- **`ggml-org/whisper.cpp`** (MIT License) — local CUDA and CPU speech-to-text serving.
- **ONNX Runtime** (MIT License) — CUDA and CPU runtime for Supertonic 3 TTS and mMARCO reranking.
- **PyTorch** (BSD-3-Clause) — CUDA tensor runtime referenced for Mode 05, Mode 06, Mode 09, and `scripts/bench_3060_tensor_unlock.py`.
- **Hugging Face Diffusers** (Apache-2.0) — referenced pipeline framework for SDXL / Animagine XL 4.0 and `enable_model_cpu_offload()`.
- **Strata** — referenced third-party inference runtime mentioned strictly in benchmark retirement notes (not bundled).
- **ComfyUI** (GPL-3.0) — external workflow UI mentioned strictly in retirement notes (zero ComfyUI code or custom nodes bundled).

## Referenced External Tools (Not Bundled / Not Redistributed)

- **`Zagitta/gpu-unlock`** (GPL-2.0-only — https://github.com/Zagitta/gpu-unlock) — external Linux pre-driver Tensor Core unlock kernel module referenced strictly by link and behavior description. **Zero GPL-2.0 code, kernel sources, patches, or scripts from `Zagitta/gpu-unlock` are copied into or redistributed by `Support-3060-GPU`.** All scripts shipped inside `scripts/` are original MIT-licensed Python/Bash utilities.

## Referenced Model Releases (Downloaded Separately)

- **Qwen3-TTS** (`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`, `0.6B-CustomVoice`, Apache-2.0)
- **Qwen3-4B-Instruct-2507** (Apache-2.0)
- **BAAI/bge-m3** (MIT) & **BAAI/bge-reranker-v2-m3** (Apache-2.0) — confirm terms on each official model card
- **intfloat/multilingual-e5-base** (MIT)
- **OpenAI Whisper** / **`SYSTRAN/faster-whisper`** (MIT)
- **Silero VAD** (MIT)
- **`nagadomi/nunif`** (`waifu2x`, MIT)
- **Animagine XL 4.0** (`cagliostrolab/animagine-xl-4.0`, Fair AI Public License 1.0-SD)
- **Models & adapters requiring upstream card/license verification before use or redistribution:** **EmbeddingGemma 2**, **Qwen4-35B-A3B**, **Muse Glimmer 1.5**, **Inkling-2-Mini**, **DFlash-2**, **DSpark**, **Supertonic 3**, **mMARCO Reranker**, **Florence-2**, **SigLIP**, **PaddleOCR**, **SDXL** (check Stability AI OpenRAIL++ terms), **IP-Adapter**, **ControlNet**, and **FLUX.1** (note distinct `dev` non-commercial vs `schnell` terms).

All weights remain governed by their respective upstream licenses and are downloaded separately by the user.

## Trademarks & Non-Affiliation

NVIDIA, GeForce, RTX, CUDA, Blackwell, Ampere, Meta, Google, Qwen, CagliostroLab, PyTorch, Hugging Face, Stability AI, Black Forest Labs, OpenAI, Microsoft, BAAI, and Docker are trademarks or registered trademarks of their respective owners. `Support-3060-GPU` is an independent community project and is not affiliated with, sponsored by, or endorsed by any upstream vendor or project maintainer.

## Reporting Attribution, License, or Copyright Concerns

If you discover any omission, attribution error, license mismatch, copyright concern, or accidental sensitive-data exposure, please let us know — **your help is genuinely appreciated**. Open a GitHub Issue for attribution, license, or copyright fixes, or see [SECURITY.md](SECURITY.md) for private security and privacy reporting.
