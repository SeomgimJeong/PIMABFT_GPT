"""Bounded actual-input numerical/legacy/two-retry gate; no new trial draws."""
import argparse
import gzip
import json
import time
from pathlib import Path

from engine import ROOT,base,previous,upstream,replay,aggregate_row,METRICS,POLICIES
from campaign import gold_norm
import audit


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('one-retry-run','draws','data','output'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
    with gzip.open(str(a.draws),'rt') as f:draws=[json.loads(s) for s in f]
    refs=base.load(a.one_retry_run/'chunks.json');count=checks=0
    for g in base.GS:
        idx=next(i for i,d in enumerate(draws) if d['g']==g and d['F']==2)
        draw=draws[idx];receipt=refs[idx//8];source=a.one_retry_run/'chunks'/receipt['file']
        assert base.sha_file(source)==receipt['sha256']
        with gzip.open(str(source),'rt') as f:records=[json.loads(s) for s in f]
        chosen={r['L']:r for r in records if r['draw_key']==draw['draw_key'] and r['mode']=='none'}
        fixture=a.output/'fixture.bin';_,binding=base.prepare_fixture(a.data,a.output/'R_cache',draw['module'],draw['array_row'],g,fixture)
        Q=int(binding['gold_squared_norm']);assert gold_norm(a.data,draw['module'],draw['array_row'])==Q
        with previous.kernel_session(a.one_retry_run/'kernel',fixture) as query:
            for L in (64,512,4096):
                for mode in ('none','product_zero','ACC_sign_stuck1'):
                    old=next(r for r in records if r['draw_key']==draw['draw_key'] and r['L']==L and r['mode']==mode)
                    assert old['fixture_sha256']==binding['fixture_sha256']
                    row=replay(query,old,draw,Q);v,m=aggregate_row(row);t,m2,n=audit.row_totals(row)
                    assert base.np.allclose(v,t,rtol=3e-10,atol=1e-28)
                    two=upstream.replay(query,old,draw,Q)
                    for ip,p_eff in enumerate(base.PS):
                        for k in previous.BINARY_METRICS:
                            audit.close(v[1,ip,METRICS.index(k)],old['estimates'][POLICIES[1]][p_eff][k],'actual one retry')
                            audit.close(v[2,ip,METRICS.index(k)],two[p_eff][k],'actual two retries')
                    base.atomic(a.output/'g{}_L{}_{}.json'.format(g,L,mode),row);count+=1;checks+=n
        fixture.unlink()
    result=dict(status='PASS',actual_input_cells=count,numeric_leaf_checks=checks,first_draws_reused=3,
                source='g13/29/61 frozen F2 first draw; L64/512/4096; H0/product_zero/ACC_sign_stuck1',
                first_and_second_retry_binary_parity=True,independent_delta_SSE_Q_binomial_checks=True,
                elapsed_seconds=time.monotonic()-start,binary_sha256=base.sha_file(a.one_retry_run/'kernel'))
    base.atomic(a.output/'ACTUAL_GATE.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
