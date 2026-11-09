"""Actual clean/hard-lane, storage/compute and full reporting pipeline gates."""
import argparse
import time

from sec_common import *
from validation import run_reference,broken
import campaign
import audit


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'chunks').mkdir();cache=a.output/'fixtures';start=time.monotonic()
    split,paths=input_check(a.data);binary=ROOT/'build/kernel';hard_cells=0;independent_cells=0
    for module in split['modules']:
        row=split['records']['confirmation'][module][0];fp,mp,b=fixture(str(a.data),str(cache),module,row)
        w,xs,ys=arrays(str(a.data),module);x=xs[row];y=ys[row]
        assert np.array_equal(w.astype(np.int64)@x.astype(np.int64),y)
        with session(binary,fp,mp) as query:
            query(storage_command([],[]))
            for lane in range(64):
                rows=query(trial_command(lane,[]),42)
                assert all(not r['extra']['SEC'] and not r['counts'][2] and not r['counts'][4] for r in rows)
                hard_cells+=len(rows)
        print('actual clean/H1 gate passed '+module,flush=True)
    # Independent full-update reference on actual 4K arrays: normal, CHECK limb,
    # DATA, W, shared x, storage+compute and tail controls; both short/long reset.
    module=split['modules'][0];row=split['records']['confirmation'][module][0]
    fp,mp,b=fixture(str(a.data),str(cache),module,row);w,xs,ys=arrays(str(a.data),module);x=xs[row]
    _,digits=prepare_module(a.data,cache/'modules',module);k=next(i for i,v in enumerate(x) if v)
    cases=[([k*8+7],[],[],0,4096),([],[k*8+7],[],62,4096),
           ([k*8+7],[k*8+7],sorted(rng('actual_overlap').sample(range(E),141)),63,4096),
           ([],[],[66*512*32+31],62,4096),([],[],[(66*67+20)*512*32+31],20,64),
           ([k*8+7],[k*8+7],[31],1,64)]
    with session(binary,fp,mp) as query:
        for ws,xsites,sites,lane,L in cases:
            storage=dict(query(storage_command(ws,xsites))['storage_delta'])
            expected=independent_storage_for_gate(w,x,ws,xsites)
            assert storage==expected
            rows=query(trial_command(lane,sites,(L,)),6)
            for r in rows:
                ref=run_reference(w,x,digits,ws,xsites,sites,L,lane,r['mode'])
                assert r['counts']==ref['counts'] and r['extra']==ref['extra'],(ws,xsites,L,r,ref)
                v,m=row_scores(r,storage,int(b['Q']))
                prepared=(sum(z*z for z in storage.values()),sorted(((abs(z),i) for i,z in storage.items()),reverse=True))
                for policy in POLICIES:
                    independent=audit.independent_numeric(storage,r['extra'][policy],int(b['Q']),policy=='SEC' and r['counts'][2]>0,policy=='SEC' and r['counts'][4]>0,prepared)
                    assert m[policy]==independent
                independent_cells+=1
            if xsites and not ws and not sites:
                assert storage and rows[0]['counts'][0]==0 and not rows[0]['extra']['SEC'],'shared-x SDC must survive'
    # Eight independent roots across all storage classes, all p/L/mode/policies.
    # This separate smoke run does not enter the full estimator or alter config.json.
    saved_n=CONFIG['draws_per_storage_class'];CONFIG['draws_per_storage_class']=2
    try:
        receipts=[];begin=time.monotonic()
        for kind in CLASSES:
            r=campaign.run_chunk((str(a.data),str(a.output),str(cache),split,kind,0,2,str(binary)));receipts.append(r)
        atomic(a.output/'chunks.json',receipts);campaign.summarize(a.output,receipts)
        result=audit.audit(a.output,a.data,split,1)
        pilot=dict(root_draws=8,numeric_leaves=result['numeric_leaves'],elapsed_seconds=time.monotonic()-begin,
                   raw_compressed_bytes=sum((a.output/'chunks'/r['file']).stat().st_size for r in receipts),independent_audit='PASS')
    finally:CONFIG['draws_per_storage_class']=saved_n
    for path,h in paths.items():assert sha(path)==h
    result=dict(status='PASS',verified_at=now(),actual_clean_H0_H1_cells=hard_cells,all_six_W_all_64_lanes_all_five_hard_modes=True,
                actual_independent_full_update_cells=independent_cells,shared_x_zero_syndrome_SDC_control=True,
                full_pipeline_pilot=pilot,elapsed_seconds=time.monotonic()-start,binary_sha256=sha(binary))
    atomic(a.output/'ACTUAL_GATE.json',result);print(json.dumps(result,indent=2))


def independent_storage_for_gate(w,x,ws,xs):
    # Dense reference is reserved for gates; production/audit use sparse updates.
    delta=broken(w,ws).astype(np.int64)@broken(x,xs).astype(np.int64)-w.astype(np.int64)@x.astype(np.int64)
    return {r:int(v) for r,v in enumerate(delta) if v}


if __name__=='__main__':main()
