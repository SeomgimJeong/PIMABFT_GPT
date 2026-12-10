"""PuM MAJ-error Monte Carlo — simulation main.

Called by the option wrapper `run_mc.py` (normally through `run.sh`).

For every setting (kernel) x model x MAJ error probability p, it runs
`trials` kernel executions and counts the executions whose output is
corrupted, i.e. at least one output bit differs from the fault-free result
(PIMtegrity Sec. 6.1: "corruption probability, the fraction of trials with a
wrong output").

Models
------
count      : MAJ-count model.  Each of the kernel's MAJ operations fails
             independently with probability p and *every* failure corrupts
             the output it belongs to (no logical masking -> upper bound).
             Per trial the number of corrupted outputs is drawn as
             Binomial(outputs, 1 - (1 - p)^maj_per_output), which is the
             exact distribution of this model (outputs share no MAJ).
functional : pipeDRAM uPrograms executed bit by bit on random data with
             every MAJ result bit flipped with probability p (bitsim.py).
             The outputs are compared with the exact integer result, so
             logical masking inside the uPrograms is included.

Work is split into chunks executed by a pool of worker processes
(`--threads`, 64 in run.sh).  Each chunk has its own random stream derived
from (seed, setting name, model, p, chunk index), so results do not depend
on the number of workers or the completion order.
"""

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import datetime as _dt
import json
import math
import multiprocessing as mp
import platform
import signal
import socket
import struct
import subprocess
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from kernels import make_kernel
from pipedram_uprog import PIPEDRAM_COMMIT

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = ("count", "functional")
MODEL_ID = {"count": 1, "functional": 2}

CSV_COLUMNS = [
    "run_id", "setting", "kernel", "model", "p_maj", "status", "trials",
    "outputs", "out_bits", "maj_per_output", "maj_per_kernel",
    "exp_maj_err_per_kernel",
    "corrupt_trials", "p_corrupt", "p_corrupt_lo95", "p_corrupt_hi95",
    "p_corrupt_count_analytic",
    "corrupt_outputs", "p_out_corrupt", "p_out_lo95", "p_out_hi95",
    "p_out_count_analytic", "mean_corrupt_outputs",
    "faulted_trials", "faulted_outputs", "masked_out_frac",
    "injected_faults", "wrong_bits", "output_ber",
    "cpu_s", "seed", "desc",
]

MAJ_COLUMNS = [
    "setting", "kernel", "component", "op", "bits", "count_per_output",
    "maj_each", "ap_each", "coalesced_each", "maj_per_output",
    "outputs", "maj_per_kernel", "desc",
]

SUM_FIELDS = ("trials", "corrupt_trials", "corrupt_outputs", "faulted_trials",
              "faulted_outputs", "injected_faults", "wrong_bits")


# ---------------------------------------------------------------------------
# statistics
# ---------------------------------------------------------------------------

def wilson(k: int, n: int, z: float = 1.959963984540054):
    """Wilson score 95% interval for a binomial proportion."""
    if n <= 0:
        return float("nan"), float("nan")
    ph = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (ph + z2 / (2 * n)) / denom
    half = z * math.sqrt(ph * (1 - ph) / n + z2 / (4.0 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def p_any(n_maj: int, p: float) -> float:
    """1 - (1 - p)^n_maj, numerically stable."""
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0 if n_maj > 0 else 0.0
    return -math.expm1(n_maj * math.log1p(-p))


# ---------------------------------------------------------------------------
# worker side
# ---------------------------------------------------------------------------

_KCACHE = {}


def _worker_init():
    # Ctrl-C is handled by the main process (it writes PARTIAL results);
    # workers finish their current chunk instead of dying mid-task.
    signal.signal(signal.SIGINT, signal.SIG_IGN)


def _kernel(sdict):
    k = _KCACHE.get(sdict["name"])
    if k is None:
        k = make_kernel(sdict)
        _KCACHE[sdict["name"]] = k
    return k


def count_chunk(k, rng, p, trials):
    q = p_any(k.maj_per_output, p)
    c = rng.binomial(k.outputs, q, size=trials)
    nz = int(np.count_nonzero(c))
    tot = int(c.sum(dtype=np.int64))
    return {"trials": int(trials), "corrupt_trials": nz, "corrupt_outputs": tot,
            "faulted_trials": nz, "faulted_outputs": tot,
            "injected_faults": 0, "wrong_bits": 0}


def run_task(task):
    tid, sdict, model, p, trials, entropy = task
    k = _kernel(sdict)
    rng = np.random.default_rng(np.random.SeedSequence(entropy))
    t0 = time.perf_counter()
    if model == "count":
        r = count_chunk(k, rng, p, trials)
    else:
        r = k.functional_chunk(rng, p, trials)
    r["cpu_s"] = time.perf_counter() - t0
    return tid, r


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _p_entropy(p: float):
    bits = struct.unpack("<Q", struct.pack("<d", float(p)))[0]
    return [bits & 0xFFFFFFFF, bits >> 32]


def _now_kst():
    try:
        from zoneinfo import ZoneInfo
        return _dt.datetime.now(ZoneInfo("Asia/Seoul"))
    except Exception:  # pragma: no cover
        return _dt.datetime.now().astimezone()


def _git_info():
    try:
        head = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=10).stdout.strip()
        dirty = subprocess.run(["git", "-C", HERE, "status", "--porcelain", "--", "."],
                               capture_output=True, text=True, timeout=30).stdout.strip()
        return {"head": head or None, "folder_dirty": bool(dirty)}
    except Exception:
        return {"head": None, "folder_dirty": None}


def _fmt(x, nd=6):
    if x is None or x == "":
        return ""
    if isinstance(x, float):
        if math.isnan(x):
            return ""
        return f"{x:.{nd}g}"
    return str(x)


def _parse_list(s, conv=str):
    return [conv(v) for v in s.split(",") if v.strip()]


def _trials_for(sdict, model, trials_default):
    t = sdict.get("trials")
    if isinstance(t, dict):
        t = t.get(model)
    if t is None:
        t = trials_default[model] if isinstance(trials_default, dict) else trials_default
    return int(t)


def _models_for(sdict, models):
    allowed = sdict.get("models")
    return [m for m in models if allowed is None or m in allowed]


def _out_paths(outdir, stem_hint=None):
    os.makedirs(outdir, exist_ok=True)
    now = _now_kst()
    if stem_hint:
        stem = stem_hint
    else:
        stem = now.strftime("%Y-%m-%d")
        if os.path.exists(os.path.join(outdir, stem + ".csv")):
            stem = now.strftime("%Y-%m-%d_%H%M%S")
    return (os.path.join(outdir, stem + ".csv"),
            os.path.join(outdir, stem + "_maj.csv"),
            os.path.join(outdir, stem + ".json"))


# ---------------------------------------------------------------------------
# reporting
# ---------------------------------------------------------------------------

def maj_rows(kernels):
    rows = []
    for k in kernels:
        for b in k.breakdown:
            mpo = b["count_per_output"] * b["maj_each"]
            rows.append({"setting": k.name, "kernel": k.kind,
                         "component": b["component"], "op": b["op"],
                         "bits": b["bits"], "count_per_output": b["count_per_output"],
                         "maj_each": b["maj_each"], "ap_each": b["ap_each"],
                         "coalesced_each": b["coalesced_each"],
                         "maj_per_output": mpo, "outputs": k.outputs,
                         "maj_per_kernel": mpo * k.outputs, "desc": k.desc})
        rows.append({"setting": k.name, "kernel": k.kind, "component": "TOTAL",
                     "op": "", "bits": "", "count_per_output": "", "maj_each": "",
                     "ap_each": "", "coalesced_each": "",
                     "maj_per_output": k.maj_per_output, "outputs": k.outputs,
                     "maj_per_kernel": k.maj_total, "desc": k.desc})
    return rows


def print_counts(kernels, file=sys.stdout):
    print(f"{'setting':14s} {'kernel':8s} {'outputs':>8s} {'MAJ/output':>14s} "
          f"{'MAJ/kernel':>16s}  description", file=file)
    for k in kernels:
        print(f"{k.name:14s} {k.kind:8s} {k.outputs:8d} {k.maj_per_output:14,d} "
              f"{k.maj_total:16,d}  {k.desc}", file=file)
        for b in k.breakdown:
            print(f"{'':14s}   - {b['component']:8s} {b['op']}({b['bits']}) "
                  f"x{b['count_per_output']} per output, {b['maj_each']} MAJ each "
                  f"(AP {b['ap_each']} + coalesced {b['coalesced_each']})", file=file)


def build_row(run_id, k, model, p, agg, status, seed):
    T = agg["trials"]
    O = k.outputs
    n_out = T * O
    lo, hi = wilson(agg["corrupt_trials"], T)
    olo, ohi = wilson(agg["corrupt_outputs"], n_out)
    func = model == "functional"
    row = {
        "run_id": run_id, "setting": k.name, "kernel": k.kind, "model": model,
        "p_maj": p, "status": status, "trials": T,
        "outputs": O, "out_bits": k.out_bits,
        "maj_per_output": k.maj_per_output, "maj_per_kernel": k.maj_total,
        "exp_maj_err_per_kernel": k.maj_total * p,
        "corrupt_trials": agg["corrupt_trials"],
        "p_corrupt": agg["corrupt_trials"] / T if T else float("nan"),
        "p_corrupt_lo95": lo, "p_corrupt_hi95": hi,
        "p_corrupt_count_analytic": p_any(k.maj_total, p),
        "corrupt_outputs": agg["corrupt_outputs"],
        "p_out_corrupt": agg["corrupt_outputs"] / n_out if n_out else float("nan"),
        "p_out_lo95": olo, "p_out_hi95": ohi,
        "p_out_count_analytic": p_any(k.maj_per_output, p),
        "mean_corrupt_outputs": agg["corrupt_outputs"] / T if T else float("nan"),
        "faulted_trials": agg["faulted_trials"] if func else "",
        "faulted_outputs": agg["faulted_outputs"] if func else "",
        "masked_out_frac": ((1.0 - agg["corrupt_outputs"] / agg["faulted_outputs"])
                            if func and agg["faulted_outputs"] else ""),
        "injected_faults": agg["injected_faults"] if func else "",
        "wrong_bits": agg["wrong_bits"] if func else "",
        "output_ber": (agg["wrong_bits"] / (n_out * k.out_bits)
                       if func and n_out else ""),
        "cpu_s": agg["cpu_s"], "seed": seed, "desc": k.desc,
    }
    return row


def print_summary(kernels, rows, models, file=sys.stdout):
    by = {}
    for r in rows:
        by.setdefault(r["setting"], []).append(r)
    for k in kernels:
        rs = by.get(k.name)
        if not rs:
            continue
        print(f"\n=== {k.name}: {k.desc}", file=file)
        print(f"    outputs/kernel {k.outputs:,}  MAJ/output {k.maj_per_output:,}  "
              f"MAJ/kernel {k.maj_total:,}", file=file)
        ms = [m for m in models if any(r["model"] == m for r in rs)]
        hdr = f"    {'p_maj':>8s} {'E[MAJ err]':>11s}"
        for m in ms:
            hdr += f" | {m + ':P_corrupt':>20s} {'P_out':>10s}"
        print(hdr, file=file)
        ps = sorted({r["p_maj"] for r in rs})
        for p in ps:
            line = f"    {p:8.1e} {k.maj_total * p:11.4g}"
            for m in ms:
                r = next((x for x in rs if x["p_maj"] == p and x["model"] == m), None)
                if r is None:
                    line += f" | {'-':>20s} {'-':>10s}"
                else:
                    flag = "" if r["status"] == "DONE" else "*"
                    line += f" | {r['p_corrupt']:20.6g} {r['p_out_corrupt']:10.4g}{flag}"
            print(line, file=file)


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main(settings, p_list, models=MODELS, trials=None, threads=64, seed=1,
         run=None, outdir=None, count_chunk_trials=1_000_000,
         func_chunk_cost=6e9, argv=None):
    """Run the Monte Carlo campaign.  Keyword values are the wrapper defaults;
    command-line options (argv) override them."""
    trials = trials or {"count": 10_000_000, "functional": 1_000_000}
    ap = argparse.ArgumentParser(
        description="PuM MAJ-error Monte Carlo (defaults come from run_mc.py)")
    ap.add_argument("--threads", type=int, default=threads,
                    help=f"worker processes (default {threads})")
    ap.add_argument("--settings", default=None,
                    help="comma-separated setting names to run (default: RUN or all)")
    ap.add_argument("--models", default=",".join(models),
                    help="comma-separated models: count,functional")
    ap.add_argument("--p", default=None, help="comma-separated MAJ error probabilities")
    ap.add_argument("--trials", type=int, default=None,
                    help="override trials per point for every setting and model")
    ap.add_argument("--trial-scale", type=float, default=1.0,
                    help="multiply all trial counts (e.g. 0.001 for a smoke run)")
    ap.add_argument("--seed", type=int, default=seed)
    ap.add_argument("--outdir", default=outdir or os.path.join(HERE, "result"))
    ap.add_argument("--stem", default=None, help="output file stem (default: date)")
    ap.add_argument("--counts-only", action="store_true",
                    help="print the MAJ counts of the settings and exit")
    ap.add_argument("--list", action="store_true", help="list settings and exit")
    ap.add_argument("--dry-run", action="store_true",
                    help="show the planned points/chunks and exit")
    args = ap.parse_args(argv)

    # ---- settings ---------------------------------------------------------
    names = [s.get("name") for s in settings]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        sys.exit(f"duplicate setting names: {sorted(dup)}")
    sel = _parse_list(args.settings) if args.settings else run
    if sel:
        missing = [n for n in sel if n not in names]
        if missing:
            sys.exit(f"unknown setting(s) {missing}; available: {names}")
        settings = [s for s in settings if s["name"] in sel]
    kernels = [make_kernel(s) for s in settings]
    sdicts = {s["name"]: dict(s) for s in settings}

    models = _parse_list(args.models)
    bad = [m for m in models if m not in MODELS]
    if bad:
        sys.exit(f"unknown model(s) {bad}; use {MODELS}")
    p_list = sorted(_parse_list(args.p, float)) if args.p else sorted(p_list)
    if any(not (0.0 <= p <= 1.0) for p in p_list):
        sys.exit("p must be within [0, 1]")

    if args.list or args.counts_only:
        print_counts(kernels)
        if args.counts_only:
            _, maj_path, _ = _out_paths(args.outdir, args.stem)
            _write_csv(maj_path, MAJ_COLUMNS, maj_rows(kernels))
            print(f"\nMAJ breakdown written to {maj_path}")
        return 0

    # ---- task list ----------------------------------------------------------
    points = []      # (kernel, model, p, total_trials, n_chunks)
    tasks = []
    point_of_task = {}
    skipped = []
    for k in kernels:
        sd = sdicts[k.name]
        for model in _models_for(sd, models):
            if model == "functional" and not k.functional_ok:
                skipped.append(f"{k.name}/functional ({k.functional_why})")
                continue
            T = args.trials if args.trials is not None else _trials_for(sd, model, trials)
            T = max(1, int(round(T * args.trial_scale)))
            if model == "count":
                per_chunk = min(T, count_chunk_trials)
                cost = 1e-7
            else:
                cost = k.functional_cost()
                per_chunk = max(1, min(T, int(func_chunk_cost // cost)))
            n_chunks = math.ceil(T / per_chunk)
            for p in p_list:
                pidx = len(points)
                points.append({"kernel": k, "model": model, "p": p, "trials": T,
                               "n_chunks": n_chunks, "done": 0,
                               "agg": {f: 0 for f in SUM_FIELDS} | {"cpu_s": 0.0}})
                for ci in range(n_chunks):
                    t = min(per_chunk, T - ci * per_chunk)
                    entropy = [args.seed, zlib.crc32(k.name.encode()),
                               MODEL_ID[model], *_p_entropy(p), ci]
                    tid = len(tasks)
                    tasks.append((cost * t, (tid, sd, model, p, t, entropy)))
                    point_of_task[tid] = pidx

    print_counts(kernels)
    for s in skipped:
        print(f"[skip] {s}")
    print(f"\n[plan] {len(points)} points, {len(tasks)} chunks, "
          f"models={models}, p={p_list}, threads={args.threads}")
    if args.dry_run:
        for pt in points:
            print(f"  {pt['kernel'].name:14s} {pt['model']:10s} p={pt['p']:.1e} "
                  f"trials={pt['trials']:,} chunks={pt['n_chunks']}")
        return 0
    if not tasks:
        print("nothing to run")
        return 0

    csv_path, maj_path, meta_path = _out_paths(args.outdir, args.stem)
    start = _now_kst()
    run_id = start.strftime("%Y%m%dT%H%M%S%z")
    _write_csv(maj_path, MAJ_COLUMNS, maj_rows(kernels))
    print(f"[run] id={run_id} -> {csv_path}")

    # ---- execute ------------------------------------------------------------
    tasks.sort(key=lambda x: -x[0])
    task_cost = {t[1][0]: t[0] for t in tasks}
    cost_total = sum(task_cost.values()) or 1.0
    cost_done = 0.0
    t_wall = time.perf_counter()
    status = "DONE"
    n_done = 0
    last_print = t_wall
    ctx = mp.get_context("fork")
    ex = ProcessPoolExecutor(max_workers=max(1, args.threads), mp_context=ctx,
                             initializer=_worker_init)
    try:
        futs = [ex.submit(run_task, t[1]) for t in tasks]
        for fut in as_completed(futs):
            tid, r = fut.result()
            cost_done += task_cost[tid]
            pt = points[point_of_task[tid]]
            for f in SUM_FIELDS:
                pt["agg"][f] += r.get(f, 0)
            pt["agg"]["cpu_s"] += r["cpu_s"]
            pt["done"] += 1
            n_done += 1
            if pt["done"] == pt["n_chunks"]:
                a = pt["agg"]
                print(f"  [done] {pt['kernel'].name:14s} {pt['model']:10s} "
                      f"p={pt['p']:.1e}  P_corrupt={a['corrupt_trials'] / a['trials']:.6g} "
                      f"({a['corrupt_trials']:,}/{a['trials']:,})", flush=True)
            now = time.perf_counter()
            if now - last_print > 30:
                el = now - t_wall
                frac = cost_done / cost_total
                eta = el * (1 - frac) / frac if frac > 0 else float("nan")
                print(f"  [progress] {n_done}/{len(tasks)} chunks, {el:.0f}s elapsed, "
                      f"~{100 * frac:.0f}% of work, ETA ~{eta:.0f}s", flush=True)
                last_print = now
        ex.shutdown(wait=True)
    except KeyboardInterrupt:
        status = "PARTIAL"
        print("\n[interrupted] cancelling pending chunks; writing partial results",
              file=sys.stderr)
        ex.shutdown(wait=False, cancel_futures=True)
    except Exception:
        status = "FAILED"
        ex.shutdown(wait=False, cancel_futures=True)
        raise
    finally:
        wall = time.perf_counter() - t_wall
        rows = []
        for pt in points:
            if pt["done"] == 0:
                continue
            st = "DONE" if pt["done"] == pt["n_chunks"] else "PARTIAL"
            rows.append(build_row(run_id, pt["kernel"], pt["model"], pt["p"],
                                  pt["agg"], st, args.seed))
        order = {k.name: i for i, k in enumerate(kernels)}
        rows.sort(key=lambda r: (order[r["setting"]], MODELS.index(r["model"]),
                                 r["p_maj"]))
        _write_csv(csv_path, CSV_COLUMNS, rows)
        meta = {
            "run_id": run_id, "status": status,
            "started": start.isoformat(), "finished": _now_kst().isoformat(),
            "wall_s": wall, "csv": os.path.basename(csv_path),
            "maj_csv": os.path.basename(maj_path),
            "threads": args.threads, "seed": args.seed, "models": models,
            "p_list": p_list, "trial_scale": args.trial_scale,
            "trials_override": args.trials, "trials_default": trials,
            "count_chunk_trials": count_chunk_trials,
            "func_chunk_cost": func_chunk_cost,
            "points_total": len(points),
            "points_done": sum(1 for pt in points if pt["done"] == pt["n_chunks"]),
            "chunks_total": len(tasks), "chunks_done": n_done,
            "skipped": skipped,
            "settings": [dict(sdicts[k.name], **{"resolved": k.describe()})
                         for k in kernels],
            "pipedram_commit": PIPEDRAM_COMMIT,
            "git": _git_info(), "host": socket.gethostname(),
            "python": platform.python_version(), "numpy": np.__version__,
            "argv": sys.argv,
        }
        with open(meta_path, "w") as f:
            json.dump(meta, f, indent=2, default=str)
        print_summary(kernels, rows, models)
        print(f"\n[{status}] {len(rows)} rows -> {csv_path}")
        print(f"        MAJ breakdown -> {maj_path}\n        metadata -> {meta_path}")
        print(f"        wall {wall:.1f}s, {n_done}/{len(tasks)} chunks")
    return 0 if status == "DONE" else 1


def _write_csv(path, columns, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow({c: _fmt(r.get(c, "")) for c in columns})
    os.replace(tmp, path)
