"""Boundary examples for exact integer UINT8 scaling in narrow CHECK MACs."""

from math import gcd
from functools import reduce
import json


def signed32(value):
    return (value + 2**31) % 2**32 - 2**31


def recover_pre_scale(wrapped, scale, lower, upper):
    """Solve scale*u == wrapped (mod 2**32) inside a known clean interval."""
    common = gcd(scale, 2**32)
    if wrapped % common:
        return []
    modulus = 2**32 // common
    residue = (wrapped // common) * pow(scale // common, -1, modulus) % modulus
    first = residue + ((lower - residue + modulus - 1) // modulus) * modulus
    return list(range(first, upper + 1, modulus))


def main():
    different_constant_scales = [3, 7, 239, 255]
    clean_unscaled = [-21, 35, -170, 121]
    assert [s*u // s for s, u in zip(different_constant_scales, clean_unscaled)] == clean_unscaled

    # Within one lane, two different scales generally cannot be factored out.
    scales = [2, 3]
    weights = [1, 1]
    outputs = [sum(s*w*x for s, w, x in zip(scales, weights, activation)) for activation in ([1, 0], [0, 1])]
    assert outputs == [2, 3]
    assert reduce(gcd, [s*w for s, w in zip(scales, weights)]) == 1

    # A pre-scale one-bit fault is systematically invisible to the location check
    # when the scale itself equals the modulus.
    for modulus in [239, 251]:
        assert all((modulus * (1 << bit)) % modulus == 0 for bit in range(8))

    # Four products suffice for a scale-byte change to evade the p=63157
    # location syndrome, despite p protecting every single weight-byte fault.
    products_63157 = [(-128, -128), (-128, -128), (127, 127), (124, 115)]
    assert sum(a*b for a, b in products_63157) == 63157
    products_65521 = [(-128, -128)] * 4 + [(3, -5)]
    assert sum(a*b for a, b in products_65521) == 65521
    assert all(abs(factor) < 461 for factor in [-255, 255, -128, 127, 0])

    # Wrapping can invalidate ordinary division, even with a constant scale.
    scale, unscaled = 255, 9_000_000
    wrapped = signed32(scale * unscaled)
    assert wrapped // scale != unscaled
    assert recover_pre_scale(wrapped, scale, 0, 10_000_000) == [unscaled]

    # Even scales produce several modular lifts if the clean interval is too wide.
    scale = 128
    period = 2**32 // gcd(scale, 2**32)
    assert signed32(scale * 0) == signed32(scale * period)
    assert recover_pre_scale(0, scale, 0, period) == [0, period]

    print(json.dumps({
        "different_constant_scales_factor_exactly": True,
        "varying_scale_counterexample": {"scales": scales, "weights": weights, "outputs": outputs, "common_factor": 1},
        "one_byte_modulus_systematic_failure_scales": [239, 251],
        "scale_fault_location_aliases": {"63157": products_63157, "65521": products_65521},
        "normal_wrap_example": {"scale": 255, "unscaled": unscaled, "wrapped": wrapped, "incorrect_ordinary_quotient": wrapped // 255},
        "scale128_lifting_period": period,
        "scale128_clean_interval_width_for_unique_lift": "strictly less than 2**25",
        "global_lmax_for_integer_injectivity_under_int8_input_bounds": (2**25 - 1) // 32640,
    }, indent=2))


if __name__ == "__main__":
    main()
