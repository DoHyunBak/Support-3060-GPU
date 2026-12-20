# 00. GPU UUID Pinning & RTX 3060 12GB VRAM Budgeting

**Language:** English | [한국어](ko/00-gpu-pinning-and-vram-budget.md) | [日本語](ja/00-gpu-pinning-and-vram-budget.md)

## 1. Never Hardcode Numeric GPU Indices (`0`, `1`)

Driver updates, slot changes, and reboot order can swap `nvidia-smi` indices `0` and `1`. Every Compose file here enforces:

1. Pin `device_ids` and `CUDA_VISIBLE_DEVICES` strictly via **UUID env vars** (`${GPU_PRIMARY}`, `${GPU_3060}`).
2. Set **`CUDA_DEVICE_ORDER=PCI_BUS_ID`** inside every multi-GPU container so GPU `0` = primary, GPU `1` = RTX 3060.

## 2. RTX 3060 (`12,288 MiB`) Budget Matrix

| Combination | Contents | Idle / Peak VRAM | Free Margin |
| --- | --- | ---: | ---: |
| Mode 01 alone | Embed + STT + Supertonic 3 + Rerank | `~1.7–2.59 GiB` | `~9.5 GiB` |
| Mode 01 + Mode 02 | 4 Aux + Basalt 5-slot PEER (`peer-reserve-mib=2048`) | `9,906–10,417 MiB` | `~1.8–2.3 GiB` |
| Mode 08 + Mode 03 | Aux on CPU + 30B Dense layers `19–51` (`768K`) | `10,957 / 10,973 MiB` | `955 MiB` |
| Mode 06 + Embed (Plan A) | Animagine XL 4.0 Opt (`bf16` + tiling) + EmbeddingGemma 2 | `~9.15 / ~10.6 GiB` | `~1.5 GiB` |
| Mode 05 alone | Qwen3-TTS 1.7B BF16 (`sdpa`) | `4,232 / 4,850 MiB` (`[Measured]` idle) | `~7.4 GiB` |
| Mode 09 (`S2`) | Embed Q8 + Whisper small Q8 + Rerank + Qwen3-TTS 1.7B BF16 | **`6,230 / 6,848 MiB`** (`[Measured]` idle) | `~5.4 GiB` |
| Mode 09 (`S9`) | SDXL BF16 (`model_cpu_offload`) + Full 4-Service Aux | `7,998 / 9,798 MiB` (`[Estimated]`) | `~2.5 GiB` |
| Mode 10 alone | `DFlash-2`/`DSpark` drafter or `mmproj` (`CUDA1`) | `~0.64–1.8 GiB` | `~10+ GiB` |
| Mode 07 alone | Qwen3-4B-Instruct-2507 (`32K`, 2 slots) | `~4.0 GiB` | `~8.0 GiB` |

## 3. Hardening Baseline

- All published host ports bind strictly to **`127.0.0.1`** (example ports `18990–18999`).
- Standalone Compose stacks enforce `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, non-root `user`, `pids_limit`, `ipc: private`, and `pull_policy: never`.
- Non-JIT services (Modes `01`, `04`, `07`, `08`, `10`, and non-JIT services inside Mode `09`) enforce `noexec` on `tmpfs`; JIT stacks (Modes `05`, `06`, and PyTorch TTS/SDXL services inside Mode `09`) keep `nosuid,nodev` while permitting compiled kernel execution.
- Cap ONNX Runtime `CUDAExecutionProvider` sessions at **`gpu_mem_limit=1024 MiB`** (`kSameAsRequested`) and verify RTX 3060 container IDs/states remain unchanged before and after swapping the primary GPU LLM.

## 4. Consumer Motherboard PCIe x4 Slot & Sub-Model Priority

Standard consumer motherboards run the primary GPU slot at `x16` from the CPU and route the secondary slot through the chipset at **PCIe x4** (limited inter-GPU bandwidth, typically host-staged transfers without P2P or NVLink). Every configuration in this repository accounts for that constraint:

- **Main LLM weights on RTX 3060 (Modes `02`–`04`) — Experimental Stretch:** Offloading routed experts or dense layers across a chipset PCIe x4 link is tuned to minimize cross-card traffic, and serves primarily as an experimental way to fit larger models on modest hardware.
- **Independent Sub-Models on RTX 3060 (Modes `01`, `05`, `06`, `09`, `10`) — Primary Daily Role:** Embedding, mMARCO Reranker, Whisper STT, Supertonic 3 / Qwen3-TTS, Vision/`mmproj`/OCR, dedicated drafters, and SDXL exchange only tiny HTTP/audio/prompt payloads across PCIe x4 while executing entirely inside the RTX 3060's `360 GB/s` local GDDR6. Hosting sub-models delivers the highest stability, lowest bottleneck, and best everyday value on a consumer x4 dual-GPU rig.
