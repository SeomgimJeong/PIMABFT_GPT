#!/usr/bin/env python3
"""Validate saved actual INT8 W/X and exact raw integer outputs without a model."""
from __future__ import print_function

import argparse
from datetime import datetime, timezone
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import sys
import tempfile
import time
import traceback

from validation_helpers import (ValidationError, require, read_json, sha_file,
                                validate_context, validate_module)


def atomic_json(path, value):
    path = Path(path)
    descriptor, name = tempfile.mkstemp(prefix="." + path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, str(path))
    finally:
        if os.path.exists(name):
            os.unlink(name)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def worker_init(cpus):
    if hasattr(os, "sched_setaffinity") and cpus:
        worker_number = mp.current_process()._identity[-1] if mp.current_process()._identity else 1
        os.sched_setaffinity(0, {cpus[(worker_number - 1) % len(cpus)]})


def worker(task):
    key = task[1]
    try:
        result = validate_module(*task)
        print(json.dumps({"module_key": key, "validation": "PASS", "all_outputs_recomputed": result["all_outputs_recomputed"],
                          "actual_vectors": result["actual_vectors"], "elapsed_seconds": result["elapsed_seconds"]}), flush=True)
        return result
    except Exception as error:
        return {"module_key": key, "status": "FAIL", "error": "%s: %s" % (type(error).__name__, error),
                "traceback": traceback.format_exc()}


def validate_run(root, full=False, workers=None, chunk_vectors=16):
    root = Path(root).resolve()
    require(root.is_dir(), "capture run directory does not exist")
    started = time.monotonic()
    manifest_path = root / "manifest.json"
    manifest = read_json(manifest_path)
    manifest_hash = sha_file(manifest_path)
    attempt_name = datetime.now(timezone.utc).strftime("validation_%Y%m%dT%H%M%S_%fZ_") + str(os.getpid())
    attempt = root / "validation_runs" / attempt_name
    attempt.mkdir(parents=True, exist_ok=False)
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))
    usable = affinity[:-1] if len(affinity) > 1 else affinity
    if hasattr(os, "sched_setaffinity"):
        os.sched_setaffinity(0, set(usable))
    report = {"schema_version": "real_int8_wx_validation_v1", "started_at": stamp(), "input": str(root),
              "manifest_sha256": manifest_hash, "full_integer_recomputation_requested": bool(full),
              "model_loaded": False, "native_GPU_execution": False,
              "validation_scope": "Saved operands, exact integer arithmetic, token provenance and capture evidence; no model reexecution",
              "resources": {"available_logical_cpus": affinity, "reserved_logical_cpus": affinity[-1:] if len(affinity) > 1 else [],
                            "worker_threads": 1, "wall_seconds_cap": None, "RAM_cap_bytes": None},
              "source_sha256": {Path(__file__).name: sha_file(Path(__file__)),
                                "validation_helpers.py": sha_file(Path(__file__).with_name("validation_helpers.py"))}}
    rc = 1
    try:
        context = validate_context(root, manifest)
        count = min(workers if workers is not None else 6, len(usable), 63, len(manifest["modules"]))
        require(count > 0, "no validation workers available")
        report["resources"]["workers"] = count
        tasks = [(str(root), key, info, context, bool(full), chunk_vectors)
                 for key, info in sorted(manifest["modules"].items())]
        if count == 1:
            worker_init(usable)
            modules = [worker(task) for task in tasks]
        else:
            with mp.get_context("spawn").Pool(count, initializer=worker_init, initargs=(usable,)) as pool:
                modules = list(pool.imap_unordered(worker, tasks))
        modules.sort(key=lambda value: value["module_key"])
        report["modules"] = modules
        failed = [value for value in modules if value["status"] != "PASS"]
        require(not failed, "one or more captured modules failed validation: " + "; ".join(value["module_key"] + ": " + value["error"] for value in failed))
        common_identity, common_sample = {}, {}
        sample_sets = []
        for module in modules:
            ids = set()
            for sid, pid, position in module["sample_pairs"]:
                identity = (pid, position)
                require(common_identity.get(identity, sid) == sid, "one token position has different sample_ids across modules")
                require(common_sample.get(sid, identity) == identity, "one sample_id refers to different source positions")
                common_identity[identity] = sid
                common_sample[sid] = identity
                ids.add(sid)
            sample_sets.append(ids)
        report["cross_module_source_identity_consistent"] = True
        report["common_sample_ids_all_captured_modules"] = len(set.intersection(*sample_sets))
        report["unique_source_positions"] = len(common_identity)
        report["prompt_count"] = context["prompt_count"]
        missing = sorted(set(context["requested_modules"]) - set(manifest["modules"]))
        report["missing_requested_modules"] = missing
        incomplete = missing or any(value["actual_vectors"] != value["requested_vectors"] for value in modules)
        incomplete = bool(incomplete or manifest["status"] == "PARTIAL_CAPTURED_PENDING_VALIDATION" or manifest.get("capture_errors"))
        all_recomputed = bool(full and all(value["all_outputs_recomputed"] for value in modules))
        report["all_saved_integer_outputs_recomputed"] = all_recomputed
        report["capture_kind"] = manifest["capture_kind"]
        report["phase"] = manifest["phase"]
        report["requested_vectors_per_module"] = context["requested_vectors"]
        report["completion_scope"] = "the exact requested capture configuration; pilot and main run remain separate"
        report["requested_module_count"] = len(context["requested_modules"])
        report["actual_module_count"] = len(modules)
        report["requested_total_vectors"] = len(context["requested_modules"]) * context["requested_vectors"]
        report["actual_total_vectors"] = sum(value["actual_vectors"] for value in modules)
        report["validation_status"] = "PASS"
        if incomplete:
            report["status"] = "PARTIAL"
            rc = 2
        elif not all_recomputed:
            report["status"] = "VALIDATED_METADATA_AND_SCALAR_NOT_FULL"
            rc = 0
        else:
            report["status"] = "COMPLETE_REAL_W8A8"
            rc = 0
        statistics = {"schema_version": "real_int8_wx_statistics_v1", "manifest_sha256": manifest_hash,
                      "capture_kind": manifest["capture_kind"], "phase": manifest["phase"],
                      "modules": {value["module_key"]: value["statistics"] for value in modules}}
        atomic_json(attempt / "statistics.json", statistics)
        atomic_json(root / "statistics.json", statistics)
        for module in modules:
            del module["sample_pairs"]
            del module["statistics"]
    except Exception as error:
        report.update(status="FAILED", validation_status="FAIL", error="%s: %s" % (type(error).__name__, error),
                      traceback=traceback.format_exc(), all_saved_integer_outputs_recomputed=False)
        rc = 1
    try:
        current_manifest_hash = sha_file(manifest_path)
    except OSError:
        current_manifest_hash = None
    if current_manifest_hash != manifest_hash:
        report.update(status="FAILED", validation_status="FAIL", error="producer manifest changed during validation",
                      all_saved_integer_outputs_recomputed=False)
        rc = 1
    report.update(finished_at=stamp(), elapsed_seconds=time.monotonic() - started, validation_attempt=str(attempt.relative_to(root)))
    atomic_json(attempt / "validation_report.json", report)
    atomic_json(root / "validation_report.json", report)
    completion = {"status": report["status"], "validation_status": report["validation_status"],
                  "manifest_sha256": manifest_hash, "validation_report_sha256": sha_file(attempt / "validation_report.json"),
                  "validation_report": str((attempt / "validation_report.json").relative_to(root)),
                  "full_integer_recomputation": report["all_saved_integer_outputs_recomputed"],
                  "capture_kind": manifest.get("capture_kind"), "phase": manifest.get("phase"),
                  "finished_at": report["finished_at"], "model_loaded_for_validation": False}
    atomic_json(root / "completion.json", completion)
    print(json.dumps({key: report.get(key) for key in ("status", "validation_status", "all_saved_integer_outputs_recomputed", "elapsed_seconds", "error")}, indent=2), flush=True)
    return rc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--full", action="store_true", help="Recompute every stored output with integer64 operands/accumulation")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--chunk-vectors", type=int, default=16)
    args = parser.parse_args()
    if args.workers is not None and not 1 <= args.workers <= 63:
        parser.error("workers must be between 1 and 63")
    if args.chunk_vectors < 1:
        parser.error("chunk-vectors must be positive")
    try:
        return validate_run(args.input, args.full, args.workers, args.chunk_vectors)
    except Exception as error:
        # Even an unreadable/malformed initial manifest must not leave an old
        # COMPLETE pointer looking like the outcome of this failed invocation.
        report = {"schema_version": "real_int8_wx_validation_v1", "status": "FAILED", "validation_status": "FAIL",
                  "error": "%s: %s" % (type(error).__name__, error), "finished_at": stamp(),
                  "all_saved_integer_outputs_recomputed": False, "model_loaded": False}
        if args.input.is_dir():
            attempt = args.input / "validation_runs" / (datetime.now(timezone.utc).strftime("failed_%Y%m%dT%H%M%S_%fZ_") + str(os.getpid()))
            attempt.mkdir(parents=True, exist_ok=False)
            atomic_json(attempt / "validation_report.json", report)
            atomic_json(args.input / "validation_report.json", report)
            atomic_json(args.input / "completion.json", {"status": "FAILED", "validation_status": "FAIL",
                        "full_integer_recomputation": False, "model_loaded_for_validation": False,
                        "validation_report": str((attempt / "validation_report.json").relative_to(args.input)),
                        "validation_report_sha256": sha_file(attempt / "validation_report.json"),
                        "error": report["error"], "finished_at": report["finished_at"]})
        print(json.dumps(report, indent=2), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
