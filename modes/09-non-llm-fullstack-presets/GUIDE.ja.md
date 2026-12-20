# モード 09: 非 LLM 12GB フルスタック・プリセット (`S1`–`S10`)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

[04. 非 LLM 12GB サブモデル・フルスタック組み合わせ総覧](../../docs/ja/04-non-llm-12gb-fullstack-matrix.md) の代表 4 構成をハードニング済み Compose ファイルとして収録しています。オリジナル `BF16`/`FP16` モデルには [03. `gpu-unlock` ガイド](../../docs/ja/03-gpu-unlock-original-precision.md) の併用が効果的です。

## 1. 同梱 Compose スタック 4 種

| プリセット | ファイル | サービス数 | ポート (`127.0.0.1`) | アイドル / ピーク |
| :---: | --- | :---: | --- | ---: |
| **`S2`** | [compose.s2-voice-rag-hq.yml](compose.s2-voice-rag-hq.yml) | 4 | `18993–18996` | **`6,230 / 6,848 MiB`** `[実測]` |
| **`S3`** | [compose.s3-original-fp16-rag-voice.yml](compose.s3-original-fp16-rag-voice.yml) | 4 | `18993–18996` | `9,732 / 10,350 MiB` `[混合]` |
| **`S4`** | [compose.s4-dual-tts-studio.yml](compose.s4-dual-tts-studio.yml) | 5 | `18993–18997` | `7,342 / 7,960 MiB` `[混合]` |
| **`S9`** | [compose.s9-sdxl-offload-plus-aux.yml](compose.s9-sdxl-offload-plus-aux.yml) | 5 | `18993–18996, 18998` | `7,998 / 9,798 MiB` `[混合]` |

> **注意 (`S9`):** `ENABLE_MODEL_CPU_OFFLOAD=1` 有効時は `pipe.enable_model_cpu_offload()` の前に `pipe.to("cuda")` を呼ばず、`ENABLE_TORCH_COMPILE=0` を維持してください。

```bash
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts
```
