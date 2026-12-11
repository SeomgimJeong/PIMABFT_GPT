#!/usr/bin/env bash
# EXP-20261211-01 launcher: gates G0-G3 -> sweep (G4, S2+G5, S3, S4, GEMV) -> report.
#   ./run.sh                 # full run, 64 workers
#   ./run.sh --resume        # continue after an interruption (cached chunks are reused)
#   THREADS=32 ./run.sh
# Summary results -> ../results/ ; raw chunk log and metadata -> 30_experiments/runs/<this>/ (git-ignored).
set -euo pipefail
cd "$(dirname "$0")"

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONUNBUFFERED=1
export MALLOC_MMAP_THRESHOLD_=67108864 MALLOC_TRIM_THRESHOLD_=1073741824

THREADS="${THREADS:-64}"
RUN_DIR="../../runs/2026-12-11_pum_abft_gL_sweep"
RES_DIR="../results"
mkdir -p "$RUN_DIR" "$RES_DIR"

if [[ " $* " != *" --resume "* ]]; then
  rm -f "$RUN_DIR/validation_selftest.csv"
  set +e
  python3 selftest.py --threads "$THREADS" --out "$RUN_DIR/validation_selftest.csv" 2>&1 | tee "$RUN_DIR/selftest.log"
  st=${PIPESTATUS[0]}
  set -e
  if [[ $st -ne 0 ]]; then
    echo "[run.sh] gate G0-G3 failed; stopping" >&2
    python3 report.py --run-dir "$RUN_DIR" --results "$RES_DIR" || true
    exit 1
  fi
fi
python3 sweep.py --threads "$THREADS" --run-dir "$RUN_DIR" --results "$RES_DIR" "$@" 2>&1 | tee -a "$RUN_DIR/sweep.log"
python3 report.py --run-dir "$RUN_DIR" --results "$RES_DIR"
