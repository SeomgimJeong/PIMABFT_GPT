"""Codes, check schedule, and the L-aware count model (port of rel3.cs).

Check schedule (request §3), K = 4096 terms, tree levels 1..12:
  L >= 1 (L = 2^m): first check at tree level m (after every L-term subtree),
                    then after every merge (levels m+1 .. 12, root included).
  L <  1 (L = s/8): inside the multiplication, after every s outer loops of the
                    x-outer multiplier; then every merge (levels 1..12).

Check-interval classes (request §6.2) -- one entry per class:
  name, level (tree level of the checked node), n_c (checks per group),
  N_D / N_C (MAJ per DATA / CHECK lane inside the interval), anc_D (DATA MAJ of
  the merges above the node, used by the count model's "DUE then corrupted
  later" term), seg (multiplication segment index for L < 1 classes).

Count model (rel3.cs): every MAJ fault corrupts its lane's symbol (no
masking); a check with <= t corrupted symbols corrects them exactly, > t
leaves them wrong.  Exact Poisson-binomial with two lane types (DATA, CHECK).
"""

import json
import math
import os
from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np

KT = 4096
LEVELS = 12
DATA_BITS = 8
MUL_D = 232                    # 8x8 multiplication MAJ (x outer)
PROD_D = 16                    # DATA product width
# 1-2-5 per decade, 1e-9 .. 1e-4 (extension of EXP-20261211-01, which used 1e-6 .. 1e-4)
# literals (not m * 10**e): seeds hash the float bits, and 5 * 10.0**-6 != 5e-6
P_LIST = [1e-9, 2e-9, 5e-9, 1e-8, 2e-8, 5e-8, 1e-7, 2e-7, 5e-7,
          1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4]
L_MAIN = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
L_SUB = [0.125, 0.25, 0.5]
L_ALL = L_SUB + L_MAIN         # index used in seeds (request §6.5)

HERE = os.path.dirname(os.path.abspath(__file__))
MATRICES_JSON = os.path.join(HERE, "matrices.json")

MAIN_CODES = ["SEC_g4", "SEC_g8", "SEC_g16", "SEC_g32",
              "DEC_g4", "DEC_g8", "DEC_g16", "DEC_g32",
              "TEC_g4", "TEC_g8", "TEC_g12", "TEC_g16",
              "QEC_g4", "QEC_g8"]


@dataclass
class Code:
    name: str
    t: int
    r: int
    g: int
    K: np.ndarray                  # (r, g) int64
    b: int                         # CHECK weight width (batch_width_bits)
    check_mul: str = "asym"        # "asym" = 8 x b (x outer), "sym" = b x b
    Nneg: np.ndarray = field(default=None)

    def __post_init__(self):
        self.K = np.asarray(self.K, dtype=np.int64)
        assert self.K.shape == (self.r, self.g)
        self.Nneg = np.where(self.K < 0, -self.K, 0).sum(axis=1).astype(np.int64)
        # R''_jk = sum_i k_ji W'_ik + 255 N-_j  lies in [0, 255 * rowL1_j]
        l1 = np.abs(self.K).sum(axis=1)
        need = max(int(255 * v).bit_length() for v in l1)
        assert need <= self.b, (self.name, need, self.b)

    @property
    def label(self) -> str:
        return self.name if self.check_mul == "asym" else f"{self.name}_symmul"

    # MAJ of one CHECK-lane multiplication
    def mul_c(self) -> int:
        b = self.b
        return 29 * b if self.check_mul == "asym" else 4 * b * b - 3 * b

    # CHECK product width carried into the tree (adds use b+8+l)
    def prod_c(self) -> int:
        return self.b + DATA_BITS


def load_codes(path: str = MATRICES_JSON) -> Dict[str, Code]:
    with open(path) as f:
        js = json.load(f)
    out = {}
    for m in js["matrices"]:
        out[m["name"]] = Code(m["name"], m["t"], m["r"], m["g"], m["K"],
                              m["batch_width_bits"])
    return out


def with_mul(code: Code, check_mul: str) -> Code:
    return Code(code.name, code.t, code.r, code.g, code.K.copy(), code.b, check_mul)


def add_d(l: int) -> int:
    return 3 * (PROD_D + l)


def add_c(code: Code, l: int) -> int:
    return 3 * (code.prod_c() + l)


def log2i(L: int) -> int:
    m = L.bit_length() - 1
    assert 1 << m == L
    return m


def classes(code: Code, L: float, kt: int = KT) -> List[dict]:
    """Check-interval classes of one group (see module docstring)."""
    levels = log2i(kt)
    out = []
    anc = lambda l0: sum(add_d(l) for l in range(l0 + 1, levels + 1))
    if L >= 1:
        L = int(L)
        m = log2i(L)
        nD = MUL_D * L + sum((L >> l) * add_d(l) for l in range(1, m + 1))
        nC = code.mul_c() * L + sum((L >> l) * add_c(code, l) for l in range(1, m + 1))
        out.append(dict(name="leaf" if m else "mul", level=m, n_c=kt // L, N_D=nD,
                        N_C=nC, anc_D=anc(m), seg=None))
        first = m + 1
    else:
        s = int(round(8 * L))
        assert code.check_mul == "asym"
        for q in range(8 // s):
            nD = (8 + 32 * (s - 1)) if q == 0 else 32 * s
            nC = (code.b + 4 * code.b * (s - 1)) if q == 0 else 4 * code.b * s
            out.append(dict(name=f"mulseg{q}", level=0, n_c=kt, N_D=nD, N_C=nC,
                            anc_D=anc(0), seg=q))
        first = 1
    for l in range(first, levels + 1):
        out.append(dict(name=f"merge{l}", level=l, n_c=kt >> l, N_D=add_d(l),
                        N_C=add_c(code, l), anc_D=anc(l), seg=None))
    return out


def checks_per_group(L: float, kt: int = KT) -> int:
    if L >= 1:
        return 2 * kt // int(L) - 1
    s = int(round(8 * L))
    return kt * 8 // s + kt - 1


def maj_totals(code: Code, kt: int = KT):
    levels = log2i(kt)
    nD = kt * MUL_D + sum((kt >> l) * add_d(l) for l in range(1, levels + 1))
    nC = kt * code.mul_c() + sum((kt >> l) * add_c(code, l) for l in range(1, levels + 1))
    return nD, nC


def maj_overhead(code: Code, kt: int = KT) -> float:
    nD, nC = maj_totals(code, kt)
    return code.r / code.g * nC / nD


# ---------------------------------------------------------------------------
# probabilities
# ---------------------------------------------------------------------------

def q_any(n: float, p: float) -> float:
    if p <= 0 or n <= 0:
        return 0.0
    return -math.expm1(n * math.log1p(-p))


def count_pmf(n1: int, q1: float, n2: int, q2: float) -> np.ndarray:
    """pmf of (#hit among n1 lanes w.p. q1) + (#hit among n2 lanes w.p. q2)."""
    d = np.zeros(n1 + n2 + 1)
    d[0] = 1.0
    c = 0
    for i in range(n1 + n2):
        q = q1 if i < n1 else q2
        c += 1
        d[1:c + 1] = d[1:c + 1] * (1 - q) + d[0:c] * q
        d[0] *= (1 - q)
    return d


def at_least(k: int, n1: int, q1: float, n2: int, q2: float) -> float:
    d = count_pmf(n1, q1, n2, q2)
    if k <= 0:
        return 1.0
    # sum the small tail directly (avoids 1 - (1 - tiny) cancellation)
    return float(d[k:].sum())


def class_probs(code: Code, L: float, p: float, kt: int = KT) -> List[dict]:
    """Per class: qD, qC, P(A_c) = P(>= t+1 of g+r lanes corrupted), and the
    count-model per-output failure term `own`."""
    t, g, r = code.t, code.g, code.r
    res = []
    for c in classes(code, L, kt):
        qD, qC, qA = q_any(c["N_D"], p), q_any(c["N_C"], p), q_any(c["anc_D"], p)
        PA = at_least(t + 1, g, qD, r, qC)
        own = qD * at_least(t, g - 1, qD, r, qC) + (1 - qD) * at_least(t + 1, g - 1, qD, r, qC) * qA
        res.append(dict(c, qD=qD, qC=qC, P_A=PA, own=own))
    return res


def count_model(code: Code, L: float, p: float, kt: int = KT) -> dict:
    cl = class_probs(code, L, p, kt)
    log_ok = 0.0
    lam = 0.0
    for c in cl:
        own = min(c["own"], 1 - 1e-16)
        log_ok += c["n_c"] * math.log1p(-own)
        lam += c["n_c"] * c["P_A"]
    groups = kt / code.g
    p_out = -math.expm1(log_ok)
    return dict(lambda_group=lam, p_out=p_out, p_kernel=-math.expm1(-groups * lam),
                maj_overhead=maj_overhead(code, kt), checks_per_group=checks_per_group(L, kt),
                partial_reads_per_output=checks_per_group(L, kt) * (1 + code.r / code.g),
                classes=cl)


def unprotected_p_out(p: float) -> float:
    nD, _ = maj_totals(Code("x", 1, 2, 4, [[1, 1, 2, 2], [1, -1, 1, -1]], 11))
    return q_any(nD, p)
