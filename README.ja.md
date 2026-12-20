# Support-3060-GPU

**言語:** [English](README.md) | [한국어](README.ko.md) | 日本語

**RTX 3060 12GB (`sm_86`)** をサブ GPU として**限界まで有効活用する 10 個の実践運用モード**をまとめた公開リポジトリです。安価な 12GB サブカードを遊ばせず、メイン GPU（例: RTX 5070 12GB `sm_120`）と組み合わせて **30B–35B 級モデル、5スロット並列推論、`gpu-unlock` によるオリジナル `BF16`/`FP16` 精度活用、非 LLM 12GB フルスタック構成（`S1`–`S10`）、専用 `DFlash-2`/`DSpark` ドラフター・`mmproj` 分離、高品質 TTS、SDXL 画像生成**を安定稼働させる設定と実測ベンチマークを収録しています。

> **ハードウェア前提 (一般マザーボードの PCIe x4 スロット制約):** 一般的なマザーボードではサブ GPU スロットがチップセット経由の **PCIe x4** 接続となります（デュアル x16・NVLink なし）。本リポジトリの全設定はその x4 制約を織り込んでいます。RTX 3060 にメイン LLM の重みを載せる構成（モード `02`–`04`）は大型モデルを試す**実験的な挑戦**に近く、日常運用における **RTX 3060 12GB の最も重要で現実的な役割は、独立したサブモデル（モード `01`, `05`, `06`, `09`, `10`: Embedding、STT、TTS、Reranker、Vision/`mmproj`/OCR、専用ドラフター、SDXL）を載せること**です。PCIe x4 の転送負荷をほぼゼロに抑えつつ 3060 自身の 12GB VRAM（`360 GB/s`）で完結させ、x16 メイン GPU を主 LLM に専念させられます。

## 実機テスト構成 (RTX 5070 12GB + RTX 3060 12GB)

| 正面構成 (上段: RTX 5070 12GB / 下段: RTX 3060 12GB) | 側面クローズアップとデュアル GPU サポート |
| :---: | :---: |
| ![RTX 5070 12GB + RTX 3060 12GB 正面写真](assets/rig-5070-3060-front.jpg) | ![RTX 5070 12GB + RTX 3060 12GB 側面写真](assets/rig-5070-3060-angle.jpg) |

*公開前にすべての写真の EXIF・GPS・カメラメタデータを完全削除し、監査スキャナで検証済みです。*

## 10 個の RTX 3060 サブ活用モード

| 番号 | モード | 3060 VRAM 使用量 | 主な役割・実測値 | ガイド |
| :---: | --- | ---: | --- | --- |
| 01 | **補助 AI ハブ常駐** | `~1.7–2.59 GiB` | Embedding (`6.5–7.1ms`)、STT、Supertonic 3 TTS、Reranker (`4.9–6.0ms`) | [GUIDE.ja.md](modes/01-aux-ai-hub/GUIDE.ja.md) |
| 02 | **Basalt MoE PEER キャッシュ** | `~7.5–8.0 GiB` | 35B MoE 5スロット並列: 3並列 cold **`+58.3%`**、5並列 warm **`338.1 t/s`**、`135/135` NIAH | [GUIDE.ja.md](modes/02-basalt-moe-peer/GUIDE.ja.md) |
| 03 | **30B Dense 異種レイヤー分割** | **`10,957 MiB`** | `sm_120 + sm_86` `768K`、RAM オフロード `0 B`、`pp4096 828 t/s`、`tg struct 158 t/s` | [GUIDE.ja.md](modes/03-dense-30b-split/GUIDE.ja.md) |
| 04 | **llama.cpp 純正レイヤー分割** | 可変 (`9,9` / `36,64`) | 非パッチ GGUF `256K q4_0` または `128K q8_0 + mmproj`（DFlash-2 対応） | [GUIDE.ja.md](modes/04-llama-cpp-layer-split/GUIDE.ja.md) |
| 05 | **Qwen3-TTS 1.7B 専用** | 専用占有 | 韓国語・多言語 BF16 高音質 TTS（メイン Solo 講義モード連携） | [GUIDE.ja.md](modes/05-qwen3-tts-dedicated/GUIDE.ja.md) |
| 06 | **SDXL / Animagine XL 4.0 専用** | `~8.5–10.6 GiB` | Plan A（`Embed` 併用でも `~1.5 GiB` 余裕）、NVMe コンパイルキャッシュ分離 | [GUIDE.ja.md](modes/06-sdxl-image-gen/GUIDE.ja.md) |
| 07 | **高速 4B ワーカー LLM（任意・旧構成）** | `~4 GiB` | 単一スロット主 LLM 補助（モード 02 移行後は退役推奨） | [GUIDE.ja.md](modes/07-fast-4b-worker-llm/GUIDE.ja.md) |
| 08 | **CPU ゼロ VRAM 退避モード** | **`0 MiB`** | 補助 4種を CPU へ逃がし 3060 12GB 全体をモード 03・06 へ解放 | [GUIDE.ja.md](modes/08-cpu-aux-evacuation/GUIDE.ja.md) |
| 09 | **非 LLM 12GB フルスタック（`S1`–`S10`）** | `2.6–11.3 GiB` | `S2` 音声+RAG（`6,230 MiB` `[実測]`）、`S3` 原精度、`S4` デュアル TTS、`S9` SDXL offload | [GUIDE.ja.md](modes/09-non-llm-fullstack-presets/GUIDE.ja.md) |
| 10 | **ドラフター・`mmproj`・ONNX 上限・テレメトリ** | `~0.64–1.8 GiB` | `CUDA1` `DFlash-2`/`DSpark`、`MTMD_BACKEND_DEVICE` 視覚分離、`gpu_mem_limit`、`utility` NVML | [GUIDE.ja.md](modes/10-drafter-vision-telemetry/GUIDE.ja.md) |

## 設計ドキュメント・ベンチマーク

- [00. GPU UUID 固定と VRAM 予算設計](docs/ja/00-gpu-pinning-and-vram-budget.md)
- [01. モード切替・排他制御マトリクス](docs/ja/01-mode-switching-matrix.md)
- [02. 実践の教訓と退役構成](docs/ja/02-lessons-and-retirements.md)
- [03. `gpu-unlock` とオリジナル精度活用ガイド](docs/ja/03-gpu-unlock-original-precision.md)
- [04. 非 LLM 12GB サブモデル・フルスタック組み合わせ総覧](docs/ja/04-non-llm-12gb-fullstack-matrix.md)
- [RTX 3060 サブ GPU 実測ベンチマーク総覧](benchmarks/RTX3060_SUB_GPU_BENCHMARKS.ja.md)
- `scripts/bench_3060_tensor_unlock.py` — BF16/FP16/TF32 検証用 MIT ベンチマークツール
- `scripts/vram_combo_planner.py` — 依存なし非 LLM 12GB 組み合わせ計画・検証 CLI
- `scripts/check_3060_readiness.sh` — UUID 非出力で `gpu_unlock`・省電力設定・空き VRAM を診断
- `scripts/audit_public_sanitization.py` — 公開 push 前の個人情報・シークレット・Git 履歴スキャナー

## クイックスタート

1. `docker/.env.example` を `docker/.env` にコピーし、`GPU_PRIMARY`・`GPU_3060` の UUID と `MODELS_DIR` を設定します。
2. 空き VRAM と推奨モードを確認します（UUID 非表示）:
   ```bash
   bash scripts/check_3060_readiness.sh
   ```
3. 利用したいモードの Compose を起動します（例: モード 01 常駐補助 AI ハブ）:
   ```bash
   docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
   ```

関連リポジトリ: [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU)（モード 03 の Ampere BF16 MMA パッチャーおよび CUDA 13 ビルダー）。

## ライセンス・告知

[MIT ライセンス](LICENSE) で公開されています。サードパーティ告知と重み・バイナリ非再配布方針は [NOTICE.md](NOTICE.md) を参照してください。

著作権・ライセンス・クレジット表記の誤りや漏れ、個人情報・認証情報の露出、セキュリティ上の脆弱性を見つけた方は、ぜひお知らせください。ご協力に心から感謝いたします。著作権・ライセンス・出典に関するご指摘は GitHub Issue で、セキュリティ・プライバシーに関するご報告はリポジトリの **Security** タブ（**Report a vulnerability**、非公開報告）からお送りください。詳細は [SECURITY.md](SECURITY.md) を参照してください。
