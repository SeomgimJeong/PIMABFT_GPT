"""Declared code candidates only; not an integrated MC producer or RTL decoder."""
from itertools import combinations
from math import comb
import hashlib
import json

COMPACT = {
    2: [[1, 1], [1, -1], [1, 2], [1, -2], [2, 1], [2, -1]],
    4: [[1, -1, -1, -1], [1, 2, -2, 1], [3, -2, 1, 2],
        [2, 2, -3, -1], [2, -3, -1, 1], [2, 1, 2, -3]],
    8: [[1, -1, -1, -1, -6, 4, -6, 2], [1, 2, -2, 1, 3, -3, -5, 6],
        [3, -2, 1, 2, 4, 6, -5, 2], [2, 2, -3, -1, 1, 5, 2, 3],
        [2, -3, -1, 1, -5, 2, 4, -6], [2, 1, 2, -3, 5, -1, -6, -5]]
}


def coefficients(g, t):
    if g not in (2, 4, 8, 16, 32, 64) or t not in (1, 2, 3):
        raise ValueError("undeclared g/t")
    if t == 1:
        return [[1] * g, list(range(-g // 2, 0)) + list(range(1, g // 2 + 1))]
    if g in COMPACT:
        return [row[:] for row in COMPACT[g][:2 * t]]
    if t == 2:
        return [[i ** a for i in range(1, g + 1)] for a in range(4)]
    raise ValueError("large-g TEC decoder unavailable; no mathematical fallback")


def determinant(matrix):
    a = [row[:] for row in matrix]
    if not a:
        return 1
    prior, sign, n = 1, 1, len(a)
    for k in range(n - 1):
        if not a[k][k]:
            pivot_row = next((i for i in range(k + 1, n) if a[i][k]), None)
            if pivot_row is None:
                return 0
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                q, remainder = divmod(a[i][j] * pivot - a[i][k] * a[k][j], prior)
                assert remainder == 0
                a[i][j] = q
            a[i][k] = 0
        prior = pivot
    return sign * a[-1][-1]


def signed_bits(lo, hi):
    bits = 1
    while lo < -(1 << (bits - 1)) or hi >= 1 << (bits - 1):
        bits += 1
    return bits


def describe(g, t):
    K = coefficients(g, t)
    widths = [8] * g + [signed_bits(
        sum(k * (-128 if k > 0 else 127) for k in row),
        sum(k * (127 if k > 0 else -128) for k in row)) for row in K]
    return dict(g=g, t=t, r=2*t, K=K,
                matrix_sha256=hashlib.sha256(json.dumps(K, separators=(",", ":")).encode()).hexdigest(),
                source_role_bits=widths, root_role_bits=[b + 20 for b in widths],
                supports_up_to_t=sum(comb(g + 2*t, k) for k in range(1, t + 1)),
                runtime_decoder="NOT_INTEGRATED", solver_intermediate_widths="REQUIRES_SEPARATE_PROOF")


def validate_minors(g, t):
    """Every square K minor nonzero implies any <=2t columns of [K|-I] independent."""
    K = coefficients(g, t)
    count = 0
    for size in range(1, min(g, 2*t) + 1):
        for rows in combinations(range(2*t), size):
            for cols in combinations(range(g), size):
                assert determinant([[K[i][j] for j in cols] for i in rows]) != 0
                count += 1
    assert count == comb(g + 2*t, 2*t) - 1
    return dict(**describe(g, t), exact_square_minors=count, status="PASS_CODE_STRUCTURE_ONLY")
