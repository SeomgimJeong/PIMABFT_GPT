#!/usr/bin/env python3
"""Offline publication hash/coverage/denominator audit; no model or simulation."""
import argparse
import csv
from datetime import datetime,timezone,timedelta
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
NUMERIC=('SSE','absolute_L2','relative_L2','NMSE','Linf')


def load(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def rows(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
def close(a,b,what):
    if not math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-12):raise AssertionError((what,a,b))
def denominators(rr):
    for r in rr:
        ret=float(r['returned_probability']);due=float(r['DUE_probability'] or 0);cov=float(r['covered_mass'])
        close(ret+due,cov,'coverage');close(float(r['wrong_return_probability'])+float(r['exact_return_probability']),ret,'returned partition')
        assert 0<=ret<=1+2e-12 and 0<=due<=1+2e-12
        cuts=[float(r['returned_AND_relative_L2_le_{}pct'.format(k)]) for k in (1,2,3)]
        assert all(-2e-12<=v<=ret+2e-12 for v in cuts) and cuts==sorted(cuts)
        for key in NUMERIC:
            val=float(r['mean_'+key+'_covered']);accepted=float(r['accepted_mean_'+key] or 0);rejected=float(r['DUE_raw_mean_'+key] or 0)
            close(val,ret*accepted+due*rejected,'numeric denominator '+key)


def verify(root=HERE):
    root=Path(root).resolve();checks=load(root/'FILE_SHA256.json')
    for name,h in checks.items():assert sha(root/name)==h,'publication bytes changed: '+name
    resolutions=load(root/'SOURCE_INPUT_BINDINGS.json')
    for rel,h in resolutions['repository_sources'].items():assert sha(REPO/rel)==h,'executed source changed: '+rel
    sec=root/'PIM_SEC62_STORAGE_COMPUTE_DONE';high=root/'PIM_G61_HIGHP_DONE'
    for p,expected in ((sec,500),(high,9261)):
        receipt=load(p/'run_receipt.json');audit=load(p/'independent_audit.json');done=load(p/'COMPLETED.json');inventory=load(p/'chunks.json')
        assert receipt['status']==done['status']=='DONE' and audit['status']=='PASS'
        assert len(inventory)==audit['chunks']==expected
        assert sha(p/'summary.csv')==receipt['summary_sha256']
        for name,h in load(p/'REPORT_HASHES.json').items():assert sha(p/name)==h,'original report hash mismatch'
        field='audit_sha256' if p==sec else 'independent_audit_sha256'
        assert sha(p/'independent_audit.json')==receipt[field]
        assert receipt['fixture_cache_removed_after_success'] is True
    sr=rows(sec/'summary.csv');sc=rows(sec/'summary_by_storage.csv');hr=rows(high/'summary.csv')
    assert len(sr)==1008 and len(sc)==5040 and len(hr)==54
    expected={(str(L),mode,policy,p) for L in (64,128,256,512,1024,2048,4096)
              for mode in ('none','product_zero','product_negate','ACC_bit0_stuck0','ACC_bit0_stuck1','ACC_sign_stuck1')
              for policy in ('M0','RAW','SEC') for p in ('0','1e-12','1e-11','1e-10','1e-9','1e-8','1e-7','1e-6')}
    assert {(r['L'],r['hard_mode'],r['policy'],r['p_op']) for r in sr}==expected
    assert len({(r['L'],r['hard_mode'],r['policy'],r['p_op'],r['storage_scope']) for r in sc})==5040
    assert sr==[r for r in sc if r['storage_scope']=='ALL']
    denominators(sc);denominators(hr)
    si={(r['L'],r['hard_mode'],r['policy'],r['p_op'],r['storage_scope']):r for r in sc}
    for r in sr:
        parts=[si[r['L'],r['hard_mode'],r['policy'],r['p_op'],k] for k in ('NONE','W_ONLY','X_ONLY','BOTH')]
        for name in ('wrong_return_probability','exact_return_probability','returned_probability')+tuple('mean_'+k+'_covered' for k in NUMERIC):
            close(float(r[name]),math.fsum(float(x['storage_class_mass'])*float(x[name]) for x in parts),'storage weighted '+name)
        if r['policy']=='SEC':
            for name in ('DUE_probability','miscorrection_probability'):
                close(float(r[name]),math.fsum(float(x['storage_class_mass'])*float(x[name]) for x in parts),'storage weighted '+name)
        else:assert not r['DUE_probability'] and not r['DUE_cluster_SE']
    hi={(r['hard_mode'],r['policy'],r['p_eff']):r for r in hr}
    assert len(hi)==54
    for r in hr:
        assert r['g']=='61' and r['L']=='4096' and r['first_draws_per_F']=='2000'
        if r['policy']=='RAW_NO_CORRECTION':assert not r['DUE_probability'] and r['DUE_scope']=='NOT_APPLICABLE_NO_DETECTOR'
        if r['policy']=='SECDED_RETRY_ONCE':assert float(hi[r['hard_mode'],'SECDED_RETRY_TWICE',r['p_eff']]['DUE_probability'])<=float(r['DUE_probability'])+2e-12
    sec_chunks=load(sec/'chunks.json');high_chunks=load(high/'chunks.json')
    assert sum(r['n'] for r in sec_chunks)==8000 and sum(r['n'] for r in high_chunks)==294000
    assert all(sum(r['n'] for r in sec_chunks if r['storage_class']==k)==2000 for k in ('NONE','W_ONLY','X_ONLY','BOTH'))
    assert all(sum(r['n'] for r in high_chunks if r['F']==F)==2000 for F in range(147))
    return dict(status='PASS',verified_at=datetime.now(timezone(timedelta(hours=9))).isoformat(),
                published_files=len(checks),executed_repository_sources=len(resolutions['repository_sources']),
                SEC62=dict(chunks=500,independent_roots=8000,unconditional_rows=1008,rows_including_storage_classes=5040),
                G61_HIGHP=dict(chunks=9261,first_draws=294000,rows=54),
                exact_completion_and_original_report_hashes=True,coverage_numeric_denominators_and_storage_weighting=True,
                raw_leaf_audit_scope='Completed original independent audits, hash-linked; raw chunks not re-read or decoder-replayed during publication.',
                new_simulation_draws=0)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=HERE);p.add_argument('--write',action='store_true');a=p.parse_args();result=verify(a.root)
    if a.write:(a.root/'PUBLICATION_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
