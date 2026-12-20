# 모드 08: 보조 AI 4종 CPU 무VRAM 대피 모드

**언어:** [English](GUIDE.md) | 한국어 | [일본어 (JA)](GUIDE.ja.md)

`CUDA_VISIBLE_DEVICES=""`로 보조 AI 4종을 전부 CPU(**`0 MiB` GPU VRAM**)로 내려 [모드 03](../03-dense-30b-split/GUIDE.ko.md)(`768K` 30B Dense 분할)이나 [모드 06](../06-sdxl-image-gen/GUIDE.ko.md)(SDXL)이 RTX 3060의 `12,288 MiB` 전체를 쓰도록 합니다.

## 1. 서비스별 CPU 옵션 ([compose.aux-cpu-evacuate.yml](compose.aux-cpu-evacuate.yml))

| 서비스 | 주요 CPU 오버라이드 | 루프백 포트 |
| --- | --- | ---: |
| `aux-embed-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-ngl 0 -fa off -t 6` | `18993` |
| `aux-stt-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-t 6 -l auto -nf` | `18994` |
| `aux-tts-cpu` | `CUDA_VISIBLE_DEVICES=""`, `TTS_DEVICE=cpu`, `OMP_NUM_THREADS=4`, `ORT_INTRA_OP_NUM_THREADS=4` | `18995` |
| `aux-rerank-cpu` | `CUDA_VISIBLE_DEVICES=""`, `RERANK_DEVICE=cpu`, `RERANK_THREADS=4`, `OMP_NUM_THREADS=4` | `18996` |

```bash
docker compose --env-file docker/.env -f modes/08-cpu-aux-evacuation/compose.aux-cpu-evacuate.yml up -d
```
