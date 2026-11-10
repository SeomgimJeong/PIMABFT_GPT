#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
if [[ "${1:-full}" == validate ]]; then
  shift
  if [[ " $* " != *" --data "* ]]; then
    python3 -B prepare_data.py
  fi
  exec python3 -B validate.py --actual "$@"
fi
exec python3 -B campaign.py "$@"
