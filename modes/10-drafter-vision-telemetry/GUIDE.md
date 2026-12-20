# Mode 10: Dedicated Drafter (`DFlash-2` / `DSpark`), `mmproj` Vision Offload, ONNX Cap & Telemetry

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Four lightweight production techniques that use only **`~0.64–1.8 GiB`** on the **RTX 3060 12GB (`CUDA1`)** while keeping the primary GPU free for the main LLM — leaving **`~9–10+ GiB`** available for Mode 01 Aux AI Hub.

## 1. Dedicated Speculative Drafter Offload (`--spec-draft-device CUDA1`)

Instead of splitting main LLM layers across PCIe x4, keep the main model 100% solo on the primary GPU (`--device CUDA0 --split-mode none`) and move **only** the speculative drafter onto the RTX 3060:

- **`DFlash-2` (`compose.3060-drafter-dflash2.yml`):** `--spec-type draft-dflash2 --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 7 --spec-draft-n-ubatch 64` (draft KV `q4_0`).
- **`DSpark` MTP overlay (`compose.3060-drafter-dspark-overlay.yml`):** `--spec-type draft-dspark --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 3 --spec-draft-n-ubatch 64`.

```bash
# DFlash-2 on RTX 3060 while primary LLM stays solo on CUDA0
docker compose --env-file docker/.env -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml up -d

# Switch drafter to DSpark (MTP)
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dspark-overlay.yml up -d
```

For full dual-GPU layer splitting, see [Mode 04](../04-llama-cpp-layer-split/GUIDE.md).

## 2. Dedicated Multimodal Vision Projector (`MTMD_BACKEND_DEVICE=CUDA1`)

Pin `mmproj` (`~0.64 GiB`) strictly to the RTX 3060 so enabling image inputs never eats primary GPU context VRAM:

```bash
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-mmproj-vision-overlay.yml up -d
```

Key env vars in [docker/.env.example](../../docker/.env.example): `LLAMA_ARG_MMPROJ=/models/mmproj.gguf` and `MTMD_BACKEND_DEVICE=${MMPROJ_DEVICE:-CUDA1}`.

## 3. ONNX Runtime `gpu_mem_limit` Cap & Zero-Downtime 3060 Preservation

- **Prevent greedy CUDA arena allocation:** When co-locating ONNX Runtime services (Supertonic 3 TTS, mMARCO Reranker) with `mmproj`, drafters, or Mode 01, cap each session to **`ORT_GPU_MEM_LIMIT_MIB=1024`** (`1024 * 1024 * 1024` bytes) with `arena_extend_strategy: "kSameAsRequested"`.
- **Zero-disruption primary-LLM swap guard:** Before and after swapping the primary GPU LLM container, record the RTX 3060 container IDs, run states, and VRAM usage — abort or roll back if any 3060 auxiliary container ID or state changes unexpectedly.

## 4. Least-Privilege Read-Only Telemetry (`NVIDIA_DRIVER_CAPABILITIES=utility`)

Attach [compose.telemetry-utility-overlay.yml](compose.telemetry-utility-overlay.yml) to monitoring or dashboard containers that only need `nvidia-smi`/NVML readings (`VRAM`, temperature, utilization) without granting `compute` access or kernel execution rights.

See [00-gpu-pinning-and-vram-budget.md](../../docs/00-gpu-pinning-and-vram-budget.md) and [01-mode-switching-matrix.md](../../docs/01-mode-switching-matrix.md) for coexistence rules.
