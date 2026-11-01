"""Pinned functional hierarchy producer, sparse events, exact integer chunk API."""
from __future__ import annotations
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import traceback

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
REPO=CAMPAIGN.parents[1]
PREDECESSOR=CAMPAIGN.parent/'2026-10-31_architecture_sec_tec_frontier'
PINS={
 'src/core.hpp':'063ffc797be828ca5691d337117c54ad415a7da00133eecf6e6c917786425f63',
 'src/wx.hpp':'66987c2401f470eba29675f596d9afb65e046854be855979ad3c7c5d8e7cb535',
 'src/codegen.py':'b9c0290e034698b81e766913c491caaf16143223dbbc0abdaf90c4e8b29c8791',
 'pilot/original_kernel.cpp':'23c798239493fd649607d814815bbcb8ce8eb151deeb0027e9455d1a9276c882',
 'design.py':'be87511a05463726606cd0e72354e9f1d230981e496b2ea3f0d9d8d7f5436016'}


def digest(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for block in iter(lambda:f.read(1024**2),b''):h.update(block)
 return h.hexdigest()


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def object_hash(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def stamp():return datetime.now().astimezone().isoformat()


def atomic_json(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temporary=path.with_name(path.name+'.writing')
 with temporary.open('w') as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
 temporary.replace(path)


def source_hashes():
 values={str(p.relative_to(REPO)):digest(p) for p in sorted(HERE.glob('*')) if p.suffix in ('.cpp','.hpp','.py')}
 values[str((CAMPAIGN/'codes.py').relative_to(REPO))]=digest(CAMPAIGN/'codes.py')
 for relative,expected in PINS.items():
  path=PREDECESSOR/relative
  if digest(path)!=expected:raise ValueError('pinned predecessor source changed: '+relative)
  values[str(path.relative_to(REPO))]=expected
 return values


def prepare(build_dir=None):
 build=Path(build_dir or CAMPAIGN/'build').resolve();build.mkdir(parents=True,exist_ok=True)
 sources=source_hashes();signature=object_hash(sources)
 from . import codegen
 generated=codegen.generate(build/'codes.txt')
 binary=build/'kernel';old=json.loads((build/'build_receipt.json').read_text()) if (build/'build_receipt.json').exists() else {}
 command=['g++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/'kernel.cpp'),'-o',str(build/'kernel.compiling')]
 if old.get('source_signature')!=signature or not binary.exists() or digest(binary)!=old.get('binary_sha256'):
  done=subprocess.run(command,capture_output=True,text=True,timeout=180)
  (build/'compiler.log').write_text(done.stdout+done.stderr)
  if done.returncode:raise RuntimeError('native compilation failed; see '+str(build/'compiler.log'))
  (build/'kernel.compiling').replace(binary)
 capabilities=json.loads(subprocess.check_output([str(binary),str(build/'codes.txt'),'capabilities'],text=True,timeout=15))
 receipt=dict(status='PASS',binary=str(binary),binary_sha256=digest(binary),code_table=str(build/'codes.txt'),solver_file=str(build/'codes.txt'),solver_sha256=digest(build/'codes.txt'),
  source_hashes=sources,source_signature=signature,code_generation=generated,command=command,compiler_log_sha256=digest(build/'compiler.log'),
  compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0],implemented_architectures=capabilities['architectures'],supported_SEC_parents=capabilities['SEC'],supported_DEC_parents=capabilities['DEC'],supported_TEC_parents=capabilities['TEC'],
  graph_versions=capabilities['graphs'],predecessor_pins=PINS,created_at=stamp())
 atomic_json(build/'build_receipt.json',receipt);return receipt


def verify_build(build):
 if digest(build['binary'])!=build['binary_sha256'] or digest(build['code_table'])!=build['solver_sha256']:raise ValueError('frozen binary/code table changed')
 for relative,expected in build['source_hashes'].items():
  if digest(REPO/relative)!=expected:raise ValueError('frozen producer source changed: '+relative)


def graph_descriptor(profile,build):
 M,N,g,L,t=map(int,(profile['M'],profile['N'],profile['g'],profile['L'],profile.get('t',1)))
 graph=profile.get('graph_version','canonical_full_tree_v1')
 base=dict(M=M,N=N,source_width=8,product='pinned253-MAJ signed full product',tree='all adjacent pairs, odd tail carried',
  merge_width='16+ceil_log2(actual interval terms)',node_coordinate='N+start*(N+1)+terms',DATA_channel='global output row',
  sampler='pinned prefix-stable geometric semantic IID MAJ bit sites',seed_roles=['W','x','data'],
  merge_h=9,merge_kind=4,zero_rows='one healthy reset per DATA row')
 base['pinned_executor_hashes']={'src/core.hpp':digest(HERE/'core.hpp'),'src/wx.hpp':digest(HERE/'wx.hpp'),'pilot/original_kernel.cpp':PINS['pilot/original_kernel.cpp']}
 base['local_hierarchy_sha256']=digest(HERE/'hierarchy.hpp')
 if graph=='exp31_02_legacy_v1':base.update(L=L,upper_merge_h=12,upper_merge_kind=7,zero_rows='one reset per bottom block')
 code=next((c for c in build['code_generation']['profiles'] if c['parent_g']==g and c['actual_g']==g and c['t']==t),None)
 source_bits=[8]*g
 if code:
  source_bits=[8]*g
  for row in code['K']:
   lo=sum(k*(-128 if k>0 else 127) for k in row);hi=sum(k*(127 if k>0 else -128) for k in row);bits=1
   while lo<-(1<<(bits-1)) or hi>=(1<<(bits-1)):bits+=1
   source_bits.append(bits)
 return dict(graph_version=graph,canonical_M0_graph_sha256=object_hash(base),baseline_geometry=base,role_source_bits=source_bits,
  architecture=profile['architecture'],schedule=profile.get('schedule','balanced_tree_growing_level_width'),M=M,N=N,g=g,L=L,t=t,r=2*t,
  code_hash=code['matrix_sha256'] if code else object_hash([]),code_variant=code['code_variant'] if code else 'unprotected',K=code['K'] if code else [],runtime_bounds=code.get('runtime_bounds') if code else None,code_table_sha256=build['solver_sha256'],
  node_id='g{first}:n{start}:{terms}',checked_DAG='L-sized bottom intervals, pair adjacent roots, carry odd root, repeat until final root',
  source_widths_rule='DATA8; each CHECK minimum signed width of K*INT8 source',
  field_width_rule='source_bits+8+ceil_log2(actual terms)',pum_mapping='role/global DATA row, term interval; finite timing mapping declared separately',
  PASS_regeneration='exact W/x and four semantic seeds + pinned executor + deterministic full DAG; no omitted service demand',
  physical_closure='whole raw tuple on DUE or any unmaterializable corrected field; full DATA+CHECK commit otherwise')


def kernel_input(profile,trial_ids,seeds,config=None):
 config=config or {};graph=profile.get('graph_version','canonical_full_tree_v1')
 if graph not in ('canonical_full_tree_v1','exp31_02_legacy_v1'):raise ValueError('unknown graph_version')
 if not (1<=int(profile['M'])<=4096 and 1<=int(profile['N'])<=4096):raise ValueError('functional producer shape cap4096')
 if profile.get('code_hash'):
  from . import codegen
  if profile['code_hash']!=object_hash(codegen.design.coefficients(int(profile['g']),int(profile.get('t',1))) if int(profile.get('t',1)) else []):raise ValueError('profile declared matrix hash differs')
 if len(seeds)!=len(trial_ids) or len(set(trial_ids))!=len(trial_ids):raise ValueError('exact IDs/seeds mismatch')
 header=[profile['architecture'],profile.get('schedule',profile.get('reduction','balanced_tree_growing_level_width')),profile['M'],profile['N'],profile['g'],profile.get('t',1),profile['L'],profile.get('B') or 0,
  profile.get('input_family','synthetic_fullrange'),format(float(profile['p']),'.17g'),int(profile.get('scalar',False)),int(profile.get('trace',False)),len(trial_ids),graph,int(config.get('events_enabled',profile.get('events_enabled',True))),int(config.get('attribution_vectors',profile.get('attribution_vectors',False))),object_hash(profile)[:16],config.get('event_codec',profile.get('event_codec','state_delta_v1'))]
 lines=[' '.join(map(str,header))]
 for trial,row in zip(trial_ids,seeds):
  if type(trial) is not int or trial<0 or set(row)!={'W','x','data','check'} or any(type(v) is not int or not 0<=v<2**64 for v in row.values()):raise ValueError('IDs/seeds must be exact nonnegative/uint64 integers')
  lines.append(' '.join(map(str,[trial,*[row[k] for k in ('W','x','data','check')]])))
 return '\n'.join(lines)+'\n'


def quality(output,gold):
 if len(output)!=len(gold) or any(type(v) is not int for v in output+gold):raise ValueError('exact full integer vector required')
 error=[a-b for a,b in zip(output,gold)];E=sum(v*v for v in error);Q=sum(v*v for v in gold)
 return dict(squared_error=E,squared_norm=Q,exact=E==0,quality1=10000*E<=Q,quality2=2500*E<=Q,quality3=10000*E<=9*Q)


def scalar_attribution(value):
 if isinstance(value,dict):return {k:scalar_attribution(v) for k,v in value.items() if not (k.startswith('signed_') and isinstance(v,list))}
 if isinstance(value,list):return [scalar_attribution(v) for v in value]
 return value


def fixture_bytes(profile,seeds,build):
 """Input-only INT8 exporter: column-major W bytes followed by x, no MAJs."""
 verify_build(build)
 with tempfile.TemporaryDirectory(prefix='f3103-input-only-') as directory:
  path=Path(directory)/'input.txt';path.write_text(kernel_input(profile,[0],[seeds],dict(events_enabled=False)))
  data=subprocess.check_output([build['binary'],build['code_table'],'fixture_bytes',str(path)],timeout=60)
 expected=int(profile['M'])*int(profile['N'])+int(profile['N'])
 if len(data)!=expected:raise ValueError('input-only export size differs')
 return data


def run_chunk(config,out_dir,build=None):
 build=build or prepare();verify_build(build);out=Path(out_dir);out.mkdir(parents=True,exist_ok=True)
 if any((out/p).exists() for p in ('result.json','trials.jsonl.gz','trials.jsonl.gz.partial','events.jsonl.gz.partial')):raise FileExistsError('never overwrite an existing chunk')
 if (out/'config.json').exists() and json.loads((out/'config.json').read_text())!=config:raise ValueError('existing chunk config differs')
 atomic_json(out/'config.json',config)
 ids=config['trial_ids'];seeds=config['seeds'];seeds=[seeds[str(i)] for i in ids] if isinstance(seeds,dict) else seeds
 payload=kernel_input(config['profile'],ids,seeds,config);temporary=out/'kernel_input.txt.writing'
 with temporary.open('w') as f:f.write(payload);f.flush();os.fsync(f.fileno())
 temporary.replace(out/'kernel_input.txt')
 command=[build['binary'],build['code_table'],'run',str((out/'kernel_input.txt').resolve())]
 started=time.monotonic();done=[];aggregates={};costs={};event_counts=Counter();events_per_trial=Counter();proc=None;failure=None;rc=None
 names=('trials','metrics','events');paths={name:out/(name+'.jsonl.gz.partial') for name in names}
 def stop(signum,frame):raise InterruptedError('owned chunk interrupted; preserve actual completed identities')
 previous=signal.signal(signal.SIGTERM,stop);old_alarm=signal.getsignal(signal.SIGALRM);old_timer=signal.getitimer(signal.ITIMER_REAL)
 timeout=float(config.get('timeout_seconds',0))
 if timeout>0:signal.signal(signal.SIGALRM,stop);signal.setitimer(signal.ITIMER_REAL,min(timeout,old_timer[0]) if old_timer[0] else timeout)
 try:
  with (out/'native_stderr.log').open('w') as err,gzip.open(paths['trials'],'wt',compresslevel=3) as raw,gzip.open(paths['metrics'],'wt',compresslevel=3) as metrics,gzip.open(paths['events'],'wt',compresslevel=3) as events:
   events.write(canonical(dict(record_type='trace_header',code_hash=graph_descriptor(config['profile'],build)['code_hash'],code_variant=graph_descriptor(config['profile'],build)['code_variant'],config_sha256=digest(out/'config.json'),kernel_input_sha256=digest(out/'kernel_input.txt'),build_source_signature=build['source_signature'],graph_version=config['profile'].get('graph_version','canonical_full_tree_v1'),codec=config.get('event_codec',config['profile'].get('event_codec','state_delta_v1')),trial_ids=ids,events_enabled=config.get('events_enabled',config['profile'].get('events_enabled',True)),compact_flags=dict(full_commit=1,unmaterializable=2,alarm=4,diagnostic_PASS=8)))+'\n')
   proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=err,text=True,bufsize=1)
   records=0
   for line in proc.stdout:
    row=json.loads(line);records+=1
    if row.get('record_type') in ('event','state_delta_event'):
     trial=row['v'][0] if row['record_type']=='state_delta_event' else row['trial_id'];policy=('M1','P0')[row['v'][1]] if row['record_type']=='state_delta_event' else row['policy']
     if len(done)>=len(ids) or trial!=ids[len(done)]:raise ValueError('sparse event identity differs from active fixed trial')
     events.write(line);event_counts[policy]+=1;events_per_trial[trial]+=1
    else:
     index=len(done)
     if index>=len(ids) or row.get('trial_id')!=ids[index] or row.get('seeds')!=seeds[index]:raise ValueError('native row differs from exact fixed IDs/seeds')
     if set(row['outputs'])!=set(config.get('policies',['M0'] if not config['profile'].get('t',1) else ['M0','M1','P0'])):raise ValueError('policy output set differs')
     row['sparse_event_count']=events_per_trial[row['trial_id']]
     events.write(canonical(dict(record_type='trial_boundary',trial_id=row['trial_id'],event_records=row['sparse_event_count'],all_native_events_precede_this_boundary=True))+'\n');events.flush()
     raw.write(canonical(row)+'\n')
     scalar={key:row[key] for key in ('trial_id','trial','seeds','fixture_W_hash','fixture_x_hash','counters','policy_costs','fault_stream_hashes','host_kernel_seconds','graph_version','checked_nodes','attribution','sparse_event_count')}
     scalar['attribution']=scalar_attribution(row['attribution'])
     scalar['policies']={}
     for label,output in row['outputs'].items():
      q=quality(output,row['gold']);scalar['policies'][label]=q;aggregates.setdefault(label,Counter()).update(attempts=1,returned=1,success1=int(q['quality1']),success2=int(q['quality2']),success3=int(q['quality3']),exact=int(q['exact']))
      costs.setdefault(label,Counter()).update(row['policy_costs'][label])
     metrics.write(canonical(scalar)+'\n');done.append(row['trial_id']);raw.flush();metrics.flush();events.flush()
     atomic_json(out/'progress.json',dict(planned=len(ids),completed=len(done),pid=proc.pid,event_records=sum(event_counts.values())))
    if records%512==0 or row.get('record_type') not in ('event','state_delta_event'):
     events.flush()
     if config.get('max_output_bytes') and sum(p.stat().st_size for p in out.iterdir() if p.is_file())>config['max_output_bytes']:raise RuntimeError('fixed chunk output cap; partial identities retained')
   rc=proc.wait()
   if rc or done!=ids:raise RuntimeError('native did not complete exact predetermined chunk')
   events.write(canonical(dict(record_type='trace_footer',completed_trial_ids=done,event_records=sum(event_counts.values()),status='DONE'))+'\n')
 except BaseException as error:
  failure=type(error).__name__+': '+str(error);(out/'failure.txt').write_text(traceback.format_exc())
 finally:
  signal.signal(signal.SIGTERM,previous)
  if timeout>0:
   signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_alarm)
   signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)) if old_timer[0]>0 else 0,old_timer[1])
  if proc is not None and proc.poll() is None:
   proc.terminate()
   try:proc.wait(timeout=3)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
  for path in paths.values():
   if path.exists():
    with path.open('rb') as f:os.fsync(f.fileno())
 valid=False
 if failure is None:
  for name in names:
   observed=[];first=None;last=None
   with gzip.open(paths[name],'rt') as f:
    for line in f:
     row=json.loads(line)
     if first is None:first=row
     last=row
     if name!='events' or row.get('record_type')=='trial_boundary':observed.append(row['trial_id'])
   if observed!=ids:raise ValueError('closed CRC/EOF stream has wrong fixed trial IDs')
   if name=='events' and (first.get('record_type')!='trace_header' or last.get('record_type')!='trace_footer'):raise ValueError('closed event trace lacks header/footer')
  valid=True
  for name in names:paths[name].replace(out/(name+'.jsonl.gz'));paths[name]=out/(name+'.jsonl.gz')
 if failure is not None:
  # Reconstruct only fully written raw identities that also have a complete
  # event boundary. Original partial bytes are NEVER replaced or discarded.
  boundaries=[];recovered=[]
  try:
   with gzip.open(paths['events'],'rt') as f:
    for line in f:
     row=json.loads(line)
     if row.get('record_type')=='trial_boundary':boundaries.append(row['trial_id'])
  except (OSError,EOFError,json.JSONDecodeError):pass
  try:
   with gzip.open(paths['trials'],'rt') as f:
    for line in f:
     row=json.loads(line);index=len(recovered)
     if index>=len(ids) or index>=len(boundaries) or row.get('trial_id')!=ids[index] or boundaries[index]!=ids[index] or row.get('seeds')!=seeds[index]:break
     recovered.append(row)
  except (OSError,EOFError,json.JSONDecodeError):pass
  done=[row['trial_id'] for row in recovered];aggregates={};costs={}
  if recovered:
   new_raw=out/'recovered_trials.jsonl.gz';new_metrics=out/'recovered_metrics.jsonl.gz'
   with gzip.open(new_raw,'wt',compresslevel=3) as raw,gzip.open(new_metrics,'wt',compresslevel=3) as metrics:
    for row in recovered:
     raw.write(canonical(row)+'\n');scalar={key:row[key] for key in ('trial_id','trial','seeds','fixture_W_hash','fixture_x_hash','counters','policy_costs','fault_stream_hashes','host_kernel_seconds','graph_version','checked_nodes','attribution','sparse_event_count')};scalar['policies']={}
     scalar['attribution']=scalar_attribution(row['attribution'])
     for label,output in row['outputs'].items():
      q=quality(output,row['gold']);scalar['policies'][label]=q;aggregates.setdefault(label,Counter()).update(attempts=1,returned=1,success1=int(q['quality1']),success2=int(q['quality2']),success3=int(q['quality3']),exact=int(q['exact']));costs.setdefault(label,Counter()).update(row['policy_costs'][label])
     metrics.write(canonical(scalar)+'\n')
   paths['trials']=new_raw;paths['metrics']=new_metrics
 result=dict(status='DONE' if valid else 'PARTIAL',job_id=config['job_id'],producer_id=config.get('producer_id',config['job_id']),chunk_id=config.get('chunk_id',config['job_id']),
  profile=config['profile'],stage=config.get('stage','validation'),seed_namespace=config['seed_namespace'],planned_attempts=len(ids),completed_attempts=len(done),trial_ids=ids,completed_trial_ids=done,missing_trial_ids=[i for i in ids if i not in done],
  trial_file=paths['trials'].name,metrics_file=paths['metrics'].name,events_file=paths['events'].name,raw_sha256=digest(paths['trials']),events_sha256=digest(paths['events']),
  event_records=sum(event_counts.values()),event_records_by_policy=dict(event_counts),event_counts_by_trial=dict(events_per_trial),
  event_trace_complete=valid,complete_event_trial_ids=done,event_trace_boundary_rule='a completed trial boundary follows ALL native node events; original partial bytes retained',
  policies={k:dict(v) for k,v in aggregates.items()},policy_mean_costs={k:{a:b/max(1,len(done)) for a,b in v.items()} for k,v in costs.items()},
  graph=graph_descriptor(config['profile'],build),native_returncode=rc,error=failure,host_wall_seconds=time.monotonic()-started,finished_at=stamp(),CRC_EOF_verified=valid,kernel_input_sha256=digest(out/'kernel_input.txt'),command=command,
  build={key:build[key] for key in ('binary_sha256','solver_sha256','source_signature')},new_independent_sample_notice='Paired policy paths and exact predecessor replays are not additional independent samples')
 atomic_json(out/'result.json',result)
 result['output_bytes']=sum(p.stat().st_size for p in out.iterdir() if p.is_file());result['bytes_per_completed_attempt']=result['output_bytes']/max(1,len(done));atomic_json(out/'result.json',result)
 return result


def validate_backend(build,out_dir):
 sys.path.insert(0,str(CAMPAIGN));from validation.independent import validate_backend as validate
 return validate(build,out_dir)


def audit_run(root,build):
 verify_build(build);sys.path.insert(0,str(CAMPAIGN));from validation.audit import audit_run as audit
 return audit(root,build)
