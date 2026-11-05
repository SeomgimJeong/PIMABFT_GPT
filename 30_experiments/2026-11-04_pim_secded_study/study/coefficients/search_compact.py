#!/usr/bin/env python3
"""Deterministic offline coefficient search; runtime code is exact integer."""
import json,math,random,time
from pathlib import Path
import numpy as np
from itertools import combinations

def score_xy(x,y,pair,tri):
 p=x[pair[:,0]]*y[pair[:,1]]-x[pair[:,1]]*y[pair[:,0]]
 a,b,c=tri.T
 t=(x[b]-x[a])*(y[c]-y[a])-(x[c]-x[a])*(y[b]-y[a])
 return p,t

def search(g,B,seed,steps=50000):
 rng=random.Random(seed)
 vals=[i for n in range(1,B+1) for i in (-n,n)][:g]
 vals.sort();x=np.array(vals,dtype=np.int64);y=x.copy();rng.shuffle(y)
 pair=np.array(list(combinations(range(g),2)),dtype=np.int32).reshape(-1,2)
 tri=np.array(list(combinations(range(g),3)),dtype=np.int32).reshape(-1,3)
 if not len(pair) or not len(tri):return vals,[int(z) for z in y],0
 ps,ts=score_xy(x,y,pair,tri);e=int(np.count_nonzero(ps==0)+np.count_nonzero(ts==0));best=e;besty=y.copy()
 affp=[np.flatnonzero(np.any(pair==i,axis=1)) for i in range(g)]
 afft=[np.flatnonzero(np.any(tri==i,axis=1)) for i in range(g)]
 cache={}
 st=time.perf_counter()
 for it in range(steps):
  i,j=sorted(rng.sample(range(g),2));key=i,j
  if key not in cache:cache[key]=(np.union1d(affp[i],affp[j]),np.union1d(afft[i],afft[j]))
  ap,at=cache[key];old=int(np.count_nonzero(ps[ap]==0)+np.count_nonzero(ts[at]==0))
  y[i],y[j]=y[j],y[i]
  pp=pair[ap];newp=x[pp[:,0]]*y[pp[:,1]]-x[pp[:,1]]*y[pp[:,0]]
  a,b,c=tri[at].T;newt=(x[b]-x[a])*(y[c]-y[a])-(x[c]-x[a])*(y[b]-y[a])
  new=int(np.count_nonzero(newp==0)+np.count_nonzero(newt==0));delta=new-old
  # Repeated deterministic cooling epochs; no quality or fault Monte Carlo.
  phase=(it%10000)/10000;temp=1.5*(1-phase)+.04
  if delta<=0 or rng.random()<math.exp(-delta/temp):
   e+=delta;ps[ap]=newp;ts[at]=newt
   if e<best:best=e;besty=y.copy()
  else:y[i],y[j]=y[j],y[i]
  if not e:
   return vals,[int(z) for z in y],it+1
 return vals,[int(z) for z in besty],-best

if __name__=='__main__':
 out=[]
 for g in [4,5,8,13,16,29,32,61]:
  B=(g+1)//2
  for restart in range(3):
   st=time.perf_counter();x,y,n=search(g,B,20261104+100*g+restart,20000 if g<29 else 60000)
   rec=dict(g=g,B=B,seed=20261104+100*g+restart,steps_or_negative_conflicts=n,x=x,y=y,seconds=time.perf_counter()-st)
   out.append(rec);print(json.dumps(rec),flush=True)
   if n>0:break
 Path(__file__).with_name('permutation_search.json').write_text(json.dumps(out,indent=2)+'\n')
