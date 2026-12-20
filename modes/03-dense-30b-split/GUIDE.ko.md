# 모드 03: 혼합 아키텍처 30B Dense NVFP4 레이어 분할 (RTX 3060 `sm_86`)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

순정 `basalt v0.10.0`은 Blackwell(`sm_120`)과 Ampere(`sm_86`) 혼합 `--gpu-mode split`을 거부합니다. 커스텀 Ampere BF16 `m16n8k16` MMA, 배리어 없는 `T=1` GEMV, 비TMA FlashAttention-2 커널을 적용해 RTX 3060 12GB에 **`Muse Glimmer 1.5 30B NVFP4` 33개 레이어(`19–51`)**를 **`0 B` 호스트 RAM 오프로드**로 적재한 실전 구성입니다.

## 1. `768K` 듀얼 12GB 배치 (`kv=nvfp4`, `kv-pool=full`, `vision=dynamic`)

| 카드 | 담당 레이어·모듈 | 유휴 VRAM | 피크 VRAM (`15,773` 토큰 프리필) | 여유 공간 |
| --- | --- | ---: | ---: | ---: |
| 메인 (`sm_120`) | 레이어 `0–18`, 임베딩, 헤드, DFlash-2, 동적 비전 | `10,632 MiB` | `10,638 MiB` (`+6 MiB`) | `1,143 MiB` |
| **RTX 3060 (`sm_86`)** | **레이어 `19–51`** (Ampere 대체 커널) | **`10,957 MiB`** | **`10,973 MiB`** (`+16 MiB`) | **`955 MiB`** |

## 2. 실측 속도 및 선행 조건

- `pp4096`: `828 t/s`, `pp16384`: `827 t/s`, `pp65536`: `686 t/s`
- `tg struct` (JSON/코드, DFlash-2 수락률 `95%`): **`158 t/s`**
- `T=1` 디코드 (`--spec 0`): **`26.8 t/s`** (초기 스칼라 FMA `13.6 t/s` 대비 2배)
- **선행 조건:** `768K`(`vram-reserve-mib=256`) 기동 전 [모드 08](../08-cpu-aux-evacuation/GUIDE.ko.md)로 보조 AI 4종을 CPU로 대피시키세요.

패치 스크립트, CUDA 13 빌더 Dockerfile, 7가지 근본 원인 분석은 자매 저장소 **[Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU)**에 수록되어 있습니다. Ampere BF16 텐서 코어 프리필·검증 가속은 [03-gpu-unlock-original-precision.md](../../docs/ko/03-gpu-unlock-original-precision.md)를 참고하세요.
