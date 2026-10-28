"""Frozen-schedule PuM MAJ fault execution and exact moment-code decoding.

Execution is an explicit scalar bitline model, accelerated by the checked-in
C++ row interpreter. It is PuD_PROXY, not native MAT timing. Normal bank
decoder/commit and original source are declared protected. All numeric segments
are executed even after a DUE, keeping first-attempt N fixed; publication is
withheld if any segment is DUE. No PIEC replay is performed.
"""
from collections import Counter
import csv
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import random
import subprocess
import tempfile
import time

from codes.exact import decode, source_widths
from codes import systematic_rs
from pum.primitive_rows import dot_counts

HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent
CACHE=BASE/"build"/"pum"


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _json(path,value):
    Path(path).write_text(json.dumps(value,indent=2)+"\n")


def build(sanitized=False):
    source=HERE/"kernel.cpp"
    flags=["-std=c++17","-O1" if sanitized else "-O3","-Wall","-Wextra","-Werror"]
    if sanitized:
        flags += ["-fsanitize=undefined","-fno-sanitize-recover=all","-D_GLIBCXX_ASSERTIONS"]
    compiler=subprocess.check_output(["g++","--version"],text=True).splitlines()[0]
    key=hashlib.sha256(json.dumps([_sha(source),flags,compiler]).encode()).hexdigest()[:20]
    folder=CACHE/key
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/".lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        binary=folder/"kernel"
        receipt=folder/"build.json"
        if not binary.exists() or not receipt.exists():
            command=["g++",*flags,str(source),"-o",str(binary)]
            result=subprocess.run(command,text=True,capture_output=True,timeout=180)
            (folder/"compiler.log").write_text(result.stdout+result.stderr)
            result.check_returncode()
            _json(receipt,dict(compiler=compiler,command=command,source_sha256=_sha(source),binary_sha256=_sha(binary)))
    return binary,json.loads(receipt.read_text())


def normalized(spec):
    G=int(spec.get("G",4))
    K=int(spec.get("K",16))
    M=int(spec.get("M",G))
    m=spec.get("m",4)
    m=K if m in ("final","final_only",None) else min(K,int(m))
    scheme=spec.get("scheme",spec.get("arm","MP"))
    t=0 if scheme=="M0" else int(spec.get("t",1))
    r=0 if scheme=="M0" else int(spec.get("r",2*t))
    if G<1 or M<1 or K<1 or m<1:
        raise ValueError("positive geometry")
    if t and (t not in (1,2,3,4) or r<2*t):
        raise ValueError("t1..4, r>=2t")
    if int(spec.get("width",8))!=8:
        raise ValueError("This source W/x INT8 contract supports width8 only")
    code_family=spec.get("code_family","moment")
    if code_family not in ("moment","systematic_rs_integer"):
        raise ValueError("unsupported exact code family")
    return dict(G=G,K=K,M=M,m=m,t=t,r=r,scheme=scheme,
                seed=int(spec.get("seed",20261027)),family=spec.get("input_family",spec.get("fixture","dense")),
                uniform_source_width=bool(spec.get("uniform_source_width",spec.get("pad_to_max_width",
                    spec.get("layout","")=="uniform_mat"))),code_family=code_family)


def fixture(config):
    rng=random.Random(config["seed"])
    M,K=config["M"],config["K"]
    family=config["family"]
    W=[[rng.randrange(-128,128) for _ in range(K)] for _ in range(M)]
    x=[rng.randrange(-128,128) for _ in range(K)]
    if family in ("sparse","sparse90"):
        x=[0 if rng.random()<0.9 else v for v in x]
    elif family in ("high","alternating","high_magnitude"):
        W=[[127 if (i+k)%2 else -128 for k in range(K)] for i in range(M)]
        x=[-128 if k%2 else 127 for k in range(K)]
    elif family in ("one_hot","onehot"):
        x=[1]+[0]*(K-1)
    elif family not in ("dense","random"):
        raise ValueError("unknown fixture "+str(family))
    return W,x


def _run_kernel(binary,template,site_lists,folder):
    sites=folder/"fault_sites.txt"
    output=folder/"observations.txt"
    with sites.open("w") as stream:
        stream.write(str(len(site_lists))+"\n")
        for row in site_lists:
            stream.write(str(len(row))+" "+" ".join(map(str,row))+"\n")
    command=[str(binary),str(template/"input.txt"),str(output),str(sites)]
    result=subprocess.run(command,text=True,capture_output=True,timeout=300)
    if result.returncode:
        raise RuntimeError("PuM kernel failed: "+result.stderr)
    rows=[]
    for line in output.read_text().splitlines():
        row=list(map(int,line.split()))
        rows.append(dict(index=row[0],MAJ=row[1],COPY=row[2],NOT=row[3],INIT=row[4],F=row[5],observed=row[6:]))
    if len(rows)!=len(site_lists):
        raise AssertionError("kernel trial denominator")
    return rows,command


def build_template(spec):
    config=normalized(spec)
    binary,compiler=build(bool(spec.get("sanitized",False)))
    source_hashes={str(p.relative_to(BASE)):_sha(p) for p in (
        HERE/"experiment.py",HERE/"primitive_rows.py",HERE/"kernel.cpp",HERE.parent/"codes/exact.py",HERE.parent/"codes/systematic_rs.py")}
    key=hashlib.sha256(json.dumps([config,compiler["binary_sha256"],source_hashes],sort_keys=True).encode()).hexdigest()[:24]
    folder=CACHE/"templates"/key
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/".lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        receipt=folder/"template.json"
        if receipt.exists():
            return json.loads(receipt.read_text())
        W,x=fixture(config)
        G,r,M,K,m=(config[k] for k in ("G","r","M","K","m"))
        widths,bounds=(systematic_rs.source_widths(G,r) if config["code_family"]=="systematic_rs_integer" else source_widths(G,r))
        dots=[]
        checkpoints=[]
        total=Counter()
        for start in range(0,K,m):
            end=min(K,start+m)
            for first in range(0,M,G):
                actual=min(G,M-first)
                matrix=[W[first+i][start:end] for i in range(actual)]
                c=(systematic_rs.coefficients(actual,r) if config["code_family"]=="systematic_rs_integer" else
                   tuple(tuple((i+1)**a for i in range(actual)) for a in range(r)))
                checks=[[sum(c[a][i]*matrix[i][k] for i in range(actual)) for k in range(end-start)] for a in range(r)]
                sources=matrix+checks
                checkpoint=dict(index=len(checkpoints),K_start=start,K_end=end,group_start=first,G=actual,
                    dot_start=len(dots),site_start=total["MAJ"],golden=[],role="numeric_prefix_segment_fresh_reset")
                for i,coefficients in enumerate(sources):
                    bits=8 if i<actual else widths[G+i-actual]
                    if config["uniform_source_width"]:
                        bits=max(widths)
                    counts=dot_counts(bits,end-start)
                    dot=dict(bits=bits,role="data" if i<actual else "check",checkpoint=checkpoint["index"],coefficients=coefficients,x=x[start:end])
                    dots.append(dot)
                    checkpoint["golden"].append(sum(a*b for a,b in zip(coefficients,dot["x"])))
                    for name in ("MAJ","NOT","COPY"):
                        total[name]+=counts[name]
                checkpoint.update(dot_end=len(dots),site_end=total["MAJ"])
                checkpoints.append(checkpoint)
        with (folder/"input.txt").open("w") as stream:
            stream.write(str(len(dots))+"\n")
            for dot in dots:
                stream.write(f"{dot['bits']} {int(dot['role']=='check')} {dot['checkpoint']} {len(dot['x'])}\n")
                stream.write(" ".join(map(str,dot["coefficients"]))+"\n")
                stream.write(" ".join(map(str,dot["x"]))+"\n")
        # This is an execution, not a formula-only measurement: the compiled
        # interpreter must produce every exact golden result and actual count.
        with tempfile.TemporaryDirectory(dir=folder) as temporary:
            rows,command=_run_kernel(binary,folder,[[]],Path(temporary))
        clean=rows[0]
        expected=[value for cp in checkpoints for value in cp["golden"]]
        assert clean["observed"]==expected
        assert all(clean[name]==total[name] for name in ("MAJ","COPY","NOT"))
        result=dict(config=config,N=clean["MAJ"],N_unit="one_MAJ_one_active_bitline_sense_result",
            counts={name:clean[name] for name in ("MAJ","COPY","NOT","INIT")},
            counts_by_role={role:{name:sum(dot_counts(dot["bits"],len(dot["x"]))[name] for dot in dots if dot["role"]==role)
                                 for name in ("MAJ","COPY","NOT")} for role in ("data","check")},
            input_sha256=_sha(folder/"input.txt"),source_hashes=source_hashes,binary=str(binary),build=compiler,
            path=str(folder),checkpoints=checkpoints,source_signed_bits=widths,source_bounds=bounds,
            accumulator_bits=[dot_counts(dot["bits"],len(dot["x"]))["accumulator_bits"] for dot in dots],
            product_bits=[dot["bits"]+8 for dot in dots],
            fixture_W_sha256=hashlib.sha256(json.dumps(W).encode()).hexdigest(),
            fixture_x_sha256=hashlib.sha256(json.dumps(x).encode()).hexdigest(),
            golden_whole=[sum(a*b for a,b in zip(row,x)) for row in W],
            backend="PuD_PROXY_DESTRUCTIVE_SCALAR_BITLINE",arithmetic="finite full signed source bits; full n+8 products; finite accumulator bits; no overflow wrapping in healthy contract",
            nofault_exact=True,checkpoint_cap=len(checkpoints),fixed_schedule="all numeric segments execute even after DUE; publication withheld; no PIEC retry")
        _json(receipt,result)
        return result


def measure(spec):
    return build_template(spec)


def _ber_sites(rng,N,p):
    if not 0<=p<=1:
        raise ValueError("probability outside [0,1]")
    if p==0:
        return []
    if p==1:
        return list(range(N))
    # Geometric skipping is exactly independent Bernoulli sampling on a fixed
    # ordered set; unlike Poisson/fixed-rounded-Np it retains Binomial(N,p).
    result=[]
    index=-1
    denominator=math.log1p(-p)
    while True:
        index+=1+int(math.log1p(-rng.random())/denominator)
        if index>=N:
            return result
        result.append(index)


def run_job(spec,output_dir):
    started=time.monotonic()
    output=Path(output_dir)
    output.mkdir(parents=True,exist_ok=True)
    template=build_template(spec)
    config=template["config"]
    t,r=config["t"],config["r"]
    N=template["N"]
    trials=int(spec.get("trials",16))
    offset=int(spec.get("trial_offset",0))
    if trials<1:
        raise ValueError("positive trials")
    mode=spec.get("sampling_mode",spec.get("mode","fixed_f"))
    direct=mode in ("direct_mc","direct_iid","mc")
    f=int(spec.get("f",0))
    p=float(spec.get("p",0)) if direct else None
    if t>1 and config["G"]>8 and config["code_family"]=="moment" and ((direct and p>0) or (not direct and f>0)):
        raise ValueError("MOMENT_LARGE_G_DECODER_BLOCKED: nonzero-fault decoder bounded G<=8; p0 trace/precision/cost can still execute")
    if not direct and not 0<=f<=N:
        raise ValueError("f outside fixed trace")
    sites=[]
    for trial in range(offset,offset+trials):
        rng=random.Random((config["seed"]<<40)^trial^0x5049454350554d)
        sites.append(_ber_sites(rng,N,p) if direct else sorted(rng.sample(range(N),f)))
    with tempfile.TemporaryDirectory(dir=CACHE) as temporary:
        observations,command=_run_kernel(Path(template["binary"]),Path(template["path"]),sites,Path(temporary))
    counts=Counter()
    hist=Counter()
    witnesses=[]
    trace_limit=max(0,min(8,int(spec.get("trace_limit",8))))
    counts["trials"]=trials
    for trial,observation,fault_sites in zip(range(offset,offset+trials),observations,sites):
        assert observation["MAJ"]==N and observation["F"]==len(fault_sites)
        whole=[0]*config["M"]
        due=False
        correction=False
        checkpoint_records=[]
        counts["injected_faults_F"]+=len(fault_sites)
        for cp in template["checkpoints"]:
            g=cp["G"]
            received=observation["observed"][cp["dot_start"]:cp["dot_end"]]
            expected=cp["golden"]
            qd=sum(a!=b for a,b in zip(received[:g],expected[:g]))
            qc=sum(a!=b for a,b in zip(received[g:],expected[g:]))
            active=sum(cp["site_start"]<=s<cp["site_end"] for s in fault_sites)
            if t:
                decoder=systematic_rs.decode if config["code_family"]=="systematic_rs_integer" else decode
                status,published,locations=decoder(received,g,r,t)
            else:
                status,published,locations="PASS",received,()
            accepted=status!="DUE"
            restored=accepted and published==expected
            data_restored=accepted and published[:g]==expected[:g]
            counts["prewrong_data"]+=int(qd>0)
            counts["corrected_data_accepted"]+=int(qd>0 and data_restored)
            counts["prewrong_codeword"]+=int(qd+qc>0)
            counts["restored_codeword_accepted"]+=int(qd+qc>0 and restored)
            counts["checksum_only_wrong"]+=int(qd==0 and qc>0)
            counts["checksum_only_restored"]+=int(qd==0 and qc>0 and restored)
            counts["injected_any"]+=int(active>0)
            counts["masked_codeword"]+=int(active>0 and qd+qc==0)
            counts["checkpoints"]+=1
            counts["correction_symbols"]+=len(locations)
            hist[(active,qd,qc,status)]+=1
            due|=not accepted
            correction|=status=="CORRECTED"
            if accepted:
                for j,value in enumerate(published[:g]):
                    whole[cp["group_start"]+j]+=value
            if len(witnesses)<trace_limit and len(checkpoint_records)<8:
                checkpoint_records.append(dict(index=cp["index"],Q_data=qd,Q_check=qc,F=active,
                    status=status,received=received,published=published,changed=locations))
        exact=not due and whole==template["golden_whole"]
        outcome="DUE" if due else "exact_accepted" if exact else "wrong_accepted"
        counts[outcome]+=1
        counts["miscorrected_accepted"]+=int(outcome=="wrong_accepted" and correction)
        if len(witnesses)<trace_limit:
            witnesses.append(dict(trial_id=trial,p=p,stratum_f=None if direct else f,F=len(fault_sites),
                fault_sites=fault_sites[:16],fault_sites_sha256=hashlib.sha256(json.dumps(fault_sites).encode()).hexdigest(),
                outcome=outcome,golden_exact_match=exact,checkpoints=checkpoint_records))
    assert counts["exact_accepted"]+counts["DUE"]+counts["wrong_accepted"]==trials
    for name in ("exact_accepted","DUE","wrong_accepted","prewrong_data","corrected_data_accepted", "prewrong_codeword",
                 "restored_codeword_accepted","checksum_only_wrong","checksum_only_restored","injected_any","masked_codeword"):
        counts[name]+=0
    counts["due"]=counts["DUE"]
    result=dict(status="DONE",job_id=spec.get("job_id"),experiment_id=spec.get("experiment_id","EXP-20261027-03"),
        spec=spec,config=config,N=N,n_opportunities=N,sampling_mode="direct_iid" if direct else "fixed_f_uniform_subset",
        p=p,f=None if direct else f,trials=trials,checkpoint_cap=template["checkpoint_cap"],counts=dict(counts),
        q_histogram=[dict(F=k[0],Q_data=k[1],Q_check=k[2],status=k[3],count=v) for k,v in sorted(hist.items())],
        template_path=template["path"],template_input_sha256=template["input_sha256"],source_hashes=template["source_hashes"],
        binary_sha256=template["build"]["binary_sha256"],primitive_counts=template["counts"],
        backend=template["backend"],code_family=config["code_family"],T=0,PIEC_retries=0,host_wall_seconds=time.monotonic()-started,
        limitations=["PuD_PROXY scalar complete-bitline schedule, native MAT timing OPEN",
                     "bank verifier/commit/input/initial R protected; all numeric segments execute even after DUE",
                     "moment-code runtime decoder bounded to tiny G<=8 for t>=2; large moment DEC/TEC/QEC not certified"])
    while len(witnesses)>1 and len(json.dumps(witnesses))>60000:
        witnesses.pop()
    _json(output/"result.json",result)
    _json(output/"trial_witnesses.json",witnesses)
    with (output/"propagation.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=["F","Q_data","Q_check","status","count"],lineterminator="\n")
        writer.writeheader()
        writer.writerows(result["q_histogram"])
    return result
