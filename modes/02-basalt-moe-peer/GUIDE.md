# Mode 02: Dual-GPU `basalt` MoE Expert-Tier PEER (RTX 3060)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Use **`~7.5–8.0 GiB`** of your RTX 3060's 12 GB VRAM as a warm **Expert-Tier PEER cache** for `Qwen4-35B-A3B NVFP4` (`32.02 GiB` MoE) while keeping Mode 01's 4 Aux AI services alive on the same card (`9,906–10,417 / 12,288 MiB` total, `0` aux errors).

## 1. Key Parameters

Attach [compose.basalt-peer-overlay.yml](compose.basalt-peer-overlay.yml) on top of your hardened base Basalt Compose file:

| Parameter | Recommended Value | Why |
| --- | --- | --- |
| `CUDA_DEVICE_ORDER` | `PCI_BUS_ID` | Keeps container GPU `0` = primary, GPU `1` = RTX 3060 |
| `gpu-mode` | `"peer"` | Streams hot MoE experts on RTX 3060 (`sm_86`) |
| `kv` / `max-context` | `"int8"` / `524288` | Shared `512K` KV pool across up to 5 slots |
| `peer-reserve-mib` | `2048` | Leaves room for Mode 01 Aux AI Hub (`~1.7–2.59 GiB`) |
| `ram-reserve-mib` | `6144` | Prevents OOM on a `30.6–32 GiB` host |
| `vram-reserve-mib` | `384` | Primary card safety buffer |
| `resident-experts` / `ple-io` | `true` / `"direct"` | Pins hot experts in RAM without bloating page cache |

## 2. Measured Impact vs Primary-Only Solo

- **3-slot cold aggregate decode:** `232.9 tok/s` vs `147.1 tok/s` (**`+58.3%`**)
- **5-slot warm aggregate decode (`16K`):** **`338.1 tok/s`** (`135/135` requests, `100%` NIAH)
- **Single-stream `440K` long context:** `157.7 tok/s` vs `122.3 tok/s` (**`+28.9%`**)
- **Rule of thumb on 32 GB RAM:** Keep total concurrent active KV at or below **`~400K`** to avoid KV eviction cliffs.

Full sweep tables: [RTX3060_SUB_GPU_BENCHMARKS.md](../../benchmarks/RTX3060_SUB_GPU_BENCHMARKS.md).
