#!/usr/bin/env python3
"""Self-test for the PuM MAJ-error Monte Carlo.

    python3 selftest.py                          # all checks (~1 min)
    python3 selftest.py --pipedram-root DIR      # + compare with original pipeDRAM

Checks
  1. MAJ / primitive counts of the vendored uPrograms follow the closed forms
     of the pipeDRAM README (and, with --pipedram-root, equal the original).
  2. Every op marked functional gives the exact result for all input pairs at
     n = 1..8 (exhaustive) and random inputs at n = 16, 32.
  3. dot / gemv kernels (tree, serial, exact / fixed width, wide operands,
     K not a power of two) are exact without faults, and the functional run
     evaluates exactly maj_per_output MAJ per output lane.
  4. The fault injector reproduces P(>=1 MAJ fault) = 1-(1-p)^N (the count
     model) and corrupted outputs are always a subset of faulted outputs.
  5. The count-model MC agrees with its closed form.
  6. Same seed -> same result.
  7. End-to-end run of maj_mc.main with 2 workers writes the expected CSVs.
"""

import argparse
import csv
import importlib
import math
import os
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import bitsim as bs  # noqa: E402
import maj_mc  # noqa: E402
from kernels import FUNCTIONAL_OPS, golden_eltwise, make_kernel  # noqa: E402
from pipedram_uprog import (get_operation, list_operations, maj_count,  # noqa: E402
                            primitive_counts)

FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def t1_counts(pipedram_root):
    print("[1] uProgram MAJ / primitive counts")
    for n in (1, 2, 3, 4, 7, 8, 16, 31, 32):
        pa, ps, pm = (primitive_counts("addition", n), primitive_counts("subtraction", n),
                      primitive_counts("multiplication", n))
        ok = (pa["maj"] == 3 * n and pa["primitives"] == 8 * n + 1
              and ps["maj"] == 3 * n and ps["primitives"] == 8 * n + 1
              and pm["maj"] == 4 * n * n - 3 * n
              and pm["primitives"] == 11 * n * n - 5 * n - 1)
        check(ok, f"n={n}: add/sub 3n MAJ, 8n+1 prims; mul 4n^2-3n MAJ, 11n^2-5n-1 prims")
    for op, f in [("greater", lambda n: 3 * n + 2), ("greater_equal", lambda n: 3 * n + 2),
                  ("equal", lambda n: 4 * n + 3), ("min", lambda n: 10 * n + 2),
                  ("max", lambda n: 10 * n + 2), ("if_then_else", lambda n: 7 * n),
                  ("abs", lambda n: 10 * n - 1), ("bitweave", lambda n: 4 * n + 4),
                  ("and_reduction", lambda n: 5 * (n // 2) + 2),
                  ("or_reduction", lambda n: 5 * (n // 2) + 2),
                  ("xor_reduction", lambda n: 6 * (n // 2) + 2)]:
        ok = all(get_operation(op)(n).total_primitives == f(n) for n in (8, 16, 32))
        check(ok, f"{op}: primitive count matches pipeDRAM README formula")
    if pipedram_root:
        pkg = types.ModuleType("_pipedram_ref")
        pkg.__path__ = [os.path.join(pipedram_root, "pud_simulator")]
        sys.modules["_pipedram_ref"] = pkg
        ref = importlib.import_module("_pipedram_ref.operations")
        ref_ops = [k for k, _ in ref.list_operations()]
        ours = [k for k, _ in list_operations()]
        check(ref_ops == ours, f"same operation set as original ({len(ours)} ops)")
        mism = 0
        for op in ours:
            for n in range(1, 41):
                a, b = ref.get_operation(op)(n), get_operation(op)(n)
                ta = [(p.op.value, p.dst, p.src, p.bit_idx, p.phase, p.comment)
                      for p in a.primitives]
                tb = [(p.op.value, p.dst, p.src, p.bit_idx, p.phase, p.comment)
                      for p in b.primitives]
                mism += ta != tb
        check(mism == 0, f"identical primitive sequences to original for n=1..40 "
                         f"({mism} mismatches)")


def _run_eltwise(op, n, a, b):
    _, outb, needs_b, _ = FUNCTIONAL_OPS[op]
    L = a.size
    wd = bs.n_words(L)
    inputs = {"SRC1": [pl.reshape(1, wd) for pl in bs.planes_from_values(a, n)]}
    if needs_b:
        inputs["SRC2"] = [pl.reshape(1, wd) for pl in bs.planes_from_values(b, n)]
    inj = bs.FaultInjector(np.random.default_rng(0), 0.0, L)
    got = bs.run_op(op, n, inputs, (1, wd), inj, outb(n))
    want = bs.planes_from_values(golden_eltwise(op, a, b, n), outb(n))
    bad, _ = bs.compare_planes(got, want, L)
    return int(bad.sum())


def t2_functional_ops():
    print("[2] functional uPrograms vs. exact results")
    for op, (_, _, needs_b, b_nz) in sorted(FUNCTIONAL_OPS.items()):
        bad_total = 0
        for n in range(1, 9):
            v = np.arange(1 << n, dtype=np.uint64)
            a, b = np.repeat(v, 1 << n), np.tile(v, 1 << n)
            if b_nz:
                keep = b != 0
                a, b = a[keep], b[keep]
            bad_total += _run_eltwise(op, n, a, b)
        rng = np.random.default_rng(7)
        for n in (16, 32):
            a = rng.integers(0, 1 << n, size=20000, dtype=np.uint64)
            b = rng.integers(1 if b_nz else 0, 1 << n, size=20000, dtype=np.uint64)
            bad_total += _run_eltwise(op, n, a, b)
        check(bad_total == 0, f"{op}: exhaustive n=1..8 + random n=16,32 "
                              f"({bad_total} wrong)")
    for op in ("min", "max", "if_then_else", "abs", "bitweave", "bitcount"):
        k = make_kernel(dict(name="x", kernel="eltwise", op=op, bits=8))
        check(not k.functional_ok, f"{op}: count-model only (pipeDRAM timing trace)")


KERNEL_CASES = [
    dict(name="dot5", kernel="dot", K=5, bits=8),
    dict(name="dot64", kernel="dot", K=64, bits=8),
    dict(name="dot1", kernel="dot", K=1, bits=8),
    dict(name="g7x13", kernel="gemv", M=7, K=13, bits=8),
    dict(name="g70x64", kernel="gemv", M=70, K=64, bits=8),
    dict(name="g64acc32", kernel="gemv", M=64, K=64, bits=8, acc_bits=32),
    dict(name="g64ser", kernel="gemv", M=64, K=64, bits=8, reduce="serial"),
    dict(name="g64ser32", kernel="gemv", M=64, K=64, bits=8, reduce="serial", acc_bits=32),
    dict(name="g16p32", kernel="gemv", M=16, K=16, bits=32, data_bits=8, acc_bits=32),
    dict(name="g8w4acc12", kernel="gemv", M=8, K=33, bits=4, acc_bits=12),
    dict(name="add8x3", kernel="eltwise", op="add", bits=8, elements=3),
    dict(name="mul16", kernel="eltwise", op="mul", bits=16),
    dict(name="div8", kernel="eltwise", op="div", bits=8),
    dict(name="relu8", kernel="eltwise", op="relu", bits=8),
    # several K-blocks (MAX_KBLOCK = 256), partial last block, cross-block tree
    dict(name="dot300", kernel="dot", K=300, bits=8),
    dict(name="g3x1000", kernel="gemv", M=3, K=1000, bits=8),
    dict(name="g128x515ser", kernel="gemv", M=128, K=515, bits=8, reduce="serial"),
    dict(name="g128x1024acc32", kernel="gemv", M=128, K=1024, bits=8, acc_bits=32),
    # 32-bit operands: lane sub-batches (1024 lanes) smaller than one trial
    dict(name="g1088x260p32", kernel="gemv", M=1088, K=260, bits=32, data_bits=8,
         acc_bits=32),
    dict(name="g1100x260p32", kernel="gemv", M=1100, K=260, bits=32, data_bits=8,
         acc_bits=32),
]
CASE_TRIALS = {"g1088x260p32": 2, "g1100x260p32": 2, "g3x1000": 50}


def t3_kernels():
    print("[3] kernels: fault-free exactness and MAJ sites per output")
    for c in KERNEL_CASES:
        k = make_kernel(c)
        r = k.functional_chunk(np.random.default_rng(11), 0.0, CASE_TRIALS.get(c["name"], 23))
        check(r["corrupt_outputs"] == 0 and r["maj_sites_per_output"] == k.maj_per_output,
              f"{c['name']}: exact output, {r['maj_sites_per_output']:.0f} MAJ/lane "
              f"== maj_per_output {k.maj_per_output}")
    k = make_kernel(dict(name="g4k", kernel="gemv", M=4096, K=4096, bits=8))
    check(k.maj_per_output == 1_171_366 and k.maj_total == 4_797_915_136,
          "4Kx4K GEMV: 1,171,366 MAJ/output, 4,797,915,136 MAJ/kernel")


def _z(k, n, q):
    sd = math.sqrt(max(n * q * (1 - q), 1e-300))
    return (k - n * q) / sd


def t4_injector():
    print("[4] fault injector statistics (faulted == count model)")
    for name, c, p, T in [("dot5", KERNEL_CASES[0], 2e-3, 20000),
                          ("g7x13", KERNEL_CASES[3], 1e-4, 4000),
                          ("mul16", KERNEL_CASES[11], 1e-4, 200000)]:
        k = make_kernel(c)
        r = k.functional_chunk(np.random.default_rng(3), p, T)
        q = maj_mc.p_any(k.maj_per_output, p)
        n = T * k.outputs
        z = _z(r["faulted_outputs"], n, q)
        check(abs(z) < 5, f"{name}: P(output faulted) {r['faulted_outputs'] / n:.5f} vs "
                          f"1-(1-p)^N {q:.5f} (z={z:+.2f})")
        check(r["corrupt_outputs"] <= r["faulted_outputs"],
              f"{name}: corrupted {r['corrupt_outputs']} <= faulted {r['faulted_outputs']}")
        lam = k.maj_per_output * p * n
        zf = (r["injected_faults"] - lam) / math.sqrt(lam)
        check(abs(zf) < 5, f"{name}: injected faults {r['injected_faults']} vs "
                           f"N*p*lanes {lam:.1f} (z={zf:+.2f})")


def t5_count_model():
    print("[5] count-model MC vs closed form")
    for c, p in [(dict(name="a", kernel="eltwise", op="add", bits=8), 1e-3),
                 (dict(name="g", kernel="gemv", M=256, K=256, bits=8), 1e-7)]:
        k = make_kernel(c)
        T = 2_000_000
        r = maj_mc.count_chunk(k, np.random.default_rng(5), p, T)
        q = maj_mc.p_any(k.maj_total, p)
        z = _z(r["corrupt_trials"], T, q)
        check(abs(z) < 5, f"{c['name']}: P_corrupt {r['corrupt_trials'] / T:.6f} vs "
                          f"{q:.6f} (z={z:+.2f})")


def t6_determinism():
    print("[6] determinism")
    k = make_kernel(KERNEL_CASES[4])
    r1 = k.functional_chunk(np.random.default_rng(99), 1e-4, 8)
    r2 = k.functional_chunk(np.random.default_rng(99), 1e-4, 8)
    check(r1 == r2, "same seed -> identical functional chunk result")


def t7_engine():
    print("[7] engine end-to-end (2 workers)")
    settings = [dict(name="add8", kernel="eltwise", op="addition", bits=8),
                dict(name="g64", kernel="gemv", M=64, K=64, bits=8),
                dict(name="max8", kernel="eltwise", op="max", bits=8)]
    with tempfile.TemporaryDirectory() as d:
        rc = maj_mc.main(settings, p_list=[1e-4, 1e-3], models=["count", "functional"],
                         trials={"count": 50_000, "functional": 3_000}, threads=2,
                         seed=1, outdir=d, argv=["--stem", "t"])
        check(rc == 0, "main() returned 0")
        with open(os.path.join(d, "t.csv")) as f:
            rows = list(csv.DictReader(f))
        check(len(rows) == 10, f"10 rows written (got {len(rows)}): "
                               "3 settings x 2 p x count + 2 functional settings x 2 p")
        check(set(rows[0]) == set(maj_mc.CSV_COLUMNS), "CSV columns")
        check(all(r["status"] == "DONE" for r in rows), "all points DONE")
        check(os.path.exists(os.path.join(d, "t_maj.csv"))
              and os.path.exists(os.path.join(d, "t.json")), "MAJ breakdown + metadata")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipedram-root", default=None,
                    help="path to a CMU-SAFARI/PipeDRAM checkout for source comparison")
    a = ap.parse_args()
    t1_counts(a.pipedram_root)
    t2_functional_ops()
    t3_kernels()
    t4_injector()
    t5_count_model()
    t6_determinism()
    t7_engine()
    print(f"\n{'ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
