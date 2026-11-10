#!/usr/bin/env python3
"""Actual-only DEC g8 campaign; source/data frozen; no duration limit."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from datetime import datetime
import fcntl
import gzip
import hashlib
import importlib.util
import json
import math
import multiprocessing as mp
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time
import traceback
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
INPUTS=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-05_real_decode_dec_g4_mc/inputs/fixtures_f699623443720d28.json')
BUILD=PAIRS=CPUS=BASELINES=None


def load(p):return json.loads(Path(p).read_text())
def now():return datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def atomic(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.writing')
    t.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(t,p)
def module(name,path):
    if name in sys.modules:return sys.modules[name]
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def seed(namespace,key,rep,role):return int.from_bytes(hashlib.sha256(('%s|%s|%d|%s'%(namespace,key,rep,role)).encode()).digest()[:8],'little')
def seeds(cfg,key,rep):return dict(W=0,x=0,data=seed(cfg['data_fault_seed_namespace'],key,rep,'DATA'),check=seed(cfg['check_fault_seed_namespace'],key,rep,'CHECK'))
def profile(cfg,L,p=None):return dict(M=4096,N=4096,g=8,t=2,L=L,p=cfg['p_logical_maj3_result_bit'] if p is None else p,architecture='wx_pud_hierarchical_checked_tree',schedule='balanced_tree_growing_level_width',input_family='actual_decode_fixed',graph_version='native_mat16_checkpoint_tree_small_L_v2',scalar=False,trace=False)


def sources(build):
    paths={str(p.relative_to(REPO)):sha(p) for p in HERE.rglob('*') if p.is_file() and
           not any(v in ('runs','build','launches','__pycache__','execution_artifacts') for v in p.relative_to(HERE).parts) and
           p.name!='latest.json' and p.suffix in ('.py','.cpp','.hpp','.inc','.json','.sh')}
    paths.update(build['source_hashes'])
    for rel in ('src/hierarchy.hpp','src/kernel.cpp','validation/literal_reference.py'):
        p=HERE.parent/'2026-11-01_cs1_sec_dec_tec_frontier'/rel;paths[str(p.relative_to(REPO))]=sha(p)
    return paths
def check_sources(bindings):
    for rel,h in bindings.items():
        if sha(REPO/rel)!=h:raise RuntimeError('frozen source changed: '+rel)


def resources(requested):
    available=sorted(os.sched_getaffinity(0));reserve=available[-1];busy=set();preserved=[]
    for pid in (2946453,2946454):
        p=Path('/proc')/str(pid)
        if not p.exists():continue
        cmd=p.joinpath('cmdline').read_bytes().replace(b'\x00',b' ').decode()
        if 'gem5.opt' in cmd and '2026-11-08_gem5_L1_L2_resume' in cmd:
            aff=os.sched_getaffinity(pid);busy.update(aff);preserved.append(dict(pid=pid,start_tick=p.joinpath('stat').read_text().split()[21],affinity=sorted(aff)))
    usable=[x for x in available if x!=reserve and x not in busy]
    if not usable:raise RuntimeError('no CPU remains after existing gem5 and reserve')
    cap=63;path=HERE.parent/'core_config.txt'
    if path.exists():
        lines=[line.split('#',1)[0].strip() for line in path.read_text().splitlines()];lines=[s for s in lines if s]
        if lines:
            if len(lines)!=1 or not lines[0].isdigit() or int(lines[0])<1:raise ValueError('core_config.txt needs one positive integer')
            cap=min(cap,int(lines[0]))
    count=min(requested or cap,cap,len(usable));return count,usable[:count],reserve,preserved


def baseline_index(cfg,fixtures):
    out={};bindings={};checked=0;wanted={f['key'] for f in fixtures}
    for folder,levels in [('2026-11-05_dec_g4_L1_L2_random_real',(1,2)),('2026-11-05_real_decode_dec_g4_mc',(4,))]:
        root=Path(load(HERE.parent/folder/'latest.json')['run']);done=root/'completion.json'
        if load(done)['status']!='DONE':raise RuntimeError('g4 comparison baseline not DONE')
        bindings[str(done)]=sha(done);jp=root/'jobs.json';bindings[str(jp)]=sha(jp)
        for j in load(jp)['jobs']:
            if j['fixture_key'] not in wanted or j['L'] not in levels:continue
            ex=load(root/j['status_file'])
            if ex['status']!='DONE' or j['count']!=8:raise RuntimeError('missing compatible completed g4 chunk')
            key='{}|{}|{}'.format(j['fixture_key'],j['L'],j['start']);assert key not in out
            out[key]=dict(trial_file=str(root/j['trial_file']),sha256=ex['trial_file_sha256'],status_file=str(root/j['status_file']),status_sha256=sha(root/j['status_file']))
        path=root/'frozen_fault_seeds.jsonl.gz';bindings[str(path)]=sha(path)
        with gzip.open(path,'rt') as f:
            for line in f:
                r=json.loads(line)
                if r['fixture_key'] in wanted:
                    assert r['seeds']['data']==seeds(cfg,r['fixture_key'],r['trial_id'])['data']
                    assert r['seeds']['W']==r['seeds']['x']==0;checked+=1
    assert len(out)==7500 and checked==40000,(len(out),checked)
    return out,dict(status='PASS',archived_DATA_seed_rows_checked=checked,unique_fixture_rep_ids=20000,completed_baseline_chunks=len(out),bindings=bindings,
                    scope='same DATA seed and semantic channel; CHECK uses a different g8 namespace; full M0 vector parity is checked per produced trial')


def init_worker(build,pairs,cpus,baselines):
    global BUILD,PAIRS,CPUS,BASELINES
    BUILD,PAIRS,CPUS,BASELINES=build,pairs,cpus,baselines
    os.sched_setaffinity(0,{cpus[(mp.current_process()._identity[-1]-1)%len(cpus)]})


def run_job(job,root,cfg,fixture):
    root=Path(root);out=root/job['directory'];started=time.monotonic()
    receipt=dict(job_id=job['job_id'],fixture_key=fixture['key'],L=job['L'],started_at=now(),worker_pid=os.getpid(),affinity=sorted(os.sched_getaffinity(0)))
    try:
        b=module('_g8_worker_backend',HERE/'src/backend.py');v=module('_g8_worker_validator',HERE/'validate_campaign.py')
        ids=list(range(job['start'],job['start']+job['count']));ss=[seeds(cfg,fixture['key'],r) for r in ids]
        p=profile(cfg,job['L'],job.get('p'))
        native=dict(profile=p,fixture=fixture,trial_ids=ids,seeds=ss,input_kind='actual_decode',policies=['M0','M1','P0'],events_enabled=False,attribution_vectors=False,event_codec='state_delta_v1')
        result=b.run_chunk(native,out,BUILD);audited=[];paired=[];extra=Counter();paired_sums=Counter();paired_squares=Counter();old={}
        if p['p']:
            baseline=BASELINES['{}|{}|{}'.format(fixture['key'],job['L'],job['start'])]
            assert sha(baseline['trial_file'])==baseline['sha256'];assert sha(baseline['status_file'])==baseline['status_sha256']
            with gzip.open(baseline['trial_file'],'rt') as f:
                for line in f:
                    x=json.loads(line)
                    if x['trial_id'] in ids:old[x['trial_id']]=x
            assert set(old)==set(ids)
        with gzip.open(out/'trials.jsonl.gz','rt') as f:
            for index,line in enumerate(f):
                r=json.loads(line);assert index<len(ids);v.validate_saved_trial(r,PAIRS[fixture['key']],job['L'],ids[index],ss[index]);audited.append(r['trial_id'])
                if not p['p']:assert all(r['outputs'][policy]==r['gold'] for policy in ('M0','M1','P0'))
                if old:
                    o=old[r['trial_id']];assert r['gold']==o['gold'] and r['outputs']['M0']==o['outputs']['M0'],'g4/g8 full M0 parity'
                    assert r['seeds']['data']==o['seeds']['data'] and r['fault_stream_hashes']['M0']['data']==o['fault_stream_hashes']['M0']['data']
                    assert r['counters']['M0']['data_faults']==o['counters']['M0']['data_faults']
                    entry=dict(trial_id=r['trial_id'],data_seed=r['seeds']['data'],policies={})
                    for policy in ('M0','M1','P0'):
                        n=r['exact_quality'][policy];z=o['exact_quality'][policy];assert n['Q']==z['Q']
                        dr=math.sqrt(n['E']/n['Q'])-math.sqrt(z['E']/z['Q']);dn=n['E']/n['Q']-z['E']/z['Q']
                        for name,value in [('relative_L2',dr),('NMSE',dn)]:paired_sums[policy+'_'+name]+=value;paired_squares[policy+'_'+name]+=value*value
                        for cut in (1,2,3):
                            extra[policy+'_g4_pass_g8_fail_'+str(cut)]+=z['quality'+str(cut)] and not n['quality'+str(cut)]
                            extra[policy+'_g4_fail_g8_pass_'+str(cut)]+=not z['quality'+str(cut)] and n['quality'+str(cut)]
                        entry['policies'][policy]=dict(Q=str(n['Q']),g4_E=str(z['E']),g8_E=str(n['E']))
                    paired.append(entry)
                levels=r['attribution']['P0']['levels'];last=max(levels,key=lambda x:x['level'])['counts'];c=r['counters']['P0'];E=r['exact_quality']['P0']['E'];Q=r['exact_quality']['P0']['Q']
                root_unfit=last.get('decoder_CORRECTED',0)-last.get('full_tuple_commits',0);root_flag=bool(last.get('decoder_DUE',0) or root_unfit)
                extra['any_internal_DUE']+=c['decoder_DUE']>0;extra['any_root_DUE']+=last.get('decoder_DUE',0)>0
                extra['any_unmaterializable']+=c['feedback_unmaterializable']>0;extra['any_root_failure_flag']+=root_flag
                extra['wrong_output_without_root_failure_flag']+=bool(E) and not root_flag
                extra['any_wrong_candidate_including_inherited']+=c.get('miscorrected',0)>0
                group='root_flag' if root_flag else 'no_root_flag';extra[group+'_count']+=1
                extra[group+'_relative_L2_sum']+=math.sqrt(E/Q);extra[group+'_NMSE_sum']+=E/Q
        assert audited==ids
        with gzip.open(out/'paired_g4_metrics.jsonl.gz','wt',compresslevel=3) as f:
            for r in paired:f.write(json.dumps(r,separators=(',',':'))+'\n')
        audit=dict(status='PASS',trial_ids=audited,trial_file_sha256=sha(out/'trials.jsonl.gz'),random_input_bindings={},
                   full_g4_M0_vector_parity_trials=len(paired),paired_g4_metrics_sha256=sha(out/'paired_g4_metrics.jsonl.gz'),extra_counts=dict(extra),
                   paired_delta_sums=dict(paired_sums),paired_delta_squares=dict(paired_squares),
                   scope='all final vectors and E/Q; independent graph/cost/feedback/energy audit; same-ID g4 M0 vectors; no unsaved full-node replay')
        atomic(out/'saved_vector_audit.json',audit)
        receipt.update(status='DONE',returncode=0,complete_trials=len(audited),native_seconds=result['elapsed_seconds'],native_result_sha256=sha(out/'result.json'),audit_sha256=sha(out/'saved_vector_audit.json'),trial_file_sha256=audit['trial_file_sha256'])
    except BaseException as e:
        out.mkdir(parents=True,exist_ok=True);(out/'driver_failure.txt').write_text(traceback.format_exc());receipt.update(status='FAILED',returncode=1,complete_trials=0,error=repr(e))
    receipt.update(finished_at=now(),elapsed_seconds=time.monotonic()-started,output_bytes=sum(p.stat().st_size for p in out.iterdir() if p.is_file()));atomic(root/job['status_file'],receipt);return receipt


def make_job(key,L,start=0,count=8,p=None,benchmark=False):
    name='{}_L{}_r{:06d}'.format(key,L,start)+('_p0' if p==0 else '')
    directory=('benchmark/' if benchmark else 'jobs/')+name
    j=dict(job_id=name,fixture_key=key,L=L,start=start,count=count,directory=directory,trial_file=directory+'/trials.jsonl.gz',status_file=directory+'/execution.json',config_file=directory+'/config.json')
    if p is not None:j['p']=p
    return j


def execute(a):
    from src import backend
    import validate_campaign as validator
    import report as reporter
    cfg=load(HERE/'config.json');workers,cpus,reserve,preserved=resources(a.workers)
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/campaign.lock').open('a+') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('another g8 campaign owns this build')
        root=HERE/'runs'/('campaign_'+datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S_%f%z'));root.mkdir(parents=True)
        atomic(HERE/'latest.json',dict(run=str(root),created_at=now()))
        manifest=dict(status='PREPARING',run=str(root),started_at=now(),pid=os.getpid(),pid_start_tick=Path('/proc/self/stat').read_text().split()[21],
                      workers=workers,worker_cpus=cpus,reserved_cpu=reserve,preserved_gem5=preserved,wall_seconds_cap=None,RAM_bytes_cap=None,
                      resource_limits={k:resource.getrlimit(v) for k,v in [('AS',resource.RLIMIT_AS),('CPU',resource.RLIMIT_CPU)]},
                      expected_trials=60000,completed_trials=0,expected_jobs=7500,git_actions=False,automatic_resume=False)
        atomic(root/'manifest.json',manifest);print('RUN_ROOT '+str(root),flush=True);os.sched_setaffinity(0,set(cpus))
        try:
            build=backend.prepare();atomic(root/'build_receipt.json',build)
            request_hash=sha(HERE/'config.json');matrix=tuple(tuple(r) for r in cfg['K']);assert matrix==tuple(map(tuple,backend.code_definition().coefficients(8,2)))
            ref=validator.reference();H=ref.parity_matrix(8,2)
            from itertools import combinations
            assert all(ref.rational_rank([[row[j] for j in support] for row in H])==4 for support in combinations(range(12),4))
            assert validator.role_bits(8)==(8,)*8+(13,)*4
            # Reuse only successful gates bound to identical validator, input and build.
            qpath=HERE/'build/gates/qualification/qualification.json'
            qual=load(qpath) if qpath.exists() else {}
            if qual.get('status')!='PASS' or qual.get('binary_sha256')!=build['binary_sha256'] or qual.get('code_table_sha256')!=build['solver_sha256'] or qual.get('validator_source_sha256')!=sha(HERE/'validate_campaign.py'):
                qual=validator.qualify_backend(build['binary'],build['code_table'],root/'validation/qualification')
            atomic(root/'validation/qualification.json',qual)
            fpath=HERE/'build/gates/inputs/fixture_validation.json';fg=load(fpath) if fpath.exists() else {}
            if fg.get('status')!='PASS' or str(a.inputs.resolve()) not in fg.get('input_hashes',{}) or any(sha(p)!=h for p,h in fg.get('input_hashes',{}).items()) or fg.get('g8_binary_sha256')!=build['binary_sha256'] or fg.get('validator_source_sha256')!=sha(HERE/'validate_campaign.py'):
                fg=validator.validate_fixture_bundle(a.inputs,build['binary'],build['code_table'],root/'validation/inputs')
            fg['g8_binary_sha256']=build['binary_sha256'];fg['validator_source_sha256']=sha(HERE/'validate_campaign.py');atomic(root/'validation/fixture_validation.json',fg)
            reporter_control=validator.qualify_reporter(build['binary'],build['code_table'],root/'validation/report_controls')
            import qualify_extra
            qualify_extra.qualify(root/'validation/extra_report_controls')
            inputs=load(a.inputs);fixtures=inputs['fixtures'];assert len(fixtures)==10 and [f['key'] for f in fixtures]==[f['fixture_key'] for f in cfg['fixtures']]
            planned=(HERE/cfg['fixture_manifest_path']).resolve();content=planned.read_bytes()
            assert hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()==cfg['fixture_manifest_git_blob_sha']
            assert inputs['manifest_identity_sha256']==load(planned)['manifest_identity_sha256']==cfg['fixture_manifest_identity_sha256']
            for f,want in zip(fixtures,cfg['fixtures']):
                assert f['sha256']==want['sha256'] and f['sample_index']==want['sample_index'] and f['sample_id']==want['sample_id']
                f.update(input_kind='actual_decode',input_family='actual_decode_fixed')
            index,pairing=baseline_index(cfg,fixtures);atomic(root/'baseline_index.json',index);atomic(root/'validation/DATA_seed_pairing.json',pairing)
            pairs={p['pair_id']:p for p in fg['pairs']};mapping={f['key']:f for f in fixtures}
            snapshot=dict(cfg,input_pairs=10,real_input_pairs=10,trials_per_fixture_L=2000,chunk_size=8,resources=dict(workers=workers,worker_cpus=cpus,reserved_cpu=reserve,minimum_free_disk_bytes=20*1024**3,maximum_run_output_bytes=64*1024**3,wall_seconds_cap=None,RAM_bytes_cap=None))
            atomic(root/'config_snapshot.json',snapshot);atomic(root/'input_manifest.json',inputs)
            frozen=sources(build);frozen[str(planned.relative_to(REPO))]=sha(planned);atomic(root/'source_hashes.json',frozen)
            for L in cfg['L']:
                descriptor=backend.graph_descriptor(profile(cfg,L),build);assert descriptor['checkpoint_nodes_per_group']*512==cfg['logical_checkpoints_per_GEMV'][str(L)]
                atomic(root/('geometry/L%d.json'%L),descriptor)
            manifest.update(status='BENCHMARK',stages=dict(qualification='PASS',benchmark='RUNNING'));atomic(root/'manifest.json',manifest)
            bench=[make_job(f['key'],L,count=1,p=p,benchmark=True) for f in fixtures for L in cfg['L'] for p in (0.,cfg['p_logical_maj3_result_bit'])]
            with ProcessPoolExecutor(max_workers=min(workers,len(bench)),mp_context=mp.get_context('spawn'),initializer=init_worker,initargs=(build,pairs,cpus,index)) as pool:
                answers=list(pool.map(_benchmark_wrapper,((j,str(root),cfg,mapping[j['fixture_key']]) for j in bench)))
            atomic(root/'validation/ACTUAL_BENCHMARK.json',dict(results=answers,status='PASS' if all(r['status']=='DONE' for r in answers) else 'FAILED',scope='30 p0 and 30 faulted actual cases, not counted in main samples'))
            if any(r['status']!='DONE' for r in answers):raise RuntimeError('actual p0/faulted/M0 parity gate failed')
            check_sources(frozen);backend.verify_build(build)
            manifest['stages']['benchmark']='PASS'
            if a.mode=='validate':manifest.update(status='VALIDATION_PASS',finished_at=now());atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest);return 0
            jobs=[make_job(f['key'],L,start) for start in range(0,2000,8) for f in fixtures for L in cfg['L']]
            atomic(root/'jobs.json',dict(jobs=jobs,expected_jobs=7500,expected_trials=60000))
            with gzip.open(root/'frozen_fault_seeds.jsonl.gz','wt') as stream:
                for f in fixtures:
                    for rep in range(2000):stream.write(json.dumps(dict(fixture_key=f['key'],trial_id=rep,seeds=seeds(cfg,f['key'],rep)),sort_keys=True)+'\n')
            manifest.update(status='RUNNING',completed_jobs=0,stages=dict(manifest['stages'],monte_carlo='RUNNING'));atomic(root/'manifest.json',manifest)
            queue=iter(jobs);completed=written=0;failures=[];last_report=time.monotonic()
            with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn'),initializer=init_worker,initargs=(build,pairs,cpus,index)) as pool:
                pending={}
                def submit():
                    j=next(queue,None)
                    if j is None:return
                    if shutil.disk_usage(root).free<20*1024**3:raise RuntimeError('20GiB free-disk reserve')
                    pending[pool.submit(run_job,j,str(root),cfg,mapping[j['fixture_key']])]=j
                for _ in range(workers):submit()
                atomic(root/'main_started.json',dict(status='RUNNING',created_at=now(),workers=workers,submitted_initial_jobs=len(pending),expected_trials=60000,expected_jobs=7500,main_input_populations=['actual_decode_fixed']))
                print('MAIN_DISPATCHED '+str(root),flush=True)
                while pending:
                    done,_=wait(pending,return_when=FIRST_COMPLETED)
                    for future in done:
                        j=pending.pop(future)
                        try:r=future.result()
                        except BaseException as e:r=dict(status='FAILED',error=repr(e),job_id=j['job_id'])
                        if r['status']=='DONE':completed+=1;written+=r['output_bytes']
                        else:failures.append(r)
                        if not failures:
                            if written>=64*1024**3:failures.append(dict(error='64GiB output guard'))
                            else:
                                try:submit()
                                except BaseException as e:failures.append(dict(error=repr(e),stage='dispatch'))
                    manifest.update(completed_jobs=completed,completed_trials=completed*8,updated_at=now(),completed_output_bytes=written,failures=failures);atomic(root/'manifest.json',manifest)
                    if time.monotonic()-last_report>300:
                        atomic(root/'latest_report_receipt.json',reporter.report_run(root,final=False));last_report=time.monotonic()
            if failures:raise RuntimeError('new dispatch stopped; evidence preserved: '+repr(failures[:2]))
            assert completed==7500;check_sources(frozen);backend.verify_build(build)
            for path,h in fg['input_hashes'].items():assert sha(path)==h,'input changed '+path
            receipt=reporter.report_run(root,final=True);atomic(root/'final_report_receipt.json',receipt)
            if receipt['status']!='DONE' or receipt['errors']:raise RuntimeError('final report/audit failed')
            import extra_reports
            extra_reports.generate(root)
            manifest.update(status='DONE',finished_at=now(),stages=dict(manifest['stages'],monte_carlo='PASS',report='PASS'),report=receipt['report'],summary=receipt['summary'])
            atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest);(root/'DONE').write_text(now()+'\n');print('CAMPAIGN_DONE '+str(root),flush=True);return 0
        except BaseException as e:
            manifest.update(status='FAILED_WITH_PRESERVED_RESULTS',finished_at=now(),error=repr(e));(root/'failure.txt').write_text(traceback.format_exc());atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest);(root/'FAILED').write_text(str(e)+'\n');print('CAMPAIGN_FAILED '+repr(e),flush=True);return 1


def _benchmark_wrapper(task):return run_job(*task)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['full','validate','status','report'],nargs='?',default='full');p.add_argument('--workers',type=int);p.add_argument('--inputs',type=Path,default=INPUTS);p.add_argument('--run',type=Path);a=p.parse_args()
    if a.mode=='status':
        root=a.run or Path(load(HERE/'latest.json')['run']);print(json.dumps(load(root/'manifest.json'),indent=2));return 0
    if a.mode=='report':
        import report
        root=a.run or Path(load(HERE/'latest.json')['run']);print(json.dumps(report.report_run(root,final=(root/'DONE').exists()),indent=2));return 0
    return execute(a)


if __name__=='__main__':raise SystemExit(main())
