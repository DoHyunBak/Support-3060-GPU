# Mode 06: Dedicated SDXL / Animagine XL 4.0 Opt (RTX 3060)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Dedicate the RTX 3060 12GB to local SDXL image generation (**`Animagine XL 4.0 Opt`**, `bfloat16`, `dpm_karras`, loopback port `18998`).

## 1. Plan A VRAM Budget (Safe Margin on 12 GB)

| Component | Idle VRAM | Peak VRAM |
| --- | ---: | ---: |
| Animagine XL 4.0 Opt (`bfloat16` + VAE tiling/slicing) | `~8.5 GiB` | `~10.0 GiB` |
| Optional `EmbeddingGemma 2` (`sub3060-embed`) | `~0.65 GiB` | `~0.65 GiB` |
| **Combined** | **`~9.15 GiB`** | **`~10.6 GiB`** (`~1.5 GiB` margin) |

## 2. Stability & Speed Tricks ([compose.sdxl-3060.yml](compose.sdxl-3060.yml))

- `ENABLE_VAE_TILING=1`, `ENABLE_VAE_SLICING=1`, `ENABLE_VAE_BF16_NO_UPCAST=1`: prevents FP32 VAE decode spikes.
- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128`: avoids fragmentation across repeated hires/upscale runs.
- `UPSCALER_MIN_FREE_VRAM_MB=1536`: falls back cleanly when free VRAM drops below `1.5 GiB`.
- **Two-tier storage:** Put large model checkpoints and outputs on HDD (`MODELS_DIR`, `OUTPUTS_DIR`) and keep `inductor`/`triton` compiler caches on NVMe (`HOT_CACHE_DIR`) so restarts stay fast.
- **Security note:** `tmpfs` keeps `nosuid,nodev` and omits `noexec` because `torch.compile` (Inductor/Triton) writes executable shared objects into temp storage.

```bash
docker compose --env-file docker/.env -f modes/06-sdxl-image-gen/compose.sdxl-3060.yml up -d
```

Want to keep all 4 Aux services live on GPU with SDXL (`enable_model_cpu_offload`) or speed up BF16 sampling? See [Mode 09 (`S9`)](../09-non-llm-fullstack-presets/GUIDE.md), [03-gpu-unlock-original-precision.md](../../docs/03-gpu-unlock-original-precision.md), and [04-non-llm-12gb-fullstack-matrix.md](../../docs/04-non-llm-12gb-fullstack-matrix.md).
