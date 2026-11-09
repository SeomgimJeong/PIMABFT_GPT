"""Fixed high-p first-F campaign, shared actual fixtures, saved numeric leaves."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from functools import lru_cache
import csv
import fcntl
import gzip
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import resource
import shutil
import subprocess
import sys
import time

from highp import ROOT,base,low,CONFIG,PS,G,L,POLICIES,EXPOSURE,NUMERIC,METRICS,WORK,binomial,trial,scores
np=base.np
PUBLISHED=ROOT.parent/'publication/2026-11-09_completed_results/PIM_RETRY_DONE'


@lru_cache(maxsize=8)
def metadata(data,module):return base.records(data,module)


def draw_at(data,split,F,rep):
    si=base.seed('confirmation',G,F,rep,'input');se=base.seed('confirmation',G,F,rep,'soft');sh=base.seed('confirmation',G,F,rep,'hard_lane')
    ri=random.Random(si);module=split['modules'][ri.randrange(len(split['modules']))]
    cohort=split['records']['confirmation'][module];row=cohort[ri.randrange(len(cohort))]
    return dict(g=G,F=F,rep=rep,module=module,array_row=row,root_seed=base.ROOT_SEEDS[rep%5],
                prompt_id=metadata(str(data),module)[row]['prompt_id'],input_seed=str(si),soft_seed=str(se),hard_seed=str(sh),
                hard_lane=random.Random(sh).randrange(64),soft_sites=sorted(random.Random(se).sample(range(EXPOSURE),F)),
                draw_key=base.sha_bytes('{}|confirmation|{}|{}|{}'.format(base.NAMESPACE,G,F,rep).encode()))


@lru_cache(maxsize=8192)
def fixture(data,output,cache,module,row):
    root=Path(cache);root.mkdir(parents=True,exist_ok=True)
    path=root/('{}_{}.bin'.format(module,row));binding=path.with_suffix('.json')
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not path.exists():
            temp=path.with_suffix('.tmp.'+str(os.getpid()))
            _,d=base.prepare_fixture(Path(data),Path(output)/'R_cache',module,row,G,temp)
            os.replace(str(temp),str(path));path.chmod(0o444);base.atomic(binding,d)
        d=base.load(binding)
        if base.sha_file(path)!=d['fixture_sha256']:raise RuntimeError('shared fixture checksum mismatch')
    return str(path),d


def run_chunk(task):
    data,output,cache,split,F,start,n,binary=task;output=Path(output)
    if shutil.disk_usage(output).free<CONFIG['minimum_free_disk_gib']*1024**3:raise RuntimeError('free disk guard')
    path=output/'chunks'/('F{:03d}_r{:04d}.jsonl.gz'.format(F,start));temp=path.with_suffix('.tmp')
    total=np.zeros((6,3,3,len(METRICS)));squares=np.zeros_like(total);maximum=np.zeros((6,3,3,len(NUMERIC)))
    keys=[];leaves=0
    with gzip.open(str(temp),'wt',compresslevel=3) as stream:
        for rep in range(start,start+n):
            draw=draw_at(data,split,F,rep);fp,binding=fixture(data,str(output),cache,draw['module'],draw['array_row'])
            Q=int(binding['gold_squared_norm']);record=dict(draw=draw,Q=str(Q),fixture_sha256=binding['fixture_sha256'],modes=[])
            with low.previous.kernel_session(Path(binary),Path(fp)) as query:
                for im,mode in enumerate(base.MODES):
                    r=trial(query,draw,mode,Q);s,m=scores(r);total[im]+=s;squares[im]+=s*s;maximum[im]=np.maximum(maximum[im],m)
                    leaves+=1+sum(len(v['once'])+len(v['twice']) for v in r['p_results'].values())
                    record['modes'].append(r)
            stream.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n');keys.append(draw['draw_key'])
    os.replace(str(temp),str(path));stats=path.with_suffix('.stats.npz')
    np.savez_compressed(str(stats),totals=total,squares=squares,maximum=maximum)
    receipt=dict(file=path.name,sha256=base.sha_file(path),stats=stats.name,stats_sha256=base.sha_file(stats),
                 F=F,start=start,n=n,draw_keys_sha256=base.sha_bytes('|'.join(keys).encode()),numeric_leaves=leaves)
    base.atomic(path.with_suffix('.receipt.json'),receipt);return receipt


def summarize(output,receipts):
    K=max(binomial(EXPOSURE,p)['Fmax'] for p in PS)
    totals=np.zeros((K+1,6,3,3,len(METRICS)));squares=np.zeros_like(totals);maximum=np.zeros((6,3,3,len(NUMERIC)));counts=Counter()
    for r in receipts:
        path=Path(output)/'chunks'/r['stats']
        if base.sha_file(path)!=r['stats_sha256']:raise RuntimeError('stats checksum mismatch')
        with np.load(str(path)) as a:
            totals[r['F']]+=a['totals'];squares[r['F']]+=a['squares'];maximum=np.maximum(maximum,a['maximum'])
        counts[r['F']]+=r['n']
    n=CONFIG['first_draws_per_F']
    if counts!=Counter({F:n for F in range(K+1)}):raise RuntimeError('first-F coverage mismatch')
    rows=[]
    for im,mode in enumerate(base.MODES):
        for ip,p in enumerate(PS):
            w=np.asarray(binomial(EXPOSURE,p)['weights']);k=len(w)
            for policy,name in enumerate(POLICIES):
                means=totals[:k,im,policy,ip]/n
                values=np.dot(w,means)
                variance=np.maximum(0,(squares[:k,im,policy,ip]-n*means*means)/(n-1))
                se=np.sqrt(np.dot(w*w,variance/n))
                d=dict(zip(METRICS,map(float,values)));SE=dict(zip(METRICS,map(float,se)))
                accepted=d['accepted_exact']+d['wrong_accepted'];due=d['final_due'];covered=accepted+due
                tail=binomial(EXPOSURE,p)['tail']+d['retry_tail']
                if abs(covered+tail-1)>5e-12:raise RuntimeError('covered probability mass mismatch')
                row=dict(target='LP6_FUNCTIONAL_B8_ACC32',g=G,L=L,hard_mode=mode,policy=name,p_eff=p,
                         first_draws_per_F=n,Fmax=binomial(EXPOSURE,p)['Fmax'],covered_mass=covered,
                         first_omitted_tail=binomial(EXPOSURE,p)['tail'],weighted_retry_omitted_tail=d['retry_tail'],
                         DUE_probability=None if policy==0 else due,
                         wrong_return_probability=d['wrong_accepted'],exact_return_probability=d['accepted_exact'],
                         returned_probability=accepted,DUE_cluster_SE=None if policy==0 else SE['final_due'],
                         wrong_return_cluster_SE=SE['wrong_accepted'],
                         DUE_tail_only_upper=None if policy==0 else min(1,due+tail),
                         wrong_return_tail_only_upper=min(1,d['wrong_accepted']+tail),
                         DUE_scope='NOT_APPLICABLE_NO_DETECTOR' if policy==0 else 'GEMV_REJECTED',
                         sampling_CI='NOT_CLAIMED; cluster SE is not a confidence interval',
                         nominal_protected_MAC_updates=base.exposure(G)['native_channels']*512,
                         nominal_checks=0 if policy==0 else base.exposure(G)['groups'])
                for cut in (1,2,3):row['returned_AND_relative_L2_le_{}pct'.format(cut)]=d['accepted_l2_le_{}pct'.format(cut)]
                for name2 in NUMERIC:
                    row['mean_'+name2+'_covered']=d[name2]
                    row['mean_'+name2+'_cluster_SE']=SE[name2]
                    row['accepted_mean_'+name2]=d['accepted_'+name2]/accepted if accepted else None
                    row['DUE_raw_mean_'+name2]=d['due_'+name2]/due if due and policy else None
                    row['max_observed_'+name2]=float(maximum[im,policy,ip,NUMERIC.index(name2)])
                for key in WORK:row['mean_'+key]=d[key]
                row['retry_MAC_fraction_of_nominal']=d['retry_group_mac_updates']/row['nominal_protected_MAC_updates']
                rows.append(row)
    with (Path(output)/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for filename,fields in [
        ('error_rates.csv',['DUE_probability','wrong_return_probability','exact_return_probability','DUE_cluster_SE','wrong_return_cluster_SE','DUE_tail_only_upper']),
        ('l2_errors.csv',[k for k in rows[0] if any(s in k for s in ('L2','NMSE','SSE','Linf'))]),
        ('retry_costs.csv',[k for k in rows[0] if k.startswith('mean_retry')]+['retry_MAC_fraction_of_nominal'])]:
        keys=['g','L','hard_mode','policy','p_eff']
        with (Path(output)/filename).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=keys+fields);w.writeheader();w.writerows({k:r[k] for k in keys+fields} for r in rows)
    lines=['# LP6 g61 L4096 high-p results','',
           'Functional B8/ACC32 model, no native LPDDR6 timing. RAW means correction OFF with the same protected DATA mapping; DUE is not applicable without a detector. Means include rejected raw diagnostics and have separate accepted-only denominators. Estimates retain Monte Carlo error; tail-only upper and cluster SE are not confidence intervals.','',
           '|p_eff|mode|policy|DUE probability|wrong return probability|mean relative L2|accepted mean relative L2|mean NMSE|',
           '|---|---|---|---:|---:|---:|---:|---:|']
    for r in rows:
        lines.append('|{}|{}|{}|{}|{}|{}|{}|{}|'.format(r['p_eff'],r['hard_mode'],r['policy'],r['DUE_probability'],r['wrong_return_probability'],r['mean_relative_L2_covered'],r['accepted_mean_relative_L2'],r['mean_NMSE_covered']))
    (Path(output)/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    base.atomic(Path(output)/'REPORT_HASHES.json',{n:base.sha_file(Path(output)/n) for n in ('summary.csv','error_rates.csv','l2_errors.csv','retry_costs.csv','RESULTS.md')})
    return rows


def input_check(data,draws):
    gate=base.load(PUBLISHED/'dataset_gate.json');audit=base.load(PUBLISHED/'independent_audit.json')
    paths={base.REPO/k:v for k,v in audit['source_sha256'].items()}
    for folder in (ROOT,low.ROOT,low.upstream.ROOT):
        paths.update({p:base.sha_file(p) for p in folder.glob('*.py')})
    for p in [ROOT/'kernel.cpp',ROOT/'config.json',ROOT/'KERNEL_CHANGES.patch']:paths[p]=base.sha_file(p)
    for item in gate['checked_files']:paths[Path(data)/item['file']]=item['sha256']
    paths[Path(draws)]=low.previous.FROZEN_DRAWS_SHA
    for p,h in paths.items():
        if base.sha_file(p)!=h:raise RuntimeError('input/source hash mismatch '+str(p))
    split=base.load(PUBLISHED/'input_split.json');compared=0
    with gzip.open(str(draws),'rt') as f:
        for line in f:
            d=json.loads(line)
            if d['g']==G:
                if draw_at(data,split,d['F'],d['rep'])!=d:raise RuntimeError('legacy first draw generator mismatch')
                compared+=1
    if compared!=16000:raise RuntimeError('legacy first draw coverage mismatch')
    return split,{str(p):h for p,h in paths.items()}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('data','draws','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--workers',type=int,default=63);a=p.parse_args()
    a.data,a.draws,a.output=[v.resolve() for v in (a.data,a.draws,a.output)]
    if a.output.exists() or a.data==a.output or a.data in a.output.parents:p.error('new separate output required')
    affinity=sorted(os.sched_getaffinity(0));workers=min(a.workers,63,len(affinity)-1)
    if workers<1:p.error('reserve one logical CPU')
    a.output.mkdir(parents=True);(a.output/'chunks').mkdir();start=time.monotonic();rp=a.output/'run_receipt.json'
    receipt=dict(status='VALIDATING',pid=os.getpid(),start_tick=Path('/proc/self/stat').read_text().split()[21],
                 started_at=base.now(),config=CONFIG,workers=workers,affinity=affinity[:-1],reserved_cpu=affinity[-1],
                 command=sys.argv,wall_time_limit_seconds=None,automatic_resume=False,
                 resource_limits={k:resource.getrlimit(v) for k,v in [('AS',resource.RLIMIT_AS),('CPU',resource.RLIMIT_CPU)]})
    base.atomic(rp,receipt);cache=None
    try:
        split,paths=input_check(a.data,a.draws);receipt['monitored_sha256']=paths
        binary=ROOT/'build/kernel'
        if not binary.exists():raise RuntimeError('run validation/build before full')
        receipt['binary_sha256']=base.sha_file(binary)
        K=max(binomial(EXPOSURE,p)['Fmax'] for p in PS);n=CONFIG['first_draws_per_F'];chunk=CONFIG['chunk_draws']
        plan=[dict(F=F,start=s,n=min(chunk,n-s)) for F in range(K+1) for s in range(0,n,chunk)]
        base.atomic(a.output/'first_draw_plan.json',dict(namespace=base.NAMESPACE,phase='confirmation',g=G,Fmax=K,n_per_F=n,
                    first_draws=(K+1)*n,legacy_first_draws_verified=16000,strata={p:binomial(EXPOSURE,p) for p in PS},jobs=plan))
        estimate=sum(len(split['records']['confirmation'][m]) for m in split['modules'])*10000000
        shm=Path('/dev/shm');cachedir=shm if shm.exists() and shutil.disk_usage(shm).free>estimate+20*1024**3 else a.output
        cache=cachedir/('pim_highp_fixture_'+str(os.getpid()));cache.mkdir(exist_ok=False)
        receipt.update(status='RUNNING',first_draws=(K+1)*n,expected_chunks=len(plan),fixture_cache=str(cache),
                       fixture_cache_medium='RAM_TMPFS' if cachedir==shm else 'DISK',first_Fmax={p:binomial(EXPOSURE,p)['Fmax'] for p in PS})
        os.sched_setaffinity(0,affinity[:-1]);base.atomic(rp,receipt)
        tasks=((str(a.data),str(a.output),str(cache),split,j['F'],j['start'],j['n'],str(binary)) for j in plan)
        completed=[]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            pending={pool.submit(run_chunk,t) for t in itertools.islice(tasks,workers)}
            while pending:
                done,pending=wait(pending,return_when=FIRST_COMPLETED)
                completed.extend(f.result() for f in done)
                pending.update(pool.submit(run_chunk,t) for t in itertools.islice(tasks,len(done)))
        completed.sort(key=lambda r:(r['F'],r['start']));base.atomic(a.output/'chunks.json',completed)
        rows=summarize(a.output,completed)
        receipt.update(status='AUDITING',summary_rows=len(rows));base.atomic(rp,receipt)
        import highp_audit
        result=highp_audit.audit(a.output,a.data,split,workers)
        for p,h in paths.items():
            if base.sha_file(p)!=h:raise RuntimeError('input/source changed '+p)
        if base.sha_file(binary)!=receipt['binary_sha256']:raise RuntimeError('binary changed')
        shutil.rmtree(cache);receipt['fixture_cache_removed_after_success']=True
        receipt.update(status='DONE',finished_at=base.now(),elapsed_seconds=time.monotonic()-start,
                       summary_sha256=base.sha_file(a.output/'summary.csv'),independent_audit_sha256=base.sha_file(a.output/'independent_audit.json'))
        base.atomic(a.output/'COMPLETED.json',dict(status='DONE',finished_at=receipt['finished_at'],summary_rows=len(rows)))
    except BaseException as error:
        receipt.update(status='FAILED',error=repr(error),finished_at=base.now());raise
    finally:base.atomic(rp,receipt)


if __name__=='__main__':main()
