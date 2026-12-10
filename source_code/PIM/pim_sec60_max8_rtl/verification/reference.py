#!/usr/bin/env python3
"""Independent, unbounded-integer specification for the 60+4 SEC interface.

Only logical coefficients and placement are imported from coefficients.json.
The decoder exhaustively enumerates rational one-column solutions. It does not
read the RTL's sorted slope table, Bezout constants, intermediate widths, or FSM.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
from typing import Sequence

INT32_MIN = -(1 << 31)
INT32_MAX = (1 << 31) - 1
PASS, CHECK, CORRECTED, DUE = range(4)
STATUS_NAMES = {PASS: "PASS", CHECK: "CHECK", CORRECTED: "CORRECTED", DUE: "DUE"}


def signed32(value: int) -> int:
    value &= 0xFFFFFFFF
    return value if value < (1 << 31) else value - (1 << 32)


@dataclass(frozen=True)
class Code:
    coefficients: tuple[tuple[int, int], ...]
    bank_to_logical: tuple[tuple[int, ...], ...]

    @classmethod
    def load(cls, path: str | Path, mapping: str | None = None) -> "Code":
        obj = json.loads(Path(path).read_text())
        # Derive logical order directly from the authoritative anchor list;
        # generated RTL tables are deliberately outside this model's inputs.
        coeff = tuple((int(a), sign * int(b)) for a, b in obj["anchors"] for sign in (1, -1))
        selected = obj["mappings"][mapping or obj["default_mapping"]]
        bank_to_logical = tuple(tuple(2 * int(anchor) + lane for anchor in bank for lane in (0, 1))
                                for bank in selected)
        code = cls(coeff, bank_to_logical)
        code.audit()
        return code

    def audit(self) -> None:
        assert len(self.coefficients) == 60
        assert len(self.bank_to_logical) == 15
        assert all(len(bank) == 4 for bank in self.bank_to_logical)
        assert sorted(i for bank in self.bank_to_logical for i in bank) == list(range(60))
        assert all(a > 0 and b != 0 for a, b in self.coefficients)
        assert len({Fraction(b, a) for a, b in self.coefficients}) == 60
        assert sum(abs(a) for a, _ in self.coefficients) == 214
        assert sum(abs(b) for _, b in self.coefficients) == 220

    def logical_data(self, physical: Sequence[int]) -> tuple[int, ...]:
        assert len(physical) == 64
        result = [0] * 60
        for bank, indices in enumerate(self.bank_to_logical):
            for lane, index in enumerate(indices):
                result[index] = signed32(physical[bank * 4 + lane])
        return tuple(result)

    def physical_words(self, logical: Sequence[int], check_limbs: Sequence[int]) -> tuple[int, ...]:
        assert len(logical) == 60 and len(check_limbs) == 4
        assert all(INT32_MIN <= x <= INT32_MAX for x in (*logical, *check_limbs))
        return tuple(logical[i] for bank in self.bank_to_logical for i in bank) + tuple(check_limbs)

    def encode(self, logical: Sequence[int]) -> tuple[int, ...]:
        """Produce exact checks using balanced radix-256 signed32 limbs.

        The complete signed32 DATA domain fits: the coefficient absolute sums
        are 214/220, both below the radix 256. Explicit corrupt physical CHECK
        limbs are accepted separately by physical_words().
        """
        sums = [sum(c[axis] * x for c, x in zip(self.coefficients, logical)) for axis in (0, 1)]
        limbs: list[int] = []
        for total in sums:
            low = ((total + 128) % 256) - 128
            high = (total - low) // 256
            if not INT32_MIN <= high <= INT32_MAX:
                raise ValueError("exact checksum exceeds signed32 limb representation")
            limbs += [low, high]
        return self.physical_words(logical, limbs)


@dataclass(frozen=True)
class Verdict:
    status: int
    syndrome: tuple[int, int]
    index: int | None
    patch: int | None
    error: int | None
    output: tuple[int, ...]
    candidate_count: int

    def json(self) -> dict:
        return {"status": STATUS_NAMES[self.status], "status_code": self.status,
                "syndrome": list(self.syndrome), "index": self.index,
                "patch": self.patch, "error": self.error,
                "output": list(self.output), "candidate_count": self.candidate_count}


def decode(code: Code, physical: Sequence[int], valid_count: int = 60) -> Verdict:
    """Decode all sixty physical DATA words, then truncate logical output.

    Axis syndromes report CHECK candidates; they do not establish an actual
    single CHECK fault. Multiple-error inputs can alias any accepted class.
    """
    assert valid_count in (16, 60)
    data = code.logical_data(physical)
    lo0, hi0, lo1, hi1 = (signed32(x) for x in physical[60:64])
    checks = (lo0 + 256 * hi0, lo1 + 256 * hi1)
    syndrome = tuple(sum(pair[axis] * word for pair, word in zip(code.coefficients, data))
                     - checks[axis] for axis in (0, 1))
    s0, s1 = syndrome
    assert abs(s0) <= 471 * (1 << 31)
    assert abs(s1) <= 477 * (1 << 31)
    assert all(-(1 << 40) <= x < (1 << 40) for x in syndrome)
    if s0 == 0 and s1 == 0:
        return Verdict(PASS, syndrome, None, None, None, data[:valid_count], 0)
    if s0 == 0 or s1 == 0:
        return Verdict(CHECK, syndrome, None, None, None, data[:valid_count], 0)

    # An exhaustive set of exact rational solutions is mathematically separate
    # from the RTL's absolute-slope search and Bezout error reconstruction.
    candidates: list[tuple[int, int, int]] = []
    for index, (a, b) in enumerate(code.coefficients):
        error0, error1 = Fraction(s0, a), Fraction(s1, b)
        if error0 != error1 or error0.denominator != 1:
            continue
        error = error0.numerator
        patch = data[index] - error
        if INT32_MIN <= patch <= INT32_MAX:
            corrected = list(data)
            corrected[index] = patch
            assert all(sum(pair[axis] * word for pair, word in zip(code.coefficients, corrected))
                       == checks[axis] for axis in (0, 1))
            candidates.append((index, error, patch))
    if len(candidates) != 1:
        return Verdict(DUE, syndrome, None, None, None, data[:valid_count], len(candidates))
    index, error, patch = candidates[0]
    corrected = list(data)
    corrected[index] = patch
    return Verdict(CORRECTED, syndrome, index, patch, error, tuple(corrected[:valid_count]), 1)
