"""Independent integer inherited-state controls for EXP-20261101-01.

The reused reference is SHA-pinned EXP31-02 validation code, not production
decoder code: rectangular Fraction RREF and literal destructive bit cells.
Tuple-coordinate witnesses below do NOT assert physical MAJ reachability/rates.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import time

HERE=Path(__file__).resolve().parent
REFERENCE=HERE/"literal_reference.py"
REFERENCE_SHA="d96a21c2c533d90bcd708c1d55a20e4947b99066082d6b4afe509c4d4b4d7882"
SEC8=((1,1,1,1,1,1,1,1),(-4,-3,-2,-1,1,2,3,4))
_MODULE=None


def ref():
    global _MODULE
    if hashlib.sha256(REFERENCE.read_bytes()).hexdigest()!=REFERENCE_SHA:
        raise RuntimeError("independent predecessor reference changed")
    if _MODULE is None:
        spec=importlib.util.spec_from_file_location("exp1101_local_independent",REFERENCE)
        _MODULE=importlib.util.module_from_spec(spec);spec.loader.exec_module(_MODULE)
        assert _MODULE.coefficients(8,1)==SEC8
    return _MODULE


def code_variant(g,t):
    return "sec_signed_slopes_v1" if t==1 else "dec_compact_prefix4_v1" if t==2 and g in (2,4,8) else "dec_positive_moments4_v1" if t==2 else "compact_tec_v1"


def add(*tuples):
    assert tuples and len({len(x) for x in tuples})==1
    return tuple(sum(values) for values in zip(*tuples))


def subtract(a,b):
    assert len(a)==len(b)
    return tuple(x-y for x,y in zip(a,b))


def decode(received,g=8,t=1,parent=None):
    original=tuple(received);result=ref().decode(original,g,t,parent)
    assert tuple(received)==original
    if result["status"]=="DUE":
        assert result["published"]==original and not result["changed"]
    return result


def commit(received,widths,g=8,t=1,parent=None):
    result=decode(received,g,t,parent)
    published,overflow=ref().feedback_materialization(received,result,widths)
    return result,tuple(published),overflow


def classify(intended,raw,published,status,children=(),child_intended=(),g=8,t=1,parent=None):
    """Offline only; nothing here may drive producer/decoder/scheduler state.

    Checked-leaf fresh innovation uses the trusted source boundary; its children
    have no inherited errors. Upper nodes use their ACTUAL committed children.
    """
    intended,raw,published=map(tuple,(intended,raw,published))
    epsilon=subtract(published,intended)
    raw_error=subtract(raw,intended)
    if children:
        assert child_intended and add(*child_intended)==intended
        child_sum=add(*children)
        inherited=add(*(subtract(x,c) for x,c in zip(children,child_intended)))
        eta=subtract(raw,child_sum)
    else:
        child_sum=intended;inherited=(0,)*len(raw);eta=raw_error
    assert raw_error==add(inherited,eta)
    xi=subtract(epsilon[:g],inherited[:g])
    s=ref().syndrome(epsilon,g,t,parent)
    Ku=tuple(sum(c*u for c,u in zip(row,epsilon[:g])) for row in ref().coefficients(g,t,parent))
    assert epsilon[g:]==subtract(Ku,s)
    state={0:"PASS",1:"CORRECTED",2:"DUE",-1:"NO_CORRECTION"}.get(status,status)
    return dict(epsilon=list(epsilon),inherited=list(inherited),eta=list(eta),xi_DATA=list(xi),
                syndrome_pair=dict(u=list(epsilon[:g]),s=list(s)),
                DATA_exact_CHECK_bad_DUE=state=="DUE" and not any(raw_error[:g]) and any(raw_error[g:]),
                DATA_wrong_DUE=state=="DUE" and any(raw_error[:g]),
                valid_wrong_PASS=state in ("PASS","NO_CORRECTION") and any(epsilon[:g]) and not any(ref().syndrome(raw,g,t,parent)),
                true_subtree_restoration=state=="CORRECTED" and not any(epsilon) and any(raw_error),
                local_repair_around_wrong_baseline=state=="CORRECTED" and published==child_sum and child_sum!=intended and raw!=child_sum,
                parent_created_DATA_from_inherited_checks=state=="CORRECTED" and bool(children) and not any(eta) and
                    not any(raw_error[:g]) and any(raw_error[g:]) and any(epsilon[:g]),
                quality=ref().metric(published[:g],intended[:g]))


def interval_syndrome_bounds(g,t,widths,parent=None):
    assert len(widths)==g+2*t
    intervals=[(-(1<<(b-1)),(1<<(b-1))-1) for b in widths]
    result=[]
    for row in ref().parity_matrix(g,t,parent):
        lo=sum(c*(a if c>=0 else b) for c,(a,b) in zip(row,intervals))
        hi=sum(c*(b if c>=0 else a) for c,(a,b) in zip(row,intervals))
        result.append(dict(low=lo,high=hi,signed_bits=ref().signed_bits(lo,hi)))
    return result


def reference_controls():
    started=time.monotonic();r=ref();g=8;t=1;zero=(0,)*10;controls={}
    # Nonzero intended subtrees make numerical scoring separate from exactness.
    ca=r.encode((500,)*8,1);cb=ca;intended=add(ca,cb)
    a=add(ca,(0,)*8+(1,16));b=add(cb,(0,)*8+(16,1))
    da,db=decode(a),decode(b);assert da["status"]==db["status"]=="DUE"
    raw=add(da["published"],db["published"]);d=decode(raw)
    assert d["status"]=="CORRECTED" and d["published"][4]-intended[4]==17
    assert all(x==y for k,(x,y) in enumerate(zip(d["published"][:8],intended[:8])) if k!=4)
    c=classify(intended,raw,d["published"],d["status"],(a,b),(ca,cb))
    assert c["parent_created_DATA_from_inherited_checks"] and c["quality"]["success1"]
    assert raw[:8]==intended[:8] # offline sticky-DUE bypass witness only
    controls["check_only_DUE_parent_miscorrection"]=dict(intended=list(intended),childA=list(a),childB=list(b),raw=list(raw),
        result=d,classification=c,offline_sticky_bypass_DATA_exact=True)
    # The same history rule destroys healing in this translated nonzero case.
    ca=r.encode((1,)*8,1);cb=ca;intended=add(ca,cb)
    a=add(ca,(1,1)+(0,)*8);b=add(cb,(3,-1)+(0,)*8)
    assert decode(a)["status"]==decode(b)["status"]=="DUE"
    raw=add(a,b);d=decode(raw);assert d["published"]==intended
    c=classify(intended,raw,d["published"],d["status"],(a,b),(ca,cb))
    assert c["true_subtree_restoration"] and not r.metric(raw[:8],intended[:8])["success3"]
    controls["DUE_healing_lost_by_bypass"]=dict(intended=list(intended),childA=list(a),childB=list(b),raw=list(raw),
        result=d,classification=c,offline_sticky_bypass_DATA_error=4,offline_bypass_quality=r.metric(raw[:8],intended[:8]))
    intended=r.encode((1000,)*8,1);wrong=r.encode((0,0,0,0,1,0,0,0),1)
    inherited=add(intended,wrong);d=decode(inherited)
    assert d["status"]=="PASS" and d["published"]==inherited
    c=classify(intended,inherited,inherited,d["status"],(inherited,zero),(intended,zero))
    assert c["valid_wrong_PASS"]
    controls["inherited_valid_wrong_PASS"]=dict(intended=list(intended),raw=list(inherited),result=d,classification=c)
    raw=add(inherited,(2,)+(0,)*9);d=decode(raw)
    assert d["status"]=="CORRECTED" and d["published"]==inherited
    c=classify(intended,raw,d["published"],d["status"],(inherited,zero),(intended,zero))
    assert c["local_repair_around_wrong_baseline"] and not c["true_subtree_restoration"]
    controls["local_repair_wrong_baseline"]=dict(intended=list(intended),raw=list(raw),result=d,classification=c)
    # One CHECK difference can absorb a fresh-check diagnostic without healing
    # an inherited valid-wrong DATA state.
    fresh_check=list(inherited);fresh_check[8]=intended[8]
    d=decode(fresh_check);assert d["published"]==inherited and d["changed"]==(8,)
    controls["fresh_check_absorbed_as_checker_error"]=dict(raw=fresh_check,result=d,DATA_error_remains=1)
    due=list(a);before=tuple(due);scratch=list(due);scratch[0]+=123456
    failed=dict(status="DUE",published=before,changed=())
    assert tuple(due)==before and failed["published"]==before and tuple(scratch)!=before
    assert decode(due)["published"]==before
    controls["failed_tentative_mutation_whole_raw_snapshot"]=dict(received=list(before),tentative=scratch,
        returned=list(failed["published"]),scope="wrapper invariant; actual production DUE cases checked separately")
    # Candidate is host-valid yet cannot be committed to a28-bit DATA field.
    candidate_data=(1<<27,-1)+(0,)*6;candidate=r.encode(candidate_data,1)
    raw=list(candidate);raw[0]-=1;widths=[28]*8+[31,33]
    d,published,overflow=commit(raw,widths)
    assert d["status"]=="CORRECTED" and d["published"]==candidate and overflow and published==tuple(raw)
    controls["host_valid_unmaterializable_whole_raw"]=dict(raw=raw,widths=widths,candidate=list(candidate),published=list(published),overflow=True)
    bounds=interval_syndrome_bounds(8,1,widths)
    assert [(x["low"],x["high"],x["signed_bits"]) for x in bounds]==[
        (-2147483647,2147483640,32),(-6979321845,6979321846,34)]
    # Exhaust all correctable supports including CHECK positions and odd tails
    # through the independent Fraction/RREF maps; no production solver import.
    supports=0
    for strength,parents in ((1,(2,4,8,16,32,64)),(2,(2,4,8,16,32,64)),(3,(2,4,8))):
        for parent in parents:
            for actual in sorted({parent,1,min(3,parent)}):
                clean=r.encode(tuple(i*13-17 for i in range(actual)),strength,parent)
                for support,selected in r.elimination_maps(actual,strength,parent):
                    received=list(clean)
                    for j,k in enumerate(support):received[k]+=(-1)**j*(2**(17+j*11)+j+1)
                    syndrome=r.syndrome(received,actual,strength,parent)
                    errors=[]
                    for j,(coeff,den) in enumerate(selected):
                        value=sum(a*b for a,b in zip(coeff,syndrome))
                        assert value%den==0
                        if j<len(support):errors.append(value//den)
                        else:assert value==0
                    assert tuple(received[k]-e for k,e in zip(support,errors))==tuple(clean[k] for k in support)
                    supports+=1
    # Arbitrary signed child words need their actual sum width, not only the
    # clean subtree bound. Equal w-bit children require w+1 signed bits.
    for width in (16,28,31,33,62):
        lo=-2*(1<<(width-1));hi=2*((1<<(width-1))-1)
        assert r.signed_bits(lo,hi)==width+1
    return dict(status="PASS",scope="tuple-coordinate exact controls, not physical reachability/frequency",
        K=[list(x) for x in SEC8],controls=controls,arbitrary_received_syndrome_bounds=bounds,
        supported_correction_controls=supports,reference_source_sha256=REFERENCE_SHA,
        elapsed_seconds=time.monotonic()-started)


if __name__=="__main__":
    print(json.dumps(reference_controls(),indent=2))
