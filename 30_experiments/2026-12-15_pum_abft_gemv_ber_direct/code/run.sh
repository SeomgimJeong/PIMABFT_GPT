#!/usr/bin/env bash
# build -> self-tests (must all pass) -> sweep (N = 1e7 GEMVs per point) -> report + figures
# Only the failure probability is measured.  SDC=1 ./run.sh also runs the decoder and separates DUE/SDC (slow).
# THREADS=64 ./run.sh      (re-running resumes: finished points are skipped)
set -euo pipefail
if [ "${SDC:-0}" = 1 ]; then export SDC=1; FLAG=--sdc MODE=sdc; else export SDC=0; FLAG= MODE=fail_only; fi
cd "$(dirname "$0")"
RUN=../../runs/2026-12-15_pum_abft_gemv_ber_direct; RES=../results
THREADS=${THREADS:-64}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$RUN" "$RES"
g++ -O3 -march=native -std=c++17 -pthread -o vlmc vlmc.cpp
python3 selftest.py | tee "$RUN/selftest.log"
read -r N CHUNK SEED < <(python3 -c "
import common as cm, os
cm.write_data(); cm.write_config(os.path.join(cm.RUN_DIR, 'config.txt'), cm.all_points())
print(cm.N_TRIALS, 100000, cm.SEED)")
START=$(date -Is)
./vlmc $FLAG "$RUN/config.txt" "$RUN/W.bin" "$RUN/x.bin" "$RUN/points_raw.csv" "$N" "$CHUNK" "$THREADS" "$SEED" | tee "$RUN/sweep.log"
python3 - "$START" "$(date -Is)" "$(hostname)" "$THREADS" "$N" "$CHUNK" "$SEED" "$(git rev-parse HEAD)" "$(sha256sum vlmc.cpp | cut -d' ' -f1)" "$(g++ --version | head -1)" "$MODE" <<'PY'
import json, os, sys
p, k = "../results/run_meta.json", ["start", "end", "host", "threads", "N", "chunk", "seed", "repo_head", "vlmc_cpp_sha256", "compiler", "mode"]
d = json.load(open(p)) if os.path.exists(p) else []
d.append(dict(zip(k, sys.argv[1:])))
json.dump(d, open(p, "w"), indent=1)
PY
python3 report.py
python3 plot_ber.py
echo "RUN COMPLETE $(date -Is)"
