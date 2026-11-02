"""SEC-only orchestration adapters to the unchanged qualified native engine."""
from __future__ import annotations
import json
import math
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE = HERE.parent/'2026-11-02_dec_small_group_confirmation'
OLD = HERE.parent/'2026-11-01_cs1_sec_dec_tec_frontier'
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
            'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
sys.path.insert(0, str(BASE))
import dec_runtime as qualified
from dec_campaign import Campaign as QualifiedCampaign

backend = qualified.backend
audit = qualified.audit
independent = qualified.independent
reporter = qualified.reporter
timing = qualified.timing
rtl = qualified.rtl
plan = qualified.plan
legacy = qualified.legacy
save = qualified.save
sha = qualified.sha
stamp = qualified.stamp
native_worker = qualified.native_worker

# Decoder/fixture/fault arithmetic and compiled source remain unchanged. Only
# this process's scheduling/resource policy differs from the earlier campaign.
def prepare_timing(build_dir=None):
    return qualified._timing_prepare(build_dir or HERE/'build/timing')
timing.prepare = prepare_timing

def timing_workers(profile, workers=1, event_bytes=0):
    available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                         if line.startswith('MemAvailable:')))*1024
    nodes = math.ceil(int(profile['M'])/int(profile['g']))*(2*math.ceil(int(profile['N'])/int(profile['L']))-1)
    estimated = nodes*160 + max(32*1024**2, event_bytes*8)
    return max(1, min(int(workers), int(available*.75//estimated))), estimated, available
timing.safe_worker_count = timing_workers

def configuration():
    value = json.loads((HERE/'config.json').read_text())
    assert value['experiment_id'] == 'EXP-20261102-03'
    assert value['code'] == 'SEC' and value['strength'] == 1
    assert value['g_candidates'] == [2, 4] and value['L_candidates'] == [1, 2]
    assert value['confirmation_n'] == 2000 and value['benchmark_n'] == 1
    assert value['paired_policies'] == ['M0', 'M1', 'P0']
    assert value['chunk_size'] == 8
    cr = value['resources']
    assert cr['wall_seconds_per_explicit_launch'] is None and cr['stage_wall_seconds'] is None
    assert cr['time_based_admission'] is False
    assert cr['aggregate_RAM_bytes'] is None and cr['per_worker_AS_bytes'] is None
    assert cr['max_single_thread_workers'] == 63 and cr['reserve_logical_cpus'] == 1
    return value

def profiles(config):
    predecessor = json.loads((OLD/'config.json').read_text())
    return [plan.profile(predecessor, g, L, 1)
            for g in config['g_candidates'] for L in config['L_candidates']]

def seed_namespace(config, campaign_id, stage):
    return f"{config['experiment_id']}/{campaign_id}/{stage}/v1"

def frozen_sources():
    # Include the immutable mechanics actually reused, not their mutable build
    # caches or queue/validation records produced by another process.
    result = legacy.source_hashes()
    for name in ('dec_runtime.py', 'dec_campaign.py'):
        path = BASE/name
        result[str(path.relative_to(REPO))] = sha(path)
    ignored = {'build', '__pycache__', 'validation', 'validation_output', 'runs', '.cache'}
    for path in HERE.rglob('*'):
        rel = path.relative_to(HERE)
        if not path.is_file() or any(part in ignored for part in rel.parts):
            continue
        if path.name in {'queue_state.json', 'queue_plan.json', 'validation.json', 'SETUP_VALIDATION.json'}:
            continue
        if path.suffix in {'.py', '.sh', '.cpp', '.hpp'} or path.name == 'run' or path == HERE/'config.json':
            result[str(path.relative_to(REPO))] = sha(path)
    return result

def check_build(build, config):
    qualified.check_build(build, config)
    assert all(g in build['supported_SEC_parents'] for g in config['g_candidates'])

def prepare_native(config=None):
    config = config or configuration()
    # Read-only reuse avoids recompiling or rewriting an active DEC cache.
    cached = BASE/'build/native/build_receipt.json'
    if cached.exists():
        build = json.loads(cached.read_text())
        check_build(build, config)
        return build
    build = backend.prepare(HERE/'build/native')
    check_build(build, config)
    return build
