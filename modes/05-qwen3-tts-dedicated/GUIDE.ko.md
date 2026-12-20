# 모드 05: Qwen3-TTS 1.7B 전용 음성 서버 (RTX 3060)

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

메인 GPU가 LLM 단독(Solo)으로 동작하는 동안 RTX 3060(`127.0.0.1:18995`)에 **`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`** (`bfloat16`, `sdpa`)를 전용으로 올려 고음질 한국어·다국어 음성 합성을 수행합니다.

## 1. 핵심 설정 ([compose.qwen3-tts-3060.yml](compose.qwen3-tts-3060.yml))

- `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128`: PyTorch 메모리 단편화를 억제합니다.
- VRAM이 빡빡하면 `QWEN_TTS_MODEL`을 `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`로 낮출 수 있습니다.
- `read_only: true` 환경에서 PyTorch/numba/matplotlib JIT 로딩이 깨지지 않도록 `tmpfs`는 `nosuid,nodev`만 두고 `noexec`는 제외했습니다.
- **상호배타:** 기동 전 모드 02(`basalt` PEER)와 모드 01의 Supertonic 3(동일 포트 `18995`)을 먼저 중지하세요.

```bash
docker compose --env-file docker/.env -f modes/05-qwen3-tts-dedicated/compose.qwen3-tts-3060.yml up -d
```

Embed·STT·Rerank와 Qwen3-TTS 1.7B BF16을 한 번에 띄우는 구성은 [모드 09 (`S2`/`S3`/`S4`)](../09-non-llm-fullstack-presets/GUIDE.ko.md)와 [03-gpu-unlock-original-precision.md](../../docs/ko/03-gpu-unlock-original-precision.md)를 확인하세요.
