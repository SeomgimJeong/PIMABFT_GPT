"""Exact packing certificates for block-varying UINT8 scales and 4/5 CHECK lanes.

Scales act as exact integer multipliers on block sums. Checkpoints reset ACCs.
All division, CHECK reconstruction, and final patching are trusted and wide.
No performance or RTL claim is made by this arithmetic reference.
"""

import itertools
import json
import math
import random

from scale_factored_sec import ANCHORS, INT32_MIN, INT32_MAX


def factor_scales(scales):
    """Canonical row gcd, then common block gcd; this is not a global optimizer."""
    row_factors = [math.gcd(*row) for row in scales]
    normalized = [[value // factor if factor else 0 for value in row]
                  for row, factor in zip(scales, row_factors)]
    block_factors = [math.gcd(*(normalized[i][b] for i in range(len(scales)))) or 1
                     for b in range(len(scales[0]))]
    residuals = [[value // block_factors[b] for b, value in enumerate(row)]
                 for row in normalized]
    assert all(scales[i][b] == row_factors[i] * block_factors[b] * residuals[i][b]
               for i in range(len(scales)) for b in range(len(scales[0])))
    return row_factors, block_factors, residuals


def limb_range(count):
    factor = sum(256**digit for digit in range(count))
    return -128 * factor, 127 * factor


def split_limbs(value, count):
    limbs = []
    for digit in range(count - 1):
        low = (value + 128) % 256 - 128
        limbs.append(low)
        value = (value - low) // 256
    assert -128 <= value <= 127
    return limbs + [value]


def row_bounds(coefficients):
    positive = sum(max(value, 0) for value in coefficients)
    negative = sum(max(-value, 0) for value in coefficients)
    return [-128 * positive - 127 * negative, 127 * positive + 128 * negative]


def certificate(scales, lengths, columns, widths):
    g, h, residuals = factor_scales(scales)
    check_ranges = [[row_bounds([columns[i][k] * residuals[i][b] for i in range(60)])
                     for b in range(len(lengths))] for k in range(2)]
    packing = all(limb_range(widths[k])[0] <= low <= high <= limb_range(widths[k])[1]
                  for k in range(2) for low, high in check_ranges[k])
    data_budget = max(sum(length * scale for length, scale in zip(lengths, row)) for row in scales)
    check_budget = sum(length * scale for length, scale in zip(lengths, h))
    overflow_safe = 16384 * max(data_budget, check_budget) <= INT32_MAX
    return {"fits": packing and overflow_safe, "packing": packing,
            "normal_overflow_safe": overflow_safe, "row_factors": g,
            "block_factors": h, "residuals": residuals,
            "check_weight_ranges": check_ranges,
            "data_maximum_positive": 16384 * data_budget,
            "check_limb_maximum_positive": 16384 * check_budget}


def longest_certified_prefix(scales, lengths, columns, widths):
    """Longest passing block prefix under this canonical factorization/code."""
    passing = []
    for stop in range(1, len(lengths) + 1):
        proof = certificate([row[:stop] for row in scales], lengths[:stop], columns, widths)
        if proof["fits"]:
            passing.append(stop)
    return max(passing, default=0)


def scaled_pair_solution(value, low_scale, high_scale):
    """Solve value = a*low + 256*b*high with both digits signed INT8."""
    if low_scale == 0:
        if high_scale == 0:
            return (0, 0) if value == 0 else None
        if value % (256 * high_scale) == 0:
            high = value // (256 * high_scale)
            if -128 <= high <= 127:
                return 0, high
        return None
    if high_scale == 0:
        if value % low_scale == 0:
            low = value // low_scale
            if -128 <= low <= 127:
                return low, 0
        return None
    divisor = math.gcd(low_scale, 256 * high_scale)
    if value % divisor:
        return None
    a, b = low_scale // divisor, 256 * high_scale // divisor
    low0 = ((value // divisor) * pow(a, -1, b)) % b if b > 1 else 0
    high0 = (value - low_scale * low0) // (256 * high_scale)
    minimum = max(-((128 + low0) // b), -((127 - high0) // a))
    maximum = min((127 - low0) // b, (high0 + 128) // a)
    if minimum > maximum:
        return None
    result = (low0 + b * minimum, high0 - a * minimum)
    assert all(-128 <= digit <= 127 for digit in result)
    assert value == low_scale * result[0] + 256 * high_scale * result[1]
    return result


def find_scaled_pair(values):
    """Exact finite search; both scale factors must serve the entire block."""
    for a, b in itertools.product(range(1, 256), repeat=2):
        digits = []
        for value in values:
            solution = scaled_pair_solution(value, a, b)
            if solution is None:
                break
            digits.append(solution)
        if len(digits) == len(values):
            return {"low_scale": a, "high_scale": b, "digits": digits}
    return None


def coefficients():
    primitive = sorted(((a, b) for a in range(1, 32) for b in range(1, 32)
                        if math.gcd(a, b) == 1), key=lambda pair: (sum(pair), pair[0]))
    core = [pair for pair in primitive if sum(pair) <= 9]
    paired = [(a, sign * b) for a, b in core + [(3, 7), (7, 3), (6, 5)] for sign in (1, -1)]
    unpaired = [(a, sign * b) for a, b in primitive if a + b <= 10 for sign in (1, -1)
                if a + b <= 9 or (a, sign * b) not in [(3, 7), (7, -3)]]
    return paired, unpaired


def verify_doubling_examples():
    original = [(a, sign * b) for a, b in ANCHORS for sign in (1, -1)]
    # Find the cited 18-row assignment: nine pairs with anchor sums (21,17).
    choices = {(0, 0, 0): []}
    for index, (a, b) in enumerate(ANCHORS):
        for (count, total_a, total_b), chosen in list(choices.items()):
            if count < 9 and total_a + a <= 21 and total_b + b <= 17:
                choices.setdefault((count + 1, total_a + a, total_b + b), chosen + [index])
    changed_original = {2 * i + sign for i in choices[(9, 21, 17)] for sign in (0, 1)}
    paired, unpaired = coefficients()
    changed_paired = {i for i, (a, b) in enumerate(paired) if a + abs(b) <= 6}
    changed_unpaired = {i for i, (a, b) in enumerate(unpaired) if a + abs(b) <= 6}
    results = []
    for name, cols, changed in [("source_18", original, changed_original),
                                ("paired_22", paired, changed_paired),
                                ("unpaired_22", unpaired, changed_unpaired)]:
        # Every row has its own base scale, with block scales staying UINT8.
        scales = [[i + 1, (i + 1) * (2 if i in changed else 1)] for i in range(60)]
        result = certificate(scales, [32, 32], cols, [2, 2])
        assert result["fits"]
        results.append({"name": name, "doubling_rows": len(changed),
                        "ranges_second_block": [ranges[1] for ranges in result["check_weight_ranges"]]})
    assert results[0]["ranges_second_block"] == [[-32768, 32512], [-32385, 32385]]
    costs = sorted(a + abs(b) for a, b in unpaired)
    assert sum(costs) == 412 and sum(costs[:23]) == 103
    assert 412 + 103 > 2 * (65535 // 255)
    return results


def verify_heterogeneous_gemv():
    rng = random.Random(20261116)
    cases = 0
    for mode in ["separable_four", "residual_five"]:
        columns = coefficients()[1] if mode == "separable_four" else [(i + 1, 1) for i in range(60)]
        widths = [2, 2] if mode == "separable_four" else [3, 2]
        for trial in range(10):
            h = [1, 2, 3, 2]
            scales = [[(i + 1) * h[b] for b in range(4)] for i in range(60)]
            if mode == "residual_five":
                scales = [[(i + 1) * rng.randint(1, 4) for b in range(4)] for i in range(60)]
            lengths = [8] * 4
            proof = certificate(scales, lengths, columns, widths)
            assert proof["fits"]
            g, h, residuals = proof["row_factors"], proof["block_factors"], proof["residuals"]
            weights = [[rng.randint(-128, 127) for j in range(32)] for i in range(60)]
            x = [rng.randint(-128, 127) for j in range(32)]
            data = [sum(scales[i][j // 8] * weights[i][j] * x[j] for j in range(32)) for i in range(60)]
            normalized = [value // factor for value, factor in zip(data, g)]
            assert all(value % factor == 0 for value, factor in zip(data, g))
            for k, width in enumerate(widths):
                outputs = [0] * width
                for j in range(32):
                    r = sum(columns[i][k] * residuals[i][j // 8] * weights[i][j] for i in range(60))
                    for digit, coefficient in enumerate(split_limbs(r, width)):
                        outputs[digit] += coefficient * x[j] * h[j // 8]
                assert all(INT32_MIN <= value <= INT32_MAX for value in outputs)
                check = sum(value * 256**digit for digit, value in enumerate(outputs))
                assert check == sum(columns[i][k] * normalized[i] for i in range(60))
                cases += 1
    return cases


def main():
    examples = verify_doubling_examples()
    encoded_checks = verify_heterogeneous_gemv()
    rng = random.Random(20261117)
    for trial in range(10000):
        a, b = rng.randint(1, 255), rng.randint(1, 255)
        lo, hi = rng.randint(-128, 127), rng.randint(-128, 127)
        assert scaled_pair_solution(a * lo + 256 * b * hi, a, b) is not None
    independent_solver_cases = 0
    for a, b in itertools.product([0, 1, 127, 255], repeat=2):
        representable = {a * lo + 256 * b * hi for lo in range(-128, 128) for hi in range(-128, 128)}
        for trial in range(200):
            value = rng.randint(min(representable) - 256, max(representable) + 256)
            assert (scaled_pair_solution(value, a, b) is not None) == (value in representable)
            independent_solver_cases += 1
    # A common scale example has a valid shared pair despite large R values.
    scaled_example = find_scaled_pair([37 * value for value in [-28050, -17001, -256, 0, 255, 15001, 26000, 28050]])
    assert scaled_example is not None
    # Counterexample for this canonical factorization and all-W narrow CHECK.
    arbitrary_scales = [[254, 255] if i % 2 else [255, 254] for i in range(60)]
    impossible = certificate(arbitrary_scales, [8, 8], [(i + 1, 1) for i in range(60)], [3, 2])
    assert not impossible["packing"] and max(impossible["row_factors"]) == 1
    # Even a freely chosen UINT8 CHECK block scale cannot universally reduce
    # this mixed254/255 block to one 2-limb integer-weight checksum.
    least_block_weight = min(30 * (254 // math.gcd(254, h) + 255 // math.gcd(255, h)) for h in range(1, 256))
    assert least_block_weight == 3900 and least_block_weight > 257
    common_scales = [1, 2, 3, 2] * 8
    separable = [[(i + 1) * h for h in common_scales] for i in range(60)]
    longest = longest_certified_prefix(separable, [64] * 32, coefficients()[0], [2, 2])
    assert longest == 17
    print(json.dumps({"status": "PASS", "doubling_examples": examples,
                      "heterogeneous_GEMV_checks_verified": encoded_checks,
                      "scaled_pair_generated_solutions_verified": 10000,
                      "scaled_pair_independent_membership_cases": independent_solver_cases,
                      "scaled_pair_eight_value_certificate": scaled_example,
                      "separable_scale_longest_certified_prefix_L": longest * 64,
                      "five_lane_residual_sum_sufficient_bound": 257,
                      "mixed254_255_minimum_possible_narrow_weight_sum": least_block_weight,
                      "scope": "exact arithmetic certificates; actual scale trace and RTL absent"}, indent=2))


if __name__ == "__main__":
    main()
