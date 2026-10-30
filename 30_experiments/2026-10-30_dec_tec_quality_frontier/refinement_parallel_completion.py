"""Complete preplanned refinement trial IDs using idle native slots only.

No frozen source, primary running file, seed, sample size or deadline changes.
Fragments reproduce original trial IDs; they never add statistical samples.
"""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from datetime import datetime
import argparse
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import tempfile
import time
import zlib

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
for _key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_key]='1'
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/'src'))
import run_campaign as primary
import plan_jobs
import backend


def load(path):
    return json.loads(Path(path).read_text())


def save(path,value):
    primary.save(path,value)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return datetime.now().astimezone().isoformat()


def timestamp(value):
    instant=datetime.fromisoformat(value)
    if instant.tzinfo is None:raise ValueError('Original timestamp must include timezone')
    return instant.timestamp()


class PrefixReader:
    """Incrementally recover complete JSON lines from an open/unfinished gzip.

    Scheduling only inspects the first trial ID; it never reads quality/outcome.
    Canonical integrity is fully checked later, once the original files close.
    """
    def __init__(self,path):
        self.path=Path(path);self.position=0;self.identity=None;self.decoder=zlib.decompressobj(31)
        self.partial=b'';self.ids=set()

    def poll(self):
        if not self.path.exists():return set(self.ids)
        stat=self.path.stat();identity=(stat.st_dev,stat.st_ino)
        if self.identity is None:self.identity=identity
        if self.identity!=identity or stat.st_size<self.position:
            raise RuntimeError(f'Original gzip was replaced/truncated while observed: {self.path}')
        with self.path.open('rb') as stream:
            stream.seek(self.position)
            while True:
                block=stream.read(1024*1024)
                if not block:break
                self.position+=len(block)
                decoded=self.decoder.decompress(block)
                self.partial+=decoded
                while b'\n' in self.partial:
                    line,self.partial=self.partial.split(b'\n',1)
                    if not line:continue
                    match=re.match(rb'\s*\{\s*"trial"\s*:\s*(\d+)\s*[,}]',line)
                    if not match:raise ValueError(f'Unexpected trial-first record format: {self.path}')
                    trial=int(match.group(1))
                    if not 0<=trial<64:raise ValueError('Fragment/original trial outside original0..63')
                    if trial in self.ids:raise ValueError('Duplicate trial inside one producer file')
                    self.ids.add(trial)
        return set(self.ids)


def dense_rows(path):
    """Read valid complete records even if a killed producer omitted gzip footer."""
    path=Path(path)
    if not path.exists():return []
    decoder=zlib.decompressobj(31);buffer=b'';rows=[]
    with path.open('rb') as stream:
        while True:
            block=stream.read(1024*1024)
            if not block:break
            buffer+=decoder.decompress(block)
            while b'\n' in buffer:
                line,buffer=buffer.split(b'\n',1)
                if line:rows.append(json.loads(line))
    # A partial trailing line is infrastructure evidence, never a sample.
    return rows


def proc_snapshot(root):
    records={};native=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():continue
        try:
            fields=(entry/'stat').read_text().rsplit(')',1)[1].split()
            args=(entry/'cmdline').read_bytes().split(b'\0')
            pid=int(entry.name);command=b' '.join(args).decode(errors='replace')
            records[pid]=dict(parent=int(fields[1]),rss=int(fields[21])*os.sysconf('SC_PAGE_SIZE'),start_ticks=int(fields[19]))
            if args and args[0].decode(errors='replace')==str(HERE/'build/kernel') and str(root) in command:
                native.append(dict(pid=pid,command=command,refinement='/refinement/jobs/' in command,
                    helper='/refinement_parallel_completion/fragments/' in command))
        except (OSError,ValueError,IndexError):continue
    return records,native


def rss_union(records,pids):
    owned=set(pids)
    while True:
        extra={pid for pid,record in records.items() if record['parent'] in owned}
        if extra<=owned:break
        owned|=extra
    return sum(records.get(pid,{}).get('rss',0) for pid in owned)


def chosen_jobs(plan):
    jobs=[j for j in plan['jobs'] if j.get('r',0)>0 and j['profile']['architecture']=='bitplane_segment'
        and j['profile']['g']==1 and j['profile']['code']=='TEC' and j['profile']['L']==4
        and (j['profile']['M'],j['profile']['N']) in ((4096,4096),(16384,4096),(4096,16384))]
    if len(jobs)!=3 or any(j['attempts']!=64 for j in jobs):
        raise ValueError('Expected the three original64-attempt C/g1/TEC/L4 profiles')
    return jobs


def fragment_job(original,trial,build_dir):
    if not 0<=trial<original['attempts']:raise ValueError('Trial outside original fixed sample')
    result={**original,'job_id':original['job_id']+f'-parallel-trial-{trial:06d}',
        'attempts':1,'trial_offset':trial,'build_dir':str(build_dir),'stage':'refinement',
        'original_job_id':original['job_id'],'execution_kind':'same_preplanned_trial_fragment'}
    return result


def signature(row):
    """All logical outputs, inputs, seeds, hashes, counters/costs must agree."""
    ignored={'host_kernel_seconds','host_wall_seconds','wall_seconds'}
    def normalized(value):
        if isinstance(value,dict):return {k:normalized(v) for k,v in value.items() if k not in ignored}
        if isinstance(value,list):return [normalized(x) for x in value]
        return value
    return plan_jobs.stable_hash(normalized(row))


def select_rows(sources,expected):
    rows={};origins={};duplicates=[]
    for source in sources:
        for row in dense_rows(source):
            trial=row['trial']
            if trial not in expected:raise ValueError('Unexpected statistical sample ID')
            if trial in rows:
                if signature(rows[trial])!=signature(row):
                    raise ValueError(f'Nonidentical duplicate original trial{trial}: {source}')
                duplicates.append(dict(trial=trial,first=str(origins[trial]),duplicate=str(source),signature=signature(row)))
            else:
                rows[trial]=row;origins[trial]=source
    return rows,origins,duplicates


def canonical_gzip(path,rows):
    temp=Path(path).with_name(Path(path).name+'.parallel-writing')
    with temp.open('wb') as raw, gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=3) as compressed:
        for row in rows:compressed.write((json.dumps(row,separators=(',',':'),allow_nan=False)+'\n').encode())
    temp.replace(path)


def reconstruct_result(original,rows,old,fragment_paths,duplicates):
    labels=original['policy_labels'];policies={p:Counter() for p in labels};counts=Counter();costs=None
    for trial in sorted(rows):
        row=rows[trial]
        expected=backend._seeds(original['seed_namespace'],original['profile'],trial)
        if row['seeds']!=expected:raise ValueError('Replayed seeds differ from original preplanned identity')
        if set(row['policies'])!=set(labels):raise ValueError('Missing policy output')
        for label,values in row['policies'].items():
            if any(len(values[name])!=original['profile']['M'] for name in ('output','gold','error')) or values.get('returned') is not True:
                raise ValueError('Final vector shape/return flag differs from original whole GEMV')
            error=[a-b for a,b in zip(values['output'],values['gold'])]
            square=sum(x*x for x in error);norm=sum(x*x for x in values['gold'])
            if error!=values['error'] or square!=values['squared_error'] or norm!=values['squared_norm']:
                raise ValueError('Lossless final metric identity mismatch')
            flags=[10000*square<=norm,2500*square<=norm,10000*square<=9*norm] if norm else [square==0]*3
            if flags!=[values['quality1'],values['quality2'],values['quality3']]:raise ValueError('Quality counter mismatch')
            policies[label].update(attempts=1,returned=int(values['returned']),success1=int(flags[0]),success2=int(flags[1]),success3=int(flags[2]),exact=int(square==0))
        counts.update(row['counters'])
        if costs is not None and costs!=row['costs']:raise ValueError('Fixed graph cost changed across fragments')
        costs=row['costs']
    if old.get('costs') and costs!=old['costs']:raise ValueError('Fragment graph costs differ from original graph')
    result={**old,'status':'DONE' if set(rows)==set(range(original['attempts'])) else 'PARTIAL',
        'job_id':original['job_id'],'profile':original['profile'],'planned_attempts':original['attempts'],
        'completed_attempts':len(rows),'attempts':len(rows),'infrastructure_aborted':original['attempts']-len(rows),
        'infrastructure_returncode':0 if len(rows)==original['attempts'] else old.get('infrastructure_returncode',-1),
        'policies':{p:dict(c,successes_1pct=c['success1'],successes_2pct=c['success2'],successes_3pct=c['success3']) for p,c in policies.items()},
        'counts':dict(counts),'costs':costs or {},'seed_namespace':original['seed_namespace'],
        'trial_file':'trials.jsonl.gz','metrics_file':'metrics.jsonl.gz','trial_offset':0,
        'parallel_completion':dict(sample_ids=sorted(rows),unique_statistical_samples=len(rows),
            original_fixed_sample_size=original['attempts'],fragment_paths=[str(p) for p in fragment_paths],
            exact_duplicate_replays_validated=len(duplicates),preconsolidation_status=old.get('status'),
            original_infrastructure_aborted=old.get('infrastructure_aborted'),gold_used_for_scoring_only=True)}
    return result


def consolidate(root,original,fragment_paths):
    folder=Path(root)/'refinement/jobs'/original['job_id']
    sources=[folder/'trials.jsonl.gz',*fragment_paths]
    for path in fragment_paths:
        declared=load(path.parent/'job.json');fragment_rows=dense_rows(path)
        if declared.get('profile')!=original['profile'] or declared.get('seed_namespace')!=original['seed_namespace'] or declared.get('original_job_id')!=original['job_id']:
            raise ValueError('Fragment declaration changed original profile/namespace identity')
        if declared.get('attempts')!=1 or len(fragment_rows)!=1 or declared.get('trial_offset')!=fragment_rows[0]['trial']:
            raise ValueError('Fragment declaration differs from completed trial ID')
    rows,origins,duplicates=select_rows(sources,set(range(original['attempts'])))
    old=load(folder/'result.json') if (folder/'result.json').exists() else {}
    result=reconstruct_result(original,rows,old,fragment_paths,duplicates)
    backup=folder/'pre_parallel_completion_original'
    if backup.exists():raise RuntimeError('Original backup already exists; never overwrite or resume consolidation')
    backup.mkdir()
    old_hashes={}
    for path in folder.iterdir():
        if path.is_file():
            shutil.copy2(path,backup/path.name);old_hashes[path.name]=sha(path)
    save(backup/'original_file_hashes.json',old_hashes)
    for path in backup.iterdir():path.chmod(0o444)
    backup.chmod(0o555)
    ordered=[rows[k] for k in sorted(rows)]
    canonical_gzip(folder/'trials.jsonl.gz',ordered)
    compact=[]
    for row in ordered:
        scalar={**row,'policies':{p:{k:v for k,v in value.items() if k not in ('output','gold','error')} for p,value in row['policies'].items()}}
        scalar.pop('validation_fixture',None);compact.append(scalar)
    canonical_gzip(folder/'metrics.jsonl.gz',compact)
    result['host_wall_seconds']=float(old.get('host_wall_seconds',0))+sum(float(load(p.parent/'result.json').get('host_wall_seconds',0)) for p in fragment_paths if(p.parent/'result.json').exists())
    save(folder/'result.json',result)
    save(folder/'parallel_completion_receipt.json',dict(status=result['status'],finished_at=now(),
        original_job_sha256=plan_jobs.stable_hash(original),original_backup=str(backup),original_file_hashes=old_hashes,
        unique_trial_ids=sorted(rows),remaining_trial_ids=sorted(set(range(original['attempts']))-set(rows)),
        duplicate_validations=duplicates,source_paths=[str(p) for p in sources],
        physically_completed_records_including_duplicates=len(rows)+len(duplicates),
        unique_statistical_attempts=len(rows),
        original_uncompleted_planned_count=old.get('infrastructure_aborted'),
        physical_incomplete_original_attempts_upper_bound=1 if old.get('status')!='DONE' else 0,
        consolidated_sha256={name:sha(folder/name) for name in ('trials.jsonl.gz','metrics.jsonl.gz','result.json')},
        parent_manifest_untouched=True))
    return result


class Completion:
    def __init__(self,args):
        self.root=args.run.resolve();self.args=args;self.original=load(self.root/'manifest.json')
        self.plan=load(self.root/'refinement/plan.json');self.jobs=chosen_jobs(self.plan)
        self.original_pid=load(self.root/'pid.json')['pid'];self.directory=self.root/'refinement_parallel_completion'
        self.stage_deadline=timestamp(self.original['stages']['refinement']['started_at'])+7200
        self.deadline=min(self.stage_deadline,timestamp(self.original['started_at'])+min(28800,self.original['campaign_wall_seconds_cap']))
        self.shutdown_deadline=self.deadline-60
        self.workers=min(args.workers,4,self.original['workers']);self.cpus=self.original['worker_cpus'][:self.workers]
        if not self.cpus:raise ValueError('No original CPU slot remains')
        core=(REPO/'30_experiments/core_config.txt').read_text()
        words=' '.join(x.split('#',1)[0] for x in core.splitlines()).split()
        if words:self.workers=min(self.workers,int(words[0]))
        self.cpus=self.cpus[:self.workers]
        self.readers={j['job_id']:PrefixReader(self.root/'refinement/jobs'/j['job_id']/'trials.jsonl.gz') for j in self.jobs}
        self.fragments={j['job_id']:{} for j in self.jobs};self.pending={};self.failed=set();self.worker_seconds=0.;self.peak_rss=0;self.max_native=0
        self.sources={str(p.relative_to(REPO)):sha(p) for p in (HERE/'src/kernel.cpp',HERE/'src/backend.py',HERE/'run_campaign.py',HERE/'plan_jobs.py')}
        frozen=load(self.root/'source_hashes.json')
        if any(frozen.get(p)!=digest for p,digest in self.sources.items()):raise ValueError('Frozen campaign source changed')
        self.build=load(self.root/'build_receipt.json')
        if sha(self.build['binary'])!=self.build['binary_sha256'] or sha(self.build['solver_file'])!=self.build['solver_sha256']:
            raise ValueError('Frozen binary or exact solver table changed')
        for j in self.jobs:
            if not(self.root/'refinement/jobs'/j['job_id']/'job.json').exists():raise ValueError('Original target has not started')
        if any(not(self.root/'refinement/jobs'/j['job_id']/'job.json').exists() for j in self.plan['jobs']):
            raise ValueError('Primary still has unstarted Stage2 jobs; cannot safely borrow idle slots')

    def coverage(self):
        prefix={jid:reader.poll() for jid,reader in self.readers.items()}
        coverage={jid:set(ids)|set(self.fragments[jid]) for jid,ids in prefix.items()}
        return prefix,coverage

    def status(self,reason=None):
        prefix,coverage=self.coverage();main=load(self.root/'manifest.json')
        active=sum(time.monotonic()-start for _,_,start in self.pending.values())
        value=dict(status=reason or 'RUNNING',updated_at=now(),original_stage_deadline=datetime.fromtimestamp(self.stage_deadline).astimezone().isoformat(),
            unchanged_shutdown_deadline=datetime.fromtimestamp(self.shutdown_deadline).astimezone().isoformat(),
            source_sha256=sha(__file__),frozen_source_hashes=self.sources,workers=self.workers,cpus=self.cpus,
            maximum_helper_pending=2,frozen_primary_confirmation_bundle_maximum=2,
            completed_helper_worker_seconds=self.worker_seconds,active_helper_worker_seconds=active,
            primary_consumed_worker_seconds=main.get('consumed_worker_seconds',0),primary_active_worker_seconds=main.get('active_worker_seconds',0),
            combined_worker_seconds=main.get('consumed_worker_seconds',0)+main.get('active_worker_seconds',0)+self.worker_seconds+active,
            peak_combined_RSS_bytes=self.peak_rss,max_observed_native_processes=self.max_native,
            jobs={jid:dict(original_complete_trial_ids=sorted(prefix[jid]),fragment_complete_trial_ids=sorted(self.fragments[jid]),
                union_complete_trial_ids=sorted(coverage[jid]),missing_trial_ids=sorted(set(range(64))-coverage[jid])) for jid in coverage},
            pending=[dict(job_id=j['job_id'],trial=trial) for j,trial,_ in self.pending.values()],
            original_primary_files_untouched=True,new_statistical_sample_ids=False,quality_or_outcomes_used_for_scheduling=False)
        if self.directory.exists():save(self.directory/'manifest.json',value)
        return value

    def resource_reason(self):
        main=load(self.root/'manifest.json');records,native=proc_snapshot(self.root)
        rss=rss_union(records,{self.original_pid,os.getpid()});self.peak_rss=max(self.peak_rss,rss)
        self.max_native=max(self.max_native,len(native))
        if len(native)>self.workers:return 'EXTERNAL_NATIVE_CONCURRENCY_TRANSITION'
        if time.time()>=self.shutdown_deadline:return 'ORIGINAL_STAGE_DEADLINE_MINUS_SHUTDOWN_MARGIN'
        if main['stages']['refinement']['status']!='RUNNING':return 'ORIGINAL_REFINEMENT_ENDED'
        if any(not n['refinement'] and not n['helper'] for n in native):return 'PRIMARY_MOVED_TO_LATER_STAGE'
        active=sum(time.monotonic()-start for _,_,start in self.pending.values())
        if main.get('consumed_worker_seconds',0)+main.get('active_worker_seconds',0)+self.worker_seconds+active>=32*3600-120:return 'ORIGINAL_COMBINED_WORKER_CAP'
        if rss>self.original['aggregate_RAM_cap_bytes']:return 'ORIGINAL_AGGREGATE_RAM_CAP'
        if primary.output_bytes(self.root)>5*1024**3-128*1024**2:return 'ORIGINAL_RAW_CAP_MARGIN'
        return None

    def stop_pool(self,pool):
        for process in list(pool._processes.values()):
            if process.is_alive():
                try:os.killpg(process.pid,signal.SIGTERM)
                except ProcessLookupError:pass
        for process in list(pool._processes.values()):
            process.join(timeout=2)
            if process.is_alive():
                try:os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError:pass
        self.worker_seconds+=sum(time.monotonic()-start for _,_,start in self.pending.values())
        self.pending.clear();pool.shutdown(wait=False,cancel_futures=True)

    def run(self):
        if self.args.dry_run:
            value=self.status('DRY_RUN_NO_EXECUTION');value['would_write']=str(self.directory)
            print(json.dumps(value,indent=2));return
        self.directory.mkdir(exist_ok=False)
        lock=(self.directory/'execution.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        os.sched_setaffinity(0,set(self.cpus))
        save(self.directory/'predeclaration.json',dict(created_at=now(),source_hashes=self.sources,
            helper_source_sha256=sha(__file__),original_plan_sha256=sha(self.root/'refinement/plan.json'),
            immutable_build=self.build,
            original_jobs=self.jobs,fixed_trial_ids=list(range(64)),sample_size_unchanged=True,
            scheduling='coverage-only, highest missing IDs; rectangular profiles first; no outcome-based stopping',
            deadline=self.deadline,shutdown_deadline=self.shutdown_deadline,maximum_native_processes=self.workers,
            maximum_helper_pending=2,primary_refinement_queue_fully_started=True,
            primary_confirmation_bundle_maximum=2,
            original_primary_job_or_process_changes=False))
        pool=ProcessPoolExecutor(max_workers=self.workers,initializer=primary.worker_init,
            initargs=(self.cpus,self.original['per_process_AS_cap_bytes']))
        reason=None
        try:
            while True:
                reason=self.resource_reason()
                if reason:break
                for future in list(self.pending):
                    if not future.done():continue
                    job,trial,start=self.pending.pop(future);self.worker_seconds+=time.monotonic()-start
                    result=future.result();folder=self.directory/'fragments'/job['job_id']/f'trial_{trial:06d}'
                    rows=dense_rows(folder/'trials.jsonl.gz')
                    if result.get('status')=='DONE' and len(rows)==1 and rows[0]['trial']==trial:
                        self.fragments[job['job_id']][trial]=folder/'trials.jsonl.gz'
                    else:self.failed.add((job['job_id'],trial))
                prefix,coverage=self.coverage()
                if all(len(ids)==64 for ids in coverage.values()):reason='FIXED_SAMPLE_UNION_COMPLETE';break
                records,native=proc_snapshot(self.root)
                original_native=[n for n in native if not n['helper']]
                # The primary Stage2 queue is exhausted before entry. Its native
                # occupancy can only decrease until Stage3. Drain far before the
                # last original job can finish, preventing transition overlap.
                unfinished=[j for j in self.jobs if len(prefix[j['job_id']])<64]
                if unfinished and all(len(prefix[j['job_id']])>=62 for j in unfinished):reason='DRAIN_BEFORE_PRIMARY_TRANSITION';break
                slots=max(0,min(2-len(self.pending),self.workers-len(original_native)-len(self.pending)))
                pending_ids={(job['job_id'],trial) for job,trial,_ in self.pending.values()}
                while slots:
                    candidates=[]
                    for job in self.jobs:
                        jid=job['job_id'];missing=set(range(64))-coverage[jid]
                        missing={trial for trial in missing if (jid,trial) not in pending_ids and (jid,trial) not in self.failed}
                        if not missing:continue
                        # Use only elapsed time and completed-prefix cardinality
                        # for deadline feasibility; no numerical outcome reads.
                        execution=load(self.root/'refinement/jobs'/jid/'execution.json')
                        elapsed=max(1,time.time()-timestamp(execution.get('started_at',main_start(self.original))))
                        projection=max(30,elapsed/max(1,len(prefix[jid]))*1.25)
                        if time.time()+projection>=self.shutdown_deadline:continue
                        rectangle=int(job['profile']['M']!=job['profile']['N'])
                        outstanding=sum(j['job_id']==jid for j,_,_ in self.pending.values())
                        candidates.append((rectangle,len(missing)-outstanding,-len(prefix[jid]),jid,max(missing),job))
                    if not candidates:break
                    _,_,_,jid,trial,job=max(candidates,key=lambda x:x[:5])
                    fragment=fragment_job(job,trial,HERE/'build')
                    folder=self.directory/'fragments'/jid/f'trial_{trial:06d}'
                    future=pool.submit(primary.execute_job,fragment,str(folder))
                    self.pending[future]=(job,trial,time.monotonic());pending_ids.add((jid,trial));slots-=1
                self.status();time.sleep(2)
        finally:
            if self.pending:self.stop_pool(pool)
            else:pool.shutdown(wait=True)
        self.status(reason)
        # The primary controller may already be selecting/reporting Stage3.
        # Live default execution NEVER changes its canonicalfiles or manifest.
        # Parent invokes --consolidate-only once the controller actually exits.
        save(self.directory/'reconciliation_receipt.json',dict(status='PENDING_PRIMARY_EXIT',
            created_at=now(),reason=reason,primary_canonical_files_untouched=True,
            combined_resource_ledger=self.status(reason),
            instruction='After primarycontroller and all its nativeprocesses exit: invoke --consolidate-only; no new sampling'))
        print(json.dumps(dict(run=str(self.root),reason=reason,reconciliation='PENDING_PRIMARY_EXIT')),flush=True)


def reconcile_existing(root):
    root=Path(root).resolve();directory=root/'refinement_parallel_completion'
    pid=load(root/'pid.json')['pid']
    try:command=(Path('/proc')/str(pid)/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
    except OSError:command=''
    _,native=proc_snapshot(root)
    if 'run_campaign.py' in command or native:
        raise RuntimeError('Primarycontroller or experimentnative stilllive; canonicalmerge forbidden')
    declaration=load(directory/'predeclaration.json');results=[]
    for job in declaration['original_jobs']:
        folder=root/'refinement/jobs'/job['job_id']
        if (folder/'parallel_completion_receipt.json').exists():
            receipt=load(folder/'parallel_completion_receipt.json')
            for name,digest in receipt['consolidated_sha256'].items():
                if sha(folder/name)!=digest:raise ValueError('Previously consolidatedfile changed')
            results.append(dict(job_id=job['job_id'],status=load(folder/'result.json')['status'],already_consolidated=True))
            continue
        paths=sorted((directory/'fragments'/job['job_id']).glob('trial_*/trials.jsonl.gz'))
        # Infrastructure-aborted fragments with no complete JSON row remain
        # retained evidence, never inputs to the statistical canonicaldataset.
        paths=[p for p in paths if len(dense_rows(p))==1]
        if not paths:continue
        result=consolidate(root,job,paths)
        results.append(dict(job_id=job['job_id'],status=result['status'],unique_attempts=result['completed_attempts']))
    save(directory/'reconciliation_receipt.json',dict(status='CONSOLIDATED',created_at=now(),jobs=results,
        primary_controller_confirmed_exited=True,primary_manifest_untouched=True,
        instruction='Parent now reconciles experiment manifest/tables after primaryexit; no new samples or deadlines'))
    print(json.dumps(dict(status='CONSOLIDATED',jobs=results)),flush=True)


def main_start(manifest):
    return manifest['stages']['refinement']['started_at']


def selftest():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp);p=root/'prefix.gz'
        # A valid row is visible before the gzip writer closes/footer exists.
        reader=PrefixReader(p)
        with p.open('wb') as raw,gzip.GzipFile(fileobj=raw,mode='wb') as stream:
            stream.write(b'{"trial":0,"arbitrary":"not an outcome"}\n');stream.flush()
            assert reader.poll()=={0}
            stream.write(b'{"trial":63}\n');stream.flush();assert reader.poll()=={0,63}
        assert reader.poll()=={0,63} and [r['trial'] for r in dense_rows(p)]==[0,63]
        source=root/'one.gz';other=root/'duplicate.gz'
        row=dict(trial=0,seeds=dict(W=1),policies=dict(P0=dict(output=[1],gold=[1],error=[0])),
            counters=dict(faults=1),costs=dict(MAJ=5),host_kernel_seconds=1.)
        canonical_gzip(source,[row]);canonical_gzip(other,[{**row,'host_kernel_seconds':9.}])
        rows,_,duplicates=select_rows([source,other],{0});assert len(rows)==1 and len(duplicates)==1
        canonical_gzip(other,[{**row,'counters':dict(faults=2)}])
        try:select_rows([source,other],{0});raise AssertionError('Conflicting duplicate accepted')
        except ValueError:pass
        original=dict(job_id='frozen',attempts=64,profile={},seed_namespace='original')
        fragment=fragment_job(original,63,root/'build')
        assert fragment['trial_offset']==63 and fragment['attempts']==1 and fragment['profile']==original['profile']
        assert fragment['seed_namespace']==original['seed_namespace'] and original['attempts']==64
        # Complete a real64-ID logical merge using synthetic metadata only.
        profile=dict(architecture='bitplane_segment',M=1,N=16,g=1,code='TEC',L=4,p=9.2e-5,
                     layout='uniform_width',input_family='synthetic_fullrange')
        original=dict(job_id='synthetic-original',attempts=64,profile=profile,seed_namespace='selftest',policy_labels=['M1','P0','P1'])
        folder=root/'refinement/jobs'/original['job_id'];folder.mkdir(parents=True)
        full=[]
        for trial in range(64):
            values=dict(output=[1],gold=[1],error=[0],squared_error=0,squared_norm=1,
                        quality1=True,quality2=True,quality3=True,returned=True,exact=True)
            full.append(dict(trial=trial,seeds=backend._seeds('selftest',profile,trial),
                policies={p:values for p in original['policy_labels']},counters=dict(faults=0),costs=dict(MAJ=1),host_kernel_seconds=1))
        canonical_gzip(folder/'trials.jsonl.gz',full[:63]);before=sha(folder/'trials.jsonl.gz')
        save(folder/'result.json',dict(status='PARTIAL',completed_attempts=63,infrastructure_aborted=1,host_wall_seconds=1))
        part=root/'fragments/last';part.mkdir(parents=True)
        canonical_gzip(part/'trials.jsonl.gz',full[63:]);save(part/'job.json',fragment_job(original,63,root/'build'));merged=consolidate(root,original,[part/'trials.jsonl.gz'])
        assert merged['completed_attempts']==64 and merged['status']=='DONE'
        assert sha(folder/'pre_parallel_completion_original/trials.jsonl.gz')==before
        assert len(dense_rows(folder/'trials.jsonl.gz'))==64
        assert all(p['success1']==64 for p in merged['policies'].values())
        assert PrefixReader(folder/'pre_parallel_completion_original/trials.jsonl.gz').poll()==set(range(63))
    print(json.dumps(dict(status='PASS',tests=['open gzip prefix recovery','closed gzip recovery','duplicate identity excluding host time',
        'conflicting duplicate rejected','original profile/namespace/trial identity retained',
        'complete64unique canonical merge','original gzip immutable backup','postmerge originalprefix reader'],no_simulation=True)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--selftest',action='store_true')
    parser.add_argument('--consolidate-only',action='store_true')
    args=parser.parse_args()
    if args.selftest:selftest();return
    if args.run is None:parser.error('--run is required')
    if not 1<=args.workers<=4:parser.error('Original shared worker cap is1..4')
    if args.consolidate_only:reconcile_existing(args.run);return
    Completion(args).run()


if __name__=='__main__':main()
