#!/usr/bin/env bash
set -euo pipefail
campaign_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
mode="${1:-full}"
if [[ $# -gt 0 ]]; then shift; fi
case "$mode" in
  full|pilot|validate) exec python3 "$campaign_dir/run_campaign.py" --mode "$mode" "$@" ;;
  report) exec python3 "$campaign_dir/reporting.py" "$@" ;;
  *) printf 'Usage: ./run.sh [full|pilot|validate|report] [options]\n' >&2; exit 2 ;;
esac
