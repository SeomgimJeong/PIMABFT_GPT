"""Validated chunk-level flags and paired g4/g8 differences; no simulations."""
from collections import defaultdict,Counter
import csv
import json
import math
from pathlib import Path
from campaign import load,sha,atomic
from report import clopper_pearson


def generate(root):
    root=Path(root);groups=defaultdict(lambda:dict(n=0,flags=Counter(),sums=defaultdict(list),squares=defaultdict(list)))
    for j in load(root/'jobs.json')['jobs']:
        directory=root/j['directory'];e=load(root/j['status_file']);a=load(directory/'saved_vector_audit.json')
        assert e['status']=='DONE' and sha(directory/'saved_vector_audit.json')==e['audit_sha256']
        assert sha(directory/'paired_g4_metrics.jsonl.gz')==a['paired_g4_metrics_sha256']
        assert a['full_g4_M0_vector_parity_trials']==j['count']
        g=groups[(j['fixture_key'],j['L'])];g['n']+=j['count'];g['flags'].update(a['extra_counts'])
        for name,x in a['paired_delta_sums'].items():g['sums'][name].append(x)
        for name,x in a['paired_delta_squares'].items():g['squares'][name].append(x)
    flags=[];paired=[]
    for (fixture,L),g in sorted(groups.items()):
        n=g['n'];assert n==2000;c=g['flags']
        row=dict(fixture_key=fixture,L=L,policy='P0',trials=n,output_policy='always returns DATA; no global DUE rejection')
        for name in ('any_internal_DUE','any_root_DUE','any_unmaterializable','any_root_failure_flag','wrong_output_without_root_failure_flag','any_wrong_candidate_including_inherited'):
            k=c[name];assert 0<=k<=n;lo,hi=clopper_pearson(k,n)
            row[name+'_count']=k;row[name+'_rate']=k/n;row[name+'_lower_one_sided_95']=lo;row[name+'_upper_one_sided_95']=hi
        for label in ('root_flag','no_root_flag'):
            count=c[label+'_count'];row[label+'_denominator']=count
            for metric in ('relative_L2','NMSE'):row[label+'_mean_'+metric]=c[label+'_'+metric+'_sum']/count if count else None
        flags.append(row)
        for policy in ('M0','M1','P0'):
            row=dict(fixture_key=fixture,L=L,policy=policy,paired_trials=n,delta_direction='g8 minus g4',full_M0_vector_and_DATA_fault_identity='PASS')
            for metric in ('relative_L2','NMSE'):
                key=policy+'_'+metric;s=math.fsum(g['sums'][key]);s2=math.fsum(g['squares'][key]);row['mean_paired_delta_'+metric]=s/n
                row['paired_delta_'+metric+'_SE']=math.sqrt(max(0,s2-s*s/n)/(n*(n-1)))
            for cut in (1,2,3):
                down=c[policy+'_g4_pass_g8_fail_'+str(cut)];up=c[policy+'_g4_fail_g8_pass_'+str(cut)]
                row['g4_pass_g8_fail_'+str(cut)+'pct']=down;row['g4_fail_g8_pass_'+str(cut)+'pct']=up;row['paired_quality_rate_delta_'+str(cut)+'pct']=(up-down)/n
            if policy=='M0':
                assert row['mean_paired_delta_relative_L2']==row['mean_paired_delta_NMSE']==0
                assert all(row['g4_pass_g8_fail_'+str(c)+'pct']==row['g4_fail_g8_pass_'+str(c)+'pct']==0 for c in (1,2,3))
            paired.append(row)
    assert len(flags)==30 and len(paired)==90
    for filename,rows in [('DUE_and_SDC_rates.csv',flags),('comparison_g4_g8.csv',paired)]:
        with (root/'report'/filename).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    atomic(root/'report/EXTRA_REPORT_RECEIPT.json',dict(status='PASS',whole_GEMV_final_vectors=180000,full_g4_M0_parity_trials=60000,
           flags_rows=30,paired_comparison_rows=90,files={n:sha(root/'report'/n) for n in ('DUE_and_SDC_rates.csv','comparison_g4_g8.csv')},
           limitations=['DUE/miscorrected counters include inherited states; no causal fresh-error claim.','PuM returns raw DATA on DUE; root flag is a diagnostic, not global rejection.','Fixed-input CI is per fixture; ten-fixture mixture is descriptive.']))
