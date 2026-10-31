"""Explicit optional proxy stages; preserve the fixed four-trial seed identities."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import argparse,json,time
from run import run,ROOT
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['base','gemv_graph_proxy']);a=p.parse_args()
 specs=[(g,L,9.2e-5) for g,L in [(4,1),(8,4),(16,16)]] if a.stage=='base' else [(8,4,p) for p in [1.7e-6,2.6e-6]]
 st=time.monotonic();rr=[]
 with ThreadPoolExecutor(max_workers=min(3,len(specs))) as pool:
  for f in as_completed([pool.submit(run,4096,4096,g,L,p,4) for g,L,p in specs]):
   r=f.result()
   if a.stage=='gemv_graph_proxy':r['error_model_label']='GEMV_graph_IID_proxy_not_physical_CS1_CS2'
   rr.append(r);print(json.dumps(r),flush=True)
 (ROOT/(a.stage+'_summary.json')).write_text(json.dumps(rr,indent=2)+'\n')
 jobs=[json.loads(p.read_text()) for p in sorted((ROOT/'runs').glob('*/result.json'))]
 (ROOT/'combined_summary.json').write_text(json.dumps(jobs,indent=2)+'\n')
 manifest=json.loads((ROOT/'manifest.json').read_text())
 manifest['noisy_attempts']=sum(j['trials'] for j in jobs if j['p'])
 manifest['controls']=sum(j['trials'] for j in jobs if not j['p'])
 manifest['profiles']=sum(j['p']>0 for j in jobs)
 manifest['wall_seconds']+=time.monotonic()-st
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
