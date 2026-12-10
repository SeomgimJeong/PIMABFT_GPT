#!/usr/bin/env python3
"""Collect compact reproducible evidence; raw vectors, DDCs and models stay local."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil

from variants import VARIANTS


def load(path): return json.loads(path.read_text())


def copy_files(source, destination, names):
    destination.mkdir(parents=True,exist_ok=True)
    for name in names:
        path=source/name
        if path.is_file(): shutil.copy2(path,destination/name)


def synth_files(top):
    return ['manifest.json','metrics.json','resolved_config.txt','critical_path.json',
            'NAND2_AREA.txt','NAND2_CELL.txt','STATUS.txt',
            *[f'{top}.{kind}.rpt' for kind in ('area','timing','qor','units','all_viol',
                                             'check_timing','check_design','input_stage.timing',
                                             'normal_response.timing','raw_address.timing')]]


RTL_FILES=['summary.json','compile.log','simulation_stalls0.log','simulation_stalls1.log',
           'trace_stalls0.csv','trace_stalls1.csv']
GATE_FILES=['summary.json','compile.log','simulation_stalls0.log','simulation_stalls1.log',
            'vendor_reset_compile.log','vendor_reset_simulation.log']


def row(name,metrics,rtl,origin):
    return dict(variant=name,normal_cycles=rtl['normal_verdict_cycles'],
                normal_ns=2*rtl['normal_verdict_cycles'],normal_ii_cycles=rtl['healthy_ii_cycles'],
                normal_ii_ns=2*rtl['healthy_ii_cycles'],
                corrected_min_cycles=rtl['single_data_verdict_latency_min_cycles'],
                corrected_max_cycles=rtl['single_data_verdict_latency_max_cycles'],
                corrected_min_ns=2*rtl['single_data_verdict_latency_min_cycles'],
                corrected_max_ns=2*rtl['single_data_verdict_latency_max_cycles'],
                normal_handshake_cycles=rtl['normal_verdict_cycles']+1,
                corrected_handshake_min_cycles=rtl['single_data_verdict_latency_min_cycles']+1,
                corrected_handshake_max_cycles=rtl['single_data_verdict_latency_max_cycles']+1,
                nand2_equivalents=metrics['nand2_equivalents'],kGE=metrics['kGE'],
                setup_wns_ns=metrics['worst_reported_setup_slack_ns'],
                setup_tns_ns=metrics.get('setup_total_negative_slack_ns',0),
                setup_timing_met=metrics['setup_timing_met'],
                optimization_period_ns=metrics.get('optimization_period_ns',metrics['clock_period_ns']),
                analysis_period_ns=metrics['clock_period_ns'],
                source=origin,rtl_status=rtl['status'],
                additional_mc_port_stall_cycles_max=rtl.get('mc_response_delay_effect',{}).get('maximum_added_cycles'))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--baseline-dc',required=True,type=Path)
    parser.add_argument('--require-gates',action='store_true')
    args=parser.parse_args()
    runs,out=args.runs.resolve(),args.output.resolve()
    evidence=out/'evidence'
    evidence.mkdir(parents=True,exist_ok=True)
    rows=[]
    base_metrics=load(args.baseline_dc/'metrics.json')
    base_rtl=load(runs/'baseline_rtl/summary.json')
    assert base_rtl['status']=='PASS' and base_metrics['setup_timing_met']
    copy_files(args.baseline_dc,evidence/'baseline/synthesis',synth_files('sec60_mc_top'))
    copy_files(runs/'baseline_rtl',evidence/'baseline/rtl',RTL_FILES)
    rows.append(row('baseline',base_metrics,base_rtl,'baseline/synthesis'))
    for variant in VARIANTS:
        native=runs/'synthesis'/variant
        rtl=runs/f'rtl_{variant}'
        metrics,reg=load(native/'metrics.json'),load(rtl/'summary.json')
        assert reg['status']=='PASS'
        assert metrics['clock_period_ns']==2.0
        assert metrics['library_sha256']==base_metrics['library_sha256']
        for absolute,digest in metrics['source_sha256'].items():
            # Native evidence and regression must refer to identical RTL.
            relative=str(Path(absolute).relative_to(Path(__file__).resolve().parents[1]))
            assert reg['source_sha256'][relative]==digest
        copy_files(native,evidence/'synthesis'/variant,synth_files('sec60_fast_top'))
        copy_files(rtl,evidence/'rtl'/variant,RTL_FILES)
        rows.append(row(variant,metrics,reg,f'synthesis/{variant}'))
    selected=load(runs/'selected_500mhz/metrics.json')
    assert selected['clock_period_ns']==2 and selected['setup_timing_met']
    copy_files(runs/'selected_500mhz',evidence/'selected_500mhz',synth_files('sec60_fast_top'))
    rows.append(row('selected_500mhz',selected,load(runs/'rtl_short38/summary.json'),'selected_500mhz'))
    copy_files(runs/'short38_target1p8',evidence/'headroom_optimization_1p8',synth_files('sec60_fast_top'))
    copy_files(runs/'short38_target1p8_sta2_fixed',evidence/'headroom_reanalysis_2ns',
               ['metrics.json','receipt.json','timing.rpt','area.rpt','qor.rpt','clocks.rpt',
                'input_stage.timing.rpt','normal_response.timing.rpt','raw_address.timing.rpt',
                'check_timing.rpt','all_viol.rpt','analysis.sdc','recheck.tcl'])
    gates={}
    gate_sources={'baseline':runs/'baseline_500mhz_gate',
                  'early38':runs/'gate_early38','short38':runs/'gate_short38',
                  'selected_graph':runs/'gate_short38_target1p8'}
    for name,path in gate_sources.items():
        if (path/'summary.json').exists():
            gates[name]=load(path/'summary.json')['status']
            destination=evidence/'baseline/gate' if name=='baseline' else evidence/'gate'/name
            copy_files(path,destination,GATE_FILES)
        else: gates[name]='NOT_COMPLETED'
    if args.require_gates:
        assert set(gates.values())=={'PASS'},gates
        assert load(evidence/'selected_netlist_identity.json')['status']=='PASS'
    batch=load(runs/'rtl_batch_summary.json')
    shutil.copy2(runs/'rtl_batch_summary.json',evidence/'rtl_batch_summary.json')
    if (runs/'mapped_batch_summary.json').is_file():
        shutil.copy2(runs/'mapped_batch_summary.json',evidence/'mapped_batch_summary.json')
    copy_files(runs/'default_short38_rtl',evidence/'default_entrypoint',RTL_FILES[:4])
    summary=dict(status='PASS' if set(gates.values())=={'PASS'} else 'GATES_RUNNING',
                 clock_period_ns=2.0,baseline_commit='310d1fd20ddb9644b3ac8d22c511605e1d66bb73',
                 selected_variant='short38',selected_profile='1.8ns optimize; actual2ns STA and DDC',
                 coefficient_sha256='0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa',
                 fixture_scope='2937 deterministic fixtures reused across variants and stall modes; not independent physical BER trials',
                 rtl_batch=batch,gate_status=gates,rows=rows,
                 selected_area_change_percent=100*(selected['nand2_equivalents']/base_metrics['nand2_equivalents']-1),
                 scope='Decoder core only, MC payload buffer excluded; ideal-clock pre-layout setup STA; no SDF or physical signoff')
    out.mkdir(parents=True,exist_ok=True)
    (out/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (out/'comparison.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    # Keep raw native files unchanged. Published text drops formatting-only
    # trailing spaces/end blank lines, with both byte identities recorded.
    normalization_file=out/'evidence_normalization.json'
    normalization=load(normalization_file) if normalization_file.exists() else {}
    for path in sorted(evidence.rglob('*.rpt')):
        raw=path.read_bytes()
        normalized=('\n'.join(line.rstrip(' \t') for line in raw.decode().splitlines()).rstrip()+'\n').encode()
        rel=str(path.relative_to(out))
        if raw!=normalized:
            normalization[rel]={'native_sha256':hashlib.sha256(raw).hexdigest(),
                                'published_sha256':hashlib.sha256(normalized).hexdigest(),
                                'transformation':'trailing horizontal whitespace and final blank lines removed; LF'}
            path.write_bytes(normalized)
    normalization_file.write_text(json.dumps(normalization,indent=2)+'\n')
    inputs={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(evidence.rglob('*')) if p.is_file()}
    (out/'evidence_sha256.json').write_text(json.dumps(inputs,indent=2)+'\n')
    print(json.dumps({'status':summary['status'],'gate_status':gates,
                      'selected_area_change_percent':summary['selected_area_change_percent'],
                      'variants_compared':len(VARIANTS)},indent=2))

if __name__=='__main__':
    main()
