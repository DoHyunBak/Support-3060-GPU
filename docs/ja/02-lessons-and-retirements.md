# 02. 実践の教訓と退役構成

**言語:** [English](../02-lessons-and-retirements.md) | [한국어](../ko/02-lessons-and-retirements.md) | 日本語

## 1. 必ず覚えておきたい落とし穴 7 選

1. **`btop` の `Free` と `Available` を混同しない:** `basalt` の `resident-experts: true` 有効時はページキャッシュの影響で `Free` が小さく見えますが、実際の余裕は `Available`（5スロット最小 `6,599 MiB`）です。
2. **32 GB RAM での `512K` KV プール上限（`~400K`）:** `200K x 5` のように合計アクティブ KV がプールを超えると退避が発生し、合計速度が `~12 t/s` まで急落します。`~400K` 以内に抑えてください。
3. **30B Dense `sm_120 + sm_86` 分割の 7 つの原因:** 未パッチの `basalt v0.10.0` は異種アーキ拒否、TMA 不在、`window_gemm` occupancy デバイス誤認、DFlash-2 イベント漏れ、スカラー FMA 遅延（`984.42 ms` → BF16 MMA `85.82 ms`）を起こします。詳細は [Basalt-Mixed-GPU](https://github.com/DoHyunBak/Basalt-Mixed-GPU) を参照してください。
4. **オフライン `llama.cpp` ビルド時の `libcuda.so.1` スタブ:** `--network none` 環境では `/usr/local/cuda/lib64/stubs` をビルド時のみリンクし、ランタイムイメージには含めないでください。
5. **PyTorch 断片化対策:** モード 05・06・09 では `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` と `ENABLE_VAE_BF16_NO_UPCAST=1` が 12 GB での OOM 防止に直結します。
6. **待機中のサブ GPU で `gpu-unlock` が戻る問題:** `NVreg_DynamicPowerManagement=0x00` を設定し、`scripts/bench_3060_tensor_unlock.py` で確認してください（[03-gpu-unlock-original-precision.md](03-gpu-unlock-original-precision.md)）。
7. **ONNX Runtime による CUDA メモリ過剰確保:** 既定の `CUDAExecutionProvider` は 12 GB カードの空き VRAM を広く確保する場合があるため、`gpu_mem_limit`（`1024 MiB`）と `arena_extend_strategy: "kSameAsRequested"` を指定してください（モード 10 参照）。

## 2. 検証後に退役・保留した構成

- **ComfyUI（`~52.57 GiB` ディスク使用）:** 容量負担とカスタムノードの保守・サプライチェーン負荷のため退役し、モード 06 およびモード 09（`S9`）の軽量 Diffusers 単体サーバーへ移行しました。

- **モード 07（4B ワーカー LLM）:** 単一スロット主 LLM 時代は有効でしたが、モード 02（5スロット PEER）が `35B` 品質で `228–338 t/s` を出したためデフォルト無効化しました。
- **Strata GGUF（`UD-IQ4_XS`）デュアル GPU:** `1M` コンテキスト（`17.9 t/s`）は通ったものの、`4K–120K` 全域で Basalt PEER より約 2 倍遅く（`95.3–109.6` vs `219.0–228.5 t/s`）退役しました。
- **Inkling-2-Mini 単体:** 現在は `Qwen4` と `Muse` の構成へ置き換わり、任意切替候補として保留しています。
