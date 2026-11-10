"""Mixed fault ledgers, DUE-conditioned diagnostics, paired reference/L results."""
from collections import defaultdict,Counter
import csv
import gzip
import json
import math
from pathlib import Path
from campaign import load,sha,atomic
from report import clopper_pearson


def write(path,rows):
    assert rows
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def paired_stats(values):
    n=len(values);total=math.fsum(values);sq=math.fsum(x*x for x in values)
    return total/n,math.sqrt(max(0,sq-total*total/n)/(n*(n-1))) if n>1 else None


def generate(root):
    root=Path(root);out=root/'report';groups=defaultdict(lambda:dict(n=0,counts=Counter(),sums=defaultdict(list),squares=defaultdict(list)))
    levels={};base_bindings={}
    for j in load(root/'jobs.json')['jobs']:
        directory=root/j['directory'];e=load(root/j['status_file']);a=load(directory/'saved_vector_audit.json')
        assert e['status']=='DONE' and sha(directory/'saved_vector_audit.json')==e['audit_sha256']
        assert sha(root/j['trial_file'])==e['trial_file_sha256']==a['trial_file_sha256']
        assert sha(directory/'paired_reference_metrics.jsonl.gz')==a['paired_reference_metrics_sha256']
        assert a['common_MAJ_identity_trials']==j['count']
        g=groups[(j['fixture_key'],j['L'])];g['n']+=j['count'];g['counts'].update(a['extra_counts'])
        for name,x in a['paired_delta_sums'].items():g['sums'][name].append(x)
        for name,x in a['paired_delta_squares'].items():g['squares'][name].append(x)
        with gzip.open(directory/'trials.jsonl.gz','rt') as f:
            for line in f:
                r=json.loads(line);key=(j['fixture_key'],r['trial_id']);m=r['mixed_faults']
                binding=(tuple(m['W_sites']),tuple(m['seeds']),r['seeds']['data'],r['seeds']['check'])
                if key in base_bindings:assert base_bindings[key]==binding,'L shared initial W/seed mismatch'
                else:base_bindings[key]=binding
                assert (key,j['L']) not in levels
                levels[(key,j['L'])]={p:(r['exact_quality'][p]['E'],r['exact_quality'][p]['Q']) for p in ('M0','M1','P0')}
    assert len(base_bindings)==20000 and len(levels)==40000
    flags=[];paired=[];exposures=[]
    for (fixture,L),g in sorted(groups.items()):
        n=g['n'];assert n==2000;c=g['counts']
        row=dict(fixture_key=fixture,L=L,policy='P0',trials=n,output_policy='raw DATA is returned on DUE; no global rejection')
        for name in ('any_internal_DUE','any_root_DUE','any_unmaterializable','any_root_failure_flag','wrong_output_without_root_failure_flag','any_wrong_candidate_including_inherited'):
            k=c[name];assert 0<=k<=n;lo,hi=clopper_pearson(k,n)
            row[name+'_count']=k;row[name+'_rate']=k/n;row[name+'_lower_one_sided_95']=lo;row[name+'_upper_one_sided_95']=hi
        for label in ('all_raw','any_DUE','no_DUE','root_flag','no_root_flag'):
            count=c[label+'_count'];row[label+'_denominator']=count
            for metric in ('relative_L2','NMSE'):row[label+'_mean_'+metric]=c[label+'_'+metric+'_sum']/count if count else None
        flags.append(row)
        for policy in ('M0','M1','P0'):
            for family in ('W_INIT','AAP','LC_MOV','GB_MOV'):
                total=c['W_exposure_bits'] if family=='W_INIT' else c[policy+'_'+family+'_exposure_bits']
                flips=c['W_sites'] if family=='W_INIT' else c[policy+'_'+family+'_flipped_bits']
                exposures.append(dict(fixture_key=fixture,L=L,policy=policy,family=family,trials=n,exposed_bits=total,flipped_bits=flips,mean_exposed_bits=total/n,mean_flipped_bits=flips/n,observed_flip_fraction=flips/total if total else None,
                    scope='W mask is shared across policies and L; do not sum policy copies as independent storage draws' if family=='W_INIT' else 'executed effective destination bits; healthy feedback excluded'))
            row=dict(fixture_key=fixture,L=L,policy=policy,paired_trials=n,delta_direction='mixed minus MAJ-only',common_MAJ_identity='PASS')
            for metric in ('relative_L2','NMSE'):
                key=policy+'_'+metric;s=math.fsum(g['sums'][key]);s2=math.fsum(g['squares'][key]);row['mean_paired_delta_'+metric]=s/n
                row['paired_delta_'+metric+'_SE']=math.sqrt(max(0,s2-s*s/n)/(n*(n-1)))
            for cut in (1,2,3):
                down=c[policy+'_reference_pass_mixed_fail_'+str(cut)];up=c[policy+'_reference_fail_mixed_pass_'+str(cut)]
                row['reference_pass_mixed_fail_'+str(cut)+'pct']=down;row['reference_fail_mixed_pass_'+str(cut)+'pct']=up;row['paired_quality_rate_delta_'+str(cut)+'pct']=(up-down)/n
            paired.append(row)
    comparisons=[]
    for fixture in sorted({k[0] for k in base_bindings}):
        for policy in ('M0','M1','P0'):
            deltas=[];dn=[];better=equal=worse=0
            for rep in range(2000):
                e1,q1=levels[((fixture,rep),1)][policy];e2,q2=levels[((fixture,rep),2)][policy];assert q1==q2>0
                deltas.append(math.sqrt(e2/q2)-math.sqrt(e1/q1));dn.append((e2-e1)/q1)
                better+=e2<e1;equal+=e2==e1;worse+=e2>e1
            mean,se=paired_stats(deltas);mn,sn=paired_stats(dn)
            comparisons.append(dict(fixture_key=fixture,policy=policy,paired_trials=2000,direction='L2 minus L1',mean_relative_L2_delta=mean,relative_L2_delta_SE=se,mean_NMSE_delta=mn,NMSE_delta_SE=sn,L2_lower_E=better,equal_E=equal,L2_higher_E=worse))
    for filename,rows in [('DUE_and_SDC_rates.csv',flags),('comparison_MAJ_only_mixed.csv',paired),('source_family_exposures.csv',exposures),('comparison_L1_L2.csv',comparisons)]:write(out/filename,rows)
    atomic(out/'EXTRA_REPORT_RECEIPT.json',dict(status='PASS',whole_GEMV_final_vectors=120000,common_MAJ_identity_trials=40000,paired_base_draws=20000,
        shared_W_mask_and_seeds_across_L='PASS',flags_rows=len(flags),paired_reference_rows=len(paired),paired_L_rows=len(comparisons),
        files={n:sha(out/n) for n in ('DUE_and_SDC_rates.csv','comparison_MAJ_only_mixed.csv','source_family_exposures.csv','comparison_L1_L2.csv')},
        limitations=['Compact three-MAJ addressed-row functional model; not a native seven-MAJ guest timing result.',
                    'Wrong-candidate counters include inherited states; no causal fresh-error claim.',
                    'DUE retains raw tuples; output error includes every returned DATA vector.',
                    'Fixed-input intervals are pointwise; cross-input averages are descriptive.',
                    'MAJ-only quality is reused after pinned-site and numerical replay gates; old COPY proxy costs are not reused.']))
