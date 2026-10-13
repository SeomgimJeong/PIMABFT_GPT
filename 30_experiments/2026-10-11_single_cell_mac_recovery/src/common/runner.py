#!/usr/bin/env python3
"""Build and run the explicitly bounded cell/MAC reference experiments."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from zoneinfo import ZoneInfo

from fixtures import cell_fixture, mac_fixture, write_fixture
from settings import worker_settings

COMMON = Path(__file__).resolve().parent
CAMPAIGN = COMMON.parent.parent
REPO = CAMPAIGN.parent.parent
SOURCE = {
    "mac": CAMPAIGN / "src/2026-10-11_02_spatial_mac_planes",
    "cell": CAMPAIGN / "src/2026-10-11_01_single_cell_local_repair",
}
EXP_IDS = {"mac": "EXP-20261011-02_spatial_mac_planes", "cell": "EXP-20261011-01_cell_repair_epochs"}


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save_json(path, value):
    path = Path(path)
    temp = path.with_name(path.name + f".tmp.{os.getpid()}.{threading.get_ident()}")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    os.replace(temp, path)


def git_output(*args):
    return subprocess.check_output(["git", *args], cwd=REPO, text=True).strip()


def directory_bytes(path):
    total = 0
    for root, _, names in os.walk(path):
        for name in names:
            p = Path(root) / name
            try:
                if not p.is_symlink():
                    total += p.stat().st_size
            except FileNotFoundError:
                pass
    return total


def save_final_manifest(path, manifest, root):
    """Record the final size including the manifest's own serialized bytes."""
    path = Path(path)
    other_bytes = directory_bytes(root) - (path.stat().st_size if path.exists() else 0)
    for _ in range(10):
        size = other_bytes + len((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode())
        if manifest.get("retained_bytes") == size:
            break
        manifest["retained_bytes"] = size
    save_json(path, manifest)


class ExecutionError(RuntimeError):
    pass


class Controller:
    def __init__(self):
        self.lock = threading.RLock()
        self.cancel = threading.Event()
        self.processes = set()
        self.reason = None
        self.reason_kind = None
        self.deadline = None
        self.output_root = None
        self.peak_children = 0
        self.last_size_check = 0.0

    def stop(self, reason, kind="FAILED"):
        with self.lock:
            if self.reason is None:
                self.reason, self.reason_kind = str(reason), kind
            self.cancel.set()
            for process in list(self.processes):
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass

    def check_budget(self):
        if self.deadline is not None and time.monotonic() >= self.deadline:
            self.stop("Measured campaign wall-time budget exhausted", "PARTIAL")
        now = time.monotonic()
        with self.lock:
            scan = self.output_root is not None and now - self.last_size_check >= 1.0
            if scan:
                self.last_size_check = now
        if scan and directory_bytes(self.output_root) > 100 * 1024 * 1024:
            self.stop("100 MiB retained-output budget exhausted", "PARTIAL")
        if self.cancel.is_set():
            raise ExecutionError(self.reason or "Execution cancelled")

    def command(self, argv, log, timeout=None, guard=False):
        self.check_budget()
        original = list(map(str, argv))
        actual = ([sys.executable, str(COMMON / "process_guard.py"), "384", "--"] + original) if guard else original
        env = os.environ.copy()
        for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
            env[name] = "1"
        start = time.monotonic()
        record = {"argv": original, "actual_argv": actual, "cwd": str(REPO), "log": str(log)}
        log = Path(log)
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("w") as out:
            out.write("$ " + shlex.join(actual) + "\n")
            out.flush()
            with self.lock:
                self.check_budget()
                process = subprocess.Popen(actual, cwd=REPO, env=env, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
                self.processes.add(process)
                self.peak_children = max(self.peak_children, len(self.processes))
            try:
                while process.poll() is None:
                    if timeout is not None and time.monotonic() - start >= timeout:
                        self.stop(f"Command timeout: {original[0]}", "PARTIAL")
                    try:
                        self.check_budget()
                    except ExecutionError:
                        break
                    self.cancel.wait(0.1)
                if self.cancel.is_set() and process.poll() is None:
                    try:
                        process.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                code = process.wait()
            finally:
                with self.lock:
                    self.processes.discard(process)
        record.update(returncode=code, elapsed_seconds=round(time.monotonic() - start, 6))
        save_json(log.with_suffix(".command.json"), record)
        if code != 0:
            self.stop(f"Command failed with exit {code}; see {log}")
        if self.cancel.is_set():
            raise ExecutionError(self.reason or "Execution cancelled")
        return record


def build(experiment, sanitized, controller):
    compiler = shutil.which("g++")
    if compiler is None:
        raise ExecutionError("g++ is required (C++17)")
    main = SOURCE[experiment] / "main.cpp"
    if not main.is_file():
        raise ExecutionError(f"Missing engine source: {main}")
    source_files = sorted(p for p in SOURCE[experiment].rglob("*") if p.suffix in {".cpp", ".hpp", ".h"})
    hashes = {str(p.relative_to(REPO)): digest(p) for p in source_files}
    version = subprocess.check_output([compiler, "--version"], text=True).splitlines()[0]
    flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror"]
    flags += ["-O1", "-g", "-fsanitize=undefined", "-fno-sanitize-recover=all", "-D_GLIBCXX_ASSERTIONS"] if sanitized else ["-O2", "-g"]
    key = hashlib.sha256(json.dumps([hashes, compiler, version, flags], sort_keys=True).encode()).hexdigest()
    folder = CAMPAIGN / "build" / experiment / key[:20]
    folder.mkdir(parents=True, exist_ok=True)
    binary = folder / "experiment"
    meta_path = folder / "build.json"
    with (folder / "build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if binary.is_file() and meta_path.is_file():
            meta = json.loads(meta_path.read_text())
            if meta.get("binary_sha256") == digest(binary) and meta.get("fingerprint") == key:
                print(f"[{experiment}] reuse {binary.relative_to(CAMPAIGN)}", flush=True)
                return binary, meta
        temp = folder / f"experiment.tmp.{os.getpid()}"
        print(f"[{experiment}] building {'UBSAN' if sanitized else 'release'} C++ engine", flush=True)
        command = controller.command([compiler, *flags, str(main), "-o", str(temp)], folder / "build.log", timeout=180)
        os.replace(temp, binary)
        meta = {"fingerprint": key, "compiler": version, "compiler_path": compiler, "flags": flags,
                "source_hashes": hashes, "binary_sha256": digest(binary), "binary_path": str(binary), "command": command}
        save_json(meta_path, meta)
        return binary, meta


def plan_jobs(experiment, profile, directory):
    jobs, fixtures = [], []
    if profile == "gate":
        return jobs, fixtures
    engine_profile = "smoke" if profile in {"smoke", "validate"} else "pilot"
    if experiment == "mac":
        seeds = [20261012] if engine_profile == "smoke" else range(20261012, 20261017)
        families = ["U"] if engine_profile == "smoke" else ["U", "O", "H"]
        for seed in seeds:
            for family in families:
                name = f"mac_{seed}_{family}"
                fixture = write_fixture(directory, name, mac_fixture(seed, family))
                fixtures.append(fixture)
                jobs.append({"id": name, "profile": engine_profile, "args": ["--fixture", fixture["fixture_path"]]})
    elif engine_profile == "smoke":
        jobs.append({"id": "cell_smoke", "profile": "smoke", "args": []})
    else:
        jobs.append({"id": "cell_deterministic_K64", "profile": "deterministic", "args": []})
        for seed in range(20261011, 20261016):
            for index in range(2):
                name = f"cell_{seed}_{index}"
                fixture = write_fixture(directory, name, cell_fixture(seed, index))
                fixtures.append(fixture)
                jobs.append({"id": name, "profile": "followup", "args": ["--fixture", fixture["fixture_path"], "--locations", fixture["locations_path"]]})
    return jobs, fixtures


def engine_job(experiment, binary, job, folder, controller):
    folder.mkdir(parents=True, exist_ok=False)
    meta = dict(job, status="RUNNING", directory=str(folder), commands=[])
    save_json(folder / "job.json", meta)
    try:
        command = [str(binary), "--profile", job["profile"], "--out", str(folder), *job["args"]]
        meta["commands"].append(controller.command(command, folder / "engine.log", guard=True))
        validate = [sys.executable, str(COMMON / "validate.py"), "--experiment", experiment, "--run-dir", str(folder)]
        meta["commands"].append(controller.command(validate, folder / "independent_validation.log", guard=True))
        validation_path = folder / "independent_validation.json"
        if not validation_path.is_file():
            raise ExecutionError(f"Validator did not produce {validation_path}")
        if json.loads(validation_path.read_text()).get("status") != "PASS":
            raise ExecutionError(f"Independent validation did not pass: {validation_path}")
        meta["status"] = "DONE"
    except Exception as error:
        meta.update(status="FAILED", error=str(error))
        controller.stop(error)
        raise
    finally:
        meta["commands"] = [json.loads(path.read_text()) for path in
                            (folder / "engine.command.json", folder / "independent_validation.command.json") if path.is_file()]
        save_json(folder / "job.json", meta)
    return meta


def summarize(root, manifest, completed):
    """An index/summary only; per-case CSVs remain once in their shard folders."""
    import csv
    totals = Counter()
    groups = Counter()
    policies = {}
    engine_metrics = {}
    for job in completed:
        folder = Path(job["directory"])
        metrics = folder / "metrics.json"
        if metrics.is_file():
            engine_metrics[job["id"]] = json.loads(metrics.read_text())
        path = folder / "results.csv"
        if path.is_file():
            with path.open(newline="") as source:
                for row in csv.DictReader(source):
                    outcome = row.get("status", row.get("outcome", "unspecified"))
                    domain = row.get("domain", "supported" if row.get("certified") == "1" else "control")
                    method = row.get("method", "")
                    if row.get("epoch"):
                        method += "_E" + row["epoch"]
                    candidate = row.get("candidate", "cell")
                    key = (job["id"], job["profile"], candidate, domain, method, row.get("scenario", ""), outcome)
                    groups[key] += 1
                    totals[outcome] += 1
                    policy_key = (candidate, domain, method)
                    counts = policies.setdefault(policy_key, Counter())
                    counts["case_records"] += 1
                    counts["wrong_publication_records"] += int(row.get("wrong_publication", row.get("accepted_wrong", "0")))
                    counts["storage_rewrites"] += int(row.get("storage_writes", row.get("writes", "0")))
                    counts["damaged_storage_records"] += int(row.get("storage_damaged", "0"))
                    if "retry_completed" in row:
                        counts["completed_recovery_records"] += int(row["retry_completed"])
                    else:
                        counts["completed_recovery_records"] += int(outcome != "DUE" and (int(row.get("retries", "0")) > 0 or int(row.get("selective_recovery", "0")) > 0))
    with (root / "results.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["shard", "profile", "candidate", "domain", "method", "scenario", "outcome", "case_records"])
        for key, count in sorted(groups.items()):
            writer.writerow([*key, count])
    policy_columns = ["case_records", "wrong_publication_records", "storage_rewrites", "damaged_storage_records", "completed_recovery_records"]
    with (root / "summary_by_policy.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["candidate", "domain", "method", *policy_columns])
        for key, counts in sorted(policies.items()):
            writer.writerow([*key, *(counts[column] for column in policy_columns)])
    summary = {"status": manifest["status"], "experiment": manifest["experiment"], "profile": manifest["profile"],
               "planned_jobs": manifest["planned_jobs"], "completed_jobs": len(completed),
               "case_records_by_outcome": dict(totals), "engine_metrics_by_shard": engine_metrics,
               "case_csv_storage": "Detailed results.csv exists once per completed shard; root results.csv is a summary index.",
               "gate_counts_included_in_summary": True, "paired_method_rows_are_not_independent_trials": True}
    save_json(root / "metrics.json", summary)
    rows = [f"# {EXP_IDS[manifest['experiment']]} — {manifest['profile']}", "",
            f"Run status: **{manifest['status']}**. Completed jobs: {len(completed)}/{manifest['planned_jobs']}.", "",
            "The gate is counted as a separate job. Only independently validated DONE shards enter the summary; failed/partial shards remain available separately.", "",
            "| Recorded outcome | Case records |", "|---|---:|"]
    rows += [f"| {outcome} | {count} |" for outcome, count in sorted(totals.items())]
    rows += ["", "| Candidate | Scope | Method | Records | Wrong publication | Storage rewrites | Completed recovery records |",
             "|---|---|---|---:|---:|---:|---:|"]
    rows += [f"| {key[0]} | {key[1]} | {key[2]} | {counts['case_records']} | {counts['wrong_publication_records']} | {counts['storage_rewrites']} | {counts['completed_recovery_records']} |"
             for key, counts in sorted(policies.items())]
    rows += ["", "These are recorded policy outcomes, including paired comparator rows and explicitly labeled negative controls. They are not independent physical error-rate samples.", "",
             "Detailed per-case results and witnesses: `gate/` and `shards/`. Source/binary hashes, configuration, commands and validation receipts are retained; source files and executables are not copied per run.", "",
             "Exact integer T=0 software evidence only. Native FP8 matching, empirical thresholds, task quality, hardware dispatch and physical latency/area/energy remain unvalidated."]
    if manifest.get("error"):
        rows += ["", "Stopped reason: " + manifest["error"]]
    (root / "analysis.md").write_text("\n".join(rows) + "\n")


def execute(experiment, profile, binary, build_meta, args, controller):
    base = CAMPAIGN / "runs" / EXP_IDS[experiment]
    base.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%dT%H%M%S_%f%z")
    root = base / f"{profile}_{stamp}"
    root.mkdir(exist_ok=False)
    if experiment == "mac":
        output = root / "2026-10-12_native_contract_pilot"
        output.mkdir()
    else:
        output = root
    jobs, fixtures = plan_jobs(experiment, profile, output / "fixtures")
    workers = worker_settings(args.core_config, args.workers, max(1, len(jobs)))
    source_hashes = {str(p.relative_to(REPO)): digest(p) for p in sorted((CAMPAIGN / "src").rglob("*"))
                     if p.is_file() and "__pycache__" not in p.parts}
    now = datetime.now(ZoneInfo("Asia/Seoul")).isoformat()
    manifest = {"status": "RUNNING", "experiment": experiment, "exp_id": EXP_IDS[experiment], "profile": profile,
                "started_at": now, "source_commit": git_output("rev-parse", "HEAD"),
                "git_status": git_output("status", "--porcelain=v1"), "source_hashes": source_hashes,
                "build": build_meta, "workers": workers, "planned_jobs": 1 + len(jobs),
                "campaign_wall_time_limit_seconds": args.timeout_seconds, "per_child_address_space_limit_MiB": 384,
                "retained_output_limit_MiB": 100, "output_directory": str(output),
                "environment": {"python": sys.version, "platform": platform.platform(), "cpu_affinity": workers["available_logical_cpus"]},
                "invocation": sys.argv, "execution_scope": "Bounded exact integer gate/pilot; no deferred FP/GPU or older K64 MAC expansion."}
    save_json(root / "manifest.json", manifest)
    save_json(output / "config.json", {"experiment_config": json.loads((SOURCE[experiment] / "config.json").read_text()),
                                      "selected_profile": profile, "workers": workers, "jobs": jobs,
                                      "time_budget_seconds": args.timeout_seconds})
    save_json(output / "seed_fixtures.json", fixtures)
    (root / "README.md").write_text(f"# {EXP_IDS[experiment]} run\n\nProfile: `{profile}`.\n\nResults: [{output.name + '/' if output != root else ''}analysis.md]({('2026-10-12_native_contract_pilot/' if output != root else '')}analysis.md).\n\nConsult `manifest.json` for completion status, code/compiler hashes, original invocation and budget.\n")
    controller.deadline = time.monotonic() + args.timeout_seconds
    controller.output_root = root
    controller.peak_children = 0
    controller.last_size_check = 0.0
    started = time.monotonic()
    completed = []
    print(f"[{experiment}] {profile}: {root}; up to {workers['actual_worker_limit']} workers", flush=True)
    try:
        gate = {"id": "gate", "profile": "gate", "args": []}
        completed.append(engine_job(experiment, binary, gate, output / "gate", controller))
        if jobs:
            shards = output / "shards"
            shards.mkdir()
            with ThreadPoolExecutor(max_workers=workers["actual_worker_limit"]) as pool:
                futures = {pool.submit(engine_job, experiment, binary, job, shards / f"{i:04d}_{job['id']}", controller): job
                           for i, job in enumerate(jobs)}
                for future in as_completed(futures):
                    try:
                        completed.append(future.result())
                        print(f"[{experiment}] completed {len(completed)}/{1 + len(jobs)} jobs", flush=True)
                    except Exception as error:
                        controller.stop(error)
                        for pending in futures:
                            pending.cancel()
            if controller.cancel.is_set():
                raise ExecutionError(controller.reason)
        controller.check_budget()
        manifest["status"] = "DONE"
    except Exception as error:
        manifest.update(status=controller.reason_kind or "FAILED", error=str(error))
    finally:
        manifest.update(finished_at=datetime.now(ZoneInfo("Asia/Seoul")).isoformat(),
                        campaign_elapsed_seconds=round(time.monotonic() - started, 6),
                        completed_jobs=len(completed), peak_child_processes=controller.peak_children)
        completed.sort(key=lambda job: job["id"])
        summarize(output, manifest, completed)
        parallel = {"workers": workers, "planned_jobs": 1 + len(jobs), "completed_jobs": completed,
                    "peak_child_processes": controller.peak_children, "status": manifest["status"]}
        save_json(output / "parallel.json", parallel)
        save_final_manifest(root / "manifest.json", manifest, root)
        if manifest["status"] == "DONE" and manifest["retained_bytes"] > 100 * 1024 * 1024:
            manifest.update(status="PARTIAL", error="Final retained artifacts exceeded the 100 MiB budget")
            summarize(output, manifest, completed)
            parallel["status"] = manifest["status"]
            save_json(output / "parallel.json", parallel)
            save_final_manifest(root / "manifest.json", manifest, root)
        controller.deadline = None
        controller.output_root = None
    print(f"[{experiment}] {manifest['status']}: {root}", flush=True)
    if manifest["status"] != "DONE":
        raise ExecutionError(manifest.get("error", "Incomplete run"))
    return root


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", nargs="?", choices=["gate", "smoke", "validate", "pilot"], default="pilot",
                   help="default pilot: mandatory gates, then bounded declared matrices; full/K64 MAC expansion is not enabled")
    p.add_argument("--experiment", choices=["all", "mac", "cell"], default="all")
    p.add_argument("--workers", type=int, help="reduce concurrency; global core_config and proposal cap of4 still apply")
    p.add_argument("--core-config", type=Path, default=CAMPAIGN.parent / "core_config.txt")
    p.add_argument("--timeout-seconds", type=float, default=600, help="per-experiment measured campaign budget, at most600; builds excluded")
    p.add_argument("--build-only", action="store_true", help="compile/cache engines without creating experiment runs")
    return p


def main():
    args = parser().parse_args()
    try:
        worker_settings(args.core_config, args.workers)
        if not 0 < args.timeout_seconds <= 600:
            raise ValueError("--timeout-seconds must be positive and at most600")
    except ValueError as error:
        parser().error(str(error))
    if not (COMMON / "validate.py").is_file() and not args.build_only:
        raise SystemExit("Independent validator is missing; no experiment will run")
    controller = Controller()
    def interrupted(signum, frame):
        controller.stop(f"Signal {signal.Signals(signum).name}", "STOPPED")
    signal.signal(signal.SIGINT, interrupted)
    signal.signal(signal.SIGTERM, interrupted)
    experiments = ["mac", "cell"] if args.experiment == "all" else [args.experiment]
    try:
        for experiment in experiments:
            binary, meta = build(experiment, args.profile == "validate", controller)
            if not args.build_only:
                execute(experiment, args.profile, binary, meta, args, controller)
    except Exception as error:
        controller.stop(error)
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
