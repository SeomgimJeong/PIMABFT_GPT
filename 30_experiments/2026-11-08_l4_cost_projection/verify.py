"""Independent checks of serialized output. No producer/native imports."""
import gzip,hashlib,itertools,json,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

def load(p):return json.loads(p.read_text())
def records(p):
    with gzip.open(p,'rt') as f:return [json.loads(line) for line in f]
def run(path):
    c=load(path/'exact_commutation_and_protocol_controls.json')
    patterns=sorted(set(itertools.permutations([0,0,1,1,2,2])))
    assert len(patterns)==90
    def evaluate(order,mask,semantic):
        states=[[] for _ in range(3)]
        for pos,role in enumerate(order):
            step=len(states[role]);u=states[role][0] if step else 0
            terms=([0,0,1],[1,1,0],[0,1,0])[role] if step==0 else ([u,u,0],[u,1,0],[u,0,0])[role]
            clean=int(sum(terms)>=2);states[role].append(clean^((mask>>(2*role+step if semantic else pos))&1))
        return tuple(map(tuple,states))
    serial=(0,0,1,1,2,2);comparisons=0
    expected=Counter((i.bit_count(),evaluate(serial,i,True)) for i in range(64))
    for order in patterns:
        distribution=Counter()
        for mask in range(64):
            assert evaluate(order,mask,True)==evaluate(serial,mask,True)
            distribution[(mask.bit_count(),evaluate(order,mask,False))]+=1;comparisons+=1
        assert distribution==expected
    assert comparisons==c['commutation']['paired_comparisons']==5760
    p=Fraction(17,10_000_000);a=Fraction();b=Fraction()
    for r in c['fault_law_discriminator']['enumeration']:
        i,j=r['X1'],r['X2'];w=p**(i+j)*(1-p)**(2-i-j)
        assert Fraction(r['probability'])==w and r['A']==j and r['B']==(i^j)
        a+=r['A']*w;b+=r['B']*w
    assert a==p and b==2*p*(1-p)
    for name,variant in c['service_discriminator']['schedules'].items():
        latency=int(name.split('_')[0][7:]);occupancy=int(name.rsplit('occupancy',1)[1])
        for kind,fixture in variant.items():
            prev_by_role={};prev_issue=None
            for op in fixture['schedule']:
                assert op['complete_slot']==op['issue_slot']+latency
                if prev_issue is not None:assert op['issue_slot']>=prev_issue+occupancy
                prev_issue=op['issue_slot']
                if op['role'] in prev_by_role:assert op['issue_slot']>=prev_by_role[op['role']]['complete_slot']
                prev_by_role[op['role']]=op
            assert fixture['finish_slots']==max(x['complete_slot'] for x in fixture['schedule'])
        if latency==3 and occupancy==1:assert variant['serial']['finish_slots']==27 and variant['interleaved']['finish_slots']==11
    q=c['Q_ACK'];assert max(x['Q'] for x in q['healthy_trace'])==2
    for x in q['healthy_trace']:assert x['Q']==x['reserved_admitted']-x['ACK_safe_releases']
    assert q['delayed_trace'][16]['admitted'] is False and q['delayed_trace'][17]['computations_completed']==16
    neg=c['negative_protocol_mutations'];broken=neg['wave17_Q16_wait_all_before_head_service'];assert broken['executed_until_no_progress'][-1]==broken['executed_until_no_progress'][-2]
    assert all(broken['circular_wait_edges'][a]==b for a,b in zip(broken['cycle'],broken['cycle'][1:]))
    matrix=((1,-1,-1,-1),(1,2,-2,1),(3,-2,1,2),(2,2,-3,-1))
    def syndrome(v):return [sum(a*b for a,b in zip(row,v[:4]))-v[4+j] for j,row in enumerate(matrix)]
    patch=neg['premature_row_reuse_delayed_patch'];old=patch['late_old_patch_visible'];new=patch['new_owner_expected']
    assert syndrome(old)==[0]*4 and Fraction(sum((a-b)**2 for a,b in zip(old,new)),sum(a*a for a in new))==Fraction(81,100)
    child=neg['child_version_reuse'];assert child['visible_parent']!=child['expected_parent'] and syndrome(child['visible_parent'])==[0]*4
    data=records(path/'command_address_dependency_projection.jsonl.gz');templates={x['template_id']:x for x in data if x['record_type']=='kernel_template'};commands=[x for x in data if x['record_type']=='projected_command']
    byid={x['id']:x for x in commands};seen=set();count=Counter()
    for x in commands:
        assert x['id'] not in seen
        assert all(dep in seen for dep in x['ready_after_semantic_or_cohort'])
        for p in x['ready_after_semantic_or_cohort']:assert x['id'] in byid[p]['last_use_consumers']
        seen.add(x['id']);assert x['start_tick'] is None and x['finish_tick'] is None
        if 'template_id' in x:
            t=templates[x['template_id']];assert (x['a_bits'],x['b_bits'],x['out_bits'])==(t['a_bits'],t['b_bits'],t['out_bits'])
            assert list(range(len(t['native_primitives'])))==[p['primitive_order'] for p in t['native_primitives']]
            actual=Counter(p['op'] for p in t['native_primitives']);assert actual==t['native_counts'];count.update(actual)
            assert x['out_bits']>=max(x['a_bits'],x['b_bits'])
            if x['kind']=='MUL':assert x['out_bits']==x['a_bits']+x['b_bits']
            for m,interval in x['global_term_interval_by_MAT'].items():
                mat=int(m)
                if x['kind']=='MUL':assert interval==[128*(mat%2),128*(mat%2)+128]
                elif x['term_interval'][1]<=128 and x['mat_mask']&0x5555:
                    assert interval==[v+128*(mat%2) for v in x['term_interval']]
                else:assert interval==x['term_interval']
    coverage=load(path/'projection_window_and_coverage.json');assert len(commands)==coverage['projected_commands']==787
    assert count==coverage['expanded_native_demand_in_window']
    members=records(path/'projected_capture_members.jsonl.gz');assert len(members)==508
    unique=set();widths=[8,8,8,8,10,11,11,11]
    waves=Counter()
    for o in members:
        assert (o['id'],o['epoch']) not in unique;unique.add((o['id'],o['epoch']));waves[o['epoch']]+=1
        for role,f in enumerate(o['fields']):
            assert f['actual_signed_width']==widths[role]+8+(o['terms']-1).bit_length()
            assert f['field_offset_bits']==role*40
        assert o['ACK_command'] in byid
    assert list(waves.values())==[256,128,64,32,16,8,4]
    # Recompute first adjacent-pair physical-relative read-union independently.
    pair=members[:2];addresses=[]
    for o in pair:
        addresses.append({(f['row']+plane)*8192+f['MAT']*64+(f['column']//8//64)*64 for f in o['fields'] for plane in range(f['actual_signed_width'])})
    assert sum(map(len,addresses))==202 and len(addresses[0]|addresses[1])==119
    formulas=load(path/'lowerer_aggregate_formula_reconciliation.json');assert all(x['PASS'] for x in formulas['modes'])
    return {'status':'PASS_INDEPENDENT_SERIALIZED_ARTIFACT_CHECK','method':'independent bit-program evaluator, Hamming-weight distributions, exact rational discriminator/norm/syndromes, service resource/dependency checks, serialized command/template/DAG/width/ACK and capture address union checks; no producer/native execution','commutation_comparisons':comparisons,'commands':len(commands),'templates':len(templates),'members':len(members),'first_pair_read_counts':[202,119],'scope':'STATIC deterministic controls and serialized audit consistency; no claim of measured physical mapping, implementation correctness, native timing or faulted population rate'}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),indent=2))
