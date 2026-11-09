"""Read-only independent delta/norm, positive-binomial and reporting audit."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import lru_cache
import gzip
import importlib.util
import json
import math
from pathlib import Path

from highp import ROOT,base,low,CONFIG,PS,G,L,POLICIES,EXPOSURE,FIELDS,SITES_PER,NUMERIC,BINARY,WORK,METRICS
from highp_campaign import draw_at
spec=importlib.util.spec_from_file_location('previous_numeric_audit',low.ROOT/'audit.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
np=base.np


def close(a,b,label):
    if not math.isclose(float(a),float(b),rel_tol=5e-10,abs_tol=1e-26):raise RuntimeError('independent audit '+str((label,a,b)))


@lru_cache(maxsize=None)
def dist(E,p):
    weights,tail=reference.binomial(E,p)
    return weights[0],math.fsum(weights[1:]),tail,len(weights)-1


def work(n):
    return dict(retry_group_segments=n,retry_waves=n,retry_group_mac_updates=n*FIELDS*(L//8),
                retry_wave_mac_updates=n*FIELDS*(L//8),retry_group_capture_bits=n*FIELDS*32,
                retry_group_acc_resets=n,retry_group_rechecks=n)


def record_scores(record,Q):
    original=reference.scalar(record['initial'],Q);raw=reference.scalar(record['raw'],Q)
    if raw['final_due']:raise RuntimeError('correction OFF cannot reject')
    failed=record['first_failed'];n=len(failed);out=np.zeros((3,3,len(METRICS)));maximum=np.zeros((3,3,len(NUMERIC)))
    checks=2
    if bool(n)!=original['final_due']:raise RuntimeError('first rejected coordinates')
    for ip,p in enumerate(PS):
        if p not in record['p_results']:continue
        info=record['p_results'][p];E1=n*SITES_PER
        if E1!=info['E1']:raise RuntimeError('first retry exposure')
        z,pos,tail,_=dist(E1,p)
        if n:
            once=info['once']
            if len(once)!=CONFIG['positive_retry_samples']+1:raise RuntimeError('fixed positive retry sample count')
            if {(a['rep1']) for a in once if a['F1']>0}!=set(range(CONFIG['positive_retry_samples'])):raise RuntimeError('positive sample indices')
            for a in once:
                close(a['weight'],z if a['F1']==0 else pos/CONFIG['positive_retry_samples'],'zero/positive first weight')
                indices=a['unresolved_indices']
                if indices!=sorted(set(indices)) or any(not 0<=i<n for i in indices):raise RuntimeError('unresolved ownership')
                if bool(indices)!=bool(a['numeric']['final_due']):raise RuntimeError('first retry DUE binding')
            close(info['tail_once'],tail,'first tail')
            wanted_tail=tail;cost=Counter(work(n));cost['retry1_group_mac_updates']=work(n)['retry_group_mac_updates']
            for a in once:
                descendants=[b for b in info['twice'] if (b['F1'],b['rep1'])==(a['F1'],a['rep1'])]
                remain=len(a['unresolved_indices']);E2=remain*SITES_PER
                if not remain:
                    if len(descendants)!=1 or descendants[0]['E2']!=0:raise RuntimeError('unneeded second retry')
                    close(descendants[0]['weight'],a['weight'],'direct survivor weight')
                else:
                    z2,pos2,t2,_=dist(E2,p);wanted_tail+=a['weight']*t2
                    if len(descendants)!=CONFIG['positive_retry_samples']+1:raise RuntimeError('fixed second retry sample count')
                    for b in descendants:
                        if b['E2']!=E2:raise RuntimeError('second retry exposure binding')
                        close(b['weight'],a['weight']*(z2 if b['F2']==0 else pos2/CONFIG['positive_retry_samples']),'nested zero/positive weight')
                    for k,v in work(remain).items():cost[k]+=a['weight']*v
                    cost['retry2_triggered']+=a['weight'];cost['retry2_group_mac_updates']+=a['weight']*work(remain)['retry_group_mac_updates']
            close(info['tail_twice'],wanted_tail,'nested tail')
            for k in WORK:
                close(info['cost_once'].get(k,0),(dict(work(n),retry1_group_mac_updates=work(n)['retry_group_mac_updates'])).get(k,0),k)
                close(info['cost_twice'].get(k,0),cost[k],k)
        for policy in range(3):
            leaves=[dict(weight=1,numeric=record['raw'])] if policy==0 else info['once' if policy==1 else 'twice']
            for leaf in leaves:
                v=reference.scalar(leaf['numeric'],Q);checks+=1
                for j,k in enumerate(METRICS):
                    if k in WORK or k=='retry_tail':continue
                    out[policy,ip,j]+=leaf['weight']*v[k]
                for j,k in enumerate(NUMERIC):maximum[policy,ip,j]=max(maximum[policy,ip,j],v[k])
            if policy:
                cost=info['cost_once' if policy==1 else 'cost_twice']
                for k in WORK:out[policy,ip,METRICS.index(k)]=cost.get(k,0)
                out[policy,ip,METRICS.index('retry_tail')]=info['tail_once' if policy==1 else 'tail_twice']
    return out,maximum,checks


@lru_cache(maxsize=8192)
def Qref(data,module,row):
    y=np.load(str(Path(data)/'modules'/module/'Y_ref_int64.npy'),mmap_mode='r')[row]
    return sum(int(v)**2 for v in y)


def chunk(task):
    output,data,split,r=task;root=Path(output);p=root/'chunks'/r['file']
    if base.sha_file(p)!=r['sha256']:raise RuntimeError('raw SHA mismatch')
    total=np.zeros((6,3,3,len(METRICS)));squares=np.zeros_like(total);maximum=np.zeros((6,3,3,len(NUMERIC)));keys=[];checks=0
    with gzip.open(str(p),'rt') as f:
        for rep in range(r['start'],r['start']+r['n']):
            row=json.loads(next(f));draw=draw_at(data,split,r['F'],rep)
            if row['draw']!=draw:raise RuntimeError('frozen high-F draw mismatch')
            Q=Qref(str(data),draw['module'],draw['array_row'])
            if Q!=int(row['Q']) or len(row['modes'])!=6:raise RuntimeError('gold or mode coverage')
            for im,record in enumerate(row['modes']):
                if record['mode']!=base.MODES[im]:raise RuntimeError('mode identity')
                v,m,n=record_scores(record,Q);total[im]+=v;squares[im]+=v*v;maximum[im]=np.maximum(maximum[im],m);checks+=n
            keys.append(draw['draw_key'])
        if next(f,None) is not None:raise RuntimeError('extra rows')
    if base.sha_bytes('|'.join(keys).encode())!=r['draw_keys_sha256']:raise RuntimeError('draw key hash')
    with np.load(str(root/'chunks'/r['stats'])) as a:
        for x,y in [(total,a['totals']),(squares,a['squares']),(maximum,a['maximum'])]:
            if not np.allclose(x,y,rtol=5e-10,atol=1e-26):raise RuntimeError('independent numeric/weight aggregate')
    base.atomic(p.with_suffix('.audit.json'),dict(status='PASS',numeric_checks=checks,raw_sha256=r['sha256']))
    return r['F'],total,checks


def audit(output,data,split,workers):
    root=Path(output);receipts=base.load(root/'chunks.json');plan=base.load(root/'first_draw_plan.json')
    if len(receipts)!=len(plan['jobs']) or sum(r['n'] for r in receipts)!=plan['first_draws']:raise RuntimeError('whole campaign coverage')
    K=plan['Fmax'];total=np.zeros((K+1,6,3,3,len(METRICS)));checked=0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for F,v,n in pool.map(chunk,((str(root),str(data),split,r) for r in receipts),chunksize=1):total[F]+=v;checked+=n
    with (root/'summary.csv').open() as f:rows=list(csv.DictReader(f))
    if len(rows)!=54 or len({(r['hard_mode'],r['policy'],r['p_eff']) for r in rows})!=54:raise RuntimeError('54 cell coverage')
    for r in rows:
        im=base.MODES.index(r['hard_mode']);policy=POLICIES.index(r['policy']);p=r['p_eff'];ip=PS.index(p)
        w=reference.binomial(EXPOSURE,p)[0];v=np.dot(np.asarray(w),total[:len(w),im,policy,ip])/CONFIG['first_draws_per_F']
        d=dict(zip(METRICS,v));accepted=d['accepted_exact']+d['wrong_accepted']
        if policy:close(r['DUE_probability'],d['final_due'],'DUE')
        elif r['DUE_probability']!='':raise RuntimeError('RAW DUE must be N/A')
        close(r['wrong_return_probability'],d['wrong_accepted'],'wrong return')
        for k in NUMERIC:
            close(r['mean_'+k+'_covered'],d[k],k)
            if accepted:close(r['accepted_mean_'+k],d['accepted_'+k]/accepted,'accepted '+k)
            if policy and d['final_due']:close(r['DUE_raw_mean_'+k],d['due_'+k]/d['final_due'],'DUE '+k)
        for k in WORK:close(r['mean_'+k],d[k],k)
    result=dict(status='PASS',chunks=len(receipts),first_draws=plan['first_draws'],summary_rows=54,numeric_leaf_checks=checked,
                independent_SSE_Q_and_Decimal_zero_positive_weights=True,
                limitations=['No decoder re-execution in this postrun numerical audit; separate actual arithmetic/batch gates cover that scope.',
                             'Fixed conditional-positive Monte Carlo: cluster SE and omitted tail are not confidence intervals.',
                             'RAW correction-OFF DUE is N/A; wrong-return probability is the corresponding output error metric.',
                             'LP6 lane-layout functional model; no native LPDDR6 timing or measured physical BER.'])
    base.atomic(root/'independent_audit.json',result);return result
