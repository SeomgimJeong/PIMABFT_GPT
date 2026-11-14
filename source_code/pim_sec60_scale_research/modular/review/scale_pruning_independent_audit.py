#!/usr/bin/env python3
"""Independent finite review of the offline range/GCD scale certificate.

Core encoding and all64 physical-hypothesis equations are independently
implemented. Imported code is used only as the implementation under review.
All fixtures are synthetic; no physical BER, native scaling or PPA claim.
"""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import random
import sys

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent.parent))
import scale_pruning_certificate as reviewed
import scale_byte_certificate as previous


def metadata(row, domain=range(-128,128)):
    lo=hi=0
    for w in row:
        values=[w*x for x in domain]
        lo+=min(values); hi+=max(values)
    return lo,hi,math.gcd(*row)


def permitted(v, meta):
    lo,hi,g=meta
    return lo<=v<=hi and (v%g==0 if g else v==0)


def encode(trace,p):
    n=len(trace['weights'][0]); block=trace['block_size']
    signs=trace['signs'] if p>256 else [1]*60
    slopes=[(1 if i%2==0 else -1)*(i//2+1) for i in range(60)] if p>256 else list(range(1,61))
    ne=2 if p>256 else 3
    data=[[w*trace['scales'][i][j//block] for j,w in enumerate(row)] for i,row in enumerate(trace['weights'])]
    checks=[[] for _ in range(4)]
    for j in range(n):
        exact=sum(signs[i]*data[i][j] for i in range(60))
        weighted=sum(slopes[i]*signs[i]*data[i][j] for i in range(60))
        lower=-32896 if p>256 else -128
        residue=weighted-p*((weighted-lower)//p)
        index=0
        for value,count in ((exact,ne),(residue,4-ne)):
            for _ in range(count):
                carry=(value+128)//256
                digit=value-256*carry
                assert -128<=digit<=127
                checks[index].append(digit); index+=1; value=carry
            assert value==0
    return data,checks,signs,slopes,ne,[metadata(r) for r in data],[metadata(r) for r in checks]


def candidates(words,encoded,p):
    """Solve one unknown word at each of ALL64 physical locations."""
    _,_,signs,slopes,ne,dm,cm=encoded
    allmeta=dm+cm
    bad={i for i,(v,m) in enumerate(zip(words,allmeta)) if not permitted(v,m)}
    data_total=sum(s*v for s,v in zip(signs,words[:60]))
    exact=sum(words[60+r]*256**r for r in range(ne))
    weighted=sum(t*s*v for t,s,v in zip(slopes,signs,words[:60]))
    modular=sum(words[60+ne+r]*256**r for r in range(4-ne))
    assert data_total!=exact
    answers=set(); roles=[]
    for lane in range(64):
        if bad-{lane}:
            continue
        candidate=list(words)
        if lane<60:
            other=data_total-signs[lane]*words[lane]
            value=signs[lane]*(exact-other)
            new_weighted=weighted+signs[lane]*slopes[lane]*(value-words[lane])
            if (new_weighted-modular)%p:
                continue
        elif lane<60+ne:
            r=lane-60; unit=256**r
            other=exact-words[lane]*unit
            if (data_total-other)%unit or (weighted-modular)%p:
                continue
            value=(data_total-other)//unit
        else:
            # A modular CHECK change leaves the violated exact equation.
            assert data_total!=exact
            continue
        if not permitted(value,allmeta[lane]):
            continue
        candidate[lane]=value
        # Direct defining equations, independent of syndrome classification.
        assert sum(s*v for s,v in zip(signs,candidate[:60]))==sum(candidate[60+r]*256**r for r in range(ne))
        assert (sum(s*t*v for s,t,v in zip(signs,slopes,candidate[:60]))-sum(candidate[60+ne+r]*256**r for r in range(4-ne)))%p==0
        assert all(permitted(v,m) for v,m in zip(candidate,allmeta))
        answers.add(tuple(candidate[:60])); roles.append(lane)
    return answers,roles


def primitives():
    shift_count=rest_count=0
    domain=range(-2,2)
    for row in itertools.product(range(-3,4),repeat=3):
        meta=metadata(row,domain)
        valid=[v for v in range(meta[0],meta[1]+1) if permitted(v,meta)]
        differences={a-b for a in valid for b in valid}
        for delta in range(-60,61):
            if not delta: continue
            assert reviewed.shifted_overlap(delta,meta)==(delta in differences)
            shift_count+=1
        for scale in range(4):
            normal=metadata([scale*row[0],*row[1:]],domain)
            rest=metadata(row[1:],domain)
            relaxed=[r for r in range(rest[0],rest[1]+1) if permitted(r,rest)]
            for new in range(4):
                for x in domain:
                    contribution=new*row[0]*x
                    expected=any(permitted(contribution+r,normal) for r in relaxed)
                    assert reviewed.target_may_be_valid(contribution,rest,normal)==expected
                    rest_count+=1
    check_controls=[]
    for p in (239,251,63157,65521):
        ne=2 if p>256 else 3
        for r in range(ne):
            # Only one exact CHECK permits the necessary shift. All other
            # DATA and CHECK metadata are singleton zero, except target DATA.
            dm=[(-10**9,10**9,1)]+[(0,0,0)]*59
            cm=[(0,0,0)]*4; cm[r]=(-p,p,1)
            encoded=([],[],[1]*60,[],ne,dm,cm)
            e=p*256**r
            assert reviewed.possible_competitors(0,e,encoded)==[f'CHECK{r}']
            assert reviewed.possible_competitors(0,-e,encoded)==[f'CHECK{r}']
            check_controls.append({'p':p,'exact_CHECK':r,'positive_and_negative':True})
    return {'interval_GCD_shift_cases':shift_count,'target_rest_relaxation_cases':rest_count,
            'all_exact_CHECK_role_controls':check_controls}


def trace(rows,scales,length=8,signs=None):
    w=[r+[0]*(length-len(r)) for r in rows]+[[0]*length for _ in range(60-len(rows))]
    s=[list(v) for v in scales]+[[0]*(length//8) for _ in range(60-len(scales))]
    return {'weights':w,'scales':s,'block_size':8,'signs':signs or [1,-1]*30}


def cases():
    # Full row S=0, nonzero execution scale can activate a blind dot.
    large=[-128,-128,-128,-128,-128,-128,127,1]
    yield 'zero_row_small',trace([[3,1]],[[0]])
    yield 'zero_row_large',trace([large],[[0]])
    # Same zero-scale block plus independent nonzero remainder: the entire
    # row is no longer known zero; the rest/GCD test must be used.
    yield 'zero_block_nonzero_rest',trace([[3,1]+[0]*6+[1]],[[0,2]],16)
    # Nonzero paired rows retain genuine ambiguity in some regimes.
    yield 'paired_gcd_one',trace([[3,1],[3,1]],[[1],[1]])
    yield 'paired_gcd_two',trace([[3,1],[3,1]],[[2],[2]])
    # A single active normal row tests exclusion of other zero DATA rows
    # while still retaining physical exact CHECK alternatives.
    yield 'single_normal_row',trace([[127,126,1]],[[1]])


def finite_decoder_tests():
    rng=random.Random(2026111507)
    totals=Counter(); results=[]; all_hypotheses=set()
    for name,t in cases():
        length=len(t['weights'][0]); active=[i for i,r in enumerate(t['weights']) if any(r)]
        xs=[[0]*length,[-128]*length,[127]*length,[127,80]+[0]*(length-2),[-127,-80]+[0]*(length-2)]
        xs += [[rng.randrange(-128,128) for _ in range(length)] for _ in range(3)]
        for p in (239,251,63157,65521):
            encoded=encode(t,p)
            assert encoded==previous.validate_trace(t,p)
            cert=reviewed.certify_trace(t,p,'scale_byte')
            old=previous.certify_trace(t,p,'scale_byte')
            if old['status']=='CERTIFIED': assert cert['status']=='CERTIFIED'
            if name.startswith('zero_row'): assert cert['status']=='CERTIFIED'
            counts=Counter()
            for x in xs:
                words=[sum(a*b for a,b in zip(row,x)) for row in encoded[0]+encoded[1]]
                gold=tuple(words[:60])
                for lane in active:
                    for block,old_s in enumerate(t['scales'][lane]):
                        dot=sum(a*b for a,b in zip(t['weights'][lane][8*block:8*(block+1)],x[8*block:8*(block+1)]))
                        for new_s in range(256):
                            e=(new_s-old_s)*dot
                            if not e:
                                counts['masked_or_unchanged']+=1; continue
                            observed=words.copy(); observed[lane]+=e
                            answer,roles=candidates(observed,encoded,p)
                            assert gold in answer
                            assert answer==previous.physical_candidates(observed,encoded,p)
                            if e%p or cert['status']=='CERTIFIED':
                                assert answer=={gold}
                            if not e%p:
                                counts['blind_nonzero']+=1
                                competitor_bounds=reviewed.possible_competitors(lane,e,encoded)
                                for role in roles:
                                    if role!=lane:
                                        label=f'DATA{role}' if role<60 else f'CHECK{role-60}'
                                        assert label in competitor_bounds
                            counts['CORRECTED' if len(answer)==1 else 'DUE']+=1
                            counts['nonmasked_faults']+=1
                            all_hypotheses.update(roles)
            totals.update(counts)
            results.append({'name':name,'p':p,'old':old['status'],'new':cert['status'],'counts':dict(counts)})
    return {'totals':dict(totals),'fixtures':results,'surviving_hypothesis_indices':sorted(all_hypotheses),'wrong_DATA':0}


def directed_DUE_controls():
    specifications=[
        ('DATA_pair_byte',63157,[127,127,127,126],[-43,0,0,47],138,'scale_byte',True,0),
        ('DATA_pair_bit',63157,[-63,-63,-63,-63,-63,63,-62,60],[-128,-128,-128,-128,-128,127,-128,115],0,'scale_bit',True,0),
        ('DATA_pair_prime_bit',65521,[-66,-66,-66,-66,-66,-66,66,61],[-128,-128,-128,-128,-128,-128,124,109],0,'scale_bit',True,0),
        ('physical_CHECK0',239,[3,1],[0,1],240,'scale_byte',False,0),
        ('physical_CHECK0',251,[3,1],[0,1],252,'scale_byte',False,0),
        ('physical_CHECK0',63157,[127,127,127,126],[-43,0,0,47],138,'scale_byte',False,0),
        ('physical_CHECK0_prime',65521,[-66,-66,-66,-66,-66,-66,66,61],[-128,-128,-128,-128,-128,-128,124,109],0,'scale_bit',False,0),
        ('negative_packing_sign_CHECK0',63157,[127,127,127,126],[-43,0,0,47],138,'scale_byte',False,1),
    ]
    results=[]
    for name,p,row,x,new,kind,paired,lane in specifications:
        rows=[row,row] if paired else ([[0]*8,row] if lane else [row])
        t=trace(rows,[[1] for _ in rows]); x=x+[0]*(8-len(x))
        encoded=encode(t,p)
        words=[sum(w*v for w,v in zip(r,x)) for r in encoded[0]+encoded[1]]
        e=(new-1)*sum(w*v for w,v in zip(t['weights'][lane],x))
        observed=words.copy(); observed[lane]+=e
        answers,roles=candidates(observed,encoded,p)
        assert answers==previous.physical_candidates(observed,encoded,p)
        assert len(answers)==2 and tuple(words[:60]) in answers
        assert roles==([0,1] if paired else [lane,60])
        assert reviewed.certify_trace(t,p,kind)['status']=='NO_CERTIFICATE'
        results.append({'name':name,'p':p,'class':kind,'error':e,'target_lane':lane,
                        'gold_target':words[lane],'observed_target':observed[lane],
                        'surviving_physical_hypotheses':roles,'distinct_DATA_candidates':2,
                        'status':'DUE_preserved'})
    return results


def main():
    out={'status':'PASS','scope':'independent synthetic arithmetic; all64 physical hypotheses; no new runtime work',
         'primitives':primitives(),'decoder_validation':finite_decoder_tests(),'directed_DUE_controls':directed_DUE_controls(),
         'actual_W_S_trace_runs':0,'python':platform.python_version(),
         'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE,Path(reviewed.__file__),Path(previous.__file__))}}
    print(json.dumps(out,indent=2))

if __name__=='__main__': main()
