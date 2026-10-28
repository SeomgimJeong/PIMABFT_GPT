from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import runtime
import plan
from aggregate import counts_of
from aggregate import aggregate
from runtime import save,sha
import csv


class OrchestrationTests(unittest.TestCase):
    def test_atomic_job_protocol_and_direct_counts_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            save(root/'manifest.json',dict(experiment_id='test',status='RUNNING',planned_jobs=2))
            for jid,family in (('fixed','fixed_f'),('direct','direct_mc')):
                folder=root/'jobs'/jid
                spec=dict(backend='pim',profile_id='one',family=family,f=0,p=0.0,p_grid=[0.0],t=1,K=1)
                save(folder/'job.json',dict(spec=spec))
                result=dict(N=10,trials=5,exact_accepted=5,due=0,wrong_accepted=0,checkpoint_cap=1)
                save(folder/'result.json',dict(status='DONE',job_id=jid,spec=spec,result=result,
                     job_sha256=sha(folder/'job.json'),elapsed_seconds=.1))
                (folder/'propagation.csv').write_text('f,Q_data,Q_check,status,count\n0,0,0,PASS,5\n')
            save(root/'jobs/incomplete/result.json',dict(status='DONE',counts=dict(trials=999)))
            summary=aggregate(root,make_plots=False)
            self.assertEqual(summary['completed_jobs'],2)
            with (root/'direct_mc.csv').open() as stream:row=next(csv.DictReader(stream))
            self.assertEqual(row['exact_accepted'],'5')
            self.assertEqual(row['exact_accepted_rate'],'1.0')
            self.assertEqual(row['trials'],'5')
            with (root/'fixed_vs_direct_crosscheck.csv').open() as stream:row=next(csv.DictReader(stream))
            self.assertEqual(row['CI_overlap'],'True')
            save(root/'jobs/direct/job.json',dict(spec=dict(spec,seed=99)))
            with self.assertRaises(ValueError):aggregate(root,make_plots=False)

    def test_worker_cap_reserves_exactly_one_cpu(self):
        with patch('runtime.os.sched_getaffinity',return_value=set(range(64))),patch('runtime.os.sched_setaffinity') as setter:
            settings=runtime.configure_resources(63)
            self.assertEqual(settings['max_jobs'],63)
            self.assertEqual(settings['reserved_cpu'],63)
            self.assertEqual(settings['worker_cpus'],list(range(63)))
            setter.assert_called_once_with(0,list(range(63)))
        with self.assertRaises(ValueError):runtime.configure_resources(64)

    def test_actual_nested_counts_partition_checked(self):
        self.assertEqual(counts_of({'counts':dict(trials=5,exact_accepted=3,due=1,wrong_accepted=1)})['trials'],5)
        with self.assertRaises(ValueError):counts_of(dict(trials=5,exact_accepted=5,due=1,wrong_accepted=0))

    def test_plan_sampling_chunks_not_duplicated_and_common_p_grid(self):
        class Fake:
            @staticmethod
            def measure(spec):return {'N':100 if spec.get('scheme')=='M0' else 200+spec['t'],
                'path':'/notused','binary':'/notused/binary','input_sha256':'digest','build':{'binary_sha256':'digest'}}
        with tempfile.TemporaryDirectory() as temporary,patch('plan.importlib.import_module',return_value=Fake),patch('plan.sha',return_value='digest'):
            jobs=plan.probabilistic_profiles('pum',{},Path(temporary),target_trials=9,chunk_size=2)
            self.assertEqual(len({j['job_id'] for j in jobs}),len(jobs))
            profiles={}
            for item in jobs:profiles.setdefault(item['spec']['profile_id'],[]).append(item['spec'])
            for title,items in profiles.items():
                for f in range(11):
                    selected=[s for s in items if s['family']=='fixed_f' and s['f']==f]
                    self.assertEqual(sum(s['trials'] for s in selected),3)
                    offsets={i for s in selected for i in range(s['trial_offset'],s['trial_offset']+s['trials'])}
                    self.assertEqual(len(offsets),3)
                self.assertTrue(all(s['p_grid']==[value/100 for value in plan.LAMBDAS] for s in items))
                self.assertTrue(all(s['uniform_source_width'] for s in items))
                self.assertEqual({s['t'] for s in items},{int(title.split('_t')[1].split('_')[0])})


if __name__=='__main__':unittest.main()
