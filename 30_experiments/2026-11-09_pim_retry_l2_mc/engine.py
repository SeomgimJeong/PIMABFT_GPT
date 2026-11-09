"""Frozen-seed zero/one/two-retry replay with reconstructable numeric leaves."""
from collections import Counter
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'2026-11-09_pim_secded_retry_twice'))
import replay as upstream

# The historical loaders prepend their own folders; keep this experiment's
# campaign/audit modules distinct from the predecessor's same-named modules.
sys.path.insert(0,str(ROOT))

previous=upstream.previous
base=upstream.base
POLICIES=('SECDED_NO_RETRY','SECDED_RETRY_ONCE','SECDED_RETRY_TWICE')
BINARY=previous.BINARY_METRICS
NUMERIC=('SSE','absolute_L2','relative_L2','NMSE','Linf')
WORK=('retry_group_segments','retry_waves','retry_group_mac_updates','retry_wave_mac_updates',
      'retry_group_acc_resets','retry_group_rechecks','retry_group_capture_bits','retry2_triggered',
      'retry1_group_mac_updates','retry1_wave_mac_updates','retry2_group_mac_updates','retry2_wave_mac_updates',
      'retry_group_mac_updates_squared','retry_wave_mac_updates_squared')
METRICS=tuple(BINARY)+NUMERIC+tuple('accepted_'+x for x in NUMERIC)+tuple('due_'+x for x in NUMERIC)+WORK+('retry_omitted_tail',)


def numeric(delta,due,Q):
    if Q<=0:raise RuntimeError('relative L2 requires positive independent gold norm')
    delta={int(i):int(v) for i,v in dict(delta).items() if v}
    sse=sum(v*v for v in delta.values())
    return dict(delta=sorted(delta.items()),SSE=str(sse),absolute_L2=math.sqrt(sse),
                relative_L2=math.sqrt(sse/Q),NMSE=sse/Q,Linf=max(map(abs,delta.values()),default=0),
                final_due=bool(due),accepted_exact=not due and sse==0,
                wrong_accepted=not due and sse!=0,
                **{'accepted_l2_le_{}pct'.format(c):not due and 10000*sse<=c*c*Q for c in (1,2,3)})


def issue(failed,g,L):
    per_wave=64//(g+3);groups=(4096+g-1)//g
    waves={(group//per_wave,segment) for group,segment,_,_ in failed}
    whole=sum(min(per_wave,groups-wave*per_wave) for wave,_ in waves)
    fields=g+sum(base.code(g)[0]['base128_limb_counts']);updates=fields*(L//8)
    return dict(retry_group_segments=len(failed),retry_waves=len(waves),
                retry_group_mac_updates=len(failed)*updates,retry_wave_mac_updates=whole*updates,
                retry_group_acc_resets=len(failed),retry_group_rechecks=len(failed),
                retry_group_capture_bits=len(failed)*fields*32,retry2_triggered=0)


def leaf(m,work,F1=-1,rep1=0,n1=1,E2=0,F2=-1,rep2=0,n2=1):
    return dict(numeric=m,work=work,F1=F1,rep1=rep1,n1=n1,E2=E2,F2=F2,rep2=rep2,n2=n2)


def replay(query,row,draw,Q):
    g,L,lane=row['g'],row['L'],row['hard_lane'];mode=base.MODES.index(row['mode'])
    if query is None:
        # Archived exactness proves all coordinates zero; no numeric magnitude is inferred for non-exact outputs.
        if row['first_failed'] or not all(x['accepted_exact'] for x in row['estimates'][POLICIES[0]].values()):
            raise RuntimeError('non-exact archived row cannot use exact-zero reuse')
        first=dict(delta=[],failed=[],corrected=row['first_corrected'])
    else:
        first=query('first',L,mode,lane,*draw['soft_sites'])
        if first['failed']!=row['first_failed'] or first['corrected']!=row['first_corrected']:
            raise RuntimeError('first-attempt archive parity mismatch')
    failed=first['failed'];E1=row['retry_exposed_sites']
    initial=numeric(first['delta'],bool(failed),Q)
    for p,old in row['estimates'][POLICIES[0]].items():
        for k in BINARY[1:]:
            if initial[k]!=old[k]:raise RuntimeError('initial numerical flag mismatch '+k)
    result=dict(draw_key=draw['draw_key'],g=g,L=L,F=draw['F'],mode=row['mode'],
                module=draw['module'],array_row=draw['array_row'],hard_lane=lane,
                Q=str(Q),fixture_sha256=row['fixture_sha256'],first_failed=failed,
                first_corrected=first['corrected'],E1=E1,initial=initial,
                exact_zero_reused=query is None,once=[],twice=[])
    if not failed:return result
    sites_per=E1//len(failed);work1=issue(failed,g,L)
    for stratum in row['retry_strata']:
        F1,n1=stratum['F'],stratum['n'];parity=Counter()
        for rep1 in range(n1):
            key=(draw['draw_key'],L,mode,F1,rep1)
            sites=upstream.sampled_sites(previous.CONFIG['retry_seed_namespace'],key,E1,F1)
            states,d1=previous.retry_once(query,L,mode,lane,failed,first['delta'],sites,sites_per,g)
            due1=sum(s>=2 for s in states)
            flags=Counter(previous.classify(d1,due1,Q))
            flags.update(retry_due_group_segments=due1,retry_successful_group_segments=len(states)-due1,
                         retry_corrected_group_segments=states.count(1));parity.update(flags)
            m1=numeric(d1,due1,Q)
            result['once'].append(leaf(m1,work1,F1,rep1,n1))
            unresolved=[checkpoint for checkpoint,state in zip(failed,states) if state>=2]
            if not unresolved:
                result['twice'].append(leaf(m1,work1,F1,rep1,n1));continue
            E2=len(unresolved)*sites_per;work2=Counter(work1);work2.update(issue(unresolved,g,L));work2['retry2_triggered']=1
            result['once'][-1]['next_work']=issue(unresolved,g,L)
            result['once'][-1]['next_E']=E2
            weights={p:previous.retry_weights(E2,p) for p in base.PS}
            for F2 in range(max(len(w[0]) for w in weights.values())):
                n2=previous.CONFIG['retry_nonzero_draws_per_first_trial_per_F'] if F2 else 1
                for rep2 in range(n2):
                    sites=upstream.sampled_sites(upstream.SECOND_SEED,key+(F2,rep2),E2,F2)
                    states2,d2=previous.retry_once(query,L,mode,lane,unresolved,d1,sites,sites_per,g)
                    result['twice'].append(leaf(numeric(d2,sum(s>=2 for s in states2),Q),dict(work2),
                                                F1,rep1,n1,E2,F2,rep2,n2))
        if dict(parity)!=stratum['sums']:raise RuntimeError('first-retry frozen seed/stratum parity mismatch')
    return result


def weight(row,item,p):
    if item['F1']<0:return 1.0
    w=previous.retry_weights(row['E1'],p)[0]
    if item['F1']>=len(w):return 0.0
    value=w[item['F1']]/item['n1']
    if item['E2']:
        w=previous.retry_weights(item['E2'],p)[0]
        if item['F2']>=len(w):return 0.0
        value*=w[item['F2']]/item['n2']
    return value


def values(m,work):
    a=not m['final_due'];d=not a
    v={k:float(m[k]) for k in BINARY if k!='first_due'};v['first_due']=0
    for k in NUMERIC:
        value=float(m[k]);v[k]=value;v['accepted_'+k]=value*a;v['due_'+k]=value*d
    v.update({k:work.get(k,0) for k in WORK})
    v['retry_omitted_tail']=0
    return [v[k] for k in METRICS]


def aggregate_row(row):
    import numpy as np
    # policy x p x metric. Each row is a first-draw cluster, never an independent inner-retry sample.
    out=np.zeros((3,4,len(METRICS)),dtype=np.float64)
    maxes=np.zeros((3,len(NUMERIC)),dtype=np.float64)
    for policy in range(3):
        leaves=([leaf(row['initial'],{})] if policy==0 else row['once' if policy==1 else 'twice'])
        if not leaves:leaves=[leaf(row['initial'],{})]
        for item in leaves:
            v=values(item['numeric'],item['work'])
            for ip,p in enumerate(base.PS):out[policy,ip]+=weight(row,item,p)*np.asarray(v)
            maxes[policy]=np.maximum(maxes[policy],[float(item['numeric'][k]) for k in NUMERIC])
        out[policy,:,METRICS.index('first_due')]=bool(row['first_failed'])
        if policy and row['first_failed']:
            work1=issue(row['first_failed'],row['g'],row['L'])
            for ip,p in enumerate(base.PS):
                work=Counter(work1);tail=previous.retry_weights(row['E1'],p)[1]
                for scope in ('group','wave'):
                    k='retry_'+scope+'_mac_updates';work[k+'_squared']=work1[k]**2
                    work['retry1_'+scope+'_mac_updates']=work1[k]
                if policy==2:
                    for item in row['once']:
                        extra=item.get('next_work');w=weight(row,item,p)
                        if extra:
                            for k,v in extra.items():work[k]+=w*v
                            work['retry2_triggered']+=w
                            tail+=w*previous.retry_weights(item['next_E'],p)[1]
                            for scope in ('group','wave'):
                                k='retry_'+scope+'_mac_updates';e=extra[k]
                                work['retry2_'+scope+'_mac_updates']+=w*e
                                work[k+'_squared']+=w*(2*work1[k]*e+e*e)
                for k in WORK:out[policy,ip,METRICS.index(k)]=work[k]
                out[policy,ip,METRICS.index('retry_omitted_tail')]=tail
    return out,maxes
