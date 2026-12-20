# 03. `gpu-unlock` とオリジナル精度活用ガイド (RTX 3060 `sm_86`)

**言語:** [English](../03-gpu-unlock-original-precision.md) | [한국어](../ko/03-gpu-unlock-original-precision.md) | 日本語

> **ライセンスおよび範囲:** `Support-3060-GPU` は MIT ライセンスであり、[`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock)（`GPL-2.0-only`）のコード・カーネルモジュール・スクリプトを**一切同梱・再配布しません**。本ドキュメントは公開仕様、デュアル GPU 運用時の注意点、および独自 MIT 検証ツール（[`scripts/bench_3060_tensor_unlock.py`](../../scripts/bench_3060_tensor_unlock.py)）の解説のみを提供します。

## 1. コンシューマ RTX 3060 の Tensor Core が半速に制限されている理由

NVIDIA は GeForce Ampere（RTX 3060 12GB `GA106`/LHR および `GA104` を含む）で、**FP32 累算**を伴う `FP16`/`BF16`/`TF32` Tensor Core 行列演算を半速に制限しています。上流の [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock)（`GPL-2.0-only`）は `initramfs` の段階で `nvidia` ドライバ読み込み前に動作し、VBIOS 書き換えなしで本来のスループットを引き出します。

## 2. 量子化せずにオリジナル `BF16` / `FP16` モデルを動かす

| ワークロード | 主なボトルネック | `gpu-unlock` 効果 | 根拠区分 |
| --- | --- | --- | --- |
| `BF16` / `FP16` GEMM（`FP32` 累算） | Tensor Core | **`~23.7–27.0 -> ~44.4–51.0 TFLOPS`**（`+85%–87%`） | `[参考値]` |
| `TF32` GEMM（`FP32` 累算） | Tensor Core | **`~11.9–12.0 -> ~21.8 TFLOPS`**（`+82%–83%`） | `[参考値]` |
| `FP32` CUDA 対照（非 Tensor） | CUDA コア | 変化なし（`~8.4–8.7 TFLOPS`） | `[参考値]` |
| SDXL / Animagine XL 4.0 Opt（`BF16`） | Tensor Core | 生成速度 **`+30%〜+55%`** | `[参考値]` |
| LoRA / ファインチューニング（`BF16`/`FP16`） | Tensor Core | 学習時間 **`+25%〜+50%`** 短縮 | `[参考値]` |
| LLM プリフィル / 埋め込みバッチ | 並列行列積 | **`+25%〜+55%`**（密プリフィル） | `[参考値]` |
| **`T=1` LLM デコード（`360 GB/s` GDDR6）** | **VRAM 帯域幅** | **ほぼ変化なし** | `[物理・参考]` |
| **INT4 / INT8 量子化デコード** | **帯域幅 / 整数経路** | **ほぼ変化なし** | `[参考値]` |

## 3. デュアル GPU 環境の注意点（`RTX 5070 sm_120 + RTX 3060 sm_86`）

- **アーキテクチャ対応:** Ampere（RTX 3060 含む）は **Stable**、Turing/Ada は Experimental、**Blackwell（RTX 5070 `sm_120`）は非対応**（自動スキップ、`gpu_unlock.targets=` 推奨）。
- **省電力による解除防止:** アイドル中のサブ GPU がリセットされないよう **`NVreg_DynamicPowerManagement=0x00`** と `nvidia-persistenced` を設定してください。
- **DKMS / `initramfs` / Secure Boot:** カーネル更新時は `initramfs` を再生成し、Secure Boot 有効環境ではローカル MOK 署名が必要です。
- **復元方法:** VBIOS 非変更のため、モジュール削除後のコールドリブートで工場出荷状態に戻ります。

## 4. 15 秒検証コマンド（UUID 非出力）

```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID python3 scripts/bench_3060_tensor_unlock.py --device 0 --size 4096
python3 scripts/bench_3060_tensor_unlock.py --self-test
```

`BF16 / FP32` 比が `~2.8x–3.2x` なら `LOCKED_OR_STOCK`、`~5.1x–6.5x` なら `UNLOCKED` です。

**実機検証サンプル（`[実測]`、`RTX 3060 sm_86`、`N=4096`、`10,997 / 12,288 MiB` 常駐、電力制限環境）:**
- `BF16` Tensor（`FP32` 累算）: **`44.77 TFLOPS`** (`3.070 ms`)
- `FP16` Tensor（`FP32` 累算）: **`43.49 TFLOPS`** (`3.160 ms`)
- `TF32` Tensor（`FP32` 累算）: **`21.93 TFLOPS`** (`6.268 ms`)
- `FP32` CUDA 対照: `6.93 TFLOPS` (`19.827 ms`)
- 比率 `BF16/FP32`: **`6.46x`**（`FP16/FP32`: **`6.28x`**）→ **`UNLOCKED`**
- 補足: `DynamicPowerManagement=3` でも常駐 CUDA ワークロードによりスリープが抑制され解放状態が維持されましたが、完全アイドル運用では `NVreg_DynamicPowerManagement=0x00` を推奨します。
