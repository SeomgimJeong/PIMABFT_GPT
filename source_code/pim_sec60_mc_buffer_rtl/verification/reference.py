"""Independent exact specification; only the unsorted logical anchors are shared.

This model never reads the generated RTL lookup tables or their search order.
Physical CHECK encoding is C = signed(lo) + 256*signed(hi).
"""
from dataclasses import dataclass
from fractions import Fraction

I32_MIN, I32_MAX = -(1 << 31), (1 << 31) - 1
PASS, CHECK_CANDIDATE, CORRECTED, DUE = range(4)
NAMES = ('PASS', 'CHECK_CANDIDATE', 'CORRECTED', 'DUE')


def checks_for_sums(sums):
    limbs = []
    for total in sums:
        lo = (total + 128) % 256 - 128
        hi = (total - lo) // 256
        assert I32_MIN <= hi <= I32_MAX
        limbs.extend((lo, hi))
    return tuple(limbs)


def encode(data, columns):
    return checks_for_sums([sum(c[k] * x for c, x in zip(columns, data)) for k in (0, 1)])


@dataclass(frozen=True)
class Verdict:
    status: int
    s0: int
    s1: int
    candidate: int | None
    patch: int | None
    read: bool


def decode(data, checks, columns):
    assert len(data) == 60 and len(checks) == 4
    assert all(I32_MIN <= x <= I32_MAX for x in (*data, *checks))
    s0 = sum(c[0] * x for c, x in zip(columns, data)) - checks[0] - 256 * checks[1]
    s1 = sum(c[1] * x for c, x in zip(columns, data)) - checks[2] - 256 * checks[3]
    assert abs(s0) <= 471 * (1 << 31) and abs(s1) <= 477 * (1 << 31)
    assert -(1 << 40) <= s0 < (1 << 40) and -(1 << 40) <= s1 < (1 << 40)
    if s0 == 0 and s1 == 0:
        return Verdict(PASS, s0, s1, None, None, False)
    if s0 == 0 or s1 == 0:
        return Verdict(CHECK_CANDIDATE, s0, s1, None, None, False)
    solutions = [(i, Fraction(s0, a)) for i, (a, b) in enumerate(columns)
                 if Fraction(s0, a) == Fraction(s1, b)]
    assert len(solutions) <= 1
    if solutions and solutions[0][1].denominator == 1:
        index, error = solutions[0]
        patch = data[index] - int(error)
        if I32_MIN <= patch <= I32_MAX:
            fixed = list(data)
            fixed[index] = patch
            assert sum(c[0] * x for c, x in zip(columns, fixed)) == checks[0] + 256 * checks[1]
            assert sum(c[1] * x for c, x in zip(columns, fixed)) == checks[2] + 256 * checks[3]
            return Verdict(CORRECTED, s0, s1, index, patch, True)
        return Verdict(DUE, s0, s1, index, None, True)
    return Verdict(DUE, s0, s1, None, None, False)
