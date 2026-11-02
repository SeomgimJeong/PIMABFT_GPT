"""Finish already-dispatched chunks, then retire the stopped old controller."""
import argparse
import json
import os
from pathlib import Path
import signal
import time
from dec_resume import legacy, save, sha, stamp

def identity(pid):
    path = Path('/proc')/str(pid)/'stat'
    if not path.exists():return None
    fields = path.read_text().rsplit(')',1)[1].split()
    return int(fields[19]), fields[0]

def run(root):
    change = root/'resource_changes/20261102_63_workers_unlimited_RAM'
    req = json.loads((change/'request.json').read_text())
    pid, tick = req['old_controller_pid'], req['old_controller_start_tick']
    assert identity(pid) == (tick, 'T'), 'original controller must be stopped at the recorded identity'
    active = [v for v in req['active_chunks'] if not v.get('not_started')]
    while True:
        unfinished = []
        for entry in active:
            folder = Path(entry['folder']); result = folder/'result.json'
            if not result.exists():
                process = identity(entry['pid'])
                if process is None or process[0] != entry['start_tick'] or process[1] == 'Z':
                    raise RuntimeError('chunk worker exited without complete result: '+str(folder))
                unfinished.append(entry)
            else:
                value = json.loads(result.read_text())
                assert value['status'] == 'DONE' and value['native_returncode'] == 0 and value['CRC_EOF_verified'] is True
        if not unfinished:break
        time.sleep(5)
    assert identity(pid) == (tick, 'T')
    # Queue SIGTERM while stopped so its handler runs before any new dispatch.
    os.kill(pid, signal.SIGTERM); os.kill(pid, signal.SIGCONT)
    while (now:=identity(pid)) and now[0] == tick and now[1] != 'Z':
        time.sleep(.2)
    assert (root/'completion.json').exists()
    save(change/'controller_manifest_after_drain.json', json.loads((root/'manifest.json').read_text()), exclusive=True)
    for name in ('completion.json', 'FAILED', 'failure.txt'):
        if (root/name).exists():
            (root/name).rename(change/('previous_'+name))
    chunks, counts = [], {}
    for folder in sorted((root/'cells').glob('*/**/jobs/*')):
        if not (folder/'result.json').exists():continue
        value = json.loads((folder/'result.json').read_text()); assert value['status'] == 'DONE'
        key = (folder.parents[2].name, value['stage'])
        counts[str(key)] = counts.get(str(key), 0)+value['completed_attempts']
        chunks.append(dict(folder=str(folder.relative_to(root)), trial_ids=value['completed_trial_ids'],
            files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.iterdir()) if p.is_file()}))
    receipt = dict(status='PASS_ALL_DISPATCHED_CHUNKS_DRAINED', finished_at=stamp(),
        old_controller_pid=pid, old_controller_start_tick=tick, counts=counts,
        all_completed_chunks_preserved=chunks, active_chunks_completed_without_replay=len(active),
        no_new_draws_in_transition=True)
    save(change/'drained.json', receipt, exclusive=True)
    print(json.dumps(dict(status=receipt['status'], counts=counts, retained_chunks=len(chunks))), flush=True)

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True)
    run(p.parse_args().run.resolve())
