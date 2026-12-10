#!/usr/bin/env python3
"""Export only a source-identical, function/STA/mapped-commit verified point."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--period',required=True,type=float)
    p.add_argument('--gate',required=True,type=Path)
    p.add_argument('--gate-commit',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--receipt',required=True,type=Path)
    args=p.parse_args()
    report=read(ROOT/'comparison.json')
    row=report['selected'][str(args.period)]
    assert row['validated_performance'] and row['setup_met']
    run=ROOT/'runs'/row['run']
    native=read(run/'manifest.json')
    gate=read(args.gate.resolve())
    commit=read(args.gate_commit.resolve())
    assert native['status']=='SYNTHESIS_COMPLETED'
    assert gate['status']=='PASS' and commit['status']=='PASS'
    assert gate['mapped_graph'] and commit['mapped_graph']
    netlist=(run/'sec60_fast_top.netlist.v').resolve()
    assert sha(netlist)==native['netlist_sha256']
    for evidence in [gate,commit]:
        assert evidence['source_sha256'][str(netlist)]==native['netlist_sha256']
        for name,digest in native['source_sha256'].items():
            assert evidence['source_sha256'][name]==digest
            assert sha(Path(name))==digest
    assert commit['normal_commit_cycles']==row['normal_commit_cycles']
    assert commit['single_data_commit_cycles']==row['corrected_commit_cycles']
    source=Path(row['rtl_dir'])
    files=sorted([*source.glob('*.sv'),*source.glob('*.vh')])
    assert len(files)==4
    output=args.output.resolve()
    assert not output.exists(), 'Never overwrite a prior export'
    output.mkdir(parents=True)
    copied={}
    for src in files:
        dst=output/src.name
        shutil.copy2(src,dst)
        assert sha(dst)==native['source_sha256'][str(src)]
        copied[str(dst)]=sha(dst)
    receipt=dict(status='PASS',top='sec60_fast_top',selection=row,
                 source_sha256=native['source_sha256'],copied_sha256=copied,
                 source_identical_to_native_and_simulation=True,
                 native_manifest=str((run/'manifest.json').resolve()),
                 native_netlist_sha256=native['netlist_sha256'],
                 full_gate_receipt=str(args.gate.resolve()),
                 actual_commit_gate_receipt=str(args.gate_commit.resolve()),
                 github_publication='NOT_REQUESTED_NOT_PERFORMED')
    args.receipt.parent.mkdir(parents=True,exist_ok=True)
    args.receipt.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'status':'PASS','export':str(output),'files':len(files),'native_run':row['run']},indent=2))


if __name__=='__main__':
    main()
