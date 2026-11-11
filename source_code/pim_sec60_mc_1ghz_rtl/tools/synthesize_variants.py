#!/usr/bin/env python3
"""Matched native synthesis sweep; no duration limit and no automatic retry."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

from variants import VARIANTS

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--variants', nargs='+', choices=VARIANTS, default=list(VARIANTS))
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--cores', type=int, default=4)
    parser.add_argument('--period', type=float, default=1.0)
    args = parser.parse_args()
    available = min(63, max(1, (os.cpu_count() or 2)-1))
    if args.workers < 1 or args.cores < 1 or args.workers*args.cores > available:
        parser.error(f'workers*cores must be between 1 and {available}')
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()): parser.error('choose a fresh output directory')
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    receipt = {'status':'RUNNING','started_utc':started,'wall_time_limit':None,
               'period_ns':args.period,'workers':args.workers,'cores_per_job':args.cores,
               'max_requested_cores':args.workers*args.cores,'results':{}}

    def execute(variant):
        run = out/variant
        command = [str(ROOT/'run.sh'),'synth','--variant',variant,'--period',str(args.period),
                   '--optimize-period',str(args.period),
                   '--cores',str(args.cores),'--output',str(run)]
        with (out/f'{variant}.console.log').open('w') as log:
            result = subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
        item = dict(returncode=result.returncode,command=command,run=str(run))
        if (run/'metrics.json').is_file(): item['metrics']=json.loads((run/'metrics.json').read_text())
        return variant,item

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(execute,v) for v in args.variants]
        for future in as_completed(futures):
            variant,item=future.result()
            receipt['results'][variant]=item
            (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
            metrics=item.get('metrics',{})
            print(json.dumps({'variant':variant,'returncode':item['returncode'],
                              'kGE':metrics.get('kGE'),'slack_ns':metrics.get('worst_reported_setup_slack_ns')}),flush=True)
    receipt['status']='PASS' if all(x['returncode']==0 for x in receipt['results'].values()) else 'FAILED'
    receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if receipt['status']!='PASS': sys.exit(1)

if __name__=='__main__':
    main()
