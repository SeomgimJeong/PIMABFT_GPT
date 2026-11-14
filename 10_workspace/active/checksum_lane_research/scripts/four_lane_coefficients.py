"""Reproduce integer coefficient bounds for the scale-factored four-lane scheme.

All statements concern exact arithmetic and a single logical-symbol error.
This file does not model the hardware scale operator or hardware timing.
"""

import itertools
import json
import math
import random


def bounds(coefficients):
    positive = sum(max(c, 0) for c in coefficients)
    negative = sum(max(-c, 0) for c in coefficients)
    return [-128 * positive - 127 * negative, 127 * positive + 128 * negative]


def analyze(columns):
    assert len(columns) == 60
    assert all(math.gcd(abs(a), abs(b)) == 1 for a, b in columns)
    check_matrix = columns + [(-1, 0), (0, -1)]
    for (a, b), (c, d) in itertools.combinations(check_matrix, 2):
        assert a * d - b * c != 0
    row0 = [a for a, b in columns]
    row1 = [b for a, b in columns]
    row_bounds = [bounds(row0), bounds(row1)]
    for lower, upper in row_bounds:
        for value in range(lower, upper + 1):
            low = (value + 128) % 256 - 128
            high = (value - low) // 256
            assert -128 <= high <= 127
            assert value == low + 256 * high
    return {
        "columns": columns,
        "sum_abs": [sum(map(abs, row0)), sum(map(abs, row1))],
        "weight_bounds": row_bounds,
        "independent_column_pairs": math.comb(62, 2),
        "max_abs_coefficient": max(map(abs, row0 + row1)),
    }


def verify_single_modulus_decoder():
    ranking = []
    for modulus in range(2, 257):
        usable = sum(modulus // math.gcd(error, modulus) >= 61
                     for error in range(modulus))
        ranking.append((usable / modulus, modulus, usable))
        for error in range(modulus):
            positions = {(coefficient * error) % modulus for coefficient in range(1, 61)}
            assert (len(positions) == 60 and 0 not in positions) == (
                modulus // math.gcd(error, modulus) >= 61)
    ranking.sort(reverse=True)
    assert ranking[0][1:] == (251, 250)

    def decode(observed, exact_check, modular_check, modulus, lower, upper):
        error = sum(observed) - exact_check
        residue = (sum((i + 1) * value for i, value in enumerate(observed)) - modular_check) % modulus
        invalid = {i for i, value in enumerate(observed) if not lower <= value <= upper}
        if error == 0:
            return observed if not invalid else None
        # CHECK0 alone remains a valid explanation if every DATA is valid.
        if residue == 0 and not invalid:
            return None
        candidates = [i for i, value in enumerate(observed)
                      if (i + 1) * error % modulus == residue
                      and invalid <= {i} and lower <= value - error <= upper]
        if len(candidates) != 1:
            return None
        restored = observed.copy()
        restored[candidates[0]] -= error
        return restored

    rng = random.Random(20261115)
    counts = {"DATA": 0, "CHECK0": 0, "CHECK1": 0, "corrected_or_safe": 0, "DUE": 0}
    for modulus, length, trial in itertools.product([239, 251], [16, 64, 512], range(1000)):
        lower, upper = -4_145_280 * length, 4_177_920 * length
        original = [rng.randint(lower, upper) for i in range(60)]
        exact_check = sum(original)
        modular_check = sum((i + 1) * value for i, value in enumerate(original)) % modulus
        for kind in ["DATA", "CHECK0", "CHECK1"]:
            observed, check0, check1 = original.copy(), exact_check, modular_check
            index = rng.randrange(60)
            if kind == "DATA":
                observed[index] = rng.randint(-(2**31), 2**31 - 1)
                if trial % 2 == 0:  # Deliberately exercise modulus aliases.
                    observed[index] = original[index] + (modulus if original[index] <= upper - modulus else -modulus)
            elif kind == "CHECK0":
                check0 += rng.choice([-1, 1]) * rng.randint(1, 2**40)
            else:
                check1 += rng.choice([-1, 1]) * rng.randint(1, 2**32)
            result = decode(observed, check0, check1, modulus, lower, upper)
            assert result is None or result == original
            if kind == "DATA" and (observed[index] - original[index]) % modulus:
                assert result == original
            if kind == "DATA" and not lower <= observed[index] <= upper:
                assert result == original
            counts[kind] += 1
            counts["DUE" if result is None else "corrected_or_safe"] += 1
    return {"moduli_checked": 255, "residue_cases_checked": sum(range(2, 257)),
            "optimal_modulus": 251, "optimal_usable_residues": 250, "decoder_trials": counts}


def main():
    primitive = sorted(
        ((a, b) for a in range(1, 32) for b in range(1, 32)
         if math.gcd(a, b) == 1),
        key=lambda pair: (sum(pair), pair[0]),
    )
    core = [pair for pair in primitive if sum(pair) <= 9]
    assert len(core) == 27
    assert sum(a for a, b in core) == sum(b for a, b in core) == 88
    core_columns = [(a, sign * b) for a, b in core for sign in (1, -1)]

    boundary = [(a, sign * b) for a, b in primitive if a + b == 10
                for sign in (1, -1)]
    unpaired = core_columns + [pair for pair in boundary
                               if pair not in [(3, 7), (7, -3)]]
    paired_anchors = core + [(3, 7), (7, 3), (6, 5)]
    paired = [(a, sign * b) for a, b in paired_anchors for sign in (1, -1)]

    all_direction_costs = sorted(sum(pair) for pair in primitive for sign in (1, -1))
    assert sum(all_direction_costs[:60]) == 412
    assert analyze(unpaired)["sum_abs"] == [206, 206]
    # Any 30-anchor construction with each coordinate sum <=103 would have
    # total <=206. Reaching total206 forces all27 core anchors plus3 cost10
    # anchors. Their first coordinates cannot add to15, which is needed to
    # take 88 to103.
    assert sum(sum(pair) for pair in primitive[:30]) == 206
    assert 15 not in [sum(choice) for choice in itertools.combinations([1, 3, 7, 9], 3)]
    assert analyze(paired)["sum_abs"] == [208, 206]

    # One INT8 modular position lane. Valid-output intervals correspond to
    # exact signed8 W,x times an unsigned8 scale, reset every L products.
    ranges = []
    for length in [8, 16, 32, 64, 128, 256, 512]:
        width = 8_323_200 * length
        row = {"L": length, "normal_interval": [-4_145_280 * length, 4_177_920 * length]}
        for modulus in [239, 251]:
            # For a uniformly random wrong INT32 word, a failure can only
            # remain inside the normal interval with the original residue.
            row[f"p{modulus}_failure_upper_bound"] = (width // modulus) / (2**32 - 1)
        ranges.append(row)

    print(json.dumps({
        "unpaired_optimum_nonzero_primitive_columns": analyze(unpaired),
        "sign_paired_optimum": analyze(paired),
        "interval_failure_bounds_uniform_wrong_word_only": ranges,
        "single_modulus_verification": verify_single_modulus_decoder(),
    }, indent=2))


if __name__ == "__main__":
    main()
