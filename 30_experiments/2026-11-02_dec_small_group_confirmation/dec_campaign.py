"""Manual fixed-n DEC confirmation; no campaign, stage, or tool wall cap."""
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
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
from dec_runtime import (HERE, REPO, audit, backend, check_build, configuration,
    frozen_sources, independent, legacy, native_worker, plan, profiles, reporter,
    save, seed_namespace, sha, stamp, timing)

def resource_plan(config, requested, affinity=None, core_text=None, available=None):
    cr = config['resources']
    affinity = sorted(os.sched_getaffinity(0) if affinity is None else affinity)
    reserve = cr['reserve_logical_cpus']
    if len(affinity) <= reserve:
        raise RuntimeError('insufficient CPU affinity to preserve reserved logical CPUs')
    cpus = affinity[:-reserve]
    core = HERE.parent / 'core_config.txt'
    core_text = (core.read_text() if core.exists() else '') if core_text is None else core_text
    words = ' '.join(line.split('#', 1)[0] for line in core_text.splitlines()).split()
    if words and (len(words) != 1 or not words[0].isdigit() or int(words[0]) < 1):
        raise ValueError('core_config.txt must be blank/comments or one positive integer')
    if available is None:
        available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                             if line.startswith('MemAvailable:'))) * 1024
    memory = min(cr['aggregate_RAM_bytes'], available // 4)
    if memory < 1024**3:
        raise RuntimeError('less than 1 GiB safe aggregate memory')
    workers = min(requested, cr['max_single_thread_workers'], len(cpus),
                  int(words[0]) if words else len(cpus), max(1, (memory - 512*1024**2) // (768*1024**2)))
    if workers < 1:
        raise ValueError('workers must be positive')
    return dict(workers=workers, cpus=cpus[:workers], reserved_cpus=affinity[-reserve:],
                initial_affinity=affinity, memory=memory, available=available, core_config_text=core_text)

class Campaign:
    def __init__(self, args):
        self.args = args
        self.config = configuration()
        self.profiles = profiles(self.config)
        self.resources = resource_plan(self.config, args.workers)
        self.workers = self.resources['workers']; self.cpus = self.resources['cpus']
        os.sched_setaffinity(0, set(self.cpus))
        self.memory_cap = self.resources['memory']
        resource.setrlimit(resource.RLIMIT_AS, (self.memory_cap, self.memory_cap))
        self.child_as = min(2*1024**3, self.memory_cap // (self.workers + 1))
        self.started = time.monotonic()
        campaign_id = datetime.now().astimezone().strftime('campaign_%Y%m%dT%H%M%S_%f%z')
        self.out = (args.output or HERE.parent / f"runs/{self.config['experiment_id']}_dec_small_group_confirmation" / campaign_id).resolve()
        self.out.mkdir(parents=True, exist_ok=False)
        self.campaign_id = self.out.name
        self.frozen = frozen_sources()
        self.context = multiprocessing.get_context('spawn')
        self.active = {}; self.cell = None; self.cell_manifest = None
        self.cancelled = None; self.memory_peak = 0; self.worker_seconds = 0.
        self.build = None; self.phase_memory = self.memory_cap
        self.guard_stop = threading.Event()
        self.manifest = dict(experiment_id=self.config['experiment_id'], status='PREPARING',
            mode=args.mode, started_at=stamp(), controller_pid=os.getpid(),
            controller_start_tick=legacy.proc_record(os.getpid())['start_tick'],
            base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
            wall_seconds_cap=None, original_deadline_unix=None, stage_wall_seconds_cap=None,
            time_based_admission=False, automatic_resume=False, resources=self.resources,
            aggregate_RAM_cap_bytes=self.memory_cap, per_worker_AS_cap_bytes=self.child_as,
            threads_per_worker=1, cells=[], stages={},
            native_timing='UNAVAILABLE', physical_error_calibration='UNAVAILABLE_GRAPH_IID_PROXY',
            physical_area_and_achieved_frequency='UNAVAILABLE_NO_PDK')
        save(self.out / 'config_snapshot.json', self.config, exclusive=True)
        save(self.out / 'source_hashes.json', self.frozen, exclusive=True)
        save(self.out / 'frozen_grid.json', dict(frozen_at=stamp(), profiles=self.profiles,
            attempts_per_cell=2000, total_confirmation_attempts=2000*len(self.profiles),
            stages=['benchmark', 'confirmation'], no_outcome_selection=True,
            namespaces={stage: seed_namespace(self.config, self.campaign_id, stage)
                        for stage in ('benchmark', 'confirmation')},
            deep_sample_rule='benchmark trial0 for EVERY frozen configuration; no outcome selection'), exclusive=True)
        save(self.out / 'pid.json', dict(pid=os.getpid(), start_tick=self.manifest['controller_start_tick'],
            argv=sys.argv, started_at=stamp()), exclusive=True)
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1):
            signal.signal(sig, self.interrupted)
        self.persist()
        self.guard = threading.Thread(target=self.watch, daemon=True)
        self.guard.start()
        print(json.dumps(dict(run=str(self.out), workers=self.workers, wall_seconds_cap=None,
                              configurations=len(self.profiles), status='PREPARING')), flush=True)

    def interrupted(self, signum, frame):
        self.cancelled = self.cancelled or f'CONTROLLER_SIGNAL_{signum}'
        # Pool context managers otherwise wait for in-flight replay/audit work
        # before the outer exception handler gets control. Stop our descendants
        # here so a user/resource interruption takes effect during those phases.
        legacy.terminate_owned_descendants()
        raise InterruptedError(self.cancelled)

    def violation(self):
        rss = sum(v['rss'] for v in legacy.process_tree(os.getpid()).values())
        self.memory_peak = max(self.memory_peak, rss)
        if rss > min(self.memory_cap, self.phase_memory):
            return 'AGGREGATE_MEMORY_CAP'
        cr = self.config['resources']
        if legacy.output_bytes(self.out) > cr['raw_output_cap_total_bytes'] - 64*1024**2:
            return 'TOTAL_OUTPUT_CAP'
        if self.cell and legacy.output_bytes(self.cell) > cr['raw_output_cap_per_cell_bytes'] - 64*1024**2:
            return 'PER_CELL_OUTPUT_CAP'
        if shutil.disk_usage(self.out).free < cr['minimum_free_disk_bytes']:
            return 'DISK_FREE_RESERVE'
        return None

    def watch(self):
        while not self.guard_stop.wait(3):
            try:
                reason = self.violation()
                if reason:
                    self.cancelled = reason
                    os.kill(os.getpid(), signal.SIGUSR1)
                    return
            except OSError:
                self.cancelled = 'RESOURCE_WATCHDOG_IO_FAILURE'
                os.kill(os.getpid(), signal.SIGUSR1)
                return

    def persist(self):
        self.manifest.update(elapsed_wall_seconds=time.monotonic()-self.started,
            peak_owned_RSS_bytes=self.memory_peak, consumed_worker_seconds=self.worker_seconds)
        save(self.out / 'manifest.json', self.manifest)
        if self.cell is not None and self.cell_manifest is not None:
            save(self.cell / 'manifest.json', self.cell_manifest)

    def phase(self, name, fn, memory=None):
        self.phase_memory = min(self.memory_cap, memory or self.memory_cap)
        self.manifest['stages'][name] = dict(status='RUNNING', started_at=stamp(), wall_seconds_cap=None)
        self.persist()
        print(json.dumps(dict(phase=name, status='RUNNING')), flush=True)
        result = fn()
        self.manifest['stages'][name].update(status='DONE', finished_at=stamp())
        self.phase_memory = self.memory_cap
        self.persist()
        return result

    def prepare(self):
        self.build = backend.prepare(HERE / 'build/native')
        check_build(self.build, self.config)
        save(self.out / 'build_receipt.json', self.build, exclusive=True)
        gate = independent.validate_backend(self.build, self.out / 'validation',
                                            include_large=self.args.mode == 'full')
        assert gate['status'] == 'PASS'
        save(self.out / 'independent_validation.json', gate, exclusive=True)
        self.gate = gate
        if self.args.mode == 'full':
            self.timing_build = timing.prepare()
            from timing.rtl_equivalence import check
            save(self.out / 'timing_equivalence.json', check(self.timing_build), exclusive=True)
            save(self.out / 'mapping_fairness.json', timing.mapping_reference(self.timing_build), exclusive=True)

    def start_cell(self, index, profile):
        self.cell = self.out / 'cells' / f"DEC_g{profile['g']}_L{profile['L']}"
        self.cell.mkdir(parents=True, exist_ok=False)
        self.cell_manifest = dict(experiment_id=self.config['experiment_id'], status='PREPARING',
            started_at=stamp(), parent_campaign=str(self.out), profile=profile, stages={},
            wall_seconds_cap=None, time_based_admission=False, workers=self.workers,
            aggregate_RAM_cap_bytes=self.memory_cap, source_changes_during_execution=False)
        self.manifest['cells'].append(dict(path=str(self.cell.relative_to(self.out)),
            profile=profile, status='RUNNING'))
        predecessor = json.loads((HERE.parent / self.config['predecessor'] / 'config.json').read_text())
        predecessor.update(experiment_id=self.config['experiment_id'])
        predecessor['resources'] = self.config['resources']
        save(self.cell / 'config_snapshot.json', predecessor, exclusive=True)
        save(self.cell / 'source_hashes.json', self.frozen, exclusive=True)
        save(self.cell / 'build_receipt.json', self.build, exclusive=True)
        save(self.cell / 'independent_validation.json', self.gate, exclusive=True)
        save(self.cell / 'audit/predeclared_deep_samples.json', dict(declared_at=stamp(),
            strengths=[2], p=1.7e-6, trial_ids=[0], profile=profile,
            selection_rule='benchmark trial0 for this one frozen cell, every grid cell audited'), exclusive=True)
        # Hardware is a FIXED declared sensitivity model, not selected by outcomes.
        save(self.cell / 'timing/frozen_hardware_scenarios.json', dict(status='FROZEN_PREDECLARED_MODEL',
            frozen_at=time.time(), scenarios=[timing.scenarios()[0]],
            profiles=[dict(profile=profile, profile_key=plan.digest(profile))],
            selection='fixed before any draws; no empirical throughput admission',
            native_timing='UNAVAILABLE', new_MC_samples=0,
            equivalence_sha256=sha(self.out / 'timing_equivalence.json'),
            mapping_fairness_sha256=sha(self.out / 'mapping_fairness.json')), exclusive=True)
        save(self.cell / 'frozen_confirmation_selection.json', dict(frozen_at=stamp(), profiles=[profile],
            selection='all user-requested grid cells, frozen before first campaign draw',
            parent_frozen_grid_sha256=sha(self.out / 'frozen_grid.json')), exclusive=True)
        self.persist()

    def stage(self, stage, profile, attempts):
        namespace = seed_namespace(self.config, self.campaign_id, stage)
        frozen = plan.make_plan(stage, [profile], attempts, namespace)
        frozen['frozen_at'] = stamp()
        save(self.cell / stage / 'plan.json', frozen, exclusive=True)
        pending = deque(plan.chunks(frozen, self.config['chunk_size']))
        original = list(pending)
        receipt = dict(status='RUNNING', started_at=stamp(), wall_seconds_cap=None,
            planned_attempts=attempts, namespace=namespace, planned_chunks=len(original), done_chunks=0)
        self.cell_manifest['stages'][stage] = receipt
        self.persist(); next_log = 200
        while pending or self.active:
            if self.cancelled:
                raise InterruptedError(self.cancelled)
            reason = self.violation()
            if reason:
                self.cancelled = reason
                raise RuntimeError(reason)
            free = [cpu for cpu in self.cpus if cpu not in {v['cpu'] for v in self.active.values()}]
            while pending and free:
                config = pending.popleft(); cpu = free.pop(0)
                folder = self.cell / stage / 'jobs' / config['chunk_id']
                folder.mkdir(parents=True, exist_ok=False)
                save(folder / 'config.json', config, exclusive=True)
                process = self.context.Process(target=native_worker,
                    args=(config, str(folder), self.build, cpu, self.child_as))
                process.start()
                record = legacy.proc_record(process.pid)
                self.active[config['chunk_id']] = dict(process=process, config=config, folder=folder,
                    cpu=cpu, started=time.monotonic(), start_tick=record['start_tick'] if record else None)
            for key, entry in list(self.active.items()):
                process = entry['process']
                if process.is_alive():
                    continue
                process.join()
                self.worker_seconds += time.monotonic()-entry['started']
                result = legacy._recover_chunk(entry['folder'], entry['config'], f'worker_exit_{process.exitcode}')
                del self.active[key]
                if process.exitcode != 0 or result.get('status') != 'DONE':
                    raise RuntimeError(f"incomplete native chunk {key}; no automatic retry or extra samples")
                receipt['done_chunks'] += 1
            done = min(attempts, receipt['done_chunks'] * self.config['chunk_size'])
            if done >= next_log:
                print(json.dumps(dict(cell=self.cell.name, stage=stage, completed_chunks=receipt['done_chunks'],
                                      planned_chunks=len(original))), flush=True)
                next_log += 200
            self.persist()
            if pending or self.active:
                time.sleep(.5)
        receipt.update(status='DONE', finished_at=stamp(), completed_attempts=attempts)
        self.persist()

    def source_check(self):
        changes = [path for path, expected in self.frozen.items() if sha(REPO / path) != expected]
        self.manifest['source_changes_during_execution'] = changes
        if self.cell_manifest is not None:
            self.cell_manifest['source_changes_during_execution'] = changes
        self.persist()
        assert not changes, f'frozen sources changed: {changes}'

    def execute(self):
        try:
            self.phase('validation', self.prepare)
            if self.args.mode == 'validate':
                self.manifest['status'] = 'VALIDATION_ONLY_PASS_NOT_LAUNCHED'
            else:
                for index, profile in enumerate(self.profiles):
                    self.start_cell(index, profile)
                    name = self.cell.name
                    self.phase(name + '/benchmark', lambda: self.stage('benchmark', profile, 1))
                    self.phase(name + '/confirmation', lambda: self.stage('confirmation', profile, 2000))
                    self.source_check()
                    quality = self.phase(name + '/report', lambda: reporter.aggregate(self.cell, make_plots=True))
                    assert quality['status'] == 'PASS'
                    from dec_audit import run as saved_audit
                    self.phase(name + '/audit', lambda: saved_audit(self.cell, self.build, min(4, self.workers)), 4*1024**3)
                    replay = self.phase(name + '/latency', lambda: timing.run_campaign(self.cell,
                        absolute_deadline=float('inf'), workers=min(4, self.workers), stages=['confirmation']))
                    assert replay['status'] == 'DONE_MODEL' and replay['records'] == 8000
                    self.source_check()
                    self.cell_manifest.update(status='DONE_QUALITY_AND_MODEL', postrun_audit_status='PASS',
                                              finished_at=stamp())
                    self.manifest['cells'][-1]['status'] = 'DONE_QUALITY_AND_MODEL'
                    self.persist()
                    reporter.refresh_status(self.cell)
                    self.cell = None; self.cell_manifest = None
                from dec_rtl import run as circuits
                # One shared set of six actual/hash-verified circuits for all L.
                self.phase('rtl', lambda: circuits(self.out, self.config, self.profiles), 8*1024**3)
                self.source_check()
                self.manifest['status'] = 'DONE'
                from dec_report import summarize
                self.phase('summary', lambda: summarize(self.out))
            self.source_check()
            self.manifest['finished_at'] = stamp()
            self.persist()
            completion = dict(status=self.manifest['status'], run=str(self.out), finished_at=stamp(),
                              wall_seconds_cap=None, new_confirmation_attempts=0 if self.args.mode=='validate' else 2000*len(self.profiles))
            save(self.out / 'completion.json', completion, exclusive=True)
            (self.out / ('DONE' if self.args.mode == 'full' else 'VALIDATION_DONE')).write_text(stamp()+'\n')
            print('\a' + json.dumps(completion), flush=True)
            return 0
        except BaseException as exc:
            self.guard_stop.set()
            legacy.terminate_owned_descendants()
            for entry in self.active.values():
                entry['process'].join(timeout=1)
                legacy._recover_chunk(entry['folder'], entry['config'], self.cancelled or str(exc))
            self.active.clear()
            if self.cell_manifest is not None:
                self.cell_manifest.update(status='PARTIAL_OR_FAILED', stop_reason=self.cancelled or str(exc))
                for stage in self.cell_manifest['stages'].values():
                    if stage['status'] == 'RUNNING':
                        stage.update(status='PARTIAL', stop_reason=self.cancelled or str(exc))
                self.manifest['cells'][-1]['status'] = 'PARTIAL_OR_FAILED'
            self.manifest.update(status='PARTIAL_OR_FAILED', finished_at=stamp(),
                                 stop_reason=self.cancelled or f'{type(exc).__name__}: {exc}')
            for stage in self.manifest['stages'].values():
                if stage['status'] == 'RUNNING':
                    stage.update(status='PARTIAL_OR_FAILED', finished_at=stamp())
            (self.out / 'failure.txt').write_text(traceback.format_exc())
            self.persist()
            save(self.out / 'completion.json', dict(status='PARTIAL_OR_FAILED', run=str(self.out),
                reason=self.manifest['stop_reason'], finished_at=stamp(), wall_seconds_cap=None), exclusive=True)
            (self.out / 'FAILED').write_text(self.manifest['stop_reason']+'\n')
            print(json.dumps(dict(run=str(self.out), status=self.manifest['status'],
                                  reason=self.manifest['stop_reason'])), flush=True)
            return 1
        finally:
            self.guard_stop.set()
            self.guard.join(timeout=3)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('full', 'validate', 'plan'), default='full')
    parser.add_argument('--workers', type=int, default=16)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    config = configuration()
    resources = resource_plan(config, args.workers)
    if args.mode == 'plan':
        print(json.dumps(dict(config=config, resources=resources, profiles=profiles(config),
                             total_confirmation_attempts=2000*len(profiles(config)), launched=False), indent=2))
        return 0
    (HERE / 'build').mkdir(exist_ok=True)
    with (HERE / 'build/launch.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('another launcher owns this campaign lock; refusing duplicate execution')
        if shutil.disk_usage(HERE).free < config['resources']['minimum_free_disk_bytes'] + 1024**3:
            raise SystemExit('insufficient disk reserve; no run launched')
        return Campaign(args).execute()

if __name__ == '__main__':
    raise SystemExit(main())
