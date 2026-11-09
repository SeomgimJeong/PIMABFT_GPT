#!/usr/bin/env python3
"""Read one remote status snapshot; never launch or resume a job."""
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
c = json.loads((root / 'connection.json').read_text())
script = '''
import json,os,pathlib
r=pathlib.Path(REMOTE_ROOT)
l=json.loads((r/'FULL_LAUNCH.json').read_text())
p=r/l['output_relative']
d=json.loads((p/'run_receipt.json').read_text())
proc=pathlib.Path('/proc/%d'%l['pid'])
alive=proc.exists() and proc.joinpath('stat').read_text().split()[21]==l['start_tick']
children=proc.joinpath('task/%d/children'%l['pid']).read_text().split() if alive else []
out={k:d.get(k) for k in ('status','started_at','finished_at','workers','root_draws','expected_chunks','error')}
out.update(controller_alive_with_matching_start_tick=alive,actual_direct_workers=len(children),
    completed_chunks=len(list((p/'chunks').glob('*.receipt.json'))),
    output=str(p),log_tail=(r/'full.log').read_text()[-2000:])
print(json.dumps(out,indent=2))
'''.replace('REMOTE_ROOT', repr(c['remote_root']))
cmd = ['ssh', '-S', c['control_socket'], '-p', str(c['port']), '-o',
       'BatchMode=yes', c['user']+'@'+c['host'], 'python3 -']
subprocess.run(cmd, input=script, text=True, check=True)
