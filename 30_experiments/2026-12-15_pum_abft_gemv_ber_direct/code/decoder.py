"""Exact integer syndrome decoder for the group code H = [K | -I_r] (request §4).

Symbols: DATA 0..g-1 (column K[:, i]), CHECK g..g+r-1 (column -e_j).
Syndrome s = K y^ + o - c^ (o = 255 N- X offset, supplied by the caller).

decode(s):
  s == 0                      -> ACCEPT (no change)
  w = 1..t: every support S of size w; solve H_S e_S = s exactly.  A solution
  counts if all r equations hold and every component is a nonzero integer.
  The smallest w with exactly one solution wins -> CORRECT (error vector e);
  two or more solutions at that w -> DUE_AMBIG; none up to t -> DUE_NOSOL.
The caller applies y = y^ - e_D, c = c^ - e_C and the range check (DUE_RANGE).

Implementation: per support, w rows R_S with det(H_S[R_S]) != 0 are fixed in
advance; the unique candidate is e = adj(H_S[R_S]) s[R_S] / det, accepted iff
det divides every component and the remaining equations hold.  Vectorised over
all supports of one weight and all pending syndromes, in int64 (bounds checked;
the rare out-of-range candidates are re-checked with Python integers).
"""

from itertools import combinations
from typing import List

import numpy as np

ACCEPT, CORRECT, DUE_NOSOL, DUE_AMBIG, DUE_RANGE = 0, 1, 2, 3, 4
STATUS_NAMES = {ACCEPT: "accept", CORRECT: "correct", DUE_NOSOL: "due_nosol",
                DUE_AMBIG: "due_ambig", DUE_RANGE: "due_range"}

_E_LIMIT = 1 << 44          # |candidate| beyond this -> exact Python re-check


def _det(M: List[List[int]]) -> int:
    """Exact determinant (Bareiss)."""
    n = len(M)
    A = [list(map(int, row)) for row in M]
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    A[k], A[i] = A[i], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def _adj(M: List[List[int]]) -> List[List[int]]:
    n = len(M)
    if n == 1:
        return [[1]]
    adj = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = [[M[a][b] for b in range(n) if b != j] for a in range(n) if a != i]
            adj[j][i] = (-1) ** (i + j) * _det(minor)
    return adj


class Decoder:
    def __init__(self, K: np.ndarray, t: int):
        K = np.asarray(K, dtype=np.int64)
        self.r, self.g = K.shape
        self.t = t
        self.n = self.g + self.r
        self.H = np.hstack([K, -np.eye(self.r, dtype=np.int64)])
        self.levels = []
        Hl = self.H.tolist()
        for w in range(1, t + 1):
            sups, rows, adjs, dets, HS = [], [], [], [], []
            for S in combinations(range(self.n), w):
                cols = [[Hl[i][c] for c in S] for i in range(self.r)]
                for R in combinations(range(self.r), w):
                    sub = [cols[i] for i in R]
                    d = _det(sub)
                    if d != 0:
                        break
                else:
                    raise ValueError(f"support {S}: H_S has rank < {w}")
                sups.append(S)
                rows.append(R)
                adjs.append(_adj(sub))
                dets.append(d)
                HS.append(cols)
            self.levels.append(dict(
                w=w, sup=np.array(sups, dtype=np.int64), rows=np.array(rows, dtype=np.int64),
                adj=np.array(adjs, dtype=np.int64), det=np.array(dets, dtype=np.int64),
                HS=np.array(HS, dtype=np.int64)))
            assert max(abs(x) for a in adjs for row in a for x in row) < (1 << 20)

    def syndrome(self, y: np.ndarray, c: np.ndarray, o: np.ndarray) -> np.ndarray:
        """y (N, g), c (N, r), o (N, r) int64 -> s (N, r)."""
        return y @ self.H[:, :self.g].T + o - c

    def decode(self, s: np.ndarray):
        """s (N, r) int64 -> status (N,), w (N,), e (N, g+r) int64."""
        s = np.asarray(s, dtype=np.int64)
        N = s.shape[0]
        status = np.full(N, DUE_NOSOL, dtype=np.int8)
        wsel = np.zeros(N, dtype=np.int8)
        e = np.zeros((N, self.n), dtype=np.int64)
        if N == 0:
            return status, wsel, e
        assert np.abs(s).max() < (1 << 52), "syndrome out of int64-safe range"
        zero = ~s.any(axis=1)
        status[zero] = ACCEPT
        pend = np.flatnonzero(~zero)
        for lv in self.levels:
            if pend.size == 0:
                break
            sp = s[pend]                                   # (P, r)
            w = lv["w"]
            sr = sp[:, lv["rows"]]                         # (P, U, w)
            adj, det = lv["adj"], lv["det"]
            num = np.zeros(sr.shape, dtype=np.int64)
            for i in range(w):
                acc = num[:, :, i]
                for j in range(w):
                    acc += adj[None, :, i, j] * sr[:, :, j]
            d = det[None, :, None]
            ok = (num % d == 0).all(axis=2)
            cand = num // d
            ok &= (cand != 0).all(axis=2)
            big = (np.abs(cand) >= _E_LIMIT).any(axis=2)
            safe = np.where(big[:, :, None], 0, cand)
            res_ok = np.ones(ok.shape, dtype=bool)
            HS = lv["HS"]                                  # (U, r, w)
            for rho in range(self.r):
                acc = np.zeros(ok.shape, dtype=np.int64)
                for j in range(w):
                    acc += HS[None, :, rho, j] * safe[:, :, j]
                res_ok &= acc == sp[:, rho][:, None]
            match = ok & ~big & res_ok
            # exact re-check of oversized candidates
            for pi, ui in zip(*np.nonzero(ok & big)):
                ev = [int(x) for x in cand[pi, ui]]
                if all(sum(int(HS[ui, rho, j]) * ev[j] for j in range(w)) == int(sp[pi, rho])
                       for rho in range(self.r)):
                    match[pi, ui] = True
            cnt = match.sum(axis=1)
            one = cnt == 1
            if one.any():
                idx = pend[one]
                u = match[one].argmax(axis=1)
                status[idx] = CORRECT
                wsel[idx] = w
                sup = lv["sup"][u]                         # (n1, w)
                vals = cand[one, u]                        # (n1, w)
                for j in range(w):
                    e[idx, sup[:, j]] = vals[:, j]
            amb = cnt >= 2
            status[pend[amb]] = DUE_AMBIG
            wsel[pend[amb]] = w
            pend = pend[cnt == 0]
        return status, wsel, e
