"""Bounded PIM jobs consumed by the common experiment orchestrator."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import random
import time
from . import model

COUNT_FIELDS = ("exact_accepted", "due", "wrong_accepted", "miscorrected_accepted", "alarm",
                "prewrong_data", "corrected_data_accepted", "prewrong_codeword", "restored_codeword_accepted",
                "checksum_only_wrong", "checksum_only_restored", "masked_codeword", "masked_checkpoints",
                "injected_checkpoints", "source_changed_words", "manifested_updates", "overflow_updates", "touched_dots")


def _save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def _prepared(spec):
    if int(spec.get("G",61)) != 61:
        raise ValueError("PIM primary model fixes G=61 and r=3; tails are subsets")
    if int(spec.get("r",3)) != 3:
        raise ValueError("PIM SECDED requires r=3")
    width = spec.get("accumulator_bits")
    if isinstance(width,list):
        width = tuple(width)
    return model.prepare(int(spec.get("M",61)),int(spec.get("K",64)),
        str(spec.get("fixture","dense")),int(spec.get("fixture_seed",spec.get("seed",20261027))),
        str(spec.get("mapping","identity")),width)


def _panel(spec):
    panel = spec.get("panel","accumulator_iid")
    aliases = {"accumulator":"accumulator_iid", "storage":"storage_iid", "permanent_lane":"persistent_lane", "permanent":"persistent_lane"}
    return aliases.get(panel,panel)


def _family(spec):
    return spec.get("family",spec.get("task_family",spec.get("task","fixed_f")))


def measure(spec):
    p = _prepared(spec)
    panel = _panel(spec)
    if _family(spec) == "permanent_lane":
        panel = "persistent_lane"
    n = p["N_accumulator"] if panel == "accumulator_iid" else p["N_storage"] if panel == "storage_iid" else None
    n_ref = p["N_ref_accumulator"] if panel == "accumulator_iid" else p["N_ref_storage"] if panel == "storage_iid" else None
    return dict(N=n,N_ref=n_ref,M=p["M"],K=p["K"],G=61,r=3,groups=len(p["groups"]),
        checkpoint_cap=len(p["groups"]),panel=panel,width_contract=p["contract"],
        scalar_MAC_updates=len(p["dots"])*p["K"],unprotected_scalar_MAC_updates=p["M"]*p["K"],
        padding_data_rows=(61-p["M"]%61)%61,padding_exposed=False,
        fixture_mapping_sha256=p["fixture_mapping_sha256"],
        coefficient_sha256=hashlib.sha256(json.dumps(model.columns(61),separators=(",",":")).encode()).hexdigest(),
        coefficient_contract="C[a,i]=(i+1)^a, a=0..2; H=[C|-I3]; tail first subset, no padding exposures",
        fault_unit="one accumulator result bit after MAC update" if panel=="accumulator_iid" else "one frozen W/R source bit per window" if panel=="storage_iid" else "one fixed physical lane for whole GEMV",
        mapping_status="MODEL_unverified_physical_mapping",check_status="IDEAL_WIDE_CHECK",
        source_storage_allocation="tight logical bit packing of W8 and exact R14/R19/R25; native packing OPEN",
        storage_retention_window="one GEMV; frozen bit image persists through all reads until rewrite",
        manifested_updates_scope="post-MAC accumulator XOR/stuck changes only; product faults classified by Q and owner visits",
        native_timing=False,correction="first_attempt_protected_integer_decoder_no_retry")


def mapping_receipt(prepared):
    rows=[]
    for ordinal,d in enumerate(prepared["dots"]):
        rows.append(dict(dot=ordinal,group=d["group"],coordinate=d["coordinate"],role=d["role"],
            bank=d["owner"]//4,PU_in_bank=0,lane_in_PU=d["owner"]%4,physical_lane=d["owner"],
            logical_time_order=ordinal,MAC_update_visits=prepared["K"],K_first=0,K_last=prepared["K"]-1,
            limb="whole_coordinate_IDEAL_WIDE_CHECK",source_bits=d["source_bits"],
            product_bits=d["product_bits"],accumulator_bits=d["accumulator_bits"],
            RESET_owner=d["owner"],capture_owner=d["owner"],
            data_row=61*d["group"]+d["coordinate"] if d["coordinate"]<d["g"] else None))
    return rows


def run_job(spec, output_dir):
    """Execute a deterministic stratum/direct-MC/permanent-lane job.

    Required probabilistic counts partition whole GEMVs. Correction fields are
    checkpoint-unit counts with checkpoint_cap, whereas masked_codeword and
    injected_any are whole-GEMV events. The separately named injected_checkpoints
    and masked_checkpoints expose the per-checkpoint masking population.
    """
    started=time.monotonic()
    folder=Path(output_dir)
    folder.mkdir(parents=True,exist_ok=True)
    prepared=_prepared(spec)
    metadata=measure(spec)
    panel=metadata["panel"]
    family="permanent_lane" if panel=="persistent_lane" else _family(spec)
    trials=int(spec.get("trials",1))
    if trials<1:
        raise ValueError("trials must be positive")
    seed=int(spec.get("sampling_seed",spec.get("seed",20261027)))
    rng=random.Random(seed)
    n=metadata["N"]
    f=spec.get("f")
    p=spec.get("p")
    if family=="fixed_f":
        model.sample_sites(n,family,f,None,random.Random(0))
        if p is not None:
            raise ValueError("fixed-F has p=null; reweight outside the functional engine")
    elif family=="direct_mc":
        model.sample_sites(1,family,None,p,random.Random(0))
        if f is not None:
            raise ValueError("direct MC does not take a fixed f")
    elif family!="permanent_lane":
        raise ValueError("unknown family " + str(family))
    elif p is not None or f is not None:
        raise ValueError("permanent lane trials have p=null and no binomial f")
    lane=int(spec.get("lane",0))
    bit=int(spec.get("bit",0))
    if bit<0:
        raise ValueError("negative bit index")
    mode=spec.get("mode","product_stuck0")
    if family=="permanent_lane" and mode not in ("product_stuck0","product0","product_sign_inversion","product_sign",
        "accumulator_selected_bit_stuck0","accumulator_selected_bit_stuck1","accumulator_stuck0","accumulator_stuck1"):
        raise ValueError("unknown permanent lane mode")
    counters={name:0 for name in COUNT_FIELDS}
    counters["injected_any"]=0
    q_hist=Counter()
    f_hist=Counter()
    examples=[]
    independent_cases=0
    sample_limit=min(8,max(0,int(spec.get("trace_limit",4))))
    replay_limit=min(trials,max(0,int(spec.get("independent_trials",3))))
    for trial in range(trials):
        sites=[] if family=="permanent_lane" else model.sample_sites(n,family,f,p,rng)
        observed=model.execute(prepared,panel,sites,lane,mode,bit)
        if trial<replay_limit:
            alternate=model.execute(prepared,panel,sites,lane,mode,bit,independent=True)
            assert observed==alternate,"independent integer recurrence/decoder disagreement"
            independent_cases+=1
        for key in counters:
            counters[key]+=observed.get(key,0)
        if family=="permanent_lane":
            f_hist["ONE_FIXED_PHYSICAL_OWNER"]+=1
        else:
            f_hist[len(sites)]+=1
        for group in observed["groups"]:
            q_hist[(len(sites) if family!="permanent_lane" else -1,group["group"],group["Q_data"],group["Q_check"],group["status"])]+=1
        if len(examples)<sample_limit:
            examples.append(dict(trial=trial,F=None if family=="permanent_lane" else len(sites),sites=sites,
                                 observations=observed))
    assert counters["exact_accepted"]+counters["due"]+counters["wrong_accepted"]==trials
    for num,den in (("corrected_data_accepted","prewrong_data"),("restored_codeword_accepted","prewrong_codeword"),
                    ("checksum_only_restored","checksum_only_wrong"),("masked_codeword","injected_any"),
                    ("masked_checkpoints","injected_checkpoints")):
        assert counters[num]<=counters[den],(num,den,counters)
    result=dict(metadata,**counters,trials=trials,f=f if family=="fixed_f" else None,
        p=p if family=="direct_mc" else None,family=family,seed=seed,fixture=prepared["fixture"],mapping=prepared["mapping"],
        lane=lane if family=="permanent_lane" else None,mode=mode if family=="permanent_lane" else None,
        bit=bit if family=="permanent_lane" else None,
        checkpoint_trials=trials*len(prepared["groups"]),checkpoint_count=len(prepared["groups"]),
        correction_metric_unit="checkpoint",masking_metric_unit="whole_GEMV; separately report checkpoint masking",
        F_histogram=dict(f_hist),independent_replayed_trials=independent_cases,
        execution_status="DONE_FUNCTIONAL_MODEL",status="DONE",elapsed_seconds=time.monotonic()-started,
        limitations=["No native PIM simulator/timing or 64-lane concurrency claim",
                    "Whole-coordinate wide check MACs are IDEAL_WIDE_CHECK; real limb/carry ownership OPEN",
                    "Ordinary control/x/reference/encoder/decoder/correction/publication protected",
                    "Storage iid XOR per frozen retention window is not a VRT or native ECC-PIM reproduction",
                    "Persistent owner is one device-location hypothesis, not independent device samples"])
    _save(folder/"metrics.json",result)
    _save(folder/"config.json",spec)
    _save(folder/"width_and_exposure_receipt.json",metadata)
    if spec.get("write_mapping",True):
        _save(folder/"mapping.json",mapping_receipt(prepared))
    (folder/"trial_examples.jsonl").write_text("".join(json.dumps(e,separators=(",",":"))+"\n" for e in examples))
    with (folder/"propagation.csv").open("w",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["f","group","Q_data","Q_check","status","count"])
        writer.writerows([*key,count] for key,count in sorted(q_hist.items()))
    _save(folder/"independent_validator_receipt.json",dict(status="PASS",trials=independent_cases,
        compared="Independent streaming fault indices, rebuilt R, arithmetic modular recurrence, polynomial locator, full tuples/counters",
        scope="Executed sample trials; every engine decoder additionally verifies all equations; full aggregate not independently resampled"))
    return result
