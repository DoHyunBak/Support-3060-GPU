# モード 10: 専用ドラフター (`DFlash-2` / `DSpark`)・`mmproj` 視覚分離・ONNX 上限・読取専用テレメトリ

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

**RTX 3060 12GB (`CUDA1`)** 上で **`~0.64–1.8 GiB`** のみを使用し、メイン GPU を主 LLM に専念させつつ残り **`~9–10+ GiB`** をモード 01 補助 AI ハブと共有できる実践テクニック 4 種です。

## 1. 3060 専用ドラフターオフロード (`--spec-draft-device CUDA1`)

PCIe x4 を跨いで本体層を分割せず、メイン GPU (`CUDA0`) は `--split-mode none` の単独構成を保ったまま、**ドラフターのみ RTX 3060 (`CUDA1`) へ配置**します。

- **`DFlash-2` (`compose.3060-drafter-dflash2.yml`):** `--spec-type draft-dflash2 --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 7 --spec-draft-n-ubatch 64`（ドラフト KV `q4_0`）。
- **`DSpark` MTP オーバーレイ (`compose.3060-drafter-dspark-overlay.yml`):** `--spec-type draft-dspark --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 3 --spec-draft-n-ubatch 64`。

```bash
# メイン LLM は CUDA0 単独、DFlash-2 ドラフターのみ RTX 3060 (CUDA1) へ配置
docker compose --env-file docker/.env -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml up -d

# ドラフターを DSpark (MTP) へ切替
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dspark-overlay.yml up -d
```

デュアル GPU レイヤー分割は [モード 04](../04-llama-cpp-layer-split/GUIDE.ja.md) を参照してください。

## 2. 視覚プロジェクター (`mmproj`) の 3060 固定 (`MTMD_BACKEND_DEVICE=CUDA1`)

画像入力用の `mmproj` (`~0.64 GiB`) のみを RTX 3060 に固定し、メイン GPU のコンテキスト VRAM を消費させません。

```bash
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-mmproj-vision-overlay.yml up -d
```

[docker/.env.example](../../docker/.env.example) の `LLAMA_ARG_MMPROJ=/models/mmproj.gguf`、`MTMD_BACKEND_DEVICE=${MMPROJ_DEVICE:-CUDA1}` を合わせて設定します。

## 3. ONNX Runtime `gpu_mem_limit` 上限と 3060 無停止保護ガード

- **先取り確保の制限:** Supertonic 3 TTS や mMARCO リランカーなどの ONNX Runtime `CUDAExecutionProvider` が空き VRAM を過剰確保しないよう、**`ORT_GPU_MEM_LIMIT_MIB=1024`** と `arena_extend_strategy: "kSameAsRequested"` を指定します。
- **主 LLM 切替時の 3060 保護:** メイン GPU モデル切替の前後で 3060 側コンテナ ID・状態・VRAM 使用量を比較し、変化があれば停止・ロールバックします。

## 4. 最小権限の読取専用テレメトリ (`NVIDIA_DRIVER_CAPABILITIES=utility`)

[compose.telemetry-utility-overlay.yml](compose.telemetry-utility-overlay.yml) を監視・管理コンテナへ適用すると、`compute` 権限なしで VRAM・温度・使用率（NVML/`nvidia-smi`）だけを読み取れます。

全体の共存・排他ルールは [00-gpu-pinning-and-vram-budget.md](../../docs/ja/00-gpu-pinning-and-vram-budget.md) と [01-mode-switching-matrix.md](../../docs/ja/01-mode-switching-matrix.md) を参照してください。
