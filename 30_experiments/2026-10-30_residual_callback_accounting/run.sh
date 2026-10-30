#!/usr/bin/env bash
set -euo pipefail
campaign_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
# At most the Python driver and one blocked-on/serial child: <1.5 GiB
# combined address space, below this proposal's 2 GiB aggregate RAM cap.
ulimit -v 786432
if [[ "${1:-}" == "validate" ]]; then
    shift
    exec timeout --signal=TERM --kill-after=5s 300s python3 "$campaign_dir/validate.py" "$@"
fi
timeout --signal=TERM --kill-after=5s 900s python3 "$campaign_dir/analyze.py" "$@"
exec timeout --signal=TERM --kill-after=5s 60s python3 "$campaign_dir/report.py" "$@"
