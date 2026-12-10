"""Kernel models: MAJ counts from pipeDRAM uPrograms + functional MC chunks.

Kernel kinds (selected by the `kernel` key of a setting)
---------------------------------------------------------
eltwise : one pipeDRAM operation applied to `elements` independent SIMD
          elements (e.g. ADD8 = addition at 8 bits).  One output per element.
dot     : K-term dot product = gemv with M = 1.
gemv    : y = W x, W is M x K.  Mapping follows pipeDRAM's gemm workload
          (workloads/gemm/gemm.c): for every output, an element-wise
          BBOP_MUL over the K terms followed by an ADD reduction
          (bbop_op_red).  Each output owns its own K multiplications and its
          own reduction, so outputs never share a MAJ.
          * product  : multiplication(bits) uProgram -> 2*bits-bit product
          * reduction: "tree"   pairwise adder tree (adjacent pairs, an odd
                                node passes through to the next level)
                       "serial" acc = acc + product_k, k = 1..K-1
          * add width: "exact"  smallest width that cannot overflow
                                (tree level l: 2*bits + l bits)
                       int      fixed width for every add (e.g. 32 = INT32
                                accumulation); products are truncated to it
          pipeDRAM's multiplication is unsigned, so data are unsigned
          `data_bits`-bit values (an INT8 GEMV runs as UINT8 with zero-point
          offsets whose correction terms are computed outside PuM).

MAJ count of a kernel = sum over its uProgram invocations of
(#AP + #coalesced AAP); see pipedram_uprog.py.
"""

import math
from typing import Dict, List

import numpy as np

import bitsim as bs
from pipedram_uprog import get_operation, maj_count, primitive_counts

# ---------------------------------------------------------------------------
# operations whose pipeDRAM uProgram is functionally exact
# (exhaustively checked for n = 1..8 in selftest.py).  The remaining ones
# (min, max, if_then_else, abs, bitweave, bitcount) are timing traces in
# pipeDRAM: their MAJ count is used as is, but they are count-model only.
# ---------------------------------------------------------------------------

def _msb(a, n):
    t = a.dtype.type
    return (a >> t(n - 1)) & t(1)


def _mask(a, n):
    t = a.dtype.type
    return a & t((1 << n) - 1) if n < 8 * a.dtype.itemsize else a


def _parity(a, n):
    t = a.dtype.type
    x = np.zeros_like(a)
    for b in range(n):
        x ^= (a >> t(b)) & t(1)
    return x


# op -> (golden(A, B, n), out_bits(n), needs_B, B_nonzero).
# A and B arrive in the smallest unsigned dtype that holds the result
# (FUNCTIONAL_OPS are evaluated through `golden_eltwise`).
FUNCTIONAL_OPS = {
    "addition":        (lambda a, b, n: _mask(a + b, n), lambda n: n, True, False),
    "subtraction":     (lambda a, b, n: _mask(a - b, n), lambda n: n, True, False),
    "multiplication":  (lambda a, b, n: a * b, lambda n: 2 * n, True, False),
    "division":        (lambda a, b, n: a // b, lambda n: n, True, True),
    "greater":         (lambda a, b, n: a > b, lambda n: 1, True, False),
    "greater_equal":   (lambda a, b, n: a >= b, lambda n: 1, True, False),
    "equal":           (lambda a, b, n: a == b, lambda n: 1, True, False),
    "and_reduction":   (lambda a, b, n: a == a.dtype.type((1 << n) - 1), lambda n: 1, False, False),
    "or_reduction":    (lambda a, b, n: a != 0, lambda n: 1, False, False),
    "xor_reduction":   (lambda a, b, n: _parity(a, n), lambda n: 1, False, False),
    "greater_equal_0": (lambda a, b, n: _msb(a, n) == 0, lambda n: 1, False, False),
    "greater_than_0":  (lambda a, b, n: (_msb(a, n) == 0) & (a != 0), lambda n: 1, False, False),
    "relu":            (lambda a, b, n: np.where(_msb(a, n) == 1, a.dtype.type(0), a), lambda n: n, False, False),
}


def golden_eltwise(op, a, b, n):
    """Exact result of `op` on n-bit unsigned operands, as unsigned integers."""
    golden, outb, needs_b, _ = FUNCTIONAL_OPS[op]
    dt = _uint_dtype(max(n, outb(n)))
    a = a.astype(dt, copy=False)
    b = b.astype(dt, copy=False) if needs_b else None
    r = np.asarray(golden(a, b, n))
    return r.astype(_uint_dtype(outb(n)), copy=False)

# output width of every pipeDRAM op (for count-model bookkeeping)
_OUT_BITS = {
    "addition": lambda n: n, "subtraction": lambda n: n,
    "multiplication": lambda n: 2 * n, "division": lambda n: n,
    "greater": lambda n: 1, "greater_equal": lambda n: 1, "equal": lambda n: 1,
    "min": lambda n: n, "max": lambda n: n, "abs": lambda n: n,
    "relu": lambda n: n, "if_then_else": lambda n: n,
    "and_reduction": lambda n: 1, "or_reduction": lambda n: 1,
    "xor_reduction": lambda n: 1, "greater_equal_0": lambda n: 1,
    "greater_than_0": lambda n: 1, "bitweave": lambda n: 1,
    "bitcount": lambda n: n.bit_length(),
}

_ALIASES = {"add": "addition", "sub": "subtraction", "mul": "multiplication",
            "div": "division", "gt": "greater", "ge": "greater_equal",
            "eq": "equal"}

SETTING_KEYS = {"name", "kernel", "op", "bits", "elements", "M", "K",
                "data_bits", "reduce", "acc_bits", "desc", "trials", "models"}

# Functional runs process lanes in sub-batches and GEMV products in K-blocks so
# that one plane array holds about PLANE_WORDS uint64 words (128 KB).  Small
# planes stay in cache: with 64 workers this is ~8x faster than whole-kernel
# planes, which are limited by DRAM bandwidth and page faults.
PLANE_WORDS = 16384
MAX_KBLOCK = 256


def _uint_dtype(bits: int):
    if bits <= 8:
        return np.uint8
    if bits <= 16:
        return np.uint16
    if bits <= 32:
        return np.uint32
    return np.uint64


def _rand_uint(rng, bits, size, low=0):
    dt = _uint_dtype(bits)
    if bits >= 64:
        v = rng.integers(0, np.iinfo(np.uint64).max, size=size, dtype=np.uint64,
                         endpoint=True)
        return np.maximum(v, np.uint64(low)) if low else v
    return rng.integers(low, 1 << bits, size=size, dtype=dt)


class Kernel:
    """Common interface (see EltwiseKernel / GemvKernel)."""
    kind = ""
    name = ""
    desc = ""
    outputs = 1               # output elements per kernel invocation (trial)
    out_bits = 0              # bits per output element
    maj_per_output = 0        # MAJ in the cone of one output (no sharing)
    breakdown: List[Dict] = []
    functional_ok = False
    functional_why = ""

    @property
    def maj_total(self) -> int:
        return self.outputs * self.maj_per_output

    # work of one functional trial in "MAJ x lane" units (+ data generation
    # and comparison, ~64 units per output lane); used for chunk sizing
    def functional_cost(self) -> float:
        return float(self.maj_total) + 64.0 * self.outputs

    def functional_chunk(self, rng, p, trials) -> Dict:
        raise NotImplementedError

    def describe(self) -> Dict:
        return {"setting": self.name, "kernel": self.kind, "desc": self.desc,
                "outputs": self.outputs, "out_bits": self.out_bits,
                "maj_per_output": self.maj_per_output,
                "maj_per_kernel": self.maj_total,
                "functional_ok": self.functional_ok,
                "functional_note": self.functional_why}


class _ChunkAcc:
    """Per-lane corruption / fault flags and counters of one functional chunk."""

    def __init__(self, trials, outputs):
        self.trials, self.outputs = int(trials), int(outputs)
        n = self.trials * self.outputs
        self.bad = np.zeros(n, dtype=bool)
        self.faulted = np.zeros(n, dtype=bool)
        self.n_faults = 0
        self.n_sites = 0
        self.wrong_bits = 0

    def add(self, s0, bad, inj, wrong_bits):
        n = bad.size
        self.bad[s0:s0 + n] = bad
        self.faulted[s0:s0 + n] = inj.faulted
        self.n_faults += inj.n_faults
        self.n_sites += inj.n_sites
        self.wrong_bits += int(wrong_bits)

    def result(self):
        bad = self.bad.reshape(self.trials, self.outputs)
        flt = self.faulted.reshape(self.trials, self.outputs)
        if np.any(bad & ~flt):
            raise AssertionError("corrupted output without any injected MAJ fault")
        return {
            "trials": self.trials,
            "corrupt_trials": int(bad.any(axis=1).sum()),
            "corrupt_outputs": int(bad.sum()),
            "faulted_trials": int(flt.any(axis=1).sum()),
            "faulted_outputs": int(flt.sum()),
            "injected_faults": int(self.n_faults),
            "wrong_bits": int(self.wrong_bits),
            "maj_sites_per_output": self.n_sites / self.bad.size,
        }


# ---------------------------------------------------------------------------
# element-wise kernel
# ---------------------------------------------------------------------------

class EltwiseKernel(Kernel):
    kind = "eltwise"

    def __init__(self, name, op, bits, elements=1, data_bits=None, desc=""):
        op = _ALIASES.get(op, op)
        get_operation(op)                         # validates the name
        self.name, self.op, self.bits = name, op, int(bits)
        self.elements = int(elements)
        self.data_bits = int(data_bits) if data_bits else self.bits
        if not (1 <= self.data_bits <= self.bits):
            raise ValueError(f"{name}: data_bits must be in 1..bits")
        self.outputs = self.elements
        self.out_bits = _OUT_BITS[op](self.bits)
        m = maj_count(op, self.bits)
        self.maj_per_output = m
        pc = primitive_counts(op, self.bits)
        self.breakdown = [dict(component=op, op=op, bits=self.bits,
                               count_per_output=1, maj_each=m,
                               ap_each=pc["ap"], coalesced_each=pc["aap_coalesced"])]
        self.desc = desc or f"{op} {self.bits}-bit x {self.elements} element(s)"
        if op not in FUNCTIONAL_OPS:
            self.functional_why = (f"pipeDRAM '{op}' uProgram is a timing trace, "
                                   "not functionally exact; count model only")
        elif self.out_bits > 64:
            self.functional_why = (f"output width {self.out_bits} bits > 64 is not "
                                   "supported by the functional model")
        else:
            self.functional_ok = True

    def functional_chunk(self, rng, p, trials):
        _, _, needs_b, b_nonzero = FUNCTIONAL_OPS[self.op]
        n, db = self.bits, self.data_bits
        acc = _ChunkAcc(trials, self.elements)
        L = acc.bad.size
        sub = 64 * PLANE_WORDS                                   # lanes per sub-batch
        for s0 in range(0, L, sub):
            ls = min(sub, L - s0)
            wd = bs.n_words(ls)
            a = _rand_uint(rng, db, ls)
            b = _rand_uint(rng, db, ls, low=1 if b_nonzero else 0) if needs_b else None
            inputs = {"SRC1": [pl.reshape(1, wd) for pl in bs.planes_from_values(a, db)]}
            if needs_b:
                inputs["SRC2"] = [pl.reshape(1, wd) for pl in bs.planes_from_values(b, db)]
            inj = bs.FaultInjector(rng, p, ls)
            got = bs.run_op(self.op, n, inputs, (1, wd), inj, self.out_bits)
            want = bs.planes_from_values(golden_eltwise(self.op, a, b, n), self.out_bits)
            bad, wrong_bits = bs.compare_planes(got, want, ls)
            acc.add(s0, bad, inj, wrong_bits)
        return acc.result()


# ---------------------------------------------------------------------------
# GEMV / dot kernel
# ---------------------------------------------------------------------------

class GemvKernel(Kernel):
    kind = "gemv"

    def __init__(self, name, M, K, bits=8, data_bits=None, reduce="tree",
                 acc_bits="exact", desc="", kind="gemv"):
        self.kind = kind
        self.name, self.M, self.K, self.bits = name, int(M), int(K), int(bits)
        self.data_bits = int(data_bits) if data_bits else self.bits
        if not (1 <= self.data_bits <= self.bits):
            raise ValueError(f"{name}: data_bits must be in 1..bits")
        if reduce not in ("tree", "serial"):
            raise ValueError(f"{name}: reduce must be 'tree' or 'serial'")
        self.reduce = reduce
        self.acc_bits = acc_bits if acc_bits == "exact" else int(acc_bits)
        self.prod_bits = 2 * self.bits
        self.outputs = self.M

        # reduction plan ---------------------------------------------------
        adds_by_width: Dict[int, int] = {}
        self.levels = []          # tree: (n_add, passthru, width)
        self.serial_widths = []   # serial: width of add k (k = 1..K-1)
        if reduce == "tree":
            cnt, lvl = self.K, 0
            while cnt > 1:
                lvl += 1
                n_add, pas = cnt // 2, cnt % 2
                w = self.prod_bits + lvl if self.acc_bits == "exact" else self.acc_bits
                self.levels.append((n_add, pas, w))
                adds_by_width[w] = adds_by_width.get(w, 0) + n_add
                cnt = n_add + pas
        else:
            for k in range(1, self.K):
                w = (self.prod_bits + math.ceil(math.log2(k + 1))
                     if self.acc_bits == "exact" else self.acc_bits)
                self.serial_widths.append(w)
                adds_by_width[w] = adds_by_width.get(w, 0) + 1

        if self.K == 1:
            self.out_bits = (self.prod_bits if self.acc_bits == "exact"
                             else min(self.prod_bits, self.acc_bits))
        elif reduce == "tree":
            self.out_bits = self.levels[-1][2]
        else:
            self.out_bits = self.serial_widths[-1]

        mul_m = maj_count("multiplication", self.bits)
        mul_pc = primitive_counts("multiplication", self.bits)
        bd = [dict(component="mul", op="multiplication", bits=self.bits,
                   count_per_output=self.K, maj_each=mul_m,
                   ap_each=mul_pc["ap"], coalesced_each=mul_pc["aap_coalesced"])]
        if reduce == "tree":
            for lvl, (n_add, _, w) in enumerate(self.levels, 1):
                pc = primitive_counts("addition", w)
                bd.append(dict(component=f"add_L{lvl}", op="addition", bits=w,
                               count_per_output=n_add, maj_each=pc["maj"],
                               ap_each=pc["ap"], coalesced_each=pc["aap_coalesced"]))
        else:
            for w in sorted(adds_by_width):
                pc = primitive_counts("addition", w)
                bd.append(dict(component=f"add_w{w}", op="addition", bits=w,
                               count_per_output=adds_by_width[w], maj_each=pc["maj"],
                               ap_each=pc["ap"], coalesced_each=pc["aap_coalesced"]))
        self.breakdown = bd
        self.maj_per_output = sum(r["count_per_output"] * r["maj_each"] for r in bd)
        self.functional_ok = self.out_bits <= 63
        if not self.functional_ok:
            self.functional_why = (f"output width {self.out_bits} bits > 63 is not "
                                   "supported by the functional model")
        acc = "exact-width" if self.acc_bits == "exact" else f"{self.acc_bits}-bit"
        shape = f"{self.K}-term dot" if kind == "dot" else f"{self.M}x{self.K} GEMV"
        self.desc = desc or (f"{shape}, MUL{self.bits} + {reduce} {acc} ADD, "
                             f"UINT{self.data_bits} data")

    # ---- functional model -------------------------------------------------
    #
    # Lanes are (trial, output) pairs, lane = t * M + i.  They are processed in
    # sub-batches of 64 * wd_sub lanes, and the K products of a sub-batch in
    # blocks of kb = 2^b consecutive terms.  The pairwise-adjacent tree is
    # evaluated as the b-level subtree of every block followed by the levels
    # above the block roots.  Node boundaries at level l are multiples of 2^l,
    # so this performs exactly the same additions (same operands, same widths,
    # same pass-through nodes) as the global tree of the count model.

    def _blocking(self):
        kb = 1
        while kb * 2 <= min(self.K, MAX_KBLOCK):
            kb *= 2
        return kb, max(1, PLANE_WORDS // kb)

    def _width(self, lvl):
        return self.prod_bits + lvl if self.acc_bits == "exact" else self.acc_bits

    def _tree(self, cur, lvl, inj, wd):
        """Pairwise-adjacent reduction of the nodes along axis 0, starting at
        tree level `lvl`, until a single node is left."""
        while cur[0].shape[0] > 1:
            n = cur[0].shape[0]
            n_add, pas = n // 2, n % 2
            w = self._width(lvl)
            use = cur[:w]
            a = [np.ascontiguousarray(pl[0:2 * n_add:2]) for pl in use]
            b = [np.ascontiguousarray(pl[1:2 * n_add:2]) for pl in use]
            s = bs.run_op("addition", w, {"SRC1": a, "SRC2": b}, (n_add, wd), inj, w)
            if pas:
                zero = np.zeros((1, wd), dtype=np.uint64)
                s = [np.concatenate((s[j], use[j][n - 1:n] if j < len(use) else zero),
                                    axis=0) for j in range(w)]
            cur = s
            lvl += 1
        return cur

    def _x_planes(self, x_all, s0, ls, kb0, kbn, db):
        """Planes of the broadcast input x for lanes [s0, s0+ls), terms kb0.."""
        M = self.M
        wd = bs.n_words(ls)
        if M % 64 == 0 and s0 % 64 == 0:
            # every word lies inside one trial: word = all-ones or all-zeros
            t_word = (s0 + 64 * np.arange(wd)) // M
            xw = x_all[t_word, kb0:kb0 + kbn].T.astype(np.uint64)      # (kbn, wd)
            return [np.zeros_like(xw) - ((xw >> np.uint64(b)) & np.uint64(1))
                    for b in range(db)]
        t_idx = (s0 + np.arange(ls)) // M
        xv = np.ascontiguousarray(x_all[t_idx, kb0:kb0 + kbn].T)
        return bs.planes_from_values(xv, db)

    def functional_chunk(self, rng, p, trials):
        T, M, K, db = trials, self.M, self.K, self.data_bits
        acc = _ChunkAcc(T, M)
        L = acc.bad.size
        kb, wd_sub = self._blocking()
        top_level = kb.bit_length()           # first level above the block roots
        pdt = _uint_dtype(2 * db)
        x_all = _rand_uint(rng, db, (T, K))
        for s0 in range(0, L, 64 * wd_sub):
            ls = min(64 * wd_sub, L - s0)
            wd = bs.n_words(ls)
            t_idx = (s0 + np.arange(ls)) // M
            inj = bs.FaultInjector(rng, p, ls)
            y = np.zeros(ls, dtype=np.uint64)
            roots, acc_planes = [], None
            for kb0 in range(0, K, kb):
                kbn = min(kb, K - kb0)
                wv = _rand_uint(rng, db, (kbn, ls))                     # W[t, i, k]
                xv = x_all[t_idx, kb0:kb0 + kbn].T                       # x[t, k]
                y += (wv.astype(pdt) * xv.astype(pdt)).sum(axis=0, dtype=np.uint64)
                src1 = bs.planes_from_values(wv, db)
                src2 = self._x_planes(x_all, s0, ls, kb0, kbn, db)
                prod = bs.run_op("multiplication", self.bits,
                                 {"SRC1": src1, "SRC2": src2}, (kbn, wd), inj,
                                 self.prod_bits)
                if self.reduce == "tree":
                    roots.append(self._tree(prod, 1, inj, wd))
                    continue
                for r in range(kbn):                                     # serial
                    term = [pl[r:r + 1] for pl in prod]
                    k = kb0 + r
                    if k == 0:
                        acc_planes = term
                    else:
                        w = self.serial_widths[k - 1]
                        acc_planes = bs.run_op("addition", w,
                                               {"SRC1": acc_planes[:w], "SRC2": term[:w]},
                                               (1, wd), inj, w)
            if self.reduce == "tree":
                if len(roots) == 1:
                    final = roots[0]
                else:
                    nb = max(len(r) for r in roots)
                    zero = np.zeros((1, wd), dtype=np.uint64)
                    nodes = [np.concatenate([r[j] if j < len(r) else zero for r in roots],
                                            axis=0) for j in range(nb)]
                    final = self._tree(nodes, top_level, inj, wd)
            else:
                final = acc_planes
            out = list(final[:self.out_bits])
            out += [np.zeros((1, wd), dtype=np.uint64)] * (self.out_bits - len(out))
            if self.out_bits < 64:
                y &= np.uint64((1 << self.out_bits) - 1)
            want = bs.planes_from_values(y, self.out_bits)
            bad, wrong_bits = bs.compare_planes(out, want, ls)
            acc.add(s0, bad, inj, wrong_bits)
        return acc.result()


# ---------------------------------------------------------------------------
# factory
# ---------------------------------------------------------------------------

def make_kernel(s: Dict) -> Kernel:
    unknown = set(s) - SETTING_KEYS
    if unknown:
        raise ValueError(f"setting {s.get('name')!r}: unknown keys {sorted(unknown)}")
    if "name" not in s or "kernel" not in s:
        raise ValueError(f"setting {s!r}: 'name' and 'kernel' are required")
    kind = s["kernel"]
    common = dict(data_bits=s.get("data_bits"), desc=s.get("desc", ""))
    if kind in ("eltwise", "elementwise", "op"):
        return EltwiseKernel(s["name"], s["op"], s["bits"],
                             elements=s.get("elements", 1), **common)
    if kind == "dot":
        return GemvKernel(s["name"], 1, s["K"], bits=s.get("bits", 8),
                          reduce=s.get("reduce", "tree"),
                          acc_bits=s.get("acc_bits", "exact"), kind="dot", **common)
    if kind == "gemv":
        return GemvKernel(s["name"], s["M"], s["K"], bits=s.get("bits", 8),
                          reduce=s.get("reduce", "tree"),
                          acc_bits=s.get("acc_bits", "exact"), kind="gemv", **common)
    raise ValueError(f"setting {s['name']!r}: unknown kernel kind {kind!r}")
