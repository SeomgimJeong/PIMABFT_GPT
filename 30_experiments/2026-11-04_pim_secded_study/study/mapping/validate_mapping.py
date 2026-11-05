#!/usr/bin/env python3
"""Exact small trace and integer-symbol controls for proposed bank-MAC PIM ABFT.
No native PIM, fault-rate measurement or timing/area claim.
"""
import itertools
import json
from math import ceil
from pathlib import Path
import random

CANDIDATES=(1,4,5,8,13,16,29,32,61)


def moment_k(g):
    return [[1]*g,list(range(1,g+1)),[i*i for i in range(1,g+1)]]


def encode(K,d):
    return d+[sum(a*b for a,b in zip(row,d)) for row in K]


def hcols(K):
    g=len(K[0]);r=len(K)
    return [tuple(K[a][i] for a in range(r)) for i in range(g)]+[tuple(-int(a==j) for a in range(r)) for j in range(r)]


def syndrome(K,z):
    g=len(K[0]);return [sum(a*b for a,b in zip(row,z[:g]))-z[g+j] for j,row in enumerate(K)]


def decode_single(K,z):
    s=syndrome(K,z)
    if not any(s):return 'PASS',z[:],None
    for j,h in enumerate(hcols(K)):
        p=next(a for a,v in enumerate(h) if v)
        if s[p]%h[p]:continue
        delta=s[p]//h[p]
        if delta and all(delta*a==b for a,b in zip(h,s)):
            out=z[:];out[j]-=delta
            assert not any(syndrome(K,out))
            return 'CORRECTED',out,j
    return 'DUE',z[:],None


def decode_firstrow_one(K,z):
    """Exact r3 SECDED specialization: classify CHECKs, then constant comparisons."""
    assert len(K)==3 and all(v==1 for v in K[0])
    g=len(K[0]);s=syndrome(K,z)
    nonzero=[a for a,v in enumerate(s) if v]
    if not nonzero:return 'PASS',z[:],None
    if len(nonzero)==1:
        a=nonzero[0];out=z[:];out[g+a]+=s[a]
        assert not any(syndrome(K,out))
        return 'CORRECTED',out,g+a
    if s[0]:
        for i in range(g):
            if K[1][i]*s[0]==s[1] and K[2][i]*s[0]==s[2]:
                out=z[:];out[i]-=s[0]
                assert not any(syndrome(K,out))
                return 'CORRECTED',out,i
    return 'DUE',z[:],None


def jobs_for_group(group,g,N,L,roles_to_lanes,limbs=None):
    """A compressed trace still records every role/limb in each segment."""
    limbs=limbs or [1]*(g+3)
    for start in range(0,N,L):
        for role,lane in enumerate(roles_to_lanes):
            for limb in range(limbs[role]):
                yield dict(group=group,checkpoint=(start,min(N,start+L)),role=role,lane=lane,limb=limb)


def validate_trace(jobs,failed_lane):
    affected={}
    allowners={}
    for job in jobs:
        key=(job['group'],tuple(job['checkpoint']))
        owners=allowners.setdefault(key,{})
        owners.setdefault(job['lane'],set()).add(job['role'])
        if job['lane']==failed_lane:
            affected.setdefault(key,set()).add(job['role'])
    q={str(k):len(v) for k,v in affected.items()}
    return dict(max_q=max(q.values(),default=0),all_snapshots_lane_disjoint=all(len(v)<=1 for owners in allowners.values() for v in owners.values()),affected_checkpoint_count=len(q))


def limb7(x,bits):
    count=max(1,ceil((bits-1)/7))
    return [(x>>(7*j))&127 for j in range(count-1)]+[x>>(7*(count-1))]


def main():
    controls=[];decoder_counts={'single':0,'double':0}
    profiles=[];rng=random.Random(20261104)
    for g in CANDIDATES:
        K=moment_k(g);n=g+3
        clean=encode(K,[i-4 for i in range(g)])
        for j in range(n):
            for delta in (-2**45,-257,-1,1,257,2**45):
                raw=clean[:];raw[j]+=delta
                status,out,location=decode_single(K,raw)
                assert (status,out,location)==decode_firstrow_one(K,raw)
                assert status=='CORRECTED' and out==clean and location==j
                decoder_counts['single']+=1
        for i,j in itertools.combinations(range(n),2):
            for ei,ej in itertools.product((-1,1),repeat=2):
                raw=clean[:];raw[i]+=ei;raw[j]+=ej
                status,out,loc=decode_single(K,raw)
                assert (status,out,loc)==decode_firstrow_one(K,raw)
                assert status=='DUE' and out==raw
                decoder_counts['double']+=1
        S=4*ceil(n/4);P=64//S;G=ceil(4096/g)
        profiles.append(dict(g=g,r=3,roles=n,bank_aligned_slots=S,banks_per_group=S//4,parallel_groups_64lanes=P,data_outputs_per_wave=g*P,bank_aligned_data_utilization=g*P/64,lane_packed_parallel_groups=64//n,lane_packed_outputs_per_wave=g*(64//n),groups_for_M4096=G,last_group_data=4096-g*(G-1),logical_CHECK_per_DATA=3/g,max_affected_groups_per_wave=1,worst_alarm_bound_L4096=ceil(G/P),total_checks_L4096=G))
        good=validate_trace(jobs_for_group(0,g,32,8,list(range(n)),[1]*g+[2,3,4]),0)
        assert good['max_q']==1 and good['all_snapshots_lane_disjoint']
    controls.append(dict(name='firstrow_one_specialized_decoder_vs_general',status='PASS',cases=sum(decoder_counts.values())))
    controls.append(dict(name='all_candidate_good_lane_disjoint_group_traces',status='PASS',groups=len(CANDIDATES)))
    # Sequentially using a single physical lane for all symbols of one tuple fails.
    g=4;bad=validate_trace(jobs_for_group(0,g,32,8,[0]*(g+3)),0)
    assert bad['max_q']==7 and not bad['all_snapshots_lane_disjoint']
    controls.append(dict(name='one_lane_reused_for_all_group_roles',status='EXPECTED_REJECTION',**bad))
    # One reused lane with coherent permanent gain can corrupt every role into
    # another valid codeword: even error detection disappears.
    K=moment_k(g);clean=encode(K,[1,2,3,4]);raw=[2*v for v in clean]
    status,out,_=decode_single(K,raw)
    assert status=='PASS' and out!=clean
    controls.append(dict(name='one_reused_lane_coherent_gain_valid_codeword',status='EXPECTED_WRONG_PASS_OUTSIDE_MAPPING_ENVELOPE',raw=raw))
    # Two roles on the failed lane are detected but not corrected by SECDED.
    bad2=validate_trace(jobs_for_group(0,g,32,8,[0,0,2,3,4,5,6]),0)
    K=moment_k(g);clean=encode(K,[10,20,30,40]);raw=clean[:];raw[0]+=1;raw[1]+=1
    status,out,_=decode_single(K,raw)
    assert bad2['max_q']==2 and status=='DUE' and out==raw
    controls.append(dict(name='two_group_roles_same_failed_lane',status='EXPECTED_DUE_NOT_CORRECTION',**bad2))
    # Same lane may own different roles in independent groups without violation.
    trace=list(jobs_for_group(0,g,32,8,list(range(7))))+list(jobs_for_group(1,g,32,8,[1,0,2,3,4,5,6]))
    good=validate_trace(trace,0);assert good['max_q']==1
    controls.append(dict(name='same_lane_different_independent_groups',status='PASS',**good))
    # Triple CHECK corruption can alias one DATA error; no 3-symbol-detection claim.
    raw=clean[:]
    for a in range(3):raw[g+a]-=K[a][0]
    status,out,loc=decode_single(K,raw)
    assert status=='CORRECTED' and out!=clean and loc==0
    controls.append(dict(name='three_errors_outside_SECDED_may_miscorrect',status='EXPECTED_MISCORRECTION',raw=raw,returned=out))
    # 7-bit lower limbs and signed top are exact on all INT16 values and wide samples.
    ntests=0
    for bits,values in [(16,range(-32768,32768)),(25,[-(1<<24),(1<<24)-1]+[rng.randrange(-(1<<24),1<<24) for _ in range(2000)])]:
        for value in values:
            ds=limb7(value,bits)
            assert all(-128<=d<=127 for d in ds)
            assert sum(d<<(7*j) for j,d in enumerate(ds))==value
            for x in (-128,-1,0,1,127):
                assert sum((d*x)<<(7*j) for j,d in enumerate(ds))==value*x
            ntests+=1
    controls.append(dict(name='signed_INT8_legal_7bit_limb_reconstruction',status='PASS',R_values=ntests,x_values_each=5))
    result=dict(schema='pim_lane_mapping_static_validation_v1',status='PASS_MODEL_ONLY',native_PIM_executed=False,physical_permanent_faults_measured=False,timing_or_area_measured=False,checks=controls,decoder_cases=decoder_counts,profiles=profiles,scope='Exact integer arithmetic and schedule footprint controls. Candidate K is moment3 only; optimized coefficients are separately searched. Permanent faults confined to one lane and external state healthy.')
    dest=Path(__file__).with_name('validation.json');dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'decoder_cases':decoder_counts,'controls':len(controls),'out':str(dest)}))

if __name__=='__main__':main()
