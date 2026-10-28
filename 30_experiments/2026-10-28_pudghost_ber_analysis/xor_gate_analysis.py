#!/usr/bin/env python3
"""Exact toy audit of XOR-wrapped C2M masking under uniform gate faults.

This is a scalar Boolean truth-table experiment, not a native C2M simulator.
OR(a,b) -> IR_OR, AND(a,b) -> IR_AND, then FR=IR_OR & NOT(IR_AND).
Every OR/AND/FR gate result independently flips with probability p regardless
of input pattern. NOT, operands, copies, parity generation and checker are
ideal. Repeated FR computations reuse the same IRs and receive fresh faults.
An attempt is accepted only if every FR equals the true a XOR b. A retry
starts with pristine operands and fresh independent gate faults.

The ideal per-bit checker is stronger than an actual row-ECC checker, which
can itself have parity faults and undetectable multi-bit syndromes. Thus the
result must never be substituted as a full native C2M residual error rate.
"""

import argparse
import itertools
import json
import math
from pathlib import Path


def enumerate_pattern(a, b, p, repeats, target):
    """Enumerate all 2**(2+repeats) fault vectors exactly in probability."""
    true_or, true_and = a | b, a & b
    expected_fr = a ^ b
    target_true = true_or if target == "OR" else true_and
    accepted = accepted_bad = rejected = total = 0.0
    undetected_single_faults = []
    for flags in itertools.product((0, 1), repeat=2 + repeats):
        probability = math.prod(p if flag else 1 - p for flag in flags)
        ir_or, ir_and = true_or ^ flags[0], true_and ^ flags[1]
        fr_before_noise = ir_or & (1 ^ ir_and)
        fr_values = [fr_before_noise ^ flag for flag in flags[2:]]
        accept = all(fr == expected_fr for fr in fr_values)
        target_value = ir_or if target == "OR" else ir_and
        bad = target_value != target_true
        total += probability
        if accept:
            accepted += probability
            if bad:
                accepted_bad += probability
                if sum(flags) == 1:
                    undetected_single_faults.append({
                        "fault_flags_order": ["IR_OR", "IR_AND"]
                        + [f"FR_{j + 1}" for j in range(repeats)],
                        "fault_flags": list(flags),
                        "target_value": target_value,
                        "fr_values": fr_values,
                    })
        else:
            rejected += probability
    assert math.isclose(total, 1.0, abs_tol=2e-13)
    assert math.isclose(accepted + rejected, 1.0, abs_tol=2e-13)
    return {
        "input": f"{a}{b}", "target": target, "fr_repetitions_per_wrapper": repeats,
        "accept_probability_per_attempt": accepted,
        "detected_reject_probability_per_attempt": rejected,
        "accepted_bad_joint_probability_per_attempt": accepted_bad,
        "bad_probability_after_retry_until_accept": accepted_bad / accepted,
        "expected_attempts_until_accept": 1 / accepted,
        "undetected_single_faults": undetected_single_faults,
    }


def analyze(p, repetitions):
    rows = [enumerate_pattern(a, b, p, m, target)
            for m in repetitions for target in ("AND", "OR")
            for a, b in itertools.product((0, 1), repeat=2)]
    summaries = []
    for m in repetitions:
        for target in ("AND", "OR"):
            subset = [r for r in rows if r["target"] == target
                      and r["fr_repetitions_per_wrapper"] == m]
            accepted = sum(r["accept_probability_per_attempt"] for r in subset) / 4
            accepted_bad = sum(r["accepted_bad_joint_probability_per_attempt"] for r in subset) / 4
            summaries.append({
                "target": target, "fr_repetitions_per_wrapper": m,
                "input_distribution": "00,01,10,11 equally likely; fixed during retry",
                "mean_bad_probability_after_retry_until_accept":
                    sum(r["bad_probability_after_retry_until_accept"] for r in subset) / 4,
                "mean_expected_attempts_until_accept":
                    sum(r["expected_attempts_until_accept"] for r in subset) / 4,
                "mean_detected_reject_probability_per_first_attempt":
                    sum(r["detected_reject_probability_per_attempt"] for r in subset) / 4,
                "pooled_accepted_first_attempt_bad_probability": accepted_bad / accepted,
            })
    return {
        "p": p,
        "model": "uniform independent output flip on IR_OR, IR_AND, and each FR AND",
        "limitations": [
            "Scalar toy model; not measured hardware or full C2M execution.",
            "NOT and copies are ideal; this is not the all-command fault model.",
            "Ideal bit-by-bit XOR checker; not a real row-ECC decoder.",
            "FR repetition count here is per wrapper and is not mapped to paper Table I.",
            "No shared/persistent faults; pristine operands restored on every retry.",
            "Uniform input distribution is illustrative, not native C2M operand statistics.",
            "Do not use these scalar probabilities as whole GEMV or native C2M residual rates.",
        ],
        "rows": rows, "uniform_input_summaries": summaries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p", type=float, default=9.2e-5)
    parser.add_argument("--repetitions", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 0 < args.p < 1 or any(m < 1 for m in args.repetitions):
        parser.error("Require 0 < p < 1 and positive repetition counts")
    result = analyze(args.p, args.repetitions)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
