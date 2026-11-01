"""Bounded Stage0 replay of exactly the first16 original refinement identities.

Never launches the new campaign or creates Monte Carlo samples. All writes are
inside NEW_RUN/audit/inherited_state_v1; predecessor evidence is read-only.
"""
from collections import Counter
from datetime import datetime
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import os
import resource
import signal
import time

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
OLD=HERE.parent/"runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900"
MAX_SECONDS=900
MAX_BYTES=128*1024**2


class Stage0Unavailable(RuntimeError):pass


def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()


def load(path):return json.loads(Path(path).read_text())
def stamp():return datetime.now().astimezone().isoformat()


def save(path,value,exclusive=False):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if exclusive and path.exists():raise FileExistsError("never overwrite Stage0 evidence: "+str(path))
    temp=path.with_name(path.name+".writing")
    with temp.open("x") as f:
        json.dump(value,f,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
    temp.replace(path)


def output_bytes(root):return sum(p.stat().st_size for p in Path(root).rglob("*") if p.is_file())


def freeze_slice(old,out):
    """Select IDs from immutable PLAN/config metadata before any raw outcomes."""
    old=Path(old).resolve();out=Path(out);manifest=load(old/"manifest.json");audit=load(old/"postrun_audit_receipt.json")
    assert manifest["status"]=="DONE_BOUNDED" and manifest["postrun_audit_status"]==audit["status"]=="PASS"
    sources=load(old/"source_hashes.json")
    for relative,expected in sources.items():assert sha(REPO/relative)==expected,"predecessor frozen source changed: "+relative
    assert sha(old/"source_hashes.json")==audit["source_provenance"]["source_hashes_sha256"]
    assert sha(old/"build_receipt.json")==audit["source_provenance"]["build_receipt_sha256"]
    build=load(old/"build_receipt.json")
    assert sha(build["binary"])==build["binary_sha256"] and sha(build["code_table"])==build["solver_sha256"]
    plan_path=old/"refinement/plan.json";plan=load(plan_path)
    matches=[j for j in plan["jobs"] if j["profile"]["architecture"]=="wx_pud_hierarchical_checked_tree" and
             j["profile"]["g"]==8 and j["profile"]["t"]==1 and j["profile"]["L"]==4 and
             j["profile"]["M"]==j["profile"]["N"]==4096 and j["profile"]["p"]==2.6e-6]
    assert len(matches)==1;job=matches[0];ids=job["trial_ids"][:16]
    from validation.reference import SEC8
    code=next(c for c in build["code_generation"]["profiles"] if c["parent_g"]==8 and c["actual_g"]==8 and c["t"]==1)
    assert tuple(map(tuple,code["K"]))==SEC8
    assert hashlib.sha256(json.dumps(code["K"],sort_keys=True,separators=(",",":")).encode()).hexdigest()==job["profile"]["code_hash"]
    assert len(ids)==16 and len(set(ids))==16
    mapping={};configs={}
    for folder in sorted((old/"refinement/jobs").glob("*")):
        path=folder/"config.json"
        if not path.exists():continue
        cfg=load(path)
        if str(cfg.get("producer_id",cfg["job_id"]))!=str(job["job_id"]):continue
        assert cfg["profile"]==job["profile"] and cfg["seed_namespace"]==job["seed_namespace"]
        for trial,seed in zip(cfg["trial_ids"],cfg["seeds"]):
            if trial in ids:
                if trial in mapping:assert mapping[trial]["seeds"]==seed
                else:mapping[trial]=dict(trial_id=trial,seeds=seed,original_config=str(path),config_sha256=sha(path),original_chunk_id=cfg["chunk_id"])
        configs[str(path)]=cfg
    missing=[i for i in ids if i not in mapping]
    approved=dict(status="FROZEN_BEFORE_RAW_READ",frozen_at=stamp(),selection="first16 logical IDs in original frozen plan order, not filesystem order/outcomes",
        original_run=str(old),original_manifest_sha256=sha(old/"manifest.json"),original_audit_sha256=sha(old/"postrun_audit_receipt.json"),
        original_plan=str(plan_path),original_plan_sha256=sha(plan_path),original_job=job,
        selected_trial_ids=ids,selected_identities=[mapping[i] for i in ids if i in mapping],missing_metadata_ids=missing,
        original_source_hashes_sha256=sha(old/"source_hashes.json"),original_build_receipt_sha256=sha(old/"build_receipt.json"),
        original_binary_sha256=build["binary_sha256"],original_solver_sha256=build["solver_sha256"],
        K=code["K"],new_independent_samples=0,main_campaign_launched=False)
    save(out/"approved_slice.json",approved,exclusive=True)
    return approved,mapping,configs


def original_records(approved,mapping):
    """Called only AFTER the ordered-ID declaration was saved."""
    selected=set(approved["selected_trial_ids"]);rows={};source_receipts=[]
    paths=sorted({item["original_config"] for item in mapping.values()})
    for config_path in paths:
        folder=Path(config_path).parent;cfg=load(config_path);result=load(folder/"result.json")
        assert result["status"]=="DONE" and result["completed_trial_ids"]==cfg["trial_ids"]
        raw=folder/result["trial_file"];assert sha(raw)==result["raw_sha256"]
        observed=[]
        with gzip.open(raw,"rt") as f:
            for line in f:
                row=json.loads(line);trial=row["trial_id"];observed.append(trial)
                if trial in selected:
                    assert row["seeds"]==mapping[trial]["seeds"]
                    if trial in rows:assert rows[trial]==row
                    rows[trial]=row
        assert observed==cfg["trial_ids"]
        source_receipts.append(dict(raw_path=str(raw),raw_sha256=sha(raw),result_sha256=sha(folder/"result.json"),config_sha256=sha(config_path)))
    return rows,source_receipts


def _compare_original(actual,original):
    for key in ("trial_id","trial","seeds","gold","outputs","fixture_W_hash","fixture_x_hash","fault_stream_hashes"):
        assert actual[key]==original[key],"legacy original replay differs: "+key
    for key in ("counters","policy_costs"):
        for policy,values in original[key].items():
            for name,value in values.items():assert actual[key][policy].get(name)==value,(key,policy,name,value,actual[key][policy].get(name))


def run(runroot,build=None,absolute_deadline=None):
    from src import backend
    from validation.reference import reference_controls
    from validation.independent import records,event_records,check_trial
    from validation.codec import FixtureOracle,reconstruct_nodes
    started=time.monotonic();started_at=stamp()
    # Public deadline unit is UNIX epoch, matching the controller/RTL/timing APIs.
    remaining_global=max(0.,absolute_deadline-time.time()) if absolute_deadline is not None else MAX_SECONDS
    deadline=started+min(MAX_SECONDS,remaining_global)
    out=Path(runroot).resolve()/"audit/inherited_state_v1";out.mkdir(parents=True,exist_ok=False)
    old_affinity=os.sched_getaffinity(0);old_limit=resource.getrlimit(resource.RLIMIT_AS)
    old_handler=signal.getsignal(signal.SIGALRM);old_timer=signal.getitimer(signal.ITIMER_REAL)
    def stop_timeout(signum,frame):raise TimeoutError("original Stage0 absolute deadline reached")
    completed=[];originals={};approved=None;error=None;stop=None;per_level=[];service=[];quality=[];durations=[]
    try:
        os.sched_setaffinity(0,{min(old_affinity)});soft=min(2*1024**3,old_limit[0]) if old_limit[0]!=resource.RLIM_INFINITY else 2*1024**3
        resource.setrlimit(resource.RLIMIT_AS,(soft,old_limit[1]))
        signal.signal(signal.SIGALRM,stop_timeout);signal.setitimer(signal.ITIMER_REAL,max(.001,min(deadline-time.monotonic(),old_timer[0] if old_timer[0]>0 else MAX_SECONDS)))
        controls=reference_controls();assert controls["elapsed_seconds"]<=60
        save(out/"reference_controls.json",controls,exclusive=True)
        approved,mapping,configs=freeze_slice(OLD,out)
        originals,source_receipts=original_records(approved,mapping)
        missing=[i for i in approved["selected_trial_ids"] if i not in originals]
        save(out/"availability_missing_ancestry.json",dict(status="AVAILABLE_FOR_REPLAY" if not missing else "PARTIAL",
            original_internal_checkpoints_available=any("checkpoints" in row for row in originals.values()),
            deterministic_replay_required=True,missing_ids=missing,source_receipts=source_receipts,
            scope="immutable original dense outputs exist; internal state reconstructed by instrumented SAME-graph/SAME-seed execution"),exclusive=True)
        if build is None:
            candidate=HERE/"build/build_receipt.json"
            if not candidate.exists():raise Stage0Unavailable("instrumentation cache unavailable; Stage0 does not build native/gem5/RTL")
            build=load(candidate)
        backend.verify_build(build)
        if not (Path(build["binary"]).parent/"independent_hash.so").exists():
            raise Stage0Unavailable("input hash utility cache absent; run the small independent gate before Stage0")
        save(out/"instrumentation_build_receipt.json",build,exclusive=True)
        if time.monotonic()-started>120:raise TimeoutError("availability/hash gate exceeded120seconds")
        for trial in approved["selected_trial_ids"]:
            remaining=deadline-time.monotonic()
            if trial not in originals:stop="MISSING_ORIGINAL_ID";break
            if remaining<15 or durations and remaining<1.25*max(durations)+15:stop="ORIGINAL_STAGE0_TIME_BUDGET";break
            room=MAX_BYTES-output_bytes(out)-8*1024**2
            if room<1024**2:stop="STAGE0_OUTPUT_BUDGET";break
            single_started=time.monotonic();original=originals[trial]
            profile=dict(approved["original_job"]["profile"],graph_version="exp31_02_legacy_v1",event_codec="state_delta_v1")
            cfg=dict(job_id=f"inherited_legacy_{trial:06d}",producer_id=approved["original_job"]["job_id"],chunk_id=f"trial_{trial:06d}",
                profile=profile,stage="inherited_state_v1",seed_namespace=approved["original_job"]["seed_namespace"],
                trial_ids=[trial],seeds=[mapping[trial]["seeds"]],policies=["M0","M1","P0"],events_enabled=True,attribution_vectors=True,
                timeout_seconds=max(1,remaining-15),max_output_bytes=room,new_independent_samples=0)
            folder=out/"replays"/cfg["chunk_id"]
            result=backend.run_chunk(cfg,folder,build)
            if result["status"]!="DONE":stop=result.get("error") or "PARTIAL_REPLAY";break
            raw=list(records(folder/result["trial_file"]));assert len(raw)==1;row=raw[0]
            _compare_original(row,original)
            trace_receipt={};events=event_records(folder/result["events_file"],cfg,folder/"config.json",build,trace_receipt)
            oracle=FixtureOracle(profile,row["seeds"],build,row);reconstruction={}
            nodes=reconstruct_nodes(events,profile,oracle,reconstruction)
            checked=check_trial(row,profile,nodes,oracle.intended,reconstruction)
            assert trace_receipt["footer_verified"] and checked["event_records"]==result["event_records"]
            for policy,a in row["attribution"].items():
                for level in a["levels"]:
                    per_level.append(dict(trial_id=trial,policy=policy,level=level["level"],**level["counts"],xi_squared_norm=level["xi_squared_norm"]))
                    service.append(dict(trial_id=trial,policy=policy,level=level["level"],normal_checks=level["counts"]["normal_checks"],
                        nonzero_syndrome_alarms=level["counts"]["alarms"],decoder_CORRECTED=level["counts"]["decoder_CORRECTED"],
                        decoder_DUE=level["counts"]["decoder_DUE"],full_tuple_commits=level["counts"]["full_tuple_commits"],
                        timing_status="WORK_COUNTS_ONLY_NOT_NATIVE_LATENCY"))
            compact_attribution={policy:{key:value for key,value in a.items() if key!="signed_root_DATA_residual" and key!="levels"}|
                dict(levels=[{key:value for key,value in level.items() if not key.startswith("signed_")} for level in a["levels"]])
                for policy,a in row["attribution"].items()}
            root_outputs=reconstruction.pop("root_outputs")
            reconstruction["root_outputs_sha256"]=hashlib.sha256(json.dumps(root_outputs,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            quality.append(dict(trial_id=trial,seeds=row["seeds"],quality={p:{k:v for k,v in q.items() if k!="error"} for p,q in checked["metrics"].items()},
                signed_root_DATA_residuals={p:checked["metrics"][p]["error"] for p in ("M1","P0")},telescoping=checked["telescoping"],
                attribution=compact_attribution,full_signed_level_vectors_location=str(folder/result["trial_file"]),
                independent_input_and_gold=oracle.receipt,lossless_reconstruction=reconstruction,
                original_replay_exact=True,raw_sha256=result["raw_sha256"],events_sha256=result["events_sha256"]))
            completed.append(trial);durations.append(time.monotonic()-single_started)
            save(out/"progress.json",dict(completed_ids=completed,remaining_ids=[i for i in approved["selected_trial_ids"] if i not in completed],
                elapsed_seconds=time.monotonic()-started,output_bytes=output_bytes(out),new_independent_samples=0))
            if output_bytes(out)>=MAX_BYTES-4*1024**2 and len(completed)<len(approved["selected_trial_ids"]):stop="STAGE0_OUTPUT_BUDGET";break
        backend.verify_build(build)
    except (Stage0Unavailable,FileNotFoundError,TimeoutError) as exc:
        stop=type(exc).__name__+": "+str(exc)
    except BaseException as exc:
        error=type(exc).__name__+": "+str(exc)
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_handler)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])
        resource.setrlimit(resource.RLIMIT_AS,old_limit);os.sched_setaffinity(0,old_affinity)
    selected=approved["selected_trial_ids"] if approved else list(range(16));missing=[i for i in selected if i not in completed]
    for filename,rows in (("per_level_inheritance_and_local_repairs.csv",per_level),("normal_alarm_commit_service.csv",service)):
        fields=sorted({key for row in rows for key in row}) or ["trial_id","policy","level"]
        with (out/filename).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    save(out/"telescoping_and_root_quality.json",dict(status="PASS" if not missing and not error and not stop else "PARTIAL",attempts=quality,
        completed_ids=completed,missing_ids=missing,new_independent_samples=0))
    (out/"proposed_policy_screen.md").write_text("# Inherited-state Stage0 interpretation\n\n"
        "This is baseline attribution on original identities, not a guarded/cut-policy success rate or99%/P99 certificate. "
        "Tiny controls demonstrate BOTH harmful check-only-DUE parent actions and lost healing under a sticky-DUE bypass. "
        "A new history policy needs its own actual operands/semantic draws and approval; no runtime guard or trusted DATA cut was added. "
        "Use signed innovations and cross terms, not the sum of local error energies, to interpret root quality.\n")
    (out/"reproduction_commands.txt").write_text("# New empty output run; exact old IDs/seeds only, ZERO new independent samples\n"
        "python3 inherited_state.py --run /ABSENT/NEW_RUN_ROOT\n"
        "# Original source/profile/chunks and lossless compressed replay paths are pinned in approved_slice.json and replay result.json files.\n")
    resources=dict(status="FAIL" if error else "PASS" if not missing and not stop else "PARTIAL",started_at=started_at,elapsed_seconds=time.monotonic()-started,
        wall_cap_seconds=MAX_SECONDS,absolute_deadline_monotonic=deadline,workers=1,threads_per_worker=1,RAM_cap_bytes=2*1024**3,
        compact_output_cap_bytes=MAX_BYTES,output_bytes=output_bytes(out),completed_ids=completed,missing_ids=missing,stop_reason=stop,error=error,
        peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,new_independent_samples=0,main_campaign_launched=False)
    save(out/"resources.json",resources)
    receipt=dict(status=resources["status"],output=str(out),completed_ids=completed,missing_ids=missing,new_independent_samples=0,
        original_profile_job=approved["original_job"]["job_id"] if approved else None,elapsed_seconds=resources["elapsed_seconds"],
        output_bytes=output_bytes(out),error=error,stop_reason=stop,source_sha256=sha(__file__))
    save(out/"receipt.json",receipt)
    return receipt


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--run",type=Path,required=True);parser.add_argument("--deadline",type=float)
    args=parser.parse_args();print(json.dumps(run(args.run,absolute_deadline=args.deadline),indent=2))
