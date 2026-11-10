#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
case "${1:-full}" in
  queue) shift; exec python3 -B queue_after_g8.py install "$@" ;;
  queue-status) shift; exec python3 -B queue_after_g8.py status "$@" ;;
  status) exec python3 -B campaign.py "$@" ;;
  *) exec python3 -B campaign.py "$@" ;;
esac
