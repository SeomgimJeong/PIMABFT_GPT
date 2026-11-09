"""Fixed independent root clusters with paired p/L/mode/policy estimators."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
import csv
import gzip
import itertools
import resource
import shutil
import sys
import time

from sec_common import *

SHAPE=(len(LS),len(MODES),len(POLICIES),len(PS),len(METRICS))


def root_record(data,cache,split,kind,rep,binary):
    d=draw(data,split,kind,rep);fp,mp,b=fixture(str(data),str(cache),d['module'],d['array_row'])
    Q=int(b['Q']);scores=np.zeros(SHAPE);record=dict(draw=d,Q=str(Q),fixture_sha256=b['fixture_sha256'],nodes=[])
    with session(binary,fp,mp) as query:
        base=query(storage_command(d['W_sites'],d['X_sites']))['storage_delta'];storage=dict(base);prepared=prepare_numeric(storage)
        record['storage_delta']=base
        for node in nodes(d):
            rows=query(trial_command(d['hard_lane'],node['sites']),len(LS)*len(MODES))
            for row in rows:
                v,m=row_scores(row,storage,Q,prepared);row['metrics']=m;il=LS.index(row['L']);im=row['mode']
                for p,w in node['weights'].items():scores[il,im,:,PS.index(p),:]+=w*v
            record['nodes'].append(dict(node,rows=rows))
    return record,scores


def run_chunk(task):
    data,output,cache,split,kind,start,n,binary=task;output=Path(output)
    if shutil.disk_usage(output).free<CONFIG['minimum_free_disk_gib']*1024**3:raise RuntimeError('free disk below guard')
    p=output/'chunks'/('{}_r{:04d}.jsonl.gz'.format(kind,start));t=p.with_suffix('.tmp')
    mean=np.zeros(SHAPE);m2=np.zeros(SHAPE);keys=[];numeric_leaves=0
    with gzip.open(str(t),'wt',compresslevel=3) as f:
        for rep in range(start,start+n):
            r,s=root_record(data,cache,split,kind,rep,binary);keys.append(r['draw']['key'])
            delta=s-mean;mean+=delta/len(keys);m2+=delta*(s-mean)
            numeric_leaves+=len(r['nodes'])*len(LS)*len(MODES)*len(POLICIES)
            f.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
    os.replace(str(t),str(p));stats=p.with_suffix('.stats.npz');np.savez_compressed(str(stats),mean=mean,m2=m2)
    r=dict(file=p.name,sha256=sha(p),stats=stats.name,stats_sha256=sha(stats),storage_class=kind,start=start,n=n,
           draw_keys_sha256=sha_bytes('|'.join(keys).encode()),numeric_leaves=numeric_leaves)
    atomic(p.with_suffix('.receipt.json'),r);return r


def costs(L,policy,means):
    S=N//L;sec=policy=='SEC';protected=policy!='M0'
    d=dict(DATA_MAC_updates=(GROUPS*G if protected else M)*(N//8),
           actual_DATA_MAC_updates=M*(N//8),padding_DATA_MAC_updates=(GROUPS*G-M)*(N//8) if protected else 0,
           CHECK_MAC_updates=GROUPS*5*(N//8) if protected else 0,
           CHECK0_MAC_updates=GROUPS*2*(N//8) if protected else 0,
           CHECK1_MAC_updates=GROUPS*3*(N//8) if protected else 0,
           normal_checks=GROUPS*S if sec else 0,
           ACC_reset_count=(GROUPS*67 if protected else M)*S,
           raw_ACC_capture_bits=(GROUPS*67 if protected else M)*S*32,
           CHECK_reconstruction_digit_terms=GROUPS*5*S if protected else 0,
           modeled_group_segment_phases=GROUPS*S*3 if protected else ((M+63)//64)*S,
           correction_payload_bits_mean=64*means.get('patch',0) if sec else 0,
           exposure_bits=E if protected else M*(N//8)*32,
           timing_scope='operation ledger; no native latency claim')
    d['total_MAC_updates']=d['DATA_MAC_updates']+d['CHECK_MAC_updates']
    return d


def summarize(output,receipts):
    n=CONFIG['draws_per_storage_class'];counts=Counter();means={k:np.zeros(SHAPE) for k in CLASSES};m2={k:np.zeros(SHAPE) for k in CLASSES}
    for r in receipts:
        p=Path(output)/'chunks'/r['stats'];assert sha(p)==r['stats_sha256'];k=r['storage_class'];na=counts[k];nb=r['n']
        with np.load(str(p)) as z:
            delta=z['mean']-means[k];means[k]+=delta*nb/(na+nb);m2[k]+=z['m2']+delta**2*na*nb/(na+nb)
        counts[k]+=nb
    assert counts==Counter({k:n for k in CLASSES})
    variances={k:np.maximum(0,m2[k])/(n*(n-1)) for k in CLASSES}
    masses=storage_masses();means['ALL']=sum(masses[k]*means[k] for k in CLASSES)
    variances['ALL']=sum(masses[k]**2*variances[k] for k in CLASSES)
    rows=[];storage_tail=1-sum(masses.values())
    for scope in ('ALL',)+CLASSES:
        for il,L in enumerate(LS):
            for im,mode in enumerate(MODES):
                for it,policy in enumerate(POLICIES):
                    for ip,p in enumerate(PS):
                        v=dict(zip(METRICS,map(float,means[scope][il,im,it,ip])));se=dict(zip(METRICS,map(float,np.sqrt(variances[scope][il,im,it,ip]))))
                        covered=mass(E,p,0)*(sum(masses.values()) if scope=='ALL' else 1);tail=1-covered
                        assert abs(v['returned']+v['DUE']-covered)<2e-11
                        row=dict(g=62,L=L,hard_mode=mode,policy=policy,p_op=p,p_storage=CONFIG['p_storage'],storage_scope=scope,
                                 storage_class_mass=(None if scope=='ALL' else masses[scope]),draws_per_storage_class=n,
                                 covered_mass=covered,omitted_tail=tail,storage_omitted_tail=storage_tail,
                                 DUE_probability=v['DUE'] if policy=='SEC' else None,
                                 DUE_cluster_SE=se['DUE'] if policy=='SEC' else None,
                                 DUE_tail_only_upper=min(1,v['DUE']+tail) if policy=='SEC' else None,
                                 wrong_return_probability=v['wrong_return'],wrong_return_cluster_SE=se['wrong_return'],
                                 exact_return_probability=v['exact_return'],returned_probability=v['returned'],
                                 miscorrection_probability=v['miscorrection'] if policy=='SEC' else None,
                                 miscorrection_AND_return_probability=v['miscorrection_AND_return'] if policy=='SEC' else None,
                                 sampling_CI='NOT_CLAIMED; independent-root cluster SE and truncation tail reported separately')
                        for cut in (1,2,3):
                            row['returned_AND_relative_L2_le_{}pct'.format(cut)]=v['L2_le_{}pct'.format(cut)]
                            row['diagnostic_relative_L2_le_{}pct'.format(cut)]=v['diagnostic_L2_le_{}pct'.format(cut)]
                        for key in NUMERIC:
                            row['mean_'+key+'_covered']=v[key]
                            row['mean_'+key+'_cluster_SE']=se[key]
                            row['accepted_mean_'+key]=v['accepted_'+key]/v['returned'] if v['returned'] else None
                            row['DUE_raw_mean_'+key]=v['DUE_'+key]/v['DUE'] if v['DUE'] and policy=='SEC' else None
                        for key in COUNTS:row['mean_'+key]=v[key] if policy=='SEC' else None
                        row.update(costs(L,policy,v));rows.append(row)
    def write(name,rr,fields=None):
        with (Path(output)/name).open('w',newline='') as f:
            fields=fields or list(rr[0]);w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rr)
    write('summary_by_storage.csv',rows);allrows=[r for r in rows if r['storage_scope']=='ALL'];write('summary.csv',allrows)
    keys=['g','L','hard_mode','policy','p_storage','p_op','storage_scope','covered_mass','omitted_tail']
    for name,extra in [('error_rates.csv',[k for k in rows[0] if 'probability' in k or 'relative_L2_le' in k or k.startswith('DUE_cluster')]),
                       ('l2_errors.csv',[k for k in rows[0] if any(x in k for x in ('mean_SSE','mean_absolute_L2','mean_relative_L2','mean_NMSE','mean_Linf'))]),
                       ('costs.csv',list(costs(64,'SEC',{}))+['mean_'+k for k in COUNTS])]:write(name,rows,keys+extra)
    lines=['# SEC 62+2 storage / compute results','',
           'Functional model only. M0/RAW have no detector and DUE is N/A. Overall numeric means include rejected diagnostic vectors; accepted means use returned probability. X-corruption common to DATA/CHECK can be undetected. Cluster SE and omitted tails are not confidence intervals.','',
           '|p_op|L|mode|policy|DUE|wrong return|mean relative L2|accepted mean relative L2|',
           '|---|---:|---|---|---:|---:|---:|---:|']
    for r in allrows:lines.append('|{}|{}|{}|{}|{}|{}|{}|{}|'.format(r['p_op'],r['L'],r['hard_mode'],r['policy'],r['DUE_probability'],r['wrong_return_probability'],r['mean_relative_L2_covered'],r['accepted_mean_relative_L2']))
    (Path(output)/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    atomic(Path(output)/'REPORT_HASHES.json',{n:sha(Path(output)/n) for n in ('summary.csv','summary_by_storage.csv','error_rates.csv','l2_errors.csv','costs.csv','RESULTS.md')})
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('data','output'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--workers',type=int,default=63);a=p.parse_args();a.data=a.data.resolve();a.output=a.output.resolve()
    if a.output.exists() or a.data==a.output or a.data in a.output.parents:p.error('use a fresh separate output path')
    affinity=sorted(os.sched_getaffinity(0));workers=min(a.workers,63,len(affinity)-1)
    if workers<1:p.error('reserve one logical CPU')
    a.output.mkdir(parents=True);(a.output/'chunks').mkdir();start=time.monotonic();rp=a.output/'run_receipt.json'
    receipt=dict(status='VALIDATING',started_at=now(),pid=os.getpid(),start_tick=Path('/proc/self/stat').read_text().split()[21],
                 workers=workers,affinity=affinity[:-1],reserved_cpu=affinity[-1],wall_time_limit_seconds=None,
                 resource_limits={k:resource.getrlimit(v) for k,v in [('AS',resource.RLIMIT_AS),('CPU',resource.RLIMIT_CPU)]},
                 config=CONFIG,command=sys.argv,automatic_resume=False)
    atomic(rp,receipt);cache=None
    try:
        split,paths=input_check(a.data);receipt['monitored_sha256']=paths;binary=ROOT/'build/kernel'
        if not binary.exists():raise RuntimeError('validate/build first')
        receipt['binary_sha256']=sha(binary);n=CONFIG['draws_per_storage_class'];chunk=CONFIG['chunk_draws']
        plan=[dict(storage_class=k,start=s,n=min(chunk,n-s)) for k in CLASSES for s in range(0,n,chunk)]
        atomic(a.output/'plan.json',dict(jobs=plan,root_draws=len(CLASSES)*n,compute_nodes_per_root=9,compute_strata={p:distribution(E,p) for p in PS},
               storage_masses=storage_masses(),storage_W=distribution(EW,CONFIG['p_storage']),storage_X=distribution(EX,CONFIG['p_storage'])))
        estimate=sum(len(split['records']['confirmation'][m]) for m in split['modules'])*10000000
        shm=Path('/dev/shm');parent=shm if shm.exists() and shutil.disk_usage(shm).free>estimate+20*1024**3 else a.output
        cache=parent/('pim_sec62_fixtures_'+str(os.getpid()));cache.mkdir(exist_ok=False)
        receipt.update(status='RUNNING',expected_chunks=len(plan),root_draws=len(CLASSES)*n,fixture_cache=str(cache),
                       fixture_cache_medium='RAM_TMPFS' if parent==shm else 'DISK')
        os.sched_setaffinity(0,affinity[:-1]);atomic(rp,receipt)
        tasks=((str(a.data),str(a.output),str(cache),split,j['storage_class'],j['start'],j['n'],str(binary)) for j in plan);done=[]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            pending={pool.submit(run_chunk,t) for t in itertools.islice(tasks,workers)}
            while pending:
                completed,pending=wait(pending,return_when=FIRST_COMPLETED);done.extend(f.result() for f in completed)
                pending.update(pool.submit(run_chunk,t) for t in itertools.islice(tasks,len(completed)))
        done.sort(key=lambda r:(CLASSES.index(r['storage_class']),r['start']));atomic(a.output/'chunks.json',done)
        rows=summarize(a.output,done);receipt.update(status='AUDITING',summary_rows=len(rows));atomic(rp,receipt)
        import audit
        audit.audit(a.output,a.data,split,workers)
        for path,h in paths.items():assert sha(path)==h,'input/source changed '+path
        assert sha(binary)==receipt['binary_sha256'],'binary changed'
        shutil.rmtree(cache);receipt['fixture_cache_removed_after_success']=True
        receipt.update(status='DONE',finished_at=now(),elapsed_seconds=time.monotonic()-start,
                       summary_sha256=sha(a.output/'summary.csv'),audit_sha256=sha(a.output/'independent_audit.json'))
        atomic(a.output/'COMPLETED.json',dict(status='DONE',finished_at=receipt['finished_at'],summary_rows=len(rows)))
    except BaseException as e:receipt.update(status='FAILED',finished_at=now(),error=repr(e));raise
    finally:atomic(rp,receipt)


if __name__=='__main__':main()
