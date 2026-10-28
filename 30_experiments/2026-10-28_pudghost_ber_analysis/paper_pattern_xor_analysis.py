#!/usr/bin/env python3
"""Compare a paper-like pattern-sensitive XOR toy with uniform gate faults.

IR_OR=MAJ(a,b,1); IR_AND=MAJ(a,b,0);
FR=MAJ(IR_OR,NOT(IR_AND),0). Homogeneous MAJ000/111 gates have
probability p_rare, all other MAJ gates have p. NOT, copies, pristine
operands and a bit-by-bit checker are ideal. This demonstrates the
fault-pattern assumption behind C2M's Table I; it is not native C2M,
and it does not model actual row-ECC parity generation/checking.
"""

import argparse
import itertools
import json
import math
from pathlib import Path


def gate_rate(bits, p, p_rare):
    return p_rare if len(set(bits)) == 1 else p


def analyze_pattern(a, b, p, p_rare, repetitions):
    p_or = gate_rate((a, b, 1), p, p_rare)
    p_and = gate_rate((a, b, 0), p, p_rare)
    accepted = rejected = bad_any_ir = bad_and = bad_or = total = 0.0
    for flags in itertools.product((0, 1), repeat=2 + repetitions):
        ir_or, ir_and = (a | b) ^ flags[0], (a & b) ^ flags[1]
        p_fr = gate_rate((ir_or, 1 ^ ir_and, 0), p, p_rare)
        rates = (p_or, p_and) + (p_fr,) * repetitions
        probability = math.prod(rate if flag else 1 - rate
                                for rate, flag in zip(rates, flags))
        fr_correct_without_fault = ir_or & (1 ^ ir_and)
        ok = all((fr_correct_without_fault ^ f) == (a ^ b)
                 for f in flags[2:])
        total += probability
        if ok:
            accepted += probability
            bad_any_ir += probability if any(flags[:2]) else 0
            bad_or += probability if flags[0] else 0
            bad_and += probability if flags[1] else 0
        else:
            rejected += probability
    assert math.isclose(total, 1, abs_tol=2e-13)
    return {
        "input": f"{a}{b}",
        "accept_probability": accepted,
        "detect_probability": rejected,
        "accepted_any_ir_bad_joint_probability": bad_any_ir,
        "any_ir_bad_after_retry_until_accept": bad_any_ir / accepted,
        "and_bad_after_retry_until_accept": bad_and / accepted,
        "or_bad_after_retry_until_accept": bad_or / accepted,
        "expected_attempts_until_accept": 1 / accepted,
    }


def analyze(p, p_rare, counts):
    records = []
    for count in counts:
        rows = [analyze_pattern(a, b, p, p_rare, count)
                for a, b in itertools.product((0, 1), repeat=2)]
        detect = sum(row["detect_probability"] for row in rows) / 4
        records.append({
            "fr_repetitions_per_wrapper": count,
            "rows": rows,
            "mean_detect_probability_per_attempt": detect,
            "mean_accepted_any_ir_bad_joint_probability":
                sum(row["accepted_any_ir_bad_joint_probability"] for row in rows) / 4,
            "mean_any_ir_bad_after_retry_until_accept":
                sum(row["any_ir_bad_after_retry_until_accept"] for row in rows) / 4,
            "mean_expected_attempts_until_accept":
                sum(row["expected_attempts_until_accept"] for row in rows) / 4,
            "leading_order_joint_residual_if_p_rare_zero": 1.5 * p ** (count + 1),
            "leading_order_detect_probability": (1.5 + count) * p,
            "independent_512_bit_row_detect_proxy": -math.expm1(512 * math.log1p(-detect)),
        })
    return {
        "p": p, "p_rare": p_rare,
        "input_distribution": "00,01,10,11 equally likely; fixed during retry",
        "limitations": [
            "Boolean toy only, not a native C2M implementation.",
            "Ideal NOT, copies, operand restoration and per-bit checker.",
            "Any-IR residual is a wrapper event, not a final-output event.",
            "Scalar repetitions do not establish exact native command counts.",
            "No claim that all native operand patterns are equally distributed.",
            "p_rare is an explicit assumption, not a measured PuDGhost value.",
        ],
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p", type=float, default=9.2e-5)
    parser.add_argument("--p-rare", type=float, default=1e-20)
    parser.add_argument("--repetitions", type=int, nargs="+", default=[2, 4, 6])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not (0 <= args.p_rare <= args.p < 1) or any(n < 1 for n in args.repetitions):
        parser.error("Require 0 <= p_rare <= p < 1 and positive repetitions")
    data = json.dumps(analyze(args.p, args.p_rare, args.repetitions), indent=2) + "\n"
    if args.output:
        args.output.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
