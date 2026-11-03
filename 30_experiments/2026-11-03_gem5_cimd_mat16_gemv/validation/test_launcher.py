"""Launcher failure/cancellation/report controls; no native simulator run."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
import runner
from report import generate


class LauncherControls(unittest.TestCase):
    def test_owned_cancel_before_identity_capture(self):
        child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(3600)'])
        try:
            runner.stop_owned(child.pid,None)
            self.assertLess(child.wait(timeout=5),0)
        finally:
            if child.poll() is None:child.kill();child.wait()

    def test_stale_identity_is_preserved(self):
        child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(3600)'])
        try:
            runner.stop_owned(child.pid,runner.proc(child.pid)['start_tick']+1)
            self.assertIsNone(child.poll())
        finally:child.terminate();child.wait()

    def test_partial_report_cannot_claim_native_success(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)
            (out/'manifest.json').write_text(json.dumps(dict(status='PARTIAL_OR_FAILED',error='control failure',
                stages={'native_smoke':dict(status='FAILED')},actual_native_GEMV_completed=False)))
            result=generate(out)
            self.assertFalse(result['actual_native_GEMV_completed'])
            self.assertEqual(result['native_case_count'],0)
            self.assertEqual((out/'native_cases.csv').read_text(),'stage,status\n')
            self.assertIn('control failure',(out/'RUN_ANALYSIS_KO.md').read_text())

    def test_saved_cases_only(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory);(out/'native_full/artifacts').mkdir(parents=True)
            (out/'manifest.json').write_text(json.dumps(dict(status='DONE',stages={},actual_native_GEMV_completed=True)))
            (out/'native_full/artifacts/receipt.json').write_text(json.dumps(dict(gemv_cases=[dict(L=12,M=4096,N=4096,model=['selection'])])))
            result=generate(out)
            self.assertEqual(result['native_case_count'],1)
            self.assertIn('4096',(out/'native_cases.csv').read_text())


if __name__=='__main__':unittest.main()
