"""Resource-bounded EXP30-03 orchestration; never turns missing jobs into evidence."""
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from collections import Counter
import argparse
import contextlib
from datetime import datetime
import hashlib
import gzip
import importlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
ROOT=HERE.parent/"runs/EXP-20261030-03_dec_tec_quality_frontier"
sys.path.insert(0,str(HERE))
import plan_jobs


def stamp():
    return datetime.now().astimezone().isoformat()


def save(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+".writing")
    temporary.write_text(json.dumps(value,indent=2,default=str,allow_nan=False)+"\n")
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes():
    return {str(p.relative_to(REPO)):sha(p) for p in sorted(HERE.rglob("*"))
            if p.is_file() and not any(a in p.parts for a in ("build","__pycache__","results"))
            and p.suffix in (".py",".cpp",".h",".sh",".json",".md")}


def owned_rss(root_pid):
    records={}
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():
            continue
        try:
            fields=(entry/'stat').read_text().rsplit(')',1)[1].split()
            records[int(entry.name)]=(int(fields[1]),int(fields[21])*os.sysconf('SC_PAGE_SIZE'))
        except (FileNotFoundError,PermissionError,ProcessLookupError,IndexError,ValueError):
            continue
    descendants={root_pid}
    while True:
        added={pid for pid,(parent,_) in records.items() if parent in descendants}
        if added<=descendants:
            break
        descendants|=added
    return sum(records.get(p,(0,0))[1] for p in descendants)


def output_bytes(root):
    return sum(p.stat().st_size for p in Path(root).rglob('*') if p.is_file())


def worker_init(cpus,as_limit):
    os.setsid()
    os.sched_setaffinity(0,set(cpus))
    resource.setrlimit(resource.RLIMIT_AS,(as_limit,as_limit))
    resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
    def terminate(signum,frame):
        raise InterruptedError('Owned worker interrupted at the declared resource boundary')
    signal.signal(signal.SIGTERM,terminate)


def execute_job(job,folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    save(folder/'job.json',job)
    save(folder/'execution.json',dict(status='RUNNING',started_at=stamp(),pid=os.getpid(),planned=job['attempts']))
    started=time.monotonic()
    try:
        sys.path.insert(0,str(HERE/'src'))
        import backend
        with (folder/'worker.log').open('a') as stream,contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):
            result=backend.run_job(job,folder)
        result.setdefault('profile',job['profile'])
        result.setdefault('job_id',job['job_id'])
        result.setdefault('planned_attempts',job['attempts'])
        result.setdefault('host_wall_seconds',time.monotonic()-started)
        save(folder/'result.json',result)
        save(folder/'execution.json',dict(status=result['status'],finished_at=stamp(),wall_seconds=time.monotonic()-started))
        return result
    except BaseException as error:
        (folder/'failure.txt').write_text(traceback.format_exc())
        metrics=[]
        if (folder/'metrics.jsonl.gz').exists():
            try:
                with gzip.open(folder/'metrics.jsonl.gz','rt') as stream:
                    for line in stream:
                        metrics.append(json.loads(line))
            except (EOFError,OSError,json.JSONDecodeError):
                pass
        policies={}
        for row in metrics:
            for label,values in row.get('policies',{}).items():
                count=policies.setdefault(label,Counter())
                count.update(attempts=1,returned=int(values.get('returned',True)),
                    success1=int(values.get('quality1',False)),success2=int(values.get('quality2',False)),
                    success3=int(values.get('quality3',False)),exact=int(values.get('exact',False)))
        result=dict(status='INFRASTRUCTURE_FAILED',job_id=job['job_id'],profile=job['profile'],
                    planned_attempts=job['attempts'],completed_attempts=len(metrics),infrastructure_aborted=job['attempts']-len(metrics),
                    policies={k:dict(v) for k,v in policies.items()},seed_namespace=job['seed_namespace'],
                    costs=metrics[-1].get('costs',{}) if metrics else {},
                    error=str(error),host_wall_seconds=time.monotonic()-started)
        save(folder/'result.json',result)
        save(folder/'execution.json',dict(status=result['status'],finished_at=stamp(),error=str(error)))
        return result


class Campaign:
    def __init__(self,args):
        self.config=json.loads((HERE/'config.json').read_text())
        self.args=args
        self.started=time.monotonic()
        self.worker_seconds=0
        self.inflight={}
        self.out=args.output or ROOT/datetime.now().astimezone().strftime('campaign_%Y%m%dT%H%M%S_%f%z')
        self.out.mkdir(parents=True,exist_ok=False)
        cpus=sorted(os.sched_getaffinity(0))
        usable=cpus[:-1] if len(cpus)>1 else cpus
        core_file=REPO/self.config['resources']['core_config_relative_to_repo']
        text=core_file.read_text() if core_file.exists() else ''
        words=' '.join(line.split('#',1)[0] for line in text.splitlines()).split()
        if words and (len(words)!=1 or not words[0].isdigit() or int(words[0])<1):
            raise ValueError('core_config.txt must contain at most one positive integer')
        core_limit=int(words[0]) if words else len(usable)
        meminfo={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path('/proc/meminfo').read_text().splitlines()}
        self.memory_cap=min(16*1024**3,int(meminfo['MemAvailable'].split()[0])*1024//4)
        self.workers=min(args.workers,63,len(usable),core_limit,max(1,self.memory_cap//(2*1024**3)))
        self.cpus=usable[:self.workers]
        os.sched_setaffinity(0,set(self.cpus))
        self.child_as=min(1536*1024**2,self.memory_cap//(2*self.workers+1))
        resource.setrlimit(resource.RLIMIT_AS,(self.memory_cap,self.memory_cap))
        self.wall_cap=min(args.wall_seconds,28800)
        self.manifest=dict(experiment_id='EXP-20261030-03',status='APPROVED_PREPARING',started_at=stamp(),
            authorization='2026-10-30 user: github에 추가된 실험 요청이 있거든? 수행해서 push해; EXP30-03 explicit GitHub handoff',
            mode=args.mode,base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
            workers=self.workers,worker_cpus=self.cpus,reserved_cpu=cpus[-1] if len(cpus)>1 else None,
            aggregate_RAM_cap_bytes=self.memory_cap,per_process_AS_cap_bytes=self.child_as,
            campaign_wall_seconds_cap=self.wall_cap,campaign_worker_hours_cap=32,
            raw_output_cap_bytes=5*1024**3,publication_cap_bytes=100*1024**2,stages={},
            T=0,retry=False,DUE_policy='raw_passthrough',native_timing='OPEN',model_accuracy='UNAVAILABLE')
        save(self.out/'manifest.json',self.manifest)
        save(self.out/'config_snapshot.json',self.config)
        save(self.out/'source_hashes.json',source_hashes())
        (self.out/'source_dirty.patch').write_text(subprocess.check_output(['git','diff','HEAD','--',str(HERE)],cwd=REPO,text=True))
        save(self.out/'environment.json',dict(argv=sys.argv,python=sys.version,cwd=str(Path.cwd()),
            initial_cpu_affinity=cpus,core_config=text,MemAvailable=meminfo['MemAvailable'],pid=os.getpid()))
        save(self.out/'pid.json',dict(pid=os.getpid(),started_at=stamp()))
        print(json.dumps(dict(run=str(self.out),workers=self.workers,status='PREPARING')),flush=True)
        self.results={}
        self.resource_peak=0

    def persist(self):
        self.manifest.update(elapsed_wall_seconds=time.monotonic()-self.started,
                             consumed_worker_seconds=self.worker_seconds,
                             active_worker_seconds=sum(time.monotonic()-t for t in self.inflight.values()),
                             peak_owned_RSS_bytes=self.resource_peak)
        save(self.out/'manifest.json',self.manifest)

    def stop_reason(self,stage_started,stage_cap):
        if time.monotonic()-self.started>=max(1,self.wall_cap-60):
            return 'CAMPAIGN_WALL_CAP'
        if self.worker_seconds+sum(time.monotonic()-t for t in self.inflight.values())>=32*3600:
            return 'CAMPAIGN_WORKER_HOURS_CAP'
        if time.monotonic()-stage_started>=stage_cap:
            return 'STAGE_WALL_CAP'
        rss=owned_rss(os.getpid())
        self.resource_peak=max(self.resource_peak,rss)
        if rss>self.memory_cap:
            return 'AGGREGATE_MEMORY_CAP'
        if output_bytes(self.out)>5*1024**3:
            return 'RAW_OUTPUT_CAP'
        return None

    def halt_pool(self,pool):
        self.worker_seconds+=sum(time.monotonic()-t for t in self.inflight.values())
        self.inflight.clear()
        processes=list(pool._processes.values())
        for process in processes:
            if process.is_alive():
                try: os.killpg(process.pid,signal.SIGTERM)
                except ProcessLookupError: process.terminate()
        for process in processes:
            process.join(timeout=2)
            if process.is_alive():
                try: os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError: process.kill()
        pool.shutdown(wait=False,cancel_futures=True)

    def run_stage(self,stage,profiles,prelude_started=None):
        plan=plan_jobs.make_plan(self.config,stage,profiles)
        stage_dir=self.out/stage
        stage_dir.mkdir(exist_ok=False)
        save(stage_dir/'plan.json',plan)
        if stage in ('refinement','confirmation'):
            save(stage_dir/'frozen_selection.json',profiles)
        started=prelude_started if prelude_started is not None else time.monotonic()
        status=dict(status='RUNNING',planned_jobs=len(plan['jobs']),planned_attempts=plan['physical_attempt_budget'],
                    completed_jobs=0,completed_attempts=0,started_at=stamp(),fixed_sample_size=self.config['stages'][stage]['attempts_per_profile'])
        self.manifest['stages'][stage]=status
        self.manifest['status']='RUNNING'
        self.persist()
        jobs={j['job_id']:{**j,'build_dir':str(HERE/'build'),'stage':stage} for j in plan['jobs']}
        stage_results={}
        stop=None
        # Confirmation: complete each prespecified finalist AND its M0 before the next.
        if stage=='confirmation':
            bundles=[]
            seen=set()
            for bundle in plan['execution_bundles']:
                ids=[bundle['companion_raw_job'],bundle['protected_job']]
                bundles.append([jobs[j] for j in ids if j not in seen])
                seen.update(ids)
        else:
            # All corresponding M0 jobs are prioritized, not dropped on protected failure.
            order=sorted(jobs.values(),key=lambda j:(j['r']!=0,j['profile']['M']*j['profile']['N'],j['job_id']))
            bundles=[order]
        for bundle in bundles:
            if stop: break
            queue=list(bundle)
            pool=ProcessPoolExecutor(max_workers=self.workers,initializer=worker_init,initargs=(self.cpus,self.child_as))
            pending={}
            try:
                while queue or pending:
                    stop=self.stop_reason(started,plan['stage_wall_seconds_cap'])
                    if stop:
                        break
                    while queue and len(pending)<self.workers:
                        job=queue.pop(0)
                        future=pool.submit(execute_job,job,str(stage_dir/'jobs'/job['job_id']))
                        pending[future]=(job,time.monotonic())
                        self.inflight[future]=pending[future][1]
                    done,_=wait(pending,timeout=1,return_when=FIRST_COMPLETED)
                    for future in done:
                        job,job_started=pending.pop(future)
                        self.inflight.pop(future,None)
                        result=future.result()
                        self.worker_seconds+=time.monotonic()-job_started
                        stage_results[job['job_id']]=result
                        status['completed_jobs']+=int(result.get('status')=='DONE')
                        status['completed_attempts']+=result.get('completed_attempts',0)
                        if result.get('status')!='DONE' or result.get('completed_attempts',0)!=job['attempts'] or result.get('infrastructure_returncode',0)!=0:
                            stop='INFRASTRUCTURE_FAILURE'
                        if stop: break
                    self.persist()
                    if stop: break
                if stop:
                    self.halt_pool(pool)
                else:
                    pool.shutdown(wait=True)
            except BaseException:
                self.halt_pool(pool)
                raise
        # Reload every durable job result, including interrupted backend partials.
        for path in (stage_dir/'jobs').glob('*/result.json') if (stage_dir/'jobs').exists() else []:
            result=json.loads(path.read_text())
            stage_results[path.parent.name]=result
        missing=[j for jid,j in jobs.items() if stage_results.get(jid,{}).get('status')!='DONE'
                 or stage_results.get(jid,{}).get('completed_attempts',0)!=j['attempts']
                 or stage_results.get(jid,{}).get('infrastructure_returncode',0)!=0]
        save(stage_dir/'remaining_jobs.json',missing)
        status.update(status='PARTIAL' if stop or missing else 'DONE',stop_reason=stop,
            elapsed_wall_seconds=time.monotonic()-started,finished_at=stamp(),
            completed_jobs=sum(r.get('status')=='DONE' for r in stage_results.values()),
            completed_attempts=sum(r.get('completed_attempts',0) for r in stage_results.values()),remaining_jobs=len(missing))
        self.results[stage]=stage_results
        self.persist()
        print(json.dumps(dict(stage=stage,**status)),flush=True)
        return status['status']=='DONE'

    def score(self,result):
        p=result.get('policies',{}).get('P0',{})
        n=result.get('completed_attempts',0)
        return p.get('success1',0)/n if n else -1

    def refine(self):
        pilot=[r for r in self.results['pilot'].values() if r.get('profile',{}).get('code') in ('DEC','TEC') and r.get('status')=='DONE']
        selected=[]; used=set()
        pilot_ids={plan_jobs.stable_hash(r['profile']) for r in pilot}
        def add(p):
            if len(selected)>=48: return
            p={k:v for k,v in p.items() if k in plan_jobs.FIELDS+plan_jobs.OPTIONAL_FIELDS}
            plan_jobs.validate_profile(p,self.config)
            key=plan_jobs.stable_hash(p)
            if key not in used and key not in pilot_ids:
                selected.append(p);used.add(key)
        # Preserve both primary arithmetic and bitplane comparisons, including distant failures.
        best=[]
        for arch in ('full_product_segment','bitplane_segment'):
            for code in ('DEC','TEC'):
                for g in (1,2,4):
                    rows=[r for r in pilot if r['profile']['architecture']==arch and r['profile']['code']==code and r['profile']['g']==g and r['profile']['input_family']=='synthetic_fullrange']
                    viable=[r for r in rows if self.score(r)>=.9]
                    chosen=max(viable,key=lambda r:r['profile']['L']) if viable else max(rows,key=lambda r:(self.score(r),r['profile']['L']))
                    best.append(chosen)
                    p=chosen['profile']
                    for length in sorted({max(1,p['L']-1),min(p['N'],p['L']+1)}):
                        add({**p,'L':length})
        # Targeted B arm; same underlying C-L1 AND-site computation, external product merge.
        for code in ('DEC','TEC'):
            for g in (1,2):
                p=next(r['profile'] for r in pilot if r['profile']['architecture']=='bitplane_segment' and r['profile']['g']==g and r['profile']['code']==code and r['profile']['input_family']=='synthetic_fullrange')
                for length in (1,4): add({**p,'architecture':'bitplane_external_productmerge','L':length})
        # 1024 and full target shapes use the best actually observed bitplane choice,
        # while primary A at1024 remains an explicit control even when its pilot fails.
        ranked=sorted(best,key=lambda r:(r['profile']['g'],-self.score(r),-r['profile']['L']))
        for code in ('TEC','DEC'):
            candidates=[r for r in ranked if r['profile']['architecture']=='bitplane_segment' and r['profile']['code']==code]
            p=max(candidates,key=lambda r:(self.score(r),-r['profile']['g'],r['profile']['L']))['profile']
            add({**p,'M':1024,'N':1024})
        p=max((r for r in best if r['profile']['architecture']=='full_product_segment'),key=lambda r:(self.score(r),-r['profile']['g'],r['profile']['L']))['profile']
        add({**p,'M':1024,'N':1024})
        c_rows=[r for r in pilot if r['profile']['architecture']=='bitplane_segment' and r['profile']['code']=='TEC'
                and r['profile']['input_family']=='synthetic_fullrange']
        c_viable=[r for r in c_rows if self.score(r)>=.99]
        c=max(c_viable,key=lambda r:(-r['profile']['g'],r['profile']['L']))['profile'] if c_viable else max(c_rows,key=self.score)['profile']
        for M,N in ((4096,4096),(16384,4096),(4096,16384)):
            add({**c,'M':M,'N':N})
        # g8 references, missing coarse endpoints, zero/nearzero and p sensitivity.
        for code in ('DEC','TEC'):
            for arch in ('full_product_segment','bitplane_segment'):
                p=next(r['profile'] for r in best if r['profile']['architecture']==arch and r['profile']['code']==code and r['profile']['g']==1)
                add({**p,'g':8,'L':1})
                add({**p,'L':p['N']})
        for family in ('zero_output','near_zero_output','cancellation','positive'): add({**c,'input_family':family})
        for pvalue in (1e-6,1e-5,2e-4): add({**c,'p':pvalue})
        assert selected and len(selected)<=48
        save(self.out/'refinement_selection_rationale.json',dict(profiles=selected,
            method='Exploratory pilot ranking, both architectures/codes, adjacent integer probes and distant controls; no monotonic pruning. B isolation, g8, larger actual shapes, norm/p sensitivities within48-profile cap.',
            selected_before_refinement=True))
        return selected

    def confirm(self):
        rows=[r for stage in ('pilot','refinement') for r in self.results.get(stage,{}).values()
              if r.get('status')=='DONE' and r.get('profile',{}).get('code') in ('DEC','TEC')]
        choices=[]
        # The99/95/90 discovery thresholds nominate distinct tested L values;
        # they do NOT certify them. Freeze independent confirmation per code.
        for arch in ('bitplane_segment','bitplane_external_productmerge','full_product_segment'):
            options=[r for r in rows if r['profile']['architecture']==arch and r['profile']['M']==256
                     and r['profile']['input_family']=='synthetic_fullrange' and r['profile']['p']==9.2e-5]
            if not options: continue
            for code in ('TEC','DEC'):
                code_rows=[r for r in options if r['profile']['code']==code]
                if not code_rows: continue
                found=False
                for target in (.99,.95,.90):
                    viable=[r for r in code_rows if self.score(r)>=target]
                    if viable:
                        chosen=max(viable,key=lambda r:(-r['profile']['g'],r['profile']['L'],self.score(r)))
                        if chosen['profile'] not in choices: choices.append(chosen['profile'])
                        found=True
                if not found:
                    chosen=max(code_rows,key=lambda r:(self.score(r),-r['profile']['g'],r['profile']['L']))
                    if chosen['profile'] not in choices: choices.append(chosen['profile'])
        large=[r for r in rows if r['profile']['M']>256 and r['profile']['p']==9.2e-5]
        shapes=sorted({(r['profile']['M'],r['profile']['N']) for r in large},key=lambda v:v[0]*v[1],reverse=True)
        for M,N in shapes:
            same=[r for r in large if (r['profile']['M'],r['profile']['N'])==(M,N)]
            choices.append(max(same,key=lambda r:(self.score(r),-r['profile']['g'],r['profile']['L']))['profile'])
        # Order is immutable before heldout generation; estimate the cost before
        # adding a finalist. Never reduce its fixed2000 samples after observing it.
        frozen=[];projections=[];remaining=self.config['stages']['confirmation']['wall_seconds_cap']
        all_results=[r for stage in ('pilot','refinement') for r in self.results.get(stage,{}).values() if r.get('status')=='DONE']
        for p in choices:
            if len(frozen)>=12: break
            matches=[r for r in rows if r['profile']==p]
            source=matches[-1]
            per_attempt=source.get('host_wall_seconds',0)/max(1,source.get('completed_attempts',0))
            raw_matches=[r for r in all_results if r['profile']==plan_jobs.raw_identity(p)]
            raw_rate=(raw_matches[-1]['host_wall_seconds']/raw_matches[-1]['completed_attempts']) if raw_matches else per_attempt
            # A finalist and its M0 run concurrently when two workers are available.
            projected=(max(per_attempt,raw_rate) if self.workers>=2 else per_attempt+raw_rate)*2000*1.25
            worker_projection=(per_attempt+raw_rate)*2000*1.25
            feasible=projected<=remaining and worker_projection+self.worker_seconds<32*3600
            projections.append(dict(profile=p,protected_seconds_per_attempt=per_attempt,M0_seconds_per_attempt=raw_rate,
                projected_bundle_seconds=projected,projected_worker_seconds=worker_projection,selected=feasible))
            if feasible:
                frozen.append(p);remaining-=projected
        save(self.out/'confirmation_runtime_projection.json',dict(projections=projections,
            source='Completed discovery/refinement host runtime, not hardware service latency',prespecified_attempts=2000,
            no_outcome_dependent_confirmation_stopping=True))
        return frozen

    def run(self):
        gate_started=time.monotonic()
        def gate_timeout(signum,frame):
            raise TimeoutError('Stage0 build/independent validation reached its fixed budget')
        previous_alarm=signal.signal(signal.SIGALRM,gate_timeout)
        signal.setitimer(signal.ITIMER_REAL,min(1800,self.wall_cap))
        sys.path.insert(0,str(HERE/'src'))
        backend=importlib.import_module('backend')
        self.manifest['build_started_at']=stamp();self.persist()
        receipt=backend.prepare(HERE/'build')
        save(self.out/'build_receipt.json',receipt)
        sys.path.insert(0,str(HERE/'validation'))
        validator=importlib.import_module('new_backend_validation')
        validation=validator.validate_backend(receipt,self.out/'validation')
        save(self.out/'independent_validation.json',validation)
        if validation.get('status')!='PASS':
            raise RuntimeError('Stage0 independent validation did not pass')
        signal.setitimer(signal.ITIMER_REAL,0)
        signal.signal(signal.SIGALRM,previous_alarm)
        safety=list(plan_jobs.grid_profiles(self.config,'safety'))
        complete=self.run_stage('safety',safety,prelude_started=gate_started)
        if complete and self.args.mode!='validate':
            complete=self.run_stage('pilot',list(plan_jobs.grid_profiles(self.config,'pilot')))
        refinement_usable=False
        if complete and self.args.mode=='full':
            complete=self.run_stage('refinement',self.refine())
            refinement_usable=complete or self.manifest['stages']['refinement'].get('stop_reason')=='STAGE_WALL_CAP'
        if refinement_usable and self.args.mode=='full' and time.monotonic()-self.started<self.wall_cap-60:
            selected=self.confirm()
            if selected:
                confirm_complete=self.run_stage('confirmation',selected)
                complete=complete and confirm_complete
            else:
                complete=False
                self.manifest['confirmation_unexecuted_reason']='No finalist bundle projected within the fixed stage budget; see confirmation_runtime_projection.json'
        current_hashes=source_hashes()
        frozen=json.loads((self.out/'source_hashes.json').read_text())
        changed=[p for p,digest in frozen.items() if Path(p).suffix in ('.py','.cpp','.h','.sh','.json') and current_hashes.get(p)!=digest]
        if changed:
            complete=False
            self.manifest['source_changes_during_execution']=changed
        self.manifest.update(status='DONE_BOUNDED' if complete else 'PARTIAL',finished_at=stamp(),
            scope='Implemented and executed selected bounded stages; untaken grid cells and native hardware remain OPEN',
            postrun_source_hashes=source_hashes())
        self.persist()
        report=importlib.import_module('reporting')
        report.aggregate(self.out)
        import publication
        save(self.out/'publication_summary.json',publication.package(self.out))
        print(json.dumps(dict(run=str(self.out),status=self.manifest['status'])),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=('validate','pilot','full'),default='full')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--wall-seconds',type=int,default=28800)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if not 1<=args.workers<=63 or not 1<=args.wall_seconds<=28800:
        parser.error('workers must be1..63 and wall-seconds1..28800; the configured budget is not auto-expanded')
    campaign=Campaign(args)
    try:
        campaign.run()
    except BaseException as error:
        signal.setitimer(signal.ITIMER_REAL,0)
        campaign.manifest.update(status='FAILED_OR_PARTIAL',error=str(error),finished_at=stamp())
        campaign.persist()
        (campaign.out/'failure.txt').write_text(traceback.format_exc())
        for stage in ('safety','pilot','refinement','confirmation'):
            plan_path=campaign.out/stage/'plan.json'
            if plan_path.exists():
                plan=json.loads(plan_path.read_text())
                missing=[]
                for job in plan['jobs']:
                    path=campaign.out/stage/'jobs'/job['job_id']/'result.json'
                    result=json.loads(path.read_text()) if path.exists() else {}
                    if result.get('status')!='DONE' or result.get('completed_attempts')!=job['attempts']:
                        missing.append(job)
                save(campaign.out/stage/'remaining_jobs.json',missing)
        try:
            import reporting
            reporting.aggregate(campaign.out)
            import publication
            publication.package(campaign.out)
        except BaseException:
            (campaign.out/'partial_reporting_failure.txt').write_text(traceback.format_exc())
        print(json.dumps(dict(run=str(campaign.out),status=campaign.manifest['status'],error=str(error))),flush=True)
        raise


if __name__=='__main__':
    main()
