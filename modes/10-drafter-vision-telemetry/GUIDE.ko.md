# 모드 10: 전용 드래프터(`DFlash-2` / `DSpark`) · `mmproj` 비전 분리 · ONNX 상한 캡 · 읽기 전용 텔레메트리

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

RTX 3060 12GB(`CUDA1`)에서 **`~0.64–1.8 GiB`**만 써서 메인 GPU를 본체 LLM에 100% 비워 두고, 나머지 **`~9–10+ GiB`** 여유는 모드 01 보조 AI 허브와 공유하는 경량 실전 기법 4종을 묶은 구성입니다.

## 1. 3060 전용 투기적 디코딩 드래프터 오프로드 (`--spec-draft-device CUDA1`)

PCIe x4로 본체 레이어를 쪼개지 않고, 메인 GPU(`CUDA0`)는 `--split-mode none` 단독 모드로 두면서 **드래프터 모델만 RTX 3060(`CUDA1`)에 올리는 패턴**입니다.

- **`DFlash-2` (`compose.3060-drafter-dflash2.yml`):** `--spec-type draft-dflash2 --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 7 --spec-draft-n-ubatch 64` (드래프트 KV `q4_0`).
- **`DSpark` MTP 오버레이 (`compose.3060-drafter-dspark-overlay.yml`):** `--spec-type draft-dspark --spec-draft-device CUDA1 -ngld 99 --spec-draft-n-max 3 --spec-draft-n-ubatch 64`.

```bash
# 메인 LLM은 CUDA0 단독, DFlash-2 드래프터만 RTX 3060(CUDA1)에 배치
docker compose --env-file docker/.env -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml up -d

# 드래프터를 DSpark(MTP)로 전환
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dspark-overlay.yml up -d
```

듀얼 GPU 전체 레이어 분할은 [모드 04](../04-llama-cpp-layer-split/GUIDE.ko.md)를 참고하세요.

## 2. 비전 프로젝터(`mmproj`) 단독 3060 고정 (`MTMD_BACKEND_DEVICE=CUDA1`)

이미지 입력용 `mmproj`(`~0.64 GiB`)만 RTX 3060에 고정해 메인 GPU 컨텍스트 VRAM을 전혀 깎지 않습니다.

```bash
docker compose --env-file docker/.env \
  -f modes/10-drafter-vision-telemetry/compose.3060-drafter-dflash2.yml \
  -f modes/10-drafter-vision-telemetry/compose.3060-mmproj-vision-overlay.yml up -d
```

[docker/.env.example](../../docker/.env.example)의 `LLAMA_ARG_MMPROJ=/models/mmproj.gguf`, `MTMD_BACKEND_DEVICE=${MMPROJ_DEVICE:-CUDA1}` 값을 맞춰 사용합니다.

## 3. ONNX Runtime `gpu_mem_limit` 상한 캡 및 3060 무중단 보존 가드

- **선점 방지 캡:** Supertonic 3 TTS·mMARCO 리랭커 등 ONNX Runtime `CUDAExecutionProvider` 세션이 남은 3060 VRAM을 통째로 선점하지 못하게 **`ORT_GPU_MEM_LIMIT_MIB=1024`**(`1024 * 1024 * 1024` 바이트)와 `arena_extend_strategy: "kSameAsRequested"`를 함께 지정합니다.
- **메인 LLM 교체 시 3060 보존 검증:** 메인 GPU 모델을 교체하기 전후에 3060 상시 컨테이너의 ID·실행 상태·VRAM 사용량을 스냅샷으로 비교해, 변경이 감지되면 즉시 중단·롤백합니다.

## 4. 읽기 전용 GPU 텔레메트리 (`NVIDIA_DRIVER_CAPABILITIES=utility`)

[compose.telemetry-utility-overlay.yml](compose.telemetry-utility-overlay.yml)을 관제·에이전트 컨테이너에 겹치면 `compute` 권한 없이 VRAM·온도·사용률(NVML/`nvidia-smi`)만 최소 권한으로 읽을 수 있습니다.

전체 공존·상호배타 규칙은 [00-gpu-pinning-and-vram-budget.md](../../docs/ko/00-gpu-pinning-and-vram-budget.md)와 [01-mode-switching-matrix.md](../../docs/ko/01-mode-switching-matrix.md)를 확인하세요.
