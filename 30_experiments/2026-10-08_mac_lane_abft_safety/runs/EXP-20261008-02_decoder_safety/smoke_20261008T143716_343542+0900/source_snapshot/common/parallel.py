#!/usr/bin/env python3
"""Run disjoint C++ configuration/seed jobs and merge deterministic evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import csv
import heapq
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import threading
import time

FAMILIES = ("uniform_signed", "one_hot_x", "high_same_sign")
FIELDS = {"integer": 0, "exact": 0, "0": 0, "gf257": 257, "257": 257,
          "gf65521": 65521, "65521": 65521, "gf61": 2305843009213693951,
          "2305843009213693951": 2305843009213693951}


def resolve_workers(path):
    available = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    content = path.read_text() if path.exists() else ""
    values = [line.split("#", 1)[0].strip() for line in content.splitlines()]
    values = [value for value in values if value]
    if values and (len(values) != 1 or not re.fullmatch(r"[1-9][0-9]*", values[0])):
        raise ValueError(f"{path}: enter one positive integer, or leave the file empty for auto")
    workers = int(values[0]) if values else max(1, available - 1)
    return {"config_file": str(path), "config_text": content, "available_logical_cpus": available,
            "requested_workers": workers, "mode": "configured" if values else "auto"}


def integer_list(text):
    if not re.fullmatch(r"[0-9]+(,[0-9]+)*", text):
        raise argparse.ArgumentTypeError("expected a comma-separated list of nonnegative integers")
    values = [int(value) for value in text.split(",")]
    if len(values) != len(set(values)):
        raise argparse.ArgumentTypeError("list entries must be distinct")
    return values


def engine_options(experiment, arguments):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--seeds", type=integer_list, default=[20261008, 20261009, 20261010] if experiment == "decoder"
                        else [20261008, 20261009, 20261010, 20261011, 20261012])
    if experiment == "decoder":
        parser.add_argument("--events", type=int, default=1000)
        parser.add_argument("--groups", type=integer_list, default=[4, 8, 16, 32])
        parser.add_argument("--rs", type=integer_list, default=[2, 3])
        parser.add_argument("--fields", default="integer,257,65521,gf61")
        parser.add_argument("--exhaustive", action="store_true")
    else:
        parser.add_argument("--tiles", type=int, default=10)
        parser.add_argument("--transients", type=int, default=10)
        parser.add_argument("--fixtures", type=int, default=0)
        parser.add_argument("--trace-limit", type=int, default=256)
        parser.add_argument("--families", type=integer_list, default=[0, 1, 2])
    options = parser.parse_args(arguments)
    if any(seed > 2**64 - 1 for seed in options.seeds):
        parser.error("seed must fit uint64")
    if experiment == "decoder":
        try:
            options.fields = [FIELDS[value] for value in options.fields.split(",")]
        except KeyError:
            parser.error("unsupported field")
        if len(set(options.fields)) != len(options.fields):
            parser.error("duplicate field")
        if not 1 <= options.events <= 100000000:
            parser.error("events must be in 1..100000000")
        if any(group not in (4, 8, 16, 32) for group in options.groups):
            parser.error("groups must be 4,8,16,32")
        if any(r not in (2, 3) for r in options.rs):
            parser.error("rs must be 2,3")
    else:
        if not 1 <= options.tiles <= 1000000:
            parser.error("tiles must be in 1..1000000")
        if any(not 0 <= getattr(options, name) <= 1000000 for name in ("transients", "fixtures", "trace_limit")):
            parser.error("transients, fixtures and trace-limit must be in 0..1000000")
        if any(family not in (0, 1, 2) for family in options.families):
            parser.error("families must be 0,1,2")
    return options


def make_jobs(experiment, options):
    jobs = []
    if experiment == "lane":
        for seed in options.seeds:
            for family in options.families:
                jobs.append(["--seeds", str(seed), "--families", str(family), "--tiles", str(options.tiles),
                             "--transients", str(options.transients), "--fixtures", str(max(64, options.fixtures)),
                             "--trace-limit", str(max(256, options.trace_limit))])
    else:
        for field in options.fields:
            for group in options.groups:
                for r in options.rs:
                    for index, seed in enumerate(options.seeds):
                        command = ["--fields", str(field), "--groups", str(group), "--rs", str(r),
                                   "--seeds", str(seed), "--events", str(options.events)]
                        if index:
                            command += ["--skip-constructed"]
                        jobs.append(command)
        if options.exhaustive:
            jobs.append(["--skip-constructed", "--skip-sampled", "--exhaustive"])
    return jobs


def serial_arguments(experiment, options):
    command = ["--seeds", ",".join(map(str, options.seeds))]
    if experiment == "lane":
        for name in ("tiles", "transients", "fixtures", "trace_limit"):
            command += ["--" + name.replace("_", "-"), str(getattr(options, name))]
        command += ["--families", ",".join(map(str, options.families))]
    else:
        command += ["--events", str(options.events)]
        for name in ("groups", "rs", "fields"):
            command += ["--" + name, ",".join(map(str, getattr(options, name)))]
        if options.exhaustive:
            command += ["--exhaustive"]
    return command


def csv_key(experiment, line):
    row = next(csv.reader([line]))
    if experiment == "lane":
        return int(row[0]), row[1], row[2], int(row[3]), int(row[4]), row[5], row[6]
    return row[0], row[1], int(row[2]), int(row[3]), int(row[4]), row[5], row[6], row[7], int(row[9])


def merge_csv(experiment, parts, out, filename, sorted_rows=True):
    with ExitStack() as stack:
        streams = [stack.enter_context((part / filename).open()) for part in parts]
        headers = [stream.readline() for stream in streams]
        if len(set(headers)) != 1:
            raise ValueError(f"inconsistent shard CSV headers: {filename}")
        destination = stack.enter_context((out / filename).open("x"))
        destination.write(headers[0])
        rows = heapq.merge(*streams, key=lambda line: csv_key(experiment, line)) if sorted_rows else (
            line for stream in streams for line in stream)
        previous = None
        for line in rows:
            if sorted_rows:
                key = csv_key(experiment, line)
                if key == previous:
                    raise ValueError(f"overlapping simulation jobs: {filename}: {key}")
                previous = key
            destination.write(line)


def merge_lane_samples(parts, out, options):
    seen, fixtures = set(), 0
    with (out / "fixtures.jsonl").open("x") as destination:
        for part in parts:
            for line in (part / "fixtures.jsonl").read_text().splitlines(keepends=True):
                row = json.loads(line)
                key = row["family"], row["lanes"], row["mode"]
                if key not in seen and fixtures < options.fixtures:
                    seen.add(key)
                    destination.write(line)
                    fixtures += 1
    seen, traces = set(), 0
    with (out / "injection_trace.csv").open("x") as destination:
        for index, part in enumerate(parts):
            with (part / "injection_trace.csv").open() as stream:
                header = stream.readline()
                if index == 0:
                    destination.write(header)
                for line in stream:
                    row = next(csv.reader([line]))
                    key = row[1], row[3], row[5], row[10]
                    if key not in seen and traces < options.trace_limit:
                        seen.add(key)
                        destination.write(line)
                        traces += 1
    return fixtures, traces


def merge_decoder_samples(parts, out):
    counts = {}
    with (out / "counterexamples.jsonl").open("x") as destination:
        # Original engine emits all constructed examples before any sampled examples.
        for scope in ("constructed_raw_and_field", "sampled_raw_and_field"):
            for part in parts:
                for line in (part / "counterexamples.jsonl").read_text().splitlines(keepends=True):
                    row = json.loads(line)
                    if row["scope"] != scope:
                        continue
                    key = row["field"], row["g"], row["r"], row["fault_class"]
                    count = counts.get(key, 0)
                    if count < 2:
                        destination.write(line)
                        counts[key] = count + 1


def execute(binary, experiment, workers, out, arguments):
    options = engine_options(experiment, arguments)
    jobs = make_jobs(experiment, options) if workers > 1 else [serial_arguments(experiment, options)]
    used = min(workers, len(jobs))
    report = {"status": "RUNNING", "requested_workers": workers, "effective_workers": used,
              "job_count": len(jobs), "peak_active_jobs": 0, "jobs": [], "partition": "seed/family" if experiment == "lane"
              else "field/group/r/seed; constructed once/config; exhaustive once/run"}
    report_path = out / "parallel.json"
    stopped = threading.Event()
    active, lock = set(), threading.RLock()

    def stop():
        stopped.set()
        with lock:
            for process in active:
                if process.poll() is None:
                    process.terminate()

    def interrupted(signum, frame):
        stop()
        raise KeyboardInterrupt(f"received signal {signum}")

    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGINT, signal.SIGTERM)}
    parts = []
    for index, command in enumerate(jobs):
        part = out / "shards" / f"{index:04d}" if workers > 1 else out
        if workers > 1:
            part.mkdir(parents=True)
        parts.append(part)
        report["jobs"].append({"index": index, "directory": str(part), "status": "PENDING",
                               "argv": [str(binary), "--out", str(part), *command]})

    def save():
        with lock:
            report_path.write_text(json.dumps(report, indent=2) + "\n")

    def run_job(job):
        if stopped.is_set():
            return
        started = time.perf_counter()
        log_path = Path(job["directory"]) / "engine.log"
        with log_path.open("w") as log:
            with lock:
                if stopped.is_set():
                    return
                process = subprocess.Popen(job["argv"], stdout=log, stderr=subprocess.STDOUT)
                active.add(process)
                job["status"] = "RUNNING"
                report["peak_active_jobs"] = max(report["peak_active_jobs"], len(active))
            code = process.wait()
            with lock:
                active.discard(process)
        with lock:
            job.update(returncode=code, wall_seconds=time.perf_counter()-started,
                       status="DONE" if code == 0 else "FAILED")
        if code:
            stop()
            raise RuntimeError(f"job {job['index']} failed ({code}): {log_path}\n{log_path.read_text()[-4000:]}")
        return job["index"]

    started = time.perf_counter()
    print(f"Simulation workers: {used}/{workers}; disjoint jobs: {len(jobs)}", flush=True)
    save()
    try:
        with ThreadPoolExecutor(max_workers=used) as pool:
            futures = []
            try:
                for job in report["jobs"]:
                    futures.append(pool.submit(run_job, job))
                completed = 0
                for future in as_completed(futures):
                    future.result()
                    completed += 1
                    save()
                    print(f"Jobs completed: {completed}/{len(jobs)}", flush=True)
            except BaseException:
                stop()
                for future in futures:
                    future.cancel()
                raise
        if workers > 1:
            merge_csv(experiment, parts, out, "results.csv")
            configs = [json.loads((part / "config.json").read_text()) for part in parts]
            config = configs[0].copy()
            config["seeds"] = options.seeds
            if experiment == "lane":
                merge_csv(experiment, parts, out, "fault_cases.csv", sorted_rows=False)
                fixtures, traces = merge_lane_samples(parts, out, options)
                for key in ("total_tiles", "physical_fault_cases"):
                    config[key] = sum(item[key] for item in configs)
                config.update(families=[FAMILIES[family] for family in options.families], fixture_count=fixtures,
                              trace_events_written=traces, trace_event_limit=options.trace_limit)
            else:
                merge_csv(experiment, parts, out, "position_results.csv")
                merge_decoder_samples(parts, out)
                config.update(groups=options.groups, field_moduli=options.fields, checksum_rows=options.rs,
                              exhaustive_g4_gf257_up_to_two=options.exhaustive)
            config.update(elapsed_seconds=time.perf_counter()-started, parallel_workers=used)
            (out / "config.json").write_text(json.dumps(config, indent=2) + "\n")
        report["status"] = "DONE"
    except BaseException as error:
        stop()
        report.update(status="FAILED", error=str(error))
        raise
    finally:
        report["wall_seconds"] = time.perf_counter()-started
        save()
        for sig, handler in handlers.items():
            signal.signal(sig, handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--experiment", choices=("lane", "decoder"), required=True)
    parser.add_argument("--workers", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args, arguments = parser.parse_known_args()
    if arguments and arguments[0] == "--":
        arguments = arguments[1:]
    if args.workers < 1:
        parser.error("workers must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    execute(args.binary.resolve(), args.experiment, args.workers, args.out.resolve(), arguments)


if __name__ == "__main__":
    main()
