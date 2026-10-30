"""Independent Stage0 gates for the actual EXP30-03 functional backend.

Run after src/backend.py has built its producer and frozen exact code tables.
No native gem5 build, new statistical campaign or historical test mutation.
"""
import argparse
from collections import Counter
from itertools import combinations, product
import hashlib
import gzip
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import resource
import sys
import time

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
sys.path.insert(0,str(HERE))
import new_reference as reference


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")


def load_backend():
    path=CAMPAIGN/"src/backend.py"
    spec=importlib.util.spec_from_file_location("frontier_stage0_backend",path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module


def normalize_decode(result):
    if isinstance(result,dict):
        state=result["status"]
        published=result.get("published",result.get("output"))
        locations=result.get("changed",result.get("locations",()))
    else:
        state,published,locations=result[:3]
    if isinstance(state,int):
        state=("PASS","CORRECTED","DUE")[state]
    return state,tuple(map(int,published)) if published is not None else None,tuple(locations)


def decode_cases(backend,build_dir):
    cases=[]
    expected=[]
    support_count=0
    maximal_minors=0
    repetition=0
    rng=random.Random(2026103003)
    for g,t in product(range(1,9),(2,3)):
        r=2*t
        h=reference.parity_matrix(g,r)
        for selected in combinations(range(g+r),r):
            assert reference.rational_rank([[row[i] for i in selected] for row in h])==r
            maximal_minors+=1
        gold=reference.encode(tuple((i*73)%257-128 for i in range(g)),r)
        cases.append(dict(received=list(gold),g=g,t=t));expected.append(("PASS",gold,()))
        for size in range(1,t+1):
            for support in combinations(range(g+r),size):
                for amplitude in (1,-17,1<<45):
                    bad=list(gold)
                    for j,index in enumerate(support):
                        bad[index]+=amplitude*(1 if j%2==0 else -1)
                    result=reference.decode(tuple(bad),g,r,t)
                    assert result[0]=="CORRECTED" and result[1]==gold
                    assert set(result[2])==set(support)
                    cases.append(dict(received=bad,g=g,t=t));expected.append(result)
                    support_count+=1
                    if g==1:
                        majority=Counter(bad).most_common(1)[0]
                        assert majority[1]>=t+1 and majority[0]==gold[0]
                        repetition+=1
        # Checker-only overload drives a competing t-sparse correction into data0.
        alias=[0]*(g+r)
        for j in range(t+1):
            alias[g+j]=1
        result=reference.decode(tuple(alias),g,r,t)
        assert result[0]=="CORRECTED" and result[1][0]==1
        cases.append(dict(received=alias,g=g,t=t));expected.append(result)
        # Broad out-of-radius controls are decoded without support/gold hints.
        for _ in range(16):
            bad=list(gold)
            for index in rng.sample(range(g+r),t+1):
                bad[index]+=rng.choice((-1,1))*rng.randrange(1,1<<20)
            cases.append(dict(received=bad,g=g,t=t))
            expected.append(reference.decode(tuple(bad),g,r,t))
    if hasattr(backend,"decode_many"):
        actual=backend.decode_many(cases,build_dir)
    else:
        actual=[backend.decode(case["received"],case["g"],case["t"],build_dir) for case in cases]
    assert len(actual)==len(expected)
    for index,(got,want) in enumerate(zip(actual,expected)):
        assert normalize_decode(got)==want,(index,cases[index],got,want)
    return dict(status="PASS",independent_fraction_decode_cases=len(cases),supported_location_amplitude_cases=support_count,
                exact_maximal_minors=maximal_minors,repetition_majority_controls=repetition,
                checksum_only_overload_aliases=16,ragged_actual_groups=list(range(1,9)))


def probe_cases(backend,build_dir):
    fixtures=[([-128],[-128],8),([127],[127],8),([-128],[127],8),([127],[-128],8),
              ([-128,127,-1,3],[-128,127,-1,2],8),([1,-1,1,-1],[1,1,1,1],8),
              ([0,0,0],[0,0,0],8),([-(1<<23),(1<<23)-1,-1],[127,-128,1],24)]
    records=[]
    for architecture in ("full_product_segment","bitplane_segment","bitplane_external_productmerge"):
        for coefficient,x,bits in fixtures:
            for h in ((0,3,7) if architecture=="bitplane_segment" else (0,)):
                spec=dict(architecture=architecture,coefficients=coefficient,x=x,bits=bits,h=h,fault_sites=[])
                expected=reference.field_probe(spec)
                production=backend.probe({**spec,"scalar":False},build_dir)
                assert int(production["output"])==expected["output"],(spec,production,expected)
                n=expected["counts"]["MAJ"]
                fault_sets=[[0],[min(bits-1,n-1)],[n//2],[n-1],sorted({0,n//3,n//2,n-1})]
                for sites in [[],*fault_sets]:
                    faulted={**spec,"fault_sites":sites}
                    literal=reference.field_probe(faulted)
                    got=backend.probe({**faulted,"scalar":False},build_dir)
                    scalar=backend.probe({**faulted,"scalar":True},build_dir)
                    assert int(got["output"])==int(scalar["output"])==literal["output"],(faulted,got,scalar,literal)
                    counts=got.get("counts",got)
                    scalar_counts=scalar.get("counts",scalar)
                    for key in ("MAJ","COPY","NOT","INIT"):
                        assert int(counts.get(key,0))==int(scalar_counts.get(key,0))==literal["counts"].get(key,0),(faulted,key,got,scalar,literal)
                    if "injected" in got:
                        assert got["injected"]==len(sites)
                    records.append(dict(architecture=architecture,bits=bits,K=len(x),h=h,sites=sites,
                                        output=literal["output"],counts=literal["counts"],status="PASS"))
    return dict(status="PASS",independent_literal_accelerated_cases=len(records),cases=records)


def width_bounds():
    """Conservative independent full-return, candidate and final-square bounds.

    Exact RREF maps provide candidate magnitude bounds without presuming a
    healthy return or clipping raw/corrected words. Python computes all values
    with arbitrary precision. These are mathematical required widths; a backend
    representation must be at least this wide or prove tighter reachable bounds.
    """
    rows=[]
    def signed_bits(lo,hi):
        bits=1
        while lo<-(1<<(bits-1)) or hi>=(1<<(bits-1)):
            bits+=1
        return bits
    for g,t in product(range(1,9),(2,3)):
        r=2*t
        sums=[sum((i+1)**j for i in range(g)) for j in range(r)]
        role=[8]*g+[signed_bits(-128*s,127*s) for s in sums]
        for architecture in ("full_product_segment","bitplane_segment","bitplane_external_productmerge"):
            for length in (1,4,256,16384):
                source=max(role)
                raw_bits=source+(0 if architecture=="bitplane_segment" else 8)+(length-1).bit_length()
                # B's external signed bit weights can add255*(2^(b-1))*L,
                # contained by the same source+8+ceil(log2L) bound.
                magnitude=1<<(raw_bits-1)
                sb=[magnitude*(s+1) for s in sums]
                numerator_bits=error_bound=0
                for support,maps in reference.elimination_maps(g,r,t):
                    for coefficients,denominator in maps[:len(support)]:
                        numerator=sum(abs(a)*b for a,b in zip(coefficients,sb))
                        numerator_bits=max(numerator_bits,numerator.bit_length())
                        error_bound=max(error_bound,numerator//denominator)
                candidate_bound=magnitude+error_bound
                check_bound=max(candidate_bound*(s+1) for s in sums)
                # Max full target N=16384; C has signed weight128 per plane.
                contributions=math.ceil(16384/length)*(8*128 if architecture=="bitplane_segment" else 1)
                final_bound=candidate_bound*contributions
                # Largest target M16384, bounding norm-squared accumulation.
                error_square_bound=16384*(2*final_bound)**2
                rows.append(dict(g=g,t=t,architecture=architecture,L=length,source_role_bits=role,
                                 uniform_source_bits=source,raw_signed_bits=raw_bits,
                                 RREF_numerator_magnitude_bits=numerator_bits,
                                 candidate_signed_bits=candidate_bound.bit_length()+1,
                                 full_recheck_signed_bits=check_bound.bit_length()+1,
                                 conservative_final_signed_bits=final_bound.bit_length()+1,
                                 conservative_error_square_unsigned_bits=error_square_bound.bit_length()))
    return dict(status="PASS",scope="conservative full returned words and exact RREF elimination; production adjugate numerators may have a larger common scaling",
                maximum_candidate_signed_bits=max(r["candidate_signed_bits"] for r in rows),
                maximum_error_square_bits=max(r["conservative_error_square_unsigned_bits"] for r in rows),profiles=rows)


def policy_cases(backend,build_dir):
    records=[]
    for g,t,architecture,ell in product(range(1,9),(2,3),
            ("full_product_segment","bitplane_segment","bitplane_external_productmerge"),(1,4,17)):
        r=2*t
        lo=(-128 if architecture=="bitplane_segment" else -16256)*ell
        hi=(127 if architecture=="bitplane_segment" else 16384)*ell
        gold=reference.encode(tuple(lo if i%2 else hi for i in range(g)),r)
        fixtures=[("healthy",gold)]
        for location in (0,g,g+r-1):
            bad=list(gold);bad[location]+=1<<45
            fixtures.append(("supported_high_amplitude",tuple(bad)))
        due=None
        for amplitude in range(2,32):
            bad=list(gold)
            for j in range(t+1):
                bad[j]+=amplitude**(j+1)
            if reference.decode(tuple(bad),g,r,t)[0]=="DUE":
                due=tuple(bad);break
        assert due is not None
        fixtures.append(("DUE_raw_passthrough",due))
        # Alias controls verify behavior, not a claimed physical prevalence.
        for amplitude,label in ((1,"checker_alias_small_wrong_accepted"),(hi+1,"checker_alias_guard_reject")):
            bad=[0]*(g+r)
            for j in range(t+1):
                bad[g+j]=amplitude
            fixtures.append((label,tuple(bad)))
        for label,bad in fixtures:
            state,pub,locations=reference.decode(bad,g,r,t)
            raw=tuple(bad[:g])
            p0=raw if state=="DUE" else pub[:g]
            rejected=state=="CORRECTED" and any(x<lo or x>hi for x in p0)
            p1=raw if rejected else p0
            result=backend.policy_probe(list(bad),g,t,architecture,ell,build_dir)
            assert tuple(result["M1"])==raw and tuple(result["P0"])==p0 and tuple(result["P1"])==p1
            assert result["guard_rejected"]==rejected
            if label=="checker_alias_small_wrong_accepted":
                assert p0[0]==1 and not rejected
            if label=="checker_alias_guard_reject":
                assert rejected and p1==(0,)*g
            if label=="supported_high_amplitude":
                assert p0==gold[:g] and not rejected
            records.append(dict(g=g,t=t,architecture=architecture,L=ell,control=label,state=state,guard_rejected=rejected,status="PASS"))
    return dict(status="PASS",actual_shared_policy_path_cases=len(records),cases=records,
                amplitude_boundary="Some direct decoder/policy unit controls intentionally exceed producer raw-width bounds; no occurrence probability is inferred")


def field_counts(architecture,bits,ell):
    extra=(ell-1).bit_length()
    if architecture=="full_product_segment":
        pw=bits+8;aw=pw+extra
        return dict(MAJ=ell*8*(bits+3*pw)+(ell-1)*3*aw,
            COPY=ell*8*(3*bits+8*pw)+aw+(ell-1)*8*aw,
            NOT=ell*17*pw+(ell-1)*2*aw,
            INIT=1+ell*(bits+8+pw)+ell*8*(3*bits+10*pw+1)+ell*pw+aw+(ell-1)*(10*aw+1))
    if architecture=="bitplane_segment":
        aw=bits+extra
        return dict(MAJ=ell*bits+(ell-1)*3*aw,COPY=ell*3*bits+aw+(ell-1)*8*aw,
                    NOT=(ell-1)*2*aw,INIT=1+ell*(bits+8)+ell*3*bits+aw+(ell-1)*(10*aw+1))
    return dict(MAJ=8*ell*bits,COPY=24*ell*bits,NOT=0,INIT=1+ell*(bits+8)+24*ell*bits)


def whole_attempt_cases(backend,build_dir,out):
    specifications=[]
    architectures=("full_product_segment","bitplane_segment","bitplane_external_productmerge")
    # Clean tiny/ragged populations and tails. These are Stage0 controls, not
    # discovery profiles or statistical reliability samples.
    for architecture,layout,t,(M,N),family in product(architectures,("uniform_width","role_width_model"),(2,3),
            ((4,16),(8,64),(5,17)),("synthetic_fullrange","zero_output")):
        specifications.append(dict(architecture=architecture,M=M,N=N,g=4,code="DEC" if t==2 else "TEC",
                                   L=4,p=0.,layout=layout,input_family=family))
    for architecture,code,L in product(architectures,("DEC","TEC"),(1,4)):
        specifications.append(dict(architecture=architecture,M=5,N=17,g=1,code=code,L=L,p=.0002,
                                   layout="uniform_width",input_family="synthetic_fullrange"))
    for architecture in architectures:
        for family in ("synthetic_fullrange","synthetic_narrow_signed","cancellation","near_zero_output"):
            specifications.append(dict(architecture=architecture,M=5,N=17,g=4,code="DEC",L=4,p=.0002,
                                       layout="uniform_width",input_family=family))
        for family in ("cancellation","near_zero_output"):
            specifications.append(dict(architecture=architecture,M=4,N=16,g=4,code="DEC",L=4,p=.0002,
                                       layout="uniform_width",input_family=family))
        # Endpoint1 is a directed all-MAJ-fault sampler control only.
        specifications.append(dict(architecture=architecture,M=2,N=3,g=None,code="NONE",L=3,p=1.,
                                   layout="native_data_width_no_checks",input_family="synthetic_fullrange"))
        for L in (1,4):
            specifications.append(dict(architecture=architecture,M=5,N=17,g=None,code="NONE",L=L,p=.0002,
                                       layout="native_data_width_no_checks",input_family="synthetic_fullrange"))
    rows=[];due_raw=0;checked_checkpoints=0;fault_endpoint_cases=0
    for index,p in enumerate(specifications):
        t=0 if p["code"]=="NONE" else 2 if p["code"]=="DEC" else 3
        job=dict(job_id=f"validation-{index:04d}",profile=p,t=t,r=2*t,attempts=1,trial_offset=0,
                 seed_namespace="EXP30-03-independent-validation-v1",build_dir=str(build_dir))
        folder=out/"whole_attempt_jobs"/job["job_id"]
        result=backend.run_job(job,folder)
        assert result["status"]=="DONE" and result["completed_attempts"]==1
        with gzip.open(folder/"trials.jsonl.gz","rt") as stream:
            row=json.loads(next(stream))
        fixture=row["validation_fixture"];W=fixture["W_column_major"];x=fixture["x"]
        M,N,g,r=p["M"],p["N"],p["g"] or 1,2*t
        gold=[sum(W[j*M+i]*x[j] for j in range(N)) for i in range(M)]
        if p["input_family"]=="cancellation":
            assert gold==[0]*M,"Cancellation family must also cancel the unpaired odd-N tail"
        if p["input_family"]=="near_zero_output":
            assert N>=2 and abs(W[0]+W[M])==1
            assert gold==[(W[0]+W[M])*x[0]]+[0]*(M-1),"Near-zero family must have exactly the declared one-unit source perturbation"
        labels=("M0",) if not t else ("M1","P0","P1")
        reconstructed={k:[0]*M for k in labels}
        expected_counts=Counter();capture_bits=capture_bytes=normal_terms=external_data=external_check=0
        due=corrected=guard_compares=0
        for cp in fixture["checkpoints"]:
            first,start,ell,h=cp["first"],cp["start"],cp["ell"],cp["h"]
            actual=min(g,M-first)
            data=[[W[(start+k)*M+first+i] for k in range(ell)] for i in range(actual)]
            checks=[[sum((i+1)**j*data[i][k] for i in range(actual)) for k in range(ell)] for j in range(r)]
            sources=data+checks
            expected=[sum(a*((uint8>>h)&1 if p["architecture"]=="bitplane_segment" else value)
                          for a,value,uint8 in zip(src,x[start:start+ell],(v&255 for v in x[start:start+ell]))) for src in sources]
            assert expected==cp["clean"]
            raw=tuple(cp["raw"])
            weights=(-128 if h==7 else 1<<h) if p["architecture"]=="bitplane_segment" else 1
            if t:
                state,published,loc=reference.decode(raw,actual,r,t)
                assert cp["state"]=={"PASS":0,"CORRECTED":1,"DUE":2}[state]
                p0=raw[:actual] if state=="DUE" else published[:actual]
                lo=(-128 if p["architecture"]=="bitplane_segment" else -16256)*ell
                hi=(127 if p["architecture"]=="bitplane_segment" else 16384)*ell
                rejected=state=="CORRECTED" and any(v<lo or v>hi for v in p0)
                p1=raw[:actual] if rejected else p0
                assert list(raw[:actual])==cp["M1"] and list(p0)==cp["P0"] and list(p1)==cp["P1"]
                assert rejected==cp["guard"]
                vectors={"M1":raw[:actual],"P0":p0,"P1":p1}
                due+=state=="DUE";corrected+=state=="CORRECTED"
                guard_compares+=actual if state=="CORRECTED" else 0
                due_raw+=state=="DUE" and any(raw[i]!=expected[i] for i in range(actual))
                normal_terms+=actual*r
            else:
                vectors={"M0":raw}
            for label,values in vectors.items():
                for i,value in enumerate(values):
                    reconstructed[label][first+i]+=weights*value
            widths=[8]*actual
            for j in range(r):
                S=sum((i+1)**j for i in range(actual));b=1
                while -128*S<-(1<<(b-1)) or 127*S>=(1<<(b-1)):
                    b+=1
                widths.append(b)
            if p["layout"]=="uniform_width":
                widths=[max(widths)]*len(widths)
            for role,b in enumerate(widths):
                expected_counts.update(field_counts(p["architecture"],b,ell))
                captured=b if p["architecture"]=="bitplane_external_productmerge" else b+(8 if p["architecture"]=="full_product_segment" else 0)+(ell-1).bit_length()
                mult=8*ell if p["architecture"]=="bitplane_external_productmerge" else 1
                capture_bits+=captured*mult;capture_bytes+=math.ceil(captured/8)*mult
                if p["architecture"]=="bitplane_external_productmerge":
                    if role<actual:external_data+=8*ell
                    else:external_check+=8*ell
            external_data+=actual
            if p["p"]==1:
                for role,(src,b) in enumerate(zip(sources,widths)):
                    count=field_counts(p["architecture"],b,ell)["MAJ"]
                    literal=reference.field_probe(dict(architecture=p["architecture"],coefficients=src,
                        x=x[start:start+ell],bits=b,h=h,fault_sites=list(range(count))))
                    assert literal["output"]==raw[role]
                fault_endpoint_cases+=1
            checked_checkpoints+=1
        for label in labels:
            values=row["policies"][label]
            assert values["gold"]==gold and values["output"]==reconstructed[label]
            metrics=reference.metric(values["output"],gold)
            assert values["squared_error"]==metrics["error_squared"] and values["squared_norm"]==metrics["gold_squared"]
            for eps in (1,2,3):assert values[f"quality{eps}"]==metrics[f"success{eps}"]
            assert values["exact"]==metrics["exact"] and values["Einf"]==metrics["Einf"]
            if p["p"]==0:assert values["output"]==gold
        for key,value in expected_counts.items():assert row["costs"][key]==value,(p,key,row["costs"][key],value)
        assert row["costs"]["capture_bits"]==capture_bits and row["costs"]["capture_field_bytes"]==capture_bytes
        assert row["costs"]["normal_verification_terms"]==normal_terms
        assert row["costs"]["external_data_adds"]==external_data and row["costs"]["external_check_adds"]==external_check
        assert row["counters"]["DUE"]==due and row["counters"]["corrected"]==corrected
        assert row["counters"]["guard_compares"]==guard_compares
        assert row["counters"]["faults"]==row["counters"]["data_faults"]+row["counters"]["checksum_faults"]
        if p["p"]==1:assert row["counters"]["faults"]==row["costs"]["MAJ"]
        if p["p"]==0:assert row["counters"]["faults"]==0
        rows.append(dict(profile=p,record=row,job_id=job["job_id"]))
    assert due_raw>0,"No actual raw-corrupted DUE tuple reached end-to-end validation"
    paired=0
    for architecture,L in product(architectures,(1,4)):
        related=[row for row in rows if row["profile"]["architecture"]==architecture and row["profile"]["L"]==L
                 and row["profile"]["p"]==.0002 and row["profile"].get("g") in (1,None)]
        assert len(related)==3
        hashes={row["record"]["data_fault_stream_hash"] for row in related}
        fixtures={(row["record"]["fixture_W_hash"],row["record"]["fixture_x_hash"]) for row in related}
        assert len(hashes)==len(fixtures)==1
        outputs=[row["record"]["policies"]["M0" if row["profile"]["code"]=="NONE" else "M1"]["output"] for row in related]
        assert all(v==outputs[0] for v in outputs)
        paired+=1
    for code in ("NONE","DEC","TEC"):
        related=[row for row in rows if row["profile"]["architecture"] in ("bitplane_segment","bitplane_external_productmerge")
                 and row["profile"]["L"]==1 and row["profile"]["p"]==.0002 and row["profile"]["code"]==code
                 and row["profile"].get("g") in (1,None)]
        assert len(related)==2
        assert related[0]["record"]["data_fault_stream_hash"]==related[1]["record"]["data_fault_stream_hash"]
        assert related[0]["record"]["checksum_fault_stream_hash"]==related[1]["record"]["checksum_fault_stream_hash"]
        label="M0" if code=="NONE" else "M1"
        assert related[0]["record"]["policies"][label]["output"]==related[1]["record"]["policies"][label]["output"]
        paired+=1
    return dict(status="PASS",whole_attempt_controls=len(rows),independently_reconstructed_checkpoints=checked_checkpoints,
                actual_corrupted_DUE_raw_passthroughs=due_raw,matched_data_stream_panels=paired,
                all_fault_endpoint_literal_checkpoints=fault_endpoint_cases,
                record_location="whole_attempt_jobs/; complete tiny W/x/raw tuples and policy outputs retained")


def _validate_backend(build_receipt,out_dir):
    out=Path(out_dir)
    out.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    affinity=sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{affinity[0]})
    backend=load_backend()
    build_dir=Path(build_receipt.get("build_dir",Path(build_receipt["binary"]).parent))
    checks=dict(reference_contract=reference.reference_contract_checks())
    bounds=width_bounds()
    save(out/"independent_width_bounds.json",bounds)
    checks["independent_widths"]={k:v for k,v in bounds.items() if k!="profiles"}
    save(out/"independent_validation_progress.json",dict(status="RUNNING",phase="code_rank_and_decoder",started=time.time()))
    checks["decoder"]=decode_cases(backend,build_dir)
    save(out/"independent_validation_progress.json",dict(status="RUNNING",phase="literal_field_producers",decoder=checks["decoder"]))
    checks["primitive_producers"]=probe_cases(backend,build_dir)
    checks["raw_and_guarded_policy"]=policy_cases(backend,build_dir)
    checks["actual_complete_attempts"]=whole_attempt_cases(backend,build_dir,out)
    save(out/"independent_validation_cases.json",checks)
    receipt=dict(status="PASS",wall_seconds=time.monotonic()-start,
                 max_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 workers=1,affinity=sorted(os.sched_getaffinity(0)),checks={key:{k:v for k,v in value.items() if k!="cases"} for key,value in checks.items()},
                 source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),HERE/"new_reference.py")},
                 build_receipt=build_receipt,
                 native_claims="None: independent software primitive/code validation only")
    assert receipt["wall_seconds"]<1800
    save(out/"independent_validation.json",receipt)
    save(out/"independent_validation_progress.json",dict(status="PASS",wall_seconds=receipt["wall_seconds"]))
    return receipt


def validate_backend(build_receipt,out_dir):
    original_affinity=os.sched_getaffinity(0)
    try:
        return _validate_backend(build_receipt,out_dir)
    finally:
        os.sched_setaffinity(0,original_affinity)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--build-dir",required=True,type=Path)
    args=parser.parse_args()
    backend=load_backend()
    receipt=backend.prepare(args.build_dir)
    print(json.dumps(validate_backend(receipt,args.output),indent=2))


if __name__=="__main__":
    main()
