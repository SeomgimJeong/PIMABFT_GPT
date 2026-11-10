#!/usr/bin/env python3
"""Detach one explicit campaign launch; no scheduling or retry/resume."""
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

root=Path(__file__).resolve().parent;directory=root/'launches';directory.mkdir(exist_ok=True)
stamp=datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S_%f%z');log=directory/(stamp+'.log')
cmd=[sys.executable,'-B',str(root/'campaign.py'),'full']+sys.argv[1:]
env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
with log.open('xb') as f:child=subprocess.Popen(cmd,cwd=str(root),env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
receipt=dict(pid=child.pid,start_tick=Path('/proc/%d/stat'%child.pid).read_text().split()[21],command=cmd,log=str(log),started_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),wall_time_limit_seconds=None)
(directory/(stamp+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
