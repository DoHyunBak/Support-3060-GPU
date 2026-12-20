# Mode 04: Unpatched `llama.cpp` CUDA Layer Split (RTX 3060)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

When running standard GGUF models without custom `basalt` patches, compile `llama.cpp` with **`-DCMAKE_CUDA_ARCHITECTURES="86;120a"`** so both Ampere (`sm_86`) and Blackwell (`sm_120a`) kernels exist in the binary.

## 1. Two Verified Split Profiles

| Profile | File | Tensor Split | Verified Context & KV | Notes |
| --- | --- | :---: | --- | --- |
| **04A Symmetric** | [compose.llama-split-symmetric.yml](compose.llama-split-symmetric.yml) | `9,9` | `256K q4_0` or `128K q8_0 + mmproj` | DFlash-2 (`--spec-type draft-dflash --spec-draft-n-max 15`); `448K` OOM on both `q8_0` and `q4_0` |
| **04B Asymmetric** | [compose.llama-split-asymmetric.yml](compose.llama-split-asymmetric.yml) | `36,64` (`--fit off`) | `131,072` (`q4_0`) | Leaves ~`1.5 GiB` room for `EmbeddingGemma 2` (`~22.5 GiB` usable dual VRAM) |

## 2. Offline Docker Build Trap (`libcuda.so.1`)

When building `llama.cpp` CUDA offline inside a container without a driver mounted (`--network none`), point the linker at the CUDA toolkit stub library (`/usr/local/cuda/lib64/stubs/libcuda.so`) and symlink `libcuda.so.1` inside the build stage only (never ship stub libraries in runtime containers). Always pin `CUDA_DEVICE_ORDER=PCI_BUS_ID` so container GPU `0` and `1` match your `--tensor-split` ratio.

```bash
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-symmetric.yml up -d
# or asymmetric:
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-asymmetric.yml up -d
```
