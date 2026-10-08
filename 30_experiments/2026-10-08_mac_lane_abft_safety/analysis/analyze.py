#!/usr/bin/env python3
"""Reproduce research tables/plots from completed runs, including latest full runs."""
import argparse
import csv
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent.parent
OUT = CAMPAIGN / "analysis"
MAC = CAMPAIGN / "runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900"
DEC = CAMPAIGN / "runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08"
MAC_COUNTS = ("groups", "q0", "q1", "q2", "q3plus", "CE", "DUE", "SDC",
              "wrong_accepted_correction", "cases", "data_clean_cases", "injection_no_effect_cases")
DEC_COUNTS = ("events", "pass", "corrected", "retry", "sdc_data_raw",
              "accepted_wrong_correction_raw", "accepted_wrong_checksum_raw",
              "accepted_wrong_codeword_raw", "accepted_wrong_codeword_field", "field_no_codeword_change")


def read(run):
    manifest = json.loads((run / "manifest.json").read_text())
    if manifest["status"] != "DONE":
        raise ValueError(f"incomplete source run: {run}")
    with (run / "results.csv").open(newline="") as file:
        return list(csv.DictReader(file))


def group(rows, keys, counts):
    aggregated = defaultdict(lambda: defaultdict(int))
    for row in rows:
        key = tuple(row[k] for k in keys)
        for name in counts:
            aggregated[key][name] += int(row[name])
    return [dict(zip(keys, key), **values) for key, values in sorted(aggregated.items())]


def rates(rows):
    for row in rows:
        affected = row["groups"] - row["q0"]
        row["data_affected_groups"] = affected
        row["multiple_data_groups"] = row["q2"] + row["q3plus"]
        for field, count in (("multiple_data_fraction_of_affected", row["multiple_data_groups"]),
                             ("ce_fraction_of_affected", row["CE"]),
                             ("retry_fraction_of_affected", row["DUE"]),
                             ("sdc_fraction_of_affected", row["SDC"]),
                             ("wrong_correction_fraction_of_affected", row["wrong_accepted_correction"])):
            row[field] = count / affected if affected else None
        row["checksum_row_ratio_only"] = int(row["r"]) / int(row["g"])
    return rows


def save_csv(name, rows):
    with (OUT / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def percent(value):
    return "NA" if value is None else f"{100 * value:.2f}%"


def main():
    global MAC, DEC, OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--latest-full", action="store_true",
                        help="select the latest completed full run for each experiment")
    parser.add_argument("--mac-run", type=Path)
    parser.add_argument("--decoder-run", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.latest_full and (args.mac_run or args.decoder_run):
        parser.error("choose --latest-full or explicit run paths")
    if args.latest_full:
        def latest(experiment):
            candidates = []
            for run in (CAMPAIGN / "runs" / experiment).iterdir():
                manifest = run / "manifest.json"
                if not manifest.is_file():
                    continue
                item = json.loads(manifest.read_text())
                if item.get("status") == "DONE" and item.get("profile") == "full" and (run / "results.csv").is_file():
                    candidates.append((item["started_at"], run))
            if not candidates:
                parser.error(f"no completed full run: {experiment}")
            return max(candidates, key=lambda item: item[0])[1]
        MAC = latest("EXP-20261008-01_mac_lane_propagation")
        DEC = latest("EXP-20261008-02_decoder_safety")
    else:
        MAC = args.mac_run.resolve() if args.mac_run else MAC
        DEC = args.decoder_run.resolve() if args.decoder_run else DEC
    if args.out:
        OUT = args.out.resolve()
    elif args.latest_full or args.mac_run or args.decoder_run:
        OUT = CAMPAIGN / "analysis" / DEC.name
    OUT.mkdir(parents=True, exist_ok=True)
    mac = read(MAC)
    decoder = read(DEC)
    for row in mac:
        assert int(row["groups"]) == sum(int(row[k]) for k in ("q0", "q1", "q2", "q3plus"))
        assert int(row["groups"]) == sum(int(row[k]) for k in ("CE", "DUE", "SDC", "clean_accepted"))
    physical = [row for row in mac if row["map"] != "SYNTHETIC"]
    by_group = rates(group(physical, ("map", "g", "r"), MAC_COUNTS))
    by_mode = rates(group(physical, ("map", "g", "r", "mode"), MAC_COUNTS))
    by_family = rates(group(physical, ("map", "g", "r", "family"), MAC_COUNTS))
    for name, rows in (("mac_by_group.csv", by_group), ("mac_by_mode.csv", by_mode), ("mac_by_family.csv", by_family)):
        save_csv(name, rows)
    sampled = [row for row in decoder if row["scope"] == "sampled_raw_and_field"]
    by_class = group(sampled, ("field", "r", "fault_class"), DEC_COUNTS)
    for row in by_class:
        row["raw_sdc_fraction_of_events"] = row["sdc_data_raw"] / row["events"]
        row["wrong_field_codeword_fraction_of_events"] = row["accepted_wrong_codeword_field"] / row["events"]
    save_csv("decoder_by_class.csv", by_class)
    exhaustive = group([row for row in decoder if row["scope"] == "exhaustive_field_only"],
                       ("field", "r", "fault_class"), ("events", "pass", "corrected", "retry", "accepted_wrong_codeword_field"))
    save_csv("decoder_exhaustive.csv", exhaustive)
    for row in exhaustive:
        if row["r"] == "3" and row["fault_class"] == "exhaustive_two_symbol":
            assert row["retry"] == row["events"] == 1376256
            assert row["accepted_wrong_codeword_field"] == 0
    findings = {"campaign": CAMPAIGN.name, "primary_runs": [str(p.relative_to(CAMPAIGN)) for p in (MAC, DEC)],
                "inputs_sha256": {str((p / "results.csv").relative_to(CAMPAIGN)): hashlib.sha256((p / "results.csv").read_bytes()).hexdigest()
                                  for p in (MAC, DEC)},
                "physical_modes_only_group_observations": sum(int(r["groups"]) for r in physical),
                "sampled_decoder_events": sum(int(r["events"]) for r in sampled),
                "exhaustive_decoder_events": sum(r["events"] for r in exhaustive),
                "denominator_policy": "MAC fractions use affected groups (q>0); decoder fractions use class-specific events. Repeated configs/smokes are not independent evidence.",
                "macro_results": by_group,
                "scope": "Specified synthetic CPU models; no physical fault frequency, FP or actual retry result."}
    (OUT / "findings.json").write_text(json.dumps(findings, indent=2) + "\n")
    # Algebraic examples aligned to S4 lane footprints; these are not measured
    # physical MAC faults and do not enter any empirical event denominator.
    examples = []
    requests = []
    for label, g, r, positions, deltas in (
            ("S4_G8_r2_same_lane_miscorrection", 8, 2, [1, 5], [1, 1]),
            ("S4_G8_r3_same_lane_rejection", 8, 3, [1, 5], [1, 1]),
            ("S4_G16_r3_same_lane_zero_syndrome", 16, 3, [1, 5, 9, 13], [1, -3, 3, -1])):
        cw = [0] * (g + r)
        for position, delta in zip(positions, deltas): cw[position - 1] = delta
        s = [sum(delta * position ** k for position, delta in zip(positions, deltas)) for k in range(r)]
        assert all((position - 1) % 4 == 0 for position in positions)
        examples.append({"name": label, "g": g, "r": r, "field": "exact_integer",
                         "positions_one_based": positions, "deltas": deltas, "syndrome": s,
                         "physical_fault_observation": False,
                         "interpretation": "algebraic error vector on the outputs assigned to one illustrative S4 lane"})
        requests.append(" ".join(map(str, [g, r, 0, *cw])))
    probe = MAC / "build/probe"
    if probe.exists():
        proc = subprocess.run([str(probe)], input="\n".join(requests)+"\n", text=True,
                              capture_output=True, check=True)
        decisions = [json.loads(line) for line in proc.stdout.splitlines()]
        assert [d["decision"] for d in decisions] == ["CORRECTED", "RETRY", "PASS"]
        assert decisions[0]["position"] == 2 and decisions[0]["delta"] == 2
        for example, decision in zip(examples, decisions): example["cpp_probe_result"] = decision
    (OUT / "lane_aligned_counterexamples.json").write_text(json.dumps(examples, indent=2)+"\n")
    table = ["# Selected MAC outcomes", "", "Denominator: data-affected groups under the ideal checksum oracle.", "",
             "| Map | G | r | Affected groups | q>1 | CE | Retry request | Wrong accepted data | r/G row ratio |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in sorted(by_group, key=lambda v: (v["map"], int(v["g"]), int(v["r"]))):
        table.append(f"| {row['map']} | {row['g']} | {row['r']} | {row['data_affected_groups']:,} | "
                     f"{percent(row['multiple_data_fraction_of_affected'])} | {percent(row['ce_fraction_of_affected'])} | "
                     f"{percent(row['retry_fraction_of_affected'])} | {percent(row['sdc_fraction_of_affected'])} | "
                     f"{percent(row['checksum_row_ratio_only'])} |")
    (OUT / "TABLES.md").write_text("\n".join(table) + "\n")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Tables complete; optional Matplotlib absent, plots skipped.")
        return
    figures = OUT / "figures"
    figures.mkdir(exist_ok=True)
    selected = sorted([r for r in by_group if r["map"] == "S4" and r["g"] == "8"], key=lambda r: r["r"])
    fig, ax = plt.subplots(figsize=(6.5, 4))
    bottoms = [0., 0.]
    for field, label, color in (("ce_fraction_of_affected", "Corrected correctly", "#2a9d8f"),
                                ("retry_fraction_of_affected", "Retry requested", "#e9c46a"),
                                ("sdc_fraction_of_affected", "Wrong correction accepted", "#d1495b")):
        values = [100 * row[field] for row in selected]
        ax.bar(["r=2", "r=3"], values, bottom=bottoms, label=label, color=color, width=.55)
        for x, value, bottom in zip(range(2), values, bottoms):
            if value > 3: ax.text(x, bottom + value / 2, f"{value:.2f}%", ha="center", va="center")
        bottoms = [a + b for a, b in zip(bottoms, values)]
    ax.set(ylabel="Percent of data-affected groups", ylim=(0, 100),
           title="S4, G=8: operation-level faults; ideal checksums")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.1), ncol=1, frameon=False)
    fig.tight_layout()
    for extension in ("png", "pdf"): fig.savefig(figures / f"mac_s4_g8_outcomes.{extension}", dpi=180, bbox_inches="tight")
    plt.close(fig)
    fields = ("integer", "GF257", "GF65521", "GF2305843009213693951")
    selected = [next(r for r in by_class if r["field"] == field and r["r"] == "3" and r["fault_class"] == "one_data") for field in fields]
    fig, ax = plt.subplots(figsize=(7, 4))
    values = [100 * r["raw_sdc_fraction_of_events"] for r in selected]
    ax.bar(("Exact integer", "GF(257)", "GF(65521)", "GF(2^61-1)"), values, color="#d1495b", width=.6)
    for index, value in enumerate(values): ax.text(index, value + 1, f"{value:.1f}%", ha="center")
    ax.set(ylabel="Wrong accepted raw integer data (%)", ylim=(0, 100),
           title="r=3, one-data fault class: synthetic delta mixture")
    counts = {row["events"] for row in selected}
    count_text = f"{next(iter(counts)):,} events per field" if len(counts) == 1 else "Class-specific event denominators"
    wrong = sum(row["accepted_wrong_codeword_field"] for row in selected)
    ax.text(.5, -.22, count_text + f"; field-codeword wrong acceptance total = {wrong:,}",
            transform=ax.transAxes, ha="center", fontsize=9)
    fig.tight_layout()
    for extension in ("png", "pdf"): fig.savefig(figures / f"decoder_integer_aliasing.{extension}", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Generated five summary CSVs, findings.json, TABLES.md and four figure artifacts in {OUT}")


if __name__ == "__main__":
    main()
