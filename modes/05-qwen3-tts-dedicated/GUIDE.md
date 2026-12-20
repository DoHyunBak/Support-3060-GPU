# Mode 05: Dedicated Qwen3-TTS Voice Server (RTX 3060)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Run **`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`** (`bfloat16`, `sdpa`) strictly on the RTX 3060 (`127.0.0.1:18995`) for high-quality Korean/multilingual voice narration while the primary GPU handles LLM inference in Solo mode ("Lecture Mode").

## 1. Key Settings ([compose.qwen3-tts-3060.yml](compose.qwen3-tts-3060.yml))

- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` reduces PyTorch allocator fragmentation.
- `QWEN_TTS_MODEL`: default `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`; swap to `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` if VRAM is tight.
- `tmpfs` keeps `nosuid,nodev` and intentionally omits `noexec` so PyTorch/numba/matplotlib JIT objects work cleanly under `read_only: true`.
- **Mutual exclusion:** Stop Mode 02 (`basalt` PEER) and Mode 01's `sub3060-tts` (Supertonic 3, same port `18995`) before launching Mode 05.

```bash
docker compose --env-file docker/.env -f modes/05-qwen3-tts-dedicated/compose.qwen3-tts-3060.yml up -d
```

To run Qwen3-TTS 1.7B BF16 alongside Embed/STT/Rerank in one stack, see [Mode 09 (`S2`/`S3`/`S4`)](../09-non-llm-fullstack-presets/GUIDE.md) and [03-gpu-unlock-original-precision.md](../../docs/03-gpu-unlock-original-precision.md).
