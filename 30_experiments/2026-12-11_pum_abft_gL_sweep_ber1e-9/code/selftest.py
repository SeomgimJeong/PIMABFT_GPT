"""Gates G0-G3 of EXP-20261211-01 (request §8).  Writes validation rows.

G0  matrices: every square minor nonzero (exact, all sizes) for all K in
    matrices.json; multiplication_ab exhaustive (nA <= 8, nB <= 10), random
    (nB <= 21); MAJ / primitive formulas; nA == nB -> identical to the original
    multiplication(n); segments concatenate to the full program and their
    chained execution equals it; DST = B (A mod 2^(j+1)) after every outer loop;
    run_prog == bitsim.execute (same injector stream).
G1  p = 0, every matrix x every L (+ S4 variants): syndrome of every check = 0
    (dense read-back), final outputs exact, checks per group = §3.
G2  forced injection at random check nodes through Sim.check: 1..t integer
    errors in random DATA/CHECK symbols -> always exact; t+1 -> outcome rates;
    range-check path (constructed out-of-range correction -> DUE_RANGE).
G3  per-lane MAJ count of every check-interval class of every (code, L) =
    §3 table (scheduled injector with an empty fault list); E1 per-lane totals.
"""

import argparse
import csv
import itertools
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
STD = os.path.normpath(os.path.join(HERE, "../../../source_code/PUM/maj_error_mc"))
sys.path[:0] = [HERE, STD]

import numpy as np

import bitsim as bs
from pipedram_uprog import maj_count_of, multiplication, primitive_counts_of
from uprog_ab import (mul_ab_maj, mul_ab_prims, mul_ab_segments,
                      multiplication_ab, seg_out_bits)

import analytic as an
from decoder import CORRECT, DUE_RANGE, Decoder, STATUS_NAMES
from engine import (G, Node, NullInjector, SchedInjector, Sim, from_planes,
                    prog, run_prog, to_planes)

ROWS = []


def row(gate, item, expected, observed, ok, note=""):
    ROWS.append(dict(gate=gate, item=item, expected=expected, observed=observed,
                     passed="PASS" if ok else "FAIL", note=note))
    print(f"  [{gate}] {'PASS' if ok else 'FAIL'} {item}: expected {expected}, observed {observed} {note}",
          flush=True)
    return ok


# ---------------------------------------------------------------------------
# G0
# ---------------------------------------------------------------------------

def _det(M):
    from decoder import _det as d
    return d(M)


def g0_matrices():
    import json
    js = json.load(open(an.MATRICES_JSON))
    allok = True
    for m in js["matrices"]:
        K = m["K"]
        r, g = len(K), len(K[0])
        n_min, n_zero = 0, 0
        for k in range(1, min(r, g) + 1):
            for R in itertools.combinations(range(r), k):
                for C in itertools.combinations(range(g), k):
                    n_min += 1
                    if _det([[K[i][j] for j in C] for i in R]) == 0:
                        n_zero += 1
        ok = n_zero == 0 and n_min == m["minors_checked"]
        allok &= row("G0", f"superregular {m['name']}", f"{m['minors_checked']} minors, 0 zero",
                     f"{n_min} minors, {n_zero} zero", ok)
    return allok


def _exec_mul(nA, nB, A, B):
    """multiplication_ab(nA, nB) on value arrays A, B (lanes) -> product."""
    nl = A.size
    pad = (-nl) % 64
    A2 = np.concatenate([A, np.zeros(pad, A.dtype)])
    B2 = np.concatenate([B, np.zeros(pad, B.dtype)])
    wd = A2.size // 64
    pa = [pl.reshape(1, wd) for pl in bs.planes_from_values(A2, nA)]
    pb = [pl.reshape(1, wd) for pl in bs.planes_from_values(B2, nB)]
    R = run_prog(bs.Compiled(multiplication_ab(nA, nB)), {"SRC1": pa, "SRC2": pb}, (1, wd),
                 NullInjector())
    out = np.zeros(A2.size, dtype=np.uint64)
    for j in range(nA + nB):
        bits = bs.lane_mask_from_words(R[f"DST[{j}]"].reshape(-1), A2.size)
        out |= bits.astype(np.uint64) << np.uint64(j)
    return out[:nl]


def g0_mul():
    ok_all = True
    bad = 0
    n_cases = 0
    for nA in range(1, 9):
        for nB in range(1, 11):
            A, B = np.meshgrid(np.arange(1 << nA, dtype=np.uint64),
                               np.arange(1 << nB, dtype=np.uint64), indexing="ij")
            A, B = A.reshape(-1), B.reshape(-1)
            got = _exec_mul(nA, nB, A, B)
            bad += int((got != A * B).sum())
            n_cases += A.size
    ok_all &= row("G0", "multiplication_ab exhaustive nA<=8, nB<=10", "0 wrong",
                  f"{bad} wrong / {n_cases} products", bad == 0)
    rng = np.random.default_rng(11)
    bad, n_cases = 0, 0
    for nA in range(1, 9):
        for nB in range(11, 22):
            A = rng.integers(0, 1 << nA, 4096).astype(np.uint64)
            B = rng.integers(0, 1 << nB, 4096).astype(np.uint64)
            B[:4] = [0, 1, (1 << nB) - 1, 1 << (nB - 1)]
            A[:4] = [(1 << nA) - 1] * 4
            got = _exec_mul(nA, nB, A, B)
            bad += int((got != A * B).sum())
            n_cases += A.size
    ok_all &= row("G0", "multiplication_ab random nA<=8, 11<=nB<=21", "0 wrong",
                  f"{bad} wrong / {n_cases} products", bad == 0)
    # formulas
    bad = []
    for nA in range(1, 9):
        for nB in range(1, 22):
            up = multiplication_ab(nA, nB)
            pc = primitive_counts_of(up)
            if pc["maj"] != mul_ab_maj(nA, nB) or pc["primitives"] != mul_ab_prims(nA, nB):
                bad.append((nA, nB))
    ok_all &= row("G0", "MAJ = nB+4nB(nA-1), prims = 4nB+1+(nA-1)(11nB+2)", "all (nA<=8, nB<=21)",
                  f"{len(bad)} mismatches", not bad)
    bad = []
    for n in range(1, 17):
        a, b = multiplication_ab(n, n).primitives, multiplication(n).primitives
        same = len(a) == len(b) and all(
            (x.op, x.dst, x.src, x.bit_idx, x.phase, x.comment) ==
            (y.op, y.dst, y.src, y.bit_idx, y.phase, y.comment) for x, y in zip(a, b))
        cnt = maj_count_of(multiplication(n)) == 4 * n * n - 3 * n and len(b) == 11 * n * n - 5 * n - 1
        if not (same and cnt):
            bad.append(n)
    ok_all &= row("G0", "multiplication_ab(n,n) == multiplication(n) primitive list, 4n^2-3n, 11n^2-5n-1",
                  "n=1..16 identical", f"{len(bad)} differ", not bad)
    # segments: concatenation and chained execution, DST after each outer loop
    bad = []
    for nB in (8, 10, 11, 12, 13, 14, 15, 16, 19):
        full = multiplication_ab(8, nB).primitives
        for s in (1, 2, 4, 8):
            segs = mul_ab_segments(8, nB, s)
            cat = [p for sg in segs for p in sg.primitives]
            if [(p.op, p.dst, p.src) for p in cat] != [(p.op, p.dst, p.src) for p in full]:
                bad.append(("concat", nB, s))
            rng2 = np.random.default_rng(nB * 10 + s)
            A = rng2.integers(0, 256, 512).astype(np.uint64)
            Bv = rng2.integers(0, 1 << nB, 512).astype(np.uint64)
            pa = [pl.reshape(1, 8) for pl in bs.planes_from_values(A, 8)]
            pb = [pl.reshape(1, 8) for pl in bs.planes_from_values(Bv, nB)]
            rows = None
            for q in range(8 // s):
                R = run_prog(prog("seg", 8, nB, s, q), {"SRC1": pa, "SRC2": pb}, (1, 8),
                             NullInjector(), rows)
                w = seg_out_bits(nB, s, q)
                jend = q * s + s - 1
                val = np.zeros(512, dtype=np.uint64)
                for j in range(w):
                    val |= bs.lane_mask_from_words(R[f"DST[{j}]"].reshape(-1), 512).astype(np.uint64) << np.uint64(j)
                if not (val == Bv * (A & np.uint64((1 << (jend + 1)) - 1))).all():
                    bad.append(("partial", nB, s, q))
                rows = {f"DST[{j}]": R[f"DST[{j}]"] for j in range(w)}
            if not (val == A * Bv).all():
                bad.append(("chain", nB, s))
    ok_all &= row("G0", "segments: concat == full, chained exec == full, DST = B(A mod 2^(j+1))",
                  "nB in {8,10..16,19}, s in {1,2,4,8}", f"{len(bad)} failures {bad[:3]}", not bad)
    # run_prog vs bitsim.execute with identical injector streams
    rng3 = np.random.default_rng(5)
    A = rng3.integers(0, 256, (16, 256)).astype(np.uint8)
    Bv = rng3.integers(0, 1 << 12, (16, 256)).astype(np.uint16)
    pa, pb = bs.planes_from_values(A, 8), bs.planes_from_values(Bv, 12)
    same = True
    for op in ("mul", "add"):
        if op == "mul":
            pr, ins = bs.Compiled(multiplication_ab(8, 12)), {"SRC1": pa, "SRC2": pb}
        else:
            pr, ins = bs.compiled("addition", 12), {"SRC1": pb, "SRC2": pb[::-1]}
        i1 = bs.FaultInjector(np.random.default_rng(9), 1e-3, 256)
        i2 = bs.FaultInjector(np.random.default_rng(9), 1e-3, 256)
        r1 = bs.execute(pr, ins, (16, 4), i1)
        r2 = run_prog(pr, ins, (16, 4), i2)
        same &= all((r1[k] == r2[k]).all() for k in r1 if k.startswith("DST")) and i1.n_faults == i2.n_faults > 0
    ok_all &= row("G0", "run_prog == bitsim.execute (faulty, same RNG stream)", "identical", str(same), same)
    return ok_all


# ---------------------------------------------------------------------------
# G1 / G3 workers
# ---------------------------------------------------------------------------

def _code(label):
    codes = an.load_codes()
    if label.endswith("_symmul"):
        return an.with_mul(codes[label[:-7]], "sym")
    return codes[label]


def g1_task(args):
    label, L = args
    code = _code(label)
    rng = np.random.default_rng(an.L_ALL.index(L) * 100 + len(label))
    s = Sim(code, L, 0.0, rng)
    s.verify_all = True
    s.e1_batch()
    st = s.st
    return (label, L, st["checks"] // G, an.checks_per_group(L), st["g1_checks"], st["g1_syn_nonzero"],
            st["g1_value_mismatch"], st["wrong"], st["sitesD"] // (64 * code.g), st["sitesC"] // (64 * code.r))


def g3_task(args):
    """Per class: run the event interval with an empty schedule; per-lane MAJ
    count must equal the class N_D / N_C."""
    label, L = args
    code = _code(label)
    out = []
    rng = np.random.default_rng(1)
    for c in an.classes(code, L):
        s = Sim(code, L, 0.0, rng)
        s.set_inj(SchedInjector(np.zeros(0, np.int64), np.zeros(0, np.int64), 64 * code.g),
                  SchedInjector(np.zeros(0, np.int64), np.zeros(0, np.int64), 64 * code.r))
        lev = c["level"]
        if c["name"].startswith("mulseg"):
            q = c["seg"]
            for nB, sh, inj in ((8, (1, code.g), s.injD), (code.b, (1, code.r), s.injC)):
                rows = {f"DST[{j}]": np.zeros(sh, np.uint64) for j in range(nB + q * s.s)}
                run_prog(prog("seg", 8, nB, s.s, q), {}, sh, inj, rows)
        elif c["name"].startswith("merge"):
            two = Node(pD=[np.zeros((2, code.g), np.uint64)], pC=[np.zeros((2, code.r), np.uint64)],
                       gD=np.zeros((2, code.g, G), np.int64), gC=np.zeros((2, code.r, G), np.int64),
                       X=np.zeros((2, G), np.int64), dD=np.zeros((2, code.g, G), bool),
                       dC=np.zeros((2, code.r, G), bool), inh=np.zeros((2, G), bool), level=lev - 1, nterms=1)
            s.merge(two, lev, check=False)
        else:
            xT = np.zeros((1 << lev, G), dtype=np.uint8)
            cl, s.check_levels = s.check_levels, set()
            s.subtree(1 << lev, xT, top_check=False)
            s.check_levels = cl
        out.append((label, L, c["name"], c["N_D"], s.injD.off, c["N_C"], s.injC.off))
    return out


def g2(codes_used, n_trials=4000):
    """Forced integer errors at random check nodes through Sim.check."""
    ok_all = True
    rng = np.random.default_rng(7)
    for label in codes_used:
        code = _code(label)
        t, g, r = code.t, code.g, code.r
        dec = Decoder(code.K, t)
        res = {}
        for w in range(1, t + 2):
            tally = {"exact": 0, "due": 0, "sdc": 0, "lucky": 0}
            for rep in range(n_trials // 64):
                sim = Sim(code, 1, 0.0, rng, decoder=dec)
                sim.sample_frac = 1.0           # <= t dirty lanes: real decoder, not the fast path
                level = int(rng.integers(0, 13))
                nterms = 1 << level
                # consistent partial sums: X = sum x' <= 255 nterms, y_i = sum W'x' <= 255 X
                X = rng.integers(0, 255 * nterms + 1, size=G).astype(np.int64)
                y = np.floor(rng.random((g, G)) * (255 * X + 1)).astype(np.int64)
                wD = 16 + level
                wC = code.prod_c() + level
                nd = sim.exact_node(y, X, level, wD=wD, wC=wC)
                # check symbols must be valid CHECK values (>= 0)
                assert (nd.gC >= 0).all()
                # inject w errors per group into random symbols
                for q in range(G):
                    syms = rng.choice(g + r, size=w, replace=False)
                    for sy in syms:
                        if sy < g:
                            cur, hi, pl, dirt, idx = nd.gD[0, sy, q], (1 << wD) - 1, nd.pD, nd.dD, sy
                        else:
                            cur, hi, pl, dirt, idx = nd.gC[0, sy - g, q], (1 << wC) - 1, nd.pC, nd.dC, sy - g
                        while True:
                            k = int(rng.integers(0, 3))
                            e = (1 << int(rng.integers(0, wD))) * (1 if rng.random() < 0.5 else -1) if k else \
                                int(rng.integers(-(1 << 20), 1 << 20))
                            if e != 0 and 0 <= cur + e <= hi:
                                break
                        from engine import write_sparse
                        write_sparse(pl, np.array([0]), np.array([idx]), np.array([q]), np.array([cur + e]))
                        dirt[0, idx, q] = True
                sim.check(nd, hiD=255 * 255 * nterms)
                yv = from_planes(nd.pD)[0]
                cv = from_planes(nd.pC)[0]
                exact = (yv == nd.gD[0]).all(axis=0) & (cv == nd.gC[0]).all(axis=0)
                f = sim.flags
                tally["exact"] += int((exact & ~f).sum())
                tally["due"] += int(f.sum())
                tally["sdc"] += int((~exact & ~f).sum())
                tally["lucky"] += int((exact & f).sum())
            res[w] = tally
            if w <= t:
                n = sum(tally.values())
                ok_all &= row("G2", f"{label}: {w} forced symbol errors", f"{n} exact", f"{tally}",
                              tally["exact"] == n)
            else:
                row("G2", f"{label}: {w} (= t+1) forced symbol errors", "recorded", f"{tally}", True,
                    "outcome rates (no pass criterion)")
        # range-check path: CHECK symbols shifted so that the syndrome equals a
        # weight-1 DATA error E > y_i  -> decoder proposes y_i - E < 0 -> DUE_RANGE
        sim = Sim(code, 1, 0.0, rng, decoder=dec)
        X = rng.integers(0, 256, size=G).astype(np.int64)
        y = np.floor(rng.random((g, G)) * (255 * X + 1)).astype(np.int64)
        nd = sim.exact_node(y, X, 0, wD=16, wC=code.prod_c())
        i = 0
        E = nd.gD[0, i] + 1                                   # (64,)
        newc = nd.gC[0] - code.K[:, i][:, None] * E[None, :]
        okc = ((newc >= 0) & (newc < (1 << code.prod_c()))).all(axis=0)
        from engine import write_sparse
        for q in np.flatnonzero(okc):
            for j in range(r):
                write_sparse(nd.pC, np.array([0]), np.array([j]), np.array([q]), np.array([newc[j, q]]))
                nd.dC[0, j, q] = True
        sim.check(nd, hiD=255 * 255)
        cv = from_planes(nd.pC)[0]
        kept = (cv[:, okc] == newc[:, okc]).all()
        n_rng = sim.st["st_due_range"]
        ok_all &= row("G2", f"{label}: range-check path", f"{int(okc.sum())} DUE_RANGE, raw kept, flagged",
                      f"{n_rng} DUE_RANGE, kept={bool(kept)}, flagged={int(sim.flags[okc].sum())}",
                      n_rng == int(okc.sum()) and kept and sim.flags[okc].all())
    return ok_all


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="validation csv to write (G0-G3 rows)")
    ap.add_argument("--threads", type=int, default=64)
    ap.add_argument("--quick", action="store_true", help="G1/G3 on a subset (development)")
    a = ap.parse_args()
    t0 = time.time()
    ok = True
    print("[G0] matrices / uProgram", flush=True)
    ok &= g0_matrices()
    ok &= g0_mul()

    labels_main = an.MAIN_CODES
    variants = [("DEC_g8_symmul", L) for L in (1, 4, 16)] + [("TEC_g12_symmul", L) for L in (1, 4, 16)] + \
               [(n, L) for n in ("REF_DEC_g8_compact_prior", "REF_DEC_g8_positive_moment") for L in (1, 4)]
    tasks = [(c, L) for c in labels_main for L in an.L_ALL] + variants
    if a.quick:
        tasks = [(c, L) for c in ("DEC_g8", "TEC_g12") for L in (0.125, 1, 4, 64)] + variants[:2]
    ctx = mp.get_context("fork")
    with ctx.Pool(a.threads) as pool:
        print(f"[G1] p=0, {len(tasks)} (code, L)", flush=True)
        g1 = pool.map(g1_task, tasks, chunksize=1)
        bad = [x for x in g1 if not (x[2] == x[3] and x[5] == 0 and x[6] == 0 and x[7] == 0)]
        tot_checks = sum(x[4] for x in g1)
        ok &= row("G1", "p=0: all checks syndrome 0, exact values, exact outputs, checks/group = §3",
                  f"{len(tasks)} (code,L) clean", f"{len(tasks) - len(bad)} clean, {len(bad)} bad; "
                  f"{tot_checks} checks read back", not bad, str(bad[:3]) if bad else "")
        badtot = [x for x in g1 if x[8] != an.maj_totals(_code(x[0]))[0] or x[9] != an.maj_totals(_code(x[0]))[1]]
        ok &= row("G3", "E1 per-lane MAJ totals (DATA 1,171,366; CHECK 131069b+122814 or sym)",
                  "all equal", f"{len(tasks) - len(badtot)} equal, {len(badtot)} differ", not badtot)
        print(f"[G3] class MAJ counts", flush=True)
        g3 = [y for x in pool.map(g3_task, tasks, chunksize=1) for y in x]
        bad3 = [x for x in g3 if x[3] != x[4] or x[5] != x[6]]
        ok &= row("G3", "per-lane MAJ of every check interval class = §3 table",
                  f"{len(g3)} classes", f"{len(g3) - len(bad3)} equal, {len(bad3)} differ", not bad3,
                  str(bad3[:3]) if bad3 else "")
    print("[G2] forced injection", flush=True)
    g2_codes = labels_main + ["DEC_g8_symmul", "TEC_g12_symmul", "REF_DEC_g8_compact_prior",
                              "REF_DEC_g8_positive_moment"]
    if a.quick:
        g2_codes = ["SEC_g8", "DEC_g8", "QEC_g8"]
    ok &= g2(g2_codes, n_trials=640 if a.quick else 4096)
    print(f"[selftest] {'ALL PASS' if ok else 'FAILED'} ({time.time() - t0:.0f} s)", flush=True)
    if a.out:
        new = not os.path.exists(a.out)
        with open(a.out, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["gate", "item", "expected", "observed", "passed", "note"])
            if new:
                w.writeheader()
            w.writerows(ROWS)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
