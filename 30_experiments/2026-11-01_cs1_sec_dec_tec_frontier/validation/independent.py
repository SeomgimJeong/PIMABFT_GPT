"""Independent functional gates and sparse inherited-state reconciliation."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import gzip
import hashlib
import json
import os
import subprocess
import time

from .reference import ref,reference_controls,decode,commit,classify,add,subtract,code_variant

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent


def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text())


def records(path):
    with Path(path).open("rb") as stream:compressed=stream.read(2)==b"\x1f\x8b"
    with (gzip.open(path,"rt") if compressed else open(path)) as stream:
        for line in stream:yield json.loads(line)


@lru_cache(maxsize=8)
def geometry(N,L,first):
    nodes={};active=[]
    for start in range(0,N,L):
        key=(start,min(L,N-start));nodes[key]=dict(first=first,start=key[0],terms=key[1],level=0,parent_id="",child_ids=[]);active.append(key)
    identity=lambda k:f"g{first}:n{k[0]}:{k[1]}"
    while len(active)>1:
        after=[]
        for i in range(0,len(active),2):
            if i+1==len(active):after.append(active[i]);continue
            a,b=active[i:i+2];key=(a[0],a[1]+b[1]);level=max(nodes[a]["level"],nodes[b]["level"])+1
            nodes[a]["parent_id"]=nodes[b]["parent_id"]=identity(key)
            nodes[key]=dict(first=first,start=key[0],terms=key[1],level=level,parent_id="",child_ids=[identity(a),identity(b)])
            after.append(key)
        active=after
    return {identity(k):value for k,value in nodes.items()}


def event_records(path,cfg=None,config_path=None,build=None,receipt=None,allow_partial=False):
    """Streaming boundary/CRC verification, yielding only actual node events."""
    receipt={} if receipt is None else receipt;started=False;footer=False;position=0;current=total=0
    ids=cfg["trial_ids"] if cfg is not None else None
    for row in records(path):
        kind=row.get("record_type")
        if not started:
            assert kind=="trace_header";started=True
            if ids is None:ids=row["trial_ids"]
            assert row["trial_ids"]==ids
            if config_path is not None:assert row["config_sha256"]==sha(config_path)
            if build is not None:assert row["build_source_signature"]==build["source_signature"]
            if cfg is not None:
                profile=cfg['profile']
                assert row['graph_version']==profile.get('graph_version','canonical_full_tree_v1')
                assert row['kernel_input_sha256']==sha(Path(config_path).parent/'kernel_input.txt') if config_path else True
                assert row['code_hash']==hashlib.sha256(canonical(ref().coefficients(profile['g'],profile['t'])).encode()).hexdigest()
                assert row['code_variant']==code_variant(profile['g'],profile['t'])
            receipt["header"]=row;continue
        assert not footer,"record after trace footer"
        if kind in ("event","state_delta_event"):
            trial=row["trial_id"] if kind=="event" else row["v"][0]
            assert position<len(ids) and trial==ids[position]
            current+=1;total+=1;yield row
        elif kind=="trial_boundary":
            assert position<len(ids) and row["trial_id"]==ids[position]
            assert row["event_records"]==current and row["all_native_events_precede_this_boundary"] is True
            receipt.setdefault("completed_boundaries",[]).append(row["trial_id"])
            current=0;position+=1
        elif kind=="trace_footer":
            assert row["completed_trial_ids"]==ids and position==len(ids) and row["event_records"]==total and not current
            assert row["status"]=="DONE";footer=True
        else:raise AssertionError("unknown sparse event stream record")
    assert started and (footer or allow_partial)
    receipt.update(status="PASS" if footer else "PARTIAL",event_records=total,unfinished_event_records=current,footer_verified=footer)


def _words(raw):
    return all(type(v) is int for v in raw)


def check_event(event,profile,known=None,clean_lookup=None):
    """Check one real record without production decoding or scheduling helpers."""
    r=ref();g=min(profile["g"],profile["M"]-event["first"]);t=profile["t"];roles=g+2*t
    assert event["g"]==g and event["r"]==2*t
    dag=geometry(profile["N"],profile["L"],event["first"]);node=dag[event["node_id"]]
    for key in ("first","start","terms","level","parent_id","child_ids"):assert event[key]==node[key],(key,event,node)
    expected_widths=[b+8+(event["terms"]-1).bit_length() for b in r.role_widths(g,t,profile["g"])]
    assert event["widths"]==expected_widths
    for key in ("raw","candidate","committed"):
        assert len(event[key])==roles and _words(event[key])
    raw=tuple(event["raw"]);candidate=tuple(event["candidate"]);published=tuple(event["committed"])
    s=r.syndrome(raw,g,t,profile["g"]);assert tuple(event["syndrome"])==s
    if event["policy"]=="M1":
        assert event["decoder_state"]==-1 and candidate==published==raw and not event["changed_fields"]
        assert not event["full_commit"] and not event["unmaterializable"] and event["solver_steps"]==0
    else:
        d,closed,overflow=commit(raw,event["widths"],g,t,profile["g"])
        assert event["decoder_state"]=={"PASS":0,"CORRECTED":1,"DUE":2}[d["status"]]
        assert candidate==d["published"] and published==closed
        assert set(event["changed_fields"])==set(d["changed"])
        assert event["unmaterializable"]==overflow
        assert event["full_commit"]==(d["status"]=="CORRECTED" and not overflow)
        if d["status"]=="DUE" or overflow:assert published==raw,"whole RAW fallback was mutated"
    actual_changed=[k for k,(a,b) in enumerate(zip(raw,published)) if a!=b]
    assert event["changed_DATA_fields"]==[k for k in actual_changed if k<g]
    assert event["changed_CHECK_fields"]==[k for k in actual_changed if k>=g]
    if "committed_changed_fields" in event:assert event["committed_changed_fields"]==actual_changed
    assert event["diagnostic_only"]==(not any(s))
    local=event["local_work"];assert local["normal_terms"]==g*2*t
    assert local["capture_bits"]==sum(expected_widths)
    assert local["capture_bytes"]==sum((b+7)//8 for b in expected_widths)
    assert local["feedback_bits"]==(sum(expected_widths) if event["full_commit"] else 0)
    if "clean_evaluation_only" not in event:
        return dict(level=event["level"],syndrome_nonzero=any(s),attribution_available=False)
    intended=tuple(event["clean_evaluation_only"])
    assert len(intended)==roles and not any(r.syndrome(intended,g,t,profile["g"]))
    if clean_lookup is not None:assert intended==tuple(clean_lookup(event["first"],event["start"],event["terms"],g,t,profile["g"]))
    child_words=tuple(event["children_committed"])
    children=tuple(tuple(child_words[k:k+roles]) for k in range(0,len(child_words),roles))
    assert len(children)==len(node["child_ids"])
    child_clean=[]
    for child_id,word in zip(node["child_ids"],children):
        child=dag[child_id]
        if known is not None and child_id in known:assert word==known[child_id]
        if clean_lookup is not None:
            child_clean.append(tuple(clean_lookup(child["first"],child["start"],child["terms"],g,t,profile["g"])))
    if children and not child_clean:
        # Sum of intended children is supplied independently by clean parent;
        # their individual split is not needed for recurrence/telescoping.
        child_clean=[intended]+[(0,)*roles]*(len(children)-1)
    result=classify(intended,raw,published,event["decoder_state"],children,child_clean,g,t,profile["g"])
    if known is not None:known[event["node_id"]]=published
    return dict(level=event["level"],syndrome_nonzero=any(s),attribution_available=True,classification=result)


def check_trial(row,profile,events,clean_lookup=None,reconstruction=None):
    r=ref();M,N,g,L,t=(profile[k] for k in ("M","N","g","L","t"))
    assert set(row["outputs"])==set(("M0","M1","P0") if t else ("M0",))
    metrics={label:r.metric(values,row["gold"]) for label,values in row["outputs"].items()}
    assert len(row["gold"])==M and all(len(values)==M for values in row["outputs"].values())
    assert row["outputs"]["M0"]==row["outputs"].get("M1",row["outputs"]["M0"])
    per_group_levels=Counter(x["level"] for x in geometry(N,L,0).values())
    expected_level=Counter({level:count*((M+g-1)//g) for level,count in per_group_levels.items()})
    expected_checked=sum(expected_level.values()) if t else 0
    assert row["checked_nodes"]==expected_checked
    event_counts=Counter();event_levels=defaultdict(Counter);known=defaultdict(dict)
    xi_from_events=defaultdict(lambda:defaultdict(lambda:[0]*M));eta_from_events=defaultdict(lambda:defaultdict(lambda:[0]*M));patch_from_events=defaultdict(lambda:defaultdict(lambda:[0]*M))
    seen=set();all_ancestry=True;fault_counts=Counter()
    for event in events:
        assert event["trial_id"]==row["trial_id"]
        key=(event["policy"],event["node_id"]);assert key not in seen;seen.add(key)
        profile_id=hashlib.sha256(canonical(profile).encode()).hexdigest()[:16]
        assert event["profile_id"]==profile_id
        checked=check_event(event,profile,known[event["policy"]],clean_lookup)
        saved=not event.get("omitted_PASS",False)
        event_counts[event["policy"]]+=int(saved);fault_counts[event["policy"]]+=event["local_work"]["faults"]
        if not checked["attribution_available"]:all_ancestry=False;continue
        c=checked["classification"];level=event_levels[event["policy"],event["level"]]
        for name in ("DATA_exact_CHECK_bad_DUE","DATA_wrong_DUE","valid_wrong_PASS","true_subtree_restoration","local_repair_around_wrong_baseline"):
            level[name]+=int(c[name])
        level["parent_created_DATA_error_from_inherited_CHECK"]+=int(c["parent_created_DATA_from_inherited_checks"])
        xi=xi_from_events[event["policy"]][event["level"]]
        eta=eta_from_events[event["policy"]][event["level"]];patch=patch_from_events[event["policy"]][event["level"]]
        for i,value in enumerate(c["xi_DATA"]):
            xi[event["first"]+i]+=value;eta[event["first"]+i]+=c["eta"][i]
            patch[event["first"]+i]+=event["committed"][i]-event["raw"][i]
    if "sparse_event_count" in row:assert row["sparse_event_count"]==sum(event_counts.values())
    for policy in ("M1","P0"):
        if policy in row["counters"]:assert fault_counts[policy]==row["counters"][policy]["faults"],"local MAJ faults omitted from sparse stream"
    if reconstruction is not None:
        assert reconstruction["status"]=="PASS"
        for policy,values in reconstruction["root_outputs"].items():assert values==row["outputs"][policy]
    telescope={}
    for policy,a in row["attribution"].items():
        error=[x-y for x,y in zip(row["outputs"][policy],row["gold"])]
        assert a["root_squared_error"]==sum(x*x for x in error)==metrics[policy]["squared_error"]
        levels={item["level"]:item for item in a["levels"]}
        assert set(levels)==set(expected_level)
        for lev,expected in expected_level.items():
            assert levels[lev]["counts"]["normal_checks"]==expected
            for name,value in event_levels[policy,lev].items():assert levels[lev]["counts"].get(name,0)==value,(policy,lev,name,value,levels[lev]["counts"])
        energy=sum(x["xi_squared_norm"] for x in levels.values())+sum(x["signed_cross_energy"] for x in a["cross_terms"])
        assert energy==a["root_squared_error"]
        vectors=all("signed_DATA_contribution" in x for x in levels.values())
        if vectors:
            summed=[sum(x["signed_DATA_contribution"][i] for x in levels.values()) for i in range(M)]
            assert summed==error==a["signed_root_DATA_residual"]
            for lev,item in levels.items():
                v=item["signed_DATA_contribution"];assert len(v)==M and _words(v)
                assert item["xi_squared_norm"]==sum(x*x for x in v)
                if all_ancestry:assert v==xi_from_events[policy][lev],(policy,lev,"sparse events omitted nonzero innovation")
                if "signed_local_eta_DATA" in item:
                    eta=item["signed_local_eta_DATA"];patch=item["signed_repair_patch_DATA"]
                    assert [a+b for a,b in zip(eta,patch)]==v
                    assert item["local_eta_squared_norm"]==sum(a*a for a in eta)
                    assert item["repair_patch_squared_norm"]==sum(a*a for a in patch)
                    assert item["eta_patch_signed_cross_energy"]==2*sum(a*b for a,b in zip(eta,patch))
                    if all_ancestry:assert eta==eta_from_events[policy][lev] and patch==patch_from_events[policy][lev]
            for cross in a["cross_terms"]:
                left=levels[cross["left_level"]]["signed_DATA_contribution"];right=levels[cross["right_level"]]["signed_DATA_contribution"]
                assert cross["signed_cross_energy"]==2*sum(x*y for x,y in zip(left,right))
        assert a["telescoping_verified"] is True and a["energy_reconciliation_verified"] is True
        telescope[policy]=dict(coordinate_reconciliation=vectors,sparse_event_reconciliation=all_ancestry,levels=len(levels),root_squared_error=energy)
    return dict(status="PASS",metrics=metrics,event_records=sum(event_counts.values()),event_records_by_policy=dict(event_counts),telescoping=telescope)


def _run_control(backend,build,out,profile,seeds,events=True,vectors=True,trial=7):
    cfg=dict(job_id=out.name,producer_id=out.name,chunk_id=out.name,profile=profile,stage="validation",
             seed_namespace="EXP1101-deterministic-implementation-controls",trial_ids=[trial],seeds=[seeds],
             policies=["M0","M1","P0"] if profile["t"] else ["M0"],events_enabled=events,
             attribution_vectors=vectors,timeout_seconds=30,max_output_bytes=16*1024**2)
    result=backend.run_chunk(cfg,out,build)
    assert result["status"]=="DONE",result
    rows=list(records(out/result["trial_file"]));assert len(rows)==1
    ev=list(event_records(out/result["events_file"],cfg,out/"config.json",build))
    return rows[0],ev,result


def validate_backend(build,out_dir,include_large=True):
    from src import backend
    from .codec import FixtureOracle,reconstruct_nodes,reference_witnesses,prepare_hash
    from .audit import prepare_trace_scan,scan_control,scanner_negative_controls
    started=time.monotonic();out=Path(out_dir);out.mkdir(parents=True,exist_ok=True);backend.verify_build(build)
    scanner=prepare_trace_scan(Path(build["binary"]).parent);scanner_controls=[];negative_task=None
    table=ref().validate_code_table(build["code_table"])
    primitives=primitive_controls(build,out)
    controls=reference_controls();(out/"reference_controls.json").write_text(json.dumps(controls,indent=2)+"\n")
    # Actual decoder receives only the received tuple, no intended/gold/support.
    cases=[]
    for item in controls["controls"].values():
        if "raw" in item and "result" in item:cases.append((8,1,8,item["raw"],item["result"]))
        for key in ("childA","childB"):
            if key in item:cases.append((8,1,8,item[key],decode(item[key])))
    for spec,expected in ref().decoder_cases():
        cases.append((spec["parent_g"],spec["t"],spec["g"],spec["received"],expected))
    cases.extend(boundary_cases())
    lines=[" ".join(map(str,[parent,strength,actual,*raw])) for parent,strength,actual,raw,_ in cases]
    result=subprocess.run([build["binary"],build["code_table"],"decode"],input="\n".join(lines)+"\n",capture_output=True,text=True,check=True,timeout=180)
    actual=[json.loads(line) for line in result.stdout.splitlines()];assert len(actual)==len(cases)
    for (_,_,_,raw,expected),value in zip(cases,actual):
        assert value["raw"]==raw and value["state"]=={"PASS":0,"CORRECTED":1,"DUE":2}[expected["status"]]
        assert tuple(value["candidate"])==tuple(expected["published"])
    closure_controls=native_closure_controls(build)
    overflow=controls["controls"]["host_valid_unmaterializable_whole_raw"]
    line=" ".join(map(str,[8,1,8,*overflow["raw"],*overflow["widths"]]))+"\n"
    actual=json.loads(subprocess.check_output([build["binary"],build["code_table"],"materialize"],input=line,text=True,timeout=15))
    assert actual["state"]==1 and actual["unmaterializable"] and actual["published"]==overflow["raw"]
    seeds=dict(W=2**64-1,x=2**63+19,data=3,check=19);base=dict(architecture="wx_pud_hierarchical_checked_tree",
        schedule="balanced_tree_growing_level_width",M=5,N=17,g=4,t=1,L=4,B=0,p=0.,input_family="synthetic_fullrange",
        graph_version="canonical_full_tree_v1",trace=True)
    prepare_hash(Path(build["binary"]).parent)
    codec_controls=reference_witnesses();tests=[];panels={};endpoint_panels={}
    for graph in ("canonical_full_tree_v1","exp31_02_legacy_v1"):
        for t in (1,2,3):
            for p in (0.,1.,.001):
                profile=base|dict(graph_version=graph,t=t,p=p);index=len(tests)
                on,events,_=_run_control(backend,build,out/f"case_{index:03d}_on",profile,seeds,True,True)
                off,none,_=_run_control(backend,build,out/f"case_{index:03d}_off",profile,seeds,False,True)
                assert not none
                for key in ("outputs","gold","seeds","fixture_W_hash","fixture_x_hash","counters","policy_costs","fault_stream_hashes","attribution"):
                    assert on[key]==off[key],(profile,key,"event flag changed actual producer")
                assert on["seeds"]==seeds and _words(on["gold"])
                f=on["validation_fixture"]
                assert ref().independent_numpy_gold(f["W_column_major"],f["x"],profile["M"],profile["N"])==on["gold"]
                def clean(first,start,terms,actual,strength,parent):
                    data=tuple(sum(f["W_column_major"][k*profile["M"]+first+i]*f["x"][k] for k in range(start,start+terms)) for i in range(actual))
                    return ref().encode(data,strength,parent)
                oracle=FixtureOracle(profile,seeds,build,on);reconstruction={}
                nodes=list(reconstruct_nodes(iter(events),profile,oracle,reconstruction,include_omitted=True))
                checked=check_trial(on,profile,iter(nodes),clean,reconstruction)
                if not p:assert all(q["exact"] for q in checked["metrics"].values())
                if p in (0.,1.):
                    if graph=="exp31_02_legacy_v1":
                        trace=[]
                        for e in nodes:
                            trace.append(dict(policy=e["policy"],kind="checked_leaf" if e["level"]==0 else "checked_upper_root",first=e["first"],
                                start=e["start"],terms=e["terms"],level=e["level"],before=e["children_committed"],raw=e["raw"],
                                clean=e["clean_evaluation_only"],published=e["committed"],decoder_state=e["decoder_state"],
                                unmaterializable=e["unmaterializable"],widths=e["widths"]))
                        literal_record=dict(on,fixture=f,trace=trace)
                        ref().endpoint_attempt_reference(literal_record,profile|dict(reduction=profile["schedule"]))
                        assert on["outputs"]==endpoint_panels[t,p]["outputs"]
                    else:
                        endpoint_panels[t,p]=on
                        expected=ref().wx_field_counts(8,profile["N"],profile["schedule"])
                        for name,value in expected.items():assert on["policy_costs"]["M0"][name]==value*profile["M"]
                tests.append(dict(profile=profile,**{k:v for k,v in checked.items() if k!="metrics"}))
                task,scanned=scan_control(out/f"case_{index:03d}_on",build,scanner);scanner_controls.append(scanned)
                if p==1. and t==1 and graph=="canonical_full_tree_v1":negative_task=task
    # Canonical DATA/M0 invariance across both check group and cut placement.
    for strength,g,L in ((t,g,L) for t in (1,2,3) for g in (2,4,8) for L in (1,2,4,8,16)):
            profile=base|dict(M=8,N=16,g=g,L=L,t=strength,p=.001,trace=False)
            row,events,_=_run_control(backend,build,out/f"invariance_t{strength}_g{g}_L{L}",profile,seeds,False,False)
            snapshot={key:row[key]["M0"] for key in ("outputs","counters","policy_costs","fault_stream_hashes")}
            descriptor=backend.graph_descriptor(profile,build)["canonical_M0_graph_sha256"]
            if panels:assert snapshot==next(iter(panels.values()))["snapshot"] and descriptor==next(iter(panels.values()))["graph"]
            panels[strength,g,L]=dict(snapshot=snapshot,graph=descriptor)
    codec_pairs=[]
    for strength in (1,2,3):
        profile=base|dict(t=strength,p=.001,event_codec="full_v1")
        full,full_events,_=_run_control(backend,build,out/f"codec_t{strength}_full",profile,seeds,True,True)
        compact_profile=profile|dict(event_codec="state_delta_v1")
        compact,compact_events,_=_run_control(backend,build,out/f"codec_t{strength}_compact",compact_profile,seeds,True,True)
        for key in ("outputs","gold","seeds","fixture_W_hash","fixture_x_hash","counters","policy_costs","fault_stream_hashes","attribution"):
            assert full[key]==compact[key]
        a={};b={};oracle=FixtureOracle(profile,seeds,build,full)
        full_nodes=list(reconstruct_nodes(iter(full_events),profile,oracle,a,include_omitted=True))
        compact_nodes=list(reconstruct_nodes(iter(compact_events),compact_profile,oracle,b,include_omitted=True))
        assert len(full_nodes)==len(compact_nodes)
        ignored={"profile_id","omitted_PASS"}
        for left,right in zip(full_nodes,compact_nodes):assert {k:v for k,v in left.items() if k not in ignored}=={k:v for k,v in right.items() if k not in ignored}
        check_trial(full,profile,iter(full_nodes),oracle.intended,a)
        check_trial(compact,compact_profile,iter(compact_nodes),oracle.intended,b)
        codec_pairs.append(dict(t=strength,all_reconstructed_nodes=len(full_nodes),full_saved=len(full_events),compact_saved=len(compact_events),status="PASS"))
    root_only=root_only_controls(backend,build,out,seeds)
    backend.verify_build(build)
    scanner_negatives=scanner_negative_controls(negative_task)
    large=[];large_fixture=None
    for strength,group,L in (((1,8,4),(2,8,4),(3,4,2)) if include_large else ()):
        profile=base|dict(M=4096,N=4096,t=strength,g=group,L=L,p=0.,trace=False,event_codec="state_delta_v1")
        folder=out/"large_controls"/f"canonical_t{strength}_g{group}_L{L}"
        cfg=dict(job_id=folder.name,producer_id=folder.name,chunk_id=folder.name,profile=profile,stage="validation",
            seed_namespace="EXP1101-fixed-healthy4K-controls",trial_ids=[7],seeds=[seeds],policies=["M0","M1","P0"],
            events_enabled=False,attribution_vectors=True,timeout_seconds=300,max_output_bytes=32*1024**2)
        result=backend.run_chunk(cfg,folder,build);assert result["status"]=="DONE"
        row=next(records(folder/result["trial_file"]));assert all(v==row["gold"] for v in row["outputs"].values())
        assert not list(event_records(folder/result["events_file"],cfg,folder/"config.json",build))
        oracle=FixtureOracle(profile,seeds,build,row)
        identity=(row["fixture_W_hash"],row["fixture_x_hash"],row["gold"])
        if large_fixture is None:large_fixture=identity
        else:assert identity==large_fixture
        checked=check_trial(row,profile,iter(()))
        large.append(dict(profile=profile,independent_input_and_gold=oracle.receipt,raw_sha256=result["raw_sha256"],
                          source= str(folder),**{k:v for k,v in checked.items() if k!="metrics"}))
    backend.verify_build(build)
    memory_gate=large_memory_control(out) if include_large else dict(status="DEFERRED_TO_OFFICIAL_LAUNCH",new_MC_samples=0)
    receipt=dict(status="PASS",independent_code_table=table,explicit_MAJ_site_controls=primitives,all_code_materialization_controls=closure_controls,root_only_checkpoint_controls=root_only,bounded4K_stream_gate=memory_gate,reference=controls,codec_reference_controls=codec_controls,codec_full_compact_pairs=codec_pairs,actual_tuple_controls=len(cases)+1,
        paired_event_on_off_profiles=len(tests),whole_attempt_controls=tests,canonical_M0_invariance_panels=len(panels),
        canonical_M0_graph_sha256=next(iter(panels.values()))["graph"],new_independent_MC_samples=0,
        large_healthy_controls=large,large_fixture_scope="one shared original healthy fixture checked across3codes; not3statisticaldraws",
        independent_trace_scanner=scanner,scanner_controls=scanner_controls,scanner_negative_controls=scanner_negatives,
        independent_input_hash=dict(source_sha256=sha(HERE/"fast_hash.cpp"),binary_sha256=sha(Path(build["binary"]).parent/"independent_hash.so")),
        source_sha256={str(p.relative_to(CAMPAIGN)):sha(p) for p in HERE.iterdir() if p.suffix in (".py",".cpp")},build_source_signature=build["source_signature"],
        elapsed_seconds=time.monotonic()-started)
    (out/"validation_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    return receipt


def primitive_controls(build,out):
    """Actual field primitives versus separate addressed destructive MAJ cells."""
    source=HERE/'primitive_probe.cpp';binary=Path(build['binary']).parent/'independent_primitive_probe'
    marker=binary.with_suffix('.source_sha256');signature=sha(source)+build['source_signature']
    if not binary.exists() or not marker.exists() or marker.read_text()!=signature:
        p=subprocess.run(['g++','-std=c++17','-O3',str(source),'-o',str(binary)],capture_output=True,text=True,timeout=90)
        assert p.returncode==0,p.stderr;marker.write_text(signature)
    cases=[]
    for bits,values,x in ((8,[-128],[127]),(8,[127,-128,11],[-128,127,-37]),(19,[-262144,262143,17],[-128,127,0]),(31,[-1073741824,1073741823],[-1,127])):
        clean=ref().LiteralRows();clean.full_segment(values,x,bits)
        sites=[(),(0,),(bits-1,),(bits,),(clean.counts['MAJ']-1,),(0,bits,clean.counts['MAJ']-1)]
        if bits==8 and len(values)==1:sites=list(dict.fromkeys(sites+[(i,) for i in range(clean.counts['MAJ'])]))
        for chosen in sites:
            machine=ref().LiteralRows(chosen);expected=machine.full_segment(values,x,bits)
            for scalar in (0,1):cases.append((bits,values,x,chosen,scalar,expected,machine.counts['MAJ']))
    lines=[' '.join(map(str,[b,len(w),len(sites),scalar,*w,*x,*sites])) for b,w,x,sites,scalar,_,_ in cases]
    got=subprocess.run([str(binary)],input='\n'.join(lines)+'\n',capture_output=True,text=True,check=True,timeout=30)
    rows=[json.loads(line) for line in got.stdout.splitlines()];assert len(rows)==len(cases)
    for row,(_,_,_,sites,_,expected,MAJ) in zip(rows,cases):assert row==dict(output=expected,MAJ=MAJ,faults=len(sites)),(row,expected)
    return dict(status='PASS',cases=len(cases),all_sites_one_signed_product=True,scalar_and_optimized=True,selected_source_widths=[8,19,31],reference='independent addressed destructive MAJ/NOT/copy cells',probe_source_sha256=sha(source),probe_binary_sha256=sha(binary),new_MC_samples=0)


def large_memory_control(out):
    """One PREDECLARED old4K trace, read-only. No producer or new fault sample."""
    import resource
    from timing.packed import load_events,ServiceEvents
    old=CAMPAIGN.parent/'runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900'
    planned=load(old/'pilot/plan.json')
    job=next(j for j in planned['jobs'] if j['profile']['t']==3 and j['profile']['g']==2 and j['profile']['L']==2 and j['profile']['p']==2.6e-6)
    folder=next(p for p in sorted((old/'pilot/jobs').iterdir()) if (p/'config.json').is_file() and load(p/'config.json')['job_id']==job['job_id'] and load(p/'config.json')['trial_ids'][0]==0)
    cfg=load(folder/'config.json');result=load(folder/'result.json');event=folder/result['events_file'];before=sha(event);started=time.monotonic()
    values=load_events(event,[0],cfg['profile']);assert set(values)=={0} and isinstance(values[0],ServiceEvents)
    packed_bytes=sum(__import__('sys').getsizeof(v.words) for v in values.values());assert packed_bytes<128*1024**2
    assert sha(event)==before
    receipt=dict(status='PASS',source_chunk=str(folder),source_event_sha256=before,selected_trial_ids=[0],scope='immutable predecessor TECg2L2/highp4K memory control only; not new other-p sampling or quality evidence',packed_service_records=len(values[0]),packed_bytes=packed_bytes,max_packed_bytes=128*1024**2,peak_process_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,elapsed_seconds=time.monotonic()-started,new_MC_samples=0)
    (Path(out)/'bounded4K_stream_control.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def boundary_cases():
    cases=[]
    for t,parents in ((1,(2,4,8,16,32,64)),(2,(2,4,8,16,32,64)),(3,(2,4,8))):
        for g in parents:
            widths=[b+20 for b in ref().role_widths(g,t,g)];zero=(0,)*(g+2*t)
            cases.append((g,t,g,list(zero),dict(status='PASS',published=zero,changed=())))
            for pos,bits in enumerate(widths):
                for error in (-(1<<(bits-1)),(1<<(bits-1))-1):
                    raw=list(zero);raw[pos]=error
                    cases.append((g,t,g,raw,dict(status='CORRECTED',published=zero,changed=(pos,))))
            if t>=2:
                for support in ((0,1),(g,g+1),(0,g+2*t-1)):
                    raw=list(zero)
                    for j,pos in enumerate(support):raw[pos]=-(1<<(widths[pos]-1)) if not j else (1<<(widths[pos]-1))-1
                    # Independent Fraction/RREF checks this same exact syndrome.
                    d=decode(raw,g,t,g);assert d['status']=='CORRECTED' and d['published']==zero
                    cases.append((g,t,g,raw,d))
    return cases


def native_closure_controls(build):
    cases=[]
    for t,parents in ((1,(2,4,8,16,32,64)),(2,(2,4,8,16,32,64)),(3,(2,4,8))):
        for g in parents:
            data=(1<<27,)+(0,)*(g-1);candidate=ref().encode(data,t,g);raw=list(candidate);raw[0]-=1
            widths=[b+20 for b in ref().role_widths(g,t,g)]
            assert all(-(1<<(b-1))<=x<(1<<(b-1)) for x,b in zip(raw,widths))
            expected,published,overflow=commit(raw,widths,g,t,g)
            assert expected['status']=='CORRECTED' and expected['published']==candidate and overflow and published==tuple(raw)
            cases.append((g,t,raw,widths,candidate))
    lines=[' '.join(map(str,[g,t,g,*raw,*widths])) for g,t,raw,widths,_ in cases]
    actual=subprocess.run([build['binary'],build['code_table'],'materialize'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True,timeout=30)
    rows=[json.loads(line) for line in actual.stdout.splitlines()];assert len(rows)==len(cases)
    for row,(_,_,raw,_,candidate) in zip(rows,cases):assert row['raw']==row['published']==raw and row['state']==1 and row['unmaterializable'] and tuple(row['candidate'])==candidate
    return dict(status='PASS',physical_received_implied_out_of_range=len(cases),all_supported_matrices=True,whole_raw_fallback=True,no_partial_commit=True,new_MC_samples=0)


def root_only_controls(backend,build,out,seeds):
    from .codec import FixtureOracle,reconstruct_nodes
    results=[]
    for strength in (1,2,3):
        for probability in (0.,1.):
            profile=dict(architecture='wx_pud_hierarchical_checked_tree',schedule='balanced_tree_growing_level_width',M=5,N=16,g=4,t=strength,L=16,B=0,p=probability,input_family='synthetic_fullrange',graph_version='canonical_full_tree_v1',trace=True)
            row,events,result=_run_control(backend,build,Path(out)/f'root_only_t{strength}_p{int(probability)}',profile,seeds,True,True)
            oracle=FixtureOracle(profile,seeds,build,row);reconstruction={};nodes=list(reconstruct_nodes(iter(events),profile,oracle,reconstruction,include_omitted=True))
            check_trial(row,profile,iter(nodes),oracle.intended,reconstruction)
            trace=[dict(policy=e['policy'],kind='checked_leaf',first=e['first'],start=e['start'],terms=e['terms'],level=e['level'],before=e['children_committed'],raw=e['raw'],clean=e['clean_evaluation_only'],published=e['committed'],decoder_state=e['decoder_state'],unmaterializable=e['unmaterializable'],widths=e['widths']) for e in nodes]
            checked=ref().endpoint_attempt_reference(dict(row,fixture=row['validation_fixture'],trace=trace),profile|dict(reduction=profile['schedule']))
            results.append(dict(t=strength,p=probability,root_is_first_and_only_checkpoint=True,independent_destructive_MAJ_literal=checked))
    return dict(status='PASS',profiles=results,new_MC_samples=0)
