"""Bit-plane functional executor for pipeDRAM uPrograms with MAJ fault injection.

Data layout
-----------
A *plane* is one DRAM row seen across many independent SIMD lanes.  Lanes are
packed 64 per uint64 word (lane l -> word l // 64, bit l % 64).  A plane array
has shape (K, W): K independent unit instances (e.g. the K products of a dot
product, or the adders of one tree level) times W words of lanes.

Execution semantics (Ambit/SIMDRAM/pipeDRAM)
--------------------------------------------
* AP "X,Y,Z"            : v = MAJ(X, Y, Z); X = Y = Z = v          (one MAJ)
* AAP dst <- "X,Y,Z"    : coalesced TRA; v = MAJ(X, Y, Z); X = Y = Z = v; dst = v
* AAP dst <- src        : plain copy (no MAJ)
* "DCCiN" as a source   : NOT(DCCi)  (n-wordline of the dual-contact cell)
* "DCCiN" as destination: DCCi = NOT(value)
* C0 / C1               : all-zero / all-one constant rows
* SRC1[j] / SRC2[j]     : operand bit-planes; j beyond the operand width reads 0

Fault model
-----------
Every MAJ result bit (one per lane per MAJ) is flipped independently with
probability p *before* it is written back, so all rows written by that TRA
(and the coalesced copy destination) receive the same wrong value, like a
sense amplifier that latched the wrong level.  Copies, NOT and constants are
fault-free.  Faults are drawn only for valid lanes (never in word padding).

Arrays are treated as immutable values: a copy just shares the reference, and
every MAJ / NOT allocates a fresh array, so aliasing between rows is safe.
"""

from typing import Dict, List, Sequence

import numpy as np

from pipedram_uprog import OpType, UProgram, uprogram

U64 = np.uint64
ONE = np.uint64(1)
ALL_ONES = np.uint64(0xFFFFFFFFFFFFFFFF)

TRIPLES = {
    "T0,T1,T2": ("T0", "T1", "T2"),
    "T1,T2,T3": ("T1", "T2", "T3"),
    "DCC0,T1,T2": ("DCC0", "T1", "T2"),
    "DCC1,T0,T3": ("DCC1", "T0", "T3"),
}
NEGATED = {"DCC0N": "DCC0", "DCC1N": "DCC1"}

_POP8 = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint16)


# ---------------------------------------------------------------------------
# packing helpers
# ---------------------------------------------------------------------------

def n_words(n_lanes: int) -> int:
    return (n_lanes + 63) // 64


def pack_lanes(bits: np.ndarray, n_lanes: int) -> np.ndarray:
    """Pack a (..., n_lanes) 0/1 array along the last axis into (..., W) uint64."""
    w = n_words(n_lanes)
    packed = np.packbits(bits, axis=-1, bitorder="little")
    need = w * 8
    if packed.shape[-1] != need:
        out = np.zeros(packed.shape[:-1] + (need,), dtype=np.uint8)
        out[..., :packed.shape[-1]] = packed
        packed = out
    return np.ascontiguousarray(packed).view(np.uint64)


def planes_from_values(vals: np.ndarray, nbits: int) -> List[np.ndarray]:
    """Bit-planes [bit0, bit1, ...] of an unsigned integer array (..., n_lanes)."""
    n_lanes = vals.shape[-1]
    dt = vals.dtype
    out = []
    for b in range(nbits):
        bit = (vals >> dt.type(b)) & dt.type(1)
        out.append(pack_lanes(bit.astype(np.uint8, copy=False), n_lanes))
    return out


def lane_mask_from_words(words: np.ndarray, n_lanes: int) -> np.ndarray:
    """Unpack (..., W) uint64 to a (..., n_lanes) bool array."""
    bits = np.unpackbits(np.ascontiguousarray(words).view(np.uint8), axis=-1,
                         bitorder="little")
    return bits[..., :n_lanes].astype(bool)


def valid_lane_words(n_lanes: int) -> np.ndarray:
    """(W,) uint64 mask with ones for lanes < n_lanes."""
    w = n_words(n_lanes)
    m = np.full(w, ALL_ONES, dtype=np.uint64)
    tail = n_lanes % 64
    if tail:
        m[-1] = (ONE << U64(tail)) - ONE
    return m


def popcount_total(words: np.ndarray) -> int:
    nz = words[words != 0]
    if nz.size == 0:
        return 0
    return int(_POP8[np.ascontiguousarray(nz).view(np.uint8)].sum())


def maj3(a, b, c):
    t = a & b
    u = a | b
    u &= c
    t |= u
    return t


# ---------------------------------------------------------------------------
# fault injection
# ---------------------------------------------------------------------------

def sample_unique(rng: np.random.Generator, n: int, f: int) -> np.ndarray:
    """Uniform random subset of size f from range(n)."""
    if f > n // 4:
        return rng.choice(n, size=f, replace=False)
    pos = np.unique(rng.integers(0, n, size=f))
    while pos.size < f:
        extra = rng.integers(0, n, size=f - pos.size)
        pos = np.unique(np.concatenate((pos, extra)))
    return pos


class FaultInjector:
    """Flips each MAJ result bit of each valid lane independently with prob. p.

    Lanes are shared by all uProgram invocations of one functional chunk; the
    K axis (unit instances) is taken from the plane shape of each MAJ result.
    """

    def __init__(self, rng: np.random.Generator, p: float, n_lanes: int,
                 track: bool = True):
        self.rng = rng
        self.p = float(p)
        self.L = int(n_lanes)
        self.faulted = np.zeros(self.L, dtype=bool) if track else None
        self.n_faults = 0
        self.n_sites = 0           # MAJ result bits evaluated (valid lanes)

    def inject(self, v: np.ndarray) -> None:
        k_inst = v.shape[0]
        sites = k_inst * self.L
        self.n_sites += sites
        if self.p <= 0.0:
            return
        f = int(self.rng.binomial(sites, self.p))
        if f == 0:
            return
        pos = sample_unique(self.rng, sites, f)
        k, lane = np.divmod(pos, self.L)
        flat = k * v.shape[1] + (lane >> 6)
        bits = np.left_shift(ONE, (lane & 63).astype(np.uint64))
        np.bitwise_xor.at(v.reshape(-1), flat, bits)
        if self.faulted is not None:
            self.faulted[lane] = True
        self.n_faults += f


# ---------------------------------------------------------------------------
# uProgram compilation / execution
# ---------------------------------------------------------------------------

def _parse_src(name: str):
    """('const', 0|1) / ('neg', row) / ('in', key, bit) / ('row', name)."""
    if name == "C0":
        return ("const", 0)
    if name == "C1":
        return ("const", 1)
    if name in NEGATED:
        return ("neg", NEGATED[name])
    if name.endswith("]") and "[" in name:
        key, idx = name[:-1].split("[", 1)
        if key in ("SRC1", "SRC2"):
            return ("in", key, int(idx))
    if name in ("SEL",):
        return ("in", name, 0)
    return ("row", name)


def _parse_dsts(dst: str):
    out = []
    for d in dst.split(","):
        if d in NEGATED:
            out.append((NEGATED[d], True))
        else:
            out.append((d, False))
    return tuple(out)


class Compiled:
    """Pre-parsed uProgram: list of ('maj', triple, dsts) / ('copy', src, dsts)."""

    def __init__(self, up: UProgram):
        self.name = up.name
        self.n = up.bit_precision
        steps = []
        n_maj = 0
        for prim in up.primitives:
            if prim.op == OpType.AP:
                trip = TRIPLES[prim.dst]
                steps.append(("maj", trip, tuple((r, False) for r in trip)))
                n_maj += 1
            elif prim.src in TRIPLES:
                trip = TRIPLES[prim.src]
                dsts = tuple((r, False) for r in trip) + _parse_dsts(prim.dst)
                steps.append(("maj", trip, dsts))
                n_maj += 1
            else:
                steps.append(("copy", _parse_src(prim.src), _parse_dsts(prim.dst)))
        self.steps = steps
        self.n_maj = n_maj


_COMPILED: Dict[tuple, Compiled] = {}


def compiled(op: str, n: int) -> Compiled:
    key = (op, n)
    c = _COMPILED.get(key)
    if c is None:
        c = Compiled(uprogram(op, n))
        _COMPILED[key] = c
    return c


def execute(prog: Compiled, inputs: Dict[str, Sequence[np.ndarray]],
            shape: tuple, inj: FaultInjector) -> Dict[str, np.ndarray]:
    """Run a compiled uProgram on planes of `shape` = (K, W); returns all rows."""
    zero = np.zeros(shape, dtype=np.uint64)
    ones = np.full(shape, ALL_ONES, dtype=np.uint64)
    rows: Dict[str, np.ndarray] = {}

    def read(src):
        kind = src[0]
        if kind == "row":
            return rows[src[1]]
        if kind == "neg":
            return ~rows[src[1]]
        if kind == "in":
            planes = inputs.get(src[1], ())
            j = src[2]
            return planes[j] if j < len(planes) else zero
        return ones if src[1] else zero

    for kind, a, dsts in prog.steps:
        if kind == "maj":
            v = maj3(rows[a[0]], rows[a[1]], rows[a[2]])
            inj.inject(v)
        else:
            v = read(a)
        for name, neg in dsts:
            rows[name] = ~v if neg else v
    return rows


def run_op(op: str, n: int, inputs: Dict[str, Sequence[np.ndarray]],
           shape: tuple, inj: FaultInjector, out_bits: int) -> List[np.ndarray]:
    """Execute `op` at precision n and return the DST[0..out_bits-1] planes."""
    rows = execute(compiled(op, n), inputs, shape, inj)
    return [rows[f"DST[{j}]"] for j in range(out_bits)]


def compare_planes(got: Sequence[np.ndarray], want: Sequence[np.ndarray],
                   n_lanes: int):
    """Return (corrupted-lane bool array (n_lanes,), total wrong bits).

    `got`/`want` are lists of (1, W) or (W,) planes for the same lanes.
    """
    valid = valid_lane_words(n_lanes)
    any_diff = np.zeros(valid.shape, dtype=np.uint64)
    wrong_bits = 0
    for g, w in zip(got, want):
        d = (g.reshape(-1) ^ w.reshape(-1)) & valid
        any_diff |= d
        wrong_bits += popcount_total(d)
    return lane_mask_from_words(any_diff, n_lanes), wrong_bits
