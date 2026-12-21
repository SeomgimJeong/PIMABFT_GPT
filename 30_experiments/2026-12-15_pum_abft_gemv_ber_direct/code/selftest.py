"""Checks before the production run.  Writes results/validation.csv; exit 1 on FAIL.

SDC=1 also checks the decoder (T2) and compares DUE and SDC separately in T5;
otherwise nothing is decoded and only the failure count is compared."""
import csv
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
from scipy.stats import chi2_contingency

import analytic as an
import common as cm
import naive
from decoder import CORRECT, Decoder

BIN = os.path.join(cm.HERE, "vlmc")
TMP = os.path.join(cm.RUN_DIR, "selftest")
SDC = os.environ.get("SDC") == "1"
naive.SDC = SDC
rows, ok_all = [], True


def rec(test, point, value, ref, ok, note=""):
    global ok_all
    ok_all &= bool(ok)
    rows.append([test, point, value, ref, "PASS" if ok else "FAIL", note])
    print(f"{'PASS' if ok else 'FAIL'}  {test:10s} {point:24s} {value}  ref {ref}  {note}", flush=True)


def vlmc(points, n, tag, seed=7, chunk=2000):
    cfg, out = os.path.join(TMP, tag + ".cfg"), os.path.join(TMP, tag + ".csv")
    if os.path.exists(out):
        os.remove(out)
    cm.write_config(cfg, points)
    fw, fx = cm.write_data()
    subprocess.run([BIN, *(["--sdc"] if SDC else []), cfg, fw, fx, out, str(n), str(chunk), "64", str(seed)], check=True, stdout=subprocess.DEVNULL)
    return {(r["config"], r["L"], float(r["p_maj"])): r for r in csv.DictReader(open(out))}


def _build(c):
    code = an.load_codes()[c]
    return c, Decoder(code.K, code.t)


def _pydec(a):
    c, i, s = a
    st, _, e = naive.DEC[c].decode(s)
    return c, i, np.hstack([st[:, None].astype(np.int64), np.where((st == CORRECT)[:, None], e, 0)])


def t2_decoder(codes, cfg):
    # T2: C++ decoder vs decoder.py; <= t errors always corrected exactly
    with Pool(64) as pool:
        for c, d in pool.imap_unordered(_build, sorted(cm.CODES, reverse=True)):
            naive.DEC[c] = d
    rng = np.random.default_rng(5)
    ES = {}
    for c in cm.CODES:
        code, n = codes[c], codes[c].g + codes[c].r
        E = np.zeros((4000, n), dtype=np.int64)
        for i in range(4000):
            w = rng.integers(1, code.t + 1) if i < 2000 else rng.integers(code.t + 1, min(n, code.t + 3) + 1)
            S = rng.choice(n, w, replace=False)
            e = rng.choice([-1, 1], w) * 2 ** rng.integers(0, 28, w)
            if i % 4 == 0:
                e = rng.integers(1, 1 << 28, w) * rng.choice([-1, 1], w)
            E[i, S] = e
        ES[c] = E
    with Pool(64) as pool:                                   # forked after DEC is filled
        jobs = [(c, i, ES[c][i:i + 20] @ naive.DEC[c].H.T) for c in cm.CODES for i in range(0, 4000, 20)]
        py = {(c, i): r for c, i, r in pool.imap_unordered(_pydec, jobs)}
    for c in cm.CODES:
        E, s = ES[c], ES[c] @ naive.DEC[c].H.T
        o = subprocess.run([BIN, "--decode", cfg, c], input="\n".join(" ".join(map(str, r)) for r in s.tolist()) + "\n",
                           check=True, capture_output=True, text=True).stdout
        o = np.array([list(map(int, ln.split())) for ln in o.splitlines()])
        ref = np.concatenate([py[(c, i)] for i in range(0, 4000, 20)])
        diff = int((o != ref).any(axis=1).sum())
        inexact = int(((o[:2000, 0] != CORRECT) | (o[:2000, 1:] != E[:2000]).any(axis=1)).sum())
        rec("T2_decoder", c, f"diff {diff}, <=t not exact {inexact}", "0, 0", diff == 0 and inexact == 0,
            f"miscorrected {int((o[2000:, 0] == CORRECT).sum())}/2000 of > t")


def main():
    os.makedirs(TMP, exist_ok=True)
    cm.write_data()
    codes = an.load_codes()

    # T1: MAJ counts, checks per group and P(> t lanes) of every interval class vs analytic.py
    cfg = os.path.join(TMP, "all.cfg")
    cm.write_config(cfg, cm.all_points())
    tab = {}
    for ln in subprocess.run([BIN, "--tables", cfg], check=True, capture_output=True, text=True).stdout.splitlines():
        f = ln.split()
        tab.setdefault((f[0], f[1], float(f[2])), []).append(f[3:])
    bad, worst, worstH = 0, 0.0, 0.0
    for c in cm.CODES:
        for L in cm.L_ORDER:
            for p in cm.P_STR:
                A, B = an.class_probs(codes[c], cm.lval(L), float(p)), tab[(c, L, float(p))]
                bad += len(A) != len(B)
                for a, b in zip(A, B):
                    bad += (a["n_c"], a["N_D"], a["N_C"], a["level"]) != (int(b[3]), int(b[4]), int(b[5]), int(b[1]))
                    worst = max(worst, abs(float(b[6]) / a["P_A"] - 1))
                f = cm.gemv_fail_formula(codes[c], L, float(p))
                worstH = max(worstH, abs(-np.expm1(-float(B[0][7])) / f - 1))
    rec("T1_tables", f"{len(tab)} points", f"mismatch {bad}, dP {worst:.1e}, dPgemv {worstH:.1e}", "0, <1e-9",
        bad == 0 and worst < 1e-9 and worstH < 1e-9)

    if SDC:
        t2_decoder(codes, cfg)

    # T3: p = 0 -> all CE;  T4: unprotected vs 1-(1-p)^MAJ at p where it is not 1
    r = vlmc([("DEC_g8", "1", "0"), ("UNPROTECTED", "-", "0")], 100000, "p0")
    rec("T3_p0", "DEC_g8, UNPROTECTED", [int(v["n_ce"]) for v in r.values()], "100000", all(int(v["n_ce"]) == 100000 for v in r.values()))
    nmaj = an.maj_totals(codes["DEC_g8"])[0] * 4096
    n = 4_000_000
    for (c, _, p), v in vlmc([("UNPROTECTED", "-", x) for x in ("1e-11", "1e-10", "5e-10")], n, "unprot", chunk=50000).items():
        f, q = 1 - int(v["n_ce"]) / n, -np.expm1(nmaj * np.log1p(-p))
        z = (f - q) / np.sqrt(q * (1 - q) / n)
        rec("T4_unprot", f"p={p:g}", f"{f:.5f}", f"{q:.5f}", abs(z) < 4, f"z={z:+.2f}")

    # T5: shortcut version (vlmc) vs the independent no-shortcut simulator (naive.py)
    pts = [("DEC_g4", "4096", "2e-8"), ("DEC_g8", "4096", "1e-8"), ("DEC_g12", "1/2", "5e-6"), ("DEC_g16", "8", "5e-7"),
           ("DEC_g32", "4096", "5e-9"), ("DEC_g32", "64", "1e-7"), ("TEC_g4", "4096", "2e-8"), ("TEC_g8", "64", "5e-7"),
           ("TEC_g12", "4096", "2e-8"), ("TEC_g16", "512", "1e-7"), ("TEC_g32", "1024", "2e-8"), ("TEC_g32", "1", "5e-6"),
           ("QEC_g4", "4096", "5e-8"), ("QEC_g8", "512", "2e-7"), ("QEC_g12", "4096", "2e-8"), ("QEC_g16", "1024", "1e-7"),
           ("QEC_g32", "4096", "1e-8"), ("QEC_g32", "128", "2e-7")]
    t0 = time.time()
    budget = float(os.environ.get("NAIVE_FAULTS", "1.5e7"))      # faults per point; cost of naive.py ~ number of faults
    nf = [float(p) * (4096 * an.maj_totals(codes[c])[0] + -(-4096 // codes[c].g) * codes[c].r * an.maj_totals(codes[c])[1])
          for c, L, p in pts]
    ref = naive.run(pts, [128 * max(1, int(min(12800, budget / f)) // 128) for f in nf])
    print(f"naive reference: {time.time() - t0:.0f} s")
    sim = vlmc(pts, 1_000_000, "t5", chunk=20000)
    pv = []
    for c, L, p in pts:
        a, v = ref[(c, L, p)], sim[(c, L, float(p))]
        b = np.array([int(v["n_ce"]), int(v["n_due"]), int(v["n_sdc"])] if SDC else [int(v["n_ce"]), int(v["N"]) - int(v["n_ce"]), 0])
        m = np.array([a[:3], b])
        m = m[:, m.sum(axis=0) > 0]
        pval = chi2_contingency(m, correction=False)[1]
        pv.append(pval)
        na = a[:3].sum()
        rec("T5_naive", f"{c} L={L} p={p}", ("CE/DUE/SDC " if SDC else "CE/fail ") + "/".join(f"{x / 1e6:.4f}" for x in b[:3 if SDC else 2]),
            "/".join(f"{x / na:.4f}" for x in a[:3 if SDC else 2]), pval > 1e-3 and a[3] == 0, f"n={na}, chi2 p={pval:.3f}, skip violations {a[3]}")
        code = codes[c]
        nD, nC = an.maj_totals(code)
        mu = float(p) * (4096 * nD + -(-4096 // code.g) * code.r * nC) * na
        z = (a[4] - mu) / np.sqrt(mu)
        rec("T5_faults", f"{c} L={L} p={p}", f"{a[4] / na:.2f}/GEMV", f"{mu / na:.2f}", abs(z) < 4, f"z={z:+.2f}")

    with open(os.path.join(cm.RES_DIR, "validation.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["test", "point", "value", "reference", "verdict", "note"])
        w.writerows(rows)
    print("ALL PASS" if ok_all else "SOME FAILED")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
