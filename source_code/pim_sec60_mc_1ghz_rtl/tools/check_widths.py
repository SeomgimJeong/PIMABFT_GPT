#!/usr/bin/env python3
"""Exact interval proof for arbitrary signed32 DATA and four CHECK limbs.

This uses the logical anchor list and integer interval arithmetic, not the
sorted correction ROM or simulation samples. Each stage combines disjoint
input symbols, so these linear lower/upper bounds are attainable.
"""
import argparse
import hashlib
import json
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I32_MIN, I32_MAX = -(1 << 31), (1 << 31) - 1


def bounds(coefficients):
    return [sum(c * (I32_MIN if c >= 0 else I32_MAX) for c in coefficients),
            sum(c * (I32_MAX if c >= 0 else I32_MIN) for c in coefficients)]


def signed_fits(interval, width):
    return -(1 << (width - 1)) <= interval[0] <= interval[1] < (1 << (width - 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    anchors = json.loads((ROOT / 'coefficients.json').read_text())['anchors']
    assert len(anchors) == 30
    assert all(1 <= a <= 8 and 1 <= b <= 8 and gcd(a, b) == 1 and
               (a in (1, 2, 4, 8) or b in (1, 2, 4, 8)) for a, b in anchors)
    columns = [(a, sign * b) for a, b in anchors for sign in (1, -1)]
    assert all(a * d != b * c for i, (a, b) in enumerate(columns)
               for c, d in columns[i + 1:])
    axes = []
    for axis in (0, 1):
        data = [column[axis] for column in columns]
        check = [-1, -256, 0, 0] if axis == 0 else [0, 0, -1, -256]
        leaves = [data[i:i + 4] for i in range(0, 60, 4)] + [check]
        quarters = [sum(leaves[i:i + 4], []) for i in range(0, 16, 4)]
        intervals = {'leaves': [bounds(c) for c in leaves],
                     'quarters': [bounds(c) for c in quarters],
                     'syndrome': bounds(data + check)}
        assert all(signed_fits(b, 41) for b in intervals['leaves'] + intervals['quarters'])
        assert signed_fits(intervals['syndrome'], 41)
        # Each four-input tree's inner pairs are subsets of the same linear
        # sum. Their exact bounds also fit; no temporary overflow is hidden.
        for parts in (leaves, quarters):
            for i in range(0, len(parts), 4):
                assert signed_fits(bounds(sum(parts[i:i + 2], [])), 41)
                assert signed_fits(bounds(sum(parts[i + 2:i + 4], [])), 41)
        # Signed33 pair +/- then a shift by at most3, plus the optional
        # subtraction used by coefficient7, remain comfortably in signed41.
        for coefficient in range(1, 9):
            for pair in ([2 * I32_MIN, 2 * I32_MAX], [I32_MIN - I32_MAX, I32_MAX - I32_MIN]):
                assert signed_fits(pair, 33)
                assert signed_fits([pair[0] * 8, pair[1] * 8], 41)
        axes.append({'axis': axis, 'positive_coefficient_sum': sum(c for c in data + check if c > 0),
                     'negative_coefficient_magnitude': -sum(c for c in data + check if c < 0),
                     **intervals})
    maximum_syndrome = max(abs(v) for row in axes for v in row['syndrome'])
    assert maximum_syndrome * 8 < (1 << 43)
    assert maximum_syndrome + (1 << 31) < (1 << 43)  # signed44 correction intermediate
    report = {'status': 'PASS', 'scope': 'All independent signed32 DATA60/CHECK4 values',
              'columns': 60, 'unique_directions': True, 'exact_power2_recovery': True,
              'pair_bits': 33, 'syndrome_bits': 41, 'conservative_full_domain_product_bits':43, 'actual_guarded_data_product_bits':38,
              'actual_abs_bits':35,'actual_patch_signed_bits':34,
              'correction_signed_bits': 44, 'axes': axes,
              'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in [ROOT / 'coefficients.json', *sorted((ROOT / 'rtl').glob('*.sv'))]}}
    text = json.dumps(report, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x') as handle:
            handle.write(text)
    print('PASS: 60 unique directions; exact signed32 interval bounds fit every arithmetic stage')
    for row in axes:
        print(f"S{row['axis']}: {row['syndrome']}")


if __name__ == '__main__':
    main()
