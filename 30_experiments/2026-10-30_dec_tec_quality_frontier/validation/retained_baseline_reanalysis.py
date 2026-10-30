"""Recombine the retained EXP30-01 fresh-reset segments, without new faults.

M1: existing data/check trace, correction disabled; raw received data only.
TEC: published data on accepted segments, raw data on DUE segments.
This is NOT the hardware-cost M0 baseline with checksum work removed.
Run with Python 3; outputs are adjacent to this file. Original data is read-only.
"""
import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SOURCE = REPO / "30_experiments/runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900"


def main():
    fixture_path = SOURCE / "fixture.json"
    records_path = SOURCE / "trial_records.jsonl.gz"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    W, x, gold = fixture["W"], fixture["x"], fixture["gold"]
    assert gold == [sum(w * a for w, a in zip(row, x)) for row in W]
    norm2 = sum(v * v for v in gold)
    with gzip.open(records_path, "rt", encoding="utf-8") as f:
        records = [json.loads(line) for line in f]
    assert len(records) == 1001
    outcomes = []
    for rec in records:
        raw, corrected = [0] * len(gold), [0] * len(gold)
        independent_error = [0] * len(gold)
        for cp in rec["checkpoints"]:
            start, end = cp["K_start"], cp["K_end"]
            gold_segment = [sum(w * a for w, a in zip(row[start:end], x[start:end])) for row in W]
            assert [cp["received"][i] - cp["raw_error"][i] for i in range(len(gold))] == gold_segment
            chosen = cp["published"] if cp["accepted"] else cp["received"]
            chosen_error = cp["post_error"] if cp["accepted"] else cp["raw_error"]
            for i in range(len(gold)):
                raw[i] += cp["received"][i]
                corrected[i] += chosen[i]
                independent_error[i] += chosen_error[i]
        assert raw == rec["raw_whole"]
        assert [corrected[i] - gold[i] for i in range(len(gold))] == independent_error
        if rec["returned"]:
            assert corrected == rec["final"]
        row = {"f": rec["f"], "original_returned": rec["returned"]}
        for policy, vec in (("M1_no_correction", raw), ("TEC_raw_DUE", corrected)):
            err2 = sum((a - b) ** 2 for a, b in zip(vec, gold))
            row[policy + "_exact"] = err2 == 0
            for pct in (1, 2, 3):
                # Integer comparison also requires zero error for zero norm.
                row[f"{policy}_le_{pct}pct"] = 10000 * err2 <= pct * pct * norm2
        outcomes.append(row)
    summaries = []
    for f in sorted({r["f"] for r in outcomes}):
        selected = [r for r in outcomes if r["f"] == f]
        row = {"fixed_fault_count": f, "attempts": len(selected),
               "original_returned": sum(r["original_returned"] for r in selected)}
        for policy in ("M1_no_correction", "TEC_raw_DUE"):
            row[policy + "_exact"] = sum(r[policy + "_exact"] for r in selected)
            for pct in (1, 2, 3):
                key = f"{policy}_le_{pct}pct"
                row[key] = sum(r[key] for r in selected)
        summaries.append(row)
    with (HERE / "raw_no_correction.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    metadata = {
        "status": "DONE_REANALYSIS_ONLY",
        "source_commit": "3520439129675109fccca59079aca2682ee09d10",
        "source_record_sha256": hashlib.sha256(records_path.read_bytes()).hexdigest(),
        "fixture_sha256": hashlib.sha256(fixture_path.read_bytes()).hexdigest(),
        "profile": "signed INT8 M4 N16 g4 t3 r6 L4, independent fresh-reset segments",
        "metric": "whole-GEMV final relative L2 <= threshold; same-output cancellation retained",
        "policies": {
            "M1_no_correction": "Sum all raw received data segments; same original checksum-bearing trace; no correction or clipping",
            "TEC_raw_DUE": "Sum accepted published data and unmodified raw data for rejected segments; no clipping",
        },
        "validation": ["all 1001 raw sums match raw_whole", "returned sums match original final", "segment references match independent integer GEMV", "final corrected errors match sum of segment errors"],
        "limitations": ["fixed F strata and one W/x fixture; not an IID-BER population rate", "M1 is not M0 without checksum work", "no new decoder or fault simulation", "small dimensions do not validate large-matrix quality", "DEC not present in these retained records"],
        "summaries": summaries,
    }
    (HERE / "raw_no_correction.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
