#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 DoHyunBak (Support-3060-GPU)
# Safe readiness check for dual-GPU hosts: never prints raw GPU UUIDs or private paths.
set -euo pipefail

echo "=== [1/3] Host tool check ==="
for tool in docker nvidia-smi python3; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo " - [ok] $tool available"
  else
    echo " - [missing] $tool is required" >&2
    exit 1
  fi
done

echo "=== [2/3] GPU env var presence (values hidden) ==="
if [ -n "${GPU_PRIMARY:-}" ]; then
  echo " - [ok] GPU_PRIMARY is set (hidden)"
else
  echo " - [note] GPU_PRIMARY is not set (required for Modes 02, 03, 04)"
fi
if [ -n "${GPU_3060:-}" ]; then
  echo " - [ok] GPU_3060 is set (hidden)"
else
  echo " - [note] GPU_3060 is not set (required for Modes 01, 02, 03, 04, 05, 06, 07)"
fi

echo "=== [3/3] VRAM headroom & mode recommendation (numeric index only) ==="
nvidia-smi --query-gpu=index,name,memory.total,memory.free --format=csv,noheader,nounits | while IFS=',' read -r idx name total free; do
  idx="${idx// /}"
  free="${free// /}"
  total="${total// /}"
  name="$(printf '%s' "$name" | sed 's/^ *//; s/ *$//')"
  echo " - GPU ${idx}: ${name} (total=${total} MiB, free=${free} MiB)"
  if [ "$free" -ge 11000 ]; then
    echo "   -> fits: Mode 01+02, Mode 03 (768K w/ Mode 08), Mode 04, Mode 05, Mode 06 (Plan A), Mode 07"
  elif [ "$free" -ge 8500 ]; then
    echo "   -> fits: Mode 01+02 (check peer-reserve), Mode 05, Mode 07 (free more for Mode 03/06)"
  elif [ "$free" -ge 3000 ]; then
    echo "   -> fits: Mode 01 Aux AI Hub (~2.6 GiB) or Mode 08 CPU Evacuation"
  else
    echo "   -> tight VRAM: prefer Mode 08 CPU Evacuation (0 MiB)"
  fi
done
echo "[done] Readiness check complete (no UUIDs printed)"
