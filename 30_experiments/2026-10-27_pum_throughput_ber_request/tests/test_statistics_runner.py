import math
from pathlib import Path
import sys
import unittest
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from stats import cp_bounds,weighted_counts,direct_summary,missing_mass,binomial_pmf


class StatisticsTests(unittest.TestCase):
    def test_no_zero_width_boundary_interval(self):
        self.assertGreater(cp_bounds(0,100)[1],0)
        self.assertLess(cp_bounds(100,100)[0],1)
        self.assertAlmostEqual(cp_bounds(0,100,one_sided=True)[1],1-0.05**0.01)

    def test_cp_inverts_exact_binomial(self):
        for n in (1,2,10,50):
            for k in range(n+1):
                lo,hi=cp_bounds(k,n)
                if k:
                    self.assertAlmostEqual(sum(math.comb(n,j)*lo**j*(1-lo)**(n-j) for j in range(k,n+1)),0.025,places=10)
                if k<n:
                    self.assertAlmostEqual(sum(math.comb(n,j)*hi**j*(1-hi)**(n-j) for j in range(k+1)),0.025,places=10)

    def test_exact_small_binomial_against_fraction(self):
        for n in range(12):
            for k in range(n+1):
                self.assertAlmostEqual(binomial_pmf(n,0.25,k),float(Fraction(math.comb(n,k)*3**(n-k),4**n)),places=13)

    def test_missing_f_zero_not_assumed_success(self):
        result=weighted_counts(100,0,{1:dict(trials=10,exact_accepted=10,due=0,wrong_accepted=0)})
        self.assertEqual(result['tail_mass'],1)
        self.assertFalse(result['meets_99pct_success'])

    def test_missing_interior_gap_mass(self):
        n,p=20,0.1
        self.assertAlmostEqual(missing_mass(n,p,[0,2]),1-binomial_pmf(n,p,0)-binomial_pmf(n,p,2),places=12)

    def test_weighted_ci_and_partition(self):
        strata={f:dict(trials=100,exact_accepted=100 if f<2 else 0,due=0 if f<2 else 100,wrong_accepted=0) for f in range(4)}
        result=weighted_counts(3,0.2,strata)
        target=0.8**3+3*0.2*0.8**2
        self.assertAlmostEqual(result['exact_accepted_estimate_known_mass'],target)
        self.assertLess(result['exact_accepted_CI_low'],target)
        self.assertGreater(result['exact_accepted_CI_high'],target)
        self.assertGreater(result['wrong_accepted_CI_high'],0)
        self.assertEqual(result['tail_mass'],0)

    def test_conditional_numerator_denominator_not_success_rate(self):
        row=dict(trials=100,exact_accepted=90,due=10,wrong_accepted=0,prewrong_data=20,corrected_data_accepted=10)
        result=weighted_counts(0,0,{0:row})
        self.assertEqual(result['conditional_data_correction'],0.5)
        self.assertLess(result['conditional_data_correction_CI_low'],0.5)

    def test_correlated_checkpoint_counts_get_cluster_bound(self):
        row=dict(trials=10,exact_accepted=9,due=1,wrong_accepted=0,prewrong_data=20,corrected_data_accepted=10)
        result=weighted_counts(0,0,{0:row},checkpoint_cap=4)
        self.assertLess(result['conditional_data_correction_CI_low'],0.5)
        self.assertEqual(result['prewrong_data_CI_method'],'bounded_GEMV_cluster_Hoeffding_Bonferroni')
        result=direct_summary(row,checkpoint_cap=4)
        self.assertEqual(result['conditional_data_correction'],0.5)
        self.assertLess(result['conditional_data_correction_CI_low'],0.5)
        self.assertEqual(result['conditional_data_correction_CI_method'],'bounded_GEMV_cluster_Hoeffding')

    def test_invalid_partition_rejected(self):
        with self.assertRaises(ValueError):direct_summary(dict(trials=5,exact_accepted=5,due=1,wrong_accepted=0))


if __name__=='__main__':unittest.main()
