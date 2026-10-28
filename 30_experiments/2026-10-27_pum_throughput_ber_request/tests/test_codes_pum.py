import itertools
import json
from fractions import Fraction
from pathlib import Path
import random
import sys
import tempfile
import unittest

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"src"))
from codes import exact
from codes import systematic_rs as rs
from pum.primitive_rows import DestructiveRows,dot_counts
from pum import experiment


def rational_solution(h,s,support):
    """Independent Gauss-Jordan over all augmented equations."""
    width=len(support)
    rows=[[Fraction(h[j][a]) for j in support]+[Fraction(s[a])] for a in range(len(s))]
    pivot=0
    for column in range(width):
        selected=next((i for i in range(pivot,len(rows)) if rows[i][column]),None)
        if selected is None:
            return None
        rows[pivot],rows[selected]=rows[selected],rows[pivot]
        factor=rows[pivot][column]
        rows[pivot]=[v/factor for v in rows[pivot]]
        for i in range(len(rows)):
            if i!=pivot and rows[i][column]:
                factor=rows[i][column]
                rows[i]=[a-factor*b for a,b in zip(rows[i],rows[pivot])]
        pivot+=1
    if any(all(v==0 for v in row[:-1]) and row[-1]!=0 for row in rows):
        return None
    return [rows[i][-1] for i in range(width)]


class CodeTests(unittest.TestCase):
    def test_all_G4_supported_error_locations_all_strengths(self):
        for t in range(1,5):
            g,r=4,2*t
            gold=exact.encode([-123,0,127,91],r)
            h=exact.columns(g,r)
            for size in range(1,t+1):
                for locations in itertools.combinations(range(g+r),size):
                    for sign in (-1,1):
                        bad=gold[:]
                        for n,site in enumerate(locations):
                            bad[site]+=sign*(n+1)*((1<<67)+3)
                        state,published,found=exact.decode(bad,g,r,t)
                        self.assertEqual(state,"CORRECTED")
                        self.assertEqual(published,gold)
                        solved=rational_solution(h,exact.syndrome(bad,g,r),locations)
                        self.assertEqual(solved,[Fraction(bad[j]-gold[j]) for j in locations])

    def test_G8_all_strengths_random_supported_errors(self):
        rng=random.Random(20261027)
        for t in range(1,5):
            gold=exact.encode([rng.randrange(-100000,100000) for _ in range(8)],2*t)
            for _ in range(64):
                bad=gold[:]
                for j in rng.sample(range(len(gold)),rng.randint(1,t)):
                    bad[j]+=rng.choice((-1,1))*rng.randint(1,100000)
                self.assertEqual(exact.decode(bad,8,2*t,t)[1],gold)

    def test_G4_exact_maximal_minor_independence(self):
        for t in range(1,5):
            receipt=exact.proof_receipt(4,2*t,t)
            self.assertGreater(receipt["exact_minors_checked"],0)

    def test_clean_cancellation_and_outside_codeword_alias(self):
        for t in range(1,5):
            g,r=4,2*t
            clean=exact.encode([0]*g,r)
            # A different valid codeword is an r+1-symbol coherent escape.
            bad=exact.encode([1,0,0,0],r)
            state,pub,locations=exact.decode(bad,g,r,t)
            self.assertEqual(state,"PASS")
            self.assertNotEqual(pub,clean)
            self.assertEqual(sum(a!=b for a,b in zip(bad,clean)),r+1)
            self.assertFalse(locations)

    def test_extra_reject_parity_rejects_t_plus_one(self):
        rng=random.Random(123)
        for t in range(1,5):
            g,r=4,2*t+1
            clean=exact.encode([11,-7,0,15],r)
            for _ in range(24):
                received=clean[:]
                for j in rng.sample(range(g+r),t+1):
                    received[j]+=rng.choice((-17,-1,2,1001))
                self.assertEqual(exact.decode(received,g,r,t)[0],"DUE")

    def test_malformed_and_unbounded_decoder_are_rejected(self):
        with self.assertRaises(ValueError):
            exact.decode([1,2],4,2,1)
        with self.assertRaises(ValueError):
            exact.support_solvers(64,8,4)


class PrimitiveTests(unittest.TestCase):
    def test_majority_fault_is_one_consistent_three_row_write(self):
        for original in itertools.product((0,1),repeat=3):
            machine=DestructiveRows((0,),keep_trace=True)
            ids=[machine.put(v) for v in original]
            key=machine.majority(*ids)
            sensed=1-int(sum(original)>=2)
            self.assertEqual([machine.rows[j] for j in ids],[sensed]*3)
            self.assertEqual(machine.rows[key],sensed)
            self.assertEqual(machine.counts["MAJ"],1)

    def test_full_adder_truth_table_and_exact_counts(self):
        for a,b,c in itertools.product((0,1),repeat=3):
            machine=DestructiveRows()
            result,carry=machine.full_adder(*[machine.put(v) for v in (a,b,c)])
            self.assertEqual(machine.rows[result]+2*machine.rows[carry],a+b+c)
            self.assertEqual(machine.counts["MAJ"],3)
            self.assertEqual(machine.counts["NOT"],2)
            self.assertEqual(machine.counts["COPY"],8)

    def test_signed_full_width_product_and_carry(self):
        for bits in (8,16,24):
            for coefficient in (-(1<<(bits-1)),-1,0,1,(1<<(bits-1))-1):
                for x in (-128,-1,0,1,127):
                    machine=DestructiveRows()
                    observed=machine.dot([coefficient]*2,[x,x],bits)
                    self.assertEqual(observed,2*coefficient*x)
                    for name in ("MAJ","COPY","NOT"):
                        self.assertEqual(machine.counts[name],dot_counts(bits,2)[name])

    def test_compiled_interpreter_matches_independent_python_state(self):
        binary,_=experiment.build()
        rng=random.Random(123)
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            (folder/"input.txt").write_text("1\n8 0 0 3\n-128 127 -35\n-128 -1 127\n")
            n=dot_counts(8,3)["MAJ"]
            faults=[[],*[sorted(rng.sample(range(n),f)) for f in range(1,11)]]
            results,_=experiment._run_kernel(binary,folder,faults,folder)
            for sites,row in zip(faults,results):
                machine=DestructiveRows(sites)
                self.assertEqual(row["observed"],[machine.dot([-128,127,-35],[-128,-1,127],8)])
                for name in ("MAJ","COPY","NOT","INIT"):
                    self.assertEqual(row[name],machine.counts[name])

    def test_compiled_above64bit_and_UBSAN(self):
        binary,meta=experiment.build(sanitized=True)
        self.assertIn("-fsanitize=undefined",meta["command"])
        for bits in (8,73,100):
            coefficient=-(1<<(bits-1))
            with tempfile.TemporaryDirectory() as temporary:
                folder=Path(temporary)
                (folder/"input.txt").write_text(f"1\n{bits} 0 0 2\n{coefficient} {coefficient}\n-128 -128\n")
                rows,_=experiment._run_kernel(binary,folder,[[]],folder)
                self.assertEqual(rows[0]["observed"],[2*coefficient*-128])

    def test_measure_uniform_padding_and_M0(self):
        base=dict(G=4,K=16,m=4,seed=20261027)
        m0=experiment.measure(dict(base,scheme="M0"))
        previous=m0["N"]
        for t in range(1,5):
            measurement=experiment.measure(dict(base,t=t,uniform_source_width=True))
            self.assertGreater(measurement["N"],previous)
            previous=measurement["N"]
            width=max(measurement["source_signed_bits"])
            expected=(4+2*t)*4*dot_counts(width,4)["MAJ"]
            self.assertEqual(measurement["N"],expected)

    def test_one_actual_MAJ_fault_restores_for_every_strength(self):
        with tempfile.TemporaryDirectory() as temporary:
            for t in range(1,5):
                result=experiment.run_job(dict(G=4,K=16,m=4,t=t,f=1,trials=64,trace_limit=0,
                                               uniform_source_width=True,seed=20261028),Path(temporary)/str(t))
                self.assertEqual(result["counts"]["exact_accepted"],64)
                self.assertEqual(result["counts"]["DUE"],0)
                self.assertEqual(result["counts"]["wrong_accepted"],0)
                self.assertTrue(all(r["Q_data"]+r["Q_check"]<=1 for r in result["q_histogram"]))
                self.assertEqual(json.loads((Path(temporary)/str(t)/"trial_witnesses.json").read_text()),[])

    def test_chunk_offsets_preserve_actual_fault_samples(self):
        spec=dict(G=4,K=16,m=4,t=4,f=8,seed=20261027,uniform_source_width=True)
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            whole=experiment.run_job(dict(spec,trials=8),folder/"whole")
            left=experiment.run_job(dict(spec,trials=4),folder/"left")
            right=experiment.run_job(dict(spec,trials=4,trial_offset=4),folder/"right")
            for key in whole["counts"]:
                self.assertEqual(whole["counts"][key],left["counts"][key]+right["counts"][key])
            observations=json.loads((folder/"whole/trial_witnesses.json").read_text())
            combined=json.loads((folder/"left/trial_witnesses.json").read_text())+json.loads((folder/"right/trial_witnesses.json").read_text())
            self.assertEqual(observations,combined)

    def test_clean_uniform_padding_changes_cost_not_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            for t in range(1,5):
                spec=dict(G=8,K=16,m=4,t=t,f=0,trials=1)
                mixed=experiment.run_job(dict(spec,uniform_source_width=False),folder/f"mixed{t}")
                padded=experiment.run_job(dict(spec,uniform_source_width=True),folder/f"padded{t}")
                self.assertEqual(mixed["counts"]["exact_accepted"],1)
                self.assertEqual(padded["counts"]["exact_accepted"],1)
                self.assertGreater(padded["N"],mixed["N"])


class ScalableAlternativeTests(unittest.TestCase):
    def test_integer_systematic_code_and_exact_rank(self):
        for g in (4,8,16,64):
            for t in range(1,5):
                data=list(range(-g//2,g//2))
                encoded=rs.encode(data,2*t)
                self.assertFalse(any(rs.syndrome(encoded,g,2*t)))
                self.assertEqual(rs.decode(encoded,g,2*t,t)[1],encoded)
        # An exact independent determinant check on all maximal H minors.
        for t in range(1,5):
            r=2*t
            h=list(zip(*rs.coefficients(4,r)))+[tuple(-int(a==j) for a in range(r)) for j in range(r)]
            for chosen in itertools.combinations(range(4+r),r):
                self.assertNotEqual(exact.determinant([[h[j][a] for j in chosen] for a in range(r)]),0)

    def test_exact_integer_BM_matches_independent_support_solution(self):
        rng=random.Random(678)
        for g in (4,8,16,32,64):
            for t in range(1,5):
                r=2*t
                data=[rng.randrange(-1000000,1000000) for _ in range(g)]
                gold=rs.encode(data,r)
                h=list(zip(*rs.coefficients(g,r)))+[tuple(-int(a==j) for a in range(r)) for j in range(r)]
                for _ in range(32):
                    locations=rng.sample(range(g+r),rng.randint(1,t))
                    bad=gold[:]
                    for j in locations:
                        bad[j]+=rng.choice((-1,1))*rng.randrange(1,1<<130)
                    state,published,found=rs.decode(bad,g,r,t)
                    self.assertEqual(state,"CORRECTED")
                    self.assertEqual(published,gold)
                    ordinary=[sum(h[j][a]*bad[j] for j in range(g+r)) for a in range(r)]
                    independent=rational_solution(h,ordinary,locations)
                    self.assertEqual(independent,[Fraction(bad[j]-gold[j]) for j in locations])

    def test_extra_equation_rejects_tplus1_and_prefix_cancellation(self):
        rng=random.Random(991)
        for t in range(1,5):
            g,r=16,2*t+1
            gold=rs.encode([0]*g,r)
            for _ in range(24):
                bad=gold[:]
                for j in rng.sample(range(g+r),t+1):
                    bad[j]=rng.choice((-7,-1,1,19))
                self.assertEqual(rs.decode(bad,g,r,t)[0],"DUE")
        g,r,t=8,4,2
        gold=rs.encode([0]*g,r)
        bad=gold[:]
        bad[0]=rs.weights(g+r)[1]
        bad[1]=-rs.weights(g+r)[0]
        self.assertEqual(rs.syndrome(bad,g,r)[0],0)
        self.assertEqual(rs.decode(bad,g,r,t)[1],gold)

    def test_large_G_probability_alternative_executes_and_is_labeled(self):
        with tempfile.TemporaryDirectory() as temporary:
            result=experiment.run_job(dict(G=16,K=16,m=4,t=4,code_family="systematic_rs_integer",uniform_source_width=True,
                                           trials=2,f=3,seed=20261027),temporary)
            self.assertEqual(result["code_family"],"systematic_rs_integer")
            self.assertEqual(result["trials"],2)
            self.assertEqual(result["counts"]["exact_accepted"],2)


if __name__=="__main__":
    unittest.main()
