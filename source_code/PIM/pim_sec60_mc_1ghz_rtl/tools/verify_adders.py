#!/usr/bin/env python3
"""Exhaustive small-width and wide-boundary tests for all fast adder variants.

No wall-clock timeout. A functional 1ns settle step checks combinational
equivalence only; frequency feasibility is established separately by STA.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_WIDTHS=[*range(1,9),9,16,17,32,33,34,35,36,37,38,41,43,44,65]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command,log):
    result=subprocess.run(command,capture_output=True,text=True)
    log.write_text(result.stdout+result.stderr)
    if result.returncode:raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    return result.stdout


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--widths',nargs='+',type=int,default=DEFAULT_WIDTHS)
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--random-vectors',type=int,default=4000)
    args=parser.parse_args()
    assert all(1<=w<=65 for w in args.widths)
    assert 1<=args.workers<=min(63,max(1,(os.cpu_count() or 2)-1))
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):parser.error('choose a fresh output directory')
    adder=ROOT/'rtl/sec60_1g_adder.sv';tb=ROOT/'verification/tb_sec60_adders.sv'
    sources={str(p.relative_to(ROOT)):sha(p) for p in (adder,tb,Path(__file__).resolve())}
    receipt={'status':'RUNNING','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'source_sha256':sources,'wall_time_limit':None,'workers':args.workers,
             'random_vectors_per_wide_width':args.random_vectors,
             'scope':'Combinational function/carry equivalence; no timing/frequency claim',
             'kinds':{'0':'native','1':'carry-select','2':'parallel-prefix'},
             'carry_select_blocks':[1,4,6,8],'widths':args.widths,'results':[]}
    summary=out/'summary.json'

    def check_width(width):
        directory=out/f'w{width}';directory.mkdir()
        binary=directory/'adders.vvp'
        compile_command=['iverilog','-g2012','-Wall','-s','tb_sec60_adders',
                         f'-Ptb_sec60_adders.WIDTH={width}',
                         f'-Ptb_sec60_adders.RANDOM_VECTORS={args.random_vectors}',
                         '-o',str(binary),str(adder),str(tb)]
        execute(compile_command,directory/'compile.log')
        command=['vvp',str(binary)]
        stdout=execute(command,directory/'simulation.log')
        match=re.search(r'ADDER_UNIT PASS width=(\d+) vectors=(\d+) comparisons=(\d+) implementations=12',stdout)
        assert match and int(match[1])==width,stdout
        return {'width':width,'status':'PASS','operand_vectors':int(match[2]),
                'implementation_comparisons':int(match[3]),'compile_command':compile_command,
                'simulation_command':command,'stdout':stdout.strip()}

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures=[pool.submit(check_width,w) for w in args.widths]
            for future in as_completed(futures):
                result=future.result();receipt['results'].append(result)
                summary.write_text(json.dumps(receipt,indent=2)+'\n')
                print(result['stdout'],flush=True)
        assert sources=={str(p.relative_to(ROOT)):sha(p) for p in (adder,tb,Path(__file__).resolve())},'source changed'
        receipt['results'].sort(key=lambda item:item['width'])
        receipt.update(status='PASS',source_unchanged=True,
                       total_operand_vectors=sum(x['operand_vectors'] for x in receipt['results']),
                       total_implementation_comparisons=sum(x['implementation_comparisons'] for x in receipt['results']))
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        summary.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('status','total_operand_vectors','total_implementation_comparisons')},indent=2))

if __name__=='__main__':main()
