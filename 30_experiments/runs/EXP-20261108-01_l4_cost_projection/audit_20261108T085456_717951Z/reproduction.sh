#!/usr/bin/env bash
set -euo pipefail
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 30_experiments/2026-11-08_l4_cost_projection/audit.py --verify 30_experiments/runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z
# To rerun the read-only audit into a new unique directory:
# python3 30_experiments/2026-11-08_l4_cost_projection/audit.py
