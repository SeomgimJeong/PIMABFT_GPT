"""Deterministic independent PIM proof and full-owner validation receipts."""
from collections import Counter
import csv
from datetime import datetime
import hashlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import time
from . import model
from .experiment import measure


def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")


def determinant(a,b,c):
    return a[0]*b[1]*c[2]+a[1]*b[2]*c[0]+a[2]*b[0]*c[1]-a[2]*b[1]*c[0]-a[1]*b[0]*c[2]-a[0]*b[2]*c[1]


def run(folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    started=time.monotonic()
    h=model.columns(61)
    ds=[determinant(*v) for v in combinations(h,3)]
    assert len(ds)==41664 and all(ds)
    save(folder/"code_proof.json",dict(status="PASS",G=61,r=3,C=[[i**a for a in range(3)] for i in range(1,62)],
        H=[list(v) for v in h],augmented_triples=len(ds),singular_triples=0,
        minimum_absolute_determinant=min(map(abs,ds)),arithmetic="arbitrary precision exact determinant",
        consequence="Any one output symbol correctable; any two output symbol errors rejected by radius-one exact decoder",
        physical_qualification="Not established by rank; logical whole-coordinate owner supports recorded separately"))
    with (folder/"permanent_lane_validation.csv").open("w",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["mapping","M","K","fixture","seed","lane","mode","bit","exact_accepted","due","wrong_accepted","max_Qdata_plus_Qcheck","updates","resets"])
        count=0
        for mapping in ("identity","permuted"):
            for seed,fixture in enumerate(("dense","sparse90","alternating"),20261027):
                prepared=model.prepare(122,64,fixture,seed,mapping)
                modes=[("product_stuck0",0),("product_sign_inversion",0),
                       ("accumulator_selected_bit_stuck0",0),("accumulator_selected_bit_stuck1",0),
                       ("accumulator_selected_bit_stuck0",21),("accumulator_selected_bit_stuck1",21)]
                for lane in range(64):
                    for mode,bit in modes:
                        result=model.execute(prepared,"persistent_lane",lane=lane,mode=mode,bit=bit)
                        independent=model.execute(prepared,"persistent_lane",lane=lane,mode=mode,bit=bit,independent=True)
                        assert result==independent
                        assert result["exact_accepted"]==1 and result["due"]==result["wrong_accepted"]==0
                        q=max(v["Q_data"]+v["Q_check"] for v in result["groups"])
                        assert q<=1
                        writer.writerow([mapping,122,64,fixture,seed,lane,mode,bit,
                            result["exact_accepted"],result["due"],result["wrong_accepted"],q,result["updates"],result["resets"]])
                        count+=1
    assert count==2304
    negative=[]
    for mapping,fixture,lane,mode,expected in (
        ("shared_checker","basis",63,"product_stuck0","wrong_accepted"),
        ("shared_data_checker","basis",0,"product_stuck0","wrong_accepted"),
        ("time_reused","zero",0,"accumulator_selected_bit_stuck1","due")):
        prepared=model.prepare(61,64,fixture,1,mapping)
        result=model.execute(prepared,"persistent_lane",lane=lane,mode=mode,bit=0)
        assert result==model.execute(prepared,"persistent_lane",lane=lane,mode=mode,bit=0,independent=True)
        assert result[expected]==1
        negative.append(dict(mapping=mapping,fixture=fixture,lane=lane,mode=mode,result=result,
                             classification="outside one-output-symbol owner support; expected boundary witness"))
    save(folder/"negative_owner_controls.json",negative)
    receipt=measure(dict(M=61,K=64,panel="accumulator_iid"))
    receipt["storage_exposure"]=measure(dict(M=61,K=64,panel="storage_iid"))
    save(folder/"width_and_exposure_receipt.json",receipt)
    src=Path(__file__).parent
    save(folder/"validation_summary.json",dict(status="PASS",elapsed_seconds=time.monotonic()-started,
        exact_augmented_triples=41664,permanent_lane_records=count,
        independently_replayed_records=count+len(negative),negative_owner_controls=len(negative),
        source_hashes={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(src.glob("*.py"))},
        limitations=["Software MODEL only", "IDEAL_WIDE_CHECK; native limb/carry route and scheduling OPEN",
                     "Enumerated owners are not independent devices or reliability samples"]))
    print(f"PIM validation PASS: {count} full-GEMV lane records, {len(negative)} negative controls, 41664 exact augmented triples")


if __name__=="__main__":
    run(sys.argv[1] if len(sys.argv)>1 else "validation/pim")
