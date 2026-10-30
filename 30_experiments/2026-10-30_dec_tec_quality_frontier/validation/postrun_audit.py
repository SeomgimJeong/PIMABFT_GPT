"""Independent postrun audit of retained EXP30-03 records; never samples faults.

Only run after the primary/supplement/parallel native processes have stopped.
The optional exporter regenerates existing inputs, checks their archived hashes,
then NumPy int64 matrix products independently check the archived gold vector.
"""
from collections import Counter
from datetime import datetime
from functools import lru_cache
import argparse
import csv
import fcntl
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import zlib

for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_name]='1'
HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
REPO=CAMPAIGN.parents[1]
sys.path.insert(0,str(CAMPAIGN))
import plan_jobs


def load(path):
    return json.loads(Path(path).read_text())


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def demand(condition,message):
    if not condition:raise ValueError(message)


def stamp():
    return datetime.now().astimezone().isoformat()


def epoch(value):
    value=datetime.fromisoformat(value)
    demand(value.tzinfo is not None,'timezone-free provenance timestamp')
    return value.timestamp()


def ensure_stopped(root):
    """Read-only identity checks; never terminate another process."""
    original_pid=load(root/'pid.json')['pid']
    live=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
        try:
            args=(entry/'cmdline').read_bytes().split(b'\0')
            command=b' '.join(args).decode(errors='replace')
        except OSError:continue
        executable=args[0].decode(errors='replace') if args else ''
        if int(entry.name)==original_pid and 'run_campaign.py' in command:live.append((int(entry.name),command))
        if executable==str(CAMPAIGN/'build/kernel') and str(root) in command:live.append((int(entry.name),command))
        if 'python' in Path(executable).name and str(root) in command and any(name in command for name in
                ('confirmation_supplement.py','refinement_parallel_completion.py','refinement_extra_points.py')):live.append((int(entry.name),command))
    # Locks also cover a helper invoked with a relative --run path rather than
    # the absolute root spelling visible in /proc/cmdline.
    for lock_path in (root/'.confirmation_supplement.lock',root/'refinement_parallel_completion/execution.lock'):
        if lock_path.exists():
            with lock_path.open('r') as stream:
                try:fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:live.append(('locked',str(lock_path)))
    supplement=root/'confirmation_supplement/manifest.json'
    if supplement.exists():
        pid=load(supplement).get('pid')
        if pid:
            try:command=(Path('/proc')/str(pid)/'cmdline').read_bytes().decode(errors='replace')
            except OSError:command=''
            if 'confirmation_supplement.py' in command:live.append((pid,command))
    demand(not live,'Audit requires stopped campaign/native/helper controllers: '+repr(live[:8]))


def records(path):
    """Recover complete lines without treating an incomplete footer as a sample."""
    if not path.exists():return
    decoder=zlib.decompressobj(31);pending=b''
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            pending+=decoder.decompress(block)
            while b'\n' in pending:
                line,pending=pending.split(b'\n',1)
                if line:yield json.loads(line)


def expected_seeds(namespace,profile,trial):
    p=dict(profile)
    if p['architecture'] in ('bitplane_segment','bitplane_external_productmerge'):p['architecture']='bitplane_segment'
    p['L']=1
    return dict(W=plan_jobs.fixture_seed(namespace,profile,trial,'W'),x=plan_jobs.fixture_seed(namespace,profile,trial,'x'),
                data_fault=plan_jobs.fault_seed(namespace,p,trial,'data'),checksum_fault=plan_jobs.fault_seed(namespace,p,trial,'checksum'))


def exact_metrics(payload,M):
    out,gold,error=payload['output'],payload['gold'],payload['error']
    demand(len(out)==len(gold)==len(error)==M,'whole-output vector dimension mismatch')
    demand(all(type(v) is int for vector in (out,gold,error) for v in vector),'noninteger arithmetic record')
    demand(error==[a-b for a,b in zip(out,gold)],'archived residual differs from output-gold')
    square=sum(v*v for v in error);norm=sum(v*v for v in gold)
    demand(square==payload['squared_error'] and norm==payload['squared_norm'],'archived squared norms differ')
    flags={str(k):(square==0 if norm==0 else 10000*square<=k*k*norm) for k in (1,2,3)}
    for k in (1,2,3):demand(payload[f'quality{k}']==flags[str(k)],f'{k}% success flag mismatch')
    demand(payload['exact']==(square==0) and payload['returned'] is True,'exact/always-return contract mismatch')
    demand(payload['Einf']==max(map(abs,error),default=0),'Linf mismatch')
    for name,expected in (('L2',math.sqrt(square)),('RMS',math.sqrt(square/M)),('gold_norm',math.sqrt(norm))):
        if name in payload:demand(math.isclose(payload[name],expected,rel_tol=1e-13,abs_tol=1e-15),'floating '+name+' description mismatch')
    if 'zero_gold_norm' in payload:demand(payload['zero_gold_norm']==(norm==0),'zero norm flag differs')
    if norm==0:demand(payload['E2'] is None,'relative metric must be undefined at zero reference')
    else:demand(math.isclose(payload['E2'],math.sqrt(square/norm),rel_tol=1e-13,abs_tol=1e-15),'floating E2 description mismatch')
    return flags,square,norm


@lru_cache(None)
def independent_interval(k,n):
    """Invert binomial survival/CDF directly, not the reporter's beta quantile."""
    if n==0:return dict(n=0,successes=0,estimate=None,lower95=None,upper95=None,lower_one_sided95=None,upper_one_sided95=None)
    from scipy.special import bdtr,bdtrc
    def lower(alpha):
        if k==0:return 0.
        if k==n:return alpha**(1/n)
        lo,hi=0.,1.
        for _ in range(75):
            mid=(lo+hi)/2
            if bdtrc(k-1,n,mid)<alpha:lo=mid
            else:hi=mid
        return (lo+hi)/2
    def upper(alpha):
        if k==n:return 1.
        if k==0:return 1-alpha**(1/n)
        lo,hi=0.,1.
        for _ in range(75):
            mid=(lo+hi)/2
            if bdtr(k,n,mid)>alpha:lo=mid
            else:hi=mid
        return (lo+hi)/2
    return dict(n=n,successes=k,estimate=k/n,lower95=lower(.025),upper95=upper(.025),
                lower_one_sided95=lower(.05),upper_one_sided95=upper(.05))


def compare_number(actual,expected,label):
    if expected is None:demand(actual in (None,'NA',''),label+' should be NA')
    else:demand(actual not in (None,'NA','') and math.isclose(float(actual),expected,rel_tol=2e-9,abs_tol=2e-10),label+' differs')


def logical_signature(row):
    def clean(value):
        if isinstance(value,dict):return {k:clean(v) for k,v in value.items() if k not in ('host_kernel_seconds','host_wall_seconds','wall_seconds')}
        if isinstance(value,list):return [clean(v) for v in value]
        return value
    return plan_jobs.stable_hash(clean(row))


def audit_sources(root):
    build=load(root/'build_receipt.json')
    checks=[];documentation=[];repair=None
    for rel,digest in load(root/'source_hashes.json').items():
        path=REPO/rel;actual=sha(path)
        if path.suffix in ('.py','.cpp','.h','.sh','.json'):
            if actual!=digest:
                from postprocessing_provenance import ALLOWED_PATH,validate_postprocessing_repair
                demand(rel==ALLOWED_PATH,'frozen executable/config input changed: '+rel)
                repair=validate_postprocessing_repair(root)
                demand(repair['original_sha256']==digest and repair['repaired_sha256']==actual,
                       'strict reporter-only postrun repair receipt does not cover the source change')
        elif actual!=digest:documentation.append(dict(path=rel,original=digest,current=actual))
        checks.append(dict(path=rel,sha256=actual))
    for key,path in (('binary_sha256',Path(build['binary'])),('solver_sha256',Path(build['solver_file'])),
                     ('source_sha256',CAMPAIGN/'src/kernel.cpp'),('backend_sha256',CAMPAIGN/'src/backend.py'),
                     ('exact_code_source_sha256',REPO/'30_experiments/2026-10-27_pum_throughput_ber_request/src/codes/exact.py')):
        demand(sha(path)==build[key],'frozen '+key+' changed')
    return dict(status='PASS',executable_and_config_files=len(checks),nonfunctional_documentation_changes=documentation,
                postrun_reporter_repair=repair,build=build)


def stage_plans(root):
    answer=[]
    manifest=load(root/'manifest.json') if(root/'manifest.json').exists() else {}
    for stage in ('safety','pilot','refinement','confirmation'):
        path=root/stage/'plan.json'
        if not path.exists():continue
        if stage=='refinement':
            indicated=manifest.get('refinement_combined_plan')
            candidate=Path(indicated) if indicated else root/'refinement_extra_points/combined_plan.json'
            if indicated and not candidate.is_absolute():candidate=root/candidate
            if indicated:demand(candidate.exists(),'manifest references a missing combined refinement plan')
            if candidate.exists():path=candidate
        if stage=='confirmation' and (root/'confirmation_supplement/combined_plan.json').exists():path=root/'confirmation_supplement/combined_plan.json'
        plan=load(path)
        demand(len({j['job_id'] for j in plan['jobs']})==len(plan['jobs']),'duplicate job in '+str(path))
        answer.append((stage,path,plan))
    return answer


def audit_refinement_union(root):
    candidates=[entry for entry in stage_plans(root) if entry[0]=='refinement']
    if not candidates:return dict(status='NOT_EXECUTED')
    _,path,combined=candidates[0];original_path=root/'refinement/plan.json';original=load(original_path)
    if path.resolve()==original_path.resolve():return dict(status='NO_EXTRA_POINTS',original_plan_sha256=sha(original_path))
    declaration_path=root/'refinement_extra_points_predeclaration.json'
    demand(declaration_path.exists(),'combined refinement lacks its prior two-point declaration')
    declaration=load(declaration_path);config=load(root/'config_snapshot.json');manifest=load(root/'manifest.json')
    demand(sha(original_path)==declaration['original_plan_sha256'],'original refinement plan was modified')
    old_profiles=[j['profile'] for j in original['jobs'] if j.get('r',0)>0]
    demand(len(old_profiles)==declaration['original_protected_profile_count']==46,'original Stage2 producer count differs')
    demand(plan_jobs.stable_hash(old_profiles)==original['frozen_profile_list_sha256'],'original refinement frozen profile-list hash differs')
    extras=declaration['profiles'];demand(len(extras)==2 and declaration['attempts_per_profile']==64,'extra-point scope/sample size differs')
    for p,L in zip(extras,(6,8)):
        demand(p==dict(architecture='bitplane_segment',M=256,N=256,g=1,code='TEC',L=L,p=9.2e-5,
                       layout='uniform_width',input_family='synthetic_fullrange'),'extra point differs from the named L6/L8 discovery scope')
    demand(not any(p in old_profiles for p in extras),'extra profile duplicated an original producer')
    expected=plan_jobs.make_plan(config,'refinement',old_profiles+extras)
    demand(combined['jobs']==expected['jobs'],'combined refinement jobs are not the exact original-plus-predeclared union')
    demand(combined['frozen_profile_list_sha256']==expected['frozen_profile_list_sha256'],'combined refinement list hash differs')
    protected=[j for j in combined['jobs'] if j.get('r',0)>0]
    demand(len(protected)==declaration['combined_protected_profile_count']==48,'combined Stage2 producer cap differs/exceeded48')
    namespace=config['seed_contract']['discovery_namespace']+'/refinement'
    demand(declaration['seed_namespace']==namespace and all(j['attempts']==64 and j['seed_namespace']==namespace for j in combined['jobs']),
           'extra points changed frozen discovery namespace or64-attempt sample')
    for job in original['jobs']:demand(job in combined['jobs'],'combined refinement changed an original job')
    declared=epoch(declaration['declared_at']);confirmation=manifest.get('stages',{}).get('confirmation',{})
    if confirmation.get('started_at'):demand(declared<epoch(confirmation['started_at']),'extra discovery points were selected after heldout stage began')
    old_ids={j['job_id'] for j in original['jobs']}
    for job in combined['jobs']:
        if job['job_id'] in old_ids:continue
        input_file=root/'refinement/jobs'/job['job_id']/'kernel_input.txt'
        if input_file.exists():demand(declared<=input_file.stat().st_mtime+1,'extra sample input was prepared before predeclaration')
    return dict(status='PASS',original_producers=46,extra_producers=2,combined_producers=48,
        fixed_attempts=64,namespace=namespace,original_plan_sha256=sha(original_path),combined_plan_sha256=sha(path),
        declaration_sha256=sha(declaration_path),declared_at=declaration['declared_at'],
        statistical_scope='adaptive discovery only; no new heldout or confirmatory claims from these64-point cells')


def audit_records(root,out):
    report={};catalog=[];diagnostics=[];replays=[];totals=Counter();warnings=[];expected_report_keys=set()
    frontier={(row['stage'],row['job_id'],row['policy']):row for row in csv.DictReader((root/'frontier.csv').open())}
    confidence={(row['stage'],row['job_id'],row['policy']):row for row in load(root/'confidence.json')['intervals']}
    for stage,plan_path,plan in stage_plans(root):
        for job in plan['jobs']:
            jid=job['job_id'];profile=job['profile'];folder=root/stage/'jobs'/jid
            saved=load(folder/'result.json') if (folder/'result.json').exists() else {}
            expected=set(range(int(job.get('trial_offset',0)),int(job.get('trial_offset',0))+job['attempts']))
            seen=set();by_policy={p:Counter() for p in job['policy_labels']};costs=None;faults=[];signatures={};counter_sum=Counter()
            for row in records(folder/'trials.jsonl.gz'):
                trial=row['trial'];demand(trial in expected and trial not in seen,'duplicate/outside frozen trial ID '+stage+'/'+jid)
                seen.add(trial);demand(row['seeds']==expected_seeds(job['seed_namespace'],profile,trial),'original frozen seed identity differs')
                demand(set(row['policies'])==set(job['policy_labels']),'missing/extra policy in whole attempt')
                shared_gold=None
                for label,payload in row['policies'].items():
                    flags,square,norm=exact_metrics(payload,profile['M'])
                    if shared_gold is None:shared_gold=payload['gold']
                    demand(payload['gold']==shared_gold,'policies used different gold inputs')
                    by_policy[label].update(n=1,exact=int(square==0),zero_reference=int(norm==0),**{f'success{k}':int(v) for k,v in flags.items()})
                if costs is None:costs=row['costs']
                demand(costs==row['costs'],'fixed producer graph/cost differs across samples')
                F=row['counters']['faults'];demand(F==row['counters']['data_faults']+row['counters']['checksum_faults'],'fault role partition mismatch')
                demand(type(F) is int and 0<=F<=row['costs']['MAJ'],'fault exposure count outside actual graph')
                faults.append(F);counter_sum.update(row['counters']);signatures[trial]=logical_signature(row)
                totals['unique_whole_attempts']+=1;totals['policy_outputs']+=len(row['policies'])
            n=len(seen)
            if saved:demand(saved.get('completed_attempts',0)==n,'saved completed count differs from dense rows '+stage+'/'+jid)
            complete=n==job['attempts'] and saved.get('status') in ('DONE','DONE_SCOPED','COMPLETE','COMPLETED','PASS')
            for label,count in by_policy.items():
                key=(stage,jid,label);demand(key in frontier and key in confidence,'missing public report row '+repr(key))
                expected_report_keys.add(key)
                tab,ci=frontier[key],confidence[key]
                demand(int(tab['complete_attempts'])==n and int(tab['declared_attempts'])==job['attempts'],'report denominator differs')
                for eps in (1,2,3):
                    k=count[f'success{eps}'];demand(int(tab[f'successful_{eps}pct'])==k,'report successes differ from whole final vectors')
                    wanted=independent_interval(k,n)
                    for name,value in wanted.items():compare_number(ci['intervals'][str(eps)].get(name),value,'confidence.'+name)
                    if eps==1:
                        for name in ('estimate','lower95','upper95','lower_one_sided95'):compare_number(tab['estimate_1pct' if name=='estimate' else name],wanted[name],'frontier.'+name)
                eligible=stage=='confirmation' and 'heldout' in job['seed_namespace'] and complete
                demand(ci['confirmation_eligible']==eligible,'partial/non-heldout batch marked confirmatory')
                if stage=='confirmation':demand(job['attempts']==2000,'heldout sample size was changed')
                demand('pointwise' in ci.get('multiplicity',''),'confidence scope lacks pointwise limitation')
                for target in (.99,.95,.90):
                    if tab[f'target_{int(target*100)}']=='CONFIRMED_POINTWISE':
                        demand(eligible and independent_interval(count['success1'],n)['lower_one_sided95']>=target,'unsupported confidence target')
                original_counts=saved.get('policies',{}).get(label,{})
                for key0,key1 in (('success1','success1'),('successes_1pct','success1'),('success2','success2'),('successes_2pct','success2'),('success3','success3'),('successes_3pct','success3')):
                    if key0 in original_counts:demand(original_counts[key0]==count[key1],'job aggregate policy count differs')
            for name,value in saved.get('counts',{}).items():demand(value==counter_sum[name],'saved aggregate native counter differs: '+name)
            if n:
                N=costs['MAJ'];p=profile['p'];expected_F=N*p;variance_F=N*p*(1-p);mean=sum(faults)/n
                z=(sum(faults)-n*expected_F)/math.sqrt(n*variance_F) if variance_F else 0.
                if p==0:demand(sum(faults)==0,'p0 did not produce exactly zero faults')
                variance=sum((f-mean)**2 for f in faults)/(n-1) if n>1 else None
                ratio=variance/variance_F if variance is not None and variance_F else None
                flagged=abs(z)>8
                if flagged:warnings.append(dict(stage=stage,job_id=jid,diagnostic='meanF differs by more than8 nominal standard errors',z=z))
                diagnostics.append(dict(stage=stage,job_id=jid,n=n,N=N,p=p,mean_F=mean,expected_F=expected_F,
                    mean_z_diagnostic=z,sample_variance_F=variance,expected_variance_F=variance_F,variance_ratio_diagnostic=ratio,
                    eight_sigma_flag=flagged,interpretation='generous diagnostic only; not calibration, p-value, independence proof or a pooled probability estimate'))
                catalog.append(dict(stage=stage,job=job,folder=str(folder),first_trial=min(seen),status=saved.get('status'),n=n))
            backup=folder/'pre_parallel_completion_original'
            if backup.exists():
                physical=0;unique=set();duplicate=0;incomplete_helpers=[]
                sources=[backup/'trials.jsonl.gz']+sorted((root/'refinement_parallel_completion/fragments'/jid).glob('trial_*/trials.jsonl.gz'))
                for source in sources:
                    for row in records(source):
                        trial=row['trial'];demand(trial in signatures and logical_signature(row)==signatures[trial],'physical replay differs from canonical final sample')
                        physical+=1;duplicate+=trial in unique;unique.add(trial)
                receipt=load(folder/'parallel_completion_receipt.json')
                demand(physical==receipt['physically_completed_records_including_duplicates'] and len(unique)==n,'unique/physical replay accounting mismatch')
                demand(duplicate==len(receipt['duplicate_validations']),'duplicate replay count mismatch')
                for name,digest in load(backup/'original_file_hashes.json').items():demand(sha(backup/name)==digest,'immutable original backup changed')
                for fragment in sorted((root/'refinement_parallel_completion/fragments'/jid).glob('trial_*')):
                    completed=sum(1 for _ in records(fragment/'trials.jsonl.gz'))
                    if completed==0:
                        metadata=load(fragment/'job.json') if(fragment/'job.json').exists() else {}
                        incomplete_helpers.append(dict(path=str(fragment.relative_to(root)),trial=metadata.get('trial_offset'),
                            physically_started_unknown=True,upper_bound=1 if metadata else 0,
                            evidence='no complete numerical row; never count as a successful or statistical sample'))
                totals['physical_duplicate_replays']+=duplicate
                replays.append(dict(stage=stage,job_id=jid,unique_samples=n,physical_complete_records=physical,duplicate_replays=duplicate,
                                    original_incomplete_attempts_upper_bound=receipt.get('physical_incomplete_original_attempts_upper_bound'),
                                    incomplete_helper_attempts=incomplete_helpers))
            report[stage+'/'+jid]=dict(status='PASS',n=n,planned=job['attempts'],missing_trial_ids=sorted(expected-seen),
                                      batch_complete=complete,policies={k:dict(v) for k,v in by_policy.items()},dense_sha256=sha(folder/'trials.jsonl.gz') if n else None)
    demand(set(frontier)==set(confidence)==expected_report_keys,'frontier/confidence/planned policy row keys differ')
    save(out/'job_outcome_and_ci_audit.json',report);save(out/'fault_law_diagnostics.json',dict(diagnostics=diagnostics,warnings=warnings,pooled_claim=False))
    save(out/'physical_replay_audit.json',dict(replays=replays,unique_samples_include_canonical_only=True,
        physical_completed_records=totals['unique_whole_attempts']+totals['physical_duplicate_replays'],totals=dict(totals),
        excluded_controls='directed Stage0 validation controls are separate, not pooled into campaign population estimates'))
    return catalog,dict(totals),warnings


def audit_confirmation(root):
    if not(root/'confirmation/plan.json').exists():return dict(status='NOT_EXECUTED',certification=False)
    main=load(root/'confirmation/plan.json');config=load(root/'config_snapshot.json');manifest=load(root/'manifest.json')
    profiles=[j['profile'] for j in main['jobs'] if j.get('r',0)>0]
    demand(plan_jobs.stable_hash(profiles)==main['frozen_profile_list_sha256'],'primary profile-list hash mismatch')
    started=epoch(manifest['stages']['confirmation']['started_at']);namespace=config['seed_contract']['confirmation_namespace']+'/confirmation'
    demand(all(j['attempts']==2000 and j['seed_namespace']==namespace for j in main['jobs']),'primary fixed heldout contract differs')
    supplement=root/'confirmation_supplement/combined_plan.json'
    if supplement.exists():
        decl=load(root/'confirmation_supplement_predeclaration.json');combined=load(supplement)
        demand(epoch(decl['declared_at'])<started,'supplement selection was not declared before heldout stage')
        primary_ids={j['job_id'] for j in main['jobs']};protected=[j for j in combined['jobs'] if j.get('r',0)>0]
        demand(len(protected)<=12,'combined confirmation exceeded12 producer profiles')
        extras=[j['profile'] for j in protected if j['job_id'] not in primary_ids]
        available=[p for p in decl['profiles_in_priority_order'] if p not in profiles]
        demand(extras==available[:len(extras)],'supplement is not a predeclared priority prefix')
        demand(all(j['attempts']==2000 and j['seed_namespace']==namespace for j in combined['jobs']),'supplement fixed heldout contract differs')
        for j in main['jobs']:
            demand(j in combined['jobs'],'combined metadata changed a primary frozen job')
        return dict(status='PASS',primary_producers=len(profiles),combined_producers=len(protected),predeclaration_at=decl['declared_at'],
                    original_confirmation_started_at=manifest['stages']['confirmation']['started_at'],extra_profiles=extras,
                    confidence='pointwise only; no simultaneous or unadjusted family-wide guarantee')
    return dict(status='PASS',primary_producers=len(profiles),fixed_attempts=2000,confidence='pointwise only')


def choose_gold_checks(catalog):
    chosen=[]
    def choose(predicate,label):
        options=sorted((c for c in catalog if predicate(c['job']['profile'])),key=lambda c:(c['stage']!='refinement',c['stage']!='pilot',c['job']['job_id']))
        if options:
            option=options[0]
            if not any(c['folder']==option['folder'] for c in chosen):chosen.append({**option,'reason':label})
    for architecture in ('full_product_segment','bitplane_segment','bitplane_external_productmerge'):
        choose(lambda p,a=architecture:p['architecture']==a and p['M']==p['N']==256 and p['input_family']=='synthetic_fullrange',architecture+'256²')
    for M,N in ((1024,1024),(4096,4096),(16384,4096),(4096,16384)):
        choose(lambda p,M=M,N=N:p['M']==M and p['N']==N and p['input_family']=='synthetic_fullrange',f'{M}x{N}')
    for family in ('synthetic_narrow_signed','zero_output','near_zero_output'):
        choose(lambda p,f=family:p['input_family']==f,family)
    return chosen[:10]


def audit_gold(catalog,root,out):
    import numpy as np
    selected=choose_gold_checks(catalog);demand(selected,'no actual completed records for independent gold checks')
    binary=out/'export_fixture';command=['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',str(HERE/'export_fixture.cpp'),'-o',str(binary)]
    compiler=subprocess.run(command,text=True,capture_output=True,timeout=180)
    (out/'exporter_build.log').write_text(compiler.stdout+compiler.stderr);compiler.check_returncode()
    results=[]
    for c in selected:
        p=c['job']['profile'];M,N=p['M'],p['N'];folder=Path(c['folder'])
        row=next(r for r in records(folder/'trials.jsonl.gz') if r['trial']==c['first_trial'])
        with tempfile.TemporaryDirectory(prefix='exp30_gold_input_only_') as tmp:
            prefix=Path(tmp)/'fixture';cmd=[str(binary),str(M),str(N),p['input_family'],str(row['seeds']['W']),str(row['seeds']['x']),str(prefix)]
            proc=subprocess.run(cmd,text=True,capture_output=True,timeout=60);proc.check_returncode();exported=json.loads(proc.stdout)
            demand(exported['fixture_W_hash']==row['fixture_W_hash'] and exported['fixture_x_hash']==row['fixture_x_hash'],
                   'input regeneration does not match actual archived W/x hashes; gold comparison forbidden')
            wp,xp=Path(str(prefix)+'.W.bin'),Path(str(prefix)+'.x.bin')
            demand(wp.stat().st_size==M*N and xp.stat().st_size==N,'raw input byte shape mismatch')
            W=np.fromfile(wp,dtype=np.int8).reshape(N,M).T;x=np.fromfile(xp,dtype=np.int8).astype(np.int64)
            demand(N*16384<2**31,'int64 independent gold bound not established')
            independent=np.zeros(M,dtype=np.int64)
            # At M16384 each INT64 block is <=32MiB; never cast the whole
            # 67-million-element source matrix to INT64.
            for start in range(0,N,256):independent+=W[:,start:start+256].astype(np.int64)@x[start:start+256]
            expected=independent.tolist()
            demand(all(values['gold']==expected for values in row['policies'].values()),'independent NumPy matrix product differs from archived gold')
            results.append(dict(status='PASS',stage=c['stage'],job_id=c['job']['job_id'],trial=row['trial'],reason=c['reason'],
                M=M,N=N,input_family=p['input_family'],W_seed=row['seeds']['W'],x_seed=row['seeds']['x'],
                actual_fixture_W_hash=row['fixture_W_hash'],actual_fixture_x_hash=row['fixture_x_hash'],
                raw_W_sha256=sha(wp),raw_x_sha256=sha(xp),independent_gold_sha256=hashlib.sha256(json.dumps(expected).encode()).hexdigest(),
                output_coordinates_checked=M,maximum_healthy_absolute_output_bound=N*16384,
                algorithm='NumPy int64 chunked matrix dot; 256-term/<=32MiB blocks; no producer/checksum/decoder reused'))
            del W,x,independent
    receipt=dict(status='PASS',exports=len(results),maximum_exports=10,checks=results,
        exporter_source_sha256=sha(HERE/'export_fixture.cpp'),exporter_binary_sha256=sha(binary),build_command=command,
        reproducibility='Regenerated definition-shared RNG/population inputs only; input hash match precedes independent matrix arithmetic; no new fault sampling',
        storage='Raw matrices existed only inside TemporaryDirectory and were deleted after hashes/evaluation')
    save(out/'independent_gold_checks.json',receipt)
    return receipt


def selftest():
    sample=dict(output=[101,-99],gold=[100,-100],error=[1,1],squared_error=2,squared_norm=20000,
                quality1=True,quality2=True,quality3=True,exact=False,returned=True,Einf=1,E2=.01)
    demand(exact_metrics(sample,2)[0]['1'],'inclusive exact1% threshold failed')
    z=dict(output=[0],gold=[0],error=[0],squared_error=0,squared_norm=0,quality1=True,quality2=True,quality3=True,exact=True,returned=True,Einf=0,E2=None)
    exact_metrics(z,1)
    for k,n in ((0,32),(32,32),(95,100),(1995,2000)):
        ci=independent_interval(k,n);demand(ci['lower95']<=k/n<=ci['upper95'],'independent interval does not cover estimate')
    demand(independent_interval(32,32)['lower_one_sided95']<.99,'32/32 falsely certifies99')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'records.gz'
        with gzip.open(path,'wt') as stream:stream.write(json.dumps(dict(trial=0))+'\n')
        demand(list(records(path))==[dict(trial=0)],'lossless gzip reader failed')
    # Full CSV/confidence/record plumbing with synthetic metadata in a temporary
    # directory. This does not run any simulator or claim physical samples.
    with tempfile.TemporaryDirectory(prefix='exp30_postaudit_metadata_') as tmp:
        root=Path(tmp);out=root/'audit';out.mkdir();(root/'pilot/jobs').mkdir(parents=True)
        config=load(CAMPAIGN/'config.json');config['stages']['pilot']['attempts_per_profile']=2
        p=dict(architecture='bitplane_segment',M=4,N=16,g=1,code='DEC',L=4,p=0.,layout='uniform_width',input_family='synthetic_fullrange')
        plan=plan_jobs.make_plan(config,'pilot',[p]);save(root/'pilot/plan.json',plan)
        front=[];confidence=[];written=[]
        for job in plan['jobs']:
            folder=root/'pilot/jobs'/job['job_id'];folder.mkdir();rows=[]
            for trial in range(2):
                values=dict(output=[100]*4,gold=[100]*4,error=[0]*4,squared_error=0,squared_norm=40000,
                            quality1=True,quality2=True,quality3=True,exact=True,returned=True,Einf=0,E2=0.)
                rows.append(dict(trial=trial,seeds=expected_seeds(job['seed_namespace'],job['profile'],trial),
                    counters=dict(faults=0,data_faults=0,checksum_faults=0),costs=dict(MAJ=1),
                    policies={label:dict(values) for label in job['policy_labels']}))
            with gzip.open(folder/'trials.jsonl.gz','wt') as stream:
                for row in rows:stream.write(json.dumps(row)+'\n')
            written.append((folder,rows))
            save(folder/'result.json',dict(status='DONE',completed_attempts=2,counts=dict(faults=0,data_faults=0,checksum_faults=0)))
            for label in job['policy_labels']:
                ci=independent_interval(2,2)
                front.append(dict(stage='pilot',job_id=job['job_id'],policy=label,complete_attempts=2,declared_attempts=2,
                    successful_1pct=2,successful_2pct=2,successful_3pct=2,estimate_1pct=1.,
                    lower95=ci['lower95'],upper95=ci['upper95'],lower_one_sided95=ci['lower_one_sided95'],
                    target_99='DISCOVERY_ESTIMATED_PASS',target_95='DISCOVERY_ESTIMATED_PASS',target_90='DISCOVERY_ESTIMATED_PASS'))
                confidence.append(dict(stage='pilot',job_id=job['job_id'],policy=label,
                    intervals={str(k):ci for k in (1,2,3)},confirmation_eligible=False,multiplicity='pointwise only'))
        with (root/'frontier.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(front[0]));writer.writeheader();writer.writerows(front)
        save(root/'confidence.json',dict(intervals=confidence))
        catalog,totals,warnings=audit_records(root,out)
        refinement=audit_refinement_union(root);save(out/'refinement_union_contract_audit.json',refinement)
        demand(totals['unique_whole_attempts']==4 and totals['policy_outputs']==8 and not warnings,'metadata plumbing totals differ')
        folder,rows=written[0];rows[0]['policies'][next(iter(rows[0]['policies']))]['quality1']=False
        with gzip.open(folder/'trials.jsonl.gz','wt') as stream:
            for row in rows:stream.write(json.dumps(row)+'\n')
        try:audit_records(root,out)
        except ValueError:pass
        else:raise AssertionError('postrun audit accepted corrupted numerical success label')
    with tempfile.TemporaryDirectory(prefix='exp30_postaudit_union_') as tmp:
        root=Path(tmp);(root/'refinement').mkdir();(root/'refinement_extra_points').mkdir()
        cfg=load(CAMPAIGN/'config.json')
        old=[]
        for g in (1,2,4):
            for code in ('DEC','TEC'):
                for length in (1,2,4,8,16):
                    for family in ('synthetic_fullrange','synthetic_narrow_signed'):
                        old.append(dict(architecture='full_product_segment',M=256,N=256,g=g,code=code,L=length,
                                        p=9.2e-5,layout='uniform_width',input_family=family))
        old=old[:46];original=plan_jobs.make_plan(cfg,'refinement',old)
        save(root/'refinement/plan.json',original);save(root/'config_snapshot.json',cfg)
        extras=[dict(architecture='bitplane_segment',M=256,N=256,g=1,code='TEC',L=L,p=9.2e-5,
                     layout='uniform_width',input_family='synthetic_fullrange') for L in (6,8)]
        combined=plan_jobs.make_plan(cfg,'refinement',old+extras);save(root/'refinement_extra_points/combined_plan.json',combined)
        declaration=dict(profiles=extras,attempts_per_profile=64,original_protected_profile_count=46,
            combined_protected_profile_count=48,original_plan_sha256=sha(root/'refinement/plan.json'),
            seed_namespace=cfg['seed_contract']['discovery_namespace']+'/refinement',
            declared_at=datetime.fromtimestamp(time.time()-10).astimezone().isoformat())
        save(root/'refinement_extra_points_predeclaration.json',declaration)
        save(root/'manifest.json',dict(refinement_combined_plan='refinement_extra_points/combined_plan.json',
            stages=dict(confirmation=dict(started_at=stamp()))))
        demand(audit_refinement_union(root)['combined_producers']==48,'valid refinement union rejected')
        changed=json.loads(json.dumps(combined));changed['jobs'][0]['attempts']=63
        save(root/'refinement_extra_points/combined_plan.json',changed)
        try:audit_refinement_union(root)
        except ValueError:pass
        else:raise AssertionError('changed refinement sample size accepted')
        save(root/'refinement_extra_points/combined_plan.json',combined)
        with (root/'refinement/plan.json').open('a') as stream:stream.write('\n')
        try:audit_refinement_union(root)
        except ValueError:pass
        else:raise AssertionError('changed original immutable plan bytes accepted')
    print(json.dumps(dict(status='PASS',scope='metadata and exact metric/CI unit tests only; no exporter compile or simulation')))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--selftest',action='store_true')
    args=parser.parse_args()
    if args.selftest:selftest();return
    if args.run is None:parser.error('--run is required')
    root=args.run.resolve();ensure_stopped(root)
    out=args.output or root/('postrun_audit_'+datetime.now().astimezone().strftime('%Y%m%dT%H%M%S_%f%z'))
    out.mkdir(parents=True,exist_ok=False)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    # Driver and its sole compiler/export child each <=768MiB AS => <2GiB aggregate.
    resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('postrun audit600s wall cap')))
    signal.alarm(600);started=time.monotonic()
    receipt=dict(status='RUNNING',started_at=stamp(),pid=os.getpid(),new_fault_attempts=0,workers=1,
                 audit_source_sha256=sha(__file__),exporter_source_sha256=sha(HERE/'export_fixture.cpp'),
                 frontier_sha256=sha(root/'frontier.csv'),confidence_sha256=sha(root/'confidence.json'),
                 combined_confirmation_plan_sha256=sha(root/'confirmation_supplement/combined_plan.json') if(root/'confirmation_supplement/combined_plan.json').exists() else None)
    save(out/'audit_receipt.json',receipt)
    try:
        sources=audit_sources(root);save(out/'frozen_input_hash_checks.json',sources)
        catalog,totals,warnings=audit_records(root,out)
        confirmation=audit_confirmation(root);save(out/'confirmation_contract_audit.json',confirmation)
        gold=audit_gold(catalog,root,out)
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        demand(rss<2*1024**2,'aggregate conservative peak RSS exceeded2GiB')
        receipt.update(status='PASS_WITH_DIAGNOSTIC_WARNINGS' if warnings else 'PASS',finished_at=stamp(),
                       totals=totals,gold_exports=gold['exports'],diagnostic_warning_count=len(warnings),
                       wall_seconds=time.monotonic()-started,conservative_sum_peak_RSS_KiB=rss)
    except BaseException as error:
        (out/'failure.txt').write_text(traceback.format_exc());receipt.update(status='FAIL',finished_at=stamp(),
            error=type(error).__name__+': '+str(error),wall_seconds=time.monotonic()-started)
    finally:
        signal.alarm(0);save(out/'audit_receipt.json',receipt)
    print(json.dumps(dict(output=str(out),**receipt)))
    if receipt['status']=='FAIL':raise SystemExit(1)


if __name__=='__main__':main()
