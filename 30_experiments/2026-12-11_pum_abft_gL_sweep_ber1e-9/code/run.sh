#!/usr/bin/env bash
# Low-BER extension of EXP-20261211-01: gates G0-G3 -> sweep (G4, S0 unprotected,
# S2+G5, S3, S4, GEMV; p_MAJ 1e-9..1e-4) -> report -> P_out vs BER figure.
#   ./run.sh                 # full run, 64 workers
#   ./run.sh --resume        # continue after an interruption (cached chunks are reused)
#   THREADS=32 ./run.sh
#   SEED_CACHE= ./run.sh     # do not reuse EXP-20261211-01 chunks (compute everything)
# Chunks of streams shared with EXP-20261211-01 (same seed and code) are taken from
# its chunks.jsonl after re-computing a random sample and requiring identical results.
# Summary results -> ../results/ ; raw chunk log and metadata -> 30_experiments/runs/<this>/ (git-ignored).
set -euo pipefail
cd "$(dirname "$0")"

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONUNBUFFERED=1
export MALLOC_MMAP_THRESHOLD_=67108864 MALLOC_TRIM_THRESHOLD_=1073741824

THREADS="${THREADS:-64}"
RUN_DIR="../../runs/2026-12-11_pum_abft_gL_sweep_ber1e-9"
RES_DIR="../results"
SEED_CACHE="${SEED_CACHE-../../runs/2026-12-11_pum_abft_gL_sweep/chunks.jsonl}"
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
SC=()
if [[ -n "$SEED_CACHE" && -f "$SEED_CACHE" ]]; then SC=(--seed-cache "$SEED_CACHE"); fi
python3 sweep.py --threads "$THREADS" --run-dir "$RUN_DIR" --results "$RES_DIR" "${SC[@]}" "$@" 2>&1 | tee -a "$RUN_DIR/sweep.log"
python3 report.py --run-dir "$RUN_DIR" --results "$RES_DIR"
python3 plot_ber.py --results "$RES_DIR"
