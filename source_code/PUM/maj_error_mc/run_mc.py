#!/usr/bin/env python3
"""PuM MAJ 오류 Monte Carlo — 실험 옵션 wrapper (top).

이 파일에서 실험 세팅 배열(SETTINGS), MAJ raw 오류 확률 sweep(P_MAJ_SWEEP),
모델, trial 수, 스레드 수를 정하고 시뮬레이션 main(maj_mc.main)을 호출한다.
보통은 ./run.sh 로 실행한다 (64 workers, 결과는 result/<날짜>.csv).
명령행 인자로 일부 옵션을 덮어쓸 수 있다:  ./run.sh --help

세팅 dict 키
-------------
name       짧은 이름 (CSV의 setting 열). 필수, 중복 불가.
kernel     "eltwise" | "dot" | "gemv"
  eltwise: op (pipeDRAM 연산 이름: addition, subtraction, multiplication,
               division, relu, greater, ...; 별칭 add/sub/mul/div),
           bits (연산 정밀도), elements (SIMD 원소 수, 기본 1)
  dot    : K (항 수), bits (곱셈 피연산자 폭, 기본 8)
  gemv   : M (출력 수), K (항 수), bits (기본 8)
  dot/gemv 공통 선택 키:
           reduce   "tree"(기본, pipeDRAM gemm의 MUL→ADD reduction) | "serial"
           acc_bits "exact"(기본, 넘침 없는 최소 폭: tree level l에서 2*bits+l,
                    8비트면 17..28) | 정수(예: 32, 모든 덧셈을 그 폭으로)
           data_bits 입력값 폭 (기본 = bits; 예: bits=32, data_bits=8)
trials     int 또는 {"count": ..., "functional": ...} (포인트당 trial 수 덮어쓰기)
models     ["count"] 처럼 이 세팅에서 돌릴 모델 제한 (선택)
desc       설명 문자열 (선택)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import maj_mc  # noqa: E402

# ---------------------------------------------------------------------------
# 1) MAJ raw 오류 확률 sweep: MAJ(TRA) 결과 비트 하나가 틀릴 확률
# ---------------------------------------------------------------------------
P_MAJ_SWEEP = [1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4]
# 4K GEMV는 위 범위 전체에서 corruption이 ~100%다. 전이 구간을 보려면 예:
# P_MAJ_SWEEP = [1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4]

# ---------------------------------------------------------------------------
# 2) 모델
#    "count"      : MAJ 개수 기반. 모든 MAJ 오류가 그 출력을 깨뜨린다고 가정
#                   (논리 마스킹 없음 = 상한). 커널 corruption = 1-(1-p)^N_MAJ
#    "functional" : pipeDRAM uProgram을 비트 단위로 실제 실행하며 MAJ마다 오류를
#                   주입하고 정답과 비교 (논리 마스킹 포함)
# ---------------------------------------------------------------------------
MODELS = ["count", "functional"]

# ---------------------------------------------------------------------------
# 3) (세팅, 모델, p) 포인트당 trial 수 기본값. 큰 커널은 세팅에서 덮어쓴다.
#    PIMtegrity Fig. 6은 포인트당 10^7 GEMV trial을 사용했다.
# ---------------------------------------------------------------------------
TRIALS = {"count": 10_000_000, "functional": 10_000_000}

THREADS = 64           # run.sh가 --threads 64로 넘긴다
SEED = 20261209

# ---------------------------------------------------------------------------
# 4) 실험 세팅 배열 (이름은 짧게)
# ---------------------------------------------------------------------------
SETTINGS = [
    # --- 단일 연산: SIMD 원소 1개 -------------------------------------------
    dict(name="add8",  kernel="eltwise", op="addition",       bits=8),
    dict(name="add16", kernel="eltwise", op="addition",       bits=16),
    dict(name="add32", kernel="eltwise", op="addition",       bits=32),
    dict(name="sub8",  kernel="eltwise", op="subtraction",    bits=8),
    dict(name="mul8",  kernel="eltwise", op="multiplication", bits=8),
    dict(name="mul16", kernel="eltwise", op="multiplication", bits=16),
    dict(name="mul32", kernel="eltwise", op="multiplication", bits=32),
    dict(name="div8",  kernel="eltwise", op="division",       bits=8),
    dict(name="relu8", kernel="eltwise", op="relu",           bits=8),

    # --- DRAM row 하나 전체 (8 KB row = SIMD lane 65,536개) -----------------
    dict(name="row_add8", kernel="eltwise", op="addition", bits=8,
         elements=65536, trials={"functional": 100_000}),
    dict(name="row_mul8", kernel="eltwise", op="multiplication", bits=8,
         elements=65536, trials={"functional": 20_000}),

    # --- 내적 (UINT8, MUL8 + tree reduction) --------------------------------
    dict(name="dot64", kernel="dot", K=64,   bits=8, trials={"functional": 2_000_000}),
    dict(name="dot4k", kernel="dot", K=4096, bits=8, trials={"functional": 200_000}),

    # --- GEMV (pipeDRAM gemm 매핑: 출력마다 MUL x K + ADD reduction) ---------
    dict(name="gemv256", kernel="gemv", M=256,  K=256,  bits=8,
         trials={"functional": 20_000}),
    dict(name="gemv1k",  kernel="gemv", M=1024, K=1024, bits=8,
         trials={"functional": 2_000}),
    # 4K x 4K INT8 GEMV (UINT8 + zero-point), exact-width tree: 기준 세팅
    dict(name="gemv4k",  kernel="gemv", M=4096, K=4096, bits=8,
         trials={"functional": 1_000}),
    # 같은 GEMV, 모든 덧셈을 INT32 누산 폭으로 수행
    dict(name="gemv4k_acc32", kernel="gemv", M=4096, K=4096, bits=8, acc_bits=32,
         trials={"functional": 500}),
    # pipeDRAM gemm 기본 정밀도(BBOP_BIT_PRECISION=32): MUL32 + ADD32, INT8 데이터
    dict(name="gemv4k_p32", kernel="gemv", M=4096, K=4096, bits=32, data_bits=8,
         acc_bits=32, trials={"functional": 50}),
]

# ---------------------------------------------------------------------------
# 5) 실행할 세팅 이름 목록 (None이면 SETTINGS 전부). 예: ["add8", "gemv4k"]
# ---------------------------------------------------------------------------
RUN = None


if __name__ == "__main__":
    sys.exit(maj_mc.main(SETTINGS, p_list=P_MAJ_SWEEP, models=MODELS,
                         trials=TRIALS, threads=THREADS, seed=SEED, run=RUN))
