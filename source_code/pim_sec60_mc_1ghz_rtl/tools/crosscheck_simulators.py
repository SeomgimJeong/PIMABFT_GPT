#!/usr/bin/env python3
"""Crosscheck every fixture on unchanged Icarus/VCS binaries in contiguous chunks.

Partitioning does not omit a fixture. Each chunk restarts the testbench's reset,
turnover and RNG trajectory, so this is explicitly a partitioned protocol run,
not the original monolithic randomized-stall trajectory. Raw traces remain
unmodified; only a single constant absolute-cycle origin shift is allowed.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse
import csv
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
from threading import Semaphore


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--icarus-run',required=True,type=Path)
    parser.add_argument('--vcs-run',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--stalls',type=int,choices=(0,1),default=1)
    parser.add_argument('--chunks',type=int,default=8)
    parser.add_argument('--workers',type=int,default=8)
    args=parser.parse_args()
    assert 1<=args.workers<=args.chunks<=32
    icarus,vcs=args.icarus_run.resolve(),args.vcs_run.resolve()
    vector=icarus/'vectors.txt';lines=vector.read_bytes().splitlines(keepends=True)
    assert vector.read_bytes()==(vcs/'vectors.txt').read_bytes()
    ib=icarus/'tb_sec60_mc.vvp';vb=vcs/'simv'
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):parser.error('choose a fresh output directory')
    receipt={'status':'RUNNING','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'wall_time_limit':None,'stalls':args.stalls,'chunks':args.chunks,'workers':args.workers,
             'original_vector_sha256':sha(vector),'fixture_count':len(lines),
             'input_binary_sha256':{str(p):sha(p) for p in (ib,vb)},
             'protocol_scope':'each contiguous chunk restarts reset/turnover/RNG; exact fixture coverage, distinct stall trajectories from monolithic run',
             'results':[]}
    semaphore=Semaphore(2)

    def execute(command,log):
        result=subprocess.run(command,capture_output=True,text=True)
        log.write_text(result.stdout+result.stderr)
        assert result.returncode==0 and 'MC_SEC60 PASS' in result.stdout,log
        return result.stdout

    def run_chunk(index):
        start=index*len(lines)//args.chunks;end=(index+1)*len(lines)//args.chunks
        directory=out/f'chunk{index:02d}';directory.mkdir()
        vectors=directory/'vectors.txt';vectors.write_bytes(b''.join(lines[start:end]))
        itrace,vtrace=directory/'icarus.csv',directory/'vcs.csv'
        ic=['vvp',str(ib),f'+VECTORS={vectors}',f'+TRACE={itrace}',f'+STALLS={args.stalls}']
        vc=[str(vb),f'+VECTORS={vectors}',f'+TRACE={vtrace}',f'+STALLS={args.stalls}']
        with semaphore:vs=execute(vc,directory/'vcs.log')
        ins=execute(ic,directory/'icarus.log')
        ir,vr=list(csv.DictReader(itrace.open())),list(csv.DictReader(vtrace.open()))
        assert len(ir)==len(vr)==end-start
        absolute={'accepted_cycle','first_valid_cycle','handshake_cycle'};offset=None
        ids=[]
        for n,(a,b) in enumerate(zip(ir,vr)):
            assert int(a['case'])==n
            assert int(a['id'])==int(lines[start+n].split()[0],16)
            ids.append(int(a['id']))
            for key in a:
                if key in absolute:
                    delta=int(b[key])-int(a[key])
                    if offset is None:offset=delta
                    assert delta==offset,(index,key,a,b)
                else:assert a[key]==b[key],(index,key,a,b)
        return {'chunk':index,'first_fixture':start,'last_fixture_exclusive':end,
                'fixture_count':len(ir),'input_ids':ids,'vector_sha256':sha(vectors),
                'icarus_command':ic,'vcs_command':vc,'cycle_origin_offset_vcs_minus_icarus':offset,
                'all_other_fields_identical':True,'icarus_trace_sha256':sha(itrace),'vcs_trace_sha256':sha(vtrace),
                'icarus_stdout':ins.strip(),'vcs_stdout':vs.strip()}

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for future in as_completed([pool.submit(run_chunk,n) for n in range(args.chunks)]):
                item=future.result();receipt['results'].append(item)
                (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
                print(f"Cross-engine chunk{item['chunk']} PASS {item['fixture_count']} fixtures",flush=True)
        receipt['results'].sort(key=lambda x:x['chunk'])
        ids=[n for item in receipt['results'] for n in item['input_ids']]
        assert ids==[int(line.split()[0],16) for line in lines]
        assert len(set(ids))==len(lines)
        assert all(sha(Path(p))==digest for p,digest in receipt['input_binary_sha256'].items())
        receipt.update(status='PASS',every_fixture_once_per_engine=True,
                       checked_fixture_transactions_both_engines=2*len(lines),inputs_unchanged=True)
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
