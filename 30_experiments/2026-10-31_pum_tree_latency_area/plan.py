"""Frozen EXP31-03 identities, balanced strength/channel allocation and FIFO budget."""
from __future__ import annotations
import hashlib,heapq,importlib.util,json,math,sys
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'2026-10-31_architecture_sec_tec_frontier'
spec=importlib.util.spec_from_file_location('_exp31_02_design',OLD/'design.py');design=importlib.util.module_from_spec(spec);sys.modules[spec.name]=design;spec.loader.exec_module(design)
POLICIES=('M0','M1','P0');TREE='balanced_tree_growing_level_width'
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
def seeds(ns,i):
 assert type(i) is int and i>=0
 return {f:int.from_bytes(hashlib.sha256(canonical([ns,i,f]).encode()).digest()[:8],'big') for f in ('W','x','data','check')}
def supported_code(g,t):return t==1 and g in (2,4,8,16,32,64) or t==3 and g in (2,4,8)
def profile(c,g,L,p,fault,t=1):
 assert supported_code(g,t) and L in c['search']['L_candidates']
 return dict(architecture=c['architecture']['primary'],schedule=TREE,M=4096,N=4096,g=g,L=L,B=0,t=t,code='SEC' if t==1 else 'TEC',code_hash=digest(design.coefficients(g,t)),p=p,fault_profile=fault,input_family='synthetic_fullrange',MAJ3_only=True,healthy_boundary=c['healthy'],graph_version='canonical_full_tree_v1',stateful_feedback_policy='full_tuple_raw_on_due_or_unmaterializable_patch',events_enabled=True,event_codec='state_delta_v1',attribution_vectors=True,full_PUM=True)
def pilot_candidates(c):
 # Four references first, then independent-axis anchors in round-robin strata.
 strata=[]
 for t,f in ((1,c['fault_profiles'][0]),(3,c['fault_profiles'][1]),(1,c['fault_profiles'][1]),(3,c['fault_profiles'][0])):
  pairs=[[4,2]]+[x for x in c['search']['SEC_anchors' if t==1 else 'TEC_anchors'] if x!=[4,2]]
  strata.append([profile(c,g,L,f['p'],f['id'],t) for g,L in pairs])
 result=[]
 for j in range(max(map(len,strata))):
  for s in strata:
   if j<len(s):result.append(s[j])
 assert len(result)==60 and len({digest(x) for x in result})==60
 return result
def make_plan(stage,profiles,attempts,namespace):
 assert type(attempts) is int and attempts>0 and (stage!='confirmation' or attempts==2000)
 assert len({digest(p) for p in profiles})==len(profiles)
 jobs=[dict(job_id=f'{stage}_{k:03d}_{digest(p)[:12]}',profile=p,attempts=attempts,trial_ids=list(range(attempts)),policies=list(POLICIES),seed_namespace=namespace) for k,p in enumerate(profiles)]
 return dict(stage=stage,seed_namespace=namespace,attempts_per_producer=attempts,jobs=jobs,paired_policies=list(POLICIES),policies_are_independent_samples=False,seed_law='SHA256(canonicalJSON([namespace,global_trial_id,field])) first8bytes big-endian uint64',selection_precedes_all_stage_draws=True)
def chunks(plan,chunk_size=8):
 result=[]
 for job in plan['jobs']:
  for offset in range(0,len(job['trial_ids']),chunk_size):
   ids=job['trial_ids'][offset:offset+chunk_size]
   result.append(dict(job_id=job['job_id'],producer_id=job['job_id'],chunk_id=f"{job['job_id']}-{offset:06d}",profile=job['profile'],stage=plan['stage'],seed_namespace=plan['seed_namespace'],trial_ids=ids,seeds=[seeds(plan['seed_namespace'],i) for i in ids],policies=list(POLICIES)))
 return result
def estimated_wall(profiles,n,rates,workers,safety=1.35,chunk_size=8):
 # EXACT same FIFO order as run_stage; no LPT/FIFO mismatch.
 loads=[0.0]*workers;heapq.heapify(loads)
 for p in profiles:
  rate=rates.get(digest(p))
  if rate is None or not math.isfinite(rate) or rate<=0:return math.inf
  for offset in range(0,n,chunk_size):
   t=heapq.heappop(loads);heapq.heappush(loads,t+(rate*min(chunk_size,n-offset)+.75)*safety)
 return max(loads,default=0)
def measured(rows):
 result=[]
 for raw in rows:
  if raw.get('stage') not in ('pilot','refinement') or raw.get('policy')!='P0' or raw.get('status')!='DONE':continue
  x=dict(raw);x['profile']=json.loads(x['profile']) if isinstance(x['profile'],str) else x['profile']
  if x['profile'].get('graph_version')!='canonical_full_tree_v1' or (x['profile'].get('M'),x['profile'].get('N'))!=(4096,4096) or x['profile'].get('input_family')!='synthetic_fullrange':continue
  for k in ('success_rate','upper_one_sided_95','lower_one_sided_95'):x[k]=float(x[k])
  x['epsilon_percent']=int(x['epsilon_percent']);x['n']=int(x['n']);result.append(x)
 latest={}
 for x in result:
  key=(digest(x['profile']),x['epsilon_percent'])
  if key not in latest or x['n']>latest[key]['n']:latest[key]=x
 return list(latest.values())
def rank(x):
 # Measured numerical success first; logical work only nominates, not latency.
 return (0 if x['success_rate']>=.99 else 1,0 if x['success_rate']>=.99 else -x['success_rate'],float(x.get('MODEL_latency_mean_ns',math.inf)),float(x.get('repair_invocations_mean',math.inf)),float(x.get('MAJ_mean',math.inf)),-x['n'],digest(x['profile']))
def refinement_candidates(c,rows):
 rows=measured(rows);out=[]
 for eps in (1,2,3):
  for t,f in ((1,c['fault_profiles'][0]),(3,c['fault_profiles'][1]),(1,c['fault_profiles'][1]),(3,c['fault_profiles'][0])):
   options=[x for x in rows if x['epsilon_percent']==eps and x['profile']['t']==t and x['profile']['fault_profile']==f['id']]
   if options:
    p=min(options,key=rank)['profile']
    if p not in out:out.append(p)
 # Independent-axis neighbors, frozen before any fresh refinement draw.
 for p in list(out):
  for g,L in ((p['g'],p['L']//2),(p['g'],p['L']*2),(p['g']//2,p['L']),(p['g']*2,p['L'])):
   if g not in c['search']['g_candidates_by_code'][p['code']] or L not in c['search']['L_candidates']:continue
   v=profile(c,g,L,p['p'],p['fault_profile'],p['t'])
   if v not in out:out.append(v)
 # First4 preserve both strengths/channels; then alternate strength fairly.
 return out[:c['search']['max_refinement_producers']]
def confirmation_nominations(c,rows):
 rows=measured(rows);out=[];seen=set()
 strata=((1,c['fault_profiles'][0]),(3,c['fault_profiles'][1]),(1,c['fault_profiles'][1]),(3,c['fault_profiles'][0]))
 def choose(t,f,epsilon,reason):
  opts=[x for x in rows if x['epsilon_percent']==epsilon and x['profile']['t']==t and x['profile']['fault_profile']==f['id'] and x['upper_one_sided_95']>=.99 and digest(x['profile']) not in seen]
  if not opts:return False
  x=min(opts,key=rank);p=x['profile'];seen.add(digest(p))
  out.append(dict(profile=p,nomination_epsilon_percent=epsilon,source_stage=x['stage'],source_n=x['n'],source_rate=x['success_rate'],reason=reason));return True
 # Reserve a promising point for each strength/channel before any extra slot.
 for t,f in strata:
  for epsilon in (1,2,3):
   if choose(t,f,epsilon,'reserved strength/channel; smallest promising epsilon first'):break
 for epsilon in (2,3):
  for t,f in strata:
   if len(out)>=c['search']['max_heldout_producers']:break
   choose(t,f,epsilon,'additional distinct epsilon latency/repair alternative')
 return out[:c['search']['max_heldout_producers']]
def selftest():
 c=json.loads((HERE/'config.json').read_text());ps=pilot_candidates(c);p=make_plan('pilot',ps[:2],16,'unit');cs=chunks(p)
 assert len(cs)==4 and sum(len(x['trial_ids']) for x in cs)==32
 assert cs[0]['seeds'][0]==cs[2]['seeds'][0]
 assert seeds('other',0)!=cs[0]['seeds'][0]
 rates={digest(x):j+1 for j,x in enumerate(ps[:3])}
 assert estimated_wall(ps[:3],16,rates,2)>0
 assert not supported_code(16,3)
 return dict(status='PASS',groups=6,new_MC_samples=0)
if __name__=='__main__':print(json.dumps(selftest()))
