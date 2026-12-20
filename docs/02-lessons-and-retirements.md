# 02. Field Lessons & Retired Setups

**Language:** English | [한국어](ko/02-lessons-and-retirements.md) | [日本語](ja/02-lessons-and-retirements.md)

## 1. Seven Pitfalls Worth Avoiding

1. **`btop` `Free` vs `Available`:** Under `basalt` `resident-experts: true`, reclaimable page cache makes `Free` look tiny. Check `Available` (`6,599 MiB` min during 5-slot sweeps).
2. **32 GB RAM `512K` KV Pool Ceiling (`~400K`):** When concurrent active KV exceeds `512K` (`200K x 5`), eviction drops aggregate decode to `~12 t/s`. Stay at or below `~400K` active KV.
3. **7 Root Causes in Mixed `sm_120 + sm_86` Dense Split:** Stock `basalt v0.10.0` fails or stalls on arch gating, missing TMA, `window_gemm` occupancy device mismatch, DFlash-2 tap events, and scalar FMA latency (`984.42 ms` -> BF16 MMA `85.82 ms`). See [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU).
4. **Offline `llama.cpp` `libcuda.so.1` stub:** Inside `--network none` builds without a driver mounted, link against `/usr/local/cuda/lib64/stubs` at build time only; never ship stubs in runtime containers.
5. **PyTorch VRAM Fragmentation:** Pair `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` with `ENABLE_VAE_BF16_NO_UPCAST=1` in Modes 05, 06, and 09.
6. **Secondary GPU Losing `gpu-unlock` After Idle:** Aggressive PCIe Runtime PM resets volatile speed-selector state. Set `NVreg_DynamicPowerManagement=0x00` and verify with `scripts/bench_3060_tensor_unlock.py` (see [03-gpu-unlock-original-precision.md](03-gpu-unlock-original-precision.md)).
7. **ONNX Runtime Greedy CUDA Arena:** Default `CUDAExecutionProvider` settings can claim most free VRAM on a shared 12 GB card. Always set `gpu_mem_limit` (`1024 MiB`) and `arena_extend_strategy: "kSameAsRequested"` (see Mode 10).

## 2. Retired / Deferred Approaches

- **ComfyUI (`~52.57 GiB` disk footprint):** Retired in favor of lightweight standalone Diffusers serving in Mode 06 and Mode 09 (`S9`) to reduce disk usage, supply-chain surface, and custom-node maintenance.

- **Mode 07 (4B Worker LLM):** Helpful with a slow single-slot main LLM, retired by default once Mode 02 (5-slot PEER) delivered 35B quality at `228–338 t/s`.
- **Strata GGUF (`UD-IQ4_XS`) Dual GPU:** Passed `1M` context (`17.9 t/s`), but ran ~2x slower than Basalt PEER across `4K–120K` (`95.3–109.6` vs `219.0–228.5 t/s`).
- **Inkling-2-Mini Solo:** Deferred as an optional switch target after `Qwen4` and `Muse` outperformed it in throughput and stability.
