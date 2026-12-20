# Mode 07: Dedicated Fast 4B Worker LLM (RTX 3060 — Optional / Legacy)

**Language:** English | [한국어](GUIDE.ko.md) | [日本語](GUIDE.ja.md)

Pin **`Qwen3-4B-Instruct-2507-Q4_K_M.gguf`** (`-np 2 -c 32768 -fa on -ctk q8_0 -ctv q8_0`, port `18991`, `~4 GiB` VRAM) to the RTX 3060 to offload lightweight routing, title generation, and compaction tasks from a slow single-slot primary LLM.

## 1. When to Use It vs When to Retire It

- **Keep Mode 07** when your primary GPU runs a slow, single-slot dense LLM and you want instant parallel routing/summaries without interrupting generation.
- **Retire Mode 07** once you move to [Mode 02](../02-basalt-moe-peer/GUIDE.md) (`basalt` 5-slot PEER): sharing the RTX 3060 with `Qwen4-35B-A3B` delivers **35B-class quality at `228–338 tok/s` aggregate across 5 slots**, freeing both host RAM and 3060 VRAM previously tied up by the 4B worker.

```bash
docker compose --env-file docker/.env -f modes/07-fast-4b-worker-llm/compose.worker-4b-3060.yml up -d
```
