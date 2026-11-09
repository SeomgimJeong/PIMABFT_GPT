#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mode="${1:-validate}"; shift || true
case "$mode" in
  validate) exec python3 -B validation.py "$@" ;;
  gate) exec python3 -B actual_gate.py "$@" ;;
  full) exec python3 -B campaign.py "$@" ;;
  audit) exec python3 -B audit.py "$@" ;;
  *) printf 'usage: ./run.sh {validate|gate|full|audit} [arguments]\n' >&2; exit 2 ;;
esac
