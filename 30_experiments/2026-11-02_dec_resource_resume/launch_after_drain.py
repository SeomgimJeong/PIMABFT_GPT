"""One explicit transition: drain existing work, exec the63-worker continuation."""
import argparse
import json
import os
from pathlib import Path
import signal
import sys
import traceback
from drain import run, identity
from dec_resume import HERE, save, stamp

def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True)
    args=p.parse_args();root=args.run.resolve()
    change=root/'resource_changes/20261102_63_workers_unlimited_RAM'
    req=json.loads((change/'request.json').read_text())
    save(change/'transition_manager.json',dict(pid=os.getpid(),start_tick=identity(os.getpid())[0],
        started_at=stamp(),RAM_cap_bytes=None,workers_after_drain=63,automatic_research_or_retries=False),exclusive=True)
    try:
        if not (change/'drained.json').exists():run(root)
        print('DRAIN_VERIFIED; starting63-worker continuation with original fixed plans',flush=True)
        os.execv(sys.executable,[sys.executable,str(HERE/'dec_resume.py'),'--resume',str(root),'--workers','63'])
    except BaseException as exc:
        save(change/'transition_failure.json',dict(status='FAILED',error=str(exc),traceback=traceback.format_exc(),at=stamp()),exclusive=True)
        # Before retirement the old controller can continue its unchanged plan.
        # Never leave it stopped because a transition validation failed.
        pid,tick=req['old_controller_pid'],req['old_controller_start_tick']
        if identity(pid)==(tick,'T'):
            os.kill(pid,signal.SIGCONT)
        raise

if __name__=='__main__':main()
