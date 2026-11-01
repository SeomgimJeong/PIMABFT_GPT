"""Actual Icarus protocol/arithmetic tests and technology-independent Yosys counts.

Generic one-bit cells are counts, not square micrometres, slack or calibrated GHz.
The generated common-width interface conservatively overbounds ragged tuples.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, math, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from rtl.generate import build_spec, generate

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);p=path.with_name(path.name+'.writing');p.write_text(json.dumps(value,indent=2)+'\n');p.replace(path)

def reference(spec,raw,widths=None):
    K=spec['K'];g=spec['g'];r=spec['r'];w=spec['word_w'];s=[sum(a*b for a,b in zip(row,raw[:g]))-raw[g+i] for i,row in enumerate(K)]
    if not any(s):return raw,0,False,0
    H=list(zip(*K))+[tuple(-int(a==j) for a in range(r)) for j in range(r)]
    for z,(support,pivots,adj,d) in enumerate(spec['solvers'],1):
        nums=[sum(row[j]*s[pivots[j]] for j in range(len(support))) for row in adj]
        if any(n%d or n//d==0 for n in nums):continue
        errors=[n//d for n in nums]
        if any(sum(H[col][a]*errors[j] for j,col in enumerate(support))!=s[a] for a in range(r)):continue
        candidate=list(raw)
        for c,e in zip(support,errors):candidate[c]-=e
        assert all(sum(a*b for a,b in zip(row,candidate[:g]))==candidate[g+i] for i,row in enumerate(K))
        widths=widths or [w]*len(candidate)
        unm=any(not -(1<<(b-1))<=v<(1<<(b-1)) for v,b in zip(candidate,widths))
        return raw if unm else candidate,1,unm,z
    return raw,2,False,len(spec['solvers'])

def vectors(spec):
    rng=random.Random(3103+spec['t']*100+spec['g']);g=spec['g'];r=spec['r'];w=spec['word_w'];roles=g+r
    data=[(-1)**i*(i+1) for i in range(g)];clean=data+[sum(a*b for a,b in zip(row,data)) for row in spec['K']]
    out=[('clean',clean),('zero',[0]*roles)]
    # Every correctable support: data-only, check-only, mixed. Two signs plus
    # multi-bit integer errors. Exact decoding may miscorrect outside the radius.
    for size in range(1,spec['t']+1):
        for support in itertools.combinations(range(roles),size):
            for sign in (-1,1):
                v=list(clean)
                for i,c in enumerate(support):v[c]+=sign*(17+i*2)
                out.append(('support_'+','.join(map(str,support)),v))
    for k in range(96):out.append(('arbitrary_received', [rng.randrange(-(1<<(w-1)),1<<(w-1)) for _ in range(roles)]))
    for sign in (-1,1):
        for c in range(roles):
            raw=[0]*roles;raw[c]=(-(1<<(w-1))) if sign<0 else ((1<<(w-1))-1);out.append(('boundary',raw))
    # Deliberate valid singleton syndrome whose implied candidate may exceed a
    # physical word. Search bounded deterministic arbitrary words, never gold.
    for k in range(12000):
        v=[rng.randrange(-(1<<(w-1)),1<<(w-1)) for _ in range(roles)]
        ans=reference(spec,v)
        if ans[2]:out.append(('unmaterializable',v));break
    # Width metadata is per-node and per-role. Force a legal received tuple whose
    # decoded value fits the40-bit transport but overflows the28-bit data word.
    if w>=32:
        native_width=28;limit=1<<(native_width-1);candidate=[0]*g;candidate[0]=limit;candidate[1]=-limit
        candidate += [sum(a*b for a,b in zip(row,candidate)) for row in spec['K']]
        raw=list(candidate);raw[0]-=1;out.append(('native_width_overflow',raw))
    return out

def validate(out,g=4,t=1,word_width=40,depth=16,pipelined=True,timeout=180):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);generate(out,g,t,word_width,depth,pipelined);s=build_spec(g,t,word_width)
    vs=vectors(s);R=s['roles'];W=s['word_w'];bits=R*W
    native_widths=[28]*g
    for row in s['K']:
        lo=sum(c*(-128 if c>0 else 127) for c in row);hi=sum(c*(127 if c>0 else -128) for c in row);b=1
        while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
        native_widths.append(b+20)
    widths=[native_widths if name=='native_width_overflow' else [W]*R for name,_ in vs]
    expected=[reference(s,v,width) for (_,v),width in zip(vs,widths)]
    if W>=32:assert expected[-1][1]==1 and expected[-1][2],expected[-1]
    def pack(row):return sum((v&((1<<W)-1))<<(i*W) for i,v in enumerate(row))
    (out/'vectors.hex').write_text(''.join(f'{pack(v):0{(bits+3)//4}x}\n' for _,v in vs))
    (out/'expected.hex').write_text(''.join(f'{pack(v):0{(bits+3)//4}x}\n' for v,_,_,_ in expected))
    (out/'expected_status.hex').write_text(''.join(f'{state | (int(unm)<<2) | (steps<<3):x}\n' for _,state,unm,steps in expected))
    (out/'widths.hex').write_text(''.join(f'{sum(b<<(i*6) for i,b in enumerate(width)):x}\n' for width in widths))
    n=len(vs);tb=f'''module tb;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0,orr=0,ack=0;wire ir,ov;reg [{bits-1}:0] it;wire [{bits-1}:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 reg [{bits-1}:0] vec[0:{n-1}],exp[0:{n-1}];reg[{R*6-1}:0] widthvec[0:{n-1}],iw;reg[63:0] stat[0:{n-1}];integer sent=0,got=0,cycle=0,accepted[0:{n-1}],fail=0;
 service_top dut(clk,rst,iv,ir,it,iw,ov,orr,ack,ot,state,unm,steps);
 initial begin $readmemh("vectors.hex",vec);$readmemh("expected.hex",exp);$readmemh("expected_status.hex",stat);$readmemh("widths.hex",widthvec);repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)begin iv=(sent<{n});if(sent<{n})begin it=vec[sent];iw=widthvec[sent];end orr=((cycle%7)!=2 && (cycle%7)!=3);ack=((cycle%11)>2);end
 always @(posedge clk)if(!rst)begin cycle=cycle+1;
 if(iv&&ir)begin accepted[sent]=cycle;sent=sent+1;end
 if(ov&&orr&&((state!=1)||unm||ack))begin
 if(ot!==exp[got] || state!==stat[got][1:0] || unm!==stat[got][2] || steps!==stat[got][34:3])begin $display("MISMATCH %0d state%0d/%0d unm%0d/%0d steps%0d/%0d",got,state,stat[got][1:0],unm,stat[got][2],steps,stat[got][34:3]);fail=fail+1;end
 $display("RESPONSE %0d %0d %0d %0d",got,cycle-accepted[got],state,steps);got=got+1;
 if(got=={n})begin if(fail!=0)$fatal(1,"reference mismatches");$display("PASS {n} cycles%0d",cycle);$finish;end end
 if(cycle>{n*(len(s['solvers'])+30)*20})$fatal(1,"backpressure deadlock");end
endmodule
'''
    (out/'tb.sv').write_text(tb)
    start=time.monotonic();cp=subprocess.run(['iverilog','-g2012','-s','tb','-o','sim','service.sv','tb.sv'],cwd=out,text=True,capture_output=True,timeout=timeout)
    (out/'compile.log').write_text(cp.stdout+cp.stderr)
    if cp.returncode:raise RuntimeError(cp.stderr)
    cp=subprocess.run(['vvp','sim'],cwd=out,text=True,capture_output=True,timeout=max(1,timeout-(time.monotonic()-start)))
    (out/'simulation.log').write_text(cp.stdout+cp.stderr)
    if cp.returncode or f'PASS {n} ' not in cp.stdout:raise RuntimeError(cp.stdout[-3000:]+cp.stderr)
    responses=[]
    for line in cp.stdout.splitlines():
        if line.startswith('RESPONSE '):
            _,i,lat,state,steps=line.split();responses.append(dict(case=int(i),cycles=int(lat),status=int(state),steps=int(steps)))
    by={}
    for state in (0,1,2):
        v=[x['cycles'] for x in responses if x['status']==state];by[str(state)]=dict(n=len(v),min=min(v) if v else None,max=max(v) if v else None)
    receipt=dict(status='PASS',g=g,t=t,word_width=W,int_width=s['int_w'],queue_entries=depth,style='pipelined_normal_shared_alarm' if pipelined else 'time_shared',
      cases=n,every_correctable_support=True,arbitrary_received_words=96,boundary_cases=2*R,unmaterializable_cases=sum(e[2] for e in expected),
      DUE_cases=sum(e[1]==2 for e in expected),out_of_radius_reference_semantics=True,
      backpressure='periodic2cycleslowper7;finite ring;ordered full tuple responses; every output compared',
      observed_response_latency_cycles_including_queueing=by,source_sha256=sha(out/'service.sv'),
      elapsed_seconds=time.monotonic()-start,simulator=subprocess.run(['iverilog','-V'],text=True,capture_output=True).stdout.splitlines()[0])
    atomic(out/'validation.json',receipt);return receipt

def calibrate(out,timeout=60):
    """Measure functional-cycle II/response; this is not frequency closure."""
    out=Path(out);s=json.loads((out/'spec.json').read_text());R=s['roles'];W=s['word_w'];bits=R*W
    packed_width=sum(W<<(i*6) for i in range(R))
    tb=f'''module tbcal;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0;wire ir,ov;wire[{bits-1}:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 integer sent=0,got=0,cycle=0,first=-1,last=-1,accepted[0:63];
 service_top dut(clk,rst,iv,ir,{bits}'d0,{R*6}'d{packed_width},ov,1'b1,1'b1,ot,state,unm,steps);
 initial begin repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)iv=(sent<64);
 always @(posedge clk)if(!rst)begin cycle=cycle+1;if(iv&&ir)begin accepted[sent]=cycle;sent=sent+1;end
 if(ov)begin if(state!=0||ot!=0||unm)$fatal(1,"normal calibration bad state");if(first<0)begin first=cycle;$display("FIRST_LAT %0d",cycle-accepted[got]);end last=cycle;got=got+1;
 if(got==64)begin $display("NORMAL_II_SUM %0d",last-first);$display("CALPASS");$finish;end end if(cycle>100000)$fatal(1,"calibration timeout");end
endmodule
'''
    (out/'tbcal.sv').write_text(tb);cp=subprocess.run(['iverilog','-g2012','-s','tbcal','-o','cal_sim','service.sv','tbcal.sv'],cwd=out,text=True,capture_output=True,timeout=timeout)
    if cp.returncode:raise RuntimeError(cp.stderr)
    cp=subprocess.run(['vvp','cal_sim'],cwd=out,text=True,capture_output=True,timeout=timeout);(out/'calibration.log').write_text(cp.stdout+cp.stderr)
    if cp.returncode or 'CALPASS' not in cp.stdout:raise RuntimeError(cp.stdout)
    fields={line.split()[0]:float(line.split()[1]) for line in cp.stdout.splitlines() if line.startswith(('FIRST_LAT ','NORMAL_II_SUM '))}
    exact=build_spec(s['g'],s['t'],W);raws=[[0]*R]
    for col in (0,R-1):
        v=[0]*R;v[col]=1;raws.append(v)
    rng=random.Random(3103)
    for _ in range(256):
        v=[rng.randrange(-100,101) for _ in range(R)]
        if reference(exact,v)[1]==2:raws.append(v);break
    expected=[reference(exact,v) for v in raws];n=len(raws)
    packed=[sum((v&((1<<W)-1))<<(i*W) for i,v in enumerate(row)) for row in raws]
    assignments=''.join(f'vec[{i}]={bits}\'h{v:x};expected_steps[{i}]={expected[i][3]};expected_status[{i}]={expected[i][1]};' for i,v in enumerate(packed))
    coretb=f'''module tbcore;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0;wire ir,ov;reg[{bits-1}:0] it;wire[{bits-1}:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 reg[{bits-1}:0]vec[0:{n-1}];integer expected_steps[0:{n-1}],expected_status[0:{n-1}],sent=0,got=0,cycle=0,accepted[0:{n-1}],wanted;
 exact_decoder dut(clk,rst,iv,ir,it,{R*6}'d{packed_width},ov,1'b1,ot,state,unm,steps);
 initial begin {assignments} repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)begin iv=(sent<{n});if(sent<{n})it=vec[sent];end
 always @(posedge clk)if(!rst)begin cycle=cycle+1;if(iv&&ir)begin accepted[sent]=cycle;if(sent>0&&cycle-accepted[sent-1]!=(expected_status[sent-1]==0?4:expected_steps[sent-1]+4))$fatal(1,"core II differs");sent=sent+1;end
 if(ov)begin wanted=(expected_status[got]==0?3:expected_steps[got]+3);if(state!=expected_status[got]||steps!=expected_steps[got]||cycle-accepted[got]!=wanted)$fatal(1,"core response rule differs");got=got+1;if(got=={n})begin $display("CORECALPASS");$finish;end end if(cycle>100000)$fatal(1,"corecal timeout");end
 endmodule
'''
    (out/'tbcore.sv').write_text(coretb);cp=subprocess.run(['iverilog','-g2012','-s','tbcore','-o','corecal_sim','service.sv','tbcore.sv'],cwd=out,text=True,capture_output=True,timeout=timeout)
    if cp.returncode:raise RuntimeError(cp.stderr)
    cp=subprocess.run(['vvp','corecal_sim'],cwd=out,text=True,capture_output=True,timeout=timeout);(out/'core_calibration.log').write_text(cp.stdout+cp.stderr)
    if cp.returncode or 'CORECALPASS' not in cp.stdout:raise RuntimeError(cp.stdout)
    receipt=dict(status='PASS_FUNCTIONAL_CYCLE_CALIBRATION',g=s['g'],t=s['t'],word_width=W,style=s['style'],
      normal_clean_requests=64,normal_response_latency_first_cycles=fields['FIRST_LAT'],normal_observed_II_cycles=fields['NORMAL_II_SUM']/63,
      alarm_core_response_rule_cycles='supports_tried+3 (same generated FSM; individual mixed trace responses separately validated)',
      alarm_core_initiation_rule_cycles='supports_tried+4 (nonpreemptive shared core)',source_sha256=sha(out/'service.sv'),
      core_isolated_calibration_cases=n,core_isolated_cases=[dict(status=v[1],supports_tried=v[3]) for v in expected],
      achieved_frequency='UNAVAILABLE_NO_PDK_TIMING',system_queue_match='MATCHED_RING_BY_TIMING_RTL_EQUIVALENCE;OTHER_MULTI_STAGE_SCENARIOS_UNMATCHED')
    assert receipt['normal_observed_II_cycles']==(1 if s['style']=='pipelined_normal_shared_alarm' else 4),receipt
    atomic(out/'calibration.json',receipt);return receipt

def calibration_reference(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);results=[]
    for pipe in (False,True):
        path=out/('pipelined' if pipe else 'shared');generate(path,g=4,t=1,word_w=40,depth=16,pipelined=pipe);results.append(calibrate(path))
    receipt=dict(status='PASS_FUNCTIONAL_CYCLE_REFERENCE',results=results,
      scope='g4 SEC common40 reference; generated FSM II/response law; no achieved clock or other-g area claim',
      timing_model_status='MATCHED_RING_FUNCTIONAL_CYCLES;EXTERNAL_PUM_INTERFACES_MODEL',area_match_status='MATCHED_DIGITAL_RING_ONLY_NO_PDK')
    atomic(out/'receipt.json',receipt);return receipt

SYNTH_SCRIPT='read_verilog -sv service.sv; hierarchy -check -top service_top; synth -top service_top -noabc; stat; write_json netlist.json'
PREVIOUS_RUN=HERE.parent.parent/'runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900'


def tool_details():
    exe=shutil.which('yosys');env=os.environ.copy()
    if not exe:
        local=HERE/'.tools/bin/yowasp-yosys'
        if not local.exists():local=HERE.parent.parent/'2026-10-31_pum_tree_latency_area/rtl/.tools/bin/yowasp-yosys'
        if local.exists():exe=str(local);env['PYTHONPATH']=str(local.parent.parent)
    if not exe:return None,env,dict(status='UNAVAILABLE_NO_YOSYS')
    cp=subprocess.run([exe,'-V'],env=env,capture_output=True,text=True,timeout=60)
    if cp.returncode:raise RuntimeError('Yosys version query failed: '+cp.stderr)
    version=next((v.strip() for v in cp.stdout.splitlines() if v.strip().startswith('Yosys ')),cp.stdout.strip())
    root=Path(exe).parent.parent
    wasm={str(p):sha(p) for p in root.glob('yowasp_yosys/*.wasm')}
    return exe,env,dict(status='AVAILABLE',executable=exe,executable_sha256=sha(exe),WASM_sha256=wasm,full_version=version,command=[exe,'-V'],synthesis_recipe=SYNTH_SCRIPT)


def reused_synthesis(out,g,t,pipelined,tool):
    """Reuse measured exact-SV netlists, not a code-strength interpolation."""
    if t not in (1,3) or g not in (4,8) or (t==3 and not pipelined):return None
    old=PREVIOUS_RUN/f'rtl_postmortem/rtl/g{g}_t{t}_{"pipelined" if pipelined else "shared"}'
    needed=['service.sv','spec.json','validation.json','calibration.json','synthesis.json','netlist.json','synthesis.log']
    if any(not(old/f).is_file() for f in needed):return None
    source=sha(out/'service.sv')
    if source!=sha(old/'service.sv'):return None
    prior_spec=json.loads((old/'spec.json').read_text());new_spec=json.loads((out/'spec.json').read_text())
    for field in ('g','t','r','roles','word_w','int_w','K','matrix_sha256','queue_entries','style','support_count','physical_word_fit'):
        if prior_spec.get(field)!=new_spec.get(field):return None
    check=json.loads((old/'validation.json').read_text());cal=json.loads((old/'calibration.json').read_text());area=json.loads((old/'synthesis.json').read_text())
    if check.get('status')!='PASS' or cal.get('status')!='PASS_FUNCTIONAL_CYCLE_CALIBRATION' or area.get('status')!='PASS_GENERIC':return None
    if any(v.get('source_sha256')!=source for v in (check,cal,area)):return None
    if area.get('tool_command')!=[tool['executable'],'-p',SYNTH_SCRIPT]:return None
    with (old/'synthesis.log').open() as stream:
        banner=stream.read(4096)
    historical=next((v.strip() for v in banner.splitlines() if v.strip().startswith('Yosys ')),None)
    if historical!=tool['full_version']:return None
    netpath=old/'netlist.json'
    if sha(netpath)!=area['netlist_sha256']:return None
    net=json.loads(netpath.read_text());counts={}
    def walk(name):
        for cell in net['modules'][name]['cells'].values():
            kind=cell['type']
            if kind=='$scopeinfo':continue
            if kind in net['modules']:walk(kind)
            else:counts[kind]=counts.get(kind,0)+1
    walk('service_top')
    if counts!=area['generic_cell_histogram'] or sum(counts.values())!=area['generic_one_bit_cells']:raise ValueError('old netlist primitive count mismatch')
    result=dict(area,status='REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH',original_synthesis_status='PASS_GENERIC',new_synthesis_performed=False,
      netlist_reference=str(netpath.resolve()),historical_tool_binary_sha256='UNRECORDED',current_tool=tool,
      reuse_basis='exact regenerated SV/K/spec/width/queue/style; exact recipe/full logged tool version; existing netlist SHA and recursive primitive recount',
      historical_receipts={name:dict(path=str((old/name).resolve()),sha256=sha(old/name)) for name in needed if name not in ('netlist.json','synthesis.log')},
      historical_synthesis_log=dict(path=str((old/'synthesis.log').resolve()),sha256=sha(old/'synthesis.log')),
      netlist_duplicated=False,new_MC_samples=0)
    atomic(out/'reused_synthesis.json',result);return result

def synthesize(out,timeout=180):
    out=Path(out);exe,env,tool=tool_details()
    if not exe:return tool
    script=SYNTH_SCRIPT
    start=time.monotonic()
    try:cp=subprocess.run([exe,'-p',script],cwd=out,env=env,text=True,capture_output=True,timeout=timeout)
    except subprocess.TimeoutExpired as e:
        (out/'synthesis.log').write_text((e.stdout or b'').decode(errors='replace') if isinstance(e.stdout,bytes) else e.stdout or '')
        receipt=dict(status='PARTIAL_SYNTHESIS_TIMEOUT',timeout_seconds=timeout,source_sha256=sha(out/'service.sv'),cell_area_um2='UNAVAILABLE_NO_PDK',slack='UNAVAILABLE_NO_PDK');atomic(out/'synthesis.json',receipt);return receipt
    (out/'synthesis.log').write_text(cp.stdout+cp.stderr)
    if cp.returncode:receipt=dict(status='UNAVAILABLE_SYNTHESIS_FAILED',reason=cp.stderr[-2000:])
    else:
        net=json.loads((out/'netlist.json').read_text());counts={};components={}
        def walk(module,mult=1):
            local={}
            for c in net['modules'][module]['cells'].values():
                kind=c['type']
                if kind=='$scopeinfo':continue # source provenance metadata, not hardware
                if kind in net['modules']:walk(kind,mult)
                else:counts[kind]=counts.get(kind,0)+mult;local[kind]=local.get(kind,0)+mult
            components[module]=local
        walk('service_top')
        unsupported=[k for k in counts if not k.startswith('$_')]
        receipt=dict(status='PASS_GENERIC' if not unsupported else 'INCOMPLETE_COARSE_CELLS',generic_one_bit_cells=sum(counts.values()),generic_cell_histogram=counts,component_cell_histograms=components,
          register_cells=sum(v for k,v in counts.items() if 'DFF' in k),unmapped_coarse_cells=unsupported,
          unit='Yosys internal one-bit primitives after synth -noabc; unweighted count, no library area ratio',
          cell_area_um2='UNAVAILABLE_NO_PDK',slack='UNAVAILABLE_NO_PDK',clock_target='500/1000MHz MODEL scenarios; no timing closure claim',
          netlist_sha256=sha(out/'netlist.json'))
    receipt.update(current_tool=tool,new_synthesis_performed=True,elapsed_seconds=time.monotonic()-start,source_sha256=sha(out/'service.sv'),tool_command=[exe,'-p',script]);atomic(out/'synthesis.json',receipt);return receipt

def synthesis_budget(t,absolute_deadline,remaining_variants,now=None):
    now=time.time() if now is None else now
    maximum=600 if int(t)>=2 else 180
    remaining_reserve=30*max(0,int(remaining_variants));analysis_reserve=30
    cap=max(0,int(min(maximum,absolute_deadline-now-remaining_reserve-analysis_reserve)))
    return dict(tool_cap_seconds=cap,maximum_seconds=maximum,reserve_remaining_variants_seconds=remaining_reserve,
                reserve_local_analysis_seconds=analysis_reserve,original_absolute_deadline_epoch=absolute_deadline,
                single_attempt=True,automatic_retry=False)

def _run(root,absolute_deadline,profiles_or_scenarios=None):
    root=Path(root);out=root/'rtl';out.mkdir(parents=True,exist_ok=True);results=[]
    if (out/'receipt.json').exists():raise ValueError('immutable RTL run receipt already exists; use a new authorized run root')
    if profiles_or_scenarios is None:
        profiles_or_scenarios=[]
        for stage in ('confirmation','refinement','pilot'):
            path=root/stage/'plan.json'
            if path.exists():profiles_or_scenarios.extend(json.loads(path.read_text()).get('jobs',[]))
    requested=profiles_or_scenarios.get('jobs',[]) if isinstance(profiles_or_scenarios,dict) else profiles_or_scenarios
    actual_profiles=[];seen=set()
    for item in requested or []:
        profile=item.get('profile',item)
        if int(profile.get('g',0)) not in (4,8):continue
        key=hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        if key not in seen:actual_profiles.append(profile);seen.add(key)
    # Six exact-source legacy netlists then four genuinely new DEC variants.
    # TEC keeps pipelined normal/shared alarm; no unmeasured shared-TEC claim.
    cases=[(g,t,40,pipe) for g in (4,8) for t,pipe in ((1,False),(1,True),(3,True))]
    cases += [(g,2,40,pipe) for pipe in (True,False) for g in (4,8)]
    exe,env,tool=tool_details();atomic(out/'tool_inventory.json',tool)
    width_contract=[]
    for t,groups in ((1,(2,4,8,16,32,64)),(2,(2,4,8,16,32,64)),(3,(2,4,8))):
        for g in groups:
            s=build_spec(g,t,40);widths=[28]*g
            for row in s['K']:
                lo=sum(c*(-128 if c>0 else 127) for c in row);hi=sum(c*(127 if c>0 else -128) for c in row);b=1
                while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
                widths.append(b+20)
            assert max(widths)<=63
            if max(widths)>40:s=build_spec(g,t,max(widths))
            width_contract.append(dict(g=g,t=t,root_terms=4096,role_widths=widths,transport_envelope=40 if max(widths)<=40 else max(widths),g4_g8_common40_only=max(widths)<=40,solver_internal_width=s['int_w'],syndrome_abs_bounds=s['syndrome_abs_bounds'],numerator_abs_bound=s['numerator_abs_bound'],candidate_abs_bound=s['candidate_abs_bound'],recheck_abs_bound=s['recheck_abs_bound']))
    atomic(out/'width_contract.json',dict(status='PASS_ARBITRARY_RECEIVED_BOUND',profiles=width_contract,physical_fit='dynamic per-request/per-role widths, not common40-bit clamp'))
    for index,(g,t,w,pipe) in enumerate(cases):
        if time.time()+30>=absolute_deadline:break
        directory=out/f'g{g}_t{t}_{"pipelined" if pipe else "shared"}'
        try:
            check=validate(directory,g,t,w,16,pipe,timeout=max(1,min(180,absolute_deadline-time.time()-5)))
            calibration=calibrate(directory,timeout=max(1,min(60,absolute_deadline-time.time()-5)))
            budget=synthesis_budget(t,absolute_deadline,len(cases)-index-1)
            area=reused_synthesis(directory,g,t,pipe,tool)
            if area is None:area=synthesize(directory,timeout=budget['tool_cap_seconds']) if budget['tool_cap_seconds']>0 else dict(status='NOT_RUN_BUDGET',source_sha256=sha(directory/'service.sv'))
            area.update(budget);atomic(directory/'synthesis.json',area)
            results.append(dict(validation=check,calibration=calibration,synthesis=area,path=str(directory.relative_to(root)),
              area_match_status='MATCHED_RTL_RING_STYLE_AND_CAPACITY;EXTERNAL_PUM_INTERFACES_MODEL',joint_latency_area_certificate=False))
        except Exception as e:
            results.append(dict(status='FAILED',reason=str(e),g=g,t=t,style='pipelined_normal_shared_alarm' if pipe else 'time_shared',path=str(directory.relative_to(root))));break
    receipt=dict(status='DONE_GENERIC' if len(results)==len(cases) and all(x.get('validation',{}).get('status')=='PASS' and x.get('synthesis',{}).get('status') in ('PASS_GENERIC','REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH') for x in results) else 'RTL_PARTIAL',
      results=results,technology='GENERIC_UNWEIGHTED_YOSYS_PRIMITIVES',silicon_area_um2='UNAVAILABLE_NO_PDK',slack='UNAVAILABLE_NO_PDK',
      source_producer_area='PUM source/check mapping is reported separately in timing model; no DRAM-array area available',
      queue_control_included=True,physical_shape='common WORD_W signed envelope; arbitrary input bound validated',
      requested_variants=[dict(g=g,t=t,word_width=w,pipelined=pipe) for g,t,w,pipe in cases],completed_variants=len(results),
      parameter_scaling='replication must use actual frozen scenario lanes and queue_entries; bare core area is not total system area')
    rows=[]
    for g,t,w,pipe in cases:
        style='pipelined_normal_shared_alarm' if pipe else 'time_shared';entry=next((v for v in results if (v.get('validation',{}).get('g',v.get('g'))==g and v.get('validation',{}).get('t',v.get('t'))==t and v.get('validation',{}).get('style',v.get('style'))==style)),{})
        area=entry.get('synthesis',{});cal=entry.get('calibration',{});profiles=[p for p in actual_profiles if int(p['g'])==g and int(p.get('t',1))==t]
        keys=[hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':')).encode()).hexdigest() for p in profiles] or ['REFERENCE_ONLY']
        for key in keys:
            rows.append(dict(profile_key=key,g=g,t=t,code={1:'SEC',2:'DEC',3:'TEC'}[t],scenario_id='rtl_ring_pipelined_v1_q16' if pipe else 'rtl_ring_shared_v1_q16',
              style=style,transport_word_width=w,logical_width_policy='per-request/per-role metadata; actual physical node fit',queue_entries=16,instances=1,
              status=area.get('status','FAILED_VALIDATION_OR_TOOL' if entry.get('status')=='FAILED' else 'NOT_RUN_BUDGET'),reason=entry.get('reason'),generic_one_bit_cells=area.get('generic_one_bit_cells'),register_cells=area.get('register_cells'),
              component_cell_histograms=area.get('component_cell_histograms'),synthesis_tool_cap_seconds=area.get('tool_cap_seconds'),normal_latency_first_cycles=cal.get('normal_response_latency_first_cycles'),normal_II_cycles=cal.get('normal_observed_II_cycles'),
              alarm_latency_rule=cal.get('alarm_core_response_rule_cycles'),alarm_II_rule=cal.get('alarm_core_initiation_rule_cycles'),service_calibration_status=cal.get('status','UNAVAILABLE'),
              area_match_status=entry.get('area_match_status','UNAVAILABLE'),joint_latency_area_certificate=False,matched_digital_service_only=True,
              area_unit='UNWEIGHTED_YOSYS_GENERIC_ONE_BIT_PRIMITIVES',technology_corner='GENERIC_NO_PDK',cell_area_um2='UNAVAILABLE',slack_ns='UNAVAILABLE',achieved_clock_MHz='UNAVAILABLE',
              external_PUM_capture_writeback_interface_area='UNAVAILABLE',new_synthesis_performed=area.get('new_synthesis_performed',False),reuse_basis=area.get('reuse_basis'),netlist_reference=area.get('netlist_reference'),netlist_sha256=area.get('netlist_sha256'),historical_tool_binary_sha256=area.get('historical_tool_binary_sha256'),current_tool=area.get('current_tool',tool),source_sha256=area.get('source_sha256'),path=entry.get('path')))
    from timing.replay import write_csv
    write_csv(out/'area.csv',rows);receipt['area_rows']=rows
    atomic(out/'receipt.json',receipt);return receipt

def run(root,absolute_deadline,profiles_or_scenarios=None):
    if profiles_or_scenarios is None:
        requested=[]
        for stage in ('confirmation','refinement','pilot'):
            path=Path(root)/stage/'plan.json'
            if path.exists():requested.extend(json.loads(path.read_text()).get('jobs',[]))
    else:requested=profiles_or_scenarios.get('jobs',[]) if isinstance(profiles_or_scenarios,dict) else profiles_or_scenarios
    from .guard import run as guarded_run
    return guarded_run(root,absolute_deadline,requested)


def selftest():
    with tempfile.TemporaryDirectory(prefix='pim_rtl_test_') as d:
        results=[]
        for t,p in ((1,False),(1,True),(2,False),(2,True),(3,True)):
            directory=Path(d)/f't{t}_{p}';v=validate(directory,g=2,t=t,word_width=8,depth=4,pipelined=p);v['calibration']=calibrate(directory);results.append(v)
    return dict(status='PASS',results=results)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--run',type=Path);p.add_argument('--seconds',type=int,default=900);a=p.parse_args()
    print(json.dumps(selftest() if a.selftest else run(a.run,time.time()+a.seconds),indent=2))
