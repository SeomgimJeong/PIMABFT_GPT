"""Render only saved execution evidence, without re-running the simulator."""
from __future__ import annotations
import csv
import json
from pathlib import Path


def generate(output):
    output=Path(output)
    manifest=json.loads((output/'manifest.json').read_text())
    receipts={}
    for path in sorted(output.glob('native_*/artifacts/receipt.json')):
        receipts[path.parent.parent.name]=json.loads(path.read_text())
    cases=[]
    for stage,receipt in receipts.items():
        for case in receipt.get('gemv_cases',[]):
            cases.append(dict(stage=stage,**case))
    keys=sorted(set().union(*(c.keys() for c in cases))) if cases else ['stage','status']
    with (output/'native_cases.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');writer.writeheader()
        for row in cases:
            writer.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    result=dict(status=manifest['status'],actual_native_GEMV_completed=manifest.get('actual_native_GEMV_completed',False),
                full_A_to_F_contract_completed=manifest.get('full_A_to_F_contract_completed',False),
                new_MC_samples=0,native_receipts=receipts,native_case_count=len(cases),
                stages={k:v.get('status') for k,v in manifest.get('stages',{}).items()})
    (output/'EXPERIMENT_SUMMARY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    lines=[f"# 실행 기록: {manifest['status']}", '',
           f"- 실제 4096² native GEMV 완료: {result['actual_native_GEMV_completed']}",
           f"- 전체 A–F 연구 계약 완료: {result['full_A_to_F_contract_completed']}",
           f"- 새 Monte Carlo 표본: 0; 저장된 native case: {len(cases)}",'',
           '실행 단계와 측정값은 manifest.json, native_*/artifacts/receipt.json 및 native_cases.csv를 확인한다.',
           'AP/AAP 기능 reference, 실제 확장 gem5 실행, MAT 선택·DDR 이동·500MHz 정정 서비스 MODEL을 구분한다.',
           '기존 MC trace의 graph/microprogram 호환성이 없으면 품질 확률 또는 native fault 결과로 전이하지 않는다.','']
    if manifest.get('error'):lines.extend(['실행 오류: '+manifest['error'],''])
    for name,value in result['stages'].items():lines.append(f'- {name}: {value}')
    (output/'RUN_ANALYSIS_KO.md').write_text('\n'.join(lines)+'\n')
    return result
