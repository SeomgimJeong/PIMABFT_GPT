"""Asymmetric pipeDRAM multiplication uProgram (request EXP-20261211-01 §2.1).

`multiplication_ab(nA, nB)` generalises `pipedram_uprog.multiplication(n)`:
A = SRC1 is the outer-loop operand (nA bits), B = SRC2 the inner-loop operand
(nB bits).  Only the loop ranges change: inner `range(n)` -> `range(nB)`,
outer `range(1, n)` -> `range(1, nA)`, init `DST[nB] <- 0`, carry out
`DST[j+nB]`.  Every primitive (order, rows, comments) is otherwise copied from
the original, so for nA == nB == n the primitive list is identical to
`multiplication(n)` (checked in selftest G0).

    MAJ        = nB + 4 nB (nA - 1)
    primitives = 4 nB + 1 + (nA - 1)(11 nB + 2)

After outer loop j (j = 0 is phase 1) DST[0 .. nB+j] holds B * (A mod 2^(j+1)),
which is what makes sub-multiplication checks (L < 1) possible.

`mul_ab_segments(nA, nB, s)` splits the program at outer-loop boundaries into
segments of s outer loops: segment 0 = phase 1 + outer loops 1..s-1, segment
q >= 1 = outer loops q*s .. q*s+s-1.  Only DST rows carry state between
segments (every outer loop starts with DCC1 <- 0 and writes T0..T3 before
reading them), so running the segments back to back equals the full program.
"""

from functools import lru_cache
from typing import List

from pipedram_uprog import (UProgram, _aap, _ap, maj_count_of,
                            primitive_counts_of)


def _phase1(nB: int) -> list:
    P = []
    for k in range(nB):
        P.append(_aap("T0", f"SRC1[0]",  -1, "init", f"AND init: A[0]"))
        P.append(_aap("T1", f"SRC2[{k}]", -1, "init", f"AND init: B[{k}]"))
        P.append(_aap("T2", "C0",        -1, "init"))
        P.append(_aap(f"DST[{k}]", "T0,T1,T2", -1, "init", f"out[{k}] = A[0]&B[{k}]"))
    P.append(_aap(f"DST[{nB}]", "C0", -1, "init", "high bit ← 0"))
    return P


def _outer(j: int, nB: int) -> list:
    P = [_aap("DCC1", "C0", -1, f"outer_{j}", f"carry ← 0 (outer j={j})")]
    for k in range(nB):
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
    P.append(_aap(f"DST[{j+nB}]", "DCC1", -1, f"outer_{j}", "carry out"))
    return P


@lru_cache(maxsize=None)
def multiplication_ab(nA: int, nB: int) -> UProgram:
    """S = A x B, A outer (nA bits, SRC1), B inner (nB bits, SRC2)."""
    P = _phase1(nB)
    for j in range(1, nA):
        P += _outer(j, nB)
    return UProgram("MultiplicationAB", f"S = A({nA}b) × B({nB}b)", 2, 1,
                    max(nA, nB), P)


@lru_cache(maxsize=None)
def mul_ab_segments(nA: int, nB: int, s: int) -> List[UProgram]:
    """Segments of s outer loops (see module docstring)."""
    if nA % s:
        raise ValueError("s must divide nA")
    segs = []
    for q in range(nA // s):
        P = _phase1(nB) if q == 0 else []
        for j in range(max(1, q * s), q * s + s):
            P += _outer(j, nB)
        segs.append(UProgram(f"MultiplicationAB_seg{q}",
                             f"outer loops {q*s}..{q*s+s-1}", 2, 1, max(nA, nB), P))
    return segs


def seg_out_bits(nB: int, s: int, q: int) -> int:
    """Width of the partial product after segment q: nB + j_end + 1."""
    return nB + (q * s + s - 1) + 1


def mul_ab_maj(nA: int, nB: int) -> int:
    return nB + 4 * nB * (nA - 1)


def mul_ab_prims(nA: int, nB: int) -> int:
    return 4 * nB + 1 + (nA - 1) * (11 * nB + 2)


def seg_maj(nB: int, s: int, q: int) -> int:
    """MAJ of segment q (request §3 table: first b+4b(s-1), later 4bs)."""
    return (nB + 4 * nB * (s - 1)) if q == 0 else 4 * nB * s


__all__ = ["multiplication_ab", "mul_ab_segments", "seg_out_bits", "mul_ab_maj",
           "mul_ab_prims", "seg_maj", "maj_count_of", "primitive_counts_of"]
