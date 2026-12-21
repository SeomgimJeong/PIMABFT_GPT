"""Independent reference for vlmc.cpp: no shortcut at all.

Every MAJ site of the GEMV is drawn as an IID Bernoulli(p) (count per class ~
Binomial(sites, p), then distinct uniform sites), every fault is applied to the
value of its operation, and *every* check interval that holds an error is decoded
with the decoder of the 2026-12-11 experiments (decoder.py).  No early exit.
Also counts checks with <= t faulted lanes and a clean input whose decode was not
exact ("skip_violation", must be 0): the property vlmc.cpp relies on.

SDC = False (default, like vlmc without --sdc): no decoding.  An interval with > t
wrong lanes fails the GEMV, one with <= t is corrected; failures are counted as DUE.
"""
import sys
import zlib
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import analytic as an
import common as cm
from decoder import CORRECT, Decoder, DUE_AMBIG, DUE_NOSOL

W = X = None
DEC = {}
SDC = False


def _init():
    global W, X
    fw, fx = cm.write_data()
    W = np.fromfile(fw, dtype=np.uint8).reshape(4096, 4096)
    X = np.fromfile(fx, dtype=np.uint8).reshape(cm.NX, 4096)


def value(code, off, grp, lane, a, b, x):
    """Exact value of lane's partial sum over terms [a, b)."""
    g = code.g
    xs = x[a:b].astype(np.int64)
    rows = W[grp * g:min(grp * g + g, 4096), a:b].astype(np.int64)
    if lane < g:
        return int(rows[lane] @ xs) if lane < rows.shape[0] else 0
    j = lane - g
    return int((code.K[j, :rows.shape[0]] @ rows + off[j]) @ xs)


def gemv(rng, code, dec, classes, p):
    g, r, t, b = code.g, code.r, code.t, code.b
    off = 255 * code.Nneg
    x = X[rng.integers(cm.NX)]
    ng = -(-4096 // g)
    flagged, viol, nf = set(), 0, 0
    res = {}
    for c in classes:
        lv, seg = c["level"], c["seg"]
        name = c["name"]
        if name.startswith("merge"):
            kind, up = "merge", 1
        else:
            kind, up = ("seg" if seg is not None else "leaf"), 0
        if seg is not None:
            nseg = sum(1 for k in classes if k["seg"] is not None)
            s = 8 // nseg
            jend = seg * s + s - 1
            xm = x & ((1 << (jend + 1)) - 1)
        err = defaultdict(lambda: np.zeros(g + r, dtype=np.int64))
        for (grp, idx), e in res.items():
            err[(grp, idx >> up)] += e
        inherited = set(err)
        hit = defaultdict(set)
        for chk in (0, 1):
            N = c["N_C"] if chk else c["N_D"]
            lanes = ng * r if chk else 4096
            sites = lanes * c["n_c"] * N
            F = rng.binomial(sites, p)
            s_ = set()
            while len(s_) < F:
                s_.add(int(rng.integers(sites)))
            nf += F
            hist = defaultdict(list)
            for v in sorted(s_):
                lane, rem = divmod(v, c["n_c"] * N)
                idx, o = divmod(rem, N)
                grp, ln = divmod(lane, r if chk else g)
                ln += g if chk else 0
                e = err[(grp, idx)]
                hit[(grp, idx)].add(ln)
                wp = b + 8 if chk else 16
                if kind == "merge":
                    cur = value(code, off, grp, ln, idx << lv, (idx + 1) << lv, x) + int(e[ln])
                    width, key = wp + lv, None
                elif kind == "seg":
                    cur = value(code, off, grp, ln, idx, idx + 1, xm) + int(e[ln])
                    width, key = (b if chk else 8) + jend + 1, None
                else:
                    Lw, mul = 1 << lv, (29 * b if chk else 232)
                    if o < mul * Lw:
                        l, node = 0, o // mul
                    else:
                        o -= mul * Lw
                        l = 1
                        while o >= (Lw >> l) * 3 * (wp + l):
                            o -= (Lw >> l) * 3 * (wp + l)
                            l += 1
                        node = o // (3 * (wp + l))
                    node += (idx << lv) >> l
                    below = sum(d for (l0, n0, d) in hist[(grp, idx, ln)] if n0 >> (l - l0) == node)
                    cur = value(code, off, grp, ln, node << l, (node + 1) << l, x) + below
                    width, key = wp + l, (l, node)
                assert 0 <= cur < (1 << width), (kind, lv, cur, width)
                bit = int(rng.integers(width))
                d = (cur ^ (1 << bit)) - cur
                e[ln] += d
                if key:
                    hist[(grp, idx, ln)].append((*key, d))
        res = {}
        keys = [k for k in err if err[k].any()]
        if not keys:
            continue
        if not SDC:
            flagged |= {k[0] for k in keys if np.count_nonzero(err[k]) > t}
            continue
        E = np.array([err[k] for k in keys])
        st, _, eh = dec.decode(E @ dec.H.T)
        hi = 255 * ((1 << (jend + 1)) - 1) if kind == "seg" else (255 * 255) << lv
        hc = 1 << (b + jend + 1 if kind == "seg" else b + 8 + lv)
        for i, k in enumerate(keys):
            e, due = E[i], st[i] in (DUE_NOSOL, DUE_AMBIG)
            if st[i] == CORRECT:
                a, z = (k[1], k[1] + 1) if kind == "seg" else (k[1] << lv, (k[1] + 1) << lv)
                ne = e - eh[i]
                if ne.any():
                    for ln in range(g + r):
                        y = value(code, off, k[0], ln, a, z, xm if kind == "seg" else x) + int(ne[ln])
                        due |= y < 0 or (y > hi if ln < g else y >= hc)
                if not due:
                    e = ne
            if due:
                flagged.add(k[0])
            if k not in inherited and len(hit[k]) <= t and (due or e.any()):
                viol += 1
            if e.any():
                res[k] = e
    if flagged:
        return 1, viol, nf
    for (grp, _), e in res.items():
        if e[:min(g, 4096 - grp * g)].any():
            return 2, viol, nf
    return 0, viol, nf


def _job(a):
    name, L, p, n, k = a
    code = an.load_codes()[name]
    dec = DEC.get(name)
    cl = an.classes(code, cm.lval(L))
    rng = np.random.default_rng([99, zlib.crc32(f"{name}|{L}|{p}".encode()), k])
    out = np.zeros(5, dtype=np.int64)
    for _ in range(n):
        o, v, f = gemv(rng, code, dec, cl, float(p))
        out[o] += 1
        out[3] += v
        out[4] += f
    return (name, L, p), out


def run(points, n, procs=64):
    """n = trials per point (list) -> {(code, L, p): [CE, DUE, SDC, skip_violations, faults]}"""
    codes = an.load_codes()
    for c in ({q[0] for q in points} - set(DEC)) if SDC else ():
        DEC[c] = Decoder(codes[c].K, codes[c].t)
    jobs = [(c, L, p, m // 128, k) for (c, L, p), m in zip(points, n) for k in range(128)]
    tot = defaultdict(lambda: np.zeros(5, dtype=np.int64))
    with Pool(procs, initializer=_init) as pool:
        for k, o in pool.imap_unordered(_job, jobs):
            tot[k] += o
    return tot


if __name__ == "__main__":
    cm.write_data()
    print(dict(run([tuple(sys.argv[1:4])], [int(sys.argv[4])])))
