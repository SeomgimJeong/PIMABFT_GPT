"""Deterministic control tests only; never runs the 4096² confirmation grid."""
import json
import multiprocessing
import os
import csv
import gzip
import shutil
import signal
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from dec_runtime import (HERE, OLD, NoWallTimeout, audit, backend, check_build,
    configuration, frozen_sources, independent, plan, profiles, reporter, save,
    seed_namespace, stamp, timing)
from dec_runtime import native_worker
from dec_campaign import resource_plan

class LauncherTests(unittest.TestCase):
    def test_frozen_grid_and_fresh_fixed_samples(self):
        c = configuration(); ps = profiles(c)
        self.assertEqual([(p['g'], p['L']) for p in ps], [(g, L) for g in (2,4,8) for L in (1,2,4,8)])
        self.assertTrue(all(p['t'] == 2 and p['p'] == 1.7e-6 and p['code_variant'] == 'dec_compact_prefix4_v1' for p in ps))
        ns = seed_namespace(c, 'new_run', 'confirmation')
        frozen = plan.make_plan('confirmation', ps, 2000, ns)
        chunks = plan.chunks(frozen, 8)
        self.assertEqual(len(chunks), 3000)
        self.assertEqual(sum(len(x['trial_ids']) for x in chunks), 24000)
        self.assertEqual(chunks[0]['seeds'], chunks[250]['seeds'])
        self.assertNotEqual(plan.seeds(ns, 0), plan.seeds(seed_namespace(c, 'new_run', 'benchmark'), 0))
        self.assertNotEqual(plan.seeds(ns, 0), plan.seeds(seed_namespace(c, 'other_run', 'confirmation'), 0))
        for job in frozen['jobs']:
            ids = [i for ch in chunks if ch['job_id'] == job['job_id'] for i in ch['trial_ids']]
            self.assertEqual(ids, list(range(2000)))

    def test_core_file_reserve_and_worker_cap(self):
        c = configuration()
        inputs = dict(affinity=list(range(64)), available=128*1024**3)
        self.assertEqual(resource_plan(c, 63, core_text='', **inputs)['workers'], 16)
        r = resource_plan(c, 63, core_text='3 # requested\n', **inputs)
        self.assertEqual(r['workers'], 3); self.assertEqual(r['reserved_cpus'], [62, 63])
        with self.assertRaises(ValueError):
            resource_plan(c, 16, core_text='-1', **inputs)
        with self.assertRaises(RuntimeError):
            resource_plan(c, 16, affinity=[0, 1], available=128*1024**3, core_text='')

    def test_host_timeout_disabled_without_global_mutation(self):
        cp = NoWallTimeout().run([sys.executable, '-c', 'import time;time.sleep(.08);print("done")'],
                                timeout=.001, capture_output=True, text=True)
        self.assertEqual(cp.stdout.strip(), 'done')
        with self.assertRaises(subprocess.TimeoutExpired):
            subprocess.run([sys.executable, '-c', 'import time;time.sleep(1)'], timeout=.01)
        self.assertIsNone(configuration()['resources']['wall_seconds_per_explicit_launch'])

    def test_native_small_grid_saved_evidence_and_timing(self):
        c = configuration()
        build = backend.prepare(HERE / 'build/native')
        check_build(build, c)
        with tempfile.TemporaryDirectory(prefix='dec_tiny_control_') as temp:
            root = Path(temp)
            ps = [dict(p, M=64, N=32) for p in profiles(c) if (p['g'], p['L']) in ((2,1), (4,2), (8,4))]
            frozen = plan.make_plan('benchmark', ps, 1, 'DETERMINISTIC_VALIDATION_NOT_MC')
            frozen['frozen_at'] = stamp()
            save(root / 'benchmark/plan.json', frozen)
            save(root / 'config_snapshot.json', json.loads((OLD/'config.json').read_text()))
            save(root / 'manifest.json', dict(status='VALIDATION_ONLY', stages=dict(benchmark=dict(started_at=stamp()))))
            save(root / 'build_receipt.json', build)
            save(root / 'source_hashes.json', frozen_sources())
            for cfg in plan.chunks(frozen):
                cfg['timeout_seconds'] = 0
                folder = root / 'benchmark/jobs' / cfg['chunk_id']
                save(folder / 'config.json', cfg)
                result = backend.run_chunk(dict(cfg, timeout_seconds=.00001), folder, build)
                self.assertEqual(result['status'], 'DONE')
                row = next(independent.records(folder / result['trial_file']))
                from validation.codec import FixtureOracle, reconstruct_nodes
                oracle = FixtureOracle(cfg['profile'], row['seeds'], build, row)
                reconstruction = {}
                ev = independent.event_records(folder/result['events_file'], cfg, folder/'config.json', build)
                nodes = reconstruct_nodes(ev, cfg['profile'], oracle, reconstruction)
                independent.check_trial(row, cfg['profile'], nodes, oracle.intended, reconstruction)
            report = reporter.aggregate(root, make_plots=False)
            self.assertEqual(report['status'], 'PASS')
            producers, chunks, samples, tasks, canonical, counts, gaps, levels = audit._collect(root, build)
            self.assertEqual(counts['unique_attempts'], 3)
            self.assertEqual(counts['policy_outputs'], 9)
            self.assertFalse(gaps)
            audit.stats()._check_reports(root, producers, samples, counts)
            scanner = audit.prepare_trace_scan(Path(build['binary']).parent)
            for task in tasks:
                task['scanner'] = scanner
                audit._scan_events(task)
            # No hidden admission/deadline: +infinity is internal only; the
            # subprocess facade passes None to the operating-system wait.
            save(root/'timing/frozen_hardware_scenarios.json', dict(scenarios=[timing.scenarios()[0]], frozen_at=0))
            replay = timing.run_campaign(root, float('inf'), workers=1, stages=['benchmark'])
            self.assertEqual(replay['status'], 'DONE_MODEL')
            self.assertEqual(replay['records'], 12)
            self.assertTrue((root/'timing/latency_summary.csv').exists())
            # The campaign join must validate the shared fixture/M0, rather than
            # adding policy or grid-cell copies to the statistical denominator.
            from dec_report import summarize
            parent = root / 'joined_control'
            save(parent/'manifest.json', dict(status='PARTIAL_CONTROL'))
            save(parent/'frozen_grid.json', dict(profiles=ps[:2]))
            with (root/'frontier.csv').open() as f:
                quality_rows = list(csv.DictReader(f))
            with (root/'timing/latency_summary.csv').open() as f:
                latency_rows = list(csv.DictReader(f))
            copied = []
            for p in ps[:2]:
                cell = parent/'cells'/f"DEC_g{p['g']}_L{p['L']}"
                save(cell/'manifest.json', dict(status='TINY_CONTROL', stages={}))
                timing.write_csv(cell/'frontier.csv', [r for r in quality_rows if json.loads(r['profile']) == p])
                timing.write_csv(cell/'timing/latency_summary.csv', [r for r in latency_rows if r['profile_key'] == plan.digest(p)])
                folder = next(folder for folder in (root/'benchmark/jobs').iterdir()
                    if json.loads((folder/'config.json').read_text())['profile'] == p)
                destination = cell/'benchmark/jobs'/folder.name
                shutil.copytree(folder, destination)
                copied.append(destination/'trials.jsonl.gz')
            self.assertEqual(summarize(parent)['status'], 'PASS')
            pair = json.loads((parent/'paired_fixture_audit.json').read_text())
            self.assertEqual(pair['paired_ids'], 1)
            self.assertEqual(len(pair['identities'][0]['cells']), 2)
            with gzip.open(copied[1], 'rt') as stream:
                sample = json.loads(stream.readline())
            sample['fixture_x_hash'] = 'CORRUPTED_IDENTITY'
            with gzip.open(copied[1], 'wt') as stream:
                stream.write(json.dumps(sample)+'\n')
            with self.assertRaisesRegex(AssertionError, 'paired fixture or M0 mismatch'):
                summarize(parent)

    def test_all_six_dec_rtl_protocols_and_cycle_rules(self):
        from dec_runtime import rtl
        with tempfile.TemporaryDirectory(prefix='dec_rtl_control_') as temp:
            for g in (2,4,8):
                for pipe in (True, False):
                    folder = Path(temp) / f'g{g}_{pipe}'
                    receipt = rtl.validate(folder, g, 2, 40, 16, pipe)
                    self.assertEqual(receipt['status'], 'PASS')
                    self.assertEqual(rtl.calibrate(folder)['status'], 'PASS_FUNCTIONAL_CYCLE_CALIBRATION')

    def test_spawned_worker_and_exact_area_reuse(self):
        c = configuration(); build = backend.prepare(HERE / 'build/native')
        with tempfile.TemporaryDirectory(prefix='dec_spawn_control_') as temp:
            p = dict(profiles(c)[0], M=64, N=32)
            frozen = plan.make_plan('benchmark', [p], 1, 'SPAWN_VALIDATION_NOT_MC')
            cfg = plan.chunks(frozen)[0]
            folder = Path(temp) / 'worker'; save(folder/'config.json', cfg)
            process = multiprocessing.get_context('spawn').Process(target=native_worker,
                args=(cfg, str(folder), build, min(os.sched_getaffinity(0)), 1024**3))
            process.start(); process.join()
            self.assertEqual(process.exitcode, 0)
            result = json.loads((folder/'result.json').read_text())
            self.assertEqual(result['status'], 'DONE')
            self.assertEqual(result['completed_trial_ids'], [0])
            from dec_runtime import rtl
            from dec_rtl import reuse
            _, _, tool = rtl.tool_details()
            for g in (4, 8):
                for pipe in (True, False):
                    directory = Path(temp) / f'area_{g}_{pipe}'
                    rtl.generate(directory, g, 2, 40, 16, pipe)
                    area = reuse(directory, g, pipe, tool)
                    self.assertIsNotNone(area)
                    self.assertEqual(area['status'], 'REUSED_EXACT_SV_SPEC_TOOL_AND_NETLIST')
                    self.assertGreater(area['generic_one_bit_cells'], 0)
                    self.assertIsNone(reuse(directory, g, pipe, dict(tool, executable_sha256='changed')))

    def test_cancel_during_pool_wait_stops_owned_children(self):
        source = '''
from dec_campaign import Campaign
from types import SimpleNamespace
from concurrent.futures import ProcessPoolExecutor
import multiprocessing,signal,time
c=SimpleNamespace(cancelled=None)
signal.signal(signal.SIGTERM, lambda s,f: Campaign.interrupted(c,s,f))
try:
    with ProcessPoolExecutor(max_workers=1,mp_context=multiprocessing.get_context('spawn')) as pool:
        future=pool.submit(time.sleep,600)
        print('READY',flush=True)
        future.result()
except InterruptedError:
    print('ABORTED',flush=True)
'''
        process = subprocess.Popen([sys.executable, '-c', source], cwd=HERE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            self.assertEqual(process.stdout.readline().strip(), 'READY')
            process.send_signal(signal.SIGTERM)
            # This is a cancellation regression harness, not an experiment cap.
            stdout, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertIn('ABORTED', stdout)
        finally:
            if process.poll() is None:
                process.kill(); process.communicate()

if __name__ == '__main__':
    unittest.main(verbosity=2)
