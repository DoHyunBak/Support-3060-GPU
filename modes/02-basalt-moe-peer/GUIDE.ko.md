# 모드 02: 듀얼 GPU `basalt` MoE Expert-Tier PEER (RTX 3060)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

RTX 3060의 여유 VRAM 약 **`7.5–8.0 GiB`**를 `Qwen4-35B-A3B NVFP4`(`32.02 GiB` MoE)의 **Expert-Tier PEER 캐시**로 투입하면서 모드 01 보조 AI 4종을 같은 카드에 함께 살려 두는 구성입니다(합계 `9,906–10,417 / 12,288 MiB`, 보조 오류 `0`).

## 1. 핵심 설정값

하드닝된 기본 Basalt Compose 파일 위에 [compose.basalt-peer-overlay.yml](compose.basalt-peer-overlay.yml)을 오버레이로 겹쳐 실행합니다.

| 항목 | 권장값 | 이유 |
| --- | --- | --- |
| `CUDA_DEVICE_ORDER` | `PCI_BUS_ID` | 컨테이너 `GPU 0 = 메인`, `GPU 1 = RTX 3060` 고정 |
| `gpu-mode` | `"peer"` | 활성 MoE 전문가를 3060(`sm_86`)에 캐싱 |
| `kv` / `max-context` | `"int8"` / `524288` | 최대 5슬롯 공유 `512K` KV 풀 |
| `peer-reserve-mib` | `2048` | 모드 01 보조 AI 4종 공간 보존 |
| `ram-reserve-mib` | `6144` | `30.6–32 GiB` 호스트 OOM 방지 |
| `vram-reserve-mib` | `384` | 메인 카드 안전 여유 |
| `resident-experts` / `ple-io` | `true` / `"direct"` | 페이지 캐시 팽창 없이 고속 유지 |

## 2. 실측 향상 폭 (Solo 대비)

- **3슬롯 콜드 합산 디코드:** `232.9 tok/s` 대 `147.1 tok/s` (**`+58.3%`**)
- **5슬롯 웜 합산 디코드 (`16K`):** **`338.1 tok/s`** (`135/135` 요청, NIAH `100%`)
- **단일 스트림 `440K` 장문:** `157.7 tok/s` 대 `122.3 tok/s` (**`+28.9%`**)
- **주의:** 32 GB RAM 기준 동시 활성 KV 합계를 **`~400K` 이하**로 유지하세요.

전체 표: [RTX3060_SUB_GPU_BENCHMARKS.ko.md](../../benchmarks/RTX3060_SUB_GPU_BENCHMARKS.ko.md).
