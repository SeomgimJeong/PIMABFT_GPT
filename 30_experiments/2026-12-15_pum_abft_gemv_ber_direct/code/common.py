"""Shared settings: grid, data files, config writer for vlmc."""
import os
import numpy as np
import analytic as an

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "runs", "2026-12-15_pum_abft_gemv_ber_direct"))
RES_DIR = os.path.normpath(os.path.join(HERE, "..", "results"))
G_LIST = [4, 8, 12, 16, 32]
CODES = [f"{f}_g{g}" for f in ("DEC", "TEC", "QEC") for g in G_LIST]
L_ORDER = ["1/8", "1/4", "1/2"] + [str(x) for x in an.L_MAIN]
P_STR = ["1e-11", "2e-11", "5e-11", "1e-10", "2e-10", "5e-10", "1e-9", "2e-9", "5e-9",
         "1e-8", "2e-8", "5e-8", "1e-7", "2e-7", "5e-7", "1e-6", "2e-6", "5e-6", "1e-5", "2e-5", "5e-5", "1e-4"]
N_TRIALS = 10_000_000
SEED = 20261215
DATA_SEED = 1
NX = 16


def lval(L):
    a = L.split("/")
    return float(a[0]) / float(a[1]) if len(a) == 2 else int(L)


def write_data():
    """One fixed W' (4096 x 4096) and 16 x vectors, uniform uint8."""
    fw, fx = os.path.join(RUN_DIR, "W.bin"), os.path.join(RUN_DIR, "x.bin")
    if not (os.path.exists(fw) and os.path.exists(fx)):
        os.makedirs(RUN_DIR, exist_ok=True)
        rng = np.random.default_rng(DATA_SEED)
        rng.integers(0, 256, size=(4096, 4096), dtype=np.uint8).tofile(fw)
        rng.integers(0, 256, size=(NX, 4096), dtype=np.uint8).tofile(fx)
    return fw, fx


def write_config(path, points):
    codes = an.load_codes()
    with open(path, "w") as f:
        for n in CODES:
            c = codes[n]
            f.write(f"code {n} {c.t} {c.r} {c.g} {c.b} " + " ".join(str(int(v)) for v in c.K.ravel()) + "\n")
        for c, L, p in points:
            f.write(f"point {c} {L} {p}\n")


def all_points():
    return [("UNPROTECTED", "-", p) for p in P_STR] + [(c, L, p) for c in CODES for L in L_ORDER for p in P_STR]


def gemv_fail_formula(code, L, p):
    """P(some check interval of the GEMV has > t faulted lanes); the last
    partial group (g = 12) has only its real DATA lanes."""
    full, rest = divmod(4096, code.g)
    lg = 0.0
    for c in an.classes(code, lval(L)):
        qD, qC = an.q_any(c["N_D"], p), an.q_any(c["N_C"], p)
        for ng, ge in ((full, code.g), (1 if rest else 0, rest)):
            if ng:
                d = an.count_pmf(ge, qD, code.r, qC)
                bad, good = d[code.t + 1:].sum(), d[:code.t + 1].sum()
                lg += ng * c["n_c"] * (np.log1p(-bad) if bad < 0.5 else (np.log(good) if good > 0 else -700.0))
    return float(-np.expm1(lg))
