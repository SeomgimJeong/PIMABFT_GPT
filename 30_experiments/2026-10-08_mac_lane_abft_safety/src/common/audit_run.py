#!/usr/bin/env python3
"""Audit immutable source hashes and optionally repeat a run's raw experiment."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--report", default="reproducibility.json",
                        help="audit JSON filename; use a new name to preserve earlier audit history")
    args = parser.parse_args()
    out = args.run.resolve()
    manifest = json.loads((out / "manifest.json").read_text())
    if manifest["status"] != "DONE":
        raise ValueError("only completed runs can be audited")
    for relative, expected in manifest["source_sha256"].items():
        if digest(out / "source_snapshot" / relative) != expected:
            raise AssertionError(f"source hash mismatch: {relative}")
    report = {"status": "PASS", "source_hashes_verified": len(manifest["source_sha256"]),
              "replay": "not_requested"}
    original_out = Path(manifest["output_directory"])
    report["original_run_directory"] = str(original_out)
    report["current_run_directory"] = str(out)
    if args.replay:
        recorded = next(item["argv"] for item in manifest["commands"] if item["log"] == "experiment.log")
        with tempfile.TemporaryDirectory(prefix="audit_replay_", dir=out) as temporary:
            command = list(recorded)
            # Keep historical provenance intact while resolving relocated binaries.
            # A parallel invocation also references its snapshotted Python dispatcher.
            for index, argument in enumerate(command):
                try:
                    relative = Path(argument).relative_to(original_out)
                except ValueError:
                    continue
                command[index] = str(out / relative)
            # Override only the output path; all explicit input dimensions stay identical.
            position = command.index("--out") + 1
            command[position] = temporary
            started = time.perf_counter()
            proc = subprocess.run(command, text=True, capture_output=True, check=False)
            if proc.returncode:
                raise RuntimeError(f"replay failed: {proc.stdout}\n{proc.stderr}")
            filenames = ["results.csv"]
            for name in ("fault_cases.csv", "fixtures.jsonl", "injection_trace.csv",
                         "position_results.csv", "counterexamples.jsonl"):
                if (out / name).exists():
                    filenames.append(name)
            hashes = {}
            for name in filenames:
                expected = digest(out / name)
                if digest(Path(temporary) / name) != expected:
                    raise AssertionError(f"repeat-run data differ: {name}")
                hashes[name] = expected
            report.update(replay="PASS", original_replay_argv=recorded,
                          replay_argv=command,
                          replay_output="fresh temporary directory; removed after comparison",
                          replay_wall_seconds=time.perf_counter()-started,
                          identical_output_sha256=hashes)
    report_file = Path(args.report)
    if report_file.is_absolute() or len(report_file.parts) != 1:
        parser.error("--report must be a filename within the run directory")
    (out / report_file).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
