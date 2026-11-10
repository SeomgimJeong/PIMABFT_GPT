#!/usr/bin/env python3
"""One explicitly requested g8 -> mixed campaign handoff, using Linux pidfd.

No polling loop, cron entry, automatic retry, resume, or git publication.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time
import traceback
from campaign import HERE,REPO,now,sha,load,atomic,check_sources,sources


def start_tick(pid):
    text=Path(f'/proc/{pid}/stat').read_text()
    return text[text.rfind(')')+2:].split()[19]


def wait_for_exit(pid,tick):
    try:
        fd=os.pidfd_open(pid)
    except ProcessLookupError:
        return 'already_exited'
    try:
        try:actual=start_tick(pid)
        except FileNotFoundError:return 'exited_during_identity_check'
        if actual!=str(tick):raise RuntimeError('PID reused; refusing to wait on another process')
        poll=select.poll();poll.register(fd,select.POLLIN)
        poll.poll()  # Kernel notification; zero periodic status polling.
        return 'pidfd_exit_notification'
    finally:os.close(fd)


def predecessor_receipt(run):
    run=Path(run);completion=load(run/'completion.json');report=load(run/'final_report_receipt.json');extra=load(run/'report/EXTRA_REPORT_RECEIPT.json')
    assert (run/'DONE').is_file(),'g8 lacks DONE marker'
    assert completion['status']=='DONE' and completion['completed_trials']==completion['expected_trials']==60000,'g8 incomplete/failed'
    assert report['status']=='DONE' and not report['errors'] and report['completed_trials']==report['expected_trials']==60000,'g8 final report failed'
    assert extra['status']=='PASS' and extra['full_g4_M0_parity_trials']==60000,'g8 final independent parity failed'
    check_sources(load(run/'source_hashes.json'))
    names=('completion.json','final_report_receipt.json','report/EXTRA_REPORT_RECEIPT.json','source_hashes.json','DONE')
    return dict(status='PASS',run=str(run),verified_at=now(),files={name:sha(run/name) for name in names})


def validate_plan(plan):
    assert plan['schema']=='one_shot_pum_after_g8_v1'
    assert plan['next_command']==[sys.executable,'-B',str(HERE/'campaign.py'),'full']
    check_sources(plan['next_source_hashes'])
    for path,digest in plan['build_artifacts'].items():assert sha(path)==digest,'prepared build changed '+path
    assert plan['automatic_retry'] is False and plan['git_publication'] is False


def watch(plan_path):
    plan=load(plan_path);state_path=HERE/'queue_state.json'
    with (HERE/'build/queue.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        claim=Path(plan_path).parent/'FOLLOWUP_CLAIMED.json'
        if claim.exists():
            print('QUEUE_ALREADY_CONSUMED '+str(claim),flush=True);return 1
        state=dict(status='VALIDATING_QUEUE',pid=os.getpid(),pid_start_tick=start_tick(os.getpid()),plan=str(plan_path),plan_sha256=sha(plan_path),updated_at=now())
        atomic(state_path,state)
        try:
            validate_plan(plan)
            state.update(status='WAITING_G8',predecessor_run=plan['predecessor_run'],predecessor_pid=plan['predecessor_pid'],updated_at=now())
            atomic(state_path,state);print('WAITING_G8 '+plan['predecessor_run'],flush=True)
            notification=wait_for_exit(plan['predecessor_pid'],plan['predecessor_start_tick'])
            receipt=predecessor_receipt(plan['predecessor_run']);validate_plan(plan)
            directory=Path(plan_path).parent;atomic(directory/'predecessor_completion_verified.json',receipt)
            fd=os.open(claim,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o644)
            with os.fdopen(fd,'w') as f:json.dump(dict(claimed_at=now(),queue_pid=os.getpid(),plan_sha256=sha(plan_path)),f)
            with (directory/'next_campaign.log').open('a') as log:
                child=subprocess.Popen(plan['next_command'],cwd=HERE,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                state.update(status='FOLLOWUP_STARTED',campaign_pid=child.pid,campaign_start_tick=start_tick(child.pid),notification=notification,started_at=now(),log=str(directory/'next_campaign.log'))
                atomic(state_path,state);print('FOLLOWUP_STARTED '+str(child.pid),flush=True)
                rc=child.wait()  # Wait for this single child only; no retries.
            latest=load(HERE/'latest.json');completion=load(Path(latest['run'])/'completion.json')
            if rc or completion['status']!='DONE' or completion['completed_trials']!=completion['expected_trials'] or completion['expected_trials']!=40000:raise RuntimeError(f'followup failed rc={rc}; inspect {latest["run"]}')
            state.update(status='FOLLOWUP_DONE',run=latest['run'],returncode=rc,finished_at=now());atomic(state_path,state)
            return 0
        except BaseException as error:
            state.update(status='STOPPED_WITH_REASON',error=repr(error),finished_at=now());atomic(state_path,state)
            (Path(plan_path).parent/'queue_failure.txt').write_text(traceback.format_exc());print('QUEUE_STOPPED '+repr(error),flush=True);return 1


def install():
    from src import backend
    state=load(HERE/'queue_state.json') if (HERE/'queue_state.json').exists() else {}
    if state.get('status')=='FOLLOWUP_DONE':raise RuntimeError('this one-shot handoff has already completed; use run.sh full for a deliberate new campaign')
    if state.get('status') in ('WAITING_G8','FOLLOWUP_STARTED'):
        try:
            if start_tick(state['pid'])==state['pid_start_tick']:raise RuntimeError('the requested one-shot handoff is already active')
        except FileNotFoundError:pass
    build=backend.prepare();gate=load(HERE/'build/gates/mixed/mixed_qualification.json')
    assert gate['status']=='PASS' and gate['binary_sha256']==build['binary_sha256'] and gate['validator_sha256']==sha(HERE/'mixed_validation.py'),'mixed fault propagation gate must pass before queue install'
    qualified=load(HERE/'build/gates/qualification/qualification.json')
    assert qualified['status']=='PASS' and qualified['binary_sha256']==build['binary_sha256'] and qualified['validator_source_sha256']==sha(HERE/'validate_campaign.py'),'canonical/decoder qualification must pass before queue install'
    assert load(HERE/'build/gates/mixed_reports/qualification.json')['status']=='PASS','mixed report controls must pass before queue install'
    prior=HERE.parent/'2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4';root=Path(load(prior/'latest.json')['run']);manifest=load(root/'manifest.json')
    assert manifest['status'] in ('RUNNING','BENCHMARK','DONE'),'g8 is not an eligible predecessor'
    pid=manifest['pid'];tick=manifest['pid_start_tick']
    try:assert start_tick(pid)==tick,'g8 PID identity changed'
    except FileNotFoundError:predecessor_receipt(root)
    launch=HERE/'launches'/('after_g8_'+time.strftime('%Y%m%dT%H%M%S'));launch.mkdir(parents=True)
    plan=dict(schema='one_shot_pum_after_g8_v1',created_at=now(),predecessor_run=str(root),predecessor_pid=pid,predecessor_start_tick=tick,
              next_command=[sys.executable,'-B',str(HERE/'campaign.py'),'full'],next_source_hashes=sources(build),
              build_artifacts={build['binary']:build['binary_sha256'],build['code_table']:build['solver_sha256']},
              automatic_retry=False,git_publication=False,overall_time_limit=None,stage_time_limit=None,max_single_thread_workers=63,
              CPU_policy='preserve active gem5 CPU affinities; reserve one logical CPU; full controller chooses remaining cores',
              request_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip())
    plan_path=launch/'plan.json';atomic(plan_path,plan)
    with (launch/'queue.log').open('w') as log:
        child=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'watch','--plan',str(plan_path)],cwd=HERE,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    receipt=dict(status='LAUNCHED',pid=child.pid,pid_start_tick=start_tick(child.pid),plan=str(plan_path),log=str(launch/'queue.log'),created_at=now())
    atomic(HERE/'queue_launch.json',receipt);print(json.dumps(receipt,indent=2))


def self_test():
    global HERE
    real_here=HERE
    with tempfile.TemporaryDirectory(prefix='pum-queue-test-') as directory:
        p=Path(directory)
        child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(.2)'])
        tick=start_tick(child.pid);assert wait_for_exit(child.pid,tick)=='pidfd_exit_notification';assert child.wait()==0
        atomic(p/'completion.json',dict(status='DONE',completed_trials=60000,expected_trials=60000))
        atomic(p/'final_report_receipt.json',dict(status='DONE',errors=[],completed_trials=60000,expected_trials=60000))
        atomic(p/'report/EXTRA_REPORT_RECEIPT.json',dict(status='PASS',full_g4_M0_parity_trials=60000));atomic(p/'source_hashes.json',{})
        rejected=False
        try:predecessor_receipt(p)
        except AssertionError:rejected=True
        assert rejected,'missing DONE must block'
        (p/'DONE').write_text('test\n');assert predecessor_receipt(p)['status']=='PASS'
        atomic(p/'final_report_receipt.json',dict(status='DONE',errors=['injected failure'],completed_trials=60000,expected_trials=60000))
        try:predecessor_receipt(p)
        except AssertionError:pass
        else:raise AssertionError('failed report must block')
        # Exercise the full completion -> launch -> wait path with a tiny dummy
        # child. No simulator, backend, actual input, or research trial runs.
        atomic(p/'final_report_receipt.json',dict(status='DONE',errors=[],completed_trials=60000,expected_trials=60000))
        fake=p/'next';(fake/'build').mkdir(parents=True);(fake/'launch').mkdir()
        script=fake/'campaign.py'
        script.write_text("import json\nfrom pathlib import Path\np=Path(__file__).parent\nr=p/'output';r.mkdir()\n(p/'launch_count').write_text('1')\n(r/'completion.json').write_text(json.dumps(dict(status='DONE',completed_trials=40000,expected_trials=40000)))\n(p/'latest.json').write_text(json.dumps(dict(run=str(r))))\n")
        child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(.3)']);tick=start_tick(child.pid)
        plan=dict(schema='one_shot_pum_after_g8_v1',predecessor_run=str(p),predecessor_pid=child.pid,predecessor_start_tick=tick,
                  next_command=[sys.executable,'-B',str(script),'full'],next_source_hashes={},build_artifacts={str(script):sha(script)},automatic_retry=False,git_publication=False)
        plan_path=fake/'launch/plan.json';atomic(plan_path,plan)
        try:
            HERE=fake
            assert watch(plan_path)==0
            assert load(fake/'queue_state.json')['status']=='FOLLOWUP_DONE'
            assert watch(plan_path)==1 and (fake/'launch_count').read_text()=='1','one-shot plan must not launch twice'
        finally:HERE=real_here;child.wait()
    receipt=dict(status='PASS',pidfd_completion_signal=True,missing_DONE_blocks=True,failed_audit_blocks=True,full_handoff_with_dummy_child=True,consumed_plan_cannot_launch_twice=True,actual_campaigns_launched=0)
    atomic(HERE/'build/queue_self_test.json',receipt);print(json.dumps(receipt))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('mode',choices=['install','watch','status','self-test']);parser.add_argument('--plan',type=Path);args=parser.parse_args()
    if args.mode=='install':install()
    elif args.mode=='watch':raise SystemExit(watch(args.plan.resolve()))
    elif args.mode=='self-test':self_test()
    else:print(json.dumps(load(HERE/'queue_state.json'),indent=2))
