# 모드 06: SDXL / Animagine XL 4.0 Opt 전용 (RTX 3060)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

RTX 3060 12GB를 **`Animagine XL 4.0 Opt`**(`bfloat16`, `dpm_karras`, 루프백 포트 `18998`) 전용 이미지 생성 서버로 운용합니다.

## 1. Plan A VRAM 예산 (12 GB 안전 마진)

| 구성 요소 | 유휴 VRAM | 피크 VRAM |
| --- | ---: | ---: |
| Animagine XL 4.0 Opt (`bfloat16` + VAE 타일링/슬라이싱) | `~8.5 GiB` | `~10.0 GiB` |
| 선택 `EmbeddingGemma 2` (`sub3060-embed`) | `~0.65 GiB` | `~0.65 GiB` |
| **합계** | **`~9.15 GiB`** | **`~10.6 GiB`** (`~1.5 GiB` 여유) |

## 2. 안정성·속도 설정 ([compose.sdxl-3060.yml](compose.sdxl-3060.yml))

- `ENABLE_VAE_TILING=1`, `ENABLE_VAE_SLICING=1`, `ENABLE_VAE_BF16_NO_UPCAST=1`: 고해상도 디코드 FP32 스파이크 방지.
- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128`: 반복 생성 시 단편화 억제.
- `UPSCALER_MIN_FREE_VRAM_MB=1536`: 여유 VRAM 부족 시 안전 폴백.
- 대용량 가중치와 결과물은 HDD(`MODELS_DIR`, `OUTPUTS_DIR`)에 두고 `inductor`/`triton` 캐시만 NVMe(`HOT_CACHE_DIR`)에 분리하세요.

```bash
docker compose --env-file docker/.env -f modes/06-sdxl-image-gen/compose.sdxl-3060.yml up -d
```

보조 AI 4종을 GPU에 유지한 채 SDXL(`enable_model_cpu_offload`)을 같이 돌리거나 BF16 샘플링 속도를 높이고 싶다면 [모드 09 (`S9`)](../09-non-llm-fullstack-presets/GUIDE.ko.md), [03-gpu-unlock-original-precision.md](../../docs/ko/03-gpu-unlock-original-precision.md), [04-non-llm-12gb-fullstack-matrix.md](../../docs/ko/04-non-llm-12gb-fullstack-matrix.md)를 참고하세요.
