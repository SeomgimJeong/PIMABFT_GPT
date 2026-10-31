"""Independent streaming saved-run audit. Never invokes a producer or sampler.

All reported quality predicates are recomputed from final integer vectors.
Confidence bounds invert binomial finite sums, independently of the reporter's
SciPy beta inverse. Selected input-only exports check actual fullmatrix gold.
"""
from collections import Counter, defaultdict
from datetime import datetime
from functools import lru_cache
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import resource
import signal
import subprocess
import tempfile
import time

try:
    from . import independent
except ImportError:
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import independent

CAMPAIGN=Path(__file__).resolve().parents[1]
REPO=CAMPAIGN.parents[1]


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):h.update(block)
    return h.hexdigest()


def seed_table(namespace,trial):
    return {field:int.from_bytes(hashlib.sha256(canonical([namespace,trial,field]).encode()).digest()[:8],"big")
            for field in ("W","x","data","check")}


@lru_cache(None)
def log_combinations(n):
    return tuple(math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1) for k in range(n+1))


def _partial(k,n,p):
    if k<0:return 0.
    if k>=n:return 1.
    if p==0:return 1.
    if p==1:return 0.
    lp,lq=math.log(p),math.log1p(-p)
    terms=[a+j*lp+(n-j)*lq for j,a in enumerate(log_combinations(n)[:k+1])]
    peak=max(terms)
    return min(1.,math.exp(peak)*math.fsum(math.exp(a-peak) for a in terms))


def binomial_cdf(k,n,p):
    if k<0:return 0.
    if k>=n:return 1.
    if k<=n//2:return _partial(k,n,p)
    return max(0.,1.-_partial(n-k-1,n,1.-p))


@lru_cache(None)
def exact_bounds(k,n,alpha=.05):
    if type(k) is not int or type(n) is not int or not 0<=k<=n:
        raise ValueError("invalid exact integer binomial count")
    def lower(a):
        if not k:return 0.
        lo,hi=0.,1.
        for _ in range(58):
            mid=(lo+hi)/2
            if 1-binomial_cdf(k-1,n,mid)>a:hi=mid
            else:lo=mid
        return (lo+hi)/2
    def upper(a):
        if k==n:return 1.
        lo,hi=0.,1.
        for _ in range(58):
            mid=(lo+hi)/2
            if binomial_cdf(k,n,mid)>a:lo=mid
            else:hi=mid
        return (lo+hi)/2
    return dict(lower_one_sided_95=lower(alpha),upper_one_sided_95=upper(alpha),
                lower_two_sided_95=lower(alpha/2),upper_two_sided_95=upper(alpha/2))


def _load(path):
    return json.loads(Path(path).read_text())


def _inside(root,path):
    value=Path(path).resolve()
    assert value.is_relative_to(root),"evidence path escaped run root"
    return value


def _records(path):
    # gzip magic, not suffix: closed .gz.partial is still a gzip stream.
    with Path(path).open("rb") as stream:compressed=stream.read(2)==b"\x1f\x8b"
    opener=gzip.open if compressed else open
    with opener(path,"rt") as stream:
        for line in stream:
            row=json.loads(line)
            assert isinstance(row,dict)
            yield row


def _bool(value):
    if value in (True,"True","true"):return True
    if value in (False,"False","false"):return False
    raise ValueError("unrecognized Boolean")


def _fingerprint(row):
    return hashlib.sha256(canonical({k:v for k,v in row.items() if k!="host_kernel_seconds"}).encode()).hexdigest()


def _check_kernel_input(directory,cfg,result):
    path=directory/"kernel_input.txt"
    if not path.exists():
        assert not result["completed_attempts"] and result["status"]!="DONE"
        return
    lines=path.read_text().splitlines();header=lines[0].split();p=cfg["profile"]
    assert len(header)==13
    assert header[0]==p["architecture"] and header[1]==p.get("schedule",p.get("reduction"))
    assert list(map(int,header[2:8]))==[p["M"],p["N"],p["g"],p["t"],p["L"],p.get("B") or 0]
    assert header[8]==p.get("input_family","synthetic_fullrange") and float(header[9])==float(p["p"])
    assert list(map(int,header[10:]))==[int(bool(p.get("scalar",False))),int(bool(p.get("trace",False))),len(cfg["trial_ids"])]
    expected=[[trial,*[values[k] for k in ("W","x","data","check")]]
              for trial,values in zip(cfg["trial_ids"],cfg["seeds"])]
    assert [list(map(int,line.split())) for line in lines[1:]]==expected
    if result["status"]=="DONE":assert result["kernel_input_sha256"]==sha(path)


def _quiescent(root,build):
    binary=Path(build["binary"]).resolve()
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():continue
        try:argv=(entry/"cmdline").read_bytes().split(b"\0")
        except OSError:continue
        if not argv or not argv[0]:continue
        if Path(os.fsdecode(argv[0])).resolve()==binary and any(str(root).encode() in part for part in argv[1:]):
            raise AssertionError("actual producer still active during saved-run audit: PID"+entry.name)


def _check_sources(root,build):
    frozen=_load(root/"source_hashes.json")
    for relative,expected in frozen.items():
        assert sha(REPO/relative)==expected,"campaign source changed: "+relative
    assert sha(build["binary"])==build["binary_sha256"]
    table=build.get("code_table",build.get("solver_file"))
    assert sha(table)==build["solver_sha256"]
    for relative,expected in build["source_hashes"].items():
        assert sha(REPO/relative)==expected,"producer source changed: "+relative
    saved=_load(root/"build_receipt.json")
    for key in ("binary_sha256","solver_sha256","source_signature"):
        assert saved[key]==build[key]
    assert not _load(root/"manifest.json").get("source_changes_during_execution")
    return dict(source_files=len(frozen),source_hashes_sha256=sha(root/"source_hashes.json"),
                binary_sha256=build["binary_sha256"],solver_sha256=build["solver_sha256"],
                build_receipt_sha256=sha(root/"build_receipt.json"))


def _gold_candidates(candidates):
    selected=[]
    # Fixed selection rule: first completed4K fixture per architecture, then
    # first existing success/failure/narrow/zero examples. No new sampling.
    for key in sorted(candidates):
        record,profile,seeds=candidates[key]
        # Architectures share paired fixtures intentionally. Repeated exports
        # verify each selected actual gold vector; they are never MC samples.
        selected.append((key,record,profile,seeds))
        if len(selected)==10:break
    return selected


def _evidence(root,build):
    manifest=_load(root/"manifest.json");producers={};chunks=[];sample_metrics={};fixtures={}
    gold_candidates={};physical=duplicates=unique=policy_outputs=0;partial_jobs=[]
    discovery_seeds=set();discovery_inputs=set();confirmation_seeds=[];fixed_laws=[]
    for plan_path in sorted(root.glob("*/plan.json")):
        stage=plan_path.parent.name;plan=_load(plan_path)
        if "jobs" not in plan:continue
        assert plan.get("selection_precedes_all_stage_draws") is True
        declared_at=datetime.fromisoformat(plan["frozen_at"])
        stage_state=manifest["stages"][stage]
        assert declared_at<=datetime.fromisoformat(stage_state["started_at"])
        if stage=="confirmation":
            assert plan["attempts_per_producer"]==2000
            selection=_load(root/"frozen_confirmation_selection.json")
            assert datetime.fromisoformat(selection["frozen_at"])<=declared_at
            assert selection["profiles"]==[j["profile"] for j in plan["jobs"]]
        by_producer=defaultdict(list)
        for directory in sorted((plan_path.parent/"jobs").glob("*")):
            if directory.is_dir() and (directory/"config.json").exists():
                cfg=_load(directory/"config.json")
                by_producer[str(cfg.get("producer_id",cfg["job_id"]))].append((directory,cfg))
        for job in plan["jobs"]:
            jobid=str(job["job_id"]);key=(stage,jobid);assert key not in producers
            profile=job["profile"];ids=job["trial_ids"];namespace=job["seed_namespace"]
            assert all(type(i) is int and i>=0 for i in ids) and len(ids)==len(set(ids))==job["attempts"]
            assert ids==list(range(job["attempts"]))
            if stage=="pilot":assert len(ids)==32
            if stage=="refinement":assert len(ids)==128
            if stage=="confirmation":assert len(ids)==2000
            assert profile["t"]==1 and profile["g"] in (2,4,8,16,32,64) or profile["t"]==3 and profile["g"] in (2,4,8)
            if stage in ("pilot","refinement","confirmation"):
                assert profile["M"]==profile["N"]==4096,"runtime shape used as quality evidence"
            samples={};success={label:Counter() for label in job["policies"]};finalized=set();all_fields={}
            fault_sites=fault_count=0;fault_values=[];cost_sums={label:Counter() for label in job["policies"]};cost_n={label:Counter() for label in job["policies"]}
            for directory,cfg in by_producer.pop(jobid,[]):
                assert str(cfg["job_id"])==jobid and str(cfg.get("producer_id",jobid))==jobid
                assert cfg["profile"]==profile and cfg["seed_namespace"]==namespace
                chunkids=cfg["trial_ids"]
                assert len(chunkids)==len(set(chunkids)) and set(chunkids)<=set(ids)
                assert cfg["seeds"]==[seed_table(namespace,i) for i in chunkids]
                if not (directory/"result.json").exists():
                    partial_jobs.append(str(directory.relative_to(root)));continue
                result=_load(directory/"result.json")
                assert str(result["job_id"])==jobid and str(result.get("producer_id",jobid))==jobid
                assert result["profile"]==profile and result["seed_namespace"]==namespace
                assert result["trial_ids"]==chunkids and result["planned_attempts"]==len(chunkids)
                _check_kernel_input(directory,cfg,result)
                raw=_inside(root,directory/result["trial_file"])
                if not raw.exists():
                    assert result["status"]!="DONE" and not result["completed_attempts"];continue
                rawsha=sha(raw);assert result.get("raw_sha256")==rawsha
                if result.get("build"):
                    for field in ("binary_sha256","solver_sha256","source_signature"):
                        assert result["build"][field]==build[field]
                else:
                    assert result["status"]!="DONE" and result.get("original_streams_preserved"),"DONE chunk has no build provenance"
                metric_path=directory/result.get("metrics_file","metrics.jsonl.gz")
                metrics=iter(_records(metric_path)) if metric_path.exists() else None
                assert metrics is not None or result["status"]!="DONE"
                observed=[];chunk_quality={label:Counter() for label in job["policies"]};chunk_costs={label:Counter() for label in job["policies"]}
                for row in _records(raw):
                    physical+=1;trial=row["trial_id"]
                    assert type(trial) is int and trial in chunkids and row.get("trial",trial)==trial
                    assert row["seeds"]==seed_table(namespace,trial)
                    assert all(type(v) is int and 0<=v<2**64 for v in row["seeds"].values())
                    observed.append(trial);assert len(row["gold"])==profile["M"]
                    assert set(row["outputs"])==set(job["policies"])
                    assert all(type(v) is int for v in row["gold"])
                    evaluated={}
                    for label,output in row["outputs"].items():
                        assert len(output)==profile["M"] and all(type(v) is int for v in output)
                        q=independent.metric(output,row["gold"]);evaluated[label]=q
                        chunk_quality[label].update(attempts=1,returned=1,exact=int(q["exact"]),
                                                    **{f"success{e}":int(q[f"success{e}"]) for e in (1,2,3)})
                        chunk_costs[label].update(row["policy_costs"][label])
                        counters=row["counters"][label];costs=row["policy_costs"][label]
                        assert all(type(v) is int and v>=0 for v in (*counters.values(),*costs.values()))
                        F=counters.get("faults",0);sites=costs.get("MAJ",0)
                        assert 0<=F<=sites and F==counters.get("data_faults",0)+counters.get("check_faults",0)
                        if profile["p"]==0:assert F==0 and q["exact"]
                    if metrics is not None:
                        m=next(metrics);assert m["trial_id"]==trial and m["seeds"]==row["seeds"]
                        assert m["counters"]==row["counters"] and m["policy_costs"]==row["policy_costs"]
                        assert m["fault_stream_hashes"]==row["fault_stream_hashes"]
                        for label,q in evaluated.items():
                            saved=m["policies"][label]
                            for field in ("squared_error","squared_norm","exact"):assert saved[field]==q[field]
                            for eps in (1,2,3):assert saved[f"quality{eps}"]==q[f"success{eps}"]
                            assert saved["returned"] is True
                    fingerprint=_fingerprint(row)
                    if trial in samples:
                        assert samples[trial]==fingerprint,"divergent same-ID replay"
                        duplicates+=1;continue
                    samples[trial]=fingerprint;unique+=1;policy_outputs+=len(evaluated)
                    fullseed=tuple(row["seeds"][k] for k in ("W","x","data","check"))
                    if stage=="confirmation":confirmation_seeds.append((key,fullseed,fullseed[:2],namespace))
                    else:discovery_seeds.add(fullseed);discovery_inputs.add(fullseed[:2])
                    identity=(profile["M"],profile["N"],profile.get("input_family"),*fullseed[:2])
                    fixture=(row["fixture_W_hash"],row["fixture_x_hash"],hashlib.sha256(canonical(row["gold"]).encode()).hexdigest())
                    if identity in fixtures:assert fixtures[identity]==fixture,"same input seeds gave different actual fixture/gold"
                    else:fixtures[identity]=fixture
                    for label,q in evaluated.items():
                        for eps in (1,2,3):success[label][eps]+=q[f"success{eps}"]
                        sample_metrics[(stage,jobid,trial,label)]=(q["squared_error"],q["squared_norm"],q["exact"],*(q[f"success{e}"] for e in (1,2,3)))
                        for field,value in row["policy_costs"][label].items():cost_sums[label][field]+=value;cost_n[label][field]+=1
                    law_label="M1" if "M1" in row["outputs"] else "M0"
                    fault_sites+=row["policy_costs"][law_label]["MAJ"];F=row["counters"][law_label].get("faults",0)
                    fault_count+=F;fault_values.append(F)
                    tags=[]
                    if profile["M"]==profile["N"]==4096:tags.append("0_arch_"+profile["architecture"])
                    tags.append("1_quality_"+("success" if evaluated.get("P0",evaluated["M0"])["success1"] else "failure"))
                    if profile.get("input_family") in ("zero_output","synthetic_narrow_signed"):tags.append("2_population_"+profile["input_family"])
                    for tag in tags:gold_candidates.setdefault(tag,(row,profile,row["seeds"]))
                if metrics is not None:
                    assert next(metrics,None) is None,"extra saved metric rows"
                assert observed==result["completed_trial_ids"] and len(observed)==result["completed_attempts"]
                if result["status"]=="DONE":
                    assert observed==chunkids and result.get("native_returncode")==0 and result.get("CRC_EOF_verified") is True
                    assert result["policies"]=={label:dict(value) for label,value in chunk_quality.items()}
                    for label,sums in chunk_costs.items():
                        for field,total in sums.items():
                            assert math.isclose(result["policy_mean_costs"][label][field],total/len(observed),rel_tol=2e-14,abs_tol=1e-12)
                    finalized.update(observed)
                else:partial_jobs.append(str(directory.relative_to(root)))
                chunks.append(dict(path=str(directory.relative_to(root)),status=result["status"],raw_sha256=rawsha,records=len(observed)))
            complete=set(ids)<=finalized and set(samples)==set(ids)
            producers[key]=dict(profile=profile,namespace=namespace,declared=len(ids),n=len(samples),complete=complete,
                                success=success,policies=job["policies"],cost_sums=cost_sums,cost_n=cost_n)
            if not complete:partial_jobs.append(stage+"/"+jobid)
            p=profile["p"];mean=fault_sites*p;sd=math.sqrt(fault_sites*p*(1-p))
            variance=sum((v-fault_count/max(1,len(fault_values)))**2 for v in fault_values)/max(1,len(fault_values)-1)
            fixed_laws.append(dict(stage=stage,job_id=jobid,complete_fixed_n=complete,n=len(samples),p=p,
                                   logical_MAJ_sites=fault_sites,observed_F=fault_count,expected_F=mean,
                                   z=(fault_count-mean)/sd if sd else 0.,eight_sigma_diagnostic=(abs(fault_count-mean)<=8*sd+2 if sd else fault_count==mean),
                                   empirical_F_variance=variance,expected_per_trial_variance=mean*(1-p)/max(1,len(samples)),
                                   interpretation="diagnostic only; no physical calibration or pooled probability claim"))
        assert not by_producer,"unplanned producer directories present"
    for key,seeds,inputs,namespace in confirmation_seeds:
        assert seeds not in discovery_seeds and inputs not in discovery_inputs,"heldout inputs reused discovery seeds"
        assert all(namespace!=p["namespace"] for k,p in producers.items() if k[0]!="confirmation")
    return producers,chunks,sample_metrics,gold_candidates,dict(unique_attempts=unique,policy_outputs=policy_outputs,
        physical_raw_records=physical,duplicate_replays=duplicates,unique_input_fixtures=len(fixtures),
        partial_producers_or_chunks=sorted(set(partial_jobs)),fault_law_diagnostics=fixed_laws)


def _check_reports(root,producers,sample_metrics,counts):
    frontier=list(csv.DictReader((root/"frontier.csv").open()));confidence=_load(root/"confidence.json")
    expected={};rowcount=0
    for (stage,jobid),producer in producers.items():
        for label in producer["policies"]:
            for eps in (1,2,3):
                expected[stage,jobid,label,eps]=(producer,producer["success"][label][eps])
    assert len(frontier)==len(expected)
    seen=set()
    for row in frontier:
        key=(row["stage"],row["job_id"],row["policy"],int(row["epsilon_percent"]))
        assert key not in seen;seen.add(key);producer,k=expected[key];n=producer["n"]
        assert int(row["n"])==n and int(row["successes"])==k and int(row["declared_attempts"])==producer["declared"]
        assert json.loads(row["profile"])==producer["profile"],"heterogeneous producer context was pooled"
        eligible=key[0]=="confirmation" and producer["complete"] and n==producer["declared"]==2000
        assert _bool(row["confirmation_eligible"])==eligible
        bounds=exact_bounds(k,n)
        for field,value in bounds.items():assert abs(float(row[field])-value)<3e-10,(key,field,row[field],value)
        evidence="EXPLORATORY_OR_PARTIAL" if not eligible else "SUPPORTED_POINTWISE" if bounds["lower_one_sided_95"]>=.99 else "EXCLUDED_POINTWISE" if bounds["upper_one_sided_95"]<.99 else "UNRESOLVED_POINTWISE"
        assert row["target_evidence"]==evidence
        rowcount+=1
    assert seen==set(expected)
    assert len(confidence["rows"])==len(expected)
    confidence_seen=set()
    for row in confidence["rows"]:
        key=(row["stage"],row["job_id"],row["policy"],row["epsilon_percent"]);p,k=expected[key]
        assert key not in confidence_seen;confidence_seen.add(key)
        assert row["n"]==p["n"] and row["successes"]==k
        for field,value in exact_bounds(k,p["n"]).items():assert abs(row[field]-value)<3e-10
    assert confidence_seen==set(expected)
    assert confidence["unique_physical_attempts"]==counts["unique_attempts"]
    assert confidence["paired_policy_outputs"]==counts["policy_outputs"]
    assert confidence["duplicate_replays_excluded"]==counts["duplicate_replays"]
    observed=set()
    for row in _records(root/"quality_samples.jsonl.gz"):
        key=(row["stage"],row["job_id"],row["trial_id"],row["policy"])
        assert key not in observed;observed.add(key)
        expected_sample=sample_metrics[key]
        actual=(row["squared_error"],row["squared_norm"],row["exact"],*(row[f"success{e}"] for e in (1,2,3)))
        assert actual==expected_sample
    assert observed==set(sample_metrics)
    cost_seen=set()
    for row in csv.DictReader((root/"costs.csv").open()):
        key=(row["stage"],row["job_id"]);p=producers[key];label=row["policy"]
        assert (*key,label) not in cost_seen;cost_seen.add((*key,label))
        for field,total in p["cost_sums"][label].items():
            observed=p["cost_n"][label][field]
            assert int(row[field+"_observed_n"])==observed
            if observed==p["n"]:
                assert int(row[field+"_sum"])==total
                assert math.isclose(float(row[field+"_mean"]),total/observed,rel_tol=2e-14,abs_tol=1e-12)
    assert cost_seen=={(*key,label) for key,p in producers.items() for label in p["policies"]}
    return dict(frontier_rows=rowcount,confidence_rows=len(confidence["rows"]),exact_quality_sample_rows=len(sample_metrics))


def audit_run(root,build):
    root=Path(root).resolve();started=time.monotonic();out=root/"audit";out.mkdir(exist_ok=True)
    affinity=os.sched_getaffinity(0);old_limit=resource.getrlimit(resource.RLIMIT_AS)
    old_alarm=signal.getsignal(signal.SIGALRM);old_timer=signal.getitimer(signal.ITIMER_REAL)
    def stop(signum,frame):raise TimeoutError("independent postrun audit exceeded original/600second budget")
    try:
        os.sched_setaffinity(0,{min(affinity)})
        cap=2*1024**3;soft=min(cap,old_limit[0]) if old_limit[0]!=resource.RLIM_INFINITY else cap
        resource.setrlimit(resource.RLIMIT_AS,(soft,old_limit[1]))
        signal.signal(signal.SIGALRM,stop);signal.setitimer(signal.ITIMER_REAL,min(600,old_timer[0]) if old_timer[0]>0 else 600)
        _quiescent(root,build)
        sources=_check_sources(root,build)
        producers,chunks,samples,candidates,counts=_evidence(root,build)
        reports=_check_reports(root,producers,samples,counts)
        exporter=Path(build["binary"]).parent/"independent_input_exporter"
        completed=subprocess.run(["g++","-std=c++17","-O2",str(CAMPAIGN/"validation/export_fixture.cpp"),"-o",str(exporter)],
                                 check=True,capture_output=True,text=True,timeout=180,preexec_fn=independent._single_cpu)
        (out/"exporter_build.log").write_text(completed.stdout+completed.stderr)
        gold=[]
        for tag,record,profile,seeds in _gold_candidates(candidates):
            receipt=independent.export_and_validate_gold(exporter,profile["M"],profile["N"],seeds,record,
                                                         family=profile.get("input_family","synthetic_fullrange"))
            gold.append(dict(selection=tag,architecture=profile["architecture"],**receipt))
        assert gold or not counts["unique_attempts"]
        _check_sources(root,build)
        receipt=dict(status="PASS",scope="all saved final policy vectors, exact seeds, fixed IDs, source/build provenance and pointwise intervals",
                     **counts,**reports,source_provenance=sources,raw_chunks=chunks,independent_gold_exports=gold,
                     selected_gold_rule="first existing completed4K per architecture then existing quality/population representatives; <=10exports; no newproducer",
                     large_TEC="UNAVAILABLE g16/32/64; no moment fallback",physical_calibration="UNAVAILABLE",
                     logical_fault_diagnostic_warnings=[x["job_id"] for x in counts["fault_law_diagnostics"] if x["complete_fixed_n"] and not x["eight_sigma_diagnostic"]],
                     elapsed_seconds=time.monotonic()-started,peak_self_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                     auditor_sha256=sha(__file__),input_exporter_sha256=sha(exporter))
        (out/"audit_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
        return receipt
    except BaseException as error:
        (out/"negative_result.json").write_text(json.dumps(dict(status="FAIL",error=type(error).__name__+": "+str(error),elapsed_seconds=time.monotonic()-started),indent=2)+"\n")
        raise
    finally:
        elapsed=time.monotonic()-started
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_alarm)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-elapsed),old_timer[1])
        resource.setrlimit(resource.RLIMIT_AS,old_limit);os.sched_setaffinity(0,affinity)


def selftest():
    for n in (1,4,32,128,2000):
        assert abs(exact_bounds(n,n)["lower_one_sided_95"]-.05**(1/n))<1e-11
        assert abs(exact_bounds(0,n)["upper_one_sided_95"]-(1-.05**(1/n)))<1e-11
    assert exact_bounds(2000,2000)["lower_one_sided_95"]>.99
    assert exact_bounds(4,4)["lower_one_sided_95"]<.5
    assert abs(binomial_cdf(1,3,.5)-.5)<1e-14
    assert exact_bounds(1999,2000)["lower_one_sided_95"]<exact_bounds(2000,2000)["lower_one_sided_95"]
    for k in (1,20,100,1000,1900,1999):
        b=exact_bounds(k,2000)
        assert abs(1-binomial_cdf(k-1,2000,b["lower_one_sided_95"])-.05)<2e-10
        assert abs(binomial_cdf(k,2000,b["upper_one_sided_95"])-.05)<2e-10
    with tempfile.TemporaryDirectory() as directory:
        p=Path(directory)/"closed.gz.partial";p.write_bytes(gzip.compress(b'{"integer_seed":18446744073709551615}\n'))
        assert list(_records(p))==[{"integer_seed":2**64-1}]
        p.write_bytes(p.read_bytes()[:-4])
        try:list(_records(p))
        except (EOFError,OSError):pass
        else:raise AssertionError("truncated gzip accepted")
    a={"trial_id":0,"host_kernel_seconds":1,"fault_stream_hashes":{"M0":{"data":"a"}}}
    assert _fingerprint(a)==_fingerprint(a|dict(host_kernel_seconds=2))
    assert _fingerprint(a)!=_fingerprint(a|dict(fault_stream_hashes={"M0":{"data":"b"}}))
    assert type(seed_table("fixed",0)["W"]) is int
    integration=_metadata_selftest()
    return dict(status="PASS",groups=11,integration=integration,source_sha256=sha(__file__))


def _metadata_selftest():
    """Actual chunk/report schema in TemporaryDirectory, no producer execution."""
    import importlib.util
    for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[key]="1"
    spec=importlib.util.spec_from_file_location("f31_audit_test_reporter",CAMPAIGN/"reporting.py")
    reporter=importlib.util.module_from_spec(spec);spec.loader.exec_module(reporter)
    results=[]
    with tempfile.TemporaryDirectory(prefix="f31-audit-metadata-") as temporary:
        for partial in (False,True):
            root=Path(temporary)/("partial" if partial else "complete");root.mkdir()
            stage=root/"benchmark";stage.mkdir();(stage/"jobs").mkdir()
            namespace="metadata-only-independent-audit";profile=dict(architecture="wx_tree_blocks_external_merge",
                schedule="balanced_tree_growing_level_width",M=2,N=2,g=2,t=1,code="SEC",code_hash="toy",
                B=0,L=1,p=.001,fault_profile="metadata_only",input_family="synthetic_fullrange",MAJ3_only=True,healthy_boundary=["COPY"])
            job=dict(job_id="toy",profile=profile,attempts=2,seed_namespace=namespace,trial_ids=[0,1],policies=["M0","M1","P0"])
            plan=dict(stage="benchmark",jobs=[job],frozen_at="2026-10-31T00:00:00+00:00",selection_precedes_all_stage_draws=True,attempts_per_producer=2)
            (stage/"plan.json").write_text(json.dumps(plan))
            (root/"manifest.json").write_text(json.dumps(dict(stages={"benchmark":{"started_at":"2026-10-31T00:00:01+00:00"}})))
            build=dict(binary_sha256="metadata_binary",solver_sha256="metadata_solver",source_signature="metadata_source")
            rows=[]
            for trial in range(2):
                gold=[100,0] if not trial else [0,0]
                raw=[99,0] if not trial else [1,-1]
                rows.append(dict(trial_id=trial,trial=trial,seeds=seed_table(namespace,trial),gold=gold,
                    outputs={"M0":raw,"M1":raw,"P0":gold},fixture_W_hash=f"w{trial}",fixture_x_hash=f"x{trial}",
                    policy_costs={label:{"MAJ":1000,"COPY":2000} for label in job["policies"]},
                    counters={label:{"faults":1,"data_faults":1,"check_faults":0} for label in job["policies"]},
                    fault_stream_hashes={label:{"data":"123","check":"0"} for label in job["policies"]},host_kernel_seconds=1.))

            def chunk(name,ids,rawrows,status,partial_suffix=False):
                directory=stage/"jobs"/name;directory.mkdir()
                cfg=job|dict(producer_id="toy",chunk_id=name,trial_ids=ids,seeds=[seed_table(namespace,i) for i in ids])
                (directory/"config.json").write_text(json.dumps(cfg))
                header="wx_tree_blocks_external_merge balanced_tree_growing_level_width 2 2 2 1 1 0 synthetic_fullrange 0.001 0 0 "+str(len(ids))
                lines=[header]+[" ".join(map(str,[i,*[s[k] for k in ("W","x","data","check")]])) for i,s in zip(ids,cfg["seeds"])]
                (directory/"kernel_input.txt").write_text("\n".join(lines)+"\n")
                name="trials.jsonl.gz.partial" if partial_suffix else "trials.jsonl.gz"
                (directory/name).write_bytes(gzip.compress("".join(canonical(r)+"\n" for r in rawrows).encode()))
                metricrows=[];aggregate={label:Counter() for label in job["policies"]}
                for row in rawrows:
                    m={k:row[k] for k in ("trial_id","seeds","counters","policy_costs","fault_stream_hashes")};m["policies"]={}
                    for label,output in row["outputs"].items():
                        q=independent.metric(output,row["gold"])
                        m["policies"][label]={"squared_error":q["squared_error"],"squared_norm":q["squared_norm"],"exact":q["exact"],"returned":True,
                                               **{f"quality{e}":q[f"success{e}"] for e in (1,2,3)}}
                        aggregate[label].update(attempts=1,returned=1,exact=int(q["exact"]),**{f"success{e}":int(q[f"success{e}"]) for e in (1,2,3)})
                    metricrows.append(m)
                (directory/"metrics.jsonl.gz").write_bytes(gzip.compress("".join(canonical(m)+"\n" for m in metricrows).encode()))
                result=dict(status=status,job_id="toy",producer_id="toy",profile=profile,seed_namespace=namespace,
                    planned_attempts=len(ids),trial_ids=ids,completed_attempts=len(rawrows),completed_trial_ids=[r["trial_id"] for r in rawrows],
                    trial_file=name,metrics_file="metrics.jsonl.gz",raw_sha256=sha(directory/name),build=build,native_returncode=0,
                    CRC_EOF_verified=True,kernel_input_sha256=sha(directory/"kernel_input.txt"),policies={k:dict(v) for k,v in aggregate.items()},
                    policy_mean_costs={label:{"MAJ":1000.,"COPY":2000.} for label in job["policies"]})
                (directory/"result.json").write_text(json.dumps(result))
                return directory
            chunk("first",[0,1],rows[:1] if partial else rows,"PARTIAL" if partial else "DONE",partial)
            if not partial:chunk("replay",[0],[rows[0]|dict(host_kernel_seconds=2.)],"DONE")
            report=reporter.aggregate(root,make_plots=False);assert report["status"]=="PASS"
            producers,chunks,samples,candidates,counts=_evidence(root,build)
            checked=_check_reports(root,producers,samples,counts)
            assert counts["unique_attempts"]==(1 if partial else 2)
            assert counts["duplicate_replays"]==(0 if partial else 1)
            assert producers["benchmark","toy"]["complete"] is not partial
            results.append(dict(partial=partial,**counts,**checked))
            if not partial:
                bad=rows[0]|dict(fault_stream_hashes={label:{"data":"different","check":"0"} for label in job["policies"]})
                chunk("divergent",[0],[bad],"DONE")
                try:_evidence(root,build)
                except AssertionError as error:assert "divergent same-ID replay" in str(error)
                else:raise AssertionError("different fault hash replay was accepted")
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--selftest",action="store_true");parser.add_argument("--run",type=Path)
    args=parser.parse_args()
    if args.selftest:print(json.dumps(selftest(),indent=2))
    elif args.run:print(json.dumps(audit_run(args.run,_load(args.run/"build_receipt.json")),indent=2))
    else:parser.error("--selftest or --run required")
