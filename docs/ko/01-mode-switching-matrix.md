# 01. 모드 전환 및 상호배타 매트릭스

**언어:** [English](../01-mode-switching-matrix.md) | 한국어 | [일본어 (JA)](../ja/01-mode-switching-matrix.md)

RTX 3060 12GB는 동시에 모든 무거운 서비스를 올릴 수 없으므로, **공존 가능 조합**과 **상호배타 조합**을 명확히 구분해 운용합니다.

| 모드 | 공존 가능 | 먼저 내려야 하는 모드(상호배타) |
| --- | --- | --- |
| **01 보조 AI 허브** | 02 PEER (권장), 04B(Embed만) | 03(`768K`), 05(포트 `18995` 충돌), 06(Plan A 외), 08 |
| **02 Basalt MoE PEER** | 01 보조 AI 허브 (`peer-reserve 2048`) | 03, 04, 05, 06, 07 |
| **03 30B Dense 분할 (`768K`)** | **08 CPU 대피** | 01, 02, 04, 05, 06, 07 |
| **04 llama.cpp 분할** | 04B는 Embed와 공존 가능 | 02, 03, 05, 06, 07 |
| **05 Qwen3-TTS 1.7B** | 메인 GPU Solo LLM | 02 PEER, 01 내 Supertonic 3(`18995`), 03, 04, 06, 07 |
| **06 SDXL 이미지 생성** | 메인 GPU Solo LLM, 08, 선택적으로 Embed만 | 02 PEER, 03, 04, 05, 07 |
| **07 고속 4B 워커 LLM** | 메인 GPU Solo LLM | 02 PEER, 03, 04, 05, 06 |
| **08 CPU 무VRAM 대피** | 03, 06, 05(포트 `18995` TTS만 제외) | 01, 09 (동일 포트 `18993~18996`) |
| **09 비LLM 풀세팅 (`S1`–`S10`)** | 메인 GPU Solo LLM | 01, 02 PEER(`S1` 제외), 03, 04, 05, 06, 07, 08 |
| **10 드래프터·`mmproj`·텔레메트리** | 메인 GPU Solo LLM, 01 보조 AI 허브, 04 llama.cpp 분할 | 02 PEER, 03(`768K`), 06 단독 SDXL |

## 추천 실전 프리셋 4가지

1. **평상시 개발·에이전트 프리셋:** **모드 01 + 모드 02** (`Qwen4-35B-A3B` 5슬롯 `512K` + Embed/STT/TTS/Rerank 상시 가동, 보조 오류 `0`).
2. **초장문·고정밀 코딩 프리셋:** **모드 08 + 모드 03** (`Muse Glimmer 1.5` `768K` NVFP4, RAM 오프로드 `0 B`, `tg struct 158 t/s`).
3. **강의·이미지 제작 프리셋:** 메인 GPU Solo LLM + **모드 05(Qwen3-TTS)** 또는 **모드 06(SDXL Plan A)**.
4. **비LLM 코프로세서 풀세팅 (`gpu-unlock`):** 메인 GPU Solo LLM + **모드 09** (`S2` 고음질 음성+RAG, `S3` 원본 FP16/BF16, `S4` 듀얼 TTS, `S9` SDXL 오프로드+보조 4종). 상세 조합은 [04-non-llm-12gb-fullstack-matrix.md](04-non-llm-12gb-fullstack-matrix.md)를 보세요.
