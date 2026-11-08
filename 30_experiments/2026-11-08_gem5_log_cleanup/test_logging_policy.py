"""Check quiet workloads and retained physical mapping evidence."""
import argparse
import importlib.util
from pathlib import Path
import tempfile
import unittest

BASE = Path(__file__).resolve().parent.parent/'2026-11-03_gem5_cimd_mat16_gemv'
spec = importlib.util.spec_from_file_location('quiet_native_driver', BASE/'gem5/native_driver.py')
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)


class LoggingPolicy(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.d = driver.Driver(argparse.Namespace(output=root/'out', cache=root/'cache',
            fixtures=root/'fixtures', build_jobs=1, debug_rowop=False, debug_hugepage=False))
        self.commands = []
        def command(name, argv, cwd, marker):
            out = self.d.out/name
            out.mkdir(exist_ok=True)
            self.commands.append(list(map(str, argv)))
            if '--debug-flags=HugePage' in self.commands[-1]:
                (out/'native_debug.log').write_text('0: HugePagePoolRange is [0x10000000-0x18000000]\n'
                    '1: Inserting entry for huge page vaddr=0x10000000,paddr=0x10000000\n'
                    + '2: Lookup for huge page at vaddr=0x10000100 served with paddr=0x10000000\n'*100)
            return out
        self.d.command = command

    def tearDown(self):
        self.temp.cleanup()

    def test_workload_has_no_trace_flags_or_file(self):
        out = self.d.native('gemv_fullrange_L1_P0_FULL', Path('/guest'), 'PASS', args=('--L', 1))
        self.assertFalse(any(a.startswith('--debug-') for a in self.commands[-1]))
        self.assertFalse((out/'native_debug.log').exists())
        self.assertEqual(self.commands[-1][-1], '/guest --L 1')

    def test_geometry_retains_mapping_and_drops_translation_trace(self):
        out = self.d.native('geometry_control', Path('/guest'), 'PASS')
        self.assertFalse((out/'native_debug.log').exists())
        text = (out/'allocator_mapping.log').read_text()
        self.assertIn('Inserting entry for huge page', text)
        self.assertNotIn('Lookup for huge page', text)
        self.assertLess((out/'allocator_mapping.log').stat().st_size, 256)

    def test_hugepage_is_explicit_diagnostic_opt_in(self):
        self.d.a.debug_hugepage = True
        self.d.native('gemv_diagnostic', Path('/guest'), 'PASS')
        self.assertIn('--debug-flags=HugePage', self.commands[-1])

    def test_rowop_is_explicit_diagnostic_opt_in(self):
        self.d.a.debug_rowop = True
        self.d.native('gemv_diagnostic', Path('/guest'), 'PASS')
        self.assertIn('--debug-flags=HugePage,RowOp', self.commands[-1])


if __name__ == '__main__':
    unittest.main()
