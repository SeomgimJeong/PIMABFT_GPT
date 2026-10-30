"""Exactly two predeclared discovery points inside the original Stage2 budget.

L6/L8, C/g1/TEC/uniform256²/fullrange/p9.2e-5; fixed64attempts plus M0.
Never changes the original plan, driver, stage manifest or deadline.
"""
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
for _key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_key]='1'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'src'))
import plan_jobs
import run_campaign as primary
import backend
from refinement_parallel_completion import proc_snapshot,rss_union,timestamp


def load(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def now():return datetime.now().astimezone().isoformat()
def save(path,value):primary.save(path,value)


def combined_plans(config,initial,declaration):
    protected=[j['profile'] for j in initial['jobs'] if j.get('r',0)>0]
    if len(protected)!=46 or initial['protected_profile_count']!=46:raise ValueError('Expected initial46 protected profiles')
    profiles=declaration['profiles']
    reference=dict(architecture='bitplane_segment',M=256,N=256,g=1,code='TEC',p=9.2e-5,
                   layout='uniform_width',input_family='synthetic_fullrange')
    if profiles!=[{**reference,'L':6},{**reference,'L':8}]:raise ValueError('Only the two exact predeclaredL6/L8 points are authorized')
    if declaration['attempts_per_profile']!=64 or config['stages']['refinement']['attempts_per_profile']!=64:
        raise ValueError('Fixed discovery sample size64 must not change')
    ids={plan_jobs.stable_hash(p) for p in protected}
    if any(plan_jobs.stable_hash(p) in ids for p in profiles):raise ValueError('Extra profiles already included initially')
    for p in profiles:plan_jobs.validate_profile(p,config)
    combined=plan_jobs.make_plan(config,'refinement',protected+profiles)
    added=plan_jobs.make_plan(config,'refinement',profiles)
    if combined['protected_profile_count']!=48:raise ValueError('Combined protected profile cap48 exceeded')
    if any(j['seed_namespace']!=declaration['seed_namespace'] for j in added['jobs']):
        raise ValueError('Original discovery/refinement namespace changed')
    return combined,added


def expected_input(job):
    p=job['profile'];n=job['attempts'];offset=job.get('trial_offset',0);g=int(p.get('g') or 1)
    header=f"{backend.ARCH[p['architecture']]} {p['M']} {p['N']} {g} {job['t']} {p['L']} {int(p['layout']=='uniform_width')} {p['input_family']} {p['p']:.17g} {n} {offset}\n"
    for trial in range(offset,offset+n):
        values=backend._seeds(job['seed_namespace'],p,trial)
        header+=' '.join(str(values[k]) for k in ('W','x','data_fault','checksum_fault'))+'\n'
    return header


def exact_reusable(job,folder,build):
    if not folder.exists():return False
    if not (folder/'result.json').exists():raise ValueError('Existing incomplete job cannot be overwritten')
    r=load(folder/'result.json')
    if (r.get('status')!='DONE' or r.get('completed_attempts')!=64 or r.get('infrastructure_returncode',0)!=0
        or r.get('profile')!=job['profile'] or r.get('seed_namespace')!=job['seed_namespace']):
        raise ValueError('Existing job is not an exact completed64-trial companion')
    oldbuild=r.get('build',{})
    for key in ('binary_sha256','solver_sha256','source_sha256','backend_sha256'):
        if oldbuild.get(key)!=build[key]:raise ValueError('Reusable job differs in frozen source/binary/solver')
    expected=hashlib.sha256(expected_input(job).encode()).hexdigest()
    if sha(folder/'kernel_input.txt')!=expected:raise ValueError('Reusable job input/header/seed hash mismatch')
    return True


def require_no_fragment_helper(root):
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():continue
        try:args=[a.decode(errors='replace') for a in (entry/'cmdline').read_bytes().split(b'\0') if a]
        except OSError:continue
        if any(Path(a).name=='refinement_parallel_completion.py' for a in args) and any(str(root) in a for a in args):
            raise RuntimeError('Parallel completion helper still live; this launcher does not wait or compete')
    _,native=proc_snapshot(root)
    if any(n['helper'] for n in native):raise RuntimeError('Fragment native children remain live')
    return native


class ExtraPoints:
    def __init__(self,args):
        self.root=args.run.resolve();self.directory=self.root/'refinement_extra_points'
        self.original=load(self.root/'manifest.json');self.config=load(self.root/'config_snapshot.json')
        self.declaration=load(self.root/'refinement_extra_points_predeclaration.json')
        self.initial=load(self.root/'refinement/plan.json');self.plan_hash=sha(self.root/'refinement/plan.json')
        if self.plan_hash!=self.declaration['original_plan_sha256']:raise ValueError('Original plan changed after predeclaration')
        self.combined,self.added=combined_plans(self.config,self.initial,self.declaration)
        self.deadline=min(timestamp(self.original['stages']['refinement']['started_at'])+7200,
                          timestamp(self.original['started_at'])+min(28800,self.original['campaign_wall_seconds_cap']))
        self.stop_at=self.deadline-10;self.pending={};self.worker_seconds=0.;self.peak_rss=0;self.results={}
        self.workers=2;self.cpus=self.original['worker_cpus']
        self.primary_pid=load(self.root/'pid.json')['pid']
        self.build=load(self.root/'build_receipt.json');self.frozen=load(self.root/'source_hashes.json')
        self.sources={str(p.relative_to(REPO)):sha(p) for p in (HERE/'src/kernel.cpp',HERE/'src/backend.py',HERE/'run_campaign.py',HERE/'plan_jobs.py')}
        if any(self.frozen.get(k)!=v for k,v in self.sources.items()):raise ValueError('Frozen implementation source changed')
        if sha(self.build['binary'])!=self.build['binary_sha256'] or sha(self.build['solver_file'])!=self.build['solver_sha256']:
            raise ValueError('Frozen binary/solver table changed')
        self.helper_ledger=load(self.root/'refinement_parallel_completion/manifest.json')
        self.previous_helper_seconds=float(self.helper_ledger['completed_helper_worker_seconds'])+float(self.helper_ledger.get('active_helper_worker_seconds',0))

    def readiness(self,admission=False):
        native=require_no_fragment_helper(self.root)
        if len(native)>2:raise RuntimeError('More than2 existing native children; no safe extra slots')
        current=load(self.root/'manifest.json')
        if current['stages']['refinement']['status']!='RUNNING' or (self.root/'confirmation').exists():
            raise RuntimeError('Original Stage2 is closed or held-out confirmation already started')
        if admission and time.time()>self.deadline-40:raise RuntimeError('Less than40seconds remain in ORIGINAL Stage2')
        if any(not(self.root/'refinement/jobs'/j['job_id']/'job.json').exists() for j in self.initial['jobs']):
            raise RuntimeError('Legacy Stage2 queue not exhausted; idle slots cannot be borrowed')
        return native

    def resource_reason(self):
        current=load(self.root/'manifest.json');records,native=proc_snapshot(self.root)
        self.peak_rss=max(self.peak_rss,rss_union(records,{self.primary_pid,os.getpid()}))
        if time.time()>=self.stop_at:return 'ORIGINAL_STAGE_DEADLINE_MINUS10SECONDS'
        if current['stages']['refinement']['status']!='RUNNING':return 'ORIGINAL_STAGE_ENDED'
        if len(native)>4:return 'GLOBAL_NATIVE_PROCESS_CAP'
        active=sum(time.monotonic()-start for _,start in self.pending.values())
        consumed=current.get('consumed_worker_seconds',0)+current.get('active_worker_seconds',0)+self.previous_helper_seconds+self.worker_seconds+active
        if consumed>=32*3600-60:return 'ORIGINAL_COMBINED32WORKER_HOUR_CAP'
        if self.peak_rss>self.original['aggregate_RAM_cap_bytes']:return 'ORIGINAL_AGGREGATE_RAM_CAP'
        if primary.output_bytes(self.root)>5*1024**3-32*1024**2:return 'ORIGINAL_RAW_CAP_MARGIN'
        return None

    def persist(self,status):
        current=load(self.root/'manifest.json');active=sum(time.monotonic()-start for _,start in self.pending.values())
        save(self.directory/'manifest.json',dict(status=status,updated_at=now(),original_plan_sha256=self.plan_hash,
            combined_protected_profiles=48,predeclared_profiles=self.declaration['profiles'],attempts_per_profile=64,
            original_stage_deadline=datetime.fromtimestamp(self.deadline).astimezone().isoformat(),
            unchanged_stop_at=datetime.fromtimestamp(self.stop_at).astimezone().isoformat(),workers=2,cpus=self.cpus,
            completed_worker_seconds=self.worker_seconds,active_worker_seconds=active,
            primary_worker_seconds=current.get('consumed_worker_seconds',0)+current.get('active_worker_seconds',0),
            previous_parallel_completion_worker_seconds=self.previous_helper_seconds,
            peak_combined_RSS_bytes=self.peak_rss,original_plan_byte_preserved=sha(self.root/'refinement/plan.json')==self.plan_hash,
            primary_manifest_untouched=True,source_sha256=sha(__file__),frozen_implementation_hashes=self.sources,
            jobs={j['job_id']:dict(status=self.results.get(j['job_id'],{}).get('status','PENDING'),
                completed_attempts=self.results.get(j['job_id'],{}).get('completed_attempts',0),planned_attempts=64) for j in self.added['jobs']}))

    def halt(self,pool):
        processes=list(pool._processes.values())
        for p in processes:
            if p.is_alive():
                try:os.killpg(p.pid,signal.SIGTERM)
                except ProcessLookupError:pass
        for p in processes:
            p.join(timeout=1)
            if p.is_alive():
                try:os.killpg(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        self.worker_seconds+=sum(time.monotonic()-start for _,start in self.pending.values())
        self.pending.clear();pool.shutdown(wait=False,cancel_futures=True)

    def run(self,dry_run):
        if dry_run:
            try:self.readiness(admission=True);ready='READY'
            except RuntimeError as error:ready=str(error)
            print(json.dumps(dict(status='DRY_RUN_NO_EXECUTION',readiness=ready,combined_protected=48,
                jobs=[dict(job_id=j['job_id'],profile=j['profile'],attempts=j['attempts']) for j in self.added['jobs']],
                original_deadline=self.deadline),indent=2));return
        self.readiness(admission=True);self.directory.mkdir(exist_ok=False)
        save(self.directory/'combined_plan.json',self.combined);save(self.directory/'extra_plan.json',self.added)
        save(self.directory/'preflight.json',dict(created_at=now(),predeclaration_sha256=sha(self.root/'refinement_extra_points_predeclaration.json'),
            source_hashes=self.sources,binary_and_solver=self.build,helper_exit_confirmed=True,
            original_refinement_plan_sha256=self.plan_hash,combined_plan_sha256=plan_jobs.stable_hash(self.combined)))
        queue=[]
        for j in sorted(self.added['jobs'],key=lambda j:(j['r']!=0,j['job_id'])):
            j={**j,'build_dir':str(HERE/'build'),'stage':'refinement'}
            folder=self.root/'refinement/jobs'/j['job_id']
            if exact_reusable(j,folder,self.build):self.results[j['job_id']]=load(folder/'result.json')
            else:queue.append(j)
        os.sched_setaffinity(0,set(self.cpus));reason=None
        pool=ProcessPoolExecutor(max_workers=2,initializer=primary.worker_init,
            initargs=(self.cpus,self.original['per_process_AS_cap_bytes']))
        try:
            while queue or self.pending:
                reason=self.resource_reason()
                if reason:break
                for future in list(self.pending):
                    if future.done():
                        j,start=self.pending.pop(future);self.worker_seconds+=time.monotonic()-start
                        self.results[j['job_id']]=future.result()
                _,native=proc_snapshot(self.root)
                extra_ids={j['job_id'] for j in self.added['jobs']}
                other=sum(not any('/refinement/jobs/'+jid+'/' in n['command'] for jid in extra_ids) for n in native)
                slots=max(0,min(2-len(self.pending),4-other-len(self.pending)))
                while queue and slots:
                    j=queue.pop(0);folder=self.root/'refinement/jobs'/j['job_id']
                    future=pool.submit(primary.execute_job,j,str(folder));self.pending[future]=(j,time.monotonic());slots-=1
                self.persist('RUNNING');time.sleep(.5)
        finally:
            if self.pending:self.halt(pool)
            else:pool.shutdown(wait=True)
        for j in self.added['jobs']:
            path=self.root/'refinement/jobs'/j['job_id']/'result.json'
            if path.exists():self.results[j['job_id']]=load(path)
        complete=all(r.get('status')=='DONE' and r.get('completed_attempts')==64 for r in self.results.values()) and len(self.results)==len(self.added['jobs'])
        self.persist('DONE' if complete else 'PARTIAL')
        save(self.directory/'completion_receipt.json',dict(status='DONE' if complete else 'PARTIAL',finished_at=now(),stop_reason=reason,
            original_plan_byte_preserved=sha(self.root/'refinement/plan.json')==self.plan_hash,
            results={k:dict(status=r['status'],completed_attempts=r.get('completed_attempts',0),
                policies=r.get('policies',{})) for k,r in self.results.items()},
            parent_note='Use combined_plan.json for final discovery reporting; primaryoldplan/manifest intentionally unchanged'))
        print(json.dumps(dict(status='DONE' if complete else 'PARTIAL',jobs=len(self.results),stop_reason=reason)),flush=True)


def selftest():
    config=load(HERE/'config.json');reference=dict(architecture='bitplane_segment',M=256,N=256,g=1,code='TEC',
        p=9.2e-5,layout='uniform_width',input_family='synthetic_fullrange')
    initial_profiles=[{**reference,'L':L} for L in range(1,49) if L not in (6,8)]
    initial=plan_jobs.make_plan(config,'refinement',initial_profiles);before=plan_jobs.stable_hash(initial)
    declaration=dict(profiles=[{**reference,'L':6},{**reference,'L':8}],attempts_per_profile=64,
                     seed_namespace='EXP30-03-discovery-v1/refinement')
    combined,added=combined_plans(config,initial,declaration)
    assert combined['protected_profile_count']==48 and len(added['jobs'])==4
    assert all(j['attempts']==64 for j in added['jobs']) and before==plan_jobs.stable_hash(initial)
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp);job=added['jobs'][0]
        header=expected_input(job);(folder/'kernel_input.txt').write_text(header)
        build=dict(binary_sha256='binary',solver_sha256='solver',source_sha256='source',backend_sha256='backend')
        save(folder/'result.json',dict(status='DONE',completed_attempts=64,infrastructure_returncode=0,
            profile=job['profile'],seed_namespace=job['seed_namespace'],build=build))
        assert exact_reusable(job,folder,build)
        (folder/'kernel_input.txt').write_text(header+'wrong')
        try:exact_reusable(job,folder,build);raise AssertionError('Invalid header reused')
        except ValueError:pass
    print(json.dumps(dict(status='PASS',tests=['exact twoL6/L8 only','combined46+2=48','fixed64+M0 namespace',
        'initial plan immutable','exact frozen reuse','headerhash mismatch refused'],no_simulation=True)))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path)
    parser.add_argument('--dry-run',action='store_true');parser.add_argument('--selftest',action='store_true');args=parser.parse_args()
    if args.selftest:selftest();return
    if args.run is None:parser.error('--run is required')
    ExtraPoints(args).run(args.dry_run)


if __name__=='__main__':main()
