"""Lossless state_delta_v1 codec and service metadata without MAJ resampling.

v = trial, policy(0 M1/1 P0), first, start, terms, level, decoder_state,
    solver_steps, flags, actual_local_MAJ_faults.
flags:1 full candidate commit;2 unmaterializable;4 alarm;8 diagnostic PASS.
eta is raw minus committed child sum, or raw minus intended healthy bottom.
patch is candidate minus raw. Committed aliases candidate iff flag1, else raw.
All nonzero syndrome, nonzero eta, or local fault records are saved. Omitted
PASS has eta=patch=0, no local faults: it is exactly the committed child sum.
"""
from __future__ import annotations
import gzip
import hashlib
import json
import math
from pathlib import Path


def code_K(profile):
 if int(profile.get('t',1))==0:return []
 from .codegen import design
 return design.coefficients(int(profile['g']),int(profile.get('t',1)))


def source_bits(K,actual):
 bits=[8]*actual
 for row in K:
  lo=sum(k*(-128 if k>0 else 127) for k in row[:actual]);hi=sum(k*(127 if k>0 else -128) for k in row[:actual]);b=1
  while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
  bits.append(b)
 return bits


def geometry(profile,first=0):
 N,L=int(profile['N']),int(profile['L']);nodes=[];all_nodes=[]
 for start in range(0,N,L):
  n=dict(first=first,start=start,terms=min(L,N-start),level=0,children=[],parent=None);nodes.append(n);all_nodes.append(n)
 while len(nodes)>1:
  next_nodes=[]
  for k in range(0,len(nodes),2):
   if k+1==len(nodes):next_nodes.append(nodes[k]);continue
   a,b=nodes[k:k+2];n=dict(first=first,start=a['start'],terms=a['terms']+b['terms'],level=max(a['level'],b['level'])+1,children=[(a['start'],a['terms']),(b['start'],b['terms'])],parent=None)
   a['parent']=b['parent']=(n['start'],n['terms']);all_nodes.append(n);next_nodes.append(n)
  nodes=next_nodes
 return all_nodes


def node_id(first,start,terms):return f'g{first}:n{start}:{terms}'
def ceil_log2(x):return (x-1).bit_length()


def local_work(profile,bits,start,terms,level):
 result=dict(MAJ=0,COPY=0,NOT=0,INIT=0)
 if level==0:
  for b in bits:
   result['MAJ']+=terms*(29*b+21);result['COPY']+=terms*(80*b+56);result['NOT']+=terms*(15*b+15);result['INIT']+=terms*(96*b+86)
   result['INIT']+=int(profile.get('graph_version','canonical_full_tree_v1')=='exp31_02_legacy_v1' or start==0)
   nodes=[1]*terms
   while len(nodes)>1:
    nxt=[]
    for k in range(0,len(nodes),2):
     if k+1==len(nodes):nxt.append(nodes[k]);continue
     count=nodes[k]+nodes[k+1];w=b+8+ceil_log2(count);result['MAJ']+=3*w;result['COPY']+=8*w;result['NOT']+=2*w;result['INIT']+=10*w+1;nxt.append(count)
    nodes=nxt
 else:
  for b in bits:
   w=b+8+ceil_log2(terms);result['MAJ']+=3*w;result['COPY']+=8*w;result['NOT']+=2*w;result['INIT']+=10*w+1
 return result


def _normalize(record,profile,K):
 if record.get('record_type')=='event':return record
 if record.get('record_type')!='state_delta_event':raise ValueError('unknown sparse record type')
 v=record['v']
 if len(v)!=10 or any(type(x) is not int for x in v):raise ValueError('compact integer event header differs')
 trial,policy,first,start,terms,level,state,steps,flags,faults=v
 if policy not in (0,1) or flags&~15:raise ValueError('compact policy/flag outside schema')
 actual=min(int(profile['g']),int(profile['M'])-first);r=2*int(profile.get('t',1));bits=source_bits(K,actual);widths=[b+8+ceil_log2(terms) for b in bits]
 for label in ('eta','patch'):
  pairs=record[label]
  if any(len(pair)!=2 or any(type(x) is not int for x in pair) or not 0<=pair[0]<actual+r or pair[1]==0 for pair in pairs) or len({p[0] for p in pairs})!=len(pairs):raise ValueError('sparse delta is not unique exact nonzero role/value pairs')
 work=local_work(profile,bits,start,terms,level);work.update(faults=faults,normal_terms=actual*r,capture_bits=sum(widths),capture_bytes=sum((w+7)//8 for w in widths))
 full=bool(flags&1);work.update(feedback_bits=sum(widths) if full else 0,feedback_bytes=sum((w+7)//8 for w in widths) if full else 0)
 changed=[p[0] for p in record['patch']];committed=changed if full else []
 return dict(record_type='event',trial_id=trial,policy=('M1','P0')[policy],first=first,start=start,terms=terms,level=level,g=actual,r=r,node_id=node_id(first,start,terms),
  decoder_state=state,solver_steps=steps,full_commit=full,unmaterializable=bool(flags&2),alarm=bool(flags&4),diagnostic_only=bool(flags&8),
  changed_fields=changed,committed_changed_fields=committed,changed_DATA_fields=[i for i in committed if i<actual],changed_CHECK_fields=[i for i in committed if i>=actual],
  candidate_changed_DATA_fields=[i for i in changed if i<actual],candidate_changed_CHECK_fields=[i for i in changed if i>=actual],widths=widths,local_work=work,
  eta_sparse=record['eta'],candidate_patch_sparse=record['patch'],syndrome=record['syndrome'],event_codec='state_delta_v1')


def iter_service_events(config,events_path):
 """Normalize service metadata only; does not reconstruct W/x or state words.

Complete chunks must close CRC/EOF and every planned trial boundary/footer.
For a closed PARTIAL result, only explicit complete_event_trial_ids are yielded;
the incomplete native attempt remains infrastructure-aborted, never DUE.
"""
 path=Path(events_path);profile=config['profile'];K=code_K(profile);header=None;footer=None;boundaries=[];counts={};expected=list(config['trial_ids']);policy_counts={}
 result_path=path.parent/'result.json';result=json.loads(result_path.read_text()) if result_path.exists() else None
 partial=bool(result and result.get('status')=='PARTIAL');allowed=set(result.get('complete_event_trial_ids',[])) if partial else set(expected)
 cfg_path=path.parent/'config.json'
 with gzip.open(path,'rt') as stream:
  for line in stream:
   record=json.loads(line);kind=record.get('record_type')
   if kind=='trace_header':
    if header is not None or footer is not None:raise ValueError('duplicate/misplaced trace header')
    header=record
    if record['trial_ids']!=expected:raise ValueError('trace planned IDs differ')
    if record.get('graph_version')!=profile.get('graph_version','canonical_full_tree_v1'):raise ValueError('trace graph differs')
    declared=profile.get('event_codec','state_delta_v1')
    if record.get('codec')!=config.get('event_codec',declared):raise ValueError('trace declared codec differs')
    expected_hash=hashlib.sha256(json.dumps(K,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if record.get('code_hash')!=expected_hash:raise ValueError('trace matrix hash differs')
    if profile.get('code_hash') and profile['code_hash']!=expected_hash:raise ValueError('profile matrix hash differs')
    from .codegen import code_variant
    variant=code_variant(int(profile['g']),int(profile.get('t',1))) if int(profile.get('t',1)) else 'unprotected'
    if record.get('code_variant')!=variant:raise ValueError('trace code variant differs')
    if profile.get('code_variant') and profile['code_variant']!=variant:raise ValueError('profile code variant differs')
    kernel_path=path.parent/'kernel_input.txt'
    if kernel_path.exists() and hashlib.sha256(kernel_path.read_bytes()).hexdigest()!=record.get('kernel_input_sha256'):raise ValueError('trace kernel input SHA differs')
    if result and result.get('kernel_input_sha256')!=record.get('kernel_input_sha256'):raise ValueError('event/result kernel input SHA differs')
    if result and record['build_source_signature']!=result['build']['source_signature']:raise ValueError('event/result build signatures differ')
    if cfg_path.exists() and hashlib.sha256(cfg_path.read_bytes()).hexdigest()!=record['config_sha256']:raise ValueError('event config SHA differs')
    if record.get('codec',profile.get('event_codec','full_v1')) not in ('full_v1','state_delta_v1'):raise ValueError('unknown declared codec')
    continue
   if header is None or footer is not None:raise ValueError('record outside trace boundaries')
   if kind=='trace_footer':footer=record;continue
   if kind=='trial_boundary':
    trial=record['trial_id'];index=len(boundaries)
    if record.get('all_native_events_precede_this_boundary') is not True:raise ValueError('false native completion boundary')
    if index>=len(expected) or trial!=expected[index] or record['event_records']!=counts.get(trial,0):raise ValueError('trial boundary/count differs')
    boundaries.append(trial);continue
   normalized=_normalize(record,profile,K);trial=normalized['trial_id'];index=len(boundaries)
   if index>=len(expected) or trial!=expected[index]:raise ValueError('event outside active trial boundary')
   counts[trial]=counts.get(trial,0)+1;policy_counts[normalized['policy']]=policy_counts.get(normalized['policy'],0)+1
   if trial in allowed:yield normalized
 if header is None:raise ValueError('missing trace header')
 if result and result.get('event_records')!=sum(counts.values()):raise ValueError('event/result count differs')
 if result and result.get('event_records_by_policy')!=policy_counts:raise ValueError('event/result policy count differs')
 if partial:
  if not allowed<=set(boundaries):raise ValueError('partial trace lacks a completed identity boundary')
 else:
  if footer is None or footer.get('status')!='DONE' or boundaries!=expected or footer['completed_trial_ids']!=expected or footer['event_records']!=sum(counts.values()):raise ValueError('complete trace footer/identity count differs')


def iter_reconstructed_nodes(config,events_path,build,trial_id,include_omitted=False):
 """Losslessly reconstruct one trial, group at a time, using healthy integer ops.

No MAJ draw, decoder action or healthy source is changed. The INT8 fixture is
input-only native export; NumPy prefix DATA sums and Python-int CHECK products
regenerate intended subtrees. Memory scales with one group's DAG + sparse trace.
"""
 import numpy as np
 from . import backend
 profile=config['profile'];M,N,g=map(int,(profile['M'],profile['N'],profile['g']));K=code_K(profile)
 rows=[event for event in iter_service_events(config,events_path) if event['trial_id']==trial_id]
 sparse={(e['policy'],e['first'],e['start'],e['terms']):e for e in rows}
 if len(sparse)!=len(rows):raise ValueError('duplicate compact node/policy event')
 seed_rows=config['seeds'];seeds=seed_rows[str(trial_id)] if isinstance(seed_rows,dict) else seed_rows[config['trial_ids'].index(trial_id)]
 data=backend.fixture_bytes(profile,seeds,build);W=np.frombuffer(data[:M*N],dtype=np.int8).reshape(N,M);x=np.frombuffer(data[M*N:],dtype=np.int8).astype(np.int64)
 if N*16384*max((sum(abs(k) for k in row) for row in K),default=1)>=2**62:raise ValueError('healthy NumPy-prefix bound requires Python-wide implementation')
 for first in range(0,M,g):
  actual=min(g,M-first);bits=source_bits(K,actual);roles=len(bits);prefix=np.zeros((N+1,actual),dtype=np.int64);np.cumsum(W[:,first:first+actual].astype(np.int64)*x[:,None],axis=0,out=prefix[1:])
  states={'M1':{},'P0':{}}
  for node in geometry(profile,first):
   start,terms=node['start'],node['terms'];d=[int(v) for v in prefix[start+terms]-prefix[start]];clean=d+[sum(k*v for k,v in zip(row[:actual],d)) for row in K]
   for policy in ('M1','P0'):
    key=(policy,first,start,terms);event=sparse.get(key)
    if node['children']:
     a,b=[states[policy][child] for child in node['children']];inherited=[u+v for u,v in zip(a,b)]
    else:inherited=clean
    if event and event.get('event_codec')!='state_delta_v1':
     raw=event['raw'];candidate=event['candidate'];committed=event['committed'];eta=[a-b for a,b in zip(raw,inherited)]
    else:
     raw=list(inherited)
     for role,delta in event['eta_sparse'] if event else []:raw[role]+=delta
     candidate=list(raw)
     for role,delta in event['candidate_patch_sparse'] if event else []:candidate[role]+=delta
     committed=candidate if event and event['full_commit'] else raw;eta=[a-b for a,b in zip(raw,inherited)]
    syn=[sum(k*v for k,v in zip(row[:actual],raw[:actual]))-raw[actual+a] for a,row in enumerate(K)]
    if event:
     if syn!=event['syndrome']:raise ValueError('lossless reconstructed syndrome differs')
    elif any(syn):raise ValueError('omitted PASS has nonzero syndrome')
    states[policy][(start,terms)]=committed
    if event or include_omitted:
     base=dict(event or {},policy=policy,trial_id=trial_id,first=first,start=start,terms=terms,level=node['level'],node_id=node_id(first,start,terms),
       child_ids=[node_id(first,*child) for child in node['children']],parent_id=node_id(first,*node['parent']) if node['parent'] else '',
       raw=raw,candidate=candidate,committed=committed,clean_evaluation_only=clean,syndrome=syn,eta=eta,widths=[b+8+ceil_log2(terms) for b in bits],
       omitted_PASS=event is None)
     if event is None:base.update(decoder_state=-1 if policy=='M1' else 0,solver_steps=0,full_commit=False,unmaterializable=False,alarm=False)
     yield base
