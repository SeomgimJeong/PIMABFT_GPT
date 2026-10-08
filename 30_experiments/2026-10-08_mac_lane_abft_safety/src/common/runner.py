#!/usr/bin/env python3
"""Build, validate, execute, and save an isolated reproducible experiment run."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shlex
import shutil
import subprocess
import sys
import time
from zoneinfo import ZoneInfo
from parallel import resolve_workers

KST = ZoneInfo("Asia/Seoul")


def capture(command, cwd):
    proc = subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False)
    return proc.stdout.strip() if proc.returncode == 0 else "unavailable"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--experiment", choices=("lane", "decoder"), required=True)
    parser.add_argument("--profile", choices=("validate", "smoke", "pilot", "full"), default="smoke")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--core-config", type=Path,
                        help="override the shared 30_experiments/core_config.txt path")
    args, overrides = parser.parse_known_args()
    if overrides and overrides[0] == "--":
        overrides = overrides[1:]
    if any(x == "--out" or x.startswith("--out=") or x == "--self-test" for x in overrides):
        parser.error("--out belongs to the wrapper; --self-test is already run automatically")
    if args.experiment == "lane":
        for i, option in enumerate(overrides):
            if option == "--fixtures" or option.startswith("--fixtures="):
                try:
                    count = int(option.split("=", 1)[1] if "=" in option else overrides[i + 1])
                except (ValueError, IndexError):
                    parser.error("--fixtures requires a positive integer")
                if count < 1:
                    parser.error("the wrapper requires positive --fixtures for independent MAC replay")
    source = args.source.resolve()
    common = source.parent / "common"
    experiments = source.parent.parent
    core_config = args.core_config.resolve() if args.core_config else experiments.parent / "core_config.txt"
    try:
        parallel_config = resolve_workers(core_config)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Core config: {core_config}; mode={parallel_config['mode']}; "
          f"workers={parallel_config['requested_workers']}; "
          f"available logical CPUs={parallel_config['available_logical_cpus']}", flush=True)
    root_name = capture(["git", "rev-parse", "--show-toplevel"], experiments)
    repo = Path(root_name) if root_name != "unavailable" else experiments
    exp_id = "EXP-20261008-01" if args.experiment == "lane" else "EXP-20261008-02"
    suffix = "mac_lane_propagation" if args.experiment == "lane" else "decoder_safety"
    stamp = dt.datetime.now(KST).strftime("%Y%m%dT%H%M%S_%f%z")
    out = args.out.resolve() if args.out else experiments / "runs" / (exp_id + "_" + suffix) / (args.profile + "_" + stamp)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        out.mkdir()
    except FileExistsError:
        parser.error(f"output directory already exists; choose a new path: {out}")
    print(f"Run directory: {out}", flush=True)
    (out / "build").mkdir()
    start_time = dt.datetime.now(KST).isoformat()
    manifest = {
        "experiment_id": exp_id, "profile": args.profile,
        "started_at": start_time, "timezone": "Asia/Seoul", "status": "RUNNING",
        "source_directory": str(source), "output_directory": str(out),
        "git_commit": capture(["git", "rev-parse", "HEAD"], repo),
        "git_status": capture(["git", "--no-optional-locks", "status", "--short"], repo),
        "python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count(),
        "compiler": capture([os.environ.get("CXX", "g++"), "--version"], repo),
        "execution_scope": "CPU exact-integer/prime-field model; no FP, RTL or DRAM timing",
        "commands": [], "source_sha256": {},
        "parallel_config": parallel_config,
    }
    # Save all source, including uncommitted work: HEAD alone cannot reproduce it.
    snapshot = out / "source_snapshot"
    snapshot.mkdir()
    (snapshot / "core_config.txt").write_text(parallel_config["config_text"])
    for directory in (common, source):
        shutil.copytree(directory, snapshot / directory.name,
                        ignore=shutil.ignore_patterns("build", "__pycache__", "*.pyc"))
    for file in sorted(snapshot.rglob("*")):
        if file.is_file():
            manifest["source_sha256"][str(file.relative_to(snapshot))] = hashlib.sha256(file.read_bytes()).hexdigest()
    execution_common = snapshot / common.name
    execution_source = snapshot / source.name
    compiler = os.environ.get("CXX", "g++")
    flags = ["-std=c++17", "-O2", "-g", "-Wall", "-Wextra", "-Werror"]
    if args.profile == "validate":
        flags = ["-std=c++17", "-O1", "-g", "-Wall", "-Wextra", "-Werror",
                 "-fsanitize=undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer"]
    manifest["compiler_flags"] = flags
    exe = out / "build" / "experiment"
    probe = out / "build" / "probe"

    def save_manifest():
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    def run(command, log_name):
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        started = time.perf_counter()
        entry = {"argv": [str(x) for x in command], "shell_command": shlex.join(map(str, command)),
                 "log": log_name}
        manifest["commands"].append(entry)
        save_manifest()
        print(f"[{log_name}] {entry['shell_command']}", flush=True)
        with (out / log_name).open("w") as log:
            environment = os.environ.copy()
            for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
                environment[name] = "1"
            proc = subprocess.run(command, cwd=repo, stdout=log, stderr=subprocess.STDOUT,
                                  env=environment, check=False)
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        entry.update(returncode=proc.returncode, wall_seconds=time.perf_counter()-started,
                     user_seconds=after.ru_utime-before.ru_utime,
                     system_seconds=after.ru_stime-before.ru_stime)
        # RUSAGE_CHILDREN maxrss is cumulative maximum, not this command's private peak.
        entry["children_maxrss_kib_cumulative"] = after.ru_maxrss
        save_manifest()
        print(f"  exit={proc.returncode}, wall={entry['wall_seconds']:.3f}s", flush=True)
        if proc.returncode:
            print((out / log_name).read_text()[-8000:], file=sys.stderr)
            raise RuntimeError(f"command failed: {log_name}")

    try:
        run([compiler, *flags, "-I", str(execution_common), str(execution_source / "main.cpp"), "-o", str(exe)], "build.log")
        run([compiler, *flags, "-I", str(execution_common), str(execution_common / "probe.cpp"), "-o", str(probe)], "probe_build.log")
        run([str(exe), "--self-test"], "self_test.log")
        run([sys.executable, str(execution_common / "validate.py"), "--probe", str(probe), "--out", str(out)], "reference_validation.log")
        seeds = "20261008,20261009,20261010,20261011,20261012"
        if args.experiment == "lane":
            tiles = {"validate": 1, "smoke": 10, "pilot": 10, "full": 100}[args.profile]
            command = [str(exe), "--out", str(out), "--tiles", str(tiles),
                       "--seeds", "20261008" if args.profile in ("validate", "smoke") else seeds,
                       "--transients", "3" if args.profile == "validate" else "10", "--fixtures", "64"]
        else:
            events = {"validate": 64, "smoke": 256, "pilot": 1000, "full": 1000000}[args.profile]
            command = [str(exe), "--out", str(out), "--events", str(events),
                       "--seeds", "20261008" if args.profile in ("validate", "smoke") else "20261008,20261009,20261010",
                       "--exhaustive"]
        command += overrides
        manifest["engine_arguments"] = command[1:]
        engine_options = command[3:]  # Remove binary and the wrapper's --out path.
        run([sys.executable, str(execution_common / "parallel.py"), "--binary", str(exe),
             "--experiment", args.experiment, "--workers", str(parallel_config["requested_workers"]),
             "--out", str(out), "--", *engine_options], "experiment.log")
        manifest["parallel_execution"] = json.loads((out / "parallel.json").read_text())
        if args.experiment == "lane":
            run([sys.executable, str(execution_common / "validate.py"), "--probe", str(probe), "--out", str(out),
                 "--mac-fixtures", str(out / "fixtures.jsonl")], "mac_reference_validation.log")
        if (execution_common / "summarize.py").exists():
            run([sys.executable, str(execution_common / "summarize.py"), "--experiment", args.experiment,
                 "--out", str(out)], "analysis.log")
        manifest["status"] = "DONE"
    except BaseException as error:
        manifest["status"] = "FAILED"
        manifest["error"] = str(error)
        raise
    finally:
        manifest["finished_at"] = dt.datetime.now(KST).isoformat()
        save_manifest()
        invocations = "\n".join("- `" + x["shell_command"] + "`" for x in manifest["commands"])
        (out / "README.md").write_text(
            f"# {exp_id} — {args.profile}\n\n"
            f"Status: **{manifest['status']}**. Started: {start_time}.\n\n"
            f"This directory is one executed {args.profile} run, not a claim that every queued campaign is complete.\n\n"
            "See `manifest.json` for environment, command timings, source hashes, and exact arguments; "
            "`source_snapshot/` preserves the executed implementation. Codewords use syndrome Cy-z and "
            "unique full-codeword one-symbol correction. DUE means a retry request; no retry is implemented.\n\n"
            "`config.json` is the engine's actual configuration. `results.csv` contains complete denominators. "
            "Read `analysis.md` for metric definitions and scope limits. All source snapshots/builds stay local; "
            "Git publication is a separate action.\n\n## Commands\n\n" + invocations + "\n")
    print(f"Completed: {out}", flush=True)


if __name__ == "__main__":
    main()
