"""Build and verify high-F coverage, bounded retry law and raw-OFF baseline."""
import importlib.util
import json
import math
from pathlib import Path
import random
import struct
import subprocess
import tempfile
from unittest.mock import patch

import highp
from highp import ROOT,base,low,PS,G,L,EXPOSURE,SITES_PER,NUMERIC,METRICS,binomial,trial,scores
import highp_audit as independent


def build():
    path=ROOT/'build';path.mkdir(exist_ok=True);binary=path/'kernel'
    command=['g++','-O3','-std=c++17',str(ROOT/'kernel.cpp'),'-o',str(binary)]
    subprocess.run(command,check=True)
    d=dict(status='PASS',command=command,binary_sha256=base.sha_file(binary),source_sha256=base.sha_file(ROOT/'kernel.cpp'),
           compiler=subprocess.check_output(['g++','--version'],universal_newlines=True).splitlines()[0])
    base.atomic(path/'BUILD_RECEIPT.json',d);return binary


def synthetic_fixture(path):
    c,K=base.code(G);hs=c['base128_limb_counts'];groups=base.exposure(G)['groups'];fields=G+sum(hs)
    blocks=base.np.zeros((groups,fields,512),dtype='<i4')
    for group in range(groups):
        valid=min(G,4096-group*G);blocks[group,:valid,:]=8
        offset=G
        for a,h in enumerate(hs):
            R=int(K[a,:valid].sum())
            for b in range(h):
                digit=(R>>(7*b))&127 if b<h-1 else R>>(7*b)
                blocks[group,offset+b,:]=digit*8
            offset+=h
    with Path(path).open('wb') as f:
        f.write(struct.pack('<9I',0x50494d31,4096,4096,G,groups,*hs,fields));f.write(K.astype('<i8').tobytes())
        f.write(blocks.tobytes());f.write(base.np.full(4096,4096,dtype='<i8').tobytes())
    return blocks,K,hs


def kernel_checks(binary):
    spec=importlib.util.spec_from_file_location('old_literal',ROOT.parent/'2026-11-08_pim_secded_retry/actual_gate.py')
    literal=importlib.util.module_from_spec(spec);spec.loader.exec_module(literal)
    count=0
    with tempfile.TemporaryDirectory() as temp:
        fixture=Path(temp)/'fixture.bin';blocks,K,hs=synthetic_fixture(fixture);events=Path(temp)/'events.txt'
        with low.previous.kernel_session(binary,fixture) as query:
            for F in (0,2,7,34,77,146):
                sites=sorted(random.Random(F+20261109).sample(range(EXPOSURE),F));events.write_text(''.join(str(x)+'\n' for x in sites))
                references=base.execute_case(binary,fixture,events,7,[L])
                for mi,mode in enumerate(base.MODES):
                    ref=next(x for x in references if x['hard_mode']==mode)
                    first=query('first',L,mi,7,*sites)
                    assert first['raw_delta']==ref['root_delta']['M1'] and first['delta']==ref['root_delta']['M2']
                    assert len(first['failed'])==ref['due'] and first['corrected']==ref['patch'];count+=1
            for mi in range(6):
                for group in (0,67):
                    for sites in ([],[0],[0,512*32],[31,512*32+31]):
                        ref=literal.reference_checkpoint(blocks,K,hs,G,L,mi,7,group,0,sites)
                        single=query('retry',L,mi,7,group,0,0,*sites)
                        batch=query('many',L,mi,7,0,1,group,0,len(sites),*sites)[0]
                        slow=query('many',L,mi,7,1,1,group,0,len(sites),*sites)[0]
                        assert ref==single==batch==slow;count+=1
    return count


class ForcedLast:
    def random(self):return .5
    def sample(self,population,n):return list(population[-n:])


def fake(command,L,mode,lane,*args):
    if command=='first':
        return dict(raw_delta=[[0,600],[G,800]],delta=[[0,60],[G,80]],
                    failed=[[0,0,2,[[0,60]]],[1,0,2,[[0,80]]]],corrected=0)
    assert command=='many';literal,n,*fields=args;out=[]
    for i in range(n):
        group,segment,count=fields[:3];sites=fields[3:3+count];fields=fields[3+count:]
        out.append(dict(state=2 if sites else 0,delta=[[0,90]] if sites else []))
    assert not fields;return out


def tests():
    assert [binomial(EXPOSURE,p)['Fmax'] for p in PS]==[13,34,146]
    for p in PS:
        d=binomial(EXPOSURE,p);assert math.isclose(sum(d['weights'])+d['tail'],1,abs_tol=1e-14)
        assert d['tail']<=1e-12
    draw=dict(g=G,F=2,hard_lane=7,soft_sites=[1,2],draw_key='forced-highp-control')
    checks=0
    with patch.object(highp,'rng',lambda *args:ForcedLast()):
        record=trial(fake,draw,'product_zero',1000000);v,m=scores(record);a,am,n=independent.record_scores(record,1000000)
        assert base.np.allclose(v,a,rtol=5e-10,atol=1e-26);assert base.np.array_equal(m,am);checks+=n
        for ip,p in enumerate(PS):
            q1=binomial(2*SITES_PER,p)['positive'];q2=binomial(SITES_PER,p)['positive']
            independent.close(v[1,ip,METRICS.index('final_due')],q1,'forced first DUE')
            independent.close(v[2,ip,METRICS.index('final_due')],q1*q2,'forced second DUE')
            independent.close(v[1,ip,METRICS.index('SSE')],q1*6400,'forced first numeric mean')
            independent.close(v[2,ip,METRICS.index('relative_L2')],q1*q2*.08,'forced second numeric mean')
            independent.close(v[0,ip,METRICS.index('SSE')],1000000,'raw OFF is not decoded no-retry')
    # Deterministic distribution diagnostic, independent from forced-outcome controls.
    counts=[]
    for i in range(2500):
        nodes,_=highp.retry_nodes(1000,'0.077',('distribution-control',i))
        counts.extend(n['F'] for n in nodes if n['F'])
    assert abs(sum(counts)/len(counts)-77)<.6
    return checks


def main():
    binary=build();numeric=tests();native=kernel_checks(binary)
    result=dict(status='PASS',first_Fmax=[13,34,146],numerical_control_checks=numeric,
                synthetic_native_and_independent_literal_cases=native,
                raw_OFF_vs_decoded_baseline_verified=True,batched_vs_single_vs_literal_verified=True,
                zero_positive_analytic_retry_probabilities_and_means=True,
                conditional_positive_binomial_distribution_checked=True,
                binary_sha256=base.sha_file(binary),config_sha256=base.sha_file(ROOT/'config.json'))
    base.atomic(ROOT/'VALIDATION.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
