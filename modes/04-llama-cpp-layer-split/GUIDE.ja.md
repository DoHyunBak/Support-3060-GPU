# モード 04: `llama.cpp` 純正 CUDA レイヤー分割 (RTX 3060)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

カスタム `basalt` パッチなしで標準 GGUF モデルを使う場合は、`llama.cpp` を **`-DCMAKE_CUDA_ARCHITECTURES="86;120a"`** でビルドして Ampere（`sm_86`）と Blackwell（`sm_120a`）の両 cubin を収録します。

## 1. 検証済み 2 プロファイル

| プロファイル | ファイル | 比率 | 検証コンテキスト・KV | 備考 |
| --- | --- | :---: | --- | --- |
| **04A 対称分割** | [compose.llama-split-symmetric.yml](compose.llama-split-symmetric.yml) | `9,9` | `256K q4_0` または `128K q8_0 + mmproj` | DFlash-2（`--spec-type draft-dflash --spec-draft-n-max 15`）対応、`448K` は両方 OOM |
| **04B 非対称分割** | [compose.llama-split-asymmetric.yml](compose.llama-split-asymmetric.yml) | `36,64`（`--fit off`） | `131,072`（`q4_0`） | `EmbeddingGemma 2` 共存余白あり（利用可能デュアル VRAM 約 `22.5 GiB`） |

## 2. オフライン Docker ビルドの注意点（`libcuda.so.1`）

ドライバ非マウントの `--network none` ビルドでは `/usr/local/cuda/lib64/stubs/libcuda.so` をビルド時のみリンクし、ランタイムイメージには含めないでください。`CUDA_DEVICE_ORDER=PCI_BUS_ID` の設定で `--tensor-split` の順序を固定できます。

```bash
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-symmetric.yml up -d
# 非対称分割の場合:
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-asymmetric.yml up -d
```
