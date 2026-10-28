#!/usr/bin/env bash
set -euo pipefail
experiment_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
if [[ "${1:-}" == "validate" ]]; then
    shift
    exec python3 "$experiment_dir/run_experiments.py" --stage bringup "$@"
fi
if [[ "${1:-}" == "pilot" || "${1:-}" == "main" ]]; then
    stage="$1"
    shift
    exec python3 "$experiment_dir/run_experiments.py" --stage "$stage" "$@"
fi
exec python3 "$experiment_dir/run_experiments.py" "$@"
