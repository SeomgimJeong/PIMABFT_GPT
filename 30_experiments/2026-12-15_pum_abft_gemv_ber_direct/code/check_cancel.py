"""Post-run check: how often do faults in the same lane cancel so that an interval
with > t hit lanes still ends correct?  QEC_g4 L=4096 p=5e-8, Python fault model
(naive.py), independent of vlmc.cpp.  Compare with n_ce_with_bad in points.csv."""
import numpy as np, analytic as an, common as cm, naive
from multiprocessing import Pool
P=5e-8; name='QEC_g4'
def job(seed):
    naive._init(); code=an.load_codes()[name]; rng=np.random.default_rng([5,seed]); c=an.classes(code,4096)[0]
    qD,qC=an.q_any(c['N_D'],P),an.q_any(c['N_C'],P); off=255*code.Nneg; bad=can=0
    while bad<400:
        fD=rng.binomial(c['N_D'],P,(20000,4)); fC=rng.binomial(c['N_C'],P,(20000,8)); F=np.hstack([fD,fC])
        for f in F[(F>0).sum(1)>4]:
            x=naive.X[rng.integers(16)]; grp=int(rng.integers(1024)); w=0
            for ln,k in enumerate(f):
                if not k: continue
                if k==1: w+=1; continue
                chk=ln>=4; N=c['N_C'] if chk else c['N_D']; wp=code.b+8 if chk else 16; mul=29*code.b if chk else 232; h=[]
                for o in sorted(rng.choice(N,k,replace=False)):
                    o=int(o)
                    if o<mul*4096: l,node=0,o//mul
                    else:
                        o-=mul*4096; l=1
                        while o>=(4096>>l)*3*(wp+l): o-=(4096>>l)*3*(wp+l); l+=1
                        node=o//(3*(wp+l))
                    cur=naive.value(code,off,grp,ln,node<<l,(node+1)<<l,x)+sum(d for a,b,d in h if b>>(l-a)==node)
                    h.append((l,node,(cur^(1<<int(rng.integers(wp+l))))-cur))
                w+=sum(d for *_,d in h)!=0
            bad+=1; can+=w<=4
    return bad,can
with Pool(64) as p: r=np.array(p.map(job,range(640))).sum(0)
s=r[1]/r[0]; print('per bad interval: cancelled to <= t lanes %d/%d = %.2e +- %.1e'%(r[1],r[0],s,np.sqrt(s/r[0])))
