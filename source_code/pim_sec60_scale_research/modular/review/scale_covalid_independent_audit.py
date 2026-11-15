#!/usr/bin/env python3
"""Independent finite audit of the offline target/rival co-validity extension.

Fresh co-validity oracles enumerate complete joint contribution sets, without
using the reviewed support pivot, partition, bitset or co-validity routines.
Signed-byte encoding and the all-64-site equation oracle are explicitly reused
from scale_joint_independent_audit.py. No previous campaign is rerun.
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
import scale_covalid_certificate as reviewed
import scale_joint_certificate as prior
import scale_pruning_certificate as coarse
import scale_byte_certificate as decoder
import scale_joint_independent_audit as inherited

DOMAIN = range(-128, 128)
P = 63157
SOURCE_MAIN = '670a8fc1016aac565876bf5bbd10ba854a6ca49d'
metadata, permitted = inherited.metadata, inherited.permitted


def budget(**changes):
    result = {**reviewed.DEFAULT_LIMITS, **changes}
    result['remaining_slice_trials'] = result['max_slice_trials']
    result['remaining_pair_trials'] = result['max_pair_trials']
    return result


def trace_fixture(lane=0, sign=1, fault_block=0, remainder_scale=129):
    weights = [[0]*16 for _ in range(60)]
    scales = [[0, 0] for _ in range(60)]
    signs = [1, -1]*30
    signs[lane] = sign
    start = 8*fault_block
    weights[lane][start:start+2] = [127, 126]
    weights[lane][8-start] = 1
    scales[lane][fault_block] = 1
    scales[lane][1-fault_block] = remainder_scale
    return {'weights': weights, 'scales': scales, 'signs': signs, 'block_size': 8}


def event(trace, modulus, x, lane, block, replacement, counts):
    encoded = inherited.encode(trace, modulus)
    assert encoded == decoder.validate_trace(trace, modulus)
    gold = [sum(c*v for c,v in zip(row,x)) for row in encoded[0]+encoded[1]]
    start, stop = block*trace['block_size'], (block+1)*trace['block_size']
    dot = sum(trace['weights'][lane][j]*x[j] for j in range(start,stop))
    error = (replacement-trace['scales'][lane][block])*dot
    if not error:
        counts['masked_or_unchanged_directed_events'] += 1
        return None
    observed = gold.copy()
    observed[lane] += error
    assert all(-(1<<31) <= value < (1<<31) for value in observed)
    answers, roles = inherited.physical_oracle(observed, encoded, modulus)
    assert answers == decoder.physical_candidates(observed, encoded, modulus)
    assert tuple(gold[:60]) in answers
    counts['independent_all64_oracle_calls'] += 1
    counts['existing_decoder_helper_calls'] += 1
    counts['blind_calls' if error % modulus == 0 else 'nonblind_calls'] += 1
    counts['CORRECTED' if len(answers) == 1 else 'DUE'] += 1
    return {'dot': dot, 'error': error, 'roles': roles,
            'distinct_DATA_results': len(answers),
            'normal_target': gold[lane], 'observed_target': observed[lane]}


def joint_points(target, rival, start, solutions, counts):
    """Brute force the entire unconditioned domain, retaining ordered pairs."""
    indices, assignments = solutions
    selected = tuple(start+i for i in indices)
    free = tuple(j for j,(a,b) in enumerate(zip(target,rival))
                 if j not in selected and (a or b))
    assert len(free) <= 2, 'deliberately small independent Cartesian oracle'
    points = set()
    for assignment in assignments:
        for values in itertools.product(DOMAIN, repeat=len(free)):
            x = dict(zip(selected, assignment))
            x.update(zip(free, values))
            points.add((sum(target[j]*v for j,v in x.items()),
                        sum(rival[j]*v for j,v in x.items())))
            counts['cartesian_activation_assignments'] += 1
    return points


def direct_covalidity_checks():
    counts = Counter()
    # Full-length rows and nonzero start exercise global indexing. The first
    # two support assignments solve 127*x0+126*x1=461 independently here.
    support = ((0,1), ((-43,47),(83,-80)))
    assert all(127*x+126*y == 461 for x,y in support[1])
    specifications = [
        ((129,0,127,126,0,0), (-127,0,127,126,0,0), 2, support),
        ((-129,0,127,126,0,0), (127,0,-127,-126,0,0), 2, support),
        ((6,0,3,-2,0,0), (0,10,-5,7,0,0), 2, support),
        ((6,-10,3,-2,0,0), (0,0,-5,7,0,0), 2, support),
        ((0,0,3,-2,0,0), (-6,10,-5,7,0,0), 2, support),
        ((6,0,3,-2,0,0), (-10,14,-5,7,0,0), 2, support),
        ((0,6,3,-2,0,0), (-10,14,-5,7,0,0), 2, support),
        ((0,0,0,0,0,0), (0,14,3,-2,0,0), 2, support),
        ((6,-10,0,0,0,0), (14,22,0,0,0,0), 2, support),
        # Full support assignment correlation: separate projections survive,
        # but no one assignment makes both target/rival valid under +255.
        ((1,0), (0,1), 0, ((0,1), ((-128,127),(127,-128)))),
        # Duplicate assignments may deduplicate only as complete pairs.
        ((1,0), (0,1), 0, ((0,1), ((-128,127),(127,-128),(-128,127)))),
        ((2,0), (0,-3), 0, ((), ((),))),
        ((0,0), (0,0), 0, ((), ((),))),
        ((1,2), (-3,4), 0, ((0,1), ())),
    ]
    shifts = ((0,0),(1,-1),(-1,1),(255,255),(-255,-255),
              (63157,63157),(-63157,-63157),(63157,-63157),
              (-63157,63157),(65536,256),(-65536,-256))
    for target,rival,start,solutions in specifications:
        points = joint_points(target,rival,start,solutions,counts)
        tm,rm = metadata(target),metadata(rival)
        for ts,rs in shifts:
            expected = any(permitted(a+ts,tm) and permitted(b+rs,rm) for a,b in points)
            for span in (1000000,0):
                local = Counter()
                actual = reviewed.covalid_rows_possible(
                    target,tm,ts,rival,rm,rs,start,solutions,
                    budget(max_shared_coordinates=2,max_pair_trials_per_query=262144,
                           max_remainder_span=span),local)
                assert actual is not None
                if span:
                    assert actual == expected, (target,rival,ts,rs,expected,actual)
                    counts['exact_pair_comparisons'] += 1
                else:
                    assert not expected or actual, (target,rival,ts,rs)
                    counts['safe_fallback_comparisons'] += 1
                counts['fallback_models_used'] += local['remainder_interval_fallbacks']
    target,rival = (1,0),(0,1)
    solutions = ((0,1), ((-128,127),(127,-128)))
    points = joint_points(target,rival,0,solutions,counts)
    assert any(permitted(a+255,metadata(target)) for a,b in points)
    assert any(permitted(b+255,metadata(rival)) for a,b in points)
    assert not any(permitted(a+255,metadata(target)) and permitted(b+255,metadata(rival))
                   for a,b in points)
    return dict(counts)


def resource_and_api_checks():
    trace = trace_fixture()
    settings = [
        ({'max_trials_per_slice':255}, 'NO_CERTIFICATE','covalid_support_resource_limit'),
        ({'max_slice_trials':511}, 'NO_CERTIFICATE','covalid_support_resource_limit'),
        ({'max_slice_trials':512}, 'CERTIFIED',None),
        ({'max_shared_coordinates':0}, 'NO_CERTIFICATE','covalid_resource_limit'),
        ({'max_pair_trials_per_query':255}, 'NO_CERTIFICATE','covalid_resource_limit'),
        ({'max_pair_trials_per_query':256}, 'CERTIFIED',None),
        ({'max_pair_trials':511}, 'NO_CERTIFICATE','covalid_resource_limit'),
        ({'max_pair_trials':512}, 'CERTIFIED',None),
        ({'max_remainder_span':0}, 'CERTIFIED',None),
    ]
    boundaries = []
    for limits,status,basis in settings:
        result = reviewed.certify_trace(trace,**limits)
        assert result['status'] == status, (limits,result)
        if basis:
            assert result['first_failures'][0]['basis'] == basis
            assert result['first_failures'][0]['witness']['is_full_DUE_witness'] is False
        boundaries.append({'limits':limits,'status':status,'basis':basis,'counts':result['counts']})
    # Exact 256^2 completion, not truncation, on two genuinely shared inputs.
    target,rival = (1,1),(-1,-1)
    args = (target,metadata(target),510,rival,metadata(rival),510,0,((),((),)))
    for limits,expected in (({},None),
                            ({'max_shared_coordinates':2,'max_pair_trials_per_query':65535},None),
                            ({'max_shared_coordinates':2,'max_pair_trials_per_query':65536},False)):
        counts = Counter()
        actual = reviewed.covalid_rows_possible(*args,budget(**limits),counts)
        assert actual is expected
        if expected is False:
            assert counts['pair_trials_reserved'] == counts['pair_trials_executed'] == 65536
    invalid = [{'unknown':1}]
    for key in reviewed.DEFAULT_LIMITS:
        invalid += [{key:value} for value in (-1,True,1.5,None)]
    for limits in invalid:
        try:
            reviewed.certify_trace(trace,**limits)
        except ValueError:
            pass
        else:
            raise AssertionError(('invalid limits accepted',limits))
    for kind in ('unknown',None):
        try:
            reviewed.certify_trace(trace,fault_class=kind)
        except ValueError:
            pass
        else:
            raise AssertionError(('invalid fault class accepted',kind))
    packing = inherited.make_trace({i:[127] for i in range(60)},
                                    {i:[255] for i in range(60)},signs=[1]*60)
    assert reviewed.certify_trace(packing)['reason'] == 'exact_CHECK_packing'
    zero = inherited.make_trace({}, {})
    assert reviewed.certify_trace(zero,**{key:0 for key in reviewed.DEFAULT_LIMITS})['status']=='CERTIFIED'
    return {'boundaries':boundaries,'two_shared_completed_trials':65536,
            'invalid_limit_cases_rejected':len(invalid),'invalid_fault_classes_rejected':2,
            'invalid_packing':'NO_CERTIFICATE','all_zero_with_zero_budgets':'CERTIFIED'}


def strict_gap_checks(total):
    critical = {u:[] for u in (-461,461)}
    blind = Counter()
    for a,b in itertools.product(DOMAIN,repeat=2):
        u = 127*a+126*b
        if u and u%461 == 0:
            blind[u] += 1
        if u in critical:
            critical[u].append((a,b))
    assert sum(blind.values()) == 142 and sum(map(len,critical.values())) == 4
    cases = []
    for lane,sign,block in ((0,1,0),(0,-1,0),(1,1,1),(1,-1,1)):
        trace = trace_fixture(lane,sign,block)
        encoded = inherited.encode(trace,P)
        assert encoded == decoder.validate_trace(trace,P)
        old,new = prior.certify_trace(trace),reviewed.certify_trace(trace)
        assert old['status']=='NO_CERTIFICATE' and new['status']=='CERTIFIED'
        assert new['counts']['slice_prefix_trials']==512
        assert new['counts']['pair_trials_reserved']==512
        assert new['counts']['pair_trials_executed']==512
        assert new['additional_runtime_decoder_operations']==new['additional_PIM_MAC_rounds']==0
        # Independent argument covers every other blind dot without rerunning
        # the prior all-blind campaign. Wrong DATA rows are singleton zero;
        # every exact CHECK1 shift is indivisible; |k|>=2 exceeds CHECK0 width.
        for u in blind:
            k=u//461
            assert 0 < abs(k) <= 70
            assert (P*k)%256 != 0
            assert all(meta==(0,0,0) for i,meta in enumerate(encoded[5]) if i!=lane)
            if abs(k)>=2:
                assert abs(P*k)>encoded[6][0][1]-encoded[6][0][0]
        projections=[]
        counts=Counter()
        for u,pairs in critical.items():
            target_z={z for z in DOMAIN if permitted(138*u+129*z,encoded[5][lane])}
            rival_z={z for z in DOMAIN if permitted(sign*(138*u-127*z),encoded[6][0])}
            assert target_z and rival_z and not target_z&rival_z
            projections.append({'dot':u,'target_z':[min(target_z),max(target_z)],
                                'rival_z':[min(rival_z),max(rival_z)],'common_count':0})
            for a,b in pairs:
                for z in DOMAIN:
                    x=[0]*16; x[8*block:8*block+2]=[a,b];x[8*(1-block)]=z
                    detail=event(trace,P,x,lane,block,138,counts)
                    assert detail['roles']==[lane] and detail['distinct_DATA_results']==1
        for a,b,z in ((-128,127,-17),(37,-41,113)):
            x=[0]*16;x[8*block:8*block+2]=[a,b];x[8*(1-block)]=z
            for active_block in (0,1):
                for replacement in range(256):
                    detail=event(trace,P,x,lane,active_block,replacement,counts)
                    if detail:
                        assert detail['roles']==[lane] and detail['distinct_DATA_results']==1
        assert counts['DUE']==0
        total.update(counts)
        cases.append({'lane':lane,'packing_sign':sign,'fault_block':block,
                      'previous_certificate':old['status'],'new_certificate':new['status'],
                      'certificate_counts':new['counts'],'projections':projections,'executions':dict(counts)})
    return {'support_assignments_classified_once':65536,'blind_support_assignments':142,
            'critical_support_assignments':4,'cases':cases}


def physical_controls(total):
    cases=[]
    def check(name,trace,p,x,lane,block,new,role=None):
        counts=Counter();detail=event(trace,p,x,lane,block,new,counts)
        assert detail and detail['distinct_DATA_results']>=2, (name,detail)
        if role is not None:
            assert 60+role in detail['roles']
        result=reviewed.certify_trace(trace,p)
        assert result['status']=='NO_CERTIFICATE',(name,result)
        total.update(counts)
        cases.append({'name':name,'modulus':p,**detail,
                      'certificate_status':result['status'],
                      'basis':result['first_failures'][0]['basis']})
    for sign in (1,-1):
        for block in (0,1):
            trace=trace_fixture(0,sign,block,127)
            x=[0]*16;x[8*block:8*block+2]=[-43,47];x[8*(1-block)]=-128
            check(f'nearby_S127_sign{sign}_block{block}',trace,P,x,0,block,138,0)
        for position in (2,8):
            trace=inherited.make_trace({0:[14,85],2:[0]*position+[127]},
                                       {0:[137,0],2:[1,0] if position==2 else [0,1]},16)
            trace['signs'][0]=sign
            x=[0]*16;x[:2]=[124,-15];x[position]=127 if sign==1 else -128
            check(f'rival_only_sign{sign}_position{position}',trace,P,x,0,0,0,0)
    trace=inherited.make_trace({0:[14,85],1:[14,85]},{0:[137],1:[137]})
    check('two_DATA_competitor',trace,P,[39,-1]+[0]*6,0,0,0)
    trace=inherited.make_trace({0:[1]+[0]*7+[1]},{0:[0,1]},16)
    check('zero_intended_fault_scale_nonzero_remainder',trace,239,[1]+[0]*7+[-128]+[0]*7,0,0,239,0)
    # The ten one-event physical witnesses are attributed to the prior audit;
    # only the newly reviewed certificate is additionally evaluated here.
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
    for p,r,s,w,x,copies,block in specifications:
        trace=inherited.make_trace({i:w for i in range(copies)},
                                    {i:[s] for i in range(copies)},length=block,block=block)
        check(f'all_exact_CHECK{r}_p{p}',trace,p,x,0,0,0,r)
    return cases


def signed_role_checks():
    counts=Counter()
    for p in decoder.MODULI:
        ne=2 if p>256 else 3
        for target_sign,rival_sign in itertools.product((-1,1),repeat=2):
            signs=[1]*60;signs[0]=target_sign;signs[1]=rival_sign
            rows=[[i] for i in range(60)];checks=[[100+r] for r in range(4)]
            dm=[metadata(row) for row in rows];cm=[metadata(row) for row in checks]
            encoded=(rows,checks,signs,[],ne,dm,cm)
            for error in (-p*65536,p*65536):
                assert prior.competitor_row(encoded,0,error,'DATA1')==(rows[1],dm[1],-target_sign*rival_sign*error)
                counts['signed_DATA_shift_checks']+=1
                for r in range(ne):
                    assert prior.competitor_row(encoded,0,error,f'CHECK{r}')==(checks[r],cm[r],target_sign*error//256**r)
                    counts['signed_exact_CHECK_shift_checks']+=1
            for r in range(ne,4):
                try:
                    prior.competitor_row(encoded,0,p*65536,f'CHECK{r}')
                except AssertionError:
                    counts['modular_CHECK_role_rejections']+=1
                else:
                    raise AssertionError('modular CHECK treated as exact')
    for p in decoder.MODULI:
        trace=inherited.make_trace({}, {})
        encoded=inherited.encode(trace,p)
        slopes=encoded[3]
        assert all(math.gcd(a,p)==1 for a in slopes)
        assert all(math.gcd(a-b,p)==1 for i,a in enumerate(slopes) for b in slopes[i+1:])
        counts['modulus_unit_slope_and_difference_checks']+=1
    return dict(counts)


def primary_provenance_checks():
    """Check the reviewed saved primary evidence without rerunning its matrix."""
    path=ROOT/'scale_covalid_validation_results.json'
    result=json.loads(path.read_text())
    assert result['status']=='PASS' and result['source_main']==SOURCE_MAIN
    assert result['wrong_DATA']==result['actual_trace_runs']==0
    for name,digest in result['source_sha256'].items():
        source=ROOT/name
        if not source.exists():
            source=ROOT/'review'/name
        assert hashlib.sha256(source.read_bytes()).hexdigest()==digest,(name,'stale primary evidence')
    total=Counter(result['matrix']['total'])
    total.update(result['preserved_DUE_controls']['total'])
    assert dict(total)==result['executed_event_accounting']
    assert total['nonmasked_events']==total['existing_helper_calls']==31711
    assert total['independent_64_location_oracle_calls']==31708
    assert total['CORRECTED']==31700 and total['DUE']==11
    assert result['matrix']['synthetic_improvements']==8
    assert all(c['previous']=='NO_CERTIFICATE' and c['covalid']['status']=='CERTIFIED'
               for c in result['matrix']['cases'])
    assert [c['pair_trials_executed'] for c in
            result['limits_and_schema']['two_shared_certified_controls']]==[131072,131072]
    paths=(ROOT/'scale_covalid_certificate.md',ROOT/'scale_covalid_validation.py',path)
    return {'saved_primary_source_hashes_verified':len(result['source_sha256']),
            'saved_primary_event_accounting':dict(total),
            'primary_event_campaign_rerun':False,
            'reviewed_primary_artifact_sha256':{
                p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}


def markdown(result):
    counts=result['physical_event_executions']
    direct=result['fresh_covalidity_oracle']
    return f'''# Independent audit of bounded target/rival co-validity

**PASS. No soundness defect found in the reviewed implementation.** The new
offline certificate closes the S129 target/CHECK remainder gap for both signs,
another target lane and a nonzero fault-block start. The nearby S127 physical
DUE and all retained physical-CHECK ambiguities remain uncertified.

## Soundness and API boundaries

For every blind nonzero scale error, the inherited exact support enumeration
retains all legal assignments to the nonzero **unscaled** faulty weights.
The new code retains target/rival offsets as ordered pairs; it never recombines
values from different support assignments. Every other global coordinate is
either shared by both rows, target-only, rival-only or zero in both. Shared
coordinates use one common INT8 activation. The two remaining coordinate sets
are disjoint, so their individually reachable values can be combined. Exact
bitsets and the interval/GCD fallback include every actual remainder value.
Therefore an actual valid target and rival always produces a surviving query;
excluding every rival proves unique DATA under the existing physical decoder.

The target shift is the actual error e. Rival DATAj shifts by
−sign(j)·sign(i)·e; exact CHECKr shifts by sign(i)·e/256^r when integral.
Every other DATA and every exact CHECK role remains in the proof. A modular
CHECK cannot explain the nonzero exact syndrome. The inherited prefilters only
exclude candidates through previously sound necessary conditions.

The public entry point validates trace dimensions, packing, modulus, fault
class and nonnegative integer limits. Internal helpers assume validated rows,
matching metadata and complete support solutions. Refused support/shared/pair
calculations return NO_CERTIFICATE, never partial exclusion. Exact budget
boundaries pass, including 65,536 assignments for two shared coordinates.
Budget knobs limit the named enumeration counts; they are not total walltime
or memory bounds. A surviving co-validity projection is not a full DUE witness.

## Independent evidence

- Fresh Cartesian joint-contribution oracle: {direct['cartesian_activation_assignments']:,}
  activation assignments, {direct['exact_pair_comparisons']} exact comparisons,
  {direct['safe_fallback_comparisons']} fallback-safety comparisons. Includes
  support-pair anti-mixing, duplicate pairs, signs, nontrivial GCD, singleton
  zero rows, shared/target-only/rival-only coordinates and nonzero start.
- Strict-gap support classification is fresh: 65,536 pairs, 142 blind pairs,
  four critical pairs. Four lane/sign/block variants execute each critical
  pair at all 256 shared activations. Remaining blind magnitudes are excluded
  by the independent width/divisibility argument; the old large all-blind
  campaign is not repeated. Directed changed-byte controls cover both blocks.
- Independent all64 equation oracle and existing decoder each execute
  **{counts['independent_all64_oracle_calls']:,} nonmasked events =
  {counts['CORRECTED']:,} corrected + {counts['DUE']} deliberate DUE;
  wrong DATA0**. {counts['masked_or_unchanged_directed_events']} masked/unchanged
  directed cases are counted separately. These are executions, not unique
  event or real-model coverage. Nearby S127, same-block W0 rival remainder,
  untouched-block rival remainder, another DATA rival and intended S0 with a
  nonzero other-block target are retained. Ten prior directed witnesses
  exercise every exact CHECK role for all four supported moduli.
- Signed word-unit shifts, all exact CHECK roles, modular-CHECK rejection,
  per-slice/global support bounds, per-query/global pair bounds, shared-count
  refusal, invalid limits, packing failure and zero-budget trivial cases pass.

Encoding/metadata and the physical all64-site oracle are explicitly reused
from `scale_joint_independent_audit.py`; the new co-validity oracle is constructed
here independently and does not call the reviewed decomposition or bitset.
The ten exact-CHECK witnesses are also attributed to that prior audit. This
review does not represent those inherited components as freshly implemented.

The primary proof and focused validation source were also reviewed. All eight
saved primary source hashes and aggregate event counts were verified: 31,711
helper calls, 31,708 separate-oracle calls, 31,700 corrected and 11 deliberate
DUE. The primary matrix was not rerun. Separate hashes bind the reviewed proof,
primary validation source and primary results JSON.

Scope remains synthetic signed W8A8/UINT8 arithmetic, one DATA execution scale
for one entire block, trusted intended metadata/CHECK computation and no normal
or faulty overflow. Shared/control/CHECK-scale/persistent faults are excluded.
Actual W/S trace runs0; native scale semantics, physical BER and RTL/PPA remain
OPEN. Runtime decoder operations and PIM rounds/lanes/replay/retry are unchanged.

During audit construction, one negative-sign directed DUE fixture initially
used the positive-sign rival-only activation and decoded correctly instead of
being ambiguous. The expectation failed; choosing the independently verified
negative-sign endpoint corrected only that audit input. No reviewed source
change or co-validity assertion failure was involved. The counts above report
the final completed run, not discarded development attempts.

Reproduce from repository root:

```bash
python source_code/pim_sec60_scale_research/modular/review/scale_covalid_independent_audit.py
```

The script writes its own JSON and Markdown; do not redirect stdout over the
JSON. Source hashes in the JSON bind the actual reviewed implementation,
inherited helpers/oracle and this audit. Source main: `{SOURCE_MAIN}`.
'''


def main():
    total=Counter()
    result={'status':'PASS','source_main':SOURCE_MAIN,
            'fresh_covalidity_oracle':direct_covalidity_checks(),
            'resource_and_API_checks':resource_and_api_checks(),
            'strict_gap_checks':strict_gap_checks(total),
            'physical_DUE_controls':physical_controls(total),
            'signed_physical_role_checks':signed_role_checks(),
            'primary_evidence_checks':primary_provenance_checks(),
            'physical_event_executions':dict(total),'wrong_DATA':0,
            'actual_trace_runs':0,'additional_runtime_decoder_operations':0,
            'additional_PIM_MAC_rounds':0,
            'oracle_provenance':'reuse encode/metadata/physical_oracle from scale_joint_independent_audit.py; fresh Cartesian co-validity oracle here',
            'python':platform.python_version()}
    paths=(HERE,Path(reviewed.__file__),Path(prior.__file__),Path(coarse.__file__),
           Path(decoder.__file__),Path(inherited.__file__))
    result['source_sha256']={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    HERE.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    HERE.with_suffix('.md').write_text(markdown(result))
    print(json.dumps({'status':result['status'],'physical_event_executions':dict(total),
                      'fresh_covalidity_oracle':result['fresh_covalidity_oracle'],
                      'output_files':[str(HERE.with_suffix(ext)) for ext in ('.json','.md')]},indent=2))


if __name__=='__main__':
    main()
