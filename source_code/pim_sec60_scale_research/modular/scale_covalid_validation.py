#!/usr/bin/env python3
"""Focused synthetic co-validity validation; finite counts are not BER."""
from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform
import sys

import scale_covalid_certificate as cert
import scale_joint_certificate as previous
import scale_remainder_gap as gap
import scale_byte_certificate as base
import scale_byte_validation as byte_validation
from scale_byte_validation import ambiguity

sys.path.insert(0, str(Path(__file__).resolve().parent/'review'))
import scale_pruning_independent_audit as oracle

P = 63157


def fixture(sign=1, column=None, coefficient=0):
    t = gap.fixture(sign)
    if column is not None:
        if column >= 16:
            t['weights'] = [r+[0]*8 for r in t['weights']]
            t['scales'] = [s+[0] for s in t['scales']]
        t['weights'][1][column] = coefficient
        t['scales'][1][column//8] = 1
    return t


def event(trace, encoded, x, lane, block, new, counts, modulus=P):
    gold = [sum(w*a for w, a in zip(row, x)) for row in encoded[0]+encoded[1]]
    start = block*trace['block_size']; stop = start+trace['block_size']
    dot = sum(w*a for w, a in zip(trace['weights'][lane][start:stop], x[start:stop]))
    error = (new-trace['scales'][lane][block])*dot
    if not error:
        counts['masked_or_unchanged'] += 1
        return None
    words = gold.copy(); words[lane] += error
    assert all(base.MIN32 <= v <= base.MAX32 for v in gold+words)
    answer, roles = oracle.candidates(words, encoded, modulus)
    assert answer == base.physical_candidates(words, encoded, modulus)
    assert tuple(gold[:60]) in answer
    counts['nonmasked_events'] += 1
    counts['existing_helper_calls'] += 1
    counts['independent_64_location_oracle_calls'] += 1
    counts['CORRECTED' if len(answer) == 1 else 'DUE'] += 1
    counts['blind_nonzero'] += error % modulus == 0
    return answer, roles, gold, words


def improved_matrix():
    results = []; totals = Counter()
    critical = [(a,b) for a,b in itertools.product(range(-128,128),repeat=2)
                if abs(127*a+126*b)==461]
    assert len(critical)==4
    for sign in (1,-1):
        for column in (None,2,9,16):
            trace = fixture(sign,column,1 if column is not None else 0)
            encoded = oracle.encode(trace,P)
            assert encoded == base.validate_trace(trace,P)
            old = previous.certify_trace(trace)
            result = cert.certify_trace(trace)
            assert old['status']=='NO_CERTIFICATE' and result['status']=='CERTIFIED'
            fallback = cert.certify_trace(trace,max_remainder_span=0)
            assert fallback['status']=='CERTIFIED'
            counts = Counter(); length = len(trace['weights'][0])
            # All critical support assignments and all shared z values. The
            # additional independent rival-only value uses three extremes;
            # the certificate itself covers ALL of those values exactly.
            for a,b in critical:
                for z in range(-128,128):
                    for other in ((0,) if column is None else (-128,0,127)):
                        x=[a,b]+[0]*(length-2);x[8]=z
                        if column is not None:x[column]=other
                        checked=event(trace,encoded,x,0,0,138,counts)
                        assert checked is not None and len(checked[0])==1
            # Every UINT8 replacement at every active lane/block on two
            # directed inputs, including remainder block and different DATA.
            for a,b,z in ((-43,47,-128),(43,-47,127)):
                x=[a,b]+[0]*(length-2);x[8]=z
                if column is not None:x[column]=73
                for lane in range(60):
                    for block in range(length//8):
                        if not any(trace['weights'][lane][8*block:8*(block+1)]):continue
                        for new in range(256):
                            checked=event(trace,encoded,x,lane,block,new,counts)
                            if checked is not None:assert len(checked[0])==1
            assert counts['DUE']==0
            totals.update(counts)
            results.append({'packing_sign':sign,'rival_only_column':column,
                            'previous':old['status'],'covalid':result,
                            'forced_interval_fallback':fallback['status'],
                            'executed_counts':dict(counts)})
    return {'synthetic_improvements':len(results),'cases':results,'total':dict(totals)}


def due_controls():
    controls=[];totals=Counter()
    for sign in (1,-1):
        trace=gap.fixture(sign,127);encoded=oracle.encode(trace,P);x=[-43,47]+[0]*6+[-128]+[0]*7
        result=cert.certify_trace(trace);assert result['status']=='NO_CERTIFICATE'
        count=Counter();answer,roles,gold,words=event(trace,encoded,x,0,0,138,count)
        assert len(answer)==2 and roles==[0,60]
        controls.append({'kind':'nearby_S127','packing_sign':sign,'X':x,
                         'gold_DATA0':gold[0],'received_DATA0':words[0],
                         'roles':roles,'certificate_basis':result['first_failures'][0]['basis'],
                         'counts':dict(count)});totals.update(count)
        for column in (2,9,16):
            trace=fixture(sign,column,127);encoded=oracle.encode(trace,P)
            result=cert.certify_trace(trace);assert result['status']=='NO_CERTIFICATE'
            # Directed co-valid assignment: normal DATA0 receives -63157,
            # shared z=115 and sign-dependent rival-only extreme admit CHECK0.
            x=[-83,80]+[0]*(len(trace['weights'][0])-2);x[8]=115;x[column]=-128 if sign==1 else 127
            count=Counter();checked=event(trace,encoded,x,0,0,138,count)
            answer,roles,gold,words=checked
            assert len(answer)>1 and 60 in roles,(sign,column,x,roles)
            controls.append({'kind':'rival_only_W127','packing_sign':sign,'column':column,'X':x,
                             'gold_DATA0':gold[0],'received_DATA0':words[0],'roles':roles,
                             'certificate_basis':result['first_failures'][0]['basis'],
                             'counts':dict(count)});totals.update(count)
    # Prior non-CHECK ambiguities must remain unresolved, independent of the
    # new shared-coordinate model and resource availability.
    for p,kind in ((63157,'scale_byte'),(63157,'scale_bit'),(65521,'scale_bit')):
        trace,_,w=ambiguity(p,kind)
        result=cert.certify_trace(trace,p,kind)
        assert result['status']=='NO_CERTIFICATE'
        controls.append({'kind':'prior_DATA_DUE','modulus':p,'fault_class':kind,
                         'error':w['error'],'certificate_status':result['status'],
                         'existing_helper_calls':1,'independent_oracle_calls':0})
        totals['nonmasked_events']+=1;totals['existing_helper_calls']+=1;totals['DUE']+=1
        totals['blind_nonzero']+=1
    return {'cases':controls,'total':dict(totals)}


def limits_and_schema():
    trace=gap.fixture();failures=[]
    for limits,basis in (({'max_shared_coordinates':0},'covalid_resource_limit'),
                         ({'max_pair_trials_per_query':255},'covalid_resource_limit'),
                         ({'max_pair_trials':511},'covalid_resource_limit'),
                         ({'max_pair_trials':0},'covalid_resource_limit'),
                         ({'max_slice_trials':511},'covalid_support_resource_limit'),
                         ({'max_trials_per_slice':255},'covalid_support_resource_limit')):
        r=cert.certify_trace(trace,**limits)
        assert r['status']=='NO_CERTIFICATE' and r['first_failures'][0]['basis']==basis
        assert not r['first_failures'][0]['witness']['is_full_DUE_witness']
        failures.append({'limits':limits,'basis':basis})
    exact={'max_slice_trials':512,'max_trials_per_slice':256,
           'max_shared_coordinates':1,'max_pair_trials':512,'max_pair_trials_per_query':256}
    r=cert.certify_trace(trace,**exact);assert r['status']=='CERTIFIED'
    t=copy.deepcopy(trace);t['weights'][0][9]=1
    limited=cert.certify_trace(t);assert limited['first_failures'][0]['basis']=='covalid_resource_limit'
    unbounded=cert.certify_trace(t,max_shared_coordinates=2,max_pair_trials_per_query=65536)
    assert unbounded['first_failures'][0]['basis']=='covalid_unresolved'
    assert unbounded['counts']['pair_trials_reserved']==65536
    short=cert.certify_trace(t,max_shared_coordinates=2,max_pair_trials_per_query=65535)
    assert short['first_failures'][0]['basis']=='covalid_resource_limit'
    # Move fault support to block1; its shared coordinate is then in block2.
    padded=copy.deepcopy(trace)
    padded['weights']=[[0]*8+r for r in padded['weights']]
    padded['scales']=[[0]+s for s in padded['scales']]
    assert cert.certify_trace(padded)['status']=='CERTIFIED'
    expanded=[]
    for sign in (1,-1):
        t=gap.fixture(sign);t['weights']=[r+[0]*8 for r in t['weights']]
        t['scales']=[s+[0] for s in t['scales']]
        t['weights'][0][16]=1;t['scales'][0][2]=1
        assert cert.certify_trace(t)['first_failures'][0]['basis']=='covalid_resource_limit'
        r=cert.certify_trace(t,max_shared_coordinates=2,max_pair_trials=131072)
        assert r['status']=='CERTIFIED' and r['counts']['pair_trials_executed']==131072
        limited=cert.certify_trace(t,max_shared_coordinates=2,max_pair_trials=131071)
        assert limited['first_failures'][0]['basis']=='covalid_resource_limit'
        expanded.append({'packing_sign':sign,'status':r['status'],
                         'pair_trials_executed':r['counts']['pair_trials_executed']})
    invalid=0
    for kwargs in ({'max_shared_coordinates':-1},{'max_shared_coordinates':True},
                   {'max_pair_trials':1.5},{'max_pair_trials_per_query':-1},
                   {'unknown':1},{'fault_class':'bad'}):
        try:cert.certify_trace(trace,**kwargs)
        except ValueError:invalid+=1
        else:raise AssertionError('invalid limits accepted')
    bad=copy.deepcopy(trace);bad['weights'][0][0]=128
    try:cert.certify_trace(bad)
    except ValueError:invalid+=1
    else:raise AssertionError('invalid W accepted')
    bad=copy.deepcopy(trace);bad['weights']=[[127]*16 for _ in range(60)]
    bad['scales']=[[255,255] for _ in range(60)];bad['signs']=[1]*60
    assert cert.certify_trace(bad)['reason']=='exact_CHECK_packing'
    return {'refusals':failures,'exact_budgets_certify':exact,
            'two_shared_coordinates_default_refuses':True,
            'two_shared_65536_trials_remains_unresolved':True,
            'nonzero_fault_block_start_certifies':True,'two_shared_certified_controls':expanded,
            'invalid_inputs_rejected':invalid,
            'packing_failure_closed':True}


def operator_controls():
    def ask(a,b,solutions,sa,sb,**limits):
        budget={**cert.DEFAULT_LIMITS,**limits};budget['remaining_pair_trials']=budget['max_pair_trials']
        count=Counter()
        return cert.covalid_rows_possible(a,base.row_metadata(a),sa,b,base.row_metadata(b),sb,
                                         0,solutions,budget,count),dict(count)
    # The two support assignments must not be independently mixed.
    r,c=ask([1],[-1],((0,),((-128,),(127,))),255,255)
    assert r is False and c['pair_trials_executed']==2
    # Same shared coordinate gives incompatible target/rival valid x values.
    r,c=ask([1],[-1],((),((),)),255,255)
    assert r is False and c['pair_trials_executed']==256
    # With DISJOINT coordinates the two extreme values can coexist.
    r,c=ask([1,0],[0,-1],((),((),)),255,255)
    assert r is True
    # Zero offsets, zero rows, negative coefficients and nonunit GCD.
    assert ask([0],[0],((),((),)),0,1)[0] is False
    assert ask([6],[-4],((),((),)),1,0)[0] is False
    assert ask([6,0],[0,-4],((),((),)),6,4,max_remainder_span=0)[0] is True
    assert ask([1],[-1],((0,),()),0,0,max_pair_trials=0)[0] is False
    return {'support_offset_pairs_preserved':True,'shared_activation_conflict_excluded':True,
            'disjoint_private_extremes_can_coexist':True,'zero_GCD_sign_empty_support_controls':4}


def main():
    matrix=improved_matrix();dues=due_controls();total=Counter(matrix['total']);total.update(dues['total'])
    result={'status':'PASS','source_main':'670a8fc1016aac565876bf5bbd10ba854a6ca49d',
            'scope':'synthetic offline certificate; existing complete64 physical decoder unchanged',
            'matrix':matrix,'preserved_DUE_controls':dues,'limits_and_schema':limits_and_schema(),
            'operator_controls':operator_controls(),'executed_event_accounting':dict(total),
            'wrong_DATA':0,'actual_trace_runs':0,'additional_runtime_decoder_operations':0,
            'additional_PIM_MAC_rounds':0,'python':platform.python_version(),
            'source_sha256':{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                for p in (__file__,cert.__file__,previous.__file__,base.__file__,gap.__file__,oracle.__file__,
                          cert.coarse.__file__,byte_validation.__file__)}}
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
