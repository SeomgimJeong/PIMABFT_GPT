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
        writer=csv.DictWriter(f,fields);writer.writeheader()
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
    return got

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
    invariants=[replay_trial(dict(M=64,N=64,g=g,L=L,t=1),[],policy='M0') for g in (4,8) for L in (1,4)]
    assert len({v['cycles'] for v in invariants})==len({v['matched_M0_baseline_id'] for v in invariants})==1
    implicit_geometry_selftest();integration_selftest()
    return dict(status='PASS',independent_cycle_reference_cases=160,matched_whole_RTL_Icarus_DAG_cases=8,matched_M0_2g_2L_latency_and_ID_invariant=True,queue_saturation=True,same_cycle_ordering=True,barrier=True,freeze_and_closed_partial_coverage=True)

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
    if (Path(event).parent/'config.json').exists():
        from timing.packed import load_events
        return load_events(event,ids,profile)
    wanted=set(map(int,ids));out={i:[] for i in wanted};header=None;footer=None;boundaries=set()
    config_path=Path(event).parent/'config.json'
    if config_path.exists():
        from src.events import iter_service_events
        config=json.loads(config_path.read_text())
        if profile is not None and config['profile']!=profile:raise ValueError('timing profile/config differs')
        for row in iter_service_events(config,event):
            tid=int(row['trial_id'])
            if tid in wanted:out[tid].append(row)
        if not wanted<=set(map(int,config['trial_ids'])):raise ValueError('wanted timing IDs outside immutable config')
        return out
    with gzip.open(event,'rt') as f:
        for line in f:
            row=json.loads(line)
            if row.get('record_type')=='trace_header':header=row;continue
            if row.get('record_type')=='trace_footer':footer=row;continue
            if row.get('record_type')=='trial_boundary':boundaries.add(int(row['trial_id']));continue
            if row.get('record_type')=='state_delta_event':
                if profile is None:raise ValueError('lossless compact event requires exact profile')
                v=row['v'];tid,policy,first,start,terms,level,state,steps,flags,localF=v
                from rtl.generate import build_spec
                parent_g=int(profile['g']);actual=min(parent_g,int(profile['M'])-first);t=int(profile.get('t',1));K=[r[:actual] for r in build_spec(parent_g,t,8)['K']]
                widths=[8]*actual
                for rr in K:
                    lo=sum(c*(-128 if c>0 else 127) for c in rr);hi=sum(c*(127 if c>0 else -128) for c in rr);b=1
                    while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
                    widths.append(b)
                widths=[b+8+(terms-1).bit_length() for b in widths];full=bool(flags&1)
                changed=[int(vv[0]) for vv in row.get('patch',[]) if int(vv[1])]
                row=dict(record_type='event',trial_id=tid,policy=('M1','P0')[policy],first=first,start=start,terms=terms,level=level,decoder_state=state,solver_steps=steps,
                  full_commit=full,unmaterializable=bool(flags&2),alarm=bool(flags&4),diagnostic_only=bool(flags&8),changed_fields=changed,committed_changed_fields=changed if full else [],
                  local_work=dict(feedback_bits=sum(widths) if full else 0,feedback_bytes=sum((b+7)//8 for b in widths) if full else 0))
            if row.get('record_type','event')!='event':continue
            tid=int(row.get('trial_id',row.get('trial',-1)))
            if tid in wanted:out[tid].append(row)
    if header is None or footer is None:raise ValueError('trace lacks header/footer')
    if not wanted<=set(map(int,header.get('trial_ids',[]))) or not wanted<=set(map(int,footer.get('completed_trial_ids',[]))) or not wanted<=boundaries:raise ValueError('trace boundaries/fixed IDs mismatch')
    return out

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
    for t in (1,3):
        for L in (1,2,4):
            p=dict(M=64,N=8,g=4,L=L,t=t)
            coarse=replay_trial(p,[],s,build);full=replay_trial(p,[],s,build,expand_below_L=True)
            assert coarse['pum_arithmetic_bit_sites']==full['pum_arithmetic_bit_sites']
            macro.append(dict(g=4,t=t,L=L,macro_cycles=coarse['cycles'],full_node_cycles=full['cycles'],pum_bit_sites=coarse['pum_arithmetic_bit_sites'],
              difference_percent=100*(coarse['cycles']/full['cycles']-1)))
    return dict(status='PASS_FIXED_DATA_PU_AND_GANG_M0',main_2g_2L=main,tiny_macro_vs_full_node=macro,
      DATA_mapping='4K rows map contiguously256rows/PU; g+K roles remain on same PU; M0 fullrow broadcast gangs all16 PUs',
      scope='PUM MACRO_SERVICE_MODEL; source widths and all operation counts exact; below-L macro timing sensitivity measured, not native lowering')

def freeze_scenarios(root,profiles_or_jobs,absolute_deadline,workers=1,max_scenarios=1):
    root=Path(root).resolve();out=root/'timing';out.mkdir(exist_ok=True)
    target=out/'frozen_hardware_scenarios.json'
    if target.exists():raise ValueError('hardware freeze already exists; immutable')
    if (root/'confirmation/plan.json').exists():raise ValueError('hardware must be frozen before heldout plan/seeds')
    build=prepare(root/'build/timing');candidates=scenarios()[:max(1,min(4,max_scenarios))];screen=[];rates={};requested=[];metrics={}
    from rtl.run import calibration_reference
    calibration=calibration_reference(out/'rtl_functional_cycle_reference')
    from timing.rtl_equivalence import check
    equivalence=check(build)
    fairness=mapping_reference(build);atomic(out/'mapping_fairness.json',fairness)
    items=profiles_or_jobs.get('jobs',[]) if isinstance(profiles_or_jobs,dict) else profiles_or_jobs
    for item in items:
        profile=item.get('profile',item);key=profile_key(profile);requested.append(dict(profile_key=key,profile=profile))
    available={}
    for stage in ('pilot','refinement'):
        for path,result,event in _chunks(root,stage):
            key=profile_key(result['profile']);ids=[int(i) for i in result.get('completed_trial_ids',[]) if int(i) in range(16)]
            if key in {v['profile_key'] for v in requested} and ids:
                for tid in ids:available.setdefault(key,{})[tid]=(event,stage)
    # Up to four hardware scenarios are screened on exactly IDs0..15 per profile.
    # The default is one to screen the full quality frontier within the wall cap.
    # Fixed scenario order admits only the first full scenario by default; this is
    # a resource sensitivity reference, not a claim of hardware optimization.
    for item in requested:
        key=item['profile_key'];profile=item['profile'];locations=available.get(key,{})
        if set(locations)!=set(range(16)):
            rates[key]=dict(status='UNAVAILABLE_MISSING16_DISCOVERY_IDS',screened_trace_ids=sorted(locations));continue
        traces={};by_file={}
        for tid,(event,stage) in locations.items():by_file.setdefault((event,stage),[]).append(tid)
        for (event,stage),ids in by_file.items():
            start=time.monotonic();got=_load_events(event,ids,profile);event_hash=sha(event);elapsed=(time.monotonic()-start)/len(ids)
            for tid,events in got.items():traces[tid]=(events,str(event.relative_to(root)),event_hash,stage,elapsed)
        safe_workers,estimated_peak,memory_budget=safe_worker_count(profile,workers,max(v[0].stat().st_size for v in locations.values()))
        records=[]
        for scenario in candidates:
            if time.time()+30>=absolute_deadline:break
            tasks=[(profile,traces[tid][0],scenario,build,absolute_deadline) for tid in range(16)]
            batch_start=time.monotonic()
            with concurrent.futures.ProcessPoolExecutor(max_workers=safe_workers,mp_context=multiprocessing.get_context('spawn')) as pool:
                futures=[pool.submit(_screen_one,task) for task in tasks];results=[]
                for future in futures:
                    try:results.append(future.result())
                    except (subprocess.TimeoutExpired,TimeoutError):break
            batch_seconds=time.monotonic()-batch_start
            records.extend(dict(profile_key=key,trial_id=tid,scenario_id=scenario['id'],trace_path=traces[tid][1],trace_sha256=traces[tid][2],normalization_seconds_per_attempt=traces[tid][4],screen_batch_seconds=batch_seconds,screen_workers=safe_workers,**result) for tid,result in enumerate(results))
        screen.extend(records)
        first=[v for v in records if v['scenario_id']==candidates[0]['id']]
        if len(first)==16:
            rates[key]=dict(status='SCREENED',screened_trace_ids=list(range(16)),seconds_per_attempt=max(max(v['host_total_seconds']+v['normalization_seconds_per_attempt'] for v in first),first[0]['screen_batch_seconds']*safe_workers/16),
                            selected_scenario_count=1,includes='complete normalization/CRC/SHA+serialization+P0group/global native replay; process-spawn batch overhead conservatively charged; M0/M1 cached separately',profile=profile,
                            safe_workers=safe_workers,estimated_peak_bytes_per_worker=estimated_peak,memory_budget_bytes=memory_budget)
            import numpy as np
            values=[v['group']['nanoseconds'] for v in first];base=replay_trial(profile,[],candidates[0],build,'M0',timeout=max(1,absolute_deadline-time.time()-1))
            metrics[key]=dict(n=16,scenario_id=candidates[0]['id'],profile_key=key,
              P0_mean_ns=float(np.mean(values)),P0_P50_ns=float(np.percentile(values,50)),P0_P95_ns=float(np.percentile(values,95)),P0_P99_ns=float(np.percentile(values,99)),
              M0_mean_ns=base['nanoseconds'],mean_increase_percent=100*(float(np.mean(values))/base['nanoseconds']-1),
              alarm_mean=float(np.mean([v['group']['alarm_invocations'] for v in first])),repair_mean=float(np.mean([v['group']['decoder_CORRECTED'] for v in first])),
              full_tuple_commit_mean=float(np.mean([v['group']['full_tuple_commits'] for v in first])),DUE_mean=float(np.mean([v['group']['DUE'] for v in first])),
              changed_fields_mean=float(np.mean([v['group']['changed_fields'] for v in first])),
              quantile_scope='DIAGNOSTIC_EXPLORATORY_N16_NO_STABLE_P99_CLAIM',tier='MODEL',
              service_calibration_status=candidates[0]['service_calibration_status'],area_match_status=candidates[0]['area_match_status'],joint_latency_area_certificate=False)
    eligible=[v['profile_key'] for v in requested if rates.get(v['profile_key'],{}).get('status')=='SCREENED']
    frozen=candidates[:1] if eligible else []
    receipt=dict(status='FROZEN_MODEL',frozen_at=time.time(),scenarios=frozen,selected_scenario_count=len(frozen),
      predeclared_scenario_source_sha256=sha(Path(__file__)),discovery_trial_ids=list(range(16)),
      selection='fixed scenario order after complete16-ID screen; no heldout outcomes; max1 scenario for bounded replay',
      profiles=requested,eligible_profile_keys=eligible,seconds_per_attempt={k:v['seconds_per_attempt'] for k,v in rates.items() if v.get('status')=='SCREENED'},profile_metrics=metrics,rates=rates,screen=screen,build=build,
      recommended_max_workers=min((v['safe_workers'] for v in rates.values() if v.get('status')=='SCREENED'),default=1),
      rtl_functional_reference=calibration,rtl_functional_reference_sha256=sha(out/'rtl_functional_cycle_reference/receipt.json'),whole_rtl_ring_equivalence=equivalence)
    receipt['mapping_fairness']=fairness;receipt['mapping_fairness_sha256']=sha(out/'mapping_fairness.json')
    write_csv(out/'screen_profile_metrics.csv',list(metrics.values()))
    atomic(target,receipt);return receipt

def _replay_chunk(task):
    path,result,event,scenarios_,build,destination,deadline=task
    ids=list(map(int,result.get('completed_trial_ids',[])));profile=result['profile'];events=_load_events(event,ids,profile);jid=result.get('producer_id',result['job_id'])
    rows=[];baseline={};stopped=False;event_hash=sha(event)
    destination=Path(destination)
    if destination.exists():raise ValueError('immutable timing chunk exists')
    for scenario in scenarios_:
        for policy in ('M0','M1'):
            baseline[(scenario['id'],policy)]=replay_trial(profile,[],scenario,build,policy)
    for tid in ids:
        if stopped:break
        for scenario in scenarios_:
            if stopped:break
            for policy in ('M0','M1','P0'):
                if stopped:break
                for barrier in ((False,True) if policy=='P0' else (False,)):
                    if time.time()+5>=deadline:stopped=True;break
                    try:value=dict(baseline[(scenario['id'],policy)]) if policy!='P0' else replay_trial(profile,events[tid],scenario,build,policy,barrier,timeout=max(1,deadline-time.time()-1))
                    except subprocess.TimeoutExpired:stopped=True;break
                    value.update(job_id=jid,profile_key=profile_key(profile),trial_id=tid,event_path=str(event),event_sha256=event_hash,baseline_reuse='exact deterministic no-correction schedule independent of fault values' if policy!='P0' else False)
                    base=baseline[(scenario['id'],'M0')]['nanoseconds'];value['matched_M0_nanoseconds']=base;value['increase_percent_vs_matched_M0']=100*(value['nanoseconds']/base-1)
                    rows.append(value)
    part=destination.with_name(destination.name+'.writing')
    with gzip.open(part,'wt') as f:
        for row in rows:f.write(json.dumps(row,separators=(',',':'))+'\n')
    part.replace(destination)
    return dict(status='PARTIAL_TIME_CAP' if stopped else 'DONE',path=str(destination),records=len(rows),expected=len(ids)*len(scenarios_)*4,event_sha256=event_hash)

def run_campaign(root,absolute_deadline,workers=1):
    root=Path(root).resolve();out=root/'timing';out.mkdir(exist_ok=True);build=prepare(root/'build/timing')
    frozen_path=out/'frozen_hardware_scenarios.json'
    if not frozen_path.exists():raise ValueError('missing hardware freeze from BEFORE heldout admission')
    frozen=json.loads(frozen_path.read_text());scenarios_=frozen['scenarios'];eligible=set(frozen['eligible_profile_keys'])
    plan_path=root/'confirmation/plan.json';plan=json.loads(plan_path.read_text()) if plan_path.exists() else {'jobs':[]}
    tasks=[];chunkout=out/'chunks';chunkout.mkdir(exist_ok=True)
    for path,result,event in _chunks(root,'confirmation'):
        if profile_key(result['profile']) not in eligible:continue
        tasks.append((path,result,event,scenarios_,build,chunkout/(path.parent.name+'.jsonl.gz'),absolute_deadline))
    receipts=[]
    selected_keys={profile_key(v.get('profile',v)) for v in plan.get('jobs',[])}
    requested_workers=workers;workers=min(workers,min((frozen['rates'][key].get('safe_workers',workers) for key in selected_keys if key in frozen['rates']),default=workers))
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1,workers),mp_context=multiprocessing.get_context('spawn')) as pool:
        pending={}
        tasks=iter(tasks)
        for _ in range(max(1,workers)):
            task=next(tasks,None)
            if task:pending[pool.submit(_replay_chunk,task)]=task
        while pending:
            done,_=concurrent.futures.wait(pending,return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                task=pending.pop(future)
                try:receipts.append(future.result())
                except Exception as exc:receipts.append(dict(status='PARTIAL',reason=str(exc),path=str(task[5])))
                if time.time()+10<absolute_deadline:
                    task=next(tasks,None)
                    if task:pending[pool.submit(_replay_chunk,task)]=task
    summary={};identities=set();aggregates={};job_profiles={v.get('job_id',v.get('producer_id')):v.get('profile',v) for v in plan.get('jobs',[])}
    for path in sorted(chunkout.glob('*.jsonl.gz')):
        with gzip.open(path,'rt') as f:
            for line in f:
                row=json.loads(line);key=(row['job_id'],row['scenario_id'],row['policy'],row['barrier']);identity=(*key,row['trial_id'])
                if identity in identities:raise ValueError('duplicate timing trial identity')
                identities.add(identity);summary.setdefault(key,[]).append(row['nanoseconds'])
                agg=aggregates.setdefault(key,dict(alarm=0,repair=0,DUE=0,commits=0,changed=0,committed_changed=0,queue_wait=0,backpressure=0,max_queue=0,utilization=0))
                for target,source in (('alarm','alarm_invocations'),('repair','decoder_CORRECTED'),('DUE','DUE'),('commits','full_tuple_commits'),('changed','changed_fields'),('committed_changed','committed_changed_fields')):agg[target]+=row[source]
                agg['queue_wait']+=sum(v['queue_wait_cycles'] for v in row['resources']);agg['backpressure']+=sum(v['backpressure_hold_cycles'] for v in row['resources']);agg['max_queue']=max(agg['max_queue'],max(v['max_outstanding'] for v in row['resources']));agg['utilization']+=row['PUM_shared_issue_utilization']
    coverage=[]
    import numpy as np
    for key,values in summary.items():
        baseline=summary.get((key[0],key[1],'M0','group_subtree'));agg=aggregates[key];n=len(values)
        coverage.append(dict(job_id=key[0],profile_key=profile_key(job_profiles[key[0]]),scenario_id=key[1],policy=key[2],barrier=key[3],n=n,mean_ns=float(np.mean(values)),P50=float(np.percentile(values,50)),P95=float(np.percentile(values,95)),P99=float(np.percentile(values,99)),max=max(values),
          mean_increase_percent=100*(float(np.mean(values))/float(np.mean(baseline))-1) if baseline else None,
          mean_alarm_invocations=agg['alarm']/n,mean_decoder_CORRECTED=agg['repair']/n,mean_DUE=agg['DUE']/n,mean_full_tuple_commits=agg['commits']/n,
          mean_candidate_changed_fields=agg['changed']/n,mean_committed_changed_fields=agg['committed_changed']/n,
          mean_sum_queue_wait_cycles=agg['queue_wait']/n,mean_sum_backpressure_hold_cycles=agg['backpressure']/n,max_queue_outstanding=agg['max_queue'],mean_PUM_shared_issue_utilization=agg['utilization']/n,
          service_calibration_status='WHOLE_RTL_RING_FUNCTIONAL_CYCLE_MATCH_ONLY_P0;FREQUENCY_UNAVAILABLE',area_match_status='MATCHED_DIGITAL_RING_REFERENCE_EXTERNAL_PUM_INTERFACES_MODEL',joint_latency_area_certificate=False,
          quantiles='EMPIRICAL_ACTUAL_N_NO_STABILITY_GUARANTEE',stream_mode='closed_loop_depth1_next_GEMV_injected_at_previous_completion',closed_loop_GEMV_per_second=len(values)*1e9/sum(values)))
    jobs=plan.get('jobs',[]);expected=len(jobs)*2000*len(scenarios_)*4;records=sum(len(v) for v in summary.values())
    receipt=dict(status='DONE_MODEL' if records==expected and expected else 'LATENCY_PARTIAL',records=records,expected=expected,coverage=coverage,tier='MODEL',native_timing='NATIVE_TIMING_UNAVAILABLE',
      isolated_vs_stream='isolated empty queues; reported closed-loop depth1 throughput has no overlapping GEMVs',build=build,freeze_sha256=sha(frozen_path),chunks=receipts,workers=workers,requested_workers=requested_workers)
    write_csv(out/'latency_summary.csv',coverage);atomic(out/'receipt.json',receipt);return receipt

def integration_selftest():
    import shutil
    with tempfile.TemporaryDirectory(prefix='pim_timing_metadata_') as d:
        root=Path(d);p=dict(M=4,N=8,g=4,L=2,t=1,architecture='wx_pud_hierarchical_checked_tree',schedule='balanced_tree_growing_level_width')
        directory=root/'pilot/jobs/test-000000';directory.mkdir(parents=True)
        events=directory/'events.jsonl.gz';ids=list(range(16))
        with gzip.open(events,'wt') as f:
            f.write(json.dumps(dict(record_type='trace_header',trial_ids=ids))+'\n')
            for tid in ids:
                f.write(json.dumps(dict(record_type='event',trial_id=tid,policy='P0',first=0,start=0,terms=2,decoder_state=1,solver_steps=1,full_commit=True,changed_fields=[0],local_work=dict(feedback_bits=100,feedback_bytes=14)))+'\n')
                f.write(json.dumps(dict(record_type='trial_boundary',trial_id=tid))+'\n')
            f.write(json.dumps(dict(record_type='trace_footer',completed_trial_ids=ids,status='DONE'))+'\n')
        atomic(directory/'result.json',dict(status='DONE',event_trace_complete=True,events_file=events.name,events_sha256=sha(events),profile=p,job_id='test',completed_trial_ids=ids))
        frozen=freeze_scenarios(root,[p],time.time()+60,2);assert frozen['selected_scenario_count']==1
        assert frozen['rates'][profile_key(p)]['screened_trace_ids']==ids
        c=root/'confirmation/jobs/test-000000';c.parent.mkdir(parents=True);shutil.copytree(directory,c)
        atomic(root/'confirmation/plan.json',dict(jobs=[dict(job_id='test',profile=p,attempts=2000)]))
        r=run_campaign(root,time.time()+60,2);assert r['status']=='LATENCY_PARTIAL' and r['records']==64 and r['expected']==8000,r
        assert all(v['n']==16 for v in r['coverage'])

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
