#!/usr/bin/env python3
"""Fresh full-fixture VCS matrix, with optional Icarus cross-engine references."""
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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--reference-base',type=Path)
    parser.add_argument('--variants',nargs='+',choices=VARIANTS,default=list(VARIANTS))
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--compile-jobs',type=int,choices=range(1,5),default=2)
    args=parser.parse_args()
    assert 1<=args.workers and args.workers*max(2,args.compile_jobs)<=min(63,max(1,(os.cpu_count() or 2)-1))
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):parser.error('choose a fresh output directory')
    source={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'rtl').glob('*.sv'))}
    receipt={'status':'RUNNING','workers':args.workers,'compile_jobs_per_worker':args.compile_jobs,
             'wall_time_limit':None,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'source_sv_sha256':source,'variants':{},'simulator':'VCS V-2023.12-SP2 Full64'}

    def execute(v):
        command=[sys.executable,'-B',str(ROOT/'tools/verify_vcs.py'),'--variant',v,
                 '--output',str(out/v),'--compile-jobs',str(args.compile_jobs),'--workers','2']
        if args.reference_base:command.extend(['--reference',str(args.reference_base.resolve()/v)])
        with (out/f'{v}.console.log').open('w') as log:
            result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
        item={'returncode':result.returncode,'command':command}
        path=out/v/'summary.json'
        if path.exists():
            j=json.loads(path.read_text());item['status']=j['status']
            if j['status']=='PASS':
                assert all(j['source_sha256'][name]==digest for name,digest in source.items())
                item.update(normal=j['normal_verdict_cycles'],ii=j['healthy_ii_cycles'],
                            corrected=[j['single_data_verdict_latency_min_cycles'],j['single_data_verdict_latency_max_cycles']])
        return v,item

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for future in as_completed([pool.submit(execute,v) for v in args.variants]):
                v,item=future.result();receipt['variants'][v]=item
                (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
                print(v,item,flush=True)
        after={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'rtl').glob('*.sv'))}
        assert source==after,'RTL source changed'
        receipt.update(status='PASS' if all(x['returncode']==0 for x in receipt['variants'].values()) else 'FAILED',source_unchanged=True)
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if receipt['status']!='PASS':raise SystemExit(1)

if __name__=='__main__':main()
