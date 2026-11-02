import json
import multiprocessing
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest
from dec_resume import BASE, backend, completed, native_worker, plan, remaining, resources, save, timing_workers
from dec_runtime import configuration, profiles

class ResumeTests(unittest.TestCase):
    def test_resource_policy_uses_63_without_RAM_budget(self):
        value=resources(63,affinity=list(range(64)),text='')
        self.assertEqual(value['workers'],63)
        self.assertEqual(value['cpus'],list(range(63)))
        self.assertEqual(value['reserved_cpus'],[63])
        self.assertIsNone(value['memory']);self.assertIsNone(value['per_worker_AS'])
        self.assertEqual(resources(63,affinity=list(range(64)),text='7')['workers'],7)
        with self.assertRaises(ValueError):resources(63,affinity=list(range(64)),text='bad')

    def test_completed_native_chunk_retained_and_only_missing_queued(self):
        build=json.loads((BASE/'build/native/build_receipt.json').read_text())
        profile=dict(profiles(configuration())[0],M=64,N=32)
        frozen=plan.make_plan('benchmark',[profile],16,'RESOURCE_RESUME_TEST_NOT_MC')
        configs=plan.chunks(frozen,8)
        with tempfile.TemporaryDirectory(prefix='dec_resume_control_') as temp:
            root=Path(temp);folder=root/'jobs'/configs[0]['chunk_id']
            save(folder/'config.json',configs[0])
            child=multiprocessing.get_context('spawn').Process(target=native_worker,
                args=(configs[0],str(folder),build,min(os.sched_getaffinity(0)),resource.RLIM_INFINITY))
            child.start();child.join();self.assertEqual(child.exitcode,0)
            self.assertTrue(completed(configs[0],folder,build))
            kept,missing=remaining(frozen,root,build)
            self.assertEqual([i for c in kept for i in c['trial_ids']],list(range(8)))
            self.assertEqual([i for c in missing for i in c['trial_ids']],list(range(8,16)))
            self.assertEqual(missing[0]['seeds'],configs[1]['seeds'])
            value=json.loads((folder/'result.json').read_text())
            value['completed_trial_ids']=[0]
            save(folder/'result.json',value)
            with self.assertRaises(AssertionError):remaining(frozen,root,build)

    def test_partial_chunks_never_silently_replayed(self):
        build=json.loads((BASE/'build/native/build_receipt.json').read_text())
        profile=dict(profiles(configuration())[0],M=64,N=32)
        config=plan.chunks(plan.make_plan('benchmark',[profile],1,'partial'))[0]
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp);save(folder/'config.json',config)
            self.assertFalse(completed(config,folder,build))
            (folder/'trials.jsonl.gz.partial').write_bytes(b'partial')
            with self.assertRaises(ValueError):completed(config,folder,build)

    def test_MODEL_worker_admission_uses_physical_availability(self):
        profile=dict(M=4096,N=4096,g=2,L=1)
        n,estimated,available=timing_workers(profile,63)
        self.assertGreaterEqual(n,1);self.assertLessEqual(n,63)
        self.assertGreater(estimated,0)
        actual=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))*1024
        self.assertLess(abs(available-actual),2*1024**3)

    def test_resume_bootstrap_unlimited_AS_and_63_CPU_affinity(self):
        original=BASE.parent/'runs/EXP-20261102-02_dec_small_group_confirmation/campaign_20261102T165449_993381+0900'
        source='''
import resource,os,json,sys
from pathlib import Path
from types import SimpleNamespace
from dec_resume import Continuation
c=Continuation(SimpleNamespace(resume=Path(sys.argv[1]),workers=63))
assert resource.getrlimit(resource.RLIMIT_AS)==(-1,-1)
assert len(os.sched_getaffinity(0))==63
assert c.manifest['aggregate_RAM_cap_bytes'] is None
assert c.manifest['per_worker_AS_cap_bytes'] is None
assert c.manifest['original_namespaces_and_fixed_n_preserved']
c.phase('resource_control_test',lambda: None,memory=1024)
assert c.phase_memory is None
c.guard_stop.set();c.guard.join()
print('BOOTSTRAP_PASS')
'''
        with tempfile.TemporaryDirectory(prefix='dec_bootstrap_control_') as temp:
            root=Path(temp)
            for name in ('manifest.json','config_snapshot.json','frozen_grid.json','source_hashes.json',
                         'build_receipt.json','independent_validation.json'):
                shutil.copyfile(original/name,root/name)
            save(root/'resource_changes/20261102_63_workers_unlimited_RAM/drained.json',dict(test_fixture=True))
            cp=subprocess.run([sys.executable,'-c',source,str(root)],capture_output=True,text=True)
            self.assertEqual(cp.returncode,0,cp.stdout+cp.stderr)
            self.assertIn('BOOTSTRAP_PASS',cp.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
