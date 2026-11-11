#!/usr/bin/env python3
"""Audit the frontend's compressor and early-zero identities with exact integers.

This is an algebra/width audit, not RTL simulation or timing evidence. The
separate top-level HDL regression checks the implemented circuit against its
independent unbounded-integer/Fraction specification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 41
MASK = (1 << WIDTH) - 1


def expansion(word: int, coefficient: int) -> tuple[int, int, int]:
    """Return two shifted/inverted rows and the shared +1 correction count."""
    magnitude = abs(coefficient)
    high_shift = 0 if magnitude == 1 else 1 if magnitude <= 3 else 2 if magnitude <= 6 else 3
    high = (word << high_shift) & MASK
    has_low = magnitude in (3, 5, 6, 7)
    low = ((word << 1) if magnitude == 6 else word) & MASK if has_low else 0
    negative_high = coefficient < 0
    negative_low = (coefficient < 0) ^ (magnitude == 7)
    return (
        (~high & MASK) if negative_high else high,
        ((~low & MASK) if negative_low else low) if has_low else 0,
        int(negative_high) + (int(negative_low) if has_low else 0),
    )


def compress_three(x: int, y: int, z: int) -> tuple[int, int]:
    return x ^ y ^ z, (((x & y) | (x & z) | (y & z)) << 1) & MASK


def compress_to_two(values: list[int]) -> tuple[int, int]:
    """General reduction, independently checked against Python's exact sum."""
    while len(values) > 2:
        replacement = []
        for index in range(0, len(values) - 2, 3):
            replacement.extend(compress_three(*values[index:index + 3]))
        remainder = len(values) % 3
        if remainder:
            replacement.extend(values[-remainder:])
        values = replacement
    return values[0], values[1]


def zero_predicate(u: int, v: int, width: int) -> bool:
    return (u ^ v) == (((u | v) << 1) & ((1 << width) - 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Fresh JSON file; stdout is always emitted')
    parser.add_argument('--seed', type=int, default=20261111)
    args = parser.parse_args()
    if args.output is not None and args.output.exists():
        raise SystemExit(f'Refusing to overwrite prior audit evidence: {args.output}')

    rng = random.Random(args.seed)
    checks = {}
    coefficient_cases = 0
    for coefficient in [*range(-8, 0), *range(1, 9)]:
        words = [-(1 << 31), (1 << 31) - 1, -1, 0, 1]
        words.extend(rng.randint(-(1 << 31), (1 << 31) - 1) for _ in range(2000))
        for word in words:
            a, b, correction = expansion(word & MASK, coefficient)
            assert (a + b + correction) & MASK == (coefficient * word) & MASK
            coefficient_cases += 1
    checks['signed_int32_shift_invert_expansion_cases'] = coefficient_cases

    compressor_cases = 0
    for count in (3, 4, 9, 16):
        for _ in range(5000):
            values = [rng.getrandbits(WIDTH) for _ in range(count)]
            u, v = compress_to_two(values)
            assert (u + v) & MASK == sum(values) & MASK
            compressor_cases += 1
    checks['arbitrary_41bit_modular_compressor_cases'] = compressor_cases

    zero_cases = 0
    for width in range(1, 9):
        mask = (1 << width) - 1
        for u in range(1 << width):
            for v in range(1 << width):
                assert zero_predicate(u, v, width) == (((u + v) & mask) == 0)
                zero_cases += 1
    for _ in range(10000):
        u, v = rng.getrandbits(WIDTH), rng.getrandbits(WIDTH)
        assert zero_predicate(u, v, WIDTH) == (((u + v) & MASK) == 0)
        zero_cases += 1
        v = -u & MASK
        assert zero_predicate(u, v, WIDTH)
        zero_cases += 1
    checks['early_zero_predicate_cases'] = zero_cases

    coefficients_path = ROOT / 'coefficients.json'
    anchors = json.loads(coefficients_path.read_text())['anchors']
    columns = [(a, b * sign) for a, b in anchors for sign in (1, -1)]
    bounds = []
    for axis in (0, 1):
        # Each syndrome has -lo and -256*hi in addition to its DATA columns.
        weights = [column[axis] for column in columns] + [-1, -256]
        low = sum(weight * (-(1 << 31) if weight > 0 else (1 << 31) - 1) for weight in weights)
        high = sum(weight * ((1 << 31) - 1 if weight > 0 else -(1 << 31)) for weight in weights)
        assert -(1 << 40) <= low <= high < (1 << 40)
        bounds.append({'axis': axis, 'minimum': low, 'maximum': high})

    summary = {
        'status': 'PASS', 'seed': args.seed, 'checks': checks,
        'total_algebra_cases': sum(checks.values()), 'syndrome_exact_bounds': bounds,
        'coefficient_sha256': hashlib.sha256(coefficients_path.read_bytes()).hexdigest(),
        'scope': 'Mathematical identities and exact width bounds only; not RTL or STA evidence',
    }
    encoded = json.dumps(summary, indent=2) + '\n'
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded)
    print(encoded, end='')


if __name__ == '__main__':
    main()
