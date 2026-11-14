"""Check the exact scope of checkpoint-local heterogeneous scale normalization.

This arithmetic reference supports distinct nonzero scales on all four physical
CHECK lanes. DATA scales may be zero. A scale must stay constant within one
checkpoint; the counterexample in run() demonstrates why a sum of differently
scaled blocks cannot be normalized as a whole. No timing or PPA is modeled.
"""

import json
import random

from scale_factored_sec import COEFFICIENTS, split_signed8, signed32


def required_width(length):
    return 1 + (16384 * length).bit_length()


def normalize(word, scale, width):
    if scale == 0:
        return 0
    shift = (scale & -scale).bit_length() - 1
    assert width <= 32 - shift
    odd = scale >> shift
    modulus = 1 << width
    residue = ((word >> shift) * pow(odd, -1, modulus)) % modulus
    return residue if residue < modulus // 2 else residue - modulus


def compute_checkpoint(weights, activation, scales):
    length = len(activation)
    assert len(scales) == 64 and all(scales[i] for i in range(60, 64))
    unscaled = [sum(w * x for w, x in zip(row, activation))
                if scales[i] else 0 for i, row in enumerate(weights)]
    for k in range(2):
        low_output = 0
        high_output = 0
        for j in range(length):
            value = sum(COEFFICIENTS[i][k] * weights[i][j]
                        for i in range(60) if scales[i])
            low, high = split_signed8(value)
            low_output += low * activation[j]
            high_output += high * activation[j]
        unscaled.extend((low_output, high_output))
    return [signed32(scale * value)
            for scale, value in zip(scales, unscaled)], unscaled


def repair_data(words, scales, width):
    values = [normalize(word, scale, width)
              for word, scale in zip(words, scales)]
    first = sum(a * q for (a, _), q in zip(COEFFICIENTS, values))
    first -= values[60] + 256 * values[61]
    second = sum(b * q for (_, b), q in zip(COEFFICIENTS, values))
    second -= values[62] + 256 * values[63]
    status = "NORMALIZED"
    if first and second:
        candidates = [i for i, ((a, b), scale) in
                      enumerate(zip(COEFFICIENTS, scales))
                      if scale and first * b == second * a and first % a == 0]
        assert len(candidates) == 1
        index = candidates[0]
        values[index] -= first // COEFFICIENTS[index][0]
        status = "DATA"
    elif first or second:
        status = "CHECK"
    # Canonical re-encoding also repairs raw faults erased by normalization.
    output = [signed32(scale * value)
              for scale, value in zip(scales[:60], values[:60])]
    return output, status


def run():
    rng = random.Random(2026111502)
    checked_scalar_cases = 0
    for length in (1, 8, 64, 512, 1023):
        width = required_width(length)
        lower = -16256 * length
        upper = 16384 * length
        for scale in range(1, 256):
            for unscaled in (lower, upper, -1, 0, 1,
                             rng.randint(lower, upper)):
                assert normalize(signed32(scale * unscaled), scale, width) == unscaled
                checked_scalar_cases += 1

    data_cases = 0
    check_cases = 0
    for length in (8, 64, 512):
        scales = rng.sample(range(1, 256), 64)
        scales[0] = 0
        weights = [[rng.randrange(-128, 128) for _ in range(length)]
                   for _ in range(60)]
        activation = [rng.randrange(-128, 128) for _ in range(length)]
        words, unscaled = compute_checkpoint(weights, activation, scales)
        width = required_width(length)
        assert repair_data(words, scales, width)[0] == words[:60]
        for lane in range(64):
            replacements = {-(1 << 31), (1 << 31) - 1, -1, 0, 1}
            replacements.update(signed32(words[lane] ^ (1 << bit))
                                for bit in range(32))
            replacements.update(rng.randrange(-(1 << 31), 1 << 31)
                                for _ in range(10))
            # This can alter the physical word while leaving normalized q equal.
            replacements.add(signed32(words[lane] + scales[lane] * (1 << width)))
            for replacement in replacements:
                damaged = words.copy()
                damaged[lane] = replacement
                repaired, status = repair_data(damaged, scales, width)
                assert repaired == words[:60], (length, lane, replacement, status)
                if lane < 60:
                    data_cases += 1
                else:
                    check_cases += 1

    # Same aggregate output with known scales (2, 3), different unscaled sums.
    blocks_a = (0, 2)
    blocks_b = (3, 0)
    assert 2 * blocks_a[0] + 3 * blocks_a[1] == 6
    assert 2 * blocks_b[0] + 3 * blocks_b[1] == 6
    assert sum(blocks_a) != sum(blocks_b)
    # A single constant-scale inverse on the mixed-scale sum is incorrect.
    assert normalize(6, 2, 19) != sum(blocks_a)

    # Balanced 25-bit decoding cannot cover the positive L=1024 endpoint.
    assert normalize(signed32(128 * 16384 * 1024), 128, 25) != 16384 * 1024
    return {
        "status": "PASS",
        "scope": "checkpoint-local scales; one arbitrary physical output fault; DATA repair",
        "different_nonzero_check_scales": True,
        "scalar_normalization_cases": checked_scalar_cases,
        "data_fault_cases": data_cases,
        "check_fault_cases": check_cases,
        "widths": {str(length): required_width(length) for length in (8, 64, 512)},
        "syndrome_widths": {str(length): required_width(length) + 9
                            for length in (8, 64, 512)},
        "safe_integer_no_wrap_L": ((1 << 31) - 1) // (255 * 128 * 128),
        "balanced_modular_wrap_L_all_scales": ((1 << 24) - 1) // 16384,
        "mixed_scale_aggregate_counterexample": {
            "scales": [2, 3], "blocks": [blocks_a, blocks_b],
            "same_scaled_output": 6, "different_unscaled_sums": [2, 3]
        },
        "limitations": [
            "Different scales inside one aggregate require splitting or separate encoding.",
            "Zero CHECK scales erase checksum information and are unsupported.",
            "Individual faulty CHECK limbs need not be recoverable; DATA remains correct.",
            "This reference verifies arithmetic, not hardware latency or area."
        ]
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
