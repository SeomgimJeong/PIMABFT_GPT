#!/usr/bin/env python3
"""Join actual STA, independent functional tests and measured MC commit edges."""
import csv
import datetime
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text()) if path.exists() else None


def main():
    rows=[]
    pending=[]
    for run in sorted((ROOT/'runs').iterdir()):
        manifest=read(run/'manifest.json')
        if not manifest or manifest.get('analysis_check_only'):
            continue
        variant=manifest['variant']
        baseline=variant=='saved_short38'
        functional=read(ROOT/'verification/baseline_smoke/summary.json') if baseline else read(ROOT/'runs'/('verify_'+variant)/'summary.json')
        commit=read(ROOT/'verification/baseline_commit/summary.json') if baseline else read(ROOT/'verification/commits'/variant/'summary.json')
        metrics=read(run/'metrics.json')
        row=dict(run=run.name,variant=variant,native_status=manifest['status'],
                 period_ns=manifest['period_ns'],optimization_period_ns=manifest['optimization_period_ns'],
                 frequency_ghz=1/manifest['period_ns'],
                 rtl_dir=manifest['rtl_dir'],native_source_unchanged=manifest.get('source_unchanged'),
                 functional_status=functional.get('status') if functional else 'MISSING',
                 commit_status=commit.get('status') if commit else 'MISSING',
                 setup_met=metrics['setup_met'] if metrics else False,
                 setup_wns_ns=metrics['setup_wns_ns'] if metrics else None,
                 nand2_equivalents=metrics['nand2_equivalents'] if metrics else None,
                 source_provenance_match=False,validated_performance=False)
        if manifest['status']=='RUNNING':
            pending.append(run.name)
        if metrics:
            row.update(setup_tns_ns=metrics['setup_tns_ns'],setup_violating_paths=metrics['setup_violating_paths'])
        if functional and functional.get('status')=='PASS' and commit and commit.get('status')=='PASS':
            source_match=all(functional['source_sha256'].get(name)==digest and commit['source_sha256'].get(name)==digest
                             for name,digest in manifest['source_sha256'].items())
            assert source_match, 'Unmatched RTL provenance: '+run.name
            assert functional['mc_read_cycles']==1
            assert commit['mc_request_to_response_histogram_cycles']=={'1':1289}
            assert functional['single_data_all_restored'] and commit['single_data_all_restored']
            row.update(source_provenance_match=True,
                       functional_transactions=functional['checked_transactions'],
                       commit_transactions=commit['checked_transactions'],
                       normal_verdict_cycles=functional['normal_verdict_cycles'],
                       corrected_verdict_cycles=functional['single_data_verdict_latency_max_cycles'],
                       normal_commit_cycles=commit['normal_commit_cycles'],
                       corrected_commit_cycles=commit['single_data_commit_cycles'],
                       healthy_ii_cycles=functional['healthy_ii_cycles'])
            for field in ['normal_verdict','corrected_verdict','normal_commit','corrected_commit','healthy_ii']:
                row[field+'_ns']=(None if field=='normal_verdict' and row[field+'_cycles']==0
                                 else row[field+'_cycles']*row['period_ns'])
            if row['normal_verdict_cycles']==0:
                row['normal_verdict_phase']='Combinational during acceptedC0 cycle; not zero physical delay; use MC commit edge for elapsed time'
            row['input_stage_inclusive_corrected_commit_ns']=(row['corrected_commit_cycles']+1)*row['period_ns']
            row['validated_performance']=bool(metrics and metrics['setup_met'] and manifest['status']=='SYNTHESIS_COMPLETED')
        if manifest['status']=='FAILED':
            row['failure']=manifest.get('dc_errors') or manifest.get('error')
        rows.append(row)
    selected={}
    for period in [1.0,0.625]:
        eligible=[r for r in rows if r['period_ns']==period and r['validated_performance']]
        if eligible:
            # Latency is primary. At identical latency prefer headroom at1ps
            # granularity, then area. User permits area for clock/latency.
            selected[str(period)]=min(eligible,key=lambda r:(r['corrected_commit_ns'],r['normal_commit_ns'],-round(r['setup_wns_ns'],3),r['nand2_equivalents']))
    pareto={}
    for period in [1.0,0.625]:
        eligible=[r for r in rows if r['period_ns']==period and r['validated_performance']]
        points={}
        for row in eligible:
            point=(row['normal_commit_ns'],row['corrected_commit_ns'])
            if not any(other['normal_commit_ns']<=point[0] and other['corrected_commit_ns']<=point[1]
                       and (other['normal_commit_ns']<point[0] or other['corrected_commit_ns']<point[1])
                       for other in eligible):
                old=points.get(point)
                if old is None or (-round(row['setup_wns_ns'],3),row['nand2_equivalents'])<(-round(old['setup_wns_ns'],3),old['nand2_equivalents']):
                    points[point]=row
        pareto[str(period)]=list(points.values())
    result=dict(status='PARTIAL_PENDING_NATIVE_RUNS' if pending else 'COMPLETE_FOR_RECORDED_RUNS',
                generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                objective='Minimize accepted-input to actual MC response/patch handshake time, with first-valid time also reported',
                cycle_boundary='Weighted input arithmetic has a setup interval before acceptedC0; input-stage-inclusive commit adds1 interval for every design',
                mc_read_cycles=1,output_ready=True,
                physical_scope='UMC28 SS0.9V125C pre-layout DC setup STA; 100ps input/output delay,20ps transition,2fF load,ideal clock/ZeroWLM,zero uncertainty. No routing/clock-tree/hold/SDF signoff.',
                pending_native_runs=pending,selected=selected,latency_pareto_by_period=pareto,rows=rows)
    (ROOT/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    fields=['run','variant','native_status','period_ns','optimization_period_ns','setup_met','setup_wns_ns','nand2_equivalents','functional_status','commit_status','source_provenance_match','normal_verdict_cycles','corrected_verdict_cycles','normal_commit_cycles','corrected_commit_cycles','normal_verdict_ns','corrected_verdict_ns','normal_commit_ns','corrected_commit_ns','healthy_ii_cycles','input_stage_inclusive_corrected_commit_ns','validated_performance']
    with (ROOT/'comparison.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    lines=['# short38 latency comparison', '', 'This table joins actual native DC STA with independently verified function and measured MC commit edges. Pending/failed synthesis is not a performance result.', '', 'MC candidate response is exactly one clock after the raw-read request; output is always ready for commit measurements. Early-normal variants expose a combinational response during the acceptedC0 cycle and retire it atC1; first-valid cycle0 is never converted to0ns.', '', '| Run | Period ns | Corrected verdict cycles | Corrected MC commit cycles | Corrected MC commit ns | Normal MC commit cycles | NAND2 eq. | Setup WNS ns | Status |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
    for row in rows:
        def fmt(key,pattern):
            value=row.get(key)
            return format(value,pattern) if value is not None else '-'
        status='PASS' if row['validated_performance'] else ('SETUP_FAIL' if row['native_status']=='SYNTHESIS_COMPLETED' else row['native_status'])
        lines.append(f"| {row['run']} | {row['period_ns']} | {row.get('corrected_verdict_cycles','-')} | {row.get('corrected_commit_cycles','-')} | {fmt('corrected_commit_ns','.3f')} | {row.get('normal_commit_cycles','-')} | {fmt('nand2_equivalents',',.0f')} | {fmt('setup_wns_ns','+.6f')} | {status} |")
    lines+=['', 'Selected currently validated points:', '']
    for period,row in selected.items():
        lines.append(f"- {1/float(period):.1f}GHz: `{row['run']}`, actual corrected MC commit **{row['corrected_commit_cycles']}cycles = {row['corrected_commit_ns']:.3f}ns**; first-valid {row['corrected_verdict_cycles']}cycles; area {row['nand2_equivalents']:,.0f} NAND2 equivalents.")
    lines+=['', 'The earlier baseline5-cycle number is first rsp_valid. Actual registered baseline patch handshake is6cycles; compare like boundaries. The complete source-launch/setup-inclusive corrected commit adds1 interval to every row. Never report a C0 result as zero physical latency.', '', 'All timing paths include the MC interface constraints; raw-response-to-patch output paths are explicitly reported for bypass designs. Frequency claims here mean only pre-layout setup timing under the listed library/IO assumptions. MC buffer timing must separately satisfy the one-cycle read contract.', '', 'Syntax-incompatible initial bypass attempts are preserved as FAILED. The v2 variants only reorder pre-existing wire declarations for DC compatibility; old sources, failure logs and verification receipts remain untouched.']
    (ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'status':result['status'],'pending':len(pending),'selected':{p:{k:r[k] for k in ['run','corrected_commit_ns','nand2_equivalents','setup_wns_ns']} for p,r in selected.items()}},indent=2))


if __name__=='__main__':
    main()
