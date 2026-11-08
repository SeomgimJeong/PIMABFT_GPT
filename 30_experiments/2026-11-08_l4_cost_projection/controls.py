"""Exact, deterministic toy controls required by EXP-20261108-01.
These models do not execute PuD producers, native code, MC, or fault draws.
"""
from collections import Counter
from fractions import Fraction
from itertools import product

K=((1,-1,-1,-1),(1,2,-2,1),(3,-2,1,2),(2,2,-3,-1))
def majority(a,b,c): return (a&b)|(a&c)|(b&c)
def encode(v): return (v,0,0,0)+tuple(row[0]*v for row in K)
def syn(x): return tuple(sum(K[a][i]*x[i] for i in range(4))-x[4+a] for a in range(4))
def interleavings(lengths, prefix=()):
    if not any(lengths):
        yield prefix
    for role,left in enumerate(lengths):
        if left:
            rest=list(lengths);rest[role]-=1
            yield from interleavings(tuple(rest),prefix+(role,))
def role_step(role,step,u,flip):
    if not step: return majority(*((0,0,1),(1,1,0),(0,1,0))[role])^flip
    return majority(*((u,u,0),(u,1,0),(u,0,0))[role])^flip

def run_roles(order,mask,semantic=True):
    steps=[0]*3;state=[[] for _ in range(3)]
    for pos,role in enumerate(order):
        step=steps[role];idx=2*role+step if semantic else pos
        value=role_step(role,step,state[role][-1] if step else 0,(mask>>idx)&1)
        state[role].append(value);steps[role]+=1
    return tuple(tuple(x) for x in state)

def service(latency,bank_exclusive,serial=False):
    issued=[0]*3;ready=[0]*3;time=0;rows=[]
    while sum(issued)<9:
        if serial:
            first=next(r for r in range(3) if issued[r]<3)
            time=max(time,ready[first],ready[first-1] if first else 0)
        candidates=[r for r in range(3) if issued[r]<3 and ready[r]<=time]
        if serial:
            first=next(r for r in range(3) if issued[r]<3)
            candidates=[r for r in candidates if r==first]
        if not candidates:
            time=min(ready[r] for r in range(3) if issued[r]<3);continue
        r=candidates[0];rows.append({'role':r,'op':issued[r],'issue_slot':time,'complete_slot':time+latency})
        issued[r]+=1;ready[r]=time+latency;time+=bank_exclusive
    return {'finish_slots':max(ready),'schedule':rows}

def run_controls():
    p=Fraction(17,10_000_000)
    four=[];pa=Fraction();pb=Fraction()
    for x1,x2 in product((0,1),repeat=2):
        a=x2;b=x1^x2;weight=(p if x1 else 1-p)*(p if x2 else 1-p)
        pa+=a*weight;pb+=b*weight
        four.append({'X1':x1,'X2':x2,'A':a,'B':b,'probability':str(weight)})
    assert pa==p and pb==2*p*(1-p)
    orders=list(interleavings((2,2,2)));assert len(orders)==90
    serial=(0,0,1,1,2,2);mismatch=0;counterexample=None
    reference_distribution=Counter((int(m).bit_count(),run_roles(serial,m)) for m in range(64))
    for order in orders:
        distribution=Counter()
        for mask in range(64):
            expected=run_roles(serial,mask);actual=run_roles(order,mask)
            mismatch+=actual!=expected
            g=run_roles(order,mask,False)
            distribution[(mask.bit_count(),g)]+=1
            if counterexample is None and g!=run_roles(serial,mask,False):
                counterexample={'mask':mask,'serial_order':serial,'alternative_order':order,'serial_state':run_roles(serial,mask,False),'alternative_state':g}
        assert distribution==reference_distribution
    assert mismatch==0 and counterexample is not None
    schedules={}
    for latency,occupancy in [(1,1),(3,1),(3,3)]:
        key=f'latency{latency}_exclusive_issue_occupancy{occupancy}'
        schedules[key]={'serial':service(latency,occupancy,True),'interleaved':service(latency,occupancy)}
    assert [x['serial']['finish_slots'] for x in schedules.values()]==[9,27,27]
    assert [x['interleaved']['finish_slots'] for x in schedules.values()]==[9,11,27]
    q=[];admitted=0;releases=0;peak=0;healthy=[]
    for t in range(21):
        old=len(q);q=[release for release in q if release>t];releases+=old-len(q)
        if t<19:q.append(t+2);admitted+=1
        peak=max(peak,len(q));healthy.append({'slot':t,'reserved_admitted':admitted,'ACK_safe_releases':releases,'Q':len(q)})
    assert peak==2
    delayed=[];reserved=0
    for t in range(18):
        accepted=reserved<16
        if accepted:reserved+=1
        computed=sum(admission+2<=t for admission in range(reserved))
        delayed.append({'offer':t+1,'slot':t,'admitted':accepted,'Q':reserved,'computations_completed':computed,'ACK_safe_releases':0})
    assert delayed[16]['admitted'] is False and reserved==16
    assert delayed[17]['computations_completed']==16
    e1,e10,e11,e20,e30,e31=map(encode,(1,10,11,20,30,31))
    assert not any(syn(e1)) and not any(syn(e10)) and not any(syn(e31))
    unsafe_parent=tuple(a+b for a,b in zip(e11,e20));assert unsafe_parent==e31 and unsafe_parent!=e30
    # Execute the deliberately broken admission/service rule until quiescent.
    broken_admitted=0;broken_released=0;broken_service=0;broken_trace=[]
    while True:
        before=(broken_admitted,broken_released,broken_service)
        if broken_admitted<17 and broken_admitted-broken_released<16:broken_admitted+=1
        if broken_admitted==17:
            broken_service+=1;broken_released+=1
        broken_trace.append({'admitted':broken_admitted,'ACK_safe_releases':broken_released,'head_service_calls':broken_service})
        if before==(broken_admitted,broken_released,broken_service):break
    assert broken_admitted==16 and broken_released==broken_service==0
    wait_graph={'admit_offer17':'free_Q_credit','free_Q_credit':'head_ACK','head_ACK':'head_repair_service','head_repair_service':'all17_offers_admitted','all17_offers_admitted':'admit_offer17'}
    chain=['admit_offer17','free_Q_credit','head_ACK','head_repair_service','all17_offers_admitted','admit_offer17']
    assert all(wait_graph[a]==b for a,b in zip(chain,chain[1:]))
    old_patch_squared=Fraction(sum((a-b)**2 for a,b in zip(e1,e10)),sum(a*a for a in e10))
    assert old_patch_squared==Fraction(81,100)
    result={
      'status':'PASS_EXACT_DETERMINISTIC_MODELS',
      'new_trials':0,'new_fault_draws':0,'native_execution':False,
      'fault_law_discriminator':{'two_MAJ_each':True,'healthy_copies_each':2,'copy_equalization':'Two healthy copies in both schedules; A copies unused scratch; B copies y to fresh second-MAJ inputs. Constants and sources healthy.','enumeration':four,'p':str(p),'A_error_probability':str(pa),'B_error_probability':str(pb),'A_decimal':'0.0000017','B_decimal':'0.00000339999422','scope':'Logical MAJ model only; no multiplier/DEC-failure inference.'},
      'commutation':{'within_role_orders':90,'semantic_flip_masks':64,'paired_comparisons':5760,'full_raw_role_state_mismatches':mismatch,'programs':['MAJ(0,0,1); MAJ(u,u,0)','MAJ(1,1,0); MAJ(u,1,0)','MAJ(0,1,0); MAJ(u,0,0)'],'semantic_ID':'(role,within_role_step)','global_position_paired_counterexample':counterexample,'all90_IID_marginal_distributions_equal_by_Hamming_weight':True,'boundary':'A fixed global-position mask changes a paired path; with IID equal p, permuting independent masks preserves the marginal.'},
      'service_discriminator':{'unit':'dimensionless slots','schedules':schedules,'native_prediction':False},
      'Q_ACK':{'formula':'reserved/admitted minus ACK-safe releases; computation completion does not release credit','healthy_release2_peak':peak,'healthy_trace':healthy,'delayed_head_ACK_slot':100,'delayed_trace':delayed,'by_slot17_completed_computations':16,'by_slot17_safe_releases':0,'offer17_at_slot16_stalls':True,'scope':'Normalized deterministic admission envelope, not native arrivals.'},
      'negative_protocol_mutations':{
        'wave17_Q16_wait_all_before_head_service':{'capacity':16,'offers':17,'admitted':broken_admitted,'released':broken_released,'head_service_calls':broken_service,'executed_until_no_progress':broken_trace,'circular_wait_edges':wait_graph,'cycle':chain,'deadlock':True},
        'premature_row_reuse_delayed_patch':{'old_corrected':e1,'new_owner_expected':e10,'late_old_patch_visible':e1,'visible_syndrome':syn(e1),'relative_error_exact':str(Fraction(9,10)),'relative_squared_L2_exact':str(old_patch_squared),'violated':'allocation/value-epoch ownership and old-last-consumer pinning'},
        'child_version_reuse':{'expected_child':e10,'reused_child':e11,'other_child':e20,'expected_parent':e30,'visible_parent':unsafe_parent,'visible_syndrome':syn(unsafe_parent),'wrong':True,'violated':'parent must consume the original committed child version exactly once'},
        'classification':'All negative mutations intentionally violate the healthy control/lifetime contract; neither random control faults nor observed implementation bugs.'},
      'ownership_ACK_contract':{'raw_on_DUE':'whole original raw DATA+CHECK; no partial corrected tuple','publication':'all matching group/interval/epoch role contexts complete, exact DEC+fit then full visible feedback/ACK; parent permission only after cohort ACK','transport_vs_commit':'transport completion alone does not commit a numeric tuple','neighbor_RMW':'preserve unselected CHECK fields/columns','exact_once':'one committed child version per parent contribution','progress':'head service cannot wait for tuple17/full batch; finite context/buffer ownership must release independently'},
      'theorem':'Independent-node semantic rescheduling preserves numeric results including wrong acceptance only if each per-role primitive/fault graph, immutable source, child versions, mutable-state ownership, complete exact-once publication and progress are retained. Waiting adds no logical MAJ faults. This is neither a timing nor liveness theorem.'
    }
    return result
