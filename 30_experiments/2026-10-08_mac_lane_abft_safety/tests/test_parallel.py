#!/usr/bin/env python3
"""Validate worker settings and byte-identical serial/parallel C++ evidence."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

CAMPAIGN = Path(__file__).resolve().parents[1]
COMMON = CAMPAIGN / "src" / "common"
sys.path.insert(0, str(COMMON))
from parallel import resolve_workers


class WorkerConfigTests(unittest.TestCase):
    def test_configured_auto_missing_and_one_cpu(self):
        with tempfile.TemporaryDirectory() as temporary:
            config = Path(temporary) / "cores.txt"
            with patch("parallel.os.sched_getaffinity", return_value=set(range(8))):
                self.assertEqual(resolve_workers(config)["requested_workers"], 7)
                for content in ("", "\n  \n", "# auto\n"):
                    config.write_text(content)
                    self.assertEqual(resolve_workers(config)["requested_workers"], 7)
                config.write_text("# explicit\n4 # workers\n")
                self.assertEqual(resolve_workers(config)["requested_workers"], 4)
                for content in ("0", "-1", "1.5", "two", "2\n3", "01"):
                    config.write_text(content)
                    with self.assertRaises(ValueError):
                        resolve_workers(config)
            config.write_text("")
            with patch("parallel.os.sched_getaffinity", return_value={0}):
                self.assertEqual(resolve_workers(config)["requested_workers"], 1)


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="piec_parallel_test_")
        cls.root = Path(cls.temporary.name)
        cls.binaries = {}
        for experiment, folder in (("lane", "2026-10-08_01_explore_fault_aligned_mac_lane"),
                                   ("decoder", "2026-10-08_02_stress_lane_checksum_common_mode")):
            binary = cls.root / experiment
            subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror",
                            "-I", str(COMMON), str(CAMPAIGN / "src" / folder / "main.cpp"),
                            "-o", str(binary)], check=True)
            cls.binaries[experiment] = binary

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def check_evidence(self, experiment, options, name):
        serial = self.root / (name + "_reference")
        subprocess.run([str(self.binaries[experiment]), "--out", str(serial), *options],
                       check=True, stdout=subprocess.DEVNULL)
        names = ("results.csv", "fault_cases.csv", "fixtures.jsonl", "injection_trace.csv") if experiment == "lane" else (
            "results.csv", "position_results.csv", "counterexamples.jsonl")
        for workers in (1, 4):
            actual = self.root / f"{name}_{workers}"
            # The Python wrapper accepts --option=value; its C++ jobs receive canonical pairs.
            dispatcher_options = []
            index = 0
            while index < len(options):
                if options[index] == "--exhaustive":
                    dispatcher_options.append(options[index])
                    index += 1
                else:
                    dispatcher_options.append(options[index] + "=" + options[index+1])
                    index += 2
            subprocess.run([sys.executable, str(COMMON / "parallel.py"), "--binary", str(self.binaries[experiment]),
                            "--experiment", experiment, "--workers", str(workers), "--out", str(actual),
                            "--", *dispatcher_options], check=True, stdout=subprocess.DEVNULL)
            for filename in names:
                with self.subTest(workers=workers, file=filename):
                    self.assertEqual(hashlib.sha256((serial / filename).read_bytes()).hexdigest(),
                                     hashlib.sha256((actual / filename).read_bytes()).hexdigest())
            report = json.loads((actual / "parallel.json").read_text())
            self.assertEqual(report["status"], "DONE")
            self.assertLessEqual(report["peak_active_jobs"], workers)
            if workers == 4:
                self.assertGreaterEqual(report["peak_active_jobs"], 2)
            for key, value in json.loads((serial / "config.json").read_text()).items():
                if key != "elapsed_seconds":
                    self.assertEqual(value, json.loads((actual / "config.json").read_text())[key], key)

    def test_mac_all_families_and_reordered_seeds(self):
        self.check_evidence("lane", ["--tiles", "2", "--seeds", "20,10", "--transients", "3",
                                     "--fixtures", "64"], "mac_all")

    def test_mac_bounded_examples_and_family_subset(self):
        self.check_evidence("lane", ["--tiles", "2", "--seeds", "20,10", "--families", "2,0",
                                     "--transients", "3", "--fixtures", "1", "--trace-limit", "1"], "mac_bounded")

    def test_decoder_all_domains_and_exhaustive_once(self):
        self.check_evidence("decoder", ["--events", "128", "--seeds", "20,10", "--exhaustive"], "decoder_all")

    def test_decoder_reordered_subset(self):
        self.check_evidence("decoder", ["--events", "64", "--seeds", "7,3", "--rs", "3", "--groups", "32,4",
                                        "--fields", "gf65521,integer"], "decoder_subset")

    def test_job_failure_does_not_publish_merged_results(self):
        actual = self.root / "failed"
        proc = subprocess.run([sys.executable, str(COMMON / "parallel.py"), "--binary", "/bin/false",
                               "--experiment", "decoder", "--workers", "2", "--out", str(actual),
                               "--", "--events", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(json.loads((actual / "parallel.json").read_text())["status"], "FAILED")
        self.assertFalse((actual / "results.csv").exists())

    def test_termination_stops_simulation_children(self):
        actual = self.root / "interrupted"
        binary = self.root / "sleeping_engine.py"
        binary.write_text("#!/usr/bin/env python3\nimport os,sys,time\nfrom pathlib import Path\n"
                          "out=Path(sys.argv[sys.argv.index('--out')+1])\n"
                          "(out/'pid.txt').write_text(str(os.getpid()))\ntime.sleep(30)\n")
        binary.chmod(0o755)
        process = subprocess.Popen([sys.executable, str(COMMON / "parallel.py"), "--binary", str(binary),
                                    "--experiment", "decoder", "--workers", "2", "--out", str(actual),
                                    "--", "--events", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 5
            while len(list(actual.glob("shards/*/pid.txt"))) < 2 and time.monotonic() < deadline:
                time.sleep(0.02)
            pids = [int(file.read_text()) for file in actual.glob("shards/*/pid.txt")]
            self.assertEqual(len(pids), 2)
            process.terminate()
            self.assertNotEqual(process.wait(timeout=5), 0)
            self.assertEqual(json.loads((actual / "parallel.json").read_text())["status"], "FAILED")
            self.assertTrue(all(not Path(f"/proc/{pid}").exists() for pid in pids))
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()


if __name__ == "__main__":
    unittest.main(verbosity=2)
