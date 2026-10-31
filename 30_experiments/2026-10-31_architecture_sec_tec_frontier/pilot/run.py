from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip,hashlib,json,math,os,subprocess,time,csv
ROOT=Path(__file__).resolve().parent
def seed(*a):return int.from_bytes(hashlib.sha256('/'.join(map(str,a)).encode()).digest()[:8],'big')
def run(M,N,g,L,p,trials):
 name=f'M{M}_N{N}_g{g}_L{L}_p{p:.1e}';d=ROOT/'runs'/name;d.mkdir(parents=True,exist_ok=True)
 seeds=[dict(W=seed('architecture-probe-v1',tr,'W'),x=seed('architecture-probe-v1',tr,'x'),fault=seed('architecture-probe-v1',tr,'fault')) for tr in range(trials)]
 cfg=dict(M=M,N=N,g=g,L=L,p=p,trials=trials,seeds=seeds,code='integer_SEC',architecture='full_product_tree_blocks_healthy_external_merge')
 (d/'config.json').write_text(json.dumps(cfg,indent=2)+'\n');(d/'input.txt').write_text(f'{M} {N} {g} {L} {trials} {p:.17g}\n'+''.join(f"{s['W']} {s['x']} {s['fault']}\n" for s in seeds))
 rows=[];t=time.monotonic()
 with (d/'stderr.txt').open('w') as err,gzip.open(d/'vectors.jsonl.gz','wt',compresslevel=3) as z:
  proc=subprocess.Popen([str(ROOT/'probe'),str(d/'input.txt')],stdout=subprocess.PIPE,stderr=err,text=True)
  for line in proc.stdout:
   z.write(line);v=json.loads(line);n=sum(a*a for a in v['gold']);r={k:v[k] for k in ['trial','W_hash','x_hash','MAJ','M0_MAJ','faults','data_faults','check_faults','tuples','DUE','corrected','wrong_accepted','capture_field_bytes']}
   for policy in ['M0','P0']:
    e=sum((a-b)**2 for a,b in zip(v[policy],v['gold']));r[policy]=dict(squared_error=e,squared_norm=n,E2=math.sqrt(e/n),success1=10000*e<=n,success2=2500*e<=n,success3=10000*e<=9*n,exact=e==0)
   rows.append(r)
  rc=proc.wait()
 if rc or len(rows)!=trials:raise RuntimeError((name,rc,len(rows)))
 with (d/'vectors.jsonl.gz').open('rb') as f:os.fsync(f.fileno())
 for _ in range(2):
  with gzip.open(d/'vectors.jsonl.gz','rt') as f:assert sum(1 for _ in f)==trials
 (d/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
 s={k:cfg[k] for k in ['M','N','g','L','p','trials','code','architecture']};s['job']=name;s['host_wall_seconds']=time.monotonic()-t
 for policy in ['M0','P0']:
  s[policy]={k:sum(r[policy][k] for r in rows) for k in ['success1','success2','success3','exact']};s[policy]['E2_max']=max(r[policy]['E2'] for r in rows)
 for k in ['faults','data_faults','check_faults','DUE','corrected','wrong_accepted']:s[k]=sum(r[k] for r in rows)
 for k in ['MAJ','M0_MAJ','tuples','capture_field_bytes']:s[k]=rows[0][k]
 (d/'result.json').write_text(json.dumps(s,indent=2)+'\n');return s
def main():
 t=time.monotonic();c=subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra',str(ROOT/'probe.cpp'),'-o',str(ROOT/'probe')],text=True,capture_output=True);(ROOT/'compiler.log').write_text(c.stdout+c.stderr);c.check_returncode()
 validation=json.loads(subprocess.check_output([str(ROOT/'probe'),'validate'],text=True));
 controls=[run(16,64,g,L,0,1) for g,L in [(4,1),(8,4),(16,16)]];validation['p0_controls']=len(controls);(ROOT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
 results=[]
 with ThreadPoolExecutor(max_workers=3) as pool:
  for f in as_completed([pool.submit(run,4096,4096,g,L,1e-6,4) for g,L in [(4,1),(8,4),(16,16)]]):
   r=f.result();results.append(r);print(json.dumps(r),flush=True)
 (ROOT/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
 (ROOT/'manifest.json').write_text(json.dumps(dict(status='COMPLETE_BOUNDED',noisy_attempts=12,controls=3,wall_seconds=time.monotonic()-t,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'probe.cpp',ROOT/'run.py',ROOT/'original_kernel.cpp']},limitations='4 attempts per condition; not a 99% certificate; physical CS-1/CS-2 not modeled; external block merge is healthy; original MAJ Engine reused unchanged'),indent=2)+'\n')
if __name__=='__main__':main()
