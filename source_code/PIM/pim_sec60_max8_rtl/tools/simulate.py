#!/usr/bin/env python3
"""Generate independent fixtures, run Icarus RTL validation, save cycle data."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verification"))
from generate_vectors import generate  # noqa: E402

CONFIGS = {"LOCAL4": 0, "LOCAL2": 1, "POOL16": 2, "POOL8": 3, "POOL4": 4}
WORKLOADS = {"functional": (0, 471, 1), "single_full": (1, 1, 0),
             "stream_full": (1, 24, 0), "single_tail": (2, 1, 0),
             "stream_tail": (2, 24, 0), "single_corrected": (3, 1, 0),
             "single_due": (4, 1, 0)}


def run(command: list[str], logfile: Path, *, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    proc = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    logfile.write_text("COMMAND " + json.dumps(command) + "\n" + proc.stdout)
    return proc


def summarize_rows(rows: list[dict[str, str]]) -> dict:
    def mean(field: str) -> float:
        return statistics.mean(int(row[field]) for row in rows)

    def interval(field: str, steady: bool = True) -> float | None:
        # Report a fixed final-half window as steady state; preserve the
        # transient-inclusive mean separately. This rule is common to all
        # candidates and does not depend on their observed performance.
        times = [int(row[field]) for row in rows]
        if steady:
            times = times[len(times) // 2:]
        return statistics.mean(b - a for a, b in zip(times, times[1:])) if len(times) > 1 else None

    def max_interval(field: str) -> int | None:
        times = [int(row[field]) for row in rows][len(rows) // 2:]
        return max((b - a for a, b in zip(times, times[1:])), default=None)

    return {"groups": len(rows), "snapshot_to_verdict": mean("verdict_latency"),
            "snapshot_to_first_data": mean("first_latency"),
            "snapshot_to_last_data": mean("last_latency"),
            "snapshot_to_first_handshake": mean("first_handshake_latency"),
            "snapshot_to_last_handshake": mean("last_handshake_latency"),
            "acceptance_ii": interval("accept_cycle"), "snapshot_ii": interval("snapshot_cycle"),
            "acceptance_ii_max": max_interval("accept_cycle"),
            "snapshot_ii_max": max_interval("snapshot_cycle"),
            "acceptance_ii_all_intervals": interval("accept_cycle", False),
            "snapshot_ii_all_intervals": interval("snapshot_cycle", False),
            "steady_state_rule": "final half of groups; fixed before observing candidate results",
            "input_stalls": sum(int(row["input_stalls"]) for row in rows),
            "output_stalls": sum(int(row["output_stalls"]) for row in rows)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--configs", nargs="+", choices=tuple(CONFIGS), default=list(CONFIGS))
    parser.add_argument("--slots", nargs="+", type=int, choices=(1, 2), default=[1, 2])
    parser.add_argument("--factorings", nargs="+", type=int, choices=(0, 1), default=[1])
    parser.add_argument("--mappings", nargs="+", choices=("factored", "sequential"), default=["factored"])
    parser.add_argument("--workloads", nargs="+", choices=tuple(WORKLOADS), default=list(WORKLOADS))
    parser.add_argument("--seed", type=int, default=0x60_04_08)
    args = parser.parse_args()
    output = args.output.resolve()
    if (output / "verification_summary.json").exists():
        parser.error("output already contains a verification receipt; choose a new directory to preserve evidence")
    output.mkdir(parents=True, exist_ok=True)
    source_files = sorted((ROOT / "rtl").glob("*.sv"))
    source_files += [ROOT / "verification" / "tb_sec60.sv"]
    source_hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in source_files + [ROOT / "verification/reference.py",
                                              ROOT / "verification/generate_vectors.py",
                                              ROOT / "coefficients.json",
                                              ROOT / "generated/sec60_coeffs.vh",
                                              ROOT / "tools/generate_coefficients.py",
                                              ROOT / "tools/simulate.py"]}
    snapshot = output / "source_snapshot"
    for name, expected in source_hashes.items():
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"source changed while taking immutable snapshot: {name}")
    version = subprocess.run(["iverilog", "-V"], text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT).stdout
    (output / "iverilog_version.txt").write_text(version)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                            stdout=subprocess.PIPE, check=True).stdout.strip()
    receipt = {"status": "RUNNING", "seed": args.seed, "base_commit": commit,
               "python": sys.version, "source_sha256": source_hashes,
               "source_snapshot": "source_snapshot",
               "scope": "RTL functional/cycle validation; no physical timing or fault-rate claim",
               "timestamp_semantics": "snapshot=last physical input handshake; verdict=registered decision edge; DATA availability=registered valid assertion edge; DATA handshake=ready/valid consumption edge",
               "runs": []}
    receipt_path = output / "verification_summary.json"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    all_passed = True
    for mapping in args.mappings:
        if not all_passed:
            break
        vector_dir = output / f"vectors_{mapping}"
        manifest = generate(snapshot / "coefficients.json", vector_dir, args.seed, mapping)
        for slots in args.slots:
            if not all_passed:
                break
            for config, fetch_mode, factoring in ((name, value, factor) for name, value in CONFIGS.items()
                                                 for factor in args.factorings):
                if not all_passed:
                    break
                if config not in args.configs:
                    continue
                run_dir = output / f"{mapping}_{config}_slots{slots}_factoring{factoring}"
                run_dir.mkdir(parents=True, exist_ok=True)
                executable = run_dir / "testbench.vvp"
                command = ["iverilog", "-g2012", "-s", "tb_sec60", "-I", str(snapshot / "generated"),
                           f"-Ptb_sec60.FETCH_MODE={fetch_mode}", f"-Ptb_sec60.SLOTS={slots}",
                           f"-Ptb_sec60.MAPPING={int(mapping == 'factored')}",
                           f"-Ptb_sec60.FACTORED={factoring}",
                           "-o", str(executable)] + [str(snapshot / p.relative_to(ROOT)) for p in source_files]
                compile_result = run(command, run_dir / "compile.log")
                if compile_result.returncode:
                    receipt["runs"].append({"mapping": mapping, "config": config, "slots": slots,
                                             "factoring": factoring,
                                             "status": "COMPILE_FAILED"})
                    receipt["status"] = "FAILED"
                    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
                    print(compile_result.stdout, file=sys.stderr)
                    all_passed = False
                    continue
                for workload in args.workloads:
                    mode, count, stalls = WORKLOADS[workload]
                    if workload == "functional":
                        count = manifest["count"]
                    csv_path = run_dir / f"{workload}_cycles.csv"
                    log_path = run_dir / f"{workload}.log"
                    command = ["vvp", str(executable), f"+VECTORS={vector_dir}",
                               f"+VECTOR_COUNT={manifest['count']}", f"+COUNT={count}",
                               f"+MODE={mode}", f"+RANDOM_STALL={stalls}",
                               f"+SEED={args.seed}", f"+METRICS={csv_path}"]
                    proc = run(command, log_path)
                    record = {"mapping": mapping, "config": config, "slots": slots,
                              "factoring": factoring,
                              "workload": workload, "status": "PASS" if proc.returncode == 0
                              and "TESTBENCH_PASS" in proc.stdout else "FAILED",
                              "log": str(log_path.relative_to(output))}
                    if record["status"] == "PASS":
                        with csv_path.open() as handle:
                            rows = list(csv.DictReader(handle))
                        if len(rows) != count:
                            record["status"] = "FAILED"
                            record["reason"] = f"expected {count} groups, received {len(rows)}"
                        else:
                            record.update(summarize_rows(rows))
                            conflicts = re.search(r"READ_CONFLICTS=(\d+)", proc.stdout)
                            if conflicts is None:
                                record["status"] = "FAILED"
                                record["reason"] = "missing shared-read conflict telemetry"
                            else:
                                record["shared_read_conflict_cycles"] = int(conflicts.group(1))
                    if record["status"] != "PASS":
                        all_passed = False
                        print(proc.stdout[-12000:], file=sys.stderr)
                    receipt["runs"].append(record)
                    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
                    print(f"{mapping}/{config}/slots{slots}/factoring{factoring}/{workload}: {record['status']}", flush=True)
                    if not all_passed:
                        break
    source_drift = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                    for name, expected in source_hashes.items()
                    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected}
    if source_drift:
        receipt["source_drift_after_run"] = source_drift
        all_passed = False
    receipt["expected_runs"] = (len(args.mappings) * len(args.slots) * len(args.configs)
                                 * len(args.factorings) * len(args.workloads))
    receipt["actual_runs"] = len(receipt["runs"])
    if all_passed and receipt["actual_runs"] != receipt["expected_runs"]:
        receipt["enumeration_error"] = "selected matrix was not fully executed"
        all_passed = False
    receipt["status"] = "PASS" if all_passed else "FAILED"
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    metrics = [{k: v for k, v in row.items() if k not in ("log",)} for row in receipt["runs"]]
    fields = sorted({key for row in metrics for key in row})
    with (output / "latency_summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(metrics)
    raise SystemExit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
