# 모드 04: `llama.cpp` 순정 CUDA 레이어 분할 (RTX 3060)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

커스텀 `basalt` 패치 없이 표준 GGUF 모델을 돌릴 때는 `llama.cpp`를 **`-DCMAKE_CUDA_ARCHITECTURES="86;120a"`**로 빌드해 Ampere(`sm_86`)와 Blackwell(`sm_120a`) 큐빈을 함께 내장합니다.

## 1. 검증된 2가지 분할 프로필

| 프로필 | 파일 | 비율 | 검증 컨텍스트 · KV | 비고 |
| --- | --- | :---: | --- | --- |
| **04A 대칭 분할** | [compose.llama-split-symmetric.yml](compose.llama-split-symmetric.yml) | `9,9` | `256K q4_0` 또는 `128K q8_0 + mmproj` | DFlash-2 (`--spec-type draft-dflash --spec-draft-n-max 15`); `448K`는 `q8_0`/`q4_0` 모두 OOM |
| **04B 비대칭 분할** | [compose.llama-split-asymmetric.yml](compose.llama-split-asymmetric.yml) | `36,64` (`--fit off`) | `131,072` (`q4_0`) | `EmbeddingGemma 2` 병행 여유 확보(가용 듀얼 VRAM 약 `22.5 GiB`) |

## 2. 오프라인 Docker 빌드 주의 (`libcuda.so.1`)

드라이버가 마운트되지 않은 `--network none` 빌드 컨테이너에서는 `/usr/local/cuda/lib64/stubs/libcuda.so`를 빌드 단계에서만 링크하세요(런타임 이미지에 스텁 반입 금지). `CUDA_DEVICE_ORDER=PCI_BUS_ID`를 지정해야 `--tensor-split` 비율이 의도한 카드 순서와 정확히 일치합니다.

```bash
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-symmetric.yml up -d
# 또는 비대칭 분할:
docker compose --env-file docker/.env -f modes/04-llama-cpp-layer-split/compose.llama-split-asymmetric.yml up -d
```
