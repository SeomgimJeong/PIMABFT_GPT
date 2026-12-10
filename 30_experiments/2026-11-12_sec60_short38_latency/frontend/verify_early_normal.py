#!/usr/bin/env python3
"""Early-normal and registered-backend arithmetic regression; all outputs are local evidence."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

REPO=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
BASE=REPO/'source_code/PIM/pim_sec60_short38_rtl'
SOURCE=REPO/'source_code/PIM/pim_sec60_short38_latency_rtl/frontend_candidates'
VECTORS=REPO/'30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/runs/default_short38_rtl/vectors.txt'
RUNBASE=HERE/'runs'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def execute(command,log):
    result=subprocess.run(command,capture_output=True,text=True,cwd=log.parent)
    log.write_text(result.stdout+result.stderr)
    if result.returncode: raise RuntimeError(f'Failed command: {log}')
    return result.stdout

def run(item):
    name,latency=item
    out=RUNBASE/name
    out.mkdir(parents=True,exist_ok=True)
    assert not any(out.iterdir()), f'Fresh output required: {out}'
    files=[SOURCE/name/'sec60_fast_syndrome.sv', BASE/'sec60_coeffs.vh',
           HERE/'tb_early_normal.sv',VECTORS,Path(__file__).resolve()]
    before={str(p):sha(p) for p in files}
    summary=dict(status='STARTING',candidate=name,latency_after_accept_edges=latency,
                 wall_time_limit=None,source_sha256=before,
                 scope='RTL arithmetic/valid check only; no synthesis/timing or zero-ns latency claim')
    try:
        binary=out/'unit.vvp'
        compile_command=['iverilog','-g2012','-s','tb_early_normal','-I',str(BASE),
                         f'-Ptb_early_normal.LATENCY={latency}','-o',str(binary),
                         str(files[0]),str(HERE/'tb_early_normal.sv')]
        execute(compile_command,out/'compile.log')
        command=['vvp',str(binary),f'+VECTORS={VECTORS}']
        stdout=execute(command,out/'simulation.log')
        assert 'EARLY_NORMAL PASS' in stdout
        assert before=={str(p):sha(p) for p in files}
        summary.update(status='PASS',compile_command=compile_command,command=command,
                       fixtures=2937,inputs_unchanged=True,stdout=stdout.strip())
    except Exception as error:
        summary.update(status='FAILED',error=str(error));raise
    finally:
        summary['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return {key:summary[key] for key in ['candidate','status','fixtures','stdout']}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    RUNBASE=parser.parse_args().output.resolve()
    with ThreadPoolExecutor(max_workers=2) as pool:
        result=list(pool.map(run,[('early_normal_registered',1),
                                  ('narrow_early_normal_registered',1)]))
    print(json.dumps(result,indent=2))
