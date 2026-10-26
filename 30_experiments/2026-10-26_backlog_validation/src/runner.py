#!/usr/bin/env python3
"""Reproducible, serial, budgeted execution of the October backlog."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shlex
import signal
import subprocess
import sys
import time
from zoneinfo import ZoneInfo
import protocol_gates
import report

BASE=Path(__file__).resolve().parent.parent
REPO=BASE.parent.parent
SRC=BASE/"src"
GUARD=BASE.parent/"2026-10-11_single_cell_mac_recovery/src/common/process_guard.py"
STAGES={
 "r3_gate":("2026-10-24_r3_format_owner","EXP-20261024-01_checked_profile_gate","Stage0",120,10),
 "r3":("2026-10-24_r3_format_owner","EXP-20261024-01_checked_profile_gate","Stage1",600,50),
 "routing_gate":("2026-10-26_erasure_routing","EXP-20261026-01_cost_directed_erasure","Stage0",120,10),
 "routing":("2026-10-26_erasure_routing","EXP-20261026-01_cost_directed_erasure","Stage1",600,50),
 "checkpoint":("2026-10-24_migration_checkpoint","EXP-20261024-02_common_word_gate","model",300,25),
 "interleave":("2026-10-26_migration_interleaving","EXP-20261026-02_qualified_footprints","model",300,25),
 "raw":("2026-10-19_raw_repair_information","EXP-20261019-01_indexed_raw_repair","StageA_and_R0",600,100),
 "authority":("2026-10-18_repair_authority","EXP-20261018-01_authority_freshness_watch","StageA",600,100),
 "pum_gate":("2026-10-22_pum_owner_cost","EXP-20261022-01_destructive_schedule","Stage0_arithmetic",120,10),
 "pq":("2026-10-13_native_word_checks","EXP-20261013-01_pq_eligibility","PartB",300,50),
}
STOPPED=False
ACTIVE=None


class ExecutionFailure(RuntimeError):
    def __init__(self,status,message):
        super().__init__(message)
        self.status=status


def stamp():
    return datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y%m%dT%H%M%S_%f%z")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n")


def bytes_in(folder):
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file() and not p.is_symlink())


def interrupt(signum,frame):
    global STOPPED
    STOPPED=True
    if ACTIVE and ACTIVE.poll() is None:
        try:
            os.killpg(ACTIVE.pid,signal.SIGTERM)
        except ProcessLookupError:
            pass


def command(argv,folder,name,deadline,cap,guard=True):
    global ACTIVE
    if STOPPED:
        raise InterruptedError("interrupted")
    actual=[sys.executable,str(GUARD),"384","--",*map(str,argv)] if guard else list(map(str,argv))
    started=time.monotonic()
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    timed=False
    env=os.environ.copy()
    for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
        env[key]="1"
    with (folder/(name+".log")).open("w") as log:
        log.write("$ "+shlex.join(actual)+"\n")
        log.flush()
        ACTIVE=subprocess.Popen(actual,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env=env)
        try:
            while ACTIVE.poll() is None:
                if STOPPED or time.monotonic()>deadline or bytes_in(folder)>cap:
                    timed=not STOPPED
                    os.killpg(ACTIVE.pid,signal.SIGTERM)
                    try:
                        ACTIVE.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(ACTIVE.pid,signal.SIGKILL)
                    break
                time.sleep(0.1)
            code=ACTIVE.wait()
        finally:
            if ACTIVE.poll() is None:
                os.killpg(ACTIVE.pid,signal.SIGKILL)
                ACTIVE.wait()
            ACTIVE=None
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    result=dict(argv=list(map(str,argv)),actual_argv=actual,returncode=code,
                elapsed_seconds=time.monotonic()-started,
                child_user_seconds=after.ru_utime-before.ru_utime,
                child_system_seconds=after.ru_stime-before.ru_stime,
                cumulative_child_maxrss_KiB=after.ru_maxrss,
                maxrss_scope="Cumulative child high-water mark including compiler; not a per-stage isolated measurement",
                status="STOPPED" if STOPPED else "PARTIAL" if timed else "DONE" if code==0 else "FAILED")
    save(folder/(name+".command.json"),result)
    if code or timed or STOPPED:
        raise ExecutionFailure(result["status"],f"{name}: {result['status']}; see {folder/(name+'.log')}")
    return result


def workers():
    path=BASE.parent/"core_config.txt"
    content=path.read_text() if path.exists() else ""
    tokens=[line.split("#",1)[0].strip() for line in content.splitlines()]
    tokens=[s for s in tokens if s]
    available=len(os.sched_getaffinity(0))
    configured=max(1,available-1)
    if tokens:
        if len(tokens)!=1 or not tokens[0].isdigit() or int(tokens[0])<1:
            raise ValueError("core_config.txt must contain one positive integer or be empty")
        configured=int(tokens[0])
    return dict(path=str(path),content=content,available_logical_cpus=available,configured=configured,
                proposal_worker_cap=1,actual_workers=min(configured,available,1))


def build(sanitized):
    compiler="g++"
    version=subprocess.check_output([compiler,"--version"],text=True).splitlines()[0]
    flags=["-std=c++17","-Wall","-Wextra","-Werror","-g"]
    flags+=["-O1","-fsanitize=undefined","-fno-sanitize-recover=all","-D_GLIBCXX_ASSERTIONS"] if sanitized else ["-O2"]
    key=hashlib.sha256(json.dumps([sha(SRC/"engine.cpp"),version,flags]).encode()).hexdigest()[:20]
    folder=BASE/"build"/key
    folder.mkdir(parents=True,exist_ok=True)
    binary=folder/"engine"
    meta=folder/"build.json"
    if not binary.exists() or not meta.exists() or json.loads(meta.read_text()).get("binary_sha256")!=sha(binary):
        print("Building "+("UBSAN" if sanitized else "release")+" engine",flush=True)
        record=command([compiler,*flags,SRC/"engine.cpp","-o",binary],folder,"build",time.monotonic()+180,256*1024**2,guard=False)
        save(meta,dict(compiler=version,flags=flags,source_sha256=sha(SRC/"engine.cpp"),binary_sha256=sha(binary),command=record))
    return binary,json.loads(meta.read_text())


def static_receipts(folder,gate):
    import ledgers
    profiles={}
    with (gate/"profile_columns.csv").open() as stream:
        for row in csv.DictReader(stream):
            profiles.setdefault((row["code"],int(row["G"])),[]).append(tuple(int(row["h"+str(a)]) for a in range(3)))
    bounds=[]
    for (code,g),h in profiles.items():
        if g not in (29,32):
            continue
        b=1<<63
        sums=[sum(abs(c[a]) for c in h[:g]) for a in range(3)]
        sb=[(x+1)*b for x in sums]
        cross=[]
        candidates=[]
        for c in h:
            p=next(a for a,v in enumerate(c) if v)
            candidates.append(b+sb[p]//abs(c[p]))
            cross += [abs(c[p])*sb[a]+abs(c[a])*sb[p] for a in range(3)]
        corrected=max(candidates)
        recheck=max(x+1 for x in sums)*corrected
        record=dict(code=code,G=g,received_signed_bits=64,weighted_L1=sums,syndrome_bounds=sb,
                    generic_cross_product_bound=max(cross),corrected_candidate_bound=corrected,
                    full_recheck_bound=recheck,required_signed_bits=max(max(cross),recheck,corrected).bit_length()+1,
                    route="constant-times-syndrome; exact nonunit divisibility; full recheck; checked signed128 builtins",
                    quadratic_shortcut="REJECTED_OVERFLOW",native_128_support="OPEN")
        assert record["required_signed_bits"]<=128
        bounds.append(record)
    save(folder/"verifier_range_receipt.json",bounds)
    # Analytical sizes are not large execution matrices. The independent
    # profile generator also records the explicitly specified other-G rule.
    import reference
    ledger=[]
    for g,code in ((g,c) for g in (4,8,16,29,30,32,64,128,256) for c in ("P","M","C")):
        h=reference.columns(code,g)
        widths=[]
        for a in range(3):
            low=sum(min(-128*c[a],127*c[a]) for c in h[:g])
            high=sum(max(-128*c[a],127*c[a]) for c in h[:g])
            width=1
            while low<-(1<<(width-1)) or high>=1<<(width-1):
                width+=1
            widths.append(width)
        for m in (64,4096,16384):
            for k in (2,4096):
                groups=(m+g-1)//g
                for common in (13,14,15,16,17,18,21,22,24,32,"mixed_min"):
                    chosen=widths if common=="mixed_min" else [common]*3
                    eligible=all(a<=b for a,b in zip(widths,chosen))
                    ledger.append(dict(code=code,G=g,M=m,K=k,groups=groups,allocation=str(common),encoding_eligible=eligible,
                        minimum_bits=";".join(map(str,widths)),ideal_R_bytes=(groups*k*sum(chosen)+7)//8,
                        byte_R_bytes=groups*k*sum((x+7)//8 for x in chosen),
                        word16_32_R_bytes=groups*k*sum(2 if x<=16 else 4 for x in chosen),
                        coefficient_products=(m+3*groups)*k,
                        encode_CW_scalar_terms=3*m*k,pre_syndrome_weighted_terms=3*m,
                        full_postcheck_weighted_terms=3*m,minimum_complete_owners_under_q1=g+3,
                        limb8_terms_conditional=(m+groups*sum((x+7)//8 for x in chosen))*k,
                        native_limb_route="OPEN_NOT_EXECUTED",
                        selected_profile_rank_checked=g in (8,29,32),
                        native_cycles="UNKNOWN",native_area="UNKNOWN",native_energy="UNKNOWN"))
    with (folder/"physical_packing_and_weighted_work.csv").open("w",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=list(ledger[0]))
        w.writeheader()
        w.writerows(ledger)
    graph=[]
    for layout,full,nowners in (("R29",29,32),("A32",32,35),("Pool32",32,40)):
        for group,start in enumerate(range(0,65,full)):
            g=min(full,65-start)
            owners=list(range(g))+[32+(3*group+a)%8 if layout=="Pool32" else full+a for a in range(3)]
            assert len(owners)==len(set(owners))
            nodes=[]
            for coordinate,owner in enumerate(owners):
                nodes.append(dict(coordinate=coordinate,owner=owner,source="W8" if coordinate<g else "BYTE_SIGN_EXTENDED_R",
                    source_row=start+coordinate if coordinate<g else coordinate-g,
                    source_version="frozen_original_v0",operations=["RESET",*[f"LOAD_PRODUCT_UPDATE_k{k}" for k in range(4)],"RETURN_RAW64"],
                    reconstruction="whole scalar coefficient operation MODEL; native limb/carry path OPEN",
                    retention="protected raw result until complete group decode",merge="protected checked128"))
            graph.append(dict(layout=layout,group=group,G_actual=g,parent_G=full,all_physical_owners=list(range(nowners)),
                              nodes=nodes,complete_q_per_owner={str(o):int(o in owners) for o in range(nowners)},
                              final_publication="protected independent buffer",native_status="OPEN"))
    save(folder/"full_operation_capture_limb_graph.json",graph)
    ledgers.write(folder,profiles)
    # Serialize once per fixture/profile/map, never copy the source code/binary.
    blobs=[]
    for code in ("P","M","C"):
        for layout,full in (("R29",29),("A32",32),("Pool32",32)):
            h=profiles[code,full]
            widths=[]
            for a in range(3):
                lo=sum(min(-128*c[a],127*c[a]) for c in h[:full])
                hi=sum(max(-128*c[a],127*c[a]) for c in h[:full])
                width=1
                while lo<-(1<<(width-1)) or hi>=1<<(width-1):
                    width+=1
                widths.append((width+7)//8)
            for fixture_name in ("Z","D","X"):
                w,x=reference.fixture(fixture_name,65)
                raw=bytearray(value%256 for row in w for value in row)
                for start in range(0,65,full):
                    g=min(full,65-start)
                    for a in range(3):
                        for k in range(4):
                            value=sum(h[i][a]*w[start+i][k] for i in range(g))
                            raw+=value.to_bytes(widths[a],"little",signed=True)
                blobs.append(dict(code=code,layout=layout,fixture=fixture_name,W=w,x=x,check_byte_widths=widths,
                                  serialized_source_hex=raw.hex(),serialized_source_sha256=hashlib.sha256(raw).hexdigest()))
    save(folder/"input_blobs.json",blobs)
    (folder/"native_interface_unknowns.md").write_text(
        "# Native readiness\n\nThe executed software models use frozen W8/X8 and byte-sign-extended exact R, whole-coordinate signed64 arithmetic, protected checked128 verification, raw references, correction buffers and final release.\n\n"
        "| Interface | Status |\n|---|---|\n| Whole-coordinate MAC/byte source interpreter | MODEL |\n| Constant-times-syndrome checked128 verifier | IMPLEMENTED SOFTWARE MODEL |\n| Native bank/register/OR/command mapping and limbs | OPEN |\n| Native routing, spare delivery and added checker lanes | OPEN |\n| Independently qualified physical diagnosis/current-map certificate | OPEN; routing uses GIVEN_MODEL_INPUT |\n| Accepted source, encoder/association, destination correction and retained-source route | MODEL protected boundaries; native OPEN |\n| FP8 arithmetic/one-T calibration/task quality | USER-DEFERRED; NOT EXECUTED |\n| Device/RTL/area/native cycles/energy | NOT EXECUTED / UNKNOWN |\n\n"
        "No command was sent to a PIM device or native simulator. A software graph does not establish native containment or hardware benefit.\n")


def run_stage(name,binary,build_meta,run_stamp,batch,mode,gate_folder=None):
    campaign,eid,slice_name,seconds,mib=STAGES[name]
    root=BASE.parent/campaign/"runs"/eid/(mode+"_"+run_stamp)
    folder=root/slice_name
    folder.mkdir(parents=True,exist_ok=False)
    manifest_path=root/"manifest.json"
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else dict(
        status="RUNNING",exp_id=eid,source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),
        source_hashes={str(p.relative_to(REPO)):sha(p) for p in sorted(SRC.glob("*.py"))+sorted(SRC.glob("*.cpp"))},
        shared_guard_hash={str(GUARD.relative_to(REPO)):sha(GUARD)},
        required_input_hashes={str(p.relative_to(REPO)):sha(p) for p in
            [REPO/"RESEARCH_CONTEXT.md",REPO/"AGENT_WORKFLOW.md",REPO/"10_workspace/CURRENT.md",REPO/"30_experiments/QUEUE.md"]},
        git_status=subprocess.check_output(["git","status","--porcelain=v1"],cwd=REPO,text=True),
        environment=dict(python=sys.version,platform=platform.platform(),timezone="Asia/Seoul"),
        planned_stages=[n for n in batch["planned_stages"] if STAGES[n][:2]==(campaign,eid)],
        worker_settings=workers(),build=build_meta,stages=[],execution_authorization="User requested accumulated experiments to be constructed, executed and results saved on 2026-10-26.",
        model_boundary="Software MODEL only; native OPEN and deferred FP/T excluded")
    save(manifest_path,manifest)
    save(folder/"config.json",dict(command=name,stage=slice_name,
        finite_matrix="Exactly the declared engine/authority/Boolean loops; see source, engine_metrics.json and independent_validator_receipts.json",
        M=65 if name in ("r3","routing") else None,
        K=4 if name in ("r3","routing","interleave") else 32 if name=="authority" else 1 if name=="raw" else None,
        codes=["P","M","C"] if name in ("r3","r3_gate","routing","routing_gate") else None,
        arithmetic={"raw":"static W8/P16/Q16|24 raw byte audits; no GEMV",
                    "authority":"faulted signed64 P/Q audit; protected independent parity; no GEMV",
                    "pq":"GF256 polynomial0x11d, opaque UINT32 little-endian common-word decoding",
                    "checkpoint":"GF256 Cauchy r3 across 4/8-byte words; numerical N only for exact I",
                    "pum_gate":"destructive MAJ/COPY/NOT Boolean scalar dot; arbitrary-precision arithmetic check; no selected checksum code",
                    "interleave":"signed32 destination slots; exact integer r3; MACs healthy"}
                    .get(name,"raw signed64 wrapping MAC; checked signed128 generic verifier; independent Python BigInt"),
        r=None if name=="pum_gate" else 2 if name in ("raw","pq","authority") else 3,threshold=0,
        scope="Integer/byte MODEL, no FP codec/T calibration or physical/native experiment",
        routing_clean_controls="36 nonspare controls on R29; 9 SPARE controls on Pool32; one per code/fixture/policy, retired ID0",
        raw_method_boundaries="N parity+numeric locator without indexed-reference authority; BE full index; BL parity then fresh index; all active repairs use full-word RMW/readback, fresh local column verification, fresh final audit",
        fixture_contract=(dict(G=[4,8,16,32,64,128,256],fixtures=["Z","H","D","U19","U20"],
                              seeds=dict(U19=20261019,U20=20261020)) if name=="raw" else
                          dict(G=[16,64,256],fixtures=["H","D","U18","U19"],
                              seeds=dict(U18=20261018,U19=20261019)) if name=="authority" else
                          dict(G=4,fixtures="Four fixed raw32 vectors serialized in the engine/reference",seeds=None) if name=="pq" else
                          dict(B=[8,16,32],word_bytes=[4,8],object_words=32,fixtures=["I","O"],seeds=None) if name=="checkpoint" else
                          dict(G=8,D=[2,4,8],fixtures=["Z","D","X"],seeds=None) if name=="interleave" else
                          dict(source_bits=[8,16,24],x_range=[-8,7],K=2,seeds=None) if name=="pum_gate" else
                          dict(G=[8,29,32] if name=="r3_gate" else [29,32],fixtures=["Z","D","X"],seeds=None)),
        seed_contract=("SplitMix64(seed XOR(G<<32) XOR1); fixed per-fixture seeds above" if name in ("raw","authority") else "No RNG; finite deterministic fixtures")))
    stage=dict(name=name,slice=slice_name,status="RUNNING",timeout_seconds=seconds,output_limit_MiB=mib,
               started_at=datetime.now(ZoneInfo("Asia/Seoul")).isoformat(),address_space_limit_MiB=384)
    started=time.monotonic()
    print(f"[{name}] running {folder}",flush=True)
    try:
        argv=([sys.executable,SRC/"authority.py",folder] if name=="authority" else
              [sys.executable,SRC/"boolean_gate.py",folder] if name=="pum_gate" else [binary,name,folder])
        stage["engine"]=command(argv,folder,"engine",started+seconds,mib*1024**2)
        stage["validator"]=command([sys.executable,SRC/"validate.py",name,folder],folder,"validator",started+seconds,mib*1024**2)
        receipt=json.loads((folder/"independent_validator_receipts.json").read_text())
        assert receipt["status"]=="PASS"
        stage["checked_cases"]=receipt["checked_cases"]
        if name=="r3_gate":
            static_receipts(folder,folder)
            supplement=folder/"supplemental"
            supplement.mkdir()
            stage["source_control_records"]=len(protocol_gates.source_controls(supplement,folder))
            stage["legacy_shared_gate_receipts"]=protocol_gates.shared_gates(supplement)
            stage["r3_negative_witnesses"]=protocol_gates.r3_negative_gates(supplement,folder)
            stage["supplemental_validator"]=command([sys.executable,SRC/"supplement_check.py",supplement],folder,"supplemental_validator",
                                                   started+seconds,mib*1024**2)
            stage["supplemental_path"]=str(supplement)
        elif name=="routing_gate":
            static_receipts(folder,gate_folder)
        if name in ("r3_gate","routing_gate"):
            stage["metadata_validator"]=command([sys.executable,SRC/"metadata_check.py",folder],folder,"metadata_validator",
                                               started+seconds,mib*1024**2)
        stage["status"]="DONE"
        (folder/"analysis.md").write_text(
            f"# {name} — software execution\n\nStatus: DONE. Independently checked cases: {stage['checked_cases']}.\n\n"
            "See the CSV/JSON receipts and the batch RESULT_ANALYSIS.md for interpretation. "
            "Unsafe/boundary controls are separate from supported cases. Models use protected source/reference/checker/correction/publication boundaries; native feasibility remains OPEN. "
            "Routing takes a GIVEN mathematical diagnosis, not a measured physical diagnosis. Paired policies/layouts are not independent error-rate samples.\n")
        stage["retained_bytes"]=bytes_in(folder)
        if stage["retained_bytes"]>mib*1024**2 or time.monotonic()>started+seconds:
            raise TimeoutError("stage output or elapsed-time cap exceeded")
    except Exception as error:
        stage.update(status="STOPPED" if STOPPED else getattr(error,"status","PARTIAL" if isinstance(error,TimeoutError) else "FAILED"),error=repr(error))
        raise
    finally:
        stage.update(elapsed_seconds=time.monotonic()-started,finished_at=datetime.now(ZoneInfo("Asia/Seoul")).isoformat())
        manifest["stages"].append(stage)
        finished={s["name"] for s in manifest["stages"] if s["status"]=="DONE"}
        manifest["status"]=("DONE" if finished==set(manifest["planned_stages"]) else
                              "RUNNING" if stage["status"]=="DONE" else stage["status"])
        save(manifest_path,manifest)
        batch["stages"].append(dict(stage,manifest=str(manifest_path.relative_to(REPO)),directory=str(folder.relative_to(REPO))))
        save(BASE/"runs"/run_stamp/"manifest.json",batch)
    print(f"[{name}] DONE ({stage['elapsed_seconds']:.2f}s), independently checked {stage['checked_cases']} cases",flush=True)
    return folder


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile",nargs="?",choices=["gate","full","validate"],default="full")
    p.add_argument("--only",choices=list(STAGES),help="Run a single stage; r3/routing still run their mandatory gate first")
    args=p.parse_args()
    workers()
    signal.signal(signal.SIGINT,interrupt)
    signal.signal(signal.SIGTERM,interrupt)
    run_stamp=stamp()
    folder=BASE/"runs"/run_stamp
    folder.mkdir(parents=True)
    names=(["r3_gate","r3"] if args.only=="r3" else
           ["r3_gate","routing_gate","routing"] if args.only=="routing" else
           ["r3_gate","routing_gate"] if args.only=="routing_gate" else [args.only]) if args.only else (
           ["r3_gate","routing_gate","pq"] if args.profile in ("gate","validate") else list(STAGES))
    batch=dict(status="RUNNING",profile=args.profile,stages=[],planned_stages=names,run_stamp=run_stamp,
               selected_scope="Latest r3 and common validation; old r2-exclusive large matrices excluded by user on 2026-10-26")
    save(folder/"manifest.json",batch)
    try:
        binary,meta=build(args.profile=="validate")
        gate_folder=None
        for name in names:
            stage=run_stage(name,binary,meta,run_stamp,batch,args.profile,gate_folder)
            if name=="r3_gate":
                gate_folder=stage
        batch["status"]="DONE"
        report.create(batch,REPO,folder)
        (folder/"analysis.md").write_text("# Backlog execution\n\nAll listed software stages completed and independently validated. Native interfaces remain OPEN; legacy coverage and missing full-matrix work are documented in the campaign README.\n\n"+
            "\n".join(f"- {r['name']}: DONE; {r['checked_cases']} checked cases; {r['elapsed_seconds']:.3f}s; [{r['manifest']}]({os.path.relpath(REPO/r['manifest'],folder)})" for r in batch["stages"])+"\n")
    except Exception as error:
        batch.update(status="STOPPED" if STOPPED else getattr(error,"status","PARTIAL" if isinstance(error,TimeoutError) else "FAILED"),error=repr(error))
        print("Stopped: "+str(error),file=sys.stderr)
        return 1
    finally:
        save(folder/"manifest.json",batch)
    print("Batch DONE: "+str(folder),flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
