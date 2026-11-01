"""Bounded staged EXP-20261031-03 campaign with fixed-identity parallel chunks."""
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
import threading

# Set before any NumPy/SciPy/backend import. One worker means one CPU thread.
for _name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[_name]="1"

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
RUNS=HERE.parent/"runs/EXP-20261031-03_pum_tree_latency_area"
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


class BaseCampaign:
    def __init__(self,args):
        self.args=args
        self.config=json.loads((HERE/"config.json").read_text())
        cr=self.config["resources"]
        cr.update(wall_seconds=cr["wall_seconds_per_explicit_launch"],reserve_logical_cpus=cr["reserve_logical_CPUs"],max_output_GiB=cr["output_cap_GiB"])
        self.started=time.monotonic()
        self.started_unix=time.time()
        self.wall_cap=min(args.wall_seconds,self.config["resources"]["wall_seconds"])
        self.deadline=self.started+self.wall_cap
        self.publication_reserve=min(3000,max(120,self.wall_cap//7))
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
        self.all_profiles=plan.pilot_candidates(self.config)
        self.coverage=[]
        self.build=None
        self.stage_results={}
        self.worker_target=_worker
        self.manifest={"experiment_id":"EXP-20261031-03","status":"PREPARING",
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


    def supported(self,candidate):
        architectures=self.build.get("implemented_architectures",self.build.get("architectures",[]))
        if isinstance(architectures,dict):
            architectures=[key for key,value in architectures.items() if value in (True,"IMPLEMENTED","PASS")]
        if not architectures or candidate["architecture"] not in architectures:
            return False,"architecture implementation/validation gate unavailable"
        if not plan.supported_code(candidate["g"],candidate["t"]):
            return False,"new large-g TEC decoder/precision/runtime gate unavailable"
        return True,"validated backend scope"

    def run_stage(self,stage,profiles,attempts,wall_cap,chunk_size=8):
        namespace=f"EXP-20261031-03/{self.out.name}/{stage}/v1"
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



# The frozen predecessor remains untouched. Common ownership/recovery/worker
# primitives above are reused; all policy/allocation below belongs to EXP31-03.
def source_hashes():
    ignored={'build','__pycache__','.cache','.tools','.venv','venv'};files=[]
    for parent,dirs,names in os.walk(HERE):
        dirs[:]=[d for d in dirs if d not in ignored]
        for name in names:
            p=Path(parent)/name
            if p.suffix in {'.py','.cpp','.hpp','.h','.sh','.json','.v','.sv','.ys'}:files.append(p)
    old=HERE.parent/'2026-10-31_architecture_sec_tec_frontier'
    files += [old/'design.py',old/'reporting.py',old/'publish.py',old/'validation/independent.py',old/'validation/audit.py',old/'pilot/original_kernel.cpp',HERE.parent/'2026-10-30_dec_tec_quality_frontier/archive_evidence.py']
    files += list((old/'src').glob('*.hpp'))+list((old/'src').glob('*.py'))+list((old/'src').glob('*.cpp'))
    return {str(p.relative_to(REPO)):sha(p) for p in sorted(set(files)) if p.is_file()}

class Campaign(BaseCampaign):
    def __init__(self,args):
        super().__init__(args);self.byte_rates={};self.replay_rates={};self.replay_safe_workers={};self.gate_passed=False
        self.manifest.update(scope='fully-PUM canonical hierarchy quality plus MODEL finite service and generic RTL area',native_timing='NATIVE_TIMING_UNAVAILABLE')
        cat=json.loads((HERE/'search_plan.json').read_text())
        self.coverage.extend({**x,'stage':'universe','status':'NOT_RUN'} for x in cat['supported_cells'])
        self.coverage.extend({**x,'stage':'universe','status':'UNAVAILABLE_DECODER'} for x in cat['conditional_unavailable'])
        self.persist()
    def _bounded(self,seconds,fn):
        # Internal resource guard; user-facing supervision waits only for completion.
        stopped=threading.Event();violation=[]
        # Released before error reporting so an AS-limit failure can still
        # terminate owned children and persist the actual PARTIAL status.
        emergency_headroom=bytearray(16*1024**2)
        def interrupt(sig,frame):
            nonlocal emergency_headroom
            emergency_headroom=None
            stopped.set();signal.setitimer(signal.ITIMER_REAL,0)
            terminate_owned_descendants()
            if violation:raise RuntimeError(violation[0])
            raise TimeoutError('original launch stage/resource deadline')
        def watch():
            while not stopped.wait(2):
                rss=sum(v['rss'] for v in process_tree(os.getpid()).values());self.memory_peak=max(self.memory_peak,rss)
                reason='AGGREGATE_MEMORY_CAP' if rss>self.memory_cap else 'OUTPUT_CAP' if output_bytes(self.out)>self.output_cap-32*1024**2 else None
                if reason:
                    violation.append(reason);os.kill(os.getpid(),signal.SIGUSR1);return
        old=signal.signal(signal.SIGALRM,interrupt);old_resource=signal.signal(signal.SIGUSR1,interrupt)
        signal.setitimer(signal.ITIMER_REAL,max(.001,min(seconds,self.deadline-time.monotonic())))
        watcher=threading.Thread(target=watch,daemon=True);watcher.start()
        try:return fn()
        except BaseException:
            emergency_headroom=None
            terminate_owned_descendants();raise
        finally:
            stopped.set();watcher.join(timeout=3);signal.setitimer(signal.ITIMER_REAL,0)
            signal.signal(signal.SIGALRM,old);signal.signal(signal.SIGUSR1,old_resource)
    def _gate(self):
        self.manifest['stages']['validation']={'status':'RUNNING','started_at':stamp()};self.persist()
        def run():
            q=subprocess.run([sys.executable,str(HERE/'preflight.py')],cwd=HERE,capture_output=True,text=True,timeout=120)
            (self.out/'preflight.stdout').write_text(q.stdout);(self.out/'preflight.stderr').write_text(q.stderr);q.check_returncode()
            pf=json.loads(q.stdout);assert pf['status']=='PASS_ANALYTICAL_PREFLIGHT_ONLY';save(self.out/'preflight_receipt.json',pf,exclusive=True)
            backend=importlib.import_module('src.backend');self.build=backend.prepare(HERE/'build');save(self.out/'build_receipt.json',self.build,exclusive=True)
            validation=importlib.import_module('validation.independent').validate_backend(self.build,self.out/'validation')
            save(self.out/'independent_validation.json',validation,exclusive=True)
            if validation.get('status')!='PASS':raise RuntimeError('new canonical backend validation did not pass')
            self.manifest['stages']['validation'].update(status='DONE',finished_at=stamp());self.persist()
        self._bounded(1800,run)
        self.manifest['stages']['inherited_state']={'status':'RUNNING','started_at':stamp()};self.persist()
        diag=self._bounded(1050,lambda:importlib.import_module('inherited_state').run(self.out,self.build,absolute_deadline=min(time.time()+1020,self.started_unix+self.wall_cap-self.publication_reserve)))
        save(self.out/'inherited_state_receipt.json',diag,exclusive=True)
        self.manifest['stages']['inherited_state'].update(status=diag.get('status','PARTIAL'),finished_at=stamp());self.persist()
        if str(diag.get('status','')).startswith('FAIL'):raise RuntimeError('legacy inherited-state invariants failed')
        self.gate_passed=True
    def run_stage(self,stage,profiles,attempts,wall_cap,chunk_size=8):
        result=super().run_stage(stage,profiles,attempts,wall_cap,chunk_size)
        for x in self.stage_results.get(stage,[]):
            cfg,row=x['config'],x['result'];n=row.get('completed_attempts',0)
            if row.get('status')=='DONE' and n:
                folder=self.out/stage/'jobs'/cfg['chunk_id'];rate=output_bytes(folder)/n;key=plan.digest(cfg['profile']);self.byte_rates[key]=max(self.byte_rates.get(key,0),rate)
        return result
    def admit(self,stage,candidates,attempts,stage_cap,limit):
        selected=[];ledger=[];remaining=(max(0,self.deadline-time.monotonic()-1800) if stage=='confirmation' else min(stage_cap,max(0,self.sampling_deadline-time.monotonic())));disk_left=max(0,self.output_cap-output_bytes(self.out)-1024**3)
        for p in candidates:
            ok,reason=self.supported(p);items=selected+[p]
            estimate=plan.estimated_wall(items,attempts,self.rates,self.workers)
            disk=1.35*sum(self.byte_rates.get(plan.digest(v),math.inf)*attempts for v in items)
            replay_workers=min([self.workers]+[self.replay_safe_workers.get(plan.digest(v),self.workers) for v in items])
            replay=plan.estimated_wall(items,attempts,self.replay_rates,replay_workers) if stage=='confirmation' else 0
            # Reserve postprocessing for actual replay too, never pretend it is free.
            joint_time=estimate+replay if stage=='confirmation' else estimate
            accept=ok and len(selected)<limit and joint_time<=remaining and disk<=disk_left
            if accept:selected.append(p)
            entry=dict(stage=stage,profile=p,status='ADMITTED' if accept else 'NOT_ALLOCATED_BUDGET' if ok else 'UNAVAILABLE_DECODER',attempts=attempts,estimated_combined_wall_seconds=estimate if math.isfinite(estimate) else None,estimated_combined_output_bytes=disk if math.isfinite(disk) else None,estimated_combined_replay_seconds=replay if math.isfinite(replay) else None,replay_workers=replay_workers,estimated_MC_plus_replay_seconds=joint_time if math.isfinite(joint_time) else None,available_seconds=remaining,non_replay_RTL_and_audit_reserve_seconds=1800 if stage=='confirmation' else 0,available_output_bytes=disk_left,reason='runtime/bytes/replay bound and strength/channel order' if ok else reason)
            ledger.append(entry);self.coverage.append(entry)
        save(self.out/f'{stage}_runtime_admission.json',dict(frozen_at=stamp(),ledger=ledger,safety_factor=1.35,projection='actual fixed8-ID FIFO dispatch order on actualworkers',outcome_based_heldout_admission=False),exclusive=True)
        return selected
    def run(self):
        complete=False;quality_complete=False
        try:
            self._gate();self.manifest['status']='RUNNING';self.persist()
            if self.args.mode=='validate':quality_complete=True
            else:
                bench=self.run_stage('benchmark',self.all_profiles,1,900,chunk_size=1)
                ps=self.admit('pilot',self.all_profiles,16,2400,64);pilot=self.run_stage('pilot',ps,16,2400)
                if self.args.mode=='full' and not self.reason():
                    refs=plan.refinement_candidates(self.config,self.report_rows());before=time.monotonic();unknown=[p for p in refs if plan.digest(p) not in self.rates]
                    if unknown:self.run_stage('refinement_benchmark',unknown,1,600,chunk_size=1)
                    left=max(0,1500-(time.monotonic()-before));selected=self.admit('refinement',refs,64,left,12);refined=self.run_stage('refinement',selected,64,left)
                    discovery=self.report_rows();screen_profiles=list({plan.digest(x['profile']):x['profile'] for x in plan.measured(discovery) if x['n']>=16}.values())
                    # Fixed IDs0..15 and hardware are frozen before fresh heldout draws.
                    timing=importlib.import_module('timing.replay')
                    screen=self._bounded(900,lambda:timing.freeze_scenarios(self.out,screen_profiles,absolute_deadline=min(time.time()+880,self.started_unix+self.wall_cap),workers=self.workers))
                    save(self.out/'timing_screen_receipt.json',screen,exclusive=True)
                    self.replay_rates=screen.get('seconds_per_attempt',{})
                    self.replay_safe_workers={k:int(v.get('safe_workers') or self.workers) for k,v in screen.get('rates',{}).items()}
                    for row in discovery:
                        pp=json.loads(row['profile']) if isinstance(row['profile'],str) else row['profile'];metrics=screen.get('profile_metrics',{}).get(plan.digest(pp),{})
                        row['MODEL_latency_mean_ns']=metrics.get('P0_mean_ns',math.inf);row['repair_invocations_mean']=metrics.get('repair_mean',math.inf)
                    noms=plan.confirmation_nominations(self.config,discovery);save(self.out/'confirmation_nominations.json',dict(frozen_at=stamp(),nominations=noms,attempts=2000,predeclared_strata=['SEC/CS1','TEC/CS2','SEC/CS2','TEC/CS1'],no_clearly_excluded_fillers=True,nomination_cost_basis='measured fixed16 discovery MODEL latency and actual repair invocations, logical work tie-break; area only where matched measured'),exclusive=True)
                    finals=self.admit('confirmation',[x['profile'] for x in noms],2000,max(0,self.deadline-time.monotonic()),8)
                    rw=min([self.workers]+[self.replay_safe_workers.get(plan.digest(p),self.workers) for p in finals])
                    post=1800+plan.estimated_wall(finals,2000,self.replay_rates,rw)
                    self.sampling_deadline=self.deadline-post
                    self.manifest.update(confirmation_postprocessing_reserve_seconds=post,confirmation_sampling_deadline_unix=self.started_unix+(self.sampling_deadline-self.started),allocation_note='MC+latency FIFO bounds plus RTL/audit reserve frozen before heldout; original total21600s never changed')
                    save(self.out/'frozen_confirmation_selection.json',dict(frozen_at=stamp(),profiles=finals,attempts=2000,no_outcome_dependent_stopping=True,nomination_sha256=sha(self.out/'confirmation_nominations.json'),admission_sha256=sha(self.out/'confirmation_runtime_admission.json')),exclusive=True)
                    unallocated=[x for x in noms if x['profile'] not in finals]
                    if unallocated:
                        proposed=plan.make_plan('confirmation',[x['profile'] for x in unallocated],2000,f'EXP-20261031-03/{self.out.name}/PROPOSED_CONTINUATION_NOT_LAUNCHED/v1')
                        save(self.out/'continuation_proposal.json',dict(status='PROPOSED_NOT_LAUNCHED',independent_MC_attempts=0,requires_new_explicit_user_authorization=True,reason='unallocated promising strength/channel or epsilon cells under the original21600s resource bound',nominees=unallocated,proposed_fixed_plan=proposed,build_source_signature=self.build.get('source_signature'),hardware_freeze='timing/frozen_hardware_scenarios.json',rerun_runtime_and_storage_admission_required=True,automatic_resume=False),exclusive=True)
                    confirmed=self.run_stage('confirmation',finals,2000,max(0,self.sampling_deadline-time.monotonic()))
                    required={(t,f['id']) for t in (1,3) for f in self.config['fault_profiles']};covered={(p['t'],p['fault_profile']) for p in finals}
                    save(self.out/'reserved_coverage.json',dict(required=sorted(required),admitted=sorted(covered),missing=sorted(required-covered),status='COMPLETE' if covered==required else 'PARTIAL_RESERVED_COVERAGE',continuation='A separately authorized fixed2000 batch for the exact unallocated strength/channel nominees; never auto-resume or reduce n.'),exclusive=True)
                    quality_complete=bench and pilot and refined and confirmed and bool(finals) and covered==required
                else:quality_complete=bench and pilot
            self.manifest.update(status='SAMPLING_COMPLETE_PENDING_AUDIT',sampling_complete=quality_complete,sampling_finished_at=stamp(),postrun_source_hashes=source_hashes())
            self.persist()
        except BaseException as exc:
            self.cancelled=f'{type(exc).__name__}: {exc}';self.stop_workers();(self.out/'controller_failure.txt').write_text(traceback.format_exc());self.manifest.update(status='PARTIAL_WITH_PRESERVED_RESULTS',error=self.cancelled);self.persist()
        # All post-stages consume the same absolute launch deadline. A cap is data.
        for name,module in (() if self.args.mode!='full' or not self.gate_passed else (('latency','timing.replay'),('rtl','rtl.run'))):
            self.manifest['stages'][name]={'status':'RUNNING','started_at':stamp()};self.persist()
            try:
                function=importlib.import_module(module).run_campaign if name=='latency' else importlib.import_module(module).run
                reserved_tail=1800 if name=='latency' else 900
                receipt=self._bounded(max(.001,self.deadline-time.monotonic()-reserved_tail),lambda:function(self.out,absolute_deadline=self.started_unix+self.wall_cap-reserved_tail,**({'workers':self.workers} if name=='latency' else {})))
                save(self.out/f'{name}_receipt.json',receipt,exclusive=True);self.manifest['stages'][name].update(status=receipt.get('status','PARTIAL'),finished_at=stamp())
            except BaseException as exc:
                (self.out/f'{name}_failure.txt').write_text(traceback.format_exc());self.manifest['stages'][name].update(status='PARTIAL',error=str(exc),finished_at=stamp())
            self.persist()
        try:
            def reports():
                reporter=importlib.import_module('reporting');receipt=reporter.aggregate(self.out,make_plots=True);self.manifest['reporting_status']=receipt['status'];self.persist()
                join=reporter.final_tables(self.out);save(self.out/'candidate_join_receipt.json',dict(join,source_sha256=sha(HERE/'reporting.py')),exclusive=True)
                if receipt['status']!='PASS':raise RuntimeError('saved quality evidence invalid')
                if self.build and self.args.mode!='validate':
                    self.manifest['postrun_audit_status']='RUNNING';self.persist();a=importlib.import_module('validation.audit').audit_run(self.out,self.build);save(self.out/'postrun_audit_receipt.json',a,exclusive=True);self.manifest['postrun_audit_status']=a['status']
                    if a['status']!='PASS':raise RuntimeError('independent saved-run audit notPASS')
                changed=[p for p,h in self.frozen_sources.items() if source_hashes().get(p)!=h]
                if changed:self.manifest['source_changes_during_execution']=changed
                components=all(str(self.manifest['stages'].get(k,{}).get('status','')).startswith(('PASS','DONE')) for k in ('inherited_state','latency','rtl')) if self.args.mode=='full' else True
                complete=quality_complete and components and not changed
                self.manifest['status']='DONE_BOUNDED' if complete else 'PARTIAL_WITH_PRESERVED_RESULTS'
            self._bounded(max(.001,self.deadline-time.monotonic()),reports)
        except BaseException as exc:
            self.manifest.update(status='PARTIAL_WITH_PRESERVED_RESULTS',reporting_error=str(exc));(self.out/'postrun_failure.txt').write_text(traceback.format_exc())
            if self.manifest.get('postrun_audit_status')=='RUNNING':self.manifest['postrun_audit_status']='PARTIAL_INTERRUPTED'
        for stage in self.manifest['stages'].values():
            if stage.get('status')=='RUNNING':stage.update(status='PARTIAL_INTERRUPTED',finished_at=stamp())
        self.manifest['finished_at']=stamp();self.persist()
        try:importlib.import_module('reporting').refresh_status(self.out)
        except BaseException as exc:(self.out/'refresh_failure.txt').write_text(str(exc))
        print(json.dumps(dict(signal='EXPERIMENT_COMPLETE',run=str(self.out),status=self.manifest['status'],report=self.manifest.get('reporting_status'),audit=self.manifest.get('postrun_audit_status'))),flush=True)
        return 0 if self.manifest['status']=='DONE_BOUNDED' else 1

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=('full','pilot','validate'),default='full');p.add_argument('--workers',type=int,default=8);p.add_argument('--wall-seconds',type=int,default=21600);p.add_argument('--output',type=Path);p.add_argument('--selftest',action='store_true');a=p.parse_args()
    if a.selftest:print(json.dumps(plan.selftest()));return 0
    if not 1<=a.workers<=16 or not 60<=a.wall_seconds<=21600:p.error('workers1..16, one original wall60..21600seconds')
    return Campaign(a).run()
if __name__=='__main__':raise SystemExit(main())
