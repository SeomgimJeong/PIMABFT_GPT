"""Independent lossless delta-state reconstruction, never replaying MAJ draws.

Healthy intended bottom values come from original INT8 W/x and NumPy int64.
All raw changes are supplied by recorded eta; candidate patches and commit aliases
are then applied on actual inherited child errors. Ordinary omitted PASS nodes
have zero local innovation. Affected PASS ancestors are followed explicitly.
"""
from collections import defaultdict
from pathlib import Path
import ctypes
import hashlib
import json
import subprocess

from .reference import ref,add,subtract


def prepare_hash(build_dir):
    source=Path(__file__).with_name("fast_hash.cpp");target=Path(build_dir)/"independent_hash.so"
    signature=hashlib.sha256(source.read_bytes()).hexdigest();marker=target.with_suffix(".source_sha256")
    if not target.exists() or not marker.exists() or marker.read_text()!=signature:
        subprocess.run(["g++","-std=c++17","-O3","-shared","-fPIC",str(source),"-o",str(target)],check=True,capture_output=True,timeout=60)
        marker.write_text(signature)
    library=ctypes.CDLL(str(target.resolve()));fn=library.independent_fnv1a64;fn.argtypes=[ctypes.c_void_p,ctypes.c_size_t];fn.restype=ctypes.c_uint64
    for data in (b"",b"a",bytes(range(256)),b"\xff\x80\x00"):
        assert format(fn(data,len(data)),"x")==ref().fnv1a64(data)
    return fn


class FixtureOracle:
    def __init__(self,profile,seeds,build,record=None):
        import numpy as np
        from src import backend
        self.profile=profile;self.M=int(profile["M"]);self.N=int(profile["N"])
        self.trial_id=record.get("trial_id",0) if record is not None else 0
        data=backend.fixture_bytes(profile,seeds,build);assert len(data)==self.M*self.N+self.N
        self.data=data;self.Wraw=data[:self.M*self.N];self.xraw=data[self.M*self.N:]
        fn=prepare_hash(Path(build["binary"]).parent)
        self.W_hash=format(fn(self.Wraw,len(self.Wraw)),"x");self.x_hash=format(fn(self.xraw,len(self.xraw)),"x")
        if record is not None:
            assert self.W_hash==record["fixture_W_hash"] and self.x_hash==record["fixture_x_hash"]
        self.W=np.frombuffer(self.Wraw,dtype=np.int8).reshape(self.N,self.M)
        self.x=np.frombuffer(self.xraw,dtype=np.int8).astype(np.int64)
        assert self.N*16384<2**62
        self.prefix=np.empty((self.N+1,self.M),dtype=np.int64);self.prefix[0]=0
        for start in range(0,self.N,128):
            end=min(self.N,start+128)
            np.cumsum(self.W[start:end].astype(np.int64)*self.x[start:end,None],axis=0,out=self.prefix[start+1:end+1])
            self.prefix[start+1:end+1]+=self.prefix[start]
        self.gold=[int(v) for v in self.prefix[-1]]
        if record is not None:assert self.gold==record["gold"]
        self.receipt=dict(W_hash=self.W_hash,x_hash=self.x_hash,W_sha256=hashlib.sha256(self.Wraw).hexdigest(),
                          x_sha256=hashlib.sha256(self.xraw).hexdigest(),coordinates=self.M,
                          healthy_input_bound=self.N*16384,no_MAJ_sampler_invoked=True)

    def intended(self,first,start,terms,g,t,parent):
        data=tuple(int(v) for v in self.prefix[start+terms,first:first+g]-self.prefix[start,first:first+g])
        return ref().encode(data,t,parent) if t else data


def _identity(first,start,terms):return f"g{first}:n{start}:{terms}"


def _parse(record,profile):
    if record["record_type"]=="event":return record
    assert record["record_type"]=="state_delta_event"
    v=record["v"];assert len(v)==10 and all(type(x) is int for x in v)
    trial,policy,first,start,terms,level,state,steps,flags,F=v
    assert policy in (0,1) and flags&~15==0 and min(first,start,steps,F)>=0
    g=min(profile["g"],profile["M"]-first);roles=g+2*profile["t"]
    for key in ("eta","patch"):
        values=record[key]
        assert all(len(p)==2 and type(p[0]) is int and type(p[1]) is int and 0<=p[0]<roles and p[1] for p in values)
        assert [p[0] for p in values]==sorted(set(p[0] for p in values))
    return dict(record_type="event",trial_id=trial,policy=("M1","P0")[policy],first=first,start=start,terms=terms,level=level,
                node_id=_identity(first,start,terms),decoder_state=state,solver_steps=steps,
                full_commit=bool(flags&1),unmaterializable=bool(flags&2),alarm=bool(flags&4),diagnostic_only=bool(flags&8),
                eta_sparse=record["eta"],candidate_patch_sparse=record["patch"],syndrome=record["syndrome"],local_F=F,event_codec="state_delta_v1")


def _work(profile,bits,node,F,full):
    from .independent import canonical
    counts=dict(MAJ=0,COPY=0,NOT=0,INIT=0)
    for b in bits:
        if not node["child_ids"]:
            local=ref().wx_field_counts(b,node["terms"],"balanced_tree_growing_level_width")
            if profile.get("graph_version","canonical_full_tree_v1")=="canonical_full_tree_v1" and node["start"]:
                local["INIT"]-=1
        else:
            width=b+8+(node["terms"]-1).bit_length();local=dict(MAJ=3*width,COPY=8*width,NOT=2*width,INIT=10*width+1)
        for key,value in local.items():counts[key]+=value
    widths=[b+8+(node["terms"]-1).bit_length() for b in bits]
    counts.update(faults=F,normal_terms=(len(bits)-2*profile["t"])*2*profile["t"],capture_bits=sum(widths),
                  capture_bytes=sum((b+7)//8 for b in widths),feedback_bits=sum(widths) if full else 0,
                  feedback_bytes=sum((b+7)//8 for b in widths) if full else 0)
    return counts


def reconstruct_nodes(events,profile,oracle,receipt=None,include_omitted=False):
    """Reconstruct one trial group-at-a-time, independently of src.events.

    Only saved nodes plus their ancestors need evaluation. Omitted healthy
    branches contribute their intended source state; omitted affected PASS
    ancestors contribute the exact sum of their actual children, including
    valid-wrong codewords. No intended state replaces recorded innovation.
    """
    from .independent import geometry,canonical
    receipt={} if receipt is None else receipt;M,N,parent,t=(profile[k] for k in ("M","N","g","t"))
    receipt["root_outputs"]={label:oracle.gold[:] for label in ("M1","P0")};receipt["saved_events"]=0
    receipt["implicit_affected_PASS"]=0;buffer=[];prior_first=None;processed=set()
    profile_id=hashlib.sha256(canonical(profile).encode()).hexdigest()[:16]

    def group(rows,first_override=None):
        first=rows[0]["first"] if rows else first_override;g=min(parent,M-first);roles=g+2*t;zero=(0,)*roles;bits=ref().role_widths(g,t,parent)
        processed.add(first)
        dag=geometry(N,profile["L"],first);ordered={key:i for i,key in enumerate(dag)};saved={};last={}
        for e in rows:
            if "profile_id" in e:assert e["profile_id"]==profile_id
            key=(e["policy"],e["node_id"]);assert key not in saved;saved[key]=e
            assert ordered[e["node_id"]]>last.get(e["policy"],-1);last[e["policy"]]=ordered[e["node_id"]]
        affected=defaultdict(set)
        for policy,node_id in saved:
            while node_id:
                affected[policy].add(node_id);node_id=dag[node_id]["parent_id"]
        if include_omitted:
            for policy in ("M1","P0"):affected[policy]=set(dag)
        errors={"M1":{},"P0":{}};states={"M1":{},"P0":{}}
        for node_id,node in dag.items():
            for policy in ("M1","P0"):
                if node_id not in affected[policy]:continue
                event=saved.get((policy,node_id));clean=oracle.intended(first,node["start"],node["terms"],g,t,parent)
                inherited_error=add(*(errors[policy].get(child,zero) for child in node["child_ids"])) if node["child_ids"] else zero
                inherited=add(clean,inherited_error)
                children=[]
                for child_id in node["child_ids"]:
                    child=dag[child_id];child_clean=oracle.intended(first,child["start"],child["terms"],g,t,parent)
                    children.extend(add(child_clean,errors[policy].get(child_id,zero)))
                if event is None:
                    raw=candidate=published=inherited;F=0;state=-1 if policy=="M1" else 0;full=overflow=False;steps=0
                    omitted=True;eta=zero
                elif event.get("event_codec")=="state_delta_v1":
                    raw=list(inherited)
                    for field,value in event["eta_sparse"]:raw[field]+=value
                    raw=tuple(raw);candidate=list(raw)
                    for field,value in event["candidate_patch_sparse"]:candidate[field]+=value
                    candidate=tuple(candidate);full=event["full_commit"];published=candidate if full else raw
                    F=event["local_F"];state=event["decoder_state"];overflow=event["unmaterializable"];steps=event["solver_steps"];omitted=False
                    eta=subtract(raw,inherited)
                else:
                    raw,candidate,published=map(tuple,(event["raw"],event["candidate"],event["committed"]))
                    if "clean_evaluation_only" in event:assert tuple(event["clean_evaluation_only"])==clean
                    if "children_committed" in event:assert event["children_committed"]==children
                    F=event["local_work"]["faults"];state=event["decoder_state"];overflow=event["unmaterializable"]
                    full=event["full_commit"];steps=event["solver_steps"];omitted=False;eta=subtract(raw,inherited)
                syndrome=ref().syndrome(raw,g,t,parent)
                if event is None:assert not any(syndrome),"omitted PASS has a nonzero syndrome"
                else:assert tuple(event["syndrome"])==syndrome
                changed=[i for i,(a,b) in enumerate(zip(raw,candidate)) if a!=b]
                committed_changed=[i for i,(a,b) in enumerate(zip(raw,published)) if a!=b]
                widths=[b+8+(node["terms"]-1).bit_length() for b in bits]
                work=_work(profile,bits,node,F,full)
                if event is not None and "local_work" in event:assert event["local_work"]==work
                normalized=dict(record_type="event",trial_id=event["trial_id"] if event else oracle.trial_id,profile_id=profile_id,
                    policy=policy,node_id=node_id,**node,g=g,r=2*t,raw=list(raw),candidate=list(candidate),committed=list(published),
                    clean_evaluation_only=list(clean),children_committed=children,syndrome=list(syndrome),eta=list(eta),widths=widths,
                    decoder_state=state,solver_steps=steps,full_commit=full,unmaterializable=overflow,alarm=any(syndrome),diagnostic_only=not any(syndrome),
                    changed_fields=changed,committed_changed_fields=committed_changed,
                    candidate_changed_DATA_fields=[i for i in changed if i<g],candidate_changed_CHECK_fields=[i for i in changed if i>=g],
                    changed_DATA_fields=[i for i in committed_changed if i<g],changed_CHECK_fields=[i for i in committed_changed if i>=g],
                    local_work=work,omitted_PASS=omitted)
                if event is not None:
                    for name in ("decoder_state","solver_steps","full_commit","unmaterializable","diagnostic_only"):
                        assert normalized[name]==event[name]
                    receipt["saved_events"]+=1
                else:receipt["implicit_affected_PASS"]+=1
                errors[policy][node_id]=subtract(published,clean);states[policy][node_id]=published
                yield normalized
        root_id=_identity(first,0,N)
        for policy in ("M1","P0"):
            root_clean=oracle.intended(first,0,N,g,t,parent)
            root=add(root_clean,errors[policy].get(root_id,zero))
            receipt["root_outputs"][policy][first:first+g]=root[:g]

    for raw_event in events:
        e=_parse(raw_event,profile)
        if prior_first is not None and e["first"]!=prior_first:
            assert e["first"]>prior_first;yield from group(buffer);buffer=[]
        prior_first=e["first"];buffer.append(e)
    if buffer:yield from group(buffer)
    if include_omitted:
        for first in range(0,M,parent):
            if first not in processed:yield from group([],first)
    receipt["status"]="PASS"


def reference_witnesses():
    """Tuple-coordinate codec controls, not physical MAJ reachability tests."""
    from .reference import reference_controls,decode
    c=reference_controls()["controls"];results=[]
    for name in ("check_only_DUE_parent_miscorrection","DUE_healing_lost_by_bypass","inherited_valid_wrong_PASS","local_repair_wrong_baseline","PASS_heals_inherited_error"):
        intended=tuple(c["inherited_valid_wrong_PASS"]["intended"] if name=="PASS_heals_inherited_error" else c[name]["intended"])
        parent_data=intended[:8];leaf=ref().encode(tuple(x//2 for x in parent_data),1)
        if name in ("check_only_DUE_parent_miscorrection","DUE_healing_lost_by_bypass"):
            children=(tuple(c[name]["childA"]),tuple(c[name]["childB"]));parent_eta=(0,)*10
        elif name=="PASS_heals_inherited_error":
            children=(add(leaf,(1,1)+(0,)*8),add(leaf,(3,-1)+(0,)*8));parent_eta=(-4,)+(0,)*9
        else:
            wrong=ref().encode((0,0,0,0,1,0,0,0),1);children=(add(leaf,wrong),leaf)
            parent_eta=(2,)+(0,)*9 if name=="local_repair_wrong_baseline" else (0,)*10
        events=[];committed=[]
        for start,raw in enumerate(children):
            d=decode(raw);published=d["published"];committed.append(published)
            eta=subtract(raw,leaf);patch=subtract(published,raw)
            state={"PASS":0,"CORRECTED":1,"DUE":2}[d["status"]];s=ref().syndrome(raw,8,1)
            flags=(1 if state==1 else 0)|(4 if any(s) else 8)
            if any(s) or any(eta):events.append(dict(record_type="state_delta_event",v=[0,1,0,start,1,0,state,0,flags,0],
                eta=[[i,v] for i,v in enumerate(eta) if v],patch=[[i,v] for i,v in enumerate(patch) if v],syndrome=list(s)))
        raw=add(*committed,parent_eta);d=decode(raw);expected=d["published"];s=ref().syndrome(raw,8,1);state={"PASS":0,"CORRECTED":1,"DUE":2}[d["status"]]
        patch=subtract(expected,raw);flags=(1 if state==1 else 0)|(4 if any(s) else 8)
        if any(s) or any(parent_eta):events.append(dict(record_type="state_delta_event",v=[0,1,0,0,2,1,state,0,flags,0],
            eta=[[i,v] for i,v in enumerate(parent_eta) if v],patch=[[i,v] for i,v in enumerate(patch) if v],syndrome=list(s)))
        class Oracle:
            M=8;N=2;trial_id=0;gold=list(parent_data)
            def intended(self,first,start,terms,g,t,parent):return leaf if terms==1 else intended
        profile=dict(M=8,N=2,g=8,t=1,L=1,graph_version="canonical_full_tree_v1")
        receipt={};nodes=list(reconstruct_nodes(iter(events),profile,Oracle(),receipt,include_omitted=True))
        root=next(x for x in nodes if x["policy"]=="P0" and x["terms"]==2)
        assert tuple(root["raw"])==raw and tuple(root["candidate"])==expected and tuple(root["committed"])==expected
        assert receipt["root_outputs"]["P0"]==list(expected[:8])
        if name=="inherited_valid_wrong_PASS":assert root["omitted_PASS"] and root["committed"]!=list(intended)
        if name=="PASS_heals_inherited_error":assert not root["omitted_PASS"] and root["committed"]==list(intended)
        results.append(dict(name=name,status="PASS",saved_events=len(events),implicit_root=root["omitted_PASS"],root_DATA_error=list(subtract(expected[:8],intended[:8]))))
    return dict(status="PASS",scope="declared tuple-coordinate injections only; no MAJ reachability/frequency claim",witnesses=results)
