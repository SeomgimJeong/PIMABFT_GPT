"""Reconcile already-completed bounded work after EVERY producer has exited.

No simulation, seed, fixed sample size, deadline, original plan or raw trial is
changed. Original PARTIAL/cap observations remain immutable historical evidence.
External worker ledgers are added exactly once, including across supplement runs.
"""
from collections import Counter
from datetime import datetime
import argparse
import copy
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'src'))
import plan_jobs
import run_campaign as primary
import backend
from refinement_extra_points import combined_plans,expected_input
from refinement_parallel_completion import proc_snapshot,timestamp

ACTORS={'run_campaign.py','confirmation_supplement.py','refinement_parallel_completion.py',
        'refinement_extra_points.py','reconcile_completion.py'}


def load(path):return json.loads(Path(path).read_text())
def save(path,value):primary.save(path,value)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def now():return datetime.now().astimezone().isoformat()


def stopped(root):
    root=Path(root).resolve();original_pid=load(root/'pid.json')['pid'];live=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
        try:args=[x.decode(errors='replace') for x in (entry/'cmdline').read_bytes().split(b'\0') if x]
        except OSError:continue
        actor=any(Path(a).name in ACTORS for a in args)
        belongs=int(entry.name)==original_pid or any(str(root) in a for a in args)
        if actor and belongs:live.append(dict(pid=int(entry.name),args=args))
    _,native=proc_snapshot(root)
    if live or native:raise RuntimeError('Producer/controller/native still live; no reconciliation writes: '+json.dumps(live+native))
    current=load(root/'manifest.json')
    if current.get('active_worker_seconds',0):raise RuntimeError('Primary worker ledger remains active')
    if any(s.get('status')=='RUNNING' for s in current.get('stages',{}).values()):raise RuntimeError('Original stage remains RUNNING')
    return dict(status='PASS',checked_at=now(),live_controllers=0,live_native_processes=0,signals_sent=0)


def ledger_components(root):
    helper_path=Path(root)/'refinement_parallel_completion/manifest.json'
    mini_path=Path(root)/'refinement_extra_points/manifest.json'
    helper=load(helper_path);mini=load(mini_path)
    if helper.get('status')!='FIXED_SAMPLE_UNION_COMPLETE' or helper.get('pending') or helper.get('active_helper_worker_seconds'):
        raise ValueError('Fragment helper has not completed its original fixed union')
    for job in helper['jobs'].values():
        if job['union_complete_trial_ids']!=list(range(64)):raise ValueError('Helper union is not exactly original64 IDs')
    if mini.get('status')!='DONE' or mini.get('active_worker_seconds'):
        raise ValueError('The predeclared two-point stage is not fully closed')
    deadline=timestamp(load(Path(root)/'manifest.json')['stages']['refinement']['started_at'])+7200
    if timestamp(helper['updated_at'])>deadline or timestamp(mini['updated_at'])>deadline:
        raise ValueError('Additional unique trials completed beyond original Stage2 deadline')
    return dict(refinement_parallel_completion=dict(worker_seconds=helper['completed_helper_worker_seconds'],
        source=str(helper_path.relative_to(root)),source_sha256=sha(helper_path)),
        refinement_extra_points=dict(worker_seconds=mini['completed_worker_seconds'],
        source=str(mini_path.relative_to(root)),source_sha256=sha(mini_path)))


def apply_ledgers(manifest,components):
    result=copy.deepcopy(manifest)
    applied=result.setdefault('external_execution_ledgers',{})
    newly_added=0.
    for key,value in components.items():
        if key in applied:
            if any(applied[key].get(k)!=value[k] for k in ('worker_seconds','source','source_sha256')):
                raise ValueError('Previously applied external ledger changed; no automatic double addition')
        else:
            amount=float(value['worker_seconds'])
            if amount<0:raise ValueError('Negative worker time')
            applied[key]={**value,'applied_once':True}
            newly_added+=amount
    result['consumed_worker_seconds']=float(result.get('consumed_worker_seconds',0))+newly_added
    result['active_worker_seconds']=0
    if result['consumed_worker_seconds']>32*3600:raise ValueError('Combined original32-worker-hour cap exceeded')
    return result,newly_added


def verify_build(value,build):
    for key in ('binary_sha256','solver_sha256','source_sha256','backend_sha256'):
        if value.get(key)!=build[key]:raise ValueError('Job frozen implementation differs: '+key)


def validate_refinement(root):
    root=Path(root);config=load(root/'config_snapshot.json');oldplan=load(root/'refinement/plan.json')
    declaration=load(root/'refinement_extra_points_predeclaration.json')
    if sha(root/'refinement/plan.json')!=declaration['original_plan_sha256']:raise ValueError('Original refinement plan changed')
    combined,extras=combined_plans(config,oldplan,declaration)
    stored=load(root/'refinement_extra_points/combined_plan.json')
    if stored!=combined:raise ValueError('Combined plan does not match the exact original46 plus declared2 profiles')
    if len(combined['jobs'])!=75 or combined['protected_profile_count']!=48 or combined['physical_attempt_budget']!=4800:
        raise ValueError('Expected combined75 jobs /4800 unique fixed attempts')
    reconciliation=load(root/'refinement_parallel_completion/reconciliation_receipt.json')
    if reconciliation['status']!='CONSOLIDATED':raise ValueError('Run refinement_parallel_completion.py --consolidate-only first, after primary exit')
    frozen=load(root/'source_hashes.json');build=load(root/'build_receipt.json')
    for path in (HERE/'src/kernel.cpp',HERE/'src/backend.py',HERE/'run_campaign.py',HERE/'plan_jobs.py'):
        if frozen.get(str(path.relative_to(REPO)))!=sha(path):raise ValueError('Frozen source changed')
    if sha(build['binary'])!=build['binary_sha256'] or sha(build['solver_file'])!=build['solver_sha256']:
        raise ValueError('Frozen binary/solver changed')
    if load(root/'independent_validation.json')['status']!='PASS':raise ValueError('Independent gate not PASS')
    receipts=[];physical_extra_duplicates=0;original_incomplete_upper_bound=0
    for job in combined['jobs']:
        folder=root/'refinement/jobs'/job['job_id'];savedjob=load(folder/'job.json');result=load(folder/'result.json')
        for key in ('job_id','profile','t','r','attempts','seed_namespace'):
            if savedjob.get(key)!=job.get(key):raise ValueError('Saved original job differs from combined plan: '+job['job_id']+' '+key)
        if result.get('status')!='DONE' or result.get('completed_attempts')!=64 or result.get('infrastructure_returncode',0)!=0:
            raise ValueError('Not a fully completed64-trial job: '+job['job_id'])
        if result.get('profile')!=job['profile'] or result.get('seed_namespace')!=job['seed_namespace']:
            raise ValueError('Result profile/namespace mismatch')
        header_hash=hashlib.sha256(expected_input(job).encode()).hexdigest()
        if sha(folder/'kernel_input.txt')!=header_hash:raise ValueError('Kernel header/fixture/fault seed mismatch')
        if 'build' in result:verify_build(result['build'],build)
        elif not(folder/'parallel_completion_receipt.json').exists():raise ValueError('Missing original build provenance')
        if (folder/'parallel_completion_receipt.json').exists():
            receipt=load(folder/'parallel_completion_receipt.json')
            if receipt['unique_trial_ids']!=list(range(64)):raise ValueError('Reconciled coverage differs')
            for name,digest in receipt['original_file_hashes'].items():
                if sha(folder/'pre_parallel_completion_original'/name)!=digest:raise ValueError('Immutable original evidence changed')
            for path in result.get('parallel_completion',{}).get('fragment_paths',[]):
                p=Path(path);fragment=load(p.parent/'result.json');verify_build(fragment['build'],build)
            physical_extra_duplicates+=len(receipt['duplicate_validations'])
            original_incomplete_upper_bound+=receipt.get('physical_incomplete_original_attempts_upper_bound',0)
        counters={label:Counter() for label in job['policy_labels']};observed=[]
        with gzip.open(folder/'metrics.jsonl.gz','rt') as stream:
            for line in stream:
                row=json.loads(line);trial=row['trial'];observed.append(trial)
                if row['seeds']!=backend._seeds(job['seed_namespace'],job['profile'],trial):raise ValueError('Actual trial seed identity mismatch')
                if set(row['policies'])!=set(job['policy_labels']):raise ValueError('Actual policy set changed')
                for label,value in row['policies'].items():
                    square=value['squared_error'];norm=value['squared_norm']
                    flags=[10000*square<=norm,2500*square<=norm,10000*square<=9*norm] if norm else [square==0]*3
                    if flags!=[value['quality1'],value['quality2'],value['quality3']] or value['returned'] is not True:
                        raise ValueError('Completed whole-output quality identity mismatch')
                    counters[label].update(attempts=1,returned=1,success1=int(flags[0]),success2=int(flags[1]),success3=int(flags[2]),exact=int(square==0))
                if row['costs']!=result['costs']:raise ValueError('Producer cost mismatch across actual records')
        if observed!=list(range(64)):raise ValueError('Duplicate/missing/noncanonical unique trial IDs')
        for label,counts in counters.items():
            for key,value in counts.items():
                if result['policies'][label].get(key)!=value:raise ValueError('Job summary differs from actual fixed records')
        receipts.append(dict(job_id=job['job_id'],attempts=64,policies=job['policy_labels'],
            profile_sha256=plan_jobs.stable_hash(job['profile']),header_sha256=header_hash,
            result_sha256=sha(folder/'result.json'),metrics_sha256=sha(folder/'metrics.jsonl.gz'),
            dense_vectors_sha256=sha(folder/'trials.jsonl.gz')))
    return dict(status='PASS',jobs=75,protected_profiles=48,raw_profiles=27,unique_physical_attempts=4800,
        policy_output_records=sum(len(j['policy_labels'])*64 for j in combined['jobs']),job_checks=receipts,
        original_plan_sha256=declaration['original_plan_sha256'],combined_plan_sha256=plan_jobs.stable_hash(combined),
        duplicate_completed_replays=physical_extra_duplicates,
        completed_native_records_including_replays=4800+physical_extra_duplicates,
        original_incomplete_native_attempts_upper_bound=original_incomplete_upper_bound,
        denominator_notice='Only original unique trialIDs0..63 per job enter scientific denominators. Duplicate deterministic replays and incomplete native attempts are resource evidence, never extra independent samples or algorithmic DUE.')


def completion_status(manifest):
    accepted={'DONE','DONE_BOUNDED','DONE_RECONCILED','DONE_PRESPECIFIED_SUPPLEMENT'}
    return 'DONE_BOUNDED' if all(stage.get('status') in accepted and not stage.get('remaining_jobs',0)
        for stage in manifest.get('stages',{}).values()) else 'PARTIAL'


def immutable_copy(source,target):
    target=Path(target)
    if target.exists():return
    target.parent.mkdir(parents=True,exist_ok=True)
    with Path(source).open('rb') as original,target.open('xb') as copyfile:shutil.copyfileobj(original,copyfile)
    target.chmod(0o444)


def reconcile(root,dry_run=False):
    root=Path(root).resolve();started=time.monotonic();guard=stopped(root)
    current=load(root/'manifest.json')
    if current.get('source_changes_during_execution'):raise ValueError('Original runner reported source changes; cannot upgrade completion')
    validation=validate_refinement(root);components=ledger_components(root)
    updated,addition=apply_ledgers(current,components)
    original_refinement=copy.deepcopy(current['stages']['refinement'])
    updated['stages']['refinement'].update(status='DONE_RECONCILED',planned_jobs=75,planned_attempts=4800,
        completed_jobs=75,completed_attempts=4800,remaining_jobs=0,
        primary_scheduler_stop_reason=original_refinement.get('primary_scheduler_stop_reason',original_refinement.get('stop_reason')),
        stop_reason=None,reconciled_at=now(),combined_plan='refinement_extra_points/combined_plan.json',
        completion_scope='Exact predeclared unique trial coverage completed under originalStage2deadline; primarycap observation preserved in immutablebackup')
    updated['status']=completion_status(updated)
    updated['completion_reconciliation']='DONE_RECONCILED'
    updated['original_primary_manifest_backup']='completion_reconciliation/original_primary_manifest.json'
    updated['original_primary_stage_cap_history']='completion_reconciliation/original_refinement_remaining_jobs.json'
    updated['refinement_combined_plan']='refinement_extra_points/combined_plan.json'
    updated['reconciled_at']=now()
    updated['physical_execution_accounting']=dict(refinement_unique_attempts=4800,
        duplicate_completed_replays=validation['duplicate_completed_replays'],
        original_incomplete_native_attempts_upper_bound=validation['original_incomplete_native_attempts_upper_bound'],
        statement=validation['denominator_notice'])
    summary=dict(status=updated['status'],refinement_status='DONE_RECONCILED',quiescence=guard,
        original_manifest_status=current['status'],new_external_worker_seconds_added=addition,
        resulting_consumed_worker_seconds=updated['consumed_worker_seconds'],external_components=components,
        unique_refinement_jobs=75,unique_refinement_attempts=4800,dry_run=dry_run)
    if dry_run:print(json.dumps(summary,indent=2));return summary
    directory=root/'completion_reconciliation';directory.mkdir(exist_ok=True)
    immutable_copy(root/'manifest.json',directory/'original_primary_manifest.json')
    immutable_copy(root/'refinement/remaining_jobs.json',directory/'original_refinement_remaining_jobs.json')
    save(directory/'refinement_validation.json',validation)
    save(root/'refinement/remaining_jobs.json',[])
    save(root/'manifest.json',updated)
    history=directory/'history.jsonl'
    entry={**summary,'reconciled_at':now(),'source_sha256':sha(__file__),
        'original_primary_manifest_sha256':sha(directory/'original_primary_manifest.json'),
        'original_refinement_remaining_jobs_sha256':sha(directory/'original_refinement_remaining_jobs.json'),
        'current_manifest_sha256':sha(root/'manifest.json'),'metadata_only_wall_seconds':time.monotonic()-started,
        'raw_trials_modified':False,'native_attempts_executed':0,'external_ledgers_exactly_once':True}
    with history.open('a') as stream:stream.write(json.dumps(entry,separators=(',',':'))+'\n')
    save(directory/'receipt.json',entry)
    print(json.dumps(summary,indent=2));return summary


def selftest():
    initial=dict(status='PARTIAL',consumed_worker_seconds=100.,active_worker_seconds=0,
        stages=dict(safety=dict(status='DONE',remaining_jobs=0),refinement=dict(status='PARTIAL',remaining_jobs=2),
                    confirmation=dict(status='DONE',remaining_jobs=0)))
    parts=dict(helper=dict(worker_seconds=8.,source='helper.json',source_sha256='aaa'),
               mini=dict(worker_seconds=2.,source='mini.json',source_sha256='bbb'))
    first,added=apply_ledgers(initial,parts);assert added==10 and first['consumed_worker_seconds']==110
    second,added=apply_ledgers(first,parts);assert added==0 and second['consumed_worker_seconds']==110
    second['consumed_worker_seconds']+=5;third,added=apply_ledgers(second,parts)
    assert added==0 and third['consumed_worker_seconds']==115
    changed=copy.deepcopy(parts);changed['helper']['worker_seconds']=9
    try:apply_ledgers(third,changed);raise AssertionError('Changed ledger accepted')
    except ValueError:pass
    assert completion_status(initial)=='PARTIAL'
    closed=copy.deepcopy(initial);closed['stages']['refinement'].update(status='DONE_RECONCILED',remaining_jobs=0)
    assert completion_status(closed)=='DONE_BOUNDED'
    with tempfile.TemporaryDirectory() as temp:
        source=Path(temp)/'original';target=Path(temp)/'backup';source.write_text('PARTIAL cap observation\n')
        immutable_copy(source,target);before=sha(target);source.write_text('newcurrent\n');immutable_copy(source,target)
        assert sha(target)==before and target.stat().st_mode&0o777==0o444
    print(json.dumps(dict(status='PASS',tests=['external worker components added once','post-supplement rerun does not double-add',
        'ledger mutation refused','PARTIAL remains unless every instantiated stage complete','DONE_RECONCILED compatible rootDONE_BOUNDED',
        'original cap snapshot immutable/nooverwrite'],native_attempts=0)))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path)
    parser.add_argument('--dry-run',action='store_true');parser.add_argument('--selftest',action='store_true');args=parser.parse_args()
    if args.selftest:selftest();return
    if args.run is None:parser.error('--run is required')
    # Refuse live writers before even creating a reconciliation lockfile.
    stopped(args.run)
    if args.dry_run:reconcile(args.run,True);return
    with (args.run/'.reconcile_completion.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        reconcile(args.run)


if __name__=='__main__':main()
