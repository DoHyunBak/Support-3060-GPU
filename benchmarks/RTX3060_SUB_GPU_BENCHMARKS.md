# RTX 3060 12GB Secondary GPU — Verified Benchmark Compendium

**Language:** English | [한국어](RTX3060_SUB_GPU_BENCHMARKS.ko.md) | [日本語](RTX3060_SUB_GPU_BENCHMARKS.ja.md)

All measurements below were recorded on a single dual-GPU Linux host (**Primary: RTX 5070 12GB `sm_120`, Secondary: RTX 3060 12GB `sm_86`**, `30.6 GiB` host RAM, `CUDA_DEVICE_ORDER=PCI_BUS_ID`, UUID-pinned).

## 1. Mode 02 (PEER) vs Primary-Only Solo — 3-Slot Concurrency

| Configuration | 1-Stream Baseline | 3-Slot Cold (Per-Stream / Agg) | 3-Slot Warm (TTFT / Per-Stream / Agg) | 5070 / 3060 Peak VRAM | Min RAM Free | Aux Errors |
| --- | ---: | ---: | ---: | :--- | ---: | :---: |
| Primary Solo (3-slot) | `223.2 t/s` | `103.8 / 147.1 t/s` | `5.11s / 106.2 / 135.9 t/s` | `11,366 / 2,593 MiB` | `6,558 MiB` | `0` |
| **Mode 02 PEER (3-slot)** | **`240.2 t/s`** | **`104.6 / 232.9 t/s`** (`+58.3%`) | `5.80s / 92.2 / 132.2 t/s` | `11,282 / 7,450 MiB` | `6,686 MiB` | `0` |

## 2. Mode 02 (PEER) — 1 to 5 Slot Scaling (`512K` Pool, Max `200K`/Slot)

| Slots | 1-Stream | Warm `16K` Agg | Warm `48K` Agg | Warm `120K` Agg | NIAH Pass | Peak 5070 / 3060 VRAM | Min RAM Free | Mode 01 Errors |
| :---: | ---: | ---: | ---: | ---: | :---: | :--- | ---: | :---: |
| `1` | `223.8 t/s` | `187.5 t/s` | `186.1 t/s` | `191.3 t/s` | `11/11` | `11,280 / 9,944 MiB` | `6,155 MiB` | `0` |
| `2` | `219.3 t/s` | `256.8 t/s` | `271.3 t/s` | `249.8 t/s` | `19/19` | `11,284 / 9,904 MiB` | `6,404 MiB` | `0` |
| `3` | `171.5 t/s` | `222.2 t/s` | `317.4 t/s` | `71.6 t/s` | `27/27` | `11,282 / 9,908 MiB` | `6,069 MiB` | `0` |
| `4` | `214.6 t/s` | `336.2 t/s` | `294.3 t/s` | `191.4 t/s` | `35/35` | `11,292 / 9,906 MiB` | `6,108 MiB` | `0` |
| **`5`** | **`228.2 t/s`** | **`338.1 t/s`** | **`286.2 t/s`** | **`205.2 t/s`** | **`43/43`** | `11,296 / 9,906 MiB` | `6,599 MiB` | **`0`** |

Combined across all 1–5 slot sweeps: **`135/135` requests, `0` errors, `135/135` NIAH (100%)**. At `200K x 5`, active KV exceeds the `512K` pool and triggers eviction cliffs (`~12 t/s` aggregate) — keep concurrent active KV `<= ~400K`.

## 3. Mode 01 Aux AI Latency Under Heavy LLM Contention

| Service | Solo Idle Avg | Under Solo 48K Load (Err) | PEER Idle Avg | Under PEER 48K Load (Err) |
| --- | ---: | ---: | ---: | ---: |
| `sub3060-embed` | `19.7 ms` | `7.1 ms` (`0`) | `49.1 ms` | `6.5 ms` (`0`) |
| `sub3060-rerank` | `7.8 ms` | `6.0 ms` (`0`) | `4.9 ms` | `4.9 ms` (`0`) |

## 4. Long-Context Single-Stream (`120K–440K`): Solo vs Mode 02 PEER

| Context | Solo TTFT / Decode | Mode 02 PEER TTFT / Decode | NIAH (Solo / PEER) |
| --- | --- | --- | :---: |
| `120K` | `10.723s` / `197.8 t/s` | `11.174s` / **`219.7 t/s`** | `PASS / PASS` |
| `256K` | `26.220s` / `175.2 t/s` | `26.271s` / **`190.6 t/s`** | `PASS / PASS` |
| `440K` | `51.863s` / `122.3 t/s` | `71.154s` / **`157.7 t/s`** (`+28.9%`) | `PASS / PASS` |

## 5. Mode 03 (30B Dense Split `768K`, With Mode 08 CPU Evacuation)

| Card | Idle VRAM | Peak VRAM (15,773-tok Prefill) | Free Headroom | Key Speeds |
| --- | ---: | ---: | ---: | --- |
| Primary (`sm_120`, layers `0–18`, DFlash-2, vision) | `10,632 MiB` | `10,638 MiB` | `1,143 MiB` | `pp4096 828 t/s`, `pp65536 686 t/s` |
| RTX 3060 (`sm_86`, layers `19–51`) | `10,957 MiB` | `10,973 MiB` | `955 MiB` | `tg struct 158 t/s`, `T=1 26.8 t/s` |

## 6. Mode 06 (SDXL Plan A) VRAM Budget

- `Animagine XL 4.0 Opt` (`bfloat16` + VAE tiling/slicing): `~8.5 GiB` idle / `~10.0 GiB` peak.
- Optional `EmbeddingGemma 2`: `~0.65 GiB`.
- Total: `~9.15 GiB` idle / `~10.6 GiB` peak (`~1.5 GiB` safety margin on `12,288 MiB`).

## 7. Host-Measured Non-LLM 4-Service + Qwen3-TTS 1.7B BF16 (`Combo S2`, `[Measured]`)

| Service | Model / Precision | Measured Resident VRAM |
| --- | --- | ---: |
| `sub3060-qwen3-tts` | `Qwen3-TTS-12Hz-1.7B-CustomVoice` (`bfloat16`, `sdpa`) | `4,232 MiB` |
| `sub3060-stt` | `whisper.cpp` CUDA | `888 MiB` |
| `sub3060-embed` | `embeddinggemma-2-Q8_0.gguf` | `760 MiB` |
| `sub3060-rerank` | `mMARCO` ONNX CUDA (`FP16`) | `350 MiB` |
| **Total (`S2`)** | **4 services live simultaneously on RTX 3060** | **`6,230 MiB`** (`1,998 MiB` excl. Qwen3-TTS) |

## 8. `gpu-unlock` RTX 3060 Tensor Core Results (`[Measured]` & `[Reference]`)

### 8A. Host-Measured Unlocked Run (`RTX 3060 sm_86`, `N=4096`, `[Measured]`)

Measured live on the dual-GPU host (`gpu_unlock` kernel module loaded, `10,997 / 12,288 MiB` resident, `915 MiB` free, `DynamicPowerManagement=3`, power-limited host — active CUDA workload kept the card out of RTD3 sleep):

| Precision Mode | Measured Throughput | Latency (`ms/iter`) | Ratio vs `FP32` | Verdict |
| --- | ---: | ---: | ---: | :---: |
| `BF16` Tensor (`FP32` accum) | **`44.77 TFLOPS`** | `3.070 ms` | **`6.46x`** | **`UNLOCKED`** |
| `FP16` Tensor (`FP32` accum) | **`43.49 TFLOPS`** | `3.160 ms` | **`6.28x`** | **`UNLOCKED`** |
| `TF32` Tensor (`FP32` accum) | **`21.93 TFLOPS`** | `6.268 ms` | `3.16x` | **`UNLOCKED`** |
| `FP32` CUDA Control (non-Tensor) | `6.93 TFLOPS` | `19.827 ms` | `1.00x` | Control |

### 8B. Upstream Before / After Reference (`[Reference]`)

Upstream [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock) (`GPL-2.0-only`, not bundled) community reference measurements for RTX 3060 12GB (`FP32` accumulation):

| Metric | Stock / Half-Rate | Unlocked / Full-Rate | Relative Gain |
| --- | ---: | ---: | ---: |
| `BF16` / `FP16` Tensor GEMM (`FP32` accum) | `~23.7–27.0 TFLOPS` | `~44.4–51.0 TFLOPS` | **`+85%–87%`** |
| `TF32` Tensor GEMM (`FP32` accum) | `~11.9–12.0 TFLOPS` | `~21.8 TFLOPS` | **`+82%–83%`** |
| `FP32` CUDA Control (non-Tensor) | `~8.4–8.7 TFLOPS` | `~8.7 TFLOPS` | `~0%` (unchanged) |

Verify your own card locally with:

```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID python3 scripts/bench_3060_tensor_unlock.py --device 0 --size 4096
```
