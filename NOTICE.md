# Third-Party Notices

`Support-3060-GPU` provides documentation, hardened Docker Compose templates, readiness diagnostics, and a pre-push sanitization scanner. It does **not** redistribute any third-party source trees, container images, compiled binaries, or model weights.

## Referenced Engines & Runtimes

- **`jesdga/basalt`** (MIT License, Copyright (c) 2026 Jesús Gulfo) — dual-GPU Expert-Tier PEER and split inference engine (companion patches: https://github.com/DoHyunBak/Basalt-Mixed-GPU).
- **`ggml-org/llama.cpp`** (MIT License) — GGUF layer-split serving, 4B worker LLM, and EmbeddingGemma 2 serving.
- **`ggml-org/whisper.cpp`** (MIT License) — local CUDA and CPU speech-to-text serving.
- **ONNX Runtime** (MIT License) — CUDA and CPU runtime for Supertonic 3 TTS and mMARCO reranking.

## Referenced Model Releases (Downloaded Separately)

- **Qwen3-TTS** (`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`, `0.6B-CustomVoice`, Apache-2.0)
- **EmbeddingGemma 2** (`embeddinggemma-2-Q8_0.gguf`) — check upstream model card terms before redistribution
- **Animagine XL 4.0** (`cagliostrolab/animagine-xl-4.0`, Fair AI Public License 1.0-SD)
- **Supertonic 3** — check upstream model card terms before redistribution
- **mMARCO Reranker** — check upstream model card terms before redistribution
- **Qwen4-35B-A3B / Qwen3-4B-Instruct-2507 / Muse Glimmer 1.5** (Apache-2.0)

All weights remain governed by their respective upstream licenses and are downloaded separately by the user.

## Trademarks & Non-Affiliation

NVIDIA, GeForce, RTX, CUDA, Blackwell, Ampere, Meta, Google, Qwen, and CagliostroLab are trademarks or registered trademarks of their respective owners. `Support-3060-GPU` is an independent community project and is not affiliated with, sponsored by, or endorsed by any upstream vendor or project maintainer.
