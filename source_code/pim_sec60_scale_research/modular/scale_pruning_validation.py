#!/usr/bin/env python3
"""Directed synthetic validation of the new offline pruning certificate."""
from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform

import scale_pruning_certificate as cert
import scale_byte_certificate as base
from scale_byte_validation import ambiguity


def empty_trace(length=8):
    return {"weights":[[0]*length for _ in range(60)],
            "scales":[[0]*(length//8) for _ in range(60)],
            "block_size":8,"signs":[1,-1]*30}


def fixtures():
    zero=empty_trace(); zero["weights"][0][:2]=[3,1]
    narrow=copy.deepcopy(zero); narrow["scales"][0]=[1]
    gcd=empty_trace(); gcd["weights"][0][:2]=[127,126]; gcd["scales"][0]=[2]
    competitors=empty_trace()
    competitors["weights"][0][:4]=[127,127,127,126]; competitors["scales"][0]=[3]
    competitors["weights"][1][:4]=[3]*4; competitors["scales"][1]=[128]
    bit=empty_trace()
    bit["weights"][0]=[85]*7+[84]; bit["scales"][0]=[3]
    bit["weights"][1]=[2]*8; bit["scales"][1]=[128]
    check=empty_trace(); check["weights"][0][:4]=[127,127,127,126]; check["scales"][0]=[1]
    suffix=empty_trace(16)
    suffix["weights"][0][:2]=[3,1]; suffix["weights"][0][8]=1; suffix["scales"][0]=[0,2]
    return [("intended_zero",zero),("narrow_range",narrow),("row_gcd",gcd),
            ("all_competitors_excluded",competitors),("bit_and_byte",bit),
            ("CHECK0_ambiguity",check),("nonzero_other_block",suffix)]


def exercise(trace, modulus, activations):
    encoded=base.validate_trace(trace,modulus)
    summary=Counter()
    byte_cert=cert.certify_trace(trace,modulus,"scale_byte")["status"]=="CERTIFIED"
    bit_cert=cert.certify_trace(trace,modulus,"scale_bit")["status"]=="CERTIFIED"
    for x in activations:
        words=[sum(w*a for w,a in zip(row,x)) for row in encoded[0]+encoded[1]]
        gold=tuple(words[:60])
        for lane in range(60):
            for block_index,scale in enumerate(trace["scales"][lane]):
                row=trace["weights"][lane][8*block_index:8*(block_index+1)]
                dot=sum(w*a for w,a in zip(row,x[8*block_index:8*(block_index+1)]))
                if dot==0:
                    summary["masked_or_unchanged"]+=256
                    continue
                for new in range(256):
                    error=(new-scale)*dot
                    if not error:
                        summary["masked_or_unchanged"]+=1
                        continue
                    observed=words.copy(); observed[lane]+=error
                    assert base.MIN32<=observed[lane]<=base.MAX32
                    candidates=base.physical_candidates(observed,encoded,modulus)
                    assert gold in candidates
                    is_bit=(new^scale).bit_count()==1
                    if byte_cert or (bit_cert and is_bit):
                        assert candidates=={gold}
                    summary["nonmasked_faults"]+=1
                    summary["CORRECTED" if len(candidates)==1 else "DUE"]+=1
                    summary["blind_nonzero"]+=error%modulus==0
                    summary["scale_bit_cases"]+=is_bit
    summary["wrong_DATA"]=0
    return dict(summary)


def main():
    cases=[]; totals=Counter(); improvements=[]
    for name,trace in fixtures():
        length=len(trace["weights"][0])
        xs=[[0]*length,[-128]*length,[127]*length,
            ([-43,47,0,0,0,0,0,0]+[127]*8)[:length],
            ([-43,0,0,47,0,0,0,0]+[-128]*8)[:length]]
        for modulus in base.MODULI:
            by_class={}
            for fault_class in ("scale_byte","scale_bit"):
                old=base.certify_trace(trace,modulus,fault_class)
                new=cert.certify_trace(trace,modulus,fault_class)
                if old["status"]=="CERTIFIED":
                    assert new["status"]=="CERTIFIED"
                if old["status"]=="NO_CERTIFICATE" and new["status"]=="CERTIFIED":
                    improvements.append({"fixture":name,"modulus":modulus,"fault_class":fault_class})
                by_class[fault_class]={"previous_status":old["status"],"new":new}
            result=exercise(trace,modulus,xs)
            totals.update(result)
            cases.append({"name":name,"modulus":modulus,"certificates":by_class,"counts":result})
    required={"intended_zero","narrow_range","row_gcd","all_competitors_excluded","bit_and_byte","nonzero_other_block"}
    assert required <= {r["fixture"] for r in improvements}
    # New CHECK-only competitor: unique possible DATA location is insufficient.
    trace=dict(fixtures())["CHECK0_ambiguity"]
    encoded=base.validate_trace(trace,63157)
    x=[-43,0,0,47,0,0,0,0]
    gold=[sum(w*a for w,a in zip(row,x)) for row in encoded[0]+encoded[1]]
    observed=gold.copy(); observed[0]+=63157
    candidates=base.physical_candidates(observed,encoded,63157)
    assert candidates=={tuple(gold[:60]),tuple(observed[:60])}
    assert cert.possible_competitors(0,63157,encoded)==["CHECK0"]
    assert cert.certify_trace(trace,63157)["status"]=="NO_CERTIFICATE"
    check_witness={"L":8,"W_DATA0":trace["weights"][0],"S_DATA0":1,"S_prime":138,
                   "all_other_W_S":0,"X":x,"dot":461,"error":63157,
                   "physical_CHECK":gold[60:],"gold_DATA0":gold[0],"observed_DATA0":observed[0],
                   "only_alternative":"CHECK0","corrected_CHECK0_under_alternative":gold[60]+63157,
                   "surviving_DATA_results":len(candidates),"status":"DUE"}
    controls=[]
    for modulus,kind in ((63157,"scale_byte"),(63157,"scale_bit"),(65521,"scale_bit")):
        trace,_,witness=ambiguity(modulus,kind)
        result=cert.certify_trace(trace,modulus,kind)
        assert result["status"]=="NO_CERTIFICATE"
        controls.append({"modulus":modulus,"fault_class":kind,"status":result["status"],
                         "preserved_existing_DUE_error":witness["error"]})
    # Rest relaxation must contain all genuine correlated outputs.
    rest_checks=0
    for coeffs in itertools.product(range(-2,3),repeat=2):
        for scale in range(4):
            for weight in range(-2,3):
                full=base.row_metadata([scale*weight,*coeffs]); rest=base.row_metadata(list(coeffs))
                for x,xa,xb in itertools.product(range(-2,3),repeat=3):
                    for new in range(4):
                        observed=new*weight*x+coeffs[0]*xa+coeffs[1]*xb
                        valid=full[0]<=observed<=full[1] and (observed%full[2]==0 if full[2] else observed==0)
                        if valid:
                            assert cert.target_may_be_valid(new*weight*x,rest,full)
                        rest_checks+=1
    schema=[]
    for fault_class in ("invalid",None):
        try: cert.certify_trace(empty_trace(),63157,fault_class)
        except ValueError: schema.append(str(fault_class))
        else: raise AssertionError("invalid fault class accepted")
    print(json.dumps({"status":"PASS","scope":"synthetic arithmetic; all-activation sufficient certificate",
                      "actual_trace_runs":0,"improvements":improvements,"total":dict(totals),
                      "cases":cases,"new_CHECK_competitor_DUE":check_witness,"retained_controls":controls,
                      "rest_relaxation_safety_cases":rest_checks,"invalid_fault_classes":schema,
                      "python":platform.python_version(),
                      "source_sha256":{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                       for p in (__file__,cert.__file__,base.__file__) }},indent=2))


if __name__=="__main__":
    main()
