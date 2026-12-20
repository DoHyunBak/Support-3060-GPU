# 03. `gpu-unlock` & Original-Precision Utilization (RTX 3060 `sm_86`)

**Language:** English | [한국어](ko/03-gpu-unlock-original-precision.md) | [日本語](ja/03-gpu-unlock-original-precision.md)

> **License & Scope Notice:** `Support-3060-GPU` is MIT-licensed and does **not** bundle, copy, or redistribute any code from [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock) (`GPL-2.0-only`). This guide documents public upstream behavior, dual-GPU operational pitfalls, and an original MIT verification script ([`scripts/bench_3060_tensor_unlock.py`](../scripts/bench_3060_tensor_unlock.py)).

## 1. Why Consumer RTX 3060 Tensor Cores Run at Half Rate

NVIDIA ships consumer GeForce Ampere cards (including RTX 3060 12GB `GA106` / LHR and `GA104` variants) with an artificial half-rate cap on mixed-precision Tensor Core matrix math using **FP32 accumulation** (`FP16`, `BF16`, and `TF32` inputs). Professional workstation silicon built on the same chip executes those instructions at full hardware rate.

Upstream [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock) (Linux kernel module, `GPL-2.0-only`) runs early in `initramfs` **before** the proprietary NVIDIA driver binds, adjusts volatile speed-selector state via pre-driver initialization, and performs a reset without flashing any VBIOS or patching NVIDIA driver binaries.

## 2. Unlocking Original Unquantized Models (`BF16` / `FP16`)

Instead of shrinking every sub-model down to `Q4`/`Q5` or `INT8` just to survive slow Tensor Core throughput, unlocking full-rate `BF16`/`FP16` (`~23.7–27.0` -> **`~44.4–51.0 TFLOPS`** `[Reference]`, **`+85%–87%`**) makes **original unquantized weights** practical on a secondary 12 GB card:

| Workload | Primary Bottleneck | Effect of `gpu-unlock` | Provenance |
| --- | --- | --- | --- |
| Raw `BF16` / `FP16` GEMM (`FP32` accum) | Tensor Core rate | **`~23.7–27.0 -> ~44.4–51.0 TFLOPS`** (`+85%–87%`) | `[Reference]` |
| Raw `TF32` GEMM (`FP32` accum) | Tensor Core rate | **`~11.9–12.0 -> ~21.8 TFLOPS`** (`+82%–83%`) | `[Reference]` |
| Pure `FP32` CUDA Control (non-Tensor) | CUDA cores | Unchanged (`~8.4–8.7 TFLOPS`) | `[Reference]` |
| SDXL / Animagine XL 4.0 Opt (`BF16`) | Tensor Core compute | **`+30% to +55%`** faster sampling | `[Reference]` |
| LoRA / Full Fine-Tuning (`BF16`/`FP16`) | Tensor Core compute | **`+25% to +50%`** faster training | `[Reference]` |
| Batch Embeddings (`BGE-M3` / `EmbeddingGemma 2` `FP16`) | Parallel matmul | Noticeably faster batch ingestion / prefill | `[Reference]` |
| LLM Prefill (`BF16`/`FP16`) & Mode 03 BF16 MMA verify | Tensor Core compute | **`+25% to +55%`** potential gain on dense prefill | `[Reference]` |
| Whisper `large-v3-turbo` / `large-v3` `FP16` | Encoder matmul + decode | Moderate speedup on long audio encoder passes | `[Reference]` |
| `Qwen3-TTS 1.7B BF16` | Prefill + small-batch decode | Faster prompt encoding; short utterance latency limited | `[Reference]` |
| **`T=1` LLM Decode (`360 GB/s` GDDR6)** | **VRAM bandwidth** | **Minimal / unchanged** (memory-bound) | `[Physics / Reference]` |
| **Pure `INT4` / `INT8` quantized decode** | **VRAM bandwidth / INT path** | **Minimal / unchanged** | `[Reference]` |

See the complete non-LLM original-precision combinations in [04. Non-LLM 12GB Full-Stack Matrix](04-non-llm-12gb-fullstack-matrix.md).

## 3. Dual-GPU Host Setup & Pitfalls (`RTX 5070 sm_120 + RTX 3060 sm_86`)

- **Architecture Matrix (upstream status):**
  - **Ampere (`RTX 30` series, incl. RTX 3060 12GB):** **Stable** (broad community reports).
  - **Turing (`RTX 20`) / Ada (`RTX 40`):** Experimental.
  - **Blackwell (`RTX 50` series, e.g. RTX 5070 `sm_120`):** **Not supported** — safely skipped by the module (or restrict explicitly with `gpu_unlock.targets=`).
- **Keep Unlocked State Alive on Idle Secondary GPU:** On dual-GPU hosts, aggressive PCIe Runtime PM can power-gate an idle RTX 3060 and wipe volatile registers back to stock rate. Set NVIDIA driver parameter **`NVreg_DynamicPowerManagement=0x00`** (and keep `nvidia-persistenced` enabled) so the unlock survives idle stretches.
- **DKMS & `initramfs`:** Because execution must occur **before** `nvidia.ko` binds, rebuild `initramfs` after kernel or DKMS updates (`update-initramfs`, `dracut`, or `mkinitcpio` depending on distro).
- **Secure Boot:** Out-of-tree modules require either disabling Secure Boot or signing the DKMS module with a local Machine Owner Key (MOK). Expect a tainted-kernel flag.
- **Zero-VBIOS Rollback & Responsibility:** Because no VBIOS or NVIDIA binary is modified, removing the module and performing a **cold power cycle** restores factory state. Review upstream licensing, stability, and warranty implications before installing on any host.

## 4. Verify in 15 Seconds (Without Printing GPU UUIDs)

Run the included MIT verifier inside any CUDA PyTorch environment (set `CUDA_DEVICE_ORDER=PCI_BUS_ID` and target the RTX 3060 visible index):

```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID python3 scripts/bench_3060_tensor_unlock.py --device 0 --size 4096
# GPU-free logic self-test:
python3 scripts/bench_3060_tensor_unlock.py --self-test
```

Typical RTX 3060 12GB **`BF16 / FP32` ratio** interpretation:
- **`~2.8x – 3.2x` (`~23–27 TFLOPS`):** `LOCKED_OR_STOCK` (half-rate cap active).
- **`~5.1x – 6.5x` (`~44–51 TFLOPS`):** `UNLOCKED` (full-rate Tensor Core active).
- **`NOT_TARGET_ARCH`:** Blackwell (`RTX 50xx`) or other non-target GPU safely detected.

**Sample Verified Host Output (`[Measured]`, `RTX 3060 sm_86`, `N=4096`, `10,997 / 12,288 MiB` resident, power-limited host):**
- `BF16` Tensor (`FP32` accum): **`44.77 TFLOPS`** (`3.070 ms`)
- `FP16` Tensor (`FP32` accum): **`43.49 TFLOPS`** (`3.160 ms`)
- `TF32` Tensor (`FP32` accum): **`21.93 TFLOPS`** (`6.268 ms`)
- `FP32` CUDA control: `6.93 TFLOPS` (`19.827 ms`)
- Ratio `BF16/FP32`: **`6.46x`** (`FP16/FP32`: **`6.28x`**) -> **`UNLOCKED`**
- Note: The card stayed unlocked despite `DynamicPowerManagement=3` because an active CUDA workload (`10,997 MiB` resident) kept it awake; hosts where the RTX 3060 drops to zero active processes should still set `NVreg_DynamicPowerManagement=0x00`.
