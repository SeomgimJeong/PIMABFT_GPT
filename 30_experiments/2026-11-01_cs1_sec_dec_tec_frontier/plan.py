"""Frozen CS-1 SEC/DEC/TEC search identities and resource-blind outcome selection."""
from __future__ import annotations
import hashlib,heapq,json,math
from pathlib import Path
import codes
HERE=Path(__file__).resolve().parent
POLICIES=('M0','M1','P0')
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def seeds(namespace,trial):
 assert type(trial) is int and trial>=0
 return {k:int.from_bytes(hashlib.sha256(canonical([namespace,trial,k]).encode()).digest()[:8],'big') for k in ('W','x','data','check')}
def supported_code(g,t):return g in (2,4,8,16,32,64) and t in (1,2,3) and (t!=3 or g<=8)
def variant(g,t):return 'sec_signed_slopes_v1' if t==1 else 'compact_tec_v1' if t==3 else 'dec_compact_prefix4_v1' if g<=8 else 'dec_positive_moments4_v1'
def profile(c,g,L,t):
 assert supported_code(g,t) and L in c['search']['L_candidates']
 return dict(architecture=c['architecture']['primary'],schedule=c['architecture']['schedule'],M=4096,N=4096,g=g,L=L,B=0,t=t,code={1:'SEC',2:'DEC',3:'TEC'}[t],code_hash=codes.describe(g,t)['matrix_sha256'],code_variant=variant(g,t),p=1.7e-6,fault_profile=c['fault_profiles'][0]['id'],input_family='synthetic_fullrange',MAJ3_only=True,healthy_boundary=c['policy']['healthy'],graph_version='canonical_full_tree_v1',stateful_feedback_policy='full_tuple_raw_on_due_or_unmaterializable_patch',events_enabled=True,event_codec='state_delta_v1',attribution_vectors=True,full_PUM=True)
def pilot_candidates(c):
 rows=json.loads((HERE/'planning/pilot_requests.json').read_text())['requests']
 out=[profile(c,r['profile']['g'],r['profile']['L'],r['profile']['t']) for r in rows]
 assert len(out)==93 and len({digest(p) for p in out})==93
 assert [(p['g'],p['L'],p['t']) for p in out[:9]]==[(g,L,t) for g,L in ((4,2),(8,1),(8,2)) for t in (1,2,3)]
 return out
def make_plan(stage,profiles,attempts,namespace):
 assert type(attempts) is int and attempts>0 and (stage!='confirmation' or attempts==2000)
 assert len({digest(p) for p in profiles})==len(profiles)
 jobs=[dict(job_id=f'{stage}_{i:03d}_{digest(p)[:12]}',profile=p,attempts=attempts,trial_ids=list(range(attempts)),policies=list(POLICIES),seed_namespace=namespace) for i,p in enumerate(profiles)]
 return dict(stage=stage,seed_namespace=namespace,attempts_per_producer=attempts,jobs=jobs,paired_policies=list(POLICIES),policies_are_independent_samples=False,seed_law='SHA256(canonicalJSON([namespace,global_trial_id,field])) first8bytes big-endian uint64',selection_precedes_all_stage_draws=True)
def chunks(frozen,chunk_size=8):
 return [dict(job_id=j['job_id'],producer_id=j['job_id'],chunk_id=f"{j['job_id']}-{offset:06d}",profile=j['profile'],stage=frozen['stage'],seed_namespace=frozen['seed_namespace'],trial_ids=(ids:=j['trial_ids'][offset:offset+chunk_size]),seeds=[seeds(frozen['seed_namespace'],i) for i in ids],policies=list(POLICIES)) for j in frozen['jobs'] for offset in range(0,len(j['trial_ids']),chunk_size)]
def estimated_wall(profiles,n,rates,workers,safety=1.35,chunk_size=8):
 assert workers>=1
 loads=[0.0]*workers;heapq.heapify(loads)
 for p in profiles:
  rate=rates.get(digest(p))
  if rate is None or not math.isfinite(rate) or rate<=0:return math.inf
  for offset in range(0,n,chunk_size):
   t=heapq.heappop(loads);heapq.heappush(loads,t+(rate*min(chunk_size,n-offset)+.75)*safety)
 return max(loads,default=0)
def measured(rows):
 latest={}
 for raw in rows:
  if raw.get('stage') not in ('pilot','refinement') or raw.get('policy')!='P0' or raw.get('status')!='DONE':continue
  x=dict(raw);p=json.loads(x['profile']) if isinstance(x['profile'],str) else x['profile'];x['profile']=p
  if (p.get('M'),p.get('N'),p.get('p'),p.get('graph_version'))!=(4096,4096,1.7e-6,'canonical_full_tree_v1') or p.get('input_family')!='synthetic_fullrange':continue
  for k in ('success_rate','upper_one_sided_95','lower_one_sided_95'):x[k]=float(x[k])
  x['epsilon_percent']=int(x['epsilon_percent']);x['n']=int(x['n']);key=(digest(p),x['epsilon_percent'])
  if key not in latest or x['n']>latest[key]['n']:latest[key]=x
 return list(latest.values())
def rank(x):
 # Actual latency/repair where measured, structural counts explicitly fallback.
 return (0 if x['success_rate']>=.99 else 1,0 if x['success_rate']>=.99 else -x['success_rate'],float(x.get('MODEL_latency_mean_ns',math.inf)),float(x.get('repair_invocations_mean',math.inf)),float(x.get('MAJ_mean',math.inf)),float(x.get('normal_verification_terms_mean',math.inf)),-x['n'],digest(x['profile']))
def refinement_candidates(c,rows):
 data=measured(rows);out=[]
 for eps in (1,2,3):
  for t in (1,2,3):
   choices=[x for x in data if x['profile']['t']==t and x['epsilon_percent']==eps]
   if choices:
    p=min(choices,key=rank)['profile']
    if p not in out:out.append(p)
 # Round-robin code neighbors, one axis at a time; no monotonicity assumption.
 pools={t:[] for t in (1,2,3)}
 for p in list(out):
  for g,L in ((p['g'],p['L']//2),(p['g'],p['L']*2),(p['g']//2,p['L']),(p['g']*2,p['L'])):
   if not supported_code(g,p['t']) or L not in c['search']['L_candidates']:continue
   v=profile(c,g,L,p['t'])
   if v not in out and v not in pools[p['t']]:pools[p['t']].append(v)
 for i in range(max(map(len,pools.values()),default=0)):
  for t in (1,2,3):
   if i<len(pools[t]) and pools[t][i] not in out:out.append(pools[t][i])
 return out[:c['search']['max_refinement_producers']]
def confirmation_nominations(c,rows):
 data=measured(rows);out=[];seen=set()
 def choose(t,eps,why):
  choices=[x for x in data if x['profile']['t']==t and x['epsilon_percent']==eps and x['upper_one_sided_95']>=.99 and digest(x['profile']) not in seen]
  if not choices:return False
  x=min(choices,key=rank);p=x['profile'];seen.add(digest(p));out.append(dict(profile=p,nomination_epsilon_percent=eps,source_stage=x['stage'],source_n=x['n'],source_rate=x['success_rate'],reason=why));return True
 for t in (1,2,3):
  for eps in (1,2,3):
   if choose(t,eps,'reserved code; strictest promising epsilon first'):break
 for eps in (2,3):
  for t in (1,2,3):
   if len(out)<c['search']['max_confirmation_producers']:choose(t,eps,'distinct lower-cost epsilon alternative')
 return out[:c['search']['max_confirmation_producers']]
def selftest():
 c=json.loads((HERE/'config.json').read_text());ps=pilot_candidates(c);a=make_plan('pilot',ps[:3],16,'control');cs=chunks(a)
 assert len(cs)==6 and sum(len(x['trial_ids']) for x in cs)==48
 assert cs[0]['seeds'][0]==cs[2]['seeds'][0]==cs[4]['seeds'][0]
 assert seeds('other',0)!=cs[0]['seeds'][0]
 assert all(p['p']==1.7e-6 for p in ps) and not supported_code(16,3)
 rates={digest(x):i+1 for i,x in enumerate(ps[:3])};assert estimated_wall(ps[:3],16,rates,2)>0
 assert len({p['code_hash'] for p in ps[:3]})==3
 return dict(status='PASS',groups=7,new_MC_samples=0)
if __name__=='__main__':print(json.dumps(selftest()))
