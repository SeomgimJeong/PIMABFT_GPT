"""Predeclared shorter-L confirmation within the ORIGINAL EXP30-03 budgets.

This launcher never changes the primary driver/backend or confirmation plan.
Only the exact version-checked postrun reporter cost-key repair is accepted
through its strict receipt; this launcher never edits that source itself.
It cannot resume itself or create a fresh budget.
"""
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from collections import Counter
from datetime import datetime
import argparse
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
for _thread_variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_thread_variable]='1'
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE/'src'))
import plan_jobs
import run_campaign as primary
import backend


def load(path):
    return json.loads(Path(path).read_text())


def save(path,value):
    primary.save(path,value)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def timestamp():
    return datetime.now().astimezone().isoformat()


def parsed(value):
    instant=datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError('resource timestamps must have explicit timezones')
    return instant


def exclusive_json(path,value):
    path=Path(path)
    with path.open('x') as stream:
        json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')


def proc_command(pid):
    try:
        return (Path('/proc')/str(pid)/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
    except (FileNotFoundError,PermissionError,ProcessLookupError):
        return ''


def require_primary_stopped(root):
    """Check identities, never terminate any preexisting process."""
    root=Path(root).resolve()
    original_pid=load(root/'pid.json')['pid']
    command=proc_command(original_pid)
    if command and str(HERE/'run_campaign.py') in command:
        raise RuntimeError(f'primary campaign process {original_pid} is still running; wait for it to exit')
    live=[]
    for path in root.glob('*/jobs/*/execution.json'):
        record=load(path)
        pid=record.get('pid')
        if pid and record.get('status')=='RUNNING':
            cmd=proc_command(pid)
            if cmd and ('run_campaign.py' in cmd or str(root) in cmd):
                live.append((pid,cmd))
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():continue
        pid=int(entry.name)
        if pid==os.getpid():continue
        cmd=proc_command(pid)
        if str(root) in cmd and ('kernel_input.txt' in cmd or 'run_campaign.py' in cmd):
            live.append((pid,cmd))
    if live:
        raise RuntimeError(f'owned primary workers/native children remain alive: {live[:8]}')


def protected_profiles(plan):
    return [j['profile'] for j in plan['jobs'] if j.get('r',0)>0]


def profile_key(profile):
    return plan_jobs.stable_hash(profile)


def discovery_results(root):
    """NO confirmation result is opened when choosing the supplemental set."""
    records=[]
    for stage in ('pilot','refinement'):
        for path in (Path(root)/stage/'jobs').glob('*/result.json'):
            result=load(path)
            if result.get('status')=='DONE' and result.get('completed_attempts',0)>0:
                records.append(result)
    return records


def projected_seconds(profile,records,raw=False):
    """Conservative neighboring-L runtime; never an outcome-based ranking."""
    fields=('architecture','M','N','input_family','p') if raw else ('architecture','M','N','input_family','p','layout','code','g')
    matches=[r for r in records if all(r.get('profile',{}).get(k)==profile.get(k) for k in fields)
             and (r.get('profile',{}).get('code')=='NONE')==raw]
    if not matches:
        return None
    # Include all existing L values in this named producer/population context.
    # This protects a new L2 point against selecting only a fast L3 observation.
    worst=max(r.get('host_wall_seconds',0)/r['completed_attempts'] for r in matches)
    if worst<=0:return None
    return 2000*worst*1.5


def freeze_allocation(config,main_plan,predecl,records,primary_projection,projection_cap_seconds=14400):
    if predecl['attempts_per_profile']!=2000 or predecl['policies']!=['M1','P0','P1']:
        raise ValueError('supplement must retain the fixed2000 samples/all three policies')
    main_profiles=protected_profiles(main_plan)
    if len(main_profiles)>12:
        raise ValueError('primary confirmation exceeds the shared12-producer cap')
    known={profile_key(p) for p in main_profiles}
    raw_known={j['job_id'] for j in main_plan['jobs'] if j.get('r',0)==0}
    projection_map={profile_key(r['profile']):r['projected_bundle_seconds']
                    for r in primary_projection.get('projections',[]) if r.get('selected')}
    used_projected=0.
    for p in main_profiles:
        seconds=projection_map.get(profile_key(p))
        if seconds is None:
            pp=projected_seconds(p,records)
            rp=projected_seconds(plan_jobs.raw_identity(p),records,raw=True)
            seconds=pp+rp if pp is not None and rp is not None else None
        if seconds is None:
            raise ValueError('missing pre-heldout discovery runtime projection for a primary profile')
        used_projected+=seconds
    admitted=[];decisions=[];prefix_open=True
    for p in predecl['profiles_in_priority_order']:
        plan_jobs.validate_profile(p,config)
        if not (p['architecture']=='bitplane_segment' and p['M']==p['N']==256 and p['g']==1 and
                p['code']=='TEC' and p['L'] in (1,2,3) and p['layout']=='uniform_width' and
                p['input_family']=='synthetic_fullrange' and p['p']==9.2e-5):
            raise ValueError('profile outside the specifically predeclared three-point supplement')
        key=profile_key(p)
        if key in known:
            decisions.append(dict(profile=p,status='ALREADY_PRIMARY',projected_seconds=0))
            continue
        raw_id='raw-'+plan_jobs.stable_hash(plan_jobs.raw_identity(p))[:16]
        pp=projected_seconds(p,records)
        rp=0 if raw_id in raw_known else projected_seconds(plan_jobs.raw_identity(p),records,raw=True)
        total=pp+rp if pp is not None and rp is not None else None
        reason=None
        if not prefix_open:reason='AFTER_INADMISSIBLE_PREFIX'
        elif len(known)>=12:reason='COMBINED12_PRODUCER_CAP'
        elif total is None:reason='MISSING_DISCOVERY_RUNTIME'
        elif used_projected+total>projection_cap_seconds:reason='ORIGINAL_STAGE_OR_CAMPAIGN_PROJECTION'
        if reason:
            prefix_open=False
            decisions.append(dict(profile=p,status='PRESPECIFIED_BUDGET_UNEXECUTED',reason=reason,projected_seconds=total))
        else:
            admitted.append(p);known.add(key);raw_known.add(raw_id);used_projected+=total
            decisions.append(dict(profile=p,status='ADMITTED_FIXED_PREFIX',projected_seconds=total))
    combined=plan_jobs.make_plan(config,'confirmation',main_profiles+admitted)
    if combined['protected_profile_count']>12:raise AssertionError('combined producer cap')
    return combined,admitted,dict(decisions=decisions,combined_projected_seconds=used_projected,
        projection_cap_seconds=projection_cap_seconds,
        selection_inputs='ONLY immutable primary profile list, predeclaration, discovery/refinement host runtime and pre-heldout primary projection; NO heldout outcomes',
        fixed_attempts=2000,admitted_profiles=admitted)


def same_reuse_contract(job,result,wanted,binary_sha):
    return (job.get('job_id')==wanted['job_id'] and job.get('profile')==wanted['profile'] and
        job.get('seed_namespace')==wanted['seed_namespace'] and job.get('attempts')==2000 and
        job.get('t')==0 and job.get('r')==0 and result.get('status')=='DONE' and
        result.get('completed_attempts')==2000 and result.get('infrastructure_returncode',0)==0 and
        result.get('profile')==wanted['profile'] and result.get('seed_namespace')==wanted['seed_namespace'] and
        result.get('build',{}).get('binary_sha256')==binary_sha)


def expected_kernel_input(job):
    p=job['profile'];g=int(p.get('g') or 1);t=job.get('t',0)
    namespace=job['seed_namespace'];n=job['attempts'];offset=int(job.get('trial_offset',0))
    text=f"{backend.ARCH[p['architecture']]} {p['M']} {p['N']} {g} {t} {p['L']} {int(p['layout']=='uniform_width')} {p['input_family']} {p['p']:.17g} {n} {offset}\n"
    for trial in range(offset,offset+n):
        seeds=backend._seeds(namespace,p,trial)
        text+=' '.join(str(seeds[k]) for k in ('W','x','data_fault','checksum_fault'))+'\n'
    return text.encode()


def verify_raw_reuse(folder,wanted,binary_sha):
    folder=Path(folder)
    if not same_reuse_contract(load(folder/'job.json'),load(folder/'result.json'),wanted,binary_sha):
        raise ValueError(f'M0 reuse contract mismatch at {folder}')
    expected=hashlib.sha256(expected_kernel_input(wanted)).hexdigest()
    if sha(folder/'kernel_input.txt')!=expected:
        raise ValueError('M0 kernel input/seed identity differs from the requested companion')
    count=0
    with gzip.open(folder/'metrics.jsonl.gz','rt') as stream:
        for line in stream:
            row=json.loads(line);trial=row['trial']
            if trial!=count:raise ValueError('M0 trials must be exactly0..1999')
            seeds=backend._seeds(wanted['seed_namespace'],wanted['profile'],trial)
            if row.get('seeds')!=seeds:raise ValueError('M0 original seeds differ')
            if not row.get('fixture_W_hash') or not row.get('fixture_x_hash'):
                raise ValueError('M0 lacks actual W/x input hash receipts')
            count+=1
    if count!=2000:raise ValueError('M0 lossless record count differs from fixed2000')
    return dict(job_id=wanted['job_id'],status='REUSED_STRICT_IDENTITY',n=count,kernel_input_sha256=expected,
                result_sha256=sha(folder/'result.json'),metrics_sha256=sha(folder/'metrics.jsonl.gz'))


def verify_input_pairing(protected_folder,raw_folder):
    def rows(path):
        with gzip.open(Path(path)/'metrics.jsonl.gz','rt') as stream:
            for line in stream:yield json.loads(line)
    n=0
    from itertools import zip_longest
    for protected,raw in zip_longest(rows(protected_folder),rows(raw_folder)):
        if protected is None or raw is None:raise ValueError('paired fixture count differs')
        for key in ('trial','fixture_W_hash','fixture_x_hash'):
            if protected[key]!=raw[key]:raise ValueError(f'paired {key} differs')
        if protected['seeds']['W']!=raw['seeds']['W'] or protected['seeds']['x']!=raw['seeds']['x']:
            raise ValueError('paired W/x seeds differ')
        n+=1
    if n!=2000:raise ValueError('paired fixed sample did not complete2000')
    return dict(status='PASS',paired_attempts=n,fixture_identity='actual W/x hashes and seeds per trial')


GENERATED_NAMES=('frontier.csv','no_correction_comparison.csv','costs.csv','confidence.json','RESULT_ANALYSIS.md',
    'largest_L_by_g.csv','smallest_g_by_L.csv','cost_pareto.csv','external_service_MODEL.csv','output_norm_strata.csv',
    'job_completion.csv','residual_moments.jsonl.gz','reporting_receipt.json','report_checksums.json')


def aggregate_combined(root,combined,folder,synthetic_metadata=False):
    """Run the version-checked postprocessor against a read-only metadata view."""
    root=Path(root).resolve();folder=Path(folder)
    from report_combined import validate_reporter_provenance
    reporter_provenance=validate_reporter_provenance(root,synthetic_metadata=synthetic_metadata)
    snapshot=folder/'primary_reports'
    snapshot.mkdir(exist_ok=False)
    for name in GENERATED_NAMES:
        if (root/name).exists():shutil.copy2(root/name,snapshot/name)
    if (root/'figures').exists():shutil.copytree(root/'figures',snapshot/'figures')
    immutable_plan_hashes={str(p.relative_to(root)):sha(p) for p in
        (root/'confirmation/plan.json',root/'refinement/plan.json') if p.exists()}
    extra_refinement=root/'refinement_extra_points/combined_plan.json'
    refinement_input=extra_refinement if extra_refinement.exists() else root/'refinement/plan.json'
    refinement_input_sha256=sha(refinement_input) if refinement_input.exists() else None
    import reporting
    with tempfile.TemporaryDirectory(prefix='exp30_combined_report_view_') as tmp:
        view=Path(tmp)
        for stage in ('safety','pilot'):
            if (root/stage).exists():(view/stage).symlink_to(root/stage,target_is_directory=True)
        if extra_refinement.exists():
            (view/'refinement').mkdir()
            save(view/'refinement/plan.json',load(extra_refinement))
            (view/'refinement/jobs').symlink_to(root/'refinement/jobs',target_is_directory=True)
        elif (root/'refinement').exists():
            (view/'refinement').symlink_to(root/'refinement',target_is_directory=True)
        (view/'confirmation').mkdir()
        save(view/'confirmation/plan.json',combined)
        (view/'confirmation/jobs').symlink_to(root/'confirmation/jobs',target_is_directory=True)
        receipt=reporting.aggregate(view)
        # All normal replay factors are relative. Rebase any read-error paths
        # carrying the temporary absolute prefix before publishing the reports.
        for name in GENERATED_NAMES:
            path=view/name
            if not path.exists():continue
            if path.suffix=='.gz':
                with gzip.open(path,'rt') as stream:text=stream.read()
                if str(view) in text:
                    with gzip.open(path,'wt') as stream:stream.write(text.replace(str(view),str(root)))
            else:
                path.write_text(path.read_text().replace(str(view),str(root)))
            shutil.copy2(path,root/name)
        if (view/'figures').exists():
            shutil.copytree(view/'figures',root/'figures',dirs_exist_ok=True)
    for relative,digest in immutable_plan_hashes.items():
        if sha(root/relative)!=digest:raise AssertionError('original stage plan changed during combined reporting: '+relative)
    if refinement_input_sha256 and sha(refinement_input)!=refinement_input_sha256:
        raise AssertionError('refinement reporting input changed during aggregation')
    save(folder/'combined_reporting_receipt.json',dict(receipt,
        primary_plan_preserved=True,view='temporary read-only symlinks; no data copies or sampling-core source edits',
        reporter_provenance=reporter_provenance,
        strict_repair_receipt='postprocessing_repair_receipt.json' if (root/'postprocessing_repair_receipt.json').exists() else None,
        strict_repair_receipt_sha256=sha(root/'postprocessing_repair_receipt.json') if (root/'postprocessing_repair_receipt.json').exists() else None,
        actual_report_root=str(root),all_replay_factor_paths_relative_to_actual_root=True,
        immutable_original_plan_hashes=immutable_plan_hashes,
        refinement_reporting_input=str(refinement_input.relative_to(root)) if refinement_input.exists() else None,
        refinement_reporting_input_sha256=refinement_input_sha256,
        combined_refinement_extra_points_included=extra_refinement.exists(),
        primary_report_snapshot=str(snapshot.relative_to(root))))
    with (root/'RESULT_ANALYSIS.md').open('a') as stream:
        stream.write('\n## Predeclared shorter-L confirmation supplement\n\n'
            'The combined confirmation input is `confirmation_supplement/combined_plan.json`; '
            'the original `confirmation/plan.json` remains byte-for-byte immutable. '
            'Supplement membership/order and fixed2000 samples were declared before the first heldout sample, '
            'and eligibility used discovery runtimes/resource projections only. '
            'Previously completed identical M0 companions are shared, not resampled or counted twice. '
            'All work shares the original4h confirmation deadline,8h campaign deadline,32worker-hour and resource budgets. '
            'A preexisting PARTIAL campaign remains PARTIAL even if the added confirmation batches finish.\n')
        if reporter_provenance.get('status')=='PASS_POSTRUN_REPORTER_ONLY':
            stream.write('\nThe sampling-phase reporter is retained by its original Git blob/hash. '
                'The current postprocessor has only the exact recorded postrun duplicate-workload-key guard/pop repair; '
                'producer/backend/decoder/seeds and numerical output/CI arithmetic are unchanged. '
                'See `postprocessing_repair_receipt.json` and its strict diff/hash proof.\n')
        if extra_refinement.exists():
            stream.write('\nThe combined discovery/refinement input is '
                '`refinement_extra_points/combined_plan.json`, including the separately predeclared bounded extra discovery points '
                'and their M0 companions. The original `refinement/plan.json` remains byte-for-byte immutable. '
                'Primary pre-combination report files are retained losslessly under '
                '`confirmation_supplement/primary_reports`; actual raw/replay references remain relative to this run root.\n')
    generated=[root/name for name in GENERATED_NAMES if name!='report_checksums.json' and (root/name).exists()]
    generated+=list((root/'figures').glob('*')) if (root/'figures').exists() else []
    save(root/'report_checksums.json',{str(p.relative_to(root)):sha(p) for p in generated if p.is_file()})


class Supplement:
    def __init__(self,args):
        self.root=args.run.resolve();self.args=args
        require_primary_stopped(self.root)
        self.original=load(self.root/'manifest.json')
        self.config=load(self.root/'config_snapshot.json')
        self.predecl_path=self.root/'confirmation_supplement_predeclaration.json'
        self.predecl=load(self.predecl_path)
        self.main_plan=load(self.root/'confirmation/plan.json')
        conf=self.original.get('stages',{}).get('confirmation')
        if not conf or not conf.get('started_at'):
            raise ValueError('primary confirmation has not been frozen/started; no new clock is permitted')
        if parsed(self.predecl['declared_at'])>=parsed(conf['started_at']):
            raise ValueError('supplement predeclaration was not earlier than the first heldout stage')
        namespace=self.config['seed_contract']['confirmation_namespace']+'/confirmation'
        if self.predecl['seed_namespace']!=namespace or any(j['seed_namespace']!=namespace for j in self.main_plan['jobs']):
            raise ValueError('heldout namespaces differ from the frozen predeclaration')
        campaign_deadline=parsed(self.original['started_at']).timestamp()+min(28800,self.original['campaign_wall_seconds_cap'])
        self.deadline=min(campaign_deadline,parsed(conf['started_at']).timestamp()+14400)
        self.combined,self.admitted,self.allocation=freeze_allocation(self.config,self.main_plan,self.predecl,
            discovery_results(self.root),load(self.root/'confirmation_runtime_projection.json'),
            projection_cap_seconds=max(0,self.deadline-parsed(conf['started_at']).timestamp()))
        self.initial_worker_seconds=float(self.original.get('consumed_worker_seconds',0))+float(self.original.get('active_worker_seconds',0))
        if self.initial_worker_seconds>=32*3600:raise RuntimeError('original worker-hour budget exhausted')
        if time.time()>=self.deadline-60:raise RuntimeError('original stage/campaign deadline exhausted; no reset')
        meminfo={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path('/proc/meminfo').read_text().splitlines()}
        self.mem_cap=min(self.original['aggregate_RAM_cap_bytes'],16*1024**3,int(meminfo['MemAvailable'].split()[0])*1024//4)
        allowed=sorted(os.sched_getaffinity(0));cpus=[c for c in self.original['worker_cpus'] if c in allowed]
        text=(REPO/'30_experiments/core_config.txt').read_text() if (REPO/'30_experiments/core_config.txt').exists() else ''
        words=' '.join(line.split('#',1)[0] for line in text.splitlines()).split()
        if words and (len(words)!=1 or not words[0].isdigit() or int(words[0])<1):raise ValueError('invalid core_config')
        core_limit=int(words[0]) if words else len(cpus)
        self.workers=min(args.workers,4,self.original['workers'],len(cpus),core_limit,max(1,self.mem_cap//(2*1024**3)))
        if self.workers<1:raise RuntimeError('no original worker CPU remains available')
        self.cpus=cpus[:self.workers]
        self.child_as=min(1536*1024**2,self.mem_cap//(2*self.workers+1))
        self.build=load(self.root/'build_receipt.json')
        if sha(self.build['binary'])!=self.build['binary_sha256']:raise ValueError('original executable changed')
        if sha(self.build['solver_file'])!=self.build['solver_sha256']:raise ValueError('original decoder solver table changed')
        if sha(HERE/'src/kernel.cpp')!=self.build['source_sha256'] or sha(HERE/'src/backend.py')!=self.build['backend_sha256']:
            raise ValueError('frozen original backend source changed')
        self.initial_source_hashes=load(self.root/'source_hashes.json')
        self.nonfunctional_source_changes=[]
        self.postprocessing_repair_validation=None
        for name,digest in self.initial_source_hashes.items():
            current=sha(REPO/name)
            if Path(name).suffix in ('.py','.cpp','.h','.sh','.json'):
                if current!=digest:
                    allowed=str((HERE/'reporting.py').relative_to(REPO))
                    old='ba70a34b0520cb47e110b9e51a98ad41182520f149e2a0a5e1b493011f2cc2be'
                    repaired='5f97ca6e7b81f450d278fb1a29845d314553a7c5a64c18843bcccd8404970926'
                    if name!=allowed or digest!=old or current!=repaired:
                        raise ValueError('original executable/config source changed: '+name)
                    from postprocessing_provenance import validate_postprocessing_repair
                    proof=validate_postprocessing_repair(self.root)
                    if (proof.get('status')!='PASS_POSTRUN_REPORTER_ONLY' or proof.get('allowed_path')!=name or
                            proof.get('original_sha256')!=old or proof.get('repaired_sha256')!=repaired):
                        raise ValueError('strict postrun reporter repair proof differs')
                    self.postprocessing_repair_validation=proof
            elif current!=digest:
                self.nonfunctional_source_changes.append(dict(path=name,initial_sha256=digest,current_sha256=current,
                    classification='nonfunctional documentation; not an executed/config input'))
        self.new_jobs={j['job_id']:{**j,'build_dir':str(HERE/'build'),'stage':'confirmation'} for j in self.combined['jobs']
                       if j['job_id'] not in {old['job_id'] for old in self.main_plan['jobs']}}
        # Existing folders for a purported new job are never resumed/overwritten.
        for jid in self.new_jobs:
            if (self.root/'confirmation/jobs'/jid).exists():raise FileExistsError('new-job folder already exists: '+jid)
        self.folder=self.root/'confirmation_supplement'
        if self.folder.exists():raise FileExistsError('supplement already attempted; no automatic restart is allowed')
        self.started=time.monotonic();self.worker_seconds=0.;self.pending={};self.peak_rss=0
        self.manifest=dict(status='PRESPECIFIED_READY',started_at=timestamp(),pid=os.getpid(),
            predeclaration_sha256=sha(self.predecl_path),primary_plan_sha256=sha(self.root/'confirmation/plan.json'),
            original_campaign_started_at=self.original['started_at'],original_confirmation_started_at=conf['started_at'],
            unchanged_absolute_deadline=datetime.fromtimestamp(self.deadline).astimezone().isoformat(),
            initial_consumed_worker_seconds=self.initial_worker_seconds,combined_worker_seconds_cap=32*3600,
            workers=self.workers,worker_cpus=self.cpus,aggregate_RAM_cap_bytes=self.mem_cap,
            combined_raw_cap_bytes=5*1024**3,admitted_profiles=self.admitted,allocation=self.allocation,
            helper_sha256=sha(__file__),original_source_hashes=self.initial_source_hashes,
            nonfunctional_documentation_changes=self.nonfunctional_source_changes,
            postprocessing_repair_validation=self.postprocessing_repair_validation,
            new_attempts_count_rule='unique jobs only; reused completed M0 not resampled',no_heldout_outcome_selection=True)

    def persist(self):
        self.manifest.update(elapsed_wall_seconds=time.monotonic()-self.started,
            supplementary_worker_seconds=self.worker_seconds,
            supplementary_active_worker_seconds=sum(time.monotonic()-start for _,start in self.pending.values()),
            total_worker_seconds=self.initial_worker_seconds+self.worker_seconds,
            peak_owned_RSS_bytes=self.peak_rss)
        save(self.folder/'manifest.json',self.manifest)

    def stop_reason(self):
        if time.time()>=self.deadline-60:return 'ORIGINAL_ABSOLUTE_DEADLINE'
        active=sum(time.monotonic()-start for _,start in self.pending.values())
        if self.initial_worker_seconds+self.worker_seconds+active>=32*3600-60:return 'ORIGINAL_WORKER_HOURS_CAP'
        rss=primary.owned_rss(os.getpid());self.peak_rss=max(self.peak_rss,rss)
        if rss>max(1,self.mem_cap-128*1024**2):return 'AGGREGATE_RAM_CAP'
        if primary.output_bytes(self.root)>5*1024**3-max(32*1024**2,self.workers*32*1024**2):return 'COMBINED_RAW_CAP'
        return None

    def stop_pool(self,pool):
        self.worker_seconds+=sum(time.monotonic()-start for _,start in self.pending.values())
        self.pending.clear()
        for process in list((pool._processes or {}).values()):
            if process.is_alive():
                try:os.killpg(process.pid,signal.SIGTERM)
                except ProcessLookupError:process.terminate()
        for process in list((pool._processes or {}).values()):
            process.join(timeout=2)
            if process.is_alive():
                try:os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError:process.kill()
        pool.shutdown(wait=False,cancel_futures=True)

    def run(self):
        self.folder.mkdir(exist_ok=False)
        shutil.copy2(self.root/'confirmation/plan.json',self.folder/'primary_plan_immutable.json')
        save(self.folder/'primary_manifest_immutable.json',self.original)
        combined={**self.combined,'primary_plan_sha256':self.manifest['primary_plan_sha256'],
            'supplement_predeclaration_sha256':self.manifest['predeclaration_sha256'],
            'combined_metadata_written_at':timestamp(),
            'prespecified_rule_declared_at':self.predecl['declared_at'],
            'selection_notice':'union calculated from previously frozen discovery-based main selection and fixed pre-heldout supplement rule; no heldout outcomes used'}
        save(self.folder/'combined_plan.json',combined)
        save(self.folder/'allocation.json',self.allocation)
        os.sched_setaffinity(0,set(self.cpus))
        resource.setrlimit(resource.RLIMIT_AS,(self.mem_cap,self.mem_cap))
        self.persist()
        print(json.dumps(dict(run=str(self.root),supplement=str(self.folder),status='STARTING',new_jobs=len(self.new_jobs))),flush=True)
        reused=[];pairing=[];failure=None
        try:
            for p in self.admitted:
                protected_id='protected-'+plan_jobs.stable_hash(p)[:16]
                protected_job=next(j for j in combined['jobs'] if j['job_id']==protected_id)
                raw_id=protected_job['companion_raw_job']
                raw_job=next(j for j in combined['jobs'] if j['job_id']==raw_id)
                raw_folder=self.root/'confirmation/jobs'/raw_id
                bundle=[]
                if raw_folder.exists():
                    reused.append(verify_raw_reuse(raw_folder,raw_job,self.build['binary_sha256']))
                else:
                    bundle.append(self.new_jobs[raw_id])
                bundle.append(self.new_jobs[protected_id])
                pool=ProcessPoolExecutor(max_workers=self.workers,initializer=primary.worker_init,
                    initargs=(self.cpus,self.child_as))
                queue=list(bundle);stopped=False
                try:
                    while queue or self.pending:
                        failure=self.stop_reason()
                        if failure:stopped=True;break
                        while queue and len(self.pending)<self.workers:
                            job=queue.pop(0);path=self.root/'confirmation/jobs'/job['job_id']
                            if path.exists():raise FileExistsError('refuse to overwrite '+str(path))
                            future=pool.submit(primary.execute_job,job,str(path))
                            self.pending[future]=(job,time.monotonic())
                        done,_=wait(self.pending,timeout=.5,return_when=FIRST_COMPLETED)
                        for future in done:
                            job,started=self.pending.pop(future)
                            self.worker_seconds+=time.monotonic()-started
                            result=future.result()
                            if result.get('status')!='DONE' or result.get('completed_attempts')!=2000 or result.get('infrastructure_returncode',0)!=0:
                                failure='INFRASTRUCTURE_OR_PARTIAL_FIXED_BATCH';stopped=True;break
                        self.persist()
                        if stopped:break
                    if stopped:self.stop_pool(pool)
                    else:pool.shutdown(wait=True)
                except BaseException:
                    self.stop_pool(pool);raise
                if stopped:break
                protected_folder=self.root/'confirmation/jobs'/protected_id
                pairing.append(dict(protected_job=protected_id,raw_job=raw_id,
                    **verify_input_pairing(protected_folder,raw_folder)))
        except BaseException as exc:
            failure=type(exc).__name__+': '+str(exc)
            (self.folder/'failure.txt').write_text(traceback.format_exc())
        finally:
            # Keep readable prefixes and every failure; a partial job is never
            # assigned a complete-sample confirmation label by the reporter.
            statuses=[];remaining=[]
            for jid,job in self.new_jobs.items():
                path=self.root/'confirmation/jobs'/jid/'result.json'
                result=load(path) if path.exists() else {}
                complete=result.get('status')=='DONE' and result.get('completed_attempts')==2000 and result.get('infrastructure_returncode',0)==0
                statuses.append(dict(job_id=jid,status=result.get('status','UNEXECUTED'),
                    planned_attempts=2000,completed_attempts=result.get('completed_attempts',0),batch_complete=complete))
                if not complete:remaining.append(job)
            self.manifest.update(status='PARTIAL' if failure or remaining else 'DONE_PRESPECIFIED_SUPPLEMENT',
                finished_at=timestamp(),stop_reason=failure,new_job_statuses=statuses,remaining_jobs=len(remaining),
                unique_new_completed_attempts=sum(s['completed_attempts'] for s in statuses),reused_M0=reused,pairing=pairing)
            save(self.folder/'remaining_jobs.json',remaining)
            save(self.folder/'M0_reuse_receipts.json',reused)
            self.persist()
            if sha(self.root/'confirmation/plan.json')!=self.manifest['primary_plan_sha256']:
                raise AssertionError('primary frozen plan changed during supplement')
            # Primary PARTIAL is never upgraded by successful supplemental work.
            current=load(self.root/'manifest.json')
            previous=current['status']
            current['status']='PARTIAL' if previous!='DONE_BOUNDED' or remaining or failure else 'DONE_BOUNDED'
            current['stages']['confirmation_supplement']={k:self.manifest[k] for k in
                ('status','started_at','finished_at','stop_reason','remaining_jobs','unique_new_completed_attempts')}
            current['consumed_worker_seconds']=self.initial_worker_seconds+self.worker_seconds
            current['active_worker_seconds']=0
            current['elapsed_wall_seconds']=time.time()-parsed(current['started_at']).timestamp()
            current['confirmation_combined_plan']='confirmation_supplement/combined_plan.json'
            current['confirmation_supplement_predeclaration_sha256']=sha(self.predecl_path)
            current['primary_status_before_supplement']=previous
            save(self.root/'manifest.json',current)
            aggregate_started=time.monotonic()
            aggregate_combined(self.root,combined,self.folder)
            self.worker_seconds+=time.monotonic()-aggregate_started
            self.manifest['reporting_worker_seconds']=time.monotonic()-aggregate_started
            self.manifest['combined_output_bytes']=primary.output_bytes(self.root)
            post_report_rss=max(primary.owned_rss(os.getpid()),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
            self.manifest['post_report_peak_RSS_bytes']=post_report_rss
            if self.manifest['combined_output_bytes']>5*1024**3 or post_report_rss>self.mem_cap:
                self.manifest['status']='PARTIAL_RESOURCE_LIMIT'
                self.manifest['stop_reason']='POST_REPORT_RAW_OR_MEMORY_CAP'
            self.persist()
            current=load(self.root/'manifest.json')
            if self.manifest['status']=='PARTIAL_RESOURCE_LIMIT':
                current['status']='PARTIAL'
                current['post_report_resource_failure']=self.manifest['stop_reason']
            current['consumed_worker_seconds']=self.initial_worker_seconds+self.worker_seconds
            current['elapsed_wall_seconds']=time.time()-parsed(current['started_at']).timestamp()
            current['combined_confirmation_reporting']='primary+predeclared supplement, original plan unchanged'
            save(self.root/'manifest.json',current)
        print(json.dumps(dict(run=str(self.root),status=self.manifest['status'],new_complete_attempts=self.manifest['unique_new_completed_attempts'])),flush=True)
        return self.manifest


def selftest():
    # Temporary metadata only: no backend execution or purported experiment data.
    config=load(HERE/'config.json')
    base=dict(architecture='bitplane_segment',M=256,N=256,g=1,code='DEC',L=1,p=9.2e-5,
              layout='uniform_width',input_family='synthetic_fullrange')
    main_profiles=[base,{**base,'L':2},{**base,'code':'TEC','L':5}]
    main=plan_jobs.make_plan(config,'confirmation',main_profiles)
    pre=dict(attempts_per_profile=2000,policies=['M1','P0','P1'],profiles_in_priority_order=[{**base,'code':'TEC','L':k} for k in (1,2,3)])
    records=[]
    for p in main_profiles+[pre['profiles_in_priority_order'][0]]:
        records.append(dict(status='DONE',profile=p,completed_attempts=32,host_wall_seconds=3.2))
        records.append(dict(status='DONE',profile=plan_jobs.raw_identity(p),completed_attempts=32,host_wall_seconds=.64))
    projection=dict(projections=[dict(profile=p,projected_bundle_seconds=300,selected=True) for p in main_profiles])
    combined,admitted,allocation=freeze_allocation(config,main,pre,records,projection)
    assert len(admitted)==3 and combined['protected_profile_count']==6
    old_ids={j['job_id'] for j in main['jobs']}
    new=[j for j in combined['jobs'] if j['job_id'] not in old_ids]
    assert len(new)==4 and sum(j['r']==0 for j in new)==1  # three producers, only L3 adds M0.
    assert all(j['attempts']==2000 for j in new)
    # Prefix capacity, rather than choosing whichever later profile looks good.
    expanded=main_profiles+[dict(base,code='TEC',L=k) for k in (6,7,8,9,10,11,12,13)]
    p11=plan_jobs.make_plan(config,'confirmation',expanded)
    proj11=dict(projections=[dict(profile=p,projected_bundle_seconds=10,selected=True) for p in expanded])
    c11,a11,_=freeze_allocation(config,p11,pre,records,proj11)
    assert len(a11)==1 and c11['protected_profile_count']==12
    exhausted=dict(projections=[dict(profile=p,projected_bundle_seconds=4800,selected=True) for p in main_profiles])
    _,no_profiles,decision=freeze_allocation(config,main,pre,records,exhausted)
    assert not no_profiles and all(d['status']=='PRESPECIFIED_BUDGET_UNEXECUTED' for d in decision['decisions'])
    raw=next(j for j in combined['jobs'] if j['r']==0)
    result=dict(status='DONE',completed_attempts=2000,profile=raw['profile'],seed_namespace=raw['seed_namespace'],build={'binary_sha256':'test'})
    assert same_reuse_contract(raw,result,raw,'test')
    assert not same_reuse_contract(raw,dict(result,completed_attempts=1999),raw,'test')
    assert not same_reuse_contract(raw,dict(result,status='PARTIAL'),raw,'test')
    assert not same_reuse_contract(raw,result,raw,'different-binary')
    with tempfile.TemporaryDirectory(prefix='exp30_supplement_metadata_selftest_') as tmp:
        path=Path(tmp)/'plan.json';exclusive_json(path,main)
        before=sha(path)
        try:exclusive_json(path,combined)
        except FileExistsError:pass
        else:raise AssertionError('immutable metadata overwritten')
        assert sha(path)==before
    # End-to-end metadata/report-view integration with two synthetic records.
    # Nothing is written to a repository run or counted as a physical sample.
    with tempfile.TemporaryDirectory(prefix='exp30_supplement_report_selftest_') as tmp:
        root=Path(tmp);(root/'confirmation/jobs').mkdir(parents=True)
        fake_config=json.loads(json.dumps(config));fake_config['stages']['confirmation']['attempts_per_profile']=2
        primary_profiles=[base]
        primary_plan=plan_jobs.make_plan(fake_config,'confirmation',primary_profiles)
        combined_plan=plan_jobs.make_plan(fake_config,'confirmation',primary_profiles+[{**base,'code':'TEC'}])
        save(root/'confirmation/plan.json',primary_plan);original_sha=sha(root/'confirmation/plan.json')
        fake_config['stages']['refinement']['attempts_per_profile']=2
        refinement_profiles=[{**base,'code':'TEC'}]
        original_refinement=plan_jobs.make_plan(fake_config,'refinement',refinement_profiles)
        combined_refinement=plan_jobs.make_plan(fake_config,'refinement',refinement_profiles+
            [{**base,'code':'TEC','L':6},{**base,'code':'TEC','L':8}])
        save(root/'refinement/plan.json',original_refinement)
        refinement_sha=sha(root/'refinement/plan.json')
        save(root/'refinement_extra_points/combined_plan.json',combined_refinement)
        (root/'RESULT_ANALYSIS.md').write_text('PRIMARY_REPORT_SENTINEL\n')
        for stage,plan in (('confirmation',combined_plan),('refinement',combined_refinement)):
            for job in plan['jobs']:
                job_folder=root/stage/'jobs'/job['job_id'];job_folder.mkdir(parents=True)
                save(job_folder/'result.json',dict(status='DONE',completed_attempts=2,
                    costs=dict(MAJ=10,capture_field_bytes=4,normal_verification_terms=0)))
                with gzip.open(job_folder/'trials.jsonl.gz','wt') as stream:
                    for trial in range(2):
                        stream.write(json.dumps(dict(trial=trial,policies={label:dict(output=[100],gold=[100],error=[0],
                            squared_error=0,squared_norm=10000,quality1=True,quality2=True,quality3=True,returned=True)
                            for label in job['policy_labels']}))+'\n')
        supplement_dir=root/'confirmation_supplement';supplement_dir.mkdir()
        aggregate_combined(root,combined_plan,supplement_dir,synthetic_metadata=True)
        assert sha(root/'confirmation/plan.json')==original_sha
        assert sha(root/'refinement/plan.json')==refinement_sha
        assert (supplement_dir/'primary_reports/RESULT_ANALYSIS.md').read_text()=='PRIMARY_REPORT_SENTINEL\n'
        assert 'exp30_combined_report_view_' not in (root/'RESULT_ANALYSIS.md').read_text()
        with gzip.open(root/'residual_moments.jsonl.gz','rt') as stream:
            factors=[json.loads(line) for line in stream]
            assert all(not Path(row['residual_factor_file']).is_absolute() and
                       'exp30_combined_report_view_' not in row['residual_factor_file'] for row in factors)
        for name,digest in load(root/'report_checksums.json').items():assert sha(root/name)==digest
        assert load(root/'reporting_receipt.json')['policy_rows']==19  # confirmation7 + refinement3*3+3 M0.
        intervals=load(root/'confidence.json')['intervals']
        assert sum(row['stage']=='refinement' for row in intervals)==12
        receipt=load(supplement_dir/'combined_reporting_receipt.json')
        assert receipt['combined_refinement_extra_points_included'] and receipt['refinement_reporting_input']=='refinement_extra_points/combined_plan.json'
    return dict(status='PASS',scope='metadata/unit checks only, no physical attempts',
        checks=['fixed three-point prefix','M0 deduplication','shared12 cap','original4h projection','no outcome-based selection',
                'strict2000/DONE/binary reuse identity','exclusive immutable metadata','heldout namespaces retained',
                'temporary combined reporter input','unchanged primary plan','lossless primary reports','relative replay factors','deduplicated controls','output checksums',
                'combined L6/L8 refinement policies and M0 included','original refinement plan unchanged'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--selftest',action='store_true')
    args=parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest()));return
    if args.run is None:parser.error('--run is required')
    if not 1<=args.workers<=4:parser.error('workers must be1..4; the shared budget cannot be expanded')
    with (args.run/'.confirmation_supplement.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        supplement=Supplement(args)
        if args.dry_run:
            print(json.dumps(supplement.manifest,indent=2));return
        supplement.run()


if __name__=='__main__':
    main()
