#!/usr/bin/env python3
"""Standalone 1GHz corrector regression over ADDER_KIND/EARLY_READ/MATCH_PIPE choices.

The independent integer oracle enumerates all signed logical columns using
exact division, rather than RTL cross products, lookup order or shift recovery.
Evidence is preserved in a fresh --output directory; there is no wall-time cap.
This is functional HDL simulation, not gate delay or clock-frequency evidence.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import random
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_vectors(anchors, seed):
    rng = random.Random(seed)
    vectors = []
    for a,b in anchors:
        for e in (1,-1,2,-2,7,-7,2**31,-2**31,2**32-1,-(2**32-1),
                  2**32,-2**32,2**35,-2**35):
            for lane in (0,1):
                s0, s1 = a*e, (-1 if lane else 1)*b*e
                if abs(s0)<2**40 and abs(s1)<2**40:
                    vectors.append((s0,s1,rng.randint(-2**31,2**31-1)))
    for _ in range(3500):
        vectors.append((rng.randint(-2**39,2**39),rng.randint(-2**39,2**39),
                        rng.randint(-2**31,2**31-1)))
    for s0 in range(-20,21):
        for s1 in range(-20,21):
            vectors.append((s0,s1,0))
    for a,b in anchors:
        for sign in (1,-1):
            for lane in (0,1):
                e=sign*(2**32-1)
                raw=2**31-1 if sign>0 else -2**31
                vectors.append((a*e,(-1 if lane else 1)*b*e,raw))
    return vectors


def oracle(anchors, s0, s1, raw, narrow):
    if not s0 and not s1:
        return 0,0,-1,0
    if not s0 or not s1:
        return 1,0,-1,0
    # Direct exact division on each signed column; no cross products or ROM.
    solutions=[]
    for i,(a,b) in enumerate((a,sign*b) for a,b in anchors for sign in (1,-1)):
        error,remainder=divmod(s0,a)
        if remainder==0 and b*error==s1:
            solutions.append((i,error))
    assert len(solutions)<=1
    if not solutions:
        return 3,0,-1,0
    index,error=solutions[0]
    if narrow and (abs(s0)>=2**35 or abs(s1)>=2**35 or abs(error)>=2**32):
        return 3,0,index,0
    patch=raw-error
    return (2,1,index,patch) if -2**31<=patch<=2**31-1 else (3,1,index,0)


TB = r'''`timescale 1ns/1ps
module tb;
parameter integer A=2,E=1,P=1;
reg clk=0; always #1 clk=~clk;
reg rst_n=0,req_valid=0,raw_req_ready=0,raw_rsp_valid=0,rsp_ready=0;
reg signed[40:0] req_s0=0,req_s1=0;reg signed[31:0]raw_rsp_data=0;
wire req_ready,raw_req_valid,raw_rsp_ready,rsp_valid,patch_valid;
wire[5:0]raw_req_index,patch_index;wire[1:0]rsp_status;wire signed[31:0]patch_value;
sec60_1g_corrector #(.ADDER_KIND(A),.ADDER_BLOCK(6),.EARLY_READ(E),.MATCH_PIPE(P)) d(.*);
integer f,n,rv,stat,rd,idx,cnt,age,reads,seen;
reg[40:0]s0,s1;reg[31:0]raw,patch;reg[5:0]held_index;reg[40:0]p0,p1;
string path;reg[40:0]last_response;
initial begin
 if(!$value$plusargs("V=%s",path))$fatal;
 f=$fopen(path,"r"); if(!f)$fatal(1,"cannot open vectors"); repeat(2)@(negedge clk);rst_n=1;n=0;
 while(!$feof(f))begin
  rv=$fscanf(f,"%h %h %h %d %d %d %h\n",s0,s1,raw,stat,rd,idx,patch);
  if(rv!=7)$fatal(1,"bad vector");
  @(negedge clk);while(!req_ready)@(negedge clk);
  req_s0=s0;req_s1=s1;req_valid=1;
  @(posedge clk);#0.01;@(negedge clk);req_valid=0;req_s0='hx;req_s1='hx;
  raw_rsp_data=raw;reads=0;seen=0;age=0;
  while(!rsp_valid)begin
   raw_req_ready=((age%4)==3);raw_rsp_valid=(reads>0 && age%3==2);
   if(raw_req_valid && !seen)begin seen=1;held_index=raw_req_index;end
   if(seen && raw_req_valid && raw_req_index!==held_index)$fatal(1,"raw index changed");
   @(posedge clk);if(raw_req_valid && raw_req_ready)begin reads=reads+1;if(raw_req_index!==idx[5:0])$fatal(1,"idx case%0d got%0d expected%0d",n,raw_req_index,idx);end
   #0.01;age=age+1;if(age>80)$fatal(1,"timeout case%0d",n);
   if(!rsp_valid)@(negedge clk);
  end
  if(rsp_status!==stat[1:0]||reads!=rd||patch_valid!==(stat==2))$fatal(1,"case%0d status/read got%0d/%0d expected%0d/%0d s0%h s1%h",n,rsp_status,reads,stat,rd,s0,s1);
  if(stat==2&&(patch_value!==patch||patch_index!==idx[5:0]))$fatal(1,"patch mismatch case%0d",n);
  last_response={rsp_status,patch_valid,patch_index,patch_value};
  repeat(3)begin @(negedge clk);if(!rsp_valid||{rsp_status,patch_valid,patch_index,patch_value}!==last_response)$fatal(1,"response unstable");end
  rsp_ready=1;@(negedge clk);rsp_ready=0;raw_req_ready=0;raw_rsp_valid=0;n=n+1;
 end
 $display("PASS A=%0d E=%0d P=%0d vectors=%0d",A,E,P,n);$finish;
end
endmodule
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--seed', type=int, default=852116)
    args=parser.parse_args()
    out=args.output.resolve()
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Choose a fresh output directory; previous evidence is preserved')
    out.mkdir(parents=True,exist_ok=True)
    sources=[ROOT/'coefficients.json', ROOT/'generated/sec60_coeffs.vh',
             ROOT/'rtl/sec60_1g_corrector.sv', ROOT/'rtl/sec60_1g_adder.sv',Path(__file__).resolve()]
    before={str(p.relative_to(ROOT)):sha(p) for p in sources}
    anchors=json.loads((ROOT/'coefficients.json').read_text())['anchors']
    vectors=make_vectors(anchors,args.seed)
    receipt={'status':'RUNNING','seed':args.seed,'wall_time_limit':None,
             'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'source_sha256':before,'vectors_per_combination':len(vectors),
             'oracle':'enumerate60 signed columns; exact integer division',
             'scope':'functional simulation, no gate-delay or frequency claim',
             'runs':[]}
    (out/'tb.sv').write_text(TB)
    def execute(command,log):
        result=subprocess.run(command,capture_output=True,text=True)
        log.write_text(result.stdout+result.stderr)
        if result.returncode:
            raise RuntimeError(f'Exit{result.returncode}: see {log}')
        return result.stdout
    try:
        vp=out/'vectors.txt'
        with vp.open('w') as f:
            for s0,s1,raw in vectors:
                stat,read,index,patch=oracle(anchors,s0,s1,raw,True)
                f.write(f'{s0&((1<<41)-1):011x} {s1&((1<<41)-1):011x} '
                        f'{raw&0xffffffff:08x} {stat} {read} {index} '
                        f'{patch&0xffffffff:08x}\n')
        for kind in (0,1,2):
            for early in (0,1):
                for pipe in (0,1):
                    tag=f'a{kind}_e{early}_p{pipe}'
                    binary=out/f'{tag}.vvp'
                    compile_command=['iverilog','-g2012','-I',str(ROOT/'generated'),
                        '-s','tb',f'-Ptb.A={kind}',f'-Ptb.E={early}',f'-Ptb.P={pipe}',
                        '-o',str(binary),str(ROOT/'rtl/sec60_1g_adder.sv'),
                        str(ROOT/'rtl/sec60_1g_corrector.sv'),str(out/'tb.sv')]
                    execute(compile_command,out/f'{tag}_compile.log')
                    command=['vvp',str(binary),f'+V={vp}']
                    stdout=execute(command,out/f'{tag}_simulation.log')
                    assert f'vectors={len(vectors)}' in stdout and 'PASS ' in stdout
                    receipt['runs'].append(dict(status='PASS',adder_kind=kind,early_read=early,
                         match_pipe=pipe,compile_command=compile_command,command=command,
                         vectors_sha256=sha(vp),stdout=stdout.strip()))
                    print(stdout,end='',flush=True)
        assert before=={str(p.relative_to(ROOT)):sha(p) for p in sources},'source drift'
        receipt.update(status='PASS',parameter_combinations=12,
                       checked_transactions=12*len(vectors),
                       source_unchanged=True,
                       protocol_checks=['raw-request backpressure/index stability',
                           'delayed raw response','held response3cycles',
                           'input poisoned after accept'])
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    main()
