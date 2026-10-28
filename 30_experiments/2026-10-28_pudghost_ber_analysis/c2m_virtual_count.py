#!/usr/bin/env python3
"""Audit Count2Multiply Algorithm 2's host virtual-counter invocation count.

This is a deterministic host scheduling model, NOT a native DRAM command trace.
The default case reproduces the previously discussed W[256,64]=255, x[64]=1,
UINT8 bit-sliced, radix-10 example. Each output column has the same active masks.
It counts virtual ISSUE_CIM calls, including the +2 propagation calls specified
by Algorithm 2. It does not model actual carry masks, protected microprograms,
memory timing, faults, ECC, or the cost/order of physical carry normalization.

The deferred state is interpreted as
  value = sum((digit[j] + radix * pending[j]) * radix**j).
Every completed bit slice and input term is checked against exact arithmetic.
Pending carry state is intentionally retained at the end, as in Algorithm 2;
therefore the count excludes terminal/periodic checkpoint normalization costs.
"""

import argparse
import json
from pathlib import Path


SOURCE_URL = (
    "https://cfaed.tu-dresden.de/files/Images/people/chair-cc/"
    "publications/2602_Lima_HPCA.pdf"
)


def audit(terms=64, matrix_rows=256, input_value=1, weight_bits=8,
          radix=10, digits=7, include_events=False):
    if terms < 1 or matrix_rows < 1 or input_value < 0 or weight_bits < 1:
        raise ValueError("Invalid GEMV dimensions or unsigned operand values")
    if radix < 4 or radix % 2 or digits < 1:
        raise ValueError("Use an even Johnson radix >=4 and at least one digit")
    state = [0] * digits
    pending = [False] * digits
    calls = [0] * digits
    direct_calls = 0
    events = []
    prefixes = []
    expected = 0

    def decode():
        return sum((state[j] + radix * int(pending[j])) * radix**j
                   for j in range(digits))

    def increment_digit(position, increment, term, bit_slice):
        j = position
        propagated = False
        while j < digits:
            old_digit, old_pending = state[j], pending[j]
            total = old_digit + increment
            state[j] = total % radix
            calls[j] += 1  # Algorithm 2, line 17: virtual ISSUE_CIM.
            double_overflow = total >= radix and old_pending
            if include_events:
                events.append({
                    "virtual_issue_index": sum(calls),
                    "term_index": term, "weight_bit_slice": bit_slice,
                    "digit_position": j, "increment": increment,
                    "propagated_plus_two": propagated,
                    "digit_before": old_digit, "pending_before": old_pending,
                    "digit_after": state[j], "double_overflow": double_overflow,
                })
            if total >= radix:
                if old_pending:
                    pending[j] = False
                    j += 1
                    increment = 2
                    propagated = True
                    continue
                pending[j] = True
            return
        raise OverflowError("Virtual counter exceeded configured digit capacity")

    for term in range(terms):
        before = sum(calls)
        direct_before = direct_calls
        for bit_slice in range(weight_bits):
            scaled_input = input_value << bit_slice
            remaining = scaled_input
            position = 0
            while remaining:
                remaining, increment = divmod(remaining, radix)
                if increment:
                    direct_calls += 1
                    increment_digit(position, increment, term, bit_slice)
                position += 1
            expected += scaled_input
            assert decode() == expected, (term, bit_slice, decode(), expected)
        prefixes.append({
            "terms_completed": term + 1,
            "virtual_calls_cumulative": sum(calls),
            "virtual_calls_this_term": sum(calls) - before,
            "direct_calls_this_term": direct_calls - direct_before,
            "propagated_calls_this_term": (
                sum(calls) - before - (direct_calls - direct_before)),
            "calls_by_digit_cumulative": calls.copy(),
            "decoded_value": decode(),
            "exact_partial_sum": expected,
            "counter_digits": state.copy(),
            "pending_overflow": pending.copy(),
        })
    weight = (1 << weight_bits) - 1
    assert expected == terms * weight * input_value
    result = {
        "status": "verified_virtual_host_schedule_not_physical_trace",
        "source": {"url": SOURCE_URL, "location": "Algorithm 2, PDF page 8"},
        "scenario": {
            "matrix_shape": [matrix_rows, terms],
            "all_weights": weight, "all_inputs": input_value,
            "unsigned_weight_bits": weight_bits,
            "radix": radix, "johnson_bits_per_digit": radix // 2,
            "counter_digits": digits,
            "iteration_order": "input term, UINT bit slice ascending, radix digit LSD first",
            "masks": "All data output masks are 1 for every weight bit slice",
        },
        "summary": {
            "virtual_calls_total": sum(calls),
            "direct_nonzero_digit_calls": direct_calls,
            "propagated_plus_two_calls": sum(calls) - direct_calls,
            "calls_by_digit": calls,
            "final_digits": state,
            "final_pending_overflow": pending,
            "final_value_including_pending": decode(),
            "canonical_digit_only_value": sum(state[j] * radix**j for j in range(digits)),
            "exact_final_output_per_column": expected,
            "all_bit_slice_prefix_checks_passed": True,
        },
        "limitations": [
            "Counts virtual host ISSUE_CIM calls, not measured DRAM commands or MAJ sites.",
            "Physical microprogram lowering and carry mask generation are not validated.",
            "Final and periodic checkpoint normalization/flush/reencoding costs are excluded.",
            "Checkpoint boundaries observe this uninterrupted schedule; correction that resets virtual state may change later counts.",
            "All data masks are active; checksum masks and widths are not represented.",
            "No fault propagation, BER, correction, retry, timing, or throughput simulation.",
        ],
        "term_prefixes": prefixes,
    }
    if include_events:
        result["virtual_events"] = events
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", type=int, default=64)
    parser.add_argument("--matrix-rows", type=int, default=256)
    parser.add_argument("--input-value", type=int, default=1)
    parser.add_argument("--weight-bits", type=int, default=8)
    parser.add_argument("--radix", type=int, default=10)
    parser.add_argument("--digits", type=int, default=7)
    parser.add_argument("--include-events", action="store_true")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("c2m_virtual_count.json"))
    args = parser.parse_args()
    result = audit(args.terms, args.matrix_rows, args.input_value,
                   args.weight_bits, args.radix, args.digits, args.include_events)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
