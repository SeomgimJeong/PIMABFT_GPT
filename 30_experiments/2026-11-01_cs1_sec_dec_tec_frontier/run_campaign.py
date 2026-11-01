"""Bounded staged EXP-20261101-01 campaign with fixed-identity parallel chunks."""
from __future__ import annotations

import argparse
import fcntl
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
RUNS=HERE.parent/"runs/EXP-20261101-01_cs1_sec_dec_tec_frontier"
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
        cr.update(wall_seconds=cr["wall_seconds_per_explicit_launch"],maximum_workers=cr["max_single_thread_workers"],max_output_GiB=cr["raw_output_cap_bytes"]//1024**3)
        self.started=time.monotonic()
        self.started_unix=time.time()
        self.wall_cap=min(args.wall_seconds,self.config["resources"]["wall_seconds"])
        self.deadline=self.started+self.wall_cap
        self.publication_reserve=min(cr["publication_reserve_seconds"],max(120,self.wall_cap//7))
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
        self.memory_cap=min(cr["aggregate_RAM_bytes"],available//4)
        self.workers=min(args.workers,self.config["resources"]["maximum_workers"],len(usable),core_limit,
                         max(1,(self.memory_cap-512*1024**2)//(768*1024**2)))
        if self.memory_cap<1024**3:
            raise RuntimeError("less than1GiB aggregate allowed memory; no safe worker admission")
        self.cpus=usable[:self.workers]
        self.child_as=min(2*1024**3,self.memory_cap//(self.workers+1))
        os.sched_setaffinity(0,set(self.cpus))
        resource.setrlimit(resource.RLIMIT_AS,(self.memory_cap,self.memory_cap))
        self.output_cap=self.config["resources"]["raw_output_cap_bytes"]
        self.out=(args.output or RUNS/datetime.now().astimezone().strftime("campaign_%Y%m%dT%H%M%S_%f%z")).resolve()
        self.out.mkdir(parents=True,exist_ok=False)
        (self.out/'.gitattributes').write_text('# Preserve immutable generated bytes and standard CSV CRLF.\n*.csv -text whitespace=cr-at-eol\n*.log -text -whitespace\n*.patch -text -whitespace\n')
        self.frozen_sources=source_hashes()
        self.rates={}
        self.rate_sample_counts={}
        self.all_profiles=plan.pilot_candidates(self.config)
        self.coverage=[]
        self.build=None
        self.stage_results={}
        self.worker_target=_worker
        self.manifest={"experiment_id":"EXP-20261101-01","status":"PREPARING",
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
        namespace=f"EXP-20261101-01/{self.out.name}/{stage}/v1"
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
                # Prefer a larger completed fixed-stage measurement to n1 startup
                # overhead; keep a smaller observation from replacing it.
                if n>=self.rate_sample_counts.get(key,0):
                    self.rates[key]=seconds/n
                    self.rate_sample_counts[key]=n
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



# This package snapshots only ownership/recovery mechanics. Frozen predecessors
# stay read-only; CS-1 allocation and all experiment IDs below are local.
def source_hashes():
    ignored={'build','__pycache__','.cache','.tools','.venv','venv'};files=[]
    for parent,dirs,names in os.walk(HERE):
        dirs[:]=[d for d in dirs if d not in ignored]
        files.extend(Path(parent)/name for name in names if Path(name).suffix in {'.py','.cpp','.hpp','.h','.sh','.json','.v','.sv','.ys'})
    refs=json.loads((HERE/'predecessor_sources.json').read_text())['entries']
    files.extend(REPO/x['path'] for x in refs)
    files.append(HERE.parent/'2026-10-30_dec_tec_quality_frontier/archive_evidence.py')
    return {str(p.relative_to(REPO)):sha(p) for p in sorted(set(files)) if p.is_file()}

class Campaign(BaseCampaign):
    def __init__(self,args):
        super().__init__(args);self.byte_rates={};self.replay_rates={};self.replay_safe_workers={};self.gate_passed=False
        self.manifest.update(scope='CS-1 fully-PuM SEC/DEC/TEC independent quality; bounded MODEL/RTL postprocessing',native_timing='NATIVE_TIMING_UNAVAILABLE',execution_authorization='explicit user request to execute new proposal and push results',postprocessing_priority='quality saved first; audit, RTL, admitted deterministic latency; missing MODEL never invalidates saved quality',automatic_resume=False)
        from prepare_plan import catalogue
        self.coverage.extend(dict(x,stage='universe',status='UNAVAILABLE_DECODER' if x['code_gate']=='UNAVAILABLE_DECODER' else 'NOT_RUN') for x in catalogue(self.config));self.persist()
    def _bounded(self,seconds,fn):
        stopped=threading.Event();violations=[];emergency_headroom=bytearray(16*1024**2)
        def interrupt(sig,frame):
            nonlocal emergency_headroom
            emergency_headroom=None;stopped.set();signal.setitimer(signal.ITIMER_REAL,0);terminate_owned_descendants()
            if violations:raise RuntimeError(violations[0])
            raise TimeoutError('original campaign absolute/stage deadline')
        def watch():
            while not stopped.wait(2):
                rss=sum(v['rss'] for v in process_tree(os.getpid()).values());self.memory_peak=max(self.memory_peak,rss)
                reason='AGGREGATE_MEMORY_CAP' if rss>self.memory_cap else 'OUTPUT_CAP' if output_bytes(self.out)>self.output_cap-32*1024**2 else None
                if reason:violations.append(reason);os.kill(os.getpid(),signal.SIGUSR1);return
        old=signal.signal(signal.SIGALRM,interrupt);old_resource=signal.signal(signal.SIGUSR1,interrupt);old_timer=signal.getitimer(signal.ITIMER_REAL)
        signal.setitimer(signal.ITIMER_REAL,max(.001,min(seconds,self.deadline-time.monotonic())))
        started=time.monotonic();thread=threading.Thread(target=watch,daemon=True);thread.start()
        try:return fn()
        except BaseException:
            emergency_headroom=None;terminate_owned_descendants();raise
        finally:
            stopped.set();thread.join(timeout=3);signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);signal.signal(signal.SIGUSR1,old_resource)
            if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])
    def _gate(self):
        self.manifest['stages']['validation']=dict(status='RUNNING',started_at=stamp());self.persist()
        def gate():
            frozen=json.loads((HERE/'predecessor_sources.json').read_text());verified=[]
            for x in frozen['entries']:
                data=(REPO/x['path']).read_bytes();actual=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
                if actual!=x['git_blob_sha']:raise ValueError('immutable predecessor source changed: '+x['path'])
                verified.append(x['path'])
            save(self.out/'predecessor_source_verification.json',dict(status='PASS',source_files=len(verified),base_commit=frozen['base_commit'],paths=verified),exclusive=True)
            # Do not overwrite historical planning; regenerate into this run.
            q=subprocess.run([sys.executable,str(HERE/'prepare_plan.py'),'--validate-codes','--output-dir',str(self.out/'validation/planning')],cwd=HERE,capture_output=True,text=True,timeout=900)
            (self.out/'preflight.stdout').write_text(q.stdout);(self.out/'preflight.stderr').write_text(q.stderr);q.check_returncode()
            backend=importlib.import_module('src.backend');self.build=backend.prepare(HERE/'build');save(self.out/'build_receipt.json',self.build,exclusive=True)
            auditor=importlib.import_module('validation.audit');save(self.out/'audit/predeclared_deep_samples.json',auditor.deep_sample_predeclaration(),exclusive=True)
            receipt=importlib.import_module('validation.independent').validate_backend(self.build,self.out/'validation')
            save(self.out/'independent_validation.json',receipt,exclusive=True)
            if receipt.get('status')!='PASS':raise RuntimeError('independent producer/code/precision/state gate failed')
            self.gate_passed=True;self.manifest['stages']['validation'].update(status='DONE',finished_at=stamp());self.persist()
        self._bounded(1800,gate)
    def supported(self,p):
        ok,reason=super().supported(p)
        if not ok:return ok,reason
        if p['g'] not in self.build.get('supported_'+p['code']+'_parents',[]):return False,'parent code did not pass integrated runtime capability/precision gate'
        return True,'qualified native producer plus independent prelaunch gates'
    def run_stage(self,stage,profiles,attempts,wall_cap,chunk_size=8):
        done=super().run_stage(stage,profiles,attempts,wall_cap,chunk_size)
        for x in self.stage_results.get(stage,[]):
            cfg,r=x['config'],x['result'];n=r.get('completed_attempts',0)
            if r.get('status')=='DONE' and n:
                key=plan.digest(cfg['profile']);rate=output_bytes(self.out/stage/'jobs'/cfg['chunk_id'])/n;self.byte_rates[key]=max(self.byte_rates.get(key,0),rate)
        return done
    def admit(self,stage,candidates,n,stage_cap,limit):
        chosen=[];ledger=[];left=min(max(0,stage_cap),max(0,self.sampling_deadline-time.monotonic()));disk_left=max(0,self.output_cap-output_bytes(self.out)-1024**3)
        for p in candidates:
            ok,why=self.supported(p);items=chosen+[p];wall=plan.estimated_wall(items,n,self.rates,self.workers);size=1.35*sum(self.byte_rates.get(plan.digest(x),math.inf)*n for x in items)
            accept=ok and len(chosen)<limit and wall<=left and size<=disk_left
            if accept:chosen.append(p)
            entry=dict(stage=stage,profile=p,attempts=n,status='ADMITTED' if accept else 'NOT_ADMITTED_BUDGET' if ok else 'UNAVAILABLE_DECODER',reason=why if not ok else 'fixed-n FIFO runtime/bytes admission; quality-only, no heldout outcome observed',estimated_combined_wall_seconds=wall if math.isfinite(wall) else None,available_stage_seconds=left,estimated_combined_output_bytes=size if math.isfinite(size) else None,available_output_bytes=disk_left,postprocessing_reserve_seconds=self.publication_reserve,quality_priority=True)
            ledger.append(entry);self.coverage.append(entry)
        save(self.out/f'{stage}_runtime_admission.json',dict(frozen_at=stamp(),observed_seconds_per_attempt=self.rates,observed_completed_sample_counts=self.rate_sample_counts,safety_factor=1.35,scheduling='same FIFO8-ID chunk dispatch as actual workers',outcome_based_confirmation_admission=False,ledger=ledger),exclusive=True)
        return chosen
    def optional(self,name,seconds,fn):
        self.manifest['stages'][name]=dict(status='RUNNING',started_at=stamp());self.persist()
        try:
            receipt=self._bounded(max(.001,seconds),fn);save(self.out/f'{name}_receipt.json',receipt,exclusive=True);self.manifest['stages'][name].update(status=receipt.get('status','PARTIAL'),finished_at=stamp());self.persist();return receipt
        except BaseException as exc:
            (self.out/f'{name}_failure.txt').write_text(traceback.format_exc());self.manifest['stages'][name].update(status='PARTIAL',error=f'{type(exc).__name__}: {exc}',finished_at=stamp());self.persist();return {}
    def run(self):
        quality_complete=False;finals=[]
        try:
            self._gate();self.manifest['status']='RUNNING';self.persist()
            if self.args.mode=='validate':quality_complete=True
            else:
                benchmark=self.run_stage('benchmark',self.all_profiles,1,900,chunk_size=1)
                ps=self.admit('pilot',self.all_profiles,16,2400,96);pilot=self.run_stage('pilot',ps,16,2400)
                if self.args.mode in ('full','quality') and not self.reason():
                    before=time.monotonic();refs=plan.refinement_candidates(self.config,self.report_rows());unknown=[p for p in refs if plan.digest(p) not in self.rates]
                    if unknown:self.run_stage('refinement_benchmark',unknown,1,450,chunk_size=1)
                    remaining=max(0,2400-(time.monotonic()-before));refined_profiles=self.admit('refinement',refs,128,remaining,18);refined=self.run_stage('refinement',refined_profiles,128,remaining)
                    discovery=self.report_rows();nominees=plan.confirmation_nominations(self.config,discovery)
                    timing=importlib.import_module('timing.replay')
                    screen=self.optional('timing_screen',min(600,max(0,self.sampling_deadline-time.monotonic()-120)),lambda:timing.freeze_scenarios(self.out,[n['profile'] for n in nominees],absolute_deadline=min(time.time()+580,self.started_unix+self.wall_cap-self.publication_reserve-100),workers=min(4,self.workers))) if nominees and self.args.mode=='full' else {}
                    self.replay_rates=screen.get('seconds_per_attempt',{});self.replay_safe_workers={k:int(v.get('safe_workers') or 4) for k,v in screen.get('rates',{}).items()}
                    for row in discovery:
                        p=json.loads(row['profile']) if isinstance(row['profile'],str) else row['profile'];v=screen.get('profile_metrics',{}).get(plan.digest(p),{})
                        row.update(MODEL_latency_mean_ns=v.get('P0_mean_ns',math.inf),repair_invocations_mean=v.get('repair_mean',math.inf))
                    nominees=plan.confirmation_nominations(self.config,discovery)
                    save(self.out/'confirmation_nominations.json',dict(frozen_at=stamp(),nominations=nominees,attempts=2000,reserved_codes=['SEC','DEC','TEC'],screen_scope='fixed discovery16IDs; no heldout data; measured MODEL where available, explicit structural fallback otherwise',timing_availability_does_not_invalidate_quality=True),exclusive=True)
                    finals=self.admit('confirmation',[x['profile'] for x in nominees],2000,max(0,self.sampling_deadline-time.monotonic()),9)
                    save(self.out/'frozen_confirmation_selection.json',dict(frozen_at=stamp(),profiles=finals,attempts=2000,no_outcome_dependent_stopping=True,admission_sha256=sha(self.out/'confirmation_runtime_admission.json')),exclusive=True)
                    missing=[x for x in nominees if x['profile'] not in finals]
                    save(self.out/'continuation_proposal.json',dict(status='PROPOSED_NOT_LAUNCHED' if missing else 'NO_UNALLOCATED_NOMINEES',new_MC_attempts=0,automatic_resume=False,requires_new_explicit_user_authorization=bool(missing),unallocated=missing,proposed_fixed_n=2000,reason='original six-hour fixed-n runtime/disk admission; preserve all code/cell gaps'),exclusive=True)
                    confirmed=self.run_stage('confirmation',finals,2000,max(0,self.sampling_deadline-time.monotonic()))
                    covered={p['t'] for p in finals};save(self.out/'reserved_code_coverage.json',dict(required=[1,2,3],admitted=sorted(covered),missing=sorted({1,2,3}-covered),status='COMPLETE' if covered=={1,2,3} else 'PARTIAL_RESERVED_COVERAGE'),exclusive=True)
                    quality_complete=benchmark and pilot and refined and confirmed and bool(finals) and covered=={1,2,3}
                else:quality_complete=benchmark and pilot
        except BaseException as exc:
            self.cancelled=f'{type(exc).__name__}: {exc}';self.stop_workers();(self.out/'controller_failure.txt').write_text(traceback.format_exc());self.manifest['error']=self.cancelled
        self.manifest.update(status='SAMPLING_COMPLETE_PENDING_AUDIT',sampling_complete=quality_complete,sampling_finished_at=stamp(),postrun_source_hashes=source_hashes());self.persist()
        # No fresh producer work from this point. Numerical reporting/audit go
        # first; independent MODEL/RTL failures cannot erase valid quality data.
        reporter=importlib.import_module('reporting')
        try:
            receipt=self._bounded(min(300,max(.001,self.deadline-time.monotonic())),lambda:reporter.aggregate(self.out,make_plots=True));self.manifest['reporting_status']=receipt['status'];self.persist()
        except BaseException as exc:
            self.manifest['reporting_status']='PARTIAL';self.manifest['reporting_error']=str(exc);(self.out/'reporting_failure.txt').write_text(traceback.format_exc());self.persist()
        if self.gate_passed and self.args.mode!='validate' and self.manifest.get('reporting_status')=='PASS':
            self.manifest['postrun_audit_status']='RUNNING';self.persist()
            a=self.optional('audit',min(1400,max(0,self.deadline-time.monotonic()-1200)),lambda:importlib.import_module('validation.audit').audit_run(self.out,self.build,absolute_deadline=min(time.time()+1380,self.started_unix+self.wall_cap-1200),workers=min(4,self.workers)))
            self.manifest['postrun_audit_status']=a.get('status','PARTIAL')
            if a:save(self.out/'postrun_audit_receipt.json',a,exclusive=True)
            self.persist()
        if self.args.mode=='full' and self.gate_passed:
            rtl_profiles=finals or [p for p in self.all_profiles[:9] if self.supported(p)[0]]
            self.optional('rtl',max(0,self.deadline-time.monotonic()-600),lambda:importlib.import_module('rtl.run').run(self.out,absolute_deadline=self.started_unix+self.wall_cap-600,profiles_or_scenarios=rtl_profiles))
            selected=[];declared=[];time_left=max(0,self.deadline-time.monotonic()-90);remaining_bytes=max(0,self.output_cap-output_bytes(self.out)-32*1024**2)
            target='confirmation' if (self.out/'confirmation/plan.json').exists() and json.loads((self.out/'confirmation/plan.json').read_text())['jobs'] else 'refinement';jobs=json.loads((self.out/target/'plan.json').read_text())['jobs'] if (self.out/target/'plan.json').exists() else []
            for j in jobs:
                p=j['profile'];key=plan.digest(p);n=j['attempts'];w=min(self.workers,4,self.replay_safe_workers.get(key,4));seconds=plan.estimated_wall([p],n,self.replay_rates,w)
                accept=seconds<=time_left and remaining_bytes>32*1024**2
                if accept:selected.append(key);time_left-=seconds
                declared.append(dict(profile=p,stage=target,fixed_attempts=n,status='ADMITTED' if accept else 'NOT_ADMITTED_BUDGET_OR_UNMEASURED_RATE',estimated_seconds=seconds if math.isfinite(seconds) else None))
            save(self.out/'latency_runtime_admission.json',dict(frozen_at=stamp(),whole_producer_fixed_n=True,ledger=declared,new_MC_attempts=0),exclusive=True)
            if selected:self.optional('latency',max(0,self.deadline-time.monotonic()-60),lambda:importlib.import_module('timing.replay').run_campaign(self.out,absolute_deadline=self.started_unix+self.wall_cap-60,workers=min(4,self.workers),profile_keys=selected,stages=[target]))
            else:self.manifest['stages']['latency']=dict(status='NOT_ADMITTED_BUDGET',new_MC_attempts=0)
        try:
            save(self.out/'candidate_join_receipt.json',reporter.final_tables(self.out),exclusive=True)
        except BaseException as exc:(self.out/'join_failure.txt').write_text(traceback.format_exc());self.manifest['join_error']=str(exc)
        changed=[p for p,h in self.frozen_sources.items() if source_hashes().get(p)!=h]
        self.manifest['source_changes_during_execution']=changed
        audited=self.manifest.get('postrun_audit_status')=='PASS' or self.args.mode=='validate'
        components=all(str(self.manifest['stages'].get(k,{}).get('status','')).startswith(('DONE','PASS')) for k in ('rtl','latency')) if self.args.mode=='full' else True
        self.manifest['quality_status']='DONE_FIXED_SELECTED_N' if quality_complete else 'PARTIAL_QUALITY_COVERAGE'
        self.manifest['status']='DONE_BOUNDED' if quality_complete and audited and components and not changed and not self.manifest.get('join_error') else 'PARTIAL_WITH_PRESERVED_RESULTS'
        for value in self.manifest['stages'].values():
            if value.get('status')=='RUNNING':value.update(status='PARTIAL_INTERRUPTED',finished_at=stamp())
        if self.manifest.get('postrun_audit_status')=='RUNNING':self.manifest['postrun_audit_status']='PARTIAL_INTERRUPTED'
        self.manifest.update(finished_at=stamp(),finished_within_original_deadline=time.monotonic()<=self.deadline);self.persist()
        try:reporter.refresh_status(self.out)
        except BaseException as exc:(self.out/'refresh_failure.txt').write_text(str(exc))
        print(json.dumps(dict(signal='EXPERIMENT_COMPLETE',run=str(self.out),status=self.manifest['status'],report=self.manifest.get('reporting_status'),audit=self.manifest.get('postrun_audit_status'))),flush=True)
        return 0 if self.manifest['status']=='DONE_BOUNDED' else 1

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=('full','quality','pilot','validate'),default='full');p.add_argument('--workers',type=int,default=8);p.add_argument('--wall-seconds',type=int,default=21600);p.add_argument('--output',type=Path);p.add_argument('--selftest',action='store_true');a=p.parse_args()
    if a.selftest:print(json.dumps(plan.selftest()));return 0
    if not 1<=a.workers<=16 or not 60<=a.wall_seconds<=21600:p.error('workers1..16, one original wall60..21600s')
    # One explicit batch at a time in this package; lock bytes live in cache.
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/active_campaign.lock').open('a+') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('this campaign already has an active manual launch; no second batch started')
        for entry in Path('/proc').iterdir():
            if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
            try:
                argv=[os.fsdecode(v) for v in (entry/'cmdline').read_bytes().split(b'\0') if v]
                cwd=(entry/'cwd').resolve(strict=True)
            except (OSError,ValueError):continue
            if any(Path(v).name=='run_campaign.py' for v in argv[1:4]) and cwd.is_relative_to(REPO/'30_experiments'):
                raise RuntimeError('another experiment controller is active; no overlapping launch: PID'+entry.name)
        return Campaign(a).run()
if __name__=='__main__':raise SystemExit(main())
