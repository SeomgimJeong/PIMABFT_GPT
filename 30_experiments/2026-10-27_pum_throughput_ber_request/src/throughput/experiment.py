"""Common MIMDRAM protection proxy and actual C2M dynamic-path Monte Carlo."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import time
from .c2m import C2MRows,DUE,ExtendedHamming,Faults,dot_rows
from .timing import RESOURCE_CONTRACT,adapted_counts,primitive_counts,schedule


def _write_csv(path,rows):
    if not rows:return
    with Path(path).open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def _json(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n')


def _arm(spec):
    arm=spec.get('arm','MP')
    if arm in ('MIMDRAM_unprotected','M0'):return 'M0'
    if 'C2M' in arm or arm=='MC':return 'MC'
    return 'MP'


def _template(spec):
    from pum.experiment import build_template
    arm=_arm(spec)
    adapted=dict(spec,scheme='M0' if arm=='MC' else arm,uniform_source_width=True)
    return build_template(adapted)


def timing_for_template(template,spec):
    """Same-N PuM goodput service; no source rebuild or alternate trace."""
    arm=_arm(spec)
    value=schedule(spec,template,arm)
    if arm!='MC':
        assert value['N']==template['N'],('Timing/functional N mismatch',value['N'],template['N'])
    value.update(input_sha256=template['input_sha256'],backend='PuD_PROXY',
                 schedule_match='Measured functional template exactN and source/inputhash',
                 source_signed_bits=template['source_signed_bits'])
    return value


def _raw_totals(rows):
    counts=Counter(rows.raw.counts)
    for key,value in rows.counts.items():
        if key not in ('NOT','COPY','INIT'):counts[key]+=value
    counts['physical_fault_opportunities']=rows.faults.N
    counts['injected_faults']=rows.faults.F
    return counts


def c2m_trial(spec,seed=None,p=None,positions=()):
    """Actual full encoded-row state with dynamic faults/replays and no gold decisions."""
    from pum.experiment import fixture,normalized
    config=normalized(dict(spec,scheme='M0'))
    W,x=fixture(config);M,K,G,m=(config[k] for k in ('M','K','G','m'))
    if G>128:raise ValueError('C2M one-codeword group is bounded to128 payload columns')
    faults=Faults(float(spec.get('p',0) if p is None else p),int(spec.get('seed',1) if seed is None else seed),
                  positions,paper_informed=bool(spec.get('paper_informed',False)) or spec.get('fault_model')=='paper_informed')
    rows=C2MRows(ExtendedHamming(128),faults,int(spec.get('h',1)),int(spec.get('max_retries',3)),
                 bool(spec.get('keep_trace',False)))
    output=[0]*M;checkpoints=0;prewrong_data=prewrong_codeword=0;all_padding_clean=True;completed_ops=0
    status='PASS'
    try:
        for start in range(0,K,m):
            end=min(K,start+m)
            for first in range(0,M,G):
                actual=min(G,M-first)
                coefficients=[[W[first+i][k] for i in range(actual)] for k in range(start,end)]
                # The extra columns are physically sensed and faultable; an
                # all-zero padding source is part of the actual encoded row.
                coefficients=[a+[0]*(128-actual) for a in coefficients]
                values,_=dot_rows(rows,coefficients,x[start:end],8)
                expected=[sum(W[first+i][k]*x[k] for k in range(start,end)) for i in range(actual)]
                wrong=values[:actual]!=expected
                pad_wrong=any(values[actual:])
                prewrong_data+=int(wrong);prewrong_codeword+=int(wrong or pad_wrong)
                all_padding_clean&=not pad_wrong
                # A completed numeric contribution is committed exactly once.
                for i in range(actual):output[first+i]+=values[i]
                checkpoints+=1;completed_ops+=2*actual*(end-start)
    except DUE:status='DUE'
    golden=[sum(a*b for a,b in zip(w,x)) for w in W]
    exact=status!='DUE' and output==golden
    wrong_accepted=status!='DUE' and not exact
    counts=_raw_totals(rows)
    return dict(status='DUE' if status=='DUE' else 'EXACT' if exact else 'SDC',exact_accepted=int(exact),
        due=int(status=='DUE'),wrong_accepted=int(wrong_accepted),F=faults.F,N=faults.N,
        prewrong_data=prewrong_data,prewrong_codeword=prewrong_codeword,codeword_restored=int(exact and all_padding_clean),
        completed_numeric_checkpoints=checkpoints,completed_useful_ops=completed_ops,
        counts=dict(counts),published=output if status!='DUE' else [],golden=golden,
        trace=rows.raw.trace,protection_records=rows.records)


def _latency_actual(spec,trial,baseline_segment_cycles):
    c=trial['counts'];tck=.833
    raw=(c.get('AP',0)*56+c.get('AAP',0)*61)
    codec=(c.get('ECC_checks',0)+c.get('ECC_encodes',0))*float(spec.get('service_fraction',.1))*baseline_segment_cycles
    bytes_=c.get('gather_read_bytes',0)+(c.get('parity_write_bits',0)+7)//8
    transfer=bytes_/((64/8)*2.4*tck)
    cycles=(raw+codec+transfer)*(1+350/7800)
    return cycles*tck*1e-9


def run_job(spec,output_dir):
    started=time.monotonic();folder=Path(output_dir);folder.mkdir(parents=True,exist_ok=True)
    spec=dict(spec);arm=_arm(spec);mode=spec.get('mode','p0')
    spec['uniform_source_width']=True
    template=_template(spec)
    timing=schedule(spec,template,arm)
    if arm!='MC':
        assert timing['N']==template['N'],('Actual primitive trace/timing exposure mismatch',timing['N'],template['N'])
    _json(folder/'config.json',spec)
    _json(folder/'functional_template.json',template)
    _json(folder/'resource_contract.json',timing['resource_contract'])
    timeline=timing.pop('timeline')
    (folder/'timeline.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in timeline[:10000]))
    _json(folder/'timeline_capture.json',dict(events=len(timeline),retained=min(10000,len(timeline)),
        phase_model='PuD_PROXY source/compute/gather/code_service/commit; no native MAT commandclaim'))
    metrics=dict(timing,arm=arm,mode=mode,backend='PuD_PROXY',functional_template_N=template['N'],
        input_sha256=template['input_sha256'],fixture_W_sha256=template['fixture_W_sha256'],
        fixture_x_sha256=template['fixture_x_sha256'],code_family=template['config'].get('code_family','moment'),
        uniform_source_width=True,nofault_exact=template['nofault_exact'])
    _write_csv(folder/'operation_breakdown.csv',[dict(operation=key,count=value) for key,value in timing['counts'].items()])
    if mode=='p0':
        metrics['trials']=1;metrics.update(exact_accepted=1,due=0,wrong_accepted=0)
        _write_csv(folder/'nofault_throughput.csv',[{k:v for k,v in metrics.items() if isinstance(v,(str,int,float,bool))}])
    elif mode in ('direct_mc','direct_iid','mc'):
        if arm!='MC':raise ValueError('Use pum.experiment for fixed-schedule M0/MP measured coverage')
        if int(spec.get('banks',1))!=1:raise ValueError('Dynamic C2M goodput currently validated for onebank only')
        trials=int(spec.get('trials',16));seed=int(spec.get('seed',20261027));records=[]
        a=primitive_counts(8,min(template['config']['m'],template['config']['K']))
        baseline=a['MAJ']*56+(a['COPY']+2*a['NOT'])*61
        totals=Counter();operation_totals=Counter();total_seconds=0.
        for i in range(trials):
            trial=c2m_trial(spec,seed+1000003*(i+int(spec.get('trial_offset',0))))
            seconds=_latency_actual(spec,trial,baseline)
            row={key:trial[key] for key in ('status','exact_accepted','due','wrong_accepted','F','N',
                                           'prewrong_data','prewrong_codeword','codeword_restored','completed_numeric_checkpoints','completed_useful_ops')}
            row.update(trial=i,latency_proxy_seconds=seconds,retries=trial['counts'].get('retries',0),
                       detections=trial['counts'].get('detections',0))
            for key in ('MAJ','NOT','COPY','AP','AAP','ECC_checks','ECC_encodes','gather_read_bytes',
                        'parity_write_bits','checkpoint_save_bits','checkpoint_restore_bits'):
                row['ops_'+key]=trial['counts'].get(key,0)
            operation_totals.update(trial['counts'])
            records.append(row);total_seconds+=seconds
            for key in ('exact_accepted','due','wrong_accepted','F','N','completed_useful_ops'):totals[key]+=trial[key]
        _write_csv(folder/'direct_mc.csv',records)
        metrics.update(trials=trials,**{k:int(v) for k,v in totals.items()},total_proxy_seconds=total_seconds,
            attempted_GEMVs_per_second=trials/total_seconds,exact_goodput_GEMVs_per_second=totals['exact_accepted']/total_seconds,
            completed_useful_operations_per_second=totals['completed_useful_ops']/total_seconds,
            latency_mean_seconds=total_seconds/trials,fixed_N_reweight='FORBIDDEN; actual dynamic opportunities and replay path sampled',
            N0=timing['N'],p=float(spec.get('p',0)),actual_operation_counts=dict(operation_totals),
            latency_proxy_seconds=total_seconds/trials)
        metrics['N_unit']='sum actual sense-result bit opportunities over all adaptive trials'
    else:raise ValueError('mode must be p0 or direct_mc')
    metrics['elapsed_wall_seconds']=time.monotonic()-started
    _json(folder/'metrics.json',metrics)
    (folder/'LIMITATIONS.md').write_text(
        '# Limits\n\nAll timing is PuD_PROXY, not native MIMDRAM. Same signed bitserial arithmetic and commonwidth/layout are explicit. '
        'gem5-CIMD native MAT identities, LC/GB-MOV, decoder placement and exactcode bankhardware remain OPEN. '
        'Servicefraction is sensitivity, not synthesized latency. C2M is the executable conservative reencode adapter, '
        'not the optimized original RCA+ECC path and not Johnsoncounter arithmetic. Primitive/ECC/scratch/encoder work '
        'is charged; no dominance over optimal C2M is established. MC direct goodput uses a serial onebank command/codec proxy; '
        'native C2M timing and crossbank micro-macro overlap remain OPEN.\n')
    return dict(status='DONE',metrics=metrics,backend='PuD_PROXY',directory=str(folder))
