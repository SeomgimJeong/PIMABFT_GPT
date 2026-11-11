#!/usr/bin/env python3
"""Compiled VCS full-top regression using the same independent Fraction fixtures.

This is an optional accelerator, not a shortened test. Native VCS compilation
requires a licensed VCS installation. RTL and TB are never changed; no timeout
or automatic retry is applied. Actual 1GHz feasibility is established by STA.
"""
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse
from collections import Counter
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from verify import generate,packed
from variants import VARIANTS

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command,log,cwd):
    result=subprocess.run(command,cwd=cwd,capture_output=True,text=True)
    log.write_text(result.stdout+result.stderr)
    if result.returncode:raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    return result.stdout


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant',choices=VARIANTS,default='prefix-pipe')
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--reference',type=Path,help='optional Icarus run, supports an explicitly reported partial trace')
    parser.add_argument('--seed',type=int,default=20261111)
    parser.add_argument('--compile-jobs',type=int,choices=range(1,5),default=4)
    parser.add_argument('--workers',type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    vcs=shutil.which('vcs')
    if not vcs:parser.error('vcs is not available')
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):parser.error('choose a fresh output directory')
    tb=ROOT/'verification/tb_sec60_mc.sv'
    sources=[*sorted((ROOT/'rtl').glob('*.sv')),ROOT/'generated/sec60_coeffs.vh',
             ROOT/'coefficients.json',ROOT/'verification/reference.py',tb,
             ROOT/'tools/variants.py',ROOT/'tools/verify.py',Path(__file__).resolve()]
    before={str(p.relative_to(ROOT)):sha(p) for p in sources}
    params=VARIANTS[args.variant]
    vectors=generate(args.seed,True);vector_path=out/'vectors.txt'
    with vector_path.open('w') as handle:
        for n,obj in enumerate(vectors):
            v=obj['expected'];index=v.candidate if v.candidate is not None else -1
            patch=v.patch if v.patch is not None else 0
            handle.write(f'{(n*113+19)&0xffff:04x} {packed(obj["data"]):0480x} '
                         f'{packed(obj["checks"]):032x} {v.status} {index} '
                         f'{patch&0xffffffff:08x} {v.s0&((1<<41)-1):011x} '
                         f'{v.s1&((1<<41)-1):011x} {int(v.read)}\n')
    if args.reference:
        reference=args.reference.resolve()
        assert (reference/'vectors.txt').read_bytes()==vector_path.read_bytes(),'reference vectors differ'
    receipt={'status':'STARTING','variant':args.variant,'parameters':params,'seed':args.seed,
             'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'source_sha256':before,'simulator':'Synopsys VCS V-2023.12-SP2 Full64',
             'vcs_path':vcs,'wall_time_limit':None,'simulation_clock_period_ns':10,
             'timing_verified_in_simulation':False,'compile_jobs':args.compile_jobs,
             'independent_simulation_workers':args.workers,'vectors_per_mode':len(vectors),
             'vectors_sha256':sha(vector_path),'reference':str(args.reference) if args.reference else None}
    summary=out/'summary.json'
    try:
        binary=out/'simv'
        command=[vcs,'-full64','-sverilog','-timescale=1ns/1ps',f'-j{args.compile_jobs}',
                 f'+incdir+{ROOT/"generated"}','-top','tb_sec60_mc',
                 *[f'-pvalue+tb_sec60_mc.{name}={value}' for name,value in params.items()],
                 '-o',str(binary),*[str(p) for p in sorted((ROOT/'rtl').glob('*.sv'))],str(tb)]
        receipt['compile_command']=command
        execute(command,out/'compile.log',out)
        print('VCS compilation PASS',flush=True)

        def run_mode(stalls):
            trace=out/f'trace_stalls{stalls}.csv'
            command=[str(binary),f'+VECTORS={vector_path}',f'+TRACE={trace}',f'+STALLS={stalls}']
            stdout=execute(command,out/f'simulation_stalls{stalls}.log',out)
            assert 'MC_SEC60 PASS' in stdout
            rows=list(csv.DictReader(trace.open()))
            assert len(rows)==len(vectors)
            for n,(row,obj) in enumerate(zip(rows,vectors)):
                assert int(row['case'])==n and int(row['status'])==obj['expected'].status
                assert int(row['raw_reads'])==int(obj['expected'].read)
            item={'stalls':stalls,'status':'PASS','command':command,'stdout':stdout.strip(),
                  'trace_sha256':sha(trace),'protocol_counts':{name:int(value) for name,value in re.findall(r'(\w+)=(\d+)',stdout)}}
            assert item['protocol_counts']['healthy_turnovers']==64
            assert item['protocol_counts']['mixed_turnovers']==64
            if args.reference:
                r=reference/f'trace_stalls{stalls}.csv'
                if r.exists():
                    raw=r.read_bytes();complete_prefix=raw[:raw.rfind(b'\n')+1]
                    reference_rows=list(csv.DictReader(complete_prefix.decode().splitlines()))
                    item['reference_complete_rows']=len(reference_rows)
                    item['reference_prefix_bytes_identical']=trace.read_bytes().startswith(complete_prefix)
                    item['reference_full_trace_bytes_identical']=len(rows)==len(reference_rows) and trace.read_bytes()==raw
                    # VCS observes the testbench clock's time-zero X->0 as one
                    # initial negedge; Icarus starts the free-running counter
                    # at zero. Preserve raw traces and require ONE constant
                    # origin shift in ALL three absolute cycle fields. Every
                    # functional/protocol field and relative latency is exact.
                    absolute={'accepted_cycle','first_valid_cycle','handshake_cycle'}
                    offset=None
                    for actual,expected in zip(rows,reference_rows):
                        for field in actual:
                            if field in absolute:
                                delta=int(actual[field])-int(expected[field])
                                if offset is None:offset=delta
                                assert delta==offset,('nonconstant cycle origin',field,actual,expected)
                            else:
                                assert actual[field]==expected[field],('cross-engine field mismatch',field,actual,expected)
                    item['reference_cycle_origin_offset']=offset
                    item['reference_all_other_fields_identical']=True
                    item['reference_full_semantic_trace_identical']=len(rows)==len(reference_rows)
            return item,rows

        receipt['runs']=[];rows_by_mode={}
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for future in as_completed([pool.submit(run_mode,m) for m in (0,1)]):
                item,rows=future.result();receipt['runs'].append(item);rows_by_mode[item['stalls']]=rows
                print(f"VCS full regression stalls={item['stalls']} PASS: {len(rows)} fixtures",flush=True)
        receipt['runs'].sort(key=lambda x:x['stalls'])
        expected_normal=1+params['LEAF_PIPE']+params['REDUCE_PIPE']
        expected_corrected=expected_normal+5+params['MATCH_PIPE']-params['EARLY_READ']
        normal={int(row['verdict_latency']) for row,obj in zip(rows_by_mode[0],vectors) if obj['expected'].status in (0,1)}
        single=[(row,obj) for row,obj in zip(rows_by_mode[0],vectors) if obj['label'].startswith('single_data')]
        hist=Counter(int(row['verdict_latency']) for row,obj in single)
        assert normal=={expected_normal} and set(hist)=={expected_corrected}
        assert before=={str(p.relative_to(ROOT)):sha(p) for p in sources},'source changed during VCS verification'
        receipt.update(status='PASS',source_unchanged=True,checked_transactions=2*len(vectors),
                       total_completed_transactions_including_turnover=2*len(vectors)+256,
                       normal_verdict_cycles=expected_normal,healthy_ii_cycles=expected_normal+1,
                       single_data_verdict_latency_min_cycles=min(hist),single_data_verdict_latency_max_cycles=max(hist),
                       single_data_verdict_latency_histogram_cycles=dict(hist),
                       reset_sequences=2*receipt['runs'][0]['protocol_counts']['resets'],
                       reset_inflight_cancellations=2*(receipt['runs'][0]['protocol_counts']['resets']-3),
                       scope='All independent exact fixtures, poisoned inputs, mixed turnover, reset and stall protocol; no timing claim')
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        summary.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('status','variant','checked_transactions','normal_verdict_cycles','single_data_verdict_latency_max_cycles')},indent=2))

if __name__=='__main__':main()
