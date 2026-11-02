"""Kernel completion and cancellation controls; no experiment sampling."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from queue_after_dec import alive,stop_child,wait_for_exit

def tick(pid):
    return int((Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()[19])

class QueueLifecycleTests(unittest.TestCase):
    def test_kernel_notification_waits_until_child_exit(self):
        child=subprocess.Popen([sys.executable,'-c','import sys;sys.stdin.read(1)'],stdin=subprocess.PIPE)
        initial=tick(child.pid)
        release=threading.Timer(.2,lambda:child.stdin.write(b'x') or child.stdin.flush())
        # Explicit function rather than relying on the write return value.
        def finish():child.stdin.write(b'x');child.stdin.flush()
        release=threading.Timer(.2,finish);release.start()
        try:
            wait_for_exit(child.pid,initial)
            self.assertEqual(child.wait(),0)
            self.assertFalse(alive(child.pid,initial))
        finally:
            release.join();child.stdin.close()
            if child.poll() is None:child.kill();child.wait()

    def test_cancel_cleans_detached_workers_even_with_missing_initial_tick(self):
        source='''
import json,os,time
from pathlib import Path
import sys
p=os.fork()
if p==0:
    os.setsid()
    Path(sys.argv[1]).write_text(json.dumps(dict(pid=os.getpid(),tick=int(Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19]))))
    time.sleep(600)
else:
    while not Path(sys.argv[1]).exists():time.sleep(.01)
    print('READY',flush=True)
    time.sleep(600)
'''
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'detached.json'
            child=subprocess.Popen([sys.executable,'-c',source,str(path)],stdout=subprocess.PIPE,
                                   text=True,start_new_session=True)
            try:
                self.assertEqual(child.stdout.readline().strip(),'READY')
                detached=json.loads(path.read_text())
                self.assertTrue(alive(detached['pid'],detached['tick']))
                stop_child(child,None)
                self.assertIsNotNone(child.returncode)
                self.assertFalse(alive(detached['pid'],detached['tick']))
            finally:
                child.stdout.close()
                if child.poll() is None:child.kill();child.wait()

if __name__=='__main__':unittest.main(verbosity=2)
