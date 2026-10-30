"""Fresh independent Monte Carlo using frozen EXP30-03 primitive/backend code."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse, csv, gzip, hashlib, json, math, os, sys, time
from scipy.stats import beta

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
SOURCE=REPO/'30_experiments/2026-10-30_dec_tec_quality_frontier'
sys.path.insert(0,str(SOURCE/'src'))
import backend

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')

def worker(task):
    job,folder=task
    result=backend.run_job(job,folder)
    for name in ('trials.jsonl.gz','metrics.jsonl.gz','result.json'):
        with (folder/name).open('rb') as f: os.fsync(f.fileno())
    for name in ('trials.jsonl.gz','metrics.jsonl.gz'):
        with gzip.open(folder/name,'rt') as f:
            count=sum(1 for line in f)
        assert count==result['completed_attempts'],(folder,name,count)
    return result

def aggregate(out):
    rows=[]
    for path in sorted(out.glob('jobs/*/result.json')):
        r=json.loads(path.read_text()); p=r['profile']
        vals={k:[] for k in r['policies']}
        with gzip.open(path.parent/'metrics.jsonl.gz','rt') as f:
            for line in f:
                z=json.loads(line)
                for k,v in z['policies'].items(): vals[k].append(v['E2'])
        for policy,c in r['policies'].items():
            n=c['attempts']; v=sorted(vals[policy])
            row={**p,'policy':policy,'attempts':n,'status':r['status'],'host_wall_seconds':r['host_wall_seconds']}
            for e in (1,2,3):
                k=c['success'+str(e)]
                row.update({f'success{e}':k,f'prob{e}':k/n,
                    f'cp95_lo{e}':float(beta.ppf(.025,k,n-k+1)) if k else 0.,
                    f'cp95_hi{e}':float(beta.ppf(.975,k+1,n-k)) if k<n else 1.,
                    f'cp95_one_sided_lo{e}':float(beta.ppf(.05,k,n-k+1)) if k else 0.})
            row.update(exact=c['exact'],E2_p95=v[math.ceil(.95*n)-1],E2_p99=v[math.ceil(.99*n)-1],E2_max=v[-1],
                raw_DUE_checkpoints=r['counts'].get('DUE',0),miscorrected_checkpoints=r['counts'].get('miscorrected',0),
                MAJ_per_attempt=r['costs']['MAJ'],capture_bytes_per_attempt=r['costs']['capture_field_bytes'])
            rows.append(row)
    save(out/'summary.json',rows)
    if rows:
        with (out/'summary.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--selection',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--namespace',required=True);ap.add_argument('--workers',type=int,default=6)
    a=ap.parse_args();spec=json.loads(a.selection.read_text());a.out.mkdir(parents=True,exist_ok=False)
    workers=min(a.workers,max(1,len(os.sched_getaffinity(0))-1),6)
    hashes={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [SOURCE/'src/backend.py',SOURCE/'src/kernel.cpp',SOURCE/'plan_jobs.py',REPO/'30_experiments/2026-10-27_pum_throughput_ber_request/src/codes/exact.py']}
    manifest=dict(status='RUNNING',base_commit='ab66a34fee3ca4c5f69a730d04b4ba421e12196b',namespace=a.namespace,workers=workers,selection=spec,source_sha256=hashes,
        metric='Whole-GEMV signed final relative L2; raw passthrough on DUE; unguarded P0 primary; exact T0; no retry',
        uncertainty='Pointwise exact binomial intervals; adaptive discovery is exploratory, independent predeclared heldout separately',
        population='Independent fullrange signed INT8 W/x and IID MAJ flips; sources, x, COPY/NOT/capture/external logic healthy',completed_jobs=0)
    save(a.out/'manifest.json',manifest);tasks=[]
    for i,s in enumerate(spec):
        p={k:v for k,v in s.items() if k not in ('attempts','trial_offset')}
        name=f'{i:02}_{p["architecture"]}_M{p["M"]}_N{p["N"]}_g{p["g"]}_L{p["L"]}'
        job=dict(job_id=name,profile=p,t=0 if p['code']=='M0' else 3,attempts=s['attempts'],trial_offset=s.get('trial_offset',0),seed_namespace=a.namespace,build_dir=str(SOURCE/'build'))
        tasks.append((job,a.out/'jobs'/name))
    started=time.monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(worker,t):t[0]['job_id'] for t in tasks}
        for f in as_completed(futures):
            r=f.result();manifest['completed_jobs']+=1;manifest['wall_seconds']=time.monotonic()-started
            save(a.out/'manifest.json',manifest)
            print(json.dumps(dict(job=r['job_id'],seconds=round(r['host_wall_seconds'],2),policies={k:[v['success1'],v['success2'],v['success3'],v['attempts']] for k,v in r['policies'].items()})),flush=True)
    rows=aggregate(a.out);manifest.update(status='DONE',wall_seconds=time.monotonic()-started,policy_rows=len(rows))
    save(a.out/'manifest.json',manifest)

if __name__=='__main__':main()
