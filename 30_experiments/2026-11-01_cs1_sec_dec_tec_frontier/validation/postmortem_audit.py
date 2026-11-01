"""One raw-only audit after original TIME_CAP, under original launch deadline.

Every numeric, CI, envelope and deep-state function is the frozen auditor's
unchanged implementation. Only scheduling changes: the SAME3predeclared deep
fixtures start first; parent1CPU repeats vector/CI gates and the same3children
then scan envelopes. No producer operation or fresh fault sample is invoked.
"""
from pathlib import Path
import concurrent.futures as futures
import datetime
import hashlib
import json
import multiprocessing
import os
import resource
import signal
import sys
import threading
import time

from . import audit as original

RAM_CAP=4*1024**3


def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as out:json.dump(obj,out,indent=2,allow_nan=False);out.write('\n')


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def ledger(root):
    return {str(p.relative_to(root)):dict(bytes=p.stat().st_size,sha256=digest(p))
        for stage in ('benchmark','pilot','refinement_benchmark','refinement','confirmation')
        for p in sorted((root/stage/'jobs').rglob('*')) if p.is_file()}


def canonical_sha(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def run(root,absolute_deadline):
    root=Path(root).resolve();started=time.monotonic();out=root/'audit/postmortem_overlap_v1';out.mkdir(exist_ok=False)
    manifest=original.load(root/'manifest.json');build=original.load(root/'build_receipt.json')
    final_deadline=min(float(absolute_deadline),float(manifest['original_deadline_unix'])-180)
    if time.time()>=final_deadline:raise TimeoutError('no remaining original time')
    frozen=original.load(root/'source_hashes.json');repo=Path(__file__).resolve().parents[3]
    observed={p:digest(repo/p) for p in frozen};assert observed==frozen,'original sampling source changed before wrapper'
    auditor_key=str(Path(original.__file__).resolve().relative_to(repo));assert observed[auditor_key]==digest(original.__file__)
    negative=root/'audit/postrun/negative_result.json';selected_path=root/'audit/postrun/fixed_deep_selection.json';failure=root/'audit_failure.txt'
    first=original.load(negative);assert first['status']=='RESOURCE_OR_TIME_CAP' and 'TimeoutError' in first['error']
    assert 'pool.map(_deep_sample,selected)' in failure.read_text(),'original failure is not fixed deep phase'
    bindings={str(p.relative_to(root)):digest(p) for p in (negative,selected_path,failure,root/'audit/predeclared_deep_samples.json',root/'manifest.json',root/'frontier.csv',root/'confidence.json',root/'costs.csv')}
    chosen=original.load(selected_path);declaration=original.load(root/'audit/predeclared_deep_samples.json');assert chosen['declaration']==declaration
    assert {r['t'] for r in chosen['samples']}=={1,2,3} and all(r['trial_id']==0 and r['p']==1.7e-6 for r in chosen['samples'])
    affinity=sorted(os.sched_getaffinity(0))[:4];assert len(affinity)==4,'four bounded CPU slots required'
    os.sched_setaffinity(0,{affinity[0]});resource.setrlimit(resource.RLIMIT_AS,(RAM_CAP,RAM_CAP))
    tasks=[]
    for i,item in enumerate(chosen['samples']):
        folder=root/item['source_chunk'];cfg=original.load(folder/'config.json');result=original.load(folder/'result.json')
        row=next(v for v in original.records(folder/result['trial_file']) if v['trial_id']==item['trial_id'])
        assert (cfg['profile']['t'],cfg['profile']['p'])==(item['t'],item['p'])
        tasks.append(dict(root=str(root),key=(item['t'],item['p']),sample=(str(folder),cfg,result,row),build=build,cpu=affinity[i+1]))
    write(out/'declaration.json',dict(scope=__doc__,original_frozen_auditor_sha256=digest(original.__file__),new_wrapper_sha256=digest(__file__),original_deadline_unix=manifest['original_deadline_unix'],wrapper_deadline_unix=final_deadline,CPU_slots=affinity,aggregate_RAM_cap_bytes=RAM_CAP,new_MC_samples=0,original_bindings=bindings,original_source_proof=dict(status='PASS',files=len(frozen),source_hashes_sha256=digest(root/'source_hashes.json'))))
    write(out/'fixed_deep_selection.json',chosen)
    stopped=threading.Event();peak=[sum(v[2] for v in original._owned().values())];violation=[];pool=None
    old_a=signal.getsignal(signal.SIGALRM);old_r=signal.getsignal(signal.SIGUSR2)
    def stop(sig,frame):
        if violation:raise MemoryError('postmortem aggregate4GiB cap')
        raise TimeoutError('original launch deadline minus180s reserve')
    def watch():
        while not stopped.wait(.5):
            peak[0]=max(peak[0],sum(v[2] for v in original._owned().values()))
            if peak[0]>RAM_CAP:violation.append('aggregateRAM');os.kill(os.getpid(),signal.SIGUSR2);return
    signal.signal(signal.SIGALRM,stop);signal.signal(signal.SIGUSR2,stop);signal.setitimer(signal.ITIMER_REAL,max(.001,final_deadline-time.time()))
    guard=threading.Thread(target=watch,daemon=True);guard.start()
    def phase(name):write(out/(name+'.json'),dict(status='PASS',elapsed_seconds=time.monotonic()-started));print(name,flush=True)
    try:
        original.stats()._quiescent(root,build);source=original.stats()._check_sources(root,build);phase('01_frozen_sources')
        pool=futures.ProcessPoolExecutor(max_workers=3,mp_context=multiprocessing.get_context('spawn'))
        deep={pool.submit(original._deep_sample,task):task['key'] for task in tasks}
        def deep_signal(future):
            try:
                result=future.result();write(out/f"deep_t{result['t']}.json",result)
                print('FIXED_DEEP_COMPLETE',result['t'],flush=True)
            except BaseException as exc:
                key=deep[future];write(out/f'deep_t{key[0]}_failure.json',dict(error=type(exc).__name__+': '+str(exc)))
        for future in deep:future.add_done_callback(deep_signal)
        before=ledger(root);write(out/'input_ledger.json',dict(files=before,sha256=canonical_sha(before)));phase('02_input_ledger')
        producers,chunks,samples,scans_tasks,canonical_samples,counts,gaps,nlevels=original._collect(root,build);phase('03_all_vectors_seeds_costs')
        selected_actual={(r['t'],r['p']):r['source_chunk'] for r in chosen['samples']}
        assert {(key[0],key[1]):str(sample[0].relative_to(root)) for key,sample in canonical_samples.items()}==selected_actual
        report=original.stats()._check_reports(root,producers,samples,counts);phase('04_all_quality_CI')
        scanner=original.prepare_trace_scan(Path(build['binary']).parent);gate=original.load(root/'independent_validation.json')
        for key in ('source_sha256','binary_sha256'):assert scanner[key]==gate['independent_trace_scanner'][key]
        assert digest(Path(build['binary']).parent/'independent_hash.so')==gate['independent_input_hash']['binary_sha256']
        for task in scans_tasks:task['scanner']=scanner
        scans={pool.submit(original._scan_events,task):task for task in scans_tasks};canonical=[];verified=[]
        for future in futures.as_completed([*deep,*scans]):
            result=future.result()
            if future in deep:
                canonical.append(result)
            else:verified.append(result)
        pool.shutdown();pool=None;canonical.sort(key=lambda r:r['t']);assert len(canonical)==3
        phase('05_all_envelopes_and_three_fixed_deep')
        original.stats()._check_sources(root,build);after=ledger(root);assert before==after
        for p,h in bindings.items():assert digest(root/p)==h,p
        phase('06_final_sources_and_immutable_inputs')
        laws=[dict(stage=stage,job_id=job,**p['fault_law']) for (stage,job),p in producers.items()]
        receipt=dict(status='PASS',scope='all saved vector/seed/cost/CI/envelope checks and SAME3predeclared SEC/DEC/TEC full-state fixtures; scheduling overlap only',**counts,**report,
            source_provenance=source,raw_chunks=chunks,all_MC_coordinate_levels_checked=nlevels,event_streams=len(verified),event_records=sum(v['events'] for v in verified),event_envelope_workers=3,independent_trace_scanner=scanner,
            full_node_state_coverage=dict(canonical_fixed_samples=canonical,selection_rule=declaration['selection_rule'],missing_strengths=[],all_MC_nodes_independently_reconstructed=False),
            preserved_partial_coverage_gaps=gaps,fault_law_diagnostics=laws,logical_fault_diagnostic_warnings=[r['job_id'] for r in laws if r['complete_fixed_n'] and not r['eight_sigma_diagnostic']],
            original_frozen_auditor_sha256=digest(original.__file__),postmortem_wrapper_sha256=digest(__file__),original_negative_sha256=bindings[str(negative.relative_to(root))],unchanged_input_files=len(before),unchanged_input_ledger_sha256=canonical_sha(before),
            new_MC_samples=0,controller_restarted=False,automatic_resume=False,peak_aggregate_RSS_bytes=peak[0],aggregate_RAM_cap_bytes=RAM_CAP,CPU_slots=affinity,elapsed_seconds=time.monotonic()-started,
            original_deadline_unix=manifest['original_deadline_unix'],finished_before_original_deadline=time.time()<manifest['original_deadline_unix'],physical_calibration='UNAVAILABLE',native_timing='UNAVAILABLE')
        write(out/'audit_receipt.json',receipt);return receipt
    except BaseException as exc:
        stopped.set();signal.setitimer(signal.ITIMER_REAL,0);original._stop_owned_children()
        if pool is not None:pool.shutdown(wait=False,cancel_futures=True)
        write(out/'negative_result.json',dict(status='RESOURCE_OR_TIME_CAP' if isinstance(exc,(MemoryError,TimeoutError)) else 'DATA_OR_CODE_FAIL',error=type(exc).__name__+': '+str(exc),elapsed_seconds=time.monotonic()-started));raise
    finally:
        stopped.set();guard.join(timeout=2);signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_a);signal.signal(signal.SIGUSR2,old_r)


if __name__=='__main__':
    result=run(Path(sys.argv[1]),float(sys.argv[2]));print(json.dumps({k:result[k] for k in ('status','unique_attempts','policy_outputs','event_streams','event_records','elapsed_seconds','new_MC_samples')},indent=2),flush=True)
