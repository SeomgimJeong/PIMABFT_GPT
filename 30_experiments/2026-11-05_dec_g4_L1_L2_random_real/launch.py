#!/usr/bin/env python3
"""Detach one authorized launch; no retries, scheduling, or Git actions."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent


def main():
    directory=HERE/'launches';directory.mkdir(exist_ok=True)
    tag=datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S_%f%z')
    log=directory/f'launch_{tag}.log'
    with log.open('x') as output:
        process=subprocess.Popen([str(HERE/'run.sh'),'full','--workers','63'],cwd=HERE,
            stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,start_new_session=True)
    tick=Path(f'/proc/{process.pid}/stat').read_text().split()[21]
    receipt=dict(pid=process.pid,pid_start_tick=tick,log=str(log),created_at=tag,
                 command=[str(HERE/'run.sh'),'full','--workers','63'],
                 terminal_independent=True,automatic_retry=False,git_actions=False)
    (directory/f'launch_{tag}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
