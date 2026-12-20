# Support-3060-GPU

**언어:** [English](README.md) | 한국어 | [일본어 (JA)](README.ja.md)

**RTX 3060 12GB (`sm_86`)**를 서브 GPU로 **한계까지 알차게 써먹는 8가지 실전 운용 모드**를 모두 정리한 공개 저장소입니다. 가성비 좋은 12GB 서브 카드를 놀리지 않고, 메인 GPU(예: RTX 5070 12GB `sm_120`)와 조합해 **중형 30B~35B 모델, 5슬롯 병렬 추론, RAG/음성 보조 AI, 고품질 TTS, SDXL 이미지 생성**까지 안정적으로 돌리는 설정과 실측 벤치마크를 그대로 담았습니다.

## 8가지 RTX 3060 서브 활용 모드

| 번호 | 모드 | 3060 VRAM 사용 | 핵심 역할 및 실측 수치 | 가이드 |
| :---: | --- | ---: | --- | --- |
| 01 | **보조 AI 허브 상시 배치** | `~1.7–2.59 GiB` | Embedding(`6.5–7.1ms`), STT, Supertonic 3 TTS, Reranker(`4.9–6.0ms`) | [GUIDE.ko.md](modes/01-aux-ai-hub/GUIDE.ko.md) |
| 02 | **Basalt MoE PEER 캐시** | `~7.5–8.0 GiB` | 35B MoE 5슬롯 병렬: 3슬롯 콜드 **`+58.3%`**, 5슬롯 웜 **`338.1 t/s`**, `135/135` NIAH | [GUIDE.ko.md](modes/02-basalt-moe-peer/GUIDE.ko.md) |
| 03 | **30B Dense 혼합 레이어 분할** | **`10,957 MiB`** | `sm_120 + sm_86` `768K`, RAM 오프로드 `0 B`, `pp4096 828 t/s`, `tg struct 158 t/s` | [GUIDE.ko.md](modes/03-dense-30b-split/GUIDE.ko.md) |
| 04 | **llama.cpp 순정 레이어 분할** | 가변 (`9,9` / `36,64`) | 패치 없는 GGUF `256K q4_0` 또는 `128K q8_0 + mmproj` (DFlash-2 포함) | [GUIDE.ko.md](modes/04-llama-cpp-layer-split/GUIDE.ko.md) |
| 05 | **Qwen3-TTS 1.7B 전용** | 전용 점유 | 한국어·다국어 BF16 고음질 TTS (메인 GPU Solo 수업 모드 조합) | [GUIDE.ko.md](modes/05-qwen3-tts-dedicated/GUIDE.ko.md) |
| 06 | **SDXL / Animagine XL 4.0 전용** | `~8.5–10.6 GiB` | Plan A (`Embed` 병행 시에도 `~1.5 GiB` 여유), NVMe 컴파일 캐시 분리 | [GUIDE.ko.md](modes/06-sdxl-image-gen/GUIDE.ko.md) |
| 07 | **고속 4B 워커 LLM (선택·구형)** | `~4 GiB` | 단일 슬롯 메인 LLM 보조용 라우팅/요약(모드 02 전환 시 퇴역 권장) | [GUIDE.ko.md](modes/07-fast-4b-worker-llm/GUIDE.ko.md) |
| 08 | **CPU 무VRAM 대피 모드** | **`0 MiB`** | 보조 4종을 전부 CPU로 빼서 3060 12GB 전체를 모드 03·06에 양보 | [GUIDE.ko.md](modes/08-cpu-aux-evacuation/GUIDE.ko.md) |

## 핵심 설계 문서 및 벤치마크

- [00. GPU UUID 고정과 VRAM 예산 설계](docs/ko/00-gpu-pinning-and-vram-budget.md)
- [01. 모드 전환·상호배타 매트릭스](docs/ko/01-mode-switching-matrix.md)
- [02. 실전 삽질 교훈과 퇴역 기록](docs/ko/02-lessons-and-retirements.md)
- [RTX 3060 서브 GPU 실측 벤치마크 총정리](benchmarks/RTX3060_SUB_GPU_BENCHMARKS.ko.md)
- `scripts/check_3060_readiness.sh` — UUID를 노출하지 않고 여유 VRAM별 추천 모드를 진단하는 스크립트
- `scripts/audit_public_sanitization.py` — 공개 푸시 전 개인정보·시크릿·Git 이력 점검 스캐너

## 빠른 시작

1. `docker/.env.example`을 `docker/.env`로 복사해 `GPU_PRIMARY`, `GPU_3060` UUID와 `MODELS_DIR` 경로를 채웁니다.
2. 현재 여유 VRAM과 권장 모드를 점검합니다(UUID 출력 없음):
   ```bash
   bash scripts/check_3060_readiness.sh
   ```
3. 원하는 모드의 Compose 파일을 실행합니다. 예: 모드 01 상시 보조 AI 허브:
   ```bash
   docker compose --env-file docker/.env -f modes/01-aux-ai-hub/compose.aux-3060-gpu.yml up -d
   ```

연관 저장소: [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU) (모드 03 커스텀 Ampere BF16 MMA 패처 및 CUDA 13 빌더).

## 라이선스 및 고지

[MIT 라이선스](LICENSE)로 배포됩니다. 제3자 엔진·모델 고지 및 가중치 비재배포 원칙은 [NOTICE.md](NOTICE.md)를 확인해 주세요.
