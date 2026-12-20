# モード 08: 補助 AI 4種 CPU ゼロ VRAM 退避モード

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

`CUDA_VISIBLE_DEVICES=""` で補助 AI 4種をすべて CPU（**`0 MiB` GPU VRAM**）へ退避し、[モード 03](../03-dense-30b-split/GUIDE.ja.md)（`768K` 30B Dense 分割）や [モード 06](../06-sdxl-image-gen/GUIDE.ja.md)（SDXL）へ RTX 3060 の `12,288 MiB` 全体を解放します。

## 1. サービス別 CPU 設定（[compose.aux-cpu-evacuate.yml](compose.aux-cpu-evacuate.yml)）

| サービス | 主な CPU 上書き | ループバックポート |
| --- | --- | ---: |
| `aux-embed-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-ngl 0 -fa off -t 6` | `18993` |
| `aux-stt-cpu` | `CUDA_VISIBLE_DEVICES=""`, `-t 6 -l auto -nf` | `18994` |
| `aux-tts-cpu` | `CUDA_VISIBLE_DEVICES=""`, `TTS_DEVICE=cpu`, `OMP_NUM_THREADS=4`, `ORT_INTRA_OP_NUM_THREADS=4` | `18995` |
| `aux-rerank-cpu` | `CUDA_VISIBLE_DEVICES=""`, `RERANK_DEVICE=cpu`, `RERANK_THREADS=4`, `OMP_NUM_THREADS=4` | `18996` |

```bash
docker compose --env-file docker/.env -f modes/08-cpu-aux-evacuation/compose.aux-cpu-evacuate.yml up -d
```
