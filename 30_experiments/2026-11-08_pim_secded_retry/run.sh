#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
case "${1:-help}" in
  validate) shift; exec "${PYTHON:-python3}" smoke.py "$@" ;;
  actual-gate) shift; exec "${PYTHON:-python3}" actual_gate.py "$@" ;;
  full) shift; exec "${PYTHON:-python3}" run.py "$@" ;;
  audit) shift; exec "${PYTHON:-python3}" independent_audit.py "$@" ;;
  *) printf '%s\n' 'Usage: ./run.sh {validate|actual-gate|full|audit} [arguments]'; exit 2 ;;
esac
