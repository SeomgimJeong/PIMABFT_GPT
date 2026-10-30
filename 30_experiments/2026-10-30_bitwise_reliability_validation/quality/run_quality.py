#!/usr/bin/env python3
"""Exact-integer synthetic quality tests, NOT faultable-hardware verification.

Float64 BLAS multiplies integer operands; every partial sum is <2**53.
The observable certificate uses Python-integer squared norms, not floating
point threshold comparisons. Gold is exclusively an evaluator input.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
os.environ.setdefault('OMP_NUM_THREADS', '2')
import argparse, csv, hashlib, json, platform, time
from pathlib import Path
import numpy as np

SHAPES = [(256,256),(1024,1024),(4096,4096),(16384,4096),(4096,16384)]
SEED = 20261030
FAMILIES = ['fullrange','sparse90','one_lsb','smallscale','cancellation','aligned_positive','even_input']

def norm_sq(a):
    return sum(int(z)*int(z) for z in a)

def ratio(a, gold):
    d=norm_sq(gold)
    n=norm_sq(a-gold)
    return (n/d)**0.5 if d else (0.0 if n==0 else None)

def matmul_integer(W, X, absolute=False):
    """Memory-bounded exact integer dot via float64 BLAS."""
    out=np.empty((W.shape[0],X.shape[1]),dtype=np.int64)
    xf=X.astype(np.float64)
    for start in range(0,W.shape[0],256):
        wf=W[start:start+256].astype(np.float64)
        if absolute: wf=np.abs(wf)
        v=wf@xf
        assert np.all(np.isfinite(v)) and np.all(v==np.rint(v))
        out[start:start+len(v)]=v.astype(np.int64)
    return out

def sample_inputs(rng,N,V,kind):
    if kind=='fullrange': return rng.integers(-128,128,(N,V),dtype=np.int16)
    if kind=='smallscale': return rng.integers(-8,9,(N,V),dtype=np.int16)
    if kind=='aligned_positive': return rng.integers(100,128,(N,V),dtype=np.int16)
    if kind=='even_input': return 2*rng.integers(-64,64,(N,V),dtype=np.int16)
    if kind=='sparse90':
        X=rng.integers(-128,128,(N,V),dtype=np.int16)
        X[rng.random((N,V))<0.9]=0
        return X
    if kind=='one_lsb':
        X=np.zeros((N,V),dtype=np.int16)
        for v in range(V): X[(v*73)%N,v]=1
        return X
    if kind=='cancellation':
        X=np.full((N,V),2,dtype=np.int16)
        for v in range(V): X[2*((v*37)%(N//2)),v]=3
        return X
    raise ValueError(kind)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--vectors',type=int,default=8)
    parser.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    args=parser.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    V=args.vectors; starttime=time.time(); rows=[]; certificates=[]; provenance=[]
    for si,(M,N) in enumerate(SHAPES):
        for fi,kind in enumerate(FAMILIES):
            wseed=SEED+si*10000+fi*101+2001
            xseed=SEED+si*10000+fi*101+5003
            wr=np.random.default_rng(wseed)
            rr=np.random.default_rng(SEED+si*10000+fi*101+5003)
            if kind=='smallscale': W=wr.integers(-8,9,(M,N),dtype=np.int8)
            elif kind=='aligned_positive': W=wr.integers(0,128,(M,N),dtype=np.int8)
            elif kind=='cancellation':
                W=np.empty((M,N),dtype=np.int8)
                base=wr.integers(-127,128,(M,N//2),dtype=np.int16)
                W[:,0::2]=base; W[:,1::2]=-base
                del base
            else: W=wr.integers(-128,128,(M,N),dtype=np.int8)
            X=sample_inputs(rr,N,V,kind)
            rowabs=matmul_integer(W,np.ones((N,1),dtype=np.int16),absolute=True)[:,0]
            # Explicit eight signed bit-plane contributions, h7 has -128.
            bits=np.stack([((X.astype(np.int64)&255)>>h)&1 for h in range(8)],axis=2)
            dots=matmul_integer(W,bits.reshape(N,V*8)).reshape(M,V,8)
            prefix=np.zeros((M,V),dtype=np.int64); prefixes={}
            for h in range(7,-1,-1):
                prefix += dots[:,:,h]*(-128 if h==7 else (1<<h))
                prefixes[h]=prefix.copy()
            gold=matmul_integer(W,X)
            assert np.array_equal(prefix,gold)
            # Independent int64 dot samples verify the BLAS implementation.
            for i in sorted(set([0,M//2,M-1])):
                assert np.array_equal(W[i].astype(np.int64)@X.astype(np.int64),gold[i])
            residuals=np.stack([X%(1<<b) for b in range(1,8)],axis=2)
            bounds=matmul_integer(W,residuals.reshape(N,V*7),absolute=True).reshape(M,V,7)
            nearest=np.stack([np.clip(np.rint(X.astype(np.float64)/(1<<b))*(1<<b),-128,128-(1<<b)).astype(np.int16) for b in range(1,5)],axis=2)
            ynearest=matmul_integer(W,nearest.reshape(N,V*4)).reshape(M,V,4)
            for v in range(V):
                meta=dict(M=M,N=N,family=kind,vector=v,seed=SEED+si*10000+fi*101+5003)
                gn2=norm_sq(gold[:,v]); rms=(gn2/M)**0.5
                for b in range(1,5):
                    for scheme,yy in [('input_floor',prefixes[b][:,v]),('input_nearest_clipped',ynearest[:,v,b-1])]:
                        err=ratio(yy,gold[:,v]); err2=norm_sq(yy-gold[:,v])
                        rows.append(dict(**meta,scheme=scheme,b=b,E2=err,over_1pct=bool(10000*err2>gn2) if gn2 else bool(err2),RMS=rms))
                for b in [1,2,4,6,8,10,12]:
                    q=1<<b; yout=(gold[:,v]//q)*q
                    err=ratio(yout,gold[:,v]); err2=norm_sq(yout-gold[:,v])
                    rows.append(dict(**meta,scheme='hypothetical_exact_upper_output_floor',b=b,E2=err,over_1pct=bool(10000*err2>gn2) if gn2 else bool(err2),RMS=rms))
                # Policy sees prefix and B only. Choosing earliest accepted
                # prefix means the largest b (fewest computed planes).
                selected=0; cheap_selected=0
                for b in range(7,0,-1):
                    bp=bounds[:,v,b-1]
                    n2=norm_sq(prefixes[b][:,v]); B2=norm_sq(bp)
                    cheap_B2=int(np.max(X[:,v]%(1<<b)))**2*norm_sq(rowabs)
                    assert all(abs(int(e))<=int(bound) for e,bound in zip(gold[:,v]-prefixes[b][:,v],bp))
                    accepted=(10201*B2<=n2)
                    cheap_accepted=(10201*cheap_B2<=n2)
                    if accepted and not selected: selected=b
                    if cheap_accepted and not cheap_selected: cheap_selected=b
                    certificates.append(dict(**meta,b=b,B2=str(B2),cheap_B2=str(cheap_B2),observed_norm2=str(n2),accepted=accepted,cheap_accepted=cheap_accepted))
                chosen=prefixes[selected][:,v]
                actual2=norm_sq(chosen-gold[:,v])
                assert 10000*actual2<=gn2 if gn2 else actual2==0
                rows.append(dict(**meta,scheme='adaptive_certified_input_floor',b=selected,E2=ratio(chosen,gold[:,v]),over_1pct=False,RMS=rms))
                chosen=prefixes[cheap_selected][:,v]
                actual2=norm_sq(chosen-gold[:,v])
                assert 10000*actual2<=gn2 if gn2 else actual2==0
                rows.append(dict(**meta,scheme='adaptive_rowabs_certificate',b=cheap_selected,E2=ratio(chosen,gold[:,v]),over_1pct=False,RMS=rms))
            provenance.append(dict(M=M,N=N,family=kind,W_seed=wseed,X_seed=xseed,W_sha256=hashlib.sha256(W.tobytes()).hexdigest(),X_sha256=hashlib.sha256(X.tobytes()).hexdigest(),vectors=V))
            print(json.dumps({'M':M,'N':N,'family':kind,'seconds':round(time.time()-starttime,2)}),flush=True)
            del W
    for name,data in [('trials.csv',rows),('certificates.csv',certificates)]:
        with (args.out/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    summary=[]
    keys=sorted(set((r['M'],r['N'],r['family'],r['scheme'],r['b']) for r in rows))
    for key in keys:
        take=[r for r in rows if (r['M'],r['N'],r['family'],r['scheme'],r['b'])==key]
        vals=[r['E2'] for r in take if r['E2'] is not None]
        summary.append(dict(zip(['M','N','family','scheme','b'],key),trials=len(take),over_1pct=sum(r['over_1pct'] for r in take),E2_mean=float(np.mean(vals)),E2_max=max(vals),E2_min=min(vals)))
    receipt=dict(status='DONE_SYNTHETIC_NUMERIC_ONLY',seed=SEED,vectors_per_family_shape=V,shapes=SHAPES,families=FAMILIES,total_gemv_inputs=len(FAMILIES)*len(SHAPES)*V,total_records=len(rows),certificate_records=len(certificates),certificate_exact_integer_comparisons=True,certificate_violations=0,arithmetic='signed INT8 sources; exact integral float64 BLAS within 2**53; int64 outputs; Python-int certificate norms',no_fault_injection=True,no_hardware_protected_msb_claim=True,no_real_model_accuracy_claim=True,nearest_policy='ties to even then clip to representable INT8 multiples',elapsed_seconds=time.time()-starttime,python=platform.python_version(),numpy=np.__version__,summary=summary,provenance=provenance)
    (args.out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ['summary','provenance']}),flush=True)

if __name__=='__main__': main()
