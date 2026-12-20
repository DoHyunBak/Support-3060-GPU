# 01. モード切替・排他制御マトリクス

**言語:** [English](../01-mode-switching-matrix.md) | [한국어](../ko/01-mode-switching-matrix.md) | 日本語

RTX 3060 12GB にはすべての重いサービスを同時載せできないため、**共存可能な組み合わせ**と**排他関係**を整理しています。

| モード | 共存可能 | 先に停止すべきモード（排他） |
| --- | --- | --- |
| **01 補助 AI ハブ** | 02 PEER（推奨）、04B（Embed のみ） | 03（`768K`）、05（ポート `18995` 競合）、06（Plan A 外）、08 |
| **02 Basalt MoE PEER** | 01 補助 AI ハブ（`peer-reserve 2048`） | 03, 04, 05, 06, 07 |
| **03 30B Dense 分割（`768K`）** | **08 CPU 退避** | 01, 02, 04, 05, 06, 07 |
| **04 llama.cpp 分割** | 04B は Embed と共存可 | 02, 03, 05, 06, 07 |
| **05 Qwen3-TTS 1.7B** | メイン GPU Solo LLM | 02 PEER、01 の Supertonic 3（`18995`）、03, 04, 06, 07 |
| **06 SDXL 画像生成** | メイン GPU Solo LLM、08、任意で Embed のみ | 02 PEER, 03, 04, 05, 07 |
| **07 高速 4B ワーカー LLM** | メイン GPU Solo LLM | 02 PEER, 03, 04, 05, 06 |
| **08 CPU ゼロ VRAM 退避** | 03, 06, 05（ポート `18995` TTS を除く） | 01, 09（同一ポート `18993–18996`） |
| **09 非 LLM フルスタック（`S1`–`S10`）** | メイン GPU Solo LLM | 01, 02 PEER（`S1` を除く）、03, 04, 05, 06, 07, 08 |
| **10 ドラフター・`mmproj`・テレメトリ** | メイン GPU Solo LLM、01 補助 AI ハブ、04 llama.cpp 分割 | 02 PEER、03（`768K`）、06 単体 SDXL |

## 推奨プリセット 4 種

1. **通常開発・エージェント:** **モード 01 + モード 02**（`Qwen4-35B-A3B` 5スロット `512K` + 補助 AI 4種常駐、補助エラー `0`）。
2. **超長文・高精度コーディング:** **モード 08 + モード 03**（`Muse Glimmer 1.5` `768K` NVFP4、RAM オフロード `0 B`、`tg struct 158 t/s`）。
3. **講義・画像生成:** メイン GPU Solo LLM + **モード 05（Qwen3-TTS）** または **モード 06（SDXL Plan A）**。
4. **非 LLM フルスタック（`gpu-unlock`）:** メイン GPU Solo LLM + **モード 09**（`S2`/`S3`/`S4`/`S9`）。詳細は [04-non-llm-12gb-fullstack-matrix.md](04-non-llm-12gb-fullstack-matrix.md)。
