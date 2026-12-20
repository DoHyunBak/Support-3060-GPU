# モード 06: SDXL / Animagine XL 4.0 Opt 専用 (RTX 3060)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

RTX 3060 12GB を **`Animagine XL 4.0 Opt`**（`bfloat16`, `dpm_karras`, ループバック `18998`）専用のローカル画像生成サーバーとして運用します。

## 1. Plan A VRAM 予算（12 GB 安全マージン）

| 要素 | アイドル VRAM | ピーク VRAM |
| --- | ---: | ---: |
| Animagine XL 4.0 Opt（`bfloat16` + VAE タイル化/スライス） | `~8.5 GiB` | `~10.0 GiB` |
| 任意 `EmbeddingGemma 2`（`sub3060-embed`） | `~0.65 GiB` | `~0.65 GiB` |
| **合計** | **`~9.15 GiB`** | **`~10.6 GiB`**（`~1.5 GiB` 余裕） |

## 2. 安定化・高速化設定（[compose.sdxl-3060.yml](compose.sdxl-3060.yml)）

- `ENABLE_VAE_TILING=1`、`ENABLE_VAE_SLICING=1`、`ENABLE_VAE_BF16_NO_UPCAST=1` で FP32 スパイクを防止。
- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` で断片化を抑制。
- 大容量モデルと生成物は HDD（`MODELS_DIR`, `OUTPUTS_DIR`）に、`inductor`/`triton` キャッシュのみ NVMe（`HOT_CACHE_DIR`）に配置してください。

```bash
docker compose --env-file docker/.env -f modes/06-sdxl-image-gen/compose.sdxl-3060.yml up -d
```

補助 AI 4 種と SDXL（`enable_model_cpu_offload`）の共存は [モード 09 (`S9`)](../09-non-llm-fullstack-presets/GUIDE.ja.md)、[03-gpu-unlock-original-precision.md](../../docs/ja/03-gpu-unlock-original-precision.md)、[04-non-llm-12gb-fullstack-matrix.md](../../docs/ja/04-non-llm-12gb-fullstack-matrix.md) を参照してください。
