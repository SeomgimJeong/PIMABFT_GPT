"""Hand-calculated report-summary controls; creates no research trial."""
import csv
import math
from pathlib import Path
from campaign import atomic,sha
from extra_reports import generate


def qualify(root):
    root=Path(root);(root/'report').mkdir(parents=True,exist_ok=True);jobs=[]
    for fixture in range(10):
        for L in (1,2,4):
            key='REPORT_CONTROL_%d'%fixture;directory='jobs/%s_L%d'%(key,L);p=root/directory;p.mkdir(parents=True)
            (p/'paired_g4_metrics.jsonl.gz').write_bytes(b'SUMMARY_ONLY_CONTROL_NOT_TRIALS')
            counts=dict(any_internal_DUE=1000,any_root_DUE=500,any_unmaterializable=100,any_root_failure_flag=500,
                        wrong_output_without_root_failure_flag=1000,any_wrong_candidate_including_inherited=50,
                        root_flag_count=500,no_root_flag_count=1500,root_flag_relative_L2_sum=50,root_flag_NMSE_sum=10,
                        no_root_flag_relative_L2_sum=300,no_root_flag_NMSE_sum=90)
            sums={};squares={}
            for policy in ('M0','M1','P0'):
                for metric in ('relative_L2','NMSE'):
                    sums[policy+'_'+metric]=0 if policy=='M0' else 200
                    squares[policy+'_'+metric]=0 if policy=='M0' else 100
                for cut in (1,2,3):counts[policy+'_g4_pass_g8_fail_'+str(cut)]=0 if policy=='M0' else 500;counts[policy+'_g4_fail_g8_pass_'+str(cut)]=0 if policy=='M0' else 100
            a=dict(full_g4_M0_vector_parity_trials=2000,extra_counts=counts,paired_delta_sums=sums,paired_delta_squares=squares,
                   paired_g4_metrics_sha256=sha(p/'paired_g4_metrics.jsonl.gz'))
            atomic(p/'saved_vector_audit.json',a);atomic(p/'execution.json',dict(status='DONE',audit_sha256=sha(p/'saved_vector_audit.json')))
            jobs.append(dict(directory=directory,status_file=directory+'/execution.json',fixture_key=key,L=L,count=2000))
    atomic(root/'jobs.json',dict(jobs=jobs));generate(root)
    flags=list(csv.DictReader((root/'report/DUE_and_SDC_rates.csv').open()));paired=list(csv.DictReader((root/'report/comparison_g4_g8.csv').open()))
    assert len(flags)==30 and len(paired)==90
    for r in flags:
        assert float(r['any_internal_DUE_rate'])==.5 and float(r['any_root_DUE_rate'])==.25
        assert math.isclose(float(r['root_flag_mean_relative_L2']),.1)
        assert math.isclose(float(r['no_root_flag_mean_relative_L2']),.2)
    for r in paired:
        want=0 if r['policy']=='M0' else .1
        assert math.isclose(float(r['mean_paired_delta_relative_L2']),want)
        if want:assert math.isclose(float(r['paired_delta_relative_L2_SE']),.2/math.sqrt(1999),rel_tol=1e-14)
        assert float(r['paired_quality_rate_delta_1pct'])==(0 if r['policy']=='M0' else -.2)
    receipt=dict(status='PASS',new_research_MC_samples=0,scope='artificial summary metadata only; no W/x or fault producer executed',
                 flag_denominators=True,paired_difference_direction=True,paired_standard_error=True,discordant_quality_counts=True)
    atomic(root/'CONTROL_RECEIPT.json',receipt);return receipt
