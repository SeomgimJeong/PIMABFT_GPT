#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 analyze.py
soffice "-env:UserInstallation=file://$PWD/tmp/spreadsheets/lo_profile" --headless --convert-to xlsx \
  --outdir "$PWD/output/spreadsheet" "$PWD/tmp/spreadsheets/PIM_all_results.xlsx"
python3 verify_workbook.py
