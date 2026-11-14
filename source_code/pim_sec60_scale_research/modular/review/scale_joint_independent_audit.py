#!/usr/bin/env python3
"""Independent bounded audit of the offline conditional scale certificate.

Expected encoding, metadata, activation sets, and 64-location equation solving
are constructed here without calling the certificate under review. All inputs
are synthetic. Imports of production helpers are comparison targets only.
"""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
import scale_joint_certificate as reviewed
import scale_pruning_certificate as previous
import scale_byte_certificate as decoder

DOMAIN = range(-128, 128)


def metadata(row):
    return (sum(min(-128*c, 127*c) for c in row),
            sum(max(-128*c, 127*c) for c in row), math.gcd(*row))


def permitted(value, meta):
    lo, hi, divisor = meta
    return lo <= value <= hi and (value % divisor == 0 if divisor else value == 0)


def make_trace(rows, scales, length=8, signs=None, block=8):
    weights = [[0]*length for _ in range(60)]
    intended = [[0]*(length//block) for _ in range(60)]
    for lane, row in rows.items():
        weights[lane] = list(row) + [0]*(length-len(row))
    for lane, row in scales.items():
        intended[lane] = list(row)
    return {'weights': weights, 'scales': intended, 'block_size': block,
            'signs': signs or [1, -1]*30}


def encode(trace, modulus):
    """Independently decompose each exact/residue column into signed bytes."""
    length = len(trace['weights'][0])
    signs = trace['signs'] if modulus > 256 else [1]*60
    slopes = ([n*s for n in range(1,31) for s in (1,-1)]
              if modulus > 256 else list(range(1,61)))
    ne = 2 if modulus > 256 else 3
    data = [[c*trace['scales'][lane][j//trace['block_size']] for j,c in enumerate(row)]
            for lane,row in enumerate(trace['weights'])]
    checks = [[] for _ in range(4)]
    for j in range(length):
        exact = sum(signs[i]*data[i][j] for i in range(60))
        weighted = sum(signs[i]*slopes[i]*data[i][j] for i in range(60))
        lower = -32896 if modulus > 256 else -128
        residue = lower+(weighted-lower)%modulus
        all_digits = []
        for value, count in ((exact,ne),(residue,4-ne)):
            for _ in range(count):
                digit = value % 256
                if digit >= 128:
                    digit -= 256
                all_digits.append(digit)
                value = (value-digit)//256
            assert value == 0, 'independent CHECK packing failed'
        for row,digit in zip(checks,all_digits):
            row.append(digit)
    dm,cm = [metadata(row) for row in data],[metadata(row) for row in checks]
    assert all(-(1<<31) <= lo <= hi < (1<<31) for lo,hi,_ in dm+cm)
    return data,checks,signs,slopes,ne,dm,cm


def physical_oracle(words, encoded, modulus):
    """Solve exact and modular equations with one unknown at all 64 sites."""
    _,_,signs,slopes,ne,dm,cm = encoded
    metas = dm+cm
    exact = signs + [-256**r for r in range(ne)] + [0]*(4-ne)
    modular = [s*t for s,t in zip(signs,slopes)] + [0]*ne + [-256**r for r in range(4-ne)]
    total_exact = sum(c*y for c,y in zip(exact,words))
    total_modular = sum(c*y for c,y in zip(modular,words))
    assert total_exact != 0
    bad = {i for i,(y,m) in enumerate(zip(words,metas)) if not permitted(y,m)}
    answers,roles = set(),[]
    for location in range(64):
        if bad-{location}:
            continue
        other = total_exact-exact[location]*words[location]
        if not exact[location]:
            assert other != 0
            continue
        if (-other)%exact[location]:
            continue
        value = (-other)//exact[location]
        if (total_modular+modular[location]*(value-words[location]))%modulus:
            continue
        if not permitted(value,metas[location]):
            continue
        replacement = list(words)
        replacement[location] = value
        assert sum(c*y for c,y in zip(exact,replacement)) == 0
        assert sum(c*y for c,y in zip(modular,replacement))%modulus == 0
        assert all(permitted(y,m) for y,m in zip(replacement,metas))
        answers.add(tuple(replacement[:60]))
        roles.append(location)
    return answers,roles


def check_event(trace, encoded, modulus, activation, lane, block, new_scale):
    words = [sum(c*x for c,x in zip(row,activation)) for row in encoded[0]+encoded[1]]
    size=trace['block_size']
    dot = sum(trace['weights'][lane][j]*activation[j] for j in range(size*block,size*(block+1)))
    error = (new_scale-trace['scales'][lane][block])*dot
    assert error
    observed = list(words)
    observed[lane] += error
    assert all(-(1<<31)<=v<(1<<31) for v in observed)
    answers,roles = physical_oracle(observed,encoded,modulus)
    assert tuple(words[:60]) in answers
    assert answers == decoder.physical_candidates(observed,encoded,modulus)
    if error%modulus:
        assert answers == {tuple(words[:60])}
    return {'error':error,'dot':dot,'normal_target':words[lane],
            'observed_target':observed[lane],'roles':roles,
            'distinct_DATA_results':len(answers)}, answers,words,observed


def gap_fixtures():
    results=[]
    for lane,sign in ((0,1),(0,-1),(1,-1),(1,1)):
        signs=[1,-1]*30
        signs[lane]=sign
        trace=make_trace({lane:[14,85]},{lane:[137]},signs=signs)
        encoded=encode(trace,63157)
        assert encoded==decoder.validate_trace(trace,63157)
        assert all(math.gcd(v,63157)==1 for v in encoded[3])
        assert all(math.gcd(a-b,63157)==1 for i,a in enumerate(encoded[3]) for b in encoded[3][i+1:])
        old=previous.certify_trace(trace,63157,'scale_byte')
        new=reviewed.certify_trace(trace,63157,'scale_byte')
        assert old['status']=='NO_CERTIFICATE'
        assert new['status']=='CERTIFIED',new
        counts=Counter(); critical=[]
        # Each scale other than zero is coprime in its difference to 63157;
        # its nonzero blind period exceeds this block's entire dot range.
        for replacement in range(256):
            if replacement!=137:
                period=63157//math.gcd(63157,abs(replacement-137))
                assert period==(461 if replacement==0 else 63157)
        for x0,x1 in itertools.product(DOMAIN,repeat=2):
            dot=14*x0+85*x1
            counts['effective_activation_assignments']+=1
            if dot and dot%461==0:
                detail,answers,words,observed=check_event(trace,encoded,63157,[x0,x1]+[0]*6,lane,0,0)
                assert detail['roles']==[lane] and len(answers)==1
                counts['blind_events_direct_oracle']+=1
                if abs(dot)==461:
                    critical.append({'x0':x0,'x1':x1,'dot':dot,
                                     'CHECK0':words[60],
                                     'hypothetical_CHECK0':words[60]+sign*detail['error']})
        assert counts['blind_events_direct_oracle']==138 and len(critical)==6
        results.append({'lane':lane,'sign':sign,'old':old['status'],'new':new['status'],
                        'counts':dict(counts),'critical_cases':critical})
    return results


def primitive_tests():
    counts=Counter()
    # This oracle visits the full Cartesian activation domain; it does not
    # solve a pivot or use the reviewed reachability bitset.
    specifications=[((0,3,0),(-384,-3,0,3,381,1)),
                    ((0,-128,0),(-16256,-128,0,128,16384,1)),
                    ((14,85),(-461,0,461,-12672,12573,12574)),
                    ((-3,0,2),(-640,-128,-1,0,1,127,637,640)),
                    ((-1,2,-3),(37,))]
    for weights,targets in specifications:
        indices=tuple(i for i,c in enumerate(weights) if c)
        expected={target:set() for target in targets}
        for assignment in itertools.product(DOMAIN,repeat=len(indices)):
            dot=sum(weights[i]*x for i,x in zip(indices,assignment))
            if dot in expected:
                expected[dot].add(assignment)
            counts['support_oracle_assignments']+=1
        for target in targets:
            budget={**reviewed.DEFAULT_LIMITS,'remaining_slice_trials':1000000}
            result=reviewed.support_solutions(weights,target,budget,Counter())
            assert result is not None
            actual_indices,actual=result
            assert actual_indices==indices and set(actual)==expected[target]
            assert len(actual)==len(set(actual))
            counts['exact_support_slice_comparisons']+=1
    for target in (0,1,-1):
        budget={**reviewed.DEFAULT_LIMITS,'remaining_slice_trials':0}
        assert reviewed.support_solutions((0,0),target,budget,Counter())==((),((),) if target==0 else ())
        counts['empty_support_cases']+=1

    for remainder in ((),(0,),(2,),(-3,),(2,3),(6,10),(14,-21),(-128,127)):
        expected={sum(c*x for c,x in zip(remainder,values))
                  for values in itertools.product(DOMAIN,repeat=len(remainder))}
        models=[reviewed.remainder_model(remainder,1000000,Counter()),
                reviewed.remainder_model(remainder,0,Counter())]
        meta=metadata(remainder)
        for mode,model in enumerate(models):
            assert model[0]==meta
            if model[1] is not None:
                lo,hi,bits=model[1]
                decoded={model[2]*v for v in range(lo,hi+1) if (bits>>(v-lo))&1}
                assert decoded==expected
            relaxed=expected if model[1] is not None else {
                v for v in range(meta[0],meta[1]+1) if permitted(v,meta)}
            for extra in (1,2,7):
                rowmeta=metadata((*remainder,extra))
                for offset in (-1024,-255,-128,-1,0,1,127,256,1024):
                    for shift in (-65536,-63157,-1024,-255,-1,0,1,255,1024,63157,65536):
                        expected_possible=any(permitted(offset+shift+r,rowmeta) for r in relaxed)
                        actual=reviewed.shifted_remainder_possible(offset,shift,model,rowmeta)
                        assert actual==expected_possible,(remainder,mode,extra,offset,shift)
                        if any(permitted(offset+shift+r,rowmeta) for r in expected):
                            assert actual
                        counts['remainder_shift_comparisons']+=1

    # Every physical DATA sign combination and every exact CHECK limb must
    # carry the correction in its own word unit with its correct sign.
    for modulus in (239,251,63157,65521):
        ne=2 if modulus>256 else 3
        for target_sign in (-1,1):
            for competing_sign in (-1,1):
                signs=[1]*60; signs[0]=target_sign; signs[1]=competing_sign
                rows=[[i] for i in range(60)]; checks=[[100+r] for r in range(4)]
                dm=[(i,i,1) for i in range(60)]; cm=[(100+r,100+r,1) for r in range(4)]
                encoded=(rows,checks,signs,[],ne,dm,cm)
                for error in (-modulus*65536,modulus*65536):
                    row,meta,shift=reviewed.competitor_row(encoded,0,error,'DATA1')
                    assert (row,meta,shift)==(rows[1],dm[1],-target_sign*competing_sign*error)
                    counts['physical_role_sign_controls']+=1
                    for r in range(ne):
                        row,meta,shift=reviewed.competitor_row(encoded,0,error,f'CHECK{r}')
                        assert (row,meta,shift)==(checks[r],cm[r],target_sign*error//(256**r))
                        counts['physical_role_sign_controls']+=1
                for r in range(ne,4):
                    try:
                        reviewed.competitor_row(encoded,0,modulus*65536,f'CHECK{r}')
                    except AssertionError:
                        counts['modular_CHECK_roles_rejected']+=1
                    else:
                        raise AssertionError('modular CHECK accepted as exact role')
    return dict(counts)


def projection_tests():
    comparisons=0
    positive=((124,-15),(39,-1),(-46,13))
    shifts=(-65536,-63157,-300,-1,0,1,300,63157,65536)
    for sign in (-1,1):
        assignments=tuple(tuple(sign*x for x in pair) for pair in positive)
        assert all(14*x+85*y==sign*461 for x,y in assignments)
        for selected,remainder in (((126,125),{}),((126,125),{10:127}),
                                   ((126,125),{0:127}),((-3,6),{0:6,10:10}),
                                   ((0,0),{0:2,10:-3})):
            row=[0]*16; row[8],row[9]=selected
            for j,c in remainder.items():
                row[j]=c
            rowmeta=metadata(row)
            rest_values={sum(c*x for c,x in zip(remainder.values(),xs))
                         for xs in itertools.product(DOMAIN,repeat=len(remainder))}
            restmeta=metadata(tuple(remainder.values()))
            for max_span in (0,1000000):
                relaxed=rest_values if max_span else {
                    v for v in range(restmeta[0],restmeta[1]+1) if permitted(v,restmeta)}
                for shift in shifts:
                    expected=any(permitted(sum(c*x for c,x in zip(selected,pair))+r+shift,rowmeta)
                                 for pair in assignments for r in relaxed)
                    actual=reviewed.joint_row_possible(row,rowmeta,8,((0,1),assignments),
                                                       shift,max_span,Counter())
                    assert actual==expected,(sign,selected,remainder,max_span,shift)
                    comparisons+=1
    return {'joint_projection_comparisons':comparisons,
            'same_block_zero_weight_coordinate_and_unaffected_block':True}


def resource_controls():
    trace=make_trace({0:[14,85]},{0:[137]})
    settings=[({'max_trials_per_slice':255},'NO_CERTIFICATE'),
              ({'max_slice_trials':0},'NO_CERTIFICATE'),
              ({'max_slice_trials':255},'NO_CERTIFICATE'),
              ({'max_slice_trials':256},'NO_CERTIFICATE'),
              ({'max_slice_trials':512},'CERTIFIED'),
              ({'max_remainder_span':0},'CERTIFIED')]
    results=[]
    for limits,expected in settings:
        result=reviewed.certify_trace(trace,63157,'scale_byte',**limits)
        assert result['status']==expected,(limits,result)
        if expected=='NO_CERTIFICATE':
            assert result['first_failures'][0]['basis']=='joint_resource_limit'
        results.append({'limits':limits,'status':result['status'],'counts':result['counts']})
    nofault=make_trace({}, {})
    assert reviewed.certify_trace(nofault,63157,'scale_byte',max_slice_trials=0,max_trials_per_slice=0)['status']=='CERTIFIED'
    fallback_trace=make_trace({0:[14,85],2:[0,0,127]},{0:[137],2:[1]})
    fallback=reviewed.certify_trace(fallback_trace,63157,'scale_byte',max_remainder_span=0)
    assert fallback['status']=='NO_CERTIFICATE'
    assert fallback['counts']['remainder_interval_fallbacks']>0
    invalid=({'unknown':1},{'max_slice_trials':-1},{'max_trials_per_slice':True},{'max_remainder_span':1.5})
    for limits in invalid:
        try:
            reviewed.certify_trace(trace,63157,'scale_byte',**limits)
        except ValueError:
            pass
        else:
            raise AssertionError(('invalid limit accepted',limits))
    packing=make_trace({i:[127] for i in range(60)},{i:[255] for i in range(60)},signs=[1]*60)
    assert reviewed.certify_trace(packing,63157,'scale_byte')['reason']=='exact_CHECK_packing'
    return {'boundary_cases':results,'zero_support_with_zero_budget':'CERTIFIED',
            'forced_remainder_fallback':{'status':fallback['status'],'counts':fallback['counts']},
            'invalid_limits_rejected':len(invalid),'invalid_exact_packing':'NO_CERTIFICATE'}


def baseline_and_nonblind_controls():
    results=[]
    for modulus in (239,251,63157,65521):
        trace=make_trace({1:[14,85]},{1:[0]})
        encoded=encode(trace,modulus)
        assert encoded==decoder.validate_trace(trace,modulus)
        old=previous.certify_trace(trace,modulus,'scale_byte')
        new=reviewed.certify_trace(trace,modulus,'scale_byte',max_slice_trials=0)
        assert old['status']==new['status']=='CERTIFIED'
        counts=Counter()
        for x0,x1 in ((-128,-128),(127,127),(39,-1),(-39,1),(-3,2),(1,0),(0,1)):
            for replacement in range(1,256):
                detail,answers,words,observed=check_event(trace,encoded,modulus,[x0,x1]+[0]*6,1,0,replacement)
                assert len(answers)==1 and detail['roles']==[1]
                counts['direct_64_location_oracle_calls']+=1
                counts['blind' if detail['error']%modulus==0 else 'nonblind']+=1
        results.append({'modulus':modulus,'old':old['status'],'new':new['status'],'counts':dict(counts)})
    return results


def all_exact_check_controls():
    specifications=[
        (239,0,1,[127]*7+[126],[127,127,127,16,-128,-128,-128,-15],1,8),
        (251,0,1,[127]*7+[126],[127,127,127,4,-128,-128,-128,-3],1,8),
        (63157,0,1,[127]*7+[126],[127,104,-128,-128,-128,-128,-128,-89],1,8),
        (65521,0,1,[127]*7+[126],[127,8,-128,-128,-128,-128,-128,-11],1,8),
        (239,1,2,[127]*7+[126],[127,127,32,-128,-128,-128,-128,-15],1,8),
        (251,1,2,[127]*7+[126],[127,127,8,-128,-128,-128,-128,-3],1,8),
        (63157,1,137,[127]*7+[126],[-68,-128,-128,-128,-128,-128,-128,-94],1,8),
        (65521,1,128,[127]*15+[126],[127,127,127,17]+[-128]*11+[-22],1,16),
        (239,2,128,[127]*7+[113],[-111]+[-128]*6+[-95],3,8),
        (251,2,128,[127]*7+[115],[-128]*8,3,8)]
    results=[]
    for modulus,r,scale,weights,x,copies,block in specifications:
        trace=make_trace({i:weights for i in range(copies)},
                         {i:[scale] for i in range(copies)},length=block,block=block)
        encoded=encode(trace,modulus)
        assert encoded==decoder.validate_trace(trace,modulus)
        detail,answers,words,observed=check_event(trace,encoded,modulus,x,0,0,0)
        assert 60+r in detail['roles'] and len(answers)>=2,(modulus,r,detail)
        result=reviewed.certify_trace(trace,modulus,'scale_byte')
        assert result['status']=='NO_CERTIFICATE'
        results.append({'modulus':modulus,'CHECK':r,'scale':scale,**detail,
                        'normal_CHECK':words[60+r],
                        'hypothetical_CHECK':words[60+r]+detail['error']//(256**r),
                        'certificate_status':result['status'],
                        'certificate_basis':result['first_failures'][0]['basis']})
    return results


def directed_controls():
    controls=[]
    # DUE in a supported, two-coordinate block, through another DATA row.
    t=make_trace({0:[14,85],1:[14,85]},{0:[137],1:[137]})
    controls.append(('supported_DATA_pair',t,63157,[39,-1]+[0]*6,0,0,0,'scale_byte'))
    # The added coordinate is independent of the fault-block dot, including
    # when it lies in the fault block itself. Both must be retained.
    t=make_trace({0:[14,85],2:[0,0,127]},{0:[137],2:[1]})
    controls.append(('same_block_competitor_only_coordinate',t,63157,[124,-15,127]+[0]*5,0,0,0,'scale_byte'))
    t=make_trace({0:[14,85],2:[0]*8+[127]},{0:[137,0],2:[0,1]},16)
    controls.append(('unaffected_block_remainder',t,63157,[124,-15]+[0]*6+[127]+[0]*7,0,0,0,'scale_byte'))
    for lane in (0,1):
        t=make_trace({lane:[127,127,127,126]},{lane:[1]})
        controls.append((f'prior_CHECK0_sign_{lane}',t,63157,[-43,0,0,47]+[0]*4,lane,0,138,'scale_byte'))
    for modulus in (239,251):
        t=make_trace({0:[3,1]},{0:[1]})
        controls.append((f'prior_CHECK0_p{modulus}',t,modulus,[0,1]+[0]*6,0,0,modulus+1,'scale_byte'))
    t=make_trace({0:[-66,-66,-66,-66,-66,-66,66,61]},{0:[1]})
    controls.append(('prior_CHECK0_p65521_bit',t,65521,[-128,-128,-128,-128,-128,-128,124,109],0,0,0,'scale_bit'))
    results=[]
    for name,trace,modulus,x,lane,block,replacement,kind in controls:
        encoded=encode(trace,modulus)
        assert encoded==decoder.validate_trace(trace,modulus)
        detail,answers,words,observed=check_event(trace,encoded,modulus,x,lane,block,replacement)
        assert len(answers)>=2,(name,detail)
        result=reviewed.certify_trace(trace,modulus,kind)
        assert result['status']=='NO_CERTIFICATE',(name,result)
        results.append({'name':name,'modulus':modulus,'class':kind,**detail,
                        'status':'genuine_DUE_preserved','certificate_status':result['status']})
    return results


def source_hashes():
    paths=(HERE,Path(reviewed.__file__),Path(previous.__file__),Path(decoder.__file__))
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def markdown(result):
    primitive=result['primitive_tests']
    gap_calls=sum(case['counts']['blind_events_direct_oracle'] for case in result['gap_fixtures'])
    baseline_calls=sum(case['counts']['direct_64_location_oracle_calls'] for case in result['baseline_controls'])
    role_rows='\n'.join(f"| {case['modulus']} | CHECK{case['CHECK']} | {case['error']} | {case['normal_CHECK']} | {case['hypothetical_CHECK']} |"
                        for case in result['all_exact_CHECK_controls'])
    return f"""# Independent audit of the bounded joint scale certificate

**PASS. No soundness defect found in the reviewed implementation.** The new
offline certificate proves the strict W=[14,85], S=137 correlation-gap trace
for both packing signs and for target DATA0 and DATA1. The old interval/GCD
certificate remains `NO_CERTIFICATE` on all four variants. Runtime decoding
and PIM computation are unchanged.

## Mathematical review

The model is one DATA execution-scale replacement for one entire block, with
signed INT8 weights/activations and a UINT8 replacement scale. Intended W/S,
packing, CHECK computation, and normal range/GCD metadata remain trusted.
The pre-existing packing check runs before any certificate is issued.

For target lane i, let u be the fault-block dot and e=(S'-S)u. Masked errors
have no output effect. For a nonblind e, invertible slopes and pairwise slope
differences isolate the correct DATA hypothesis. Exact CHECK alternatives
require zero modular syndrome, while modular CHECK alternatives cannot change
the nonzero exact syndrome. This audit independently checks the slope facts
on its strict-gap fixtures and solves both defining equations at all64 sites
in its finite physical tests.

For nonzero blind e, every alternative DATAj proposes the normal row value
shifted by -sign(j)*sign(i)*e. Exact CHECKr proposes a shift sign(i)*e/256^r,
requiring divisibility by256^r. The implementation uses these signed physical
word shifts, includes every exact CHECK role, and excludes modular CHECK roles.

The new necessary condition is sound: every actual activation realizing u
restricts to one of the enumerated assignments on the nonzero W support in
the fault block. The pivot algorithm enumerates every remaining INT8 variable
and solves the last one exactly, so a completed slice loses no assignment.
For each competing physical row, its contribution on that support is retained
jointly with u. Every other coordinate is included in the independent
remainder, including zero-W coordinates within the fault block and every
coordinate in unaffected blocks. Those variables are independent of the
support equation. The GCD-compressed bitset is exact; when its span limit is
exceeded, interval/GCD replacement is a superset. The integer ceiling/floor
bounds and row-GCD tests preserve every possible shifted value.

The original target-validity relaxation and each competitor projection can
use different remainder activations. This only retains extra alternatives;
it cannot cause false certification. A certificate is issued only after
every blind replacement/dot pair has all alternatives excluded. An unfinished
slice returns `NO_CERTIFICATE`. A surviving projection also returns
`NO_CERTIFICATE` and is explicitly not a full DUE witness.

## Independent verification

The standalone audit reconstructs signed-byte CHECK packing and metadata and
uses a direct all64-location equation solver. Reviewed helpers are invoked
only for comparison; they do not produce expected encoding or oracle answers.

| Check | Count / outcome |
|---|---:|
| Full Cartesian assignments for selected support-slice tests | {primitive['support_oracle_assignments']:,} |
| Exact support-slice comparisons, including negative pivots and three-coordinate support | {primitive['exact_support_slice_comparisons']} |
| Empty-support cases | {primitive['empty_support_cases']} |
| Exact and fallback remainder-shift comparisons | {primitive['remainder_shift_comparisons']:,} |
| Full joint-row projection comparisons | {result['projection_tests']['joint_projection_comparisons']} |
| DATA/exact-CHECK shift and sign controls | {primitive['physical_role_sign_controls']} |
| Modular CHECK roles rejected | {primitive['modular_CHECK_roles_rejected']} |
| Strict-gap variants | 4 certified |
| Strict-gap blind events checked by all64-location oracle | {gap_calls} |
| Additional baseline oracle controls, all four moduli | {baseline_calls:,} |
| Directed real DUE controls | 8 retained |
| All exact CHECK role controls | 10 retained |

Each gap variant visits all65,536 effective activation pairs, including138
blind events. The other six dimensions are zero in every physical row and
every faulty computation. Only S'=0 can produce a blind error; every other
changed scale has nonblind period63157, larger than the block dot range.
Thus all signed INT8 activations and all UINT8 replacements are covered by
the proof plus the exhaustive two-coordinate enumeration. The552 blind
oracle calls are direct decoder checks; the support-oracle assignment count
is a primitive enumeration count, not a decoder-call or BER denominator.

The directed controls include a supported two-coordinate DATA/DATA ambiguity,
prior CHECK0 ambiguities with both packing signs, small-modulus controls, and
the p65521 one-bit control. Adding a DATA2 coefficient127 at column2 or at
column8 of an L16 trace produces a real CHECK0 DUE from the strict gap. At
x0=124,x1=-15,extra x=127 and S'=0, u=461, e=-63157; normal CHECK0=29878
and hypothetical CHECK0=-33279 both fit [-48384,48006]. The new certificate
retains these cases as unresolved. They directly guard against dropping
same-block zero-W variables or unaffected blocks.

Every exact CHECK role is independently exhibited as a genuine DUE:

| Modulus | Physical alternative | Error e | Normal CHECK | Hypothetical CHECK |
|---:|---|---:|---:|---:|
{role_rows}

These ten controls exceed the default support budget and correctly return
`NO_CERTIFICATE / joint_resource_limit`; the independent physical oracle
establishes their real DUE, while the role-shift primitive tests directly
exercise their units/signs. The certificate itself does not claim to have
proved their DUE.

## Resource and scope limits

The strict gap requires two256-prefix slices. Total budgets0,255,256 and a
per-slice budget255 return `NO_CERTIFICATE`; total budget512 certifies.
Zero-support/coarsely certified traces remain certified with zero slice
budget. Forced remainder fallback preserves the real remainder DUE.
Unknown, negative, boolean and fractional limits are rejected, and failed
exact packing returns `NO_CERTIFICATE`.

The knobs bound slice-prefix work and each compressed remainder bitset span;
they are not a strict wall-time bound on all coarse scans or row queries.
The certificate remains sufficient, not complete. It adds zero runtime
decoder operations and zero PIM MAC rounds. This audit has zero actual UINT8
W/S trace runs and establishes no native scale-placement, rounding/overflow,
CHECK-scale1, shared/control-fault, persistent-multiblock, BER or PPA result.

Run from the repository root:

```bash
python source_code/pim_sec60_scale_research/modular/review/scale_joint_independent_audit.py
```

The script writes the adjacent JSON and this report. Its JSON binds the
reviewed source hashes and exact counts. Do not redirect stdout onto that JSON.
"""


def main():
    result={'status':'PASS','scope':'independent synthetic conditional-reachability audit',
            'primitive_tests':primitive_tests(),'projection_tests':projection_tests(),
            'gap_fixtures':gap_fixtures(),'baseline_controls':baseline_and_nonblind_controls(),
            'directed_DUE_controls':directed_controls(),
            'all_exact_CHECK_controls':all_exact_check_controls(),
            'resource_controls':resource_controls(),
            'actual_UINT8_trace_runs':0,'additional_runtime_decoder_operations':0,
            'additional_PIM_MAC_rounds':0,'python':platform.python_version(),
            'source_sha256':source_hashes()}
    HERE.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    HERE.with_suffix('.md').write_text(markdown(result))
    print(json.dumps({'status':'PASS','gap_fixtures':len(result['gap_fixtures']),
                      'directed_DUE_controls':len(result['directed_DUE_controls'])},indent=2))


if __name__=='__main__':
    main()
