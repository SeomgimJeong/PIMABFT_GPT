"""Independent saved-vector quality audit, SEC rank check and NumPy gold."""
from pathlib import Path
from itertools import combinations
import gzip,hashlib,json,math,os,subprocess
import numpy as np
ROOT=Path(__file__).resolve().parent
def bits(lo,hi):
 b=1
 while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
 return b
def widths(g):
 slopes=list(range(-g//2,0))+list(range(1,g//2+1))
 return [8]*g+[bits(-128*g,127*g),bits(sum(c*(-128 if c>0 else 127) for c in slopes),sum(c*(127 if c>0 else -128) for c in slopes))]
def rolecost(b,L):
 return L*(29*b+21)+sum((L>>level)*3*(b+8+level) for level in range(1,L.bit_length()))
def fnv(a):
 h=14695981039346656037
 for v in a:h=((h^int(v))*1099511628211)&((1<<64)-1)
 return format(h,'x')
def main():
 rank=0
 for g in [4,8,16]:
  slopes=list(range(-g//2,0))+list(range(1,g//2+1));cols=[(1,s) for s in slopes]+[(-1,0),(0,-1)]
  for a,b in combinations(cols,2):assert a[0]*b[1]-a[1]*b[0]!=0;rank+=1
 jobs=[];allrows=[];fixtures={};coords=0
 for d in sorted((ROOT/'runs').iterdir()):
  if not (d/'result.json').exists():raise RuntimeError('unfinished '+str(d))
  cfg=json.loads((d/'config.json').read_text());metrics=json.loads((d/'metrics.json').read_text());saved=json.loads((d/'result.json').read_text())
  assert (d/'stderr.txt').read_text()==''
  with gzip.open(d/'vectors.jsonl.gz','rt') as f:raw=[json.loads(l) for l in f]
  assert len(raw)==len(metrics)==cfg['trials']
  bs=widths(cfg['g']);K=cfg['M']//cfg['g']*(cfg['N']//cfg['L']);expected=K*sum(rolecost(b,cfg['L']) for b in bs);m0=K*cfg['g']*rolecost(8,cfg['L'])
  capture=K*sum((b+8+(cfg['L']-1).bit_length()+7)//8 for b in bs)
  for r,m in zip(raw,metrics):
   assert r['MAJ']==expected==m['MAJ'];assert r['M0_MAJ']==m0==m['M0_MAJ'];assert r['tuples']==K;assert r['capture_field_bytes']==capture
   assert r['faults']==r['data_faults']+r['check_faults'];assert r['corrected']+r['DUE']<=K
   n=sum(a*a for a in r['gold'])
   for policy in ['M0','P0']:
    e=sum((a-b)**2 for a,b in zip(r[policy],r['gold']));q=m[policy]
    assert q['squared_error']==e and q['squared_norm']==n
    assert q['success1']==(10000*e<=n);assert q['success2']==(2500*e<=n);assert q['success3']==(10000*e<=9*n);assert q['exact']==(e==0);assert q['E2']==math.sqrt(e/n)
    if not cfg['p']:assert e==0
   key=(cfg['M'],cfg['N'],r['trial']);identity=(r['W_hash'],r['x_hash'],r['gold'])
   if key in fixtures:assert fixtures[key]==identity
   else:fixtures[key]=identity
   coords+=len(r['gold']);allrows.append((cfg,r,m))
  for policy in ['M0','P0']:
   for k in ['success1','success2','success3','exact']:assert saved[policy][k]==sum(m[policy][k] for m in metrics)
  jobs.append(saved)
 # Independently regenerate each unique full-size W/x and evaluate NumPy int64 GEMV.
 subprocess.run(['g++','-std=c++17','-O2',str(ROOT/'export_fixture.cpp'),'-o',str(ROOT/'export_fixture')],check=True)
 goldchecks=0;tmp=ROOT/'audit_tmp';tmp.mkdir(exist_ok=True)
 for tr in range(4):
  cfg,r,_=next(v for v in allrows if v[0]['M']==4096 and v[1]['trial']==tr);s=cfg['seeds'][tr];prefix=tmp/f'fixture_{tr}'
  h=json.loads(subprocess.check_output([str(ROOT/'export_fixture'),'4096','4096','synthetic_fullrange',str(s['W']),str(s['x']),str(prefix)],text=True))
  W=np.fromfile(str(prefix)+'.W.bin',dtype=np.int8);x=np.fromfile(str(prefix)+'.x.bin',dtype=np.int8)
  assert fnv(W.view(np.uint8))==r['W_hash']==h['fixture_W_hash'];assert fnv(x.view(np.uint8))==r['x_hash']==h['fixture_x_hash']
  y=W.reshape((4096,4096),order='F').astype(np.int64)@x.astype(np.int64);assert y.tolist()==r['gold'];goldchecks+=1
  Path(str(prefix)+'.W.bin').unlink();Path(str(prefix)+'.x.bin').unlink()
 receipt=dict(status='PASS',profiles=len(jobs),noisy_attempts=sum(j['trials'] for j in jobs if j['p']),p0_attempts=sum(j['trials'] for j in jobs if not j['p']),gold_coordinates=coords,SEC_pair_minors=rank,independent_NumPy_gold_fixtures=goldchecks,paired_fixture_groups=len(fixtures))
 (ROOT/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');(ROOT/'combined_summary.json').write_text(json.dumps(jobs,indent=2)+'\n')
 print(json.dumps(receipt))
if __name__=='__main__':main()
