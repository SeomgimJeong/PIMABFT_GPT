"""Reproduce upstream primitive interpreter and record native support boundaries."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import subprocess
import time

BASE=Path(__file__).resolve().parents[2]
PIN='754789f1062b4d1c4d7c51da14a06c8f6175cb0a'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(output_dir=None):
    output=Path(output_dir) if output_dir else BASE/'validation/throughput'
    output.mkdir(parents=True,exist_ok=True)
    upstream=BASE/'third_party/gem5-CIMD'
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=upstream,text=True).strip()
    assert actual==PIN
    path=upstream/'src/mem/ambit_microprograms/verify.py'
    spec=importlib.util.spec_from_file_location('upstream_verify',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    receipts=[]
    for seed in (20261027,20261028,20261029):
        for op,bits in (('add',4),('add',8),('add',16),('mul',4),('mul',8),('mul',16),('ge',32)):
            random.seed(seed)
            program=path.parent/f'{op}{bits}.txt'
            result=module.verify(op,bits,program,rounds=2)
            assert result.startswith('OK ') and 'UNPARSEABLE' not in result,(op,bits,result)
            receipts.append(dict(seed=seed,op=op,bits=bits,tested_values=1024,status=result,
                                 source_sha256=sha(program)))
    result=dict(status='PASS',upstream_sha=PIN,interpreter_sha256=sha(path),
                vectors=sum(r['tested_values'] for r in receipts),cases=receipts)
    (output/'upstream_interpreter_receipts.json').write_text(json.dumps(result,indent=2)+'\n')
    paths=['src/mem/dram_interface.cc','src/mem/abstract_mem.cc','configs/cim/cim.py',
           'src/mem/ambit_microprograms/verify.py','src/mem/ambit_microprograms/README.md',
           'tests/test-progs/cim/src/cim_core.cpp','tests/test-progs/cim/src/cim_core.h']
    original=BASE/'third_party/MIMDRAM'
    original_sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=original,text=True).strip()
    native=dict(status='PARTIAL',sources={'gem5-CIMD':dict(url='https://github.com/tud-ccc/gem5-CIMD',sha=PIN),
                    'MIMDRAM':dict(url='https://github.com/CMU-SAFARI/MIMDRAM',sha=original_sha)},
        files={p:sha(upstream/p) for p in paths},
        upstream_interpreter='PASS',native_build='See native_build.json/build_state.json',
        AP_AAP_timing='SOURCE_BACKED',functional_ROWOP='separate perform_rowop C++ path',
        multiply_contract=dict(upstream_native='ROWMULT low_n truncation',upstream_microprogram='mul emits2n full unsigned product',
            corrected_exact_path='src/pum destructive full signed dot and throughput.c2m full signed width; native source not silently patched',
            native_exact_multiply='OPEN; native guest packed-output/allocation API amendment not executed'),
        MAT_ownership=dict(parseRowToken='I/O/S actual rows all mapto dummy0 in754789f1',
                          native_row_source_destination_binding='OPEN',
                          native_LC_GB_MIMD='NOT ESTABLISHED; old reference retains provenance, proxy serializesbank'),
        native_timing_scope='Small timing CPU baseline only when native build/run receipt succeeds',
        source_papers=[dict(url='https://arxiv.org/html/2402.19080v1',sections='4.1.1,6.1,Table2'),
                       dict(url='https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf',sections='VII A-D;VIII C/Fig17')],
        C2M_adaptation='Conservative executable encoded-row FR + reencode; optimized original RCA+ECC remainsOPEN')
    (output/'native_source_audit.json').write_text(json.dumps(native,indent=2)+'\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output');args=parser.parse_args()
    r=run(args.output);print('upstream interpreter PASS',r['vectors'],'vectors')
