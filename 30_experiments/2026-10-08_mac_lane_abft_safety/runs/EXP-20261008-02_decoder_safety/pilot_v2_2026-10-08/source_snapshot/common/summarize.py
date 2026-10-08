#!/usr/bin/env python3
"""Check result partitions and generate a compact, scope-qualified analysis."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path


def integer(row, name):
    value = row[name]
    if value == "":
        raise ValueError(f"missing count: {name}")
    number = int(value)
    if number < 0:
        raise ValueError(f"negative count: {name}")
    return number


def lane_summary(rows, out):
    grouped = defaultdict(lambda: defaultdict(int))
    for row in rows:
        n = integer(row, "groups")
        assert n == sum(integer(row, k) for k in ("q0", "q1", "q2", "q3plus"))
        assert n == sum(integer(row, k) for k in ("PASS", "CORRECTED", "DUE"))
        assert n == sum(integer(row, k) for k in ("CE", "SDC", "DUE", "clean_accepted"))
        assert integer(row, "wrong_accepted_correction") <= integer(row, "SDC")
        if row["map"] == "SYNTHETIC":
            continue
        key = (row["map"], int(row["g"]), int(row["r"]))
        for count in ("groups", "q0", "q1", "q2", "q3plus", "CE", "SDC", "DUE", "wrong_accepted_correction"):
            grouped[key][count] += integer(row, count)
    lines = ["# MAC-lane propagation — executed software model", "",
             "All table counts concern group decisions under ideal independent exact-wide checksums. "
             "S4/S16 scheduling is illustrative; these are not LPDDR6-PIM hardware measurements.", "",
             "| Map | G | r | All groups | Data-affected groups | q>1 groups | CE | DUE | SDC | Wrong correction accepted |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (mapping, g, r), data in sorted(grouped.items()):
        lines.append(f"| {mapping} | {g} | {r} | {data['groups']} | {data['groups']-data['q0']} | "
                     f"{data['q2']+data['q3plus']} | {data['CE']} | {data['DUE']} | {data['SDC']} | "
                     f"{data['wrong_accepted_correction']} |")
    physical = [row for row in rows if row["map"] != "SYNTHETIC"]
    s4_large = sum(integer(row, "q2") + integer(row, "q3plus") for row in physical
                   if row["map"] == "S4" and int(row["g"]) >= 8 and row["persistence"] == "entire_tile")
    s16_small = sum(integer(row, "q2") + integer(row, "q3plus") for row in physical
                    if row["map"] == "S16" and int(row["g"]) <= 16)
    correlated = [row for row in rows if row["mode"] == "synthetic_correlated"]
    correlated_wrong = sum(integer(row, "SDC") for row in correlated)
    lines += ["", "## Decision-relevant observations", "",
              f"- S4 persistent faults with G>=8 produced {s4_large} q>1 group observations (r configurations reuse the same fault events).",
              f"- S16 with G<=16 produced {s16_small} q>1 observations. This mapping property is conditional on one lane-local fault.",
              f"- Synthetic coupled data/checksum controls produced {correlated_wrong} wrong accepted groups; these are algebraic counterexamples, not physical frequencies.",
              "- CE counts accepted data equal to golden after an initial data error. SDC counts any accepted wrong data; wrong accepted correction is its correction subset.",
              "- DUE means requested retry. Checkpoint restore, lane remap, and retry success are not simulated.",
              "- No-effect cases, operation changes, and data-clean cases have different denominators; inspect results.csv and fault_cases.csv.",
              "- Ratios pooled here are descriptive of this specified sweep. No iid confidence claim is made for these correlated reused events.",
              "- The r/G ratio is checksum-row count only. FP8, actual checksum hardware, storage, area, latency and energy require further models."]
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        lines += ["", "Plots skipped: optional Matplotlib is unavailable."]
    else:
        plots = out / "figures"
        plots.mkdir(exist_ok=True)
        fig, ax = plt.subplots(figsize=(6.5, 4))
        for mapping in ("S4", "S16"):
            values = []
            for g in (4, 8, 16, 32):
                data = grouped[(mapping, g, 3)]
                affected = data["groups"] - data["q0"]
                values.append((data["q2"] + data["q3plus"]) / affected if affected else 0)
            ax.plot((4, 8, 16, 32), values, marker="o", label=mapping)
        ax.set(xlabel="Protection group G", ylabel="q > 1 / data-affected groups",
               title="Illustrative lane mapping; ideal checksum oracle", ylim=(-0.03, 1.03))
        ax.set_xticks((4, 8, 16, 32))
        ax.legend()
        fig.tight_layout()
        fig.savefig(plots / "multiple_output_faults.png", dpi=160)
        plt.close(fig)
    return lines


def decoder_summary(rows, out):
    grouped = defaultdict(lambda: defaultdict(int))
    exhaustive = defaultdict(lambda: defaultdict(int))
    for row in rows:
        n = integer(row, "events")
        assert n == sum(integer(row, k) for k in ("pass", "corrected", "retry"))
        assert n == sum(integer(row, k) for k in ("q_data_field_0", "q_data_field_1", "q_data_field_2", "q_data_field_ge3"))
        if row["raw_counts_valid"] == "1":
            assert n == sum(integer(row, k) for k in ("pass_correct_data_raw", "ce_correct_data_raw", "sdc_data_raw", "retry"))
            assert integer(row, "sdc_data_raw") == integer(row, "pass_wrong_data_raw") + integer(row, "accepted_wrong_correction_raw")
            assert n == sum(integer(row, k) for k in ("q_data_raw_0", "q_data_raw_1", "q_data_raw_2", "q_data_raw_ge3"))
            if "accepted_wrong_codeword_raw" in row:
                data_bad = integer(row, "sdc_data_raw")
                checksum_bad = integer(row, "accepted_wrong_checksum_raw")
                codeword_bad = integer(row, "accepted_wrong_codeword_raw")
                assert max(data_bad, checksum_bad) <= codeword_bad <= data_bad + checksum_bad
        else:
            assert row["sdc_data_raw"] == "", "field-only exhaustive cases have no signed integer recovery metric"
        destination = exhaustive if row["scope"] == "exhaustive_field_only" else grouped
        key = (row["field"], int(row["r"]), row["scope"])
        for count in ("events", "pass", "corrected", "retry", "accepted_wrong_codeword_field"):
            destination[key][count] += integer(row, count)
        if row["raw_counts_valid"] == "1":
            destination[key]["sdc_data_raw"] += integer(row, "sdc_data_raw")
            destination[key]["accepted_wrong_correction_raw"] += integer(row, "accepted_wrong_correction_raw")
            if "accepted_wrong_codeword_raw" in row:
                destination[key]["accepted_wrong_checksum_raw"] += integer(row, "accepted_wrong_checksum_raw")
                destination[key]["accepted_wrong_codeword_raw"] += integer(row, "accepted_wrong_codeword_raw")
    lines = ["# Full-codeword decoder safety — executed software model", "",
             "Raw integer recovery uses centered-error lifting; field validity is a separate metric. "
             "Sampled fault classes, constructed counterexamples, and field-only exhaustive cases are kept separate.", "",
             "| Field | r | Scope | Events | Corrected | Retry | Raw-data SDC | Wrong integer correction | Wrong raw checksum accepted | Wrong raw codeword accepted | Wrong field codeword accepted |",
             "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (field, r, scope), data in sorted(grouped.items()):
        lines.append(f"| {field} | {r} | {scope} | {data['events']} | {data['corrected']} | {data['retry']} | "
                     f"{data['sdc_data_raw']} | {data['accepted_wrong_correction_raw']} | {data['accepted_wrong_checksum_raw']} | "
                     f"{data['accepted_wrong_codeword_raw']} | {data['accepted_wrong_codeword_field']} |")
    lines += ["", "## GF(257), G=4 exhaustive full-codeword tests", "",
              "| r | One/two-symbol events | Corrected | Retry | Wrong field codeword accepted |",
              "|---:|---:|---:|---:|---:|"]
    for (_, r, _), data in sorted(exhaustive.items()):
        lines.append(f"| {r} | {data['events']} | {data['corrected']} | {data['retry']} | {data['accepted_wrong_codeword_field']} |")
    lines += ["", "## Interpretation", "",
              "- r=2's (+1 at positions 1 and 3) pattern can be miscorrected at position 2. Same-checksum revalidation does not establish correctness.",
              "- r=3 rejects visible two-symbol errors for these verified full-codeword matrices/fields. It does not guarantee correction of two errors or a physical full-lane fault.",
              "- A three-data-symbol pattern can masquerade as a checksum error and be accepted even with r=3; constructed cases retain this counterexample.",
              "- Errors divisible by a small modulus can pass unchanged, and a field-correct one-symbol repair can still be wrong under integer lifting.",
              "- Decoder data CE means correct accepted data after correction; checksum-only repairs can count there. Raw checksum and full-codeword recovery are separate columns. GF65521 checksum +65536 can be field repaired while raw checksum remains wrong by +65521.",
              "- Coupled data/checksum errors can yield a wrong valid codeword with zero syndrome for both codes.",
              "- Pooled SDC totals describe this deliberate synthetic mixture, not device error rates or workload reliability. No pooled statistical confidence claim is made.",
              "- DUE is a retry request. This model has no physical MAC execution, real retry, FP threshold, or hardware cost model.",
              "- Read validation.json for independent Python checks and column-rank verification, and counterexamples.jsonl for bounded example traces."]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=("lane", "decoder"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with (args.out / "results.csv").open(newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError("empty result CSV")
    lines = lane_summary(rows, args.out) if args.experiment == "lane" else decoder_summary(rows, args.out)
    validation = json.loads((args.out / "validation.json").read_text())
    lines += ["", "## Software validation", "",
              f"Independent Python/probe checks: {validation['decoder_comparison']['cases']}; "
              f"distance configurations: {len(validation['column_distance_verification'])}; status: {validation['status']}."]
    if "mac_replay" in validation:
        lines += [f"Independent operation-level MAC fixture replays: {validation['mac_replay']['fixtures']}."]
    (args.out / "analysis.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"status": "PASS", "csv_strata": len(rows), "analysis": "analysis.md"}))


if __name__ == "__main__":
    main()
