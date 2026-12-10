#!/usr/bin/env python3
"""Validate explicit v2 configurations against the independent integer model.

An explicit JSON configs list selects architecture variants. The legacy forty
mapping/factoring/fetch/slot configurations are added once by default, rather
than taking a Cartesian product of the new architecture switches.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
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
PARAM_DEFAULTS = {"share_tree": 0, "shift_error": 0, "narrow_banks": 0, "tree_pipe": 0,
                  "bank_fold": 0, "corr_pipe": 0, "pool_balanced": 0}
KEY_FIELDS = ("config", "slots", "mapping", "factoring", *PARAM_DEFAULTS)
TOP_PARAMETERS = {"slots": "SLOTS", "mapping": "MAPPING", "factoring": "FACTORED",
                  **{name: name.upper() for name in PARAM_DEFAULTS}}
LEGACY_WORKLOADS = ("functional", "single_full", "stream_full", "single_tail", "stream_tail",
                    "single_corrected", "single_due")
WORKLOADS = {"functional": (0, None, 1), "single_full": (1, 1, 0),
             "stream_full": (1, 64, 0), "single_tail": (2, 1, 0), "stream_tail": (2, 64, 0),
             "single_corrected": (3, 1, 0), "single_due": (4, 1, 0),
             "axis_stream": (5, 64, 0), "axis_arrival": (5, 64, 1)}


def config_key(row: dict) -> tuple:
    return tuple(row.get(name, PARAM_DEFAULTS.get(name)) for name in KEY_FIELDS)


def config_name(row: dict) -> str:
    return (f"{row['config']}_slots{row['slots']}_mapping{row['mapping']}_factoring{row['factoring']}"
            + "".join(f"_{name}{row[name]}" for name in PARAM_DEFAULTS))


def integer(value, name: str) -> int:
    if isinstance(value, int):
        return int(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]+", value):
        return int(value)
    raise ValueError(f"{name} must be an integer, received {value!r}")


def normalize_config(row: dict) -> dict:
    accepted = {*KEY_FIELDS, "name", "label", "notes", "fetch_mode", "mapping_name", "role"}
    unknown = set(row) - accepted
    if unknown:
        raise ValueError(f"Unknown configuration keys: {sorted(unknown)}")
    config = str(row.get("config", "LOCAL4")).upper()
    if config not in CONFIGS:
        raise ValueError(f"Unknown fetch configuration: {config}")
    if "fetch_mode" in row and integer(row["fetch_mode"], "fetch_mode") != CONFIGS[config]:
        raise ValueError("fetch_mode and config disagree")
    mapping = row.get("mapping", 1)
    if mapping in ("sequential", "factored"):
        mapping = int(mapping == "factored")
    result = {"config": config, "fetch_mode": CONFIGS[config], "slots": integer(row.get("slots", 2), "slots"),
              "mapping": integer(mapping, "mapping"), "factoring": integer(row.get("factoring", 1), "factoring")}
    result.update({name: integer(row.get(name, default), name) for name, default in PARAM_DEFAULTS.items()})
    if result["slots"] not in (1, 2, 3) or result["mapping"] not in (0, 1):
        raise ValueError("slots must be 1/2/3 and mapping must be 0/1")
    if any(result[name] not in (0, 1) for name in ("factoring", *PARAM_DEFAULTS)):
        raise ValueError("factoring and architecture switches must be 0/1")
    if result["bank_fold"] and (config != "LOCAL4" or not result["share_tree"]):
        raise ValueError("BANK_FOLD requires LOCAL4 with SHARE_TREE=1")
    if result["pool_balanced"] and not config.startswith("POOL"):
        raise ValueError("POOL_BALANCED applies only to POOL configurations")
    result["mapping_name"] = "factored" if result["mapping"] else "sequential"
    result["name"] = config_name(result)
    if row.get("label") or row.get("name"):
        result["label"] = str(row.get("label") or row["name"])
    if "role" in row:
        result["role"] = str(row["role"])
    return result


def legacy_configs() -> list[dict]:
    return [normalize_config({"config": name, "slots": slots, "mapping": mapping, "factoring": factoring})
            for name, slots, mapping, factoring in itertools.product(CONFIGS, (1, 2), (0, 1), (0, 1))]


def load_campaign(path: Path) -> tuple[dict, list[dict]]:
    obj = json.loads(path.read_text())
    if not isinstance(obj, dict) or not isinstance(obj.get("configs"), list) or not obj["configs"]:
        raise ValueError("matrix JSON must contain a nonempty configs list")
    if obj.get("schema_version", 1) not in (1, 2):
        raise ValueError("unsupported matrix schema_version")
    rows = [normalize_config(row) for row in obj["configs"]]
    if len({config_key(row) for row in rows}) != len(rows):
        raise ValueError("duplicate parameter configuration in matrix")
    return obj, rows


def run(command: list[str], logfile: Path, *, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    proc = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    logfile.write_text("COMMAND " + json.dumps(command) + "\n" + proc.stdout)
    return proc


def summarize_rows(rows: list[dict[str, str]]) -> dict:
    def mean(field):
        return statistics.mean(int(row[field]) for row in rows)

    def intervals(field, steady=True):
        times = [int(row[field]) for row in rows]
        if steady:
            times = times[len(times) // 2:]
        return [b - a for a, b in zip(times, times[1:])]

    def interval_mean(field, steady=True):
        values = intervals(field, steady)
        return statistics.mean(values) if values else None

    return {"groups": len(rows), "snapshot_to_verdict": mean("verdict_latency"),
            "snapshot_to_first_data": mean("first_latency"), "snapshot_to_last_data": mean("last_latency"),
            "snapshot_to_first_handshake": mean("first_handshake_latency"),
            "snapshot_to_last_handshake": mean("last_handshake_latency"),
            "acceptance_ii": interval_mean("accept_cycle"), "snapshot_ii": interval_mean("snapshot_cycle"),
            "acceptance_ii_max": max(intervals("accept_cycle"), default=None),
            "snapshot_ii_max": max(intervals("snapshot_cycle"), default=None),
            "acceptance_ii_all_intervals": interval_mean("accept_cycle", False),
            "snapshot_ii_all_intervals": interval_mean("snapshot_cycle", False),
            "steady_state_rule": "final half of groups; fixed before observing candidate results",
            "input_stalls": sum(int(row["input_stalls"]) for row in rows),
            "output_stalls": sum(int(row["output_stalls"]) for row in rows)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--matrix", type=Path)
    parser.add_argument("--no-legacy-baseline", action="store_true", help="smoke only; omit automatic legacy forty")
    parser.add_argument("--configs", nargs="+", choices=tuple(CONFIGS), default=list(CONFIGS))
    parser.add_argument("--slots", nargs="+", type=int, choices=(1, 2, 3), default=[1, 2])
    parser.add_argument("--factorings", nargs="+", type=int, choices=(0, 1), default=[1])
    parser.add_argument("--mappings", nargs="+", choices=("factored", "sequential"), default=["factored"])
    for name in PARAM_DEFAULTS:
        parser.add_argument("--" + name.replace("_", "-"), type=int, choices=(0, 1), default=0)
    parser.add_argument("--workloads", nargs="+", choices=tuple(WORKLOADS), default=list(WORKLOADS))
    parser.add_argument("--stream-groups", type=int, default=64)
    parser.add_argument("--seed", type=int, default=0x60_04_08)
    args = parser.parse_args()
    if args.stream_groups < 64:
        parser.error("healthy and classification streams require at least 64 groups")
    try:
        if args.matrix:
            campaign, selected = load_campaign(args.matrix.resolve())
            include_legacy = not args.no_legacy_baseline
        else:
            campaign = {"schema_version": 2, "name": "command_line"}
            switches = {name: getattr(args, name) for name in PARAM_DEFAULTS}
            selected = [normalize_config({"config": name, "slots": slots, "factoring": factoring,
                                          "mapping": mapping, **switches})
                        for name, slots, factoring, mapping in itertools.product(
                            args.configs, args.slots, args.factorings, args.mappings)]
            include_legacy = False
        executed = {}
        for cfg in (legacy_configs() if include_legacy else []) + selected:
            executed[config_key(cfg)] = cfg
        configs = list(executed.values())
    except (ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    output = args.output.resolve()
    if output.exists():
        parser.error("choose a fresh output directory to preserve evidence")
    output.mkdir(parents=True)
    source_files = sorted((ROOT / "rtl").glob("*.sv")) + [ROOT / "verification/tb_sec60.sv"]
    inventory = source_files + [ROOT / name for name in ("verification/reference.py", "verification/generate_vectors.py",
        "coefficients.json", "generated/sec60_coeffs.vh", "tools/generate_coefficients.py", "tools/simulate.py")]
    source_hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inventory}
    snapshot = output / "source_snapshot"
    for name, expected in source_hashes.items():
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"source changed during immutable snapshot: {name}")
    declared = (snapshot / "rtl/sec60_top.sv").read_text()
    for parameter in ("FETCH_MODE", *TOP_PARAMETERS.values()):
        if not re.search(r"parameter\s+(?:integer\s+)?" + parameter + r"\s*=", declared):
            parser.error(f"top does not implement required parameter {parameter}; no simulation was run")
    if args.matrix:
        shutil.copy2(args.matrix.resolve(), output / "matrix_input.json")
    (output / "executed_configs.json").write_text(json.dumps(configs, indent=2) + "\n")
    (output / "iverilog_version.txt").write_text(subprocess.run(["iverilog", "-V"], text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stdout=subprocess.PIPE, check=True).stdout.strip()
    expected_runs = len(configs) * len(args.workloads)
    receipt = {"schema_version": 2, "status": "RUNNING", "seed": args.seed, "base_commit": commit,
        "python": sys.version, "source_sha256": source_hashes, "source_snapshot": "source_snapshot",
        "campaign": campaign, "selected_configs": selected, "executed_configs": configs,
        "parameter_keys": list(KEY_FIELDS), "workloads": args.workloads, "stream_groups": args.stream_groups,
        "expected_runs": expected_runs, "actual_runs": 0,
        "legacy_baseline_included": all(config_key(cfg) in executed for cfg in legacy_configs()),
        "scope": "Frozen-snapshot RTL functional/cycle validation; no physical timing or fault-rate claim",
        "timestamp_semantics": "snapshot=last physical input handshake; verdict=registered decision edge; DATA availability=valid assertion edge; DATA handshake=consumption edge",
        "runs": []}
    if args.matrix:
        receipt["matrix_sha256"] = hashlib.sha256((output / "matrix_input.json").read_bytes()).hexdigest()
    receipt_path = output / "verification_summary.json"

    def save():
        receipt["actual_runs"] = len(receipt["runs"])
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")

    save()
    vector_manifests = {}
    for mapping in {cfg["mapping"] for cfg in configs}:
        name = "factored" if mapping else "sequential"
        vector_manifests[mapping] = generate(snapshot / "coefficients.json", output / f"vectors_{name}", args.seed, name)
    receipt["vector_manifests"] = {str(mapping): value for mapping, value in vector_manifests.items()}
    all_passed = True
    for cfg in configs:
        run_dir = output / cfg["name"]
        run_dir.mkdir()
        executable = run_dir / "testbench.vvp"
        command = ["iverilog", "-g2012", "-s", "tb_sec60", "-I", str(snapshot / "generated"),
                   f"-Ptb_sec60.FETCH_MODE={cfg['fetch_mode']}"]
        command += [f"-Ptb_sec60.{parameter}={cfg[name]}" for name, parameter in TOP_PARAMETERS.items()]
        command += ["-o", str(executable)] + [str(snapshot / path.relative_to(ROOT)) for path in source_files]
        proc = run(command, run_dir / "compile.log")
        if proc.returncode or re.search(r"parameter .* not found", proc.stdout, re.I):
            receipt["runs"].append({**cfg, "status": "COMPILE_FAILED", "log": str((run_dir / "compile.log").relative_to(output))})
            all_passed = False
            print(proc.stdout[-10000:], file=sys.stderr)
            break
        manifest = vector_manifests[cfg["mapping"]]
        vectors = output / f"vectors_{cfg['mapping_name']}"
        for workload in args.workloads:
            mode, count, stalls = WORKLOADS[workload]
            if workload == "functional":
                count = manifest["count"]
            elif workload.startswith("stream_") or workload.startswith("axis_"):
                count = args.stream_groups
            csv_path, log_path = run_dir / f"{workload}_cycles.csv", run_dir / f"{workload}.log"
            command = ["vvp", str(executable), f"+VECTORS={vectors}", f"+VECTOR_COUNT={manifest['count']}",
                       f"+COUNT={count}", f"+MODE={mode}", f"+RANDOM_STALL={stalls}",
                       f"+SEED={args.seed}", f"+METRICS={csv_path}"]
            proc = run(command, log_path)
            record = {**cfg, "workload": workload, "status": "PASS" if proc.returncode == 0 and "TESTBENCH_PASS" in proc.stdout else "FAILED",
                      "log": str(log_path.relative_to(output)), "cycles": str(csv_path.relative_to(output))}
            if record["status"] == "PASS":
                with csv_path.open() as handle:
                    rows = list(csv.DictReader(handle))
                if len(rows) != count:
                    record.update(status="FAILED", reason=f"expected {count} groups, received {len(rows)}")
                else:
                    record.update(summarize_rows(rows))
                    for marker, field in (("READ_CONFLICTS", "shared_read_conflict_cycles"),
                                          ("RESET_PHASE_TESTS", "reset_phase_tests"),
                                          ("CANDIDATE_RESET_TESTS", "candidate_reset_tests"),
                                          ("CANDIDATE_WAIT_CYCLES", "candidate_wait_cycles")):
                        value = re.search(marker + r"=(\d+)", proc.stdout)
                        if value is None:
                            record.update(status="FAILED", reason=f"missing {marker} telemetry")
                        else:
                            record[field] = int(value.group(1))
                    for row in rows:
                        if any(integer(row[name], name) != cfg[name] for name in ("slots", "mapping", "factoring", *PARAM_DEFAULTS)):
                            record.update(status="FAILED", reason="cycle CSV parameter metadata differs from the compiled configuration")
                            break
                    if record.get("reset_phase_tests") != cfg["share_tree"] + cfg["tree_pipe"]:
                        record.update(status="FAILED", reason="shared-row/tree-register reset coverage is incomplete")
                    if record.get("candidate_reset_tests") != cfg["corr_pipe"]:
                        record.update(status="FAILED", reason="candidate-pending reset coverage is incomplete")
            receipt["runs"].append(record)
            save()
            print(f"{cfg['name']}/{workload}: {record['status']}", flush=True)
            if record["status"] != "PASS":
                all_passed = False
                print(proc.stdout[-12000:], file=sys.stderr)
                break
        if not all_passed:
            break
    snapshot_drift = {name: hashlib.sha256((snapshot / name).read_bytes()).hexdigest()
                      for name, expected in source_hashes.items()
                      if hashlib.sha256((snapshot / name).read_bytes()).hexdigest() != expected}
    live_drift = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                  for name, expected in source_hashes.items()
                  if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected}
    if snapshot_drift:
        receipt["source_snapshot_drift"] = snapshot_drift
        all_passed = False
    if live_drift:
        receipt["live_source_drift_after_snapshot"] = live_drift
    all_passed = all_passed and len(receipt["runs"]) == expected_runs
    receipt["status"] = "PASS" if all_passed else "FAILED"
    save()
    fields = sorted({name for row in receipt["runs"] for name in row})
    with (output / "latency_summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(receipt["runs"])
    raise SystemExit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
