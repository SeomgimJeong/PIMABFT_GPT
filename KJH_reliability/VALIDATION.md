# 2026-11-10 local validation receipt

Status: **PASS — synthetic functional controls only; REAL_OPT full Monte Carlo NOT_STARTED.**

Environment: Linux, Python 3.12.14, NumPy 2.3.5.

1. `python3 -m unittest discover -s tests -v`: **13 / 13 PASS**.
2. `python3 run.py validate`: **PASS**. Forced one W-storage bit fault and one CHECK-limb ACC fault in the same group produce a detected uncorrectable syndrome for L=64 and L=128 (1 DUE checkpoint per setting). This is a deterministic control, **not** a measured rate.
3. Synthetic **4096 × 4096** signed-INT8 W and 4096-element x, random seed 20261110: 70 codeword groups, 59 DATA + 5 CHECK physical channels/group. Every clean segment for L={64,128,256,512,1024,2048,4096} yields zero syndrome.
4. In that 4K-size synthetic control, one W bit flip at row0/column0 and one physical CHECK C0-limb bit flip (separate trials, L=512) each produced **CE=1, DUE=0**.
5. Conditional-F pipeline smoke on a synthetic 118×128 GEMV: L={64,128}, p_compute={1e-12,1e-6}, p_storage=1e-9, 3 trials/F, F=0..6. Generated a `DONE` receipt and output CSV/JSONL successfully. This small smoke output is excluded from Git and not an OPT reliability result.

Limitations:

- No actual OPT input files were available locally. Real capture checksum/shape validation is implemented but not exercised in this receipt.
- The Python runner preserves relevant arithmetic/fault semantics but has not been compared record-by-record to the historical C++ kernel on the same fault sites.
- High-confidence CE/DUE/SDC Monte Carlo rates and timing/performance measurements are **not** claimed.
