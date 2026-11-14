"""Deterministic arithmetic checks for 59 DATA + 5 checksum lanes."""

from itertools import combinations
from math import gcd, isqrt
import json


def naf(value):
    """Minimum-weight signed-binary expansion, as (bit, coefficient)."""
    terms = []
    bit = 0
    while value:
        coefficient = 2 - value % 4 if value % 2 else 0
        if coefficient:
            terms.append((bit, coefficient))
        value = (value - coefficient) // 2
        bit += 1
    return terms


def min_multiple_weight(modulus):
    # An unrestricted NAF minimum lower-bounds the restricted 32-bit minimum.
    best_weight = 33
    best_multiple = None
    for multiple in range(modulus, 2**32, modulus):
        weight = ((3 * multiple) ^ multiple).bit_count()
        if weight < best_weight:
            best_weight = weight
            best_multiple = multiple
    terms = naf(best_multiple)
    assert len(terms) == best_weight
    assert sum(sign * 2**bit for bit, sign in terms) == best_multiple
    return {
        "modulus": modulus,
        "lower_bound": best_weight,
        "witness_multiple": best_multiple,
        "witness_terms": terms,
        "witness_fits_32_bits": max(bit for bit, _ in terms) < 32,
    }


def is_prime(value):
    return value >= 2 and all(value % divisor for divisor in range(2, isqrt(value) + 1))


def upper_bound_for_all_moduli():
    # A <=6-term signed-binary witness disproves guaranteed correction of 6 flips
    # for every modulus that fits in two signed radix-256 limbs.
    largest_multiplier = 0
    hardest = None
    for modulus in range(2, 65537):
        for multiplier in range(1, (2**32 - 1) // modulus + 1):
            multiple = modulus * multiplier
            if ((3 * multiple) ^ multiple).bit_count() <= 6:
                terms = naf(multiple)
                if max(bit for bit, _ in terms) < 32:
                    break
        else:
            raise AssertionError((modulus, "no bounded witness found"))
        if multiplier > largest_multiplier:
            largest_multiplier = multiplier
            hardest = modulus
    return {"moduli_checked": 65535, "largest_witness_multiplier": largest_multiplier, "hardest_modulus": hardest}


def main():
    coefficients = [sign * value for value in range(1, 30) for sign in [1, -1]] + [30]
    assert len(coefficients) == 59
    assert all(gcd(a-b, 63157) == 1 for a, b in combinations(coefficients, 2))
    assert all(gcd(a, 63157) == 1 for a in coefficients)
    # Signed radix-256 limits, calculated directly from [-128,127] limbs.
    packing = {str(limbs): [-128 * sum(256**j for j in range(limbs)), 127 * sum(256**j for j in range(limbs))] for limbs in [1, 2, 3]}
    exact_weight_range = [-59*255*128, 59*255*127]
    exact_top_limb_max = max(abs((v + 32896)//65536) for v in exact_weight_range)
    reference_moduli = [63157, 60491, 59989, 65521, 65479, 65449]
    result = {
        "coefficient_differences_are_units": True,
        "signed_radix256_packing": packing,
        "exact_checksum_weight_range": exact_weight_range,
        "exact_top_limb_max": exact_top_limb_max,
        "distances": [min_multiple_weight(p) for p in reference_moduli],
        "upper_bound": upper_bound_for_all_moduli(),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
