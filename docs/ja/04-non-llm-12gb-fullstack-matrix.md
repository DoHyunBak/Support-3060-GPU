# 04. 非 LLM 12GB サブモデル・フルスタック組み合わせ総覧

**言語:** [English](../04-non-llm-12gb-fullstack-matrix.md) | [한국어](../ko/04-non-llm-12gb-fullstack-matrix.md) | 日本語

メイン GPU が LLM を単独で担当するとき、**RTX 3060 12GB（`12,288 MiB`）** は Embedding・Rerank・STT・TTS・OCR・Vision・SDXL をまとめて担う **非 LLM 専用 AI コプロセッサ** になります。すべての実測値（`[実測]`）と推定値（`[推定]`）を明確に区別しています。

## 1. 推奨フルスタック・プリセット 10 種（`Combo S1`–`Combo S10`）

| プリセット | 構成 | アイドル / ピーク | 余裕（`12,288`） | 区分 | 参照 |
| :---: | --- | ---: | ---: | :---: | --- |
| **`S1`** | Embed Q8 + mMARCO + Whisper small Q8 + Supertonic 3 | `2,598 / 2,948 MiB` | **`+9,340 MiB`** | `実測` | [モード 01](../../modes/01-aux-ai-hub/compose.aux-3060-gpu.yml) |
| **`S2`** | Embed Q8 + mMARCO + Whisper small Q8 + **Qwen3-TTS 1.7B BF16** | **`6,230 / 6,848 MiB`** | **`+5,440 MiB`** | **`実測`** | [compose.s2](../../modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml) |
| **`S3`** | **BGE-M3 FP16 + BGE-Rerank FP16 + Whisper turbo FP16 + Qwen3-TTS 1.7B** | `9,732 / 10,350 MiB` | `+1,938 MiB` | `混合` | [compose.s3](../../modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml) |
| **`S4`** | Embed Q8 + mMARCO + Whisper turbo Q5 + **Supertonic 3 + Qwen3-TTS 1.7B (`18997`)** | `7,342 / 7,960 MiB` | **`+4,328 MiB`** | `混合` | [compose.s4](../../modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml) |
| **`S5`** | `S2` + 文書 OCR/レイアウト FP16（`18999`） | `8,330 / 8,948 MiB` | **`+3,340 MiB`** | `混合` | 企業 RAG + OCR + 音声 |
| **`S6`** | `S1` + SigLIP SO400M FP16 + Florence-2 Large FP16 | `6,298 / 6,748 MiB` | **`+5,540 MiB`** | `混合` | マルチモーダル検索 |
| **`S7`** | Whisper large-v3 FP16 + Silero VAD/話者分離 + Qwen3-TTS 1.7B + Embed + mMARCO | `10,242 / 10,860 MiB` | `+1,428 MiB` | `混合` | 会議・収録スタジオ |
| **`S8`** | SDXL BF16 Full + Embed Q8 + mMARCO | `9,814 / 11,350 MiB` | `+938 MiB` | `実測` | mMARCO CPU で `+1,288 MiB` |
| **`S9`** | **SDXL BF16 (`model_cpu_offload`)** + 補助 4 種全部 (`S1`) | `7,998 / 9,798 MiB` | **`+2,490 MiB`** | `混合` | [compose.s9](../../modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml) |
| **`S10`** | SDXL BF16 + IP-Adapter + ControlNet（補助は CPU 退避） | `10,000 / 11,300 MiB` | `+988 MiB` | `推定` | Solo 最大品質画像スタジオ |

## 2. 全組み合わせ列挙・検証 CLI（標準ライブラリのみ）

```bash
python3 scripts/vram_combo_planner.py --list-models
python3 scripts/vram_combo_planner.py --list-presets
python3 scripts/vram_combo_planner.py --enumerate --require-roles embed,rerank,stt,tts --original-only --format markdown
python3 scripts/vram_combo_planner.py --enumerate --with-image --allow-dual-tts --limit 30
python3 scripts/vram_combo_planner.py --check embed_gemma2_q8,rerank_mmarco_fp16,stt_whisper_small_q8,tts_qwen3_1_7b_bf16
```

## 3. OOM 境界と回避策

- `SDXL Full BF16` + `Qwen3-TTS 1.7B BF16`: `14,472 MiB` ピーク（**`-2,184 MiB` OOM**）→ `S9` または CPU 退避を使用。
- `SDXL Full BF16` + `Whisper large-v3 FP16`: `14,040 MiB` ピーク（**`-1,752 MiB` OOM**）→ STT CPU 退避を使用。
- `SDXL Full BF16` + 補助 4 種全部 (`S1`): `12,838 MiB` ピーク（**`-550 MiB` OOM**）→ **`S9`**（`enable_model_cpu_offload`、事前 `.to("cuda")` 禁止）を使用。
