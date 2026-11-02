"""Fresh fixed-n SEC confirmation, user-approved to follow the DEC run."""
from __future__ import annotations
import argparse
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
from sec_runtime import (HERE, REPO, OLD, BASE, QualifiedCampaign, audit, backend,
    configuration, profiles, frozen_sources, prepare_native, independent, legacy,
    plan, reporter, save, seed_namespace, sha, stamp, timing)

def resource_plan(config, requested, affinity=None, core_text=None, available=None):
    cr = config['resources']
    affinity = sorted(os.sched_getaffinity(0) if affinity is None else affinity)
    reserve = cr['reserve_logical_cpus']
    if len(affinity) <= reserve:
        raise RuntimeError('one reserved logical CPU plus a worker is required')
    core = HERE.parent/'core_config.txt'
    text = (core.read_text() if core.exists() else '') if core_text is None else core_text
    words = ' '.join(line.split('#', 1)[0] for line in text.splitlines()).split()
    if words and (len(words) != 1 or not words[0].isdigit() or int(words[0]) < 1):
        raise ValueError('core_config.txt must be blank/comments or one positive integer')
    workers = min(requested, cr['max_single_thread_workers'], len(affinity)-reserve,
                  int(words[0]) if words else len(affinity)-reserve)
    if workers < 1:
        raise ValueError('positive worker count required')
    if available is None:
        available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines()
                             if line.startswith('MemAvailable:')))*1024
    return dict(workers=workers, cpus=affinity[:-reserve][:workers], reserved_cpus=affinity[-reserve:],
        initial_affinity=affinity, core_config_text=text, available_memory_at_start=available,
        memory=None, per_worker_AS=None, wall_seconds_cap=None)

class Campaign(QualifiedCampaign):
    # Reuse verified chunk dispatch, cancellation, persistence and source checks.
    # SEC profiles are data passed into that scheduler; they never select DEC.
    def __init__(self, args):
        self.args = args; self.config = configuration(); self.profiles = profiles(self.config)
        self.resources = resource_plan(self.config, args.workers)
        self.workers = self.resources['workers']; self.cpus = self.resources['cpus']
        os.sched_setaffinity(0, set(self.cpus))
        resource.setrlimit(resource.RLIMIT_AS, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
        self.memory_cap = None; self.phase_memory = None; self.child_as = resource.RLIM_INFINITY
        self.started = time.monotonic()
        campaign_id = datetime.now().astimezone().strftime('campaign_%Y%m%dT%H%M%S_%f%z')
        self.out = (args.output or HERE.parent/f"runs/{self.config['experiment_id']}_sec_small_group_confirmation"/campaign_id).resolve()
        self.out.mkdir(parents=True, exist_ok=False); self.campaign_id = self.out.name
        self.frozen = frozen_sources(); self.context = multiprocessing.get_context('spawn')
        self.active = {}; self.cell = None; self.cell_manifest = None; self.cancelled = None
        self.memory_peak = 0; self.worker_seconds = 0.; self.build = None
        self.guard_stop = threading.Event()
        self.manifest = dict(experiment_id=self.config['experiment_id'], code='SEC', strength=1,
            status='PREPARING', mode=args.mode, started_at=stamp(),
            controller_pid=os.getpid(), controller_start_tick=legacy.proc_record(os.getpid())['start_tick'],
            base_commit=subprocess.check_output(['git','rev-parse','HEAD'], cwd=REPO, text=True).strip(),
            wall_seconds_cap=None, original_deadline_unix=None, stage_wall_seconds_cap=None,
            aggregate_RAM_cap_bytes=None, per_worker_AS_cap_bytes=None,
            time_based_admission=False, automatic_resume=False, resources=self.resources,
            workers=self.workers, threads_per_worker=1, stages={}, cells=[],
            native_timing='UNAVAILABLE', physical_error_calibration='UNAVAILABLE_GRAPH_IID_PROXY',
            physical_area_and_achieved_frequency='UNAVAILABLE_NO_PDK',
            no_outcome_dependent_confirmation_stopping=True)
        save(self.out/'config_snapshot.json', self.config, exclusive=True)
        save(self.out/'source_hashes.json', self.frozen, exclusive=True)
        save(self.out/'frozen_grid.json', dict(frozen_at=stamp(), code='SEC', strength=1,
            profiles=self.profiles, attempts_per_cell=2000, total_confirmation_attempts=8000,
            stages=['benchmark','confirmation'], no_outcome_selection=True,
            namespaces={s:seed_namespace(self.config,self.campaign_id,s) for s in ('benchmark','confirmation')},
            deep_sample_rule='benchmark trial0 for EVERY frozen SEC configuration; no outcome selection'), exclusive=True)
        save(self.out/'pid.json', dict(pid=os.getpid(),start_tick=self.manifest['controller_start_tick'],
                                      argv=sys.argv,started_at=stamp()), exclusive=True)
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1):
            signal.signal(sig,self.interrupted)
        self.persist(); self.guard = threading.Thread(target=self.watch,daemon=True); self.guard.start()
        print(json.dumps(dict(run=str(self.out),code='SEC',workers=self.workers,
                              RAM_cap_bytes=None,wall_seconds_cap=None,status='PREPARING')),flush=True)

    def violation(self):
        self.memory_peak = max(self.memory_peak, sum(v['rss'] for v in legacy.process_tree(os.getpid()).values()))
        cr = self.config['resources']
        if legacy.output_bytes(self.out) > cr['raw_output_cap_total_bytes']-64*1024**2:
            return 'TOTAL_OUTPUT_CAP'
        if self.cell and legacy.output_bytes(self.cell) > cr['raw_output_cap_per_cell_bytes']-64*1024**2:
            return 'PER_CELL_OUTPUT_CAP'
        if shutil.disk_usage(self.out).free < cr['minimum_free_disk_bytes']:
            return 'DISK_FREE_RESERVE'
        return None

    def phase(self,name,fn,memory=None):
        self.manifest['stages'][name] = dict(status='RUNNING',started_at=stamp(),
                                            wall_seconds_cap=None,RAM_cap_bytes=None)
        self.persist(); print(json.dumps(dict(phase=name,status='RUNNING')),flush=True)
        value=fn(); self.manifest['stages'][name].update(status='DONE',finished_at=stamp())
        self.persist(); return value

    def prepare(self):
        self.build=prepare_native(self.config)
        save(self.out/'build_receipt.json',self.build,exclusive=True)
        # Independent helper binaries belong to the active predecessor cache.
        # Their validated implementations are reused; prepare is byte-identical.
        self.gate=independent.validate_backend(self.build,self.out/'validation',include_large=self.args.mode=='full')
        assert self.gate['status']=='PASS'
        save(self.out/'independent_validation.json',self.gate,exclusive=True)
        if self.args.mode=='full':
            self.timing_build=timing.prepare()
            from timing.rtl_equivalence import check
            save(self.out/'timing_equivalence.json',check(self.timing_build),exclusive=True)
            save(self.out/'mapping_fairness.json',timing.mapping_reference(self.timing_build),exclusive=True)

    def start_cell(self,index,profile):
        assert profile['t']==1 and profile['code']=='SEC'
        self.cell=self.out/'cells'/f"SEC_g{profile['g']}_L{profile['L']}"
        self.cell.mkdir(parents=True,exist_ok=False)
        self.cell_manifest=dict(experiment_id=self.config['experiment_id'],code='SEC',strength=1,
            profile=profile,status='PREPARING',started_at=stamp(),parent_campaign=str(self.out),stages={},
            workers=self.workers,aggregate_RAM_cap_bytes=None,per_worker_AS_cap_bytes=None,
            wall_seconds_cap=None,time_based_admission=False,source_changes_during_execution=False)
        self.manifest['cells'].append(dict(path=str(self.cell.relative_to(self.out)),profile=profile,status='RUNNING'))
        predecessor=json.loads((OLD/'config.json').read_text())
        predecessor.update(experiment_id=self.config['experiment_id'],code='SEC',strength=1)
        predecessor['resources']=self.config['resources']
        save(self.cell/'config_snapshot.json',predecessor,exclusive=True)
        save(self.cell/'source_hashes.json',self.frozen,exclusive=True)
        save(self.cell/'build_receipt.json',self.build,exclusive=True)
        save(self.cell/'independent_validation.json',self.gate,exclusive=True)
        save(self.cell/'audit/predeclared_deep_samples.json',dict(declared_at=stamp(),strengths=[1],
            p=1.7e-6,trial_ids=[0],profile=profile,
            selection_rule='benchmark trial0 for this frozen SEC cell; every grid cell audited'),exclusive=True)
        save(self.cell/'timing/frozen_hardware_scenarios.json',dict(status='FROZEN_PREDECLARED_MODEL',
            frozen_at=time.time(),scenarios=[timing.scenarios()[0]],
            profiles=[dict(profile=profile,profile_key=plan.digest(profile))],
            selection='fixed before any draws; no empirical throughput admission',
            native_timing='UNAVAILABLE',new_MC_samples=0,
            equivalence_sha256=sha(self.out/'timing_equivalence.json'),
            mapping_fairness_sha256=sha(self.out/'mapping_fairness.json')),exclusive=True)
        save(self.cell/'frozen_confirmation_selection.json',dict(frozen_at=stamp(),profiles=[profile],
            selection='all four SEC cells frozen before first campaign draw',
            parent_frozen_grid_sha256=sha(self.out/'frozen_grid.json')),exclusive=True)
        self.persist()

    def execute(self):
        try:
            self.phase('validation',self.prepare)
            if self.args.mode=='validate':
                self.manifest['status']='VALIDATION_ONLY_PASS_NOT_LAUNCHED'
            else:
                for index,profile in enumerate(self.profiles):
                    self.start_cell(index,profile);name=self.cell.name
                    self.phase(name+'/benchmark',lambda:self.stage('benchmark',profile,1))
                    self.phase(name+'/confirmation',lambda:self.stage('confirmation',profile,2000))
                    self.source_check()
                    from sec_report import aggregate as quality_report
                    quality=self.phase(name+'/report',lambda:quality_report(self.cell,make_plots=True))
                    assert quality['status']=='PASS'
                    from sec_audit import run as saved_audit
                    self.phase(name+'/audit',lambda:saved_audit(self.cell,self.build,min(4,self.workers)))
                    replay=self.phase(name+'/latency',lambda:timing.run_campaign(self.cell,
                        absolute_deadline=float('inf'),workers=self.workers,stages=['confirmation']))
                    assert replay['status']=='DONE_MODEL' and replay['records']==8000
                    self.source_check()
                    self.cell_manifest.update(status='DONE_QUALITY_AND_MODEL',postrun_audit_status='PASS',finished_at=stamp())
                    self.manifest['cells'][-1]['status']='DONE_QUALITY_AND_MODEL'
                    self.persist();reporter.refresh_status(self.cell)
                    self.cell=None;self.cell_manifest=None
                from sec_rtl import run as circuits
                self.phase('rtl',lambda:circuits(self.out,self.config,self.profiles))
                self.source_check();self.manifest['status']='DONE'
                from sec_report import summarize
                self.phase('summary',lambda:summarize(self.out))
            self.source_check();self.manifest['finished_at']=stamp();self.persist()
            completion=dict(status=self.manifest['status'],code='SEC',strength=1,run=str(self.out),
                finished_at=stamp(),wall_seconds_cap=None,RAM_cap_bytes=None,
                new_confirmation_attempts=0 if self.args.mode=='validate' else 8000)
            save(self.out/'completion.json',completion,exclusive=True)
            (self.out/('DONE' if self.args.mode=='full' else 'VALIDATION_DONE')).write_text(stamp()+'\n')
            print('\a'+json.dumps(completion),flush=True);return 0
        except BaseException as exc:
            self.guard_stop.set();legacy.terminate_owned_descendants()
            for entry in self.active.values():
                entry['process'].join(timeout=1)
                legacy._recover_chunk(entry['folder'],entry['config'],self.cancelled or str(exc))
            self.active.clear()
            if self.cell_manifest is not None:
                self.cell_manifest.update(status='PARTIAL_OR_FAILED',stop_reason=self.cancelled or str(exc))
                for stage in self.cell_manifest['stages'].values():
                    if stage['status']=='RUNNING':stage.update(status='PARTIAL',stop_reason=self.cancelled or str(exc))
                self.manifest['cells'][-1]['status']='PARTIAL_OR_FAILED'
            self.manifest.update(status='PARTIAL_OR_FAILED',finished_at=stamp(),
                stop_reason=self.cancelled or f'{type(exc).__name__}: {exc}')
            for stage in self.manifest['stages'].values():
                if stage['status']=='RUNNING':stage.update(status='PARTIAL_OR_FAILED',finished_at=stamp())
            (self.out/'failure.txt').write_text(traceback.format_exc());self.persist()
            save(self.out/'completion.json',dict(status='PARTIAL_OR_FAILED',code='SEC',run=str(self.out),
                reason=self.manifest['stop_reason'],finished_at=stamp(),wall_seconds_cap=None,RAM_cap_bytes=None),exclusive=True)
            (self.out/'FAILED').write_text(self.manifest['stop_reason']+'\n')
            print(json.dumps(dict(run=str(self.out),status=self.manifest['status'],reason=self.manifest['stop_reason'])),flush=True)
            return 1
        finally:
            self.guard_stop.set();self.guard.join(timeout=3)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=('full','validate','plan'),default='full')
    parser.add_argument('--workers',type=int,default=63)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args();config=configuration();resources=resource_plan(config,args.workers)
    if args.mode=='plan':
        print(json.dumps(dict(config=config,resources=resources,profiles=profiles(config),
                              total_confirmation_attempts=8000,launched=False),indent=2));return 0
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/launch.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit('another SEC launcher owns this campaign lock')
        # The active DEC continuation holds this same lock. Full SEC execution
        # cannot overlap that campaign, even when started manually outside queue.
        (BASE/'build').mkdir(exist_ok=True)
        with (BASE/'build/launch.lock').open('a') as shared:
            if args.mode=='full':
                print(json.dumps(dict(status='WAITING_SHARED_EXPERIMENT_LOCK',code='SEC')),flush=True)
                fcntl.flock(shared,fcntl.LOCK_EX)
            if shutil.disk_usage(HERE).free < config['resources']['minimum_free_disk_bytes']+1024**3:
                raise SystemExit('insufficient disk reserve; no run launched')
            return Campaign(args).execute()

if __name__=='__main__':raise SystemExit(main())
