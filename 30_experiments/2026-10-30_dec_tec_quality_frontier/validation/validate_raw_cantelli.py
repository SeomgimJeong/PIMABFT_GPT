"""Independent exhaustive small-bit check of the raw no-correction bound.

This enumerates physical flip masks for signed two-bit products, including
multiple outputs and multiple input terms. It is mathematical validation only,
not a new INT8 success experiment or a calibrated fault-law validation.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
import math


def main():
    cases = 0
    thresholds_checked = 0
    worst_variance_ratio = 0.0
    for M, N in ((2, 1), (1, 2)):
        for flat_w in product(range(-2, 2), repeat=M * N):
            for x in product(range(-2, 2), repeat=N):
                gold = [sum(flat_w[i * N + j] * x[j] for j in range(N))
                        for i in range(M)]
                norm2 = sum(y * y for y in gold)
                gamma = math.sqrt(norm2 / (M * N))
                # Coefficient of each independent Bernoulli sense-result flip
                # in the final *signed* row residual, including source bits.
                coeffs = []
                for i in range(M):
                    row = []
                    for j in range(N):
                        for h, c in enumerate((1, -2)):
                            for a, d in enumerate((1, -2)):
                                clean = ((flat_w[i * N + j] >> a) & 1) & ((x[j] >> h) & 1)
                                row.append(c * d * (1 - 2 * clean))
                    coeffs.append(row)
                flat_coeffs = [a for row in coeffs for a in row]
                sites = len(flat_coeffs)
                outcomes = Counter()
                for mask in product((0, 1), repeat=sites):
                    errors = [sum(a * bit for a, bit in zip(coeffs[i], mask[i * 4 * N:(i + 1) * 4 * N]))
                              for i in range(M)]
                    outcomes[sum(e * e for e in errors), sum(mask)] += 1
                for p in (Fraction(1, 100), Fraction(1, 5), Fraction(4, 5)):
                    probabilities = [p ** k * (1 - p) ** (sites - k) for k in range(sites + 1)]
                    mass = sum(count * probabilities[k] for (Q, k), count in outcomes.items())
                    EQ = sum(count * probabilities[k] * Q for (Q, k), count in outcomes.items())
                    EQ2 = sum(count * probabilities[k] * Q * Q for (Q, k), count in outcomes.items())
                    actual_var_Q = EQ2 - EQ * EQ
                    assert mass == 1
                    V = N * p * (1 - p) * 25
                    mus = [p * (N - 2 * y) for y in gold]
                    assert EQ == M * V + sum(mu * mu for mu in mus)
                    # Exact cumulants from the actual signed site coefficients.
                    k3 = [p * (1 - p) * (1 - 2 * p) * sum(a ** 3 for a in row) for row in coeffs]
                    k4 = [p * (1 - p) * (1 - 6 * p * (1 - p)) * sum(a ** 4 for a in row) for row in coeffs]
                    exact_var_Q = sum(2 * V * V + b4 + 4 * mu * b3 + 4 * mu * mu * V
                                      for mu, b3, b4 in zip(mus, k3, k4))
                    assert actual_var_Q == exact_var_Q
                    # Norm-only bounds matching the eight-bit formula after
                    # replacing sum(2^(k*a)), a=0..7, by a=0..1.
                    k3_abs = N * p * (1 - p) * abs(1 - 2 * p) * 9 ** 2
                    k4_abs = N * p * (1 - p) * abs(1 - 6 * p * (1 - p)) * 17 ** 2
                    mean_norm_bound = float(p) * (N + 2 * math.sqrt(N) * gamma)
                    var_Q_bound = M * (2 * float(V) ** 2 + float(k4_abs)
                                      + 4 * float(k3_abs) * mean_norm_bound
                                      + 4 * float(V) * mean_norm_bound ** 2)
                    assert float(actual_var_Q) <= var_Q_bound + 1e-10
                    worst_variance_ratio = max(worst_variance_ratio, float(actual_var_Q) / var_Q_bound)
                    for epsilon in (Fraction(1, 100), Fraction(1, 10), Fraction(1, 2)):
                        threshold = epsilon * epsilon * norm2
                        success = sum(count * probabilities[k] for (Q, k), count in outcomes.items()
                                      if Q <= threshold)
                        gap_lower = float(M * V - threshold)
                        upper = var_Q_bound / (var_Q_bound + gap_lower ** 2) if gap_lower > 0 else 1.0
                        assert float(success) <= upper + 1e-12
                        thresholds_checked += 1
                    cases += 1
    result = {
        "status": "PASS",
        "validation_only": True,
        "independent_exact_mask_fixtures": cases,
        "shapes": [[2, 1], [1, 2]],
        "signed_bit_width": 2,
        "p": [0.01, 0.2, 0.8],
        "epsilon": [0.01, 0.1, 0.5],
        "probability_bound_checks": thresholds_checked,
        "worst_exact_variance_over_bound": worst_variance_ratio,
        "checks": ["probability mass", "raw error mean and second moment", "exact Q variance versus row cumulants",
                   "norm-only variance upper bound", "Cantelli success upper bound"],
        "limits": ["Mathematical small-bit validation, not a new INT8 campaign.",
                   "Assumes independent active-bitline gate faults and healthy sources/external merge.",
                   "The published raw bound is only for the L1 bitplane architecture."]
    }
    output = Path(__file__).with_suffix('.json')
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
