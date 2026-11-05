"""Small independent random-operand and fixed-vs-random producer controls."""
from pathlib import Path
import importlib.util
import json
import subprocess
import numpy as np

HERE=Path(__file__).resolve().parent


def qualify(build,out,validator):
    spec=importlib.util.spec_from_file_location('_random_input_control',HERE/'random_inputs.py')
    random_inputs=importlib.util.module_from_spec(spec);spec.loader.exec_module(random_inputs)
    out=Path(out);out.mkdir(parents=True,exist_ok=True);cases=[]
    for i,(sw,sx) in enumerate([(0,0),(2**64-1,2**64-1),(1729,8147)]):
        seeds=dict(W=sw,x=sx,data=7919+i,check=104729+i)
        W,x,raw=random_inputs.operands(build['random_reference'],5,17,seeds)
        fixture,gold=validator.write_fixture(out/f'case{i}',W,x)
        for L in (1,2):
            for p in (0.0,0.03):
                header=validator.header(5,17,L,p,trace=True,events=False).splitlines()[0]
                header=header.replace('actual_decode_fixed','synthetic_fullrange')
                text=header+'\n'+' '.join(map(str,[0,sw,sx,seeds['data'],seeds['check']]))+'\n'
                path=out/f'case{i}'/f'L{L}_p{p}.txt';path.write_text(text)
                ran=subprocess.run([build['binary'],build['code_table'],'run_random',str(path)],text=True,capture_output=True)
                if ran.returncode:raise RuntimeError(ran.stderr)
                got=next(r for r in map(json.loads,ran.stdout.splitlines()) if r['record_type']=='trial')
                if got['validation_fixture']['W_column_major']!=W.T.flatten().tolist() or got['validation_fixture']['x']!=x.tolist():
                    raise AssertionError('native std uniform differs from independent high-byte MT reference')
                if got['gold']!=gold:raise AssertionError('native random gold differs from independent NumPy integer dots')
                fixed=next(r for r in validator.run_native(build['binary'],build['code_table'],'run',path,*fixture) if r['record_type']=='trial')
                validator.compare_trial(got,fixed)
                if got['check_source_hash']!=fixed['check_source_hash']:raise AssertionError('random wide R hash differs')
                cases.append(dict(case=i,L=L,p=p,status='PASS',all_operand_bytes=len(raw),all_output_coordinates=15))
    receipt=dict(status='PASS',new_research_MC_samples=0,cases=cases,
                 scope='independent RNG byte mapping, NumPy/Python exact gold and fixed-vs-random numerical/fault/count parity')
    validator.save(out/'qualification.json',receipt);return receipt
