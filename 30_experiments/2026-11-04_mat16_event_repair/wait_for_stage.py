#!/usr/bin/env python3
"""Wait for a saved stage via Linux filesystem/process notifications."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import select


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--stage',default='native_full')
    args=parser.parse_args();run=args.run.resolve()
    libc=ctypes.CDLL(None,use_errno=True)
    libc.inotify_init1.argtypes=[ctypes.c_int];libc.inotify_init1.restype=ctypes.c_int
    libc.inotify_add_watch.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_uint32]
    libc.inotify_add_watch.restype=ctypes.c_int
    fd=libc.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    if fd<0:raise OSError(ctypes.get_errno(),'inotify_init1')
    pidfd=None
    try:
        # Install before reading: an atomic manifest replacement cannot be lost
        # between the initial state check and the notification wait.
        if libc.inotify_add_watch(fd,os.fsencode(run),0x100|0x80)<0:
            raise OSError(ctypes.get_errno(),'inotify_add_watch')
        seen=None
        while True:
            manifest=json.loads((run/'manifest.json').read_text())
            stage=manifest.get('stages',{}).get(args.stage,{})
            state=dict(status=manifest['status'],stages={k:v['status'] for k,v in manifest.get('stages',{}).items()})
            if state!=seen:print(json.dumps(state),flush=True);seen=state
            if stage.get('status') in ('RUNNING','DONE'):
                print('STAGE_REACHED '+args.stage,flush=True);return 0
            if manifest['status']!='RUNNING':return 1
            if pidfd is None:
                try:
                    pid=manifest['controller_pid']
                    def matches():
                        fields=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
                        return int(fields[19])==manifest['controller_start_tick']
                    if not matches():return 1
                    pidfd=os.pidfd_open(pid,0)
                    if not matches():return 1
                except ProcessLookupError:return 1
                except FileNotFoundError:return 1
            ready,_,_=select.select([fd,pidfd],[],[])
            if fd in ready:
                try:os.read(fd,65536)
                except BlockingIOError:pass
                continue
            if pidfd in ready:
                # Check the final atomic manifest once before reporting exit.
                final=json.loads((run/'manifest.json').read_text())
                print(json.dumps(dict(controller_exited=True,status=final['status'])),flush=True)
                return 0 if final.get('stages',{}).get(args.stage,{}).get('status') in ('RUNNING','DONE') else 1
    finally:
        os.close(fd)
        if pidfd is not None:os.close(pidfd)


if __name__=='__main__':raise SystemExit(main())
