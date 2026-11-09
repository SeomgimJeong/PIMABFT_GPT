"""Independently reconstruct saved delta/SSE/norm metrics and nested weights.

Does not execute the decoder. Existing literal arithmetic gates and preserved
first-retry parity establish that separate scope.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal,localcontext
from functools import lru_cache
import csv
import gzip
import json
import math
from pathlib import Path

from engine import base,previous,POLICIES,METRICS,NUMERIC,WORK
np=base.np


@lru_cache(maxsize=None)
def binomial(E,p):
    with localcontext() as c:
        c.prec=70;q=Decimal(p);w=[(Decimal(E)*(1-q).ln()).exp()];mass=w[0]
        while 1-mass>Decimal('1e-12'):
            k=len(w);w.append(w[-1]*(E-k+1)*q/(k*(1-q)));mass+=w[-1]
        return tuple(map(float,w)),float(max(Decimal(0),1-mass))


def close(a,b,label):
    if not math.isclose(float(a),float(b),rel_tol=3e-10,abs_tol=1e-28):
        raise RuntimeError('audit mismatch '+str((label,a,b)))


def scalar(m,Q):
    delta=dict(m['delta'])
    if len(delta)!=len(m['delta']) or any(not 0<=int(k)<4096 for k in delta):raise RuntimeError('invalid sparse DATA coordinates')
    E=sum(int(v)**2 for v in delta.values())
    if str(E)!=m['SSE']:raise RuntimeError('saved SSE does not equal independent integer delta square sum')
    accepted=not m['final_due']
    values=dict(final_due=not accepted,accepted_exact=accepted and E==0,wrong_accepted=accepted and E!=0,
                SSE=E,absolute_L2=math.sqrt(E),relative_L2=math.sqrt(E/Q),NMSE=E/Q,
                Linf=max((abs(int(v)) for v in delta.values()),default=0),first_due=0)
    values.update({'accepted_l2_le_{}pct'.format(c):accepted and E*10000<=c*c*Q for c in (1,2,3)})
    for k,v in values.items():
        if k=='first_due':continue
        close(m[k],v,k)
    for k in NUMERIC:
        values['accepted_'+k]=values[k]*accepted;values['due_'+k]=values[k]*(not accepted)
    return values


def row_totals(row):
    Q=int(row['Q'])
    if Q<=0:raise RuntimeError('nonpositive gold norm')
    v0=scalar(row['initial'],Q)
    if bool(row['first_failed'])!=bool(v0['final_due']):raise RuntimeError('initial DUE coordinates disagree')
    totals=np.zeros((3,4,len(METRICS)));maximum=np.zeros((3,len(NUMERIC)));checks=1
    for policy in range(3):
        leaves=([dict(numeric=row['initial'],work={},F1=-1,E2=0)] if policy==0 else row['once' if policy==1 else 'twice'])
        if not leaves:leaves=[dict(numeric=row['initial'],work={},F1=-1,E2=0)]
        for item in leaves:
            v=scalar(item['numeric'],Q);checks+=1
            for i,k in enumerate(NUMERIC):maximum[policy,i]=max(maximum[policy,i],v[k])
            for ip,p in enumerate(base.PS):
                probability=1.0
                if item['F1']>=0:
                    w=binomial(row['E1'],p)[0]
                    probability=w[item['F1']]/item['n1'] if item['F1']<len(w) else 0
                    if item['E2']:
                        w=binomial(item['E2'],p)[0]
                        probability*=w[item['F2']]/item['n2'] if item['F2']<len(w) else 0
                for j,k in enumerate(METRICS):
                    if k not in WORK and k!='retry_omitted_tail':totals[policy,ip,j]+=probability*v[k]
        totals[policy,:,METRICS.index('first_due')]=bool(row['first_failed'])
        if policy and row['first_failed']:
            g,L=row['g'],row['L'];fields=g+sum(base.code(g)[0]['base128_limb_counts'])
            per_wave=64//(g+3);groups=(4096+g-1)//g;updates=fields*(L//8)
            def cost(failed):
                waves={(a//per_wave,b) for a,b,_,_ in failed};n=len(failed)
                return dict(retry_group_segments=n,retry_waves=len(waves),retry_group_mac_updates=n*updates,
                            retry_wave_mac_updates=sum(min(per_wave,groups-w*per_wave) for w,_ in waves)*updates,
                            retry_group_acc_resets=n,retry_group_rechecks=n,retry_group_capture_bits=n*fields*32)
            first=cost(row['first_failed'])
            if row['E1']!=len(row['first_failed'])*updates*32:raise RuntimeError('first retry exposure mismatch')
            for ip,p in enumerate(base.PS):
                work=Counter(first);tail=binomial(row['E1'],p)[1]
                for s in ('group','wave'):
                    k='retry_'+s+'_mac_updates';work[k+'_squared']=first[k]**2;work['retry1_'+s+'_mac_updates']=first[k]
                if policy==2:
                    for leaf in row['once']:
                        if not leaf.get('next_E'):continue
                        extra=leaf['next_work'];w=binomial(row['E1'],p)[0]
                        weight=w[leaf['F1']]/leaf['n1'] if leaf['F1']<len(w) else 0
                        if leaf['next_E']!=extra['retry_group_segments']*updates*32:raise RuntimeError('second exposure mismatch')
                        for k,v in extra.items():work[k]+=weight*v
                        work['retry2_triggered']+=weight;tail+=weight*binomial(leaf['next_E'],p)[1]
                        for s in ('group','wave'):
                            k='retry_'+s+'_mac_updates';e=extra[k]
                            work['retry2_'+s+'_mac_updates']+=weight*e;work[k+'_squared']+=weight*(2*first[k]*e+e**2)
                for k in WORK:totals[policy,ip,METRICS.index(k)]=work[k]
                totals[policy,ip,METRICS.index('retry_omitted_tail')]=tail
    return totals,maximum,checks


def chunk(task):
    output,receipt,draws,data=task;root=Path(output);p=root/'chunks'/receipt['file']
    if base.sha_file(p)!=receipt['sha256']:raise RuntimeError('raw chunk hash mismatch')
    total=np.zeros((7,6,3,4,len(METRICS)));maximum=np.zeros((7,6,3,len(NUMERIC)));checked=0
    pairs=[(L,mode) for L in base.LS for mode in base.MODES]
    gold={}
    with gzip.open(str(p),'rt') as stream:
        for draw in draws:
            if draw['module'] not in gold:gold[draw['module']]=np.load(str(Path(data)/'modules'/draw['module']/'Y_ref_int64.npy'),mmap_mode='r')
            y=gold[draw['module']][draw['array_row']];Q=sum(int(v)**2 for v in y)
            for L,mode in pairs:
                row=json.loads(next(stream))
                if any(row[k]!=draw[k] for k in ('draw_key','g','F','module','array_row','hard_lane')) or (row['L'],row['mode'])!=(L,mode) or int(row['Q'])!=Q:
                    raise RuntimeError('raw first draw/L/mode/gold binding mismatch')
                t,m,n=row_totals(row);i=base.LS.index(L);j=base.MODES.index(mode)
                total[i,j]+=t;maximum[i,j]=np.maximum(maximum[i,j],m);checked+=n
        if next(stream,None) is not None:raise RuntimeError('extra chunk records')
    with np.load(str(root/'chunks'/receipt['stats'])) as saved:
        if not np.allclose(total,saved['totals'],rtol=3e-10,atol=1e-28) or not np.array_equal(maximum,saved['maxes']):raise RuntimeError('independent numerical/weight reconstruction mismatch')
    base.atomic(p.with_suffix('.audit.json'),dict(status='PASS',numeric_leaves_checked=checked,raw_sha256=receipt['sha256']))
    return receipt['g'],receipt['F'],total,checked


def audit(output,archived,draws_path,data,workers):
    output,archived=Path(output),Path(archived);receipts=base.load(output/'chunks.json')
    with gzip.open(str(draws_path),'rt') as f:draws=[json.loads(s) for s in f]
    if len(receipts)!=6000 or len(draws)!=48000:raise RuntimeError('full audit coverage mismatch')
    totals=np.zeros((3,7,6,3,4,8,len(METRICS)));checked=0
    tasks=((str(output),r,draws[i*8:i*8+8],str(data)) for i,r in enumerate(receipts))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for g,F,t,n in pool.map(chunk,tasks,chunksize=1):totals[base.GS.index(g),:,:,:,:,F]+=t;checked+=n
    with (output/'summary.csv').open() as f:rows=list(csv.DictReader(f))
    with (archived/'summary.csv').open() as f:old=list(csv.DictReader(f))
    if len(rows)!=1512:raise RuntimeError('summary coverage count mismatch')
    lookup={(int(r['g']),int(r['L']),r['hard_mode'],r['policy'],r['p_eff']):r for r in rows}
    if len(lookup)!=1512:raise RuntimeError('duplicate summary key')
    for row in rows:
        g,L,mode,policy,p=int(row['g']),int(row['L']),row['hard_mode'],row['policy'],row['p_eff']
        E=base.exposure(g)['E'];w=binomial(E,p)[0]
        v=np.dot(np.asarray(w),totals[base.GS.index(g),base.LS.index(L),base.MODES.index(mode),POLICIES.index(policy),base.PS.index(p),:len(w)])/2000
        d=dict(zip(METRICS,v));a=d['accepted_exact']+d['wrong_accepted']
        for k in previous.BINARY_METRICS:close(row[k],d[k],k)
        for k in NUMERIC:
            close(row['mean_'+k+'_covered'],d[k],k)
            if a:close(row['accepted_mean_'+k],d['accepted_'+k]/a,'accepted '+k)
            if d['final_due']:close(row['DUE_raw_mean_'+k],d['due_'+k]/d['final_due'],'DUE '+k)
        for k in WORK:close(row['mean_'+k],d[k],k)
        if policy==POLICIES[2]:
            before=lookup[(g,L,mode,POLICIES[1],p)]
            close(row['mean_retry2_triggered'],before['final_due'],'second-retry trigger')
            if float(row['final_due'])>float(before['final_due'])+1e-25:raise RuntimeError('second retry increased DUE')
    for r in old:
        new=lookup[(int(r['g']),int(r['L']),r['hard_mode'],r['policy'],r['p_eff'])]
        for k in previous.BINARY_METRICS:close(new[k],r[k],'historical '+k)
    result=dict(status='PASS',chunks=6000,unique_first_draws=48000,paired_first_outcomes=2016000,
                policies=POLICIES,summary_rows=1512,numeric_leaf_checks=checked,legacy_summary_parity_cells=1008,
                all_raw_sparse_deltas_SSE_Q_and_numeric_flags_reconstructed=True,
                independent_decimal_nested_binomial_and_summary_reconstruction=True,
                limitations=['No decoder execution in reporting audit; preserved literal arithmetic gates and same-draw kernel parity are separate.',
                             'Covered moments omit first/retry tails; no sampling CI on probability or mean is claimed.',
                             'DUE raw numerical values are diagnostic rejected vectors; accepted means have a separate denominator.',
                             'Functional B8/ACC32 model; no native timing, physical BER or model PPL claim.'])
    base.atomic(output/'independent_audit.json',result);return result
