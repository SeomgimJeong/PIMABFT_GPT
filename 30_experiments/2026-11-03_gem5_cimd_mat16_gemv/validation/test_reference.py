"""Independent source/primitive/protocol controls; no main MC or gem5 launch."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from piec_fixture import generate,validate
from piec_reference import arithmetic
from piec_layout import validate_layout,encode,decode,RowArena
from piec_dag import build,validate_dags
from piec_checkpoint import validate_protocol,simulate,Request

class ReferenceTests(unittest.TestCase):
    def test_exhaustive_AP_AAP_signed_products_and_wide_add(self):
        with tempfile.TemporaryDirectory() as t:
            result=arithmetic(Path(t))
            self.assertEqual(result['status'],'PASS_ACTUAL_AP_AAP_INTERPRETER_ARITHMETIC')
            self.assertEqual(result['programs'][0]['cases'],65536)
            self.assertFalse(result['native_gem5'])

    def test_portable_inputs_reference_and_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            first=Path(t)/'first';second=Path(t)/'second'
            a=generate(first,5,17,'tail',123);b=generate(second,5,17,'tail',123)
            self.assertEqual(a['files'],b['files'])
            self.assertEqual(validate(first)['M'],5)
            p=first/'W.i8';data=bytearray(p.read_bytes());data[0]^=1;p.write_bytes(data)
            with self.assertRaises(AssertionError):validate(first)

    def test_layout_allocator_masks_and_owned_lifetime(self):
        result=validate_layout();self.assertFalse(result['physical_address_execution_qualified'])
        self.assertEqual(result['geometry']['subarray_bytes'],8*1024**2)
        with self.assertRaises(AssertionError):encode(1024,0,0,0)

    def test_full_DAG_hashes_and_independent_dot(self):
        result=validate_dags(ROOT)
        self.assertEqual([p['checkpoint_nodes_entire_GEMV'] for p in result['plans']], [2096128,1047552,699392])
        self.assertEqual(build(4096,12)[1],(0,4096))

    def test_finite_protocol_HOL_ACK_raw_and_epoch(self):
        result=validate_protocol();self.assertEqual(result['HOL']['peak_ring'],16)
        self.assertGreater(result['HOL']['HOL_cycles'],0)
        with self.assertRaises(ValueError):simulate([Request('self',children=('self',))])

if __name__=='__main__':unittest.main(verbosity=2)
