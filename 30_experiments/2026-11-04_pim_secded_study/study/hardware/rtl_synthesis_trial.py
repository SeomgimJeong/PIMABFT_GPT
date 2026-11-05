#!/usr/bin/env python3
"""Generate and verify/synthesize a defined PIM SECDED patch-core boundary.

YoWASP/Yosys isolated dependency path only. Generic synth -noabc, no PDK.
Core includes normal syndrome + locator + status/location/error-magnitude output;
it excludes tuple retention, queue, capture, feedback, and correction writeback.
"""
from pathlib import Path
from itertools import product
import argparse, hashlib, importlib.util, json, os, random, re, subprocess, sys, time

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cost',ROOT/'decoder_cost.py');cost=importlib.util.module_from_spec(spec);spec.loader.exec_module(cost)


def sc(w,c):return ('-' if c<0 else '')+f"{w}'sd{abs(c)}"


def port_regime(K,mode):
    if mode=='base128':return cost.raw_regime(K,'preserve_raw_limbs')
    g=len(K[0]);ws=[32]*g
    for a,row in enumerate(K):
        if mode=='mixed' and a==0:
            ws.append(cost.raw_regime(K,'preserve_raw_limbs')['role_bits'][g]);continue
        lo,hi=cost.source_range(row);n=1
        while not (-128*sum(256**j for j in range(n)) <= lo and hi <=127*sum(256**j for j in range(n))):n+=1
        scale=sum(256**j for j in range(n));ws.append(cost.bits(-(1<<31)*scale,((1<<31)-1)*scale))
    roles=[(-(1<<(w-1)),(1<<(w-1))-1) for w in ws];sy=[]
    for a,row in enumerate(K):
        lo=sum(c*(roles[i][0] if c>0 else roles[i][1]) for i,c in enumerate(row))-roles[g+a][1]
        hi=sum(c*(roles[i][1] if c>0 else roles[i][0]) for i,c in enumerate(row))-roles[g+a][0]
        sy.append((lo,hi))
    cmp=[]
    for a,row in enumerate(K[1:],1):
        widths=[]
        for c in row:
            lo,hi=sorted((c*sy[0][0],c*sy[0][1]));widths.append(cost.bits(lo-sy[a][1],hi-sy[a][0]))
        cmp.append(max(widths))
    return dict(contract=mode,role_bits=ws,normal_syndrome_bits=[cost.bits(*r) for r in sy],candidate_compare_difference_bits=cmp)


def generate(K,mode='base128'):
    g=len(K[0]);r=port_regime(K,mode);ws=r['role_bits'];W=max(r['normal_syndrome_bits']+r['candidate_compare_difference_bits'])
    P=sum(ws);IW=max(1,(g+2).bit_length());SI=max(1,(g-1).bit_length());CW=max(abs(c) for row in K[1:] for c in row).bit_length()+1
    text=[f'module syndrome(input [{P-1}:0] raw, output signed [{W-1}:0] s0,s1,s2);']
    offset=0
    for i,w in enumerate(ws):
        text.append(f'wire signed [{W-1}:0] z{i} = $signed(raw[{offset} +: {w}]);');offset +=w
    for a,row in enumerate(K):
        text.append(f'wire signed [{W-1}:0] acc{a}_0 = 0;')
        for i,c in enumerate(row):text.append(f'wire signed [{W-1}:0] acc{a}_{i+1} = acc{a}_{i} + z{i} * ({sc(W,c)});')
        text.append(f'assign s{a} = acc{a}_{g} - z{g+a};')
    text.append('endmodule')
    text.append(f'module secded_comb(input [{P-1}:0] raw, output reg [1:0] status, output reg [{IW-1}:0] location, output reg signed [{W-1}:0] error_value);')
    text.append(f'wire signed [{W-1}:0] s0,s1,s2; syndrome syn(raw,s0,s1,s2);')
    text.append(f'wire [{g-1}:0] hit;wire [{IW-1}:0] loc_or0=0;')
    for i,(a,b) in enumerate(zip(K[1],K[2])):
        text.append(f'assign hit[{i}]=(s0!=0 && s1==s0*({sc(W,a)}) && s2==s0*({sc(W,b)}));')
        text.append(f'wire [{IW-1}:0] loc_or{i+1}=loc_or{i} | ({{{IW}{{hit[{i}]}}}} & {IW}\'d{i});')
    text.append('always @* begin status=2; location=0; error_value=0;')
    text.append('if(s0==0 && s1==0 && s2==0) status=0;')
    for a in range(3):
        cond=' && '.join(f's{b}'+('!=0' if a==b else '==0') for b in range(3))
        text.append(f'else if({cond}) begin status=1; location={IW}\'d{g+a}; error_value=-s{a}; end')
    text.append(f'else if(|hit) begin status=1; location=loc_or{g};error_value=s0;end end endmodule')
    text.append(f'module secded_parallel(input clk,rst,in_valid,out_ready,input [{P-1}:0] raw,output in_ready,output reg out_valid,output reg [1:0] status,output reg [{IW-1}:0] location,output reg signed [{W-1}:0] error_value);')
    text.append(f'wire [1:0] st; wire [{IW-1}:0] loc;wire signed [{W-1}:0] er;secded_comb comb(raw,st,loc,er);assign in_ready=!out_valid || out_ready;')
    text.append('always @(posedge clk) begin if(rst) begin out_valid<=0;status<=0;location<=0;error_value<=0;end else if(in_ready) begin out_valid<=in_valid;if(in_valid) begin status<=st;location<=loc;error_value<=er;end end end endmodule')
    text.append(f'module secded_serial(input clk,rst,in_valid,out_ready,input [{P-1}:0] raw,output in_ready,output out_valid,output reg [1:0] status,output reg [{IW-1}:0] location,output reg signed [{W-1}:0] error_value);')
    text.append(f'wire signed [{W-1}:0] q0,q1,q2;syndrome syn(raw,q0,q1,q2);reg signed [{W-1}:0] s0,s1,s2;reg [1:0] state;reg [{SI-1}:0] scan;reg signed [{CW-1}:0] ca,cb;')
    text.append('localparam IDLE=0,CLASSIFY=1,SCAN=2,OUT=3;assign in_ready=state==IDLE;assign out_valid=state==OUT;')
    text.append('always @* begin ca=0;cb=0;case(scan)')
    for i,(a,b) in enumerate(zip(K[1],K[2])):text.append(f'{SI}\'d{i}:begin ca={sc(CW,a)};cb={sc(CW,b)};end')
    text.append('default:begin ca=0;cb=0;end endcase end')
    text.append(f'wire signed [{W-1}:0] ma=s0*ca,mb=s0*cb;')
    text.append('always @(posedge clk) begin if(rst) begin state<=IDLE;scan<=0;s0<=0;s1<=0;s2<=0;status<=0;location<=0;error_value<=0;end else case(state)')
    text.append('IDLE:if(in_valid)begin s0<=q0;s1<=q1;s2<=q2;state<=CLASSIFY;end')
    text.append('CLASSIFY:begin status<=2;location<=0;error_value<=0;')
    text.append('if(s0==0 && s1==0 && s2==0) begin status<=0;state<=OUT;end')
    for a in range(3):
        cond=' && '.join(f's{b}'+('!=0' if a==b else '==0') for b in range(3))
        text.append(f'else if({cond})begin status<=1;location<={IW}\'d{g+a};error_value<=-s{a};state<=OUT;end')
    text.append('else if(s0==0)state<=OUT;else begin scan<=0;state<=SCAN;end end')
    text.append(f'SCAN:if(s1==ma && s2==mb)begin status<=1;location<=scan;error_value<=s0;state<=OUT;end else if(scan=={SI}\'d{g-1})state<=OUT;else scan<=scan+1;')
    text.append('OUT:if(out_ready)state<=IDLE;default:state<=IDLE;endcase end endmodule')
    return '\n'.join(text)+'\n',dict(g=g,raw_mode=mode,role_bits=ws,raw_bits=P,internal_bits=W,index_bits=IW,coefficient_bits=CW,
        boundary='syndrome+SECDEDpatch core;no tuplebuffer/queue/capture/feedback/writeback',parallel='output-registerpipeline',serial='oneoutstandingFSM;axisclassifier+g DATA candidates')


def fixture(K,ws):
    g=len(K[0]);base=cost.encode(K,[i-7 for i in range(g)]);cases=[('clean',base)]
    for a in range(3):
        x=base.copy();x[g+a] += 1048597;cases.append((f'check{a}',x))
    for i in sorted({0,g//2,g-1}):
        x=base.copy();x[i]=-(1<<31) if i==g-1 else x[i]+1073741824;cases.append((f'data{i}',x))
    for name,j,k,e,f in [('twoDATA',0,g-1,1,-1),('DATA_CHECK0',0,g,1,1),('DATA_CHECK1',0,g+1,3,7),('twoCHECK',g+1,g+2,3,7)]:
        x=base.copy();x[j]+=e;x[k]+=f;cases.append((name,x))
    cases.append(('allraw_max',[(1<<(w-1))-1 for w in ws]))
    out=[]
    for name,x in cases:
        assert all(-(1<<(w-1))<=a<(1<<(w-1)) for a,w in zip(x,ws))
        st,pub,steps,loc=cost.decode(K,x);status={'PASS':0,'CORRECTED':1,'DUE':2}[st]
        mag=x[loc]-pub[loc] if status==1 else 0;location=loc if status==1 else 0
        packed=0;shift=0
        for a,w in zip(x,ws):packed|=(a&((1<<w)-1))<<shift;shift+=w
        out.append({'name':name,'packed':packed,'status':status,'location':location,'error_value':mag,'steps':steps})
    return out


def run_yosys(script,path):
    env=dict(os.environ);env['PYTHONPATH']=str(ROOT/'tool_deps')
    (path/'current_run.ys').write_text(script.replace(';','\n')+'\n')
    command=[sys.executable,str(ROOT/'tool_deps/bin/yowasp-yosys'),'-Q','-T','-s','current_run.ys']
    start=time.monotonic();p=subprocess.run(command,cwd=path,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    return p.returncode,p.stdout,time.monotonic()-start


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--g',type=int,default=4);ap.add_argument('--family',choices=['compact','moment'],default='compact');ap.add_argument('--raw-mode',choices=['base128','balanced256','mixed'],default='base128');ap.add_argument('--serial-sat',action='store_true');ap.add_argument('--synth',action='store_true');args=ap.parse_args()
    d=json.loads((ROOT.parent/'coefficients/candidates.json').read_text());rec=next(r for r in d['candidates'] if r['g']==args.g);K=rec['K']
    if args.family=='moment':K=[[1]*args.g,list(range(1,args.g+1)),[i*i for i in range(1,args.g+1)]]
    cost.validate_code(K);src,meta=generate(K,args.raw_mode);out=ROOT/'rtl_trial'/(f'{args.family}_g{args.g}'+('' if args.raw_mode=='base128' else '_'+args.raw_mode));out.mkdir(exist_ok=True,parents=True);(out/'core.v').write_text(src)
    cases=fixture(K,meta['role_bits']);script='read_verilog core.v;prep -top secded_comb -flatten;design -save comb_template;'
    for c in cases:
        mask=(1<<meta['internal_bits'])-1
        script+=f"design -load comb_template;connect -set raw {meta['raw_bits']}'h{c['packed']:x};opt;sat -set raw {meta['raw_bits']}'h{c['packed']:x} -prove status {c['status']} -prove location {c['location']} -prove error_value {meta['internal_bits']}'h{c['error_value']&mask:x} -verify;"
    (out/'verify_comb.ys').write_text(script.replace(';','\n')+'\n');rc,log,seconds=run_yosys(script,out);(out/'verify_comb.log').write_text(log)
    if rc:raise RuntimeError(log[-3000:])
    result={'metadata':meta,'source_sha256':hashlib.sha256(src.encode()).hexdigest(),'K':K,'comb_SAT_cases':len(cases),'comb_SAT_status':'PASS','comb_SAT_wall_seconds':seconds,'serial_SAT_cases':0,'syntheses':[]}
    # Fixed-input elastic-output protocol fixtures, including an ACK stall.
    pscript='read_verilog core.v;prep -top secded_parallel -flatten;opt;design -save parallel_template;'
    pfixtures=[cases[0],cases[2],next(c for c in cases if c['name']=='data0')]
    for c in pfixtures:
        pscript+=f"design -load parallel_template;connect -set raw {meta['raw_bits']}'h{c['packed']:x};opt;sat -seq 4 -set-init-zero -set rst 0 -set-at 1 rst 1 -set in_valid 0 -set-at 2 in_valid 1 -set out_ready 0 -prove out_valid 1 -prove in_ready 0 -prove status {c['status']} -prove location {c['location']} -prove error_value {meta['internal_bits']}'h{c['error_value']&((1<<meta['internal_bits'])-1):x} -prove-skip 3 -verify;"
    c=cases[0]
    pscript+=f"design -load parallel_template;connect -set raw {meta['raw_bits']}'h{c['packed']:x};opt;sat -seq 4 -set-init-zero -set rst 0 -set-at 1 rst 1 -set in_valid 1 -set out_ready 1 -prove out_valid 1 -prove in_ready 1 -prove status 0 -prove location 0 -prove error_value 0 -prove-skip 3 -verify;"
    (out/'verify_parallel.ys').write_text(pscript.replace(';','\n')+'\n');rc,log,seconds=run_yosys(pscript,out);(out/'verify_parallel.log').write_text(log)
    if rc:raise RuntimeError(log[-3000:])
    result.update(parallel_SAT_status='PASS_FIXED_INPUT_PROTOCOL',parallel_SAT_cases=len(pfixtures)+1,parallel_SAT_wall_seconds=seconds)
    if args.serial_sat:
        # Fixed source fixtures, synchronous reset, one acceptedinput, stalledoutput.
        # Yosys SAT time2 acceptance reaches CLASSIFYtime3 and SCANtime4.
        select=[c for c in cases if c['name'] in ('clean','check1','data0',f'data{args.g-1}','twoDATA','DATA_CHECK1')]
        script='read_verilog core.v;prep -top secded_serial -flatten;memory_map;opt;design -save serial_template;'
        for c in select:
            T=4 if c['steps']==0 else c['steps']+4
            script+=f"design -load serial_template;connect -set raw {meta['raw_bits']}'h{c['packed']:x};opt;sat -seq {T} -set-init-zero -set rst 0 -set-at 1 rst 1 -set in_valid 0 -set-at 2 in_valid 1 -set out_ready 0 -set raw {meta['raw_bits']}'h{c['packed']:x} -prove out_valid 1 -prove status {c['status']} -prove location {c['location']} -prove error_value {meta['internal_bits']}'h{c['error_value']&((1<<meta['internal_bits'])-1):x} -prove-skip {T-1} -verify;"
        (out/'verify_serial.ys').write_text(script.replace(';','\n')+'\n');rc,log,seconds=run_yosys(script,out);(out/'verify_serial.log').write_text(log)
        if rc:raise RuntimeError(log[-3000:])
        result.update(serial_SAT_status='PASS_FIXED_INPUT_SPECIALIZATION',serial_SAT_cases=len(select),serial_SAT_wall_seconds=seconds,serial_SAT_scope='raw input tied and constant-folded separately per fixture; full synchronous FSM then bounded SAT to expectedresponse; not universalproof')
    if args.synth:
        for top in ('secded_parallel','secded_serial'):
            script=f'read_verilog core.v;synth -noabc -flatten -top {top};opt;tee -o {top}_stat.json stat -json;'
            (out/f'{top}_synth.ys').write_text(script.replace(';','\n')+'\n');rc,log,seconds=run_yosys(script,out);(out/f'{top}_synth.log').write_text(log)
            if rc:raise RuntimeError(log[-3000:])
            stat=json.loads((out/f'{top}_stat.json').read_text());result['syntheses'].append({'top':top,'wall_seconds':seconds,'stat':stat})
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':'PASS','g':args.g,'family':args.family,'combSAT':len(cases),'serialSAT':result['serial_SAT_cases'],'syntheses':len(result['syntheses'])}))


if __name__=='__main__':main()
