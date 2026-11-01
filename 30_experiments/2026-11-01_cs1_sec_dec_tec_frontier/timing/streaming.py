"""Bounded-memory deterministic replay of SAVED events; never draws new faults.

Draft postmortem adapter. Frozen arithmetic/event generation/scheduler is reused.
The disk service spool has seven integers per P0 alarm, never expanded row dicts.
"""
from __future__ import annotations
import argparse, concurrent.futures, gzip, hashlib, json, math, os, resource, shutil, subprocess, sys, tempfile, time
from pathlib import Path

BASE=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(BASE))
from timing import replay as frozen
from src import events as event_reference

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def save(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);part=path.with_name(path.name+'.writing')
    with part.open('w') as f:json.dump(obj,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    part.replace(path)

def counts():return dict(alarms=0,DUE=0,corrected=0,unmaterializable=0,commits=0,candidate_changed=0,committed_changed=0)

def import_chunk(config_path,event_path,output_dir,trial_ids=None):
    """One streaming pass, strict identities/CRC, O(one record + N/L geometry).

    Only fully validated requested trial spools are published. All other existing
    raw records still participate in header/boundary/footer/ordering validation.
    The caller must use a fresh derived directory; original bytes never change.
    """
    started=time.monotonic();config_path=Path(config_path).resolve();event_path=Path(event_path).resolve();out=Path(output_dir).resolve()
    if out.exists() and any(out.iterdir()):raise ValueError('import output must be new/empty')
    out.mkdir(parents=True,exist_ok=True)
    config=json.loads(config_path.read_text());profile=config['profile'];ids=list(map(int,config['trial_ids']));wanted=set(ids if trial_ids is None else map(int,trial_ids))
    if not wanted<=set(ids):raise ValueError('requested ID outside immutable config')
    result_path=event_path.parent/'result.json';result=json.loads(result_path.read_text()) if result_path.exists() else None
    if result:
        if result.get('profile')!=profile or result.get('seed_namespace')!=config['seed_namespace'] or list(result.get('trial_ids',[]))!=ids:raise ValueError('config/result profile, namespace or planned IDs differ')
        if result.get('job_id')!=config['job_id'] or not set(map(int,result.get('completed_trial_ids',[])))<=set(ids):raise ValueError('config/result producer or completed IDs differ')
    kernel_sha=result.get('kernel_input_sha256') if result else None;kernel_file=config_path.parent/'kernel_input.txt'
    if kernel_file.exists():
        actual_kernel_sha=digest(kernel_file)
        if kernel_sha and kernel_sha!=actual_kernel_sha:raise ValueError('result/kernel input hash differs')
        kernel_sha=actual_kernel_sha
    if kernel_sha is None:raise ValueError('missing authoritative kernel input hash')
    partial=bool(result and result.get('status')=='PARTIAL')
    if result and not partial and result.get('event_trace_complete') is False:raise ValueError('completed result lacks a complete event trace')
    allowed=set(map(int,result.get('complete_event_trial_ids',[]))) if partial else set(ids)
    if not wanted<=allowed:raise ValueError('requested ID lacks complete event boundary')
    expected_sha=result.get('events_sha256') if result else None
    config_sha=digest(config_path);event_sha=digest(event_path)
    if expected_sha and expected_sha!=event_sha:raise ValueError('frozen event SHA mismatch')
    K=event_reference.code_K(profile);g=int(profile['g']);M=int(profile['M']);N=int(profile['N']);r=2*int(profile.get('t',1))
    from src.codegen import digest as object_hash,code_variant
    matrix_hash=object_hash(K);variant=code_variant(g,int(profile.get('t',1)))
    if profile.get('code_hash') and profile['code_hash']!=matrix_hash:raise ValueError('profile matrix hash differs from declared code')
    if profile.get('code_variant') and profile['code_variant']!=variant:raise ValueError('profile code variant differs from declared code')
    geometry=event_reference.geometry(profile,0);rank={(x['start'],x['terms']):(i,x['level']) for i,x in enumerate(geometry)}
    width_cache={};header=footer=None;boundaries=[];seen=0;active=0;count_this=0;last_order=None;streams={};stats={i:counts() for i in sorted(wanted)};records={i:0 for i in wanted}
    try:
        with gzip.open(event_path,'rt') as f:
            for line in f:
                if len(line)>1024*1024:raise ValueError('event record exceeds declared1MiB adapter bound')
                row=json.loads(line);kind=row.get('record_type')
                if kind=='trace_header':
                    if header is not None or footer is not None:raise ValueError('duplicate/misplaced header')
                    header=row
                    if (profile.get('code_variant') or row.get('code_hash')) and row.get('code_hash')!=matrix_hash:raise ValueError('header code matrix hash differs')
                    if (profile.get('code_variant') or row.get('code_variant')) and row.get('code_variant')!=variant:raise ValueError('header code variant differs')
                    if row.get('events_enabled') is False:raise ValueError('event capture was disabled; zero alarms cannot be inferred')
                    if list(row['trial_ids'])!=ids or row.get('config_sha256')!=config_sha:raise ValueError('header fixed IDs/config hash mismatch')
                    if row.get('graph_version')!=profile.get('graph_version','canonical_full_tree_v1') or row.get('kernel_input_sha256')!=kernel_sha:raise ValueError('header graph/kernel input binding differs')
                    if result and row['build_source_signature']!=result['build']['source_signature']:raise ValueError('header/result build mismatch')
                    if row.get('codec',profile.get('event_codec','full_v1')) not in ('full_v1','state_delta_v1'):raise ValueError('unsupported event codec')
                    continue
                if header is None or footer is not None:raise ValueError('record outside event envelope')
                if kind=='trace_footer':footer=row;continue
                if kind=='trial_boundary':
                    if row.get('all_native_events_precede_this_boundary') is not True:raise ValueError('unproven complete trial boundary')
                    if active>=len(ids) or int(row['trial_id'])!=ids[active] or int(row['event_records'])!=count_this:raise ValueError('boundary order/count mismatch')
                    boundaries.append(ids[active]);active+=1;count_this=0;last_order=None;continue
                if active>=len(ids):raise ValueError('event after all planned IDs')
                if kind=='state_delta_event':
                    v=row['v']
                    if len(v)!=10 or any(type(x)is not int for x in v):raise ValueError('compact header integer schema')
                    tid,policy,first,start,terms,level,state,steps,flags,local_faults=v
                    if policy not in (0,1) or flags&~15:raise ValueError('compact policy/flags')
                    actual=min(g,M-first)
                    for label in ('eta','patch'):
                        pairs=row[label]
                        if any(len(p)!=2 or any(type(x)is not int for x in p) or not 0<=p[0]<actual+r or p[1]==0 for p in pairs) or len({p[0] for p in pairs})!=len(pairs):raise ValueError('invalid unique sparse delta')
                    changed=len(row['patch']);committed=bool(flags&1);unm=bool(flags&2);alarm=bool(flags&4)
                    if len(row['syndrome'])!=r or any(type(x)is not int for x in row['syndrome']):raise ValueError('syndrome schema')
                    if bool(any(row['syndrome']))!=alarm:raise ValueError('alarm/syndrome disagree')
                elif kind=='event':
                    tid=int(row['trial_id']);policy={'M1':0,'P0':1}[row['policy']];first=int(row['first']);start=int(row['start']);terms=int(row['terms']);level=int(row['level']);state=int(row['decoder_state']);steps=int(row['solver_steps'])
                    changed=len(row['changed_fields']);committed=bool(row['full_commit']);unm=bool(row['unmaterializable']);alarm=bool(row.get('alarm',any(row['syndrome'])))
                else:raise ValueError('unknown event record type')
                if tid!=ids[active] or first<0 or first>=M or first%g or (start,terms) not in rank:raise ValueError('semantic node/trial identity mismatch')
                node_rank,wanted_level=rank[(start,terms)]
                if level!=wanted_level:raise ValueError('DAG level mismatch')
                order=(first,node_rank,policy)
                if last_order is not None and order<=last_order:raise ValueError('duplicate/reordered semantic event')
                last_order=order;seen+=1;count_this+=1
                if policy==0:
                    if state!=-1 or steps or committed or unm:raise ValueError('M1 attempted correction')
                    continue
                if state not in (0,1,2) or (state==0)!= (not alarm) or (state!=0 and steps<1):raise ValueError('P0 status/alarm/work mismatch')
                if committed!=(state==1 and not unm) or (unm and state!=1):raise ValueError('atomic materialization flags disagree')
                if tid not in wanted or not alarm:continue
                actual=min(g,M-first);cache_key=(actual,terms)
                if cache_key not in width_cache:
                    widths=[b+8+(terms-1).bit_length() for b in event_reference.source_bits(K,actual)]
                    width_cache[cache_key]=(sum(widths),sum((b+7)//8 for b in widths))
                bits,bytes_=width_cache[cache_key];bits=bits if committed else 0;bytes_=bytes_ if committed else 0
                if kind=='event':
                    local=row['local_work']
                    if local['feedback_bits']!=bits or local['feedback_bytes']!=bytes_:raise ValueError('full event feedback count mismatch')
                if tid not in streams:streams[tid]=(out/f'trial_{tid:06d}.services.part').open('w')
                streams[tid].write(f'{first} {start} {terms} {steps} {bytes_} {changed} {bits}\n');records[tid]+=1
                c=stats[tid];c['alarms']+=1;c['DUE']+=state==2;c['corrected']+=state==1;c['unmaterializable']+=unm;c['commits']+=committed;c['candidate_changed']+=changed;c['committed_changed']+=changed if committed else 0
        if header is None:raise ValueError('missing trace header')
        if partial:
            if not wanted<=set(boundaries):raise ValueError('closed partial lacks requested boundary')
        elif footer is None or footer.get('status')!='DONE' or boundaries!=ids or list(footer['completed_trial_ids'])!=ids or int(footer['event_records'])!=seen:raise ValueError('complete footer/count/status mismatch')
        spools={}
        for tid in sorted(wanted):
            stream=streams.pop(tid,None)
            if stream is not None:stream.flush();os.fsync(stream.fileno());stream.close()
            part=out/f'trial_{tid:06d}.services.part'
            if not part.exists():part.write_text('')
            path=part.with_suffix('.tsv');part.replace(path)
            spools[str(tid)]=dict(path=str(path),sha256=digest(path),bytes=path.stat().st_size,records=records[tid],counters=stats[tid])
        index=dict(status='PASS_STREAM_VALIDATED',profile=profile,job_id=config.get('producer_id',config['job_id']),seed_namespace=config['seed_namespace'],
          requested_trial_ids=sorted(wanted),source_chunk_trial_ids=ids,event_records_validated=seen,event_path=str(event_path),event_sha256=event_sha,config_path=str(config_path),config_sha256=config_sha,
          source_status=result.get('status') if result else None,spools=spools,elapsed_seconds=time.monotonic()-started,peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        save(out/'index.json',index);return index
    finally:
        for stream in streams.values():stream.close()

def native_header(profile,scenario,policy='P0',barrier=False,expanded=False):
    if profile.get('graph_version','canonical_full_tree_v1')!='canonical_full_tree_v1':raise ValueError('legacy graph timing transfer prohibited')
    if profile.get('architecture')!='wx_pud_hierarchical_checked_tree' or profile.get('schedule')!='balanced_tree_growing_level_width':raise ValueError('unavailable MODEL architecture/schedule')
    M,N,g,L=(int(profile[k]) for k in ('M','N','g','L'));t=int(profile.get('t',1));baseline=policy=='M0'
    if baseline:g=M;L=1;t=0
    r=2*t;K=event_reference.code_K(dict(profile,g=g,t=t)) if r else []
    bits=event_reference.source_bits(K,g) if r else [8]*g
    tail=event_reference.source_bits(K,M%g or g)[M%g or g:] if r else []
    matched=scenario.get('digital_topology')=='rtl_single_outstanding_ring'
    return '\n'.join([f'-1 {int(barrier)} {int(matched)} {int(scenario.get("rtl_style")!="time_shared")} {int(expanded)}',frozen._resources(scenario),
      f'{M} {N} {g} {L} {g+r} {int(baseline)} {int(policy=="P0")} {scenario["pum_bit_sites_per_cycle_per_lane"]} {scenario["normal_weighted_terms_per_issue"] or max(1,g*r)} {scenario["interface_bytes_per_issue"]} {N*g*r*scenario["source_weighted_term_bit_sites"]}',
      ' '.join(map(str,bits)),str(len(tail))+' '+' '.join(map(str,tail))])+'\n'

def replay_spool(index,trial_id,scenario,build,output_path,barrier=False,policy='P0',deadline=None,native_as_bytes=7*1024**3):
    started=time.monotonic();profile=index['profile'];spool=index['spools'][str(trial_id)];c=spool['counters'] if policy=='P0' else counts();count=spool['records'] if policy=='P0' else 0
    output_path=Path(output_path)
    if output_path.exists():raise ValueError('derived replay output already exists')
    if digest(spool['path'])!=spool['sha256']:raise ValueError('service spool changed')
    with tempfile.TemporaryFile('w+b') as native:
        native.write(native_header(profile,scenario,policy,barrier).encode());native.write(f'{count}\n'.encode())
        if count:
            with Path(spool['path']).open('rb') as source:shutil.copyfileobj(source,native,1024*1024)
        native.flush();native.seek(0)
        if deadline and time.time()+2>=deadline:raise TimeoutError('original deadline before native replay')
        timeout=max(1,deadline-time.time()-2) if deadline else 600
        limiter=shutil.which('prlimit')
        if not limiter:raise RuntimeError('prlimit is required for safe threaded native resource bounds')
        cp=subprocess.run([limiter,f'--as={native_as_bytes}:{native_as_bytes}','--',build['binary']],stdin=native,capture_output=True,text=True,timeout=timeout)
    if cp.returncode:raise RuntimeError(cp.stderr)
    row=json.loads(cp.stdout);row.update(policy=policy,barrier='global_level' if barrier else 'group_subtree',trial_id=trial_id,profile_key=frozen.profile_key(profile),scenario_id=scenario['id'],
      nanoseconds=row['cycles']*1000/scenario['clock_MHz'],alarm_invocations=c['alarms'],decoder_CORRECTED=c['corrected'],DUE=c['DUE'],feedback_unmaterializable=c['unmaterializable'],full_tuple_commits=c['commits'],changed_fields=c['candidate_changed'],committed_changed_fields=c['committed_changed'],
      source_event_sha256=index['event_sha256'],source_config_sha256=index['config_sha256'],source_service_sha256=spool['sha256'] if policy=='P0' else None,scheduler_source_sha256=build['source_sha256'],scheduler_binary_sha256=build['binary_sha256'],
      timing_source='DETERMINISTIC_SAVED_EVENT_REPLAY',tier='MODEL',native_timing='NATIVE_TIMING_UNAVAILABLE',host_elapsed_seconds=time.monotonic()-started,
      peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,peak_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    for name,station in zip(frozen.RESOURCE_NAMES,row['resources']):station['name']=name
    row['matched_M0_baseline_id'],row['matched_M0_mapping']=frozen.baseline_identity(profile,scenario)
    frozen.source_preparation(profile,row,scenario)
    save(output_path,row);return row

def _quantile(values,q):
    ordered=sorted(values);point=(len(ordered)-1)*q;lower=int(point);fraction=point-lower
    return ordered[lower]*(1-fraction)+ordered[min(lower+1,len(ordered)-1)]*fraction

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--events',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--ids');a=p.parse_args()
    result=import_chunk(a.config,a.events,a.output,None if a.ids is None else [int(v) for v in a.ids.split(',')]);print(json.dumps({k:v for k,v in result.items() if k!='spools'}))
