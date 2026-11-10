"""Known-answer report controls; fabricated records, zero research MC samples."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import mixed_reports as r
from campaign import atomic,sha


def qualify(directory):
    root=Path(directory);root.mkdir(parents=True,exist_ok=True);jobs=[]
    for fixture in range(10):
        for L in (1,2):
            key='control%d'%fixture;folder=root/f'{key}_L{L}';folder.mkdir(exist_ok=True)
            jobs.append(dict(fixture_key=key,L=L,count=2000,start=0,directory=folder.name,status_file=folder.name+'/execution.json',trial_file=folder.name+'/trials.jsonl.gz'))
            with gzip.open(folder/'trials.jsonl.gz','wt') as f:
                for rep in range(2000):
                    row=dict(trial_id=rep,seeds=dict(data=rep,check=rep+7),mixed_faults=dict(W_sites=[rep] if rep%2 else [],seeds=[rep+3,rep+4,rep+5,rep+6]),
                             exact_quality={p:dict(E=100*L*L,Q=10000) for p in ('M0','M1','P0')})
                    f.write(json.dumps(row)+'\n')
            with gzip.open(folder/'paired_reference_metrics.jsonl.gz','wt') as f:f.write('{}\n')
            counts=Counter(any_internal_DUE=1000,any_root_DUE=1000,any_unmaterializable=0,any_root_failure_flag=1000,wrong_output_without_root_failure_flag=1000,any_wrong_candidate_including_inherited=2000,W_exposure_bits=2000*134217728,W_sites=1000)
            for group,count in [('all_raw',2000),('any_DUE',1000),('no_DUE',1000),('root_flag',1000),('no_root_flag',1000)]:
                counts[group+'_count']=count;counts[group+'_relative_L2_sum']=count*L/10;counts[group+'_NMSE_sum']=count*L*L/100
            sums={};squares={}
            for policy in ('M0','M1','P0'):
                for name,val in [('relative_L2',L/10-.05),('NMSE',L*L/100-.0025)]:sums[policy+'_'+name]=val*2000;squares[policy+'_'+name]=val*val*2000
                for family in ('AAP','LC_MOV','GB_MOV'):
                    counts[policy+'_'+family+'_exposure_bits']=200000;counts[policy+'_'+family+'_flipped_bits']=2000
                for cut in (1,2,3):counts[policy+'_reference_pass_mixed_fail_'+str(cut)]=2000
            audit=dict(status='PASS',common_MAJ_identity_trials=2000,trial_file_sha256=sha(folder/'trials.jsonl.gz'),paired_reference_metrics_sha256=sha(folder/'paired_reference_metrics.jsonl.gz'),extra_counts=dict(counts),paired_delta_sums=sums,paired_delta_squares=squares)
            atomic(folder/'saved_vector_audit.json',audit)
            atomic(folder/'execution.json',dict(status='DONE',audit_sha256=sha(folder/'saved_vector_audit.json'),trial_file_sha256=audit['trial_file_sha256']))
    atomic(root/'jobs.json',dict(jobs=jobs));(root/'report').mkdir(exist_ok=True);r.generate(root)
    def read(name):
        with (root/'report'/name).open() as f:return list(csv.DictReader(f))
    flags=read('DUE_and_SDC_rates.csv');assert len(flags)==20
    for row in flags:
        L=int(row['L']);assert float(row['any_internal_DUE_rate'])==.5
        for name in ('all_raw','no_DUE','any_DUE'):
            assert abs(float(row[name+'_mean_relative_L2'])-L/10)<1e-15
            assert abs(float(row[name+'_mean_NMSE'])-L*L/100)<1e-15
    paired=read('comparison_MAJ_only_mixed.csv');assert len(paired)==60
    for row in paired:assert abs(float(row['mean_paired_delta_relative_L2'])-(int(row['L'])/10-.05))<1e-15
    levels=read('comparison_L1_L2.csv');assert len(levels)==30
    for row in levels:
        assert abs(float(row['mean_relative_L2_delta'])-.1)<1e-15
        assert abs(float(row['mean_NMSE_delta'])-.03)<1e-15
        assert int(row['L2_higher_E'])==2000
    assert len(read('source_family_exposures.csv'))==240
    # A changed completed file must fail its receipt binding.
    with gzip.open(root/jobs[0]['trial_file'],'at') as f:f.write('{}\n')
    try:r.generate(root)
    except AssertionError:pass
    else:raise AssertionError('altered completed output accepted')
    result=dict(status='PASS',fabricated_condition_records=40000,new_research_MC_samples=0,known_means_CI_denominators_pairing=True,changed_completed_output_rejected=True)
    atomic(root/'qualification.json',result);return result


if __name__=='__main__':print(json.dumps(qualify(Path(__file__).parent/'build/gates/mixed_reports')))
