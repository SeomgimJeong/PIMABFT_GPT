#!/usr/bin/env python3
"""Run on tera:8002 with the scientific venv; refuse duplicate launches."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys

root=Path(__file__).resolve().parent
exp=root/'checkout/30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep'
assert not (root/'FULL_LAUNCH.json').exists(),'Already launched; inspect status instead'
sys.path.insert(0,str(exp))
from sec_common import input_check,sha,atomic,now,CONFIG,E,PS,distribution

for path in (exp/'VALIDATION.json',root/'actual_gate_verified/ACTUAL_GATE.json',root/'POST_FIX_PILOT_AUDIT.json'):
    assert json.loads(path.read_text())['status']=='PASS',str(path)
for rel,h in json.loads((root/'deployment_hashes.json').read_text()).items():assert sha(root/'checkout'/rel)==h,rel
binary=exp/'build/kernel';gate=json.loads((root/'actual_gate_verified/ACTUAL_GATE.json').read_text())
assert sha(binary)==gate['binary_sha256']==json.loads((exp/'VALIDATION.json').read_text())['binary_sha256']
data=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/data/capture_decode_full_20261104T105323_489142Z')
split,paths=input_check(data)
affinity=sorted(os.sched_getaffinity(0));assert affinity==list(range(40))
assert resource.getrlimit(resource.RLIMIT_AS)==(-1,-1) and resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)
assert shutil.disk_usage(root).free>20*1024**3
atomic(root/'PREFLIGHT.json',dict(status='PASS',verified_at=now(),monitored_files=len(paths),
       input_source_binary_sha_verified=True,confirmation_prompts=24,source_commit='d44becd',
       root_draws=8000,expected_chunks=500,compute_Fmax={p:distribution(E,p)['Fmax'] for p in PS},
       Python=sys.version,numpy=__import__('numpy').__version__,binary_sha256=sha(binary)))
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y%m%dT%H%M%S_%f%z')
rel=Path('checkout/30_experiments/runs/EXP-20261109-02_pim_sec_62plus2_storage_compute_sweep')/('campaign_'+stamp)
output=root/rel
cmd=[sys.executable,'-B',str(exp/'campaign.py'),'--data',str(data),'--output',str(output),'--workers','39']
env=os.environ.copy()
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
env['PYTHONDONTWRITEBYTECODE']='1'
(root/'latest_run').symlink_to(rel)
with (root/'full.log').open('xb') as log:
    child=subprocess.Popen(cmd,cwd=str(exp),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
receipt=dict(launched_at=now(),pid=child.pid,start_tick=Path('/proc/%d/stat'%child.pid).read_text().split()[21],
             command=cmd,output=str(output),output_relative=str(rel),workers=39,logical_cpus=40,physical_cores=20,
             reserved_cpu=39,wall_time_limit_seconds=None,automatic_resume=False)
atomic(root/'FULL_LAUNCH.json',receipt);print(json.dumps(receipt,indent=2))
