#!/usr/bin/env bash
# PuM MAJ-error Monte Carlo launcher.
#   ./run.sh                      # run_mc.py 세팅 전부, 64 workers -> result/<날짜>.csv
#   ./run.sh --settings add8,gemv4k --models count
#   ./run.sh --counts-only        # 세팅별 MAJ 개수만 출력
#   ./run.sh --help
# THREADS 환경변수로 worker 수를 바꿀 수 있다 (기본 64).
set -euo pipefail
cd "$(dirname "$0")"

# 각 worker는 단일 스레드 numpy로 동작 (64 프로세스 x BLAS 스레드 과다 방지)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONUNBUFFERED=1
# 큰 numpy 배열의 mmap/munmap 반복(page fault) 방지
export MALLOC_MMAP_THRESHOLD_=67108864 MALLOC_TRIM_THRESHOLD_=1073741824

mkdir -p result
exec python3 run_mc.py --threads "${THREADS:-64}" "$@"
