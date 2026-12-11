"""Group-ABFT bit-plane engine for PuM 4096-term GEMV (request EXP-20261211-01).

Layout
------
One batch = 64 independent groups (E1) or 64 conditional samples (E2).
DATA lane (symbol i, group q) = i*64 + q  ->  word i, bit q   (planes (n, g))
CHECK lane (symbol j, group q) = j*64 + q ->  word j, bit q   (planes (n, r))
`n` is the instance axis: the nodes of one tree level (terms for products).

uPrograms and fault model come from the standard code
(source_code/PUM/maj_error_mc: bitsim.Compiled, bitsim.maj3, pipedram_uprog):
every MAJ result bit of every lane flips independently with probability p and
the flipped value is what all rows of that TRA receive.  `run_prog` is
bitsim.execute with an initial row state (needed to resume a multiplication
after a sub-multiplication check); selftest G0 checks it against bitsim.

Arithmetic per lane (request §2)
  DATA : product = multiplication_ab(8, 8) with SRC1 = x' (outer), SRC2 = W'
         tree level l add: addition(16 + l)
  CHECK: product = multiplication_ab(8, b), SRC1 = x', SRC2 = R''   (29b MAJ)
         or, ablation "sym": multiplication(b) with x' zero-extended (4b^2-3b)
         tree level l add: addition(b + 8 + l)
Values are UINT8 zero-point data (W' = W + 128, x' = x + 128), uniform random.

Checks (request §4) run on the host with exact integers; see `Sim.check`.
Fast path (request §6.1): a check where at most t of the g + r lanes are
*dirty* (a fault in this interval, or an uncorrected error inherited from a
child) is resolved by writing the exact partial sums back -- the decoder is
guaranteed to do the same.  A random SAMPLE_FRAC of those checks runs the real
decoder instead and asserts that result.  Checks with > t dirty lanes always
run the real decoder.  After a real decode a lane's dirty flag is exactly
"value != exact".  A random AUDIT_FRAC of clean checks is read back and
asserted to equal the exact values.
"""

import math
from typing import Dict, List, Optional

import numpy as np

import bitsim as bs
from bitsim import ALL_ONES, ONE, Compiled, maj3, sample_unique
from pipedram_uprog import uprogram
from uprog_ab import mul_ab_segments, multiplication_ab, seg_maj, seg_out_bits

from analytic import (DATA_BITS, KT, MUL_D, PROD_D, Code, add_c, add_d,
                      classes, log2i, maj_totals, q_any)
from decoder import (ACCEPT, CORRECT, DUE_AMBIG, DUE_NOSOL, DUE_RANGE,
                     Decoder)

G = 64
PLANE_WORDS = 16384           # words per plane array (128 KB), as maj_error_mc
SAMPLE_FRAC = 0.02            # fast-path checks re-run through the decoder
AUDIT_FRAC = 0.001            # clean checks read back and compared
U = np.uint64
SH = np.arange(64, dtype=np.uint64)
EMPTY = np.zeros(0, dtype=np.int64)

N_ERRBIN = 48                 # error histogram: log2|e| bins 0..47


# ---------------------------------------------------------------------------
# uProgram execution
# ---------------------------------------------------------------------------

_PROG: Dict[tuple, Compiled] = {}


def prog(kind: str, *a) -> Compiled:
    key = (kind,) + a
    c = _PROG.get(key)
    if c is None:
        if kind == "add":
            c = Compiled(uprogram("addition", a[0]))
        elif kind == "mul_sym":
            c = Compiled(uprogram("multiplication", a[0]))
        elif kind == "mul_ab":
            c = Compiled(multiplication_ab(a[0], a[1]))
        elif kind == "seg":
            c = Compiled(mul_ab_segments(a[0], a[1], a[2])[a[3]])
        else:
            raise KeyError(kind)
        _PROG[key] = c
    return c


def run_prog(p: Compiled, inputs, shape, inj, rows=None) -> dict:
    """bitsim.execute with an optional initial row state; returns all rows."""
    zero = np.zeros(shape, dtype=np.uint64)
    ones = np.full(shape, ALL_ONES, dtype=np.uint64)
    R = {} if rows is None else dict(rows)
    for kind, a, dsts in p.steps:
        if kind == "maj":
            v = maj3(R[a[0]], R[a[1]], R[a[2]])
            inj.inject(v)
        else:
            k = a[0]
            if k == "row":
                v = R[a[1]]
            elif k == "neg":
                v = ~R[a[1]]
            elif k == "in":
                pl = inputs.get(a[1], ())
                v = pl[a[2]] if a[2] < len(pl) else zero
            else:
                v = ones if a[1] else zero
        for name, neg in dsts:
            R[name] = ~v if neg else v
    return R


def dst(R: dict, nbits: int) -> List[np.ndarray]:
    """DST[0..nbits-1] as distinct writable arrays."""
    out, seen = [], set()
    for j in range(nbits):
        a = R[f"DST[{j}]"]
        if id(a) in seen or not a.flags.writeable:
            a = a.copy()
        seen.add(id(a))
        out.append(a)
    return out


# ---------------------------------------------------------------------------
# fault injectors (both record (instance, lane) of every fault)
# ---------------------------------------------------------------------------

class _Rec:
    def _flip(self, v, k, lane):
        flat = k * v.shape[1] + (lane >> 6)
        bits = np.left_shift(ONE, (lane & 63).astype(np.uint64))
        np.bitwise_xor.at(v.reshape(-1), flat, bits)
        self._k.append(k)
        self._l.append(lane)
        self.n_faults += k.size

    def take(self):
        if not self._k:
            return EMPTY, EMPTY
        k, l = np.concatenate(self._k), np.concatenate(self._l)
        self._k, self._l = [], []
        return k, l


class IIDInjector(_Rec):
    """bitsim.FaultInjector semantics (Binomial count per MAJ step, uniform
    positions over instance x lane) plus fault recording."""

    def __init__(self, rng, p, n_lanes):
        self.rng, self.p, self.L = rng, float(p), int(n_lanes)
        self.n_faults = 0
        self.n_sites = 0
        self._k, self._l = [], []

    def inject(self, v):
        assert v.shape[1] * 64 == self.L
        sites = v.shape[0] * self.L
        self.n_sites += sites
        if self.p <= 0.0:
            return
        f = int(self.rng.binomial(sites, self.p))
        if f == 0:
            return
        pos = sample_unique(self.rng, sites, f)
        k, lane = np.divmod(pos, self.L)
        self._flip(v, k, lane)


class SchedInjector(_Rec):
    """Deterministic faults: per lane, site index = (MAJ sites of earlier MAJ
    steps) + instance; a lane's sites enumerate all its MAJ results in the
    interval exactly once (total = self.off at the end)."""

    def __init__(self, sites, lanes, n_lanes):
        o = np.argsort(sites, kind="stable")
        self.s, self.l = np.asarray(sites)[o], np.asarray(lanes)[o]
        self.L = int(n_lanes)
        self.off = 0
        self.n_faults = 0
        self.n_sites = 0
        self._k, self._l = [], []

    def inject(self, v):
        assert v.shape[1] * 64 == self.L
        k_inst = v.shape[0]
        lo, hi = self.off, self.off + k_inst
        self.off = hi
        self.n_sites += k_inst * self.L
        a, b = np.searchsorted(self.s, [lo, hi], side="left")
        if a == b:
            return
        self._flip(v, self.s[a:b] - lo, self.l[a:b])


class NullInjector(_Rec):
    def __init__(self, n_lanes=0):
        self.n_faults = 0
        self.n_sites = 0
        self.L = n_lanes
        self._k, self._l = [], []

    def inject(self, v):
        self.n_sites += v.shape[0] * v.shape[1] * 64


# ---------------------------------------------------------------------------
# plane <-> value helpers (values shaped (n, sym, 64))
# ---------------------------------------------------------------------------

def to_planes(vals: np.ndarray, nbits: int) -> List[np.ndarray]:
    n, sym, _ = vals.shape
    v = vals.astype(np.uint64, copy=False)
    out = []
    for q in range(nbits):
        bits = ((v >> U(q)) & U(1)).astype(np.uint8)
        pk = np.packbits(bits, axis=-1, bitorder="little")          # (n, sym, 8)
        out.append(np.ascontiguousarray(pk).view(np.uint64).reshape(n, sym))
    return out


def from_planes(planes: List[np.ndarray]) -> np.ndarray:
    n, sym = planes[0].shape
    val = np.zeros((n, sym, 64), dtype=np.int64)
    for q, pl in enumerate(planes):
        bits = np.unpackbits(np.ascontiguousarray(pl).view(np.uint8), axis=-1,
                             bitorder="little").reshape(n, sym, 64)
        val |= bits.astype(np.int64) << q
    return val


def read_sparse(planes, nidx, grp) -> np.ndarray:
    """values of all symbols of (node nidx[k], group grp[k]) -> (N, sym)."""
    sh = grp.astype(np.uint64)[:, None]
    val = np.zeros((nidx.size, planes[0].shape[1]), dtype=np.int64)
    for q, pl in enumerate(planes):
        val |= (((pl[nidx] >> sh) & U(1)).astype(np.int64)) << q
    return val


def write_sparse(planes, nidx, sidx, grp, new) -> None:
    """set symbol (nidx, sidx) of group grp to `new` (all 1-D, same size)."""
    if nidx.size == 0:
        return
    sh = grp.astype(np.uint64)
    wd = planes[0].shape[1]
    key = nidx * wd + sidx
    for q, pl in enumerate(planes):
        cur = (pl[nidx, sidx] >> sh) & U(1)
        tgt = (new.astype(np.uint64) >> U(q)) & U(1)
        d = cur ^ tgt
        m = d != 0
        if m.any():
            np.bitwise_xor.at(pl.reshape(-1), key[m], d[m] << sh[m])


def x_planes(xT: np.ndarray, words: int) -> List[np.ndarray]:
    """x' (n, 64) uint8 broadcast to every symbol word -> 8 planes (n, words)."""
    out = []
    for q in range(DATA_BITS):
        bits = ((xT >> np.uint8(q)) & np.uint8(1))
        pk = np.ascontiguousarray(np.packbits(bits, axis=-1, bitorder="little")).view(np.uint64)
        out.append(np.ascontiguousarray(np.broadcast_to(pk, (xT.shape[0], words))))
    return out


def word_mask(bits: np.ndarray, words: int) -> np.ndarray:
    """(64,) bool per group -> (1, words) uint64 plane mask."""
    w = np.packbits(bits.astype(np.uint8), bitorder="little").view(np.uint64)
    return np.ascontiguousarray(np.broadcast_to(w.reshape(1, 1), (1, words)))


# ---------------------------------------------------------------------------
# tree node state
# ---------------------------------------------------------------------------

class Node:
    """n nodes of one tree level for the 64 groups of a batch.
    pD/pC: planes; gD (n,g,64) / gC (n,r,64) exact values; X (n,64) sum x';
    dD/dC dirty flags; inh (n,64) = an input child was dirty after its check."""
    __slots__ = ("pD", "pC", "gD", "gC", "X", "dD", "dC", "eD", "eC", "inh", "level", "nterms")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))

    @property
    def n(self):
        return self.gD.shape[0]


def stack(nodes: List[Node]) -> Node:
    cat = lambda xs: np.concatenate(xs, axis=0)
    a = nodes[0]
    return Node(pD=[cat([nd.pD[j] for nd in nodes]) for j in range(len(a.pD))],
                pC=[cat([nd.pC[j] for nd in nodes]) for j in range(len(a.pC))],
                gD=cat([nd.gD for nd in nodes]), gC=cat([nd.gC for nd in nodes]),
                X=cat([nd.X for nd in nodes]), dD=cat([nd.dD for nd in nodes]),
                dC=cat([nd.dC for nd in nodes]), eD=cat([nd.eD for nd in nodes]),
                eC=cat([nd.eC for nd in nodes]),
                inh=cat([nd.inh for nd in nodes]), level=a.level, nterms=a.nterms)


# ---------------------------------------------------------------------------
# statistics container
# ---------------------------------------------------------------------------

STAT_KEYS = [
    "groups", "outputs", "wrong", "wrong_flagged", "wrong_silent", "correct_flagged",
    "g_ce", "g_due", "g_sdc", "g_anywrong", "sumW2",
    "checks", "checks_dirty", "fast", "forced", "sampled", "sampled_ok", "audit", "audit_ok",
    "dec_calls", "st_accept", "st_correct", "st_due_nosol", "st_due_ambig", "st_due_range",
    "miscorrect", "undetected", "accept_clean",
    "dirty_syms_decoded", "fresh_syms_decoded", "masked_syms", "recovered_after_due",
    "faultsD", "faultsC", "sitesD", "sitesC",
]


def new_stats() -> dict:
    s = {k: 0 for k in STAT_KEYS}
    s["errhist"] = np.zeros((2, 2, N_ERRBIN), dtype=np.int64)   # [D/C][sign][log2|e|]
    s["errpow2"] = 0
    s["errsyms"] = 0
    s["wrong_hist"] = np.zeros(65, dtype=np.int64)              # wrong outputs per group
    return s


def merge_stats(a: dict, b: dict) -> dict:
    for k, v in b.items():
        if isinstance(v, np.ndarray):
            a[k] = a[k] + v
        elif isinstance(v, (int, float, np.integer, np.floating)):
            a[k] = a.get(k, 0) + v
    return a


# ---------------------------------------------------------------------------
# simulator
# ---------------------------------------------------------------------------

class Sim:
    """One code configuration; methods simulate batches of 64 groups."""

    def __init__(self, code: Optional[Code], L: float, p: float, rng, kt: int = KT,
                 x_outer: bool = True, data_only: bool = False, g_data: int = 8,
                 decoder: Optional[Decoder] = None):
        self.code = code
        self.prot = not data_only
        self.g = code.g if self.prot else g_data
        self.r = code.r if self.prot else 0
        self.t = code.t if self.prot else 0
        self.L = L
        self.p = float(p)
        self.rng = rng
        self.kt = kt
        self.levels = log2i(kt)
        self.x_outer = x_outer
        if self.prot:
            self.dec = decoder or Decoder(code.K, code.t)
            self.Kt = code.K.T.astype(np.int64)                # (g, r)
            self.off = 255 * code.Nneg.astype(np.int64)        # (r,)
            self.b = code.b
            self.prodC = code.prod_c()
            self.sym = code.check_mul == "sym"
        if L >= 1:
            self.m = log2i(int(L))
            self.s = None
            self.check_levels = set(range(self.m, self.levels + 1)) if self.prot else set()
        else:
            self.m = 0
            self.s = int(round(8 * L))
            self.check_levels = set(range(1, self.levels + 1))
        self.kb_max = max(1, 1 << int(math.floor(math.log2(max(1, PLANE_WORDS // self.g)))))
        self.st = new_stats()
        self.flags = np.zeros(G, dtype=bool)
        self.injD = self.injC = None
        self.inj_log = []
        self.sample_frac = SAMPLE_FRAC

    # ---- injectors ---------------------------------------------------------
    def set_inj(self, injD, injC):
        self.injD, self.injC = injD, injC
        self.inj_log.append((injD, injC))

    def iid(self):
        self.set_inj(IIDInjector(self.rng, self.p, 64 * self.g),
                     IIDInjector(self.rng, self.p, 64 * self.r) if self.prot else NullInjector())

    def _events(self, inj, n, sym):
        k, lane = inj.take()
        ev = np.zeros((n, sym, G), dtype=bool)
        if k.size:
            ev[k, lane >> 6, lane & 63] = True
        return ev

    # ---- data --------------------------------------------------------------
    def rand_w(self, n):
        return self.rng.integers(0, 256, size=(n, self.g, G), dtype=np.uint8)

    def check_weights(self, W):
        """R''_jk = sum_i k_ji W'_ik + 255 N-_j  -> (n, r, 64) int64."""
        R = np.einsum("ij,kiq->kjq", self.Kt, W.astype(np.int64))
        return R + self.off[None, :, None]

    # ---- products (level 0) ------------------------------------------------
    def products(self, W, xT) -> Node:
        """W (n, g, 64) uint8, xT (n, 64) uint8 -> product node(s) (with the
        sub-multiplication checks when L < 1)."""
        n = W.shape[0]
        g, r = self.g, self.r
        x64 = xT.astype(np.int64)
        gD = W.astype(np.int64) * x64[:, None, :]
        Wpl = to_planes(W, DATA_BITS)
        xD = x_planes(xT, g)
        if self.prot:
            R = self.check_weights(W)
            gC = R * x64[:, None, :]
            Rpl = to_planes(R, self.b)
            xC = x_planes(xT, r)
        else:
            gC = np.zeros((n, 0, G), dtype=np.int64)
        shD, shC = (n, g), (n, r)
        inD = {"SRC1": xD, "SRC2": Wpl} if self.x_outer else {"SRC1": Wpl, "SRC2": xD}
        node = Node(gD=gD, gC=gC, X=x64.copy(), level=0, nterms=1,
                    inh=np.zeros((n, G), dtype=bool))
        if self.s is None:
            RD = run_prog(prog("mul_ab", 8, 8), inD, shD, self.injD)
            node.pD = dst(RD, PROD_D)
            node.dD = self._events(self.injD, n, g)
            if self.prot:
                inC = {"SRC1": xC, "SRC2": Rpl}
                if self.sym:
                    RC = run_prog(prog("mul_sym", self.b), inC, shC, self.injC)
                    node.pC = dst(RC, 2 * self.b)
                else:
                    RC = run_prog(prog("mul_ab", 8, self.b), inC, shC, self.injC)
                    node.pC = dst(RC, self.prodC)
                node.dC = self._events(self.injC, n, r)
            else:
                node.pC, node.dC = [], np.zeros((n, 0, G), dtype=bool)
            node.eD, node.eC = node.dD.copy(), node.dC.copy()
            if 0 in self.check_levels:
                self.check(node, hiD=255 * 255)
            return node
        # ---- L < 1: segments of s outer loops, check after each -------------
        s = self.s
        inC = {"SRC1": xC, "SRC2": Rpl}
        rowsD = rowsC = None
        dD = np.zeros((n, g, G), dtype=bool)
        dC = np.zeros((n, r, G), dtype=bool)
        for q in range(8 // s):
            RD = run_prog(prog("seg", 8, 8, s, q), inD, shD, self.injD, rowsD)
            RC = run_prog(prog("seg", 8, self.b, s, q), inC, shC, self.injC, rowsC)
            jend = q * s + s - 1
            node.pD = dst(RD, seg_out_bits(8, s, q))
            node.pC = dst(RC, seg_out_bits(self.b, s, q))
            evD, evC = self._events(self.injD, n, g), self._events(self.injC, n, r)
            node.dD, node.dC = dD | evD, dC | evC
            node.eD, node.eC = evD & ~dD, evC & ~dC
            xm = x64 & ((1 << (jend + 1)) - 1)
            node.gD = W.astype(np.int64) * xm[:, None, :]
            node.gC = R * xm[:, None, :]
            node.X = xm
            self.check(node, hiD=255 * ((1 << (jend + 1)) - 1))
            dD, dC = node.dD, node.dC
            rowsD = {f"DST[{j}]": a for j, a in enumerate(node.pD)}
            rowsC = {f"DST[{j}]": a for j, a in enumerate(node.pC)}
        node.gD, node.gC, node.X = gD, gC, x64.copy()
        return node

    # ---- one tree level ----------------------------------------------------
    def merge(self, nd: Node, l: int, sib: Optional[Node] = None,
              left: Optional[np.ndarray] = None, check: bool = True) -> Node:
        """nd at level l-1 -> level l.  Without `sib`: pairwise-adjacent merge
        of nd's nodes.  With `sib` (E2 path): merge nd (1 node) with the exact
        sibling; `left[q]` = nd is the left child (SRC1) for group q."""
        g, r = self.g, self.r
        wD = PROD_D + l
        wC = (self.prodC + l) if self.prot else 0
        if sib is None:
            h = nd.n // 2
            aD = [np.ascontiguousarray(pl[0::2]) for pl in nd.pD[:wD]]
            bD = [np.ascontiguousarray(pl[1::2]) for pl in nd.pD[:wD]]
            aC = [np.ascontiguousarray(pl[0::2]) for pl in nd.pC[:wC]]
            bC = [np.ascontiguousarray(pl[1::2]) for pl in nd.pC[:wC]]
            gD = nd.gD[0::2] + nd.gD[1::2]
            gC = nd.gC[0::2] + nd.gC[1::2]
            X = nd.X[0::2] + nd.X[1::2]
            dD0 = nd.dD[0::2] | nd.dD[1::2]
            dC0 = nd.dC[0::2] | nd.dC[1::2]
        else:
            h = 1
            mD, mC = word_mask(left, g), word_mask(left, r)
            sel = lambda A, B, M: [(a & M) | (b & ~M) for a, b in zip(A, B)]
            pad = lambda P, w, sh: list(P[:w]) + [np.zeros(sh, dtype=np.uint64)] * (w - len(P[:w]))
            cD, sD = pad(nd.pD, wD, (1, g)), pad(sib.pD, wD, (1, g))
            cC, sC = pad(nd.pC, wC, (1, r)), pad(sib.pC, wC, (1, r))
            aD, bD = sel(cD, sD, mD), sel(sD, cD, mD)
            aC, bC = sel(cC, sC, mC), sel(sC, cC, mC)
            gD, gC, X = nd.gD + sib.gD, nd.gC + sib.gC, nd.X + sib.X
            dD0, dC0 = nd.dD, nd.dC
        RD = run_prog(prog("add", wD), {"SRC1": aD, "SRC2": bD}, (h, g), self.injD)
        out = Node(gD=gD, gC=gC, X=X, level=l, nterms=nd.nterms * 2)
        out.pD = dst(RD, wD)
        evD = self._events(self.injD, h, g)
        out.dD = dD0 | evD
        if self.prot:
            RC = run_prog(prog("add", wC), {"SRC1": aC, "SRC2": bC}, (h, r), self.injC)
            out.pC = dst(RC, wC)
            evC = self._events(self.injC, h, r)
            out.dC = dC0 | evC
        else:
            out.pC, out.dC = [], np.zeros((h, 0, G), dtype=bool)
            evC = out.dC
        if self.s is None and l <= self.m:              # still inside the first interval
            out.eD, out.eC = out.dD.copy(), out.dC.copy()
        else:
            out.eD, out.eC = evD & ~dD0, evC & ~dC0
        out.inh = dD0.any(axis=1) | dC0.any(axis=1)
        if check and l in self.check_levels:
            self.check(out, hiD=255 * 255 * out.nterms)
        return out

    # ---- subtree over n terms (E1 whole GEMV, E2 leaf event) -----------------
    def subtree(self, nterms: int, xT_all: np.ndarray, top_check: bool = True) -> Node:
        """Products of `nterms` fresh terms and their adjacent pairwise tree,
        in K-blocks of kb terms (block subtree, then levels above the block
        roots); same additions as the global tree.  xT_all (nterms, 64)."""
        kb = min(nterms, self.kb_max)
        roots = []
        top = log2i(nterms)
        for b0 in range(0, nterms, kb):
            W = self.rand_w(kb)
            nd = self.products(W, xT_all[b0:b0 + kb])
            for l in range(1, log2i(kb) + 1):
                nd = self.merge(nd, l, check=(l < top or top_check))
            roots.append(nd)
        nd = roots[0] if len(roots) == 1 else stack(roots)
        for l in range(log2i(kb) + 1, top + 1):
            nd = self.merge(nd, l, check=(l < top or top_check))
        return nd

    # ---- host check / correction -------------------------------------------
    def verify_all_checks(self, nd: Node) -> None:
        """G1 mode: syndrome of *every* check (dense read-back) must be 0 and
        every value exact when nothing is dirty."""
        yv = from_planes(nd.pD)                           # (n, g, 64)
        cv = from_planes(nd.pC)
        s = (np.einsum("ij,nqi->nqj", self.Kt, yv.transpose(0, 2, 1))
             + self.off[None, None, :] * nd.X[:, :, None] - cv.transpose(0, 2, 1))
        clean = ~(nd.dD.any(axis=1) | nd.dC.any(axis=1))  # (n, 64)
        self.st["g1_checks"] = self.st.get("g1_checks", 0) + int(clean.sum())
        self.st["g1_syn_nonzero"] = self.st.get("g1_syn_nonzero", 0) + int((s.any(axis=2) & clean).sum())
        bad = ((yv != nd.gD).any(axis=1) | (cv != nd.gC).any(axis=1)) & clean
        self.st["g1_value_mismatch"] = self.st.get("g1_value_mismatch", 0) + int(bad.sum())

    def check(self, nd: Node, hiD: int) -> None:
        st, t, g, r = self.st, self.t, self.g, self.r
        n = nd.n
        if getattr(self, "verify_all", False):
            self.verify_all_checks(nd)
        st["checks"] += n * G
        cnt = nd.dD.sum(axis=1, dtype=np.int32) + nd.dC.sum(axis=1, dtype=np.int32)
        flat = cnt.reshape(-1)
        dirty = np.flatnonzero(flat)
        clean_n = flat.size - dirty.size
        # audit a few clean checks
        if clean_n and AUDIT_FRAC > 0:
            na = int(self.rng.binomial(clean_n, AUDIT_FRAC))
            if na:
                cl = np.flatnonzero(flat == 0)
                pick = cl[sample_unique(self.rng, cl.size, min(na, cl.size))]
                ni, gi = np.divmod(pick, G)
                yv = read_sparse(nd.pD, ni, gi)
                ok = (yv == nd.gD[ni, :, gi]).all(axis=1)
                if r:
                    ok &= (read_sparse(nd.pC, ni, gi) == nd.gC[ni, :, gi]).all(axis=1)
                st["audit"] += ni.size
                st["audit_ok"] += int(ok.sum())
                if not ok.all():
                    raise AssertionError("clean check with a value != exact (dirty tracking bug)")
        if dirty.size == 0:
            return
        st["checks_dirty"] += dirty.size
        c = flat[dirty]
        fast = dirty[c <= t]
        forced = dirty[c > t]
        samp_mask = self.rng.random(fast.size) < self.sample_frac
        samp = fast[samp_mask]
        rest = fast[~samp_mask]
        st["fast"] += fast.size
        st["forced"] += forced.size
        st["sampled"] += samp.size
        # ---- fast path: restore dirty symbols to the exact values ----------
        if rest.size:
            rm = np.zeros(n * G, dtype=bool)
            rm[rest] = True
            rm = rm.reshape(n, G)
            st["recovered_after_due"] += int((rm & nd.inh).sum())
            for planes, gold, dirt in ((nd.pD, nd.gD, nd.dD), (nd.pC, nd.gC, nd.dC)):
                if dirt.shape[1] == 0:
                    continue
                ni, si, gi = np.nonzero(dirt & rm[:, None, :])
                write_sparse(planes, ni, si, gi, gold[ni, si, gi])
                dirt[ni, si, gi] = False
        # ---- real decoder ----------------------------------------------------
        dec = np.concatenate([forced, samp])
        if dec.size == 0:
            return
        is_samp = np.zeros(dec.size, dtype=bool)
        is_samp[forced.size:] = True
        ni, gi = np.divmod(dec, G)
        yv = read_sparse(nd.pD, ni, gi)                   # (N, g)
        cv = read_sparse(nd.pC, ni, gi)                   # (N, r)
        yg = nd.gD[ni, :, gi]
        cg = nd.gC[ni, :, gi]
        o = self.off[None, :] * nd.X[ni, gi][:, None]
        s = self.dec.syndrome(yv, cv, o)
        stat, w, e = self.dec.decode(s)
        ny, nc = yv - e[:, :g], cv - e[:, g:]
        wC = len(nd.pC)
        corr = stat == CORRECT
        inr = ((ny >= 0) & (ny <= hiD)).all(axis=1) & ((nc >= 0) & (nc < (1 << wC))).all(axis=1)
        stat = stat.copy()
        stat[corr & ~inr] = DUE_RANGE
        corr = stat == CORRECT
        fy = np.where(corr[:, None], ny, yv)
        fc = np.where(corr[:, None], nc, cv)
        due = (stat == DUE_NOSOL) | (stat == DUE_AMBIG) | (stat == DUE_RANGE)
        np.logical_or.at(self.flags, gi, due)
        # stats
        st["dec_calls"] += dec.size
        for code, key in ((ACCEPT, "st_accept"), (CORRECT, "st_correct"), (DUE_NOSOL, "st_due_nosol"),
                          (DUE_AMBIG, "st_due_ambig"), (DUE_RANGE, "st_due_range")):
            st[key] += int((stat == code).sum())
        exact_after = (fy == yg).all(axis=1) & (fc == cg).all(axis=1)
        raw_exact = (yv == yg).all(axis=1) & (cv == cg).all(axis=1)
        st["miscorrect"] += int((corr & ~exact_after).sum())
        st["undetected"] += int(((stat == ACCEPT) & ~raw_exact).sum())
        st["accept_clean"] += int(((stat == ACCEPT) & raw_exact).sum())
        dmask_D = nd.dD[ni, :, gi]
        dmask_C = nd.dC[ni, :, gi]
        st["dirty_syms_decoded"] += int(dmask_D.sum() + dmask_C.sum())
        fD, fC = nd.eD[ni, :, gi], nd.eC[ni, :, gi]       # faulted in this interval only
        st["fresh_syms_decoded"] += int(fD.sum() + fC.sum())
        st["masked_syms"] += int((fD & (yv == yg)).sum() + (fC & (cv == cg)).sum())
        st["recovered_after_due"] += int((nd.inh[ni, gi] & exact_after).sum())
        self._errhist(yv - yg, cv - cg)
        if is_samp.any():
            ok = exact_after[is_samp]
            st["sampled_ok"] += int(ok.sum())
            if not ok.all():
                raise AssertionError("fast-path check (<= t dirty lanes) not decoded exactly")
        # write back and update dirty flags
        chD = np.nonzero(fy != yv)
        write_sparse(nd.pD, ni[chD[0]], chD[1], gi[chD[0]], fy[chD])
        if r:
            chC = np.nonzero(fc != cv)
            write_sparse(nd.pC, ni[chC[0]], chC[1], gi[chC[0]], fc[chC])
        nd.dD[ni, :, gi] = fy != yg
        nd.dC[ni, :, gi] = fc != cg

    def _errhist(self, eD, eC):
        st = self.st
        for t_i, e in ((0, eD), (1, eC)):
            ev = e[e != 0]
            if ev.size == 0:
                continue
            a = np.abs(ev)
            lg = np.minimum(np.floor(np.log2(a.astype(np.float64))).astype(np.int64), N_ERRBIN - 1)
            sg = (ev < 0).astype(np.int64)
            np.add.at(st["errhist"], (t_i, sg, lg), 1)
            st["errsyms"] += ev.size
            st["errpow2"] += int(((a & (a - 1)) == 0).sum())

    # ---- finish one batch: compare root DATA with exact ---------------------
    def finish(self, root: Node) -> None:
        st = self.st
        y = from_planes(root.pD)[0]                       # (g, 64)
        wrong = y != root.gD[0]                           # (g, 64)
        Wg = wrong.sum(axis=0)
        f = self.flags
        st["groups"] += G
        st["outputs"] += G * self.g
        st["wrong"] += int(Wg.sum())
        st["sumW2"] += int((Wg.astype(np.int64) ** 2).sum())
        st["wrong_flagged"] += int(Wg[f].sum())
        st["wrong_silent"] += int(Wg[~f].sum())
        st["correct_flagged"] += int((self.g - Wg[f]).sum())
        st["g_due"] += int(f.sum())
        st["g_sdc"] += int(((~f) & (Wg > 0)).sum())
        st["g_ce"] += int(((~f) & (Wg == 0)).sum())
        st["g_anywrong"] += int((Wg > 0).sum())
        np.add.at(st["wrong_hist"], np.minimum(Wg, 64), 1)
        for iD, iC in self.inj_log:
            st["faultsD"] += iD.n_faults
            st["faultsC"] += iC.n_faults
            st["sitesD"] += iD.n_sites
            st["sitesC"] += iC.n_sites
        self.inj_log = []
        self.flags = np.zeros(G, dtype=bool)

    # =======================================================================
    # E1: direct MC, one batch = 64 full groups (or GEMV slices sharing x)
    # =======================================================================
    def e1_batch(self, x_shared: Optional[np.ndarray] = None) -> None:
        self.iid()
        if x_shared is None:
            xT = self.rng.integers(0, 256, size=(self.kt, G), dtype=np.uint8)
        else:
            xT = np.ascontiguousarray(np.broadcast_to(x_shared[:, None], (self.kt, G)))
        root = self.subtree(self.kt, xT)
        self.finish(root)

    # =======================================================================
    # E2: conditional MC for one check-interval class
    # =======================================================================
    def sibling(self, level: int) -> Node:
        """Exact node over 2^level fresh terms for every group (planes too)."""
        n = 1 << level
        W = self.rng.integers(0, 256, size=(G, n, self.g), dtype=np.uint8)
        x = self.rng.integers(0, 256, size=(G, n), dtype=np.uint8)
        y = np.matmul(x[:, None, :].astype(np.float64), W.astype(np.float64))[:, 0, :]
        y = np.rint(y).astype(np.int64).T                 # (g, 64)
        X = x.sum(axis=1, dtype=np.int64)                 # (64,)
        return self.exact_node(y, X, level)

    def exact_node(self, y, X, level, wD=None, wC=None) -> Node:
        c = self.Kt.T @ y + self.off[:, None] * X[None, :]
        wD = wD or (PROD_D + level)
        wC = wC or (self.prodC + level)
        return Node(pD=to_planes(y[None], wD), pC=to_planes(c[None], wC),
                    gD=y[None].copy(), gC=c[None].copy(), X=X[None].copy(),
                    dD=np.zeros((1, self.g, G), dtype=bool), dC=np.zeros((1, self.r, G), dtype=bool),
                    eD=np.zeros((1, self.g, G), dtype=bool), eC=np.zeros((1, self.r, G), dtype=bool),
                    inh=np.zeros((1, G), dtype=bool), level=level, nterms=1 << level)

    def _cond_faults(self, cls: dict, tab_cache: dict):
        """Sample the faulted lane set |F| >= t+1 and the faults of every lane
        in F (count ~ Binomial(N, p) | >= 1, uniform positions)."""
        rng, g, r, t = self.rng, self.g, self.r, self.t
        qD, qC = q_any(cls["N_D"], self.p), q_any(cls["N_C"], self.p)
        key = ("joint", cls["name"])
        if key not in tab_cache:
            from scipy.stats import binom
            pd = binom.pmf(np.arange(g + 1), g, qD)
            pc = binom.pmf(np.arange(r + 1), r, qC)
            J = np.outer(pd, pc)
            kk = np.add.outer(np.arange(g + 1), np.arange(r + 1))
            J[kk < t + 1] = 0.0
            J /= J.sum()
            tab_cache[key] = np.cumsum(J.reshape(-1))
        cdf = tab_cache[key]
        idx = np.minimum(np.searchsorted(cdf, rng.random(G), side="right"), cdf.size - 1)
        kD, kC = np.divmod(idx, r + 1)
        rkD = np.argsort(np.argsort(rng.random((g, G)), axis=0), axis=0)
        rkC = np.argsort(np.argsort(rng.random((r, G)), axis=0), axis=0)
        FD = rkD < kD[None, :]
        FC = rkC < kC[None, :]
        out = []
        for F, N in ((FD, cls["N_D"]), (FC, cls["N_C"])):
            si, gi = np.nonzero(F)
            lanes = si * 64 + gi
            key = ("cnt", N)
            if key not in tab_cache:
                from scipy.stats import binom
                nmax = int(N * self.p + 12 * math.sqrt(N * self.p + 1) + 12)
                nmax = min(nmax, N)
                pm = binom.pmf(np.arange(1, nmax + 1), N, self.p)
                tab_cache[key] = np.cumsum(pm / pm.sum())
            ccdf = tab_cache[key]
            cnt = 1 + np.minimum(np.searchsorted(ccdf, rng.random(lanes.size), side="right"),
                                 ccdf.size - 1)
            sites, ls = [], []
            one = cnt == 1
            if one.any():
                sites.append(rng.integers(0, N, size=int(one.sum())))
                ls.append(lanes[one])
            for ln, c in zip(lanes[~one], cnt[~one]):
                sites.append(sample_unique(rng, N, int(c)))
                ls.append(np.full(int(c), ln, dtype=np.int64))
            out.append((np.concatenate(sites) if sites else EMPTY,
                        np.concatenate(ls) if ls else EMPTY, F))
        return out

    def e2_batch(self, cls: dict, tab_cache: dict) -> dict:
        """One batch of 64 conditional samples of class `cls` -> per-batch
        event-check info (stats accumulate in self.st)."""
        (sD, lD, FD), (sC, lC, FC) = self._cond_faults(cls, tab_cache)
        g, r = self.g, self.r
        self.set_inj(SchedInjector(sD, lD, 64 * g), SchedInjector(sC, lC, 64 * r))
        lev = cls["level"]
        # ---- event interval ------------------------------------------------
        if cls["name"].startswith("mulseg"):
            W = self.rand_w(1)
            xT = self.rng.integers(0, 256, size=(1, G), dtype=np.uint8)
            nd = self._mul_from_seg(W, xT, cls, FD, FC)
        elif cls["name"].startswith("merge"):
            two = stack([self.sibling(lev - 1), self.sibling(lev - 1)])
            nd = self.merge(two, lev, check=False)
            self._event_check(nd, cls, FD, FC)
        else:                                              # leaf ("mul" for L = 1)
            xT = self.rng.integers(0, 256, size=(1 << lev, G), dtype=np.uint8)
            if lev:
                nd = self.subtree(1 << lev, xT, top_check=False)
            else:
                cl, self.check_levels = self.check_levels, set()
                nd = self.products(self.rand_w(1), xT)
                self.check_levels = cl
            self._event_check(nd, cls, FD, FC)
        # ---- path to the root (fresh IID faults, exact siblings) ------------
        self.iid()
        for l in range(lev + 1, self.levels + 1):
            sib = self.sibling(l - 1)
            left = self.rng.random(G) < 0.5
            nd = self.merge(nd, l, sib=sib, left=left)
        self.finish(nd)

    def _event_check(self, nd: Node, cls: dict, FD, FC) -> None:
        """Check of the event node; asserts the per-lane MAJ site count."""
        assert self.injD.off == cls["N_D"], (self.injD.off, cls["N_D"])
        assert self.injC.off == cls["N_C"], (self.injC.off, cls["N_C"])
        # dirty = faulted lanes F (inputs of the interval are exact)
        assert (nd.dD[0] == FD).all() and (nd.dC[0] == FC).all()
        hiD = 255 * 255 * nd.nterms
        self.check(nd, hiD=hiD)

    def _mul_from_seg(self, W, xT, cls, FD, FC) -> Node:
        """L < 1 event: segment q0 of one term's multiplication under the
        scheduled injector (state before it = exact partial product), check,
        then the remaining segments with IID faults and their checks."""
        g, r, s = self.g, self.r, self.s
        q0 = cls["seg"]
        x64 = xT.astype(np.int64)
        R = self.check_weights(W)
        Wpl, Rpl = to_planes(W, DATA_BITS), to_planes(R, self.b)
        xD, xC = x_planes(xT, g), x_planes(xT, r)
        inD, inC = {"SRC1": xD, "SRC2": Wpl}, {"SRC1": xC, "SRC2": Rpl}
        rowsD = rowsC = None
        if q0 > 0:
            jprev = q0 * s - 1
            xm = x64 & ((1 << (jprev + 1)) - 1)
            pv = to_planes(W.astype(np.int64) * xm[:, None, :], 8 + jprev + 1)
            pc = to_planes(R * xm[:, None, :], self.b + jprev + 1)
            rowsD = {f"DST[{j}]": a for j, a in enumerate(pv)}
            rowsC = {f"DST[{j}]": a for j, a in enumerate(pc)}
        node = Node(level=0, nterms=1, inh=np.zeros((1, G), dtype=bool))
        dD = np.zeros((1, g, G), dtype=bool)
        dC = np.zeros((1, r, G), dtype=bool)
        for q in range(q0, 8 // s):
            if q == q0 + 1:
                self.iid()
            RD = run_prog(prog("seg", 8, 8, s, q), inD, (1, g), self.injD, rowsD)
            RC = run_prog(prog("seg", 8, self.b, s, q), inC, (1, r), self.injC, rowsC)
            jend = q * s + s - 1
            node.pD = dst(RD, seg_out_bits(8, s, q))
            node.pC = dst(RC, seg_out_bits(self.b, s, q))
            evD, evC = self._events(self.injD, 1, g), self._events(self.injC, 1, r)
            node.dD, node.dC = dD | evD, dC | evC
            node.eD, node.eC = evD & ~dD, evC & ~dC
            xm = x64 & ((1 << (jend + 1)) - 1)
            node.gD = W.astype(np.int64) * xm[:, None, :]
            node.gC = R * xm[:, None, :]
            node.X = xm
            hiD = 255 * ((1 << (jend + 1)) - 1)
            if q == q0:
                assert cls["N_D"] == seg_maj(8, s, q) and cls["N_C"] == seg_maj(self.b, s, q)
                assert self.injD.off == cls["N_D"] and self.injC.off == cls["N_C"]
                assert (node.dD[0] == FD).all() and (node.dC[0] == FC).all()
            self.check(node, hiD=hiD)
            dD, dC = node.dD, node.dC
            rowsD = {f"DST[{j}]": a for j, a in enumerate(node.pD)}
            rowsC = {f"DST[{j}]": a for j, a in enumerate(node.pC)}
        node.gD = W.astype(np.int64) * x64[:, None, :]
        node.gC = R * x64[:, None, :]
        node.X = x64.copy()
        return node
