# モード 01: 補助 AI 4種ハブ常駐 (RTX 3060)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

RAG 埋め込み、STT、軽量 TTS、リランカーを RTX 3060 12GB に常駐させ、メイン GPU を主 LLM 専用に空ける構成です。使用 VRAM は **`~1.7–2.59 GiB`** なので **`~9.5 GiB`** が残り、モード 02（`basalt` PEER）と共存できます。

## 1. サービス一覧と実測レイテンシ

| サービス | モデル | 主なオプション | ループバックポート | 5スロット LLM 負荷時 |
| --- | --- | --- | ---: | --- |
| `sub3060-embed` | `embeddinggemma-2-Q8_0.gguf` | `-c 4096 -b 4096 -ub 4096 -ngl 99 -fa on --parallel 4` | `18993` | 平均 `6.5–7.1 ms`（エラー `0`） |
| `sub3060-stt` | `ggml-small-q8_0.bin` | `whisper.cpp` CUDA, `-t 4 -l auto -nf` | `18994` | エラー `0` |
| `sub3060-tts` | Supertonic 3 ONNX | `TTS_DEVICE=cuda`, `TTS_GPU_MEM_LIMIT_MB=1024` | `18995` | PEER 併用エラー `0` |
| `sub3060-rerank` | mMARCO Reranker ONNX | `RERANK_DEVICE=cuda`, `RERANK_GPU_MEM_LIMIT_MB=1024` | `18996` | 平均 `4.9–6.0 ms`（エラー `0`） |

## 2. 起動方法

[docker/.env.example](../../docker/.env.example) を `docker/.env` にコピーし、`GPU_3060` と `MODELS_DIR` を設定して起動します。

```bash
docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
```

モード 03（`768K` 分割）やモード 06（SDXL）へ 3060 全体を渡す場合は [モード 08](../08-cpu-aux-evacuation/GUIDE.ja.md) へ切り替えてください。非 LLM フルスタック構成は [04-non-llm-12gb-fullstack-matrix.md](../../docs/ja/04-non-llm-12gb-fullstack-matrix.md) を参照してください。
