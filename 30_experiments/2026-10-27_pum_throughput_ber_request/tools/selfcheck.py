#!/usr/bin/env python3
"""Small numerical/contract checks for binomial_sweep.py; no simulator is run."""
import math
import tempfile
from pathlib import Path

from binomial_sweep import binomial_cdf, binomial_pmf, binomial_sf, load_strata, reweight


def run():
    checks = 0
    for n in (0, 1, 2, 10, 32):
        for p in (0.0, 1e-9, 0.01, 0.5, 0.99, 1.0):
            assert math.isclose(sum(binomial_pmf(n, p, f) for f in range(n + 1)), 1, abs_tol=1e-12)
            checks += 1
            for t in (-1, 0, n // 2, n, n + 1):
                expected = sum(binomial_pmf(n, p, f) for f in range(n + 1) if f <= t)
                assert math.isclose(binomial_cdf(n, p, t), expected, abs_tol=1e-12)
                checks += 1
                expected_sf = sum(binomial_pmf(n, p, f) for f in range(n + 1) if f > t)
                assert math.isclose(binomial_sf(n, p, t), expected_sf, abs_tol=1e-12)
                checks += 1
    assert math.isclose(binomial_pmf(1_000_000_000, 1e-9, 0), math.exp(-1), rel_tol=1e-8)
    checks += 1
    assert binomial_sf(1000, 1e-6, 6) > 0
    checks += 1
    strata = {0: {"trials": 100, "exact_accepted": 100, "due": 0, "wrong_accepted": 0}}
    row = reweight(2, 0.5, strata)
    assert row["sampled_mass"] == 0.25
    assert row["unsampled_mass"] == 0.75
    assert row["exact_accepted_completion_low"] == 0.25
    assert row["exact_accepted_completion_high"] == 1.0
    checks += 1
    # Missing f=0 must not be treated as automatically successful.
    row = reweight(2, 0, {1: {"trials": 10, "exact_accepted": 10, "due": 0, "wrong_accepted": 0}})
    assert row["exact_accepted_completion_low"] == 0
    assert row["exact_accepted_completion_high"] == 1
    checks += 1
    row = reweight(0, 0.3, strata)
    assert row["exact_accepted_completion_low"] == row["exact_accepted_completion_high"] == 1
    checks += 1
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "strata.csv"
        path.write_text("f,trials,exact_accepted,due,wrong_accepted\n0,10,10,0,0\n1,10,6,3,1\n", encoding="utf-8")
        loaded = load_strata(path, 1)
        row = reweight(1, 0.5, loaded)
        assert math.isclose(row["exact_accepted_completion_low"], 0.8)
        assert row["unsampled_mass"] == 0
        checks += 1
        path.write_text("f,trials,exact_accepted,due,wrong_accepted\n0,10,10,1,0\n", encoding="utf-8")
        try:
            load_strata(path, 1)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("nonpartitioned outcome counts accepted")
    print(f"PASS: {checks} numerical/contract checks. No PIEC simulation executed.")


if __name__ == "__main__":
    run()
