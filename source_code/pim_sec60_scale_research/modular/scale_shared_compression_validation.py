#!/usr/bin/env python3
"""Focused synthetic affine-line certificate validation, not measured BER."""
from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform
import random
import sys

import scale_shared_compression_certificate as cert
import scale_covalid_certificate as previous
import scale_covalid_validation as inherited
import scale_remainder_gap as gap
import scale_byte_certificate as base

P=63157


def fixture(sign=1,n=1,separate=False):
    t=gap.fixture(sign)
    blocks=n if separate else 1
    t['weights']=[r+[0]*(8*blocks) for r in t['weights']]
    t['scales']=[s+[0]*blocks for s in t['scales']]
    for k in range(n):
        j=16+8*k if separate else 16+k
        t['weights'][0][j]=1;t['scales'][0][j//8]=1
    return t


def budget(**limits):
    b={**cert.DEFAULT_LIMITS,**limits}
    for k in ('slice_trials','offset_transitions','lines','mask_terms'):
        b['remaining_'+k]=b['max_'+k]
    return b


def improved_matrix():
    results=[];total=Counter()
    critical=[(a,b) for a,b in itertools.product(range(-128,128),repeat=2)
              if abs(127*a+126*b)==461]
    for sign in (1,-1):
        for n,separate in ((1,False),(2,False),(3,False),(4,True),(8,True),(16,True)):
            t=fixture(sign,n,separate);encoded=inherited.oracle.encode(t,P)
            assert encoded==base.validate_trace(t,P)
            old=previous.certify_trace(t)
            r=cert.certify_trace(t)
            assert old['first_failures'][0]['basis']=='covalid_resource_limit'
            assert r['status']=='CERTIFIED'
            assert r['counts']['line_trials_executed']==512
            assert r['counts']['offset_transitions_executed']==510
            if n==1:
                complete=previous.certify_trace(t,max_shared_coordinates=2,max_pair_trials=131072)
                assert complete['status']=='CERTIFIED'
                assert complete['counts']['pair_trials_executed']==131072
            else:complete=None
            counts=Counter();length=len(t['weights'][0])
            columns=[16+8*k if separate else 16+k for k in range(n)]
            # All critical support, all z for starting control; larger synthetic
            # cases use directed z. The proof covers unexecuted combinations.
            zs=range(-128,128) if n==1 else (-128,-119,0,120,127)
            for a,b in critical:
                for z in zs:
                    for v in (-128,0,127):
                        x=[a,b]+[0]*(length-2);x[8]=z
                        for j in columns:x[j]=v
                        checked=inherited.event(t,encoded,x,0,0,138,counts)
                        assert checked is not None and len(checked[0])==1
            # Every replacement at each active lane/block, once per trace.
            x=[-43,47]+[0]*(length-2);x[8]=-128
            for j in columns:x[j]=73
            for block in range(length//8):
                if any(t['weights'][0][8*block:8*(block+1)]):
                    for new in range(256):
                        checked=inherited.event(t,encoded,x,0,block,new,counts)
                        if checked is not None:assert len(checked[0])==1
            assert counts['DUE']==0;total.update(counts)
            results.append({'packing_sign':sign,'additional_S1_coordinates':n,
                            'separate_B8_blocks':separate,'old_default':old['status'],
                            'old_larger_budget_pair_trials':None if complete is None else 131072,
                            'certificate':r,'executed_events':dict(counts)})
    return {'synthetic_improvements':len(results),'cases':results,'total':dict(total)}


def controls():
    rows=[];total=Counter()
    for sign in (1,-1):
        t=gap.fixture(sign,127);e=inherited.oracle.encode(t,P)
        x=[-43,47]+[0]*6+[-128]+[0]*7
        variants=[('S127',t,x)]
        for column in (2,9,16):
            t=inherited.fixture(sign,column,127)
            x=[-83,80]+[0]*(len(t['weights'][0])-2);x[8]=115;x[column]=-128 if sign==1 else 127
            variants.append(('private_W127_column_'+str(column),t,x))
        for label,t,x in variants:
            e=inherited.oracle.encode(t,P);r=cert.certify_trace(t)
            assert r['status']=='NO_CERTIFICATE'
            assert r['first_failures'][0]['basis']=='compressed_unresolved'
            c=Counter();answer,roles,gold,words=inherited.event(t,e,x,0,0,138,c)
            assert len(answer)>1 and 60 in roles
            total.update(c);rows.append({'kind':label,'sign':sign,'roles':roles,'X':x,
                                       'certificate_basis':r['first_failures'][0]['basis']})
    # Same S129 block obtains a second shared coordinate and remains unresolved.
    t=gap.fixture();t['weights'][0][9]=1
    assert cert.certify_trace(t)['first_failures'][0]['basis']=='compressed_unresolved'
    # New compression does not silently bypass unresolved large fault support.
    t=fixture(n=4)
    assert cert.certify_trace(t)['first_failures'][0]['basis']=='compressed_support_resource_limit'
    return {'DUE':rows,'total':dict(total),'same_block_two_shared_unresolved':True,
            'four_weight_fault_support_resource_refused':True}


def limits_and_schema():
    t=fixture();refusals=[]
    low_limits=[{'max_line_span':254},{'max_offset_states':255},
                {'max_offset_transitions_per_query':254},{'max_offset_transitions':509},
                {'max_lines_per_query':255},{'max_lines':511},
                {'max_mask_terms_per_query':511},{'max_mask_terms':1023},
                {'max_slice_trials':511},{'max_trials_per_slice':255}]
    for kw in low_limits:
        r=cert.certify_trace(t,**kw)
        assert r['status']=='NO_CERTIFICATE'
        assert r['first_failures'][0]['basis'].endswith('resource_limit')
        assert not r['first_failures'][0]['witness']['is_full_DUE_witness']
        refusals.append({'limits':kw,'basis':r['first_failures'][0]['basis']})
    exact={'max_line_span':255,'max_offset_states':256,'max_offset_transitions_per_query':255,
           'max_offset_transitions':510,'max_lines_per_query':256,'max_lines':512,
           'max_mask_terms_per_query':512,'max_mask_terms':1024,'max_slice_trials':512,
           'max_trials_per_slice':256}
    assert cert.certify_trace(t,**exact)['status']=='CERTIFIED'
    # Safe supersets never omit private values; they may retain ambiguity.
    assert cert.certify_trace(t,max_private_values=0,max_remainder_span=0)['status']=='CERTIFIED'
    padded=copy.deepcopy(t);padded['weights']=[[0]*8+r for r in padded['weights']]
    padded['scales']=[[0]+s for s in padded['scales']]
    assert cert.certify_trace(padded)['status']=='CERTIFIED'
    invalid=0
    for kw in ({'max_lines':-1},{'max_lines':True},{'max_lines':1.5},{'unknown':1},{'fault_class':'bad'}):
        try:cert.certify_trace(t,**kw)
        except ValueError:invalid+=1
        else:raise AssertionError('invalid input accepted')
    bad=copy.deepcopy(t);bad['weights'][0][0]=128
    try:cert.certify_trace(bad)
    except ValueError:invalid+=1
    else:raise AssertionError('invalid W')
    bad=copy.deepcopy(t);bad['weights']=[[127]*24 for _ in range(60)]
    bad['scales']=[[255]*3 for _ in range(60)];bad['signs']=[1]*60
    assert cert.certify_trace(bad)['reason']=='exact_CHECK_packing'
    return {'one_below_refusals':refusals,'exact_budgets_certify':exact,
            'forced_private_superset_certifies':True,'nonzero_block_start_certifies':True,
            'invalid_inputs_rejected':invalid,'packing_failure_closed':True}


def operator_checks():
    rng=random.Random(15032026);comparisons=0
    for _ in range(5000):
        lo=rng.randrange(-20,0);hi=rng.randrange(0,21);d=rng.randrange(-8,9)
        low=rng.randrange(-80,40);high=rng.randrange(low,81);m=rng.randrange(0,18);r=rng.randrange(-30,31)
        got=cert._bounded_linear_mask(lo,hi,d,low,high,m,r)
        want=sum(1<<(x-lo) for x in range(lo,hi+1)
                 if low<=d*x<=high and (not m or (d*x-r)%m==0))
        assert got==want,(lo,hi,d,low,high,m,r,got,want)
        comparisons+=1
    def ask(a,b,solutions,sa,sb,**limits):
        return cert.compressed_rows_possible(a,base.row_metadata(a),sa,b,base.row_metadata(b),sb,
                                             0,solutions,budget(**limits),Counter())
    assert ask([1],[-1],((0,),((-128,),(127,))),255,255) is False
    assert ask([1],[-1],((),((),)),255,255) is False
    assert ask([1,0],[0,-1],((),((),)),255,255) is True
    assert ask([0],[0],((),((),)),0,1) is False
    assert ask([6],[-4],((),((),)),1,0) is False
    assert ask([6,0],[0,-4],((),((),)),6,4,max_private_values=0) is True
    assert ask([1],[-1],((0,),()),0,0,max_lines=0) is False
    # Exact sparse scalar set is never replaced by its interval.
    direction,reach,offsets=cert.shared_lines([(6,-4),(15,-10)],budget(),Counter())
    got={(u+direction[0]*(reach[0]+i),v+direction[1]*(reach[0]+i))
         for u,v in offsets for i in cert._set_bits(reach[2])}
    want={(6*x+15*y,-4*x-10*y) for x in range(-128,128) for y in range(-128,128)}
    assert got==want
    return {'bounded_linear_mask_comparisons':comparisons,'sparse_collinear_cartesian_assignments':65536,
            'sparse_collinear_distinct_pairs':len(got),'support_pair_private_zero_GCD_controls':7}


def main():
    matrix=improved_matrix();dues=controls();total=Counter(matrix['total']);total.update(dues['total'])
    result={'status':'PASS','source_main':'3c757669cb9d6e19030f52ad194f95255aa185d2',
            'scope':'synthetic offline shared compression; existing complete64 physical decoder unchanged',
            'matrix':matrix,'preserved_controls':dues,'limits_and_schema':limits_and_schema(),
            'operator_checks':operator_checks(),'executed_event_accounting':dict(total),'wrong_DATA':0,
            'actual_trace_runs':0,'additional_runtime_decoder_operations':0,'additional_PIM_MAC_rounds':0,
            'python':platform.python_version(),'source_sha256':{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                for p in (__file__,cert.__file__,previous.__file__,inherited.__file__,inherited.oracle.__file__,
                          base.__file__,cert.previous.__file__,cert.coarse.__file__,gap.__file__)}}
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
