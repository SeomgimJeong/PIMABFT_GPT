#!/usr/bin/env python3
"""Independent guest-schedule gate; HOST functional control, never gem5 timing.

Compiles the same piec_gemv.cpp with an explicitly labelled validation backend.
Every issued arithmetic command executes the native AP/AAP program. Portable
gold and graph keys come from independent Python references outside that path.
No native guest opcodes or simulator build are executed on the host.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

CAMPAIGN=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CAMPAIGN/'src'))
from piec_fixture import generate,canonical,sha
from piec_dag import manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--checkout',type=Path,default=Path(os.environ.get('PIMABFT_GEM5_CACHE',
        CAMPAIGN.parents[1].parent/'.cache/gem5-CIMD-mat16-f430')))
    args=p.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    binary=out/'piec_gemv_HOST_SEQUENCE_CONTROL'
    source_hash=sha(CAMPAIGN/'workloads/piec_gemv.cpp')
    command=['g++','-std=c++20','-O2','-Wall','-Wextra','-DPIEC_MAT16_R1024=1','-DPIEC_SEQUENCE_CONTROL=1',
        str(CAMPAIGN/'workloads/piec_gemv.cpp'),'-I'+str(args.checkout/'tests/test-progs/cim/src'),
        '-I'+str(CAMPAIGN/'workloads'),'-o',str(binary)]
    build=subprocess.run(command,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/'build.log').write_text(build.stdout);build.check_returncode()
    specifications=[('fullrange',16,256),('fullrange',16,4096),('cancellation',16,4096),('tail',5,4095),('negative_edge',16,256),
                    ('fullrange',35,17),('negative_edge',5,1),('fullrange',5,3)]
    records=[]
    for family,M,N in specifications:
        fixture=out/f'fixture_{family}_{M}x{N}';generate(fixture,M,N,family,20261103)
        golden=list(struct.unpack('<'+'q'*M,(fixture/'golden.i64le').read_bytes()))
        for L in (4,8,12):
            dag=manifest(M=M,N=N,L=L)
            keys=[[n['start'],n['terms']] for n in dag['checkpoint_graph']]
            for mode in ('M0_DATA_ONLY','M1_MATCHED_CHECK_COMPUTE_BYPASS','CHECK_ONLY_HEALTHY','P0_FULL'):
                # Separate controlled correction proves feedback affects the
                # dependent arithmetic, without adding Monte Carlo samples.
                inject=mode=='P0_FULL'
                case=f'{family}_{M}x{N}_L{L}_{mode}'
                command=[str(binary),'--fixture',str(fixture),'--M',str(M),'--N',str(N),'--L',str(L),'--mode',mode]
                if inject:command.append('--inject-single-control')
                run=subprocess.run(command,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                (out/(case+'.log')).write_text(run.stdout)
                if run.returncode:raise AssertionError(f'{case}: exit={run.returncode}, see log')
                lines=[s for s in run.stdout.splitlines() if s.startswith('HOST_SEQUENCE_CONTROL_RESULT ')]
                assert len(lines)==1 and 'PIEC_GEMV_RESULT ' not in run.stdout
                result=json.loads(lines[0].split(' ',1)[1])
                assert result['status']=='PASS' and not result['native_gem5']
                assert result['values']==golden
                assert result['valid_DATA_products']==M*N
                expectedkeys=[] if mode=='M0_DATA_ONLY' else keys
                assert result['checkpoint_graph_keys']==expectedkeys,(case,'independent graph mismatch')
                assert result['checkpoints']==len(expectedkeys)*((M+3)//4)
                if mode!='M0_DATA_ONLY':assert result['valid_CHECK_products']==((M+3)//4)*4*N
                if mode in ('CHECK_ONLY_HEALTHY','P0_FULL'):
                    assert result['PASS']+result['CORRECTED']==result['checkpoints']
                    assert result['CORRECTED']==int(inject) and result['alarms']==int(inject)
                    assert result['DUE']==0 and result['unmaterializable']==0
                result.pop('values');result.pop('checkpoint_graph_keys')
                result['checkpoint_graph_key_sha256']=hashlib.sha256(canonical(expectedkeys).encode()).hexdigest()
                result['case']=case;records.append(result)
    assert sha(CAMPAIGN/'workloads/piec_gemv.cpp')==source_hash,'guest source changed during the gate; rerun it'
    receipt=dict(status='PASS_HOST_GUEST_COMMAND_SCHEDULE_CONTROL',native_gem5=False,timing_validated=False,
        model='same guest schedule, native AP/AAP functional interpreter, independent fixture gold and checkpoint DAG',
        cases=len(records),records=records,binary_sha256=sha(binary),new_monte_carlo_samples=0,
        source_sha256=source_hash)
    (out/'guest_sequence_validation.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='records'},indent=2))

if __name__=='__main__':main()
