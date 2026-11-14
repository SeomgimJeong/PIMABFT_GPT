#!/usr/bin/env python3
"""Focused synthetic validation; counts are executed events, not model BER."""
from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform
import sys

import scale_joint_certificate as cert
import scale_byte_certificate as base
import scale_pruning_certificate as previous
import scale_correlation_gap as gap
from scale_byte_validation import ambiguity

sys.path.insert(0,str(Path(__file__).resolve().parent/'review'))
from scale_pruning_independent_audit import encode, candidates


def extended_fixture(sign, column=None, coefficient=0):
    t=gap.fixture(sign)
    if column is not None:
        if column>=8:
            t['weights']=[r+[0]*8 for r in t['weights']]
            t['scales']=[s+[0] for s in t['scales']]
        t['weights'][1][column]=coefficient
        t['scales'][1][column//8]=1
    return t


def event(trace,encoded,x,lane,block,new,counts):
    rows=encoded[0]+encoded[1]
    gold=[sum(w*a for w,a in zip(row,x)) for row in rows]
    start=block*trace['block_size']; stop=start+trace['block_size']
    dot=sum(w*a for w,a in zip(trace['weights'][lane][start:stop],x[start:stop]))
    error=(new-trace['scales'][lane][block])*dot
    if not error:
        counts['masked_or_unchanged']+=1
        return None
    words=gold.copy();words[lane]+=error
    answer,roles=candidates(words,encoded,63157)
    assert answer==base.physical_candidates(words,encoded,63157)
    assert tuple(gold[:60]) in answer
    counts['nonmasked_full_physical_oracle_events']+=1
    counts['CORRECTED' if len(answer)==1 else 'DUE']+=1
    counts['blind_nonzero']+=error%63157==0
    return answer,roles,gold,words


def gap_and_remainders():
    results=[]; totals=Counter(); witnesses=[]
    blind_pairs=[(a,b) for a,b in itertools.product(range(-128,128),repeat=2)
                 if (14*a+85*b)!=0 and (14*a+85*b)%461==0]
    narrow_pairs=[(a,b) for a,b in blind_pairs if abs(14*a+85*b)==461]
    assert len(blind_pairs)==138 and len(narrow_pairs)==6
    for sign in (1,-1):
        for column,coefficient in ((None,0),(2,1),(8,1),(2,127),(8,127)):
            trace=extended_fixture(sign,column,coefficient)
            encoded=encode(trace,63157)
            assert encoded==base.validate_trace(trace,63157)
            old=previous.certify_trace(trace)['status']
            result=cert.certify_trace(trace)
            expected='NO_CERTIFICATE' if coefficient==127 else 'CERTIFIED'
            assert old=='NO_CERTIFICATE' and result['status']==expected
            # A remainder limit forces conservative fallback, not truncation.
            fallback=cert.certify_trace(trace,max_remainder_span=0)
            assert fallback['status']==expected
            counts=Counter();length=len(trace['weights'][0])
            xs=[]
            if column is None:
                xs=[[a,b]+[0]*(length-2) for a,b in blind_pairs]
            else:
                for a,b in narrow_pairs:
                    for rest in range(-128,128):
                        x=[a,b]+[0]*(length-2);x[column]=rest;xs.append(x)
            for x in xs:
                checked=event(trace,encoded,x,0,0,0,counts)
                answer,roles,gold,observed=checked
                if expected=='CERTIFIED': assert len(answer)==1
                elif len(answer)>1 and not any(w['sign']==sign and w['column']==column for w in witnesses):
                    assert 60 in roles
                    witnesses.append({'sign':sign,'column':column,'L':length,'X':x,
                                      'gold_DATA0':gold[0],'observed_DATA0':observed[0],
                                      'normal_CHECK0':gold[60],
                                      'alternative_CHECK0':gold[60]+sign*(observed[0]-gold[0]),
                                      'surviving_roles':roles,'status':'DUE'})
            # Direct every-byte controls at four deterministic activations,
            # all active lane/block fault positions, including untouched block.
            for a,b in ((-128,127),(127,-128),(39,-1),(0,0)):
                x=[a,b]+[0]*(length-2)
                if column is not None: x[column]=73
                for lane in (0,1):
                    for block in range(length//8):
                        if not any(trace['weights'][lane][8*block:8*(block+1)]): continue
                        for new in range(256):
                            checked=event(trace,encoded,x,lane,block,new,counts)
                            if checked is not None and expected=='CERTIFIED': assert len(checked[0])==1
            assert counts['DUE']>0 if coefficient==127 else counts['DUE']==0
            totals.update(counts)
            results.append({'packing_sign':sign,'remainder_column':column,'remainder_weight':coefficient,
                            'previous':old,'joint':result,'forced_interval_fallback_status':fallback['status'],
                            'decoder_counts':dict(counts)})
    return {'cases':results,'total':dict(totals),'new_DUE_witnesses':witnesses}


def prior_controls():
    results=[]
    for p,kind in ((63157,'scale_byte'),(63157,'scale_bit'),(65521,'scale_bit')):
        trace,_,witness=ambiguity(p,kind)
        result=cert.certify_trace(trace,p,kind)
        assert result['status']=='NO_CERTIFICATE'
        results.append({'modulus':p,'fault_class':kind,'error':witness['error'],
                        'certificate':result['status'],'basis':result['first_failures'][0]['basis']})
    trace=gap.fixture();trace['weights'][0]=[127,127,127,126,0,0,0,0];trace['scales'][0]=[1]
    result=cert.certify_trace(trace)
    assert result['status']=='NO_CERTIFICATE'
    counts=Counter();checked=event(trace,encode(trace,63157),[-43,0,0,47,0,0,0,0],0,0,138,counts)
    assert len(checked[0])==2 and checked[1]==[0,60]
    results.append({'modulus':63157,'role':'CHECK0','certificate':result['status'],
                    'basis':result['first_failures'][0]['basis'],'executed_counts':dict(counts)})
    return results


def limits_and_schema():
    t=gap.fixture(); results=[]
    for settings in ({'max_slice_trials':0},{'max_slice_trials':511},{'max_trials_per_slice':255}):
        r=cert.certify_trace(t,**settings)
        assert r['status']=='NO_CERTIFICATE' and r['first_failures'][0]['basis']=='joint_resource_limit'
        results.append({'limits':settings,'status':r['status']})
    assert cert.certify_trace(t,max_slice_trials=512,max_trials_per_slice=256)['status']=='CERTIFIED'
    # Larger block size and a nonzero-start fault block preserve indexing.
    padded=copy.deepcopy(t)
    padded['weights']=[[0]*8+r for r in padded['weights']]
    padded['scales']=[[0]+s for s in padded['scales']]
    assert cert.certify_trace(padded)['status']=='CERTIFIED'
    padded['block_size']=16;padded['scales']=[[s[1]] for s in padded['scales']]
    assert cert.certify_trace(padded)['status']=='CERTIFIED'
    invalid=0
    for kwargs in ({'max_slice_trials':-1},{'max_slice_trials':True},{'max_remainder_span':1.5},{'unknown':1}):
        try: cert.certify_trace(t,**kwargs)
        except ValueError: invalid+=1
        else: raise AssertionError('invalid limits accepted')
    for kind in ('bad',None):
        try: cert.certify_trace(t,fault_class=kind)
        except ValueError: invalid+=1
        else: raise AssertionError('invalid class accepted')
    bad=copy.deepcopy(t);bad['weights'][0][0]=128
    try: cert.certify_trace(bad)
    except ValueError: invalid+=1
    else: raise AssertionError('invalid W accepted')
    bad=copy.deepcopy(t);bad['weights']=[[127]*8 for _ in range(60)];bad['scales']=[[255] for _ in range(60)];bad['signs']=[1]*60
    assert cert.certify_trace(bad)['reason']=='exact_CHECK_packing'
    return {'fail_closed_limit_cases':results,'exact_512_prefix_budget_passes':True,
            'nonzero_start_and_B16_pass':True,'invalid_inputs_rejected':invalid,'packing_rejection':True}


def main():
    result={'status':'PASS','source_main':'d1257581db66bf1c861c6dd9ca9b682bc15754b9',
            'scope':'synthetic offline certification and existing complete64 physical decoder',
            'gap_and_remainders':gap_and_remainders(),'preserved_DUE_controls':prior_controls(),
            'limits_and_schema':limits_and_schema(),'wrong_DATA':0,'actual_trace_runs':0,
            'additional_runtime_decoder_operations':0,'additional_PIM_MAC_rounds':0,
            'python':platform.python_version(),
            'source_sha256':{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                              for p in (__file__,cert.__file__,base.__file__,previous.__file__)}}
    matrix=result['gap_and_remainders']['total'];controls=result['preserved_DUE_controls']
    events=matrix['nonmasked_full_physical_oracle_events']
    result['executed_event_accounting']={'matrix_events':events,'prior_DUE_controls':len(controls),
        'all_nonmasked_events':events+len(controls),'CORRECTED':matrix['CORRECTED'],
        'DUE':matrix['DUE']+len(controls),'existing_decoder_helper_calls':events+len(controls),
        'independent_64_location_oracle_calls':events+sum(c.get('executed_counts',{}).get('nonmasked_full_physical_oracle_events',0) for c in controls)}
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
