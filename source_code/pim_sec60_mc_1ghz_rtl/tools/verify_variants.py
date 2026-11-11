#!/usr/bin/env python3
"""Run a fresh matched full-top regression for named 1GHz variants in parallel.

No timeout, resume or automatic retry. Each child writes its own immutable
output directory; the batch verifies common source identities and aggregates
function/protocol/cycle receipts. These are repeated deterministic fixtures,
not independent physical BER samples.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from variants import VARIANTS

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS))
    parser.add_argument('--workers',type=int,default=12)
    args=parser.parse_args()
    if not 1<=args.workers<=min(63,max(1,(os.cpu_count() or 2)-1)):
        parser.error('workers must leave one CPU free and be at most63')
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):parser.error('choose a fresh output directory')
    before={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'rtl').glob('*.sv'))}
    receipt={'status':'RUNNING','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'wall_time_limit':None,'workers':args.workers,'source_sv_sha256':before,'variants':{}}
    summary_path=out/'summary.json'

    def execute(variant):
        command=[sys.executable,'-B',str(ROOT/'tools/verify.py'),'--variant',variant,
                 '--output',str(out/variant)]
        with (out/f'{variant}.console.log').open('w') as log:
            result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
        item={'returncode':result.returncode,'command':command}
        summary=out/variant/'summary.json'
        if summary.exists():
            data=json.loads(summary.read_text())
            assert all(data['source_sha256'][name]==digest for name,digest in before.items())
            item.update(status=data['status'],normal=data['normal_verdict_cycles'],
                        ii=data['healthy_ii_cycles'],
                        corrected=[data['single_data_verdict_latency_min_cycles'],
                                   data['single_data_verdict_latency_max_cycles']])
        return variant,item

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures=[pool.submit(execute,v) for v in args.variants]
            for future in as_completed(futures):
                variant,item=future.result();receipt['variants'][variant]=item
                summary_path.write_text(json.dumps(receipt,indent=2)+'\n')
                print(json.dumps({'variant':variant,**item}),flush=True)
        after={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'rtl').glob('*.sv'))}
        assert before==after,'source changed during batch'
        receipt.update(status='PASS' if all(x['returncode']==0 for x in receipt['variants'].values()) else 'FAILED',
                       source_unchanged=True)
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        summary_path.write_text(json.dumps(receipt,indent=2)+'\n')
    if receipt['status']!='PASS':raise SystemExit(1)

if __name__=='__main__':main()
