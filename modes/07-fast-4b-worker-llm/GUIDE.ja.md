# モード 07: 高速 4B ワーカー LLM 専用 (RTX 3060・任意/旧構成)

**言語:** [English](GUIDE.md) | [한국어](GUIDE.ko.md) | 日本語

RTX 3060 に **`Qwen3-4B-Instruct-2507-Q4_K_M.gguf`**（`-np 2 -c 32768 -fa on -ctk q8_0 -ctv q8_0`, ポート `18991`, 約 `4 GiB` VRAM）を置き、ルーティングや要約を主 GPU から逃がす構成です。

## 1. 残すべき条件と退役理由

- **維持:** 主 GPU が遅い単一スロット Dense モデルで、生成を止めずに軽量処理を行いたい場合。
- **退役推奨:** [モード 02](../02-basalt-moe-peer/GUIDE.ja.md)（`basalt` 5スロット PEER）なら `35B` 品質のまま 5スロット合計 `228–338 t/s` が得られるため、4B ワーカーを止める方が RAM/VRAM 効率に優れます。

```bash
docker compose --env-file docker/.env -f modes/07-fast-4b-worker-llm/compose.worker-4b-3060.yml up -d
```
