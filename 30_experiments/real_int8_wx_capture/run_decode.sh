#!/usr/bin/env bash
set -euo pipefail
cd /workspace
export PATH=/opt/wx_env/bin:$PATH
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec /opt/wx_env/bin/python scripts/run_decode_pipeline.py "$@"
