"""Explicit resource-only continuation of an existing fixed-n DEC campaign."""
from __future__ import annotations
import argparse
from collections import deque
from datetime import datetime
import fcntl
import json
import multiprocessing
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / '2026-11-02_dec_small_group_confirmation'
sys.path.insert(0, str(BASE))
from dec_campaign import Campaign as OriginalCampaign
from dec_runtime import (REPO, backend, check_build, legacy, native_worker, plan,
                         save, sha, stamp, timing)

def resources(requested, affinity=None, text=None):
    cfg = json.loads((HERE/'config.json').read_text())
    affinity = sorted(os.sched_getaffinity(0) if affinity is None else affinity)
    if len(affinity) <= cfg['reserve_logical_cpus']:
        raise ValueError('one reserved logical CPU and a worker are required')
    path = HERE.parent/'core_config.txt'
    text = (path.read_text() if path.exists() else '') if text is None else text
    words = ' '.join(line.split('#', 1)[0] for line in text.splitlines()).split()
    if words and (len(words) != 1 or not words[0].isdigit() or int(words[0]) < 1):
        raise ValueError('core_config.txt must contain at most one positive integer')
    count = min(requested, cfg['max_single_thread_workers'], len(affinity)-1,
                int(words[0]) if words else len(affinity)-1)
    if count < 1:
        raise ValueError('positive worker count required')
    return dict(workers=count, cpus=affinity[:-1][:count], reserved_cpus=affinity[-1:],
        initial_affinity=affinity, memory=None, per_worker_AS=None, core_config_text=text,
        fixed_RAM_budget=False, wall_seconds_cap=None)

def completed(config, folder, build, verify_hashes=True):
    path = folder/'result.json'
    if not path.exists():
        # A configured, never-launched folder is safe to use as-is. Any partial
        # draw requires separate explicit reconciliation, never silent replay.
        unexpected = [p.name for p in folder.iterdir()
                      if p.name not in {'config.json'} and not p.name.startswith('.')] if folder.exists() else []
        if unexpected:
            raise ValueError(f'nonempty unfinished chunk requires reconciliation: {folder}: {unexpected}')
        return False
    value = json.loads(path.read_text())
    assert value['status'] == 'DONE' and value['native_returncode'] == 0 and value['CRC_EOF_verified'] is True
    for key in ('job_id', 'producer_id', 'chunk_id', 'profile', 'stage', 'seed_namespace', 'trial_ids'):
        assert value[key] == config[key], (folder, key)
    assert value['completed_trial_ids'] == config['trial_ids']
    assert value['completed_attempts'] == len(config['trial_ids'])
    assert json.loads((folder/'config.json').read_text()) == config
    for key in ('binary_sha256', 'solver_sha256', 'source_signature'):
        assert value['build'][key] == build[key]
    if verify_hashes:
        assert sha(folder/value['trial_file']) == value['raw_sha256']
        assert sha(folder/value['events_file']) == value['events_sha256']
    return True

def remaining(frozen, stage_dir, build):
    chunks = plan.chunks(frozen, 8)
    done, todo = [], []
    for cfg in chunks:
        folder = stage_dir/'jobs'/cfg['chunk_id']
        (done if completed(cfg, folder, build) else todo).append(cfg)
    return done, todo

def timing_workers(profile, workers=1, event_bytes=0):
    # This is concurrency admission against currently available host RAM, not an
    # enforced process/aggregate allocation cap. No historical 16GiB budget.
    available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                         if line.startswith('MemAvailable:'))) * 1024
    import math
    nodes = math.ceil(int(profile['M'])/int(profile['g'])) * (2*math.ceil(int(profile['N'])/int(profile['L']))-1)
    estimated = nodes*160 + max(32*1024**2, event_bytes*8)
    return max(1, min(int(workers), int(available*.75//estimated))), estimated, available

class Continuation(OriginalCampaign):
    def __init__(self, args):
        self.args = args; args.mode = 'full'
        self.out = args.resume.resolve()
        self.transition = self.out/'resource_changes/20261102_63_workers_unlimited_RAM'
        assert (self.transition/'drained.json').exists(), 'drain receipt required'
        self.manifest = json.loads((self.out/'manifest.json').read_text())
        assert not (self.out/'completion.json').exists(), 'terminal receipt must be preserved in transition history before continuation'
        self.config = json.loads((self.out/'config_snapshot.json').read_text())
        self.config['resources'].update(max_single_thread_workers=63, reserve_logical_cpus=1,
                                         aggregate_RAM_bytes=None)
        grid = json.loads((self.out/'frozen_grid.json').read_text())
        self.profiles = grid['profiles']; self.campaign_id = self.out.name
        assert len(self.profiles) == 12 and grid['attempts_per_cell'] == 2000
        self.resources = resources(args.workers)
        self.workers = self.resources['workers']; self.cpus = self.resources['cpus']
        os.sched_setaffinity(0, set(self.cpus))
        resource.setrlimit(resource.RLIMIT_AS, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
        self.memory_cap = None; self.phase_memory = None; self.child_as = resource.RLIM_INFINITY
        self.started = time.monotonic() - (time.time()-datetime.fromisoformat(self.manifest['started_at']).timestamp())
        self.frozen = json.loads((self.out/'source_hashes.json').read_text())
        self.adapter_sources = {str(p.relative_to(REPO)):sha(p) for p in HERE.iterdir()
                               if p.suffix in {'.py', '.json', '.sh'} or p.name == 'run'}
        self.context = multiprocessing.get_context('spawn')
        self.active = {}; self.cell = None; self.cell_manifest = None; self.cancelled = None
        self.memory_peak = self.manifest.get('peak_owned_RSS_bytes', 0)
        self.worker_seconds = self.manifest.get('consumed_worker_seconds', 0)
        self.guard_stop = threading.Event()
        self.build = json.loads((self.out/'build_receipt.json').read_text())
        check_build(self.build, self.config)
        self.gate = json.loads((self.out/'independent_validation.json').read_text())
        assert self.gate['status'] == 'PASS' and len(self.gate['large_healthy_controls']) == 3
        self.timing_build = timing.prepare()
        # Explicitly remove the saved MODEL's historical 16GiB concurrency budget.
        timing.safe_worker_count = timing_workers
        replay = timing.run_campaign
        def expanded_replay(root, absolute_deadline, workers=1, **kwargs):
            return replay(root, absolute_deadline, workers=self.workers, **kwargs)
        timing.run_campaign = expanded_replay
        self.manifest.update(status='RUNNING', controller_pid=os.getpid(),
            controller_start_tick=legacy.proc_record(os.getpid())['start_tick'],
            resources=self.resources, workers=self.workers, threads_per_worker=1,
            aggregate_RAM_cap_bytes=None, per_worker_AS_cap_bytes=None,
            resource_transition=str(self.transition.relative_to(self.out)),
            resumed_at=stamp(), resume_adapter_sources=self.adapter_sources,
            resource_change_only=True, original_namespaces_and_fixed_n_preserved=True)
        amendment = dict(status='RUNNING', resumed_at=stamp(), resources=self.resources,
            adapter_sources=self.adapter_sources, native_build_unchanged=True,
            scientific_source_hashes_sha256=sha(self.out/'source_hashes.json'),
            frozen_grid_sha256=sha(self.out/'frozen_grid.json'),
            original_seed_namespaces=grid['namespaces'], automatic_resume=False,
            audit_workers=4, MODEL_workers='up to63; physical availability admission, no fixed RAM cap')
        save(self.transition/'continuation.json', amendment, exclusive=True)
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGUSR1):
            signal.signal(sig, self.interrupted)
        self.persist(); self.source_check()
        self.guard = threading.Thread(target=self.watch, daemon=True); self.guard.start()
        print(json.dumps(dict(run=str(self.out), workers=self.workers, RAM_cap=None,
                              status='RESUMING_ONLY_MISSING_IDS')), flush=True)

    def phase(self, name, fn, memory=None):
        if self.manifest['stages'].get(name, {}).get('status') == 'DONE':
            print(json.dumps(dict(phase=name, status='RETAINED_DONE')), flush=True)
            return None
        prior = self.manifest['stages'].get(name)
        self.manifest['stages'][name] = dict(status='RUNNING', started_at=stamp(),
            wall_seconds_cap=None, RAM_cap_bytes=None, previous_execution=prior)
        self.persist(); print(json.dumps(dict(phase=name, status='RUNNING')), flush=True)
        value = fn()
        self.manifest['stages'][name].update(status='DONE', finished_at=stamp())
        self.persist(); return value

    def violation(self):
        rss = sum(v['rss'] for v in legacy.process_tree(os.getpid()).values())
        self.memory_peak = max(self.memory_peak, rss)
        cr = self.config['resources']
        if legacy.output_bytes(self.out) > cr['raw_output_cap_total_bytes']-64*1024**2:
            return 'TOTAL_OUTPUT_CAP'
        if self.cell and legacy.output_bytes(self.cell) > cr['raw_output_cap_per_cell_bytes']-64*1024**2:
            return 'PER_CELL_OUTPUT_CAP'
        if __import__('shutil').disk_usage(self.out).free < cr['minimum_free_disk_bytes']:
            return 'DISK_FREE_RESERVE'
        return None

    def source_check(self):
        super().source_check()
        assert all(sha(REPO/p) == h for p,h in self.adapter_sources.items()), 'resume adapter changed'

    def start_cell(self, index, profile):
        cell = self.out/'cells'/f"DEC_g{profile['g']}_L{profile['L']}"
        if not cell.exists():
            return super().start_cell(index, profile)
        self.cell = cell
        self.cell_manifest = json.loads((cell/'manifest.json').read_text())
        assert self.cell_manifest['profile'] == profile
        self.cell_manifest.update(workers=self.workers, aggregate_RAM_cap_bytes=None,
            resource_change_only=True, resource_transition=str(self.transition.relative_to(self.out)))
        entry = next(v for v in self.manifest['cells'] if v['path'] == str(cell.relative_to(self.out)))
        entry['status'] = 'RUNNING'; self.persist()

    def stage(self, stage, profile, attempts):
        path = self.cell/stage/'plan.json'
        if not path.exists():
            return super().stage(stage, profile, attempts)
        frozen = json.loads(path.read_text())
        assert len(frozen['jobs']) == 1 and frozen['jobs'][0]['profile'] == profile
        assert frozen['jobs'][0]['trial_ids'] == list(range(attempts))
        done, todo = remaining(frozen, path.parent, self.build)
        save(self.transition/f"retained_{self.cell.name}_{stage}.json", dict(
            plan_sha256=sha(path), seed_namespace=frozen['seed_namespace'],
            retained_chunks=[c['chunk_id'] for c in done],
            retained_trial_ids=[i for c in done for i in c['trial_ids']],
            missing_chunks=[c['chunk_id'] for c in todo],
            missing_trial_ids=[i for c in todo for i in c['trial_ids']],
            retained_raw_hashes_verified=True), exclusive=True)
        pending = deque(todo)
        receipt = dict(self.cell_manifest['stages'].get(stage, {}), status='RUNNING',
            started_at=stamp(), planned_attempts=attempts, planned_chunks=len(done)+len(todo),
            done_chunks=len(done), retained_done_chunks=len(done), wall_seconds_cap=None,
            namespace=frozen['seed_namespace'], resumed_at=stamp())
        self.cell_manifest['stages'][stage] = receipt; self.persist()
        print(json.dumps(dict(cell=self.cell.name, stage=stage, retained_chunks=len(done),
                              remaining_chunks=len(todo), workers=self.workers)), flush=True)
        last_log = len(done)
        while pending or self.active:
            reason = self.cancelled or self.violation()
            if reason:
                self.cancelled = reason; raise RuntimeError(reason)
            free = [c for c in self.cpus if c not in {v['cpu'] for v in self.active.values()}]
            while pending and free:
                cfg = pending.popleft(); cpu = free.pop(0)
                folder = path.parent/'jobs'/cfg['chunk_id']; folder.mkdir(parents=True, exist_ok=True)
                if (folder/'config.json').exists():
                    assert json.loads((folder/'config.json').read_text()) == cfg
                else:
                    save(folder/'config.json', cfg, exclusive=True)
                process = self.context.Process(target=native_worker,
                    args=(cfg, str(folder), self.build, cpu, resource.RLIM_INFINITY))
                process.start(); record = legacy.proc_record(process.pid)
                self.active[cfg['chunk_id']] = dict(process=process, config=cfg, folder=folder,
                    cpu=cpu, start_tick=record['start_tick'] if record else None, started=time.monotonic())
            for key, entry in list(self.active.items()):
                process = entry['process']
                if process.is_alive():continue
                process.join(); self.worker_seconds += time.monotonic()-entry['started']
                value = legacy._recover_chunk(entry['folder'], entry['config'], f'worker_exit_{process.exitcode}')
                del self.active[key]
                assert process.exitcode == 0 and value['status'] == 'DONE', f'incomplete chunk {key}'
                receipt['done_chunks'] += 1
            if receipt['done_chunks']-last_log >= 25:
                print(json.dumps(dict(cell=self.cell.name, stage=stage,
                    completed_chunks=receipt['done_chunks'], planned_chunks=receipt['planned_chunks'])), flush=True)
                last_log = receipt['done_chunks']
            self.persist()
            if pending or self.active:time.sleep(.5)
        receipt.update(status='DONE', finished_at=stamp(), completed_attempts=attempts)
        self.persist()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--resume', type=Path, required=True)
    p.add_argument('--workers', type=int, default=63)
    p.add_argument('--plan', action='store_true')
    args = p.parse_args()
    if args.plan:
        print(json.dumps(dict(resume=str(args.resume.resolve()), resources=resources(args.workers), launched=False), indent=2)); return 0
    with (BASE/'build/launch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        return Continuation(args).execute()

if __name__ == '__main__':
    raise SystemExit(main())
