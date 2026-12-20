# モード 03: 異種アーキ 30B Dense NVFP4 レイヤー分割 (RTX 3060 `sm_86`)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

未パッチの `basalt v0.10.0` は Blackwell（`sm_120`）と Ampere（`sm_86`）の混在 `--gpu-mode split` を拒否します。独自 Ampere BF16 `m16n8k16` MMA、バリアレス `T=1` GEMV、非 TMA FlashAttention-2 カーネルを組み合わせ、RTX 3060 12GB に **`Muse Glimmer 1.5 30B NVFP4` の 33 層（`19–51`）** を **RAM オフロード `0 B`** で配置しています。

## 1. `768K` デュアル 12GB 配置（`kv=nvfp4`, `kv-pool=full`, `vision=dynamic`）

| カード | 担当層・モジュール | アイドル VRAM | ピーク VRAM（`15,773` トークン） | 空き余白 |
| --- | --- | ---: | ---: | ---: |
| メイン（`sm_120`） | 層 `0–18`、embedding、head、DFlash-2、動的ビジョン | `10,632 MiB` | `10,638 MiB`（`+6 MiB`） | `1,143 MiB` |
| **RTX 3060（`sm_86`）** | **層 `19–51`**（Ampere 代替カーネル） | **`10,957 MiB`** | **`10,973 MiB`**（`+16 MiB`） | **`955 MiB`** |

## 2. 代表速度と前提条件

- `pp4096`: `828 t/s`、`pp16384`: `827 t/s`、`pp65536`: `686 t/s`
- `tg struct`（JSON/コード、DFlash-2 採用率 `95%`）: **`158 t/s`**
- `T=1` デコード（`--spec 0`）: **`26.8 t/s`**（初期スカラー FMA `13.6 t/s` の 2 倍）
- **前提条件:** `768K`（`vram-reserve-mib=256`）起動前に [モード 08](../08-cpu-aux-evacuation/GUIDE.ja.md) で補助 AI を CPU 退避してください。

パッチャー、CUDA 13 ビルダー、7 つの根本原因解説は姉妹リポジトリ **[Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU)** を参照してください。Ampere BF16 テンソルコア解放の詳細は [03-gpu-unlock-original-precision.md](../../docs/ja/03-gpu-unlock-original-precision.md) をご覧ください。
