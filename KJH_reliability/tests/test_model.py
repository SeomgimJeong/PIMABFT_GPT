"""Deterministic gates for the 59+5 model; no OPT dataset required."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from model import (ALPHA, DATA_LANES, CHECK_LIMBS, PHYSICAL_LANES, Prepared,
                   _faulty_accum, signed32,
                   binomial_weights, decode, evaluate, flip_int8, sample_bit_sites,
                   syndrome)


class SEC59Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(923)
        cls.W = rng.integers(-128, 128, (119, 128), dtype=np.int8)
        cls.x = rng.integers(-128, 128, 128, dtype=np.int8)
        cls.x[0] = 1
        cls.p = Prepared(cls.W, cls.x)

    def assert_fixed(self, result, name):
        self.assertEqual(result["CE"], int(name == "CE"), result)
        self.assertEqual(result["DUE"], int(name == "DUE"), result)
        self.assertEqual(result["SDC"], int(name == "SDC"), result)
        self.assertEqual(
            result["clean"] + result["CE"] + result["DUE"] + result["SDC"],
            result["total_checkpoints"])

    def test_layout_and_check_limb_width(self):
        self.assertEqual(DATA_LANES, 59)
        self.assertEqual(CHECK_LIMBS, (2, 3))
        self.assertEqual(PHYSICAL_LANES, 64)
        self.assertEqual(self.p.G, 3)
        self.p.check_all_segments((64, 128))

    def test_fault_free(self):
        for L in (64, 128):
            row = evaluate(self.p, L)
            self.assertEqual(row["CE"], 0)
            self.assertEqual(row["DUE"], 0)
            self.assertEqual(row["SDC"], 0)
            self.assertTrue(row["corrected_output_exact"])

    def test_one_computation_fault_any_data_lane(self):
        for local in (0, 29, 58):
            for L in (64, 128):
                site = (((local * self.p.U) + 0) * 32) + 5
                row = evaluate(self.p, L, compute_sites=(site,))
                self.assert_fixed(row, "CE")
                self.assertTrue(row["corrected_output_exact"])

    def test_one_computation_fault_any_checksum_limb(self):
        for lane in range(59, 64):
            site = (((lane * self.p.U) + 0) * 32) + 3
            row = evaluate(self.p, 64, compute_sites=(site,))
            self.assert_fixed(row, "CE")

    def test_W_storage_fault_before_MAC(self):
        old, new = int(self.W[0, 0]), flip_int8(self.W[0, 0], 0)
        self.assertNotEqual(old, new)
        site = ((0 * self.p.N + 0) * 8) + 0
        for L in (64, 128):
            row = evaluate(self.p, L, storage_sites=(site,))
            self.assert_fixed(row, "CE")
            self.assertEqual(row["storage_bit_faults"], 1)
            self.assertEqual(row["compute_bit_faults"], 0)

    def test_checksum_error_and_W_fault_two_logical_symbols(self):
        storage = ((0 * self.p.N + 0) * 8) + 0
        checksum = (((59 * self.p.U) + 0) * 32) + 2
        row = evaluate(self.p, 64, (storage,), (checksum,))
        self.assertEqual(sum(row[k] for k in ("CE", "DUE", "SDC", "clean")), row["total_checkpoints"])
        self.assertNotEqual(row["compute_bit_faults"], 0)

    def test_data_syndrome_and_checker_only_correction(self):
        clean = np.zeros(DATA_LANES, dtype=np.int64)
        checks = np.asarray([0, 0], dtype=np.int64)
        for index in range(DATA_LANES):
            damaged = clean.copy()
            damaged[index] = 123456789
            state, d, c = decode(damaged, checks)
            self.assertEqual(state, "PATCHED")
            self.assertTrue(np.array_equal(d, clean))
            self.assertTrue(np.array_equal(c, checks))
        for index in range(2):
            corrupted_checks = checks.copy()
            corrupted_checks[index] = 4321
            state, d, c = decode(clean, corrupted_checks)
            self.assertEqual(state, "PATCHED")
            self.assertTrue(np.array_equal(d, clean))
            self.assertTrue(np.array_equal(c, checks))

    def test_two_symbol_alias_causes_miscorrection(self):
        damaged = np.zeros(DATA_LANES, dtype=np.int64)
        damaged[ALPHA.index(-1)] = 5
        damaged[ALPHA.index(1)] = 5
        self.assertEqual(syndrome(damaged, (0, 0)), (10, 0))
        state, d, c = decode(damaged, (0, 0))
        self.assertEqual(state, "PATCHED")
        self.assertTrue(np.any(d))  # SEC cannot guarantee DED
        self.assertEqual(int(c[0]), 10)

    def test_two_symbol_uncorrectable(self):
        damaged = np.zeros(DATA_LANES, dtype=np.int64)
        damaged[ALPHA.index(-29)] = 1
        damaged[ALPHA.index(30)] = -2
        self.assertEqual(decode(damaged, (0, 0))[0], "DUE")

    def test_three_symbol_undetected(self):
        damaged = np.zeros(DATA_LANES, dtype=np.int64)
        damaged[ALPHA.index(-29)] = 1
        damaged[ALPHA.index(-28)] = -2
        damaged[ALPHA.index(-27)] = 1
        self.assertEqual(syndrome(damaged, (0, 0)), (0, 0))
        self.assertEqual(decode(damaged, (0, 0))[0], "CLEAN")

    def test_probability_distribution_and_sampled_sites(self):
        n = self.p.compute_bit_sites
        weights, tail = binomial_weights(n, 1e-6)
        self.assertLessEqual(tail, 1e-12)
        self.assertAlmostEqual(sum(weights), 1.0)
        rng = np.random.default_rng(135)
        choices = sample_bit_sites(rng, n, 5)
        self.assertEqual(len(set(choices)), 5)

    def test_out_of_bounds_and_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(self.p, 60)
        with self.assertRaises(ValueError):
            evaluate(self.p, 64, storage_sites=(0, 0))
        with self.assertRaises(ValueError):
            evaluate(self.p, 64, compute_sites=(self.p.compute_bit_sites,))

    def test_sparse_ACC32_replay_matches_literal_updates(self):
        rng = np.random.default_rng(442)
        channel = 61  # the first C1 base-128 limb
        for _ in range(32):
            deltas = {int(u): int(v) for u, v in zip(
                rng.choice(self.p.U, size=4, replace=False),
                rng.integers(-2000, 2000, size=4))}
            masks = {int(u): 1 << int(bit) for u, bit in zip(
                rng.choice(self.p.U, size=5, replace=False),
                rng.integers(0, 32, size=5))}
            state = 0
            for u in range(self.p.U):
                state = (state + int(self.p.blocks[channel, u]) + deltas.get(u, 0)) & ((1 << 32) - 1)
                state ^= masks.get(u, 0)
            fast = _faulty_accum(self.p, channel, 0, self.p.U, deltas, masks)
            self.assertEqual(fast, signed32(state))


if __name__ == "__main__":
    unittest.main()
