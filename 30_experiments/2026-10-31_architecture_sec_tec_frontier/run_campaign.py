"""Bounded staged EXP-20261031-02 campaign with fixed-identity parallel chunks."""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
from datetime import datetime
import csv
import gzip
import hashlib
import importlib
import json
import math
import multiprocessing
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time
import traceback

# Set before any NumPy/SciPy/backend import. One worker means one CPU thread.
for _name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[_name]="1"

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
RUNS=HERE.parent/"runs/EXP-20261031-02_architecture_sec_tec_frontier"
sys.path.insert(0,str(HERE))
import plan


def stamp():
    return datetime.now().astimezone().isoformat()


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def _jsonable(value):
    if isinstance(value,Path):
        return str(value)
    if isinstance(value,dict):
        return {str(key):_jsonable(item) for key,item in value.items()}
    if isinstance(value,(tuple,list)):
        return [_jsonable(item) for item in value]
    return value


def save(path,value,exclusive=False):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if exclusive and path.exists():
        raise FileExistsError(f"refusing to overwrite frozen evidence: {path}")
    descriptor,temporary=tempfile.mkstemp(prefix="."+path.name+".",dir=path.parent)
    with os.fdopen(descriptor,"w") as stream:
        json.dump(_jsonable(value),stream,indent=2,sort_keys=True,allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    if exclusive:
        try:
            os.link(temporary,path)
        finally:
            os.unlink(temporary)
    else:
        os.replace(temporary,path)
    descriptor=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def source_hashes():
    return {str(path.relative_to(REPO)):sha(path) for path in sorted(HERE.rglob("*")) if path.is_file()
            and not any(part in {"build","__pycache__",".cache"} for part in path.relative_to(HERE).parts)
            and not any(part.startswith(("development_gate_","production_gate_")) for part in path.relative_to(HERE).parts)
            and path.suffix in {".py",".cpp",".hpp",".h",".sh",".json"}}


def proc_record(pid):
    try:
        fields=(Path("/proc")/str(pid)/"stat").read_text().rsplit(")",1)[1].split()
        return {"pid":int(pid),"parent":int(fields[1]),"group":int(fields[2]),"start_tick":int(fields[19]),
                "rss":int(fields[21])*os.sysconf("SC_PAGE_SIZE")}
    except (OSError,ValueError,IndexError):
        return None


def process_tree(pid):
    records={}
    for entry in Path("/proc").iterdir():
        if entry.name.isdigit():
            record=proc_record(int(entry.name))
            if record:
                records[record["pid"]]=record
    owned={pid}
    while True:
        expanded=owned|{record["pid"] for record in records.values() if record["parent"] in owned}
        if expanded==owned:
            break
        owned=expanded
    return {key:records[key] for key in owned if key in records}


def terminate_owned_descendants():
    records=[record for pid,record in process_tree(os.getpid()).items() if pid!=os.getpid()]
    for record in records:
        current=proc_record(record["pid"])
        if current and current["start_tick"]==record["start_tick"]:
            try:os.kill(record["pid"],signal.SIGTERM)
            except ProcessLookupError:pass
    until=time.monotonic()+2
    while time.monotonic()<until:
        if not any((current:=proc_record(record["pid"])) and current["start_tick"]==record["start_tick"]
                   for record in records):
            break
        time.sleep(.1)
    for record in records:
        current=proc_record(record["pid"])
        if current and current["start_tick"]==record["start_tick"]:
            try:os.kill(record["pid"],signal.SIGKILL)
            except ProcessLookupError:pass


def output_bytes(root):
    total=0
    for path in Path(root).rglob("*"):
        try:
            if path.is_file():
                total+=path.stat().st_size
        except FileNotFoundError:
            pass
    return total


def _recover_chunk(folder,config,reason):
    """Checkpoint readable complete lines without modifying damaged originals."""
    folder=Path(folder)
    existing=folder/"result.json"
    if existing.exists():
        return json.loads(existing.read_text())
    chosen=None
    raw=[]
    diagnostic=[]
    candidates=[folder/"trials.jsonl.gz",*sorted(folder.glob("*trials*.gz*"))]
    for path in dict.fromkeys(candidates):
        if not path.is_file():
            continue
        rows=[]
        try:
            with gzip.open(path,"rt") as stream:
                for line in stream:
                    row=json.loads(line)
                    trial=row.get("trial_id",row.get("trial"))
                    if type(trial) is not int or trial not in config["trial_ids"]:
                        raise ValueError("partial stream has an unplanned identity")
                    if row.get("seeds")!=config["seeds"][config["trial_ids"].index(trial)]:
                        raise ValueError("partial stream seed differs from frozen config")
                    rows.append(row)
        except (OSError,EOFError,ValueError) as exc:
            diagnostic.append({"path":path.name,"error":str(exc),"readable_complete_records":len(rows),"sha256":sha(path)})
        if len(rows)>len(raw):
            chosen,raw=path,rows
    filename="recovered_trials.jsonl.gz"
    if raw:
        destination=folder/filename
        payload=gzip.compress("".join(plan.canonical(row)+"\n" for row in raw).encode(),compresslevel=3,mtime=0)
        descriptor,temporary=tempfile.mkstemp(prefix=".recovered.",dir=folder)
        with os.fdopen(descriptor,"wb") as stream:
            stream.write(payload);stream.flush();os.fsync(stream.fileno())
        os.replace(temporary,destination)
    ids=[row.get("trial_id",row.get("trial")) for row in raw]
    result={"job_id":config["job_id"],"producer_id":config["producer_id"],"chunk_id":config["chunk_id"],
            "profile":config["profile"],"stage":config["stage"],"seed_namespace":config["seed_namespace"],
            "planned_attempts":len(config["trial_ids"]),"completed_attempts":len(ids),"trial_ids":config["trial_ids"],
            "completed_trial_ids":ids,"missing_trial_ids":sorted(set(config["trial_ids"])-set(ids)),
            "status":"PARTIAL_RECOVERED" if raw else "INFRASTRUCTURE_FAILED","reason":reason,
            "trial_file":filename if raw else "trials.jsonl.gz","raw_sha256":sha(folder/filename) if raw else None,
            "recovery_source":chosen.name if chosen else None,"recovery_diagnostics":diagnostic,
            "original_streams_preserved":True,"replay_is_not_added_samples":True}
    save(existing,result,exclusive=True)
    return result


def _worker(config,folder,build,cpu,as_limit):
    os.setsid()
    os.sched_setaffinity(0,{cpu})
    resource.setrlimit(resource.RLIMIT_AS,(as_limit,as_limit))
    resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2))
    def stop(signum,frame):
        raise InterruptedError(f"owned chunk received signal {signum}; preserve completed records")
    signal.signal(signal.SIGTERM,stop)
    folder=Path(folder)
    started=time.monotonic()
    save(folder/"execution.json",{"status":"RUNNING","started_at":stamp(),"pid":os.getpid(),
          "start_tick":proc_record(os.getpid())["start_tick"],"cpu":cpu,"planned_trial_ids":config["trial_ids"]})
    try:
        import contextlib
        with (folder/"worker.log").open("a") as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
            backend=importlib.import_module("src.backend")
            result=backend.run_chunk(config,folder,build=build)
        if not isinstance(result,dict):
            raise TypeError("backend.run_chunk must return a result dictionary")
        result.setdefault("host_wall_seconds",time.monotonic()-started)
        if not (folder/"result.json").exists():
            save(folder/"result.json",result,exclusive=True)
        save(folder/"execution.json",{"status":result.get("status","UNKNOWN"),"finished_at":stamp(),
              "host_wall_seconds":time.monotonic()-started,"peak_worker_self_RSS_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024})
    except BaseException as exc:
        (folder/"worker_failure.txt").write_text(traceback.format_exc())
        _recover_chunk(folder,config,f"{type(exc).__name__}: {exc}")
        save(folder/"execution.json",{"status":"WORKER_EXCEPTION","finished_at":stamp(),"error":str(exc),
              "host_wall_seconds":time.monotonic()-started})


def _fixture_worker(config,folder,build,cpu,as_limit):
    """Metadata-only selftest worker; never selected by a real Campaign."""
    os.setsid()
    os.sched_setaffinity(0,{cpu})
    folder=Path(folder)
    path=folder/"trials.jsonl.gz"
    with gzip.open(path,"wt") as stream:
        for index,trial in enumerate(config["trial_ids"]):
            row={"trial_id":trial,"trial":trial,"seeds":config["seeds"][index],"gold":[1,2],
                 "outputs":{label:[1,2] for label in plan.POLICIES},
                 "policy_costs":{label:{"MAJ":1,"capture_field_bytes":2,"normal_verification_terms":0}
                                 for label in plan.POLICIES},"counters":{label:{} for label in plan.POLICIES}}
            stream.write(plan.canonical(row)+"\n")
    if build.get("fixture_pause"):
        time.sleep(build["fixture_pause"])
    save(folder/"result.json",{**{key:config[key] for key in ("job_id","producer_id","chunk_id","profile","stage",
           "seed_namespace","trial_ids")},"planned_attempts":len(config["trial_ids"]),
           "completed_attempts":len(config["trial_ids"]),"completed_trial_ids":config["trial_ids"],
           "status":"DONE","trial_file":"trials.jsonl.gz","raw_sha256":sha(path)},exclusive=True)


class Campaign:
    def __init__(self,args):
        self.args=args
        self.config=json.loads((HERE/"config.json").read_text())
        self.started=time.monotonic()
        self.started_unix=time.time()
        self.wall_cap=min(args.wall_seconds,self.config["resources"]["wall_seconds"])
        self.deadline=self.started+self.wall_cap
        self.publication_reserve=min(900,max(30,self.wall_cap//10))
        self.sampling_deadline=self.deadline-self.publication_reserve
        self.cancelled=None
        self.active={}
        self.worker_seconds=0.0
        self.memory_peak=0
        self.context=multiprocessing.get_context("spawn")
        affinity=sorted(os.sched_getaffinity(0))
        reserve=self.config["resources"]["reserve_logical_cpus"]
        if len(affinity)<=reserve:
            raise RuntimeError("cannot reserve two logical CPUs and run a worker in current affinity")
        usable=affinity[:-reserve]
        core_file=HERE.parent/"core_config.txt"
        text=core_file.read_text() if core_file.exists() else ""
        words=" ".join(line.split("#",1)[0] for line in text.splitlines()).split()
        if words and (len(words)!=1 or not words[0].isdigit() or int(words[0])<1):
            raise ValueError("core_config.txt must be empty/comment-only or one positive integer")
        core_limit=int(words[0]) if words else len(usable)
        available=int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()
                           if line.startswith("MemAvailable:")))*1024
        self.memory_cap=min(16*1024**3,available//4)
        self.workers=min(args.workers,self.config["resources"]["maximum_workers"],len(usable),core_limit,
                         max(1,(self.memory_cap-512*1024**2)//(768*1024**2)))
        if self.memory_cap<1024**3:
            raise RuntimeError("less than1GiB aggregate allowed memory; no safe worker admission")
        self.cpus=usable[:self.workers]
        self.child_as=min(2*1024**3,self.memory_cap//(self.workers+1))
        os.sched_setaffinity(0,set(self.cpus))
        resource.setrlimit(resource.RLIMIT_AS,(self.memory_cap,self.memory_cap))
        self.output_cap=self.config["resources"]["max_output_GiB"]*1024**3
        self.out=(args.output or RUNS/datetime.now().astimezone().strftime("campaign_%Y%m%dT%H%M%S_%f%z")).resolve()
        self.out.mkdir(parents=True,exist_ok=False)
        self.frozen_sources=source_hashes()
        self.rates={}
        self.all_profiles=plan.pilot_candidates(self.config)+plan.plane_candidates(self.config)
        self.coverage=[]
        self.build=None
        self.stage_results={}
        self.worker_target=_worker
        self.manifest={"experiment_id":"EXP-20261031-02","status":"PREPARING",
             "started_at":datetime.fromtimestamp(self.started_unix).astimezone().isoformat(),
             "controller_pid":os.getpid(),"controller_start_tick":proc_record(os.getpid())["start_tick"],
             "base_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),
             "mode":args.mode,"workers":self.workers,"worker_cpus":self.cpus,"reserved_logical_cpus":affinity[-reserve:],
             "initial_affinity":affinity,"core_config_text":text,"threads_per_worker":1,
             "aggregate_RAM_cap_bytes":self.memory_cap,"per_worker_AS_cap_bytes":self.child_as,
             "wall_seconds_cap":self.wall_cap,"original_deadline_unix":self.started_unix+self.wall_cap,
             "publication_reserve_seconds":self.publication_reserve,"raw_output_cap_bytes":self.output_cap,
             "stages":{},"no_outcome_dependent_confirmation_stopping":True,"native_timing":"OPEN",
             "physical_CS_calibration":"UNAVAILABLE; graph-IID transfer proxies","real_model_accuracy_or_PPL":"OPEN"}
        save(self.out/"manifest.json",self.manifest)
        save(self.out/"config_snapshot.json",self.config,exclusive=True)
        save(self.out/"source_hashes.json",self.frozen_sources,exclusive=True)
        save(self.out/"environment.json",{"argv":sys.argv,"python":sys.version,"MemAvailable_bytes":available,
             "initial_affinity":affinity,"pid":os.getpid(),"thread_environment":{key:os.environ[key] for key in
                 ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS")}},exclusive=True)
        save(self.out/"pid.json",{"pid":os.getpid(),"start_tick":proc_record(os.getpid())["start_tick"],
             "started_at":stamp(),"controller_source":str(Path(__file__).resolve())},exclusive=True)
        for signum in (signal.SIGINT,signal.SIGTERM):
            signal.signal(signum,self._signal)
        print(json.dumps({"run":str(self.out),"workers":self.workers,"status":"PREPARING"}),flush=True)

    def _signal(self,signum,frame):
        self.cancelled=f"CONTROLLER_SIGNAL_{signum}"

    def persist(self):
        self.manifest.update(elapsed_wall_seconds=time.monotonic()-self.started,
              consumed_worker_seconds=self.worker_seconds,
              active_worker_seconds=sum(time.monotonic()-entry["started"] for entry in self.active.values()),
              peak_owned_RSS_bytes=self.memory_peak,current_output_bytes=output_bytes(self.out))
        save(self.out/"manifest.json",self.manifest)
        save(self.out/"coverage_plan.json",{"candidates":self.coverage})

    def reason(self,stage_deadline=None):
        if self.cancelled:
            return self.cancelled
        if time.monotonic()>=self.sampling_deadline:
            return "ORIGINAL_CAMPAIGN_SAMPLING_DEADLINE"
        if stage_deadline is not None and time.monotonic()>=stage_deadline:
            return "STAGE_WALL_CAP"
        owned=process_tree(os.getpid())
        rss=sum(entry["rss"] for entry in owned.values())
        self.memory_peak=max(self.memory_peak,rss)
        if rss>self.memory_cap:
            return "AGGREGATE_MEMORY_CAP"
        if output_bytes(self.out)>self.output_cap-64*1024**2:
            return "OUTPUT_CAP_HEADROOM"
        return None

    def stop_workers(self):
        owned=[]
        for entry in self.active.values():
            process=entry["process"]
            record=proc_record(process.pid)
            if record and record["start_tick"]==entry["start_tick"]:
                owned.extend(process_tree(process.pid).values())
                if record["group"]==process.pid:
                    try:os.killpg(process.pid,signal.SIGTERM)
                    except ProcessLookupError:pass
                else:
                    process.terminate()
        until=time.monotonic()+5
        while time.monotonic()<until and any(entry["process"].is_alive() for entry in self.active.values()):
            time.sleep(.1)
        for record in owned:
            now=proc_record(record["pid"])
            if now and now["start_tick"]==record["start_tick"]:
                try:os.kill(record["pid"],signal.SIGKILL)
                except ProcessLookupError:pass
        for entry in self.active.values():
            entry["process"].join(timeout=1)
            self.worker_seconds+=time.monotonic()-entry["started"]
            _recover_chunk(entry["folder"],entry["config"],self.cancelled or "DECLARED_RESOURCE_STOP")
        self.active.clear()

    def _gate(self):
        self.manifest["stages"]["validation"]={"status":"RUNNING","started_at":stamp()}
        self.persist()
        def timeout(signum,frame):
            raise TimeoutError("bounded validation/build gate reached original time budget")
        old=signal.signal(signal.SIGALRM,timeout)
        seconds=min(1800,max(1,self.sampling_deadline-time.monotonic()))
        signal.setitimer(signal.ITIMER_REAL,seconds)
        before=time.monotonic()
        try:
            result=subprocess.run([sys.executable,str(HERE/"preflight.py")],cwd=HERE,capture_output=True,text=True,
                                  timeout=max(1,min(120,seconds)))
            (self.out/"preflight.stdout").write_text(result.stdout)
            (self.out/"preflight.stderr").write_text(result.stderr)
            result.check_returncode()
            preflight=json.loads(result.stdout)
            if preflight.get("status")!="PASS":
                raise RuntimeError("published discovery/design preflight did not pass")
            save(self.out/"preflight_receipt.json",preflight,exclusive=True)
            backend=importlib.import_module("src.backend")
            self.build=backend.prepare(HERE/"build")
            save(self.out/"build_receipt.json",self.build,exclusive=True)
            validation=backend.validate_backend(self.build,self.out/"validation")
            save(self.out/"independent_validation.json",validation,exclusive=True)
            if validation.get("status")!="PASS":
                raise RuntimeError("independent backend validation did not PASS")
            self.manifest["stages"]["validation"].update(status="DONE",finished_at=stamp(),host_wall_seconds=time.monotonic()-before)
        except BaseException:
            terminate_owned_descendants()
            raise
        finally:
            signal.setitimer(signal.ITIMER_REAL,0)
            signal.signal(signal.SIGALRM,old)
            self.persist()

    def supported(self,candidate):
        architectures=self.build.get("implemented_architectures",self.build.get("architectures",[]))
        if isinstance(architectures,dict):
            architectures=[key for key,value in architectures.items() if value in (True,"IMPLEMENTED","PASS")]
        if not architectures or candidate["architecture"] not in architectures:
            return False,"architecture implementation/validation gate unavailable"
        if not plan.supported_code(candidate["g"],candidate["t"]):
            return False,"new large-g TEC decoder/precision/runtime gate unavailable"
        return True,"validated backend scope"

    def run_stage(self,stage,profiles,attempts,wall_cap,chunk_size=16):
        namespace=f"EXP-20261031-02/{self.out.name}/{stage}/v1"
        frozen=plan.make_plan(stage,profiles,attempts,namespace)
        frozen["frozen_at"]=stamp()
        frozen["selection_precedes_all_stage_draws"]=True
        save(self.out/stage/"plan.json",frozen,exclusive=True)
        pending=plan.chunks(frozen,chunk_size)
        original_chunks=list(pending)
        started=time.monotonic()
        deadline=min(self.sampling_deadline,started+wall_cap)
        self.manifest["stages"][stage]={"status":"RUNNING","started_at":stamp(),"producers":len(profiles),
             "planned_attempts":len(profiles)*attempts,"planned_chunks":len(pending),"chunk_size":chunk_size,
             "wall_seconds_cap":wall_cap,"namespace":namespace,"completed_chunks":0}
        self.persist()
        completed=[]
        stop=None
        while pending or self.active:
            stop=self.reason(deadline)
            if stop:
                self.cancelled=self.cancelled or stop
                self.stop_workers()
                # A stage cap need not cancel a later stage, but remains historical.
                if self.cancelled=="STAGE_WALL_CAP":
                    self.cancelled=None
                break
            free=[cpu for cpu in self.cpus if cpu not in {entry["cpu"] for entry in self.active.values()}]
            while pending and free:
                config=pending.pop(0)
                cpu=free.pop(0)
                folder=self.out/stage/"jobs"/config["chunk_id"]
                folder.mkdir(parents=True,exist_ok=False)
                save(folder/"config.json",config,exclusive=True)
                process=self.context.Process(target=self.worker_target,args=(config,str(folder),self.build,cpu,self.child_as))
                process.start()
                record=proc_record(process.pid)
                self.active[config["chunk_id"]]={"process":process,"config":config,"folder":folder,"cpu":cpu,
                         "started":time.monotonic(),"start_tick":record["start_tick"] if record else None}
            for key,entry in list(self.active.items()):
                process=entry["process"]
                if process.is_alive():
                    continue
                process.join()
                elapsed=time.monotonic()-entry["started"]
                self.worker_seconds+=elapsed
                result=_recover_chunk(entry["folder"],entry["config"],f"worker_exit_{process.exitcode}")
                completed.append({"config":entry["config"],"result":result,"host_wall_seconds":elapsed})
                del self.active[key]
                self.manifest["stages"][stage]["completed_chunks"]+=1
            self.persist()
            if pending or self.active:
                time.sleep(.5)
        # Include partial receipts created while terminating owned workers.
        final=[]
        for config in original_chunks:
            folder=self.out/stage/"jobs"/config["chunk_id"]
            path=folder/"result.json"
            if path.exists():
                result=json.loads(path.read_text())
                final.append({"config":config,"result":result})
        done=sum(entry["result"].get("status")=="DONE" for entry in final)
        all_done=done==len(original_chunks)
        self.manifest["stages"][stage].update(status="NOT_ADMITTED_BUDGET_OR_UNAVAILABLE" if not profiles else "DONE" if all_done else "PARTIAL",finished_at=stamp(),
             host_wall_seconds=time.monotonic()-started,done_chunks=done,
             completed_attempts=sum(entry["result"].get("completed_attempts",0) for entry in final),
             unstarted_chunk_ids=[config["chunk_id"] for config in pending],stop_reason=stop)
        self.stage_results[stage]=final
        # Timings come from actual complete chunks, never a1024 quality screen.
        totals=defaultdict(lambda:[0.0,0])
        elapsed_by_id={entry["config"]["chunk_id"]:entry["host_wall_seconds"] for entry in completed}
        for entry in final:
            config,result=entry["config"],entry["result"]
            if result.get("status")!="DONE" or not result.get("completed_attempts"):
                continue
            key=plan.digest(config["profile"])
            totals[key][0]+=elapsed_by_id.get(config["chunk_id"],result.get("host_wall_seconds",0))
            totals[key][1]+=result["completed_attempts"]
        for key,(seconds,n) in totals.items():
            if seconds>0:
                self.rates[key]=max(self.rates.get(key,0),seconds/n)
        self.persist()
        print(json.dumps({"run":str(self.out),"stage":stage,"status":self.manifest["stages"][stage]["status"],
                          "completed_attempts":self.manifest["stages"][stage]["completed_attempts"]}),flush=True)
        return all_done

    def admit(self,stage,candidates,attempts,stage_cap,limit):
        selected=[]
        ledger=[]
        remaining=min(stage_cap,max(0,self.sampling_deadline-time.monotonic()))
        for candidate in candidates:
            supported,reason=self.supported(candidate)
            estimate=plan.estimated_wall(selected+[candidate],attempts,self.rates,self.workers)
            accept=supported and len(selected)<limit and estimate<=remaining
            if accept:
                selected.append(candidate)
            else:
                reason=reason if not supported else "producer cap" if len(selected)>=limit else "projected fixed batch exceeds remaining original budget"
            entry={"stage":stage,"profile":candidate,"status":"ADMITTED" if accept else "UNAVAILABLE" if not supported else "NOT_ADMITTED_BUDGET",
                   "reason":reason,"estimated_combined_wall_seconds":estimate if math.isfinite(estimate) else None,
                   "available_seconds":remaining,"attempts":attempts,"rate_source":"actual4K benchmark/discovery host runtime; no quality pruning"}
            ledger.append(entry)
            self.coverage.append(entry)
        save(self.out/f"{stage}_runtime_admission.json",{"frozen_at":stamp(),"ledger":ledger,
             "safety_factor":1.35,"projection":"fixed chunk LPT on actual worker count","outcome_based_heldout_admission":False},exclusive=True)
        return selected

    def report_rows(self):
        reporting=importlib.import_module("reporting")
        receipt=reporting.aggregate(self.out,make_plots=False)
        if receipt["status"]!="PASS":
            raise RuntimeError("reporting detected invalid raw evidence; sampling will not continue")
        costs={(row["stage"],row["job_id"],row["policy"]):row for row in csv.DictReader((self.out/"costs.csv").open())}
        rows=[]
        for row in csv.DictReader((self.out/"frontier.csv").open()):
            if row["stage"] not in ("pilot","refinement"):
                continue
            cost=costs[(row["stage"],row["job_id"],row["policy"])]
            row.update({key:float(value) for key,value in cost.items() if key.endswith("_mean") and value not in ("NA","")})
            rows.append(row)
        return rows

    def run(self):
        complete=False
        try:
            self._gate()
            if self.args.mode=="validate":
                complete=True
            else:
                supported=[]
                for candidate in self.all_profiles:
                    ok,reason=self.supported(candidate)
                    if ok:
                        supported.append(candidate)
                    else:
                        self.coverage.append({"stage":"benchmark","profile":candidate,"status":"UNAVAILABLE","reason":reason})
                for t in (3,):
                    for g in (16,32,64):
                        self.coverage.append({"stage":"declared_code_gate","code":"TEC","g":g,"status":"UNAVAILABLE",
                             "reason":"new large-g integer decoder/precision/runtime gate not passed; mathematical moment fallback not executed"})
                benchmark_done=self.run_stage("benchmark",supported,1,900,chunk_size=1)
                pilot=self.admit("pilot",supported,self.config["search"]["pilot_attempts"],3600,
                                 self.config["search"]["max_pilot_profiles"])
                pilot_done=self.run_stage("pilot",pilot,self.config["search"]["pilot_attempts"],3600)
                complete=benchmark_done and pilot_done and bool(pilot)
                if self.args.mode=="full" and not self.reason():
                    rows=self.report_rows()
                    refine=plan.refinement_candidates(self.config,rows)
                    refinement_started=time.monotonic()
                    # A new neighbor needs an actual4K benchmark before admission.
                    unknown=[candidate for candidate in refine if plan.digest(candidate) not in self.rates]
                    if unknown:
                        self.run_stage("refinement_benchmark",unknown,1,600,chunk_size=1)
                    refinement_remaining=max(0,2700-(time.monotonic()-refinement_started))
                    admitted=self.admit("refinement",refine,self.config["search"]["refinement_attempts"],refinement_remaining,
                                        self.config["search"]["max_refinement_profiles"])
                    refined=self.run_stage("refinement",admitted,self.config["search"]["refinement_attempts"],refinement_remaining)
                    complete=complete and refined
                    rows=self.report_rows()
                    nominations=plan.confirmation_nominations(self.config,rows)
                    save(self.out/"confirmation_nominations.json",{"frozen_at":stamp(),"nominations":nominations,
                         "basis":"completed4K discovery/refinement only; point estimates nominate but do not certify", "fixed_attempts":2000},exclusive=True)
                    finalists=self.admit("confirmation",[entry["profile"] for entry in nominations],2000,
                                         max(0,self.sampling_deadline-time.monotonic()),self.config["search"]["max_confirmation_producers"])
                    save(self.out/"frozen_confirmation_selection.json",{"frozen_at":stamp(),"profiles":finalists,
                          "attempts":2000,"maximum_producers":8,"no_outcome_dependent_stopping":True,
                          "admission_sha256":sha(self.out/"confirmation_runtime_admission.json"),
                          "nominations_sha256":sha(self.out/"confirmation_nominations.json")},exclusive=True)
                    confirmed=self.run_stage("confirmation",finalists,2000,max(0,self.sampling_deadline-time.monotonic()))
                    complete=complete and confirmed and bool(finalists)
            current=source_hashes()
            changed=[path for path,digest in self.frozen_sources.items() if current.get(path)!=digest]
            if changed:
                complete=False
                self.manifest["source_changes_during_execution"]=changed
            self.manifest.update(status="SAMPLING_COMPLETE_PENDING_AUDIT" if complete else "PARTIAL_WITH_PRESERVED_RESULTS",sampling_finished_at=stamp(),
                 sampling_complete=complete,postrun_audit_status="PENDING" if self.args.mode!="validate" else "NOT_APPLICABLE_VALIDATE_ONLY",
                 postrun_source_hashes=current,scope="selected bounded functional producers only; physical/native/final broad4K frontier remain OPEN")
        except BaseException as exc:
            self.cancelled=self.cancelled or f"{type(exc).__name__}: {exc}"
            self.stop_workers()
            (self.out/"controller_failure.txt").write_text(traceback.format_exc())
            for stage,state in self.manifest["stages"].items():
                if state.get("status")=="RUNNING":
                    state.update(status="FAILED_OR_PARTIAL",finished_at=stamp(),reason=self.cancelled)
            self.manifest.update(status="FAILED_OR_PARTIAL",sampling_finished_at=stamp(),error=self.cancelled)
        finally:
            self.persist()
        def post_timeout(signum,frame):
            raise TimeoutError("original6h total budget exhausted during reporting/audit")
        previous_post_alarm=signal.signal(signal.SIGALRM,post_timeout)
        signal.setitimer(signal.ITIMER_REAL,max(.001,self.deadline-time.monotonic()))
        try:
            reporter=importlib.import_module("reporting")
            report=reporter.aggregate(self.out,make_plots=True)
            self.manifest["reporting_status"]=report["status"]
            if report["status"]!="PASS":
                raise RuntimeError("invalid saved evidence reported; independent completion cannot be claimed")
            if self.build is not None and self.args.mode!="validate":
                self.manifest["postrun_audit_status"]="RUNNING"
                self.persist()
                try:
                    audit=importlib.import_module("src.backend").audit_run(self.out,self.build)
                    save(self.out/"postrun_audit_receipt.json",audit,exclusive=True)
                    if audit.get("status")!="PASS":
                        raise RuntimeError("independent saved-run audit did not PASS")
                    self.manifest["postrun_audit_status"]="PASS"
                except BaseException:
                    terminate_owned_descendants()
                    self.manifest["postrun_audit_status"]="FAILED_OR_PARTIAL"
                    raise
            if complete:
                self.manifest["status"]="DONE_BOUNDED"
        except BaseException as exc:
            auditing=self.manifest.get("postrun_audit_status") in {"RUNNING","FAILED_OR_PARTIAL"} and self.manifest.get("reporting_status")=="PASS"
            (self.out/("postrun_audit_failure.txt" if auditing else "reporting_failure.txt")).write_text(traceback.format_exc())
            if not auditing:
                self.manifest["reporting_status"]="FAILED"
            self.manifest["status"]="FAILED_OR_PARTIAL"
            self.manifest["postrun_audit_error" if auditing else "reporting_error"]=str(exc)
        finally:
            signal.setitimer(signal.ITIMER_REAL,0)
            signal.signal(signal.SIGALRM,previous_post_alarm)
        self.memory_peak=max(self.memory_peak,sum(record["rss"] for record in process_tree(os.getpid()).values()))
        if time.monotonic()>self.deadline or output_bytes(self.out)>self.output_cap or self.memory_peak>self.memory_cap:
            self.manifest["status"]="PARTIAL_RESOURCE_LIMIT"
        self.manifest["finished_at"]=stamp()
        self.persist()
        try:
            importlib.import_module("reporting").refresh_status(self.out)
        except BaseException:
            (self.out/"reporting_status_refresh_failure.txt").write_text(traceback.format_exc())
            self.manifest["status"]="FAILED_OR_PARTIAL"
            self.persist()
        print(json.dumps({"run":str(self.out),"status":self.manifest["status"],"reporting_status":self.manifest.get("reporting_status")}),flush=True)
        return 0 if self.manifest["status"]=="DONE_BOUNDED" else 1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("full","pilot","validate"),default="full")
    parser.add_argument("--workers",type=int,default=8)
    parser.add_argument("--wall-seconds",type=int,default=21600)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--selftest",action="store_true")
    args=parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest(),indent=2));return 0
    if not 1<=args.workers<=16 or not 60<=args.wall_seconds<=21600:
        parser.error("workers must be1..16; wall-seconds60..21600 (never increases original6h)")
    return Campaign(args).run()


def selftest():
    planner=plan.selftest()
    original_affinity=os.sched_getaffinity(0)
    with tempfile.TemporaryDirectory() as temporary:
        def fixture(name,pause=0):
            campaign=object.__new__(Campaign)
            campaign.args=argparse.Namespace(mode="full")
            campaign.config=json.loads((HERE/"config.json").read_text())
            campaign.started=time.monotonic()
            campaign.deadline=campaign.started+30
            campaign.sampling_deadline=campaign.deadline-2
            campaign.wall_cap=30
            campaign.publication_reserve=2
            campaign.cancelled=None
            campaign.active={}
            campaign.worker_seconds=0
            campaign.memory_peak=0
            campaign.memory_cap=2*1024**3
            campaign.child_as=1024**3
            campaign.output_cap=128*1024**2
            campaign.cpus=sorted(original_affinity)[:2]
            campaign.workers=len(campaign.cpus)
            campaign.context=multiprocessing.get_context("spawn")
            campaign.out=Path(temporary)/name
            campaign.out.mkdir()
            campaign.manifest={"status":"SELFTEST_ONLY","stages":{}}
            campaign.coverage=[]
            campaign.rates={}
            campaign.stage_results={}
            campaign.frozen_sources={}
            campaign.all_profiles=[]
            campaign.build={"fixture_pause":pause,"implemented_architectures":[plan.PRIMARY_ARCHITECTURES[0]]}
            campaign.worker_target=_fixture_worker
            return campaign
        config=json.loads((HERE/"config.json").read_text())
        profiles=[plan.profile(config,plan.PRIMARY_ARCHITECTURES[0],g,1,0,"selftest",M=2,N=2) for g in (2,4)]
        campaign=fixture("complete")
        assert campaign.run_stage("pilot",profiles,5,15,chunk_size=2)
        assert not campaign.active
        assert campaign.manifest["stages"]["pilot"]["completed_attempts"]==10
        import reporting
        receipt=reporting.aggregate(campaign.out,Path(temporary)/"report",make_plots=False)
        assert receipt["status"]=="PASS" and receipt["unique_physical_attempts"]==10
        assert receipt["paired_policy_outputs"]==30
        frozen=json.loads((campaign.out/"pilot/plan.json").read_text())
        assert all(job["trial_ids"]==list(range(5)) for job in frozen["jobs"])
        try:
            save(campaign.out/"pilot/plan.json",{"wrong":True},exclusive=True)
        except FileExistsError:
            pass
        else:
            raise AssertionError("immutable plan overwritten")
        # Resource stop preserves raw bytes, readable records and all missing IDs.
        partial=fixture("partial",pause=5)
        assert not partial.run_stage("pilot",profiles[:1],5,.8,chunk_size=2)
        assert not partial.active
        assert partial.manifest["stages"]["pilot"]["status"]=="PARTIAL"
        assert partial.manifest["stages"]["pilot"]["stop_reason"]=="STAGE_WALL_CAP"
        assert (partial.out/"pilot/plan.json").exists()
        evidence=[json.loads(path.read_text()) for path in (partial.out/"pilot/jobs").glob("*/result.json")]
        assert all(row["status"]!="DONE" for row in evidence)
        assert all(row["completed_attempts"]<=row["planned_attempts"] for row in evidence)
        # Exercise the complete orchestration and post-audit metadata refresh
        # through the real run() method, using only explicit metadata fixtures.
        validate_only=fixture("validate_pipeline")
        validate_only.args.mode="validate"
        validate_only._gate=lambda:validate_only.manifest["stages"].update(validation={"status":"DONE"})
        assert validate_only.run()==0
        validate_manifest=json.loads((validate_only.out/"manifest.json").read_text())
        assert validate_manifest["postrun_audit_status"]=="NOT_APPLICABLE_VALIDATE_ONLY"
        assert "**DONE_BOUNDED**" in (validate_only.out/"RESULT_ANALYSIS.md").read_text()
        pipeline=fixture("pilot_pipeline")
        pipeline.args.mode="pilot"
        pipeline.all_profiles=profiles
        pipeline._gate=lambda:pipeline.manifest["stages"].update(validation={"status":"DONE"})
        import types
        original_import=importlib.import_module
        stub=types.SimpleNamespace(audit_run=lambda root,build:{"status":"PASS","scope":"SELFTEST_METADATA_ONLY"})
        importlib.import_module=lambda name,*args,**kwargs:stub if name=="src.backend" else original_import(name,*args,**kwargs)
        try:
            assert pipeline.run()==0
        finally:
            importlib.import_module=original_import
        final_manifest=json.loads((pipeline.out/"manifest.json").read_text())
        assert final_manifest["postrun_audit_status"]=="PASS" and final_manifest["status"]=="DONE_BOUNDED"
        assert (pipeline.out/"postrun_audit_receipt.json").exists()
        assert "**PASS**" in (pipeline.out/"RESULT_ANALYSIS.md").read_text()
        assert os.sched_getaffinity(0)==original_affinity
    return {"status":"PASS","planner":planner,"scheduler_groups":7,
            "scope":"TemporaryDirectory metadata workers only; no backend compile or real trials"}


if __name__=="__main__":
    raise SystemExit(main())
