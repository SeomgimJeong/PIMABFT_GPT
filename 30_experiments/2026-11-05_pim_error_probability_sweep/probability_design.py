#!/usr/bin/env python3
"""Deterministic exposure/unit calculations; no fault Monte Carlo or native run.

All proposed p values are sensitivity axes, not calibrated physical rates.
"""
from pathlib import Path
import json, math, hashlib, gzip, csv, argparse
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
DEFAULT_STUDY=ROOT.parent/'2026-11-04_pim_secded_study/study'
M=N=4096
B=8

def any_event(E,p):
    return -math.expm1(E*math.log1p(-p)) if 0<p<1 else float(p==1 and E>0)

def counts(g,limbs):
    C=(M+g-1)//g
    data_updates=C*g*N//B
    check_updates=C*sum(limbs)*N//B
    allocation=4*((g+3+3)//4)
    P=64//allocation
    waves=(C+P-1)//P
    return dict(g=g,check_limbs=limbs,groups=C,padded_DATA_rows=C*g,
      ideal_valid_DATA_updates=M*N//B,padded_DATA_updates=data_updates,
      CHECK_limb_updates=check_updates,total_active_updates=data_updates+check_updates,
      total_output_bit_injection_sites=32*(data_updates+check_updates),
      scalar_products=8*(data_updates+check_updates),
      allocated_lanes_per_group_MODEL=allocation,simultaneous_GROUPS_MODEL=P,waves_MODEL=waves,
      valid_W_storage_bits=M*N*8,padded_W_storage_bits=C*g*N*8,
      preencoded_R_storage_bits=C*sum(limbs)*N*8,
      actual_W_plus_preencoded_R_bits=(M+C*sum(limbs))*N*8,
      padded_W_plus_preencoded_R_bits=(C*g+C*sum(limbs))*N*8)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study-dir',type=Path,default=DEFAULT_STUDY,
      help='Frozen previous study directory; missing case archive skips saved-case audit, not analytical tables')
    args=parser.parse_args()
    variants={
      'g4_base128':counts(4,[2,2,2]),
      'g5_base128':counts(5,[2,2,2]),
      'g13_base128':counts(13,[2,2,2]),
      'g29_base128':counts(29,[2,3,3]),
      'g29_balanced_or_mixed':counts(29,[2,2,2]),
      'g61_base128':counts(61,[2,3,3]),
    }
    op_grid=[0.0,1e-12,1e-11,1e-10,1e-9,1e-8,1e-7,1e-6,1e-5,1e-4,1e-3]
    bit_grid=[0.0,1e-12,1e-11,1e-10,1e-9,1e-8,1e-7,1e-6]
    report=dict(schema='PIEC_PIM_probability_unit_exposure_v1',date='2026-11-05',
      execution='DETERMINISTIC_ARITHMETIC_AND_SAVED_CASE_AUDIT_ONLY',
      new_MC_cases=0,native_runs=0,physical_rate_calibration=False,
      reference_geometry='16banks*4outputlanes; issued active B8 update abstraction, not confirmed native throughput',
      dimensions=dict(M=M,N=N,B=B,ACC_bits=32),variants=variants,
      definitions=dict(p_update='independent injected fault event per active lane ACC update after8 scalarproducts; not checkpoint numeric corruption probability',
                       p_bit='independent flip probability per selected bit site per specified event interval',
                       rho_cell='initial faulty stored bit occupancy, persistent throughout one GEMV; not perread probability',
                       hard='condition on exactly one permanently faulty physical lane; separate population/time process'),
      proposed_main_axis='b_ACC independent per32ACCbit peractiveB8update',
      proposed_main_b_ACC_grid=bit_grid,
      proposed_b_ACC_stress_only=[1e-5,1e-4],
      alternative_p_update_grid=[0,1e-9,1e-8,1e-7,1e-6,1e-5],
      alternative_low_p_update_analytical_extension=[1e-12,1e-11,1e-10],
      alternative_stress_only_p_update=[1e-4,1e-3],
      notes=['PIM p_update and PuD p_MAJ are different primitive event units; do not equate numerically.',
             '32E counts only selected ACC output bits, not every internal multiplier/adder/register physical site.',
             'P(any injected event) is neither output corruption nor DUE/SDC probability.',
             'Tail rows count only when actually issued/stored; idle held lanes are excluded. Native command masks may change counts.'])
    per_op=[]
    per_bit=[]
    for name,v in variants.items():
        E=v['total_active_updates']
        for p in op_grid:
            per_op.append(dict(variant=name,p_update=p,expected_events=E*p,P_any_event=any_event(E,p),
              mean_GEMVs_per_any_event=(1/any_event(E,p) if p else None)))
        for b in bit_grid:
            q=any_event(32,b)
            per_bit.append(dict(variant=name,p_bit=b,p_update_any_bit=q,
              expected_bit_flips=32*E*b,P_any_bitflip=any_event(32*E,b)))
    report['per_update_sensitivity']=per_op
    report['per_bit_sensitivity']=per_bit
    cell_grid=[0,1e-12,1e-11,1e-10,1e-9,1e-8,1.4e-8,1e-7,1e-6,1e-5]
    report['proposed_cell_grid']=cell_grid
    report['cell_rate_interpretation']='static perbit occupancy snapshot;1.4e-8 reference point requires source/condition label;1e-7..1e-5 stress;not time rate'
    report['storage_occupancy_sensitivity']=[
        dict(variant=name,layout=layout,stored_bits=v[layout],rho_cell=r,
             expected_faulty_stored_bits=v[layout]*r,
             P_any_stored_bit_fault=any_event(v[layout],r))
        for name,v in variants.items()
        for layout in ['actual_W_plus_preencoded_R_bits','padded_W_plus_preencoded_R_bits']
        for r in cell_grid]

    # Hard owner is assumed to produce a nonzero materialized DATA error in
    # every checkpoint. This is a specified pessimistic event-overlap MODEL.
    overlaps=[]
    for name in ['g13_base128','g29_balanced_or_mixed','g61_base128']:
        v=variants[name];g=v['g'];jobs_other=g-1+sum(v['check_limbs'])
        for L in [128,256,512,1024,2048,4096]:
            Eother=jobs_other*L//B
            Eall=jobs_other*N//B*v['waves_MODEL']
            for p in [1e-9,1e-8,1e-7,1e-6,1e-5]:
                overlaps.append(dict(variant=name,L=L,p_update=p,
                  E_other_role_updates_per_hard_checkpoint=Eother,
                  P_other_role_event_per_hard_checkpoint=any_event(Eother,p),
                  E_other_updates_across_hard_GROUPS_MODEL=Eall,
                  P_any_other_role_event_whole_GEMV_MODEL=any_event(Eall,p)))
    report['permanent_plus_soft_event_overlap_MODEL']=overlaps

    # Reclassify existing finite numerical cases, never generate new W/x/faults.
    case_path=args.study_dir/'mapping/full_functional/cases.jsonl.gz'
    buckets=defaultdict(lambda:dict(cases=0,affected_snapshots=0,corrupted_snapshots=0,masked_snapshots=0))
    if case_path.exists():
        with gzip.open(case_path,'rt') as f:
            for line in f:
                c=json.loads(line)
                if c['g'] not in [13,29,61] or c['L']!=4096:continue
                key=(c['g'],c['fault_mode'],c['role_kind'])
                b=buckets[key];b['cases']+=1;b['affected_snapshots']+=c['affected_snapshots']
                b['corrupted_snapshots']+=c['counts']['CORRECTED']
                b['masked_snapshots']+=c['counts']['masked_affected_checkpoints']
    audit=[]
    for (g,mode,role),b in sorted(buckets.items()):
        assert b['affected_snapshots']==b['corrupted_snapshots']+b['masked_snapshots']
        audit.append(dict(g=g,fault_mode=mode,role_kind=role,**b,
          observed_conditional_checkpoint_corruption_fraction=b['corrupted_snapshots']/b['affected_snapshots']))
    report['saved_case_activation_audit']=dict(
      status='PASS_SAVED_CASE_ACCOUNTING' if case_path.exists() else 'SKIPPED_MISSING_OPTIONAL_CASE_ARCHIVE',
      source_relative_to_study='mapping/full_functional/cases.jsonl.gz',
      source_sha256=hashlib.sha256(case_path.read_bytes()).hexdigest() if case_path.exists() else None,
      unit='checkpoint numeric corruption conditional on already faulty active owner lane, synthetic fixture, L4096',
      non_claim='not perupdate transient probability, physical hardfault prevalence or independent statistical estimate',rows=audit)
    report['rare_event_sampling']=dict(
      preferred='condition on Fsoft=0,1,2,... uniformly sampled event site sets, evaluate actual decoder then weight by Binomial(E,p)',
      weights='w_f=C(E,f)*p^f*(1-p)^(E-f); omitted outcome contribution bounded by Pr(F>Fmax)',
      zero_failures_one_sided95_upper='1-0.05^(1/n)',
      zero_in_2000_upper=1-math.exp(math.log(.05)/2000),
      trials_to_bound_failure_probability_below_1e_9_with_zero=math.ceil(math.log(.05)/math.log1p(-1e-9)))
    # Independent dimension and equivalent-opportunity checks catch common
    # denominator errors (scalarproduct/update, bit/word and DATA/CHECK).
    assert M*N//B==2097152 and M*N*8==134217728
    assert variants['g13_base128']['total_active_updates']==3074048
    assert variants['g29_balanced_or_mixed']['total_active_updates']==2544640
    assert variants['g61_base128']['total_active_updates']==2402304
    checks=0
    for v in variants.values():
        assert v['scalar_products']==8*v['total_active_updates']
        assert v['total_output_bit_injection_sites']==32*v['total_active_updates']
        assert 0<=v['padded_DATA_rows']-M<v['g']
        assert v['actual_W_plus_preencoded_R_bits']==134217728+v['preencoded_R_storage_bits']
        for b in bit_grid:
            pword=any_event(32,b)
            assert math.isclose(any_event(32*v['total_active_updates'],b),any_event(v['total_active_updates'],pword),rel_tol=2e-13,abs_tol=2e-15)
            checks+=1
    assert any_event(1234567,0)==0 and any_event(1234567,1)==1
    report['deterministic_unit_checks']=dict(status='PASS',bitword_equivalence_cases=checks,dimension_controls=6)
    dest=ROOT/'probability_design.json';dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for name,rows in [('probability_update_sweep.csv',per_op),('probability_bit_sweep.csv',per_bit)]:
        with (ROOT/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps({'status':'PASS_DETERMINISTIC_CALCULATION','variant_count':len(variants),
       'new_MC_cases':0,'saved_activation_rows':len(audit),
       'audit_status':report['saved_case_activation_audit']['status'],
       'bitword_equivalence_cases':checks,'json':str(dest)},ensure_ascii=False))

if __name__=='__main__':main()
