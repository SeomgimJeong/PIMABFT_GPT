#!/usr/bin/env python3
"""Collect named design revisions with explicit functional/PPA provenance.

The plan identifies each raw run and its source revision. Native DDCs, cell
models, compiled simulators and large vector files remain local.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil


def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def copy_compact(source,destination,kind):
    destination.mkdir(parents=True,exist_ok=True)
    if kind=='synth':
        names=['manifest.json','metrics.json','resolved_config.txt','critical_path.json',
               'NAND2_AREA.txt','NAND2_CELL.txt','STATUS.txt']
        names += [p.name for p in source.glob('*.rpt')]
    else:
        names=['summary.json','receipt.json','compile.log','simulation_stalls0.log',
               'simulation_stalls1.log','vendor_reset_compile.log','vendor_reset_simulation.log']
    for name in names:
        p=source/name
        if p.is_file():shutil.copy2(p,destination/name)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--require-gates',action='store_true')
    args=parser.parse_args()
    plan=load(args.plan)
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    evidence=out/'evidence';evidence.mkdir(exist_ok=True)
    rows=[];library_hashes=set()
    for case in plan['cases']:
        native=Path(case['native_run']).resolve()
        metrics=load(native/'metrics.json')
        assert metrics['status']=='SYNTHESIS_COMPLETED'
        library_hashes.add(metrics['library_sha256'])
        reg=load(Path(case['rtl_receipt'])) if case.get('rtl_receipt') else None
        if reg:assert reg['status']=='PASS'
        if reg and 'source_sha256' in reg:
            manifest=load(native/'manifest.json');source_root=Path(manifest['source_root'])
            for absolute,digest in metrics['source_sha256'].items():
                relative=str(Path(absolute).relative_to(source_root))
                assert reg['source_sha256'][relative]==digest,(case['name'],relative)
        normal=reg['normal_verdict_cycles'] if reg else case['normal_cycles']
        low=reg['single_data_verdict_latency_min_cycles'] if reg else case['corrected_min_cycles']
        high=reg['single_data_verdict_latency_max_cycles'] if reg else case['corrected_max_cycles']
        ii=reg['healthy_ii_cycles'] if reg else normal+1
        period=metrics['clock_period_ns'];met=metrics['setup_timing_met']
        row=dict(case=case['name'],source_revision=case['source_revision'],
                 clock_period_ns=period,optimization_period_ns=metrics.get('optimization_period_ns',period),
                 normal_cycles=normal,corrected_min_cycles=low,corrected_max_cycles=high,
                 normal_ii_cycles=ii,normal_ns=normal*period if met else None,
                 corrected_min_ns=low*period if met else None,
                 corrected_max_ns=high*period if met else None,normal_ii_ns=ii*period if met else None,
                 kGE=metrics['kGE'],nand2_equivalents=metrics['nand2_equivalents'],
                 setup_wns_ns=metrics['worst_reported_setup_slack_ns'],
                 setup_tns_ns=metrics.get('setup_total_negative_slack_ns',0),
                 setup_timing_met=met,functional_scope=case.get('functional_scope','full top regression'),
                 selected=bool(case.get('selected')))
        rows.append(row)
        dest=evidence/'synthesis'/case['name']
        copy_compact(native,dest,'synth')
        if reg:
            copy_compact(Path(case['rtl_receipt']).parent,evidence/'rtl'/case['name'],'rtl')
            if case.get('selected'):
                for mode in (0,1):
                    p=Path(case['rtl_receipt']).parent/f'trace_stalls{mode}.csv'
                    if p.is_file():shutil.copy2(p,evidence/'rtl'/case['name']/p.name)
    assert len(library_hashes)==1,'comparisons must use identical cell library'
    gates={}
    for case in plan.get('gates',[]):
        source=Path(case['run'])
        reg=load(source/'summary.json')
        gates[case['name']]=reg['status']
        copy_compact(source,evidence/'gate'/case['name'],'gate')
    if args.require_gates:assert gates and set(gates.values())=={'PASS'},gates
    for item in plan.get('extra_receipts',[]):
        p=Path(item['source']);dest=evidence/item['destination']
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
    selected=[r for r in rows if r['selected']]
    assert len(selected)==1 and selected[0]['setup_timing_met']
    summary=dict(status='PASS' if not args.require_gates or set(gates.values())=={'PASS'} else 'PARTIAL',
                 selected=selected[0],rows=rows,gate_status=gates,
                 library_sha256=next(iter(library_hashes)),
                 coefficient_sha256=plan['coefficient_sha256'],
                 scope='MC buffer excluded; deterministic regression, pre-layout ideal-clock setup STA; no physical signoff')
    (out/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (out/'comparison.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    prior=load(out/'evidence_normalization.json') if (out/'evidence_normalization.json').exists() else {}
    for p in [*evidence.rglob('*.rpt'),*evidence.rglob('*.log')]:
        raw=p.read_bytes();normalized=('\n'.join(line.rstrip(' \t') for line in raw.decode().splitlines()).rstrip()+'\n').encode()
        if raw!=normalized:
            prior[str(p.relative_to(out))]=dict(native_sha256=hashlib.sha256(raw).hexdigest(),
                                               published_sha256=hashlib.sha256(normalized).hexdigest(),
                                               transformation='trailing horizontal whitespace/final blank lines removed; LF')
            p.write_bytes(normalized)
    (out/'evidence_normalization.json').write_text(json.dumps(prior,indent=2)+'\n')
    checks={str(p.relative_to(out)):sha(p) for p in sorted(evidence.rglob('*')) if p.is_file()}
    (out/'evidence_sha256.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps({'status':summary['status'],'selected':selected[0],'gate_status':gates},indent=2))

if __name__=='__main__':main()
