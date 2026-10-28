#!/usr/bin/env python3
"""Optional independent numerical audit; requires SciPy, unlike analysis.py."""

import hashlib
import json
import math
import platform
from pathlib import Path

import scipy
from scipy.stats import binom

import analysis
import c2m_virtual_count
import paper_pattern_xor_analysis as pattern
import xor_gate_analysis as uniform


def main():
    root = Path(__file__).resolve().parent
    count = 0
    for n in (10, 12, 14, 16, 22, 24, 38, 40):
        for t in (1, 2, 3, 4):
            for q in (0, 1e-8, .001, .05, .825988247, .992772505, 1):
                s, _, tail, conditional = analysis.binomial_stats(n, t, q)
                assert math.isclose(s, binom.cdf(t, n, q), rel_tol=1e-12, abs_tol=1e-14)
                assert math.isclose(tail, binom.sf(t, n, q), rel_tol=1e-12, abs_tol=1e-14)
                if q > 0:
                    numerator = sum(math.comb(n, j)*q**j*(1-q)**(n-j)
                                    for j in range(1, t+1))
                    expected = numerator / (1-(1-q)**n)
                    assert math.isclose(conditional, expected, rel_tol=1e-8, abs_tol=1e-14)
                count += 1
    comparisons = 0
    p = analysis.P_PRIMARY
    for m in (1, 2, 3):
        for a in (0, 1):
            for b in (0, 1):
                row = pattern.analyze_pattern(a, b, p, p, m)
                for target, key in (("AND", "and_bad_after_retry_until_accept"),
                                    ("OR", "or_bad_after_retry_until_accept")):
                    other = uniform.enumerate_pattern(a, b, p, m, target)
                    assert math.isclose(row[key], other["bad_probability_after_retry_until_accept"],
                                        rel_tol=1e-12)
                    comparisons += 1
        assert uniform.enumerate_pattern(0, 0, p, m, "AND")["undetected_single_faults"]
        assert uniform.enumerate_pattern(1, 1, p, m, "OR")["undetected_single_faults"]
    paper = pattern.analyze(.1, 1e-20, (2, 4, 6))
    for row, expected in zip(paper["records"], (.0014, 1.4e-5, 1.4e-7)):
        assert math.isclose(row["mean_accepted_any_ir_bad_joint_probability"], expected,
                            rel_tol=1e-12)
    virtual = c2m_virtual_count.audit()
    assert virtual["summary"]["virtual_calls_total"] == 1001
    assert virtual["summary"]["final_value_including_pending"] == 16320
    result = {
        "status": "PASS_ANALYTICAL_CROSSCHECKS_ONLY",
        "python": platform.python_version(), "scipy": scipy.__version__,
        "binomial_points": count,
        "CDF_and_tail_compared_to": "scipy.stats.binom.cdf/sf",
        "uniform_vs_pattern_equal_p_comparisons": comparisons,
        "uniform_single_fault_escape_controls": 6,
        "paper_rounded_TableI_p01_residual_checks": 3,
        "virtual_bit_slice_prefix_checks": 512,
        "limitations": ["No physical experiment", "No native fault propagation",
                        "No actual PIEC decoder or C2M rowECC simulation",
                        "No throughput measurement"],
        "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sorted(root.glob("*.py"))},
    }
    output = root / "results" / "independent_validation.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"PASS: {count} independent CDF/tail points; 24 wrapper equivalence checks")


if __name__ == "__main__":
    main()
