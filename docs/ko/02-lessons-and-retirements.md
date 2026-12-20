# 02. 실전 삽질 교훈과 퇴역 기록

**언어:** [English](../02-lessons-and-retirements.md) | 한국어 | [일본어 (JA)](../ja/02-lessons-and-retirements.md)

## 1. 꼭 기억할 실전 함정 7가지

1. **`btop`의 `Free`와 `Available` 혼동 금지:** `basalt`에서 `resident-experts: true`를 켜면 페이지 캐시 때문에 `Free`가 수백 MiB로 보이지만, 실제 여유는 `Available`(5슬롯 스윕 최소 `6,599 MiB`)로 봐야 합니다.
2. **32 GB RAM의 `512K` KV 풀 동시 상한 (`~400K`):** `200K x 5`처럼 동시 활성 KV가 `512K` 풀을 넘으면 퇴거 절벽이 생겨 합산 속도가 `~12 t/s`로 급락합니다. 동시 활성 합계를 `~400K` 이내로 제한하세요.
3. **30B Dense `sm_120 + sm_86` 분할의 7가지 원인:** 기본 `basalt v0.10.0`은 아키텍처 불일치 차단, TMA 부재, `window_gemm` 점유율 질의 디바이스 착오, DFlash-2 탭 이벤트 누락, 스칼라 FMA 지연(`984.42 ms` -> BF16 MMA `85.82 ms`) 때문에 바로 실패하거나 느려집니다. 자세한 패치는 [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU)에 정리되어 있습니다.
4. **오프라인 `llama.cpp` 빌드 `libcuda.so.1` 스텁:** `--network none` 빌드 컨테이너에는 드라이버가 없으므로 `/usr/local/cuda/lib64/stubs`의 스텁을 빌드 단계에서만 링크하고 런타임 이미지에는 넣지 마세요.
5. **PyTorch 단편화 방지:** 모드 05·06·09에서는 `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128`과 `ENABLE_VAE_BF16_NO_UPCAST=1`이 12 GB 피크 OOM을 막는 핵심입니다.
6. **보조 GPU 유휴 후 `gpu-unlock` 해제:** PCIe 런타임 절전 기능이 켜져 있으면 휘발성 레지스터가 초기화됩니다. `NVreg_DynamicPowerManagement=0x00`을 적용하고 `scripts/bench_3060_tensor_unlock.py`로 상태를 확인하세요([03-gpu-unlock-original-precision.md](03-gpu-unlock-original-precision.md)).
7. **ONNX Runtime CUDA 메모리 선점:** 기본 `CUDAExecutionProvider` 설정은 공유 12 GB 카드의 여유 VRAM을 통째로 선점할 수 있습니다. 반드시 `gpu_mem_limit`(`1024 MiB`)와 `arena_extend_strategy: "kSameAsRequested"`를 함께 지정하세요(모드 10 참조).

## 2. 검증 후 퇴역·보류한 구성

- **ComfyUI (`~52.57 GiB` 디스크 점유):** 용량 부담과 커스텀 노드 공급망·유지보수 비용 때문에 퇴역하고, 모드 06 및 모드 09(`S9`)의 경량 Diffusers 단독 서버로 전환했습니다.

- **모드 07 (4B 워커 LLM):** 단일 슬롯 메인 LLM 시절에는 유효했으나, 모드 02(5슬롯 PEER)가 `35B` 품질로 `228–338 t/s`를 제공하면서 기본 비활성화했습니다.
- **Strata GGUF (`UD-IQ4_XS`) 듀얼 GPU:** `1M` 컨텍스트(`17.9 t/s`)는 통과했지만 `4K~120K` 전 구간에서 Basalt PEER 대비 약 2배 느려(`95.3~109.6` vs `219.0~228.5 t/s`) 퇴역했습니다.
- **Inkling-2-Mini 단독:** 검증 후 현재는 메인 `Qwen4` 및 `Muse` 조합으로 대체되어 선택적 스위칭 후보로만 보류 중입니다.
