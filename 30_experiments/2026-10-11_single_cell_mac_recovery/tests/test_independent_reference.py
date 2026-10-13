"""Meaningful model boundaries, validator tamper checks and runner resource tests."""
import copy
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest import mock

COMMON = Path(__file__).resolve().parents[1] / "src/common"
sys.path.insert(0, str(COMMON))
import validate as reference
import settings
import fixtures
import runner


def receipt_from_reference(candidate="R4_N16", mode="product_zero", owner=0):
    W = [[3], [-1], [0], [0], [2], [5], [-2], [1]]
    fault = {"owner": owner, "mode": mode, "dot": -1, "k": -1}
    observed = reference.mac_reference(candidate, W, [1], fault)
    published = [reference.recover_word(v, 4, "direct", 1)[1] for v in observed["observed_groups"]]
    graph = observed["graph"]
    return {"K": 1, "W": W, "x": [1], "candidate": candidate,
            "method": "direct", "fault": fault, "certified": True,
            "observed_groups": observed["observed_groups"], "golden_groups": observed["golden_groups"],
            "syndrome": observed["syndrome"], "published_groups": published, "status": "CORRECTED",
            "data_correct": True, "augmented_correct": True, "storage_writes": 0,
            "cost": {"products": len(graph), "resets": len(graph), "returns": len(graph),
                     "updates": len(graph), "row_dispatches": len(graph),
                     "consumed_operand_bytes": 16, "consumed_x_bytes": len(graph)}}


def clean_cell_receipt():
    image = [[2], [0], [0], [0], [2], [2]]
    events = [["read", 0, row, 0, 1 if row < 4 else 2, values[0]] for row, values in enumerate(image)]
    outputs = [row[0] for row in image]
    events += [{"event": "compute", "kind": "task", "outputs": outputs, "x": [1]},
               {"event": "publication", "outputs": outputs}]
    for _ in range(3):
        events.append(["read", 4, 0, 0, 1, 2])
    return {"K": 1, "W": [2, 0, 0, 0], "R": [2, 2], "x": [1],
            "method": "M0", "mac": "none", "scenario": "clean", "granularity": "word",
            "target": {"row": 0, "column": 0, "bit": 0, "direction": 0},
            "observed_W": [2, 0, 0, 0], "observed_R": [2, 2],
            "final_W": [2, 0, 0, 0], "final_R": [2, 2], "writes": [], "events": events,
            "published_outputs": [outputs], "publication_inputs": [[1]], "outcome": "ACCEPTED",
            "accepted_wrong": False, "storage_damaged": False, "read_bytes": 11, "write_bytes": 0,
            "retry_performed": 0}


class ArithmeticAndOwnershipTests(unittest.TestCase):
    def test_raw_signed8_complete_direction_semantics(self):
        for raw in range(256):
            value = reference.signed(raw, 8)
            for bit in range(8):
                for direction in (0, 1):
                    exposed = reference.force_bit(value, 8, bit, direction)
                    expected = (raw | (1 << bit)) if direction else (raw & ~(1 << bit))
                    self.assertEqual(exposed, reference.signed(expected, 8))
                    self.assertEqual(reference.force_bit(exposed, 8, bit, direction), exposed)
                    self.assertEqual(exposed != value, ((raw >> bit) & 1) != direction)

    def test_sign_bit_reconstruction_and_recurrence_not_xor(self):
        for raw_value in (-128, -1, 0, 127):
            W = [[raw_value], [7], [-3], [0]]
            column = [row[0] for row in W + reference.encode(W)]
            for row in range(6):
                bits = 8 if row < 4 else 16
                for bit in range(bits):
                    for direction in (0, 1):
                        damaged = column[:]
                        damaged[row] = reference.force_bit(column[row], bits, bit, direction)
                        if damaged == column:
                            self.assertIsNone(reference.audit_column(damaged))
                        else:
                            d = reference.audit_column(damaged)
                            self.assertEqual((d["row"], d["bit"], d["after"]), (row, bit, column[row]))
                            self.assertEqual(reference.force_bit(damaged[row], bits, bit, direction), damaged[row])
                            self.assertEqual(reference.force_bit(d["after"], bits, bit, direction), damaged[row])

    def test_every_H_pair_and_unsafe_full_graph_rank(self):
        for g in (2, 4):
            h = reference.H(g)
            for a, b in itertools.combinations(range(g + 2), 2):
                self.assertEqual(reference.rank([[row[a], row[b]] for row in h]), 2)
        for candidate in ("R4_N16", "R4_P8", "L2_N16", "L2_P8", "F4"):
            certificate = reference.support_certificate(candidate)
            self.assertTrue(certificate["valid"])
            self.assertTrue(all(len(s) <= 1 for group in certificate["supports"] for s in group))
        for candidate in ("B4_N16", "R4_P8_LEAK", "SHARED_RECOMBINER", "F4_PRIMARY_REUSE", "F4_PARTIAL_REUSE"):
            self.assertFalse(reference.support_certificate(candidate)["valid"])
        shared = reference.support_certificate("SHARED_RECOMBINER")
        self.assertEqual(shared["supports"][0][0], [0, 4, 5])
        self.assertTrue(any(f["rank"] < len(f["union"]) for f in shared["failures"]))

    def test_negative_controls_are_reproduced_not_declared_safe(self):
        W = [[3], [-1], [0], [0], [0], [0], [0], [0]]
        ref = reference.mac_reference("B4_N16", W, [1], {"owner": 0, "mode": "product_zero"})
        self.assertEqual(ref["observed_groups"][0], [0, -1, 0, 0, 0, 1])
        self.assertEqual(reference.syndrome(ref["observed_groups"][0], 4), [-1, -3])
        self.assertEqual(reference.recover_word(ref["observed_groups"][0], 4)[1], [0, -1, 1, 0, 0, 1])
        W = [[1]] + [[0] for _ in range(7)]
        leak = reference.mac_reference("R4_P8_LEAK", W, [1], {"owner": 4, "mode": "product_zero"})
        self.assertEqual(reference.recover_word(leak["observed_groups"][0], 4)[1], [0] * 6)
        shared = reference.mac_reference("SHARED_RECOMBINER", W, [1], {"owner": 0, "mode": "acc_bit0_stuck0"})
        self.assertEqual(shared["observed_groups"][0], [0] * 6)
        self.assertEqual(reference.syndrome(shared["observed_groups"][0], 4), [0, 0])

    def test_secondary_two_cell_boundary_is_not_one_bit_authority(self):
        observed = [4, 2, 2, 0, 6, 10]
        d = reference.audit_column(observed)
        self.assertEqual((d["row"], d["after"]), (1, 0))
        bad = observed[:]
        bad[d["row"]] = d["after"]
        self.assertEqual(reference.syndrome(bad, 4), [0, 0])
        self.assertNotEqual(bad, [0, 2, 2, 0, 4, 10])

    def test_d2_all_owner_zero_one_two_disagreements(self):
        for pu in range(2):
            for lane in range(4):
                owner = 4 * pu + lane
                for wanted in (0, 1, 2):
                    W = [[0] for _ in range(8)]
                    affected_rows = [4 * pu + lane, 4 * pu + (lane - 1) % 4]
                    for row in affected_rows[:wanted]:
                        W[row] = [1]
                    result = reference.mac_reference("D2", W, [1], {"owner": owner, "mode": "product_zero"})
                    self.assertEqual(result["published_rows"], result["golden_rows"])
                    self.assertEqual(len(result["selections"][pu]["disagreements"]), wanted)
                    if wanted == 1:
                        detail = result["selections"][pu]
                        self.assertNotIn(detail["recovery_owner"] - 4 * pu, detail["suspect_sets"][0])
                        self.assertEqual(result["products"], 17)
                    elif wanted == 2:
                        self.assertEqual(result["selections"][pu]["excluded_owner"], owner)
        # A reset leaves a persistent accumulator defect active.
        self.assertEqual(reference.dot_reference([0], [1], 0, 0, {"owner": 0, "mode": "acc_bit30_stuck1"})[0], 1 << 30)
        self.assertEqual(reference.dot_reference([0], [1], 0, 1, {"owner": 0, "mode": "acc_bit30_stuck1"})[0], 1 << 30)

    def test_transient_is_one_actual_product_not_every_dot(self):
        W = [[1] for _ in range(8)]
        result = reference.mac_reference("R4_N16", W, [1], {"owner": 0, "mode": "product_sign", "dot": 0, "k": 0})
        # Owner0 also computes group1 z0; that independent dot remains clean.
        self.assertEqual(result["observed_groups"][0][0], -1)
        self.assertEqual(result["observed_groups"][1][4], 4)


class ValidatorTamperTests(unittest.TestCase):
    def test_mac_changed_observation_and_wrong_reconstruction_rejected(self):
        original = receipt_from_reference()
        self.assertGreater(reference.validate_mac_case(original), 0)
        for field in ("observed_groups", "published_groups"):
            damaged = copy.deepcopy(original)
            damaged[field][0][0] += 1
            with self.assertRaises(reference.ValidationError):
                reference.validate_mac_case(damaged)
        damaged = copy.deepcopy(original)
        damaged["cost"]["products"] -= 1
        with self.assertRaises(reference.ValidationError):
            reference.validate_mac_case(damaged)

    def test_cell_reads_costs_outputs_and_write_authority_rejected(self):
        original = clean_cell_receipt()
        self.assertGreater(reference.validate_cell_case(original), 0)
        damaged = copy.deepcopy(original)
        damaged["events"][0][-1] = 3
        with self.assertRaises(reference.ValidationError):
            reference.validate_cell_case(damaged)
        damaged = copy.deepcopy(original)
        damaged["read_bytes"] -= 1
        with self.assertRaises(reference.ValidationError):
            reference.validate_cell_case(damaged)
        damaged = copy.deepcopy(original)
        damaged["published_outputs"][0][0] += 1
        with self.assertRaises(reference.ValidationError):
            reference.validate_cell_case(damaged)
        damaged = copy.deepcopy(original)
        damaged["writes"] = [{"row": 0, "column": 0, "before": 2, "after": 0}]
        with self.assertRaises(reference.ValidationError):
            reference.validate_cell_case(damaged)


class FixtureAndRunnerTests(unittest.TestCase):
    def test_all_fixed_splitmix_pilot_fixtures_match_independent_stream(self):
        for seed in range(20261012, 20261017):
            for family in ("U", "O", "H"):
                W, x = reference.splitmix_fixture(seed, family)
                actual = fixtures.mac_fixture(seed, family)
                self.assertEqual((actual["W"], actual["x"]), (W, x))
        one_hot = fixtures.mac_fixture(20261012, "O")
        self.assertEqual(sum(v != 0 for v in one_hot["x"]), 1)

    def test_cell_followup_random_seed_and_coordinate_stream(self):
        for seed in range(20261011, 20261016):
            for index in (0, 1):
                prefix = f"EXP-20261011-01|fixture|{seed}|{index}"
                rnd = random.Random(int.from_bytes(hashlib.sha256(prefix.encode()).digest(), "big"))
                W = [[rnd.randrange(-128, 128) for _ in range(128)] for _ in range(4)]
                x = [rnd.randrange(-128, 128) for _ in range(128)]
                selector = random.Random(int.from_bytes(hashlib.sha256((prefix + "|locations").encode()).digest(), "big"))
                locations = selector.sample(range(8192), 128)
                actual = fixtures.cell_fixture(seed, index)
                self.assertEqual((actual["W"], actual["x"], actual["locations"]), (W, x, locations))
                self.assertEqual(len(set(locations)), 128)

    def test_core_config_auto_missing_invalid_and_hard_cap(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "cores.txt"
            with mock.patch.object(settings, "available_cpus", return_value=64):
                self.assertEqual(settings.worker_settings(path, jobs=15)["actual_worker_limit"], 4)
                path.write_text("# empty uses auto\n")
                self.assertEqual(settings.worker_settings(path, jobs=15)["configured_processes"], 63)
                path.write_text("2\n")
                self.assertEqual(settings.worker_settings(path, jobs=15)["actual_worker_limit"], 2)
                self.assertEqual(settings.worker_settings(path, requested=1, jobs=15)["actual_worker_limit"], 1)
                for value in ("0", "-1", "2\n3", "4.0", "4junk"):
                    path.write_text(value)
                    with self.assertRaises(ValueError):
                        settings.worker_settings(path, jobs=15)
            path.write_text("")
            with mock.patch.object(settings, "available_cpus", return_value=1):
                self.assertEqual(settings.worker_settings(path, jobs=15)["actual_worker_limit"], 1)

    def test_failed_child_is_logged_and_timeout_reaps_process_group(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            control = runner.Controller()
            with self.assertRaises(runner.ExecutionError):
                control.command([sys.executable, "-c", "raise SystemExit(7)"], folder / "failure.log")
            record = json.loads((folder / "failure.command.json").read_text())
            self.assertEqual(record["returncode"], 7)
            self.assertEqual(control.reason_kind, "FAILED")
            control = runner.Controller()
            child_path = folder / "child.pid"
            code = "import subprocess,time,pathlib,sys; p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);pathlib.Path(sys.argv[1]).write_text(str(p.pid));time.sleep(60)"
            with self.assertRaises(runner.ExecutionError):
                control.command([sys.executable, "-c", code, str(child_path)], folder / "timeout.log", timeout=0.5)
            self.assertEqual(control.reason_kind, "PARTIAL")
            self.assertEqual(control.processes, set())
            child = int(child_path.read_text())
            proc = Path(f"/proc/{child}/stat")
            if proc.exists():
                # A dead orphan can briefly be a zombie until PID1 reaps it.
                self.assertEqual(proc.read_text().split()[2], "Z")
            record = json.loads((folder / "timeout.command.json").read_text())
            self.assertNotEqual(record["returncode"], 0)


if __name__ == "__main__":
    unittest.main()
