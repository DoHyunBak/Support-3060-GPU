# 00. GPU UUID 固定と RTX 3060 12GB VRAM 予算設計

**言語:** [English](../00-gpu-pinning-and-vram-budget.md) | [한국어](../ko/00-gpu-pinning-and-vram-budget.md) | 日本語

## 1. 数値インデックス（`0`, `1`）のハードコード禁止

マルチ GPU 環境ではドライバ更新や再起動だけで `nvidia-smi` の `0` 番と `1` 番が入れ替わることがあります。全 Compose ファイルで次の 2 原則を徹底しています。

1. `device_ids` と `CUDA_VISIBLE_DEVICES` には **UUID 環境変数**（`${GPU_PRIMARY}`, `${GPU_3060}`）のみを指定します。
2. マルチ GPU コンテナでは必ず **`CUDA_DEVICE_ORDER=PCI_BUS_ID`** を指定し、コンテナ内の `GPU 0 = メイン`、`GPU 1 = RTX 3060` を固定します。

## 2. RTX 3060（`12,288 MiB`）組み合わせ別 VRAM 予算表

| 組み合わせ | 内訳 | アイドル / ピーク VRAM | 残り余裕 |
| --- | --- | ---: | ---: |
| モード 01 単体 | Embed + STT + Supertonic 3 + Rerank | `~1.7–2.59 GiB` | `~9.5 GiB` |
| モード 01 + モード 02 | 補助 AI 4種 + Basalt 5スロット PEER（`peer-reserve-mib=2048`） | `9,906–10,417 MiB` | `~1.8–2.3 GiB` |
| モード 08 + モード 03 | 補助 AI CPU 退避 + 30B Dense 層 `19–51`（`768K`） | `10,957 / 10,973 MiB` | `955 MiB` |
| モード 06 + Embed (Plan A) | Animagine XL 4.0 Opt（`bf16` + タイル化）+ EmbeddingGemma 2 | `~9.15 / ~10.6 GiB` | `~1.5 GiB` |
| モード 05 単体 | Qwen3-TTS 1.7B BF16（`sdpa`） | `4,232 / 4,850 MiB`（`[実測]` アイドル） | `~7.4 GiB` |
| モード 09（`S2`） | Embed Q8 + Whisper small Q8 + Rerank + Qwen3-TTS 1.7B BF16 | **`6,230 / 6,848 MiB`**（`[実測]` アイドル） | `~5.4 GiB` |
| モード 09（`S9`） | SDXL BF16（`model_cpu_offload`）+ 補助 AI 4種 | `7,998 / 9,798 MiB`（`[推定]`） | `~2.5 GiB` |
| モード 10 単体 | `DFlash-2`/`DSpark` ドラフターまたは `mmproj`（`CUDA1`） | `~0.64–1.8 GiB` | `~10+ GiB` |
| モード 07 単体 | Qwen3-4B-Instruct-2507（`32K`、2スロット） | `~4.0 GiB` | `~8.0 GiB` |

## 3. セキュリティ・運用の共通原則

- ホスト公開ポートはすべて **`127.0.0.1` ループバック限定**です（例示ポート `18990–18999`）。
- 可能な全コンテナで `read_only: true`、`cap_drop: [ALL]`、`no-new-privileges:true`、非 root `user`、`pids_limit`、`ipc: private`、`pull_policy: never` を適用しています。
- JIT を伴わないモード（`01`, `04`, `07`, `08`, `10`、およびモード `09` の非 JIT サービス）では `tmpfs` に `noexec` も付与し、Triton/Inductor/PyTorch JIT が必要なモード（`05`, `06`、およびモード `09` の TTS/SDXL サービス）では `nosuid,nodev` を維持しています。
- ONNX Runtime `CUDAExecutionProvider` セッションには **`gpu_mem_limit=1024 MiB`**（`kSameAsRequested`）を設定し、主 LLM 切替の前後で 3060 常駐コンテナの ID・状態が変わっていないことを検証します。

## 4. 一般マザーボードの PCIe x4 スロット事情とサブモデル優先の考え方

一般向けマザーボードではメインスロットが CPU 直結の `x16`、サブスロットがチップセット経由の **PCIe x4** となり、P2P や NVLink がないためカード間通信はホスト RAM 経由の限られた帯域に縛られます。本リポジトリの全構成はこの前提を踏まえています。

- **RTX 3060 へのメイン LLM 重み配置（モード `02`–`04`）— 実験的な挑戦:** x4 リンク上で MoE エキスパートや Dense 層を分割する設定は転送量を抑えるよう調整していますが、本質的には大型モデルがどこまで動くかを探る実験的アプローチです。
- **RTX 3060 への独立サブモデル配置（モード `01`, `05`, `06`, `09`, `10`）— 最重要の日常運用:** Embedding、mMARCO Reranker、Whisper STT、Supertonic 3 / Qwen3-TTS、Vision/`mmproj`/OCR、専用ドラフター、SDXL は PCIe x4 を通じて小さな HTTP・音声・プロンプトデータのみをやり取りし、演算はすべて 3060 の `360 GB/s` GDDR6 内で完結します。一般 x4 環境ではサブモデル専任こそが最も安定かつ実用的です。
