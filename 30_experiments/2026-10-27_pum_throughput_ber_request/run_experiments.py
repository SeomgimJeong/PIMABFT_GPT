#!/usr/bin/env python3
"""Build/test, plan and execute bounded October27 experiments with resume."""
from __future__ import annotations
import os
for _key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[_key]="1"
import argparse
from collections import Counter
import fcntl
import json
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/"src"))
os.environ["PYTHONPATH"]=str(BASE/"src")+(os.pathsep+os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else "")
from runtime import REPO,RUNS,EXPERIMENT_DIRS,now,stamp,sha,save,source_hashes,environment,configure_resources,rss_tree

STOP=False


def stop(signum,frame):
    global STOP
    STOP=True


def size(folder):
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file() and not p.is_symlink())


def resource_slots(settings):
    state=BASE/"validation/throughput/build_state.json"
    reserved=0
    if state.exists():
        try:
            native=json.loads(state.read_text())
            reserved=int(native.get("active_jobs",4)) if native.get("status")=="RUNNING" else 0
        except (ValueError,OSError):reserved=4
    return max(1,min(settings["max_jobs"],63-reserved))


def limits_text():
    return ("# Scope and remaining work\n\n"
        "These are exact integer functional and explicitly labeled timing-proxy experiments. "
        "Full native MIMDRAM MAT/LC/GB/timing support is a separate source bringup gate. "
        "A gem5 build alone does not validate full native MIMDRAM protection throughput. "
        "C2M_ECC_adapted uses actual nonlinear FR checks, observed-payload parity re-encoding and bounded replay; "
        "its conservative adapter is not claimed to be the optimal C2M RCA+ECC implementation.\n\n"
        "PuM primary moment-code SEC/DEC/TEC/QEC is tested at small G. "
        "Large moment DEC/TEC/QEC support enumeration is deliberately blocked. "
        "The scalable systematic integer-RS alternative has different C, exact widths and measured MAJ exposure, "
        "so its curves/costs remain separate. Native >64-bit arithmetic and decoder timing remain open.\n\n"
        "PIM uses61data+3checks mapped to64 existing logical owners. Wide checks are IDEAL_WIDE_CHECK until a real "
        "limb/carry schedule is validated. No PIM simulator is selected/installed and no native PIM throughput is reported. "
        "Storage XOR BER describes one frozen retention window, not native VRT/ECC reproduction.\n\n"
        "Original source/x/control/bank verifier/encoder/correction/publication paths are protected where declared. "
        "Data and checksum compute are faultable. PIEC has no retry. Permanent-lane catalogues are not iid device samples. "
        "A pilot finishing does not establish99% unless the specified one-sided bounds and tail requirement pass; "
        "precision targets remain unmet wherever the reported interval is wider than0.002.\n")


def build_and_validate(experiments,settings):
    folder=BASE/"validation"/("bringup_"+stamp());folder.mkdir(parents=True)
    before=source_hashes();commands=[]
    for label,argv in (("helper_selfcheck",[sys.executable,"tools/selfcheck.py"]),
                       ("all_unit_tests",[sys.executable,"-m","unittest","discover","-s","tests","-v"]),
                       ("C2M_adapter_tests",[sys.executable,"-m","unittest","src.throughput.test_adapter","-v"])):
        start=time.monotonic()
        result=subprocess.run(argv,cwd=BASE,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=1800)
        (folder/(label+".log")).write_text(result.stdout)
        commands.append(dict(argv=argv,returncode=result.returncode,elapsed_seconds=time.monotonic()-start))
        if result.returncode:
            save(folder/"receipt.json",dict(status="FAILED",commands=commands,source_hashes=before));raise RuntimeError(label+" failed")
    from pum.experiment import build
    for sanitized in (False,True):
        binary,metadata=build(sanitized)
        save(folder/("ubsan_build.json" if sanitized else "release_build.json"),dict(binary=str(binary),**metadata))
    # Actual C++/Python state/fault comparison with UBSAN for all strengths.
    from pum.experiment import run_job as pum_job
    from pim.experiment import run_job as pim_job
    smoke=[]
    for t in (1,2,3,4):
        spec=dict(G=4,M=4,K=16,m=4,t=t,r=2*t,scheme="MP",uniform_source_width=True,
                  sampling_mode="fixed_f",family="fixed_f",f=10,trials=8,seed=20261027,
                  sanitized=True,trace_limit=1)
        result=pum_job(spec,folder/("ubsan_t"+str(t)))
        assert result["trials"]==8
        smoke.append(dict(backend="pum",t=t,N=result["N"],trials=8,status="PASS"))
    for panel in ("accumulator_iid","storage_iid"):
        result=pim_job(dict(M=122,K=64,panel=panel,family="fixed_f",f=10,trials=8,seed=20261027,
            independent_trials=8,trace_limit=1,write_mapping=False),folder/("pim_"+panel))
        smoke.append(dict(backend="pim",panel=panel,N=result["N"],trials=8,status="PASS"))
    assert before==source_hashes(),"Source changed during validation; rerun after agents freeze"
    save(folder/"receipt.json",dict(status="PASS",finished_at=now(),experiments=experiments,
        commands=commands,smoke=smoke,source_hashes=source_hashes(),worker_settings=settings,
        native_status="Separate upstream source build/bringup; not implied by functional PASS"))
    print("Validation PASS: "+str(folder),flush=True)
    return folder


def create_run(experiment,args,settings,validation):
    root=RUNS/EXPERIMENT_DIRS[experiment]/(args.stage+"_"+stamp());root.mkdir(parents=True)
    config_path=Path(args.config).resolve() if args.config else BASE/"configs"/{"EXP-20261027-02":"pum_throughput.json","EXP-20261027-03":"pum_ber.json","EXP-20261027-04":"pim_ber.json"}[experiment]
    config=json.loads(config_path.read_text())
    if config["experiment_id"]!=experiment:
        raise ValueError("Config experiment_id mismatch")
    save(root/"config.json",config)
    save(root/"environment.json",environment())
    manifest=dict(status="PLANNING",experiment_id=experiment,stage=args.stage,created_at=now(),
         worker_settings=settings,source_hashes=source_hashes(),config_sha256=sha(config_path),
         input_hashes={str(p.relative_to(REPO)):sha(p) for p in [BASE/"README.md",BASE/"VSC_TASK.md",BASE/"BER_PROTOCOL.md",BASE/"PUM_THROUGHPUT.md",REPO/"RESEARCH_CONTEXT.md",REPO/"10_workspace/CURRENT.md"]},
         approval="User2026-10-27 instructed construct, build, repeatedly verify and start EXP02/03/04, max63 workers",
         validation=str(validation) if validation else None,planned_jobs=0,
         per_experiment_wall_seconds=args.wall_seconds or (14400 if args.stage=="main" else 3600),
         output_cap_MiB=500,planned_trials_per_f_across_seeds=args.trials_per_f,
         target_success_CI_halfwidth=.002,target_tail_mass=.0001,
         native_PIM_selection="DEFERRED_BY_USER",native_PIM_timing=False)
    receipts={str(p.relative_to(REPO)):sha(p) for directory in
              (BASE/"validation/codes_pum",BASE/"validation/pim",BASE/"validation/throughput")
              for p in directory.glob("*.json") if p.is_file() and p.name!="build_state.json"}
    manifest["independent_proof_and_source_receipts"]=receipts
    save(root/"code_proof/index.json",receipts)
    save(root/"manifest.json",manifest)
    (root/"LIMITATIONS.md").write_text(limits_text())
    from plan import probabilistic_profiles,throughput_jobs
    if experiment=="EXP-20261027-02":jobs=throughput_jobs(config,root,args.stage)
    else:jobs=probabilistic_profiles("pum" if experiment.endswith("03") else "pim",config,root,
          args.stage,args.trials_per_f,args.chunk_size)
    for item in jobs:
        item["spec"]["experiment_id"]=experiment
        folder=root/"jobs"/item["job_id"];folder.mkdir(parents=True)
        save(folder/"job.json",item)
    manifest.update(status="READY",planned_jobs=len(jobs),source_hashes=source_hashes())
    save(root/"manifest.json",manifest)
    save(root/"plan.json",dict(experiment_id=experiment,jobs=jobs,source_hashes=manifest["source_hashes"]))
    (root/"exact_commands.txt").write_text(" ".join(sys.argv)+"\n"+
        f"python3 {BASE/'run_experiments.py'} --experiment {experiment} --stage {args.stage} --resume {root} --jobs {settings['requested_jobs']}\n"+
        "Individual commands: python3 "+str(BASE/"src/worker.py")+" <jobs/JOB_ID/job.json>\n")
    print(f"{experiment} READY: {len(jobs)} jobs -> {root}",flush=True)
    return root


def execute(roots,settings):
    global STOP
    states={};pending=[];active={};locks=[]
    try:
        for root in roots:
            lock=(root/".execution.lock").open("w");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(lock)
            manifest=json.loads((root/"manifest.json").read_text())
            if manifest["source_hashes"]!=source_hashes():raise RuntimeError("Current sources differ from frozen plan; make a new run")
            plan=json.loads((root/"plan.json").read_text())
            for job in plan["jobs"]:
                p=root/"jobs"/job["job_id"]
                if json.loads((p/"job.json").read_text())!=job:
                    raise RuntimeError("Pending job no longer matches frozen plan: "+job["job_id"])
                if (p/"result.json").exists():
                    existing=json.loads((p/"result.json").read_text())
                    if existing.get("status")=="DONE" and "result" in existing:
                        if existing.get("job_sha256")!=sha(p/"job.json") or existing.get("spec")!=job["spec"]:
                            raise RuntimeError("Completed job provenance does not match frozen plan: "+job["job_id"])
                        continue
                pending.append((root,job))
            manifest.update(status="RUNNING",started_at=now(),supervisor_pid=os.getpid(),completed_jobs=manifest.get("completed_jobs",0))
            states[root]=dict(manifest=manifest,start=time.monotonic(),failed=0,completed=0,capped=False)
            save(root/"manifest.json",manifest)
            save(root/"pid.json",dict(supervisor_pid=os.getpid(),started_at=now(),argv=sys.argv,worker_cpus=settings["worker_cpus"]))
        # Interleave experiments while keeping each experiment's job order.
        order={root:i for i,root in enumerate(roots)}
        buckets={root:[] for root in roots}
        for root,j in pending:buckets[root].append(j)
        pending=[]
        for i in range(max((len(v) for v in buckets.values()),default=0)):
            for root in roots:
                if i<len(buckets[root]):pending.append((root,buckets[root][i]))
        last_update=0.;last_size_check=0.;last_source_check=0.;last_rss_check=0.;peak_rss=0
        while pending or active:
            current=time.monotonic()
            if current-last_rss_check>5:
                used=rss_tree(os.getpid())
                native_file=BASE/'validation/throughput/build_state.json'
                if native_file.exists():
                    native=json.loads(native_file.read_text())
                    if native.get('status')=='RUNNING' and native.get('pid'):used+=rss_tree(native['pid'])
                peak_rss=max(peak_rss,used);last_rss_check=current
                for state in states.values():state['manifest']['sampled_aggregate_owned_peak_RSS_bytes']=peak_rss
                if used>settings['aggregate_RSS_guard_bytes']:
                    for state in states.values():state.update(capped=True,cap_reason='AGGREGATE_RSS_GUARD')
            if current-last_source_check>30:
                current_sources=source_hashes()
                if any(state["manifest"]["source_hashes"]!=current_sources for state in states.values()):
                    STOP=True
                    for state in states.values():state["cap_reason"]="SOURCE_DRIFT_STOPPED_TO_AVOID_MIXED_VERSIONS"
                last_source_check=current
            for root,state in states.items():
                if current-state["start"]>state["manifest"]["per_experiment_wall_seconds"]:
                    state["capped"]=True;state["cap_reason"]="WALL_CAP"
                if current-last_size_check>20 and size(root)>state["manifest"]["output_cap_MiB"]*1048576:
                    state["capped"]=True;state["cap_reason"]="OUTPUT_CAP"
            if current-last_size_check>20:last_size_check=current
            pending=[(r,j) for r,j in pending if not states[r]["capped"]]
            while pending and len(active)<resource_slots(settings) and not STOP:
                root,job=pending.pop(0);state=states[root]
                if state["failed"]>=3:
                    state["capped"]=True;state["cap_reason"]="REPEATED_FAILURES";continue
                folder=root/"jobs"/job["job_id"]
                log=(folder/"worker.log").open("w")
                argv=[sys.executable,str(BASE/"src/worker.py"),str(folder/"job.json")]
                child=subprocess.Popen(argv,cwd=BASE,stdout=log,stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL,start_new_session=True)
                active[child.pid]=dict(process=child,root=root,job=job,start=current,log=log)
            for pid,item in list(active.items()):
                child=item["process"];state=states[item["root"]]
                elapsed=current-item["start"]
                if child.poll() is None and (STOP or state["capped"] or elapsed>item["job"]["timeout_seconds"]):
                    try:os.killpg(pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                    try:child.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        try:os.killpg(pid,signal.SIGKILL)
                        except ProcessLookupError:pass
                        child.wait()
                code=child.poll()
                if code is not None:
                    item["log"].close();folder=item["root"]/"jobs"/item["job"]["job_id"]
                    if code==0 and (folder/"result.json").exists():state["completed"]+=1
                    else:
                        state["failed"]+=1
                        save(folder/"supervisor_failure.json",dict(returncode=code,elapsed_seconds=elapsed,
                            status="STOPPED" if STOP else "PARTIAL" if state["capped"] else "FAILED"))
                    del active[pid]
            if current-last_update>30 or (not pending and not active):
                from aggregate import aggregate
                for root,state in states.items():
                    try:
                        result=aggregate(root,make_plots=not pending and not active)
                    except Exception:
                        (root/"aggregation_error.log").write_text(traceback.format_exc());result={}
                    state["manifest"].update(last_update=now(),active_jobs=sum(v["root"]==root for v in active.values()),
                          completed_jobs=result.get("completed_jobs",0),failed_jobs=state["failed"],
                          actual_max_worker_limit=resource_slots(settings),elapsed_this_invocation_seconds=current-state["start"])
                    save(root/"manifest.json",state["manifest"])
                print(now(),"active",len(active),"pending",len(pending),
                    "; ".join(f"{s['manifest']['experiment_id']} done={s['manifest'].get('completed_jobs',0)} failed={s['failed']}" for s in states.values()),flush=True)
                last_update=current
            if STOP:
                pending=[]
            time.sleep(.05)
        from aggregate import aggregate
        failed=False
        for root,state in states.items():
            count=0
            for p in (root/"jobs").glob("*/result.json"):
                item=json.loads(p.read_text())
                if item.get("status")=="DONE" and "result" in item and item.get("job_sha256")==sha(p.parent/"job.json"):
                    count+=1
            complete=count==state["manifest"]["planned_jobs"]
            state["manifest"].update(status="DONE_PILOT" if complete else "STOPPED_PARTIAL" if STOP else "PARTIAL",
                finished_at=now(),completed_jobs=count,active_jobs=0,
                stop_reason=state.get("cap_reason"),elapsed_this_invocation_seconds=time.monotonic()-state["start"],
                overall_request_status="PARTIAL: native/precision/main limitations separately recorded")
            save(root/"manifest.json",state["manifest"])
            aggregate(root,make_plots=True)
            failed|=not complete
        return 1 if failed else 0
    finally:
        for item in active.values():
            try:os.killpg(item["process"].pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:item['process'].wait(timeout=2)
            except subprocess.TimeoutExpired:
                try:os.killpg(item['process'].pid,signal.SIGKILL)
                except ProcessLookupError:pass
                item['process'].wait()
            item['log'].close()
        for lock in locks:lock.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--experiment",default="all",choices=["all",*EXPERIMENT_DIRS])
    p.add_argument("--stage",choices=["bringup","pilot","main","status","aggregate"],default="pilot")
    p.add_argument("--config");p.add_argument("--jobs",type=int,default=63)
    p.add_argument("--resume",type=Path);p.add_argument("--wall-seconds",type=int)
    p.add_argument("--trials-per-f",type=int,default=1000);p.add_argument("--chunk-size",type=int,default=64)
    p.add_argument("--skip-validation",action="store_true",help="Only with a current matching validation receipt")
    p.add_argument("--plan-only",action="store_true")
    args=p.parse_args()
    if args.trials_per_f<3 or args.chunk_size<1:p.error("trials>=3 and chunk-size>=1 required")
    if args.config and args.experiment=="all":p.error("--config needs one experiment")
    if args.stage in ("status","aggregate"):
        if not args.resume:p.error("--resume required for status/aggregate")
        if args.stage=="aggregate":
            from aggregate import aggregate
            print(json.dumps(aggregate(args.resume),indent=2))
        else:
            print((args.resume/"manifest.json").read_text())
            if (args.resume/"aggregate_status.json").exists():print((args.resume/"aggregate_status.json").read_text())
        return 0
    settings=configure_resources(args.jobs)
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop)
    experiments=list(EXPERIMENT_DIRS) if args.experiment=="all" else [args.experiment]
    if args.resume:return execute([args.resume.resolve()],settings)
    if args.skip_validation:
        candidates=sorted((BASE/"validation").glob("bringup_*/receipt.json"))
        matching=[q for q in candidates if json.loads(q.read_text()).get("status")=="PASS" and json.loads(q.read_text()).get("source_hashes")==source_hashes()]
        if not matching:raise RuntimeError("No current matching validation receipt")
        validation=matching[-1].parent
    else:validation=build_and_validate(experiments,settings)
    if args.stage=="bringup":return 0
    roots=[create_run(experiment,args,settings,validation) for experiment in experiments]
    batch=BASE/"runs"/stamp();batch.mkdir(parents=True)
    save(batch/"batch.json",dict(status="READY" if args.plan_only else "RUNNING",roots=list(map(str,roots)),
         supervisor_pid=os.getpid(),worker_settings=settings,source_hashes=source_hashes()))
    print("Batch manifest: "+str(batch/"batch.json"),flush=True)
    if args.plan_only:return 0
    result=execute(roots,settings)
    save(batch/"batch.json",dict(status="FINISHED" if result==0 else "PARTIAL",roots=list(map(str,roots)),
         supervisor_pid=os.getpid(),worker_settings=settings,source_hashes=source_hashes()))
    return result


if __name__=="__main__":
    try:raise SystemExit(main())
    except Exception as error:
        print("FAILED:",error,file=sys.stderr);traceback.print_exc();raise SystemExit(1)
