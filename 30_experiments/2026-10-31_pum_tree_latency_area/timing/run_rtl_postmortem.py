"""Run unchanged RTL flow under an owned process-group RSS/deadline guardian."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path

BASE=Path(__file__).resolve().parent.parent
def save(path,obj):
    path=Path(path);part=path.with_name(path.name+'.writing');part.write_text(json.dumps(obj,indent=2)+'\n');part.replace(path)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def group_members(pgid):
    result=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():continue
        try:
            fields=(entry/'stat').read_text().rsplit(')',1)[1].split()
            if int(fields[2])!=pgid:continue
            rss=0;vm=0
            for line in (entry/'status').read_text().splitlines():
                if line.startswith('VmRSS:'):rss=int(line.split()[1])*1024
                elif line.startswith('VmSize:'):vm=int(line.split()[1])*1024
            result.append(dict(pid=int(entry.name),start_ticks=int(fields[19]),RSS_bytes=rss,AS_bytes=vm))
        except (FileNotFoundError,ProcessLookupError,PermissionError):continue
    return result
def worker(root,deadline):
    resource.setrlimit(resource.RLIMIT_AS,(16*1024**3,16*1024**3));sys.path.insert(0,str(BASE))
    from rtl.run import run
    profiles=json.loads((root/'profiles.json').read_text())
    result=run(root,deadline,profiles)
    print(json.dumps(dict(status=result['status'],completed_variants=result['completed_variants'],area_csv=str(root/'rtl/area.csv'),receipt=str(root/'rtl/receipt.json'))),flush=True)
    return 0
def guardian(root,deadline):
    root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True)
    if (root/'guardian_receipt.json').exists() or (root/'rtl/receipt.json').exists():raise ValueError('RTL namespace already completed; no automatic restart')
    cpus=sorted(os.sched_getaffinity(0))[:8];os.sched_setaffinity(0,cpus)
    args=[sys.executable,str(Path(__file__).resolve()),'--worker','--root',str(root),'--deadline',str(deadline)]
    environment=os.environ.copy()
    for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):environment[name]='1'
    start=time.monotonic();peak=0;peak_vm=0;reason=None;peak_members=[]
    with (root/'run.log').open('w') as log:
        child=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env=environment)
        pgid=child.pid
        save(root/'guardian_start.json',dict(pid=child.pid,pgid=pgid,started_at=time.time(),deadline=deadline,cpus=cpus,source_sha256=sha(Path(__file__)),input_profiles_sha256=sha(root/'profiles.json'),actual_RSS_limit_bytes=8*1024**3,AS_limit_per_worker_bytes=16*1024**3,unchanged_Wasmtime_configuration=True))
        while child.poll() is None:
            members=group_members(pgid);rss=sum(x['RSS_bytes'] for x in members)+resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
            if rss>peak:peak=rss;peak_members=members
            peak_vm=max(peak_vm,sum(x['AS_bytes'] for x in members))
            if rss>8*1024**3:reason='OWNED_RSS_LIMIT'
            elif time.time()>=deadline:reason='ORIGINAL_DEADLINE'
            if reason:
                try:os.killpg(pgid,signal.SIGKILL)
                except ProcessLookupError:pass
                break
            time.sleep(.2)
        code=child.wait()
        leftovers=group_members(pgid)
        if leftovers:
            try:os.killpg(pgid,signal.SIGKILL)
            except ProcessLookupError:pass
    result=dict(status='COMPLETE' if code==0 and reason is None else 'PARTIAL_RESOURCE_OR_TOOL_FAILURE',exit_code=code,stop_reason=reason,elapsed_seconds=time.monotonic()-start,peak_owned_RSS_bytes=peak,peak_owned_AS_bytes=peak_vm,peak_members=peak_members,
      original_deadline_unix=deadline,actual_RSS_limit_bytes=8*1024**3,AS_limit_per_worker_bytes=16*1024**3,concurrent_Yosys_limit=1,cpus=cpus,source_sha256=sha(Path(__file__)),unchanged_RTL_sources=True,unchanged_Wasmtime_configuration=True,new_MC_attempts=0,
      area_csv=str(root/'rtl/area.csv'),receipt=str(root/'rtl/receipt.json'))
    save(root/'guardian_receipt.json',result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--deadline',type=float,required=True);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:raise SystemExit(worker(a.root,a.deadline))
    print(json.dumps(guardian(a.root,a.deadline),indent=2))
