#!/usr/bin/env python3
"""Explicit one-time launch. The controller continues after SSH/chat disconnect."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from common import ROOT, REPO, atomic, now, datetime

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data', required=True)
parser.add_argument('--workers', type=int)
parser.add_argument('--output')
args = parser.parse_args()
stamp = datetime.now().astimezone().strftime('%Y%m%dT%H%M%S_%f%z')
parent = REPO/'30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff'
parent.mkdir(parents=True, exist_ok=True)
run = Path(args.output).resolve() if args.output else parent/('campaign_'+stamp)
assert not run.exists(), 'Use a new output or explicitly invoke validated resume'
logs = parent/'launches'
logs.mkdir(exist_ok=True)
log = logs/('launch_'+stamp+'.log')
command = [sys.executable, str(ROOT/'campaign.py'), 'full', '--data', args.data, '--output', str(run)]
if args.workers is not None:
    command += ['--workers', str(args.workers)]
with log.open('w') as stream:
    child = subprocess.Popen(command, cwd=str(ROOT), stdin=subprocess.DEVNULL,
        stdout=stream, stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
receipt = dict(status='LAUNCHED_CONTROLLER_NOT_YET_MC', launch_time=now(), pid=child.pid,
    start_tick=Path('/proc/{}/stat'.format(child.pid)).read_text().rsplit(')', 1)[1].split()[19],
    command=command, run=str(run), log=str(log), no_automatic_retry_or_scheduler=True,
    git_actions=False, execution_survives_SSH_and_chat=True)
atomic(logs/('LAUNCH_'+stamp+'.json'), receipt)
print(__import__('json').dumps(receipt, indent=2), flush=True)
