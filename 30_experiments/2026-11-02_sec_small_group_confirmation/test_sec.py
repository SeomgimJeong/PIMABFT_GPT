"""Deterministic SEC setup controls; never launches the4K fixed-n campaign."""
from __future__ import annotations
import csv
import gzip
import json
import multiprocessing
import os
from pathlib import Path
import resource
import shutil
import tempfile
import unittest

from sec_runtime import (HERE, OLD, BASE, audit, backend, check_build,
    configuration, frozen_sources, independent, native_worker, plan, profiles,
    save, seed_namespace, stamp, timing, rtl)
from sec_campaign import resource_plan

class SecTests(unittest.TestCase):
    def test_fixed_SEC_grid_and_new_paired_namespaces(self):
        cfg = configuration(); ps = profiles(cfg)
        self.assertEqual([(p['g'], p['L']) for p in ps], [(2,1),(2,2),(4,1),(4,2)])
        self.assertTrue(all(p['t']==1 and p['code']=='SEC' and p['p']==1.7e-6
            and p['M']==p['N']==4096 and p['code_variant']=='sec_signed_slopes_v1' for p in ps))
        ns = seed_namespace(cfg, 'fixed_control', 'confirmation')
        frozen = plan.make_plan('confirmation', ps, 2000, ns)
        chunks = plan.chunks(frozen, 8)
        self.assertEqual(len(chunks), 1000)
        self.assertEqual(sum(len(c['trial_ids']) for c in chunks), 8000)
        self.assertEqual(chunks[0]['seeds'], chunks[250]['seeds'])
        self.assertNotEqual(plan.seeds(ns,0), plan.seeds(seed_namespace(cfg,'other_run','confirmation'),0))
        self.assertNotEqual(plan.seeds(ns,0), plan.seeds(seed_namespace(cfg,'fixed_control','benchmark'),0))
        for job in frozen['jobs']:
            self.assertEqual([i for c in chunks if c['job_id']==job['job_id'] for i in c['trial_ids']], list(range(2000)))
        self.assertFalse(plan.supported_code(1,1))

    def test_63_worker_one_CPU_reserve_without_RAM_admission(self):
        cfg = configuration()
        large = resource_plan(cfg,63,affinity=list(range(64)),core_text='',available=128*1024**3)
        small = resource_plan(cfg,63,affinity=list(range(64)),core_text='',available=1024**2)
        self.assertEqual(large['workers'],63)
        self.assertEqual(small['workers'],63)
        self.assertEqual(large['reserved_cpus'],[63])
        self.assertEqual(large['cpus'],list(range(63)))
        self.assertIsNone(cfg['resources']['aggregate_RAM_bytes'])
        self.assertIsNone(cfg['resources']['wall_seconds_per_explicit_launch'])
        self.assertEqual(resource_plan(cfg,63,affinity=list(range(64)),core_text='3',available=1024**2)['workers'],3)
        with self.assertRaises(ValueError):
            resource_plan(cfg,63,affinity=list(range(64)),core_text='0',available=1024**2)

    @staticmethod
    def build():
        # Read-only reuse of the qualified native cache; no oldcache regeneration.
        build = json.loads((BASE/'build/native/build_receipt.json').read_text())
        check_build(build, configuration())
        return build

    def test_tiny_native_state_vectors_CI_and_MODEL_then_pair_tamper(self):
        build = self.build()
        with tempfile.TemporaryDirectory(prefix='sec_tiny_control_') as temp:
            root = Path(temp)
            ps = [dict(p,M=64,N=32) for p in profiles(configuration())]
            frozen = plan.make_plan('benchmark',ps,1,'DETERMINISTIC_SEC_CONTROL_NOT_MC')
            frozen['frozen_at'] = stamp()
            save(root/'benchmark/plan.json',frozen)
            save(root/'manifest.json',dict(status='VALIDATION_ONLY',stages=dict(benchmark=dict(started_at=stamp()))))
            save(root/'config_snapshot.json',json.loads((OLD/'config.json').read_text()))
            save(root/'build_receipt.json',build)
            save(root/'source_hashes.json',frozen_sources())
            for cfg in plan.chunks(frozen):
                folder = root/'benchmark/jobs'/cfg['chunk_id']
                save(folder/'config.json',cfg)
                result = backend.run_chunk(cfg,folder,build)
                self.assertEqual(result['status'],'DONE')
                row = next(independent.records(folder/result['trial_file']))
                from validation.codec import FixtureOracle,reconstruct_nodes
                oracle = FixtureOracle(cfg['profile'],row['seeds'],build,row)
                reconstruction = {}
                ev = independent.event_records(folder/result['events_file'],cfg,folder/'config.json',build)
                nodes = reconstruct_nodes(ev,cfg['profile'],oracle,reconstruction)
                independent.check_trial(row,cfg['profile'],nodes,oracle.intended,reconstruction)
            import sec_report
            self.assertEqual(sec_report.aggregate(root,make_plots=False)['status'],'PASS')
            producers,chunks,samples,tasks,canonical,counts,gaps,levels = audit._collect(root,build)
            self.assertEqual(counts['unique_attempts'],4)
            self.assertEqual(counts['policy_outputs'],12)
            self.assertFalse(gaps)
            audit.stats()._check_reports(root,producers,samples,counts)
            scanner = audit.prepare_trace_scan(Path(build['binary']).parent)
            for task in tasks:
                task['scanner'] = scanner
                audit._scan_events(task)
            save(root/'timing/frozen_hardware_scenarios.json',dict(scenarios=[timing.scenarios()[0]],frozen_at=0))
            replay = timing.run_campaign(root,float('inf'),workers=1,stages=['benchmark'])
            self.assertEqual(replay['status'],'DONE_MODEL')
            self.assertEqual(replay['records'],16)
            self.assertTrue((root/'timing/latency_summary.csv').exists())

            # Parent aggregation independently checks shared fixture/M0 identities.
            parent = root/'joined_control'
            save(parent/'manifest.json',dict(status='PARTIAL_CONTROL'))
            save(parent/'frozen_grid.json',dict(profiles=ps[:2]))
            with (root/'frontier.csv').open() as stream:
                quality_rows = list(csv.DictReader(stream))
            with (root/'timing/latency_summary.csv').open() as stream:
                latency_rows = list(csv.DictReader(stream))
            copied = []
            for p in ps[:2]:
                cell = parent/'cells'/f"SEC_g{p['g']}_L{p['L']}"
                save(cell/'manifest.json',dict(status='TINY_CONTROL',stages={}))
                timing.write_csv(cell/'frontier.csv',[v for v in quality_rows if json.loads(v['profile'])==p])
                timing.write_csv(cell/'timing/latency_summary.csv',[v for v in latency_rows if v['profile_key']==plan.digest(p)])
                folder = next(folder for folder in (root/'benchmark/jobs').iterdir()
                    if json.loads((folder/'config.json').read_text())['profile']==p)
                destination = cell/'benchmark/jobs'/folder.name
                shutil.copytree(folder,destination)
                copied.append(destination/'trials.jsonl.gz')
            self.assertEqual(sec_report.summarize(parent)['status'],'PASS')
            pair = json.loads((parent/'paired_fixture_audit.json').read_text())
            self.assertEqual(pair['paired_ids'],1)
            self.assertEqual(len(pair['identities'][0]['cells']),2)
            with gzip.open(copied[1],'rt') as stream:
                sample = json.loads(stream.readline())
            sample['fixture_x_hash'] = 'CORRUPTED_IDENTITY'
            with gzip.open(copied[1],'wt') as stream:
                stream.write(json.dumps(sample)+'\n')
            with self.assertRaisesRegex(AssertionError,'paired fixture or M0 mismatch'):
                sec_report.summarize(parent)

    def test_all_four_SEC_RTL_protocols_and_cycle_rules(self):
        with tempfile.TemporaryDirectory(prefix='sec_rtl_control_') as temp:
            for g in (2,4):
                for pipe in (True,False):
                    folder = Path(temp)/f'g{g}_{pipe}'
                    self.assertEqual(rtl.validate(folder,g,1,40,16,pipe)['status'],'PASS')
                    self.assertEqual(rtl.calibrate(folder)['status'],'PASS_FUNCTIONAL_CYCLE_CALIBRATION')

    def test_actual_spawned_native_SEC_worker_without_AS_limit(self):
        build = self.build()
        profile = dict(profiles(configuration())[0],M=64,N=32)
        frozen = plan.make_plan('benchmark',[profile],1,'SEC_SPAWN_CONTROL_NOT_MC')
        cfg = plan.chunks(frozen)[0]
        with tempfile.TemporaryDirectory(prefix='sec_spawn_control_') as temp:
            folder = Path(temp)
            save(folder/'config.json',cfg)
            child = multiprocessing.get_context('spawn').Process(target=native_worker,
                args=(cfg,str(folder),build,min(os.sched_getaffinity(0)),resource.RLIM_INFINITY))
            child.start();child.join()
            self.assertEqual(child.exitcode,0)
            result = json.loads((folder/'result.json').read_text())
            self.assertEqual(result['status'],'DONE')
            self.assertEqual(result['completed_trial_ids'],[0])

    def test_historical_SEC_area_without_original_tool_identity_is_not_reused(self):
        import sec_rtl
        with tempfile.TemporaryDirectory(prefix='sec_area_provenance_') as temp:
            root=Path(temp);old=root/'old/g4_t1_pipelined';new=root/'regenerated'
            rtl.generate(old,4,1,40,16,True);rtl.generate(new,4,1,40,16,True)
            source=__import__('hashlib').sha256((old/'service.sv').read_bytes()).hexdigest()
            tool=dict(executable_sha256='CURRENT_EXECUTABLE',WASM_sha256={'current.wasm':'CURRENT_WASM'},
                      full_version='CURRENT_VERSION',synthesis_recipe=rtl.SYNTH_SCRIPT)
            save(old/'validation.json',dict(status='PASS',source_sha256=source))
            save(old/'calibration.json',dict(status='PASS_FUNCTIONAL_CYCLE_CALIBRATION',source_sha256=source))
            area=dict(status='REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH',
                new_synthesis_performed=False,historical_tool_binary_sha256='UNRECORDED',
                current_tool=tool,source_sha256=source)
            save(old/'synthesis.json',area)
            save(old/'netlist.json',dict(not_a_measured_netlist=True))
            (old/'synthesis.log').write_text('historical synthesis fixture\n')
            previous=sec_rtl.PREVIOUS
            try:
                sec_rtl.PREVIOUS=root/'old'
                self.assertIsNone(sec_rtl.reuse(new,4,True,tool))
                # A label change cannot turn an old copied netlist into a new
                # synthesis with a recorded executable/WASM provenance.
                area['status']='PASS_GENERIC';save(old/'synthesis.json',area)
                self.assertIsNone(sec_rtl.reuse(new,4,True,tool))
            finally:
                sec_rtl.PREVIOUS=previous

    def test_SEC_queue_requires_completed_valid_DEC_and_dead_owner(self):
        import hashlib
        import queue_after_dec
        with tempfile.TemporaryDirectory(prefix='sec_predecessor_gate_') as temp:
            root=Path(temp)
            tick=int(Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19])
            manifest=dict(experiment_id='EXP-20261102-02',status='RUNNING',
                controller_pid=os.getpid(),controller_start_tick=tick,source_changes_during_execution=[])
            save(root/'manifest.json',manifest)
            self.assertEqual(queue_after_dec.gate(root)['status'],'WAITING')
            # CurrentPID with the wrong start tick is a dead owner identity,
            # never proof that some reused PID is our unfinished predecessor.
            manifest['controller_start_tick']=tick-1;save(root/'manifest.json',manifest)
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            save(root/'completion.json',dict(status='PARTIAL_OR_FAILED'))
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            manifest.update(status='DONE');save(root/'manifest.json',manifest)
            save(root/'completion.json',dict(status='DONE',new_confirmation_attempts=24000))
            (root/'DONE').write_text('terminal marker\n')
            coverage=[dict(g=g,L=L,planned_confirmation_n=2000,completed_confirmation_n=2000,
                audit_status='PASS',target_evidence='EXCLUDED') for g in (2,4,8) for L in (1,2,4,8)]
            names=('grid_quality.csv','grid_cost_quality.csv','grid_coverage.csv',
                   'paired_fixture_audit.json','RESULT_ANALYSIS.md')
            artifacts={}
            for name in names:
                (root/name).write_text('controlled terminal artifact '+name+'\n')
                artifacts[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
            summary=dict(status='PASS',campaign_status='DONE',configurations=12,
                         planned_confirmation_attempts=24000,coverage=coverage,generated_files=artifacts)
            save(root/'summary_receipt.json',summary)
            save(root/'independent_validation.json',dict(status='PASS'))
            save(root/'rtl/receipt.json',dict(status='DONE_GENERIC'))
            self.assertEqual(queue_after_dec.gate(root)['status'],'DONE')
            summary['generated_files']={};save(root/'summary_receipt.json',summary)
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            summary['generated_files']=artifacts;summary['planned_confirmation_attempts']=23999
            save(root/'summary_receipt.json',summary)
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            summary['planned_confirmation_attempts']=24000
            summary['coverage'][0]['completed_confirmation_n']=1999
            save(root/'summary_receipt.json',summary)
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            summary['coverage'][0]['completed_confirmation_n']=2000
            save(root/'summary_receipt.json',summary)
            manifest['source_changes_during_execution']=['CHANGED_SOURCE'];save(root/'manifest.json',manifest)
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')
            manifest['source_changes_during_execution']=[]
            manifest['controller_start_tick']=tick;save(root/'manifest.json',manifest)
            self.assertEqual(queue_after_dec.gate(root)['status'],'WAITING')
            manifest['controller_start_tick']=tick-1;save(root/'manifest.json',manifest)
            (root/'grid_quality.csv').write_text('TAMPERED\n')
            self.assertEqual(queue_after_dec.gate(root)['status'],'FAILED')

if __name__=='__main__':
    unittest.main(verbosity=2)
