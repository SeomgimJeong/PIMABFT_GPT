#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1
mode="${1:-full}"
if (($#)); then shift; fi
case "$mode" in
  full|pilot|validate) exec python3 run_campaign.py --mode "$mode" "$@" ;;
  report) exec python3 reporting.py "$@" ;;
  selftest) python3 plan.py; exec python3 reporting.py --selftest ;;
  *) echo "Usage: ./run.sh [full|pilot|validate] [--workers 8] [--wall-seconds 21600] [--output NEW_RUN_DIR]" >&2
     echo "       ./run.sh report --run RUN_DIR [--output DIR] [--no-plots]" >&2
     echo "       ./run.sh selftest" >&2; exit 2 ;;
esac
