"""Run all frozen paired PIM trials with complete numerical metrics and audit."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from functools import lru_cache
import csv
import gzip
import itertools
import json
import math
import os
from pathlib import Path
import resource
import sys
import tempfile
import time
import shutil

from engine import ROOT,base,previous,upstream,POLICIES,METRICS,NUMERIC,WORK,replay,aggregate_row
np=base.np
SHAPE=(3,7,6,3,4,8,len(METRICS))


@lru_cache(maxsize=6)
def gold_array(data,module):return np.load(str(Path(data)/'modules'/module/'Y_ref_int64.npy'),mmap_mode='r')


def gold_norm(data,module,index):
    y=gold_array(str(data),module)[index]
    if int(np.max(np.abs(y)))**2*len(y)>=2**63:raise RuntimeError('gold norm requires wider arithmetic')
    return int(np.dot(y,y))


def run_chunk(task):
    archived,data,output,receipt,draws=task
    archived,data,output=map(Path,(archived,data,output));source=archived/'chunks'/receipt['file']
    if shutil.disk_usage(output).free<20*1024**3:raise RuntimeError('20 GiB free disk guard')
    if base.sha_file(source)!=receipt['sha256']:raise RuntimeError('archived raw chunk hash mismatch')
    binary=archived/'kernel'
    final=output/'chunks'/source.name;temp=final.with_suffix('.tmp')
    total=np.zeros((7,6,3,4,len(METRICS)),dtype=np.float64)
    maxes=np.zeros((7,6,3,len(NUMERIC)),dtype=np.float64)
    pairs=tuple(itertools.product(base.LS,base.MODES));zero_reuse=0;leaf_count=0
    with tempfile.TemporaryDirectory(dir=str(output)) as scratch,gzip.open(str(source),'rt') as src,gzip.open(str(temp),'wt',compresslevel=3) as dest:
        fixture=Path(scratch)/'fixture.bin'
        for draw in draws:
            old=[json.loads(next(src)) for _ in pairs]
            for r,(L,mode) in zip(old,pairs):
                if any(r[k]!=draw[k] for k in ('draw_key','g','F','module','array_row','hard_lane')) or (r['L'],r['mode'])!=(L,mode):
                    raise RuntimeError('archived row/draw binding mismatch')
            needed=any(r['first_failed'] or not all(v['accepted_exact'] for v in r['estimates'][POLICIES[0]].values()) for r in old)
            Q=gold_norm(data,draw['module'],draw['array_row'])
            def consume(query):
                nonlocal zero_reuse,leaf_count
                for (L,mode),archived_row in zip(pairs,old):
                    row=replay(query,archived_row,draw,Q)
                    dest.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
                    v,m=aggregate_row(row);i=base.LS.index(L);j=base.MODES.index(mode)
                    total[i,j]+=v;maxes[i,j]=np.maximum(maxes[i,j],m)
                    zero_reuse+=row['exact_zero_reused'];leaf_count+=1+len(row['once'])+len(row['twice'])
            if needed:
                _,binding=base.prepare_fixture(data,output/'R_cache',draw['module'],draw['array_row'],draw['g'],fixture)
                if int(binding['gold_squared_norm'])!=Q or any(r['fixture_sha256']!=binding['fixture_sha256'] for r in old):
                    raise RuntimeError('full actual fixture/gold binding mismatch')
                with previous.kernel_session(binary,fixture) as query:consume(query)
            else:consume(None)
        if next(src,None) is not None:raise RuntimeError('extra archived rows')
    os.replace(str(temp),str(final))
    stats=final.with_suffix('.stats.npz');np.savez_compressed(str(stats),totals=total,maxes=maxes)
    result=dict(file=final.name,sha256=base.sha_file(final),draws=len(draws),g=draws[0]['g'],F=draws[0]['F'],
                archived_chunk_sha256=receipt['sha256'],stats=stats.name,stats_sha256=base.sha_file(stats),
                exact_zero_rows_reused=zero_reuse,numerical_leaves=leaf_count)
    if any((d['g'],d['F'])!=(result['g'],result['F']) for d in draws):raise RuntimeError('mixed chunk strata')
    base.atomic(final.with_suffix('.receipt.json'),result)
    return result


def collect(output,receipts):
    totals=np.zeros(SHAPE,dtype=np.float64);counts=Counter();maxes=np.zeros((3,7,6,3,len(NUMERIC)))
    for r in receipts:
        p=Path(output)/'chunks'/r['stats']
        if base.sha_file(p)!=r['stats_sha256']:raise RuntimeError('stats checksum mismatch')
        with np.load(str(p)) as s:
            g=base.GS.index(r['g']);totals[g,:,:,:,:,r['F']]+=s['totals']
            maxes[g]=np.maximum(maxes[g],s['maxes'])
        counts[(r['g'],r['F'])]+=r['draws']
    return totals,counts,maxes


def summary(output,receipts,expected_per_F=2000):
    totals,counts,maxes=collect(output,receipts)
    if counts!=Counter({(g,F):expected_per_F for g in base.GS for F in range(8)}):raise RuntimeError('incomplete first-draw stratum coverage')
    rows=[]
    for ig,g in enumerate(base.GS):
        for il,L in enumerate(base.LS):
            for im,mode in enumerate(base.MODES):
                for policy,name in enumerate(POLICIES):
                    for ip,p in enumerate(base.PS):
                        st=base.strata(g)[p];weights=np.asarray(list(map(float,st['weights'])))
                        values=np.dot(weights,totals[ig,il,im,policy,ip,:len(weights)])/expected_per_F
                        d=dict(zip(METRICS,map(float,values)));covered=d['final_due']+d['accepted_exact']+d['wrong_accepted']
                        accepted=d['accepted_exact']+d['wrong_accepted'];tail=float(st['tail'])+d['retry_omitted_tail']
                        if not math.isclose(covered+tail,1,abs_tol=5e-13,rel_tol=0):raise RuntimeError('covered/tail partition')
                        r=dict(g=g,L=L,hard_mode=mode,policy=name,p_eff=p,first_draws_per_F=expected_per_F,
                               covered_mass=covered,first_omitted_tail=float(st['tail']),weighted_retry_omitted_tail=d['retry_omitted_tail'],
                               tail_only_DUE_upper=min(1,d['final_due']+tail),tail_only_SDC_upper=min(1,d['wrong_accepted']+tail),
                               mean_sampling_CI='NOT_COMPUTED',DUE_diagnostic_scope='rejected raw vector; not a returned output',
                               nominal_protected_MAC_updates=base.exposure(g)['native_channels']*512,
                               nominal_checks=base.exposure(g)['groups']*(4096//L))
                        r.update({k:d[k] for k in previous.BINARY_METRICS});r['returned_probability']=accepted
                        for k in NUMERIC:
                            r['mean_'+k+'_covered']=d[k]
                            r['accepted_mean_'+k]=d['accepted_'+k]/accepted if accepted else None
                            r['DUE_raw_mean_'+k]=d['due_'+k]/d['final_due'] if d['final_due'] else None
                            r['max_observed_'+k]=float(maxes[ig,il,im,policy,NUMERIC.index(k)])
                        for k in WORK:r['mean_'+k]=d[k]
                        for scope in ('group','wave'):
                            k='retry_'+scope+'_mac_updates'
                            r[k+'_fraction_of_nominal']=d[k]/r['nominal_protected_MAC_updates']
                            r[k+'_stddev']=math.sqrt(max(0,d[k+'_squared']-d[k]**2))
                        rows.append(r)
    with (Path(output)/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rows


def input_gate(args):
    archived=Path(args.one_retry_run);data=Path(args.data);draws=Path(args.draws)
    audit=base.load(archived/'independent_audit.json');receipt=base.load(archived/'run_receipt.json')
    if audit['status']!='PASS' or receipt['status']!='DONE':raise RuntimeError('prior campaign not audited DONE')
    for name,key in [('summary.csv','summary_sha256'),('chunks.json','chunks_manifest_sha256'),('dataset_gate.json','dataset_gate_sha256')]:
        if base.sha_file(archived/name)!=audit[key]:raise RuntimeError('prior audited metadata checksum mismatch')
    if base.sha_file(draws)!=previous.FROZEN_DRAWS_SHA or base.sha_file(archived/'kernel')!=audit['binary_sha256']:
        raise RuntimeError('frozen draw/kernel mismatch')
    paths={base.REPO/k:v for k,v in audit['source_sha256'].items()}
    for folder in (ROOT,upstream.ROOT):
        paths.update({p:base.sha_file(p) for p in folder.glob('*.py')})
    for x in base.load(archived/'dataset_gate.json')['checked_files']:paths[data/x['file']]=x['sha256']
    paths.update({draws:previous.FROZEN_DRAWS_SHA,archived/'kernel':audit['binary_sha256']})
    for p,h in paths.items():
        if base.sha_file(p)!=h:raise RuntimeError('frozen source/operand mismatch '+str(p))
    return {str(p):h for p,h in paths.items()}


def check_paths(paths):
    for p,h in paths.items():
        if base.sha_file(p)!=h:raise RuntimeError('source/operand changed during campaign '+p)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('one-retry-run','draws','data','output'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--workers',type=int,default=63);args=p.parse_args()
    args.one_retry_run,args.draws,args.data,args.output=[x.resolve() for x in (args.one_retry_run,args.draws,args.data,args.output)]
    if args.output.exists() or any(x==args.output or x in args.output.parents for x in (args.one_retry_run,args.data)):
        p.error('new, separate output required; no automatic resume')
    affinity=sorted(os.sched_getaffinity(0));workers=min(args.workers,63,len(affinity)-1)
    if workers<1:p.error('one logical CPU must remain reserved')
    args.output.mkdir(parents=True);(args.output/'chunks').mkdir()
    rp=args.output/'run_receipt.json';start=time.monotonic()
    manifest=dict(status='VALIDATING',pid=os.getpid(),start_tick=Path('/proc/self/stat').read_text().split()[21],
                  started_at=base.now(),workers=workers,reserved_cpu=affinity[-1],affinity=affinity[:-1],
                  config=dict(g=base.GS,L=base.LS,p_eff=base.PS,policies=POLICIES,inner_nonzero_F_repetitions=4),
                  command=sys.argv,automatic_resume=False,wall_time_limit_seconds=None,
                  resource_limits={k:resource.getrlimit(v) for k,v in [('AS',resource.RLIMIT_AS),('CPU',resource.RLIMIT_CPU)]})
    base.atomic(rp,manifest)
    try:
        paths=input_gate(args);manifest['monitored_sha256']=paths
        with gzip.open(str(args.draws),'rt') as f:draws=[json.loads(s) for s in f]
        if len(draws)!=48000 or len({d['draw_key'] for d in draws})!=48000:raise RuntimeError('draw coverage mismatch')
        refs=base.load(args.one_retry_run/'chunks.json')
        if len(refs)!=6000 or any(r['file']!='{:05d}.jsonl.gz'.format(i) or r['draws']!=8 for i,r in enumerate(refs)):
            raise RuntimeError('prior chunk coverage mismatch')
        os.sched_setaffinity(0,affinity[:-1]);manifest['status']='RUNNING';base.atomic(rp,manifest)
        tasks=((str(args.one_retry_run),str(args.data),str(args.output),ref,draws[i*8:i*8+8]) for i,ref in enumerate(refs))
        receipts=[]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            pending={pool.submit(run_chunk,t) for t in itertools.islice(tasks,workers)}
            while pending:
                done,pending=wait(pending,return_when=FIRST_COMPLETED)
                receipts.extend(job.result() for job in done)
                pending.update(pool.submit(run_chunk,t) for t in itertools.islice(tasks,len(done)))
        receipts.sort(key=lambda x:x['file']);base.atomic(args.output/'chunks.json',receipts)
        rows=summary(args.output,receipts)
        manifest.update(status='AUDITING',summary_rows=len(rows));base.atomic(rp,manifest)
        import audit
        result=audit.audit(args.output,args.one_retry_run,args.draws,args.data,workers)
        report(args.output,rows)
        check_paths(paths)
        manifest.update(status='DONE',finished_at=base.now(),elapsed_seconds=time.monotonic()-start,
                        summary_sha256=base.sha_file(args.output/'summary.csv'),independent_audit_sha256=base.sha_file(args.output/'independent_audit.json'))
        base.atomic(args.output/'COMPLETED.json',dict(status='DONE',finished_at=manifest['finished_at'],summary_rows=len(rows)))
    except BaseException as e:
        manifest.update(status='FAILED',error=repr(e),finished_at=base.now());raise
    finally:base.atomic(rp,manifest)


def report(output,rows):
    output=Path(output)
    groups={
        'error_rates.csv':['first_due','final_due','wrong_accepted','accepted_exact','returned_probability','covered_mass','tail_only_DUE_upper','tail_only_SDC_upper'],
        'l2_errors.csv':[k for k in rows[0] if 'L2' in k or 'NMSE' in k or 'SSE' in k or 'Linf' in k],
        'retry_costs.csv':[k for k in rows[0] if 'retry' in k and 'tail' not in k]+['nominal_protected_MAC_updates','nominal_checks']}
    keys=['g','L','hard_mode','policy','p_eff']
    for name,fields in groups.items():
        with (output/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=keys+fields);w.writeheader()
            w.writerows({k:r[k] for k in keys+fields} for r in rows)
    lines=['# Paired PIM zero/one/two retry: numerical and probability results','',
           'Probability estimates are per GEMV, p_eff is per active ACC32 bit/update. Means are arithmetic, conditional-F binomial weighted covered moments. No sampling confidence interval is claimed. Tail-only upper is not a CI.',
           'All-completion L2 includes rejected DUE diagnostic raw vectors; accepted means exclude DUE. Each raw leaf saves exact SSE, Q and sparse delta. Inner retry repetitions and paired policies are not independent GEMVs. Maximum is observed across all sampled strata, not a probabilistic upper bound.','',
           '|g|L|mode|p_eff|policy|DUE %|SDC %|mean relative L2|accepted mean relative L2|mean NMSE|',
           '|---:|---:|---|---|---|---:|---:|---:|---:|---:|']
    for r in rows:
        lines.append('|{}|{}|{}|{}|{}|{:.9g}|{:.9g}|{:.9g}|{}|{:.9g}|'.format(
            r['g'],r['L'],r['hard_mode'],r['p_eff'],r['policy'],100*r['final_due'],100*r['wrong_accepted'],
            r['mean_relative_L2_covered'],r['accepted_mean_relative_L2'],r['mean_NMSE_covered']))
    (output/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    base.atomic(output/'REPORT_HASHES.json',{n:base.sha_file(output/n) for n in ('summary.csv','error_rates.csv','l2_errors.csv','retry_costs.csv','RESULTS.md')})


if __name__=='__main__':main()
