"""Reproducible gated native gem5 execution; no wall-clock or RAM/AS cap."""
from __future__ import annotations
import argparse
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
EXPID='EXP-20261103-02_gem5_cimd_mat16_gemv'

def stamp():return datetime.now().astimezone().isoformat()
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    descriptor,name=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    with os.fdopen(descriptor,'w') as f:
        json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(name,path)
def proc(pid):
    try:
        fields=(Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()
        return dict(pid=pid,parent=int(fields[1]),start_tick=int(fields[19]),state=fields[0],
                    rss=int(fields[21])*os.sysconf('SC_PAGE_SIZE'))
    except (OSError,ValueError,IndexError):return None
def tree(pid):
    records={int(p.name):r for p in Path('/proc').iterdir() if p.name.isdigit() and (r:=proc(int(p.name)))}
    owned={pid}
    while True:
        expanded=owned|{r['pid'] for r in records.values() if r['parent'] in owned}
        if expanded==owned:break
        owned=expanded
    return [records[p] for p in owned if p in records]
def stop_owned(pid,tick):
    root=proc(pid)
    if not root:return
    if tick is None:
        # Popen may be interrupted before its /proc identity is captured.
        # Only adopt a direct child of this controller in that narrow case.
        if root['parent']!=os.getpid():return
        tick=root['start_tick']
    if root['start_tick']!=tick:return
    owned=tree(pid)
    for entry in owned:
        current=proc(entry['pid'])
        if current and current['start_tick']==entry['start_tick']:
            try:os.kill(entry['pid'],signal.SIGTERM)
            except ProcessLookupError:pass
    until=time.monotonic()+2
    while time.monotonic()<until and any((p:=proc(e['pid'])) and p['start_tick']==e['start_tick'] and p['state']!='Z' for e in owned):time.sleep(.05)
    for entry in owned:
        current=proc(entry['pid'])
        if current and current['start_tick']==entry['start_tick'] and current['state']!='Z':
            try:os.kill(entry['pid'],signal.SIGKILL)
            except ProcessLookupError:pass

def source_hashes():
    ignored={'build','__pycache__','runs','.cache','.venv'}
    fixed_json={'experiment_spec.json','upstream.lock.json','validation/static_preflight.json','gem5/patches/manifest.json','gem5/build-requirements.txt'}
    result={str(p.relative_to(REPO)):sha(p) for p in HERE.rglob('*') if p.is_file()
            and not any(part in ignored for part in p.relative_to(HERE).parts)
            and (p.suffix in {'.py','.sh','.cpp','.cc','.hpp','.h','.hh','.patch'}
                 or str(p.relative_to(HERE)) in fixed_json)}
    for relative in ('2026-11-01_cs1_sec_dec_tec_frontier/rtl/run.py',
                     '2026-11-01_cs1_sec_dec_tec_frontier/rtl/generate.py',
                     '2026-11-01_cs1_sec_dec_tec_frontier/src/codegen.py',
                     '2026-11-01_cs1_sec_dec_tec_frontier/codes.py',
                     '2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp',
                     '2026-10-31_architecture_sec_tec_frontier/pilot/original_kernel.cpp'):
        path=HERE.parent/relative;result[str(path.relative_to(REPO))]=sha(path)
    return result

def capacity(requested):
    affinity=sorted(os.sched_getaffinity(0));usable=affinity[:-1] if len(affinity)>1 else affinity
    path=HERE.parent/'core_config.txt';text=path.read_text() if path.exists() else ''
    words=' '.join(line.split('#',1)[0] for line in text.splitlines()).split()
    if words and (len(words)!=1 or not words[0].isdigit() or int(words[0])<1):raise ValueError('invalid core_config.txt')
    limit=int(words[0]) if words else len(usable)
    return dict(available_cpus=affinity,usable_cpus=usable,reserved_cpus=affinity[-1:] if len(affinity)>1 else [],
                build_jobs=min(requested,limit,len(usable)),gem5_processes=1,core_config_text=text,
                wall_seconds_cap=None,aggregate_RAM_cap_bytes=None,per_process_AS_cap_bytes=None)

class Run:
    def __init__(self,args):
        self.args=args;self.started=time.monotonic();self.child=None;self.child_tick=None
        self.stop=threading.Event();self.cancelled=None;self.peak=0
        self.resources=capacity(args.build_jobs)
        os.sched_setaffinity(0,set(self.resources['usable_cpus']))
        self.out=(args.output or HERE.parent/'runs'/EXPID/datetime.now().astimezone().strftime('run_%Y%m%dT%H%M%S_%f%z')).resolve()
        self.out.mkdir(parents=True,exist_ok=False)
        self.sources=source_hashes()
        self.manifest=dict(experiment_id=EXPID,status='RUNNING',mode=args.mode,started_at=stamp(),
            controller_pid=os.getpid(),controller_start_tick=proc(os.getpid())['start_tick'],
            resources=self.resources,cache=str(args.cache.resolve()),stages={},
            base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
            requested_geometry='PIEC_MAT16_R1024_C512',requested_L=[4,8,12],
            actual_native_GEMV_completed=False,full_A_to_F_contract_completed=False,
            new_MC_samples=0,automatic_resume=False)
        save(self.out/'source_hashes.json',self.sources)
        save(self.out/'experiment_spec_snapshot.json',json.loads((HERE/'experiment_spec.json').read_text()))
        save(self.out/'environment.json',dict(python=sys.version,platform=sys.platform,argv=sys.argv,
             thread_environment={k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')}))
        save(self.out/'pid.json',dict(pid=os.getpid(),start_tick=self.manifest['controller_start_tick']))
        for s in (signal.SIGTERM,signal.SIGINT,signal.SIGUSR1):signal.signal(s,self.interrupt)
        self.persist();self.guard=threading.Thread(target=self.watch,daemon=True);self.guard.start()
        print(json.dumps(dict(run=str(self.out),status='RUNNING',resources=self.resources)),flush=True)
        repro='#!/usr/bin/env bash\nset -euo pipefail\n'+shlex.join([str(HERE/'run.sh'),args.mode,'--cache',str(args.cache),'--build-jobs',str(self.resources['build_jobs'])])+'\n'
        (self.out/'reproduction.sh').write_text(repro)

    def persist(self):
        self.manifest.update(elapsed_wall_seconds=time.monotonic()-self.started,peak_owned_RSS_bytes=self.peak)
        save(self.out/'manifest.json',self.manifest)
    def interrupt(self,sig,frame):
        self.cancelled=self.cancelled or f'USER_SIGNAL_{sig}'
        if self.child is not None:stop_owned(self.child.pid,self.child_tick)
        raise InterruptedError(self.cancelled)
    def watch(self):
        while not self.stop.wait(5):
            self.peak=max(self.peak,sum(r['rss'] for r in tree(os.getpid())))
            if shutil.disk_usage(self.out).free<20*1024**3:
                self.cancelled='FREE_DISK_BELOW_20GiB';os.kill(os.getpid(),signal.SIGUSR1);return
    def check_sources(self):
        drift=[p for p,h in self.sources.items() if sha(REPO/p)!=h]
        self.manifest['source_changes_during_execution']=drift
        assert not drift,'frozen experiment source changed: '+str(drift)
    def command(self,name,argv,expected=(0,)):
        folder=self.out/name;folder.mkdir(parents=True,exist_ok=False)
        record=dict(stage=name,argv=list(map(str,argv)),cwd=str(HERE),started_at=stamp(),wall_seconds_cap=None)
        self.manifest['stages'][name]=dict(status='RUNNING',**record);self.persist()
        print(json.dumps(dict(stage=name,status='RUNNING')),flush=True)
        start=time.monotonic()
        with (folder/'stdout.log').open('w') as out,(folder/'stderr.log').open('w') as err:
            self.child=subprocess.Popen(record['argv'],cwd=HERE,stdout=out,stderr=err,start_new_session=True)
            identity=proc(self.child.pid);self.child_tick=identity['start_tick'] if identity else None
            save(folder/'command.json',dict(record,pid=self.child.pid,start_tick=self.child_tick))
            rc=self.child.wait()
        self.child=None;self.child_tick=None
        record.update(returncode=rc,finished_at=stamp(),wall_seconds=time.monotonic()-start,
                      stdout_sha256=sha(folder/'stdout.log'),stderr_sha256=sha(folder/'stderr.log'))
        save(folder/'execution.json',record)
        self.manifest['stages'][name].update(record,status='DONE' if rc in expected else 'BLOCKED' if rc==78 else 'FAILED');self.persist()
        self.check_sources()
        if rc not in expected:raise RuntimeError(f'{name} returned{rc}; see {folder}/stderr.log')
        return record
    def native(self,mode):
        return self.command('native_'+mode,[sys.executable,str(HERE/'gem5/native_driver.py'),mode,
            '--output',str(self.out/('native_'+mode)/'artifacts'),'--cache',str(self.args.cache),
            '--build-jobs',str(self.resources['build_jobs']),'--fixtures',str(self.out/'fixtures')])
    def fixture(self,name,M,N,family):
        return self.command('fixture_'+name,[sys.executable,str(HERE/'src/piec_reference.py'),'fixture',
            '--output',str(self.out/'fixtures'/name),'--M',str(M),'--N',str(N),'--family',family,
            '--seed','20261103'])
    def execute(self):
        try:
            if self.args.mode in ('build','validate','smoke','full'):
                self.command('static_preflight',[sys.executable,str(HERE/'preflight.py'),'--output',str(self.out/'static_preflight/receipt.json')])
                self.command('allocator256_negative',[sys.executable,str(HERE/'preflight.py'),'--rows-per-mat','256','--output',str(self.out/'allocator256_negative/receipt.json')],expected=(2,))
            if self.args.mode in ('validate','full'):
                self.command('independent_reference',[sys.executable,str(HERE/'src/piec_reference.py'),'validate','--output',str(self.out/'independent_reference/artifacts'),'--include-rtl'])
            if self.args.mode in ('build','full'):self.native('build')
            if self.args.mode in ('validate','full'):
                self.command('host_guest_sequence_control',[sys.executable,str(HERE/'validation/test_guest_sequence.py'),
                    '--output',str(self.out/'host_guest_sequence_control/artifacts'),'--checkout',str(self.args.cache)])
            if self.args.mode in ('validate','full'):self.native('validate')
            if self.args.mode in ('smoke','full'):
                self.fixture('smoke',16,256,'fullrange')
                self.native('smoke')
            if self.args.mode=='full':
                self.fixture('fullrange',4096,4096,'fullrange')
                self.fixture('cancellation',16,4096,'cancellation')
                self.fixture('tail',5,4095,'tail')
                self.native('full')
                proof=json.loads((self.out/'native_full/artifacts/receipt.json').read_text())
                assert proof.get('actual_full_GEMV_completed') is True,'native full-size completion proof absent'
                self.manifest['actual_native_GEMV_completed']=True
                self.manifest['full_A_to_F_contract_completed']=proof.get('full_A_to_F_contract_completed',False)
            status='DONE_WITH_OPEN_RESEARCH_GATES' if self.args.mode=='full' and not self.manifest['full_A_to_F_contract_completed'] else 'DONE'
            self.check_sources();self.manifest.update(status=status,finished_at=stamp());self.persist()
            self.report()
            save(self.out/'completion.json',dict(status=status,mode=self.args.mode,run=str(self.out),
                 finished_at=stamp(),actual_native_GEMV_completed=self.manifest['actual_native_GEMV_completed'],
                 full_A_to_F_contract_completed=self.manifest['full_A_to_F_contract_completed'],new_MC_samples=0))
            (self.out/'DONE').write_text(stamp()+'\n');return 0
        except BaseException as exc:
            self.stop.set()
            if self.child is not None:stop_owned(self.child.pid,self.child_tick);self.child.wait()
            blocked=any(v.get('status')=='BLOCKED' for v in self.manifest['stages'].values())
            status='BLOCKED_NATIVE_FEATURE' if blocked else 'PARTIAL_OR_FAILED'
            self.manifest.update(status=status,finished_at=stamp(),error=f'{type(exc).__name__}: {exc}');self.persist()
            self.report()
            (self.out/'failure.txt').write_text(traceback.format_exc())
            save(self.out/'completion.json',dict(status=status,run=str(self.out),error=str(exc),finished_at=stamp(),new_MC_samples=0,
                 actual_native_GEMV_completed=False))
            (self.out/'FAILED').write_text(str(exc)+'\n');return 1
        finally:
            self.stop.set();self.guard.join(timeout=2)

    def report(self):
        # Report generation reads only the run's own receipts; it cannot turn
        # a functional reference result into a native simulation claim.
        from report import generate
        generate(self.out)

def doctor():
    spec=json.loads((HERE/'experiment_spec.json').read_text())
    result=dict(status='DOCTOR_READ_ONLY',experiment_id=EXPID,upstream=spec['simulator']['commit'],
                geometry=spec['geometry']['name'] if 'name' in spec['geometry'] else spec['geometry'],
                required_tools={name:shutil.which(name) for name in ('git','g++','make','python3')},
                resources=capacity(2),no_native_execution=True)
    print(json.dumps(result,indent=2))
    return 0 if all(result['required_tools'].values()) else 1

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('doctor','build','validate','smoke','full','report'),nargs='?',default='full')
    p.add_argument('--output',type=Path)
    p.add_argument('--cache',type=Path,default=Path(os.environ.get('PIMABFT_GEM5_CACHE',REPO.parent/'.cache/gem5-CIMD-mat16-f430')))
    p.add_argument('--build-jobs',type=int,default=2)
    args=p.parse_args()
    if args.build_jobs<1:raise ValueError('positive build job count required')
    if args.mode=='doctor':return doctor()
    if args.mode=='report':
        if args.output is None:raise ValueError('report needs --output existing run')
        from report import generate
        print(json.dumps(generate(args.output),indent=2));return 0
    (HERE/'build').mkdir(exist_ok=True)
    with (HERE/'build/launch.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return Run(args).execute()

if __name__=='__main__':raise SystemExit(main())
