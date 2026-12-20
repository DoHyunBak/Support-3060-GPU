# Mode 03: Mixed-Arch 30B Dense NVFP4 Layer Split (RTX 3060 `sm_86`)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Unpatched `basalt v0.10.0` rejects mixing Blackwell (`sm_120`) and Ampere (`sm_86`) in `--gpu-mode split`. With custom Ampere BF16 `m16n8k16` MMA, barrier-free `T=1` GEMV, and non-TMA FlashAttention-2 fallback kernels, an RTX 3060 12GB carries **33 spilled layers (`19–51`)** of **`Muse Glimmer 1.5 30B NVFP4`** (`14.59 GiB` + DFlash-2 `1.74 GiB` = `16.33 GiB`) with **`0 B` host RAM offload**.

## 1. Dual-12GB Placement at `768K` (`kv=nvfp4`, `kv-pool=full`, `vision=dynamic`)

| Card | Assigned Layers & Modules | Idle VRAM | Peak VRAM (15,773-tok Prefill) | Free Headroom |
| --- | --- | ---: | ---: | ---: |
| Primary (`sm_120`) | Layers `0–18`, embedding, head, DFlash-2, dynamic vision | `10,632 MiB` | `10,638 MiB` (`+6 MiB`) | `1,143 MiB` |
| **RTX 3060 (`sm_86`)** | **Layers `19–51`** (custom Ampere fallback kernels) | **`10,957 MiB`** | **`10,973 MiB`** (`+16 MiB`) | **`955 MiB`** |

## 2. Headline Speed & Prerequisite

- `pp4096`: `828 t/s`, `pp16384`: `827 t/s`, `pp65536`: `686 t/s`
- `tg struct` (JSON/code, 95% DFlash-2 acceptance): **`158 t/s`**
- `T=1` decode (`--spec 0`): **`26.8 t/s`** (up from `13.6 t/s` scalar naive FMA)
- **Prerequisite:** Evacuate Mode 01 Aux AI to CPU using [Mode 08](../08-cpu-aux-evacuation/GUIDE.md) before pushing to `768K` (`vram-reserve-mib=256`).

The standalone patcher, CUDA 13 Dockerfile, and full 7-bug breakdown live in the companion repository: **https://github.com/DoHyunBak/Basalt-Mixed-GPU**. For unlocking half-rate Ampere BF16 Tensor Cores on prefill/verify, see [03-gpu-unlock-original-precision.md](../../docs/03-gpu-unlock-original-precision.md).
