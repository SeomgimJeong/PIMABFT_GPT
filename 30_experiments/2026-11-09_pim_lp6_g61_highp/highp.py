"""g61/L4096 high-p experiment: raw OFF vs one/two SECDED retries.

First F is stratified without the predecessor's F<=7 limitation. Retry strata
are F=0 and 1<=F<=K, sampled from their exact binomial conditional distribution.
Positive strata have four fixed repetitions, preventing a full F1 x F2 tree.
"""
import bisect
from collections import Counter
from decimal import Decimal,localcontext
from functools import lru_cache
import json
import math
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'2026-11-09_pim_retry_l2_mc'))
import engine as low
sys.path.insert(0,str(ROOT))
base=low.base
CONFIG=json.loads((ROOT/'config.json').read_text())
PS=tuple(CONFIG['p_eff']);G=CONFIG['g'];L=CONFIG['L'];POLICIES=tuple(CONFIG['policies'])
EXPOSURE=base.exposure(G)['E']
FIELDS=G+sum(base.code(G)[0]['base128_limb_counts'])
SITES_PER=FIELDS*(L//8)*32
NUMERIC=low.NUMERIC
BINARY=('final_due','wrong_accepted','accepted_exact','accepted_l2_le_1pct','accepted_l2_le_2pct','accepted_l2_le_3pct')
WORK=('retry_group_segments','retry_waves','retry_group_mac_updates','retry_wave_mac_updates',
      'retry_group_capture_bits','retry_group_acc_resets','retry_group_rechecks',
      'retry2_triggered','retry1_group_mac_updates','retry2_group_mac_updates')
METRICS=BINARY+NUMERIC+tuple('accepted_'+k for k in NUMERIC)+tuple('due_'+k for k in NUMERIC)+WORK+('retry_tail',)


@lru_cache(maxsize=None)
def binomial(E,p):
    with localcontext() as c:
        c.prec=80;q=Decimal(p);weights=[(Decimal(E)*(1-q).ln()).exp()];covered=weights[0]
        while 1-covered>Decimal(CONFIG['tail_budget_per_stage']):
            F=len(weights)
            weights.append(weights[-1]*(E-F+1)*q/(F*(1-q)));covered+=weights[-1]
        positive=sum(weights[1:]);cdf=[];mass=Decimal(0)
        if positive:
            for w in weights[1:]:mass+=w;cdf.append(float(mass/positive))
        return dict(weights=tuple(map(float,weights)),zero=float(weights[0]),positive=float(positive),
                    tail=float(max(Decimal(0),1-covered)),cdf=tuple(cdf),Fmax=len(weights)-1)


def rng(*parts):
    seed=int(base.sha_bytes('|'.join(map(str,(CONFIG['retry_seed_namespace'],)+parts)).encode())[:32],16)
    return random.Random(seed)


def retry_nodes(E,p,key):
    distribution=binomial(E,p)
    nodes=[dict(F=0,rep=0,weight=distribution['zero'],sites=[])]
    if distribution['positive']:
        n=CONFIG['positive_retry_samples']
        for rep in range(n):
            r=rng(*key,rep)
            F=min(1+bisect.bisect_right(distribution['cdf'],r.random()),distribution['Fmax'])
            nodes.append(dict(F=F,rep=rep,weight=distribution['positive']/n,
                              sites=sorted(r.sample(range(E),F))))
    return nodes,distribution['tail']


def retry(query,failed,delta,sites):
    local=[[] for _ in failed]
    for s in sites:
        owner,offset=divmod(s,SITES_PER);local[owner].append(offset)
    payload=[]
    for (group,segment,_,_),events in zip(failed,local):payload.extend([group,segment,len(events)]+events)
    results=query('many',len(failed),*payload)
    if len(results)!=len(failed):raise RuntimeError('batched retry length mismatch')
    repaired=dict(delta);states=[]
    for checkpoint,events,result in zip(failed,local,results):
        group,_,_,old=checkpoint;state=result['state'];states.append(state)
        if not events and (state>=2 or result['delta']):raise RuntimeError('hard-only retry is not exact')
        if state<2:
            for row,value in old:repaired[group*G+row]=repaired.get(group*G+row,0)-value
            for row,value in result['delta']:repaired[group*G+row]=repaired.get(group*G+row,0)+value
    return states,repaired


def trial(session,draw,mode,Q):
    lane=draw['hard_lane'];mi=base.MODES.index(mode)
    def query(command,*args):
        if command=='many':return session('many',L,mi,lane,0,*args)
        return session(command,L,mi,lane,*args)
    first=query('first',*draw['soft_sites']);failed=first['failed'];delta=dict(first['delta'])
    initial=low.numeric(delta,bool(failed),Q);raw=low.numeric(first['raw_delta'],False,Q)
    record=dict(mode=mode,initial=initial,raw=raw,first_failed=failed,first_corrected=first['corrected'],p_results={})
    E1=len(failed)*SITES_PER;work1=low.issue(failed,G,L)
    for p in PS:
        if draw['F']>binomial(EXPOSURE,p)['Fmax']:continue
        leaves1=[];leaves2=[];cost=Counter(work1);cost['retry1_group_mac_updates']=work1['retry_group_mac_updates']
        if not failed:
            leaf=dict(weight=1.0,numeric=initial,F1=-1,rep1=0,E2=0,F2=-1,rep2=0)
            record['p_results'][p]=dict(E1=0,tail_once=0,tail_twice=0,once=[leaf],twice=[leaf],cost_once={},cost_twice={})
            continue
        nodes1,tail1=retry_nodes(E1,p,(draw['draw_key'],mode,p,'retry1'))
        tail2=tail1
        for n1 in nodes1:
            states,d1=retry(query,failed,delta,n1['sites']);due1=any(s>=2 for s in states)
            m1=low.numeric(d1,due1,Q)
            a=dict(weight=n1['weight'],numeric=m1,F1=n1['F'],rep1=n1['rep'],E2=0,F2=-1,rep2=0)
            a['unresolved_indices']=[i for i,s in enumerate(states) if s>=2]
            leaves1.append(a)
            unresolved=[f for f,s in zip(failed,states) if s>=2]
            if not unresolved:leaves2.append(a);continue
            E2=len(unresolved)*SITES_PER
            work2=low.issue(unresolved,G,L)
            for k,v in work2.items():cost[k]+=n1['weight']*v
            cost['retry2_triggered']+=n1['weight']
            cost['retry2_group_mac_updates']+=n1['weight']*work2['retry_group_mac_updates']
            nodes2,tail=retry_nodes(E2,p,(draw['draw_key'],mode,p,'retry2',n1['F'],n1['rep']))
            tail2+=n1['weight']*tail
            for n2 in nodes2:
                states2,d2=retry(query,unresolved,d1,n2['sites'])
                leaves2.append(dict(weight=n1['weight']*n2['weight'],numeric=low.numeric(d2,any(s>=2 for s in states2),Q),
                                    F1=n1['F'],rep1=n1['rep'],E2=E2,F2=n2['F'],rep2=n2['rep']))
        record['p_results'][p]=dict(E1=E1,tail_once=tail1,tail_twice=tail2,once=leaves1,twice=leaves2,
                                    cost_once=dict(work1,retry1_group_mac_updates=work1['retry_group_mac_updates']),cost_twice=dict(cost))
    return record


def scores(record):
    import numpy as np
    out=np.zeros((3,3,len(METRICS)));maxes=np.zeros((3,3,len(NUMERIC)))
    for ip,p in enumerate(PS):
        if p not in record['p_results']:continue
        info=record['p_results'][p]
        for policy in range(3):
            leaves=[dict(weight=1.0,numeric=record['raw'])] if policy==0 else info['once' if policy==1 else 'twice']
            for leaf in leaves:
                m=leaf['numeric'];w=leaf['weight'];values={k:float(m[k]) for k in BINARY+NUMERIC}
                for k in NUMERIC:
                    values['accepted_'+k]=float(m[k])*(not m['final_due'])
                    values['due_'+k]=float(m[k])*m['final_due']
                    maxes[policy,ip,NUMERIC.index(k)]=max(maxes[policy,ip,NUMERIC.index(k)],float(m[k]))
                for j,k in enumerate(METRICS):out[policy,ip,j]+=w*values.get(k,0)
            if policy:
                work=info['cost_once' if policy==1 else 'cost_twice']
                for k in WORK:out[policy,ip,METRICS.index(k)]=work.get(k,0)
                out[policy,ip,METRICS.index('retry_tail')]=info['tail_once' if policy==1 else 'tail_twice']
    return out,maxes
