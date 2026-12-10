#!/usr/bin/env python3
"""One reproducible entry point for independent simulation and full-top PPA.

Keeps the source in place and creates only outputs under the experiment run
directory. Each lower-level matrix keeps one small immutable RTL snapshot;
there are no copies of models, datasets, simulators, or repository checkouts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
RUNS = REPO / "30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2"


def hashes():
    paths = sorted(p for p in ROOT.rglob("*") if p.is_file()
                   and (p.suffix in (".sv", ".vh", ".py", ".json", ".sh")
                        or p.name == "core_config.txt")
                   and "__pycache__" not in p.parts)
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("all", "validate", "sim", "synth", "report"),
                        nargs="?", default="all")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--matrix", type=Path, default=ROOT / "campaign.json")
    parser.add_argument("--workers", type=int,
                        help="parallel synthesis ceiling; overrides core_config.txt (maximum 63)")
    parser.add_argument("--mapped-sim", action="store_true",
                        help="also simulate the selected mapped graph (all mode only)")
    args = parser.parse_args()
    if args.workers is not None and not 1 <= args.workers <= 63:
        parser.error("--workers must be between 1 and 63")
    if args.mapped_sim and args.mode != "all":
        parser.error("--mapped-sim requires all mode; use tools/verify_mapped.py for an existing run")
    if args.mode == "report":
        if args.output is None:
            parser.error("report requires --output pointing to an existing combined run")
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/report.py"),
                        "--output", str(args.output.resolve())], check=True)
        return
    stamp = datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%S_%fZ")
    output = args.output.resolve() if args.output else RUNS / stamp
    if output == ROOT or ROOT in output.parents:
        parser.error("output must be outside the RTL source directory")
    if any(char.isspace() for char in str(output)):
        parser.error("output path must not contain whitespace (pinned Yosys/Tcl script limitation)")
    if output.exists():
        parser.error("output already exists; choose a fresh path to preserve evidence")
    available = sorted(os.sched_getaffinity(0))
    if len(available) < 2:
        parser.error("two available logical CPUs are required to reserve one")
    reserved = available[-1]
    used = available[:-1][:63]
    config = ROOT / "core_config.txt"
    configured = config.read_text().split("#", 1)[0].strip() if config.exists() else ""
    try:
        worker_limit = args.workers if args.workers is not None else (
            int(configured) if configured else len(used))
    except ValueError:
        parser.error("core_config.txt must contain one positive integer, or be empty")
    if worker_limit < 1:
        parser.error("worker count must be positive")
    worker_limit = min(worker_limit, len(used), 63)
    # Applies also to simulations and all descendants. Native tools are single
    # threaded; synthesis.py further partitions this set across <=63 workers.
    os.sched_setaffinity(0, used)
    output.mkdir(parents=True)
    manifest = {"status": "RUNNING", "mode": args.mode,
                "started_at_utc": datetime.now(timezone.utc).isoformat(),
                "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                        cwd=REPO, text=True).strip(),
                "source_sha256": hashes(), "reserved_cpu": reserved,
                "allowed_cpus": used, "synthesis_worker_ceiling": worker_limit,
                "wall_time_limit_seconds": None,
                "stages": []}
    manifest_path = output / "run_manifest.json"

    def save():
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    def stage(name, command):
        print(f"[{name}] {output}", flush=True)
        entry = {"name": name, "command": list(map(str, command)),
                 "started_at_utc": datetime.now(timezone.utc).isoformat()}
        manifest["stages"].append(entry)
        save()
        with (output / f"{name}.log").open("w") as log:
            process = subprocess.run(command, cwd=ROOT, stdout=log,
                                     stderr=subprocess.STDOUT, env={**os.environ,
                                     "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
        entry.update(returncode=process.returncode,
                     completed_at_utc=datetime.now(timezone.utc).isoformat())
        save()
        if process.returncode:
            raise RuntimeError(f"{name} failed; inspect {output / (name + '.log')}")

    py = [sys.executable, "-B"]
    try:
        stage("coefficient_audit", py + [str(ROOT / "tools/generate_coefficients.py"), "--check"])
        if args.mode in ("all", "validate"):
            stage("widths", py + [str(ROOT / "verification/bank/run_width_test.py"),
                                  "--output", str(output / "widths")])
            stage("bank", py + [str(ROOT / "verification/bank/run_bank_test.py"),
                                "--output", str(output / "bank")])
            stage("corrector", py + [str(ROOT / "verification/corrector/run.py"),
                                     "--output", str(output / "corrector")])
            stage("corrector_elaboration", py + [str(ROOT / "verification/corrector/audit_elaboration.py"),
                                      "--output", str(output / "corrector_elaboration")])
        if args.mode in ("all", "validate", "sim"):
            stage("simulation", py + [str(ROOT / "tools/simulate.py"),
                                      "--output", str(output / "simulation"),
                                      "--matrix", str(args.matrix.resolve())])
        if args.mode in ("all", "synth"):
            stage("synthesis", py + [str(ROOT / "tools/synthesize.py"),
                                     "--output", str(output / "synthesis"),
                                     "--matrix", str(args.matrix.resolve()), "--workers", str(worker_limit),
                                     "--reserved-cpu", str(reserved)])
        if args.mode == "all":
            stage("report", py + [str(ROOT / "tools/report.py"), "--output", str(output)])
        if args.mapped_sim:
            stage("mapped_validation", py + [str(ROOT / "tools/verify_mapped.py"),
                                            "--run", str(output)])
        if hashes() != manifest["source_sha256"]:
            raise RuntimeError("source changed during run; receipts retained, not marked complete")
        if args.mode == "all" and args.mapped_sim:
            stage("final_report", py + [str(ROOT / "tools/report.py"), "--output", str(output)])
        manifest["status"] = "DONE"
    except Exception as error:
        manifest.update(status="FAILED", error=str(error))
        raise
    finally:
        manifest["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        save()
    print(f"DONE {output}", flush=True)


if __name__ == "__main__":
    main()
