#!/usr/bin/env python3
"""Timing-aware ACC32 certificates; synthetic arithmetic, not native timing/BER.

A single <=h-bit XOR at one post-B8 ACC update is followed by fault-free
modulo-2**32 additions. Golden outputs/metadata remain exact and trusted.
This offline sufficient-condition certifier adds no decoder or PIM operations.
Python 3.10+ standard library; existing physical-hypothesis decoder unchanged.
"""
import argparse
import hashlib
import itertools
import json
import math
import platform
from functools import lru_cache
from pathlib import Path

WIDTH = 32
MOD = 1 << WIDTH
MIN32, MAX32 = -(1 << 31), (1 << 31) - 1
CASES = ((239, 2), (251, 2), (63157, 5), (65521, 2))


def cyclic_weight(value, width=WIDTH, witness=False):
    """Minimum nonzero signed digits at positions0..width-1 modulo2**width.

    Carry is discarded at width, because the objective is a residue rather
    than an integer equality. Digits at distinct positions correspond to a
    possible XOR difference; actual prefix reachability is not assumed.
    """
    value %= 1 << width
    states = {0: (0, ())}
    for bit in range(width):
        nxt = {}
        for carry, (cost, digits) in states.items():
            for digit in (-1, 0, 1):
                residual = ((value >> bit) & 1) + carry - digit
                if residual % 2:
                    continue
                next_carry = residual // 2
                candidate = (cost + (digit != 0), digits + (digit,))
                if next_carry not in nxt or candidate[0] < nxt[next_carry][0]:
                    nxt[next_carry] = candidate
        states = nxt
    cost, digits = min(states.values(), key=lambda pair: pair[0])
    assert (sum(digit << bit for bit, digit in enumerate(digits)) - value) % (1 << width) == 0
    return (cost, digits) if witness else cost


def sparse_blind_errors(modulus, bits, width=WIDTH):
    """Exact alternative enumeration for small h; return positive |e|<2**w."""
    ring = 1 << width
    errors = set()
    representations = 0
    for size in range(1, bits + 1):
        for positions in itertools.combinations(range(width), size):
            for signs in itertools.product((-1, 1), repeat=size):
                delta = sum(sign << position for sign, position in zip(signs, positions))
                representations += 1
                residue = delta % ring
                for error in (residue, ring - residue):
                    if 0 < error < ring and error % modulus == 0:
                        errors.add(error)
    return sorted(errors), representations


@lru_cache(None)
def radius_certificate(modulus, bits):
    if bits <= 3:
        errors, scanned = sparse_blind_errors(modulus, bits)
        method = "all_signed_sparse_differences_mod_2^32"
    else:
        # 63157 has only68004 positive multiples below2**32.
        assert modulus >= 1000, "large small-modulus scans are outside this tool"
        errors = [e for e in range(modulus, MOD, modulus) if cyclic_weight(e) <= bits]
        scanned = (MOD - 1) // modulus
        method = "all_positive_modulus_multiples_cyclic_digit_DP"
    radius = min(errors) if errors else MOD
    cost, digits = cyclic_weight(radius if radius < MOD else 0, witness=True)
    assert all(cyclic_weight(e) <= bits and e % modulus == 0 for e in errors)
    # Strict width<radius, including equality as NO_CERTIFICATE.
    max_l = (radius - 1) // 8323200
    return {
        "modulus": modulus, "fault_bits": bits, "radius": radius,
        "blind_positive_errors": errors, "enumeration_method": method,
        "enumeration_cases": scanned, "minimum_witness_weight": cost,
        "minimum_witness_digits": [[i, d] for i, d in enumerate(digits) if d],
        "universal_data_max_scalar_L": min(512, max_l),
        "universal_data_max_B8_L": min(512, max_l // 8 * 8),
        "physical_CHECK_width_L512": 32640 * 512,
        "physical_CHECK_L512_pass": 32640 * 512 < radius,
    }


def check_dp():
    # Exhaustive independent ternary representations on small rings.
    checked_residues = checked_representations = 0
    for width in range(1, 9):
        best = [width + 1] * (1 << width)
        for digits in itertools.product((-1, 0, 1), repeat=width):
            residue = sum(d << i for i, d in enumerate(digits)) % (1 << width)
            best[residue] = min(best[residue], sum(d != 0 for d in digits))
            checked_representations += 1
        for residue, expected in enumerate(best):
            assert cyclic_weight(residue, width) == expected
            checked_residues += 1
    return {"small_ring_residues": checked_residues,
            "small_ring_ternary_representations": checked_representations}


def check_transition():
    # Exhaustive tiny-word XOR/continued-addition identity, including wrap.
    width, ring = 6, 64
    masks = [m for m in range(1, ring) if m.bit_count() <= 2]
    checked = wraps = 0
    signed = lambda x: (x + ring // 2) % ring - ring // 2
    for before in range(-32, 32):
        for mask in masks:
            changed = signed((before % ring) ^ mask)
            delta = changed - before
            for final in range(-32, 32):
                suffix = final - before
                observed = signed(changed + suffix)
                error = observed - final
                assert (error - delta) % ring == 0
                assert cyclic_weight(error, width) <= 2
                checked += 1
                wraps += error != delta
    return {"small_word_transitions": checked, "changed_error_due_to_wrap": wraps}


def row_metadata(row):
    pos, neg = sum(max(v, 0) for v in row), sum(max(-v, 0) for v in row)
    return -128 * pos - 127 * neg, 127 * pos + 128 * neg, math.gcd(*row)


def limbs(value, count):
    result = []
    for _ in range(count):
        digit = (value + 128) % 256 - 128
        result.append(digit)
        value = (value - digit) // 256
    if value:
        raise ValueError("exact CHECK packing certificate failed")
    return result


def certify_trace(trace, modulus, bits):
    """For actual supplied W/S only; no scale generation or fitting.

    One-limb moduli use exact3+mod1. Two-limb moduli require60 explicit signs
    and certify existing exact2+mod2 packing (t=+1,-1,...,+30,-30).
    Passing is sufficient, not necessary. Failure never requests a PIM retry.
    """
    weights, scales, block = trace["weights"], trace["scales"], trace["block_size"]
    if type(block) is not int or block <= 0 or block % 8 or len(weights) != 60 or len(scales) != 60:
        raise ValueError("require60 rows and a positive B8-aligned block_size")
    length = len(weights[0])
    if not 8 <= length <= 512 or length % 8 or length % block:
        raise ValueError("require B8-aligned L in8..512 and integral scale blocks")
    if any(len(r) != length for r in weights) or any(len(r) != length // block for r in scales):
        raise ValueError("W/S shape mismatch")
    if any(type(v) is not int or not -128 <= v <= 127 for row in weights for v in row):
        raise ValueError("weights must be signed INT8 integers")
    if any(type(v) is not int or not 0 <= v <= 255 for row in scales for v in row):
        raise ValueError("scales must be UINT8 integers, never inferred")
    if (modulus, bits) not in CASES:
        raise ValueError("supported pairs are239/2,251/2,63157/5,65521/2")
    u = [[w * scales[i][j // block] for j, w in enumerate(row)] for i, row in enumerate(weights)]
    is_two = modulus > 256
    signs = trace.get("signs") if is_two else [1] * 60
    if is_two and (not isinstance(signs, list) or len(signs) != 60 or any(type(s) is not int or s not in (-1, 1) for s in signs)):
        raise ValueError("exact2+mod2 requires60 supplied packing signs; this tool does not search")
    coeffs = [(-1 if i % 2 else 1) * (i // 2 + 1) for i in range(60)] if is_two else list(range(1, 61))
    assert all(math.gcd(c, modulus) == 1 for c in coeffs)
    assert all(math.gcd(a-b, modulus) == 1 for a, b in itertools.combinations(coeffs, 2))
    physical = [[] for _ in range(4)]
    try:
        for col in zip(*u):
            exact = sum(s * v for s, v in zip(signs, col))
            weighted = sum(c * s * v for c, s, v in zip(coeffs, signs, col))
            low = -32896 if is_two else -128
            remainder = low + (weighted - low) % modulus
            digits = limbs(exact, 2 if is_two else 3) + limbs(remainder, 2 if is_two else 1)
            for row, digit in zip(physical, digits):
                row.append(digit)
    except ValueError:
        return {"status": "NO_CERTIFICATE", "reason": "exact_CHECK_packing", "L": length}
    certificate = radius_certificate(modulus, bits)
    radius = certificate["radius"]
    data_meta, check_meta = list(map(row_metadata, u)), list(map(row_metadata, physical))
    widths = [hi - lo for lo, hi, _ in data_meta + check_meta]
    assert all(MIN32 <= lo <= hi <= MAX32 for lo, hi, _ in data_meta + check_meta)
    failed = [i for i, width in enumerate(widths) if width >= radius]
    return {"status": "CERTIFIED" if not failed else "NO_CERTIFICATE", "L": length,
            "modulus": modulus, "fault_bits": bits, "radius": radius,
            "model": "one post-B8 ACC XOR followed by fault-free uint32 additions",
            "DATA_lanes": 60, "CHECK_lanes": 4,
            "packing": "exact2+mod2" if is_two else "exact3+mod1",
            "max_DATA_interval_width": max(widths[:60]),
            "max_CHECK_interval_width": max(widths[60:]),
            "failed_physical_lanes": failed,
            "limitations": "sufficient bound only; final-update/range/gcd pruning may certify more; actual scale semantics still required"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--modulus", type=int, default=239)
    parser.add_argument("--bits", type=int, default=2)
    args = parser.parse_args()
    if args.trace:
        raw = args.trace.read_bytes()
        result = certify_trace(json.loads(raw), args.modulus, args.bits)
        result["input_sha256"] = hashlib.sha256(raw).hexdigest()
    else:
        result = {"status": "PASS", "scope": "exact finite offline arithmetic certification; no real trace or BER",
                  "DP_crosscheck": check_dp(), "transition_crosscheck": check_transition(),
                  "radius_certificates": [radius_certificate(m, h) for m, h in CASES]}
        assert [r["radius"] for r in result["radius_certificates"]] == [3759144960, 33554433, 2950695040, 4293984256]
    result["python"] = platform.python_version()
    result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
