# Mode 08: Zero-VRAM CPU Aux Evacuation

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Evacuate all 4 auxiliary services (Embedding, STT, TTS, Rerank) to CPU (**`0 MiB` GPU VRAM**) with `CUDA_VISIBLE_DEVICES=""` whenever [Mode 03](../03-dense-30b-split/GUIDE.md) (`768K` 30B Dense Split) or [Mode 06](../06-sdxl-image-gen/GUIDE.md) (SDXL) needs all `12,288 MiB` of the RTX 3060.

## 1. CPU Flag Checklist ([compose.aux-cpu-evacuate.yml](compose.aux-cpu-evacuate.yml))

| Service | Key CPU Overrides | Loopback Port |
| --- | --- | ---: |
| `aux-embed-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-ngl 0 -fa off -t 6` | `18993` |
| `aux-stt-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-t 6 -l auto -nf` | `18994` |
| `aux-tts-cpu` | `CUDA_VISIBLE_DEVICES=""`, `TTS_DEVICE=cpu`, `OMP_NUM_THREADS=4`, `ORT_INTRA_OP_NUM_THREADS=4` | `18995` |
| `aux-rerank-cpu` | `CUDA_VISIBLE_DEVICES=""`, `RERANK_DEVICE=cpu`, `RERANK_THREADS=4`, `OMP_NUM_THREADS=4` | `18996` |

```bash
docker compose --env-file docker/.env -f modes/08-cpu-aux-evacuation/compose.aux-cpu-evacuate.yml up -d
```
