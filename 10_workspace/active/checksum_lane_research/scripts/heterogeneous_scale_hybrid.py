"""Reference 4/5-CHECK hybrid with arbitrary per-weight UINT8 scales.

Exact 3-limb sum and 1/2-limb modular position check, all INT8 MAC operands.
Single physical ACC32 output replacement; trusted precomputed metadata.
No retry. Bounds/gcd are necessary conditions, never assumptions of reachability.
Python 3.10+, standard library. This is arithmetic validation, not RTL/PPA.
"""
import json
import math
import random
from collections import Counter

MIN32, MAX32 = -(1 << 31), (1 << 31) - 1


def limbs(v, n):
    result = []
    for _ in range(n):
        digit = (v + 128) % 256 - 128
        result.append(digit)
        v = (v - digit) // 256
    assert v == 0
    return result


def join(digits):
    return sum(v * 256 ** r for r, v in enumerate(digits))


def metadata(row):
    pos, neg = sum(max(v, 0) for v in row), sum(max(-v, 0) for v in row)
    return (-128 * pos - 127 * neg, 127 * pos + 128 * neg, math.gcd(*row))


def valid(v, meta):
    lo, hi, g = meta
    return lo <= v <= hi and (v % g == 0 if g else v == 0)


def encode(u, x, modulus):
    n = len(u)
    b = list(range(1, n + 1))
    nd = 1 if modulus <= 256 else 2
    rows = [[] for _ in range(3 + nd)]
    for col in zip(*u):
        exact = sum(col)
        weighted = sum(c * v for c, v in zip(b, col))
        # This interval also handles 65521, whose centered residue overflows.
        lower = -128 if nd == 1 else -32896
        residue = lower + (weighted - lower) % modulus
        for row, digit in zip(rows, limbs(exact, 3) + limbs(residue, nd)):
            row.append(digit)
    y = [sum(v * a for v, a in zip(row, x)) for row in u]
    z = [sum(v * a for v, a in zip(row, x)) for row in rows]
    assert all(MIN32 <= v <= MAX32 for v in y + z)
    assert join(z[:3]) == sum(y)
    assert (join(z[3:]) - sum(c * v for c, v in zip(b, y))) % modulus == 0
    return y, z, [metadata(row) for row in u], [metadata(row) for row in rows]


def decode(y, z, modulus, dm, cm, use_physical_pruning=True):
    e = sum(y) - join(z[:3])
    residue = (sum((i + 1) * v for i, v in enumerate(y)) - join(z[3:])) % modulus
    bad_data = {i for i, v in enumerate(y) if not valid(v, dm[i])}
    if e == 0:
        return (list(y), "DATA_SAFE") if not bad_data else (None, "DUE")

    hypotheses = []
    if not use_physical_pruning or all(valid(v, cm[i]) for i, v in enumerate(z)):
        for i, v in enumerate(y):
            if bad_data <= {i} and (i + 1) * e % modulus == residue and valid(v - e, dm[i]):
                repaired = list(y)
                repaired[i] -= e
                hypotheses.append(repaired)

    if residue == 0 and not bad_data:
        if not use_physical_pruning:
            hypotheses.append(list(y))
        else:
            # Under an exact-CHECK fault, true z[r] = observed z[r] + e/256^r.
            for r in range(3):
                unit = 256 ** r
                if e % unit == 0 and all(valid(v, cm[k]) for k, v in enumerate(z) if k != r):
                    repaired_check = z[r] + e // unit
                    if MIN32 <= repaired_check <= MAX32 and valid(repaired_check, cm[r]):
                        hypotheses.append(list(y))
    if not hypotheses or any(h != hypotheses[0] for h in hypotheses[1:]):
        return None, "DUE"
    return hypotheses[0], "DATA_SAFE" if hypotheses[0] == y else "CORRECTED"


def main():
    rng = random.Random(0x20261116)
    summary = []
    for p in (239, 251, 63157, 65521):
        n = 60 if p < 256 else 59
        counts = Counter()
        for length in (8, 32, 128, 512):
            for mode in ("independent_each_weight", "independent_blocks_8"):
                scales = [[rng.randrange(256) for _ in range(length if mode.endswith("weight") else length // 8)] for _ in range(n)]
                weights = [[rng.randrange(-128, 128) for _ in range(length)] for _ in range(n)]
                u = [[w * scales[i][j if mode.endswith("weight") else j // 8] for j, w in enumerate(row)] for i, row in enumerate(weights)]
                x = [rng.randrange(-128, 128) for _ in range(length)]
                y, z, dm, cm = encode(u, x, p)
                golden = y + z
                cases = []
                for i, original in enumerate(golden):
                    values = [MIN32, MAX32, rng.randint(MIN32, MAX32), original + p, original - p]
                    for bit in range(32):
                        raw = (original & 0xffffffff) ^ (1 << bit)
                        values.append(raw if raw <= MAX32 else raw - 2**32)
                    cases.extend((i, v) for v in values if MIN32 <= v <= MAX32 and v != original)
                for i, changed in cases:
                    received = list(golden)
                    received[i] = changed
                    result, status = decode(received[:n], received[n:], p, dm, cm)
                    old, old_status = decode(received[:n], received[n:], p, dm, cm, False)
                    assert result is None or result == y
                    assert old is None or old == y
                    if old is not None:
                        assert result == y
                    if i < n and (changed - golden[i]) % p:
                        assert result == y
                    counts[status] += 1
                    counts["DATA_faults" if i < n else "CHECK_faults"] += 1
                    if old is None and result is not None:
                        counts["additional_resolutions_physical_CHECK_bounds"] += 1
                    counts["cases"] += 1
                counts["fixtures"] += 1
        summary.append({"modulus": p, "DATA_lanes": n, "CHECK_lanes": 64 - n, "counts": dict(counts)})

    # All DATA values satisfy their range, but the only exact-CHECK hypothesis
    # is out of its physical bound. One lattice-valid DATA candidate remains.
    p = 239
    observed = [p, 10]
    z = [10, 0, 0, 20]
    dm = [(-p, p, p), (0, 20, 1)]
    cm = [(-128, 127, 1), (0, 0, 0), (0, 0, 0), (-128, 127, 1)]
    assert decode(observed, z, p, dm, cm, False)[0] is None
    assert decode(observed, z, p, dm, cm)[0] == [0, 10]
    print(json.dumps({"status": "PASS", "scope": "synthetic integer MAC, variable scale within Y, single arbitrary physical output replacement", "pruning_witness": "239 multiple with physical-CHECK hypothesis rejected", "results": summary}, indent=2))


if __name__ == "__main__":
    main()
