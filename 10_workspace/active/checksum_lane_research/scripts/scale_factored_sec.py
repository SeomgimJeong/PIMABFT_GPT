"""Arithmetic reference for four INT8 checksum lanes with integer UINT8 scales.

Each independent checkpoint uses a constant trusted scale per DATA lane.
The CHECK path uses unity scale. Its two exact checks use two signed radix-256
limbs apiece. This is a mathematical verification, not a timing/RTL simulation.
Run with Python 3.10+ and no third-party dependencies.
"""

import json
import random


INT32_MIN = -(1 << 31)
INT32_MAX = (1 << 31) - 1
ANCHORS = [
    (1, 1), (1, 2), (2, 1), (1, 3), (3, 1),
    (1, 4), (2, 3), (3, 2), (4, 1), (1, 5),
    (5, 1), (1, 6), (2, 5), (3, 4), (4, 3),
    (5, 2), (6, 1), (1, 7), (7, 1), (1, 8),
    (2, 7), (4, 5), (5, 4), (7, 2), (8, 1),
    (3, 8), (4, 7), (7, 4), (8, 3), (5, 8),
]
COEFFICIENTS = [(a, signed_b) for a, b in ANCHORS for signed_b in (b, -b)]


def signed32(bits):
    bits &= (1 << 32) - 1
    return bits if bits <= INT32_MAX else bits - (1 << 32)


def split_signed8(value):
    low = (value + 128) % 256 - 128
    high = (value - low) // 256
    assert -128 <= low <= 127 and -128 <= high <= 127
    assert value == low + 256 * high
    return low, high


def encode_and_compute(weights, activation, scales):
    """Compute DATA and all four physical CHECK outputs through their MACs."""
    length = len(activation)
    unscaled = [sum(w * x for w, x in zip(row, activation)) for row in weights]
    expected = [scale * value for scale, value in zip(scales, unscaled)]
    assert all(INT32_MIN <= value <= INT32_MAX for value in expected)
    check_outputs = []
    for check_index in range(2):
        low_output = 0
        high_output = 0
        for column in range(length):
            check_weight = sum(
                COEFFICIENTS[row][check_index] * weights[row][column]
                for row in range(60) if scales[row] > 0
            )
            low, high = split_signed8(check_weight)
            low_output += low * activation[column]
            high_output += high * activation[column]
        assert INT32_MIN <= low_output <= INT32_MAX
        assert INT32_MIN <= high_output <= INT32_MAX
        check_outputs.extend((low_output, high_output))
    return expected, check_outputs


def decode(observed, scales, check_outputs):
    """Return corrected DATA under the one-output fault assumption.

Floor quotient and nonnegative remainder are intentional, including for
negative words. A zero-scale lane has expected DATA and encoded row zero.
Single physical CHECK corruption leaves DATA intact and is classified CHECK.
"""
    quotients = []
    invalid = []
    for index, (word, scale) in enumerate(zip(observed, scales)):
        if scale == 0:
            quotients.append(0)
            if word != 0:
                invalid.append(index)
        else:
            quotient, remainder = divmod(word, scale)
            quotients.append(quotient)
            if remainder:
                invalid.append(index)

    checks = [check_outputs[0] + 256 * check_outputs[1],
              check_outputs[2] + 256 * check_outputs[3]]
    syndromes = [
        sum(pair[k] * q for pair, q in zip(COEFFICIENTS, quotients)) - checks[k]
        for k in range(2)
    ]
    first, second = syndromes
    if len(invalid) > 1:
        return None, "DUE"
    if first == 0 and second == 0:
        repaired = [scale * q for scale, q in zip(scales, quotients)]
        return repaired, "CORRECTED" if invalid else "PASS"
    if first == 0 or second == 0:
        return (None, "DUE") if invalid else (list(observed), "CHECK")

    candidates = []
    for index, ((a, b), scale) in enumerate(zip(COEFFICIENTS, scales)):
        if scale == 0 or first * b != second * a or first % a:
            continue
        if invalid and invalid[0] != index:
            continue
        correct_quotient = quotients[index] - first // a
        correct_word = scale * correct_quotient
        if INT32_MIN <= correct_word <= INT32_MAX:
            candidates.append((index, correct_word))
    if len(candidates) != 1:
        return None, "DUE"
    index, correct_word = candidates[0]
    repaired = list(observed)
    repaired[index] = correct_word
    return repaired, "CORRECTED"


def run():
    rng = random.Random(20261115)
    # Distinct directions plus CHECK axes prove the exact single-symbol code.
    columns = COEFFICIENTS + [(1, 0), (0, 1)]
    determinants = [a * d - b * c for i, (a, b) in enumerate(columns)
                    for c, d in columns[i + 1:]]
    assert all(determinants) and len(determinants) == 1891
    for value in range(-28050, 28051):
        split_signed8(value)

    data_cases = 0
    check_cases = 0
    blocks = 0
    for length in (1, 8, 32, 128, 512):
        for fixture in range(4):
            scales = [rng.randrange(256) for _ in range(60)]
            scales[:5] = [0, 1, 2, 239, 255]
            weights = [[rng.randrange(-128, 128) for _ in range(length)]
                       for _ in range(60)]
            activation = [rng.randrange(-128, 128) for _ in range(length)]
            if fixture == 0:
                scales = [255] * 60
                weights = [[-128] * length for _ in range(60)]
                activation = [-128] * length
            expected, checks = encode_and_compute(weights, activation, scales)
            assert decode(expected, scales, checks) == (expected, "PASS")
            blocks += 1
            for index in range(60):
                replacements = {INT32_MIN, INT32_MAX, 0, -1, 1}
                replacements.update(rng.randrange(INT32_MIN, INT32_MAX + 1)
                                    for _ in range(20))
                replacements.update(signed32(expected[index] ^ (1 << bit))
                                    for bit in range(32))
                replacements.update(signed32(expected[index] + delta)
                                    for delta in (1, -1, 238, 239, 251, 63157))
                for replacement in replacements:
                    observed = expected.copy()
                    observed[index] = replacement
                    result, status = decode(observed, scales, checks)
                    assert result == expected, (length, index, replacement, status)
                    data_cases += 1
            for limb in range(4):
                for replacement in (INT32_MIN, INT32_MAX, 0, -1, 1):
                    damaged_checks = checks.copy()
                    damaged_checks[limb] = replacement
                    result, status = decode(expected, scales, damaged_checks)
                    assert result == expected and status in ("PASS", "CHECK")
                    check_cases += 1

    # All scales and signed endpoints cover quotient/remainder discontinuities.
    for scale in range(1, 256):
        for quotient in (-100000, -1, 0, 1, 100000):
            expected = [0] * 60
            expected[0] = scale * quotient
            scales = [1] * 60
            scales[0] = scale
            checks = [quotient, 0, quotient, 0]
            for word in (INT32_MIN, INT32_MAX, -scale - 1, -scale,
                         -1, 0, 1, scale - 1, scale, scale + 1):
                observed = expected.copy()
                observed[0] = word
                assert decode(observed, scales, checks)[0] == expected
                data_cases += 1

    return {
        "status": "PASS",
        "scope": "exact integer scales, constant per checkpoint, one output fault",
        "end_to_end_GEMV_blocks": blocks,
        "data_corruption_cases": data_cases,
        "physical_check_corruption_cases": check_cases,
        "all_column_pair_determinants_nonzero": len(determinants),
        "signed_limb_values_checked": 56101,
        "safe_worst_case_L": INT32_MAX // (255 * 128 * 128),
        "verification_type": "integer reference, not RTL, PPA or real-model fault campaign",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
