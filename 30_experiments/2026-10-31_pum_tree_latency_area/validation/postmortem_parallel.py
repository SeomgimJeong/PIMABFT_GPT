"""One post-EOF audit after a documented TIME_CAP; ZERO producer trials.

The frozen auditor and every numerical/statistical/trace helper are reused
unchanged. Only its four PREDECLARED canonical deep checks run concurrently.
The first capped audit, all original inputs and the original source freeze stay
immutable. This module is new postprocessing provenance, not sampling source.
"""
from pathlib import Path
import concurrent.futures as futures
import hashlib
import json
import multiprocessing
import os
import resource
import signal
import sys
import threading
import time

from . import audit as frozen

AUDITOR_SHA="ea191c09b6c2bc005163f1a22dd844269e2d4192f198c8abf7a8c6b151c2bf83"
CAP_BYTES=4*1024**3


def save(path,value):
    path=Path(path)
    with path.open("x") as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write("\n")


def _tree_rss(pid):
    rows={}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():continue
        try:
            tail=(entry/"stat").read_text().rsplit(")",1)[1].split()
            rows[int(entry.name)]=(int(tail[1]),int(tail[21])*os.sysconf("SC_PAGE_SIZE"))
        except (OSError,ValueError,IndexError):continue
    selected={pid};changed=True
    while changed:
        before=len(selected);selected.update(p for p,(parent,_) in rows.items() if parent in selected);changed=len(selected)!=before
    return sum(rows.get(p,(0,0))[1] for p in selected)


def _deep(task):
    root=Path(task["root"]);key=task["key"];folder,cfg,result,row=task["sample"];folder=Path(folder)
    os.sched_setaffinity(0,{task["cpu"]})
    assert frozen.sha(frozen.__file__)==AUDITOR_SHA
    started=time.monotonic();build=task["build"]
    oracle=frozen.FixtureOracle(cfg["profile"],row["seeds"],build,row);stream={};reconstruction={}
    events=(e for e in frozen.event_records(folder/result["events_file"],cfg,folder/"config.json",build,stream)
            if (e["trial_id"] if e["record_type"]=="event" else e["v"][0])==row["trial_id"])
    nodes=frozen.reconstruct_nodes(events,cfg["profile"],oracle,reconstruction)
    checked=frozen.check_trial(row,cfg["profile"],nodes,oracle.intended,reconstruction)
    return dict(t=key[0],p=key[1],trial_id=row["trial_id"],profile=cfg["profile"],source_chunk=str(folder.relative_to(root)),
        raw_sha256=result["raw_sha256"],events_sha256=result["events_sha256"],independent_input_gold=oracle.receipt,
        full_state_reconstruction={k:v for k,v in checked.items() if k!="metrics"},elapsed_seconds=time.monotonic()-started)


def _ledger(root):
    return {str(p.relative_to(root)):frozen.sha(p) for stage in ("benchmark","pilot","refinement_benchmark","refinement")
            for p in sorted((root/stage/"jobs").rglob("*")) if p.is_file()}


def _digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def run(root,absolute_deadline):
    root=Path(root).resolve();started=time.monotonic();out=root/"audit/postmortem_parallel_v1";out.mkdir(exist_ok=False)
    assert frozen.sha(frozen.__file__)==AUDITOR_SHA
    negative=root/"audit/postrun/negative_result.json";driver=root/"audit/postrun_driver_receipt.json"
    initial_negative=frozen.sha(negative);initial_driver=frozen.sha(driver);previous=frozen.load(driver)
    assert previous["status"]=="TIME_CAP" and not previous["changed_input_files"] and previous["new_producer_attempts"]==0
    assert frozen.load(negative)["error"]==previous["error"] and "original/900second" in previous["error"]
    eofpath=root/"postmortem/frozen_source_verification_at_EOF.json";eof=frozen.load(eofpath);original=frozen.load(root/"source_hashes.json")
    assert eof["status"]=="PASS" and eof["observed_source_hashes"]==original and not eof["changes_after_original_controller_EOF_before_any_repair"]
    affinity=sorted(os.sched_getaffinity(0))[:4];assert affinity
    os.sched_setaffinity(0,set(affinity));resource.setrlimit(resource.RLIMIT_AS,(CAP_BYTES,CAP_BYTES))
    build=frozen.load(root/"build_receipt.json");before=_ledger(root);assert _digest(before)==previous["input_set_sha256"]
    save(out/"declaration.json",dict(scope="same all-evidence gates and same four predeclared canonical deep samples, parallel scheduling only",
        frozen_auditor_sha256=AUDITOR_SHA,new_wrapper_sha256=frozen.sha(__file__),initial_TIME_CAP_negative_sha256=initial_negative,
        initial_TIME_CAP_driver_sha256=initial_driver,frozen_EOF_proof_sha256=frozen.sha(eofpath),original_deadline_unix=absolute_deadline,
        postmortem_wall_cap_seconds=1800,CPU_limit=len(affinity),aggregate_RAM_cap_bytes=CAP_BYTES,new_MC_samples=0))
    stopped=threading.Event();peak=[0];reason=[];pool=None
    old_handler=signal.getsignal(signal.SIGALRM);old_resource=signal.getsignal(signal.SIGUSR1);old_timer=signal.getitimer(signal.ITIMER_REAL)
    def stop(sig,frame):raise MemoryError("postmortem aggregate4GiB limit") if reason else TimeoutError("postmortem original absolute/1800s deadline")
    def watch():
        while not stopped.wait(.5):
            peak[0]=max(peak[0],_tree_rss(os.getpid()))
            if peak[0]>CAP_BYTES:reason.append("aggregate_RAM_cap");os.kill(os.getpid(),signal.SIGUSR1);return
    signal.signal(signal.SIGALRM,stop);signal.signal(signal.SIGUSR1,stop)
    budget=min(1800,max(.001,absolute_deadline-time.time()));signal.setitimer(signal.ITIMER_REAL,budget)
    guard=threading.Thread(target=watch,daemon=True);guard.start()
    def phase(name):
        save(out/(name+".json"),dict(status="PASS",elapsed_seconds=time.monotonic()-started));print(name,flush=True)
    try:
        frozen.stats()._quiescent(root,build);source=frozen.stats()._check_sources(root,build);phase("01_sources")
        producers,chunks,samples,tasks,canonical_samples,counts,gaps,nlevels=frozen._collect(root,build);phase("02_all_vectors_seeds_costs")
        report=frozen.stats()._check_reports(root,producers,samples,counts);phase("03_all_quality_CI_reports")
        scanner=frozen.prepare_trace_scan(Path(build["binary"]).parent);gate=frozen.load(root/"independent_validation.json")
        for field in ("source_sha256","binary_sha256"):assert scanner[field]==gate["independent_trace_scanner"][field]
        assert frozen.sha(Path(build["binary"]).parent/"independent_hash.so")==gate["independent_input_hash"]["binary_sha256"]
        for task in tasks:task["scanner"]=scanner
        workers=min(len(affinity),max(1,len(tasks)))
        pool=futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context("spawn"))
        scans=list(pool.map(frozen._scan_events,tasks));pool.shutdown();pool=None;phase("04_all_event_envelopes_CRC")
        legacy=frozen._stage0(root)
        selected=[dict(root=str(root),key=key,sample=(str(sample[0]),*sample[1:]),build=build,cpu=affinity[i%len(affinity)])
                  for i,(key,sample) in enumerate(sorted(canonical_samples.items()))]
        assert len(selected)==4 and {tuple(x["key"]) for x in selected}=={(t,p["p"]) for t in (1,3) for p in frozen.load(root/"config_snapshot.json")["fault_profiles"]}
        save(out/"fixed_deep_selection.json",dict(selection_rule="unchanged frozen audit: first completed benchmark in original plan order per(t,p), never outcome-selected",
            samples=[dict(key=x["key"],source_chunk=str(Path(x["sample"][0]).relative_to(root)),trial_id=x["sample"][3]["trial_id"]) for x in selected],new_MC_samples=0))
        pool=futures.ProcessPoolExecutor(max_workers=min(len(affinity),len(selected)),mp_context=multiprocessing.get_context("spawn"))
        canonical=[]
        for future in futures.as_completed([pool.submit(_deep,x) for x in selected]):
            result=future.result();canonical.append(result);save(out/f'deep_t{result["t"]}_p{result["p"]}.json',result)
        pool.shutdown();pool=None;canonical.sort(key=lambda x:(x["t"],x["p"]));phase("05_same_four_full_state_samples")
        frozen.stats()._check_sources(root,build);assert _ledger(root)==before
        assert frozen.sha(negative)==initial_negative and frozen.sha(driver)==initial_driver and frozen.sha(frozen.__file__)==AUDITOR_SHA
        laws=[dict(stage=stage,job_id=job,**p["fault_law"]) for (stage,job),p in producers.items()]
        receipt=dict(status="PASS",scope="all saved root/level coordinate innovations/norms/cross terms/vectors/seeded IDs/quality/CI/trace envelopes; same4fixed deep samples",
            **counts,**report,source_provenance=source,raw_chunks=chunks,all_MC_coordinate_levels_checked=nlevels,event_streams=len(scans),
            event_records=sum(s["events"] for s in scans),event_envelope_workers=workers,independent_trace_scanner=scanner,
            full_node_state_coverage=dict(legacy_Stage0=legacy,canonical_fixed_samples=canonical,selection_rule="unchanged first completed benchmark per(t,p)",all_heldout_nodes_independently_reconstructed=False),
            preserved_partial_coverage_gaps=gaps,fault_law_diagnostics=laws,logical_fault_diagnostic_warnings=[x["job_id"] for x in laws if x["complete_fixed_n"] and not x["eight_sigma_diagnostic"]],
            event_scan_scope="unchanged typed scanner: all compact identities/schema/flags/support-work/F/servicecount/CRC/SHA; not full states for every MC node",
            original_TIME_CAP_negative_sha256=initial_negative,original_TIME_CAP_driver_sha256=initial_driver,frozen_EOF_proof_sha256=frozen.sha(eofpath),
            unchanged_input_files=len(before),unchanged_input_set_sha256=_digest(before),frozen_auditor_sha256=AUDITOR_SHA,new_wrapper_sha256=frozen.sha(__file__),
            numerical_gate_equivalence="same unmodified _collect/check_vectors/_check_reports/_scan_events/check_trial/FixtureOracle/reconstruct_nodes; only four deep samples parallelized",
            new_MC_samples=0,heldout_started=False,physical_calibration="UNAVAILABLE",native_timing="UNAVAILABLE",peak_aggregate_RSS_bytes=peak[0],
            elapsed_seconds=time.monotonic()-started,finished_before_original_deadline=time.time()<absolute_deadline)
        save(out/"audit_receipt.json",receipt);return receipt
    except BaseException as error:
        if pool is not None:
            for process in pool._processes.values():
                if process.is_alive():process.terminate()
            pool.shutdown(wait=False,cancel_futures=True)
        save(out/"negative_result.json",dict(status="RESOURCE_OR_TIME_CAP" if isinstance(error,(TimeoutError,MemoryError)) else "DATA_OR_CODE_FAIL",error=type(error).__name__+": "+str(error),elapsed_seconds=time.monotonic()-started))
        raise
    finally:
        stopped.set();guard.join(timeout=2);signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_handler);signal.signal(signal.SIGUSR1,old_resource)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])


if __name__=="__main__":
    print(json.dumps(run(Path(sys.argv[1]),float(sys.argv[2])),indent=2))
