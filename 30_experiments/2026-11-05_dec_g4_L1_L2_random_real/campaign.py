#!/usr/bin/env python3
"""Authorized L1/L2 continuation: ten fixed real inputs and fresh-random controls."""
import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import argparse
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from datetime import datetime,timezone
import fcntl,gzip,hashlib,importlib.util,json,multiprocessing as mp
from pathlib import Path
import shutil,signal,sys,time,traceback
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
INPUT_MANIFEST=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-05_real_decode_dec_g4_mc/inputs/fixtures_f699623443720d28.json')
BUILD=None;PAIR_GATES=None;CPUS=None;RANDOM_HASHER=None


def now():return datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;spec.loader.exec_module(module);return module
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024**2),b''):h.update(chunk)
    return h.hexdigest()
def atomic(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.writing')
    with tmp.open('w') as f:json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    tmp.replace(path)
def fault_seed(namespace,key,rep,role):
    text='%s|%s|%d|%s'%(namespace,key,rep,role)
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],'little')
def trial_seeds(cfg,key,rep):
    random=key=='random_fullrange'
    namespace=cfg['random_seed_namespace'] if random else cfg['real_fault_seed_namespace']
    return dict(W=fault_seed(namespace,key,rep,'W') if random else 0,
                x=fault_seed(namespace,key,rep,'x') if random else 0,
                data=fault_seed(namespace,key,rep,'DATA'),check=fault_seed(namespace,key,rep,'CHECK'))
def physics_profile(cfg,L,p=None):
    return dict(M=4096,N=4096,g=4,t=2,L=L,p=cfg['p'] if p is None else p,
                architecture=cfg['architecture'],schedule=cfg['schedule'],input_family=cfg['input_family'],
                graph_version=cfg['graph_version'],scalar=False,trace=False)
def source_files():
    return {str(p.relative_to(REPO)):digest(p) for p in sorted(HERE.rglob('*')) if p.is_file()
            and not any(part in ('build','runs','launches','__pycache__') for part in p.relative_to(HERE).parts)
            and p.name!='latest.json' and p.suffix in ('.py','.cpp','.hpp','.inc','.json','.sh')}
def check_source(bindings):
    changed=[name for name,sha in bindings.items() if digest(REPO/name)!=sha]
    if changed:raise RuntimeError('Frozen execution source changed: '+str(changed))
def workers_and_cpus(requested):
    available=sorted(os.sched_getaffinity(0));reserve=62 if 62 in available and len(available)>1 else available[-1]
    usable=[cpu for cpu in available if cpu!=reserve] or available
    value=None
    p=HERE.parent/'core_config.txt'
    if p.exists():
        words=[line.split('#',1)[0].strip() for line in p.read_text().splitlines()]
        words=[line for line in words if line]
        if words:
            if len(words)!=1 or not words[0].isdigit() or int(words[0])<1:raise ValueError('core_config.txt must contain one positive integer')
            value=int(words[0])
    count=min(requested or value or len(usable),value or 63,63,len(usable))
    return count,usable,reserve


def init_worker(build,pair_gates,cpus):
    global BUILD,PAIR_GATES,CPUS,RANDOM_HASHER
    BUILD=build;PAIR_GATES=pair_gates;CPUS=cpus
    random_inputs=load_module('_small_L_random_inputs',HERE/'random_inputs.py')
    RANDOM_HASHER=random_inputs.load_hasher(build['random_reference'])
    index=(mp.current_process()._identity[-1]-1)%len(cpus)
    os.sched_setaffinity(0,{cpus[index]})


def run_job(job,run_root,cfg,fixture):
    started=time.monotonic();root=Path(run_root);out=root/job['directory']
    result_record={'job_id':job['job_id'],'fixture_key':fixture['key'],'L':job['L'],'started_at':now(),
                   'worker_pid':os.getpid(),'affinity':sorted(os.sched_getaffinity(0))}
    try:
        backend=load_module('_fixed_decode_worker_backend',HERE/'src/backend.py')
        validator=load_module('_fixed_decode_worker_validator',HERE/'validate_campaign.py')
        ids=list(range(job['start'],job['start']+job['count']))
        seeds=[trial_seeds(cfg,fixture['key'],rep) for rep in ids]
        profile=physics_profile(cfg,job['L'])
        random=fixture.get('input_kind')=='random'
        if random:profile['input_family']='synthetic_fullrange'
        native_cfg=dict(profile=profile,fixture=fixture,trial_ids=ids,seeds=seeds,input_kind='random' if random else 'actual_decode',
                        policies=['M0','M1','P0'],events_enabled=False,attribution_vectors=False,event_codec='state_delta_v1')
        result=backend.run_chunk(native_cfg,out,BUILD)
        audited=[];bindings={}
        random_inputs=load_module('_small_L_worker_random_inputs',HERE/'random_inputs.py') if random else None
        with gzip.open(out/'trials.jsonl.gz','rt') as stream:
            for index,line in enumerate(stream):
                row=json.loads(line)
                if index>=len(ids):raise RuntimeError('Extra native trial')
                pair=PAIR_GATES.get(fixture['key'])
                if random:
                    pair,path,sha=random_inputs.binding(root,BUILD['random_reference'],validator,ids[index],seeds[index],RANDOM_HASHER)
                    bindings[str(Path(path).relative_to(root))]=sha
                validator.validate_saved_trial(row,pair,job['L'],ids[index],seeds[index])
                audited.append(row['trial_id'])
        if audited!=ids:raise RuntimeError('Incomplete saved-vector audit')
        audit={'status':'PASS','trial_ids':audited,'trial_file_sha256':digest(out/'trials.jsonl.gz'),
               'random_input_bindings':bindings,
               'all_final_integer_output_coordinates':len(audited)*4096*3,
               'scope':'full final vectors/gold, exact E/Q and summary/graph/source/seed/counter/energy consistency; unsaved node states not reconstructed'}
        atomic(out/'saved_vector_audit.json',audit)
        result_record.update(status='DONE',returncode=0,complete_trials=len(audited),
            native_result_sha256=digest(out/'result.json'),audit_sha256=digest(out/'saved_vector_audit.json'),
            trial_file_sha256=audit['trial_file_sha256'],native_seconds=result['elapsed_seconds'])
    except BaseException as error:
        out.mkdir(parents=True,exist_ok=True);(out/'driver_failure.txt').write_text(traceback.format_exc())
        result_record.update(status='FAILED',returncode=1,complete_trials=0,error=type(error).__name__+': '+str(error))
    result_record.update(finished_at=now(),elapsed_seconds=time.monotonic()-started,
                         output_bytes=sum(p.stat().st_size for p in out.iterdir() if p.is_file()))
    atomic(root/job['status_file'],result_record)
    return result_record


def benchmark(root,cfg,fixture,build,pair_gates,cpus):
    bench_cfg=dict(cfg,real_fault_seed_namespace='small_L_real_qualification_20261105_v1',
                   random_seed_namespace='small_L_random_qualification_20261105_v1')
    jobs=[]
    # Healthy geometry controls and distinct-namespace faulted benchmark rows
    # are never added to the official fixed2000 sampling population.
    # run_chunk owns a signal handler, so use real processes rather than threads.
    def make(kind,L,p):
        name='%s_L%d'%(kind,L);directory='benchmark/'+name
        return dict(job_id=name,fixture_key=fixture['key'],L=L,start=0,count=1,
                    directory=directory,status_file=directory+'/execution.json',p_override=p)
    jobs=[make(kind,L,p) for kind,p in [('healthy',0.0),('faulted',cfg['p'])] for L in cfg['L']]
    # A separate worker accepts p_override only for explicit pre-main controls.
    with ProcessPoolExecutor(max_workers=min(len(jobs),cfg['resources']['workers'],len(cpus)),mp_context=mp.get_context('spawn'),
            initializer=init_worker,initargs=(build,pair_gates,cpus)) as pool:
        futures=[pool.submit(run_benchmark_job,job,str(root),bench_cfg,fixture) for job in jobs]
        results=[f.result() for f in futures]
    if any(r['status']!='DONE' for r in results):raise RuntimeError('Full-4K benchmark/healthy control failed')
    receipt={'status':'PASS','research_sampling_included':False,'results':results}
    atomic(root/'benchmark_receipt.json',receipt);return receipt


def run_benchmark_job(job,run_root,cfg,fixture):
    # This wrapper uses the same audited job code, while isolating its explicit
    # p=0 functional controls from main p=1.7e-6 trials.
    copy=dict(cfg,p=job['p_override'])
    result=run_job(job,run_root,copy,fixture)
    if result['status']=='DONE' and job['p_override']==0:
        out=Path(run_root)/job['directory']
        with gzip.open(out/'trials.jsonl.gz','rt') as stream:row=json.loads(next(stream))
        if any(value!=row['gold'] for value in row['outputs'].values()):
            result.update(status='FAILED',returncode=1,error='Healthy full4K output differs')
            atomic(Path(run_root)/job['status_file'],result)
    return result


def execute(args):
    config=json.loads((HERE/'config.json').read_text())
    workers,cpus,reserved=workers_and_cpus(args.workers);os.sched_setaffinity(0,set(cpus))
    run_id='campaign_'+datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S_%f%z')
    root=HERE/'runs'/run_id;root.mkdir(parents=True,exist_ok=False)
    atomic(HERE/'latest.json',{'run':str(root),'created_at':now()})
    manifest={'status':'PREPARING','run':str(root),'started_at':now(),'pid':os.getpid(),
              'pid_start_tick':Path('/proc/self/stat').read_text().split()[21],
              'workers':workers,'worker_cpus':cpus,'reserved_cpu':reserved,
              'wall_seconds_cap':None,'RAM_bytes_cap':None,'git_actions':False,'stages':{},
              'completed_trials':0,'expected_trials':config['input_pairs']*len(config['L'])*config['trials_per_fixture_L']}
    atomic(root/'manifest.json',manifest);print('RUN_ROOT '+str(root),flush=True)
    with (HERE/'build/campaign.lock').open('a+') as lock:
        if not getattr(args,'lock_held',False):
            try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:raise RuntimeError('Another authorized real-input campaign owns this build')
        try:
            backend=load_module('_fixed_decode_controller_backend',HERE/'src/backend.py')
            validator=load_module('_fixed_decode_controller_validator',HERE/'validate_campaign.py')
            reporter=load_module('_fixed_decode_controller_reporter',HERE/'report.py')
            build=backend.prepare()
            random_inputs=load_module('_small_L_controller_random_inputs',HERE/'random_inputs.py')
            build['random_reference']=random_inputs.prepare(root/'validation/random_reference',validator)
            atomic(root/'build_receipt.json',build)
            cfg=dict(config,resources=dict(config['resources'],workers=workers,worker_cpus=cpus,reserved_cpu=reserved))
            atomic(root/'config_snapshot.json',cfg)
            input_path=args.inputs.resolve()
            input_manifest=json.loads(input_path.read_text())
            if len(input_manifest['fixtures'])!=config['real_input_pairs']:raise RuntimeError('Requested ten fixed inputs missing')
            manifest['stages']['qualification']='RUNNING';atomic(root/'manifest.json',manifest)
            qualification=validator.qualify_backend(build['binary'],build['code_table'],root/'validation/qualification')
            fixture_gate=validator.validate_fixture_bundle(input_path,build['binary'],build['code_table'],root/'validation/inputs')
            if qualification['status']!='PASS' or fixture_gate['status']!='PASS':raise RuntimeError('Independent admission gate failed')
            pair_gates={p['pair_id']:p for p in fixture_gate['pairs']}
            for fixture in input_manifest['fixtures']:
                fixture['input_kind']='actual_decode';fixture['input_family']='actual_decode_fixed'
            input_manifest['fixtures'].append(dict(key='random_fullrange',fixture_id='random_fullrange',
                fixture_key='random_fullrange',module='synthetic_fullrange',sample_index='FRESH_EACH_TRIAL',
                input_kind='random',input_family='random_fresh_Wx_each_trial',M=4096,N=4096))
            input_manifest['schema']='small_L_random_and_fixed_real_v1'
            input_manifest['source_prepared_manifest']=str(input_path)
            input_manifest['source_prepared_manifest_sha256']=digest(input_path)
            atomic(root/'input_manifest.json',input_manifest)
            random_qualification=load_module('_small_L_random_qualification',HERE/'qualify_random.py')
            random_qualification.qualify(build,root/'validation/random_controls',validator)
            validator.qualify_reporter(build['binary'],build['code_table'],root/'validation/report_controls')
            predecessor=Path(cfg['predecessor_run'])
            closed=json.loads((predecessor/'completion.json').read_text())
            if closed.get('status')!='DONE' or closed.get('completed_trials')!=60000:
                raise RuntimeError('The predecessor real-input experiment is not fully completed')
            previous_seeds=0
            with gzip.open(predecessor/'frozen_fault_seeds.jsonl.gz','rt') as stream:
                for line in stream:
                    row=json.loads(line)
                    if row['seeds']!=trial_seeds(cfg,row['fixture_key'],row['trial_id']):
                        raise RuntimeError('Real-input seeds differ from the requested paired continuation')
                    previous_seeds+=1
            if previous_seeds!=20000:raise RuntimeError('Incomplete predecessor fixed-pair seed coverage')
            atomic(root/'validation/paired_predecessor.json',dict(status='PASS',fixed_pair_rep_seed_rows=previous_seeds,
                predecessor_completion_sha256=digest(predecessor/'completion.json'),
                predecessor_seeds_sha256=digest(predecessor/'frozen_fault_seeds.jsonl.gz'),
                source_prepared_manifest_sha256=digest(input_path),
                scope='identical actual W/x manifest and DATA/CHECK seeds; no independence across L claimed'))
            manifest['stages']['qualification']='PASS'
            bindings=source_files();bindings.update(build['source_hashes'])
            atomic(root/'source_hashes.json',bindings)
            atomic(root/'provenance.json',{'input_manifest_sha256':digest(input_path),'build_source_signature':build['source_signature'],
                'binary_sha256':build['binary_sha256'],'solver_sha256':build['solver_sha256'],
                'qualification_sha256':digest(root/'validation/qualification/qualification.json'),
                'fixture_gate_sha256':digest(root/'validation/inputs/fixture_validation.json'),
                'source_hashes_sha256':digest(root/'source_hashes.json'),'git_actions':False})
            for L in cfg['L']:
                atomic(root/('geometry/L%d.json'%L),backend.graph_descriptor(physics_profile(cfg,L),build))
            manifest['stages']['benchmark']='RUNNING';atomic(root/'manifest.json',manifest)
            bench=benchmark(root,cfg,input_manifest['fixtures'][0],build,pair_gates,cpus)
            random_bench_root=root/'random_benchmark';random_bench_root.mkdir()
            random_bench=benchmark(random_bench_root,cfg,input_manifest['fixtures'][-1],build,pair_gates,cpus)
            manifest['stages']['benchmark']='PASS'
            rates=[v['native_seconds'] for b in (bench,random_bench) for v in b['results'] if 'faulted' in v['job_id']]
            manifest['benchmark_mean_native_seconds']=sum(rates)/len(rates)
            manifest['informational_estimated_main_seconds']=manifest['expected_trials']*manifest['benchmark_mean_native_seconds']/workers
            check_source(bindings);backend.verify_build(build)
            if args.mode=='validate':
                manifest.update(status='VALIDATION_PASS',finished_at=now());atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest);return 0
            jobs=[];fixtures={f['key']:f for f in input_manifest['fixtures']}
            # Interleave L and input pairs at each repetition chunk; no outcome
            # based candidate selection or truncation/admission by elapsed time.
            for start in range(0,cfg['trials_per_fixture_L'],cfg['chunk_size']):
                for f in input_manifest['fixtures']:
                    for L in cfg['L']:
                        name='%s_L%d_r%06d'%(f['key'],L,start);directory='jobs/'+name
                        jobs.append({'job_id':name,'fixture_key':f['key'],'L':L,'start':start,
                            'count':min(cfg['chunk_size'],cfg['trials_per_fixture_L']-start),
                            'directory':directory,'trial_file':directory+'/trials.jsonl.gz',
                            'status_file':directory+'/execution.json','config_file':directory+'/config.json'})
            atomic(root/'jobs.json',{'jobs':jobs,'expected_jobs':len(jobs),'expected_trials':manifest['expected_trials']})
            with gzip.open(root/'frozen_fault_seeds.jsonl.gz','wt') as stream:
                for f in input_manifest['fixtures']:
                    for rep in range(cfg['trials_per_fixture_L']):stream.write(json.dumps({'fixture_key':f['key'],'trial_id':rep,'seeds':trial_seeds(cfg,f['key'],rep)},sort_keys=True)+'\n')
            manifest.update(status='RUNNING',completed_jobs=0,expected_jobs=len(jobs),stages=dict(manifest['stages'],monte_carlo='RUNNING'))
            atomic(root/'manifest.json',manifest);print('MAIN_STARTED '+str(len(jobs))+' jobs',flush=True)
            stopped=[];done_trials=done_jobs=written=0;last_report=time.monotonic();queue=iter(jobs)
            with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('spawn'),
                    initializer=init_worker,initargs=(build,pair_gates,cpus)) as pool:
                pending={}
                def submit_one():
                    job=next(queue,None)
                    if job is None:return False
                    if shutil.disk_usage(root).free<cfg['resources']['minimum_free_disk_bytes']:raise RuntimeError('Free disk safety reserve reached')
                    future=pool.submit(run_job,job,str(root),cfg,fixtures[job['fixture_key']]);pending[future]=job;return True
                for _ in range(workers):
                    if not submit_one():break
                atomic(root/'main_started.json',dict(status='RUNNING',created_at=now(),
                    submitted_initial_jobs=len(pending),workers=workers,expected_trials=manifest['expected_trials'],
                    expected_jobs=len(jobs),main_input_populations=['actual_decode_fixed','random_fresh_Wx_each_trial']))
                print('MAIN_DISPATCHED '+str(root),flush=True)
                while pending:
                    complete,_=wait(pending,timeout=30,return_when=FIRST_COMPLETED)
                    for future in complete:
                        job=pending.pop(future)
                        try:result=future.result()
                        except BaseException as error:result={'status':'FAILED','job_id':job['job_id'],'error':repr(error)}
                        if result['status']=='DONE':
                            done_trials+=result['complete_trials'];done_jobs+=1;written+=result['output_bytes']
                        else:stopped.append(result)
                        if not stopped and written<cfg['resources']['maximum_run_output_bytes']:
                            try:submit_one()
                            except BaseException as error:stopped.append({'error':repr(error),'stage':'dispatch'})
                        elif not stopped:stopped.append({'error':'Output safety limit reached','stage':'dispatch'})
                    manifest.update(completed_trials=done_trials,completed_jobs=done_jobs,completed_output_bytes=written,updated_at=now(),failures=stopped)
                    atomic(root/'manifest.json',manifest)
                    if time.monotonic()-last_report>=cfg['resources']['report_interval_seconds']:
                        receipt=reporter.report_run(root,final=False);last_report=time.monotonic()
                        atomic(root/'latest_report_receipt.json',receipt)
                if stopped:raise RuntimeError('Stopped new dispatch after failure; all already running chunks preserved: '+str(stopped[:3]))
            check_source(bindings);backend.verify_build(build)
            if done_trials!=manifest['expected_trials']:raise RuntimeError('Incomplete predetermined trial coverage')
            receipt=reporter.report_run(root,final=True);atomic(root/'final_report_receipt.json',receipt)
            if receipt['status']!='DONE' or receipt['errors']:raise RuntimeError('Final report/audit did not qualify DONE')
            manifest.update(status='DONE',finished_at=now(),stages=dict(manifest['stages'],monte_carlo='PASS',report='PASS'),
                            report=receipt['report'],summary=receipt['summary'])
            atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest);(root/'DONE').write_text(now()+'\n')
            print('CAMPAIGN_DONE '+str(root),flush=True);return 0
        except BaseException as error:
            manifest.update(status='FAILED_WITH_PRESERVED_RESULTS',finished_at=now(),error=type(error).__name__+': '+str(error))
            (root/'failure.txt').write_text(traceback.format_exc());atomic(root/'manifest.json',manifest);atomic(root/'completion.json',manifest)
            (root/'FAILED').write_text(str(error)+'\n');print('CAMPAIGN_FAILED '+str(error),flush=True);return 1


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('mode',choices=['full','validate','status','report','plan'],nargs='?',default='full')
    parser.add_argument('--workers',type=int);parser.add_argument('--inputs',type=Path,default=INPUT_MANIFEST);parser.add_argument('--run',type=Path)
    args=parser.parse_args()
    if args.workers is not None and args.workers<1:parser.error('workers must be positive')
    if args.mode=='plan':
        print((HERE/'config.json').read_text());return 0
    if args.mode in ('status','report'):
        if args.run is None and not (HERE/'latest.json').exists():
            print('NO_RUN_STARTED');return 0
        root=args.run or Path(json.loads((HERE/'latest.json').read_text())['run'])
        if args.mode=='report':
            reporter=load_module('_fixed_decode_manual_reporter',HERE/'report.py');print(json.dumps(reporter.report_run(root,final=False),indent=2))
        else:print((root/'manifest.json').read_text())
        return 0
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/campaign.lock').open('a+') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('Existing real-input campaign owns the frozen build; no new run created',file=sys.stderr);return 2
        args.lock_held=True
        return execute(args)


if __name__=='__main__':raise SystemExit(main())
