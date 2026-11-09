"""Detached single campaign followed by read-only independent audit; never resumes."""
import argparse
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

from run import ROOT, base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws',required=True,type=Path)
    parser.add_argument('--data',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--workers',required=True,type=int)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error('a new output path is required; automatic resume is disabled')
    parent = output.parent
    parent.mkdir(parents=True,exist_ok=True)
    path = parent/(output.name+'.controller.json')
    receipt = dict(status='RUNNING',experiment_namespace='EXP-20261108-02_pim_secded_retry',
                   output=str(output),pid=os.getpid(),
                   start_tick=Path('/proc/self/stat').read_text().split()[21],
                   started_at=base.now(),workers=args.workers,
                   resource_limits={key:resource.getrlimit(value) for key,value in
                                    [('CPU',resource.RLIMIT_CPU),('AS',resource.RLIMIT_AS)]},
                   automatic_resume=False,automatic_experiment_retry=False,scheduler_changed=False)
    base.atomic(path,receipt)
    start = time.monotonic()
    try:
        command = [sys.executable,str(ROOT/'run.py'),'--draws',str(args.draws),
                   '--data',str(args.data),'--output',str(output),'--workers',str(args.workers)]
        receipt['run_command'] = command
        base.atomic(path,receipt)
        subprocess.run(command,check=True)
        receipt['status'] = 'AUDITING'
        base.atomic(path,receipt)
        audit = [sys.executable,str(ROOT/'independent_audit.py'),'--output',str(output),
                 '--draws',str(args.draws)]
        subprocess.run(audit,check=True)
        receipt.update(status='DONE',finish_time=base.now(),elapsed_seconds=time.monotonic()-start,
                       summary_sha256=base.sha_file(output/'summary.csv'),
                       independent_audit_sha256=base.sha_file(output/'independent_audit.json'))
        base.atomic(path,receipt)
    except BaseException as error:
        receipt.update(status='FAILED',error=repr(error),finish_time=base.now(),
                       elapsed_seconds=time.monotonic()-start)
        base.atomic(path,receipt)
        raise


if __name__=='__main__':
    main()
