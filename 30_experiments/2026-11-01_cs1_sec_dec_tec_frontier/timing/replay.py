"""Dependency/finite-buffer MODEL replay. No native command or silicon timing claim."""
from __future__ import annotations
import argparse, concurrent.futures, csv, gzip, hashlib, json, math, multiprocessing, os, subprocess, sys, tempfile, time
from collections import deque
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
RESOURCE_NAMES=('PUM','capture','normal','alarm','feedback','PUM_writeback_shared_issue')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    part=path.with_name(path.name+'.writing');part.write_text(json.dumps(value,indent=2)+'\n');part.replace(path)

def write_csv(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);part=path.with_name(path.name+'.writing')
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with part.open('w',newline='') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n');writer.writeheader()
        for row in rows:writer.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    part.replace(path)

def prepare(build_dir=None):
    build=Path(build_dir or HERE.parent/'build/timing');build.mkdir(parents=True,exist_ok=True)
    binary=build/'scheduler';source=HERE/'scheduler.cpp';key=sha(source)
    receipt=build/'build.json'
    if not(binary.exists() and receipt.exists() and json.loads(receipt.read_text()).get('source_sha256')==key):
        subprocess.run(['g++','-O3','-std=c++17',str(source),'-o',str(binary)],check=True,capture_output=True)
        atomic(receipt,dict(source_sha256=key,binary_sha256=sha(binary)))
    return dict(binary=str(binary.resolve()),binary_sha256=sha(binary),source_sha256=key)

def scenarios():
    # Four predeclared sensitivity points; not calibrated hardware. Resource queues
    # count ALL outstanding requests, including completed responses held by pressure.
    out=[]
    for name,v,a,q,mhz in [('pipeline_v1_r1_q16',1,1,16,500),('pipeline_v4_r2_q64',4,2,64,500),('pipeline_v16_r4_q256',16,4,256,1000),('pipeline_v64_r4_q256',64,4,256,1000)]:
        out.append(dict(id=name,tier='MODEL',clock_MHz=mhz,verification_lanes=v,repair_lanes=a,queue_entries=q,
          resources=[dict(lanes=16,capacity=64,II=1,latency=1),dict(lanes=4,capacity=q,II=1,latency=4),
                     dict(lanes=v,capacity=q,II=1,latency=1),dict(lanes=a,capacity=q,II=1,latency=1),
                     dict(lanes=4,capacity=q,II=1,latency=4),dict(lanes=16,capacity=q,II=1,latency=1)],
          pum_bit_sites_per_cycle_per_lane=64,normal_weighted_terms_per_issue=0,interface_bytes_per_issue=16,source_weighted_term_bit_sites=128,
          source_mapping='W/R pre-generation charged as integer weighted terms on same PUM bit-site service budget; no free checksum lane',
          data_mapping='fixed DATA row PU=floor(row/ceil(M/activePUs)), activePUs=min(16,max(1,M//64)); protected g+check tasks pinned same PU; M0 full-row broadcast GANG across all active PUs',
          native_timing='NATIVE_TIMING_UNAVAILABLE',silicon_timing='UNAVAILABLE_NO_PDK'))
        out[-1].update(service_calibration_status='G4_REFERENCE_FUNCTIONAL_CYCLE_RULE_ONLY;_OTHER_G_MODEL_UNTIL_MATCHED_RTL',
          normal_latency_cycles=1,normal_II_cycles=1,alarm_nonpreemptive_cycles='actual_solver_supports_tried+4',
          area_match_status='UNMATCHED_MODEL_STAGE_QUEUES_VS_RTL_RING',joint_latency_area_certificate=False)
    matched=dict(out[0]);matched.update(id='rtl_ring_pipelined_v1_q16',digital_topology='rtl_single_outstanding_ring',rtl_style='pipelined_normal_shared_alarm',
      service_calibration_status='WHOLE_RTL_RING_FUNCTIONAL_CYCLE_MATCH;FREQUENCY_UNAVAILABLE',area_match_status='MATCHED_DIGITAL_RING_REFERENCE_ONLY_EXTERNAL_PUM_INTERFACES_MODEL',joint_latency_area_certificate=False)
    shared=dict(matched);shared.update(id='rtl_ring_shared_v1_q16',rtl_style='time_shared')
    return [matched,shared,*out]

def _resources(s):return '\n'.join(f"{r['lanes']} {r['capacity']} {r['II']} {r['latency']}" for r in s['resources'])

def baseline_identity(profile,scenario):
    payload=dict(graph='canonical_full_tree_v1',M=int(profile['M']),N=int(profile['N']),
      physical_batch_rows=int(profile['M']),leaf_product_terms=1,natural_source_bits=8,
      mapping='fixed_DATA_row_contiguous_PU;full_row_SIMD_GANG_across_ALL_active_PUs_all_products_and_ALL_reductions',
      active_DATA_PUs=min(scenario['resources'][0]['lanes'],max(1,int(profile['M'])//64)),
      pum_resource=scenario['resources'][0],capture_resource=scenario['resources'][1],
      pum_bit_sites_per_cycle_per_lane=scenario['pum_bit_sites_per_cycle_per_lane'],interface_bytes_per_issue=scenario['interface_bytes_per_issue'])
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest(),payload

def _node_key(e):
    if 'first' in e:return int(e['first']),int(e['start']),int(e['terms'])
    import re
    m=re.fullmatch(r'g(\d+):n(\d+):(\d+)',str(e['node_id']))
    if not m:raise ValueError('invalid semantic node ID')
    return tuple(map(int,m.groups()))

def _read_events(path,trial_id=None,policy='P0'):
    if path is None:return []
    path=Path(path);opener=gzip.open if '.gz' in path.suffixes else open
    cfg=path.parent/'config.json'
    if cfg.exists():
        from src.events import iter_service_events
        return [v for v in iter_service_events(json.loads(cfg.read_text()),path)
                if (trial_id is None or int(v['trial_id'])==int(trial_id)) and v['policy']==policy and v['decoder_state']!=0]
    out=[]
    with opener(path,'rt') as f:
        for line in f:
            e=json.loads(line)
            if trial_id is not None and int(e.get('trial_id',e.get('trial',-1)))!=int(trial_id):continue
            if e.get('policy','P0')!=policy:continue
            # Diagnostic PASS ancestry may be present; ordinary normal service is
            # implicit, and gold-dependent diagnostics NEVER affect service.
            state=e.get('decoder_state',e.get('state',e.get('status')))
            if state in ('PASS',0,None):continue
            out.append(e)
    return out

def replay_trial(profile,events,scenario=None,build=None,policy='P0',barrier=False,timeout=600,expand_below_L=False):
    s=scenario or scenarios()[0];build=build or prepare();p=dict(profile)
    if p.get('architecture','wx_pud_hierarchical_checked_tree')!='wx_pud_hierarchical_checked_tree' or p.get('schedule','balanced_tree_growing_level_width')!='balanced_tree_growing_level_width':raise ValueError('MODEL mapping supports canonical hierarchical balanced tree only')
    if p.get('graph_version','canonical_full_tree_v1')!='canonical_full_tree_v1':raise ValueError('legacy graph timing transfer prohibited')
    M,N,g,L=(int(p[k]) for k in ('M','N','g','L'));t=int(p.get('t',1));baseline=policy=='M0'
    if expand_below_L and N&(N-1):raise ValueError('full below-L producer-node sensitivity currently power-of-two N only')
    # Fixed canonical M0 geometry independent of placement parameters.
    if baseline:g=M;L=1;t=0
    r=2*t
    if r:
        from rtl.generate import build_spec
        K=build_spec(g,t,8)['K']
        source_widths=[8]*g
        for row in K:
            lo=sum(c*(-128 if c>0 else 127) for c in row);hi=sum(c*(127 if c>0 else -128) for c in row)
            w=1
            while lo<-(1<<(w-1)) or hi>=(1<<(w-1)):w+=1
            source_widths.append(w)
    else:source_widths=[8]*g
    tail_widths=[]
    if r:
        actual=M%g or g
        for row in K:
            lo=sum(c*(-128 if c>0 else 127) for c in row[:actual]);hi=sum(c*(127 if c>0 else -128) for c in row[:actual]);w=1
            while lo<-(1<<(w-1)) or hi>=(1<<(w-1)):w+=1
            tail_widths.append(w)
    matched=s.get('digital_topology')=='rtl_single_outstanding_ring'
    lines=[f"-1 {int(barrier)} {int(matched)} {int(s.get('rtl_style')!='time_shared')} {int(expand_below_L)}",_resources(s),
           f"{M} {N} {g} {L} {g+r} {int(baseline)} {int(policy=='P0')} {s['pum_bit_sites_per_cycle_per_lane']} {s['normal_weighted_terms_per_issue'] or max(1,g*r)} {s['interface_bytes_per_issue']} {N*g*r*s['source_weighted_term_bit_sites']}",
           ' '.join(map(str,source_widths)),str(len(tail_widths))+' '+' '.join(map(str,tail_widths))]
    selected=[];due=corrected=unmaterializable=commits=0;committed_changed=0
    for e in events:
        if e.get('policy',policy)!=policy:continue
        state=e.get('decoder_state',e.get('state',e.get('status')))
        if state in ('PASS',0,None):continue
        if policy=='P0':
            due+=state in (2,'DUE');corrected+=state in (1,'CORRECTED');unmaterializable+=bool(e.get('unmaterializable'));commits+=bool(e.get('full_commit'))
            committed_changed+=int(e.get('committed_changed_fields_count',len(e.get('committed_changed_fields',[]))))
        key=_node_key(e);steps=int(e.get('solver_steps',e.get('steps',e.get('decoder_steps',0))))
        if steps<1 and policy=='P0':raise ValueError('alarm lacks positive actual solver steps')
        committed=e.get('full_commit',e.get('full_feedback',False))
        local=e.get('local_work',{});feedback=int(e.get('feedback_field_bytes',e.get('feedback_bytes',local.get('feedback_bytes',0)))) if committed else 0
        fbits=int(e.get('feedback_bits',local.get('feedback_bits',0))) if committed else 0
        if 'candidate_changed_fields_count' in e:changed=int(e['candidate_changed_fields_count'])
        else:
            changed=int(e.get('changed_data_fields',0))+int(e.get('changed_check_fields',0))
            if not changed:changed=len(e.get('changed',e.get('changed_fields',[]))) if isinstance(e.get('changed',e.get('changed_fields',[])),list) else int(e.get('changed_fields',0))
        if committed and (not feedback or not fbits):raise ValueError('full commit missing physical feedback counts')
        selected.append((*key,steps,feedback,changed,fbits))
    lines.append(str(len(selected)));lines.extend(' '.join(map(str,row)) for row in selected)
    before=time.monotonic();result=subprocess.run([build['binary']],input='\n'.join(lines)+'\n',text=True,capture_output=True,timeout=timeout)
    if result.returncode:raise RuntimeError(result.stderr)
    got=json.loads(result.stdout);got.update(tier='MODEL',policy=policy,scenario_id=s['id'],barrier='global_level' if barrier else 'group_subtree',
      nanoseconds=got['cycles']*1000/s['clock_MHz'],host_replay_seconds=time.monotonic()-before,
      alarm_invocations=len(selected) if policy=='P0' else 0,changed_fields=sum(e[-2] for e in selected),
      changed_fields_interpretation='candidate support count; committed numeric changes separately',committed_changed_fields=committed_changed,
      DUE=due,decoder_CORRECTED=corrected,feedback_unmaterializable=unmaterializable,full_tuple_commits=commits,
      source_sha256=build['source_sha256'],native_timing='NATIVE_TIMING_UNAVAILABLE',isolated_empty_queues=True,
      throughput='UNMEASURED_USE_SEPARATE_STREAM_REPLAY',critical_path='DAG_AND_RESOURCE_CONSTRAINED_MAKESPAN',
      source_generation_included=True)
    got['pum_mapping_fidelity']='FULL_PRODUCER_NODE_SERVICE_MODEL' if expand_below_L else 'BELOW_L_MACRO_SERVICE_MODEL;see tiny coarse/full sensitivity'
    got.update(service_calibration_status=s['service_calibration_status'] if policy!='M1' else 'MODEL_M1_CORRECTION_DISABLED_BYPASS_NOT_IMPLEMENTED_RTL_MODE',area_match_status=s['area_match_status'],joint_latency_area_certificate=False)
    got['matched_M0_baseline_id'],got['matched_M0_mapping']=baseline_identity(profile,s)
    got['PUM_shared_issue_utilization']=sum(got['resources'][i]['utilization'] for i in (0,5))
    if got['PUM_shared_issue_utilization']>1.000001:raise ValueError('shared PUM utilization exceeds capacity')
    for n,v in zip(RESOURCE_NAMES,got['resources']):v['name']=n
    return source_preparation(profile,got,s)

def benchmark_trial(profile,event_path=None,scenario=None,trial_id=0,build=None,policy='P0',**kwargs):
    if event_path is not None and (Path(event_path).parent/'config.json').exists():
        if trial_id is None:raise ValueError('bounded benchmark requires one fixed trial ID')
        e=_load_events(event_path,[trial_id],profile)[int(trial_id)]
    else:e=_read_events(event_path,trial_id,policy)
    return replay_trial(profile,e,scenario,build,policy,**kwargs)

def literal(nodes,resources,barrier=False):
    """Independent cycle-stepping reference for small hand/metadata DAGs."""
    n=len(nodes);children=[0]*n;remaining=[0]*n;levels=[v.get('level',0) for v in nodes]
    for x in nodes:
        if x['parent']>=0:remaining[x['parent']]+=1
    waiting=[deque() for _ in range(6)];blocked=[deque() for _ in range(6)];used=[0]*6;phase=[-1]*n
    issue=[[0]*r['lanes'] for r in resources];inflight=[];roots=deque(i for i,x in enumerate(remaining) if not x)
    done=0;now=0;level_remaining={l:levels.count(l) for l in set(levels)};deferred={l:[] for l in set(levels)}
    def accept(i,s):
        rr=s
        if used[rr]>=resources[rr]['capacity']:return False
        used[rr]+=1;waiting[rr].append(i);phase[i]=s;return True
    def advance(i,s):
        nonlocal done
        nxt=s+1
        while nxt<6 and not nodes[i]['work'][nxt]:nxt+=1
        if nxt<6:return accept(i,nxt)
        done+=1;p=nodes[i]['parent'];lev=levels[i];level_remaining[lev]-=1
        if p>=0:
            remaining[p]-=1
            if not remaining[p]:
                if barrier and level_remaining[lev]:deferred[lev].append(p)
                else:roots.append(p)
        if barrier and not level_remaining[lev]:roots.extend(deferred[lev]);deferred[lev]=[]
        return True
    while done<n:
        due=sorted(e for e in inflight if e[0]==now);inflight=[e for e in inflight if e[0]!=now]
        for _,s,i,lane in due:blocked[s].append(i)
        changed=True
        while changed:
            changed=False
            for s in range(5,-1,-1):
                while blocked[s] and advance(blocked[s][0],phase[blocked[s][0]]):blocked[s].popleft();used[s]-=1;changed=True
            while roots and used[0]<resources[0]['capacity']:accept(roots.popleft(),0);changed=True
            for s in range(5,-1,-1):
                while waiting[s]:
                    shared=0 if s==5 else s
                    lane=min(range(resources[shared]['lanes']),key=lambda j:issue[shared][j])
                    if issue[shared][lane]>now:break
                    i=waiting[s].popleft();u=nodes[i]['work'][phase[i]];r=resources[s]
                    issue[shared][lane]=now+u*r['II'];inflight.append((now+(u-1)*r['II']+r['latency'],s,i,lane));changed=True
        if done<n:now+=1
        if now>1000000:raise ValueError('literal timeout')
    return now

def literal_ring(nodes,resources,pipelined=True,barrier=False):
    # Literal cycle stepping of the actual RTL FIFO/shared decoder control.
    # Buffers1/4 and PUM physical services remain declared external MODEL units.
    n=len(nodes);remaining=[0]*n
    for x in nodes:
        if x['parent']>=0:remaining[x['parent']]+=1
    waiting=[deque() for _ in range(6)];blocked=[deque() for _ in range(6)];used=[0]*6
    issue=[[0]*v['lanes'] for v in resources];phase=[-1]*n;inflight=[];roots=deque(i for i,v in enumerate(remaining) if not v)
    ring=deque();ready=set();decoder_free=0;last_accept=-1;last_pop=-1;active=False;full=False
    level_remaining={l:sum(x['level']==l for x in nodes) for l in set(x['level'] for x in nodes)};deferred={l:[] for l in level_remaining}
    now=0;done=0
    def accept(i,s):
        nonlocal decoder_free,last_accept
        if used[s]>=resources[s]['capacity']:return False
        if s==2:
            if full or last_accept==now:return False
            used[s]+=1;phase[i]=2;ring.append(i);last_accept=now;eligible=now+1
            if not pipelined or nodes[i]['work'][3]:
                start=max(now+1,decoder_free);eligible=start+(nodes[i]['work'][3] or 4);decoder_free=eligible
            inflight.append((eligible,2,i,0));return True
        used[s]+=1;phase[i]=s;waiting[s].append(i);return True
    def advance(i,s):
        nonlocal done,last_pop,active
        nxt=s+1
        while nxt<6 and not nodes[i]['work'][nxt]:nxt+=1
        if nxt<6:return accept(i,nxt)
        done+=1
        if nodes[i]['work'][2]:assert ring[0]==i;ring.popleft();used[2]-=1;last_pop=now;active=False
        p=nodes[i]['parent'];lev=nodes[i]['level'];level_remaining[lev]-=1
        if p>=0:
            remaining[p]-=1
            if not remaining[p]:
                if barrier and level_remaining[lev]:deferred[lev].append(p)
                else:roots.append(p)
        if barrier and not level_remaining[lev]:roots.extend(deferred[lev]);deferred[lev]=[]
        return True
    while done<n:
        full=used[2]>=resources[2]['capacity']
        due=sorted(e for e in inflight if e[0]==now);inflight=[e for e in inflight if e[0]!=now]
        for _,s,i,lane in due:
            if s==2:ready.add(i)
            else:blocked[s].append(i)
        changed=True
        while changed:
            changed=False
            for s in range(5,-1,-1):
                if s==2:continue
                while blocked[s] and advance(blocked[s][0],phase[blocked[s][0]]):blocked[s].popleft();used[s]-=1;changed=True
            if ring and ring[0] in ready and not active and last_pop!=now:
                active=True
                if advance(ring[0],3):changed=True
                else:active=False
            while roots and used[0]<resources[0]['capacity']:accept(roots.popleft(),0);changed=True
            for s in range(5,-1,-1):
                while waiting[s]:
                    shared=0 if s==5 else s;lane=min(range(resources[shared]['lanes']),key=lambda j:issue[shared][j])
                    if issue[shared][lane]>now:break
                    i=waiting[s].popleft();u=nodes[i]['work'][phase[i]];r=resources[s]
                    issue[shared][lane]=now+u*r['II'];inflight.append((now+(u-1)*r['II']+r['latency'],s,i,lane));changed=True
        if done<n:now+=1
        if now>1000000:raise ValueError('literal ring timeout')
    return now

def selftest():
    import random
    b=prepare();rng=random.Random(317)
    for trial in range(80):
        levels=3;n=7;nodes=[]
        for i in range(n):nodes.append(dict(parent=(i+1)//2-1 if i else -1,level=2-int(math.log2(i+1)),work=[rng.randint(1,4),rng.randint(1,2),rng.randint(1,3),rng.randint(0,3),rng.randint(0,2),rng.randint(0,2)]))
        # No artificial gaps: zero alarm can still have feedback, advance handles it.
        resources=[dict(lanes=rng.randint(1,2),capacity=rng.randint(1,4),II=rng.randint(1,2),latency=rng.randint(2,4)) for _ in range(6)]
        resources[5]['lanes']=resources[0]['lanes'];resources[5]['II']=resources[0]['II'];resources[5]['latency']=resources[0]['latency']
        for barrier in (False,True):
            lines=[f'{n} {int(barrier)} 0 1 0',_resources(dict(resources=resources))]
            lines.extend(f"{x['parent']} {x['level']} "+' '.join(map(str,x['work'])) for x in nodes)
            p=subprocess.run([b['binary']],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
            got=json.loads(p.stdout);expected=literal(nodes,resources,barrier)
            assert got['cycles']==expected,(trial,barrier,got,expected)
            assert all(x['max_outstanding']<=x['capacity'] for x in got['resources'])
    invariants=[replay_trial(dict(M=64,N=64,g=g,L=L,t=t),[],policy='M0') for t in (1,2,3) for g in (4,8) for L in (1,4)]
    assert len({v['cycles'] for v in invariants})==len({v['matched_M0_baseline_id'] for v in invariants})==1
    implicit_geometry_selftest();integration_selftest()
    return dict(status='PASS',independent_cycle_reference_cases=160,matched_whole_RTL_Icarus_DAG_cases=8,matched_M0_3strengths_2g_2L_latency_and_ID_invariant=True,queue_saturation=True,same_cycle_ordering=True,barrier=True,zero_alarm_policy_controls_for_strengths=[1,2,3])

def profile_key(profile):
    return hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def safe_worker_count(profile,workers=1,event_bytes=0):
    available=16*1024**3
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):available=int(line.split()[1])*1024;break
    except OSError:pass
    budget=min(16*1024**3,available//4)
    nodes=math.ceil(int(profile['M'])/int(profile['g']))*(2*math.ceil(int(profile['N'])/int(profile['L']))-1)
    estimated=nodes*160+max(32*1024**2,event_bytes*8)
    return max(1,min(int(workers),int(budget*.75//estimated))),estimated,budget

def _chunks(root,stage):
    out=[]
    for path in sorted((Path(root)/stage/'jobs').glob('*/result.json')):
        result=json.loads(path.read_text())
        if result.get('status')=='PARTIAL':
            complete=set(map(int,result.get('complete_event_trial_ids',[])))
            result=dict(result,completed_trial_ids=[i for i in result.get('completed_trial_ids',[]) if int(i) in complete])
            if not result['completed_trial_ids']:continue
        elif result.get('status')!='DONE' or result.get('event_trace_complete') is False:continue
        event=path.parent/result.get('event_file',result.get('events_file','events.jsonl.gz'))
        if not event.exists():continue
        if result.get('events_sha256') and sha(event)!=result['events_sha256']:raise ValueError('event file SHA mismatch')
        out.append((path,result,event))
    return out

def _load_events(event,ids,profile=None):
    # Strict disk validation then fixed-size packed P0 alarms. Never full row dicts.
    if not (Path(event).parent/'config.json').is_file():
        raise ValueError('bounded timing requires immutable config/header/result bindings')
    from .packed import load_events
    return load_events(event,ids,profile)


def _screen_one(task):
    profile,events,scenario,build,deadline=task
    start=time.monotonic();group=replay_trial(profile,events,scenario,build,'P0',False,timeout=max(1,deadline-time.time()-2))
    if time.time()+2>=deadline:raise TimeoutError('screen deadline before global barrier replay')
    global_=replay_trial(profile,events,scenario,build,'P0',True,timeout=max(1,deadline-time.time()-1))
    return dict(group=group,global_barrier=global_,host_total_seconds=time.monotonic()-start)

def mapping_reference(build=None):
    build=build or prepare();s=scenarios()[0];main=[];macro=[]
    for g,L in ((4,1),(4,4),(8,1),(8,4)):
        p=dict(M=4096,N=4096,g=g,L=L,t=1)
        base=replay_trial(p,[],s,build,'M0');protected=replay_trial(p,[],s,build)
        assert protected['cycles']>=base['cycles']
        main.append(dict(g=g,L=L,M0_cycles=base['cycles'],clean_P0_cycles=protected['cycles'],baseline_id=base['matched_M0_baseline_id'],active_DATA_PUs=base['active_DATA_PUs']))
    assert len({v['baseline_id'] for v in main})==len({v['M0_cycles'] for v in main})==1
    for t in (1,2,3):
        for L in (1,2,4):
            p=dict(M=64,N=8,g=4,L=L,t=t)
            coarse=replay_trial(p,[],s,build);full=replay_trial(p,[],s,build,expand_below_L=True)
            assert coarse['pum_arithmetic_bit_sites']==full['pum_arithmetic_bit_sites']
            macro.append(dict(g=4,t=t,L=L,macro_cycles=coarse['cycles'],full_node_cycles=full['cycles'],pum_bit_sites=coarse['pum_arithmetic_bit_sites'],
              difference_percent=100*(coarse['cycles']/full['cycles']-1)))
    return dict(status='PASS_FIXED_DATA_PU_AND_GANG_M0',main_2g_2L=main,tiny_macro_vs_full_node=macro,
      DATA_mapping='4K rows map contiguously256rows/PU; g+K roles remain on same PU; M0 fullrow broadcast gangs all16 PUs',
      scope='PUM MACRO_SERVICE_MODEL; source widths and all operation counts exact; below-L macro timing sensitivity measured, not native lowering')

def source_preparation(profile,value,scenario):
    """Separate healthy R=KW setup proxy and fixed-W reuse sensitivity.

    The source generation model uses the declared weighted-term bit-site service
    parameter, not an alleged exact lowering of constant multipliers.
    """
    policy=value.get('policy','P0');t=0 if policy=='M0' else int(profile.get('t',1));M,N=int(profile['M']),int(profile['N'])
    prefix=int(value.get('source_generation_prefix_cycles',0));clock=float(scenario['clock_MHz'])
    value['service_calibration_status']='MODEL_NO_CHECK_CANONICAL_BASELINE' if policy=='M0' else 'MODEL_M1_CORRECTION_DISABLED_BYPASS_NOT_IMPLEMENTED_RTL_MODE' if policy=='M1' else scenario['service_calibration_status']
    value['area_match_status']='NO_ABFT_SERVICE_BASELINE' if policy=='M0' else 'NOT_IMPLEMENTED_RTL_MODE' if policy=='M1' else scenario['area_match_status']
    value['joint_latency_area_certificate']=False
    value.update(source_generation_prefix_ns=prefix*1000/clock,source_generation_weighted_terms=M*N*2*t,
      source_generation_cost_model='PARAMETERIZED_HEALTHY_R_EQUALS_KW_WEIGHTED_TERM_PROXY_NOT_NATIVE_LOWERING',
      source_weighted_term_bit_sites=scenario['source_weighted_term_bit_sites'],
      latency_without_source_setup_ns=(value['cycles']-prefix)*1000/clock,
      fixed_W_reuse_latency_ns={str(k):(value['cycles']-prefix+prefix/k)*1000/clock for k in (1,10,100,1000)},
      fixed_W_reuse_scope='MODEL sensitivity only; quality trials still fresh independent W/x and are never pooled')
    return value


def _freeze_receipt(root,requested,scenario,build,rates,metrics,screen,calibration=None,equivalence=None,fairness=None):
    eligible=[v['profile_key'] for v in requested if rates.get(v['profile_key'],{}).get('status')=='SCREENED']
    return dict(status='FROZEN_MODEL' if len(eligible)==len(requested) else 'FROZEN_MODEL_PARTIAL_SCREEN',
      frozen_at=time.time(),scenarios=[scenario],selected_scenario_count=1,profiles=requested,eligible_profile_keys=eligible,
      predeclared_scenario_source_sha256=sha(Path(__file__)),discovery_trial_ids=list(range(16)),
      selection='fixed scenario order and fixed IDs0..15; hardware checkpoint written before screen; no heldout outcome',
      seconds_per_attempt={k:v['seconds_per_attempt'] for k,v in rates.items() if v.get('status')=='SCREENED'},profile_metrics=metrics,rates=rates,screen=screen,build=build,
      recommended_max_workers=min((v['safe_workers'] for v in rates.values() if v.get('status')=='SCREENED'),default=1),
      rtl_functional_reference=calibration,whole_rtl_ring_equivalence=equivalence,mapping_fairness=fairness,
      native_timing='NATIVE_TIMING_UNAVAILABLE',joint_latency_area_certificate=False,new_MC_samples=0)


def freeze_scenarios(root,profiles_or_jobs,absolute_deadline,workers=1,max_scenarios=1):
    """Bounded fixed16 discovery screen; partial screen never discards quality."""
    root=Path(root).resolve();out=root/'timing';out.mkdir(exist_ok=True);target=out/'frozen_hardware_scenarios.json'
    if target.exists():raise ValueError('hardware freeze already exists; immutable')
    if (root/'confirmation/plan.json').exists():raise ValueError('hardware must precede fresh heldout plan')
    build=prepare();scenario=scenarios()[0];items=profiles_or_jobs.get('jobs',[]) if isinstance(profiles_or_jobs,dict) else profiles_or_jobs
    requested=[]
    for item in items:
        p=item.get('profile',item);k=profile_key(p)
        if k not in {v['profile_key'] for v in requested}:requested.append(dict(profile_key=k,profile=p))
    rates={};metrics={};screen=[];calibration=equivalence=fairness=None
    def checkpoint():
        receipt=_freeze_receipt(root,requested,scenario,build,rates,metrics,screen,calibration,equivalence,fairness)
        atomic(target,receipt);write_csv(out/'screen_profile_metrics.csv',list(metrics.values()));return receipt
    checkpoint()
    from rtl.run import calibration_reference
    from timing.rtl_equivalence import check
    calibration=calibration_reference(out/'rtl_functional_cycle_reference');equivalence=check(build)
    fairness=mapping_reference(build);atomic(out/'mapping_fairness.json',fairness);checkpoint()
    available={};wanted={v['profile_key'] for v in requested}
    for stage in ('pilot','refinement'):
        for path,result,event in _chunks(root,stage):
            key=profile_key(result['profile']);ids=[int(i) for i in result.get('completed_trial_ids',[]) if int(i) in range(16)]
            if key in wanted:
                for tid in ids:available.setdefault(key,{})[tid]=(event,stage)
    for item in requested:
        key=item['profile_key'];p=item['profile'];locations=available.get(key,{})
        if time.time()+30>=absolute_deadline:
            rates[key]=dict(status='NOT_ALLOCATED_SCREEN_TIME_BUDGET',screened_trace_ids=[]);checkpoint();continue
        if set(locations)!=set(range(16)):
            rates[key]=dict(status='UNAVAILABLE_MISSING16_DISCOVERY_IDS',screened_trace_ids=sorted(locations));checkpoint();continue
        before=time.monotonic();traces={};by_file={}
        try:
            for tid,(event,stage) in locations.items():by_file.setdefault((event,stage),[]).append(tid)
            for (event,stage),ids in by_file.items():
                if time.time()+20>=absolute_deadline:raise TimeoutError('screen import deadline')
                started=time.monotonic();got=_load_events(event,ids,p);eh=sha(event);norm=(time.monotonic()-started)/len(ids)
                for tid,events in got.items():traces[tid]=(events,str(event.relative_to(root)),eh,stage,norm)
            safe,estimate,budget=safe_worker_count(p,workers,max(v[0].stat().st_size for v in locations.values()))
            tasks=[(p,traces[tid][0],scenario,build,absolute_deadline) for tid in range(16)];batch=time.monotonic();results=[]
            with concurrent.futures.ProcessPoolExecutor(max_workers=safe,mp_context=multiprocessing.get_context('spawn')) as pool:
                futures=[pool.submit(_screen_one,task) for task in tasks]
                for future in futures:results.append(future.result(timeout=max(1,absolute_deadline-time.time())))
            elapsed=time.monotonic()-batch
            records=[dict(profile_key=key,trial_id=i,scenario_id=scenario['id'],trace_path=traces[i][1],trace_sha256=traces[i][2],normalization_seconds_per_attempt=traces[i][4],screen_workers=safe,screen_batch_seconds=elapsed,**v) for i,v in enumerate(results)]
            screen.extend(records)
            if len(records)==16:
                # Conservatively charge real normalization + batch/process startup.
                rate=max(max(v['host_total_seconds']+v['normalization_seconds_per_attempt'] for v in records),(time.monotonic()-before)*safe/16)
                rates[key]=dict(status='SCREENED',screened_trace_ids=list(range(16)),seconds_per_attempt=rate,profile=p,safe_workers=safe,estimated_peak_bytes_per_worker=estimate,memory_budget_bytes=budget,includes='strict complete stream validation, packed normalization, process startup and P0 two barriers')
                vals=[v['group']['nanoseconds'] for v in records];base=replay_trial(p,[],scenario,build,'M0',timeout=max(1,absolute_deadline-time.time()-1));m1=replay_trial(p,[],scenario,build,'M1',timeout=max(1,absolute_deadline-time.time()-1))
                from .streaming import _quantile
                metrics[key]=dict(n=16,scenario_id=scenario['id'],profile_key=key,P0_mean_ns=sum(vals)/16,P0_P50_ns=_quantile(vals,.5),P0_P95_ns=_quantile(vals,.95),P0_P99_ns=_quantile(vals,.99),M0_mean_ns=base['nanoseconds'],M1_mean_ns=m1['nanoseconds'],P0_minus_M1_net_ns=sum(vals)/16-m1['nanoseconds'],mean_increase_percent=100*(sum(vals)/16/base['nanoseconds']-1),
                  alarm_mean=sum(v['group']['alarm_invocations'] for v in records)/16,repair_mean=sum(v['group']['decoder_CORRECTED'] for v in records)/16,full_tuple_commit_mean=sum(v['group']['full_tuple_commits'] for v in records)/16,DUE_mean=sum(v['group']['DUE'] for v in records)/16,changed_fields_mean=sum(v['group']['changed_fields'] for v in records)/16,
                  quantile_scope='DIAGNOSTIC_EXPLORATORY_N16_NO_STABLE_P99_CLAIM',tier='MODEL',service_calibration_status=scenario['service_calibration_status'],area_match_status=scenario['area_match_status'],joint_latency_area_certificate=False)
        except Exception as exc:
            rates[key]=dict(status='UNAVAILABLE_OR_PARTIAL_SCREEN',reason=type(exc).__name__+': '+str(exc),screened_trace_ids=[])
        finally:traces.clear();checkpoint()
    return checkpoint()


def _replay_chunk(task):
    path,result,event,scenario,build,destination,deadline=task
    ids=list(map(int,result.get('completed_trial_ids',[])));profile=result['profile'];jid=result.get('producer_id',result['job_id'])
    destination=Path(destination)
    if destination.exists():raise ValueError('immutable timing chunk exists')
    events=_load_events(event,ids,profile);rows=[];stopped=False;event_hash=sha(event)
    baseline={policy:replay_trial(profile,[],scenario,build,policy,timeout=max(1,deadline-time.time()-1)) for policy in ('M0','M1')}
    for tid in ids:
        if time.time()+5>=deadline:stopped=True;break
        values=[]
        for policy in ('M0','M1','P0'):
            for barrier in ((False,True) if policy=='P0' else (False,)):
                if time.time()+3>=deadline:stopped=True;break
                try:value=dict(baseline[policy]) if policy!='P0' else replay_trial(profile,events[tid],scenario,build,policy,barrier,timeout=max(1,deadline-time.time()-1))
                except subprocess.TimeoutExpired:stopped=True;break
                value.update(stage=result['stage'],job_id=jid,seed_namespace=result['seed_namespace'],profile_key=profile_key(profile),trial_id=tid,event_path=str(event),event_sha256=event_hash,
                  matched_M0_nanoseconds=baseline['M0']['nanoseconds'],matched_M1_nanoseconds=baseline['M1']['nanoseconds'],
                  increase_percent_vs_matched_M0=100*(value['nanoseconds']/baseline['M0']['nanoseconds']-1),
                  P0_minus_M1_net_critical_path_ns=value['nanoseconds']-baseline['M1']['nanoseconds'] if policy=='P0' else None,
                  net_increment_interpretation='makespan difference after overlap, not sum of repair service')
                values.append(value)
            if stopped:break
        if len(values)!=4:break
        rows.extend(values)
    part=destination.with_name(destination.name+'.writing')
    with gzip.open(part,'wt') as stream:
        for row in rows:stream.write(json.dumps(row,separators=(',',':'))+'\n')
    part.replace(destination)
    return dict(status='PARTIAL_TIME_CAP' if stopped else 'DONE',path=str(destination),records=len(rows),expected=len(ids)*4,event_sha256=event_hash)


def run_campaign(root,absolute_deadline,workers=1,profile_keys=None,stages=None):
    """Saved-event phase independent of quality; only explicitly selected producers.

    Whole producer admission occurs before replay; a runtime cap is still PARTIAL,
    never a smaller hidden timing denominator or a change to quality samples.
    """
    root=Path(root).resolve();out=root/'timing';out.mkdir(exist_ok=True);target=out/'receipt.json'
    if target.exists():raise ValueError('timing phase already completed; no automatic resume')
    build=prepare();freeze=out/'frozen_hardware_scenarios.json'
    if not freeze.exists():raise ValueError('hardware declaration from before heldout required')
    declaration=json.loads(freeze.read_text());scenario=declaration['scenarios'][0]
    stages=list(stages or (['confirmation'] if (root/'confirmation/plan.json').exists() else ['refinement']))
    wanted=set(profile_keys) if profile_keys is not None else None;profiles={};tasks=[];chunkout=out/'chunks';chunkout.mkdir(exist_ok=True)
    for stage in stages:
        for path,result,event in _chunks(root,stage):
            key=profile_key(result['profile'])
            if wanted is not None and key not in wanted:continue
            result=dict(result,stage=stage)
            profiles[(stage,result.get('producer_id',result['job_id']))]=result['profile']
            tasks.append((path,result,event,scenario,build,chunkout/(stage+'_'+path.parent.name+'.jsonl.gz'),absolute_deadline))
    safe=min([int(workers)]+[safe_worker_count(p,workers)[0] for p in profiles.values()]);safe=max(1,safe);receipts=[];not_started=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=safe,mp_context=multiprocessing.get_context('spawn')) as pool:
        pending={};remaining=iter(tasks)
        for _ in range(safe):
            task=next(remaining,None)
            if task is not None:pending[pool.submit(_replay_chunk,task)]=task
        while pending:
            done,_=concurrent.futures.wait(pending,return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                task=pending.pop(future)
                try:receipts.append(future.result())
                except Exception as exc:receipts.append(dict(status='PARTIAL',reason=type(exc).__name__+': '+str(exc),path=str(task[5])))
                if time.time()+10<absolute_deadline:
                    task=next(remaining,None)
                    if task is not None:pending[pool.submit(_replay_chunk,task)]=task
        not_started=[str(v[5]) for v in remaining]
    grouped={};identities=set()
    for path in sorted(chunkout.glob('*.jsonl.gz')):
        with gzip.open(path,'rt') as stream:
            for line in stream:
                row=json.loads(line);key=tuple(row[k] for k in ('stage','job_id','seed_namespace','profile_key','scenario_id','policy','barrier'));identity=(*key,row['trial_id'])
                if identity in identities:raise ValueError('duplicate timing identity')
                identities.add(identity);grouped.setdefault(key,[]).append(row)
    coverage=[]
    from .streaming import _quantile
    for key,rows in grouped.items():
        stage,jid,namespace,pkey,sid,policy,barrier=key;vals=[v['nanoseconds'] for v in rows];n=len(vals);first=rows[0]
        calibration='MODEL_NO_CHECK_CANONICAL_BASELINE' if policy=='M0' else 'MODEL_M1_CORRECTION_DISABLED_BYPASS_NOT_IMPLEMENTED_RTL_MODE' if policy=='M1' else scenario['service_calibration_status']
        match='NO_ABFT_SERVICE_BASELINE' if policy=='M0' else 'NOT_IMPLEMENTED_RTL_MODE' if policy=='M1' else scenario['area_match_status']
        avg=lambda label:sum(float(v[label]) for v in rows)/n
        coverage.append(dict(stage=stage,job_id=jid,seed_namespace=namespace,profile_key=pkey,scenario_id=sid,policy=policy,barrier=barrier,n=n,mean_ns=sum(vals)/n,P50=_quantile(vals,.5),P90=_quantile(vals,.9),P95=_quantile(vals,.95),P99=_quantile(vals,.99),max=max(vals),
          mean_increase_percent=avg('increase_percent_vs_matched_M0'),mean_P0_minus_M1_net_ns=avg('P0_minus_M1_net_critical_path_ns') if policy=='P0' else None,
          mean_alarm_invocations=avg('alarm_invocations'),mean_decoder_CORRECTED=avg('decoder_CORRECTED'),mean_DUE=avg('DUE'),mean_full_tuple_commits=avg('full_tuple_commits'),mean_candidate_changed_fields=avg('changed_fields'),mean_committed_changed_fields=avg('committed_changed_fields'),
          mean_source_generation_prefix_ns=avg('source_generation_prefix_ns'),mean_without_source_setup_ns=avg('latency_without_source_setup_ns'),fixed_W_reuse_mean_latency_ns={str(k):sum(v['fixed_W_reuse_latency_ns'][str(k)] for v in rows)/n for k in (1,10,100,1000)},
          source_preparation_scope=first['source_generation_cost_model'],source_weighted_terms=first['source_generation_weighted_terms'],
          mean_sum_queue_wait_cycles=sum(sum(x['queue_wait_cycles'] for x in v['resources']) for v in rows)/n,
          mean_sum_backpressure_hold_cycles=sum(sum(x['backpressure_hold_cycles'] for x in v['resources']) for v in rows)/n,
          max_queue_outstanding=max(max(x['max_outstanding'] for x in v['resources']) for v in rows),mean_PUM_shared_issue_utilization=avg('PUM_shared_issue_utilization'),
          service_calibration_status=calibration,area_match_status=match,tier='MODEL',scope='SAVED_EVENT_ACTUAL_N',native_timing='UNAVAILABLE',joint_latency_area_certificate=False,
          quantiles='EMPIRICAL_ACTUAL_N; discovery/refinement P99 is not a stable population tail guarantee',closed_loop_depth1_GEMV_per_second=n*1e9/sum(vals)))
    expected_actual=sum(len(task[1]['completed_trial_ids'])*4 for task in tasks);records=len(identities);expected=0
    for stage in stages:
        path=root/stage/'plan.json'
        if path.exists():
            for job in json.loads(path.read_text()).get('jobs',[]):
                if wanted is not None and profile_key(job['profile']) not in wanted:continue
                expected+=int(job.get('attempts',len(job.get('trial_ids',[]))))*4
    if not expected:expected=expected_actual
    receipt=dict(status='DONE_MODEL' if records==expected and expected and all(v['status']=='DONE' for v in receipts) else 'LATENCY_PARTIAL',records=records,expected=expected,expected_completed_quality_prefix_records=expected_actual,coverage=coverage,tier='MODEL',native_timing='NATIVE_TIMING_UNAVAILABLE',chunks=receipts,workers=safe,requested_workers=workers,not_started=not_started,build=build,freeze_sha256=sha(freeze),stages=stages,profile_keys=sorted(wanted) if wanted is not None else None,new_MC_samples=0)
    write_csv(out/'latency_summary.csv',coverage);atomic(target,receipt);return receipt


def integration_selftest():
    # Direct metadata schedule comparison; real stream-envelope gates are run by
    # independent validation on actual tiny backend traces, not invented headers.
    b=prepare();s=scenarios()[0]
    for t in (1,2,3):
        p=dict(M=8,N=8,g=4,L=2,t=t)
        a=replay_trial(p,[],s,b,'M0');d=replay_trial(p,[],s,b,'M1');c=replay_trial(p,[],s,b,'P0')
        assert d['cycles']==c['cycles'] and c['cycles']>=a['cycles']
        assert 'NOT_IMPLEMENTED_RTL_MODE' in d['service_calibration_status']


def implicit_geometry_selftest():
    from src.events import geometry,source_bits,code_K,local_work
    s=scenarios()[2]
    for M,N,g,L in ((5,17,4,4),(8,8,4,1),(5,8,2,4),(4,8,4,2)):
        p=dict(M=M,N=N,g=g,L=L,t=1,architecture='wx_pud_hierarchical_checked_tree',schedule='balanced_tree_growing_level_width')
        nodes=[]
        for first in range(0,M,g):
            bits=source_bits(code_K(p),min(g,M-first));geos=geometry(p,first);indices={(v['start'],v['terms']):len(nodes)+i for i,v in enumerate(geos)}
            for v in geos:
                local=local_work(p,bits,v['start'],v['terms'],v['level']);w=(sum(local.values())+63)//64
                cap=sum((b+8+(v['terms']-1).bit_length()+7)//8 for b in bits)
                nodes.append(dict(parent=indices[v['parent']] if v['parent'] else -1,level=v['level'],work=[max(1,w),(cap+15)//16,1,0,0,0]))
        for barrier in (False,True):
            result=replay_trial(p,[],s,policy='P0',barrier=barrier)
            resources=[dict(v) for v in s['resources']];resources[0]['lanes']=resources[5]['lanes']=1
            expected=literal(nodes,resources,barrier)+result['source_generation_prefix_cycles']+result['final_output_global_transfer_cycles']
            assert result['cycles']==expected,(p,barrier,result['cycles'],expected)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--run',type=Path);p.add_argument('--seconds',type=float,default=1800);a=p.parse_args()
    print(json.dumps(selftest() if a.selftest else run_campaign(a.run,time.time()+a.seconds),indent=2))
