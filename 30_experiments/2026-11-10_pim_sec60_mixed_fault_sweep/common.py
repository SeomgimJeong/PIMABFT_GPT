"""Bindings, exact count laws and compact fixture/session IO; no hidden runs."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
from contextlib import contextmanager
from decimal import Decimal,localcontext
from functools import lru_cache
from itertools import product
from pathlib import Path
from datetime import datetime,timezone,timedelta
import fcntl
import hashlib
import json
import math
import random
import struct
import subprocess
import numpy as np

HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
REQUEST=json.loads((HERE/'config.json').read_text());K=np.array(REQUEST['code']['K'],dtype=np.int64)
G=60;M=N=4096;GROUPS=69;CHANNELS=64;LS=tuple(REQUEST['geometry']['L']);POLICIES=('M0','RAW','SEC')
FAMILIES=('storage_W','multiply_result','add_ACC32','output_readout')
GRIDS=tuple(tuple(REQUEST['primary']['probabilities'][k]) for k in FAMILIES)
PROBS=tuple(product(*GRIDS));EMAX=(M*N*8,GROUPS*CHANNELS*N*16,GROUPS*CHANNELS*(N//8)*32,GROUPS*CHANNELS*(N//64)*32)
NROOTS=2000;CHUNK=10;TAIL='1e-12';NAMESPACE='pim_sec60_mixed4_20261110_v1'
PUBLISHED=HERE.parent/'publication/2026-11-09_completed_results/PIM_RETRY_DONE'
DEFAULT_SOURCE=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/capture_decode_full_20261104T105323_489142Z')
DEFAULT_DATA=Path('/home/wjdtjarla4/PIM_ABFT/datasets/opt_decode_full_20261104_verified')


def now():return datetime.now(timezone(timedelta(hours=9))).isoformat()
def load(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.tmp.'+str(os.getpid()))
    tmp.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n');os.replace(tmp,path)
def rng(*parts):return random.Random(int(hashbytes('|'.join(map(str,(NAMESPACE,)+parts)).encode())[:32],16))
def signed(v,bits):
    v=int(v)&((1<<bits)-1);return v-(1<<bits) if v>>(bits-1) else v


@lru_cache(maxsize=None)
def distribution(exposure,p,maximum=None):
    with localcontext() as context:
        context.prec=90;p=Decimal(p);q=1-p
        weights=[(Decimal(exposure)*q.ln()).exp()];total=weights[0]
        while (maximum is None and 1-total>Decimal(TAIL)) or (maximum is not None and len(weights)<=maximum):
            f=len(weights);weights.append(weights[-1]*(exposure-f+1)*p/(f*q));total+=weights[-1]
        return dict(weights=tuple(str(v) for v in weights),tail=str(max(Decimal(0),1-total)),Fmax=len(weights)-1)


@lru_cache(maxsize=1)
def laws():
    result=[]
    for e,grid in zip(EMAX,GRIDS):
        proposal=distribution(e,grid[-1]);maximum=proposal['Fmax'];weights=np.array([float(x) for x in proposal['weights']]);positive=weights[2:]/sum(weights[2:])
        result.append(dict(proposal=proposal,GE2_probabilities=positive.tolist(),targets={p:distribution(e,p,maximum) for p in grid}))
    return result


def nodes(rep):
    """81 count strata; shared per-family alternatives within a root cluster.

    A GE2 count is drawn under that family's largest p, conditional on covered
    F>=2. The target/proposal count ratio reweights every p. Site selection is
    uniform without replacement. L>64 filters the coupled output super-universe.
    """
    options=[]
    for family,e,law in zip(FAMILIES,EMAX,laws()):
        random=rng(rep,family);prob=law['GE2_probabilities'];u=random.random();acc=0;count=2+len(prob)-1
        for j,w in enumerate(prob):
            acc+=w
            if u<acc:count=j+2;break
        options.append([dict(count=0,sites=[],proposal=1.),dict(count=1,sites=[random.randrange(e)],proposal=1.),
                        dict(count=count,sites=sorted(random.sample(range(e),count)),proposal=prob[count-2])])
    output=[]
    for strata in product(range(3),repeat=4):
        if strata==(0,0,0,0):continue # all-zero response integrated analytically
        selected=[options[i][s] for i,s in enumerate(strata)]
        output.append(dict(strata=list(strata),counts=[x['count'] for x in selected],sites=[x['sites'] for x in selected],proposal_count_probability=math.prod(x['proposal'] for x in selected)))
    assert len(output)==80
    return output


def weights(node):
    # W/count coordinates are independent from the held-out input selection.
    per=[]
    for i,grid in enumerate(GRIDS):per.append({p:float(laws()[i]['targets'][p]['weights'][node['counts'][i]]) for p in grid})
    return np.asarray([math.prod(per[i][p] for i,p in enumerate(ps))/node['proposal_count_probability'] for ps in PROBS])


@lru_cache(maxsize=1)
def exact_tails():
    with localcontext() as ctx:
        ctx.prec=90;values=[]
        for ps in PROBS:
            mass=Decimal(1)
            for i,p in enumerate(ps):mass*=sum((Decimal(x) for x in laws()[i]['targets'][p]['weights']),Decimal(0))
            values.append(str(max(Decimal(0),1-mass)))
        return tuple(values)


def covered_masses():return np.asarray([float(1-Decimal(t)) for t in exact_tails()])


def input_check(data):
    data=Path(data);bindings={}
    for record in load(PUBLISHED/'dataset_gate.json')['checked_files']:
        path=data/record['file'];assert sha(path)==record['sha256'],str(path);bindings[str(path)]=record['sha256']
    for p in (PUBLISHED/'dataset_gate.json',PUBLISHED/'input_split.json',data/'manifest.json'):bindings[str(p)]=sha(p)
    return load(PUBLISHED/'input_split.json'),bindings


def source_hashes():
    result={str(p.relative_to(REPO)):sha(p) for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.json','.sh') and p.name!='latest.json'}
    for rel in ('30_experiments/2026-11-05_pim_h0_h1_peff_mc/src/kernel.cpp','30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/kernel.cpp','30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/sec_common.py','30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/validation.py'):result[rel]=sha(REPO/rel)
    return result


@lru_cache(maxsize=8)
def arrays(data,module):
    path=Path(data)/'modules'/module
    return tuple(np.load(str(path/name),mmap_mode='r') for name in ('W_int8.npy','X_int8.npy','Y_ref_int64.npy'))
@lru_cache(maxsize=8)
def records(data,module):return [json.loads(x) for x in (Path(data)/'modules'/module/'samples.jsonl').read_text().splitlines()]
def draw(data,split,rep):
    random=rng(rep,'input');module=split['modules'][random.randrange(len(split['modules']))];eligible=split['records']['confirmation'][module];row=eligible[random.randrange(len(eligible))]
    return dict(rep=rep,module=module,array_row=row,prompt_id=records(str(data),module)[row]['prompt_id'],seed_namespace=NAMESPACE)


def digits(w,K0=K,radix=256,limb_counts=(2,2)):
    g=K0.shape[1];groups=(len(w)+g-1)//g;padded=np.zeros((groups*g,w.shape[1]),np.int64);padded[:len(w)]=w
    R=np.einsum('ag,Ggk->Gak',K0,padded.reshape(groups,g,w.shape[1]),optimize=False);parts=[]
    for a,count in enumerate(limb_counts):
        q=R[:,a].copy();restored=np.zeros_like(q)
        for b in range(count):
            d=((q+radix//2)%radix)-radix//2;assert d.min()>=-128 and d.max()<=127
            parts.append(d.astype(np.int8));restored+=d*radix**b;q=(q-d)//radix
        assert not np.any(q) and np.array_equal(restored,R[:,a])
    return np.stack(parts,axis=1),R


def write_module(path,w,d):
    with Path(path).open('wb') as f:
        f.write(struct.pack('<4I',0x4d4f4431,w.shape[0],w.shape[1],d.shape[1]));f.write(w.astype('i1').tobytes());f.write(d.tobytes())


def write_fixture(path,w,x,y,d,K0=K,radix=256,limb_counts=(2,2)):
    m,n=w.shape;g=K0.shape[1];groups=(m+g-1)//g;channels=g+sum(limb_counts)
    blocks=(w.astype(np.int32)*np.asarray(x,np.int32)).reshape(m,n//8,8).sum(2,dtype=np.int32)
    assert np.array_equal(blocks.sum(1,dtype=np.int64),y)
    padded=np.zeros((groups*g,n//8),np.int32);padded[:m]=blocks
    checks=(d.astype(np.int32)*np.asarray(x,np.int32)).reshape(groups,sum(limb_counts),n//8,8).sum(3,dtype=np.int32)
    b=np.concatenate((padded.reshape(groups,g,n//8),checks),axis=1).astype('<i4')
    with Path(path).open('wb') as f:
        f.write(struct.pack('<10I',0x4d495831,m,n,g,groups,*limb_counts,channels,radix,32));f.write(K0.astype('<i8').tobytes());f.write(b.tobytes());f.write(np.asarray(y,dtype='<i8').tobytes());f.write(np.asarray(x,'i1').tobytes())
    return b


def prepare_module(data,cache,module):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True);p=cache/(module+'.module.bin')
    with p.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not p.exists():
            w,_,_=arrays(str(data),module);d,R=digits(w);tmp=p.with_suffix('.tmp.'+str(os.getpid()));write_module(tmp,w,d)
            dp=p.with_suffix('.digits.npy');dt=dp.with_suffix('.tmp.'+str(os.getpid()))
            with dt.open('wb') as f:np.save(f,d,allow_pickle=False)
            os.replace(dt,dp);os.replace(tmp,p);atomic(p.with_suffix('.json'),dict(module=module,module_sha256=sha(p),digits_sha256=sha(dp),R_min=[int(R[:,a].min()) for a in range(2)],R_max=[int(R[:,a].max()) for a in range(2)]))
    return p,np.load(str(p.with_suffix('.digits.npy')),mmap_mode='r')


@lru_cache(maxsize=4096)
def fixture(data,cache,module,row):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True);mp,d=prepare_module(data,cache/'modules',module);p=cache/(module+'_'+str(row)+'.fixture.bin')
    with p.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not p.exists():
            w,x,y=arrays(str(data),module);tmp=p.with_suffix('.tmp.'+str(os.getpid()));write_fixture(tmp,w,x[row],y[row],d);os.replace(tmp,p)
            atomic(p.with_suffix('.json'),dict(fixture_sha256=sha(p),module_sha256=sha(mp),gold_sha256=hashbytes(np.asarray(y[row],'<i8').tobytes()),Q=str(sum(int(v)**2 for v in y[row]))))
        binding=load(p.with_suffix('.json'));assert sha(p)==binding['fixture_sha256']
    return p,mp,binding


@contextmanager
def session(binary,fp,mp):
    p=subprocess.Popen([str(binary),'session',str(fp),str(mp)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    def query(command,count=1):
        p.stdin.write(command+'\n');p.stdin.flush();result=[]
        for _ in range(count):
            line=p.stdout.readline()
            if not line:raise RuntimeError('mixed kernel: '+p.stderr.read()[-3000:])
            result.append(json.loads(line))
        return result[0] if count==1 else result
    try:yield query
    finally:
        p.stdin.close();rc=p.wait()
        if rc:raise RuntimeError('mixed kernel exit '+str(rc)+': '+p.stderr.read()[-3000:])
        p.stdout.close();p.stderr.close()


def site_command(sites):return str(len(sites))+' '+' '.join(map(str,sites))
def storage_command(sites):return 'storage '+site_command(sites)
def trial_command(mul=(),acc=(),out=(),ls=LS,literal=False):return 'trial '+str(int(literal))+' '+','.join(map(str,ls))+' '+' '.join(site_command(x) for x in (mul,acc,out))


NUMERIC=('SSE','absolute_L2','relative_L2','NMSE','Linf','BER','bit_mismatches','outside_INT32_before_serialization')
BINARY=('returned','DUE','wrong_return','exact_return','miscorrection','miscorrection_AND_return','L2_le_1pct','L2_le_2pct','L2_le_3pct')
COUNTS=('alarm','patch','due_checkpoints','fit_due','wrong_patch_codeword','patch_not_clean_gold','multi_symbol_checkpoints')
METRICS=BINARY+NUMERIC+tuple('accepted_'+x for x in NUMERIC)+tuple('DUE_'+x for x in NUMERIC)+COUNTS+tuple('flips_'+x for x in FAMILIES)
SHAPE=(len(LS),3,len(PROBS),len(METRICS))


def quality(gold,storage,extra,due=False,wrong_patch=False,Q=None):
    residual=dict(storage)
    for r,v in extra:residual[r]=residual.get(r,0)+v
    sse=0;linf=0;bits=0;outside=0
    for row,delta in residual.items():
        before=int(gold[row])+delta;outside+=not -(1<<31)<=before<(1<<31)
        actual=signed(before,32);error=actual-int(gold[row]);sse+=error*error;linf=max(linf,abs(error));bits+=((int(gold[row])&0xffffffff)^(actual&0xffffffff)).bit_count()
    if Q is None:Q=sum(int(v)**2 for v in gold)
    assert Q>0;returned=not due
    numeric=dict(SSE=sse,absolute_L2=math.sqrt(sse),relative_L2=math.sqrt(sse/Q),NMSE=sse/Q,Linf=linf,BER=bits/(len(gold)*32),bit_mismatches=bits,outside_INT32_before_serialization=outside)
    out=dict(returned=int(returned),DUE=int(due),wrong_return=int(returned and bool(sse)),exact_return=int(returned and not sse),miscorrection=int(wrong_patch),miscorrection_AND_return=int(wrong_patch and returned),**numeric)
    for cut in (1,2,3):out['L2_le_'+str(cut)+'pct']=int(returned and 10000*sse<=cut*cut*Q)
    for k,x in numeric.items():out['accepted_'+k]=x*returned;out['DUE_'+k]=x*due
    return out


def row_scores(row,gold,storage,Q=None):
    scores=np.zeros((3,len(METRICS)));metrics={}
    raw=quality(gold,storage,row['extra']['RAW'],Q=Q)
    for ip,policy in enumerate(POLICIES):
        sec=policy=='SEC';v=quality(gold,storage,row['extra'][policy],row['counts'][2]>0,row['counts'][4]>0,Q) if sec else dict(raw)
        v.update(zip(COUNTS,row['counts'] if sec else [0]*7));v.update(zip(('flips_'+x for x in FAMILIES),row['actual_flips']['RAW_and_SEC' if ip else 'M0']))
        scores[ip]=[float(v[k]) for k in METRICS];metrics[policy]=v
    return scores,metrics


def healthy_scores():
    values=np.zeros(len(METRICS))
    for key in ('returned','exact_return','L2_le_1pct','L2_le_2pct','L2_le_3pct'):values[METRICS.index(key)]=1
    return values
