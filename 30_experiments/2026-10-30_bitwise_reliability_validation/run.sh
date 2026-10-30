#!/usr/bin/env bash
set -euo pipefail
mode="${1:-validate}"
if [[ "$mode" != "validate" && "$mode" != "full" ]]; then
  echo 'Usage: bash run.sh [validate|full]' >&2
  exit 2
fi
campaign_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
run_dir="$campaign_dir/runs/$(date -u +%Y%m%dT%H%M%S)_$$"
mkdir -p "$run_dir"
for part in sweep quality audit circuit; do
  cp -r "$campaign_dir/$part" "$run_dir/$part"
done
export OPENBLAS_NUM_THREADS=2
export OMP_NUM_THREADS=2
cd "$run_dir/circuit"
python prepare_solvers.py > prepare.log
g++ -std=c++20 -O3 -Wall -Wextra -Werror simulator.cpp -o simulator
g++ -std=c++20 -O1 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all simulator.cpp -o simulator_ubsan
./simulator_ubsan solvers.txt selftest > selftest.json
python - <<'PY'
from validate_and_run import independent_checks
independent_checks()
PY
g++ -std=c++20 -O3 -Wall -Wextra -Werror adaptive_simulator.cpp -o adaptive_simulator
g++ -std=c++20 -O1 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all adaptive_simulator.cpp -o adaptive_ubsan
./adaptive_ubsan selftest > adaptive_selftest.json
if [[ "$mode" == "full" ]]; then
  python validate_and_run.py > run.log
  ./simulator solvers.txt run 256 256 4 QEC_UNIFORM 32 99812026 0.001 > stress_p1e-3.csv
  python run_adaptive.py > adaptive_run.log
  cd "$run_dir"
  python sweep/sweep.py > sweep/run.log
  python quality/run_quality.py > quality/run.log
  python audit/guarantee_audit.py > audit/run.log
fi
printf 'Completed %s in %s\n' "$mode" "$run_dir"
