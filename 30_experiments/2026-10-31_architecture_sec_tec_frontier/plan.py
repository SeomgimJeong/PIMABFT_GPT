"""Predeclared candidate order, exact trial identities, and bounded nominations.

Discovery nominates configurations; it does not certify probabilities.  The
heldout plan and its fixed2000 identities must be saved before any heldout draw.
No 1024-quality result is accepted by the selection functions below.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import design

PRIMARY_ARCHITECTURES=("wx_tree_blocks_external_merge","mvdram_integer_reconstruct_then_decode")
FEEDBACK_ARCHITECTURES=("wx_pud_prefix_feedback","wx_pud_hierarchical_checked_tree")
TREE="balanced_tree_growing_level_width"
SCHEDULES=("serial_fixed_final_width","serial_growing_prefix_width",TREE)
POLICIES=("M0","M1","P0")


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def seed(namespace,trial,field):
    if type(trial) is not int or trial<0:
        raise ValueError("trial must be an exact nonnegative integer")
    return int.from_bytes(hashlib.sha256(canonical([namespace,trial,field]).encode()).digest()[:8],"big")


def seeds(namespace,trial):
    return {field:seed(namespace,trial,field) for field in ("W","x","data","check")}


def supported_code(g,t):
    return g in (2,4,8,16,32,64) and t==1 or g in (2,4,8) and t==3


def profile(config,architecture,g,L,p,fault_profile,t=1,B=0,schedule=TREE,M=4096,N=4096,input_family="synthetic_fullrange"):
    if not supported_code(g,t):
        raise ValueError("TEC g>8 remains UNAVAILABLE until a new validated decoder exists")
    if schedule not in SCHEDULES or min(M,N,L,g)<1:
        raise ValueError("invalid geometry or reduction schedule")
    if architecture.startswith("mvdram") and (B not in (32,64,128) or L<B or L%B):
        raise ValueError("MVDRAM logical L must contain whole declared physical B chunks")
    K=design.coefficients(g,t)
    result={"architecture":architecture,"schedule":schedule,"M":M,"N":N,"g":g,"t":t,
            "code":"SEC" if t==1 else "TEC","code_hash":digest(K),"B":B,"L":L,"p":p,
            "fault_profile":fault_profile,"input_family":input_family,"MAJ3_only":True,
            "healthy_boundary":config["healthy_boundary"]}
    if architecture in FEEDBACK_ARCHITECTURES:
        result["stateful_feedback_policy"]="full_tuple_raw_on_due_or_unmaterializable_patch"
    else:
        result["external_correction_policy"]="T0_exact_checked_integer128_no_physical_clamp"
    return result


def primary_faults(config):
    return [entry for entry in config["fault_profiles"] if entry["id"] in
            ("gemv_cs1_graph_iid_proxy","gemv_cs2_graph_iid_proxy")]


def pilot_candidates(config):
    result=[]
    def add(architecture,g,L,fault,t=1,B=0,schedule=TREE,input_family="synthetic_fullrange"):
        candidate=profile(config,architecture,g,L,fault["p"],fault["id"],t,B,schedule,input_family=input_family)
        if candidate not in result:
            result.append(candidate)
    wx=config["search"]["initial_wx_sec_anchors"]
    # The retained g8/L4 candidate and its four named neighbors lead admission.
    named=[[8,4],[4,4],[8,2],[8,8],[16,4]]
    ordered=named+[value for value in wx if value not in named]
    for fault in primary_faults(config):
        for g,ell in ordered:
            add(PRIMARY_ARCHITECTURES[0],g,ell,fault)
        for g,chunk,ell in config["search"]["initial_mvdram_sec_anchors"]:
            add(PRIMARY_ARCHITECTURES[1],g,ell,fault,B=chunk,schedule="serial_growing_prefix_width")
    for fault in primary_faults(config):
        for schedule in SCHEDULES[:2]:
            for g,ell in ((8,4),(8,8),(16,16)):
                add(PRIMARY_ARCHITECTURES[0],g,ell,fault,schedule=schedule)
        for architecture in FEEDBACK_ARCHITECTURES:
            for g,ell in ((8,4),(16,16)):
                add(architecture,g,ell,fault)
        for g,ell in ((4,2),(4,4),(8,1),(8,4)):
            add(PRIMARY_ARCHITECTURES[0],g,ell,fault,t=3)
        for g,chunk in ((4,64),(8,128)):
            add(PRIMARY_ARCHITECTURES[1],g,chunk,fault,t=3,B=chunk,schedule="serial_growing_prefix_width")
    high=primary_faults(config)[-1]
    for family in ("positive","synthetic_narrow_signed","near_zero_output"):
        add(PRIMARY_ARCHITECTURES[0],8,4,high,input_family=family)
    for fault in config["fault_profiles"]:
        if fault not in primary_faults(config):
            add(PRIMARY_ARCHITECTURES[0],8,4,fault)
    if len(result)>config["search"]["max_pilot_profiles"]:
        raise ValueError("predeclared candidate order exceeds pilot producer cap")
    return result


def plane_candidates(config):
    return [profile(config,"mvdram_plane_encode_then_decode",4,128,fault["p"],fault["id"],t,128,
                    "serial_growing_prefix_width") for fault in primary_faults(config) for t in (1,3)]


def make_plan(stage,profiles,attempts,namespace):
    if type(attempts) is not int or attempts<1:
        raise ValueError("attempt count must be a positive integer")
    if stage=="confirmation" and attempts!=2000:
        raise ValueError("confirmation is a fixed2000 batch")
    if len({digest(candidate) for candidate in profiles})!=len(profiles):
        raise ValueError("duplicate full producer profiles in frozen plan")
    return {"stage":stage,"seed_namespace":namespace,"attempts_per_producer":attempts,
            "seed_law":"SHA256(canonicalJSON([namespace, global_trial_id, field])) first8bytes big-endian; fields W/x/data/check",
            "paired_policies":list(POLICIES),"policies_are_independent_samples":False,
            "jobs":[{"job_id":f"{stage}_{index:03d}_{digest(candidate)[:12]}","profile":candidate,
                     "attempts":attempts,"seed_namespace":namespace,"trial_ids":list(range(attempts)),
                     "policies":list(POLICIES)} for index,candidate in enumerate(profiles)]}


def chunks(plan,chunk_size):
    if type(chunk_size) is not int or not 1<=chunk_size<=32:
        raise ValueError("chunk size must be1..32")
    result=[]
    for job in plan["jobs"]:
        for offset in range(0,len(job["trial_ids"]),chunk_size):
            ids=job["trial_ids"][offset:offset+chunk_size]
            result.append({**job,"producer_id":job["job_id"],"chunk_id":f"{job['job_id']}-{offset:06d}",
                           "stage":plan["stage"],"planned_attempts":len(ids),"attempts":len(ids),
                           "trial_ids":ids,"seeds":[seeds(job["seed_namespace"],trial) for trial in ids]})
    return result


def estimated_wall(profiles,attempts,rates,workers,chunk_size=16,safety_factor=1.35):
    """Conservative deterministic LPT projection using measured primary runtimes."""
    loads=[0.0]*workers
    durations=[]
    for candidate in profiles:
        rate=rates.get(digest(candidate))
        if rate is None or not math.isfinite(rate) or rate<=0:
            return math.inf
        durations.extend(rate*min(chunk_size,attempts-offset)*safety_factor
                         for offset in range(0,attempts,chunk_size))
    for duration in sorted(durations,reverse=True):
        index=min(range(workers),key=lambda index:loads[index])
        loads[index]+=duration
    return max(loads,default=0.0)


def _measured(rows):
    valid=[]
    for row in rows:
        if row.get("policy")!="P0" or row.get("status")!="DONE" or int(row.get("n",0))<=0:
            continue
        candidate=row["profile"] if isinstance(row["profile"],dict) else json.loads(row["profile"])
        if (candidate["M"],candidate["N"])!=(4096,4096):
            continue
        if candidate.get("input_family")!="synthetic_fullrange":
            continue
        valid.append({**row,"profile":candidate,"success_rate":float(row["success_rate"]),
                      "epsilon_percent":int(row["epsilon_percent"]),"n":int(row["n"])})
    # Refinement supersedes pilot for a given same profile/cut; they are not pooled.
    latest={}
    for row in valid:
        key=(digest(row["profile"]),row["epsilon_percent"])
        if key not in latest or (row["n"],row["stage"]=="refinement")>(latest[key]["n"],latest[key]["stage"]=="refinement"):
            latest[key]=row
    return list(latest.values())


def _nominate(rows):
    qualified=[row for row in rows if row["success_rate"]>=.99]
    source=qualified or rows
    if not source:
        return None
    # This lexicographic admission heuristic is not a scalar hardware price.
    def rank(row):
        def number(key):
            try:
                return float(row.get(key,math.inf))
            except (TypeError,ValueError):
                return math.inf
        maj=number("MAJ_mean")
        capture=number("capture_field_bytes_mean")
        return (0 if row in qualified else 1,-row["success_rate"] if not qualified else 0,
                maj,capture,-row["profile"]["g"],-row["profile"]["L"],digest(row["profile"]))
    return min(source,key=rank)


def refinement_candidates(config,rows):
    measured=_measured(rows)
    grouped=defaultdict(list)
    primary_ids={entry["id"] for entry in primary_faults(config)}
    for row in measured:
        p=row["profile"]
        if p["fault_profile"] in primary_ids:
            grouped[(p["t"],p["architecture"],p["schedule"],p["fault_profile"],row["epsilon_percent"])].append(row)
    ordered=[]
    keys=sorted(grouped,key=lambda key:(key[4],key[0]!=1,key[1] not in PRIMARY_ARCHITECTURES,
                                       key[1],key[2],key[3]))
    for key in keys:
        nominated=_nominate(grouped[key])
        if nominated and nominated["profile"] not in ordered:
            ordered.append(nominated["profile"])
    # Fixed adjacent logical-L controls, generated before any refinement seeds.
    for selected in list(ordered):
        for ell in (selected["L"]//2,selected["L"]*2):
            if ell not in config["search"]["L_candidates"]:
                continue
            if selected["architecture"].startswith("mvdram") and (ell<selected["B"] or ell%selected["B"]):
                continue
            candidate={**selected,"L":ell}
            if candidate not in ordered:
                ordered.append(candidate)
    # Preserve both strengths under the24-producer ceiling: SEC leads, while
    # TEC retains an explicit allocation near measured SEC boundaries.
    limit=config["search"]["max_refinement_profiles"]
    sec=[candidate for candidate in ordered if candidate["t"]==1]
    tec=[candidate for candidate in ordered if candidate["t"]==3]
    selected=sec[:min(16,limit)]+tec[:min(8,max(0,limit-min(16,len(sec))))]
    for candidate in ordered:
        if len(selected)>=limit:
            break
        if candidate not in selected:
            selected.append(candidate)
    return selected


def confirmation_nominations(config,rows):
    measured=_measured(rows)
    primary=primary_faults(config)
    result=[]
    proof=[]
    def append(chosen,epsilon,reason):
        result.append(chosen["profile"])
        proof.append({"profile":chosen["profile"],"nomination_epsilon_percent":epsilon,"reason":reason,
                      "source_stage":chosen["stage"],"source_n":chosen["n"],"source_rate":chosen["success_rate"],
                      "MAJ_mean":chosen.get("MAJ_mean"),"capture_field_bytes_mean":chosen.get("capture_field_bytes_mean")})
    def add_best(architecture,fault,t):
        for epsilon in (1,2,3):
            options=[row for row in measured if row["profile"]["architecture"]==architecture and
                     row["profile"]["fault_profile"]==fault["id"] and row["profile"]["t"]==t and
                     row["epsilon_percent"]==epsilon and
                     (architecture!=PRIMARY_ARCHITECTURES[0] or row["profile"]["schedule"]==TREE)]
            chosen=_nominate(options)
            if chosen and chosen["profile"] not in result:
                append(chosen,epsilon,"predeclared architecture/strength quota;1% first")
                return
    # Four primary SEC allocations lead; two TEC comparisons and two feedback
    # controls follow. This order is frozen before any heldout results exist.
    for fault in primary:
        for architecture in PRIMARY_ARCHITECTURES:
            add_best(architecture,fault,1)
    for fault in reversed(primary):
        options=[row for row in measured if row["profile"]["architecture"] in PRIMARY_ARCHITECTURES and
                 row["profile"]["fault_profile"]==fault["id"] and row["profile"]["t"]==3 and
                 row["epsilon_percent"]==1]
        chosen=_nominate(options)
        if chosen and chosen["profile"] not in result:
            append(chosen,1,"primary TEC cost/fallback comparison")
    for architecture in FEEDBACK_ARCHITECTURES:
        for fault in reversed(primary):
            before=len(result)
            add_best(architecture,fault,1)
            if len(result)>before:
                break
    limit=config["search"]["max_confirmation_producers"]
    proof=proof[:limit]
    result=result[:limit]
    # Retain one distinct cost-saving2/3% nominee when the measured grid has one.
    # Replacement stays inside its architecture/channel/strength quota and is
    # determined entirely before the independent heldout namespace is sampled.
    for index in reversed(range(len(proof))):
        prior=proof[index]
        p=prior["profile"]
        found=False
        for epsilon in (2,3):
            options=[row for row in measured if row["epsilon_percent"]==epsilon and
                     all(row["profile"][key]==p[key] for key in ("architecture","schedule","fault_profile","t"))]
            chosen=_nominate(options)
            if not chosen or chosen["success_rate"]<.99 or chosen["profile"] in result:
                continue
            saving=any(chosen.get(axis) is not None and prior.get(axis) is not None and
                       float(chosen[axis])<float(prior[axis]) for axis in ("MAJ_mean","capture_field_bytes_mean"))
            if not saving:
                continue
            alternate={"profile":chosen["profile"],"nomination_epsilon_percent":epsilon,
                 "reason":"distinct cost-saving2/3% measured nominee; same architecture/channel/strength quota",
                 "replaced_one_percent_profile":p,"source_stage":chosen["stage"],"source_n":chosen["n"],
                 "source_rate":chosen["success_rate"],"MAJ_mean":chosen.get("MAJ_mean"),
                 "capture_field_bytes_mean":chosen.get("capture_field_bytes_mean")}
            if len(proof)<limit:
                alternate.pop("replaced_one_percent_profile")
                alternate["reason"]="additional distinct cost-saving2/3% nominee in an unused confirmation slot"
                proof.append(alternate)
            else:
                proof[index]=alternate
            found=True
            break
        if found:
            break
    return proof


def confirmation_candidates(config,rows):
    return [entry["profile"] for entry in confirmation_nominations(config,rows)]


def selftest():
    config=json.loads((HERE/"config.json").read_text())
    candidates=pilot_candidates(config)
    assert len(candidates)<=72 and all(p["M"]==p["N"]==4096 for p in candidates)
    assert len(candidates)==68 and len(plane_candidates(config))==4
    assert all(p["t"]==1 or p["g"]<=8 for p in candidates)
    assert all(p["stateful_feedback_policy"]=="full_tuple_raw_on_due_or_unmaterializable_patch"
               for p in candidates if p["architecture"] in FEEDBACK_ARCHITECTURES)
    frozen=make_plan("confirmation",candidates[:2],2000,"fresh-confirmation")
    divided=chunks(frozen,16)
    assert len(divided)==250
    for job in frozen["jobs"]:
        ids=[trial for chunk in divided if chunk["job_id"]==job["job_id"] for trial in chunk["trial_ids"]]
        assert ids==list(range(2000)) and len(set(ids))==2000
    assert seeds("discovery",0)!=seeds("fresh-confirmation",0)
    assert all(type(value) is int and 0<=value<2**64 for value in seeds("namespace",0).values())
    rates={digest(candidate):5.0 for candidate in candidates[:2]}
    assert estimated_wall(candidates[:2],2000,rates,8)<4000
    assert math.isinf(estimated_wall(candidates[:3],2000,rates,8))
    fake=[{"profile":{**candidates[0],"M":1024,"N":1024},"policy":"P0","status":"DONE","n":32,
           "success_rate":1.0,"epsilon_percent":1,"stage":"pilot"}]
    assert not refinement_candidates(config,fake) and not confirmation_candidates(config,fake)
    baseline=candidates[0]
    cheaper={**baseline,"g":16,"L":16,"code_hash":digest(design.coefficients(16,1))}
    rows=[]
    for candidate,cut,rate,maj,capture in ((baseline,1,1.0,100,100),(baseline,2,1.0,100,100),
                                          (cheaper,1,.5,90,50),(cheaper,2,1.0,90,50)):
        rows.append({"profile":candidate,"policy":"P0","status":"DONE","n":128,"success_rate":rate,
                     "epsilon_percent":cut,"stage":"refinement","MAJ_mean":maj,"capture_field_bytes_mean":capture})
    nominations=confirmation_nominations(config,rows)
    assert any(row["profile"]==baseline and row["nomination_epsilon_percent"]==1 for row in nominations)
    assert any(row["profile"]==cheaper and row["nomination_epsilon_percent"]==2 for row in nominations)
    assert all(candidate["M"]==4096 for candidate in refinement_candidates(config,rows+fake))
    return {"status":"PASS","groups":9,"predeclared_pilot_candidates":len(candidates)}


if __name__=="__main__":
    print(json.dumps(selftest(),indent=2))
