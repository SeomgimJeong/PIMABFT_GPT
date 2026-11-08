#!/usr/bin/env python3
"""Manually resume only unfinished L1/L2 cases in fresh outputs, with quiet logs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent/'2026-11-07_gem5_mat16_L1_L2_parallel'
sys.path.insert(0, str(ORIGINAL))
import runner as base

REPO = HERE.parents[1]
DEFAULT_PREVIOUS = ORIGINAL/'runs/run_20261107T182534_844537+0900'
NATIVE, require = base.NATIVE, base.require
GRID = {(L, mode) for L in (1, 2) for mode in base.MODES}


def load(p):
    return json.loads(Path(p).read_text())


def selected_cases(records):
    """One record per declared cell; a PASS is reusable only with exit zero."""
    require({(r['L'], r['mode']) for r in records} == GRID and len(records) == len(GRID), 'missing/duplicate cell identity')
    completed, pending = [], []
    for r in records:
        if r['execution_status'] == 'RUNNING' and r.get('live_identity'):
            raise RuntimeError('previous worker is still running: '+r['job_id'])
        if r['receipt_status'] == 'PASS':
            require(r['execution_status'] == 'PASS' and r['returncode'] == 0, 'PASS receipt without successful execution')
            completed.append(r)
        else:
            require(r['execution_status'] == 'FAILED' and r['returncode'] == -15, 'not an interrupted disk-guard case: '+r['job_id'])
            pending.append(r)
    return completed, pending


def previous_cases(previous):
    m = load(previous/'manifest.json')
    identity = base.proc(m['controller_pid'])
    require(not identity or identity['start_tick'] != m['controller_start_tick'] or identity['state'] == 'Z', 'previous controller still alive')
    require(m['status'] == 'PARTIAL_OR_FAILED' and m.get('resource_error') == 'FREE_DISK_BELOW_20GiB', 'previous run was not stopped by disk guard')
    records = []
    for p in sorted((previous/'full').glob('*/spec.json')):
        spec = load(p)
        e = load(p.parent/'execution.json')
        receipt = load(p.parent/'worker_receipt.json') if (p.parent/'worker_receipt.json').exists() else {}
        identity = base.proc(e['pid'])
        live = bool(identity and identity['start_tick'] == e['start_tick'] and identity['state'] != 'Z')
        records.append(dict(L=spec['L'], mode=spec['mode'], job_id=spec['job_id'], directory=str(p.parent), spec=spec,
            execution_status=e['status'], returncode=e.get('returncode'), receipt_status=receipt.get('status'), live_identity=live))
    completed, pending = selected_cases(records)
    require({(r['L'], r['mode']) for r in pending} == {(L,m) for L in (1,2) for m in ('CHECK_ONLY_HEALTHY','P0_FULL')},
            'unfinished set differs from the four user-authorized CHECK/P0 cells')
    return completed, pending


def choose_cpus(count):
    affinity = sorted(os.sched_getaffinity(0))
    require(len(affinity) >= count+1, 'one reserved CPU plus one CPU per job required')
    def physical(cpu):
        p = Path('/sys/devices/system/cpu/cpu{}'.format(cpu))/'topology'
        return int((p/'physical_package_id').read_text()), int((p/'core_id').read_text())
    occupied = set()
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():
            continue
        try:
            argv = (p/'cmdline').read_bytes().split(b'\0')
            if argv and Path(argv[0].decode()).name == 'gem5.opt':
                fields = (p/'stat').read_text().rsplit(')', 1)[1].split()
                occupied.add(physical(int(fields[36])))
        except (OSError, ValueError, UnicodeError):
            continue
    reserved = affinity[-1]
    candidates = {}
    for cpu in affinity:
        key = physical(cpu)
        if cpu != reserved and key not in occupied:
            candidates.setdefault(key, cpu)
    require(len(candidates) >= count, 'insufficient distinct available physical cores')
    cpus = list(candidates.values())[:count]
    return dict(assigned_cpus=cpus, physical_core_keys=[physical(c) for c in cpus], reserved_logical_cpu=reserved,
        original_affinity=affinity, existing_affinities_modified=False, workers=count, threads_per_worker=1,
        wall_seconds_cap=None, RAM_cap_bytes=None, AS_cap_bytes=None, minimum_free_disk_bytes=20*1024**3)


def report(out):
    m = load(out/'manifest.json')
    binding = load(out/'resume_binding.json')
    rows = []
    for item in binding['completed_reused']+binding['pending_restarted']:
        reused = item in binding['completed_reused']
        folder = Path(item['directory']) if reused else out/'full'/item['job_id']
        p = folder/'worker_receipt.json'
        receipt = load(p) if p.exists() else {}
        good = receipt.get('status') == 'PASS'
        c = receipt.get('native_record', {})
        rows.append(dict(L=item['L'], mode=item['mode'], origin='REUSED_COMPLETED' if reused else 'QUIET_RESTART',
            status='PASS' if good else receipt.get('status','PENDING_OR_RUNNING'),
            simulated_seconds=c['ROI_sim_ticks']/10**12 if good else '',
            checkpoints=receipt['result']['checkpoints'] if good else '',
            receipt=str(p), receipt_sha256=NATIVE.digest(p) if p.exists() else ''))
    rows.sort(key=lambda r:(r['L'], base.MODES.index(r['mode'])))
    path = out/'report'
    path.mkdir(exist_ok=True)
    with (path/'completed_and_reused.csv').open('w', newline='') as f:
        w = base.csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)
    completed = sum(r['status'] == 'PASS' and r['origin'] == 'QUIET_RESTART' for r in rows)
    lines = ['# L1/L2 manual continuation: '+m['status'], '',
        'New continuation complete: {}/4; previously completed baseline cases reused: 4.'.format(completed),
        'Eight distinct configurations; no Monte Carlo samples. No partial timing is substituted for final ROI.', '',
        '| L | mode | origin | status | seconds |', '|---|---|---|---|---:|']
    for r in rows:
        lines.append('| {L} | {mode} | {origin} | {status} | {simulated_seconds} |'.format(**r))
    (path/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    result = dict(status=m['status'], completed_new_cases=completed, requested_new_cases=4, reused_completed_cases=4,
        successful_distinct_configurations=sum(r['status']=='PASS' for r in rows), new_MC_samples=0, rows=rows)
    NATIVE.save(path/'summary.json', result)
    return {k:v for k,v in result.items() if k != 'rows'}


class Resume(base.Run):
    def __init__(self, out, previous):
        self.previous = previous.resolve()
        self.completed, self.pending = previous_cases(self.previous)
        # Dependency injection keeps the original source and its logging-only
        # transition unchanged. The reused controller handles owned processes.
        base.select_cpus = lambda:choose_cpus(len(self.pending))
        super().__init__(out)
        for p in HERE.iterdir():
            if p.is_file() and p.suffix in ('.py', '.sh'):
                self.sources[str(p.relative_to(REPO))] = NATIVE.digest(p)
        self.manifest.update(experiment_id='EXP-20261108-02_gem5_L1_L2_manual_continuation',
            previous_run=str(self.previous), previous_status=load(self.previous/'manifest.json')['status'],
            manual_resume_authorized=True, automatic_resume=False, requested_new_cases=len(self.pending), reused_completed_cases=len(self.completed),
            modes=['CHECK_ONLY_HEALTHY','P0_FULL'], logging_policy='QUIET_NO_HUGEPAGE_OR_ROWOP', primary_restart_from_beginning=True)
        NATIVE.save(self.out/'source_hashes.json', self.sources)
        NATIVE.save(self.out/'resume_binding.json', dict(previous_run=str(self.previous), completed_reused=self.completed, pending_restarted=self.pending))
        (self.out/'reproduction.sh').write_text('#!/usr/bin/env bash\nset -euo pipefail\n'+base.shlex.join([str(HERE/'run.sh'),'full','--from-run',str(self.previous)])+'\n')
        self.persist()

    def prepare_resume(self):
        require(base.shutil.disk_usage(self.out).free >= self.resources['minimum_free_disk_bytes'], 'insufficient free disk')
        prior_sources = load(self.previous/'source_hashes.json')
        transition_path = HERE.parent/'2026-11-08_gem5_log_cleanup/logging_policy_transition.json'
        transition = load(transition_path)
        for relative, expected in prior_sources.items():
            current = NATIVE.digest(REPO/relative)
            if current != expected:
                change = transition.get('source_changes',{}).get(relative,{})
                require(transition['status']=='VALIDATED_LOGGING_ONLY' and change.get('before_sha256')==expected and
                    change.get('after_sha256')==current and NATIVE.digest(REPO/change['preserved_source'])==expected,
                    'unqualified change since original run: '+relative)
        audit = load(self.previous/'validation_receipt.json')
        require(audit['status']=='PASS' and audit['host_cases']==12 and audit['native_cases']==14, 'previous gates incomplete')
        require(audit['source_hashes_sha256']==NATIVE.digest(self.previous/'source_hashes.json'), 'previous source-inventory binding')
        require(audit['guest_build_sha256']==NATIVE.digest(self.previous/'guest_build.json'), 'previous guest-build binding')
        guest_build = load(self.previous/'guest_build.json')
        binary = Path(guest_build['binaries']['native']['path'])
        require(NATIVE.digest(binary)==guest_build['binaries']['native']['sha256'], 'same qualified guest ELF missing/changed')
        driver = NATIVE.Driver(SimpleNamespace(output=self.out/'qualification',cache=base.CACHE,fixtures=base.SOURCE_RUN/'fixtures',build_jobs=1,debug_rowop=False))
        qualified = driver.require_native_controls()
        self.manifest['native_binary'] = qualified['research_binary']
        self.manifest['native_binary_sha256'] = qualified['research_binary_sha256']
        NATIVE.save(self.out/'qualification/qualified_build.json', qualified)
        current_validation = load(driver.metadata/'native_validation.json')
        require(current_validation['status']=='PASS', 'quiet native controls not qualified')
        NATIVE.save(self.out/'qualification/native_validation.json', current_validation)
        gates = []
        for p in sorted((self.previous/'native_controls').glob('*/worker_receipt.json')):
            d = load(p)
            require(d['status']=='PASS' and d['guest_sha256']==guest_build['binaries']['native']['sha256'], 'previous native gate identity')
            require(d['native_record']['native_binary_sha256']==qualified['research_binary_sha256'], 'simulator changed since gates')
            gates.append(dict(path=str(p),sha256=NATIVE.digest(p)))
        require(len(gates)==14, 'missing native gate receipts')
        fixture = base.SOURCE_RUN/'fixtures/fullrange'
        fm = load(fixture/'fixture_manifest.json')
        require(fm['M']==fm['N']==4096 and fm['seed']==20261103, 'fixture identity')
        for name, binding in fm['files'].items():
            p = fixture/name
            require(p.stat().st_size==binding['bytes'] and NATIVE.digest(p)==binding['sha256'], 'fixture SHA: '+name)
        import numpy as np
        w = np.fromfile(fixture/'W.i8',dtype=np.int8).reshape(4096,4096).astype(np.int64)
        x = np.fromfile(fixture/'x.i8',dtype=np.int8).astype(np.int64)
        gold = np.fromfile(fixture/'golden.i64le',dtype='<i8')
        require(np.array_equal(w@x,gold), 'fresh independent INT64 W@x')
        reused = []
        for r in self.completed:
            p = Path(r['directory'])/'worker_receipt.json';d=load(p);c=d['native_record'];q=Path(c['path'])
            require(c['actual_gem5_exit_code']==0 and c['result']['golden_match'] and c['result']['values']==gold.tolist(), 'completed baseline gold/exit')
            require(c['guest_sha256']==guest_build['binaries']['native']['sha256'] and c['native_binary_sha256']==qualified['research_binary_sha256'], 'completed baseline binary')
            require(NATIVE.digest(q/'stdout.log')==c['output_sha256'] and NATIVE.digest(q/'roi_stats.json')==c['ROI_stats_sha256'], 'completed baseline saved bytes')
            reused.append(dict(path=str(p),sha256=NATIVE.digest(p)))
        NATIVE.save(self.out/'resume_validation.json', dict(status='PASS', previous_native_gates=gates, reused_completed_baselines=reused,
            previous_validation_sha256=NATIVE.digest(self.previous/'validation_receipt.json'),logging_transition_sha256=NATIVE.digest(transition_path),
            same_guest_binary=str(binary),same_guest_sha256=NATIVE.digest(binary),same_simulator_sha256=qualified['research_binary_sha256'],
            fixture_manifest_sha256=NATIVE.digest(fixture/'fixture_manifest.json'),input_files=fm['files'],independent_exact_DATA_dots=4096,
            previous_controls_reused=True,current_quiet_native_qualification_verified=True,source_copied=False,arrays_copied=False,new_MC_samples=0))
        self.persist()
        return binary

    def execute(self):
        try:
            binary = self.prepare_resume()
            full = [self.spec('full','fullrange',r['L'],r['mode'],str(binary)) for r in self.pending]
            NATIVE.save(self.out/'full_plan.json',dict(cases=[dict(s,cpu=self.resources['assigned_cpus'][i]) for i,s in enumerate(full)],
                parallel_processes=len(full),threads_per_process=1,completed_baselines_rerun=False))
            self.manifest['full_started_at']=base.now()
            self.phase('full',full)
            for relative,expected in self.sources.items():
                require(NATIVE.digest(REPO/relative)==expected,'source drift at completion: '+relative)
            self.manifest.update(status='DONE_WITH_OPEN_RESEARCH_GATES',full_campaign_completed=True,finished_at=base.now())
            self.persist();result=report(self.out)
            require(result['completed_new_cases']==4 and result['successful_distinct_configurations']==8,'incomplete combined grid')
            NATIVE.save(self.out/'completion.json',dict(**result,finished_at=base.now()))
            (self.out/'DONE').write_text(base.now()+'\n');return 0
        except BaseException as exc:
            self.manifest.update(status='PARTIAL_OR_FAILED',error=repr(exc),finished_at=base.now());self.persist()
            (self.out/'failure.txt').write_text(traceback.format_exc());report(self.out)
            NATIVE.save(self.out/'completion.json',dict(status='PARTIAL_OR_FAILED',error=repr(exc),new_MC_samples=0))
            (self.out/'FAILED').write_text(repr(exc)+'\n');print(traceback.format_exc(),flush=True);return 1
        finally:
            self.cancel.set()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('full','launch','plan','status','report'),nargs='?',default='full')
    p.add_argument('--from-run',type=Path,default=DEFAULT_PREVIOUS)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.mode=='plan':
        complete,pending=previous_cases(a.from_run.resolve())
        print(json.dumps(dict(reuse=[r['job_id'] for r in complete],restart=[r['job_id'] for r in pending],parallel_processes=len(pending)),indent=2));return 0
    if a.mode in ('status','report'):
        candidates=sorted(p for p in (HERE/'runs').glob('run_*') if p.is_dir() and (p/'manifest.json').exists())
        require(a.output is not None or candidates,'no continuation run')
        out=a.output.resolve() if a.output else candidates[-1]
        if a.mode=='report':print(json.dumps(report(out),indent=2))
        else:
            m=load(out/'manifest.json');executions=[load(p) for p in (out/'full').glob('*/execution.json')]
            print(json.dumps(dict(run=str(out),status=m['status'],controller=base.proc(m['controller_pid']),
                completed=sum(e['status']=='PASS' for e in executions),running=sum(e['status']=='RUNNING' for e in executions),
                failed=sum(e['status']=='FAILED' for e in executions),reused_baselines=m['reused_completed_cases'],resources=m['resources']),indent=2))
        return 0
    out=a.output.resolve() if a.output else HERE/'runs'/('run_'+base.stamp())
    if a.mode=='launch':
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.with_suffix('.log').open('x') as log:
            child=subprocess.Popen([str(HERE/'run.sh'),'full','--from-run',str(a.from_run.resolve()),'--output',str(out)],
                env=base.ENV,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        receipt=dict(run=str(out),log=str(out.with_suffix('.log')),pid=child.pid,start_tick=base.proc(child.pid)['start_tick'],started_at=base.now())
        NATIVE.save(out.with_suffix('.launch.json'),receipt);print(json.dumps(receipt,indent=2));return 0
    return Resume(out,a.from_run).execute()


if __name__=='__main__':
    sys.exit(main())
