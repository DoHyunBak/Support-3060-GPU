# 03. `gpu-unlock`과 원본 정밀도 최대 활용 가이드 (RTX 3060 `sm_86`)

**언어:** [English](../03-gpu-unlock-original-precision.md) | 한국어 | [일본어 (JA)](../ja/03-gpu-unlock-original-precision.md)

> **라이선스 및 범위 안내:** `Support-3060-GPU`는 MIT 라이선스로 배포되며, [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock) (`GPL-2.0-only`)의 코드·커널 모듈·스크립트를 **전혀 포함하거나 재배포하지 않습니다.** 이 문서는 공개 업스트림 동작 원리, 듀얼 GPU 주의사항, 그리고 자체 작성한 MIT 검증 도구([`scripts/bench_3060_tensor_unlock.py`](../../scripts/bench_3060_tensor_unlock.py)) 사용법만 안내합니다.

## 1. 소비자용 RTX 3060 텐서 코어가 절반 속도로 묶여 있는 이유

NVIDIA는 소비자용 GeForce Ampere 카드(RTX 3060 12GB `GA106`/LHR 및 `GA104` 계열)에서 **FP32 누적(`FP32 accumulate`)** 기반의 `FP16`, `BF16`, `TF32` 텐서 코어 행렬 연산 처리량을 절반 수준으로 제한합니다. 같은 실리콘을 쓰는 워크스테이션 제품은 제한 없이 전체 속도로 동작합니다.

업스트림 [`Zagitta/gpu-unlock`](https://github.com/Zagitta/gpu-unlock) (Linux 커널 모듈, `GPL-2.0-only`)은 NVIDIA 공식 드라이버가 장치에 붙기 **이전** 부팅 초기(`initramfs`) 단계에서 속도 선택 상태를 조정하고 리셋을 수행합니다. VBIOS 플래싱이나 NVIDIA 드라이버 바이너리 변조는 하지 않습니다.

## 2. 양자화 열화 없이 원본 `BF16` / `FP16` 모델 돌리기

언록으로 텐서 코어 처리량을 **`~23.7–27.0` -> `~44.4–51.0 TFLOPS`** (`[참고치]`, **`+85%~87%`**)로 끌어올리면, 12 GB 서브 카드에서도 무리하게 `Q4`/`Q5`로 줄이지 않고 **원본 비양자화(`BF16`/`FP16`) 가중치**를 실사용 속도로 운용할 수 있습니다.

| 작업 유형 | 주 병목 | `gpu-unlock` 효과 | 출처 구분 |
| --- | --- | --- | --- |
| 순수 `BF16` / `FP16` GEMM (`FP32` 누적) | 텐서 코어 연산 | **`~23.7–27.0 -> ~44.4–51.0 TFLOPS`** (`+85%~87%`) | `[참고치]` |
| 순수 `TF32` GEMM (`FP32` 누적) | 텐서 코어 연산 | **`~11.9–12.0 -> ~21.8 TFLOPS`** (`+82%~83%`) | `[참고치]` |
| 순수 `FP32` CUDA 대조군 (비텐서) | CUDA 코어 | 변화 없음 (`~8.4–8.7 TFLOPS`) | `[참고치]` |
| SDXL / Animagine XL 4.0 Opt (`BF16`) | 텐서 코어 연산 | 샘플링 속도 **`+30% ~ +55%`** 향상 | `[참고치]` |
| LoRA / 전체 파인튜닝 (`BF16`/`FP16`) | 텐서 코어 연산 | 학습 시간 **`+25% ~ +50%`** 단축 | `[참고치]` |
| 배치 임베딩 (`BGE-M3` / `EmbeddingGemma 2` `FP16`) | 병렬 행렬곱 | 대량 색인·프리필 체감 가속 | `[참고치]` |
| LLM 프리필 (`BF16`/`FP16`) · 모드 03 BF16 MMA 검증 | 텐서 코어 연산 | 밀집 프리필 구간 **`+25% ~ +55%`** 기대 | `[참고치]` |
| Whisper `large-v3-turbo` / `large-v3` `FP16` | 인코더 행렬곱 | 긴 오디오 인코더 단계 완만한 가속 | `[참고치]` |
| `Qwen3-TTS 1.7B BF16` | 프리필 + 소배치 디코드 | 프롬프트 인코딩 단축(단문 전체 시간 차이는 제한적) | `[참고치]` |
| **`T=1` LLM 디코드 (`360 GB/s` GDDR6)** | **VRAM 대역폭** | **거의 변화 없음** (메모리 대역폭 병목) | `[물리·참고]` |
| **순수 `INT4` / `INT8` 양자화 추론** | **대역폭 / 정수 경로** | **거의 변화 없음** | `[참고치]` |

LLM을 제외한 12 GB 원본 정밀도 풀세팅 조합은 [04. 비LLM 12GB 서브 모델 풀세팅 경우의 수 총정리](04-non-llm-12gb-fullstack-matrix.md)에서 확인할 수 있습니다.

## 3. 듀얼 GPU 호스트 설정과 주의사항 (`RTX 5070 sm_120 + RTX 3060 sm_86`)

- **아키텍처별 지원 상태 (업스트림 기준):**
  - **Ampere (`RTX 30` 계열, RTX 3060 12GB 포함):** **안정(`Stable`)**.
  - **Turing (`RTX 20`) / Ada (`RTX 40`):** 실험적(`Experimental`).
  - **Blackwell (`RTX 50` 계열, 예: RTX 5070 `sm_120`):** **미지원** — 모듈이 자동으로 건너뛰며(`gpu_unlock.targets=`로 대상 명시 권장) 안전하게 동작합니다.
- **유휴 보조 GPU 언록 유지 (`NVreg_DynamicPowerManagement=0x00`):** 듀얼 GPU 서버에서 보조 RTX 3060이 절전 상태로 들어가면 휘발성 레지스터가 초기화되어 다시 절반 속도로 돌아갈 수 있습니다. 드라이버 옵션에 **`NVreg_DynamicPowerManagement=0x00`**을 넣고 `nvidia-persistenced`를 켜 두세요.
- **DKMS 및 `initramfs` 갱신:** `nvidia.ko` 로드 전에 실행되어야 하므로 커널 업데이트나 DKMS 변경 후 반드시 `initramfs`(`update-initramfs`, `dracut`, `mkinitcpio`)를 재생성해야 합니다.
- **Secure Boot:** 외부 커널 모듈이므로 Secure Boot를 끄거나 로컬 MOK 키로 서명해야 합니다. 커널 오염(`tainted`) 표시가 남는 것은 정상입니다.
- **복구 및 책임 안내:** VBIOS나 드라이버 파일을 건드리지 않으므로 모듈 제거 후 **완전 전원 재부팅(콜드 리부트)**만으로 공장 기본 상태로 돌아옵니다. 호스트 적용 전 업스트림 라이선스·안정성·보증 조건을 반드시 확인하세요.

## 4. 15초 만에 언록 적용 여부 확인하기 (UUID 비노출)

PyTorch CUDA 환경에서 동봉된 MIT 검증 스크립트를 실행합니다(`CUDA_DEVICE_ORDER=PCI_BUS_ID` 지정):

```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID python3 scripts/bench_3060_tensor_unlock.py --device 0 --size 4096
# GPU 없는 환경의 판정 로직 자가 점검:
python3 scripts/bench_3060_tensor_unlock.py --self-test
```

RTX 3060 12GB 기준 **`BF16 / FP32` 비율** 판정표:
- **`~2.8배 ~ 3.2배` (`~23~27 TFLOPS`):** `LOCKED_OR_STOCK` (절반 속도 제한 상태).
- **`~5.1배 ~ 6.5배` (`~44~51 TFLOPS`):** `UNLOCKED` (전체 텐서 코어 속도 활성).
- **`NOT_TARGET_ARCH`:** Blackwell(`RTX 50xx`) 등 비대상 GPU 감지.

**실제 호스트 실측 샘플 (`[실측]`, `RTX 3060 sm_86`, `N=4096`, `10,997 / 12,288 MiB` 상주, 전력 제한 환경):**
- `BF16` 텐서 (`FP32` 누적): **`44.77 TFLOPS`** (`3.070 ms`)
- `FP16` 텐서 (`FP32` 누적): **`43.49 TFLOPS`** (`3.160 ms`)
- `TF32` 텐서 (`FP32` 누적): **`21.93 TFLOPS`** (`6.268 ms`)
- `FP32` CUDA 대조군: `6.93 TFLOPS` (`19.827 ms`)
- 비율 `BF16/FP32`: **`6.46x`** (`FP16/FP32`: **`6.28x`**) -> **`UNLOCKED`**
- 참고: 측정 당시 `DynamicPowerManagement=3`이었으나, 상주 CUDA 워크로드(`10,997 MiB`)가 카드를 깨워 두어 절전 해제가 발생하지 않았습니다. 보조 GPU 프로세스가 완전히 0개가 되는 유휴 환경에서는 `NVreg_DynamicPowerManagement=0x00` 고정을 권장합니다.
