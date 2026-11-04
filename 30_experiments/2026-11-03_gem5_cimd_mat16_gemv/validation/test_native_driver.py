"""Fail-closed artifact gates; these tests do not substitute for native runs."""
from __future__ import annotations
import argparse
import importlib.util
from pathlib import Path
import tempfile
import unittest

CAMPAIGN=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('piec_native_driver',CAMPAIGN/'gem5/native_driver.py')
driver=importlib.util.module_from_spec(spec);spec.loader.exec_module(driver)

class NativeArtifactGates(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.d=driver.Driver(argparse.Namespace(output=self.root/'out',cache=self.root/'cache',
            build_jobs=2,fixtures=self.root/'fixtures',debug_rowop=False))
    def tearDown(self):self.tmp.cleanup()
    def stats(self):
        values={name:0 for name in ('piecDrainOutstandingDataEvents','piecDrainReadEntries',
            'piecDrainWriteEntries','piecDrainInternalReadPending','piecDrainLedgerBalance')}
        values.update(piecDrainCommands=1,piecDrainChecks=1,piecEventCreated=1000,piecEventCompleted=998,
            piecEventPeak=1024,piecEventOutstanding=2)
        return {'system.mem_ctrl.dram.'+k:v for k,v in values.items()}
    def test_ACK_snapshot_accepts_later_background_but_rejects_imbalance(self):
        self.d.lifecycle_snapshot(self.d.out,self.stats(),255)
        for name in ('piecDrainOutstandingDataEvents','piecDrainReadEntries','piecDrainWriteEntries',
                     'piecDrainInternalReadPending','piecDrainLedgerBalance'):
            with self.subTest(name=name):
                invalid=self.stats();invalid['system.mem_ctrl.dram.'+name]=1
                with self.assertRaises(RuntimeError):self.d.lifecycle_snapshot(self.d.out,invalid,255)
                del invalid['system.mem_ctrl.dram.'+name]
                with self.assertRaises(RuntimeError):self.d.lifecycle_snapshot(self.d.out,invalid,255)
        invalid=self.stats();invalid['system.mem_ctrl.dram.piecEventPeak']=255
        with self.assertRaises(RuntimeError):self.d.lifecycle_snapshot(self.d.out,invalid,255)
        sixteen=self.stats();sixteen['system.mem_ctrl.dram.piecEventPeak']=65535
        sixteen['system.mem_ctrl.dram.piecEventCreated']=100000
        sixteen['system.mem_ctrl.dram.piecEventCompleted']=99998
        with self.assertRaises(RuntimeError):self.d.lifecycle_snapshot(self.d.out,sixteen,65535)
        sixteen['system.mem_ctrl.dram.piecEventPeak']=65536
        self.d.lifecycle_snapshot(self.d.out,sixteen,65535)
    def test_statistics_keep_exact_uint64_counters(self):
        path=self.root/'stats.txt';large=(1<<64)-1
        path.write_text('Begin Simulation Statistics\nread_events '+str(large)+'\nsimSeconds 0.002\nEnd Simulation Statistics\n')
        values=driver.stats_sections(path)[0]
        self.assertEqual(values['read_events'],large);self.assertIsInstance(values['read_events'],int)
    def test_changed_guest_control_invalidates_same_patch_qualification(self):
        driver.save(self.d.metadata/'native_validation.json',dict(patch_sha256=driver.digest(driver.PATCH),
            qualification_inputs={'guest_control':'old'}))
        self.d.qualification_inputs=lambda:{'guest_control':'new'}
        with self.assertRaises(driver.UnsupportedNative):self.d.require_native_controls()
    def test_changed_GEMV_header_invalidates_same_source_smoke(self):
        self.d.require_native_controls=lambda:{}
        self.d.qualification_inputs=lambda:{'controls':'same'}
        self.d.gemv_inputs=lambda:{'guest':'same','header':'new'}
        driver.save(self.d.metadata/'native_smoke.json',dict(patch_sha256=driver.digest(driver.PATCH),
            guest_source_sha256=driver.digest(CAMPAIGN/'workloads/piec_gemv.cpp'),
            qualification_inputs={'controls':'same'},gemv_inputs={'guest':'same','header':'old'}))
        with self.assertRaisesRegex(RuntimeError,'headers/config'):self.d.full()
    def test_binary_archive_preserves_previous_and_deduplicates(self):
        binary=self.root/'gem5.opt';binary.write_bytes(b'old immutable binary')
        first=self.d.archive_binary(binary,'previous');saved=Path(first['preserved']);inode=saved.stat().st_ino
        again=self.d.archive_binary(binary,'previous')
        self.assertEqual(again['preserved'],first['preserved']);self.assertEqual(saved.stat().st_ino,inode)
        binary.write_bytes(b'new replacement binary');second=self.d.archive_binary(binary,'replacement')
        self.assertNotEqual(second['sha256'],first['sha256']);self.assertEqual(saved.read_bytes(),b'old immutable binary')

if __name__=='__main__':unittest.main()
