"""One user-authorized SEC successor, started after the validated DEC run exits."""
from __future__ import annotations
import argparse
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PREDECESSOR_ID = 'EXP-20261102-02'

def load(path):
    return json.loads(Path(path).read_text())

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024**2),b''):h.update(block)
    return h.hexdigest()

def alive(pid, tick):
    try:
        fields=(Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()
        return int(fields[19])==tick and fields[0]!='Z'
    except (OSError,ValueError,IndexError):return False

def gate(root):
    """Read-only terminal gate; numeric-quality failures still allow succession."""
    root=Path(root)
    try:
        m=load(root/'manifest.json')
        if m['experiment_id']!=PREDECESSOR_ID:
            return dict(status='FAILED',reason='wrong predecessor experiment ID')
        active=alive(m['controller_pid'],m['controller_start_tick'])
        if not (root/'completion.json').exists():
            return dict(status='WAITING' if active else 'FAILED',
                reason='predecessor still executing' if active else 'predecessor exited without terminal receipt',
                pid=m['controller_pid'],start_tick=m['controller_start_tick'])
        complete=load(root/'completion.json')
        if complete.get('status')!='DONE' or m.get('status')!='DONE':
            return dict(status='FAILED',reason='predecessor terminal status is not DONE',
                        predecessor_status=complete.get('status'))
        if active:
            return dict(status='WAITING',reason='predecessor finalizing and releasing shared lock',
                        pid=m['controller_pid'],start_tick=m['controller_start_tick'])
        assert (root/'DONE').exists() and not (root/'FAILED').exists(), 'terminal markers inconsistent'
        assert complete['new_confirmation_attempts']==24000, 'DEC confirmation count differs'
        assert not m.get('source_changes_during_execution'), 'DEC source changes detected'
        summary=load(root/'summary_receipt.json')
        assert summary['status']=='PASS' and summary['campaign_status']=='DONE'
        assert summary['configurations']==12 and len(summary['coverage'])==12
        assert summary['planned_confirmation_attempts']==24000
        expected={(g,L) for g in (2,4,8) for L in (1,2,4,8)}
        assert {(v['g'],v['L']) for v in summary['coverage']}==expected, 'DEC grid coverage differs'
        assert all(v['completed_confirmation_n']==v['planned_confirmation_n']==2000
                   and v['audit_status']=='PASS' for v in summary['coverage']), 'DEC coverage/audit incomplete'
        assert load(root/'independent_validation.json')['status']=='PASS'
        assert load(root/'rtl/receipt.json')['status']=='DONE_GENERIC'
        required={'grid_quality.csv','grid_cost_quality.csv','grid_coverage.csv',
                  'paired_fixture_audit.json','RESULT_ANALYSIS.md'}
        assert set(summary['generated_files'])==required, 'DEC summary artifact set incomplete'
        for relative,expected_sha in summary['generated_files'].items():
            path=(root/relative).resolve()
            assert path.is_relative_to(root.resolve()), 'summary reference escapes predecessor'
            assert digest(path)==expected_sha, 'DEC summary artifact hash mismatch'
        return dict(status='DONE',reason='DEC whole fixed grid, independent audits, MODEL and RTL complete',
                    completion_sha256=digest(root/'completion.json'),summary_sha256=digest(root/'summary_receipt.json'))
    except (OSError,ValueError,KeyError,AssertionError) as exc:
        return dict(status='FAILED',reason=f'{type(exc).__name__}: {exc}')

def wait_for_exit(pid,tick):
    # Kernel process-exit notification. No repeated result-tree/status polling.
    if not alive(pid,tick):return
    try:
        descriptor=os.pidfd_open(pid)
    except ProcessLookupError:return
    try:
        if alive(pid,tick):select.select([descriptor],[],[])
    finally:os.close(descriptor)

def stop_child(child,tick):
    """Reap only this queue's verified SEC child/session; never touch DEC."""
    if child is None:return
    if child.poll() is not None:
        child.wait();return
    from sec_runtime import legacy
    owner=legacy.proc_record(child.pid)
    # An unreaped Popen child is still ours if initial /proc capture raced its
    # startup. Verify its parent before adopting the now-available start tick.
    if tick is None and owner and owner['parent']==os.getpid():tick=owner['start_tick']
    owned=list(legacy.process_tree(child.pid).values()) if owner and owner['start_tick']==tick else []
    if not owned and tick is None:
        # Popen owns this unreaped child; terminating it cannot target a reused
        # PID. This fallback also avoids waiting through a full experiment.
        child.terminate()
    for record in owned:
        current=legacy.proc_record(record['pid'])
        if current and current['start_tick']==record['start_tick']:
            try:os.kill(record['pid'],signal.SIGTERM)
            except ProcessLookupError:pass
    grace=time.monotonic()+2
    while time.monotonic()<grace and any(
            (current:=legacy.proc_record(r['pid'])) and current['start_tick']==r['start_tick']
            for r in owned):time.sleep(.05)
    for record in owned:
        current=legacy.proc_record(record['pid'])
        if current and current['start_tick']==record['start_tick']:
            try:os.kill(record['pid'],signal.SIGKILL)
            except ProcessLookupError:pass
    child.wait()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--after',type=Path,required=True)
    parser.add_argument('--queue-dir',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=63)
    args=parser.parse_args()
    root=args.after.resolve();queue=args.queue_dir.resolve();output=args.output.resolve()
    queue.mkdir(parents=True,exist_ok=True)
    with (HERE/'queue.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        from sec_runtime import configuration,profiles,frozen_sources,save,stamp
        frozen_path=queue/'frozen_request.json'
        if frozen_path.exists():raise FileExistsError('queue request already exists; no implicit retry/requeue')
        config=configuration();metadata=load(root/'manifest.json')
        assert metadata['experiment_id']==PREDECESSOR_ID
        assert not output.exists(), 'SEC output must be a fresh directory'
        sources=frozen_sources();requested=profiles(config)
        assert len(requested)==4 and all(p['t']==1 for p in requested)
        request=dict(experiment_id=config['experiment_id'],queued_at=stamp(),status='QUEUED_AFTER_DEC',
            predecessor=str(root),predecessor_id=PREDECESSOR_ID,
            predecessor_started_at=metadata['started_at'],predecessor_frozen_grid_sha256=digest(root/'frozen_grid.json'),
            requested_profiles=requested,attempts_per_profile=2000,total_confirmation_attempts=8000,
            source_hashes=sources,config_snapshot=config,output=str(output),workers=args.workers,
            queue_pid=os.getpid(),queue_start_tick=int((Path('/proc/self/stat')).read_text().rsplit(')',1)[1].split()[19]),
            no_overlap=True,automatic_retries=False,wall_seconds_cap=None,RAM_cap_bytes=None)
        save(frozen_path,request,exclusive=True)
        state=dict(status='QUEUED_AFTER_DEC',updated_at=stamp(),queue_pid=os.getpid(),
                   output=str(output),predecessor=str(root),request_sha256=digest(frozen_path))
        child=None;child_tick=None
        def persist():
            state['updated_at']=stamp();save(queue/'queue_state.json',state)
        def interrupted(sig,frame):
            state.update(status='CANCELLED',signal=sig);persist()
            stop_child(child,child_tick)
            if child is not None:
                state['SEC_returncode']=child.returncode;persist()
            raise SystemExit(128+sig)
        signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGINT,interrupted)
        persist();print(json.dumps(state),flush=True)
        try:
            while True:
                verdict=gate(root);state['predecessor_gate']=verdict;persist()
                if verdict['status']=='FAILED':
                    state.update(status='PREDECESSOR_FAILED_NOT_LAUNCHED');persist();return 1
                if verdict['status']=='DONE':break
                wait_for_exit(verdict['pid'],verdict['start_tick'])
            # Selection and source identity stay frozen while DEC is running.
            assert load(root/'manifest.json')['started_at']==request['predecessor_started_at']
            assert digest(root/'frozen_grid.json')==request['predecessor_frozen_grid_sha256']
            assert all(digest(REPO/p)==h for p,h in sources.items()), 'queued SEC source changed'
            assert profiles(configuration())==request['requested_profiles'], 'queued SEC grid changed'
            command=[str(HERE/'run'),'full','--workers',str(args.workers),'--output',str(output)]
            state.update(status='STARTING_SEC',command=command,predecessor_gate=verdict);persist()
            child=subprocess.Popen(command,cwd=HERE,start_new_session=True)
            try:child_tick=int((Path('/proc')/str(child.pid)/'stat').read_text().rsplit(')',1)[1].split()[19])
            except (OSError,ValueError,IndexError):child_tick=None
            state.update(status='SEC_PROCESS_STARTED',SEC_pid=child.pid,SEC_start_tick=child_tick);persist()
            code=child.wait()
            receipt=load(output/'completion.json') if (output/'completion.json').exists() else None
            state.update(status='DONE' if code==0 and receipt and receipt.get('status')=='DONE' else 'SEC_FAILED',
                         returncode=code,SEC_completion=receipt);persist()
            print(json.dumps(state),flush=True)
            return 0 if state['status']=='DONE' else 1
        except BaseException as exc:
            stop_child(child,child_tick)
            if state.get('status')!='CANCELLED':
                state.update(status='QUEUE_OR_LAUNCH_FAILED',error=f'{type(exc).__name__}: {exc}');persist()
            raise

if __name__=='__main__':raise SystemExit(main())
