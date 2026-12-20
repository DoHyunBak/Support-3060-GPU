# モード 02: デュアル GPU `basalt` MoE Expert-Tier PEER (RTX 3060)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

RTX 3060 の空き VRAM 約 **`7.5–8.0 GiB`** を `Qwen4-35B-A3B NVFP4`（`32.02 GiB` MoE）の **Expert-Tier PEER キャッシュ**に割り当てつつ、モード 01 の補助 AI 4種も同じカード上で共存させる構成です（合計 `9,906–10,417 / 12,288 MiB`、補助エラー `0`）。

## 1. 主要パラメータ

ハードニング済みベース Compose ファイルに [compose.basalt-peer-overlay.yml](compose.basalt-peer-overlay.yml) を重ねて起動します。

| 項目 | 推奨値 | 理由 |
| --- | --- | --- |
| `CUDA_DEVICE_ORDER` | `PCI_BUS_ID` | コンテナ内 `GPU 0 = メイン`、`GPU 1 = RTX 3060` 固定 |
| `gpu-mode` | `"peer"` | 活性 MoE エキスパートを 3060（`sm_86`）に配置 |
| `kv` / `max-context` | `"int8"` / `524288` | 最大 5スロット共有 `512K` KV プール |
| `peer-reserve-mib` | `2048` | モード 01 補助 AI 用の余白を確保 |
| `ram-reserve-mib` | `6144` | `30.6–32 GiB` ホストの OOM 防止 |
| `vram-reserve-mib` | `384` | メインカード安全余白 |
| `resident-experts` / `ple-io` | `true` / `"direct"` | ページキャッシュ肥大化を防ぎつつ高速化 |

## 2. Solo 比の実測効果

- **3スロット cold 合計デコード:** `232.9 tok/s` vs `147.1 tok/s`（**`+58.3%`**）
- **5スロット warm 合計デコード（`16K`）:** **`338.1 tok/s`**（`135/135` リクエスト、NIAH `100%`）
- **単一ストリーム `440K` 長文:** `157.7 tok/s` vs `122.3 tok/s`（**`+28.9%`**）
- **注意:** 32 GB RAM では同時アクティブ KV 合計を **`~400K` 以下**に保ってください。
