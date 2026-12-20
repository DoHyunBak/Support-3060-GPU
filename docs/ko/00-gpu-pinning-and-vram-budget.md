# 00. GPU UUID 고정과 RTX 3060 12GB VRAM 예산 설계

**언어:** [English](../00-gpu-pinning-and-vram-budget.md) | 한국어 | [일본어 (JA)](../ja/00-gpu-pinning-and-vram-budget.md)

## 1. 숫자 인덱스(`0`, `1`) 하드코딩 금지

듀얼 GPU 환경에서는 드라이버 업데이트, PCIe 슬롯 변경, 부팅 순서 변화만으로 `nvidia-smi`의 `0`번과 `1`번이 뒤바뀔 수 있습니다. 모든 Compose 파일은 다음 두 원칙을 강제합니다.

1. `device_ids`와 `CUDA_VISIBLE_DEVICES`에는 반드시 **UUID 환경변수**(`${GPU_PRIMARY}`, `${GPU_3060}`)만 지정합니다.
2. 멀티 GPU 컨테이너에는 항상 **`CUDA_DEVICE_ORDER=PCI_BUS_ID`**를 설정해 컨테이너 내부 `GPU 0 = 메인`, `GPU 1 = RTX 3060` 순서를 고정합니다.

## 2. RTX 3060 (`12,288 MiB`) 조합별 VRAM 예산표

| 조합 | 내역 | 유휴/피크 VRAM | 남는 여유 |
| --- | --- | ---: | ---: |
| 모드 01 단독 | Embed + STT + Supertonic 3 + Rerank | `~1.7–2.59 GiB` | `~9.5 GiB` |
| 모드 01 + 모드 02 | 보조 AI 4종 + Basalt 5슬롯 PEER (`peer-reserve-mib=2048`) | `9,906–10,417 MiB` | `~1.8–2.3 GiB` |
| 모드 08 + 모드 03 | 보조 AI CPU 대피 + 30B Dense 레이어 `19–51` (`768K`) | `10,957 / 10,973 MiB` | `955 MiB` |
| 모드 06 + Embed (Plan A) | Animagine XL 4.0 Opt (`bf16` + 타일링) + EmbeddingGemma 2 | `~9.15 / ~10.6 GiB` | `~1.5 GiB` |
| 모드 05 단독 | Qwen3-TTS 1.7B BF16 (`sdpa`) | `4,232 / 4,850 MiB` (`[실측]` 유휴) | `~7.4 GiB` |
| 모드 09 (`S2`) | Embed Q8 + Whisper small Q8 + Rerank + Qwen3-TTS 1.7B BF16 | **`6,230 / 6,848 MiB`** (`[실측]` 유휴) | `~5.4 GiB` |
| 모드 09 (`S9`) | SDXL BF16 (`model_cpu_offload`) + 보조 AI 4종 전체 | `7,998 / 9,798 MiB` (`[추정]`) | `~2.5 GiB` |
| 모드 10 단독 | `DFlash-2`/`DSpark` 드래프터 또는 `mmproj` (`CUDA1`) | `~0.64–1.8 GiB` | `~10+ GiB` |
| 모드 07 단독 | Qwen3-4B-Instruct-2507 (`32K`, 2슬롯) | `~4.0 GiB` | `~8.0 GiB` |

## 3. 보안·운영 공통 원칙

- 모든 호스트 포트 공개는 **`127.0.0.1` 루프백 전용**입니다(예시 포트 `18990~18999`).
- 가능한 모든 컨테이너에 `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, 비루트 `user`, `pids_limit`, `ipc: private`, `pull_policy: never`를 적용했습니다.
- JIT 컴파일이 없는 모드(`01`, `04`, `07`, `08`, `10` 및 모드 `09` 내 비JIT 서비스)는 `tmpfs`에 `noexec`까지 적용했고, Triton/Inductor/PyTorch JIT가 필요한 모드(`05`, `06` 및 모드 `09` 내 TTS/SDXL 서비스)는 `nosuid,nodev`를 유지하면서 실행 제한만 해제했습니다.
- ONNX Runtime `CUDAExecutionProvider` 세션은 **`gpu_mem_limit=1024 MiB`**(`kSameAsRequested`)로 상한을 두고, 메인 GPU LLM 교체 전후에는 3060 상시 컨테이너의 ID·상태가 그대로인지 검증합니다.

## 4. 일반 메인보드 PCIe x4 슬롯 현실과 서브 모델 우선 원칙

일반 소비자용 메인보드는 메인 슬롯이 CPU 직결 `x16`, 보조 슬롯이 칩셋 경유 **PCIe x4**로 동작합니다(카드 간 대역폭 제한, P2P·NVLink 부재로 호스트 RAM 경유 전송이 일반적). 이 저장소의 모든 설계는 해당 제약을 기준으로 삼았습니다.

- **RTX 3060에 메인 LLM 가중치 적재(모드 `02`~`04`) — 실험적 시도:** x4 링크 위에서 MoE 전문가나 Dense 레이어를 나누는 구성은 카드 간 전송을 줄이도록 튜닝했으나, 본질적으로 더 큰 모델을 어디까지 돌릴 수 있는지 확인하는 실험적 확장에 가깝습니다.
- **RTX 3060에 독립 서브 모델 배치(모드 `01`, `05`, `06`, `09`, `10`) — 핵심 일상 역할:** 임베딩, mMARCO 리랭커, Whisper STT, Supertonic 3 / Qwen3-TTS, 비전·`mmproj`·OCR, 전용 드래프터, SDXL은 PCIe x4로 작은 HTTP·오디오·프롬프트 데이터만 주고받고 실제 연산은 모두 RTX 3060 내부 `360 GB/s` GDDR6에서 끝납니다. 따라서 일반 x4 메인보드 환경에서는 서브 모델 전담이 가장 안정적이고 효율이 높은 핵심 활용법입니다.
