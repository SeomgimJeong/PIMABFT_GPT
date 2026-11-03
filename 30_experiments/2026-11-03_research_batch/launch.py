"""User-authorized November3 experiment batch; start once, no scheduler/retries."""
from __future__ import annotations
import argparse
from datetime import datetime
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
TRACE=HERE.parent/'2026-11-03_node_ready_trace_audit'
MAT16=HERE.parent/'2026-11-03_gem5_cimd_mat16_gemv'
spec=importlib.util.spec_from_file_location('_piec_batch_utils',MAT16/'runner.py')
utils=importlib.util.module_from_spec(spec);spec.loader.exec_module(utils)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    p.add_argument('--cache',type=Path,default=Path(os.environ.get('PIMABFT_GEM5_CACHE',REPO.parent/'.cache/gem5-CIMD-mat16-f430')))
    p.add_argument('--build-jobs',type=int,default=2)
    p.add_argument('--plan',action='store_true')
    a=p.parse_args()
    ident=datetime.now().astimezone().strftime('%Y%m%dT%H%M%S_%f%z')
    out=(a.output or HERE.parent/'runs/EXP-20261103_research_batch'/('batch_'+ident)).resolve()
    trace=HERE.parent/'runs/EXP-20261103-01_node_ready_trace_audit'/('audit_'+ident)
    native=HERE.parent/'runs/EXP-20261103-02_gem5_cimd_mat16_gemv'/('run_'+ident)
    commands=[dict(id='EXP-20261103-01_node_ready_trace_audit',output=str(trace),
        argv=['bash',str(TRACE/'run.sh'),'full','--output',str(trace)]),
        dict(id='EXP-20261103-02_gem5_cimd_mat16_gemv',output=str(native),
        argv=['bash',str(MAT16/'run.sh'),'full','--output',str(native),'--cache',str(a.cache),
              '--build-jobs',str(a.build_jobs)])]
    if a.plan:
        print(json.dumps(dict(batch_output=str(out),commands=commands,launched=False,
            resources=utils.capacity(a.build_jobs)),indent=2));return 0
    with (HERE/'launch.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        out.mkdir(parents=True,exist_ok=False)
        manifest=dict(status='RUNNING',started_at=utils.stamp(),controller_pid=os.getpid(),
            controller_start_tick=utils.proc(os.getpid())['start_tick'],commands=commands,
            resources=utils.capacity(a.build_jobs),automatic_retry=False,automatic_scheduler=False,
            new_MC_samples=0,completed=[])
        utils.save(out/'manifest.json',manifest)
        sources={str(p.relative_to(REPO)):utils.sha(p) for directory in (HERE,TRACE,MAT16)
            for p in directory.rglob('*') if p.is_file() and (p.suffix in {'.py','.sh','.cpp','.cc','.hpp','.h','.hh','.patch'} or p.name=='build-requirements.txt')
            and not any(x in {'build','__pycache__','.cache','.venv','runs'} for x in p.relative_to(directory).parts)}
        sources.update(utils.source_hashes())
        utils.save(out/'source_hashes.json',sources)
        utils.save(out/'pid.json',dict(pid=os.getpid(),start_tick=manifest['controller_start_tick']))
        reproduction='#!/usr/bin/env bash\nset -euo pipefail\n'+shlex.join(['bash',str(HERE/'run.sh'),'--cache',str(a.cache),'--build-jobs',str(a.build_jobs)])+'\n'
        (out/'reproduction.sh').write_text(reproduction)
        child=None;tick=None
        def stop(sig,frame):
            if child is not None:utils.stop_owned(child.pid,tick);child.wait()
            manifest.update(status='CANCELLED',finished_at=utils.stamp(),signal=sig)
            utils.save(out/'manifest.json',manifest)
            raise SystemExit(128+sig)
        signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
        print(json.dumps(dict(batch=str(out),status='RUNNING',commands=commands)),flush=True)
        try:
            for number,entry in enumerate(commands,1):
                manifest['active_experiment']=entry['id'];utils.save(out/'manifest.json',manifest)
                with (out/f'{number:02d}_stdout.log').open('w') as stdout,(out/f'{number:02d}_stderr.log').open('w') as stderr:
                    child=subprocess.Popen(entry['argv'],cwd=REPO,stdout=stdout,stderr=stderr,start_new_session=True)
                    rec=utils.proc(child.pid);tick=rec['start_tick'] if rec else None
                    manifest['child_pid']=child.pid;utils.save(out/'manifest.json',manifest)
                    rc=child.wait()
                child=None;tick=None
                root=Path(entry['output']);receipt=root/('RESULT.json' if number==1 else 'completion.json')
                value=json.loads(receipt.read_text()) if receipt.exists() else None
                manifest['completed'].append(dict(id=entry['id'],returncode=rc,receipt=value,output=str(root)))
                utils.save(out/'manifest.json',manifest)
                # Requests are independent: an honest read-only audit gap does
                # not suppress the separately authorized native experiment.
            drift=[p for p,h in sources.items() if utils.sha(REPO/p)!=h]
            manifest.update(status='FINISHED_REVIEW_REQUIRED',finished_at=utils.stamp(),active_experiment=None,
                            source_changes_during_execution=drift)
            utils.save(out/'manifest.json',manifest)
            utils.save(out/'completion.json',manifest)
            print(json.dumps(dict(batch=str(out),status=manifest['status'])),flush=True)
            return 0 if all(v['returncode']==0 for v in manifest['completed']) and not drift else 1
        except BaseException as exc:
            if child is not None:utils.stop_owned(child.pid,tick);child.wait()
            if manifest.get('status')!='CANCELLED':
                manifest.update(status='FAILED',error=f'{type(exc).__name__}: {exc}',finished_at=utils.stamp())
                utils.save(out/'manifest.json',manifest)
            raise

if __name__=='__main__':raise SystemExit(main())
