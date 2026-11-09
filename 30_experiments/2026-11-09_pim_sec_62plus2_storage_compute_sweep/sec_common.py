"""SEC62 experiment bindings; Python 3.7+, exact signed-integer contracts."""
from contextlib import contextmanager
from decimal import Decimal,localcontext
from functools import lru_cache
import bisect
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
from datetime import datetime,timezone,timedelta

for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import numpy as np

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
CONFIG=json.loads((ROOT/'config.json').read_text())
G=62;M=N=4096;GROUPS=67;CHANNELS=67
K=np.asarray([[1]*62,list(range(-31,0))+list(range(1,32))],dtype=np.int64)
LS=tuple(CONFIG['L']);PS=('0',)+tuple(CONFIG['p_op']);CLASSES=tuple(CONFIG['storage_classes'])
MODES=('none','product_zero','product_negate','ACC_bit0_stuck0','ACC_bit0_stuck1','ACC_sign_stuck1')
POLICIES=('M0','RAW','SEC')
E=GROUPS*CHANNELS*(N//8)*32;EW=M*N*8;EX=N*8
PUBLISHED=ROOT.parent/'publication/2026-11-09_completed_results/PIM_RETRY_DONE'


def now():return datetime.now(timezone(timedelta(hours=9))).isoformat()
def load(p):return json.loads(Path(p).read_text())
def sha_bytes(v):return hashlib.sha256(v).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def atomic(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp.'+str(os.getpid()))
    t.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(str(t),str(p))
def rng(*parts):return random.Random(int(sha_bytes('|'.join(map(str,(CONFIG['namespace'],)+parts)).encode())[:32],16))


@lru_cache(maxsize=None)
def distribution(e,p):
    if p=='0':return dict(weights=[1.0],tail=0.0,Fmax=0)
    with localcontext() as c:
        c.prec=90;q=Decimal(p);w=[(Decimal(e)*(1-q).ln()).exp()];mass=w[0]
        while 1-mass>Decimal(CONFIG['tail_budget']):
            f=len(w);w.append(w[-1]*(e-f+1)*q/(f*(1-q)));mass+=w[-1]
        return dict(weights=[str(x) for x in w],tail=str(max(Decimal(0),1-mass)),Fmax=len(w)-1)


def mass(e,p,begin):
    with localcontext() as c:
        c.prec=90
        return float(sum((Decimal(w) for w in distribution(e,p)['weights'][begin:]),Decimal(0)))


def conditional_sites(e,p,begin,r):
    d=distribution(e,p)
    with localcontext() as c:
        c.prec=90;weights=[Decimal(w) for w in d['weights'][begin:]];total=sum(weights)
        if not total:raise ValueError('empty conditional event stratum')
        target=Decimal(str(r.random()))*total;acc=Decimal(0);f=begin+len(weights)-1
        for i,w in enumerate(weights):
            acc+=w
            if target<acc:f=begin+i;break
    return sorted(r.sample(range(e),f))


def storage_masses():
    p=CONFIG['p_storage'];w0=float(distribution(EW,p)['weights'][0]);w1=mass(EW,p,1)
    x0=float(distribution(EX,p)['weights'][0]);x1=mass(EX,p,1)
    return dict(zip(CLASSES,(w0*x0,w1*x0,w0*x1,w1*x1)))


def nodes(draw):
    out=[dict(key='F0',sites=[],weights={p:float(distribution(E,p)['weights'][0]) for p in PS})]
    # F=1 is shared across p. At high p its weight can be tiny, but it remains explicit.
    out.append(dict(key='F1',sites=[rng(draw['key'],'F1').randrange(E)],
                    weights={p:(float(distribution(E,p)['weights'][1]) if p!='0' else 0.0) for p in PS}))
    for p in PS[1:]:out.append(dict(key='GE2_'+p,sites=conditional_sites(E,p,2,rng(draw['key'],'GE2',p)),weights={p:mass(E,p,2)}))
    return out


@lru_cache(maxsize=8)
def arrays(data,module):
    p=Path(data)/'modules'/module
    return tuple(np.load(str(p/n),mmap_mode='r') for n in ('W_int8.npy','X_int8.npy','Y_ref_int64.npy'))


@lru_cache(maxsize=8)
def records(data,module):
    return [json.loads(s) for s in (Path(data)/'modules'/module/'samples.jsonl').read_text().splitlines()]


def draw(data,split,kind,rep):
    r=rng(kind,rep,'input');module=split['modules'][r.randrange(len(split['modules']))]
    rows=split['records']['confirmation'][module];row=rows[r.randrange(len(rows))]
    key=sha_bytes('{}|{}|{}'.format(CONFIG['namespace'],kind,rep).encode())
    return dict(key=key,storage_class=kind,rep=rep,module=module,array_row=row,
                prompt_id=records(str(data),module)[row]['prompt_id'],hard_lane=rng(key,'hard').randrange(64),
                W_sites=conditional_sites(EW,CONFIG['p_storage'],1,rng(key,'W')) if kind in ('W_ONLY','BOTH') else [],
                X_sites=conditional_sites(EX,CONFIG['p_storage'],1,rng(key,'X')) if kind in ('X_ONLY','BOTH') else [])


def balanced_digits(w):
    groups=(w.shape[0]+61)//62;p=np.zeros((groups*62,w.shape[1]),dtype=np.int64);p[:len(w)]=w
    R=np.einsum('ag,Ggk->Gak',K,p.reshape(groups,62,w.shape[1]),optimize=False)
    digits=[];restored=[]
    for a,h in enumerate((2,3)):
        q=R[:,a].copy();v=np.zeros_like(q)
        for b in range(h):
            digit=((q+64)%128)-64;assert digit.min()>=-64 and digit.max()<=63
            digits.append(digit.astype(np.int8));v+=digit*(128**b);q=(q-digit)//128
        assert not np.any(q);assert np.array_equal(v,R[:,a]);restored.append(v)
    return np.stack(digits,axis=1),R


def prepare_module(data,cache,module):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True);p=cache/(module+'.module.bin')
    with p.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not p.exists():
            w,_,_=arrays(str(data),module);digits,R=balanced_digits(w)
            t=p.with_name(p.name+'.tmp.'+str(os.getpid()))
            with t.open('wb') as f:
                f.write(struct.pack('<4I',0x53454d32,w.shape[0],w.shape[1],5));f.write(w.astype('i1').tobytes());f.write(digits.tobytes())
            rp=p.with_suffix('.digits.npy');tmp=rp.with_name(rp.name+'.tmp.'+str(os.getpid()))
            with tmp.open('wb') as f:np.save(f,digits,allow_pickle=False)
            os.replace(str(tmp),str(rp));os.replace(str(t),str(p));p.chmod(0o444);rp.chmod(0o444)
            atomic(p.with_suffix('.json'),dict(module=module,W_sha256=sha_bytes(w.tobytes()),R_sha256=sha_bytes(R.astype('<i8').tobytes()),
                        module_sha256=sha(p),digits_sha256=sha(rp),limbs=[2,3],digit_range=[-64,63],R_max_abs=[int(np.abs(R[:,a]).max()) for a in range(2)]))
    return p,np.load(str(p.with_suffix('.digits.npy')),mmap_mode='r')


def write_fixture(path,w,x,y,digits):
    m,n=w.shape;groups=(m+61)//62
    blocks=(w.astype(np.int32)*np.asarray(x,dtype=np.int32)[None,:]).reshape(m,n//8,8).sum(2,dtype=np.int32)
    assert np.array_equal(blocks.sum(1,dtype=np.int64),y)
    padded=np.zeros((groups*62,n//8),np.int32);padded[:m]=blocks
    checks=(digits.astype(np.int32)*np.asarray(x,dtype=np.int32)[None,None,:]).reshape(groups,5,n//8,8).sum(3,dtype=np.int32)
    b=np.concatenate((padded.reshape(groups,62,n//8),checks),axis=1).astype('<i4')
    assert np.abs(b.astype(np.int64)).max()<=131072
    with Path(path).open('wb') as f:
        f.write(struct.pack('<9I',0x53454332,m,n,62,groups,2,3,0,67));f.write(K.astype('<i8').tobytes());f.write(b.tobytes());f.write(np.asarray(y,dtype='<i8').tobytes());f.write(np.asarray(x,dtype='i1').tobytes())
    return b


@lru_cache(maxsize=8192)
def fixture(data,cache,module,row):
    cache=Path(cache);mp,digits=prepare_module(data,cache/'modules',module)
    p=cache/('{}_{}.fixture.bin'.format(module,row))
    with p.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not p.exists():
            w,x,y=arrays(str(data),module);t=p.with_name(p.name+'.tmp.'+str(os.getpid()))
            write_fixture(t,w,x[row],y[row],digits);os.replace(str(t),str(p));p.chmod(0o444)
            atomic(p.with_suffix('.json'),dict(module=module,row=row,fixture_sha256=sha(p),
                         x_sha256=sha_bytes(x[row].tobytes()),gold_sha256=sha_bytes(np.asarray(y[row],dtype='<i8').tobytes()),Q=str(sum(int(z)**2 for z in y[row]))))
        binding=load(p.with_suffix('.json'));assert sha(p)==binding['fixture_sha256']
    return p,mp,binding


@contextmanager
def session(binary,fp,mp):
    p=subprocess.Popen([str(binary),'session',str(fp),str(mp)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
    def query(command,n=1):
        p.stdin.write(command+'\n');p.stdin.flush();out=[]
        for _ in range(n):
            line=p.stdout.readline()
            if not line:raise RuntimeError('SEC kernel failed: '+p.stderr.read()[-4000:])
            out.append(json.loads(line))
        return out[0] if n==1 else out
    try:yield query
    finally:
        p.stdin.close();p.wait()
        if p.returncode:raise RuntimeError('SEC kernel exit {}: {}'.format(p.returncode,p.stderr.read()[-4000:]))
        p.stdout.close();p.stderr.close()


def storage_command(ws,xs):return 'storage {} {} {} {}'.format(len(ws),' '.join(map(str,ws)),len(xs),' '.join(map(str,xs)))
def trial_command(lane,sites,ls=LS,literal=False):return 'trial {} {} {} {} {}'.format(lane,int(literal),','.join(map(str,ls)),len(sites),' '.join(map(str,sites)))


def input_check(data):
    paths={}
    for item in load(PUBLISHED/'dataset_gate.json')['checked_files']:
        p=Path(data)/item['file'];assert sha(p)==item['sha256'],str(p);paths[str(p)]=item['sha256']
    for p in list(ROOT.glob('*.py'))+[ROOT/'kernel.cpp',ROOT/'config.json',ROOT/'run.sh',ROOT.parent/'2026-11-05_pim_h0_h1_peff_mc/src/kernel.cpp',PUBLISHED/'input_split.json',PUBLISHED/'dataset_gate.json']:
        paths[str(p)]=sha(p)
    return load(PUBLISHED/'input_split.json'),paths


NUMERIC=('SSE','absolute_L2','relative_L2','NMSE','Linf')
BINARY=('exact_return','wrong_return','DUE','returned','L2_le_1pct','L2_le_2pct','L2_le_3pct',
        'diagnostic_L2_le_1pct','diagnostic_L2_le_2pct','diagnostic_L2_le_3pct','miscorrection','miscorrection_AND_return')
COUNTS=('alarm','patch','due_checkpoints','fit_due','wrong_patch_codeword','patch_not_clean_gold','multi_symbol_checkpoints')
METRICS=BINARY+NUMERIC+tuple('accepted_'+k for k in NUMERIC)+tuple('DUE_'+k for k in NUMERIC)+COUNTS


def prepare_numeric(storage):return sum(v*v for v in storage.values()),sorted(((abs(v),r) for r,v in storage.items()),reverse=True)


def numeric(storage,extra,Q,due,wrong_patch,prepared=None):
    # Exact integer SSE from common storage vector plus sparse arithmetic residual.
    base_sse,ordered=prepare_numeric(storage) if prepared is None else prepared
    sse=base_sse;extra=dict(extra)
    for r,v in extra.items():sse+=2*storage.get(r,0)*v+v*v
    assert sse>=0 and Q>0
    remaining=next((v for v,r in ordered if r not in extra),0)
    maximum=max([abs(storage.get(r,0)+v) for r,v in extra.items()]+[remaining])
    values=dict(SSE=str(sse),absolute_L2=math.sqrt(sse),relative_L2=math.sqrt(sse/Q),NMSE=sse/Q,Linf=maximum,
                exact_return=int(not due and not sse),wrong_return=int(not due and bool(sse)),DUE=int(due),returned=int(not due),
                miscorrection=int(wrong_patch),miscorrection_AND_return=int(wrong_patch and not due))
    for cut in (1,2,3):
        values['L2_le_{}pct'.format(cut)]=int(not due and sse*10000<=cut*cut*Q)
        values['diagnostic_L2_le_{}pct'.format(cut)]=int(sse*10000<=cut*cut*Q)
    return values


def row_scores(row,storage,Q,prepared=None):
    v=np.zeros((3,len(METRICS)));saved={}
    for ip,policy in enumerate(POLICIES):
        due=policy=='SEC' and row['counts'][2]>0;wrong=policy=='SEC' and row['counts'][4]>0
        m=numeric(storage,row['extra'][policy],Q,due,wrong,prepared);saved[policy]=m
        for j,k in enumerate(METRICS):
            if k.startswith('accepted_'):value=float(m[k[9:]])*(not due)
            elif k.startswith('DUE_') and k[4:] in NUMERIC:value=float(m[k[4:]])*due
            elif k in COUNTS:value=row['counts'][COUNTS.index(k)] if policy=='SEC' else 0
            else:value=float(m.get(k,0))
            v[ip,j]=value
    return v,saved
