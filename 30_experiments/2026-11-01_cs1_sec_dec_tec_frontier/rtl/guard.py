"""Serial RTL worker with an owned RSS/original-deadline guardian; no MC."""
from pathlib import Path
import argparse,json,os,resource,signal,subprocess,sys,time
BASE=Path(__file__).resolve().parent.parent

def save(path,obj):
    path=Path(path);part=path.with_name(path.name+'.writing');part.write_text(json.dumps(obj,indent=2)+'\n');part.replace(path)
def members(group):
    result=[]
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            fields=(p/'stat').read_text().rsplit(')',1)[1].split()
            if int(fields[2])==group:result.append(dict(pid=int(p.name),start_tick=int(fields[19]),RSS_bytes=int(fields[21])*os.sysconf('SC_PAGE_SIZE')))
        except (OSError,ValueError,IndexError):continue
    return result

def run(root,deadline,profiles=None):
    root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True)
    if (root/'rtl_guardian_start.json').exists() or (root/'rtl/receipt.json').exists():raise ValueError('RTL phase already started; no automatic restart')
    profile_file=root/'rtl_profiles.json';save(profile_file,dict(jobs=profiles or []))
    args=[sys.executable,'-m','rtl.guard','--worker','--root',str(root),'--deadline',str(deadline)]
    env=os.environ.copy();env['PYTHONPATH']=str(BASE)
    for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[name]='1'
    started=time.monotonic();peak=0;reason=None;code=None;child=None
    try:
        with (root/'rtl_worker.log').open('w') as log:
            child=subprocess.Popen(args,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            save(root/'rtl_guardian_start.json',dict(pid=child.pid,started_at=time.time(),original_deadline_unix=deadline,aggregate_RSS_cap_bytes=8*1024**3,worker_AS_cap_bytes=16*1024**3,maximum_concurrent_Yosys=1))
            while child.poll() is None:
                rss=sum(v['RSS_bytes'] for v in members(child.pid))+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024;peak=max(peak,rss)
                reason='OWNED_RSS_LIMIT' if rss>8*1024**3 else 'ORIGINAL_DEADLINE' if time.time()>=deadline else None
                if reason:
                    try:os.killpg(child.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    break
                time.sleep(.2)
            code=child.wait()
    finally:
        if child is not None and members(child.pid):
            try:os.killpg(child.pid,signal.SIGKILL)
            except ProcessLookupError:pass
        save(root/'rtl_guardian_receipt.json',dict(status='COMPLETE' if code==0 and reason is None else 'PARTIAL_RESOURCE_OR_TOOL_FAILURE',exit_code=code,stop_reason=reason,elapsed_seconds=time.monotonic()-started,peak_owned_RSS_bytes=peak,original_deadline_unix=deadline,aggregate_RSS_cap_bytes=8*1024**3,worker_AS_cap_bytes=16*1024**3,maximum_concurrent_Yosys=1,new_MC_samples=0))
    path=root/'rtl/receipt.json'
    return json.loads(path.read_text()) if code==0 and path.exists() else dict(status='RTL_PARTIAL',exit_code=code,stop_reason=reason,worker_log='rtl_worker.log',area_rows=[])

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--worker',action='store_true');a.add_argument('--root',type=Path,required=True);a.add_argument('--deadline',type=float,required=True);p=a.parse_args()
    if not p.worker:raise SystemExit('use rtl.run.run for the guarded entry point')
    resource.setrlimit(resource.RLIMIT_AS,(16*1024**3,16*1024**3))
    from rtl.run import _run
    profiles=json.loads((p.root/'rtl_profiles.json').read_text())
    value=_run(p.root,p.deadline,profiles);print(json.dumps(dict(status=value['status'],completed_variants=value['completed_variants'])),flush=True)
