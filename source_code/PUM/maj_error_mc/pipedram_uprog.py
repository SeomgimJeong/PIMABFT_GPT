"""pipeDRAM uProgram library (vendored) and MAJ counting.

Source
------
CMU-SAFARI/PipeDRAM, commit 3844b6b ("PipeDRAM: initial public release"),
https://github.com/CMU-SAFARI/PipeDRAM :
  pud_simulator/primitives.py
  pud_simulator/operations/{__init__,arithmetic,comparison,reduction,other}.py

The primitive sequences below are copied unchanged from those files (merged
into one module, relative imports removed).  `selftest.py --pipedram-root`
compares every operation at every bit precision against the original source.
Added here: `maj_count()` / `primitive_counts()` and `FUNCTIONALLY_VERIFIED`.

What counts as one MAJ
----------------------
pipeDRAM executes two primitive kinds:
  AP  : triple-row activation (TRA) -> MAJ of three B-group rows, result is
        written back into all three rows.
  AAP : row copy.  When the *source* is a three-row B-group alias
        (e.g. "T1,T2,T3"), the AAP is a coalesced AP+AAP: the TRA computes
        MAJ first and the result is then copied to the destination
        (see primitives.py: "Coalesced AP+AAP").
So the logical MAJ count of a uProgram is  #AP + #coalesced-AAP.
For an n-bit addition this gives 3n (2 AP + 1 coalesced AAP per bit), the
usual 3-MAJ full adder.  Plain copies and NOT (DCC n-wordline) are not MAJ.

---------------------------------------------------------------------------
MIT License

Copyright (c) 2026 PipeDRAM authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
---------------------------------------------------------------------------
"""

from dataclasses import dataclass, field
from enum import Enum
from functools import lru_cache
from typing import Callable, Dict, List

PIPEDRAM_COMMIT = "3844b6b"

# ===========================================================================
# pud_simulator/primitives.py
# ===========================================================================


class OpType(str, Enum):
    AAP = "AAP"   # row copy: ACT src -> ACT dst -> PRE
    AP  = "AP"    # majority: TRA(row0, row1, row2) -> PRE


# B-group row symbolic names
# Multi-row aliases map to the set of physical rows that are
# simultaneously activated by the special B-group row decoder.

BGROUP_ALIASES = {
    "T0":           ["T0"],
    "T1":           ["T1"],
    "T2":           ["T2"],
    "T3":           ["T3"],
    "DCC0":         ["DCC0"],
    "DCC0N":        ["DCC0"],    # negated output of same DCC
    "DCC1":         ["DCC1"],
    "DCC1N":        ["DCC1"],
    "T0,T1,T2":     ["T0", "T1", "T2"],
    "T1,T2,T3":     ["T1", "T2", "T3"],
    "T2,T3":        ["T2", "T3"],
    "T0,T3":        ["T0", "T3"],
    "DCC0N,T0":     ["DCC0", "T0"],
    "DCC1N,T1":     ["DCC1", "T1"],
    "DCC0,T1,T2":   ["DCC0", "T1", "T2"],
    "DCC1,T0,T3":   ["DCC1", "T0", "T3"],
}

# C-group constants
C_ROWS = {"C0", "C1"}

# All B-group physical rows
BGROUP_ROWS = {"T0", "T1", "T2", "T3", "DCC0", "DCC1"}


def resolve_rows(name: str) -> List[str]:
    """Resolve a symbolic row name to the list of physical rows."""
    if name in BGROUP_ALIASES:
        return BGROUP_ALIASES[name]
    # D-group rows (SRC1[j], DST[j], etc.) or C-group
    return [name]


def is_negated(name: str) -> bool:
    """True if the operand uses the negated DCC wordline."""
    return "N" in name.split(",")[0] and "DCC" in name


@dataclass
class Primitive:
    """A single PUD primitive (AAP or AP) with full operand tracking."""
    op:      OpType
    dst:     str = ""
    src:     str = ""
    bit_idx: int = -1
    phase:   str = ""
    comment: str = ""

    @property
    def write_rows(self) -> List[str]:
        """Physical rows written by this primitive."""
        if self.op == OpType.AAP:
            rows = resolve_rows(self.dst)
            # Coalesced AP+AAP: if src is a 3-row alias, the AP part
            # also writes to those src rows before the copy.
            src_rows = resolve_rows(self.src)
            if len(src_rows) == 3 and all(r in BGROUP_ROWS for r in src_rows):
                return list(set(rows + src_rows))
            return rows
        else:
            # AP: TRA overwrites all three rows
            return resolve_rows(self.dst)

    @property
    def read_rows(self) -> List[str]:
        """Physical rows read by this primitive."""
        if self.op == OpType.AAP:
            src_rows = resolve_rows(self.src)
            # Coalesced: the AP part reads those 3 rows
            if len(src_rows) == 3 and all(r in BGROUP_ROWS for r in src_rows):
                return src_rows
            return src_rows
        else:
            # AP: reads all three rows to compute MAJ
            return resolve_rows(self.dst)

    # -- added -------------------------------------------------------------
    @property
    def is_coalesced(self) -> bool:
        """AAP whose source is a 3-row B-group alias (TRA + copy)."""
        if self.op != OpType.AAP:
            return False
        src_rows = resolve_rows(self.src)
        return len(src_rows) == 3 and all(r in BGROUP_ROWS for r in src_rows)

    @property
    def is_maj(self) -> bool:
        """True if this primitive performs a triple-row activation (MAJ)."""
        return self.op == OpType.AP or self.is_coalesced

    def __repr__(self):
        if self.op == OpType.AAP:
            s = f"AAP {self.dst} ← {self.src}"
        else:
            s = f"AP  {self.dst}"
        if self.bit_idx >= 0:
            s += f"  [bit {self.bit_idx}]"
        if self.comment:
            s += f"  # {self.comment}"
        return s


@dataclass
class UProgram:
    """A complete uProgram: the ordered primitives of one PUD operation."""
    name:        str = "unnamed"
    description: str = ""
    num_inputs:  int = 2
    num_outputs: int = 1
    bit_precision: int = 0

    primitives: List[Primitive] = field(default_factory=list)

    @property
    def num_aaps(self) -> int:
        return sum(1 for p in self.primitives if p.op == OpType.AAP)

    @property
    def num_aps(self) -> int:
        return sum(1 for p in self.primitives if p.op == OpType.AP)

    @property
    def total_primitives(self) -> int:
        return len(self.primitives)

    def summary(self) -> str:
        return (f"{self.name} (n={self.bit_precision}): "
                f"{self.num_aaps} AAP + {self.num_aps} AP = "
                f"{self.total_primitives} primitives")


# ===========================================================================
# pud_simulator/operations/__init__.py  (registry)
# ===========================================================================

_REGISTRY: Dict[str, Callable[[int], UProgram]] = {}


def register(short_name: str):
    """Decorator to register an operation generator."""
    def decorator(fn):
        _REGISTRY[short_name] = fn
        return fn
    return decorator


def get_operation(name: str) -> Callable[[int], UProgram]:
    """Look up a registered operation by short name."""
    key = name.lower().replace("-", "_")
    if key not in _REGISTRY:
        raise KeyError(
            f"Unknown operation '{name}'. "
            f"Available: {', '.join(sorted(_REGISTRY.keys()))}"
        )
    return _REGISTRY[key]


def list_operations():
    """Return sorted list of (short_name, docstring) pairs."""
    return [(k, _REGISTRY[k].__doc__ or "") for k in sorted(_REGISTRY)]


def _aap(dst, src, bit_idx=-1, phase="", comment=""):
    return Primitive(OpType.AAP, dst, src, bit_idx, phase, comment)


def _ap(rows, bit_idx=-1, phase="", comment=""):
    return Primitive(OpType.AP, rows, "", bit_idx, phase, comment)


# ===========================================================================
# pud_simulator/operations/arithmetic.py
# ===========================================================================

@register("addition")
def addition(n: int) -> UProgram:
    """S = A + B  (8n+1 primitives, linear)"""
    P = []
    # INIT: carry_in <- 0
    P.append(_aap("DCC1", "C0", phase="init", comment="carry_in ← 0"))

    for j in range(n):
        P.append(_aap("T0,T1,T2", "DCC1",      j, "loop", "copy carry"))
        P.append(_aap("T2,T3",    f"SRC1[{j}]", j, "loop", "copy A[j]"))
        P.append(_aap("DCC1",     f"SRC2[{j}]", j, "loop", "copy B[j]"))
        P.append(_ap ("DCC1,T0,T3",             j, "loop", "MAJ → carry_out"))
        P.append(_aap("T0,T3",    "DCC1N",      j, "loop", "copy NOT(carry_out)"))
        P.append(_ap ("T0,T1,T2",               j, "loop", "MAJ → partial sum"))
        P.append(_aap("T1",       f"SRC2[{j}]", j, "loop", "copy B[j]"))
        P.append(_aap(f"DST[{j}]","T1,T2,T3",   j, "loop", "coalesced → S[j]"))

    up = UProgram("Addition", "S = A + B", 2, 1, n, P)
    return up


@register("subtraction")
def subtraction(n: int) -> UProgram:
    """S = A - B  (8n+1 primitives, linear)"""
    P = []
    P.append(_aap("DCC0", "C1", phase="init", comment="borrow_in ← 1"))

    for j in range(n):
        P.append(_aap("T0,T1,T2",  "DCC0",           j, "loop"))
        P.append(_aap("T2,T3",     f"SRC1[{j}]",     j, "loop", "copy A[j]"))
        P.append(_aap("DCC1N",     f"SRC2[{j}]",     j, "loop", "copy B[j] (negated)"))
        P.append(_aap("DCC0",      "DCC1,T0,T3",     j, "loop", "coalesced MAJ → borrow"))
        P.append(_aap("T0,T3",     "DCC1N",           j, "loop"))
        P.append(_ap ("T0,T1,T2",                     j, "loop", "MAJ → partial diff"))
        P.append(_aap("DCC1N",     f"SRC2[{j}]",     j, "loop", "copy B[j]"))
        P.append(_aap(f"DST[{j}]", "DCC1,T0,T3",     j, "loop", "coalesced → S[j]"))

    return UProgram("Subtraction", "S = A - B", 2, 1, n, P)


@register("multiplication")
def multiplication(n: int) -> UProgram:
    """S = A x B  (11n^2-5n-1 primitives, quadratic)"""
    P = []
    # Phase 1: initialize partial products  output[k] = AND(vals1[0], vals2[k])
    for k in range(n):
        P.append(_aap("T0", f"SRC1[0]",  -1, "init", f"AND init: A[0]"))
        P.append(_aap("T1", f"SRC2[{k}]",-1, "init", f"AND init: B[{k}]"))
        P.append(_aap("T2", "C0",        -1, "init"))
        P.append(_aap(f"DST[{k}]", "T0,T1,T2", -1, "init", f"out[{k}] = A[0]&B[{k}]"))
    P.append(_aap(f"DST[{n}]", "C0", -1, "init", "high bit ← 0"))

    # Phase 2: j=1..n-1, add shifted partial products
    for j in range(1, n):
        P.append(_aap("DCC1", "C0", -1, f"outer_{j}", f"carry ← 0 (outer j={j})"))
        for k in range(n):
            jk = j + k
            P.append(_aap("T0",      f"SRC1[{j}]",  jk, f"inner_{j}_{k}", "copy A[j]"))
            P.append(_aap("T1",      f"SRC2[{k}]",  jk, f"inner_{j}_{k}", "copy B[k]"))
            P.append(_aap("T2",      "C0",          jk, f"inner_{j}_{k}"))
            P.append(_ap ("T0,T1,T2",               jk, f"inner_{j}_{k}", "AND(A[j],B[k])"))
            P.append(_aap("T2,T3",   "DCC1",        jk, f"inner_{j}_{k}", "copy carry"))
            P.append(_aap("DCC1",    f"DST[{jk}]",  jk, f"inner_{j}_{k}", "copy partial sum"))
            P.append(_ap ("DCC1,T0,T3",              jk, f"inner_{j}_{k}", "MAJ → new carry"))
            P.append(_aap("T0,T3",   "DCC1N",       jk, f"inner_{j}_{k}"))
            P.append(_ap ("T0,T1,T2",               jk, f"inner_{j}_{k}", "MAJ → sum bit"))
            P.append(_aap("T1",      f"DST[{jk}]",  jk, f"inner_{j}_{k}"))
            P.append(_aap(f"DST[{jk}]", "T1,T2,T3", jk, f"inner_{j}_{k}", "store sum"))
        P.append(_aap(f"DST[{j+n}]", "DCC1", -1, f"outer_{j}", "carry out"))

    return UProgram("Multiplication", "S = A × B", 2, 1, n, P)


@register("division")
def division(n: int) -> UProgram:
    """S = A / B  (~8n^2+12n primitives, quadratic)"""
    P = []

    for j in range(n - 1, -1, -1):
        nj = n - j  # rest length

        # Step 1: copy input bit into rest
        P.append(_aap("T0",       f"SRC1[{j}]", j, f"div_s1_j{j}", "load dividend bit"))
        P.append(_aap(f"REST[{j}]", "T0",        j, f"div_s1_j{j}", f"rest[{j}] ← A[{j}]"))

        # Step 2: comparison (is rest >= divisor?)
        P.append(_aap("T1", "C1", j, f"div_s2_j{j}", "init subtraction carry"))

        # Step 2, Loop A: compare rest vs divisor
        for k in range(nj):
            P.append(_aap("T2",     f"REST[{j+k}]",  j, f"div_s2a_j{j}", f"rest[{j+k}]"))
            P.append(_aap("DCC0N",  f"SRC2[{k}]",    j, f"div_s2a_j{j}", f"NOT B[{k}]"))
            P.append(_ap ("DCC0,T1,T2",               j, f"div_s2a_j{j}", "subtract step"))

        # Step 2, Loop B: extend comparison with zero padding
        k = nj
        while k < n - 1:
            P.append(_aap("T2,T3",  "C0",            j, f"div_s2b_j{j}"))
            P.append(_aap("DCC0N",  f"SRC2[{k}]",    j, f"div_s2b_j{j}"))
            P.append(_aap("T0",     "DCC0,T1,T2",    j, f"div_s2b_j{j}", "coalesced"))
            P.append(_aap("DCC1N",  f"SRC2[{k+1}]",  j, f"div_s2b_j{j}"))
            P.append(_aap("T1",     "DCC1,T0,T3",    j, f"div_s2b_j{j}", "coalesced"))
            k += 2

        # Step 2, Tail
        if j % 2 == 1:
            P.append(_aap("T2",    "C0",                    j, f"div_s2t_j{j}"))
            P.append(_aap("DCC0N", f"SRC2[{n-1}]",          j, f"div_s2t_j{j}"))
            P.append(_aap("M",     "DCC0,T1,T2",            j, f"div_s2t_j{j}", "m ← compare result"))
        else:
            P.append(_aap("M",     "T1",                    j, f"div_s2t_j{j}", "m ← compare result"))

        # Step 3: store quotient bit
        P.append(_aap(f"DST[{j}]", "M", j, f"div_s3_j{j}", f"quotient[{j}] ← m"))

        # Step 4: partial product (tmp = m AND divisor)
        k = 0
        while k < nj - 1:
            P.append(_aap("T0,T1,T2", "C0", j, f"div_s4_j{j}"))
            P.append(_aap("T2,T3",    "M",  j, f"div_s4_j{j}"))
            P.append(_aap("DCC0",     f"SRC2[{k}]",   j, f"div_s4_j{j}"))
            P.append(_aap(f"TMP[{k}]","DCC0,T1,T2",   j, f"div_s4_j{j}", "coalesced AND"))
            P.append(_aap("DCC1",     f"SRC2[{k+1}]", j, f"div_s4_j{j}"))
            P.append(_aap(f"TMP[{k+1}]","DCC1,T0,T3", j, f"div_s4_j{j}", "coalesced AND"))
            k += 2

        if nj % 2 == 1:
            kk = nj - 1
            P.append(_aap("T0", "C0",              j, f"div_s4t_j{j}"))
            P.append(_aap("T1", "M",               j, f"div_s4t_j{j}"))
            P.append(_aap("T2", f"SRC2[{kk}]",     j, f"div_s4t_j{j}"))
            P.append(_aap(f"TMP[{kk}]", "T0,T1,T2",j, f"div_s4t_j{j}", "AND tail"))

        # Step 5: rest = rest - tmp (subtraction)
        P.append(_aap("DCC0", "C1", j, f"div_s5_j{j}", "init sub carry"))
        for k in range(nj):
            P.append(_aap("T0,T1,T2",  "DCC0",          j, f"div_s5_j{j}", "copy carry"))
            P.append(_aap("T2,T3",     f"REST[{j+k}]",  j, f"div_s5_j{j}"))
            P.append(_aap("DCC1N",     f"TMP[{k}]",     j, f"div_s5_j{j}"))
            P.append(_aap("DCC0",      "DCC1,T0,T3",    j, f"div_s5_j{j}", "coalesced sub"))
            P.append(_aap("T0,T3",     "DCC1N",         j, f"div_s5_j{j}"))
            P.append(_ap ("T0,T1,T2",                   j, f"div_s5_j{j}", "sub sum"))
            P.append(_aap("DCC1N",     f"TMP[{k}]",     j, f"div_s5_j{j}"))
            P.append(_aap(f"REST[{j+k}]", "DCC1,T0,T3", j, f"div_s5_j{j}", "store rest"))

    return UProgram("Division", "S = A / B", 2, 1, n, P)


# ===========================================================================
# pud_simulator/operations/comparison.py
# ===========================================================================

@register("greater")
def greater(n: int) -> UProgram:
    """S = (A > B)  (3n+2 primitives, linear)"""
    P = []
    P.append(_aap("T2", "C0", phase="init", comment="result ← 0"))
    for j in range(n):
        P.append(_aap("T1",    f"SRC1[{j}]", j, "loop", "copy A[j]"))
        P.append(_aap("DCC0N", f"SRC2[{j}]", j, "loop", "copy NOT B[j]"))
        P.append(_ap ("DCC0,T1,T2",          j, "loop", "MAJ(NOT B, A, accum)"))
    P.append(_aap("DST[0]", "T2", phase="epilogue", comment="store result"))
    return UProgram("Greater-Than", "S = (A > B)", 2, 1, n, P)


@register("greater_equal")
def greater_equal(n: int) -> UProgram:
    """S = (A >= B)  (3n+2 primitives, linear)"""
    P = []
    P.append(_aap("T2", "C1", phase="init", comment="result ← 1"))
    for j in range(n):
        P.append(_aap("T1",    f"SRC1[{j}]", j, "loop"))
        P.append(_aap("DCC0N", f"SRC2[{j}]", j, "loop"))
        P.append(_ap ("DCC0,T1,T2",          j, "loop"))
    P.append(_aap("DST[0]", "T2", phase="epilogue"))
    return UProgram("Greater-Equal", "S = (A >= B)", 2, 1, n, P)


@register("equal")
def equal(n: int) -> UProgram:
    """S = (A == B)  (4n+3 primitives, linear)"""
    P = []
    P.append(_aap("T2,T3", "C1", phase="init", comment="accum ← 1"))
    for j in range(n):
        P.append(_aap("DCC0N,T0", f"SRC1[{j}]", j, "loop"))
        P.append(_aap("DCC1N,T1", f"SRC2[{j}]", j, "loop"))
        P.append(_ap ("DCC0,T1,T2",              j, "loop", "XNOR bit (part 1)"))
        P.append(_ap ("DCC1,T0,T3",              j, "loop", "XNOR bit (part 2)"))
    P.append(_aap("T1",     "C0",       phase="epilogue"))
    P.append(_aap("DST[0]", "T0,T1,T2", phase="epilogue", comment="AND reduce"))
    return UProgram("Equality", "S = (A == B)", 2, 1, n, P)


def _greater_than_primitives(n: int, src1_fmt="SRC1[{}]", src2_fmt="SRC2[{}]") -> list:
    """Shared primitives for the 'greater-than' comparison, used by min/max."""
    P = []
    P.append(_aap("T2", "C0", phase="init", comment="gt accum ← 0"))
    for j in range(n):
        P.append(_aap("T1",    src1_fmt.format(j), j, "loop"))
        P.append(_aap("DCC0N", src2_fmt.format(j), j, "loop"))
        P.append(_ap ("DCC0,T1,T2",                j, "loop"))
    return P


def _less_than_primitives(n: int) -> list:
    """Primitives for 'less-than', swaps operand order."""
    return _greater_than_primitives(n, src1_fmt="SRC2[{}]", src2_fmt="SRC1[{}]")


def _if_then_else_primitives(n: int, sel_name="S") -> list:
    """Shared if-then-else primitives used by min/max."""
    P = []
    for j in range(n):
        P.append(_aap("DCC0N,T0", sel_name,       j, "mux"))
        P.append(_aap("DCC1N,T1", "C1",           j, "mux"))
        P.append(_aap("T3",       f"SRC1[{j}]",   j, "mux"))
        P.append(_aap("T2",       f"SRC2[{j}]",   j, "mux"))
        P.append(_ap ("T0,T1,T2",                 j, "mux", "MUX part 1"))
        P.append(_aap("T3",       "DCC0,T1,T2",   j, "mux", "coalesced"))
        P.append(_aap(f"DST[{j}]","DCC1,T0,T3",   j, "mux", "coalesced → out"))
    return P


@register("min")
def minimum(n: int) -> UProgram:
    """S = min(A, B)  (10n+2 primitives, linear)"""
    P = []
    # Phase 1: s = (A < B), using "less than" order
    P += _less_than_primitives(n)
    P.append(_aap("S", "T2", phase="phase1", comment="store comparison"))
    # Phase 2: output = s ? A : B
    P += _if_then_else_primitives(n, "S")
    return UProgram("Minimum", "S = min(A, B)", 2, 1, n, P)


@register("max")
def maximum(n: int) -> UProgram:
    """S = max(A, B)  (10n+2 primitives, linear)"""
    P = []
    # Phase 1: s = (A > B)
    P += _greater_than_primitives(n)
    P.append(_aap("S", "T2", phase="phase1", comment="store comparison"))
    # Phase 2: output = s ? A : B
    P += _if_then_else_primitives(n, "S")
    return UProgram("Maximum", "S = max(A, B)", 2, 1, n, P)


# ===========================================================================
# pud_simulator/operations/reduction.py
# ===========================================================================

@register("and_reduction")
def and_reduction(n: int) -> UProgram:
    """Y = AND of N input bits  (5*floor(n/2)+2 primitives)"""
    P = []
    if n % 2 == 0:
        P.append(_aap("T3", "C1", phase="init", comment="accum ← 1"))
        j = 0
    else:
        P.append(_aap("T3", "SRC1[0]", phase="init", comment="accum ← input[0]"))
        j = 1

    while j < n - 1:
        P.append(_aap("T0,T1,T2", "C0",           j, "loop"))
        P.append(_aap("DCC1",     f"SRC1[{j}]",   j, "loop"))
        P.append(_aap("T2",       "DCC1,T0,T3",   j, "loop", "AND(input[j], accum)"))
        P.append(_aap("DCC0",     f"SRC1[{j+1}]", j, "loop"))
        P.append(_aap("T3",       "DCC0,T1,T2",   j, "loop", "AND(input[j+1], result)"))
        j += 2

    P.append(_aap("DST[0]", "T3", phase="epilogue", comment="store result"))
    return UProgram("AND Reduction", "Y = AND of N inputs", 1, 1, n, P)


@register("or_reduction")
def or_reduction(n: int) -> UProgram:
    """Y = OR of N input bits  (5*floor(n/2)+2 primitives)"""
    P = []
    if n % 2 == 0:
        P.append(_aap("T3", "C0", phase="init", comment="accum ← 0"))
        j = 0
    else:
        P.append(_aap("T3", "SRC1[0]", phase="init"))
        j = 1

    while j < n - 1:
        P.append(_aap("T0,T1,T2", "C1",           j, "loop"))
        P.append(_aap("DCC1",     f"SRC1[{j}]",   j, "loop"))
        P.append(_aap("T2",       "DCC1,T0,T3",   j, "loop", "OR step"))
        P.append(_aap("DCC0",     f"SRC1[{j+1}]", j, "loop"))
        P.append(_aap("T3",       "DCC0,T1,T2",   j, "loop", "OR step"))
        j += 2

    P.append(_aap("DST[0]", "T3", phase="epilogue"))
    return UProgram("OR Reduction", "Y = OR of N inputs", 1, 1, n, P)


@register("xor_reduction")
def xor_reduction(n: int) -> UProgram:
    """Y = XOR of N input bits  (6*floor(n/2)+2 primitives)"""
    P = []
    if n % 2 == 0:
        P.append(_aap("DCC1N,T1", "C0", phase="init"))
        j = 0
    else:
        P.append(_aap("DCC1N,T1", "SRC1[0]", phase="init"))
        j = 1

    while j < n - 1:
        P.append(_aap("DCC0N,T0", f"SRC1[{j}]",   j, "loop"))
        P.append(_aap("T2",       f"SRC1[{j+1}]",  j, "loop"))
        P.append(_aap("T3",       "DCC0,T1,T2",    j, "loop", "coalesced"))
        P.append(_aap("T2",       "DCC1,T0,T3",    j, "loop", "coalesced"))
        P.append(_aap("DCC0N",    f"SRC1[{j+1}]",  j, "loop"))
        P.append(_aap("DCC1N",    "DCC0,T1,T2",    j, "loop", "coalesced XOR"))
        j += 2

    P.append(_aap("DST[0]", "T1", phase="epilogue"))
    return UProgram("XOR Reduction", "Y = XOR of N inputs", 1, 1, n, P)


@register("greater_equal_0")
def greater_equal_0(n: int) -> UProgram:
    """S = (A >= 0)  (2 primitives, constant)"""
    P = [
        _aap("DCC0N", f"SRC1[{n-1}]", phase="init", comment="negate MSB"),
        _aap("DST[0]", "DCC0",         phase="epilogue", comment="store NOT(MSB)"),
    ]
    return UProgram("Greater-Equal Zero", "S = (A >= 0)", 1, 1, n, P)


@register("greater_than_0")
def greater_than_0(n: int) -> UProgram:
    """S = (A > 0)  (OR-reduce lower bits, AND with NOT MSB)"""
    P = []
    # OR-reduction of bits 0..n-2
    if n % 2 == 1:
        P.append(_aap("T3", "C0", phase="init"))
        j = 0
    else:
        P.append(_aap("T3", "SRC1[0]", phase="init"))
        j = 1

    while j < n - 2:
        P.append(_aap("T0,T1,T2", "C1",          j, "loop"))
        P.append(_aap("DCC1",     f"SRC1[{j}]",  j, "loop"))
        P.append(_aap("T2",       "DCC1,T0,T3",  j, "loop"))
        P.append(_aap("DCC0",     f"SRC1[{j+1}]",j, "loop"))
        P.append(_aap("T3",       "DCC0,T1,T2",  j, "loop"))
        j += 2

    # AND with negated MSB
    P.append(_aap("DCC1N", f"SRC1[{j}]", phase="epilogue", comment="NOT MSB"))
    P.append(_aap("T0",    "C0",          phase="epilogue"))
    P.append(_aap("DST[0]","DCC1,T0,T3",  phase="epilogue", comment="AND(or_reduced, NOT MSB)"))
    return UProgram("Greater-Than Zero", "S = (A > 0)", 1, 1, n, P)


# ===========================================================================
# pud_simulator/operations/other.py
# ===========================================================================

@register("abs")
def absolute_value(n: int) -> UProgram:
    """S = |A|  (10n-1 primitives, linear)"""
    P = []
    # Phase 1: compute carry chain for conditional negate
    P.append(_aap("T0", f"SRC1[{n-1}]", phase="init", comment="sign ← MSB"))
    P.append(_aap("CARRY[0]", "T0",      phase="init"))

    for j in range(n - 1):
        P.append(_aap("T3",    "C0",                j, f"carry_{j}"))
        P.append(_aap("DCC1N", f"SRC1[{j}]",        j, f"carry_{j}"))
        P.append(_aap(f"CARRY[{j+1}]", "DCC1,T0,T3",j, f"carry_{j}", "carry propagation"))

    # Phase 2: conditional negate + mux
    for j in range(n):
        P.append(_aap("DCC0N,T0", f"SRC1[{n-1}]",  j, "mux", "sign"))
        P.append(_aap("DCC1N,T1", f"CARRY[{j}]",   j, "mux"))
        P.append(_aap("T3",       f"SRC1[{j}]",    j, "mux"))
        P.append(_aap("T3",       "DCC0,T1,T2",    j, "mux", "coalesced"))
        P.append(_aap("T2",       "DCC1,T0,T3",    j, "mux", "coalesced"))
        P.append(_aap("DCC0N",    f"SRC1[{j}]",    j, "mux"))
        P.append(_aap(f"DST[{j}]","DCC0,T1,T2",    j, "mux", "coalesced → out"))

    return UProgram("Absolute Value", "S = |A|", 1, 1, n, P)


@register("relu")
def relu(n: int) -> UProgram:
    """S = max(A, 0) = ReLU(A)  (3n + ((n-1)%2) primitives, linear)"""
    P = []
    P.append(_aap("DCC0N", f"SRC1[{n-1}]", phase="init", comment="negate MSB"))
    P.append(_aap("SIGN",  "DCC0",          phase="init", comment="sign = NOT(MSB)"))

    j = 0
    while j < n - 2:
        P.append(_aap("T0,T1,T2", "SIGN",        j, "loop", "mask"))
        P.append(_aap("T2,T3",    "C0",          j, "loop"))
        P.append(_aap("DCC0",     f"SRC1[{j}]",  j, "loop"))
        P.append(_aap(f"DST[{j}]","DCC0,T1,T2",  j, "loop", "coalesced AND"))
        P.append(_aap("DCC1",     f"SRC1[{j+1}]",j, "loop"))
        P.append(_aap(f"DST[{j+1}]","DCC1,T0,T3",j, "loop", "coalesced AND (pair)"))
        j += 2

    if j == n - 2:
        P.append(_aap("T0", "SIGN",          j, "tail"))
        P.append(_aap("T1", "C0",            j, "tail"))
        P.append(_aap("T2", f"SRC1[{j}]",    j, "tail"))
        P.append(_aap(f"DST[{j}]", "T0,T1,T2", j, "tail", "second-to-MSB"))

    P.append(_aap(f"DST[{n-1}]", "C0", phase="epilogue", comment="MSB ← 0"))
    return UProgram("ReLU", "S = max(A, 0)", 1, 1, n, P)


@register("if_then_else")
def if_then_else(n: int) -> UProgram:
    """S = sel ? A : B  (7n primitives, linear)"""
    P = []
    for j in range(n):
        P.append(_aap("DCC0N,T0", "SEL",          j, "loop", "copy select"))
        P.append(_aap("DCC1N,T1", "C1",           j, "loop"))
        P.append(_aap("T3",       f"SRC1[{j}]",   j, "loop"))
        P.append(_aap("T2",       f"SRC2[{j}]",   j, "loop"))
        P.append(_ap ("T0,T1,T2",                 j, "loop", "MUX part 1"))
        P.append(_aap("T3",       "DCC0,T1,T2",   j, "loop", "coalesced"))
        P.append(_aap(f"DST[{j}]","DCC1,T0,T3",   j, "loop", "coalesced → out"))
    return UProgram("If-Then-Else", "S = sel ? A : B", 3, 1, n, P)


@register("bitweave")
def bitweave(n: int) -> UProgram:
    """BitWeaving predicate scan  (4n+4 primitives, linear)"""
    P = []
    P.append(_aap("DCC1",     "C1", phase="init"))
    P.append(_aap("T0,T1,T2", "C1", phase="init"))

    for j in range(n):
        P.append(_aap("DCC0N,T0", f"SRC1[{j}]", j, "loop", "load column bit"))
        # The second AAP depends on the comparison constants (data-dependent
        # in the C code). We model the worst case: 1 AAP always present.
        P.append(_aap("T2,T3",    "C0",          j, "loop", "predicate setup"))
        P.append(_ap ("DCC1,T0,T3",              j, "loop", "compare step 1"))
        P.append(_ap ("DCC0,T1,T2",              j, "loop", "compare step 2"))

    P.append(_aap("T1",     "C0",       phase="epilogue"))
    P.append(_aap("DST[0]", "T1,T2,T3", phase="epilogue", comment="store result"))
    return UProgram("BitWeaving Scan", "BitWeaving predicate", 1, 1, n, P)


@register("bitcount")
def bitcount(n: int) -> UProgram:
    """S = popcount(A)  (recursive divide-and-conquer, ~8n)"""

    def _foo(x):
        x |= x >> 1; x |= x >> 2; x |= x >> 4
        x |= x >> 8; x |= x >> 16
        return x >> 1

    P = []
    _id = [0]  # mutable counter for unique naming

    def _recurse(input_names, size, output_prefix):
        if size == 0:
            return [], 0
        if size == 1:
            P.append(_aap(f"{output_prefix}[0]", input_names[0],
                          phase="bitcount", comment="copy 1-bit"))
            return [f"{output_prefix}[0]"], 1
        if size <= 3:
            v3 = "C0" if size == 2 else input_names[2]
            _id[0] += 1
            tag = f"fa{_id[0]}"
            P.append(_aap("T0,T1,T2", input_names[0],       phase=tag))
            P.append(_aap("T2,T3",    input_names[1],       phase=tag))
            P.append(_aap("DCC1",     v3,                   phase=tag))
            P.append(_aap(f"{output_prefix}[1]", "DCC1,T0,T3", phase=tag, comment="carry"))
            P.append(_aap("T0,T3",    "DCC1N",              phase=tag))
            P.append(_ap ("T0,T1,T2",                       phase=tag, comment="sum"))
            P.append(_aap("T1",       v3,                   phase=tag))
            P.append(_aap(f"{output_prefix}[0]", "T1,T2,T3",phase=tag, comment="sum bit"))
            return [f"{output_prefix}[0]", f"{output_prefix}[1]"], 2

        left = _foo(size)
        right = size - left - 1
        _id[0] += 1
        lpfx = f"{output_prefix}_L{_id[0]}"
        _id[0] += 1
        rpfx = f"{output_prefix}_R{_id[0]}"

        louts, b1 = _recurse(input_names[:left], left, lpfx)
        routs, b2 = _recurse(input_names[left+1:left+1+right], right, rpfx)

        # Addition phase: add left + right results with carry-in
        carry_in = input_names[left]
        _id[0] += 1
        atag = f"add{_id[0]}"

        P.append(_aap("DCC1", carry_in, phase=atag, comment="load carry_in"))
        for i in range(b1):
            v2 = routs[i] if i < b2 else "C0"
            P.append(_aap("T0,T1,T2", "DCC1",       phase=atag))
            P.append(_aap("T2,T3",    louts[i],     phase=atag))
            P.append(_aap("DCC1",     v2,           phase=atag))
            P.append(_ap ("DCC1,T0,T3",             phase=atag, comment="carry"))
            P.append(_aap("T0,T3",    "DCC1N",      phase=atag))
            P.append(_ap ("T0,T1,T2",               phase=atag, comment="sum"))
            P.append(_aap("T1",       v2,           phase=atag))
            P.append(_aap(louts[i],   "T1,T2,T3",   phase=atag, comment="store sum"))
        P.append(_aap(f"{output_prefix}[{b1}]", "DCC1", phase=atag, comment="carry out"))

        result_names = louts + [f"{output_prefix}[{b1}]"]
        return result_names, 1 + b1

    input_names = [f"SRC1[{i}]" for i in range(n)]
    _recurse(input_names, n, "DST")

    return UProgram("Bit Count", "S = popcount(A)", 1, 1, n, P)


# ===========================================================================
# Added: MAJ counting
# ===========================================================================

def maj_count_of(uprog: UProgram) -> int:
    """Number of MAJ (triple-row activations) in a uProgram: #AP + #coalesced AAP."""
    return sum(1 for p in uprog.primitives if p.is_maj)


def primitive_counts_of(uprog: UProgram) -> Dict[str, int]:
    ap = uprog.num_aps
    coal = sum(1 for p in uprog.primitives if p.is_coalesced)
    return {
        "maj": ap + coal,
        "ap": ap,
        "aap_coalesced": coal,
        "aap_copy": uprog.num_aaps - coal,
        "primitives": uprog.total_primitives,
    }


@lru_cache(maxsize=None)
def uprogram(op: str, n: int) -> UProgram:
    """Cached uProgram for (operation, bit precision)."""
    return get_operation(op)(n)


@lru_cache(maxsize=None)
def maj_count(op: str, n: int) -> int:
    """MAJ count of one `op` at `n`-bit precision (per SIMD element)."""
    return maj_count_of(uprogram(op, n))


@lru_cache(maxsize=None)
def primitive_counts(op: str, n: int) -> Dict[str, int]:
    return primitive_counts_of(uprogram(op, n))
