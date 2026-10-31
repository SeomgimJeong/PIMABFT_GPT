"""Durable native execution. Each saved identity is an integer-seeded joint draw.

No NumPy/BLAS imports occur in worker processes. Decoder/gold verification is
delegated to independent validation modules in the parent before/after MC.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
REPO=CAMPAIGN.parents[1]
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"


def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for data in iter(lambda:stream.read(1<<20),b""):h.update(data)
    return h.hexdigest()


def atomic_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+".writing")
    with temporary.open("w") as stream:
        json.dump(value,stream,indent=2,allow_nan=False);stream.write("\n");stream.flush();os.fsync(stream.fileno())
    os.replace(temporary,path)
    sync_directory(path.parent)


def sync_directory(path):
    descriptor=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)


def stamp():return datetime.now().astimezone().isoformat()


def width_contract(profile):
    sys.path.insert(0,str(CAMPAIGN));import design
    g=int(profile["g"]);t=int(profile.get("t",1));N=int(profile["N"]);L=min(int(profile["L"]),N)
    blocks=[]
    for actual in sorted({min(g,int(profile["M"])-first) for first in range(0,int(profile["M"]),g)}):
        K=[row[:actual] for row in design.coefficients(g,t)] if t else []
        plane=profile["architecture"]=="mvdram_plane_encode_then_decode"
        source=([1]*actual+[design.bits(sum(min(0,c) for c in row),sum(max(0,c) for c in row)) for row in K]) if plane else (
            [8]*actual+[design.bits(sum(c*(-128 if c>0 else 127) for c in row),sum(c*(127 if c>0 else -128) for c in row)) for row in K])
        mv=profile["architecture"].startswith("mvdram")
        blocks.append(dict(actual_g=actual,integer_source_role_bits=source,data_unsigned_binary=plane,
            external_reconstructed_role_bits=[(8 if plane and i<actual else b+8)+(L-1).bit_length() for i,b in enumerate(source)],
            physical_binary_partial_bits=8+(min(int(profile.get("B") or 1),N)-1).bit_length() if mv else None,
            optimized_product_fulladder_bits=[b+1 for b in source] if not mv else None,
            prefix_or_root_role_bits=[b+8+(N-1).bit_length() for b in source] if "prefix" in profile["architecture"] or "hierarchical" in profile["architecture"] else None,
            external_interpreter_bits=128,physical_native_row_burst_allocation="OPEN; separately labeled capacity/rounding models only"))
    return blocks


def source_hashes():
    files=sorted(HERE.glob("*.cpp"))+sorted(HERE.glob("*.hpp"))+sorted(HERE.glob("*.py"))
    files += [CAMPAIGN/"design.py",CAMPAIGN/"config.json",CAMPAIGN/"pilot/original_kernel.cpp"]
    return {str(p.relative_to(REPO)):digest(p) for p in files if p.is_file()}


def prepare(build_dir=None):
    build=Path(build_dir or CAMPAIGN/"build").resolve();build.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(HERE));import codegen
    receipt=codegen.generate(build/"codes.txt")
    sources=source_hashes();signature=hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest()
    binary=build/"kernel";cached=build/"build_receipt.json"
    previous=json.loads(cached.read_text()) if cached.exists() else {}
    command=["g++","-std=c++17","-O3","-Wall","-Wextra",str(HERE/"kernel.cpp"),"-o",str(build/"kernel.compiling")]
    if previous.get("source_signature")!=signature or not binary.exists() or digest(binary)!=previous.get("binary_sha256"):
        completed=subprocess.run(command,text=True,capture_output=True,timeout=180)
        (build/"compiler.log").write_text(completed.stdout+completed.stderr)
        if completed.returncode:raise RuntimeError("native compilation failed; see "+str(build/"compiler.log"))
        os.replace(build/"kernel.compiling",binary)
    capabilities=json.loads(subprocess.check_output([str(binary),str(build/"codes.txt"),"capabilities"],text=True,timeout=15))
    exporter=build/"independent_fixture_exporter";exporter_source=CAMPAIGN/"validation/export_fixture.cpp"
    if not exporter.exists() or previous.get("exporter_source_sha256")!=digest(exporter_source):
        subprocess.run(["g++","-std=c++17","-O2",str(exporter_source),"-o",str(exporter)],check=True,timeout=120,capture_output=True)
    result=dict(status="PASS",binary=str(binary),binary_sha256=digest(binary),code_table=str(build/"codes.txt"),
        solver_file=str(build/"codes.txt"),solver_sha256=digest(build/"codes.txt"),source_hashes=sources,
        source_signature=signature,compiler=subprocess.check_output(["g++","--version"],text=True).splitlines()[0],
        command=command,compiler_log_sha256=digest(build/"compiler.log"),implemented_architectures=capabilities["architectures"],
        supported_SEC_parents=capabilities["SEC"],supported_TEC_parents=capabilities["TEC"],
        code_generation=receipt,MAJ5="UNAVAILABLE; MAJ3-only functional lowering",created_at=stamp(),
        exporter=str(exporter),exporter_sha256=digest(exporter),exporter_source_sha256=digest(exporter_source))
    atomic_json(cached,result);return result


def verify_build(build):
    if digest(build["binary"])!=build["binary_sha256"] or digest(build["code_table"])!=build["solver_sha256"]:
        raise ValueError("frozen native binary/code table changed")
    for relative,expected in build["source_hashes"].items():
        if digest(REPO/relative)!=expected:raise ValueError("frozen producer input changed: "+relative)


def kernel_input(profile,trial_ids,seeds):
    reduction=profile.get("schedule",profile.get("reduction","balanced_tree_growing_level_width"))
    family=profile.get("input_family","synthetic_fullrange")
    header=[profile["architecture"],reduction,int(profile["M"]),int(profile["N"]),int(profile["g"]),
            int(profile.get("t",1)),int(profile["L"]),int(profile.get("B") or 0),family,
            format(float(profile["p"]),".17g"),int(bool(profile.get("scalar",False))),int(bool(profile.get("trace",False))),len(trial_ids)]
    lines=[" ".join(map(str,header))]
    if len(seeds)!=len(trial_ids) or len(set(trial_ids))!=len(trial_ids):raise ValueError("chunk identities/seeds differ")
    for trial,values in zip(trial_ids,seeds):
        if type(trial) is not int or trial<0:raise ValueError("trial ID is not an exact integer")
        if set(values)!={"W","x","data","check"} or any(type(x) is not int or not 0<=x<2**64 for x in values.values()):
            raise ValueError("seed must be a uint64 integer; float round-trips forbidden")
        lines.append(" ".join(str(x) for x in [trial,*[values[k] for k in ("W","x","data","check")]]))
    return "\n".join(lines)+"\n"


def quality(output,gold):
    if len(output)!=len(gold):raise ValueError("whole-GEMV output length mismatch")
    error=[a-b for a,b in zip(output,gold)];E=sum(x*x for x in error);Q=sum(x*x for x in gold)
    return dict(squared_error=E,squared_norm=Q,quality1=10000*E<=Q if Q else E==0,
        quality2=2500*E<=Q if Q else E==0,quality3=10000*E<=9*Q if Q else E==0,
        exact=E==0,returned=True,E2=math.sqrt(E/Q) if Q else None,L2=math.sqrt(E),
        Einf=max(map(abs,error),default=0),nonzero_error_at_zero_gold=sum(a!=0 and b==0 for a,b in zip(error,gold)),
        max_coordinate_relative_error=max((abs(a/b) for a,b in zip(error,gold) if b),default=None),
        error_msb_histogram=dict(Counter(str(abs(a).bit_length()-1) for a in error if a)),
        returned_sign_disagreements=sum(a!=0 and b!=0 and (a<0)!=(b<0) for a,b in zip(output,gold)))


def run_chunk(config,out_dir,build=None):
    build=build or prepare();verify_build(build);out=Path(out_dir);out.mkdir(parents=True,exist_ok=True)
    if any((out/name).exists() for name in ("result.json","trials.jsonl.gz","trials.jsonl.gz.partial","metrics.jsonl.gz.partial")):
        raise FileExistsError("refuse overwriting an existing attempt chunk")
    cfg=out/"config.json"
    if cfg.exists():
        if json.loads(cfg.read_text())!=config:raise ValueError("existing frozen chunk config differs")
    else:atomic_json(cfg,config)
    ids=config["trial_ids"];seed_rows=config["seeds"];profile=config["profile"]
    if isinstance(seed_rows,dict):seed_rows=[seed_rows[str(i)] for i in ids]
    payload=kernel_input(profile,ids,seed_rows)
    temporary=out/"kernel_input.txt.writing"
    with temporary.open("w") as stream:stream.write(payload);stream.flush();os.fsync(stream.fileno())
    os.replace(temporary,out/"kernel_input.txt")
    sync_directory(out)
    command=[build["binary"],build["code_table"],"run",str((out/"kernel_input.txt").resolve())]
    started=time.monotonic();done=[];aggregates={};cost_sums={};proc=None;failure=None;rc=None
    raw_partial=out/"trials.jsonl.gz.partial";metrics_partial=out/"metrics.jsonl.gz.partial"
    def stop(signum,frame):raise InterruptedError("owned chunk signal; preserve closed partial streams")
    previous=signal.signal(signal.SIGTERM,stop)
    try:
        with (out/"native_stderr.log").open("w") as err,gzip.open(raw_partial,"wt",compresslevel=3) as raw,gzip.open(metrics_partial,"wt",compresslevel=3) as metrics:
            proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=err,text=True,bufsize=1)
            for line in proc.stdout:
                raw.write(line)
                row=json.loads(line);index=len(done)
                if index>=len(ids) or row.get("trial_id")!=ids[index] or row.get("seeds")!=seed_rows[index]:
                    raise ValueError("native row differs from frozen integer identity/seed table")
                if len(row["gold"])!=int(profile["M"]):raise ValueError("gold dimension differs")
                expected=config.get("policies",["M0"] if not profile.get("t",1) else ["M0","M1","P0"])
                if set(row["outputs"])!=set(expected):raise ValueError("native policy set differs")
                scalar={k:row[k] for k in ("trial_id","trial","seeds","fixture_W_hash","fixture_x_hash","counters","policy_costs","fault_stream_hashes","host_kernel_seconds")}
                scalar["policies"]={}
                for label,output in row["outputs"].items():
                    q=quality(output,row["gold"]);scalar["policies"][label]=q
                    aggregate=aggregates.setdefault(label,Counter());aggregate.update(attempts=1,returned=1,success1=int(q["quality1"]),success2=int(q["quality2"]),success3=int(q["quality3"]),exact=int(q["exact"]))
                    costs=cost_sums.setdefault(label,Counter());costs.update(row["policy_costs"][label])
                metrics.write(json.dumps(scalar,separators=(",",":"),allow_nan=False)+"\n");done.append(ids[index])
                if len(done)%4==0:raw.flush();metrics.flush();atomic_json(out/"progress.json",dict(planned=len(ids),completed=len(done),pid=proc.pid))
            rc=proc.wait()
            if rc or done!=ids:raise RuntimeError("native did not finish the exact predetermined chunk")
    except BaseException as exc:
        failure=type(exc).__name__+": "+str(exc);(out/"failure.txt").write_text(traceback.format_exc())
    finally:
        signal.signal(signal.SIGTERM,previous)
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=3)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
        for path in (raw_partial,metrics_partial):
            if path.exists():
                with path.open("rb") as stream:os.fsync(stream.fileno())
    valid_eof=False
    if failure is None:
        observed=[]
        with gzip.open(raw_partial,"rt") as stream:
            for line in stream:observed.append(json.loads(line)["trial_id"])
        with gzip.open(metrics_partial,"rt") as stream:
            metric_ids=[json.loads(line)["trial_id"] for line in stream]
        if observed!=ids or metric_ids!=ids:raise ValueError("closed CRC/EOF replay did not match planned identities")
        valid_eof=True;os.replace(raw_partial,out/"trials.jsonl.gz");os.replace(metrics_partial,out/"metrics.jsonl.gz")
    raw_path=out/("trials.jsonl.gz" if valid_eof else "trials.jsonl.gz.partial")
    metrics_name="metrics.jsonl.gz" if valid_eof else "metrics.jsonl.gz.partial"
    if failure is not None and raw_path.exists():
        # An interrupt can arrive after a complete raw row but before its
        # scalar record. Recover every complete planned raw identity, keeping
        # the original bytes (including any incomplete JSON tail) untouched.
        recovered=[]
        try:
            with gzip.open(raw_path,"rt") as stream:
                for line in stream:
                    try:row=json.loads(line)
                    except json.JSONDecodeError:break
                    index=len(recovered)
                    if index>=len(ids) or row.get("trial_id")!=ids[index] or row.get("seeds")!=seed_rows[index]:break
                    recovered.append(row)
        except (OSError,EOFError):pass
        if recovered:
            target=out/"recovered_trials.jsonl.gz";temp=target.with_name(target.name+".writing")
            with gzip.open(temp,"wt",compresslevel=3) as stream:
                for row in recovered:stream.write(json.dumps(row,separators=(",",":"),allow_nan=False)+"\n")
            with temp.open("rb") as stream:os.fsync(stream.fileno())
            os.replace(temp,target);raw_path=target;done=[row["trial_id"] for row in recovered]
            aggregates={};cost_sums={}
            metrics_name="recovered_metrics.jsonl.gz";metric_target=out/metrics_name;metric_temp=metric_target.with_name(metric_target.name+".writing")
            with gzip.open(metric_temp,"wt",compresslevel=3) as stream:
                for row in recovered:
                    scalar={k:row[k] for k in ("trial_id","trial","seeds","fixture_W_hash","fixture_x_hash","counters","policy_costs","fault_stream_hashes","host_kernel_seconds")}
                    scalar["policies"]={}
                    for label,output in row["outputs"].items():
                        q=quality(output,row["gold"]);scalar["policies"][label]=q;aggregate=aggregates.setdefault(label,Counter())
                        aggregate.update(attempts=1,returned=1,success1=int(q["quality1"]),success2=int(q["quality2"]),success3=int(q["quality3"]),exact=int(q["exact"]))
                        cost_sums.setdefault(label,Counter()).update(row["policy_costs"][label])
                    stream.write(json.dumps(scalar,separators=(",",":"),allow_nan=False)+"\n")
            with metric_temp.open("rb") as stream:os.fsync(stream.fileno())
            os.replace(metric_temp,metric_target)
    sync_directory(out)
    result=dict(status="DONE" if valid_eof else "PARTIAL",job_id=config["job_id"],producer_id=config.get("producer_id",config["job_id"]),
        chunk_id=config.get("chunk_id",config["job_id"]),profile=profile,stage=config.get("stage","validation"),seed_namespace=config["seed_namespace"],
        planned_attempts=len(ids),completed_attempts=len(done),trial_ids=ids,completed_trial_ids=done,missing_trial_ids=[i for i in ids if i not in done],
        trial_file=raw_path.name,metrics_file=metrics_name,
        raw_sha256=digest(raw_path) if raw_path.exists() else None,policies={k:dict(v) for k,v in aggregates.items()},
        policy_mean_costs={k:{a:b/max(1,len(done)) for a,b in value.items()} for k,value in cost_sums.items()},
        native_returncode=rc,error=failure,host_wall_seconds=time.monotonic()-started,finished_at=stamp(),CRC_EOF_verified=valid_eof,
        kernel_input_sha256=digest(out/"kernel_input.txt"),command=command,
        build={key:build[key] for key in ("binary_sha256","solver_sha256","source_signature")},width_contract=width_contract(profile),
        paired_policy_notice="Shared random draws are coupled counterfactuals, not extra independent samples")
    atomic_json(out/"result.json",result);return result


def validate_backend(build,out_dir):
    out=Path(out_dir);out.mkdir(parents=True,exist_ok=True);verify_build(build)
    sys.path.insert(0,str(CAMPAIGN));from validation import independent
    core=independent.validate_core(build["code_table"],str(Path(build["binary"]).parent),out/"core")
    attempts=independent.validate_attempts(build["code_table"],str(Path(build["binary"]).parent/"independent_probe"),out/"attempts")
    plane=independent.validate_plane(build["code_table"],str(Path(build["binary"]).parent/"independent_probe"),out/"plane")
    if any(x.get("status")!="PASS" for x in (core,attempts,plane)):raise RuntimeError("independent native gate failed")
    transport=[]
    schedules=("serial_fixed_final_width","serial_growing_prefix_width","balanced_tree_growing_level_width")
    for architecture in build["implemented_architectures"]:
        for schedule in schedules:
            for t in (1,3):
                for p in (0,1):
                    profile=dict(architecture=architecture,schedule=schedule,M=5,N=17,g=4,t=t,
                                 L=32 if architecture.startswith("mvdram") else 4,B=32 if architecture.startswith("mvdram") else 0,
                                 p=p,input_family="synthetic_fullrange",trace=True)
                    values=dict(W=2**64-1,x=2**63+17,data=2**64-13,check=2**63+31)
                    identity=f"transport-{len(transport):03d}";config=dict(job_id=identity,producer_id=identity,chunk_id=identity,
                        profile=profile,stage="validation",seed_namespace="EXP31-02-fixed-transport-controls",trial_ids=[7],seeds=[values],policies=["M0","M1","P0"])
                    folder=out/"transport"/identity;result=run_chunk(config,folder,build)
                    if result["status"]!="DONE":raise RuntimeError("production transport gate failed")
                    with gzip.open(folder/"trials.jsonl.gz","rt") as stream:row=json.loads(next(stream))
                    record={**row,"fixture":row["validation_fixture"],"trace":row["checkpoints"]}
                    expected={**profile,"reduction":schedule}
                    replay=independent.endpoint_plane_reference(record,expected) if architecture.startswith("mvdram_plane") else independent.endpoint_attempt_reference(record,expected)
                    independent.validate_trial_decoder(record,expected)
                    transport.append(dict(profile=profile,integer_seed_round_trip=True,trial_id=7,replay=replay,raw_sha256=result["raw_sha256"]))
    large_controls=[];large_gold=None;large_identity=None
    values=dict(W=20261031,x=7429,data=1001,check=2001)
    for architecture in build["implemented_architectures"]:
        profile=dict(architecture=architecture,schedule="balanced_tree_growing_level_width",M=4096,N=4096,g=8,t=1,
                     L=128 if architecture.startswith("mvdram") else 4,B=128 if architecture.startswith("mvdram") else 0,
                     p=0,input_family="synthetic_fullrange",trace=False)
        identity=f"large-p0-{len(large_controls):02d}";config=dict(job_id=identity,producer_id=identity,chunk_id=identity,
            profile=profile,stage="validation",seed_namespace="EXP31-02-fixed-4K-healthy-control",trial_ids=[0],seeds=[values],policies=["M0","M1","P0"])
        folder=out/"large_controls"/identity;result=run_chunk(config,folder,build)
        if result["status"]!="DONE":raise RuntimeError("4K p0 architectural gate failed")
        with gzip.open(folder/"trials.jsonl.gz","rt") as stream:row=json.loads(next(stream))
        if any(v!=row["gold"] for v in row["outputs"].values()):raise ValueError("4K p0 output mismatch")
        identity=(row["fixture_W_hash"],row["fixture_x_hash"],row["gold"])
        if large_identity is None:
            large_gold=independent.export_and_validate_gold(build["exporter"],4096,4096,values,row);large_identity=identity
        elif identity!=large_identity:raise ValueError("paired healthy4K fixtures/gold changed by architecture")
        large_controls.append(dict(architecture=architecture,status="PASS",raw_sha256=result["raw_sha256"],host_wall_seconds=result["host_wall_seconds"]))
    receipt=dict(status="PASS",core=core,attempts=attempts,plane=plane,transport=transport,large_controls=large_controls,
        large_independent_gold=large_gold,large_fixture_scope="one shared healthy4K W/x independently reconstructed and checked across all5 architectures; not5 independent statistical samples",
        build_source_signature=build["source_signature"],new_MC_samples=0)
    atomic_json(out/"validation_receipt.json",receipt);return receipt


def audit_run(root,build):
    verify_build(build);sys.path.insert(0,str(CAMPAIGN));from validation.audit import audit_run as audit
    return audit(root,build)
