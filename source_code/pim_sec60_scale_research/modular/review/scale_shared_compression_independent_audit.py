#!/usr/bin/env python3
"""Independent bounded audit of paired affine-line shared compression.

Fresh finite masks and paired reachability oracles do not call the reviewed
decomposition. The old audit's explicit Cartesian oracle and physical 64-role
oracle are reused with attribution; old campaigns and historical files remain
untouched. Synthetic finite execution counts are not model coverage or BER.
"""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import platform
import random
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
import scale_shared_compression_certificate as reviewed
import scale_covalid_certificate as enumeration
import scale_remainder_gap as gap
import scale_byte_certificate as decoder
import scale_joint_independent_audit as physical
import scale_covalid_independent_audit as old_audit

DOMAIN = range(-128, 128)
P = 63157
metadata, permitted = physical.metadata, physical.permitted


def budget(**changes):
    result = {**reviewed.DEFAULT_LIMITS, **changes}
    for name in ('slice_trials', 'offset_transitions', 'lines', 'mask_terms'):
        result['remaining_'+name] = result['max_'+name]
    return result


def fixture(sign=1, fault_block=0):
    trace = gap.fixture(sign)
    trace['weights'] = [r+[0]*8 for r in trace['weights']]
    trace['scales'] = [s+[0] for s in trace['scales']]
    trace['weights'][0][16] = 1
    trace['scales'][0][2] = 1
    if fault_block:
        for row in trace['weights']:
            row[:8],row[8:16] = row[8:16],row[:8]
        for row in trace['scales']:
            row[0],row[1] = row[1],row[0]
    return trace


def finite_mask_checks():
    rng = random.Random(830216)
    count = 0
    for _ in range(12000):
        lo = rng.randint(-30, 5); hi = lo+rng.randint(0, 55)
        lower = rng.randint(-500, 100); upper = lower+rng.randint(0, 700)
        d = rng.randint(-15, 15); modulus = rng.choice((0,1,2,3,4,5,6,7,12,19,31,101))
        residue = rng.randint(-150,150)
        expected = sum(1 << (t-lo) for t in range(lo,hi+1)
                       if lower <= d*t <= upper and
                       (not modulus or (d*t-residue) % modulus == 0))
        actual = reviewed._bounded_linear_mask(lo,hi,d,lower,upper,modulus,residue)
        assert actual == expected, (lo,hi,d,lower,upper,modulus,residue,actual,expected)
        count += 1
    return {'independent_integer_mask_comparisons':count,'seed':830216}


def shared_set_checks():
    cases = [(),((129,-127),),((129,-127),(1,1)),
             ((-129,127),(1,1)),((6,-10),(-9,15)),
             ((-6,-10),(9,15)),((2,6),(4,12),(-6,-18)),
             ((2,6),(4,12),(1,-1)),((3,-5),(-3,5),(6,-10),(1,1))]
    summary=[]
    for pairs in cases:
        # Independent sequential finite Minkowski sums in the actual pair
        # coordinates, with no primitive direction or binary-digit updates.
        exact={(0,0)}; transitions=0
        for a,b in pairs:
            transitions += len(exact)*256
            exact={(u+a*x,v+b*x) for u,v in exact for x in DOMAIN}
        counts=Counter(); model=reviewed.shared_lines(pairs,budget(),counts)
        assert model is not None
        d,reach,offsets=model
        scalars=[t for t in range(reach[0],reach[1]+1)
                 if (reach[2] >> (t-reach[0])) & 1]
        expanded={(u+d[0]*t,v+d[1]*t) for u,v in offsets for t in scalars}
        assert expanded == exact, pairs
        for ordering in (tuple(reversed(pairs)),tuple(sorted(pairs))):
            assert reviewed.shared_lines(ordering,budget(),Counter()) == model
        summary.append({'pairs':pairs,'independent_Minkowski_terms':transitions,
                        'exact_joint_points':len(exact),'line_count':len(offsets),
                        'reachable_scalar_values':len(scalars)})
    return summary


def direct_query_checks():
    counts=Counter()
    support=((0,1),((-43,47),(83,-80)))
    specifications=[
        ((129,1,127,126),(-127,1,127,126),2,support),
        ((-129,1,127,126),(127,-1,-127,-126),2,support),
        ((6,0,3,-2),(0,10,-5,7),2,support),
        ((6,-10,3,-2),(0,0,-5,7),2,support),
        ((6,0,3,-2),(-10,14,-5,7),2,support),
        ((0,0,0,0),(0,14,3,-2),2,support),
        ((1,0),(0,1),0,((0,1),((-128,127),(127,-128)))),
        ((1,0),(0,1),0,((0,1),((-128,127),(127,-128),(-128,127)))),
        ((2,0),(0,-3),0,((),((),))),
        ((0,0),(0,0),0,((),((),))),
        ((1,2),(-3,4),0,((0,1),())),
    ]
    shifts=((0,0),(1,-1),(-1,1),(255,255),(-255,-255),
            (63157,63157),(-63157,-63157),(63157,-63157),
            (-63157,63157),(65536,256),(-65536,-256))
    for target,rival,start,solutions in specifications:
        points=old_audit.joint_points(target,rival,start,solutions,counts)
        tm,rm=metadata(target),metadata(rival)
        for ts,rs in shifts:
            expected=any(permitted(a+ts,tm) and permitted(b+rs,rm) for a,b in points)
            for controls in ({},{'max_private_values':0},{'max_remainder_span':0}):
                local=Counter()
                actual=reviewed.compressed_rows_possible(target,tm,ts,rival,rm,rs,
                                                         start,solutions,budget(**controls),local)
                assert actual is not None
                if not controls:
                    assert actual == expected,(target,rival,ts,rs,actual,expected)
                    counts['exact_pair_comparisons']+=1
                else:
                    assert not expected or actual,(target,rival,ts,rs,controls)
                    counts['safe_superset_comparisons']+=1
                counts['private_superset_models']+=local['private_range_gcd_supersets']
    return dict(counts)


def resource_checks():
    trace=fixture()
    exact={'max_trials_per_slice':256,'max_slice_trials':512,'max_line_span':255,
           'max_offset_states':256,'max_offset_transitions_per_query':255,
           'max_offset_transitions':510,'max_lines_per_query':256,'max_lines':512,
           'max_mask_terms_per_query':512,'max_mask_terms':1024}
    r=reviewed.certify_trace(trace,**exact)
    assert r['status']=='CERTIFIED'
    failures=[]
    for key,value in exact.items():
        limits={**exact,key:value-1}
        result=reviewed.certify_trace(trace,**limits)
        assert result['status']=='NO_CERTIFICATE',(key,result)
        assert 'resource_limit' in result['first_failures'][0]['basis']
        assert not result['first_failures'][0]['witness']['is_full_DUE_witness']
        failures.append({'limit':key,'value':value-1,'basis':result['first_failures'][0]['basis']})
    for controls in ({'max_private_values':0},{'max_remainder_span':0},
                     {'max_private_values':0,'max_remainder_span':0}):
        assert reviewed.certify_trace(trace,**controls)['status']=='CERTIFIED'
    invalid=[{'unknown':1}]
    for key in reviewed.DEFAULT_LIMITS:
        invalid.extend({key:value} for value in (-1,True,1.5,None))
    for controls in invalid:
        try: reviewed.certify_trace(trace,**controls)
        except ValueError: pass
        else: raise AssertionError(('invalid limit accepted',controls))
    dense=fixture();dense['weights'][0][9]=1
    # Denser inputs can genuinely survive. More resource is not itself proof.
    assert reviewed.certify_trace(dense)['status']=='NO_CERTIFICATE'
    assert reviewed.certify_trace(dense)['first_failures'][0]['basis']=='compressed_unresolved'
    zero=physical.make_trace({}, {})
    assert reviewed.certify_trace(zero,**{k:0 for k in reviewed.DEFAULT_LIMITS})['status']=='CERTIFIED'
    bad=physical.make_trace({i:[127] for i in range(60)},
                            {i:[255] for i in range(60)},signs=[1]*60)
    assert reviewed.certify_trace(bad)['reason']=='exact_CHECK_packing'
    return {'simultaneous_exact_limits':exact,'strict_limit_refusals':failures,
            'invalid_limit_cases_rejected':len(invalid),'denser_unresolved_preserved':True,
            'zero_budget_trivial_trace_certified':True,'bad_packing_refused':True}


def physical_checks(total):
    results=[]
    critical=[(a,b) for a,b in itertools.product(DOMAIN,repeat=2)
              if abs(127*a+126*b)==461]
    assert len(critical)==4
    for sign,block in itertools.product((1,-1),(0,1)):
        trace=fixture(sign,block); result=reviewed.certify_trace(trace)
        assert result['status']=='CERTIFIED'
        assert result['counts']['line_trials_reserved']==result['counts']['line_trials_executed']==512
        assert result['counts']['offset_transitions_executed']==510
        assert result['additional_runtime_decoder_operations']==result['additional_PIM_MAC_rounds']==0
        old=enumeration.certify_trace(trace)
        assert old['status']=='NO_CERTIFICATE'
        assert old['first_failures'][0]['basis']=='covalid_resource_limit'
        # Old raised-limit enumeration is executed only for the required two
        # sign controls, not again for the block-permuted duplicates.
        enumerated=None
        if block==0:
            enumerated=enumeration.certify_trace(trace,max_shared_coordinates=2,max_pair_trials=131072)
            assert enumerated['status']=='CERTIFIED'
            assert enumerated['counts']['pair_trials_executed']==131072
        count=Counter()
        for a,b in critical:
            for z,w in itertools.product((-128,0,127),repeat=2):
                x=[0]*24;x[8*block:8*block+2]=[a,b];x[8*(1-block)]=z;x[16]=w
                event=old_audit.event(trace,P,x,0,block,138,count)
                assert event['roles']==[0] and event['distinct_DATA_results']==1
        total.update(count)
        results.append({'kind':'resource_control','sign':sign,'fault_block':block,
                        'status':result['status'],'certificate_counts':result['counts'],
                        'old_default_status':old['status'],
                        'old_raised_limit_trials':None if enumerated is None else 131072,
                        'physical_execution_counts':dict(count)})
    def due(name,trace,p,x,block=0,role=0):
        count=Counter(); event=old_audit.event(trace,p,x,0,block,0 if name.startswith('all_CHECK') else 138,count)
        assert event['distinct_DATA_results']>1 and 60+role in event['roles'],(name,event)
        r=reviewed.certify_trace(trace,p)
        assert r['status']=='NO_CERTIFICATE',(name,r)
        total.update(count)
        results.append({'kind':name,'status':r['status'],'basis':r['first_failures'][0]['basis'],
                        'modulus':p,**event,'physical_execution_counts':dict(count)})
    for sign in (1,-1):
        trace=gap.fixture(sign,127)
        due('nearby_S127',trace,P,[-43,47]+[0]*6+[-128]+[0]*7)
        for position in (2,9,16):
            trace=gap.fixture(sign)
            trace['weights']=[row+[0]*8 for row in trace['weights']]
            trace['scales']=[row+[0] for row in trace['scales']]
            trace['weights'][1][position]=127;trace['scales'][1][position//8]=1
            x=[-83,80]+[0]*22;x[8]=115;x[position]=-128 if sign==1 else 127
            due('private_W127_position'+str(position),trace,P,x)
    # Exactly ten prior directed physical-CHECK witnesses, reused explicitly.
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
    for p,role,s,w,x,copies,block in specifications:
        trace=physical.make_trace({i:w for i in range(copies)},
                                  {i:[s] for i in range(copies)},length=block,block=block)
        due('all_CHECK'+str(role),trace,p,x,role=role)
    return results


def primary_provenance_checks():
    path=ROOT/'scale_shared_compression_validation_results.json'
    result=json.loads(path.read_text())
    assert result['status']=='PASS' and result['wrong_DATA']==result['actual_trace_runs']==0
    for name,digest in result['source_sha256'].items():
        source=ROOT/name
        if not source.exists():source=ROOT/'review'/name
        assert hashlib.sha256(source.read_bytes()).hexdigest()==digest,(name,'stale primary evidence')
    total=Counter(result['matrix']['total']);total.update(result['preserved_controls']['total'])
    assert dict(total)==result['executed_event_accounting']
    assert total['nonmasked_events']==total['existing_helper_calls']==total['independent_64_location_oracle_calls']==28682
    assert total['CORRECTED']==28674 and total['DUE']==8 and total['masked_or_unchanged']==86
    assert total['blind_nonzero']==6764
    assert result['matrix']['synthetic_improvements']==12
    assert all(c['certificate']['status']=='CERTIFIED' and c['old_default']=='NO_CERTIFICATE'
               for c in result['matrix']['cases'])
    largest=[c for c in result['matrix']['cases'] if c['additional_S1_coordinates']==16]
    assert len(largest)==2
    for case in largest:
        certificate=case['certificate']
        assert certificate['L']==144 and certificate['counts']['shared_coordinates_seen']==34
        assert certificate['counts']['line_trials_executed']==512
        assert certificate['counts']['offset_transitions_executed']==510
        assert certificate['counts']['line_bitset_span_sum']==8162
    paths=(ROOT/'scale_shared_compression_certificate.md',ROOT/'scale_shared_compression_validation.py',path)
    return {'saved_primary_source_hashes_verified':len(result['source_sha256']),
            'saved_primary_event_accounting':dict(total),'primary_matrix_rerun':False,
            'reviewed_primary_artifact_sha256':{
                p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}


def main():
    total=Counter()
    result={'status':'PASS','finite_masks':finite_mask_checks(),
            'exact_shared_sets':shared_set_checks(),'direct_queries':direct_query_checks(),
            'resources_and_API':resource_checks(),'physical_controls':physical_checks(total),
            'primary_evidence':primary_provenance_checks(),
            'physical_event_executions':dict(total),'wrong_DATA':0,'actual_trace_runs':0,
            'additional_runtime_decoder_operations':0,'additional_PIM_MAC_rounds':0,
            'oracle_provenance':'fresh integer-mask and paired Minkowski-sum oracles; Cartesian joint_points/event reused from scale_covalid_independent_audit.py, physical encoding/all64 oracle reused from scale_joint_independent_audit.py',
            'python':platform.python_version()}
    paths=(HERE,Path(reviewed.__file__),Path(enumeration.__file__),Path(old_audit.__file__),
           Path(physical.__file__),Path(decoder.__file__),Path(reviewed.previous.__file__),
           Path(reviewed.coarse.__file__),Path(gap.__file__))
    result['source_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    HERE.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    report=f'''# Independent audit of exact shared-remainder compression

**PASS. No soundness defect found in the reviewed implementation.**

The affine-line union preserves the exact two-dimensional shared contribution
set. Each line retains one common scalar activation sum; both row masks are
intersected with the same exact reachable bitset. Support offsets remain ordered
pairs. Signed primitive directions, GCD reduction and INT8 endpoint asymmetry
are handled correctly. Every private coordinate is included in an exact set or
a declared range/GCD superset. Empty shared support yields the singleton pair
(0,0), and a resource refusal never supplies an exclusion.

Fresh evidence includes {result['finite_masks']['independent_integer_mask_comparisons']:,}
independent finite integer-mask comparisons, {len(result['exact_shared_sets'])} exact
paired-set reconstructions (including mixed signs, rank one, rank two and repeated
directions), {result['direct_queries']['exact_pair_comparisons']} exact co-validity
comparisons and {result['direct_queries']['safe_superset_comparisons']} safe-superset
comparisons. The ten tested hard budgets pass at their simultaneous exact
thresholds and refuse one unit below; invalid limits and failed packing also
fail closed.

The required S129/L24 control certifies for both packing signs with **512 line
intersections and 510 paired-offset DP transitions per sign**, compared with the
old raised-limit **131,072 complete assignment-pair trials**. The old defaults
refuse. Two nonzero fault-block permutations also certify. These counts describe
different units of work; they do not claim a measured speedup or total resource
bound. Exact bitset construction, private models, masks, sorting and prefilters
retain their own costs. A denser co-valid input remains NO_CERTIFICATE.

Physical execution evidence is **{total['independent_all64_oracle_calls']} nonmasked
events = {total['CORRECTED']} corrected + {total['DUE']} deliberate DUE**, with zero
wrong DATA. Both signs, nonzero fault-block start, same-block and untouched-block
private W127 DUEs, nearby S127 DUEs, and all exact CHECK roles across all four
supported moduli are retained. The all64 oracle, encoding and ten directed CHECK
witnesses are explicitly reused from the prior audits; they are not claimed as
new independent implementations. The two old raised-limit controls are freshly
executed, but old large campaigns are not rerun.

The primary proof and validation source were reviewed, and all nine saved
primary source hashes and aggregate event counts were verified: 28,682 nonmasked
events, 28,674 corrected, eight deliberate DUE, 86 masked/unchanged and 6,764
blind events. The 12 saved fixture certificates include both signs of the
L144/17-shared-coordinate case. That primary matrix was not rerun. Separate
hashes bind its reviewed proof, validation source and results JSON.

During audit setup, the third-block private-W127 case initially inherited the
compression control's nonzero DATA0 coefficient at that column. Its decoder
and certificate checks passed, but the column was shared rather than private.
The fixture was corrected to a target-zero column and this audit was rerun.
This was a test-setup correction only; no reviewed implementation or mathematical
assertion changed. Counts here report the final completed run.

Scope remains one DATA execution scale for one whole block under synthetic
W8/A8/UINT8 exact integer semantics, trusted intended metadata and CHECK
computation. Actual W/S trace runs0; native scale semantics, RTL/PPA and physical
BER remain OPEN. Runtime decoder/PIM work and historical artifacts are unchanged.
A surviving projection or resource refusal is not a full DUE witness.

Reproduce with `python source_code/pim_sec60_scale_research/modular/review/scale_shared_compression_independent_audit.py`.
The adjacent JSON records exact counts and source hashes. It is written by this
script; do not redirect stdout over it.
'''
    HERE.with_suffix('.md').write_text(report)
    print(json.dumps({'status':'PASS','physical_event_executions':dict(total),
                      'direct_queries':result['direct_queries'],
                      'output_files':[str(HERE.with_suffix(x)) for x in ('.json','.md')]},indent=2))


if __name__=='__main__':main()
