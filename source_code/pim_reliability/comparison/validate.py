"""Deterministic numerical, nested-retry and saved-summary controls."""
from contextlib import contextmanager
import csv
import json
import math
from pathlib import Path
import tempfile
import importlib.util
from unittest.mock import patch

import engine
from engine import base,previous,upstream,replay,aggregate_row,POLICIES,METRICS,NUMERIC
from campaign import summary,report
import audit
spec=importlib.util.spec_from_file_location('retry2_smoke',upstream.ROOT/'smoke.py')
control=importlib.util.module_from_spec(spec);spec.loader.exec_module(control)
fake_kernel,LastSites=control.fake_kernel,control.LastSites


def main():
    checked=0
    for delta,due,Q,E in [([[0,3],[1,4]],False,100,25),([[0,3],[1,4]],True,100,25),
                          ([[4095,-2**70]],False,10**12,2**140),([],False,123,0)]:
        m=engine.numeric(delta,due,Q);assert int(m['SSE'])==E
        assert m['accepted_exact']==(not due and E==0)
        audit.scalar(m,Q);checked+=1
    try:engine.numeric([],False,0)
    except RuntimeError:pass
    else:raise AssertionError('zero reference norm must fail')
    with tempfile.TemporaryDirectory() as temp,patch('random.Random',LastSites):
        root=Path(temp);(root/'chunks').mkdir();receipts=[]
        for g in base.GS:
            for F in range(8):
                sums=base.np.zeros((7,6,3,4,len(METRICS)));maxes=base.np.zeros((7,6,3,len(NUMERIC)))
                draw=dict(g=g,F=F,hard_lane=7,soft_sites=list(range(F)),draw_key='numeric-{}-{}'.format(g,F),
                          module='synthetic',array_row=0)
                for il,L in enumerate(base.LS):
                    for im,mode in enumerate(base.MODES):
                        old=previous.trial(fake_kernel(g),draw,L,im,1000000)
                        old.update(g=g,L=L,F=F,mode=mode,hard_lane=7,fixture_sha256='synthetic')
                        row=replay(fake_kernel(g),old,draw,1000000)
                        values,maximum=aggregate_row(row);independent,imax,n=audit.row_totals(row)
                        assert base.np.allclose(values,independent,rtol=3e-10,atol=1e-28)
                        assert base.np.array_equal(maximum,imax)
                        two=upstream.replay(fake_kernel(g),old,draw,1000000)
                        for ip,p in enumerate(base.PS):
                            for k in previous.BINARY_METRICS:
                                audit.close(values[1,ip,METRICS.index(k)],old['estimates'][POLICIES[1]][p][k],'old once '+k)
                                audit.close(values[2,ip,METRICS.index(k)],two[p][k],'upstream twice '+k)
                            for k in ('retry_group_mac_updates','retry_wave_mac_updates','retry_group_mac_updates_squared','retry_wave_mac_updates_squared'):
                                audit.close(values[2,ip,METRICS.index(k)],two[p].get(k,0),k)
                        sums[il,im]=values;maxes[il,im]=maximum;checked+=n
                name='g{}_F{}.npz'.format(g,F);path=root/'chunks'/name
                base.np.savez_compressed(str(path),totals=sums,maxes=maxes)
                receipts.append(dict(g=g,F=F,draws=1,stats=name,stats_sha256=base.sha_file(path)))
        rows=summary(root,receipts,expected_per_F=1);assert len(rows)==1512
        report(root,rows)
        assert any(r['mean_relative_L2_covered']>0 for r in rows)
        assert any(r['DUE_raw_mean_relative_L2'] is not None for r in rows)
        assert any(r['accepted_mean_relative_L2']>0 for r in rows)
    receipt=dict(status='PASS',numerical_leaf_checks=checked,summary_rows=1512,
                 exact_integer_SSE_large_integer_and_zero_norm_controls=True,
                 first_retry_seed_and_binary_parity=True,two_retry_forced_DUE_and_partial_preservation=True,
                 independent_Decimal_and_saved_delta_reconstruction=True,
                 cumulative_work_second_moments=True,source_sha256=base.sha_file(Path(__file__)))
    base.atomic(engine.ROOT/'VALIDATION.json',receipt);print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
