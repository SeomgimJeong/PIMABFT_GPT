import itertools
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pim import model
from pim.experiment import measure,run_job


class PIMTests(unittest.TestCase):
    def test_exact_G61_augmented_triple_independence(self):
        def determinant(a,b,c):
            return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
        self.assertTrue(all(determinant(*triple) for triple in itertools.combinations(model.columns(61),3)))

    def test_all_coordinate_singletons_and_pairs(self):
        h=model.columns(61)
        for j in range(64):
            for amount in (-2**37,-3,1,2**37):
                v=[0]*64;v[j]=amount
                got=model.decode(v,61)
                self.assertEqual(got,model.independent_decode(v,61))
                self.assertEqual(got[0],"CORRECTED")
                self.assertFalse(any(got[1]))
        for i,j in itertools.combinations(range(64),2):
            for a,b in ((-1,-1),(-1,1),(1,-1),(1,1)):
                v=[0]*64;v[i]=a;v[j]=b
                self.assertEqual(model.decode(v,61)[0],"DUE")

    def test_three_check_error_expected_miscorrection(self):
        v=[0]*61+[1,1,1]
        status,pub,_=model.decode(v,61)
        self.assertEqual(status,"CORRECTED")
        self.assertEqual(pub[0],1)
        self.assertFalse(any(model.syndrome(pub,61)))

    def test_source_and_partial_widths(self):
        self.assertEqual([r[2] for r in model.source_bounds()],[14,19,25])
        c=model.width_contract(64)
        self.assertEqual(c['accumulator_bits'],[22,27,32,38])
        self.assertEqual(c['product_bits'],[16,22,27,33])
        with self.assertRaises(ValueError):model.width_contract(64,32)
        for width in (8,14,19,22,25,32,38,64,80):
            for v in (0,1,-1,2**(width-1),2**width+1,-2**width-1):
                self.assertEqual(model.wrap(v,width),(v+2**(width-1))%2**width-2**(width-1))

    def test_measured_exposure_and_padding(self):
        a=measure(dict(M=61,K=64,panel='accumulator_iid'))
        self.assertEqual((a['N'],a['N_ref']),(92096,85888))
        s=measure(dict(M=61,K=64,panel='storage_iid'))
        self.assertEqual((s['N'],s['N_ref']),(34944,31232))
        tail=measure(dict(M=62,K=64,panel='storage_iid'))
        self.assertEqual(tail['N'],62*64*8+2*64*(14+19+25))
        self.assertEqual(tail['padding_data_rows'],60)
        self.assertFalse(tail['padding_exposed'])

    def test_fault_site_validation_and_sampler(self):
        rng=random.Random(2)
        for f in (0,1,7,100):
            s=model.sample_sites(100,'fixed_f',f,None,rng)
            self.assertEqual(len(s),f);self.assertEqual(len(set(s)),f)
        for f in (-1,101,1.5):
            with self.assertRaises(ValueError):model.sample_sites(100,'fixed_f',f,None,rng)
        self.assertEqual(model.sample_sites(10,'direct_mc',None,0,rng),[])
        self.assertEqual(model.sample_sites(10,'direct_mc',None,1,rng),list(range(10)))
        samples=[len(model.sample_sites(8,'direct_mc',None,.2,rng)) for _ in range(10000)]
        self.assertLess(abs(sum(samples)/len(samples)-1.6),.06)
        self.assertLess(abs(sum(f==0 for f in samples)/len(samples)-.8**8),.02)

    def test_healthy_extremes_and_tail(self):
        for m in (61,62,122):
            for fixture in ('dense','sparse90','alternating','one_hot','zero','basis'):
                prepared=model.prepare(m,16,fixture,20261027,'identity')
                result=model.execute(prepared,'accumulator_iid')
                self.assertEqual(result['exact_accepted'],1)
                self.assertEqual(result['overflow_updates'],0)
                self.assertEqual(result,model.execute(prepared,'accumulator_iid',independent=True))

    def test_accumulator_and_storage_single_events(self):
        rng=random.Random(27)
        for panel in ('accumulator_iid','storage_iid'):
            prepared=model.prepare(122,16,'dense',20261028,'permuted')
            n=prepared['N_accumulator' if panel=='accumulator_iid' else 'N_storage']
            for _ in range(64):
                sites=rng.sample(range(n),1)
                result=model.execute(prepared,panel,sites)
                self.assertEqual(result['exact_accepted'],1)
                self.assertEqual(result,model.execute(prepared,panel,sites,independent=True))
                self.assertLessEqual(result['corrected_data_accepted'],result['prewrong_data'])

    def test_every_dot_exposure_boundary_has_independent_location(self):
        prepared=model.prepare(61,4,'dense',20261027,'identity')
        for panel in ('accumulator_iid','storage_iid'):
            for dot in prepared['dots']:
                width=dot['accumulator_bits' if panel=='accumulator_iid' else 'source_bits']
                start=dot['accum_start' if panel=='accumulator_iid' else 'storage_start']
                sites=[start,start+4*width-1]
                actual=model.execute(prepared,panel,sites)
                expected=model.execute(prepared,panel,sites,independent=True)
                self.assertEqual(actual,expected)
                self.assertEqual(actual['exact_accepted'],1)

    def test_permanent_identity_all_lanes_and_six_modes(self):
        prepared=model.prepare(122,4,'alternating',1,'identity')
        for lane in range(64):
            for mode,bit in [('product_stuck0',0),('product_sign_inversion',0),
                ('accumulator_selected_bit_stuck0',0),('accumulator_selected_bit_stuck1',0),
                ('accumulator_selected_bit_stuck0',prepared['contract']['accumulator_bits'][0]-1),
                ('accumulator_selected_bit_stuck1',prepared['contract']['accumulator_bits'][0]-1)]:
                result=model.execute(prepared,'persistent_lane',lane=lane,mode=mode,bit=bit)
                self.assertEqual(result['exact_accepted'],1)
                self.assertTrue(all(g['Q_data']+g['Q_check']<=1 for g in result['groups']))
                self.assertEqual(result['updates'],128*4)
                self.assertEqual(result['resets'],128)

    def test_shared_checker_and_reused_owner_negative_controls(self):
        prepared=model.prepare(61,16,'basis',1,'shared_checker')
        result=model.execute(prepared,'persistent_lane',lane=63,mode='product_stuck0')
        self.assertEqual(result['wrong_accepted'],1)
        self.assertEqual(result['miscorrected_accepted'],1)
        self.assertEqual(result['groups'][0]['Q_check'],3)
        prepared=model.prepare(61,16,'zero',1,'time_reused')
        result=model.execute(prepared,'persistent_lane',lane=0,mode='accumulator_selected_bit_stuck1',bit=0)
        self.assertEqual(result['due'],1)
        self.assertEqual(result['groups'][0]['Q_data'],2)
        prepared=model.prepare(61,16,'basis',1,'shared_data_checker')
        result=model.execute(prepared,'persistent_lane',lane=0,mode='product_stuck0')
        self.assertEqual(result['wrong_accepted'],1)
        self.assertEqual(result['alarm'],0)
        self.assertEqual((result['groups'][0]['Q_data'],result['groups'][0]['Q_check']),(1,3))

    def test_storage_fixed_image_and_zero_operand_masking(self):
        prepared=model.prepare(61,4,'basis',1,'identity')
        # Flip a source coefficient on a term with x=0. The corrupted image is
        # captured once and remains corrupted on every read during this window.
        site=prepared['dots'][0]['storage_start']+8+7
        a=model.execute(prepared,'storage_iid',[site])
        b=model.execute(prepared,'storage_iid',[site])
        self.assertEqual(a,b)
        self.assertEqual(a['source_changed_words'],1)
        self.assertEqual(a['masked_codeword'],1)
        self.assertEqual(a['exact_accepted'],1)

    def test_job_repeatability_and_metric_denominators(self):
        spec=dict(M=122,K=4,seed=42,fixture='dense',family='fixed_f',f=2,panel='accumulator_iid',trials=7,independent_trials=7)
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            aa=run_job(spec,a);bb=run_job(spec,b)
            for key in ('elapsed_seconds',):aa.pop(key);bb.pop(key)
            self.assertEqual(aa,bb)
            self.assertEqual(aa['checkpoint_trials'],14)
            self.assertEqual(aa['checkpoint_cap'],2)
            self.assertEqual(aa['exact_accepted']+aa['due']+aa['wrong_accepted'],7)
            self.assertEqual(Path(a,'propagation.csv').read_bytes(),Path(b,'propagation.csv').read_bytes())
            self.assertEqual(json.loads(Path(a,'independent_validator_receipt.json').read_text())['trials'],7)
            self.assertLessEqual(aa['masked_codeword'],aa['injected_any'])
            self.assertLessEqual(aa['masked_checkpoints'],aa['injected_checkpoints'])
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):run_job(dict(spec,f=1000000),d)


if __name__=='__main__':
    unittest.main()
