"""2000 independent held-out-input roots; 80 paired nonzero count strata/root."""
import argparse
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
import gzip
import multiprocessing as mp
import resource
import shutil
import sys
import time
import traceback
from common import *


def init_worker(cpus):
    os.sched_setaffinity(0,{cpus[(mp.current_process()._identity[-1]-1)%len(cpus)]})


def root_record(data,cache,split,rep,binary):
    selected=draw(data,split,rep);fp,mpath,binding=fixture(str(data),str(cache),selected['module'],selected['array_row'])
    _,_,ys=arrays(str(data),selected['module']);gold=ys[selected['array_row']];Q=int(binding['Q']);responses=[];importance=[]
    result=dict(draw=selected,Q=str(Q),fixture_sha256=binding['fixture_sha256'],module_sha256=binding['module_sha256'],gold_sha256=binding['gold_sha256'],nodes=[])
    with session(binary,fp,mpath) as query:
        for node in nodes(rep):
            ws,muls,adds,outs=node['sites'];stored=query(storage_command(ws))['storage_delta'];rows=query(trial_command(muls,adds,outs),len(LS));values=[]
            assert [r['L'] for r in rows]==list(LS)
            for row in rows:
                scores,metrics=row_scores(row,gold,dict(stored),Q);values.append(scores);row['metrics']=metrics
            responses.append(values);importance.append(weights(node));result['nodes'].append(dict(node,storage_delta=stored,rows=rows))
    zero=healthy_scores();response=np.asarray(responses)-zero;matrix=np.asarray(importance)
    scores=np.einsum('nlpm,nq->lpqm',response,matrix,optimize=True)
    scores+=zero[None,None,None,:]*covered_masses()[None,None,:,None]
    result['numeric_policy_leaves']=80*len(LS)*3
    return result,scores


def run_chunk(task):
    data,output,cache,split,start,count,binary=task;output=Path(output)
    if shutil.disk_usage(output).free<20*1024**3:raise RuntimeError('20GiB free-disk guard')
    path=output/'chunks'/f'root_{start:07d}.jsonl.gz';temporary=path.with_suffix('.partial');mean=np.zeros(SHAPE);m2=np.zeros(SHAPE);reps=[]
    with gzip.open(temporary,'wt',compresslevel=3) as f:
        for rep in range(start,start+count):
            record,score=root_record(data,cache,split,rep,binary);reps.append(rep);delta=score-mean;mean+=delta/len(reps);m2+=delta*(score-mean)
            f.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n')
    os.replace(temporary,path);stats=path.with_suffix('.stats.npz');np.savez_compressed(stats,mean=mean,m2=m2)
    receipt=dict(status='DONE',file=path.name,sha256=sha(path),stats=stats.name,stats_sha256=sha(stats),start=start,n=count,root_reps=reps,numeric_policy_leaves=count*80*len(LS)*3,
                 worker_pid=os.getpid(),affinity=sorted(os.sched_getaffinity(0)))
    atomic(path.with_suffix('.receipt.json'),receipt);return receipt


def merge_statistics(output,receipts):
    mean=np.zeros(SHAPE);m2=np.zeros(SHAPE);n=0
    for receipt in sorted(receipts,key=lambda r:r['start']):
        path=Path(output)/'chunks'/receipt['stats'];assert sha(path)==receipt['stats_sha256']
        with np.load(path) as z:
            count=receipt['n'];delta=z['mean']-mean;mean+=delta*count/(n+count);m2+=z['m2']+delta**2*n*count/(n+count);n+=count
    assert n>1
    return n,mean,np.maximum(0,m2)/(n*(n-1))


def resources(requested):
    cpus=sorted(os.sched_getaffinity(0));reserve=cpus[-1];maximum=63;path=HERE.parent/'core_config.txt'
    if path.exists():
        lines=[x.split('#')[0].strip() for x in path.read_text().splitlines()];lines=[x for x in lines if x]
        if lines:
            assert len(lines)==1 and lines[0].isdigit() and int(lines[0])>0,'invalid core_config.txt';maximum=min(maximum,int(lines[0]))
    count=min(requested or maximum,maximum,len(cpus)-1);assert count>0
    return cpus[:count],reserve


def execute(data,output,workers):
    import validate
    import reports
    import audit
    data=Path(data).resolve();output=Path(output).resolve();assert not output.exists(),'use a fresh output directory';output.mkdir(parents=True);(output/'chunks').mkdir()
    cpus,reserve=resources(workers);start=time.monotonic();receipt=dict(status='VALIDATING',pid=os.getpid(),pid_start_tick=Path('/proc/self/stat').read_text().split()[21],started_at=now(),expected_roots=NROOTS,completed_roots=0,
        workers=len(cpus),worker_cpus=cpus,reserved_cpu=reserve,wall_time_limit_seconds=None,stage_time_limit_seconds=None,RAM_limit_bytes=None,
        resource_limits=dict(CPU=resource.getrlimit(resource.RLIMIT_CPU),AS=resource.getrlimit(resource.RLIMIT_AS)),automatic_resume=False,automatic_retry=False,git_publication=False)
    atomic(HERE/'latest.json',dict(run=str(output)));atomic(output/'manifest.json',receipt);cache=None
    try:
        build=validate.build();atomic(output/'build_receipt.json',build);binary=build['binary']
        qualification=load(HERE/'build/validation/VALIDATION.json')
        assert qualification['status']=='PASS' and qualification['binary_sha256']==build['binary_sha256'] and qualification.get('actual',{}).get('status')=='PASS','run ./run.sh validate first'
        for path,digest in qualification['source_hashes'].items():assert sha(REPO/path)==digest,'qualified source changed '+path
        split,input_hashes=input_check(data);frozen=source_hashes();atomic(output/'source_hashes.json',frozen);atomic(output/'input_hashes.json',input_hashes);atomic(output/'validation.json',qualification)
        snapshot=dict(request=REQUEST,independent_root_clusters=NROOTS,conditional_count_strata=81,nonzero_nodes_per_root=80,probability_combinations=len(PROBS),L=list(LS),policies=list(POLICIES),namespace=NAMESPACE,
                      count_laws=laws(),output_super_universe_L=64,maximum_sampling_exposures=EMAX,tail_per_family=TAIL,estimator='analytic healthy baseline + independently weighted nonzero-stratum response deltas',
                      final_output='trusted exact INT64 merge followed by healthy signed INT32 serialization; all metrics score that returned format')
        atomic(output/'config_snapshot.json',snapshot)
        # Temporary typed fixtures are shared per module/input within this run;
        # original capture/model/source trees are never replicated.
        shared=Path('/dev/shm')
        parent=shared if shared.exists() and shutil.disk_usage(shared).free>30*1024**3 else output
        cache=parent/('pim_sec60_fixtures_'+str(os.getpid()));cache.mkdir()
        # Separate pilot roots are outside the main 0..1999 range.
        gate=output/'validation/pipeline';gate.mkdir(parents=True);(gate/'chunks').mkdir()
        pilot=run_chunk((str(data),str(gate),str(cache),split,1000000,4,binary));atomic(gate/'chunks.json',[pilot]);reports.summarize(gate,[pilot],expected_roots=4);audit.audit(gate,data,split,expected_roots=4)
        atomic(output/'validation/PIPELINE_GATE.json',dict(status='PASS',independent_pilot_roots=4,pilot_root_start=1000000,new_main_roots=0,summary_rows=3024))
        plan=[dict(start=s,n=min(CHUNK,NROOTS-s)) for s in range(0,NROOTS,CHUNK)];atomic(output/'plan.json',dict(jobs=plan,expected_roots=NROOTS))
        receipt.update(status='RUNNING',expected_chunks=len(plan),completed_chunks=0,fixture_cache=str(cache),main_started_at=now());atomic(output/'manifest.json',receipt)
        os.sched_setaffinity(0,set(cpus));tasks=iter((str(data),str(output),str(cache),split,j['start'],j['n'],binary) for j in plan);done=[];written=0
        with ProcessPoolExecutor(max_workers=len(cpus),mp_context=mp.get_context('spawn'),initializer=init_worker,initargs=(cpus,)) as pool:
            pending={}
            def submit():
                task=next(tasks,None)
                if task is not None:pending[pool.submit(run_chunk,task)]=task[4]
            for _ in cpus:submit()
            while pending:
                finished,_=wait(pending,return_when=FIRST_COMPLETED)
                for future in finished:
                    pending.pop(future);r=future.result();done.append(r);written+=(output/'chunks'/r['file']).stat().st_size
                    if written>64*1024**3:raise RuntimeError('64GiB output guard')
                    submit()
                receipt.update(completed_chunks=len(done),completed_roots=sum(r['n'] for r in done),updated_at=now());atomic(output/'manifest.json',receipt)
        done.sort(key=lambda r:r['start']);atomic(output/'chunks.json',done);assert sum(r['n'] for r in done)==NROOTS
        receipt.update(status='REPORTING');atomic(output/'manifest.json',receipt);reports.summarize(output,done)
        receipt.update(status='AUDITING');atomic(output/'manifest.json',receipt);audit.audit(output,data,split)
        for path,digest in input_hashes.items():assert sha(path)==digest,'input changed '+path
        for path,digest in frozen.items():assert sha(REPO/path)==digest,'source changed '+path
        assert sha(binary)==build['binary_sha256']
        shutil.rmtree(cache);receipt.update(status='DONE',finished_at=now(),elapsed_seconds=time.monotonic()-start,summary_rows=3024,fixture_cache_removed=True,summary_sha256=sha(output/'summary.csv'),audit_sha256=sha(output/'independent_audit.json'))
        atomic(output/'completion.json',receipt);(output/'DONE').write_text(now()+'\n');return 0
    except BaseException as error:
        receipt.update(status='FAILED_WITH_PRESERVED_RESULTS',finished_at=now(),error=repr(error));(output/'failure.txt').write_text(traceback.format_exc());atomic(output/'completion.json',receipt);(output/'FAILED').write_text(repr(error));return 1
    finally:atomic(output/'manifest.json',receipt)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',nargs='?',choices=['full','launch','status','report'],default='full');p.add_argument('--data',type=Path,default=DEFAULT_DATA);p.add_argument('--output',type=Path);p.add_argument('--workers',type=int);a=p.parse_args()
    if a.mode=='status':
        root=a.output or Path(load(HERE/'latest.json')['run']);print(json.dumps(load(root/'manifest.json'),indent=2));return 0
    if a.mode=='report':
        import reports
        root=a.output or Path(load(HERE/'latest.json')['run']);reports.summarize(root,load(root/'chunks.json'));return 0
    output=a.output or HERE/'runs'/('campaign_'+datetime.now().astimezone().strftime('%Y%m%dT%H%M%S_%f%z'))
    if a.mode=='launch':
        (HERE/'launches').mkdir(exist_ok=True);log=HERE/'launches'/(output.name+'.log')
        command=[sys.executable,'-B',str(Path(__file__).resolve()),'full','--data',str(a.data),'--output',str(output)]
        if a.workers:command+=['--workers',str(a.workers)]
        with log.open('w') as f:child=subprocess.Popen(command,cwd=HERE,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        receipt=dict(pid=child.pid,log=str(log),run=str(output),command=command,launched_at=now());atomic(HERE/'launches'/('launch_'+str(child.pid)+'.json'),receipt);print(json.dumps(receipt,indent=2));return 0
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/campaign.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return execute(a.data,output,a.workers)


if __name__=='__main__':raise SystemExit(main())
