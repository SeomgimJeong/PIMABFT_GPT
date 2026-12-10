#!/usr/bin/env python3
"""Measure actual mapped-graph MC commit with VCS and real UMC vendor models.

This is a separate engine driver: the earlier Icarus tool and commit testbench
remain unchanged. The 10ns clock and vendor zero-delay models check function,
protocol and commit cycles; native STA separately checks the target frequency.
No license queue, automatic fallback or wall-time cap is used.
"""
from __future__ import annotations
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
import sys

EXPERIMENT=Path(__file__).resolve().parents[1]
REPO=EXPERIMENT.parents[1]
ORIGINAL=REPO/'source_code/PIM/pim_sec60_mc_fast_rtl'
sys.path.insert(0,str(ORIGINAL/'tools'))
from verify import generate, packed
from reference import NAMES, CORRECTED

DEFAULT_MODEL=Path('/media/0/LogicLibraries/UMC/28nm/35hs/hsl/lvt/latest/verilog/3.0/um28nchllogl35hsl140f.v')
DEFINES=['VIRL_functiononly','SNPS_SEQ_DELAY=0','SNPS_COMBO_DELAY=0',
         'SNPS_CKGT_DELAY=0','SNPS_CKGTLT_DELAY=0','SNPS_LAT_DELAY=0']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hist(values):
    return {str(k):v for k,v in sorted(Counter(values).items())}


def execute(command,log):
    result=subprocess.run(command,cwd=log.parent,capture_output=True,text=True)
    log.write_text(result.stdout+result.stderr)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}): {log}')
    return result.stdout


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rtl-dir',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--include-dir',type=Path,action='append',default=[])
    parser.add_argument('--netlist',type=Path,required=True)
    parser.add_argument('--rtl-reference',type=Path,required=True,help='completed same-source RTL commit run for cross-engine equivalence')
    parser.add_argument('--cell-model',type=Path,default=DEFAULT_MODEL)
    parser.add_argument('--seed',type=int,default=20261111)
    parser.add_argument('--expected-normal-cycles',type=int)
    parser.add_argument('--expected-corrected-cycles',type=int)
    args=parser.parse_args()
    rtl,out=args.rtl_dir.resolve(),args.output.resolve()
    if out.exists() and any(out.iterdir()): parser.error('choose a fresh output directory')
    out.mkdir(parents=True,exist_ok=True)
    summary=dict(status='STARTING',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 rtl_dir=str(rtl),seed=args.seed,wall_time_limit=None,
                 simulator='Synopsys VCS V-2023.12-SP2 Full64',simulation_clock_period_ns=10,
                 timing_verified_in_simulation=False,
                 measurement='Actual rsp_valid && rsp_ready handshake edge, accepted C0 to MC commit; input-stage-inclusive intervals add1',
                 rsp_ready_always_one=True,raw_req_ready_always_one=True,
                 mc_response_contract='Earliest candidate response handshake is exactly one edge after candidate request; never same-edge speculative data',
                 scope='Independent Fraction-oracle fixture values and actual commit-cycle measurement; full randomized protocol checked separately')
    try:
        tb=EXPERIMENT/'verification/tb_commit_latency.sv'
        includes=[rtl,*[p.resolve() for p in args.include_dir]]
        rtl_files=sorted(rtl.glob('*.sv'))
        assert rtl_files and tb.is_file()
        tracked=set(rtl_files+[tb,Path(__file__).resolve(),ORIGINAL/'tools/verify.py',
                              ORIGINAL/'tools/variants.py',ORIGINAL/'verification/reference.py',
                              ORIGINAL/'coefficients.json'])
        for directory in includes: tracked.update(directory.glob('*.vh'))
        mapped=True
        files=[args.netlist.resolve(),args.cell_model.resolve()]
        assert all(p.is_file() for p in files)
        tracked.update(files)
        reference=args.rtl_reference.resolve()
        reference_summary=json.loads((reference/'summary.json').read_text())
        assert reference_summary['status']=='PASS' and not reference_summary['mapped_graph']
        tracked.update([reference/'summary.json',reference/'commit_trace.csv'])
        dc_manifest_path=args.netlist.resolve().parent/'manifest.json'
        dc_manifest=json.loads(dc_manifest_path.read_text())
        assert dc_manifest['status']=='SYNTHESIS_COMPLETED'
        assert sha(args.netlist.resolve())==dc_manifest['netlist_sha256']
        for name,digest in dc_manifest['source_sha256'].items():
            assert sha(Path(name))==digest, 'DC input source drift: '+name
        for path in rtl_files:
            assert reference_summary['source_sha256'][str(path)]==sha(path), 'RTL reference source mismatch: '+str(path)
        assert reference_summary['source_sha256'][str(tb)]==sha(tb), 'Commit testbench differs from RTL reference'
        tracked.add(dc_manifest_path)
        before={str(p):sha(p) for p in sorted(tracked)}
        vectors=generate(args.seed,narrow=True)
        vector_path=out/'vectors.txt'
        with vector_path.open('w') as handle:
            for n,obj in enumerate(vectors):
                v=obj['expected'];index=v.candidate if v.candidate is not None else -1
                patch=v.patch if v.patch is not None else 0
                handle.write(f'{(n*113+19)&0xffff:04x} {packed(obj["data"]):0480x} '
                             f'{packed(obj["checks"]):032x} {v.status} {index} '
                             f'{patch&0xffffffff:08x} {v.s0&((1<<41)-1):011x} '
                             f'{v.s1&((1<<41)-1):011x} {int(v.read)}\n')
        assert sha(vector_path)==reference_summary['vectors_sha256'], 'Different oracle vectors'
        vcs=shutil.which('vcs')
        assert vcs, 'VCS executable unavailable'
        binary=out/'commit_simv'
        command=[vcs,'-full64','-sverilog','-timescale=1ns/1ps','-j2',
                 '-top','tb_commit_latency',*[f'+incdir+{directory}' for directory in includes],
                 *[f'+define+{d}' for d in DEFINES],
                 '-o',str(binary),*map(str,files),str(tb)]
        summary.update(source_sha256=before,compile_command=command,mapped_graph=mapped,
                       proprietary_model_copied=False,vectors_sha256=sha(vector_path),
                       fixture_labels=dict(Counter(v['label'] for v in vectors)),
                       vcs_path=vcs,compile_jobs=2,simulation_workers=1,license_queue=False,
                       dc_run=str(args.netlist.resolve().parent),dc_manifest_sha256=sha(dc_manifest_path),
                       netlist_sha256=sha(args.netlist.resolve()),cell_model_sha256=sha(args.cell_model.resolve()),
                       rtl_reference=str(reference),rtl_reference_summary_sha256=sha(reference/'summary.json'),
                       actual_compile_inputs=[str(p) for p in files]+[str(tb)],
                       rtl_compiled_with_netlist=False)
        execute(command,out/'compile.log')
        trace=out/'commit_trace.csv'
        run=[str(binary),'-no_save',f'+VECTORS={vector_path}',f'+TRACE={trace}']
        stdout=execute(run,out/'simulation.log')
        assert 'SEC60_COMMIT PASS' in stdout
        rows=list(csv.DictReader(trace.open()))
        assert len(rows)==len(vectors)
        for i,(row,obj) in enumerate(zip(rows,vectors)):
            assert int(row['case'])==i and int(row['status'])==obj['expected'].status
            assert int(row['raw_reads'])==int(obj['expected'].read)
            assert int(row['raw_responses'])==int(obj['expected'].read)
            assert int(row['commit_latency_cycles'])>=0
            assert int(row['input_stage_inclusive_cycles'])==int(row['commit_latency_cycles'])+1
            if obj['expected'].read:
                assert int(row['raw_rsp_cycle'])>=int(row['raw_req_cycle'])+1
                assert int(row['commit_cycle'])>=int(row['raw_rsp_cycle'])
        rtl_rows=list(csv.DictReader((reference/'commit_trace.csv').open()))
        assert len(rtl_rows)==len(rows)
        stable_fields=['case','id','status','commit_latency_cycles','input_stage_inclusive_cycles','raw_reads','raw_responses']
        absolute_fields=['accepted_cycle','raw_req_cycle','raw_rsp_cycle','commit_cycle']
        offsets=set()
        for gate_row,rtl_row in zip(rows,rtl_rows):
            assert all(gate_row[k]==rtl_row[k] for k in stable_fields), 'Gate/RTL commit or field mismatch'
            for key in absolute_fields:
                a,b=int(gate_row[key]),int(rtl_row[key])
                if a<0 or b<0:
                    assert a==b==-1
                else: offsets.add(a-b)
            if int(gate_row['raw_reads']):
                assert int(gate_row['raw_rsp_cycle'])-int(gate_row['raw_req_cycle'])==int(rtl_row['raw_rsp_cycle'])-int(rtl_row['raw_req_cycle'])
        assert len(offsets)==1 and next(iter(offsets)) in (-1,0,1), f'Nonconstant engine clock-origin offset: {offsets}'
        summary['rtl_reference_equivalence']=dict(status='PASS',same_oracle_vectors=True,
            stable_fields_identical=stable_fields,actual_mc_read_latency_identical=True,
            absolute_clock_origin_offset_cycles=next(iter(offsets)),
            oracle_fields_checked=['rsp_id','rsp_status','rsp_s0','rsp_s1','patch_valid','patch_index','patch_value','raw_req_id','raw_req_index'],
            note='Both engines check all listed output values against identical independent Fraction-oracle vectors in the unchanged testbench')
        normal=[int(row['commit_latency_cycles']) for row,obj in zip(rows,vectors) if obj['expected'].status in (0,1)]
        singles=[(row,obj) for row,obj in zip(rows,vectors) if obj['label'].startswith('single_data')]
        corrected=[int(row['commit_latency_cycles']) for row,obj in singles]
        assert len({obj['position'] for row,obj in singles})==60
        assert all(obj['expected'].status==CORRECTED and obj['restored_original'] for row,obj in singles)
        if args.expected_normal_cycles is not None:
            assert set(normal)=={args.expected_normal_cycles},set(normal)
        if args.expected_corrected_cycles is not None:
            assert set(corrected)=={args.expected_corrected_cycles},set(corrected)
        assert before=={name:sha(Path(name)) for name in before},'verification input drift'
        status_hist={NAMES[status]:hist(int(row['commit_latency_cycles']) for row in rows if int(row['status'])==status)
                     for status in range(4)}
        summary.update(status='PASS',source_unchanged=True,checked_transactions=len(vectors),
                       run_command=run,stdout=stdout.strip(),trace_sha256=sha(trace),
                       normal_commit_latency_histogram_cycles=hist(normal),
                       normal_commit_cycles=min(normal),
                       single_data_commit_latency_histogram_cycles=hist(corrected),
                       single_data_commit_cycles=min(corrected),single_data_positions=60,
                       single_data_all_restored=True,status_commit_latency_histogram_cycles=status_hist,
                       input_stage_inclusive_normal_cycles=min(normal)+1,
                       input_stage_inclusive_single_data_cycles=min(corrected)+1,
                       mc_request_to_response_histogram_cycles=hist(int(r['raw_rsp_cycle'])-int(r['raw_req_cycle']) for r in rows if int(r['raw_reads'])),
                       single_data_mc_trace_example={k:int(v) for k,v in singles[0][0].items()},
                       payload_bus_poison_after_accept=True)
    except Exception as error:
        summary.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        summary['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['status','checked_transactions','normal_commit_cycles',
                     'single_data_commit_cycles','mc_request_to_response_histogram_cycles']},indent=2))


if __name__=='__main__':
    main()
