#!/usr/bin/env python3
"""Binomial planning/reweighting helper; it is NOT a PIEC simulator.

Example planning run:
  python3 tools/binomial_sweep.py plan --n 1000 --p 0 1e-6 1e-4 --t 2 --max-f 6

Conditional simulation CSV for ``reweight`` must contain:
  f,trials,exact_accepted,due,wrong_accepted
and may contain further columns. For a FIXED set of n independent, identical
Bernoulli opportunities, sample f distinct sites uniformly without replacement,
run their actual propagation and decoder, then classify each trial exactly once.
``exact_accepted`` includes both masking and successful correction. Keep those
subcategories in the simulator's trial records; this helper does not infer them.

  python3 tools/binomial_sweep.py reweight --n 1000 --p 1e-6 1e-4 --input strata.csv

The reported completion ranges account ONLY for unsampled strata, using the
sampled conditional point estimates. They are not confidence intervals and do
not include Monte Carlo uncertainty or floating-point roundoff. An absent f=0
stratum is NOT silently assumed successful. Data-dependent execution length,
nonidentical probabilities, persistent faults, or fault-dependent site creation
need a different likelihood/model; do not use this reweighting unchanged.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

OUTCOMES = ("exact_accepted", "due", "wrong_accepted")


def validate_np(n: int, p: float) -> None:
    if n < 0:
        raise ValueError("n must be nonnegative")
    if not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise ValueError("p must be finite and in [0, 1]")


def binomial_pmf(n: int, p: float, f: int) -> float:
    """Stable endpoint-aware PMF, avoiding factorials and (1-p)**n cancellation."""
    validate_np(n, p)
    if f < 0 or f > n:
        return 0.0
    if p == 0.0:
        return float(f == 0)
    if p == 1.0:
        return float(f == n)
    k = min(f, n - f)
    # Short products improve low-f accuracy when n is large.
    if k <= 256:
        log_choose = math.fsum(math.log(n - i) - math.log(i + 1) for i in range(k))
    else:
        log_choose = math.lgamma(n + 1) - math.lgamma(f + 1) - math.lgamma(n - f + 1)
    log_pmf = log_choose + f * math.log(p) + (n - f) * math.log1p(-p)
    return min(1.0, math.exp(log_pmf))


def binomial_cdf(n: int, p: float, t: int) -> float:
    validate_np(n, p)
    if t < 0:
        return 0.0
    if t >= n:
        return 1.0
    if p == 0:
        return 1.0
    if p == 1:
        return 0.0
    mode = min(n, math.floor((n + 1) * p))
    if t < mode:
        return _decreasing_tail(n, p, t, -1)
    return max(0.0, 1.0 - _decreasing_tail(n, p, t + 1, 1))


def _decreasing_tail(n: int, p: float, first: int, direction: int) -> float:
    term = binomial_pmf(n, p, first)
    terms = [term]
    running_total = term
    f = first
    while (f < n if direction == 1 else f > 0):
        if direction == 1:
            ratio = ((n - f) / (f + 1)) * (p / (1.0 - p))
        else:
            ratio = (f / (n - f + 1)) * ((1.0 - p) / p)
        term *= ratio
        f += direction
        if term == 0:
            break
        terms.append(term)
        running_total += term
        # Successive ratios decrease as we move away from the mode.
        if ratio < 1 and term * ratio / (1 - ratio) <= running_total * 1e-15:
            break
    return min(1.0, math.fsum(terms))


def binomial_sf(n: int, p: float, t: int) -> float:
    """P(F>t), retaining small upper tails instead of subtracting them from 1."""
    validate_np(n, p)
    if t < 0:
        return 1.0
    if t >= n:
        return 0.0
    if p == 0:
        return 0.0
    if p == 1:
        return 1.0
    mode = min(n, math.floor((n + 1) * p))
    if t < mode:
        return max(0.0, 1.0 - _decreasing_tail(n, p, t, -1))
    return _decreasing_tail(n, p, t + 1, 1)


def interval_mass(n: int, p: float, low: int, high: int) -> float:
    """P(low <= F <= high), stable for the short/one-sided gaps used here."""
    if low > high:
        return 0.0
    if high - low <= 512:
        return min(1.0, math.fsum(binomial_pmf(n, p, f) for f in range(low, high + 1)))
    if low == 0:
        return binomial_cdf(n, p, high)
    if high == n:
        return binomial_sf(n, p, low - 1)
    mode = min(n, math.floor((n + 1) * p))
    if high < mode:
        return max(0.0, binomial_cdf(n, p, high) - binomial_cdf(n, p, low - 1))
    if low > mode:
        return max(0.0, binomial_sf(n, p, low - 1) - binomial_sf(n, p, high))
    return max(0.0, 1.0 - binomial_cdf(n, p, low - 1) - binomial_sf(n, p, high))


def load_strata(path: Path, n: int) -> dict[int, dict[str, int]]:
    strata: dict[int, dict[str, int]] = {}
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        required = {"f", "trials", *OUTCOMES}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("strata CSV requires columns: " + ",".join(sorted(required)))
        for line_no, row in enumerate(reader, 2):
            values = {key: int(row[key]) for key in required}
            f, trials = values["f"], values["trials"]
            if not 0 <= f <= n or trials <= 0:
                raise ValueError(f"invalid f/trials at CSV line {line_no}")
            if any(values[key] < 0 for key in OUTCOMES):
                raise ValueError(f"negative outcome count at CSV line {line_no}")
            if sum(values[key] for key in OUTCOMES) != trials:
                raise ValueError(f"outcome counts must partition trials at CSV line {line_no}")
            if f in strata:
                raise ValueError(f"duplicate f={f}; combine counts before reweighting")
            strata[f] = values
    return strata


def reweight(n: int, p: float, strata: dict[int, dict[str, int]]) -> dict[str, float]:
    weights = {f: binomial_pmf(n, p, f) for f in strata}
    sampled_mass = min(1.0, math.fsum(weights.values()))
    missing = []
    previous = -1
    for f in sorted(strata):
        missing.append(interval_mass(n, p, previous + 1, f - 1))
        previous = f
    missing.append(interval_mass(n, p, previous + 1, n))
    unsampled_mass = min(1.0, math.fsum(missing))
    result = {"n": n, "p": p, "sampled_mass": sampled_mass, "unsampled_mass": unsampled_mass}
    for outcome in OUTCOMES:
        known = math.fsum(weights[f] * row[outcome] / row["trials"] for f, row in strata.items())
        result[outcome + "_completion_low"] = known
        result[outcome + "_completion_high"] = min(1.0, known + unsampled_mass)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan", help="primitive event-count probabilities, NOT decoder coverage")
    plan.add_argument("--n", type=int, required=True)
    plan.add_argument("--p", type=float, nargs="+", required=True)
    plan.add_argument("--t", type=int, default=2)
    plan.add_argument("--max-f", type=int, default=6)
    rw = sub.add_parser("reweight", help="reweight actual conditional simulator outcomes")
    rw.add_argument("--n", type=int, required=True)
    rw.add_argument("--p", type=float, nargs="+", required=True)
    rw.add_argument("--input", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        for p in args.p:
            validate_np(args.n, p)
        if args.command == "plan":
            if args.max_f < 0:
                raise ValueError("max-f must be nonnegative")
            fields = ["n", "p", "t", "P_F_le_t", "P_F_gt_t", "enumerated_mass", "omitted_mass"]
            writer = csv.DictWriter(sys.stdout, fieldnames=fields)
            writer.writeheader()
            for p in args.p:
                cdf = binomial_cdf(args.n, p, args.t)
                mass = min(1.0, math.fsum(binomial_pmf(args.n, p, f) for f in range(min(args.n, args.max_f) + 1)))
                writer.writerow({"n": args.n, "p": p, "t": args.t, "P_F_le_t": cdf,
                                 "P_F_gt_t": binomial_sf(args.n, p, args.t), "enumerated_mass": mass,
                                 "omitted_mass": binomial_sf(args.n, p, min(args.n, args.max_f))})
            print("P_F_le_t counts primitive events; it is NOT PIEC correction coverage.", file=sys.stderr)
        else:
            strata = load_strata(args.input, args.n)
            fields = ["n", "p", "sampled_mass", "unsampled_mass"]
            fields += [outcome + suffix for outcome in OUTCOMES for suffix in ("_completion_low", "_completion_high")]
            writer = csv.DictWriter(sys.stdout, fieldnames=fields)
            writer.writeheader()
            for p in args.p:
                writer.writerow(reweight(args.n, p, strata))
            print("Completion ranges cover missing strata only; Monte Carlo uncertainty is NOT included.", file=sys.stderr)
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
