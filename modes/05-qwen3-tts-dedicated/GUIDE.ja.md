# モード 05: Qwen3-TTS 1.7B 専用音声サーバー (RTX 3060)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

メイン GPU が Solo LLM として動く間、RTX 3060（`127.0.0.1:18995`）に **`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`**（`bfloat16`, `sdpa`）を専用起動して高品質な韓国語・多言語音声合成を行います。

## 1. 主要設定（[compose.qwen3-tts-3060.yml](compose.qwen3-tts-3060.yml)）

- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` でメモリ断片化を抑制します。
- VRAM が厳しい場合は `QWEN_TTS_MODEL` を `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` に変更できます。
- PyTorch/numba/matplotlib の JIT 読み込みを壊さないよう、`tmpfs` は `nosuid,nodev` のみとし `noexec` を外しています。
- **排他:** 起動前にモード 02（`basalt` PEER）およびモード 01 の Supertonic 3（ポート `18995`）を停止してください。

```bash
docker compose --env-file docker/.env -f modes/05-qwen3-tts-dedicated/compose.qwen3-tts-3060.yml up -d
```

Embed/STT/Rerank と併用する場合は [モード 09 (`S2`/`S3`/`S4`)](../09-non-llm-fullstack-presets/GUIDE.ja.md) と [03-gpu-unlock-original-precision.md](../../docs/ja/03-gpu-unlock-original-precision.md) を参照してください。
