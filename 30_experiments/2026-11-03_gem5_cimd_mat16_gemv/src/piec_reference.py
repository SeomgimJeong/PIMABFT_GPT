#!/usr/bin/env python3
"""Portable inputs and independent AP/AAP/geometry/DAG/protocol validation.

All receipts distinguish reference/model controls from actual gem5 execution.
No main Monte Carlo sample and no simulator job is created by this tool.
"""
from __future__ import annotations
import argparse
from datetime import datetime
import importlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
from piec_fixture import generate,validate,sha,object_hash
from piec_layout import validate_layout
from piec_dag import validate_dags,manifest as dag_manifest
from piec_checkpoint import validate_protocol

ROOT=Path(__file__).resolve().parents[1]

def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(f'preserve existing validation evidence: {path}')
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')

def arithmetic(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    source=ROOT/'src/primitive_probe.cpp';header=ROOT/'src/piec_primitive.hpp'
    build=ROOT/'build/reference';build.mkdir(parents=True,exist_ok=True)
    key=object_hash({p.name:sha(p) for p in (source,header)})
    binary=build/('primitive_probe_'+key[:16])
    if not binary.exists():
        command=['g++','-std=c++17','-O3','-Wall','-Wextra',str(source),'-o',str(binary)]
        cp=subprocess.run(command,capture_output=True,text=True)
        (output/'primitive_compiler.log').write_text(cp.stdout+cp.stderr)
        cp.check_returncode()
    command=[str(binary),str(output)]
    cp=subprocess.run(command,capture_output=True,text=True)
    (output/'primitive_stderr.log').write_text(cp.stderr);cp.check_returncode()
    programs=json.loads(cp.stdout)
    (output/'microprograms.json').write_text(json.dumps(programs,indent=2)+'\n')
    checks=[]
    for record in programs['programs']:
        name=record['name'];values=list(struct.unpack('<'+'q'*record['cases'],(output/(name+'.i64le')).read_bytes()))
        wa,wb=record['a_bits'],record['b_bits']
        if name=='mul8x8':cases=[(a,b) for a in range(-128,128) for b in range(-128,128)]
        elif name.startswith('mul'):
            lo,hi=-(1<<(wa-1)),(1<<(wa-1))-1
            cases=[(a,b) for a in (lo,lo+1,-1,0,1,hi-1,hi) for b in (-128,-127,-1,0,1,126,127)]
        else:
            alo,ahi=-(1<<(wa-1)),(1<<(wa-1))-1;blo,bhi=-(1<<(wb-1)),(1<<(wb-1))-1
            cases=[(a,b) for a in (alo,alo+1,-1,0,1,ahi-1,ahi) for b in (blo,blo+1,-1,0,1,bhi-1,bhi)]
        golden=[a*b if name.startswith('mul') else a+b for a,b in cases]
        assert values==golden and len(values)==record['cases']
        assert record['primitive_counts']['AP']>0 and record['primitive_counts']['AAP']>0
        checks.append({k:v for k,v in record.items() if k!='microprogram'}|dict(
            output_sha256=sha(output/(name+'.i64le')),microprogram_sha256=object_hash(record['microprogram']),
            independent_Python_integer_gold_equal=True))
    assert next(r for r in checks if r['name']=='mul8x8')['cases']==65536
    return dict(status='PASS_ACTUAL_AP_AAP_INTERPRETER_ARITHMETIC',native_gem5=False,new_MC_samples=0,
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in (source,header)},
        binary_sha256=sha(binary),compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0],
        primitive_semantics='destructive3-row majority AP; nondestructive source AAP; explicit DCCNOT/constantINIT',
        input_source_preserved=True,unselected_columns_preserved=True,
        exact_native_microprogram_equivalence_qualified=False,
        programs=checks,all_programs_sha256=sha(output/'microprograms.json'))

def rtl_reference(output):
    """Existing digital RTL cycle rules; not the new gem5 transport/top timing."""
    old=ROOT.parent/'2026-11-01_cs1_sec_dec_tec_frontier'
    sys.path.insert(0,str(old))
    rtl=importlib.import_module('rtl.run')
    real=rtl.subprocess
    class Unlimited:
        def __getattr__(self,key):return getattr(real,key)
        def run(self,*args,**kwargs):kwargs['timeout']=None;return real.run(*args,**kwargs)
    rtl.subprocess=Unlimited()
    output=Path(output)
    rtl.generate(output,g=4,t=2,word_w=40,depth=16,pipelined=True)
    receipt=rtl.calibrate(output)
    assert receipt['status']=='PASS_FUNCTIONAL_CYCLE_CALIBRATION'
    assert receipt['normal_observed_II_cycles']==1
    return dict(status='PASS_EXISTING_RTL_ISOLATED_CYCLE_REFERENCE',native_gem5=False,
        new_synthesis=False,whole_gem5_protocol_cycle_equivalence=False,receipt=receipt,
        generation_source_sha256=sha(old/'rtl/generate.py'),RTL_source_sha256=sha(output/'service.sv'))

def validate_all(output,include_rtl=False):
    output=Path(output);output.mkdir(parents=True,exist_ok=True);started=time.monotonic()
    results={}
    results['arithmetic_validation']=arithmetic(output/'arithmetic')
    results['geometry_validation']=validate_layout()
    results['dag_validation']=validate_dags(ROOT)
    results['protocol_validation']=validate_protocol()
    for name,value in results.items():save(output/(name+'.json'),value)
    fixtures=[]
    for family in ('fullrange','cancellation','negative_edge','tail'):
        dims=(5,17) if family=='tail' else (16,33)
        directory=output/'fixture_controls'/family
        generated=generate(directory,*dims,family=family)
        check=validate(directory);fixtures.append(dict(family=family,**check,
            manifest_sha256=sha(directory/'fixture_manifest.json')))
    save(output/'fixture_validation.json',dict(status='PASS',native_gem5=False,cases=fixtures))
    if include_rtl:
        results['existing_RTL_reference']=rtl_reference(output/'existing_RTL_reference')
        save(output/'existing_RTL_reference.json',results['existing_RTL_reference'])
    receipt=dict(status='PASS_REFERENCE_AND_PROTOCOL',native_gem5=False,new_MC_samples=0,
        timestamp=datetime.now().astimezone().isoformat(),elapsed_seconds=time.monotonic()-started,
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'src').glob('*')) if p.suffix in ('.py','.cpp','.hpp')},
        validations={k:v['status'] for k,v in results.items()},fixture_cases=len(fixtures),
        pending_native_gates=['Actualgem5arithmetic/geometry/readback/movement','Nativecommandtraceandrowlifetimes',
                              'Closed-loopgem5capture/feedbackandwholeRTLedgeequivalence','Actual4K²GEMV/modes/ROI'],
        RAM_cap_bytes=None,wall_seconds_cap=None)
    save(output/'validation_receipt.json',receipt)
    return receipt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    v=commands.add_parser('validate');v.add_argument('--output',type=Path,required=True);v.add_argument('--include-rtl',action='store_true')
    f=commands.add_parser('fixture');f.add_argument('--output',type=Path,required=True)
    f.add_argument('--M',type=int,default=4096);f.add_argument('--N',type=int,default=4096)
    f.add_argument('--family',choices=('fullrange','cancellation','negative_edge','tail'),default='fullrange');f.add_argument('--seed',type=int,default=20261103)
    d=commands.add_parser('dag');d.add_argument('--output',type=Path,required=True);d.add_argument('--L',type=int,choices=(4,8,12),required=True)
    d.add_argument('--M',type=int,default=4096);d.add_argument('--N',type=int,default=4096)
    a=parser.parse_args()
    if a.command=='validate':result=validate_all(a.output,a.include_rtl)
    elif a.command=='fixture':result=generate(a.output,a.M,a.N,a.family,a.seed)
    else:result=dag_manifest(a.N,a.M,a.L);save(a.output,result)
    print(json.dumps(result,indent=2,allow_nan=False))

if __name__=='__main__':main()
