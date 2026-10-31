"""Actual-results reporting for EXP-20261031-02; no simulation or resampling.

The public entry point is ``aggregate(run_dir)``.  Statistical helpers are pure;
all statistical sample counts refer to unique physical trial identities, never
to the number of paired policy outputs.  Graph-derived BERs remain IID proxies.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from scipy.stats import beta

EPSILONS = (1, 2, 3)
CONFIRMATION_N = 2000
TARGET = 0.99
MEASURED_COST_FIELDS = (
    "MAJ", "COPY", "NOT", "INIT", "reset_zero_rows", "source_load_bits",
    "capture_bits", "capture_field_bytes", "capture_materialized_partial_bytes", "intermediate_read_bytes",
    "feedback_bits", "feedback_field_bytes", "normal_verification_terms", "postrepair_verification_terms",
    "external_data_merges", "external_weighted_terms", "external_bit_reassembly", "external_chunk_merges",
    "W_source_bits", "W_packed_source_bytes", "W_allocated_byte_rounded_bytes",
    "R_source_bits", "R_packed_source_bytes", "R_allocated_byte_rounded_bytes",
    "R_generation_terms", "R_reuse_count", "scratch_bits_peak_bound", "physical_chunks",
    "logical_binary_columns", "partitions_65536_columns",
)


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_text(path: Path, content: str) -> None:
    """Replace a generated report only after durable complete-file creation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except BaseException:
        # Retain the temporary file as diagnostic evidence, if one exists.
        raise


def atomic_json(path: Path, value: Any) -> None:
    atomic_text(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def atomic_bytes(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix="."+path.name+".",dir=path.parent)
    with os.fdopen(descriptor,"wb") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary,path)
    directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def exact_bounds(successes: int, n: int, alpha: float = 0.05) -> dict[str, float]:
    """Clopper--Pearson: each one-sided bound has confidence 1-alpha.

    The central interval is separately labeled two-sided 1-alpha.  Combining
    one-sided 95% endpoints is a central 90% interval, not a 95% interval.
    """
    if isinstance(successes, bool) or isinstance(n, bool):
        raise ValueError("counts must be integers")
    if int(successes) != successes or int(n) != n or not 0 <= successes <= n:
        raise ValueError("invalid binomial counts")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one")
    k = int(successes)
    n = int(n)
    return {
        "lower_one_sided_95": 0.0 if k == 0 else float(beta.ppf(alpha, k, n-k+1)),
        "upper_one_sided_95": 1.0 if k == n else float(beta.ppf(1-alpha, k+1, n-k)),
        "lower_two_sided_95": 0.0 if k == 0 else float(beta.ppf(alpha/2, k, n-k+1)),
        "upper_two_sided_95": 1.0 if k == n else float(beta.ppf(1-alpha/2, k+1, n-k)),
    }


def quality(squared_error: int, squared_norm: int, epsilon: int) -> bool:
    """Exact final-vector relative-L2 predicate, including zero-reference case."""
    if type(squared_error) is not int or type(squared_norm) is not int:
        raise ValueError("squared metrics must remain exact JSON integers")
    if squared_error < 0 or squared_norm < 0 or epsilon not in EPSILONS:
        raise ValueError("invalid squared metric or epsilon")
    if squared_norm == 0:
        return squared_error == 0
    if epsilon == 1:
        return 10000 * squared_error <= squared_norm
    if epsilon == 2:
        return 2500 * squared_error <= squared_norm
    return 10000 * squared_error <= 9 * squared_norm


def target_evidence(bounds: dict[str, float], eligible: bool, target: float = TARGET) -> str:
    if not eligible:
        return "EXPLORATORY_OR_PARTIAL"
    if bounds["lower_one_sided_95"] >= target:
        return "SUPPORTED_POINTWISE"
    if bounds["upper_one_sided_95"] < target:
        return "EXCLUDED_POINTWISE"
    return "UNRESOLVED_POINTWISE"


def flatten_numbers(value: dict[str, Any], prefix: str = "") -> dict[str, float | int]:
    result = {}
    for key, item in value.items():
        name = prefix + str(key)
        if isinstance(item, dict):
            result.update(flatten_numbers(item, name + "."))
        elif type(item) in (int, float) and math.isfinite(item):
            result[name] = item
    return result


def write_csv(path: Path, rows: list[dict[str, Any]], first: tuple[str, ...] = ()) -> None:
    import io
    fields = list(first)
    fields += sorted({key for row in rows for key in row} - set(fields))
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: (canonical(value) if isinstance(value, (dict, list, tuple))
                              else "NA" if value is None else value)
                         for key, value in row.items()})
    atomic_text(path, buffer.getvalue())


def nondominated(rows: list[dict[str, Any]], cost_fields: tuple[str, ...],
                 quality_field: str = "lower_one_sided_95") -> list[dict[str, Any]]:
    """Return vector-cost/quality nondominance; missing cost never becomes zero."""
    supported = [row for row in rows if all(type(row.get(key)) in (int, float)
                 and math.isfinite(row[key]) for key in (*cost_fields, quality_field))]
    result = []
    for row in supported:
        dominates = False
        for other in supported:
            weak = all(other[key] <= row[key] for key in cost_fields)
            weak = weak and other[quality_field] >= row[quality_field]
            strict = any(other[key] < row[key] for key in cost_fields)
            strict = strict or other[quality_field] > row[quality_field]
            if weak and strict:
                dominates = True
                break
        if not dominates:
            result.append(row)
    return result


def vector_metrics(output: list[int], gold: list[int]) -> dict[str, Any]:
    """Re-evaluate saved final outputs; gold is never supplied to a decoder."""
    if len(output) != len(gold) or not output:
        raise ValueError("output/gold lengths differ or are empty")
    if any(type(value) is not int for value in (*output, *gold)):
        raise ValueError("saved final vectors must contain exact integers")
    error=norm=maximum=sign_mismatches=sign_nonzero_pairs=sign_disagreements=nonzero=0
    histogram=defaultdict(int)
    for value,reference in zip(output,gold):
        residual=value-reference
        magnitude=abs(residual)
        error+=residual*residual
        norm+=reference*reference
        maximum=max(maximum,magnitude)
        sign_mismatches+=(value<0)!=(reference<0)
        comparable=value!=0 and reference!=0
        sign_nonzero_pairs+=comparable
        sign_disagreements+=comparable and (value<0)!=(reference<0)
        nonzero+=residual!=0
        if residual:
            histogram[str(magnitude.bit_length()-1)]+=1
    tails={bit:sum(count for msb,count in histogram.items() if int(msb)>=bit)
           for bit in (7,8,15,16,23,24,31)}
    result = {
        "squared_error": error, "squared_norm": norm, "exact": error == 0,
        "E2": math.sqrt(error/norm) if norm else (0.0 if error == 0 else None),
        "E2_infinite": norm == 0 and error != 0,
        "L2_absolute": math.sqrt(error), "Linf_absolute": maximum,
        "zero_norm": norm == 0, "coordinates": len(output),
        "sign_mismatches": sign_mismatches,
        "output_sign_disagreements_excluding_zeros":sign_disagreements,
        "sign_nonzero_pair_coordinates":sign_nonzero_pairs,
        "nonzero_residual_coordinates":nonzero,"error_msb_histogram":dict(histogram),
    }
    for epsilon in EPSILONS:
        result[f"success{epsilon}"] = quality(error, norm, epsilon)
    # These are final absolute-residual magnitude tails, not inferred locations
    # of physical MAJ faults or a claim that an observed sign changed in silicon.
    for bit,count in tails.items():
        result[f"absolute_residual_ge_2pow{bit}_coordinates"]=count
    return result


def policy_metrics(record: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Accept explicit vector or exact-scalar policy records, rejecting drift.

    Exact scalar-only records reproduce counts and intervals; coordinate and
    sign diagnostics stay unavailable when the vectors were not saved.
    """
    entries = record.get("policies", record.get("outputs"))
    if not isinstance(entries, dict) or not entries:
        raise ValueError("trial has no policy outputs")
    result = {}
    for label, saved in entries.items():
        saved = {"output": saved} if isinstance(saved, list) else dict(saved)
        output = saved.get("output", saved.get("vector"))
        gold = saved.get("gold", record.get("gold"))
        if output is not None and gold is not None:
            evaluated = vector_metrics(output, gold)
            for field in ("squared_error", "squared_norm", "exact"):
                if field in saved and saved[field] != evaluated[field]:
                    raise ValueError(f"saved {label} {field} differs from its vector")
        else:
            if "squared_error" not in saved or "squared_norm" not in saved:
                raise ValueError(f"policy {label} lacks final vectors or exact metrics")
            error, norm = saved["squared_error"], saved["squared_norm"]
            quality(error, norm, 1)
            evaluated = {
                "squared_error": error, "squared_norm": norm, "exact": error == 0,
                "E2": math.sqrt(error/norm) if norm else (0.0 if error == 0 else None),
                "E2_infinite": norm == 0 and error != 0, "zero_norm": norm == 0,
                "L2_absolute": math.sqrt(error), "Linf_absolute": None,
                "coordinates": None, "sign_mismatches": None,
                "nonzero_residual_coordinates": None,
                "output_sign_disagreements_excluding_zeros":None,"sign_nonzero_pair_coordinates":None,
                "error_msb_histogram":None,
            }
            for epsilon in EPSILONS:
                evaluated[f"success{epsilon}"] = quality(error, norm, epsilon)
        for epsilon in EPSILONS:
            for field in (f"success{epsilon}", f"quality{epsilon}"):
                if field in saved and saved[field] != evaluated[f"success{epsilon}"]:
                    raise ValueError(f"saved {label} {field} differs from exact final threshold")
        evaluated["returned"] = saved.get("returned", True)
        if type(evaluated["returned"]) is not bool:
            raise ValueError("returned must be Boolean")
        result[label] = evaluated
    return result


def _load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def _inside(root: Path, path: Path) -> Path:
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"input escapes run directory: {path}")
    return resolved


def _quantile(values: list[float | int], fraction: float) -> float | int | None:
    if not values:
        return None
    ordered = sorted(values)
    position = fraction * (len(ordered)-1)
    lo, hi = math.floor(position), math.ceil(position)
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi]-ordered[lo]) * (position-lo)


def _profile_columns(profile: dict[str, Any]) -> dict[str, Any]:
    required = ("architecture", "schedule", "M", "N", "g", "t", "code", "code_hash",
                "B", "L", "p", "fault_profile", "input_family", "MAJ3_only", "healthy_boundary")
    # The complete canonical profile is always retained, including future width
    # and mapping declarations; these display columns do not define identity.
    columns = {key: profile.get(key) for key in required}
    columns["profile"] = profile
    columns["profile_sha256"] = hashlib.sha256(canonical(profile).encode()).hexdigest()
    return columns


def _context(profile: dict[str, Any]) -> dict[str, Any]:
    # B/g/L/strength are legitimate design alternatives.  Population, channel,
    # architecture, and reduction schedule never cross a Pareto comparison.
    return {key: value for key, value in profile.items()
            if key not in {"g", "t", "r", "code", "code_hash", "B", "L",
                           "source_bits", "role_widths", "checksum_widths", "decoder"}}


def _flatten_counter_or_cost(record: dict[str, Any], label: str, key: str) -> dict[str, int | float]:
    value = record.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be a policy-indexed dictionary")
    selected = value.get(label, {})
    if not isinstance(selected, dict):
        raise ValueError(f"{key}.{label} must be a dictionary")
    return flatten_numbers(selected)


def _raw_records(path: Path) -> tuple[list[dict[str, Any]], str | None]:
    """Read to EOF/CRC.  A damaged stream remains untouched and uncertified."""
    records = []
    error = None
    try:
        with path.open("rb") as probe:
            compressed=probe.read(2)==b"\x1f\x8b"
        opener = gzip.open if compressed else open
        with opener(path, "rt", encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError(f"line {number} is not an object")
                records.append(value)
    except (OSError, EOFError, ValueError, UnicodeError) as exc:
        error = f"{type(exc).__name__}: {exc}"
    return records, error


def _trial_identity(record: dict[str, Any]) -> tuple[int, str]:
    trial = record.get("trial_id", record.get("trial"))
    if type(trial) is not int or trial < 0:
        raise ValueError("trial identity must be an exact nonnegative integer")
    if "trial" in record and record["trial"] != trial:
        raise ValueError("trial and trial_id differ")
    seeds = record.get("seeds")
    if not isinstance(seeds, dict) or not seeds:
        raise ValueError("trial lacks exact integer seeds")
    if any(type(seed) is not int or not 0 <= seed < 2**64 for seed in seeds.values()):
        raise ValueError("seed was not saved as a uint64 JSON integer")
    stable = {key: record[key] for key in ("seeds", "gold", "outputs", "policies", "counters",
             "policy_costs", "fixture_W_hash", "fixture_x_hash") if key in record}
    stable.update({key:value for key,value in record.items() if "hash" in key.lower()})
    return trial, hashlib.sha256(canonical(stable).encode()).hexdigest()


def _planned_producer(root: Path, stage: str, plan_job: dict[str, Any],
                      chunk_directories: list[Path]) -> dict[str, Any]:
    job_id = str(plan_job["job_id"])
    profile = plan_job["profile"]
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    declared_ids = plan_job.get("trial_ids")
    if not isinstance(declared_ids, list) or any(type(item) is not int for item in declared_ids):
        raise ValueError("frozen trial_ids must be exact integers")
    if len(set(declared_ids)) != len(declared_ids) or any(item < 0 for item in declared_ids):
        raise ValueError("frozen trial_ids contain duplicates or negative identities")
    if plan_job.get("attempts") != len(declared_ids):
        raise ValueError("frozen attempts differs from trial_ids")
    policies = plan_job.get("policies", ["M0", "M1", "P0"])
    namespace = plan_job["seed_namespace"]
    samples = {}
    costs = {label: [] for label in policies}
    counters = {label: [] for label in policies}
    issues = []
    chunks = []
    duplicates = 0
    finalized_ids = set()
    for directory in sorted(chunk_directories):
        prior_issues = len(issues)
        config_path, result_path = directory/"config.json", directory/"result.json"
        receipt = {"directory": str(directory.relative_to(root)), "status": "MISSING_RESULT"}
        result = None
        if not config_path.exists():
            issues.append(f"{directory.relative_to(root)}: missing config.json")
            chunks.append(receipt)
            continue
        _inside(root,config_path)
        cfg = _load(config_path)
        for source, name in ((cfg, "config"),):
            if source.get("profile") != profile or source.get("seed_namespace") != namespace:
                issues.append(f"{directory.relative_to(root)}: {name} profile/namespace differs from frozen plan")
        chunk_ids = cfg.get("trial_ids", [])
        if not isinstance(chunk_ids, list) or not set(chunk_ids).issubset(set(declared_ids)):
            issues.append(f"{directory.relative_to(root)}: chunk trial_ids outside frozen plan")
        if result_path.exists():
            _inside(root,result_path)
            result = _load(result_path)
            receipt["status"] = result.get("status", "UNKNOWN")
            receipt["result_sha256"] = sha256_file(result_path)
            if result.get("profile") != profile or result.get("seed_namespace") != namespace:
                issues.append(f"{directory.relative_to(root)}: result profile/namespace differs from frozen plan")
            if str(result.get("job_id")) != job_id or str(result.get("producer_id", job_id)) != job_id:
                issues.append(f"{directory.relative_to(root)}: producer identity differs from frozen plan")
            if result.get("planned_attempts") != len(chunk_ids) or result.get("trial_ids") != chunk_ids:
                issues.append(f"{directory.relative_to(root)}: result fixed sample differs from chunk config")
        trial_name = (result or {}).get("trial_file", "trials.jsonl.gz")
        raw_path = _inside(root, directory/trial_name)
        if not raw_path.is_file():
            receipt["raw_status"] = "MISSING"
            chunks.append(receipt)
            continue
        receipt["raw_path"] = str(raw_path.relative_to(root))
        receipt["raw_sha256"] = sha256_file(raw_path)
        receipt["raw_bytes"] = raw_path.stat().st_size
        if result and result.get("raw_sha256") != receipt["raw_sha256"]:
            issues.append(f"{directory.relative_to(root)}: raw SHA differs or is absent")
        records, stream_error = _raw_records(raw_path)
        if stream_error:
            receipt["raw_status"] = "INVALID_OR_TRUNCATED"
            issues.append(f"{directory.relative_to(root)}: {stream_error}")
        else:
            receipt["raw_status"] = "EOF_CRC_VALID"
        observed_ids = []
        for record in records:
            try:
                trial, fingerprint = _trial_identity(record)
                if trial not in declared_ids or trial not in chunk_ids:
                    raise ValueError("raw trial outside frozen producer/chunk IDs")
                observed_ids.append(trial)
                saved_seeds = cfg.get("seeds")
                if isinstance(saved_seeds, list) and len(saved_seeds) == len(chunk_ids):
                    expected_seeds = saved_seeds[chunk_ids.index(trial)]
                    if isinstance(expected_seeds, dict) and "seeds" in expected_seeds:
                        expected_seeds = expected_seeds["seeds"]
                    if record["seeds"] != expected_seeds:
                        raise ValueError("raw seeds differ from exact chunk config seeds")
                elif isinstance(saved_seeds, dict):
                    expected_seeds = saved_seeds.get(str(trial), saved_seeds.get(trial))
                    if record["seeds"] != expected_seeds:
                        raise ValueError("raw seeds differ from exact chunk config seeds")
                else:
                    raise ValueError("config lacks one exact seed dictionary per fixed trial")
                evaluated = policy_metrics(record)
                if set(evaluated) != set(policies):
                    raise ValueError("saved policy set differs from frozen plan")
                if len(record.get("gold", [])) != profile.get("M"):
                    raise ValueError("saved gold length differs from M")
                if trial in samples:
                    if samples[trial]["fingerprint"] != fingerprint:
                        raise ValueError("divergent duplicate physical trial")
                    duplicates += 1
                    continue
                samples[trial] = {"fingerprint": fingerprint, "metrics": evaluated,
                                  "seeds": record["seeds"],
                                  "fixture_W_hash": record.get("fixture_W_hash"),
                                  "fixture_x_hash": record.get("fixture_x_hash")}
                for label in policies:
                    costs[label].append(_flatten_counter_or_cost(record, label, "policy_costs"))
                    counters[label].append(_flatten_counter_or_cost(record, label, "counters"))
            except (TypeError, ValueError, OverflowError) as exc:
                issues.append(f"{directory.relative_to(root)}: invalid trial: {exc}")
        receipt["raw_records"] = len(records)
        receipt["observed_trial_ids"] = observed_ids
        if result:
            if result.get("completed_attempts") != len(observed_ids):
                issues.append(f"{directory.relative_to(root)}: completed count differs from readable raw")
            if result.get("completed_trial_ids") != observed_ids:
                issues.append(f"{directory.relative_to(root)}: completed IDs differ from readable raw order")
            if result.get("status") == "DONE" and (len(observed_ids) != len(chunk_ids)
                    or set(observed_ids) != set(chunk_ids) or stream_error):
                issues.append(f"{directory.relative_to(root)}: DONE chunk is not its complete fixed batch")
            if result.get("status") == "DONE" and len(issues) == prior_issues and not stream_error:
                finalized_ids.update(observed_ids)
        chunks.append(receipt)
    completed = sorted(samples)
    missing = sorted(set(declared_ids)-set(completed))
    complete = not missing and not issues and set(declared_ids).issubset(finalized_ids)
    status = "INVALID_EVIDENCE" if issues else "DONE" if complete else "PARTIAL" if completed else "NOT_STARTED"
    return {"stage": stage, "job_id": job_id, "profile": profile, "namespace": namespace,
            "policies": policies, "declared_ids": declared_ids, "samples": samples, "costs": costs,
            "counters": counters, "chunks": chunks, "duplicates": duplicates, "issues": issues,
            "completed": completed, "missing": missing, "complete": complete, "status": status}


def _cost_row(producer: dict[str, Any], label: str) -> dict[str, Any]:
    records = producer["costs"][label]
    counter_records = producer["counters"][label]
    columns = _profile_columns(producer["profile"])
    result = {**columns, "stage": producer["stage"], "job_id": producer["job_id"],
              "policy": label, "n": len(records), "counter_provenance": "actual per-policy functional raw records; keys containing MODEL remain structural estimates",
              "native_cycles": "OPEN", "synthesized_corrector_area": "OPEN",
              "physical_row_burst_allocation": "OPEN_UNLESS_EXPLICIT_RAW_COUNTER",
              "service_queue_model": "MODEL_NOT_NATIVE; no finite-service parameters declared"}
    result["producer_g"]=producer["profile"].get("g")
    result["producer_code"]=producer["profile"].get("code")
    if label=="M0":
        result["g"]=result["t"]=result["code_hash"]=None
        result["code"]="M0"
    fields = set(MEASURED_COST_FIELDS) | {key for record in records for key in record}
    missing = []
    for field in sorted(fields):
        values = [record[field] for record in records if field in record]
        result[field+"_observed_n"] = len(values)
        if values and len(values) == len(records):
            result[field+"_sum"] = sum(values)
            result[field+"_mean"] = sum(values)/len(values)
        else:
            result[field+"_sum"] = result[field+"_mean"] = None
            missing.append(field)
    for field in sorted({key for record in counter_records for key in record}):
        values = [record[field] for record in counter_records if field in record]
        result["counter."+field+"_sum"] = sum(values) if len(values) == len(counter_records) else None
        result["counter."+field+"_mean"] = sum(values)/len(values) if values and len(values) == len(counter_records) else None
    tuples=result.get("counter.tuples_mean")
    result["derived_normal_syndrome_equations_mean"]=(tuples*2*producer["profile"]["t"]
          if label!="M0" and tuples is not None else None)
    result["derived_normal_syndrome_equations_provenance"]="MODEL_COUNT: actual verification tuples × declared2t equations; no hardware time"
    result["unavailable_counter_fields"] = missing
    result["cost_status"] = "MEASURED_WITH_EXPLICIT_UNAVAILABLE_FIELDS" if missing else "MEASURED_COMPLETE_FIELDS"
    return result


def _frontier_rows(producer: dict[str, Any], label: str) -> list[dict[str, Any]]:
    profile = producer["profile"]
    entries = [sample["metrics"][label] for _, sample in sorted(producer["samples"].items())]
    n = len(entries)
    declared = len(producer["declared_ids"])
    eligible = producer["stage"] == "confirmation" and n == declared == CONFIRMATION_N and producer["complete"]
    base = {**_profile_columns(profile), "stage": producer["stage"], "job_id": producer["job_id"],
            "seed_namespace": producer["namespace"], "policy": label, "attempts": n,
            "declared_attempts": declared, "completed_attempts": n, "batch_complete": producer["complete"],
            "confirmation_eligible": eligible, "status": producer["status"],
            "population": profile.get("input_family"), "producer_code": profile.get("code"),
            "producer_g": profile.get("g"), "producer_t": profile.get("t"),
            "exact_outputs": sum(entry["exact"] for entry in entries),
            "returned_exact_outputs": sum(entry["exact"] and entry["returned"] for entry in entries),
            "returned_outputs": sum(entry["returned"] for entry in entries),
            "zero_reference_norm_attempts": sum(entry["zero_norm"] for entry in entries),
            "E2_infinite_attempts": sum(entry["E2_infinite"] for entry in entries),
            "physical_calibration": "UNAVAILABLE; homogeneous graph-IID transfer proxy",
            "confidence_scope": "POINTWISE; paired policies and epsilon cuts are not independent samples",
            "native_timing": "OPEN", "real_model_accuracy_or_PPL": "OPEN"}
    if label == "M0":
        base["g"] = base["t"] = base["code_hash"] = None
        base["code"] = "M0"
        base["baseline_interpretation"] = "true natural-width no-check; paired producer fields retained separately; not pooled"
    elif label == "M1":
        base["baseline_interpretation"] = "same protected computation, correction off; separate state trajectory where feedback applies"
    else:
        if profile.get("stateful_feedback_policy"):
            base["baseline_interpretation"] = "T0 exact decode; entire original received tuple retained on DUE OR unmaterializable physical full-tuple patch; decoder CORRECTED and feedback_unmaterializable remain separate"
        else:
            base["baseline_interpretation"] = "T0 exact checked-integer128 external decode without physical clamp; entire original received tuple retained on DUE"
    for field in ("E2", "L2_absolute", "Linf_absolute", "squared_norm", "squared_error"):
        values = [entry[field] for entry in entries if entry.get(field) is not None]
        for name, fraction in (("p50", .5), ("p90", .9), ("p95", .95), ("p99", .99), ("max", 1)):
            base[field+"_"+name] = _quantile(values, fraction)
    for field in ("coordinates", "sign_mismatches", "nonzero_residual_coordinates",
                  *(f"absolute_residual_ge_2pow{bit}_coordinates" for bit in (7,15,23,31))):
        values = [entry[field] for entry in entries if entry.get(field) is not None]
        base[field+"_sum"] = sum(values) if values and len(values) == n else None
    output = []
    for epsilon in EPSILONS:
        successes = sum(entry["returned"] and entry[f"success{epsilon}"] for entry in entries)
        bounds = exact_bounds(successes, n)
        output.append({**base, "epsilon_percent": epsilon, "successes": successes, "n": n,
                       "success_rate": successes/n if n else None, **bounds,
                       "target_probability": TARGET, "target_evidence": target_evidence(bounds, eligible),
                       "selection_note": "no extrapolation beyond named tested cells; insufficient support is not failure"})
    return output


def _paired_comparisons(producers: list[dict[str, Any]], frontier: list[dict[str, Any]]) -> list[dict[str, Any]]:
    indexed = {(row["stage"], row["job_id"], row["policy"], row["epsilon_percent"]): row for row in frontier}
    output = []
    for producer in producers:
        if "P0" not in producer["policies"]:
            continue
        for epsilon in EPSILONS:
            corrected = indexed[(producer["stage"], producer["job_id"], "P0", epsilon)]
            row = {key: corrected[key] for key in ("stage", "job_id", "architecture", "schedule", "M", "N",
                    "g", "t", "code", "B", "L", "p", "fault_profile", "input_family", "epsilon_percent", "n")}
            row["P0_successes"] = corrected["successes"]
            row["P0_rate"] = corrected["success_rate"]
            row["P0_target_evidence"] = corrected["target_evidence"]
            for baseline in ("M0", "M1"):
                if baseline not in producer["policies"]:
                    row[baseline+"_successes"] = None
                    continue
                measured = indexed[(producer["stage"], producer["job_id"], baseline, epsilon)]
                row[baseline+"_successes"] = measured["successes"]
                row[baseline+"_rate"] = measured["success_rate"]
                row[baseline+"_target_evidence"] = measured["target_evidence"]
                win = loss = 0
                for sample in producer["samples"].values():
                    policies = sample["metrics"]
                    a = policies["P0"]["returned"] and policies["P0"][f"success{epsilon}"]
                    b = policies[baseline]["returned"] and policies[baseline][f"success{epsilon}"]
                    win += a and not b
                    loss += b and not a
                row["P0_win_"+baseline] = win
                row["P0_loss_"+baseline] = loss
            row["pairing"] = "same physical producer attempt; baselines are not independent replicates or pooled across producers"
            output.append(row)
    return output


def _selection_frontiers(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups = defaultdict(list)
    for row in rows:
        if row["policy"] == "P0" and row["target_evidence"] == "SUPPORTED_POINTWISE":
            profile = row["profile"]
            groups[canonical((_context(profile), row["producer_code"], row["B"], row["epsilon_percent"]))].append(row)
    result = []
    for key, cells in groups.items():
        for g in sorted({cell["g"] for cell in cells}):
            group = [cell for cell in cells if cell["g"] == g]
            maximum = max(cell["L"] for cell in group)
            exemplar = next(cell for cell in group if cell["L"] == maximum)
            result.append({"axis": "largest_confirmed_tested_L_per_g", "context": json.loads(key),
                           "g": g, "L": maximum, "epsilon_percent": exemplar["epsilon_percent"],
                           "job_id": exemplar["job_id"], "status": "POINTWISE_TESTED_ONLY"})
        for ell in sorted({cell["L"] for cell in cells}):
            group = [cell for cell in cells if cell["L"] == ell]
            minimum = min(cell["g"] for cell in group)
            exemplar = next(cell for cell in group if cell["g"] == minimum)
            result.append({"axis": "smallest_confirmed_tested_g_per_L", "context": json.loads(key),
                           "g": minimum, "L": ell, "epsilon_percent": exemplar["epsilon_percent"],
                           "job_id": exemplar["job_id"], "status": "POINTWISE_TESTED_ONLY"})
    return result


def _pareto(frontier: list[dict[str, Any]], costs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {(row["stage"], row["job_id"], row["policy"]): row for row in costs}
    families = defaultdict(list)
    for row in frontier:
        if not row["n"]:
            continue
        cost = by_id[(row["stage"], row["job_id"], row["policy"])]
        combined = {**row, **{key: value for key, value in cost.items() if key.endswith("_mean")}}
        key = canonical(("WITHIN_ARCHITECTURE_AND_SCHEDULE",row["stage"], _context(row["profile"]), row["epsilon_percent"]))
        families[key].append(combined)
        population={field:row["profile"].get(field) for field in ("M","N","input_family","p","fault_profile",
                    "MAJ3_only","healthy_boundary","dtype")}
        key=canonical(("CROSS_ARCHITECTURE_DESIGN_COMPARISON",row["stage"],population,row["epsilon_percent"]))
        families[key].append(combined)
    result = []
    for key, candidates in families.items():
        for axes in (("MAJ_mean", "capture_field_bytes_mean"),
                     ("MAJ_mean", "capture_field_bytes_mean", "normal_verification_terms_mean")):
            eligible = [row for row in candidates if all(type(row.get(axis)) in (float,int) for axis in axes)]
            for row in nondominated(eligible, axes):
                result.append({"family": json.loads(key), "cost_axes": list(axes),
                               "comparison_scope":json.loads(key)[0],"architecture":row["architecture"],"schedule":row["schedule"],
                               "stage": row["stage"], "job_id": row["job_id"], "policy": row["policy"],
                               "code": row["code"], "g": row["g"], "B": row["B"], "L": row["L"],
                               "epsilon_percent": row["epsilon_percent"], "n": row["n"],
                               "success_rate": row["success_rate"], "lower_one_sided_95": row["lower_one_sided_95"],
                               "target_evidence": row["target_evidence"], **{axis:row[axis] for axis in axes},
                               "interpretation": "nondominated on declared measured axes only; other missing costs remain OPEN; no scalar total-price claim"})
    return result


def _service_model(costs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Explicit parametric demands, not measured native latency or queue delay.

    Normal terms alone give a service lower bound.  Alarm-support counts cannot
    be converted into hardware time without a separately specified solver.
    Thus spare normal capacity is never described as a proven stable queue.
    """
    output=[]
    for cost in costs:
        capture=cost.get("capture_field_bytes_mean")
        normal=cost.get("normal_verification_terms_mean")
        supports=cost.get("solver_supports_tried_mean",cost.get("counter.solver_supports_tried_mean",cost.get("counter.solver_steps_mean")))
        for bandwidth in (1e9,16e9):
            for term_rate in (1e8,1e9):
                normal_seconds=normal/term_rate if normal is not None else None
                capture_seconds=capture/bandwidth if capture is not None else None
                limits=[]
                if normal is not None and normal>0:
                    limits.append(term_rate/normal)
                if capture is not None and capture>0:
                    limits.append(bandwidth/capture)
                for offered in (1,10,100,1000):
                    nu=offered*normal_seconds if normal_seconds is not None else None
                    bu=offered*capture_seconds if capture_seconds is not None else None
                    impossible=(nu is not None and nu>1) or (bu is not None and bu>1)
                    output.append({"stage":cost["stage"],"job_id":cost["job_id"],"policy":cost["policy"],
                         "model_label":"MODEL_SENSITIVITY_NOT_NATIVE_OR_CALIBRATED",
                         "normal_term_capacity_per_second":term_rate,"capture_bandwidth_bytes_per_second":bandwidth,
                         "offered_GEMV_per_second":offered,"normal_service_seconds_lower_bound":normal_seconds,
                         "capture_transfer_seconds":capture_seconds,"normal_unit_utilization_lower_bound":nu,
                         "capture_bandwidth_utilization":bu,
                         "required_capture_bytes_per_second":offered*capture if capture is not None else None,
                         "required_normal_terms_per_second":offered*normal if normal is not None else None,
                         "required_alarm_candidate_supports_per_second":offered*supports if supports is not None else None,
                         "throughput_upper_bound_from_named_resources_GEMV_per_second":min(limits) if limits else None,
                         "resource_test":"EXCEEDS_NAMED_MODEL_CAPACITY" if impossible else "FULL_QUEUE_STABILITY_UNKNOWN",
                         "alarm_service_time":"OPEN: candidate-support count is not a calibrated solve-time unit",
                         "queue_delay_seconds":"OPEN: no native arrival/service timestamp trace",
                         "buffer_peak_bytes":"OPEN: total capture/feedback traffic is not a peak-buffer measurement",
                         "omitted_native_resources":"PuD execution, shared ports, bursts, encode, full alarm solve and allocation unless separately measured"})
    return output


def _supported_choices(frontier: list[dict[str, Any]], costs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Cost-only nondominance after target support, retaining SEC preference.

    Cross-architecture design comparisons are labeled explicitly; the paired
    no-correction table, rather than this design ranking, isolates ECC benefit.
    """
    by_cost={(row["stage"],row["job_id"],row["policy"]):row for row in costs}
    groups=defaultdict(list)
    for row in frontier:
        if row["target_evidence"]!="SUPPORTED_POINTWISE":
            continue
        population={key:row["profile"].get(key) for key in ("M","N","input_family","p","fault_profile",
                    "MAJ3_only","healthy_boundary","dtype")}
        cost=by_cost[(row["stage"],row["job_id"],row["policy"])]
        groups[canonical((population,row["epsilon_percent"]))].append({**row,**{key:value for key,value in cost.items()
                    if key.endswith("_mean")},"meets_frozen_target":1.0})
    output=[]
    for key,candidates in groups.items():
        sec_exists=any(row["policy"]=="P0" and row["producer_code"]=="SEC" for row in candidates)
        tec_exists=any(row["policy"]=="P0" and row["producer_code"]=="TEC" for row in candidates)
        preferred="SEC" if sec_exists else "TEC" if tec_exists else "NO_CORRECTED_SUPPORTED_CELL"
        for axes in (("MAJ_mean","capture_field_bytes_mean"),
                     ("MAJ_mean","capture_field_bytes_mean","normal_verification_terms_mean")):
            complete=[row for row in candidates if all(type(row.get(axis)) in (int,float) for axis in axes)]
            lowest=nondominated(complete,axes,"meets_frozen_target")
            lowest_ids={(row["job_id"],row["policy"]) for row in lowest}
            for row in candidates:
                available=all(type(row.get(axis)) in (int,float) for axis in axes)
                if row["policy"]=="P0" and row["producer_code"]=="SEC":
                    recommendation="SEC_FIRST_SUPPORTED_CHOICE"
                elif row["policy"]=="P0":
                    recommendation="TEC_SUPPORTED_COST_ALTERNATIVE" if sec_exists else "TEC_FALLBACK_SUPPORTED_CHOICE"
                else:
                    recommendation="SUPPORTED_NO_CHECK_REFERENCE" if row["policy"]=="M0" else "SUPPORTED_CORRECTION_OFF_REFERENCE"
                output.append({"population_and_epsilon":json.loads(key),"job_id":row["job_id"],"policy":row["policy"],
                     "architecture":row["architecture"],"schedule":row["schedule"],"code":row["code"],"g":row["g"],
                     "B":row["B"],"L":row["L"],"epsilon_percent":row["epsilon_percent"],
                     "successes":row["successes"],"n":row["n"],"lower_one_sided_95":row["lower_one_sided_95"],
                     "preferred_corrected_strength":preferred,"recommendation":recommendation,"cost_axes":list(axes),
                     "nondominated_target_supported":(row["job_id"],row["policy"]) in lowest_ids if available else None,
                     **{axis:row.get(axis) for axis in axes},
                     "comparison_scope":"architecture/schedule design comparison; graph changes are not ECC-only benefit",
                     "total_hardware_cost":"OPEN; nondominance uses named measured axes only, with no implicit scalar price"})
    return output


def _write_metric_samples(destination: Path, producers: list[dict[str,Any]]) -> None:
    # Scalar records preserve exact E/Q and integer seeds for later ECDF/audit.
    # They are not additional statistical samples.
    lines=[]
    for producer in producers:
        for trial,sample in sorted(producer["samples"].items()):
            for label,metrics in sample["metrics"].items():
                lines.append(canonical({"stage":producer["stage"],"job_id":producer["job_id"],"trial_id":trial,
                                       "seed_namespace":producer["namespace"],"seeds":sample["seeds"],
                                       "policy":label,**metrics})+"\n")
    atomic_bytes(destination/"quality_samples.jsonl.gz",gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))


def _residual_tails(producers: list[dict[str,Any]]) -> list[dict[str,Any]]:
    output=[]
    for producer in producers:
        streams=[{key:chunk.get(key) for key in ("raw_path","raw_sha256","raw_status")}
                 for chunk in producer["chunks"] if chunk.get("raw_path")]
        crc=bool(streams) and all(stream["raw_status"]=="EOF_CRC_VALID" for stream in streams)
        for label in producer["policies"]:
            metrics=[sample["metrics"][label] for sample in producer["samples"].values()]
            fields={"coordinate_count":"coordinates",
                    "output_sign_disagreements_excluding_zeros":"output_sign_disagreements_excluding_zeros",
                    "sign_comparable_nonzero_pair_coordinates":"sign_nonzero_pair_coordinates",
                    "absolute_error_ge_2pow8_count":"absolute_residual_ge_2pow8_coordinates",
                    "absolute_error_ge_2pow16_count":"absolute_residual_ge_2pow16_coordinates",
                    "absolute_error_ge_2pow24_count":"absolute_residual_ge_2pow24_coordinates"}
            row={"stage":producer["stage"],"job_id":producer["job_id"],"policy":label,
                 "architecture":producer["profile"].get("architecture"),"input_family":producer["profile"].get("input_family"),
                 "n":len(metrics),"status":producer["status"],"tail_unit":"FINAL OUTPUT RESIDUAL COORDINATES",
                 "physical_fault_plane_attribution":"NONE; |output−gold| tails do not identify physical fault planes",
                 "msb_definition":"floor(log2(abs(final output−gold))) for nonzero residuals; zero residuals omitted",
                 "source_CRC_EOF_verified_all_read_streams":crc,
                 "source_stream_set_sha256":hashlib.sha256(canonical(streams).encode()).hexdigest(),
                 "source_index":"report_input_index.json"}
            for destination,source in fields.items():
                values=[metric.get(source) for metric in metrics]
                row[destination]=sum(values) if values and all(value is not None for value in values) else None
            maxima=[metric.get("Linf_absolute") for metric in metrics]
            row["maximum_absolute_error"]=max(maxima) if maxima and all(value is not None for value in maxima) else None
            histograms=[metric.get("error_msb_histogram") for metric in metrics]
            if histograms and all(histogram is not None for histogram in histograms):
                combined=defaultdict(int)
                for histogram in histograms:
                    for bit,count in histogram.items():
                        combined[bit]+=count
                row["absolute_error_MSB_histogram"]=dict(combined)
            else:
                row["absolute_error_MSB_histogram"]=None
            output.append(row)
    return output


def aggregate(run_dir: str | Path, output_dir: str | Path | None = None,
              make_plots: bool = True) -> dict[str, Any]:
    root = Path(run_dir).resolve(strict=True)
    destination = root if output_dir is None else Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    manifest = _load(root/"manifest.json")
    plans = []
    producers = []
    unexpected = []
    for plan_path in sorted(root.glob("*/plan.json")):
        _inside(root,plan_path)
        stage = plan_path.parent.name
        plan = _load(plan_path)
        jobs = plan.get("jobs")
        if not isinstance(jobs, list):
            continue
        seen_ids = set()
        stage_chunks = defaultdict(list)
        for directory in sorted((plan_path.parent/"jobs").glob("*")):
            if not directory.is_dir():
                continue
            cfg_path = directory/"config.json"
            if not cfg_path.exists():
                unexpected.append({"stage": stage, "directory": str(directory.relative_to(root)), "status": "MISSING_CONFIG"})
                continue
            _inside(root,cfg_path)
            cfg = _load(cfg_path)
            producer_id = str(cfg.get("producer_id", cfg.get("job_id")))
            stage_chunks[producer_id].append(directory)
        for job in jobs:
            job_id = str(job["job_id"])
            if job_id in seen_ids:
                raise ValueError(f"duplicate frozen producer ID {stage}/{job_id}")
            seen_ids.add(job_id)
            producers.append(_planned_producer(root, stage, job, stage_chunks.pop(job_id, [])))
        for job_id, chunks in stage_chunks.items():
            unexpected.append({"stage":stage, "job_id":job_id, "directories":[str(path.relative_to(root)) for path in chunks],
                               "status":"UNPLANNED_CHUNKS_NOT_COUNTED"})
        plans.append({"stage": stage, "path": str(plan_path.relative_to(root)), "sha256":sha256_file(plan_path),
                      "producers":len(jobs)})
    discovery_namespaces = {producer["namespace"] for producer in producers if producer["stage"] != "confirmation"}
    discovery_seed_tuples = {canonical(sample["seeds"]) for producer in producers
                            if producer["stage"] != "confirmation" for sample in producer["samples"].values()}
    discovery_input_seeds = {(sample["seeds"].get("W"),sample["seeds"].get("x")) for producer in producers
                            if producer["stage"] != "confirmation" for sample in producer["samples"].values()}
    for producer in producers:
        if producer["stage"] == "confirmation":
            if producer["namespace"] in discovery_namespaces:
                producer["issues"].append("confirmation reuses a discovery/validation seed namespace")
            if any(canonical(sample["seeds"]) in discovery_seed_tuples or
                   (sample["seeds"].get("W"),sample["seeds"].get("x")) in discovery_input_seeds
                   for sample in producer["samples"].values()):
                producer["issues"].append("confirmation reuses actual discovery/validation input or full seed tuple")
            if producer["issues"]:
                producer["complete"] = False
                producer["status"] = "INVALID_EVIDENCE"
    frontier, costs, coverage = [], [], []
    for producer in producers:
        for label in producer["policies"]:
            frontier.extend(_frontier_rows(producer, label))
            costs.append(_cost_row(producer, label))
        coverage.append({**_profile_columns(producer["profile"]), "stage":producer["stage"],
                         "job_id":producer["job_id"], "seed_namespace":producer["namespace"],
                         "status":producer["status"], "declared_attempts":len(producer["declared_ids"]),
                         "completed_attempts":len(producer["samples"]), "missing_trial_ids":producer["missing"],
                         "completed_trial_ids":producer["completed"], "duplicate_replays_not_samples":producer["duplicates"],
                         "issues":producer["issues"]})
    coverage_file = root/"coverage_plan.json"
    if coverage_file.exists():
        _inside(root,coverage_file)
        value = json.loads(coverage_file.read_text())
        declared = value if isinstance(value,list) else value.get("candidates", value.get("profiles", value.get("cells", [])))
        for entry in declared:
            coverage.append({"stage":"declared_coverage", "status":entry.get("status", "DECLARED_UNMEASURED"),
                             "declared_candidate":entry, "completed_attempts":None})
    for entry in unexpected:
        coverage.append(entry)
    first = ("stage", "job_id", "policy", "architecture", "schedule", "M", "N", "g", "t", "code", "B", "L",
             "fault_profile", "p", "input_family", "epsilon_percent", "successes", "n")
    comparisons = _paired_comparisons(producers, frontier)
    pareto = _pareto(frontier, costs)
    selection = _selection_frontiers(frontier)
    write_csv(destination/"frontier.csv", frontier, first)
    write_csv(destination/"no_correction_comparison.csv", comparisons,("stage","job_id","epsilon_percent","n"))
    write_csv(destination/"costs.csv", costs,("stage","job_id","policy","MAJ_mean","capture_field_bytes_mean"))
    write_csv(destination/"pareto.csv", pareto,("stage","job_id","policy","epsilon_percent","cost_axes"))
    write_csv(destination/"coverage_status.csv", coverage,("stage","job_id","status","completed_attempts","declared_attempts"))
    write_csv(destination/"frontier_summary.csv", selection,("axis","context","g","L","epsilon_percent"))
    write_csv(destination/"supported_choices.csv",_supported_choices(frontier,costs),
              ("job_id","policy","architecture","schedule","code","g","B","L","epsilon_percent","nondominated_target_supported"))
    write_csv(destination/"service_model.csv",_service_model(costs),("stage","job_id","policy","model_label"))
    write_csv(destination/"residual_tail.csv",_residual_tails(producers),("stage","job_id","policy","n","coordinate_count"))
    _write_metric_samples(destination,producers)
    confidence = {"method":"Clopper-Pearson exact binomial", "alpha":.05,
                  "one_sided_lower_confidence":.95, "one_sided_upper_confidence":.95,
                  "two_sided_interval_confidence":.95,
                  "scope":"pointwise per frozen producer, policy and epsilon; no simultaneous multi-cell guarantee",
                  "certification_requires":"confirmation stage, independent frozen namespace, complete valid fixed n=2000",
                  "target":TARGET, "quality_thresholds":{"1":"10000E<=Q","2":"2500E<=Q","3":"10000E<=9Q"},
                  "zero_norm":"Q=0 requires E=0", "unique_physical_attempts":sum(len(p["samples"]) for p in producers),
                  "E2_display_convention":"Q0/E0 displayed as0; Q0/E>0 is null with infinite-tail flag; exact integer quality is authoritative",
                  "trial_unit":"one unique joint simulated producer GEMV; not a real-DRAM hardware observation",
                  "paired_policy_outputs":sum(len(p["samples"])*len(p["policies"]) for p in producers),
                  "duplicate_replays_excluded":sum(p["duplicates"] for p in producers),
                  "independent_input_pooling":"none across stages/producers/channels/populations/architectures; paired baselines never pooled",
                  "rows":[{key:row[key] for key in ("stage","job_id","policy","epsilon_percent","successes","n",
                       "declared_attempts","confirmation_eligible","lower_one_sided_95","upper_one_sided_95",
                       "lower_two_sided_95","upper_two_sided_95","target_evidence")} for row in frontier]}
    atomic_json(destination/"confidence.json", confidence)
    raw_index = [{"stage":producer["stage"], "job_id":producer["job_id"], **chunk}
                 for producer in producers for chunk in producer["chunks"]]
    atomic_json(destination/"report_input_index.json", {"plans":plans, "chunks":raw_index, "unexpected":unexpected})
    _write_analysis(destination, manifest, producers, frontier, costs, pareto, confidence)
    figures = _plots(destination, frontier, costs, producers) if make_plots else []
    receipt = {"status":"PASS" if not unexpected and not any(p["issues"] for p in producers) else "INVALID_EVIDENCE_REPORTED",
               "source_sha256":sha256_file(Path(__file__).resolve()), "manifest_sha256":sha256_file(root/"manifest.json"),
               "coverage_plan_sha256":sha256_file(coverage_file) if coverage_file.exists() else None,
               "plans":plans, "unique_physical_attempts":confidence["unique_physical_attempts"],
               "paired_policy_outputs":confidence["paired_policy_outputs"], "duplicate_replays_excluded":confidence["duplicate_replays_excluded"],
               "producer_status_counts":dict(__import__("collections").Counter(p["status"] for p in producers)),
               "figures":figures, "runtime_seconds":time.monotonic()-started,
               "resampling":False, "native_timing":"OPEN", "physical_CS_calibration":"UNAVAILABLE",
               "generated_files":{path.name:sha256_file(path) for path in destination.iterdir()
                    if path.is_file() and path.name in {"frontier.csv","no_correction_comparison.csv","costs.csv","pareto.csv",
                       "coverage_status.csv","frontier_summary.csv","supported_choices.csv","service_model.csv","residual_tail.csv","quality_samples.jsonl.gz",
                       "confidence.json","report_input_index.json","RESULT_ANALYSIS.md"}}}
    atomic_json(destination/"reporting_receipt.json", receipt)
    return receipt


def _write_analysis(destination: Path, manifest: dict[str,Any], producers: list[dict[str,Any]],
                    frontier: list[dict[str,Any]], costs: list[dict[str,Any]], pareto: list[dict[str,Any]],
                    confidence: dict[str,Any]) -> None:
    confirmed = [row for row in frontier if row["policy"] == "P0" and row["target_evidence"] == "SUPPORTED_POINTWISE"]
    lines = ["# Actual SEC/TEC architecture frontier", "", f"Campaign status recorded by controller: **{manifest.get('status','UNKNOWN')}**.", "",
             f"Saved-run independent audit status: **{manifest.get('postrun_audit_status','PENDING_OR_NOT_REQUESTED')}**. "
             "[Audit receipt, when completed](postrun_audit_receipt.json).", "",
             f"Read {confidence['unique_physical_attempts']:,} unique joint simulated producer attempts and {confidence['paired_policy_outputs']:,} paired policy outputs; "
             f"excluded {confidence['duplicate_replays_excluded']:,} duplicate replays from sample counts.", "",
             "Primary population is the named 4096×4096 synthetic signed-INT8 population. Any 1024² diagnostic is reported separately and cannot prune a 4K candidate. "
             "Rates are conditional on the explicitly declared graph-IID channel and healthy boundaries. Graph-derived CS-1/CS-2 probabilities are transfer proxies, "
             "not physical calibration or correlated-chip error models. MAJ3-only lowering is distinct from MVDRAM's native MAJ3/MAJ5 implementation.", "",
             "Each final quality decision recomputes E=Σ(yhat−y)² and Q=Σy² in exact integers. The three thresholds are 10000E≤Q, 2500E≤Q, and 10000E≤9Q; "
             "Q=0 requires E=0. Gold is evaluation-only. DUE, exact restoration, wrong acceptance and numerical quality have separate denominators and counters.", "",
             "[residual_tail.csv](residual_tail.csv) records final-output coordinate counts, sign disagreements excluding zero-valued pairs, maximum absolute error, "
             "counts of |e|≥2^8/2^16/2^24, and the MSB histogram of nonzero absolute residuals. These are OUTPUT residual tails, "
             "not physical fault-plane attribution. They come from the same final-error loop and CRC/EOF-checked source streams, without another raw pass.", "",
             "One-sided lower and upper confidence bounds each use exact 95% Clopper–Pearson coverage. A separate central 95% interval is also supplied. "
             "Only complete, valid, independently frozen confirmation cells at n=2000 receive pointwise support/exclusion labels. Pilot32 and refinement128 remain exploratory. "
             "A 1% supported cell also supports its 2% and 3% cuts for that same frozen cell; independently selected cells remain separate comparisons. "
             "No simultaneous multi-cell guarantee is claimed. An unresolved cell is not evidence that it fails the target.", "",
             "## Heldout supported operating points", "",
             "| Producer | Architecture / schedule | Code | g | B | L | p | ε | Successes/n | One-sided lower95 |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in confirmed:
        lines.append(f"| {row['job_id']} | {row['architecture']} / {row['schedule']} | {row['producer_code']} | {row['g']} | {row['B']} | "
                     f"{row['L']} | {row['p']} | {row['epsilon_percent']}% | {row['successes']}/{row['n']} | {row['lower_one_sided_95']:.8f} |")
    if not confirmed:
        lines.append("| No supported heldout operating point in the completed declared cells | NA | NA | NA | NA | NA | NA | NA | NA | NA |")
    lines += ["", "## Coverage and exclusions", "",
              "[coverage_status.csv](coverage_status.csv) retains all planned complete, partial, not-started and declared unavailable/not-admitted candidates. "
              "[frontier.csv](frontier.csv) preserves every measured M0/M1/P0 row and all three epsilon cuts, including negative outcomes. "
              "[no_correction_comparison.csv](no_correction_comparison.csv) compares paired attempts without requiring M0 failure. "
              "M0 has no intrinsic ECC grouping; producer_g is retained solely to identify its companion. M1 and P0 feedback paths can diverge and are separate counterfactual states.", "",
              "For prefix-feedback and checked-hierarchical producers, P0 returns the entire original raw tuple when a candidate patch cannot be materialized in the declared signed physical words, "
              "as well as on decoder DUE. Decoder CORRECTED status and feedback_unmaterializable are separate raw counters; a mathematically corrected but unmaterializable patch is not silently clamped or partially written. "
              "Fresh external-merge and MVDRAM reconstructed/plane correction instead use the declared checked-integer128 external correction path without that physical feedback constraint. "
              "These policies are frozen in each profile and are not treated as an identical unconstrained P0 across architectures.", "",
              "[frontier_summary.csv](frontier_summary.csv) reports the largest confirmed *tested* L per g and smallest confirmed *tested* g per L, within each exact context. "
              "It does not interpolate, assume monotonicity, declare an untested maximum, or compare different populations/channels/shapes. "
              "SEC is preferred among target-supported choices; TEC remains a measured cost alternative. No universal preferred architecture is selected by this report.", "",
              "[supported_choices.csv](supported_choices.csv) gives cost-only nondominance after target support, with explicit SEC-first and TEC-fallback/alternative labels. "
              "It also retains supported M0/M1 choices. Its cross-architecture comparison holds the input/channel/epsilon fixed and labels architecture/schedule changes as design alternatives; "
              "the paired table is required to isolate an ECC benefit. No configuration is selected merely to force M0 failure.", "",
              "## Measured costs and unresolved mapping", "",
              "[costs.csv](costs.csv) uses saved per-policy counters, including observed zeros. Missing counters are NA and listed explicitly; they are never free work. "
              "Normal syndrome work, alarm solving/rechecks, source/check storage and generation, capture, intermediate reads, full-state feedback, "
              "external weighted/chunk merges, scratch and logical versus allocated footprints remain distinct. B is physical chunk size; L>B can reduce decisions without reducing B-chunk capture. "
              "Serial fixed-final width, serial growing-prefix width and balanced-tree growing-level width remain separate schedule identifiers. "
              "A topology/width effect is not native log-depth latency.", "",
              "[pareto.csv](pareto.csv) lists nondominated candidates only on its explicitly named measured cost axes and the pointwise lower-quality bound. "
              "Missing movement/queue/allocation fields prevent an all-in cost claim. No implicit scalar hardware price, native throughput, synthesized area, "
              "or real-model accuracy/PPL result is supplied. [service_model.csv](service_model.csv) shows an explicitly hypothetical normal-term/bandwidth capacity grid "
              "at named offered GEMV rates. It reports required bandwidth and normal/solve-support demand, a normal-service lower bound and a throughput upper bound "
              "from named resources only. Spare normal capacity is not a queue-stability guarantee; full alarm service, queue delay and peak buffers remain OPEN "
              "without a calibrated solver and arrival/service trace. These MODEL sensitivities are not native observations.", "",
              "## Reproduction and integrity", "",
              "Use the campaign launcher and immutable stage plans for identical-seed replay. [report_input_index.json](report_input_index.json) records raw paths, hashes, gzip-EOF/CRC status "
              "and exact completed IDs. [confidence.json](confidence.json) records statistical rules. [reporting_receipt.json](reporting_receipt.json) identifies this reporter and generated files. "
              "The reporter does not simulate, resample, change saved raw records or fill missing outcomes. "
              "A completed bounded functional campaign does not complete the physical-CS/native/real-model research frontier.", ""]
    atomic_text(destination/"RESULT_ANALYSIS.md", "\n".join(lines))


def refresh_status(run_dir: str | Path) -> dict[str,Any]:
    """Refresh metadata after the independent audit; no raw pass or new statistics."""
    root=Path(run_dir).resolve(strict=True)
    manifest=_load(root/"manifest.json")
    path=root/"RESULT_ANALYSIS.md"
    if not path.exists():
        raise FileNotFoundError("cannot refresh a missing generated analysis")
    lines=path.read_text().splitlines()
    for index,line in enumerate(lines):
        if line.startswith("Campaign status recorded by controller:"):
            lines[index]=f"Campaign status recorded by controller: **{manifest.get('status','UNKNOWN')}**."
        elif line.startswith("Saved-run independent audit status:"):
            lines[index]=f"Saved-run independent audit status: **{manifest.get('postrun_audit_status','PENDING_OR_NOT_REQUESTED')}**. "\
                          "[Audit receipt, when completed](postrun_audit_receipt.json)."
    atomic_text(path,"\n".join(lines)+"\n")
    receipt=_load(root/"reporting_receipt.json")
    receipt["manifest_at_status_refresh_sha256"]=sha256_file(root/"manifest.json")
    receipt["final_controller_status"]=manifest.get("status")
    receipt["postrun_audit_status"]=manifest.get("postrun_audit_status")
    receipt["postrun_audit_receipt_sha256"]=sha256_file(root/"postrun_audit_receipt.json") if (root/"postrun_audit_receipt.json").is_file() else None
    receipt["status_refresh_resampling"]=False
    receipt["generated_files"]["RESULT_ANALYSIS.md"]=sha256_file(path)
    atomic_json(root/"reporting_receipt.json",receipt)
    return receipt


def _plots(destination: Path, frontier: list[dict[str, Any]], costs: list[dict[str, Any]],
           producers: list[dict[str,Any]]) -> list[dict[str,Any]]:
    """Static figures use only measured rows; untested intervals remain absent."""
    if not frontier:
        return []
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figures = destination/"figures"
    figures.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for row in frontier:
        if row["stage"] in ("pilot", "refinement", "confirmation"):
            context = (row["stage"], _context(row["profile"]), row["epsilon_percent"])
            groups[canonical(context)].append(row)
    receipts = []
    colors = {"M0":"black", "M1":"#888888", "SEC":"#0072B2", "TEC":"#D55E00"}
    by_cost = {(row["stage"],row["job_id"],row["policy"]):row for row in costs}
    by_producer={(producer["stage"],producer["job_id"]):producer for producer in producers}
    def savefig(fig, path):
        temporary=path.with_name("."+path.name+".partial")
        fig.savefig(temporary,format="png",dpi=125)
        plt.close(fig)
        with temporary.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(temporary,path)
        directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    def series_name(row):
        tag=row["policy"] if row["policy"]!="P0" else row["producer_code"]
        if row["policy"]=="M0":
            return f"M0 (no intrinsic g; paired {row['producer_code']} g{row['producer_g']}) B{row['B']}",tag
        if row["policy"]=="M1":
            return f"M1 {row['producer_code']} g{row['producer_g']} B{row['B']}",tag
        return f"{tag} g{row['producer_g']} B{row['B']}",tag
    for group_key, rows in groups.items():
        group_id = hashlib.sha256(group_key.encode()).hexdigest()[:16]
        stage, context, epsilon = json.loads(group_key)
        title = f"{stage}: {context.get('architecture')} / {context.get('schedule')}\n{context.get('M')}×{context.get('N')}, "
        title += f"{context.get('input_family')}, p={context.get('p')}, ε={epsilon}%"
        fig, axes = plt.subplots(1,2,figsize=(13,4.8), constrained_layout=True)
        series = defaultdict(list)
        for row in rows:
            # Baselines are deliberately left paired to their producer; identical
            # companions are not summed to create a larger apparent n.
            label,tag=series_name(row)
            series[(label,tag)].append(row)
        for (label,tag), values in sorted(series.items()):
            values = sorted((value for value in values if value["n"]), key=lambda value:value["L"])
            if not values:
                continue
            x = [value["L"] for value in values]
            y = [value["success_rate"] for value in values]
            low = [value["lower_one_sided_95"] for value in values]
            high = [value["upper_one_sided_95"] for value in values]
            axes[0].errorbar(x,y,yerr=([a-b for a,b in zip(y,low)],[a-b for a,b in zip(high,y)]),
                             fmt="o",linestyle="none",markersize=4,capsize=2,label=label,
                             color=colors.get(tag,"#009E73"),alpha=.8)
            for value in values:
                cost=by_cost[(value["stage"],value["job_id"],value["policy"])]
                maj,capture=cost.get("MAJ_mean"),cost.get("capture_field_bytes_mean")
                if maj is not None and capture is not None:
                    axes[1].scatter(maj,capture,c=[value["success_rate"]],vmin=0,vmax=1,cmap="viridis",
                                    marker="o" if tag in ("SEC","TEC") else "x",s=35)
        axes[0].axhline(.99,color="black",ls=":",lw=.8,label="99% target; heldout labels only in CSV")
        axes[0].set(xlabel="Tested logical decision interval L",ylabel="Final-output quality success probability",ylim=(-.025,1.025))
        axes[0].set_xscale("log",base=2)
        if len(series)<=16:
            axes[0].legend(fontsize=6,loc="lower left")
        axes[1].set(xlabel="Measured active MAJ bit-sites per GEMV",ylabel="Measured field-rounded capture bytes per GEMV")
        axes[1].set_title("Cost cloud colored by measured success; unmeasured = absent",fontsize=8)
        fig.suptitle(title+"\nPoints only; one-sided95 bounds; exploratory cells are not certification",fontsize=9)
        path=figures/f"quality_cost_{group_id}.png"
        savefig(fig,path)
        receipts.append({"path":str(path.relative_to(destination)),"sha256":sha256_file(path),"context":json.loads(group_key),
                         "rows":len(rows),"untested_values":"absent; no interpolation or zero fill"})
        # A categorical tested-L grid displays untested cells as white NA.  Each
        # baseline row retains its own companion rather than pooling counts.
        import numpy as np
        row_names=sorted(series)
        ells=sorted({row["L"] for row in rows})
        values=np.full((len(row_names),len(ells)),np.nan)
        cells={}
        for row in rows:
            row_key=series_name(row)
            index=(row_names.index(row_key),ells.index(row["L"]))
            if index in cells:
                raise ValueError("ambiguous heatmap cell; semantic profile fields need separate context")
            cells[index]=row
            if row["n"]:
                values[index]=row["success_rate"]
        fig,ax=plt.subplots(figsize=(max(8,min(22,len(ells)*1.1)),max(3,min(20,len(row_names)*.58))),constrained_layout=True)
        cmap=plt.get_cmap("viridis").copy()
        cmap.set_bad("white")
        im=ax.imshow(np.ma.masked_invalid(values),vmin=0,vmax=1,cmap=cmap,aspect="auto")
        ax.set_xticks(range(len(ells)),labels=ells)
        ax.set_yticks(range(len(row_names)),labels=[name for name,_ in row_names],fontsize=7)
        for i in range(len(row_names)):
            for j in range(len(ells)):
                row=cells.get((i,j))
                if row is None or not row["n"]:
                    text_value="NA"
                else:
                    evidence=row["target_evidence"]
                    flag=" C99" if evidence=="SUPPORTED_POINTWISE" else " X99" if evidence=="EXCLUDED_POINTWISE" else " U99" if evidence=="UNRESOLVED_POINTWISE" else " P" if not row["batch_complete"] else " D"
                    text_value=f"{100*row['success_rate']:.2f}%\n{row['successes']}/{row['n']}{flag}"
                ax.text(j,i,text_value,ha="center",va="center",fontsize=6,
                        color="white" if row is not None and row["n"] and row["success_rate"]<.65 else "black")
        ax.set_xlabel("Tested logical L (categorical; no interpolation)")
        ax.set_title(title+"\nC99/X99/U99 = pointwise heldout support/exclusion/unresolved; D=discovery, P=partial; NA≠0",fontsize=8)
        fig.colorbar(im,ax=ax,label="Measured quality success fraction",shrink=.8)
        path=figures/f"heatmap_{group_id}.png"
        savefig(fig,path)
        receipts.append({"path":str(path.relative_to(destination)),"sha256":sha256_file(path),"context":json.loads(group_key),
                         "rows":len(rows),"kind":"tested_L_heatmap","missing":"white NA; observed zero remains measured zero",
                         "M0":"paired baselines retained separately; no intrinsic ECC g and no pooling"})
        if epsilon==1:
            # Empirical tails use every saved final residual, including failures.
            # Infinite E2 (Q0/E>0) stays in n but not at a fabricated finite x.
            fig,ax=plt.subplots(figsize=(8.5,4.5),constrained_layout=True)
            tags=set()
            inf_count=0
            for row in rows:
                producer=by_producer[(row["stage"],row["job_id"])]
                measurements=[sample["metrics"][row["policy"]] for sample in producer["samples"].values()]
                observed=sorted(entry["E2"] for entry in measurements if entry["E2"] is not None)
                inf_count+=sum(entry["E2_infinite"] for entry in measurements)
                if not measurements or not observed:
                    continue
                _,tag=series_name(row)
                tags.add(tag)
                ax.step(observed,[(index+1)/len(measurements) for index in range(len(observed))],
                        where="post",color=colors.get(tag,"#009E73"),alpha=.45,lw=.9)
            for cut in (.01,.02,.03):
                ax.axvline(cut,color="black",ls=":",lw=.6)
            from matplotlib.lines import Line2D
            ax.legend(handles=[Line2D([0],[0],color=colors.get(tag,"#009E73"),label=tag) for tag in sorted(tags)],fontsize=8)
            ax.set_xscale("symlog",linthresh=1e-5)
            ax.set(xlabel="Final relative L2 residual E2 (numeric residual; returned flag scored separately)",
                   ylabel="Empirical cumulative fraction of each fixed cell",ylim=(0,1.01))
            ax.set_title(title.rsplit(", ε=",1)[0]+f"\nAll measured cells shown separately; infinite E2 policy outputs={inf_count}",fontsize=8)
            path=figures/f"E2_ecdf_{group_id}.png"
            savefig(fig,path)
            receipts.append({"path":str(path.relative_to(destination)),"sha256":sha256_file(path),"context":json.loads(group_key),
                             "kind":"exact_empirical_E2_CDF","resampling":False,"infinite_policy_outputs":inf_count})
    atomic_json(figures/"index.json", receipts)
    return receipts


def selftest() -> dict[str, Any]:
    assert exact_bounds(0, 0) == {"lower_one_sided_95": 0.0, "upper_one_sided_95": 1.0,
                                  "lower_two_sided_95": 0.0, "upper_two_sided_95": 1.0}
    assert abs(exact_bounds(2000, 2000)["lower_one_sided_95"] - 0.05**(1/2000)) < 1e-13
    assert abs(exact_bounds(0, 2000)["upper_one_sided_95"] - (1-0.05**(1/2000))) < 1e-13
    assert quality(0, 0, 1) and not quality(1, 0, 3)
    assert quality(1, 10000, 1) and not quality(1, 9999, 1)
    assert quality(1, 2500, 2) and not quality(1, 2499, 2)
    assert quality(9, 10000, 3) and not quality(10, 10000, 3)
    assert quality(10**100, 10000*10**100, 1)
    assert target_evidence(exact_bounds(2000, 2000), True) == "SUPPORTED_POINTWISE"
    assert target_evidence(exact_bounds(32, 32), False) == "EXPLORATORY_OR_PARTIAL"
    assert target_evidence(exact_bounds(0, 2000), True) == "EXCLUDED_POINTWISE"
    candidates = [{"id": "a", "cost": 1, "q": .9}, {"id": "b", "cost": 2, "q": .8},
                  {"id": "c", "cost": 2, "q": 1.0}, {"id": "missing", "cost": None, "q": 1.0}]
    assert {r["id"] for r in nondominated(candidates, ("cost",), "q")} == {"a", "c"}
    with tempfile.TemporaryDirectory() as temporary:
        path = Path(temporary)/"report.json"
        atomic_json(path, {"integer_seed": 2**64-1, "missing": None})
        assert json.loads(path.read_text())["integer_seed"] == 2**64-1
    zero = policy_metrics({"gold": [0], "outputs": {"M0": [0], "P0": [1]}})
    assert zero["M0"]["success1"] and not zero["P0"]["success3"]
    assert zero["P0"]["E2"] is None and zero["P0"]["E2_infinite"]
    large = policy_metrics({"gold": [10**20], "policies": {"P0": {"output": [10**20+10**18]}}})
    assert large["P0"]["success1"] and large["P0"]["squared_error"] == 10**36
    scalar = policy_metrics({"policies": {"P0": {"squared_error": 1, "squared_norm": 10000}}})
    assert scalar["P0"]["success1"] and scalar["P0"]["sign_mismatches"] is None
    hand=vector_metrics([-1,1,5,257,65537,16777217,7],[1,-1,0,1,1,1,7])
    assert hand["coordinates"]==7 and hand["output_sign_disagreements_excluding_zeros"]==2
    assert hand["sign_nonzero_pair_coordinates"]==6 and hand["Linf_absolute"]==2**24
    assert hand["error_msb_histogram"]=={"1":2,"2":1,"8":1,"16":1,"24":1}
    assert [hand[f"absolute_residual_ge_2pow{bit}_coordinates"] for bit in (8,16,24)]==[3,2,1]
    try:
        policy_metrics({"gold": [100], "policies": {"P0": {"output": [100], "squared_error": 1}}})
    except ValueError:
        pass
    else:
        raise AssertionError("mismatched scalar/vector record was accepted")
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)/"run"
        root.mkdir()
        atomic_json(root/"manifest.json", {"status":"DONE_BOUNDED"})
        profile = {"architecture":"test_tree", "schedule":"balanced_tree_growing_level_width", "M":2,"N":2,
                   "g":2,"t":1,"code":"SEC","code_hash":"fixture", "B":1,"L":1,"p":1.7e-6,
                   "fault_profile":"graph_iid_fixture","input_family":"signed_INT8_fixture", "MAJ3_only":True,
                   "healthy_boundary":["source","external"]}
        ids=list(range(2000))
        seeds=[{"W":2**64-1,"x":trial,"fault":trial+3} for trial in ids]
        plan={"jobs":[{"job_id":"producer0","profile":profile,"attempts":2000,"trial_ids":ids,
                       "seed_namespace":"independent_confirmation", "policies":["M0","M1","P0"]}]}
        atomic_json(root/"confirmation/plan.json", plan)
        directory=root/"confirmation/jobs/producer0-000000"
        directory.mkdir(parents=True)
        cfg={"job_id":"producer0","producer_id":"producer0", "profile":profile,
             "seed_namespace":"independent_confirmation","trial_ids":ids,"seeds":seeds}
        atomic_json(directory/"config.json",cfg)
        with gzip.open(directory/"trials.jsonl.gz","wt") as stream:
            for trial in ids:
                entry={"trial_id":trial,"trial":trial,"seeds":seeds[trial],"gold":[100,200],
                       "outputs":{"M0":[0,0],"M1":[0,0],"P0":[100,200]},
                       "policy_costs":{label:{"MAJ":10 if label=="M0" else 20,"capture_field_bytes":4,
                                                  "normal_verification_terms":0 if label=="M0" else 4}
                                       for label in ("M0","M1","P0")},
                       "counters":{label:{"DUE":1 if label=="P0" and trial==0 else 0}
                                   for label in ("M0","M1","P0")},
                       "fixture_W_hash":"Wfixture","fixture_x_hash":"xfixture"}
                stream.write(canonical(entry)+"\n")
        result={"job_id":"producer0","producer_id":"producer0","chunk_id":"producer0-000000",
                "profile":profile,"stage":"confirmation","seed_namespace":"independent_confirmation",
                "planned_attempts":2000,"completed_attempts":2000,"trial_ids":ids,"completed_trial_ids":ids,
                "status":"DONE","trial_file":"trials.jsonl.gz","raw_sha256":sha256_file(directory/"trials.jsonl.gz")}
        atomic_json(directory/"result.json",result)
        hashes={str(path.relative_to(root)):sha256_file(path) for path in root.rglob("*") if path.is_file()}
        report=Path(temporary)/"output"
        receipt=aggregate(root,report,make_plots=True)
        assert receipt["status"]=="PASS" and receipt["unique_physical_attempts"]==2000
        assert receipt["paired_policy_outputs"]==6000
        assert len(receipt["figures"])==7
        assert all((report/item["path"]).is_file() for item in receipt["figures"])
        cf=json.loads((report/"confidence.json").read_text())
        assert sum(row["target_evidence"]=="SUPPORTED_POINTWISE" for row in cf["rows"])==3
        assert all(sha256_file(root/path)==digest for path,digest in hashes.items())
        cc=list(csv.DictReader((report/"costs.csv").open()))
        assert all(row["feedback_field_bytes_mean"]=="NA" for row in cc)
        assert all(row["counter.DUE_sum"]==("1" if row["policy"]=="P0" else "0") for row in cc)
        tails={row["policy"]:row for row in csv.DictReader((report/"residual_tail.csv").open())}
        assert tails["M0"]["coordinate_count"]=="4000" and tails["M0"]["maximum_absolute_error"]=="200"
        assert tails["M0"]["output_sign_disagreements_excluding_zeros"]=="0"
        assert json.loads(tails["M0"]["absolute_error_MSB_histogram"])=={"6":2000,"7":2000}
        assert tails["M0"]["absolute_error_ge_2pow8_count"]=="0"
        assert tails["P0"]["source_CRC_EOF_verified_all_read_streams"]=="True"
        (directory/"result.json").unlink()
        missing=aggregate(root,Path(temporary)/"missing",make_plots=False)
        assert missing["producer_status_counts"]=={"PARTIAL":1}
        assert not any(row["confirmation_eligible"] for row in json.loads((Path(temporary)/"missing/confidence.json").read_text())["rows"])
        atomic_json(directory/"result.json",result)
        # Completed64 under a frozen2000 producer is explicitly partial even
        # when its smaller chunk has a valid DONE receipt.
        subset=ids[:64]
        cfg["trial_ids"]=subset
        cfg["seeds"]=seeds[:64]
        atomic_json(directory/"config.json",cfg)
        with gzip.open(directory/"trials.jsonl.gz","rt") as stream:
            saved_lines=list(stream)
        with gzip.open(directory/"trials.jsonl.gz","wt") as stream:
            stream.writelines(saved_lines[:64])
        result.update(planned_attempts=64,completed_attempts=64,trial_ids=subset,completed_trial_ids=subset,
                      raw_sha256=sha256_file(directory/"trials.jsonl.gz"))
        atomic_json(directory/"result.json",result)
        partial=aggregate(root,Path(temporary)/"partial",make_plots=False)
        assert partial["producer_status_counts"]=={"PARTIAL":1}
        cf=json.loads((Path(temporary)/"partial/confidence.json").read_text())
        assert all(row["n"]==64 and not row["confirmation_eligible"] for row in cf["rows"])
        assert all(row["target_evidence"]=="EXPLORATORY_OR_PARTIAL" for row in cf["rows"])
        # An interrupted backend intentionally keeps the .gz.partial filename.
        raw_partial=directory/"trials.jsonl.gz.partial"
        (directory/"trials.jsonl.gz").rename(raw_partial)
        result.update(status="PARTIAL",trial_file=raw_partial.name,raw_sha256=sha256_file(raw_partial))
        atomic_json(directory/"result.json",result)
        suffix=aggregate(root,Path(temporary)/"suffix",make_plots=False)
        assert suffix["status"]=="PASS" and suffix["producer_status_counts"]=={"PARTIAL":1}
        preserved=raw_partial.read_bytes()
        raw_partial.write_bytes(preserved[:-8])
        result["raw_sha256"]=sha256_file(raw_partial)
        atomic_json(directory/"result.json",result)
        damaged=aggregate(root,Path(temporary)/"damaged",make_plots=False)
        assert damaged["status"]=="INVALID_EVIDENCE_REPORTED"
        assert damaged["producer_status_counts"]=={"INVALID_EVIDENCE":1}
        raw_partial.write_bytes(preserved)
        result["raw_sha256"]=sha256_file(raw_partial)
        atomic_json(directory/"result.json",result)
        import shutil
        replay=directory.with_name("producer0-replay")
        shutil.copytree(directory,replay)
        duplicate=aggregate(root,Path(temporary)/"duplicate",make_plots=False)
        assert duplicate["status"]=="PASS" and duplicate["unique_physical_attempts"]==64
        assert duplicate["duplicate_replays_excluded"]==64
        # Different semantic fault-stream receipts cannot masquerade as identical
        # replays merely because final vectors happened to match.
        replay_rows=[json.loads(line) for line in gzip.decompress((replay/raw_partial.name).read_bytes()).decode().splitlines()]
        replay_rows[0]["policy_fault_hashes"]={"M0":"different-event-stream"}
        (replay/raw_partial.name).write_bytes(gzip.compress("".join(canonical(row)+"\n" for row in replay_rows).encode()))
        replay_result=_load(replay/"result.json")
        replay_result["raw_sha256"]=sha256_file(replay/raw_partial.name)
        atomic_json(replay/"result.json",replay_result)
        divergent=aggregate(root,Path(temporary)/"divergent",make_plots=False)
        assert divergent["status"]=="INVALID_EVIDENCE_REPORTED"
    return {"status": "PASS", "scope": "statistical and TemporaryDirectory schema/atomic report tests", "groups": 24}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--no-plots", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest(), indent=2))
    elif args.run:
        print(json.dumps(aggregate(args.run,args.output,not args.no_plots), indent=2))
    else:
        parser.error("--run or --selftest required")
