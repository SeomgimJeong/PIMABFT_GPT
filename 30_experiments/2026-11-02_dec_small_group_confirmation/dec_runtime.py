"""Adapters to the qualified engine; new execution policy, unchanged physics.

The predecessor stays byte-for-byte intact. Only process wall-time limits are
disabled in this process, including spawned workers importing this module.
"""
from __future__ import annotations
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD = HERE.parent / '2026-11-01_cs1_sec_dec_tec_frontier'
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
            'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
sys.path.insert(0, str(OLD))

class NoWallTimeout:
    """Module-local subprocess facade; never modifies Python's subprocess module."""
    def __getattr__(self, key):
        return getattr(subprocess, key)
    def run(self, *args, **kwargs):
        kwargs['timeout'] = None
        return subprocess.run(*args, **kwargs)
    def check_output(self, *args, **kwargs):
        kwargs['timeout'] = None
        return subprocess.check_output(*args, **kwargs)
    def check_call(self, *args, **kwargs):
        kwargs['timeout'] = None
        return subprocess.check_call(*args, **kwargs)

def load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

legacy = load('_dec_qualified_campaign', OLD / 'run_campaign.py')
plan = importlib.import_module('plan')
backend = importlib.import_module('src.backend')
audit = importlib.import_module('validation.audit')
independent = importlib.import_module('validation.independent')
reporter = importlib.import_module('reporting')
timing = importlib.import_module('timing.replay')
streaming = importlib.import_module('timing.streaming')
rtl = importlib.import_module('rtl.run')
# Load lazily imported helpers before installing module-local facades.
audit.stats(); audit.ref(); reporter.previous()
importlib.import_module('validation.codec')
importlib.import_module('timing.rtl_equivalence')
for module in list(sys.modules.values()):
    filename = getattr(module, '__file__', '') or ''
    if (filename.startswith(str(HERE.parent)) and not filename.startswith(str(HERE))
            and getattr(module, 'subprocess', None) is subprocess):
        module.subprocess = NoWallTimeout()

_native_chunk = backend.run_chunk
def unlimited_chunk(config, out_dir, build=None):
    effective = dict(config)
    if 'timeout_seconds' in effective:
        effective['timeout_seconds'] = 0
    return _native_chunk(effective, out_dir, build=build)
backend.run_chunk = unlimited_chunk
_timing_prepare = timing.prepare
def prepare_timing(build_dir=None):
    return _timing_prepare(build_dir or HERE / 'build/timing')
timing.prepare = prepare_timing

sha = legacy.sha
save = legacy.save
stamp = legacy.stamp

def configuration():
    value = json.loads((HERE / 'config.json').read_text())
    assert value['confirmation_n'] == 2000 and value['benchmark_n'] == 1
    assert value['paired_policies'] == ['M0', 'M1', 'P0']
    assert value['resources']['wall_seconds_per_explicit_launch'] is None
    assert value['resources']['stage_wall_seconds'] is None
    assert value['resources']['time_based_admission'] is False
    assert value['g_candidates'] and value['L_candidates']
    assert len(set(value['g_candidates'])) == len(value['g_candidates'])
    assert len(set(value['L_candidates'])) == len(value['L_candidates'])
    assert set(value['g_candidates']) <= {2, 4, 8}
    assert set(value['L_candidates']) <= {1, 2, 4, 8}
    assert 1 <= value['chunk_size'] <= 8
    return value

def profiles(config):
    predecessor = json.loads((OLD / 'config.json').read_text())
    return [plan.profile(predecessor, g, L, 2)
            for g in config['g_candidates'] for L in config['L_candidates']]

def frozen_sources():
    sources = legacy.source_hashes()
    for path in HERE.rglob('*'):
        if path.is_file() and not any(x in {'build', '__pycache__', 'validation_output'}
                                     for x in path.relative_to(HERE).parts):
            if path.suffix in {'.py', '.json', '.sh', '.md'} or path.name == 'run':
                sources[str(path.relative_to(REPO))] = sha(path)
    return sources

def native_worker(*args):
    # Importing this module in a spawned child installs the same no-time policy.
    legacy._worker(*args)

def check_build(build, config):
    backend.verify_build(build)
    assert build['source_signature'] == config['qualified_source_signature'], 'unqualified producer sources'
    assert build['solver_sha256'] == config['qualified_solver_sha256'], 'unqualified matrix table'

def seed_namespace(config, campaign_id, stage):
    return f"{config['experiment_id']}/{campaign_id}/{stage}/v1"
