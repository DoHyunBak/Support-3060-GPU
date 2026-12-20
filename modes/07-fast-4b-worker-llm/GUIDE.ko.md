# 모드 07: 고속 4B 워커 LLM 전용 (RTX 3060 — 선택·구형)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

RTX 3060에 **`Qwen3-4B-Instruct-2507-Q4_K_M.gguf`** (`-np 2 -c 32768 -fa on -ctk q8_0 -ctv q8_0`, 포트 `18991`, 약 `4 GiB` VRAM)를 띄워 라우팅, 제목 생성, 컨텍스트 압축을 메인 GPU 밖으로 분리하는 패턴입니다.

## 1. 유지 기준과 퇴역 이유

- **유지 권장:** 메인 GPU가 느린 단일 슬롯 Dense 모델을 돌려 응답을 끊지 않고 경량 병렬 호출을 처리해야 할 때.
- **퇴역 권장:** [모드 02](../02-basalt-moe-peer/GUIDE.ko.md)(`basalt` 5슬롯 PEER)를 쓸 수 있다면 `35B` 본체 품질로 5슬롯 합산 `228–338 t/s`가 나오므로 4B 워커를 끄는 편이 RAM·VRAM 모두 유리합니다.

```bash
docker compose --env-file docker/.env -f modes/07-fast-4b-worker-llm/compose.worker-4b-3060.yml up -d
```
