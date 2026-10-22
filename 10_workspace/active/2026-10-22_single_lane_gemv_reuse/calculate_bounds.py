#!/usr/bin/env python3
"""Analytical counts only: one persistent physical MAC lane, no fault-rate/native/FP simulation.

A domain is the set of final values a faulty physical lane can affect.
For output-per-lane layouts D is the physical lane count.
For the stated HBM inner-product reference layout, the 16 lanes of a PU all
participate in each assigned dot product, so D is the number of disjoint PU
output sets. This is still ONE faulty lane, not a whole-PU fault.

Assumptions: M data outputs; balanced placement of data plus checksum results
over D disjoint domains; arbitrary error values within the affected domain;
a suitable exact code with every required restricted parity-check matrix
of full column rank; healthy input, metadata, verifier and other domains.
"""
import argparse
import csv
import math
import sys


def ceildiv(a, b):
    return (a + b - 1) // b


def counts(M, D):
    if M < 1 or D < 3:
        raise ValueError("M >= 1 and D >= 3 required")
    return {
        "data_qmax_without_checks": ceildiv(M, D),
        "r_detect_only_or_known_erasure": ceildiv(M, D - 1),
        "r_unknown_correct_total": 2 * ceildiv(M, D - 2),
        "groups_with_two_checks": ceildiv(M, D - 2),
        "data_capacity_per_two_check_group": D - 2,
    }


def verify_counts():
    checked = 0
    for D in (3, 4, 5, 8, 16, 32, 64, 128):
        for M in range(1, 257):
            wanted = counts(M, D)
            found_detect = None
            found_correct = None
            for r in range(1, 2 * M + 1):
                n = M + r
                # Direct coordinate-to-domain placement, independent of the
                # closed-form minima above.
                assigned = [len(range(owner, n, D)) for owner in range(D)]
                assigned.sort(reverse=True)
                if found_detect is None and r >= assigned[0]:
                    found_detect = r
                if r >= assigned[0] + assigned[1]:
                    found_correct = r
                    break
            if (found_detect, found_correct) != (
                wanted["r_detect_only_or_known_erasure"],
                wanted["r_unknown_correct_total"],
            ):
                raise RuntimeError((M, D, found_detect, found_correct, wanted))
            checked += 1
    # In-scope operation-level proxy: one persistent zero-output MAC lane.
    # The three rows below all use the same owner in a 32-lane cyclic layout.
    rows = (1, 33, 65)
    original = (1, -2, 1)
    if len({(i - 1) % 32 for i in rows}) != 1:
        raise RuntimeError("counterexample owner mismatch")
    if sum(original) != 0 or sum(i * w for i, w in zip(rows, original)) != 0:
        raise RuntimeError("counterexample checksum mismatch")
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true",
                        help="check count formulas by explicit balanced support sizes")
    parser.add_argument("--banks", type=int, default=16)
    args = parser.parse_args()
    if args.banks < 6 or args.banks % 2:
        parser.error("--banks must be even and at least 6")
    if args.verify:
        print(f"Verified {verify_counts()} balanced support-size cases and one "
              "single-lane checksum-cancellation example; no native/FP campaign.",
              file=sys.stderr)
    P = args.banks // 2
    layouts = (
        ("lp6_output_per_mac_lane", 4 * P, 4 * P),
        ("hbm_output_per_simd_lane_candidate", 16 * P, 16 * P),
        ("hbm_inner_product_per_pu_reference_layout", 16 * P, P),
    )
    fields = [
        "mapping", "banks", "PUs", "physical_lanes", "effective_disjoint_domains",
        "M", "K", "x_length", "W_coefficient_count",
        "data_qmax_without_checks", "r_detect_only_or_known_erasure",
        "r_unknown_correct_total", "groups_with_two_checks",
        "data_capacity_per_two_check_group", "R_coefficient_count_for_correction",
    ]
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for mapping, physical_lanes, D in layouts:
        for M in (64, 256, 1024, 4096, 16384):
            for K in (1024, 4096, 16384):
                c = counts(M, D)
                writer.writerow({
                    "mapping": mapping, "banks": args.banks, "PUs": P,
                    "physical_lanes": physical_lanes,
                    "effective_disjoint_domains": D, "M": M, "K": K,
                    "x_length": K, "W_coefficient_count": M * K,
                    **c,
                    "R_coefficient_count_for_correction":
                        c["r_unknown_correct_total"] * K,
                })


if __name__ == "__main__":
    main()
