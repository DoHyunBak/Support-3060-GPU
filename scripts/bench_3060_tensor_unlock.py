#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 DoHyunBak (Support-3060-GPU)
"""Measure RTX 3060 Tensor Core GEMM throughput (BF16/FP16/TF32 FP32-accum vs FP32 CUDA).

Helps verify whether an upstream pre-driver unlock (for example `Zagitta/gpu-unlock`,
GPL-2.0-only, installed separately by the user) raised Ampere half-rate Tensor Core
throughput toward full hardware rate. Prints numeric GPU index and model name only;
never prints raw GPU UUIDs.

Usage:
    python3 scripts/bench_3060_tensor_unlock.py --self-test
    CUDA_DEVICE_ORDER=PCI_BUS_ID python3 scripts/bench_3060_tensor_unlock.py --device 0 --size 4096
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time
from typing import Any


def classify_unlock_status(
    bf16_tflops: float,
    fp16_tflops: float,
    fp32_tflops: float,
    gpu_name: str = "",
) -> dict[str, Any]:
    """Classify Tensor Core rate using BF16/FP16 TFLOPS and ratio vs FP32 CUDA control."""
    safe_fp32 = max(fp32_tflops, 1e-6)
    bf16_ratio = bf16_tflops / safe_fp32
    fp16_ratio = fp16_tflops / safe_fp32
    name_low = gpu_name.lower()

    is_blackwell = any(tok in name_low for tok in ("rtx 50", "blackwell", "gb20"))
    is_rtx3060 = "3060" in name_low and "ti" not in name_low

    if is_blackwell:
        verdict = "NOT_TARGET_ARCH"
        note = "Blackwell (sm_120) GPUs are not supported by Ampere/Turing/Ada gpu-unlock methods."
    elif bf16_tflops >= 38.0 or bf16_ratio >= 4.2 or fp16_ratio >= 4.2:
        verdict = "UNLOCKED"
        note = (
            "Full-rate BF16/FP16 Tensor Core throughput detected (FP32 accumulation)."
            if (not gpu_name or is_rtx3060)
            else f"Elevated Tensor Core ratio detected on {gpu_name}; compare against card-specific stock baseline."
        )
    elif 18.0 <= bf16_tflops <= 32.0 and 2.1 <= bf16_ratio <= 3.6:
        verdict = "LOCKED_OR_STOCK"
        note = "Matches typical GeForce half-rate Tensor Core throughput cap (FP32 accumulation)."
    else:
        verdict = "UNKNOWN"
        note = "Throughput sits outside expected RTX 3060 12GB bands; check clocks, power limit, matrix size, or GPU model."

    return {
        "gpu_name": gpu_name or "unspecified",
        "bf16_tflops": round(bf16_tflops, 2),
        "fp16_tflops": round(fp16_tflops, 2),
        "fp32_tflops": round(fp32_tflops, 2),
        "bf16_to_fp32_ratio": round(bf16_ratio, 2),
        "fp16_to_fp32_ratio": round(fp16_ratio, 2),
        "verdict": verdict,
        "note": note,
    }


def _run_self_test() -> int:
    locked = classify_unlock_status(25.2, 24.4, 8.6, gpu_name="NVIDIA GeForce RTX 3060")
    assert locked["verdict"] == "LOCKED_OR_STOCK", locked

    unlocked = classify_unlock_status(48.9, 46.2, 8.7, gpu_name="NVIDIA GeForce RTX 3060")
    assert unlocked["verdict"] == "UNLOCKED", unlocked

    blackwell = classify_unlock_status(55.0, 56.0, 20.0, gpu_name="NVIDIA GeForce RTX 5070")
    assert blackwell["verdict"] == "NOT_TARGET_ARCH", blackwell

    unknown = classify_unlock_status(10.0, 10.2, 8.5, gpu_name="NVIDIA GeForce RTX 3060")
    assert unknown["verdict"] == "UNKNOWN", unknown

    print("[self-test] PASS: locked/unlocked/not_target/unknown classifications verified")
    return 0


def _bench_matmul(
    torch_mod: Any,
    device: Any,
    size: int,
    dtype: Any,
    warmup: int,
    iters: int,
) -> tuple[float, float]:
    a = torch_mod.randn((size, size), device=device, dtype=dtype)
    b = torch_mod.randn((size, size), device=device, dtype=dtype)
    flops = 2.0 * (size ** 3)

    for _ in range(warmup):
        _ = torch_mod.matmul(a, b)
    torch_mod.cuda.synchronize(device)

    t0 = time.perf_counter()
    for _ in range(iters):
        _ = torch_mod.matmul(a, b)
    torch_mod.cuda.synchronize(device)
    elapsed = max(time.perf_counter() - t0, 1e-9)

    ms_per_iter = (elapsed / iters) * 1000.0
    tflops = (flops * iters) / elapsed / 1e12
    del a, b
    return tflops, ms_per_iter


def _run_live(args: argparse.Namespace) -> int:
    os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")
    try:
        import torch  # type: ignore[import-not-found]
    except ImportError:
        print(
            "[error] PyTorch is not installed in this Python environment. "
            "Install CUDA-enabled PyTorch or run inside a PyTorch container.",
            file=sys.stderr,
        )
        return 2

    if not torch.cuda.is_available():
        print(
            "[error] CUDA is not available to PyTorch. Verify NVIDIA driver, "
            "CUDA_VISIBLE_DEVICES, and container GPU passthrough.",
            file=sys.stderr,
        )
        return 2

    count = torch.cuda.device_count()
    if args.device < 0 or args.device >= count:
        print(f"[error] --device {args.device} out of range (visible CUDA devices: {count})", file=sys.stderr)
        return 2

    device = torch.device(f"cuda:{args.device}")
    props = torch.cuda.get_device_properties(device)
    gpu_name = str(props.name)

    prev_tf32 = torch.backends.cuda.matmul.allow_tf32
    prev_fp16_red = torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction
    results: dict[str, dict[str, float]] = {}

    try:
        # Strict FP32 accumulation control for FP16/BF16 Tensor Core checks.
        torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
        torch.backends.cuda.matmul.allow_tf32 = True

        bf16_tflops, bf16_ms = _bench_matmul(torch, device, args.size, torch.bfloat16, args.warmup, args.iters)
        results["bf16_tensor_fp32_accum"] = {"tflops": round(bf16_tflops, 2), "ms": round(bf16_ms, 3)}

        fp16_tflops, fp16_ms = _bench_matmul(torch, device, args.size, torch.float16, args.warmup, args.iters)
        results["fp16_tensor_fp32_accum"] = {"tflops": round(fp16_tflops, 2), "ms": round(fp16_ms, 3)}

        tf32_tflops, tf32_ms = _bench_matmul(torch, device, args.size, torch.float32, args.warmup, args.iters)
        results["tf32_tensor_fp32_accum"] = {"tflops": round(tf32_tflops, 2), "ms": round(tf32_ms, 3)}

        torch.backends.cuda.matmul.allow_tf32 = False
        fp32_tflops, fp32_ms = _bench_matmul(torch, device, args.size, torch.float32, args.warmup, args.iters)
        results["fp32_cuda_control"] = {"tflops": round(fp32_tflops, 2), "ms": round(fp32_ms, 3)}
    finally:
        torch.backends.cuda.matmul.allow_tf32 = prev_tf32
        torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = prev_fp16_red

    summary = classify_unlock_status(bf16_tflops, fp16_tflops, fp32_tflops, gpu_name=gpu_name)
    payload: dict[str, Any] = {
        "device_index": args.device,
        "gpu_name": gpu_name,
        "compute_capability": f"{props.major}.{props.minor}",
        "matrix_size": args.size,
        "warmup": args.warmup,
        "iters": args.iters,
        "measurements": results,
        "classification": summary,
    }

    print(f"Device {args.device}: {gpu_name} (sm_{props.major}{props.minor}, N={args.size})")
    print("-" * 68)
    print(f"{'Mode':<28} {'TFLOPS':>10} {'ms/iter':>12}")
    print("-" * 68)
    for label, row in results.items():
        print(f"{label:<28} {row['tflops']:>10.2f} {row['ms']:>12.3f}")
    print("-" * 68)
    print(
        f"Ratio BF16/FP32: {summary['bf16_to_fp32_ratio']:.2f}x | "
        f"FP16/FP32: {summary['fp16_to_fp32_ratio']:.2f}x"
    )
    print(f"Verdict: {summary['verdict']} - {summary['note']}")

    if args.json:
        out_path = Path(args.json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"[saved] {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify RTX 3060 Tensor Core throughput (BF16/FP16/TF32 FP32-accum vs FP32)."
    )
    parser.add_argument("--self-test", action="store_true", help="Run GPU-free classification self-test")
    parser.add_argument("--device", type=int, default=0, help="Visible CUDA device index (default: 0)")
    parser.add_argument("--size", type=int, default=4096, choices=(2048, 4096, 8192), help="Square GEMM size")
    parser.add_argument("--warmup", type=int, default=10, help="Warmup iterations per precision")
    parser.add_argument("--iters", type=int, default=50, help="Timed iterations per precision")
    parser.add_argument("--json", default="", help="Optional path to save JSON summary")
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()
    return _run_live(args)


if __name__ == "__main__":
    raise SystemExit(main())
