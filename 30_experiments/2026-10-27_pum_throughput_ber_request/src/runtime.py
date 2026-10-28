"""Shared output/provenance helpers; workers use one native thread."""
from __future__ import annotations
import csv
from datetime import datetime
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from zoneinfo import ZoneInfo

BASE=Path(__file__).resolve().parents[1]
REPO=BASE.parents[1]
RUNS=REPO/"30_experiments/runs"
EXPERIMENT_DIRS={"EXP-20261027-02":"EXP-20261027-02_pum_throughput",
                 "EXP-20261027-03":"EXP-20261027-03_pum_sec_to_qec_ber",
                 "EXP-20261027-04":"EXP-20261027-04_pim_binomial_ber"}


def now():
    return datetime.now(ZoneInfo("Asia/Seoul")).isoformat()


def stamp():
    return datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%dT%H%M%S_%f%z")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+".tmp")
    temporary.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    os.replace(temporary,path)


def csv_save(path,rows):
    rows=list(rows);path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=keys,lineterminator="\n")
        writer.writeheader()
        writer.writerows({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()} for row in rows)


def source_hashes():
    paths=[BASE/"run_experiments.py",BASE/"run.sh",*BASE.glob("src/**/*.py"),*BASE.glob("src/**/*.cpp"),
           *BASE.glob("tests/*.py"),*BASE.glob("tools/*.py")]
    return {str(p.relative_to(REPO)):sha(p) for p in sorted(set(paths)) if p.is_file()}


def environment():
    return dict(python=sys.version,platform=platform.platform(),cpu_count=os.cpu_count(),
                initial_affinity=sorted(os.sched_getaffinity(0)),memory=Path("/proc/meminfo").read_text(),
                git_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),
                git_status=subprocess.check_output(["git","status","--porcelain=v1"],cwd=REPO,text=True),
                numerical_packages={name:importlib.metadata.version(name) for name in ("numpy","scipy","matplotlib")},
                native_thread_limits={k:os.environ.get(k) for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS")})


def configure_resources(jobs=63):
    if jobs<1 or jobs>63:
        raise ValueError("jobs must be between1 and63")
    available=sorted(os.sched_getaffinity(0))
    # Reserve a CPU by affinity, not merely by counting worker processes.
    allowed=available[:-1] if len(available)>1 else available
    os.sched_setaffinity(0,allowed)
    total_kib=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemTotal:')))
    return dict(requested_jobs=jobs,max_jobs=min(jobs,len(allowed)),worker_cpus=allowed,
                reserved_cpu=available[-1] if len(available)>1 else None,
                worker_address_space_MiB=768,source_build_reserved_jobs=4,
                aggregate_RSS_guard_bytes=total_kib*1024//2,
                memory_scope="768MiB per-process address-space cap inherited by children; aggregate owned-tree RSS sampled every5s and stopped at half physical RAM; not a cgroup hard limit")


def rss_tree(pid):
    """Read only RSS/child PIDs of owned processes; no command-line capture."""
    pending=[int(pid)];seen=set();rss=0
    page=os.sysconf('SC_PAGE_SIZE')
    while pending:
        current=pending.pop()
        if current in seen:continue
        seen.add(current)
        try:
            rss+=int(Path(f'/proc/{current}/statm').read_text().split()[1])*page
            pending.extend(map(int,Path(f'/proc/{current}/task/{current}/children').read_text().split()))
        except (OSError,ValueError,IndexError):pass
    return rss
