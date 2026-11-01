"""Bounded-memory deterministic replay of SAVED events; never draws new faults.

Draft postmortem adapter. Frozen arithmetic/event generation/scheduler is reused.
The disk service spool has seven integers per P0 alarm, never expanded row dicts.
"""
from __future__ import annotations
import argparse, concurrent.futures, gzip, hashlib, json, math, os, resource, shutil, subprocess, sys, tempfile, time
from pathlib import Path

BASE=Path(os.environ.get('PIM_TIMING_SOURCE_ROOT',str(Path(__file__).resolve().parent.parent))).resolve()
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
      timing_source='POSTMORTEM_DETERMINISTIC_SAVED_EVENT_REPLAY',tier='MODEL',native_timing='NATIVE_TIMING_UNAVAILABLE',host_elapsed_seconds=time.monotonic()-started,
      peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,peak_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    for name,station in zip(frozen.RESOURCE_NAMES,row['resources']):station['name']=name
    row['matched_M0_baseline_id'],row['matched_M0_mapping']=frozen.baseline_identity(profile,scenario)
    save(output_path,row);return row

def _quantile(values,q):
    ordered=sorted(values);point=(len(ordered)-1)*q;lower=int(point);fraction=point-lower
    return ordered[lower]*(1-fraction)+ordered[min(lower+1,len(ordered)-1)]*fraction

def _inventory(root):
    rows=[]
    for stage in ('benchmark','pilot','refinement_benchmark','refinement'):
        for result_path in sorted((root/stage/'jobs').glob('*/result.json')):
            result=json.loads(result_path.read_text());ids=list(map(int,result.get('completed_trial_ids',[])))
            if result.get('status')=='PARTIAL':ids=[i for i in ids if i in result.get('complete_event_trial_ids',[])]
            elif result.get('status')!='DONE':continue
            if not ids:continue
            config=result_path.parent/'config.json';event=result_path.parent/result.get('events_file','events.jsonl.gz')
            if not config.exists() or not event.exists():raise ValueError('completed result missing immutable config/events')
            rows.append(dict(stage=stage,job_id=result.get('producer_id',result['job_id']),chunk_id=result.get('chunk_id',result_path.parent.name),
              profile=result['profile'],profile_key=frozen.profile_key(result['profile']),seed_namespace=result['seed_namespace'],trial_ids=ids,
              config_path=str(config),event_path=str(event),result_path=str(result_path),config_sha256=digest(config),event_sha256=digest(event),result_sha256=digest(result_path)))
    return rows

def postprocess_discovery(root,output_dir,absolute_deadline,workers=4,memory_budget_bytes=8*1024**3,proof_dir=None):
    """Authorized raw-only derived replay; fresh namespace and original deadline.

    A fresh importer exits after each chunk. Four native children at1.5GiB plus
    a768MiB coordinator and384MiB importer stay below the8GiB total AS budget.
    No full controller, new MC, heldout draw, or automatic resume is invoked.
    """
    root=Path(root).resolve();out=Path(output_dir).resolve();started=time.monotonic()
    if out.exists() and any(out.iterdir()):raise ValueError('derived namespace exists; automatic resume is forbidden')
    if out==root or any(out==root/stage or out.is_relative_to(root/stage/'jobs') for stage in ('benchmark','pilot','refinement_benchmark','refinement','confirmation')):raise ValueError('output overlaps original evidence')
    manifest=json.loads((root/'manifest.json').read_text())
    if manifest.get('status')=='RUNNING':raise ValueError('sampling controller is still marked RUNNING')
    deadline=min(float(absolute_deadline),float(manifest['original_deadline_unix']))
    if time.time()>=deadline:raise TimeoutError('original campaign deadline has passed')
    workers=max(1,min(4,int(workers)));native_as=1536*1024**2;python_as=768*1024**2;import_as=384*1024**2
    if workers*native_as+python_as+import_as>memory_budget_bytes:raise ValueError('AS budget smaller than bounded process allocation')
    inventory=_inventory(root);expected=sum(len(v['trial_ids']) for v in inventory);out.mkdir(parents=True,exist_ok=True)
    receipt_path=root/'build/timing/build.json';build_receipt=json.loads(receipt_path.read_text());binary=receipt_path.parent/'scheduler'
    build=dict(binary=str(binary),binary_sha256=digest(binary),source_sha256=build_receipt['source_sha256'])
    if build['binary_sha256']!=build_receipt['binary_sha256'] or build['source_sha256']!=digest(BASE/'timing/scheduler.cpp'):raise ValueError('frozen scheduler receipt changed')
    scenario=frozen.scenarios()[0]
    declaration=dict(scope='POSTMORTEM_DISCOVERY_ONLY_DETERMINISTIC_SAVED_EVENT_MODEL',new_MC_attempts=0,new_heldout_attempts=0,controller_restarted=False,automatic_resume=False,
      original_manifest_status=manifest.get('status'),original_deadline_unix=deadline,declared_at=time.time(),expected_unique_source_attempts=expected,
      stages=['benchmark','pilot','refinement_benchmark','refinement'],scenario=scenario,build=build,workers=workers,total_AS_cap_bytes=memory_budget_bytes,
      native_AS_bytes_per_child=native_as,coordinator_AS_bytes=python_as,importer_AS_bytes=import_as,inputs=inventory,
      adapter_sha256=digest(Path(__file__)),frozen_replay_sha256=digest(BASE/'timing/replay.py'),joint_confirmation_certificate=False)
    save(out/'predeclaration.json',declaration)
    frozen_index=json.loads((root/'source_hashes.json').read_text()) if (root/'source_hashes.json').exists() else {}
    repo=BASE.parent.parent;changed=[path for path,value in frozen_index.items() if not (repo/path).is_file() or digest(repo/path)!=value]
    if changed:raise ValueError('frozen launch sources changed before raw-only repair: '+str(changed))
    save(out/'source_provenance.json',dict(scope='NEW_STREAMING_ADAPTER_ONLY_NO_SAMPLING_SOURCE_PATCH',before=frozen_index,after_initial={path:digest(repo/path) for path in frozen_index},changed_existing_sources=changed,
      added_adapter=str(Path(__file__).resolve()),added_adapter_sha256=digest(Path(__file__)),scheduler_source_unchanged=True,scheduler_binary_unchanged=True))
    if proof_dir:
        proof=Path(proof_dir);destination=out/'provenance';destination.mkdir()
        for name in ('replay.py.before','scheduler.cpp.frozen','before.sha256','small_tests.json'):
            if (proof/name).exists():shutil.copyfile(proof/name,destination/name)
        if (proof/'control_actual_one_trial').exists():shutil.copytree(proof/'control_actual_one_trial',destination/'single_saved_trial_control')
        diff=subprocess.run(['git','diff','--no-index','--','/dev/null',str(Path(__file__).resolve())],capture_output=True,text=True)
        (destination/'added_streaming_adapter.patch').write_text(diff.stdout)
        save(destination/'path_mapping.json',dict(original_control_prefix=str(proof/'control_actual_one_trial'),preserved_control_prefix=str(destination/'single_saved_trial_control'),original_receipt_bytes_preserved=True))
    # The caller may impose a tighter inherited hard cap; never increase it.
    soft,hard=resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS,(min(python_as,soft) if soft!=resource.RLIM_INFINITY else python_as,hard))
    scratch=out/'.scratch';scratch.mkdir();records=0;complete=0;errors=[];groups={};static={};completed_chunks=[]
    record_path=out/'latency_records.jsonl.gz'
    with gzip.open(record_path,'wt') as stream,concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for number,item in enumerate(inventory):
            if time.time()+20>=deadline:break
            chunkdir=scratch/f'{number:05d}';chunkdir.mkdir();indexdir=chunkdir/'services'
            command=[sys.executable,str(Path(__file__).resolve()),'--action','import','--config',item['config_path'],'--events',item['event_path'],'--output',str(indexdir),'--ids',','.join(map(str,item['trial_ids']))]
            try:
                with (chunkdir/'import.log').open('w') as log:
                    limiter=shutil.which('prlimit')
                    if not limiter:raise RuntimeError('prlimit required')
                    cp=subprocess.run([limiter,f'--as={import_as}:{import_as}','--',*command],stdout=log,stderr=subprocess.STDOUT,timeout=max(1,deadline-time.time()-10))
                if cp.returncode:raise RuntimeError(f'import exited{cp.returncode}: '+(chunkdir/'import.log').read_text()[-1500:])
                index=json.loads((indexdir/'index.json').read_text());save(out/'imports'/f'{number:05d}.json',{k:v for k,v in index.items() if k!='spools'})
                key=item['profile_key']
                if key not in static:
                    static[key]={}
                    for policy in ('M0','M1'):
                        static[key][policy]=replay_spool(index,item['trial_ids'][0],scenario,build,chunkdir/f'{policy}.json',policy=policy,deadline=deadline,native_as_bytes=native_as)
                futures={}
                for tid in item['trial_ids']:
                    if time.time()+10>=deadline:break
                    for barrier in (False,True):
                        futures[pool.submit(replay_spool,index,tid,scenario,build,chunkdir/f'{tid}_{barrier}.json',barrier,'P0',deadline,native_as)]=(tid,barrier)
                pending={tid:{} for tid in item['trial_ids']}
                for future in concurrent.futures.as_completed(futures):
                    tid,barrier=futures[future]
                    try:pending[tid][barrier]=future.result()
                    except Exception as exc:errors.append(dict(stage=item['stage'],job_id=item['job_id'],trial_id=tid,barrier=barrier,error=str(exc)))
                for tid in item['trial_ids']:
                    if set(pending[tid])!={False,True}:continue
                    values=[]
                    for policy in ('M0','M1'):
                        value=dict(static[key][policy]);value.update(trial_id=tid,source_event_sha256=index['event_sha256'],source_config_sha256=index['config_sha256'],static_schedule_reuse='fault-value-independent no-correction fixed schedule')
                        values.append(value)
                    values.extend(pending[tid][flag] for flag in (False,True))
                    for value in values:
                        value.update(stage=item['stage'],job_id=item['job_id'],chunk_id=item['chunk_id'],seed_namespace=item['seed_namespace'])
                        value['increase_percent_vs_matched_M0']=100*(value['nanoseconds']/static[key]['M0']['nanoseconds']-1)
                        stream.write(json.dumps(value,separators=(',',':'))+'\n');records+=1
                        identity=(value['stage'],value['job_id'],value['seed_namespace'],value['profile_key'],value['policy'],value['scenario_id'],value['barrier'])
                        group=groups.setdefault(identity,dict(values=[],sum_alarm=0,sum_repair=0,sum_DUE=0,sum_commits=0,sum_changed=0,sum_queue_wait=0,sum_backpressure=0,max_queue=0,sum_PUMutil=0,source_trial_ids=[]))
                        group['values'].append(value['nanoseconds']);group['source_trial_ids'].append(tid)
                        for target,source in (('sum_alarm','alarm_invocations'),('sum_repair','decoder_CORRECTED'),('sum_DUE','DUE'),('sum_commits','full_tuple_commits'),('sum_changed','changed_fields')):group[target]+=value[source]
                        group['sum_queue_wait']+=sum(v['queue_wait_cycles'] for v in value['resources']);group['sum_backpressure']+=sum(v['backpressure_hold_cycles'] for v in value['resources']);group['max_queue']=max(group['max_queue'],max(v['max_outstanding'] for v in value['resources']));group['sum_PUMutil']+=sum(value['resources'][i]['utilization'] for i in (0,5))
                    complete+=1
                stream.flush();completed_chunks.append(dict(stage=item['stage'],chunk_id=item['chunk_id'],source_trial_ids=item['trial_ids']))
                shutil.rmtree(chunkdir)
            except Exception as exc:
                errors.append(dict(stage=item['stage'],chunk_id=item['chunk_id'],error=str(exc)));break
    summaries=[]
    for identity,group in groups.items():
        values=group['values'];n=len(values);stage,jid,namespace,pkey,policy,sid,barrier=identity
        if len(set(group['source_trial_ids']))!=n:raise ValueError('duplicate source trial within producer/stage')
        baseline=static[pkey]['M0']['nanoseconds'];mean=sum(values)/n
        summaries.append(dict(stage=stage,job_id=jid,seed_namespace=namespace,profile_key=pkey,policy=policy,scenario_id=sid,barrier=barrier,n=n,mean_ns=mean,
          P50=_quantile(values,.5),P95=_quantile(values,.95),P99=_quantile(values,.99),max=max(values),mean_increase_percent=100*(mean/baseline-1),
          mean_alarm_invocations=group['sum_alarm']/n,mean_decoder_CORRECTED=group['sum_repair']/n,mean_DUE=group['sum_DUE']/n,mean_full_tuple_commits=group['sum_commits']/n,mean_candidate_changed_fields=group['sum_changed']/n,
          mean_sum_queue_wait_cycles=group['sum_queue_wait']/n,mean_sum_backpressure_hold_cycles=group['sum_backpressure']/n,max_queue_outstanding=group['max_queue'],mean_PUM_shared_issue_utilization=group['sum_PUMutil']/n,
          tier='MODEL',scope='POSTMORTEM_DISCOVERY_ACTUAL_N',quantile_scope='EMPIRICAL_EXPLORATORY_ACTUAL_N_NO_STABLE_P99_CLAIM',joint_latency_area_certificate=False,joint_confirmation_certificate=False,
          service_calibration_status=scenario['service_calibration_status'] if policy=='P0' else 'MODEL_M1_CORRECTION_DISABLED_BYPASS_NOT_IMPLEMENTED_RTL_MODE' if policy=='M1' else 'CANONICAL_NO_CHECKER_MODEL_NOT_AN_RTL_VERIFIER',
          area_match_status=scenario['area_match_status'] if policy=='P0' else 'UNMATCHED_M1_MODE_NO_TRANSFER_FROM_P0_RTL' if policy=='M1' else 'NO_ECC_DIGITAL_SERVICE_NOT_APPLICABLE',source_trial_ids=sorted(group['source_trial_ids'])))
    frozen.write_csv(out/'latency_summary.csv',summaries)
    source_hashes_unchanged=True
    for item in inventory:
        if time.time()+2>=deadline:source_hashes_unchanged=None;break
        for field,hash_field in (('config_path','config_sha256'),('event_path','event_sha256'),('result_path','result_sha256')):
            if digest(item[field])!=item[hash_field]:source_hashes_unchanged=False;break
        if source_hashes_unchanged is False:break
    result=dict(status='DONE_DISCOVERY_MODEL' if complete==expected and not errors and source_hashes_unchanged is True else 'PARTIAL_DISCOVERY_MODEL',expected_unique_source_attempts=expected,completed_unique_source_attempts=complete,records=records,expected_records=expected*4,
      errors=errors,coverage=summaries,new_MC_attempts=0,new_heldout_attempts=0,controller_restarted=False,automatic_resume=False,scope=declaration['scope'],joint_confirmation_certificate=False,
      original_deadline_unix=deadline,elapsed_seconds=time.monotonic()-started,workers=workers,total_AS_cap_bytes=memory_budget_bytes,build=build,predeclaration_sha256=digest(out/'predeclaration.json'),
      source_evidence_unchanged=source_hashes_unchanged,source_mutations=0,original_timing_namespace_unchanged=True,adapter_sha256=digest(Path(__file__)),peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    save(out/'receipt.json',result);return result

def selftest():
    base=BASE/'build';compared=0
    with tempfile.TemporaryDirectory(prefix='stream_services_test_') as directory:
        build=frozen.prepare(Path(directory)/'build')
        for name in ('codec-tiny-state_delta_v1','codec-tiny-full_v1'):
            fixture=base/name
            if not fixture.exists():continue
            cfg=json.loads((fixture/'config.json').read_text());out=Path(directory)/name;idx=import_chunk(fixture/'config.json',fixture/'events.jsonl.gz',out,[cfg['trial_ids'][0]])
            old=frozen._read_events(fixture/'events.jsonl.gz',cfg['trial_ids'][0],'P0')
            for barrier in (False,True):
                a=frozen.replay_trial(cfg['profile'],old,build=build,barrier=barrier)
                b=replay_spool(idx,cfg['trial_ids'][0],frozen.scenarios()[0],build,out/f'comparison_{barrier}.json',barrier=barrier)
                for key in ('cycles','pum_arithmetic_bit_sites','active_DATA_PUs','source_generation_prefix_cycles','final_output_global_transfer_cycles','nodes','events','resources','digital_trace'):
                    assert a.get(key)==b.get(key),(name,barrier,key,a.get(key),b.get(key))
                assert a['alarm_invocations']==b['alarm_invocations'] and a['DUE']==b['DUE'] and a['full_tuple_commits']==b['full_tuple_commits']
                compared+=1
        if compared!=4:raise AssertionError('missing fixed development fixtures')
    return dict(status='PASS',frozen_scheduler_bit_exact_comparisons=compared,source_event_mutations=0)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--action',choices=('control','import','postprocess'),default='control');p.add_argument('--run',type=Path);p.add_argument('--deadline',type=float);p.add_argument('--workers',type=int,default=4);p.add_argument('--proof-dir',type=Path);p.add_argument('--config',type=Path);p.add_argument('--events',type=Path);p.add_argument('--output',type=Path);p.add_argument('--trial',type=int);p.add_argument('--ids');p.add_argument('--build',type=Path);p.add_argument('--seconds',type=int,default=300);args=p.parse_args()
    if args.selftest:print(json.dumps(selftest(),indent=2));raise SystemExit
    if args.action=='import':
        resource.setrlimit(resource.RLIMIT_AS,(384*1024**2,384*1024**2));value=import_chunk(args.config,args.events,args.output,list(map(int,args.ids.split(','))));print(json.dumps(dict(status=value['status'],requested_trial_ids=value['requested_trial_ids'],elapsed_seconds=value['elapsed_seconds'])));raise SystemExit
    if args.action=='postprocess':
        value=postprocess_discovery(args.run,args.output,args.deadline,args.workers,proof_dir=args.proof_dir);print(json.dumps({k:v for k,v in value.items() if k not in ('coverage','errors')},indent=2));raise SystemExit
    # Python is limited to1GiB; its sole native child to7GiB. Combined AS<=8GiB.
    resource.setrlimit(resource.RLIMIT_AS,(1024**3,8*1024**3))
    before=digest(args.events);start=time.monotonic();idx=import_chunk(args.config,args.events,args.output/'services',[args.trial]);receipt=json.loads(args.build.read_text());binary=args.build.parent/'scheduler'
    build=dict(binary=str(binary),binary_sha256=digest(binary),source_sha256=receipt['source_sha256'])
    if build['binary_sha256']!=receipt['binary_sha256'] or build['source_sha256']!=digest(BASE/'timing/scheduler.cpp'):raise ValueError('frozen scheduler receipt differs')
    results=[]
    for barrier in (False,True):results.append(replay_spool(idx,args.trial,frozen.scenarios()[0],build,args.output/f'replay_{barrier}.json',barrier=barrier,deadline=start+time.time()-time.monotonic()+args.seconds))
    assert digest(args.events)==before
    summary=dict(status='PASS_SINGLE_SAVED_TRIAL_CONTROL',trial_id=args.trial,profile=idx['profile'],source_trial_count=1,model_replay_modes=2,new_MC_attempts=0,
      import_receipt=idx,results=results,elapsed_seconds=time.monotonic()-start,
      conservative_combined_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
      combined_AS_budget_bytes=8*1024**3,source_event_unchanged=True)
    save(args.output/'control_receipt.json',summary);print(json.dumps({k:v for k,v in summary.items() if k not in ('import_receipt','results')},indent=2))
