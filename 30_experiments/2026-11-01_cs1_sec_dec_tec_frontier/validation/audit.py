"""Saved-run audit: exact vectors/CI, all trace envelopes, bounded full states.

All saved Monte Carlo root/level vectors are checked. Full node-state
reconstruction covers one predeclared first benchmark for each SEC/DEC/TEC
strength under CS-1. No legacy Stage0 replay is launched by this campaign.
Other MC node payloads receive streaming identity/schema/service-count/CRC/SHA
checks; no claim is made of independently reconstructing every MC node.
No producer fault draw or new Monte Carlo trial is launched by this audit.
"""
from collections import Counter,defaultdict
from datetime import datetime
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import concurrent.futures
import gzip
import hashlib
import importlib.util
import json
import math
import multiprocessing
import os
import signal
import subprocess
import sys
import tempfile
import time
import threading

from .reference import ref,interval_syndrome_bounds,code_variant
from .independent import records,event_records,check_trial,canonical,geometry
from .codec import FixtureOracle,reconstruct_nodes

HERE=Path(__file__).resolve().parent;CAMPAIGN=HERE.parent;REPO=CAMPAIGN.parents[1]
OLD=CAMPAIGN.parent/"2026-10-31_architecture_sec_tec_frontier"
OLD_AUDIT_SHA="0cb32f7f734c9aff00a8b120c86cd5eafad34e6936d69d68069dc6400f3b3440"
_STAT=None


def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()


def load(path):return json.loads(Path(path).read_text())


def stats():
    global _STAT
    source=OLD/"validation/audit.py";assert sha(source)==OLD_AUDIT_SHA
    if _STAT is None:
        saved=sys.path[:]
        try:
            spec=importlib.util.spec_from_file_location("f3103_pinned_statistical_audit",source)
            _STAT=importlib.util.module_from_spec(spec);spec.loader.exec_module(_STAT)
        finally:sys.path[:]=saved
    return _STAT


def _parts(values):
    import numpy as np
    x=np.asarray(values)
    assert x.dtype.kind in "iu" and len(x)<=4096
    assert not x.size or int(x.min())>-(1<<31) and int(x.max())<(1<<31)
    x=x.astype(np.int64,copy=False);hi=x>>16;lo=x-(hi<<16)
    return x,hi,lo


def _dot(a,b):
    """Exact Python-int dot via16-bit limbs; each NumPy partial sum fits64 bits.

    At most4096 coordinates and |coordinate|<2^31 bound the largest limb sum
    below2^45. Final shifts/adds use Python arbitrary precision, never INT64.
    """
    import numpy as np
    _,ah,al=a;_,bh,bl=b
    return (int(np.dot(ah,bh))<<32)+((int(np.dot(ah,bl))+int(np.dot(al,bh)))<<16)+int(np.dot(al,bl))


@lru_cache(None)
def _base_counts(M,N,parent,t,L):
    primitive={label:Counter() for label in ("M0","M1","P0")};capture={label:Counter() for label in primitive}
    levels=Counter(node["terms"] for node in geometry(N,L,0).values())
    for first in range(0,M,parent):
        actual=min(parent,M-first);bits=ref().role_widths(actual,t,parent)
        for role,b in enumerate(bits):
            values=ref().wx_field_counts(b,N,"balanced_tree_growing_level_width")
            for label in (("M0","M1","P0") if role<actual else ("M1","P0")):primitive[label].update(values)
        root_width=16+(N-1).bit_length();capture["M0"].update(capture_bits=actual*root_width,capture_field_bytes=actual*((root_width+7)//8))
        for terms,nodes in levels.items():
            widths=[b+8+(terms-1).bit_length() for b in bits]
            for label in ("M1","P0"):capture[label].update(capture_bits=nodes*sum(widths),capture_field_bytes=nodes*sum((b+7)//8 for b in widths),normal_verification_terms=nodes*actual*2*t)
    return primitive,capture


def check_vectors(row,profile):
    import numpy as np
    M,N,g,L,t=(profile[k] for k in ("M","N","g","L","t"));gold=_parts(row["gold"])
    assert len(gold[0])==M;assert all(type(v) is int for v in row["gold"])
    Q=_dot(gold,gold);metrics={};checks=0
    assert row["outputs"]["M0"]==row["outputs"]["M1"]
    primitives,captures=_base_counts(M,N,g,t,L)
    for policy,output in row["outputs"].items():
        assert len(output)==M and all(type(v) is int for v in output)
        assert all(-(1<<(15+(N-1).bit_length()))<=v<(1<<(15+(N-1).bit_length())) for v in output)
        error=_parts(_parts(output)[0]-gold[0]);E=_dot(error,error)
        metrics[policy]=dict(squared_error=E,squared_norm=Q,exact=E==0,
            success1=10000*E<=Q,success2=2500*E<=Q,success3=10000*E<=9*Q)
        for name,value in (primitives[policy]+captures[policy]).items():
            extra=row["policy_costs"][policy].get("feedback_bits",0) if policy=="P0" and name in ("COPY","INIT") else 0
            assert row["policy_costs"][policy][name]==value+extra,(policy,name,value+extra,row["policy_costs"][policy][name])
        if policy=="M0":continue
        a=row["attribution"][policy];levels={v["level"]:v for v in a["levels"]}
        counts=Counter(n["level"] for n in geometry(N,L,0).values());groups=(M+g-1)//g
        assert set(levels)==set(counts);assert row["checked_nodes"]==sum(counts.values())*groups
        vectors={};sum_xi=np.zeros(M,dtype=np.int64)
        for level,item in levels.items():
            assert item["counts"]["normal_checks"]==counts[level]*groups
            xi=_parts(item["signed_DATA_contribution"]);eta=_parts(item["signed_local_eta_DATA"]);patch=_parts(item["signed_repair_patch_DATA"])
            assert len(xi[0])==len(eta[0])==len(patch[0])==M
            assert np.array_equal(xi[0],eta[0]+patch[0]);sum_xi+=xi[0]
            assert item["xi_squared_norm"]==_dot(xi,xi)
            assert item["local_eta_squared_norm"]==_dot(eta,eta)
            assert item["repair_patch_squared_norm"]==_dot(patch,patch)
            assert item["eta_patch_signed_cross_energy"]==2*_dot(eta,patch)
            vectors[level]=xi;checks+=1
        assert np.array_equal(sum_xi,error[0]) and list(map(int,error[0]))==a["signed_root_DATA_residual"]
        expected_cross=set(combinations(sorted(levels),2));observed=set();energy=sum(v["xi_squared_norm"] for v in levels.values())
        for cross in a["cross_terms"]:
            key=(cross["left_level"],cross["right_level"]);assert key in expected_cross and key not in observed;observed.add(key)
            assert cross["signed_cross_energy"]==2*_dot(vectors[key[0]],vectors[key[1]])
            energy+=cross["signed_cross_energy"]
        assert observed==expected_cross and energy==a["root_squared_error"]==E
        assert a["telescoping_verified"] is True and a["energy_reconciliation_verified"] is True
    return metrics,checks


def _scalar(value):
    if isinstance(value,dict):return {k:_scalar(v) for k,v in value.items() if not (k.startswith("signed_") and isinstance(v,list))}
    if isinstance(value,list):return [_scalar(v) for v in value]
    return value


@lru_cache(None)
def _code_bounds(parent,t,actual,terms):
    bits=ref().role_widths(actual,t,parent);widths=[b+8+(terms-1).bit_length() for b in bits]
    return widths,interval_syndrome_bounds(actual,t,widths,parent)


@lru_cache(None)
def _support_steps(n,t):
    return {support:i+1 for i,support in enumerate(s for k in range(1,t+1) for s in combinations(range(n),k))}


def _scan_events_python(task):
    path=Path(task["path"]);cfg=task["config"];p=cfg["profile"];ids=cfg["trial_ids"]
    observed=Counter();per_level=defaultdict(Counter);F=Counter();steps=Counter();changed=Counter();commits=Counter();feedback=Counter()
    envelopes={};count=0
    for record in event_records(path,cfg,Path(task["config_path"]),None,envelopes,allow_partial=task["partial"]):
        assert record["record_type"]=="state_delta_event","main plans must declare the validated compact codec"
        v=record["v"];assert len(v)==10 and all(type(x) is int for x in v)
        trial,policy,first,start,terms,level,state,work,flags,faults=v
        assert policy in (0,1) and first%p["g"]==0 and 0<=first<p["M"] and flags&~15==0
        actual=min(p["g"],p["M"]-first);roles=actual+2*p["t"]
        assert 0<=start<p["N"] and 1<=terms<=p["N"]-start and min(work,faults)>=0
        if p["N"]%p["L"]==0 and not ((p["N"]//p["L"])&(p["N"]//p["L"]-1)):
            assert terms==p["L"]*(1<<level) and start%terms==0
        else:
            node=geometry(p["N"],p["L"],first)[f"g{first}:n{start}:{terms}"];assert node["level"]==level
        for key in ("eta","patch"):
            pairs=record[key];assert all(len(a)==2 and type(a[0]) is int and type(a[1]) is int and 0<=a[0]<roles and a[1]!=0 for a in pairs)
            assert [a[0] for a in pairs]==sorted(set(a[0] for a in pairs))
        widths,bounds=_code_bounds(p["g"],p["t"],actual,terms);s=record["syndrome"]
        assert len(s)==2*p["t"] and all(type(x) is int and bound["low"]<=x<=bound["high"] for x,bound in zip(s,bounds))
        alarm=bool(flags&4);full=bool(flags&1);overflow=bool(flags&2)
        assert alarm==any(s) and bool(flags&8)==(not alarm)
        assert alarm or record["eta"] or faults,"unnecessary compact PASS does not match declared codec"
        if policy==0:assert state==-1 and work==0 and not record["patch"] and not full and not overflow
        elif state==0:assert not alarm and not record["patch"] and not full and not overflow and work==0
        elif state==2:
            assert alarm and not record["patch"] and not full and not overflow
            assert work==(roles if p["t"]==1 else sum(math.comb(roles,k) for k in range(1,p["t"]+1)))
        else:
            assert state==1 and alarm and 1<=len(record["patch"])<=p["t"] and full!=overflow
            support=tuple(a[0] for a in record["patch"]);assert work==_support_steps(roles,p["t"])[support]
        key=(trial,("M1","P0")[policy]);lev=(*key,level)
        observed[key]+=1;F[key]+=faults;steps[key]+=work;changed[key]+=len(record["patch"])
        per_level[lev].update(alarms=int(alarm),decoder_CORRECTED=int(state==1),decoder_DUE=int(state==2),full_tuple_commits=int(full))
        commits[key]+=int(full);feedback[key]+=sum(widths)*full;count+=1
    assert envelopes["header"]["build_source_signature"]==task["source_signature"]
    assert envelopes["header"]["kernel_input_sha256"]==task["kernel_input_sha256"]
    complete=set(task["complete_ids"])
    for trial in complete:
        expected=task["expected"][str(trial)]
        assert sum(observed[trial,p] for p in ("M1","P0"))==expected["events"]
        for policy,data in expected["policies"].items():
            key=(trial,policy);assert F[key]==data["faults"]
            if policy=="P0":
                assert steps[key]==data["solver_steps"] and changed[key]==data["changed_fields"] and commits[key]==data["full_commits"]
                assert feedback[key]==data["feedback_bits"]
            for level,counts in data["levels"].items():
                actual_counts=per_level[trial,policy,int(level)]
                for field in ("alarms","decoder_CORRECTED","decoder_DUE","full_tuple_commits"):assert actual_counts[field]==counts.get(field,0)
    return dict(status="PASS",path=str(path),events=count,complete_ids=sorted(complete),footer_verified=envelopes["footer_verified"],
                scope="all compact identities/flags/support-work/counts/CRC; full states independently reconstructed only for separately named samples")


def prepare_trace_scan(build_dir):
    """One CPU cached independent envelope scanner; no producer is executed."""
    source=HERE/"trace_scan.cpp";binary=Path(build_dir)/"independent_trace_scan";marker=binary.with_suffix(".sha256")
    digest=sha(source)
    try:cached=load(marker)
    except (OSError,ValueError):cached={}
    if not binary.exists() or cached.get("source_sha256")!=digest or cached.get("binary_sha256")!=sha(binary):
        subprocess.run(["g++","-std=c++17","-O3","-Wall","-Wextra",str(source),"-lz","-o",str(binary)],check=True,timeout=90,capture_output=True)
        marker.write_text(json.dumps(dict(source_sha256=digest,binary_sha256=sha(binary)))+"\n")
    return dict(binary=str(binary.resolve()),source_sha256=digest,binary_sha256=sha(binary))


def _trace_metadata(p,ids,partial):
    nodes=geometry(p["N"],p["L"],0)
    lines=[" ".join(map(str,[p[k] for k in ("M","N","g","L","t")]+[int(partial),len(ids)]))," ".join(map(str,ids)),str(len(nodes))]
    for node in nodes.values():lines.append(f'{node["start"]} {node["terms"]} {node["level"]}')
    cases=[(actual,terms) for actual in sorted({min(p["g"],p["M"]-first) for first in range(0,p["M"],p["g"])}) for terms in sorted({node["terms"] for node in nodes.values()})]
    lines.append(str(len(cases)))
    for actual,terms in cases:
        widths,bounds=_code_bounds(p["g"],p["t"],actual,terms)
        lines.append(" ".join(map(str,[actual,terms,sum(widths)]+[v for b in bounds for v in (b["low"],b["high"])])))
    return "\n".join(lines)+"\n"


def _scan_events(task):
    """Validate every envelope with the separately compiled typed zlib scanner."""
    cfg=task["config"];p=cfg["profile"];ids=cfg["trial_ids"]
    completed=subprocess.run([task["scanner"]["binary"],task["path"]],input=_trace_metadata(p,ids,task["partial"]),text=True,capture_output=True,timeout=120)
    assert completed.returncode==0,completed.stderr
    scan=json.loads(completed.stdout);header=scan["header"];footer=scan["footer"]
    assert header["record_type"]=="trace_header" and header["trial_ids"]==ids
    assert header["config_sha256"]==sha(task["config_path"]) and header["build_source_signature"]==task["source_signature"]
    assert header["kernel_input_sha256"]==task["kernel_input_sha256"] and header["codec"]=="state_delta_v1"
    assert header["graph_version"]==p["graph_version"]
    assert header["code_hash"]==hashlib.sha256(canonical(ref().coefficients(p["g"],p["t"])).encode()).hexdigest()
    assert header["code_variant"]==code_variant(p["g"],p["t"])
    assert header["events_enabled"]==cfg.get("events_enabled",p.get("events_enabled",True))
    assert header["compact_flags"]==dict(alarm=4,diagnostic_PASS=8,full_commit=1,unmaterializable=2)
    boundary=scan["boundaries"]
    assert [b["trial_id"] for b in boundary]==ids[:len(boundary)]
    assert all(b["record_type"]=="trial_boundary" and b["all_native_events_precede_this_boundary"] is True for b in boundary)
    if footer is not None:
        assert footer["record_type"]=="trace_footer" and footer["completed_trial_ids"]==ids and footer["event_records"]==scan["events"] and footer["status"]=="DONE"
        assert len(boundary)==len(ids) and not scan["unfinished"]
    else:assert task["partial"]
    sums={(s["trial"],("M1","P0")[s["policy"]]):s for s in scan["sums"]}
    empty=dict(records=0,faults=0,steps=0,changed=0,commits=0,feedback=0,levels=[])
    complete=set(task["complete_ids"]);assert complete<=set(b["trial_id"] for b in boundary)
    for trial in complete:
        expected=task["expected"][str(trial)]
        assert sum(sums.get((trial,p),empty)["records"] for p in ("M1","P0"))==expected["events"]
        for policy,data in expected["policies"].items():
            s=sums.get((trial,policy),empty);assert s["faults"]==data["faults"]
            if policy=="P0":assert (s["steps"],s["changed"],s["commits"],s["feedback"])==(data["solver_steps"],data["changed_fields"],data["full_commits"],data["feedback_bits"])
            levels={v[0]:dict(zip(("alarms","decoder_CORRECTED","decoder_DUE","full_tuple_commits"),v[1:])) for v in s["levels"]}
            for level,counts in data["levels"].items():
                for field in ("alarms","decoder_CORRECTED","decoder_DUE","full_tuple_commits"):assert levels.get(int(level),{}).get(field,0)==counts.get(field,0)
    return dict(status="PASS",path=task["path"],events=scan["events"],complete_ids=sorted(complete),footer_verified=footer is not None,
                scope="all compact identities/flags/support-work/counts/CRC through independent typed native scanner; full states separately named")


def scan_control(folder,build,scanner):
    folder=Path(folder);cfg=load(folder/"config.json");result=load(folder/"result.json");expected={}
    for row in records(folder/result["trial_file"]):
        expected[str(row["trial_id"])]=dict(events=row["sparse_event_count"],policies={})
        for policy in ("M1","P0"):
            c=row["counters"][policy]
            expected[str(row["trial_id"])]["policies"][policy]=dict(faults=c["faults"],solver_steps=c.get("solver_steps",0),changed_fields=c.get("changed_fields",0),
                full_commits=c.get("full_tuple_feedbacks",0),feedback_bits=row["policy_costs"][policy].get("feedback_bits",0),levels={str(v["level"]):v["counts"] for v in row["attribution"][policy]["levels"]})
    task=dict(path=str(folder/result["events_file"]),config=cfg,config_path=str(folder/"config.json"),partial=False,source_signature=build["source_signature"],
        kernel_input_sha256=result["kernel_input_sha256"],complete_ids=result["complete_event_trial_ids"],expected=expected,scanner=scanner)
    slow=_scan_events_python(task);fast=_scan_events(task)
    for key in ("status","events","complete_ids","footer_verified"):assert slow[key]==fast[key]
    return task,dict(status="PASS",events=fast["events"],independent_Python_native_agreement=True)


def scanner_negative_controls(task):
    rows=list(records(task["path"]));event=next(i for i,r in enumerate(rows) if r["record_type"]=="state_delta_event")
    bad=[]
    import copy
    changed=copy.deepcopy(rows);changed[event]["v"][8]^=4;bad.append(changed)
    changed=copy.deepcopy(rows);changed.insert(event+1,changed[event]);bad.append(changed)
    changed=copy.deepcopy(rows);changed[event]["eta"]=[[0,0]];bad.append(changed)
    changed=copy.deepcopy(rows);changed[event]["syndrome"][0]=1<<62;bad.append(changed)
    changed=copy.deepcopy(rows);changed[event]["v"][7]+=1;bad.append(changed)
    changed=copy.deepcopy(rows);changed.pop();bad.append(changed)
    for key,value in [('code_hash','0'*64),('code_variant','wrong'),('graph_version','wrong'),('config_sha256','0'*64),('kernel_input_sha256','0'*64)]:
        changed=copy.deepcopy(rows);changed[0][key]=value;bad.append(changed)
    changed=copy.deepcopy(rows);next(r for r in changed if r['record_type']=='trial_boundary')['all_native_events_precede_this_boundary']=False;bad.append(changed)
    changed=copy.deepcopy(rows);changed[-1]['status']='FAILED';bad.append(changed)
    with tempfile.TemporaryDirectory(prefix="exp1101-independent-trace-negatives-") as tmp:
        for i,rows in enumerate(bad):
            path=Path(tmp)/f"bad{i}.gz"
            with gzip.open(path,"wt") as out:
                for row in rows:out.write(json.dumps(row,separators=(",",":"))+"\n")
            try:_scan_events(task|dict(path=str(path)))
            except (AssertionError,ValueError):pass
            else:raise AssertionError("scanner accepted a corrupt real-trace control")
        raw=Path(task["path"]).read_bytes();path=Path(tmp)/"bad_crc.gz";path.write_bytes(raw[:-4]+bytes([raw[-4]^1])+raw[-3:])
        try:_scan_events(task|dict(path=str(path)))
        except (AssertionError,ValueError):pass
        else:raise AssertionError("scanner accepted bad gzip CRC/size")
    return dict(status="PASS",negative_controls=len(bad)+1,scope="actual trace corruptions: alarm/duplicate/sparse zero/syndrome/work/footer/CRC")


def _kernel_input(folder,cfg,result):
    path=folder/"kernel_input.txt"
    if not path.exists():assert result["status"]!="DONE";return
    lines=path.read_text().splitlines();h=lines[0].split();p=cfg["profile"]
    assert len(h)==18 and h[0]==p["architecture"] and h[1]==p["schedule"]
    assert list(map(int,h[2:8]))==[p["M"],p["N"],p["g"],p["t"],p["L"],p.get("B") or 0]
    assert h[8]==p["input_family"] and float(h[9])==float(p["p"])
    assert list(map(int,h[10:13]))==[int(p.get("scalar",False)),int(p.get("trace",False)),len(cfg["trial_ids"])]
    assert h[13]==p["graph_version"] and int(h[14])==int(cfg.get("events_enabled",p.get("events_enabled",True)))
    assert int(h[15])==int(cfg.get("attribution_vectors",p.get("attribution_vectors",False)))
    assert h[16]==hashlib.sha256(canonical(p).encode()).hexdigest()[:16] and h[17]=="state_delta_v1"
    assert [list(map(int,line.split())) for line in lines[1:]]==[[trial,*[seed[k] for k in ("W","x","data","check")]] for trial,seed in zip(cfg["trial_ids"],cfg["seeds"])]
    if result["status"]=="DONE":assert result["kernel_input_sha256"]==sha(path)


def _collect(root,build):
    manifest=load(root/"manifest.json");configuration=load(root/"config_snapshot.json");producers={};chunks=[];samples={};tasks=[];canonical_samples={}
    counts=Counter(unique_attempts=0,physical_raw_records=0,policy_outputs=0,duplicate_replays=0);discovery=set();discovery_inputs=set();confirm=[];fixture_hashes={};m0={};gaps=[];vector_levels=0
    sizes={"pilot":configuration["search"]["pilot_n"],"refinement":configuration["search"]["refinement_n"],"confirmation":2000}
    for planpath in sorted(root.glob("*/plan.json")):
        plan=load(planpath);stage=planpath.parent.name
        if not isinstance(plan.get("jobs"),list):continue
        assert plan["selection_precedes_all_stage_draws"] is True
        assert datetime.fromisoformat(plan["frozen_at"])<=datetime.fromisoformat(manifest["stages"][stage]["started_at"])
        if stage=="confirmation":
            selected=load(root/"frozen_confirmation_selection.json")
            assert selected["profiles"]==[j["profile"] for j in plan["jobs"]]
            assert datetime.fromisoformat(selected["frozen_at"])<=datetime.fromisoformat(plan["frozen_at"])
        folders=defaultdict(list)
        for directory in sorted((planpath.parent/"jobs").glob("*")):
            if (directory/"config.json").exists():
                cfg=load(directory/"config.json");folders[str(cfg.get("producer_id",cfg["job_id"]))].append((directory,cfg))
        for job in plan["jobs"]:
            jobid=str(job["job_id"]);key=(stage,jobid);p=job["profile"];ids=job["trial_ids"];namespace=job["seed_namespace"]
            assert key not in producers and ids==list(range(job["attempts"]))
            if stage in sizes:assert len(ids)==sizes[stage]
            assert p["graph_version"]=="canonical_full_tree_v1" and p["architecture"]=="wx_pud_hierarchical_checked_tree"
            assert p.get("event_codec")=="state_delta_v1" and p.get("attribution_vectors") is True
            assert (p["t"] in (1,2) and p["g"] in (2,4,8,16,32,64)) or (p["t"]==3 and p["g"] in (2,4,8))
            assert hashlib.sha256(canonical(ref().coefficients(p["g"],p["t"])).encode()).hexdigest()==p["code_hash"]
            assert p.get("code_variant")==code_variant(p["g"],p["t"])
            assert p["p"]==1.7e-6 and p["fault_profile"]=="gemv_cs1_graph_iid_proxy"
            if stage in sizes:assert p["M"]==p["N"]==4096
            seen={};finalized=set();success={label:Counter() for label in job["policies"]};costs={label:Counter() for label in job["policies"]};cost_n={label:Counter() for label in job["policies"]}
            Fsites=Fcount=0
            for folder,cfg in folders.pop(jobid,[]):
                assert cfg["profile"]==p and cfg["seed_namespace"]==namespace and str(cfg["job_id"])==jobid
                assert len(set(cfg["trial_ids"]))==len(cfg["trial_ids"]) and set(cfg["trial_ids"])<=set(ids)
                assert cfg["seeds"]==[stats().seed_table(namespace,i) for i in cfg["trial_ids"]]
                if not (folder/"result.json").exists():gaps.append(str(folder.relative_to(root))+":missingresult");continue
                result=load(folder/"result.json");assert result["profile"]==p and result["seed_namespace"]==namespace
                assert result["trial_ids"]==cfg["trial_ids"] and result["planned_attempts"]==len(cfg["trial_ids"])
                _kernel_input(folder,cfg,result)
                raw=folder/result["trial_file"]
                if not raw.exists():assert result["status"]!="DONE";gaps.append(str(folder.relative_to(root))+":raw output unavailable");continue
                assert sha(raw)==result["raw_sha256"]
                if result.get("build"):
                    for field in ("binary_sha256","solver_sha256","source_signature"):assert result["build"][field]==build[field]
                else:assert result["status"]!="DONE" and result.get("original_streams_preserved")
                metric_path=folder/result.get("metrics_file","metrics.jsonl.gz");metric=iter(records(metric_path)) if metric_path.exists() else None
                assert metric is not None or result["status"]!="DONE"
                observed=[];expected_events={};chunk_q={label:Counter() for label in job["policies"]};chunk_cost={label:Counter() for label in job["policies"]}
                for row in records(raw):
                    trial=row["trial_id"];assert type(trial) is int and trial in cfg["trial_ids"] and row["trial"]==trial
                    assert row["seeds"]==stats().seed_table(namespace,trial) and all(type(v) is int and 0<=v<2**64 for v in row["seeds"].values())
                    observed.append(trial);counts["physical_raw_records"]+=1
                    evaluated,nlevels=check_vectors(row,p);vector_levels+=nlevels
                    if metric is not None:
                        m=next(metric);assert m["trial_id"]==trial and m["seeds"]==row["seeds"]
                        for field in ("counters","policy_costs","fault_stream_hashes"):assert m[field]==row[field]
                        assert m["attribution"]==_scalar(row["attribution"])
                        for policy,q in evaluated.items():
                            saved=m["policies"][policy]
                            for field in ("squared_error","squared_norm","exact"):assert saved[field]==q[field]
                            for e in (1,2,3):assert saved[f"quality{e}"]==q[f"success{e}"]
                    expected_events[str(trial)]=dict(events=row["sparse_event_count"],policies={})
                    for policy in ("M1","P0"):
                        c=row["counters"][policy]
                        expected_events[str(trial)]["policies"][policy]=dict(faults=c["faults"],solver_steps=c.get("solver_steps",0),changed_fields=c.get("changed_fields",0),
                            full_commits=c.get("full_tuple_feedbacks",0),feedback_bits=row["policy_costs"][policy].get("feedback_bits",0),levels={str(v["level"]):v["counts"] for v in row["attribution"][policy]["levels"]})
                    fingerprint=hashlib.sha256(canonical({k:v for k,v in row.items() if k!="host_kernel_seconds"}).encode()).hexdigest()
                    for policy,q in evaluated.items():
                        chunk_q[policy].update(attempts=1,returned=1,exact=int(q["exact"]),**{f"success{e}":int(q[f"success{e}"]) for e in (1,2,3)})
                        chunk_cost[policy].update(row["policy_costs"][policy])
                    if trial in seen:assert seen[trial]==fingerprint;counts["duplicate_replays"]+=1;continue
                    seen[trial]=fingerprint;counts["unique_attempts"]+=1;counts["policy_outputs"]+=len(evaluated)
                    seed=tuple(row["seeds"][k] for k in ("W","x","data","check"))
                    if stage=="confirmation":confirm.append((seed,namespace))
                    else:discovery.add(seed);discovery_inputs.add(seed[:2])
                    fi=(p["M"],p["N"],p["input_family"],*seed[:2]);identity=(row["fixture_W_hash"],row["fixture_x_hash"],hashlib.sha256(canonical(row["gold"]).encode()).hexdigest())
                    if fi in fixture_hashes:assert fixture_hashes[fi]==identity
                    else:fixture_hashes[fi]=identity
                    baseline_key=(namespace,trial,p["M"],p["N"],p["input_family"],p["p"],seed[:3])
                    baseline=hashlib.sha256(canonical({key:row[key]["M0"] for key in ("outputs","counters","policy_costs","fault_stream_hashes")}).encode()).hexdigest()
                    if baseline_key in m0:assert m0[baseline_key]==baseline,"canonical M0 changed with g,L/code check placement"
                    else:m0[baseline_key]=baseline
                    for policy,q in evaluated.items():
                        for e in (1,2,3):success[policy][e]+=q[f"success{e}"]
                        samples[stage,jobid,trial,policy]=(q["squared_error"],q["squared_norm"],q["exact"],*(q[f"success{e}"] for e in (1,2,3)))
                        for field,value in row["policy_costs"][policy].items():assert type(value) is int and value>=0;costs[policy][field]+=value;cost_n[policy][field]+=1
                        c=row["counters"][policy];assert c["faults"]==c.get("data_faults",0)+c.get("check_faults",0)<=row["policy_costs"][policy]["MAJ"]
                        if p["p"]==0:assert c["faults"]==0 and q["exact"]
                    Fsites+=row["policy_costs"]["M1"]["MAJ"];Fcount+=row["counters"]["M1"]["faults"]
                    if stage=="benchmark":canonical_samples.setdefault((p["t"],p["p"]),(folder,cfg,result,row))
                if metric is not None:assert next(metric,None) is None
                assert observed==result["completed_trial_ids"] and len(observed)==result["completed_attempts"]
                if result["status"]=="DONE":
                    assert observed==cfg["trial_ids"] and result["native_returncode"]==0 and result["CRC_EOF_verified"] is True
                    assert result["policies"]=={k:dict(v) for k,v in chunk_q.items()};finalized.update(observed)
                else:gaps.append(str(folder.relative_to(root))+":partial")
                event_path=folder/result.get("events_file","events.jsonl.gz")
                if result.get("events_file") and event_path.exists():
                    assert sha(event_path)==result["events_sha256"]
                    tasks.append(dict(path=str(event_path),config=cfg,config_path=str(folder/"config.json"),partial=result["status"]!="DONE",source_signature=build["source_signature"],
                        kernel_input_sha256=result.get("kernel_input_sha256",sha(folder/"kernel_input.txt")),complete_ids=result.get("complete_event_trial_ids",observed if result["status"]=="DONE" else []),expected=expected_events))
                else:
                    assert result["status"]!="DONE";gaps.append(str(folder.relative_to(root))+":ancestry/service unavailable after hard stop")
                chunks.append(dict(path=str(folder.relative_to(root)),raw_sha256=result["raw_sha256"],events_sha256=result.get("events_sha256"),records=len(observed),status=result["status"]))
            complete=set(seen)==set(ids) and set(ids)<=finalized
            mean=Fsites*p["p"];sd=math.sqrt(mean*(1-p["p"]))
            producers[key]=dict(profile=p,namespace=namespace,policies=job["policies"],declared=len(ids),n=len(seen),complete=complete,success=success,cost_sums=costs,cost_n=cost_n,
                fault_law=dict(complete_fixed_n=complete,logical_MAJ_sites=Fsites,observed_F=Fcount,expected_F=mean,z=(Fcount-mean)/sd if sd else 0.,eight_sigma_diagnostic=abs(Fcount-mean)<=8*sd+2 if sd else Fcount==mean))
        assert not folders,"unplanned producer folders"
    for seed,namespace in confirm:
        assert seed not in discovery and seed[:2] not in discovery_inputs
        assert all(namespace!=p["namespace"] for (stage,_),p in producers.items() if stage!="confirmation")
    counts["unique_input_fixtures"]=len(fixture_hashes)
    return producers,chunks,samples,tasks,canonical_samples,dict(counts),gaps,vector_levels


def _stage0(root):
    path=root/"audit/inherited_state_v1/receipt.json"
    if not path.exists():return dict(status="UNAVAILABLE",full_state_replayed_ids=[],scope="Stage0 not completed")
    receipt=load(path);base=path.parent;approved=load(base/"approved_slice.json")
    assert approved["selected_trial_ids"]==approved["original_job"]["trial_ids"][:16]
    assert approved["new_independent_samples"]==receipt["new_independent_samples"]==0
    assert receipt["completed_ids"]==approved["selected_trial_ids"][:len(receipt["completed_ids"])]
    originals=0
    for cfgpath in sorted((base/"replays").glob("*/config.json")):
        folder=cfgpath.parent
        if not (folder/"result.json").exists():continue
        result=load(folder/"result.json")
        if result["status"]!="DONE":continue
        for key,name in (("raw_sha256",result["trial_file"]),("events_sha256",result["events_file"])):assert sha(folder/name)==result[key]
        originals+=result["completed_attempts"]
    assert originals>=len(receipt["completed_ids"])
    return dict(status=receipt["status"],full_state_replayed_ids=receipt["completed_ids"],missing_ids=receipt["missing_ids"],receipt_sha256=sha(path),
                original_job=approved["original_job"]["job_id"],scope="independent full raw/candidate/committed/source-prefix/innovation reconstruction during bounded Stage0; not new MC draws")


def deep_sample_predeclaration():
    return dict(declared_at=datetime.now().astimezone().isoformat(),strengths=[1,2,3],p=1.7e-6,trial_ids=[0],
        selection_rule='first completed benchmark job in frozen original plan order per t1/t2/t3 at p1.7e-6, first trial ID0; never quality-selected',
        full_node_scope='three fixed first-benchmark fixtures only, not every MC node',new_MC_samples=0)


def _deep_sample(task):
    root=Path(task['root']);folder,cfg,result,row=task['sample'];folder=Path(folder)
    os.sched_setaffinity(0,{task['cpu']});oracle=FixtureOracle(cfg['profile'],row['seeds'],task['build'],row)
    stream={};reconstruction={}
    events=(e for e in event_records(folder/result['events_file'],cfg,folder/'config.json',task['build'],stream)
        if (e['trial_id'] if e['record_type']=='event' else e['v'][0])==row['trial_id'])
    nodes=reconstruct_nodes(events,cfg['profile'],oracle,reconstruction)
    checked=check_trial(row,cfg['profile'],nodes,oracle.intended,reconstruction)
    return dict(t=task['key'][0],p=task['key'][1],trial_id=row['trial_id'],profile=cfg['profile'],source_chunk=str(folder.relative_to(root)),
        raw_sha256=result['raw_sha256'],events_sha256=result['events_sha256'],independent_input_gold=oracle.receipt,
        full_state_reconstruction={k:v for k,v in checked.items() if k!='metrics'})


def _owned():
    records={}
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            f=(p/'stat').read_text().rsplit(')',1)[1].split();records[int(p.name)]=(int(f[1]),int(f[19]),int(f[21])*os.sysconf('SC_PAGE_SIZE'))
        except (OSError,ValueError,IndexError):pass
    chosen={os.getpid()}
    while True:
        added=chosen|{p for p,v in records.items() if v[0] in chosen}
        if added==chosen:break
        chosen=added
    return {p:records[p] for p in chosen if p in records}


def _stop_owned_children():
    records={p:r for p,r in _owned().items() if p!=os.getpid()}
    for sig in (signal.SIGTERM,signal.SIGKILL):
        for pid,(_,tick,_) in records.items():
            try:
                f=(Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()
                if int(f[19])==tick:os.kill(pid,sig)
            except (OSError,ValueError,IndexError):pass
        if sig==signal.SIGTERM:time.sleep(.2)


def audit_run(root,build,absolute_deadline=None,workers=4):
    """All saved numerical/envelope gates, three predeclared deep fixtures.

    Deep fixtures run in bounded spawned children rather than the old sequential
    path. No old Stage0 is replayed and no producer fault draw is launched.
    """
    root=Path(root).resolve();started=time.monotonic();out=root/'audit/postrun';out.mkdir(parents=True,exist_ok=False)
    old_handler=signal.getsignal(signal.SIGALRM);old_resource=signal.getsignal(signal.SIGUSR2);old_timer=signal.getitimer(signal.ITIMER_REAL)
    budget=min(1400,old_timer[0]) if old_timer[0]>0 else 1400
    if absolute_deadline is not None:budget=min(budget,max(.001,float(absolute_deadline)-time.time()))
    stopped=threading.Event();peak=[0];limit=4*1024**3;pool=None;violation=[]
    def stop(signum,frame):
        if violation:raise MemoryError('independent audit aggregate4GiB cap')
        raise TimeoutError('independent audit original/1400s limit')
    def watch():
        while not stopped.wait(.5):
            peak[0]=max(peak[0],sum(v[2] for v in _owned().values()))
            if peak[0]>limit:violation.append('RAM');os.kill(os.getpid(),signal.SIGUSR2);return
    signal.signal(signal.SIGALRM,stop);signal.signal(signal.SIGUSR2,stop);signal.setitimer(signal.ITIMER_REAL,max(.001,budget))
    guard=threading.Thread(target=watch,daemon=True);guard.start()
    try:
        stats()._quiescent(root,build);source=stats()._check_sources(root,build)
        producers,chunks,samples,tasks,canonical_samples,counts,gaps,nlevels=_collect(root,build)
        report=stats()._check_reports(root,producers,samples,counts)
        scanner=prepare_trace_scan(Path(build['binary']).parent);initial_gate=load(root/'independent_validation.json')
        for field in ('source_sha256','binary_sha256'):assert scanner[field]==initial_gate['independent_trace_scanner'][field]
        assert sha(Path(build['binary']).parent/'independent_hash.so')==initial_gate['independent_input_hash']['binary_sha256']
        for task in tasks:task['scanner']=scanner
        affinity=sorted(os.sched_getaffinity(0));nworkers=min(4,max(1,int(workers)),len(affinity))
        if tasks:
            pool=concurrent.futures.ProcessPoolExecutor(max_workers=nworkers,mp_context=multiprocessing.get_context('spawn'))
            scans=list(pool.map(_scan_events,tasks));pool.shutdown();pool=None
        else:scans=[]
        declaration=load(root/'audit/predeclared_deep_samples.json')
        assert declaration['strengths']==[1,2,3] and declaration['p']==1.7e-6 and declaration['trial_ids']==[0]
        first_time=load(root/'manifest.json')['stages'].get('benchmark',{}).get('started_at')
        if first_time:assert datetime.fromisoformat(declaration['declared_at'])<=datetime.fromisoformat(first_time)
        selected=[dict(root=str(root),key=key,sample=(str(sample[0]),*sample[1:]),build=build,cpu=affinity[i%nworkers])
            for i,(key,sample) in enumerate(sorted(canonical_samples.items()))]
        assert all(x['sample'][3]['trial_id']==0 and x['key'][1]==1.7e-6 for x in selected)
        assert {x['key'][0] for x in selected}<=set(declaration['strengths'])
        (out/'fixed_deep_selection.json').write_text(json.dumps(dict(declaration=declaration,samples=[dict(t=x['key'][0],p=x['key'][1],trial_id=0,source_chunk=str(Path(x['sample'][0]).relative_to(root))) for x in selected],new_MC_samples=0),indent=2)+'\n')
        if selected:
            pool=concurrent.futures.ProcessPoolExecutor(max_workers=min(nworkers,len(selected)),mp_context=multiprocessing.get_context('spawn'))
            canonical=list(pool.map(_deep_sample,selected));pool.shutdown();pool=None
        else:canonical=[]
        stats()._check_sources(root,build)
        laws=[dict(stage=stage,job_id=job,**p['fault_law']) for (stage,job),p in producers.items()]
        receipt=dict(status='PASS',scope='all saved root/level coordinate innovations/norms/cross terms/vectors/seeded IDs/quality/CI/trace envelopes; predeclared three deep samples',
            **counts,**report,source_provenance=source,raw_chunks=chunks,all_MC_coordinate_levels_checked=nlevels,event_streams=len(scans),event_records=sum(s['events'] for s in scans),event_envelope_workers=nworkers,independent_trace_scanner=scanner,
            full_node_state_coverage=dict(canonical_fixed_samples=canonical,selection_rule=declaration['selection_rule'],missing_strengths=sorted(set(declaration['strengths'])-{x['t'] for x in canonical}),all_MC_nodes_independently_reconstructed=False),
            preserved_partial_coverage_gaps=gaps,fault_law_diagnostics=laws,logical_fault_diagnostic_warnings=[x['job_id'] for x in laws if x['complete_fixed_n'] and not x['eight_sigma_diagnostic']],
            event_scan_scope='all compact identities/schema/flags/support-work/F/servicecount/code variant/config/build/graph/kernel/CRC/SHA; full nodes only declared fixed samples',
            DATA_innovation_exact_dot_proof='DATA root<=28bits; coordinate level innovations<2^31;16bitlimb partial dots<2^45; Python BigInt final sum/shift',
            peak_aggregate_RSS_bytes=peak[0],aggregate_RAM_cap_bytes=limit,physical_calibration='UNAVAILABLE',native_timing='UNAVAILABLE',new_MC_samples=0,auditor_sha256=sha(__file__),elapsed_seconds=time.monotonic()-started)
        (out/'audit_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
    except BaseException as error:
        stopped.set();signal.setitimer(signal.ITIMER_REAL,0);_stop_owned_children()
        if pool is not None:pool.shutdown(wait=False,cancel_futures=True)
        (out/'negative_result.json').write_text(json.dumps(dict(status='RESOURCE_OR_TIME_CAP' if isinstance(error,(TimeoutError,MemoryError)) else 'DATA_OR_CODE_FAIL',error=type(error).__name__+': '+str(error),elapsed_seconds=time.monotonic()-started),indent=2)+'\n')
        raise
    finally:
        stopped.set();guard.join(timeout=2);signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_handler);signal.signal(signal.SIGUSR2,old_resource)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])


def selftest():
    import numpy as np
    for n in (1,17,4096):
        a=[((i*1299709)%((1<<31)-1))*(-1 if i%2 else 1) for i in range(n)]
        b=[((i*982451653+7)%((1<<31)-1))*(-1 if i%3 else 1) for i in range(n)]
        assert _dot(_parts(a),_parts(b))==sum(x*y for x,y in zip(a,b))
    for n in (16,64,128,2000):
        assert abs(stats().exact_bounds(n,n)["lower_one_sided_95"]-.05**(1/n))<1e-11
    assert stats().exact_bounds(16,16)["lower_one_sided_95"]<.99
    return dict(status="PASS",groups=4,source_sha256=sha(__file__),scope="integer limb/cross energy and independent exact binomial controls; no MC")


if __name__=="__main__":print(json.dumps(selftest(),indent=2))
