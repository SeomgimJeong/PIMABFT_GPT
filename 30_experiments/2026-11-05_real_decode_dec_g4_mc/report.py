#!/usr/bin/env python3
"""Read-only reduction of completed fixed-W/x fault trials; writes report/ only.

No simulation, model timing, RTL, networking, or package installation happens here.
Public API: report_run(run_path, final=False).  The raw result files are immutable.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import fcntl
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import tempfile

POLICIES = ("M0", "M1", "P0")
CUTS = (1, 2, 3)
SCHEMA = "fixed_real_decode_fault_report_v1"
COUNTER_DEFINITIONS = {
    "decoder_CORRECTED": "Decoder CORRECTED decisions before the physical-width materialization gate; not a count of true repairs.",
    "decoder_DUE": "Decoder DUE decisions; the entire received DATA+CHECK tuple is retained, with no retry.",
    "miscorrected": "A CORRECTED candidate differs from the clean evaluation-only tuple; includes inherited wrong state and is scored before materialization.",
    "wrong_accepted": "A non-DUE decoder candidate differs from the clean evaluation-only tuple; a candidate diagnostic, not necessarily a physical feedback commit.",
    "published_wrong_tuples": "The actual committed/fallback tuple differs from the clean evaluation-only tuple.",
    "feedback_unmaterializable": "A CORRECTED candidate does not fit a physical field width; the entire raw tuple is retained.",
    "physical_raw_fallbacks": "Whole-tuple raw fallbacks caused by DUE or an unmaterializable candidate.",
    "full_tuple_feedbacks": "Actual atomic DATA+CHECK correction feedback commits.",
    "inherited_sum_outside_nominal_word": "An exact sum of the actual inherited child words lies outside its nominal parent signed word BEFORE fresh MAJ faults; physical-width arithmetic wraps it. This is a finite-width diagnostic, not a new fault, and is separate from feedback materialization.",
    "inherited_DATA_sum_outside_nominal_word": "DATA-role inherited sums outside their nominal physical signed word.",
    "inherited_CHECK_sum_outside_nominal_word": "CHECK-role inherited sums outside their nominal physical signed word.",
    "checked_merge_inherited_wraps": "Inherited wraps at checked merges, classified by the backend.",
    "unchecked_reduction_inherited_wraps": "Inherited wraps inside unchecked reductions, classified by the backend.",
}


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _atomic(path, write, binary=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="." + path.name + ".", dir=path.parent)
    try:
        mode = "wb" if binary else "w"
        with os.fdopen(fd, mode, **({} if binary else {"encoding": "utf-8", "newline": ""})) as f:
            write(f)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _write_json(path, data):
    _atomic(path, lambda f: json.dump(data, f, indent=2, sort_keys=True, allow_nan=False))


def _write_csv(path, rows, fields):
    def write(f):
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    _atomic(path, write)


def _integer(v, label):
    if isinstance(v, bool) or not (isinstance(v, int) or isinstance(v, str) and re.fullmatch(r"-?\d+", v)):
        raise ValueError(f"{label} must be an exact JSON integer or decimal integer string")
    return int(v)


def _local(root, name):
    p = (root / str(name)).resolve()
    if not p.is_relative_to(root):
        raise ValueError(f"job path escapes its run root: {name}")
    return p


def _quantile(values, q):
    """Type-7 empirical quantile, interpolating the reported L2 values."""
    if not values:
        return None
    a = sorted(values)
    x = (len(a) - 1) * q
    i = int(x)
    return a[i] if i + 1 == len(a) else a[i] * (1 - (x - i)) + a[i + 1] * (x - i)


def _distribution(values):
    if not values:
        return {k: None for k in ("mean", "median", "P90", "P95", "P99", "max")}
    return dict(mean=math.fsum(values) / len(values), median=_quantile(values, .5),
                P90=_quantile(values, .9), P95=_quantile(values, .95),
                P99=_quantile(values, .99), max=max(values))


def _binomial_cdf(k, n, p):
    if k < 0:
        return 0.
    if k >= n or p == 0:
        return 1.
    if p == 1:
        return 0.
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
            + i * math.log(p) + (n - i) * math.log1p(-p) for i in range(k + 1)]
    m = max(logs)
    return min(1., math.exp(m) * math.fsum(math.exp(v - m) for v in logs))


def _cp_fallback(k, n, alpha=.05):
    def inverse_cdf(k0, target):
        lo, hi = 0., 1.
        for _ in range(65):
            mid = (lo + hi) / 2
            if _binomial_cdf(k0, n, mid) > target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    return (0. if k == 0 else inverse_cdf(k - 1, 1 - alpha),
            1. if k == n else inverse_cdf(k, alpha))


def clopper_pearson(k, n):
    """Two separately pointwise, one-sided 95% exact binomial bounds."""
    if not 0 <= k <= n:
        raise ValueError("invalid binomial counts")
    if n == 0:
        return None, None
    try:
        from scipy.special import betaincinv
        return (0. if k == 0 else float(betaincinv(k, n - k + 1, .05)),
                1. if k == n else float(betaincinv(k + 1, n - k, .95)))
    except ImportError:
        return _cp_fallback(k, n)


class _HashReader(io.RawIOBase):
    """Hash compressed bytes during the same strict gzip/CRC read."""
    def __init__(self, raw):
        self.raw = raw
        self.h = hashlib.sha256()

    def readable(self):
        return True

    def read(self, size=-1):
        data = self.raw.read(size)
        self.h.update(data)
        return data

    def readinto(self, buffer):
        data = self.read(len(buffer))
        buffer[:len(data)] = data
        return len(data)


def _add_counter(target, policy, key, value):
    value = _integer(value, f"{policy}.{key}")
    if value < 0:
        raise ValueError("negative unsigned counter/cost")
    item = target.setdefault(policy, {}).setdefault(key, [0, 0, 0])
    item[0] += value
    item[1] += bool(value)
    item[2] = max(item[2], value)


def _read_job(root, job, out, final, report_sha):
    """Cache only completed immutable jobs; vectors never enter the cache."""
    path = _local(root, job["trial_file"])
    status_path = _local(root, job["status_file"])
    execution = _json(status_path)
    if execution.get("status") != "DONE" or execution.get("returncode") != 0:
        raise ValueError("job is not a completed zero-returncode execution")
    count, start = int(job["count"]), int(job["start"])
    if int(execution.get("complete_trials", -1)) != count:
        raise ValueError("execution complete_trials differs from the declared job count")
    st = path.stat()
    fingerprint = [st.st_size, st.st_mtime_ns, st.st_ino]
    config_paths = [job[k] for k in ("config", "config_file", "config_path") if job.get(k)]
    if job.get("directory"):
        automatic_config = _local(root, job["directory"]) / "config.json"
        if automatic_config.is_file():
            config_paths.append(str(automatic_config.relative_to(root)))
    config_paths = sorted(set(config_paths))
    seed_binding = {}
    for config_path in config_paths:
        config = _json(_local(root, config_path))
        if config.get("profile", {}).get("L", int(job["L"])) != int(job["L"]):
            raise ValueError("job config profile L differs from its declared job")
        if "trial_ids" in config and "seeds" in config:
            ids, seeds = config["trial_ids"], config["seeds"]
            if isinstance(seeds, dict):
                pairs = [(i, seeds[str(i)]) for i in ids]
            else:
                if len(ids) != len(seeds):
                    raise ValueError("job config seed table shape mismatch")
                pairs = list(zip(ids, seeds))
            if set(ids) != set(range(start, start + count)):
                raise ValueError("job config trial IDs differ from its declared range")
            for i, seeds in pairs:
                if i in seed_binding and seed_binding[i] != seeds:
                    raise ValueError("conflicting predetermined job seed tables")
                seed_binding[i] = seeds
    binding = dict(schema=SCHEMA, report_source_sha256=report_sha, job=job,
                   execution_sha256=_sha(status_path),
                   configs={v: _sha(_local(root, v)) for v in config_paths},
                   fingerprint=fingerprint)
    # Keep the cache identity stable across output-stat changes: a completed file
    # changing is an error, rather than permission to silently build a new cache.
    cache_identity = {k: v for k, v in binding.items() if k != "fingerprint"}
    cache_key = hashlib.sha256(json.dumps(cache_identity, sort_keys=True).encode()).hexdigest()
    cache_path = out / "cache" / (cache_key + ".json.gz")
    if cache_path.exists():
        with gzip.open(cache_path, "rt", encoding="utf-8") as f:
            result = json.load(f)
        if result["binding"] != binding:
            raise ValueError("completed-job cache binding mismatch")
        if not final or _sha(path) == result["trial_file_sha256"]:
            result["cache_verification"] = "SHA256_BYTES_VERIFIED" if final else "UNCHANGED_COMPLETED_OUTPUT_STAT_FINGERPRINT"
            return result
        raise ValueError("previously completed trial file changed after its cache was written")
    result = dict(binding=binding, trials=[], counters={}, policy_costs={},
                  fixture_key=str(job["fixture_key"]), L=int(job["L"]),
                  trial_file=str(path.relative_to(root)), execution=execution)
    fixture_binding = None
    seen = set()
    with open(path, "rb") as raw:
        hashed = _HashReader(raw)
        with gzip.GzipFile(fileobj=hashed, mode="rb") as zipped:
            with io.TextIOWrapper(zipped, encoding="utf-8") as f:
                for line_number, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    if record.get("record_type", "trial") != "trial":
                        continue
                    trial_id = _integer(record.get("trial_id"), "trial_id")
                    if not start <= trial_id < start + count or trial_id in seen:
                        raise ValueError(f"unexpected or repeated trial_id {trial_id} at line {line_number}")
                    seen.add(trial_id)
                    if record.get("fixture_key") != job["fixture_key"] or int(record.get("L", -1)) != int(job["L"]):
                        raise ValueError("record fixture/L does not match its declared job")
                    gold = [_integer(v, "gold") for v in record["gold"]]
                    if not gold:
                        raise ValueError("empty output vector")
                    Q = sum(v * v for v in gold)
                    gh = hashlib.sha256(json.dumps(gold, separators=(",", ":")).encode()).hexdigest()
                    seeds = record["seeds"]
                    if seed_binding and seeds != seed_binding[trial_id]:
                        raise ValueError("record seeds differ from the predetermined job seed table")
                    ds, cs = _integer(seeds["data"], "data seed"), _integer(seeds["check"], "check seed")
                    if ds < 0 or cs < 0:
                        raise ValueError("negative fault seed")
                    fixed = dict(gold_sha256=gh, Q=Q, output_length=len(gold),
                                 fixture_W_hash=record.get("fixture_W_hash"),
                                 fixture_x_hash=record.get("fixture_x_hash"),
                                 check_source_hash=record.get("check_source_hash"),
                                 source_role_bits=record.get("source_role_bits"),
                                 build_source_signature=record.get("build_source_signature"),
                                 W_seed=seeds.get("W"), x_seed=seeds.get("x"))
                    if fixture_binding is None:
                        fixture_binding = fixed
                    if fixture_binding != fixed:
                        raise ValueError("fixed W/x/gold changed inside a fixture job")
                    errors = []
                    for policy in POLICIES:
                        y = record["outputs"][policy]
                        if len(y) != len(gold):
                            raise ValueError("output/gold vector length mismatch")
                        E = sum(((_integer(v, policy) - z) ** 2) for v, z in zip(y, gold))
                        errors.append(E)
                        if "exact_quality" in record:
                            measured = record["exact_quality"][policy]
                            independent = dict(E=E, Q=Q, exact=E == 0,
                                               quality1=10000 * E <= Q,
                                               quality2=2500 * E <= Q,
                                               quality3=10000 * E <= 9 * Q)
                            if any(measured.get(k) != v for k, v in independent.items()):
                                raise ValueError("backend exact_quality disagrees with independent output-vector arithmetic")
                        for kind in ("counters", "policy_costs"):
                            if policy not in record.get(kind, {}):
                                raise ValueError(f"missing {kind}.{policy}")
                            for key, value in record[kind][policy].items():
                                _add_counter(result[kind], policy, key, value)
                    result["trials"].append([trial_id, *errors, ds, cs])
        result["trial_file_sha256"] = hashed.h.hexdigest()
    if seen != set(range(start, start + count)):
        raise ValueError("completed job has missing trials")
    if path.stat().st_size != st.st_size or path.stat().st_mtime_ns != st.st_mtime_ns:
        raise ValueError("trial file changed during report read")
    result["fixture_binding"] = fixture_binding
    result["trials"].sort(key=lambda x: x[0])
    result["cache_verification"] = "SHA256_BYTES_VERIFIED_DURING_GZIP_CRC_READ"
    def write_cache(f):
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z:
            z.write(json.dumps(result, separators=(",", ":"), allow_nan=False).encode())
    _atomic(cache_path, write_cache, binary=True)
    return result


def _merge_counts(target, source):
    for policy, counters in source.items():
        for key, (total, nonzero, maximum) in counters.items():
            x = target.setdefault(policy, {}).setdefault(key, [0, 0, 0])
            x[0] += total
            x[1] += nonzero
            x[2] = max(x[2], maximum)


def _base(fixture, L, n, expected, meta):
    return dict(fixture_key=fixture, module=meta.get("module", ""),
                sample_index=meta.get("sample_index", ""), L=L, n=n,
                expected_n=expected, cohort_status="DONE" if n == expected else "PARTIAL")


def _plots(out, qualities, cuts, fixtures, levels):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as e:
        return dict(status="UNAVAILABLE", reason=str(e), data="quality.csv and cuts.csv")
    colors = dict(M0="#333333", M1="#377eb8", P0="#d62728")
    fig, axes = plt.subplots(len(levels), 1, figsize=(max(10, len(fixtures) * 1.1), 3.4 * len(levels)), squeeze=False)
    for ai, L in enumerate(levels):
        ax = axes[ai, 0]
        for pi, policy in enumerate(POLICIES):
            rows = {(r["fixture_key"]): r for r in cuts if r["L"] == L and r["policy"] == policy and r["cut_percent"] == 3 and r["denominator"]}
            xs, ys, low, high = [], [], [], []
            for i, fixture in enumerate(fixtures):
                if fixture not in rows:
                    continue
                r = rows[fixture]
                xs.append(i + (pi - 1) * .13)
                ys.append(r["rate"])
                low.append(r["rate"] - r["lower_one_sided_95"])
                high.append(r["upper_one_sided_95"] - r["rate"])
            ax.errorbar(xs, ys, yerr=[low, high], fmt="o", ms=4, capsize=2, color=colors[policy], label=policy)
        ax.set_xticks(range(len(fixtures)), fixtures, rotation=30, ha="right")
        ax.set_ylim(-.03, 1.03)
        ax.set_ylabel("Pr(relative L2 ≤ 3%)")
        ax.set_title(f"L={L}: each fixed W/x pair; pointwise one-sided 95% bounds on each side")
        ax.grid(axis="y", alpha=.2)
        ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(out / "success_by_fixture.png", dpi=160)
    plt.close(fig)
    fig, axes = plt.subplots(len(levels), 1, figsize=(max(10, len(fixtures) * 1.1), 3.4 * len(levels)), squeeze=False)
    for ai, L in enumerate(levels):
        ax = axes[ai, 0]
        for policy in POLICIES:
            rows = {r["fixture_key"]: r for r in qualities if r["L"] == L and r["policy"] == policy}
            xs = [i for i, f in enumerate(fixtures) if f in rows]
            fs = [f for f in fixtures if f in rows]
            ax.plot(xs, [rows[f]["relative_L2_median"] for f in fs], "o-", color=colors[policy], label=policy + " median")
            ax.plot(xs, [rows[f]["relative_L2_P99"] for f in fs], "x--", color=colors[policy], label=policy + " P99")
        ax.axhline(.03, color="#777777", ls=":", lw=1)
        ax.set_xticks(range(len(fixtures)), fixtures, rotation=30, ha="right")
        ax.set_yscale("symlog", linthresh=.001)
        ax.set_ylabel("Raw integer-GEMV relative L2")
        ax.set_title(f"L={L}: empirical quantiles, actual completed n only")
        ax.grid(axis="y", alpha=.2)
        ax.legend(loc="best", ncol=3, fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "error_quantiles.png", dpi=160)
    plt.close(fig)
    return dict(status="DONE", files=["success_by_fixture.png", "error_quantiles.png"],
                editable_data=["quality.csv", "cuts.csv"], matplotlib_version=matplotlib.__version__)


def _report_markdown(summary):
    lines = ["# Fixed real-decode W/x fault experiment", "", f"Status: **{summary['status']}**. Completed distinct fixture/L/fault repetitions: **{summary['completed_trials']:,}/{summary['expected_trials']:,}**.", "",
             "The ten W/x input pairs are fixed, heterogeneous fixtures. Each fixture/L cohort estimates sensitivity to independently sampled DATA/CHECK faults at p=1.7e-6. These are raw integer GEMV outputs before bias, dequantization, scaling, activation, or model integration; the result is not language-model accuracy or a sampled model-input distribution.", "",
             "For each saved output, Python integers compute E=Σ(y−gold)² and Q=Σgold² exactly. Relative L2=√(E/Q) is reported only when Q>0. Cut c% is decided by the exact integer inequality 10000E≤c²Q. Q=0 observations are explicitly undefined for relative error and excluded from its cut denominator; exact outputs remain counted separately. `trial_metrics.csv.gz` retains exact E and Q.", "",
             "Each bound in cuts.csv is a pointwise one-sided 95% Clopper–Pearson bound conditional on that fixed fixture/L and policy. The two displayed bounds are not a two-sided 95% interval, are not adjusted for the many comparisons, and do not certify the model population. Quantiles use empirical type-7 interpolation on individual relative-L2 values. Cross-fixture totals/rates and min/max fixture rates are descriptive only; no pooled-binomial confidence certificate is calculated. L cohorts are kept separate, including M0; no cross-L independence or extra input-pair count is claimed.", "",
             "M0 is unprotected DATA arithmetic; M1 retains checking without correction; P0 uses DEC correction, atomic whole-tuple feedback, and whole received-tuple fallback on DUE or unmaterializable feedback. Decoder CORRECTED, miscorrected, and wrong_accepted are decision/candidate counters and must not be read as successful physical repairs. The distinct feedback, published-wrong, and inherited-wrap counters are listed in counters.csv and counter_definitions.json.", "",
             "## Per-fixture P0 results", "", "| Fixed fixture | L | completed / expected | exact | median relative L2 | P99 | max | ≤1% | ≤2% | ≤3% |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    cutmap = {(r["fixture_key"], r["L"], r["policy"], r["cut_percent"]): r for r in summary["cuts"]}
    def fmt(x):
        return "undefined" if x is None else f"{x:.6g}"
    for q in summary["quality"]:
        if q["policy"] != "P0":
            continue
        cells = []
        for cut in CUTS:
            r = cutmap[q["fixture_key"], q["L"], "P0", cut]
            cells.append(f"{r['successes']}/{r['denominator']}")
        lines.append(f"| {q['fixture_key']} | {q['L']} | {q['n']}/{q['expected_n']} | {q['exact_count']} | {fmt(q['relative_L2_median'])} | {fmt(q['relative_L2_P99'])} | {fmt(q['relative_L2_max'])} | " + " | ".join(cells) + " |")
    lines += ["", "## Matched M0 versus P0", "", "Each pair below uses the same fixture/L and repetition, never independent policy samples. Better/worse compares exact squared errors; equal error need not mean identical output vectors.", "",
              "| Fixed fixture | L | n | P0 lower E | equal E | P0 higher E |", "|---|---:|---:|---:|---:|---:|"]
    for row in summary["paired"]:
        if row["cut_percent"] == 0:
            lines.append(f"| {row['fixture_key']} | {row['L']} | {row['n']} | {row['P0_better_E']} | {row['equal_E']} | {row['P0_worse_E']} |")
    lines += ["", "## P0 tuple and feedback diagnostics", "",
              "These are event/tuple totals over the completed repetitions. Candidate decisions precede the physical feedback gate; inherited wraps occur before fresh MAJ faults. These columns are not independent trial outcomes or successful-repair counts.", "",
              "| Fixed fixture | L | CORRECTED | DUE | candidate miscorrected | candidate wrong accepted | unmaterializable feedback | committed wrong tuples | inherited DATA wraps | inherited CHECK wraps |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    names = ("decoder_CORRECTED", "decoder_DUE", "miscorrected", "wrong_accepted", "feedback_unmaterializable", "published_wrong_tuples", "inherited_DATA_sum_outside_nominal_word", "inherited_CHECK_sum_outside_nominal_word")
    for row in summary["P0_key_counters"]:
        lines.append(f"| {row['fixture_key']} | {row['L']} | " + " | ".join(str(row[name]) for name in names) + " |")
    lines += ["", "## Coverage and provenance", "", f"Jobs: {summary['completed_jobs']}/{summary['expected_jobs']} successfully read; pending/non-DONE jobs: {len(summary['pending_jobs'])}; rejected jobs/cohorts: {len(summary['errors'])}.", "",
             "Only DONE/returncode=0 jobs with their exact declared trial-ID set enter a report. A partial or missing job is never labelled DONE. Duplicate trial IDs, repeated DATA or CHECK seeds within a fixed fixture/L, fixture/gold mismatch, malformed integers, truncated gzip streams, or changed completed files are rejected. A saved job config also binds each trial to its predetermined seed table. The raw trial files and execution records are never modified. summary.json records source/input/config/result SHA-256 bindings, cache verification, cohort coverage, and exclusions. These report checks establish result self-consistency; the separate original-fixture, backend, and saved-state validation receipts establish their own audit scope.", "",
              "Files: quality.csv; cuts.csv; counters.csv; P0_key_counters.csv; policy_costs.csv; paired.csv; overall_descriptive.csv; trial_metrics.csv.gz; counter_definitions.json; summary.json. Static plots, when available, are derived from these CSVs."]
    if summary["errors"]:
        lines += ["", "Rejected inputs:"] + [f"- {e}" for e in summary["errors"]]
    return "\n".join(lines) + "\n"


def report_run(run_path, final=False):
    root = Path(run_path).resolve()
    out = root / "report"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / ".report.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _report_run(root, out, final)


def _report_run(root, out, final):
    report_sha = _sha(Path(__file__))
    config = _json(root / "config_snapshot.json")
    input_manifest = _json(root / "input_manifest.json")
    fixtures = input_manifest["fixtures"]
    fixture_meta = {str(f["key"]): f for f in fixtures}
    if len(fixture_meta) != len(fixtures):
        raise ValueError("duplicate fixture keys in input_manifest.json")
    levels = list(map(int, config.get("L", config.get("levels", [4, 8, 12]))))
    if not levels or len(set(levels)) != len(levels):
        raise ValueError("duplicate configured L values")
    expected = int(config.get("trials_per_fixture_L", 2000))
    declared_pairs = config.get("input_pairs", config.get("fixture_count", len(fixtures)))
    if not fixtures or int(declared_pairs) != len(fixtures) or expected <= 0:
        raise ValueError("input manifest fixture count or repetitions disagrees with the configured campaign")
    jobs = _json(root / "jobs.json")["jobs"]
    errors, pending, results = [], [], []
    seen_job_ids, planned_ids = set(), collections.defaultdict(set)
    for job in jobs:
        jid = job["job_id"]
        key = str(job["fixture_key"]), int(job["L"])
        ids = set(range(int(job["start"]), int(job["start"]) + int(job["count"])))
        if jid in seen_job_ids or planned_ids[key] & ids:
            errors.append(f"{jid}: duplicated job identity or overlapping declared repetition range")
            continue
        seen_job_ids.add(jid)
        planned_ids[key].update(ids)
        if key[0] not in fixture_meta or key[1] not in levels or not ids or min(ids) < 0 or max(ids) >= expected:
            errors.append(f"{jid}: job fixture/L/range is outside the fixed campaign plan")
            continue
        status_path = _local(root, job["status_file"])
        try:
            status = _json(status_path)
        except (FileNotFoundError, json.JSONDecodeError):
            pending.append(dict(job_id=jid, status="STATUS_NOT_WRITTEN_OR_IN_PROGRESS"))
            continue
        if status.get("status") != "DONE" or status.get("returncode") != 0:
            pending.append(dict(job_id=jid, status=status.get("status"), returncode=status.get("returncode")))
            continue
        try:
            result = _read_job(root, job, out, final, report_sha)
            result["job_id"] = jid
            results.append(result)
        except (ValueError, KeyError, TypeError, OSError, EOFError, OverflowError) as e:
            errors.append(f"{jid}: {type(e).__name__}: {e}")
    groups = collections.defaultdict(lambda: dict(trials=[], counters={}, policy_costs={}, jobs=[], binding=None))
    fixed_binding, bad_fixtures = {}, set()
    for r in results:
        key = r["fixture_key"], r["L"]
        binding = r["fixture_binding"]
        if key[0] in fixed_binding and fixed_binding[key[0]] != binding:
            errors.append(f"{key[0]}: fixed W/x/gold differs across jobs or L")
            bad_fixtures.add(key[0])
        fixed_binding[key[0]] = binding
        g = groups[key]
        g["binding"] = binding
        g["trials"].extend(r["trials"])
        g["jobs"].append(r["job_id"])
        for kind in ("counters", "policy_costs"):
            _merge_counts(g[kind], r[kind])
    valid_groups = {}
    for key, g in groups.items():
        ids = [v[0] for v in g["trials"]]
        data_seeds, check_seeds = [v[4] for v in g["trials"]], [v[5] for v in g["trials"]]
        if len(set(ids)) != len(ids) or len(set(data_seeds)) != len(data_seeds) or len(set(check_seeds)) != len(check_seeds) or key[0] in bad_fixtures:
            errors.append(f"{key}: rejected entire cohort because of duplicated trial IDs/fault seeds or fixed-fixture mismatch")
            continue
        g["trials"].sort(key=lambda v: v[0])
        valid_groups[key] = g
    qualities, cuts, counter_rows, cost_rows, paired, key_counters = [], [], [], [], [], []
    coverage = []
    for fixture in fixture_meta:
        for L in levels:
            key = fixture, L
            g = valid_groups.get(key)
            n = len(g["trials"]) if g else 0
            base = _base(fixture, L, n, expected, fixture_meta[fixture])
            coverage.append(dict(base, planned_n=len(planned_ids[key]),
                                 completed_job_ids=g["jobs"] if g else []))
            if not g:
                continue
            Q = g["binding"]["Q"]
            key_counter_names = ["decoder_CORRECTED", "decoder_DUE", "miscorrected", "wrong_accepted", "feedback_unmaterializable", "physical_raw_fallbacks", "full_tuple_feedbacks", "published_wrong_tuples", "inherited_DATA_sum_outside_nominal_word", "inherited_CHECK_sum_outside_nominal_word"]
            key_counters.append(dict(base, policy="P0", **{name: g["counters"].get("P0", {}).get(name, [0])[0] for name in key_counter_names}))
            for pi, policy in enumerate(POLICIES, 1):
                E = [v[pi] for v in g["trials"]]
                relative = [math.sqrt(e / Q) for e in E] if Q else []
                d = _distribution(relative)
                qrow = dict(base, policy=policy, Q=Q, gold_sha256=g["binding"]["gold_sha256"],
                            output_length=g["binding"]["output_length"], exact_count=E.count(0),
                            relative_defined_n=n if Q else 0, zero_Q_n=0 if Q else n,
                            zero_Q_exact_count=E.count(0) if not Q else 0,
                            E_sum=sum(E), E_max=max(E), mean_normalized_squared_error=sum(E) / (n * Q) if Q else None,
                            **{"relative_L2_" + k: v for k, v in d.items()})
                qualities.append(qrow)
                for cut in CUTS:
                    denom = n if Q else 0
                    k = sum(e * 10000 <= cut * cut * Q for e in E) if Q else 0
                    lower, upper = clopper_pearson(k, denom)
                    cuts.append(dict(base, policy=policy, cut_percent=cut, successes=k, denominator=denom,
                                     undefined_relative_n=n - denom, rate=k / denom if denom else None,
                                     lower_one_sided_95=lower, upper_one_sided_95=upper,
                                     confidence_scope="POINTWISE_FIXED_FIXTURE_L_FAULT_REPETITIONS_ONLY"))
                for kind, target in (("counters", counter_rows), ("policy_costs", cost_rows)):
                    for name, (total, nonzero, maximum) in sorted(g[kind].get(policy, {}).items()):
                        target.append(dict(base, policy=policy, name=name, total=total,
                                           mean_per_trial=total / n, nonzero_trial_count=nonzero,
                                           nonzero_trial_fraction=nonzero / n, max_per_trial=maximum,
                                           interpretation=COUNTER_DEFINITIONS.get(name, "Backend field; consult its frozen source and provenance.")))
            paired_base = dict(base, comparison="PAIRED_SAME_FIXED_FIXTURE_L_FAULT_REPETITION_M0_VS_P0",
                               P0_better_E=sum(v[3] < v[1] for v in g["trials"]),
                               equal_E=sum(v[3] == v[1] for v in g["trials"]),
                               P0_worse_E=sum(v[3] > v[1] for v in g["trials"]))
            paired.append(dict(paired_base, cut_percent=0, denominator=n,
                               both_pass=None, M0_only_pass=None, P0_only_pass=None, neither_pass=None))
            for cut in CUTS:
                discordance = [0, 0, 0, 0]
                if Q:
                    for v in g["trials"]:
                        a, b = v[1] * 10000 <= cut * cut * Q, v[3] * 10000 <= cut * cut * Q
                        discordance[(0 if a and b else 1 if a else 2 if b else 3)] += 1
                paired.append(dict(paired_base, cut_percent=cut, denominator=n if Q else 0,
                                   **dict(zip(("both_pass", "M0_only_pass", "P0_only_pass", "neither_pass"), discordance))))
    descriptive = []
    for L in levels:
        for policy in POLICIES:
            for cut in CUTS:
                rows = [r for r in cuts if r["L"] == L and r["policy"] == policy and r["cut_percent"] == cut and r["denominator"]]
                denom, successes = sum(r["denominator"] for r in rows), sum(r["successes"] for r in rows)
                rates = [r["rate"] for r in rows]
                descriptive.append(dict(L=L, policy=policy, cut_percent=cut, fixed_pairs_with_data=len(rows),
                                        expected_fixed_pairs=len(fixtures), trials_descriptive_only=denom,
                                        successes_descriptive_only=successes,
                                        weighted_descriptive_rate=successes / denom if denom else None,
                                        unweighted_mean_fixture_rate=math.fsum(rates) / len(rates) if rates else None,
                                        min_fixture_rate=min(rates) if rates else None, max_fixture_rate=max(rates) if rates else None,
                                        confidence_interval="NOT_COMPUTED_HETEROGENEOUS_FIXED_PAIRS",
                                        scope="DESCRIPTIVE_ONLY_NO_POOLED_BINOMIAL_CERTIFICATE"))
    completed = sum(r["n"] for r in coverage)
    target = len(fixtures) * len(levels) * expected
    done = not errors and not pending and completed == target and len(results) == len(jobs) and all(r["planned_n"] == expected and r["n"] == expected for r in coverage)
    status = "DONE" if done else "INVALID_INPUTS_PARTIAL" if errors else "PARTIAL"
    provenance = {}
    for path in sorted(root.glob("*.json")):
        provenance[path.name] = _sha(path)
    summary = dict(schema=SCHEMA, status=status, requested_final=bool(final),
                   generated_utc=dt.datetime.now(dt.timezone.utc).isoformat(), run_root=str(root),
                   report_source_sha256=report_sha, configuration=config, input_manifest=input_manifest,
                   expected_trials=target, completed_trials=completed, expected_jobs=len(jobs),
                   completed_jobs=len(results), fixed_input_pair_count=len(fixtures),
                   levels=levels, quality=qualities, cuts=cuts, paired=paired, P0_key_counters=key_counters,
                   overall_descriptive=descriptive, coverage=coverage,
                   pending_jobs=pending, errors=errors, input_metadata_sha256=provenance,
                   completed_job_provenance=[{k: r[k] for k in ("job_id", "trial_file", "trial_file_sha256", "binding", "fixture_binding", "cache_verification")} for r in results],
                   zero_denominator_policy="Q=0 relative error undefined; excluded from relative cuts; exactness counted separately",
                   confidence_method="POINTWISE_ONE_SIDED_95_PERCENT_CLOPPER_PEARSON_EACH_BOUND_FIXED_FIXTURE_L_POLICY_CUT",
                   aggregate_inference="DESCRIPTIVE_ONLY_HETEROGENEOUS_FIXED_PAIRS_NO_POOLED_BINOMIAL_CERTIFICATE",
                   quantity_scope="RAW_INTEGER_GEMV_BEFORE_BIAS_SCALE_DEQUANT_ACTIVATION_NOT_MODEL_ACCURACY",
                   policy_pairing="M0_M1_P0_PAIRED_WITHIN_EACH_FIXTURE_L_REPETITION_NO_CROSS_L_SAMPLE_MULTIPLICATION")
    qfields = ["fixture_key", "module", "sample_index", "L", "policy", "n", "expected_n", "cohort_status", "Q", "gold_sha256", "output_length", "exact_count", "relative_defined_n", "zero_Q_n", "zero_Q_exact_count", "E_sum", "E_max", "mean_normalized_squared_error"] + ["relative_L2_" + x for x in ("mean", "median", "P90", "P95", "P99", "max")]
    cutfields = ["fixture_key", "module", "sample_index", "L", "policy", "n", "expected_n", "cohort_status", "cut_percent", "successes", "denominator", "undefined_relative_n", "rate", "lower_one_sided_95", "upper_one_sided_95", "confidence_scope"]
    countfields = ["fixture_key", "module", "sample_index", "L", "policy", "n", "expected_n", "cohort_status", "name", "total", "mean_per_trial", "nonzero_trial_count", "nonzero_trial_fraction", "max_per_trial", "interpretation"]
    pairedfields = ["fixture_key", "module", "sample_index", "L", "n", "expected_n", "cohort_status", "comparison", "cut_percent", "denominator", "P0_better_E", "equal_E", "P0_worse_E", "both_pass", "M0_only_pass", "P0_only_pass", "neither_pass"]
    _write_csv(out / "quality.csv", qualities, qfields)
    _write_csv(out / "cuts.csv", cuts, cutfields)
    _write_csv(out / "counters.csv", counter_rows, countfields)
    _write_csv(out / "policy_costs.csv", cost_rows, countfields)
    _write_csv(out / "paired.csv", paired, pairedfields)
    _write_csv(out / "P0_key_counters.csv", key_counters, list(key_counters[0]) if key_counters else [])
    _write_csv(out / "coverage.csv", coverage, ["fixture_key", "module", "sample_index", "L", "n", "expected_n", "cohort_status", "planned_n", "completed_job_ids"])
    _write_csv(out / "overall_descriptive.csv", descriptive, list(descriptive[0]) if descriptive else [])
    def write_trials(raw):
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as z:
            with io.TextIOWrapper(z, encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["fixture_key", "L", "trial_id", "DATA_seed", "CHECK_seed", "policy", "E_exact_integer", "Q_exact_integer", "relative_L2", "exact_output", "within_1pct", "within_2pct", "within_3pct"])
                for (fixture, L), g in sorted(valid_groups.items()):
                    Q = g["binding"]["Q"]
                    for t in g["trials"]:
                        for pi, policy in enumerate(POLICIES, 1):
                            E = t[pi]
                            writer.writerow([fixture, L, t[0], t[4], t[5], policy, E, Q,
                                             math.sqrt(E / Q) if Q else "UNDEFINED_Q_ZERO", E == 0,
                                             *[E * 10000 <= cut * cut * Q if Q else "UNDEFINED_Q_ZERO" for cut in CUTS]])
    _atomic(out / "trial_metrics.csv.gz", write_trials, binary=True)
    _write_json(out / "counter_definitions.json", dict(scope="EVENT_TUPLE_COUNTERS_RAW_INTEGER_DOMAIN_BEFORE_BIAS_SCALE", definitions=COUNTER_DEFINITIONS,
                                                       warning="CORRECTED is not true repair; candidate counters precede materialization; inherited wraps and unmaterializable feedback are distinct."))
    try:
        summary["plots"] = _plots(out, qualities, cuts, list(fixture_meta), levels) if qualities else dict(status="NO_COMPLETED_TRIALS")
    except Exception as e:
        # Optional rendering must not suppress already computed quality evidence.
        summary["plots"] = dict(status="PLOT_FAILED", reason=f"{type(e).__name__}: {e}",
                                editable_data=["quality.csv", "cuts.csv"])
    _atomic(out / "report.md", lambda f: f.write(_report_markdown(summary)))
    summary["output_sha256"] = {p.name: _sha(p) for p in sorted(out.iterdir()) if p.is_file() and p.name not in ("summary.json", ".report.lock") and not p.name.startswith(".")}
    _write_json(out / "summary.json", summary)
    return dict(status=status, requested_final=bool(final), completed_trials=completed, expected_trials=target,
                completed_jobs=len(results), expected_jobs=len(jobs), errors=errors,
                summary=str(out / "summary.json"), report=str(out / "report.md"),
                report_source_sha256=report_sha)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--final", action="store_true", help="Rehash cached completed outputs and require complete coverage for success exit status")
    args = parser.parse_args()
    receipt = report_run(args.run, args.final)
    print(json.dumps(receipt, sort_keys=True))
    return 0 if (not args.final or receipt["status"] == "DONE") and not receipt["errors"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
