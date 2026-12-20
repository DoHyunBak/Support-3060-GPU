#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 DoHyunBak (Support-3060-GPU)
"""Zero-dependency VRAM combinatorics planner for non-LLM RTX 3060 12GB stacks.

Enumerates and validates full-stack combinations across 6 non-LLM roles:
  embed, rerank, stt, tts, vision_ocr, image_gen

Distinguishes host-measured MiB figures (`measured`) from upstream/community
estimates (`estimated`), and tracks both realistic serialized-burst peak
(`sum(idle) + max(peak - idle)`) and worst-case simultaneous peak (`sum(peak)`).

Usage:
    python3 scripts/vram_combo_planner.py --list-models
    python3 scripts/vram_combo_planner.py --list-presets
    python3 scripts/vram_combo_planner.py --enumerate --require-roles embed,rerank,stt,tts --format markdown
    python3 scripts/vram_combo_planner.py --check embed_gemma2_q8,rerank_mmarco_fp16,stt_whisper_small_q8,tts_qwen3_1_7b_bf16
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from itertools import product
import json
import sys
from typing import Any

PHYSICAL_VRAM_MIB = 12288
DEFAULT_MARGIN_MIB = 1024
COMFORTABLE_MARGIN_MIB = 2048

ROLE_ORDER: tuple[str, ...] = ("embed", "rerank", "stt", "tts", "vision_ocr", "image_gen")


@dataclass(frozen=True)
class SubModel:
    id: str
    name: str
    role: str
    precision: str
    is_original_precision: bool
    idle_mib: int
    peak_mib: int
    port_group: int
    unlock_gain: str
    provenance: str
    notes: str


SUB_MODELS: tuple[SubModel, ...] = (
    # Embedding (port 18993)
    SubModel("embed_gemma2_q8", "EmbeddingGemma 2 Q8_0", "embed", "q8_0", False, 760, 900, 18993, "Low", "measured", "GGUF Q8_0 via llama-server"),
    SubModel("embed_gemma2_fp16", "EmbeddingGemma 2 FP16", "embed", "original_fp16", True, 1050, 1250, 18993, "Medium", "estimated", "Unquantized original FP16 weights"),
    SubModel("embed_e5_onnx", "multilingual-e5-base ONNX", "embed", "onnx_fp16", False, 950, 1200, 18993, "Medium", "estimated", "ONNX Runtime CUDA, capped mem limit"),
    SubModel("embed_bge_m3_fp16", "BAAI/bge-m3 FP16", "embed", "original_fp16", True, 1650, 1950, 18993, "High", "estimated", "Dense + sparse + multi-vector retrieval"),
    # Reranker (port 18996)
    SubModel("rerank_mmarco_fp16", "mMARCO mMiniLMv2 ONNX FP16", "rerank", "onnx_fp16", True, 350, 500, 18996, "Medium", "measured", "Host-measured CUDA ONNX (~4.9-6.0ms)"),
    SubModel("rerank_bge_v2_m3_fp16", "BAAI/bge-reranker-v2-m3 FP16", "rerank", "original_fp16", True, 1550, 1850, 18996, "High", "estimated", "Original FP16 cross-encoder"),
    # STT (port 18994)
    SubModel("stt_whisper_small_q8", "Whisper small Q8_0", "stt", "q8_0", False, 888, 1050, 18994, "Low", "measured", "whisper.cpp CUDA host measurement"),
    SubModel("stt_whisper_turbo_q5", "Whisper large-v3-turbo Q5_0", "stt", "q5_0", False, 1400, 1700, 18994, "Low", "estimated", "whisper.cpp balanced Korean accuracy"),
    SubModel("stt_whisper_turbo_fp16", "Whisper large-v3-turbo FP16", "stt", "original_fp16", True, 2300, 2650, 18994, "High", "estimated", "Original FP16 encoder, strong unlock gain"),
    SubModel("stt_whisper_large_v3_fp16", "Whisper large-v3 FP16", "stt", "original_fp16", True, 3800, 4250, 18994, "High", "estimated", "Full original FP16 + translation support"),
    # TTS (port 18995; dual-TTS remaps second engine to 18997)
    SubModel("tts_supertonic3_cuda", "Supertonic 3 ONNX CUDA", "tts", "onnx_fp16", False, 600, 950, 18995, "Low", "measured", "Fast low-latency everyday narration"),
    SubModel("tts_qwen3_0_6b_bf16", "Qwen3-TTS 0.6B CustomVoice BF16", "tts", "original_bf16", True, 2100, 2500, 18995, "Medium", "estimated", "Compact original BF16 speech"),
    SubModel("tts_qwen3_1_7b_bf16", "Qwen3-TTS 1.7B CustomVoice BF16", "tts", "original_bf16", True, 4232, 4850, 18995, "High", "measured", "Host-measured BF16 SDPA Korean studio TTS"),
    # Vision / OCR / Diarization / Upscale (port 18999)
    SubModel("vis_silero_vad_diar_fp16", "Silero VAD + Diarization FP16", "vision_ocr", "original_fp16", True, 1100, 1350, 18999, "Medium", "estimated", "Speaker diarization + timestamped VAD"),
    SubModel("vis_siglip_so400m_fp16", "SigLIP SO400M FP16", "vision_ocr", "original_fp16", True, 1500, 1850, 18999, "High", "estimated", "Multimodal image-text embedding encoder"),
    SubModel("vis_ocr_layout_fp16", "Document OCR + Layout FP16", "vision_ocr", "original_fp16", True, 2100, 2600, 18999, "High", "estimated", "PDF table/layout extraction pipeline"),
    SubModel("vis_florence2_large_fp16", "Florence-2 Large FP16", "vision_ocr", "original_fp16", True, 2200, 2650, 18999, "High", "estimated", "Captioning, grounding, and dense OCR"),
    SubModel("vis_waifu2x_tiled_fp16", "waifu2x / nunif Tiled FP16", "vision_ocr", "original_fp16", True, 850, 1300, 18999, "Medium", "estimated", "2x tiled illustration upscaler"),
    # Image Gen (port 18998)
    SubModel("img_sdxl_bf16_full", "SDXL / Animagine XL 4.0 Opt BF16 (Full)", "image_gen", "original_bf16", True, 8704, 10240, 18998, "High", "measured", "VAE tiling/slicing + bf16 no-upcast"),
    SubModel("img_sdxl_bf16_offload", "SDXL BF16 (model_cpu_offload)", "image_gen", "original_bf16", True, 5400, 7200, 18998, "High", "estimated", "Do not call .to('cuda') before offload"),
    SubModel("img_sdxl_bf16_ipadapter", "SDXL BF16 + IP-Adapter + ControlNet", "image_gen", "original_bf16", True, 10000, 11300, 18998, "High", "estimated", "Solo studio mode with Mode 08 CPU aux"),
    SubModel("img_flux_offload", "FLUX.1 NF4 (CPU Offload)", "image_gen", "quantized_nf4", False, 9500, 11200, 18998, "Medium", "estimated", "Quantized DiT fallback on 12 GB card"),
)

MODELS_BY_ID: dict[str, SubModel] = {m.id: m for m in SUB_MODELS}

PRESETS: dict[str, dict[str, Any]] = {
    "S1": {
        "name": "Lightweight 4-Service Hub",
        "models": ("embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_small_q8", "tts_supertonic3_cuda"),
        "compose": "modes/01-aux-ai-hub/compose.aux-3060-gpu.yml",
        "note": "Daily driver leaving ~9.5 GiB for Mode 02 PEER coexistence.",
    },
    "S2": {
        "name": "High-Quality Voice + RAG (Measured)",
        "models": ("embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_small_q8", "tts_qwen3_1_7b_bf16"),
        "compose": "modes/09-non-llm-fullstack-presets/compose.s2-voice-rag-hq.yml",
        "note": "Host-measured 6,230 MiB idle total (Qwen3-TTS 1.7B BF16 + Whisper + Embed + Rerank).",
    },
    "S3": {
        "name": "Original-Precision FP16/BF16 All-in-One",
        "models": ("embed_bge_m3_fp16", "rerank_bge_v2_m3_fp16", "stt_whisper_turbo_fp16", "tts_qwen3_1_7b_bf16"),
        "compose": "modes/09-non-llm-fullstack-presets/compose.s3-original-fp16-rag-voice.yml",
        "note": "Maximizes gpu-unlock Tensor Core gains with zero weight quantization.",
    },
    "S4": {
        "name": "Dual-TTS Studio (Fast + HQ)",
        "models": ("embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_turbo_q5", "tts_supertonic3_cuda", "tts_qwen3_1_7b_bf16"),
        "compose": "modes/09-non-llm-fullstack-presets/compose.s4-dual-tts-studio.yml",
        "allow_dual_tts": True,
        "note": "Remaps Qwen3-TTS 1.7B BF16 to loopback port 18997 while Supertonic 3 stays on 18995.",
    },
    "S5": {
        "name": "Enterprise RAG + Document OCR + HQ Voice",
        "models": ("embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_small_q8", "tts_qwen3_1_7b_bf16", "vis_ocr_layout_fp16"),
        "compose": "compose from S2 + OCR container (port 18999)",
        "note": "Adds PDF/table OCR extraction alongside Korean HQ TTS and hybrid RAG.",
    },
    "S6": {
        "name": "Multimodal RAG + Captioning + Voice",
        "models": ("embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_small_q8", "tts_supertonic3_cuda", "vis_siglip_so400m_fp16", "vis_florence2_large_fp16"),
        "compose": "compose from Mode 01 + SigLIP (18999) + Florence-2 (alt port)",
        "note": "Heavy multimodal indexing stack; serialize Florence-2 and SigLIP bursts.",
    },
    "S7": {
        "name": "Meeting & Podcast Studio",
        "models": ("stt_whisper_large_v3_fp16", "vis_silero_vad_diar_fp16", "tts_qwen3_1_7b_bf16", "embed_gemma2_q8", "rerank_mmarco_fp16"),
        "compose": "compose from S2 + Whisper large-v3 FP16 + VAD/diarization (18999)",
        "note": "Full-precision transcription, speaker separation, narration, and searchable RAG.",
    },
    "S8": {
        "name": "Image Gen Plan A + Text RAG Core",
        "models": ("img_sdxl_bf16_full", "embed_gemma2_q8", "rerank_mmarco_fp16"),
        "compose": "modes/06-sdxl-image-gen/compose.sdxl-3060.yml + Mode 01 embed/rerank",
        "note": "Full resident SDXL BF16 with ~1.5 GiB headroom (STT/TTS evacuated to CPU).",
    },
    "S9": {
        "name": "Image Gen (CPU Offload) + Full 4-Service Aux",
        "models": ("img_sdxl_bf16_offload", "embed_gemma2_q8", "rerank_mmarco_fp16", "stt_whisper_small_q8", "tts_supertonic3_cuda"),
        "compose": "modes/09-non-llm-fullstack-presets/compose.s9-sdxl-offload-plus-aux.yml",
        "note": "Keeps all 4 Aux services live on GPU while SDXL runs via enable_model_cpu_offload().",
    },
    "S10": {
        "name": "Solo Max-Quality Image Production Studio",
        "models": ("img_sdxl_bf16_ipadapter",),
        "compose": "modes/06-sdxl-image-gen/compose.sdxl-3060.yml + modes/08-cpu-aux-evacuation/compose.aux-cpu-evacuate.yml",
        "note": "Hands 100% of RTX 3060 VRAM to SDXL BF16 + IP-Adapter + ControlNet.",
    },
}


def evaluate_combo(
    models: tuple[SubModel, ...],
    *,
    budget_mib: int = PHYSICAL_VRAM_MIB,
    min_margin_mib: int = DEFAULT_MARGIN_MIB,
    allow_dual_tts: bool = False,
) -> dict[str, Any]:
    """Compute idle, serialized-burst peak, simultaneous peak, margins, and port conflicts."""
    idle_mib = sum(m.idle_mib for m in models)
    burst_delta = max((m.peak_mib - m.idle_mib for m in models), default=0)
    peak_mib = idle_mib + burst_delta
    simultaneous_peak_mib = sum(m.peak_mib for m in models)
    margin_mib = budget_mib - peak_mib
    simultaneous_margin_mib = budget_mib - simultaneous_peak_mib

    port_counts: dict[int, int] = {}
    role_counts: dict[str, int] = {}
    for m in models:
        port_counts[m.port_group] = port_counts.get(m.port_group, 0) + 1
        role_counts[m.role] = role_counts.get(m.role, 0) + 1

    conflicts: list[str] = []
    for port, cnt in sorted(port_counts.items()):
        if cnt > 1:
            if allow_dual_tts and port == 18995 and cnt == 2:
                continue
            conflicts.append(f"port_{port}_x{cnt}")

    if conflicts:
        status = "PORT_CONFLICT"
    elif margin_mib >= COMFORTABLE_MARGIN_MIB:
        status = "COMFORTABLE"
    elif margin_mib >= min_margin_mib:
        status = "TIGHT"
    else:
        status = "OOM"

    orig_count = sum(1 for m in models if m.is_original_precision)
    meas_count = sum(1 for m in models if m.provenance == "measured")
    if not models:
        prov = "empty"
    elif meas_count == len(models):
        prov = "measured"
    elif meas_count == 0:
        prov = "estimated"
    else:
        prov = "mixed"

    return {
        "model_ids": [m.id for m in models],
        "roles": sorted(role_counts.keys()),
        "idle_mib": idle_mib,
        "peak_mib": peak_mib,
        "simultaneous_peak_mib": simultaneous_peak_mib,
        "margin_mib": margin_mib,
        "simultaneous_margin_mib": simultaneous_margin_mib,
        "status": status,
        "conflicts": conflicts,
        "original_precision_count": orig_count,
        "model_count": len(models),
        "provenance": prov,
    }


def _enumerate_combos(args: argparse.Namespace) -> dict[str, Any]:
    required = {r.strip() for r in args.require_roles.split(",") if r.strip()}
    unknown_roles = required - set(ROLE_ORDER)
    if unknown_roles:
        raise ValueError(f"Unknown role(s): {', '.join(sorted(unknown_roles))}")

    role_options: list[list[tuple[SubModel, ...]]] = []
    for role in ROLE_ORDER:
        if role == "image_gen" and not args.with_image and role not in required:
            role_options.append([()])
            continue
        candidates = [
            m for m in SUB_MODELS
            if m.role == role and (not args.original_only or m.is_original_precision)
        ]
        opts: list[tuple[SubModel, ...]] = []
        if role not in required:
            opts.append(())
        for m in candidates:
            opts.append((m,))
        if role == "tts" and args.allow_dual_tts:
            fast = MODELS_BY_ID["tts_supertonic3_cuda"]
            hq = MODELS_BY_ID["tts_qwen3_1_7b_bf16"]
            if (not args.original_only) or (fast.is_original_precision and hq.is_original_precision):
                opts.append((fast, hq))
        role_options.append(opts)

    total = 0
    comfortable = 0
    tight = 0
    oom = 0
    feasible: list[dict[str, Any]] = []

    for choice_tuple in product(*role_options):
        selected = tuple(m for group in choice_tuple for m in group)
        if not selected:
            continue
        total += 1
        res = evaluate_combo(
            selected,
            budget_mib=args.budget_mib,
            min_margin_mib=args.min_margin_mib,
            allow_dual_tts=args.allow_dual_tts,
        )
        if res["status"] == "COMFORTABLE":
            comfortable += 1
            feasible.append(res)
        elif res["status"] == "TIGHT":
            tight += 1
            feasible.append(res)
        else:
            oom += 1

    feasible.sort(
        key=lambda r: (
            -r["original_precision_count"],
            -r["model_count"],
            -r["margin_mib"],
            r["peak_mib"],
        )
    )

    return {
        "budget_mib": args.budget_mib,
        "min_margin_mib": args.min_margin_mib,
        "original_only": args.original_only,
        "with_image": args.with_image,
        "allow_dual_tts": args.allow_dual_tts,
        "required_roles": sorted(required),
        "summary": {
            "total_evaluated": total,
            "feasible": comfortable + tight,
            "comfortable": comfortable,
            "tight": tight,
            "oom": oom,
        },
        "top_combinations": feasible[: max(1, args.limit)],
    }


def _print_models(fmt: str) -> None:
    if fmt == "json":
        print(json.dumps([asdict(m) for m in SUB_MODELS], indent=2))
        return
    print(f"{'ID':<28} {'Role':<12} {'Prec':<14} {'Idle':>6} {'Peak':>6} {'Port':>6} {'Prov':<10} {'Gain':<6}")
    print("-" * 96)
    for m in SUB_MODELS:
        print(
            f"{m.id:<28} {m.role:<12} {m.precision:<14} {m.idle_mib:>6} {m.peak_mib:>6} "
            f"{m.port_group:>6} {m.provenance:<10} {m.unlock_gain:<6}"
        )


def _print_presets(fmt: str, budget_mib: int, min_margin_mib: int) -> None:
    rows: list[dict[str, Any]] = []
    for pid, spec in PRESETS.items():
        models = tuple(MODELS_BY_ID[mid] for mid in spec["models"])
        ev = evaluate_combo(
            models,
            budget_mib=budget_mib,
            min_margin_mib=min_margin_mib,
            allow_dual_tts=bool(spec.get("allow_dual_tts", False)),
        )
        rows.append({"preset": pid, "name": spec["name"], "compose": spec["compose"], "note": spec["note"], **ev})

    if fmt == "json":
        print(json.dumps(rows, indent=2))
        return
    print(f"{'Preset':<6} {'Name':<40} {'Idle':>6} {'Peak':>6} {'Margin':>7} {'Status':<12} {'Prov':<9}")
    print("-" * 94)
    for r in rows:
        print(
            f"{r['preset']:<6} {r['name']:<40} {r['idle_mib']:>6} {r['peak_mib']:>6} "
            f"{r['margin_mib']:>7} {r['status']:<12} {r['provenance']:<9}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RTX 3060 12GB non-LLM VRAM combinatorics planner.")
    parser.add_argument("--list-models", action="store_true", help="List all non-LLM sub-model building blocks")
    parser.add_argument("--list-presets", action="store_true", help="Evaluate and print presets S1-S10")
    parser.add_argument("--enumerate", action="store_true", help="Enumerate role combinations against VRAM budget")
    parser.add_argument("--check", default="", help="Comma-separated model IDs to validate")
    parser.add_argument("--budget-mib", type=int, default=PHYSICAL_VRAM_MIB, help="Total GPU VRAM budget in MiB")
    parser.add_argument("--min-margin-mib", type=int, default=DEFAULT_MARGIN_MIB, help="Minimum free VRAM margin")
    parser.add_argument("--require-roles", default="", help="Comma-separated roles that must be present")
    parser.add_argument("--original-only", action="store_true", help="Keep only original FP16/BF16 precision models")
    parser.add_argument("--with-image", action="store_true", help="Include image_gen role in --enumerate")
    parser.add_argument("--allow-dual-tts", action="store_true", help="Allow Supertonic 3 + Qwen3-TTS 1.7B together")
    parser.add_argument("--limit", type=int, default=25, help="Max top combinations printed by --enumerate")
    parser.add_argument("--format", choices=("table", "markdown", "json"), default="table", help="Output format")
    args = parser.parse_args(argv)

    if args.list_models:
        _print_models(args.format)
        return 0

    if args.list_presets:
        _print_presets(args.format, args.budget_mib, args.min_margin_mib)
        return 0

    if args.check:
        ids = [tok.strip() for tok in args.check.split(",") if tok.strip()]
        missing = [mid for mid in ids if mid not in MODELS_BY_ID]
        if missing:
            print(f"[error] Unknown model ID(s): {', '.join(missing)}", file=sys.stderr)
            return 2
        models = tuple(MODELS_BY_ID[mid] for mid in ids)
        res = evaluate_combo(
            models,
            budget_mib=args.budget_mib,
            min_margin_mib=args.min_margin_mib,
            allow_dual_tts=args.allow_dual_tts,
        )
        if args.format == "json":
            print(json.dumps(res, indent=2))
        else:
            print(
                f"Status: {res['status']} | Idle: {res['idle_mib']} MiB | Peak: {res['peak_mib']} MiB "
                f"(SimPeak: {res['simultaneous_peak_mib']} MiB) | Margin: {res['margin_mib']} MiB | "
                f"OrigPrec: {res['original_precision_count']}/{res['model_count']} | Prov: {res['provenance']}"
            )
            if res["conflicts"]:
                print(f"Conflicts: {', '.join(res['conflicts'])}")
        return 0 if res["status"] in ("COMFORTABLE", "TIGHT") else 1

    if args.enumerate:
        try:
            out = _enumerate_combos(args)
        except ValueError as exc:
            print(f"[error] {exc}", file=sys.stderr)
            return 2
        if args.format == "json":
            print(json.dumps(out, indent=2))
        elif args.format == "markdown":
            s = out["summary"]
            print(
                f"Evaluated: **{s['total_evaluated']}** | Feasible: **{s['feasible']}** "
                f"(Comfortable: {s['comfortable']}, Tight: {s['tight']}) | OOM/Conflict: **{s['oom']}**\n"
            )
            print("| # | Status | Idle MiB | Peak MiB | Margin MiB | Orig/Cnt | Prov | Models |")
            print("| ---: | --- | ---: | ---: | ---: | :---: | --- | --- |")
            for idx, row in enumerate(out["top_combinations"], 1):
                print(
                    f"| {idx} | {row['status']} | {row['idle_mib']} | {row['peak_mib']} | "
                    f"{row['margin_mib']} | {row['original_precision_count']}/{row['model_count']} | "
                    f"{row['provenance']} | `{', '.join(row['model_ids'])}` |"
                )
        else:
            s = out["summary"]
            print(
                f"Budget: {out['budget_mib']} MiB | MinMargin: {out['min_margin_mib']} MiB | "
                f"Evaluated: {s['total_evaluated']} | Feasible: {s['feasible']} "
                f"(COMFORTABLE={s['comfortable']}, TIGHT={s['tight']}) | OOM={s['oom']}"
            )
            print("-" * 100)
            for idx, row in enumerate(out["top_combinations"], 1):
                print(
                    f"{idx:>2}. [{row['status']:<11}] idle={row['idle_mib']:>5} peak={row['peak_mib']:>5} "
                    f"margin={row['margin_mib']:>5} orig={row['original_precision_count']}/{row['model_count']} "
                    f"({row['provenance']}) -> {', '.join(row['model_ids'])}"
                )
        return 0

    _print_presets(args.format, args.budget_mib, args.min_margin_mib)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
