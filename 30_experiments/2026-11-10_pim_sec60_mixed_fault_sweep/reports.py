"""Weighted probabilities and root-cluster standard errors, no Bernoulli CI."""
import csv
from common import *


def exposures(L,policy):
    protected=policy!='M0';data=GROUPS*G if protected else M;checks=GROUPS*4 if protected else 0
    return dict(W_bits=EMAX[0],multiply_result_bits=(data+checks)*N*16,add_ACC32_bits=(data+checks)*(N//8)*32,
                output_readout_bits=(data+checks)*(N//L)*32,actual_DATA_outputs=M,padding_DATA_outputs=data-M,
                logical_checks=GROUPS*(N//L) if policy=='SEC' else 0,CHECK_reconstruction_limb_terms=checks*(N//L),
                ACC_resets=(data+checks)*(N//L),final_returned_output_bits=M*32)


def summarize(output,receipts,expected_roots=NROOTS):
    from campaign import merge_statistics
    output=Path(output);n,mean,variance=merge_statistics(output,receipts);assert n==expected_roots
    covered=covered_masses();rows=[]
    for il,L in enumerate(LS):
        for ip,policy in enumerate(POLICIES):
            for iq,ps in enumerate(PROBS):
                v=dict(zip(METRICS,map(float,mean[il,ip,iq])));se=dict(zip(METRICS,map(float,np.sqrt(variance[il,ip,iq]))));sec=policy=='SEC';returned=v['returned'];due=v['DUE']
                assert abs(returned+due-covered[iq])<2e-11
                assert -1e-12<=v['wrong_return']<=returned+1e-12
                row=dict(g=60,L=L,policy=policy,**dict(zip(('p_W','p_mul','p_add','p_out'),ps)),independent_root_clusters=n,conditional_nodes_per_root=80,
                         covered_probability_mass=float(covered[iq]),omitted_probability_mass_decimal=exact_tails()[iq],omitted_probability_upper=math.nextafter(float(exact_tails()[iq]),math.inf),
                         returned_probability=returned,SDC_probability=v['wrong_return'],SDC_cluster_SE=se['wrong_return'],
                         DUE_probability=due if sec else None,DUE_cluster_SE=se['DUE'] if sec else None,
                         exact_return_probability=v['exact_return'],miscorrection_probability=v['miscorrection'] if sec else None,
                         miscorrection_AND_return_probability=v['miscorrection_AND_return'] if sec else None,
                         BER_returned=v['accepted_bit_mismatches']/(returned*M*32) if returned else None,
                         BER_all_raw_diagnostic=v['BER'],BER_raw_cluster_SE=se['BER'],
                         uncertainty='independent-root cluster SE; omitted tail separate; no binomial CI claim',
                         output_contract='exact INT64 merge then healthy signed INT32 serialization')
                for key in NUMERIC:
                    row['all_raw_mean_'+key]=v[key];row['all_raw_'+key+'_cluster_SE']=se[key]
                    row['returned_mean_'+key]=v['accepted_'+key]/returned if returned else None
                    row['DUE_raw_mean_'+key]=v['DUE_'+key]/due if sec and due else None
                    # Delta-method SE for accepted/DUE ratio, including paired
                    # numerator/denominator covariance, is added by the audit
                    # only if explicitly computed; do not divide numerator SE.
                for cut in (1,2,3):row['returned_AND_L2_le_'+str(cut)+'pct']=v['L2_le_'+str(cut)+'pct']
                for key in COUNTS:row['mean_'+key]=v[key] if sec else None
                for family in FAMILIES:row['mean_flips_'+family]=v['flips_'+family]
                row.update(exposures(L,policy));rows.append(row)
    assert len(rows)==3024
    def write(name,fields):
        with (output/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
    write('summary.csv',list(rows[0]));keys=['g','L','policy','p_W','p_mul','p_add','p_out','independent_root_clusters','covered_probability_mass','omitted_probability_upper']
    write('error_rates.csv',keys+[k for k in rows[0] if k not in keys and any(x in k for x in ('probability','BER','cluster_SE'))])
    write('l2_errors.csv',keys+[k for k in rows[0] if any(x in k for x in ('relative_L2','NMSE','SSE','absolute_L2','Linf','L2_le_'))])
    write('costs.csv',keys+list(exposures(64,'SEC'))+[k for k in rows[0] if k.startswith(('mean_flips_','mean_alarm','mean_patch','mean_due','mean_fit','mean_wrong_patch','mean_multi'))])
    lines=['# PIM SEC60 mixed-fault sweep','',f'{n} independent input/fault root clusters; 80 nonzero count strata/root, paired across 144 probability tuples, 7 L and 3 policies. 3024 summary rows. These are not independent Bernoulli condition trials.','',
           'Four source probabilities are independent. All-healthy response is integrated analytically. Rare conditional strata use count-law importance ratios and uniform unique sites. Cluster SE and omitted probability are separate. M0/RAW DUE is N/A. Overall raw L2 includes DUE diagnostics; returned-only L2 and BER use the return denominator.','',
           'Final trusted merge is exact INT64, followed by healthy INT32 serialization; BER and numerical quality both score that same final format. This is a functional integer model without native latency.','',
           '|pW|pMul|pAdd|pOut|L|policy|SDC|DUE|returned BER|raw relative L2|returned relative L2|','|---|---|---|---|---:|---|---:|---:|---:|---:|---:|']
    for r in rows:lines.append('|'+ '|'.join(str(r[k]) for k in ('p_W','p_mul','p_add','p_out','L','policy','SDC_probability','DUE_probability','BER_returned','all_raw_mean_relative_L2','returned_mean_relative_L2'))+'|')
    (output/'RESULTS.md').write_text('\n'.join(lines)+'\n');atomic(output/'REPORT_HASHES.json',{name:sha(output/name) for name in ('summary.csv','error_rates.csv','l2_errors.csv','costs.csv','RESULTS.md')})
    return rows
