"""Metadata-only regression for the authorized postrun cost-key repair.

No actual run is read/written and no producer/decoder/physical trial is executed.
The real backend cost schema already supplies useful_MN_terms; the reporter's
explicit workload field must accept an identical value and reject a mismatch.
"""
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode=True
for _thread_variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_thread_variable]='1'
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE))
import plan_jobs
import reporting

OLD_SHA='ba70a34b0520cb47e110b9e51a98ad41182520f149e2a0a5e1b493011f2cc2be'
NEW_SHA='5f97ca6e7b81f450d278fb1a29845d314553a7c5a64c18843bcccd8404970926'
NEEDLE='                numeric_costs = flatten_costs(costs)\n'
INSERT='''                if "useful_MN_terms" in numeric_costs:
                    if numeric_costs["useful_MN_terms"] != profile["M"]*profile["N"]:
                        raise ValueError("observed useful_MN_terms differs from the intended M*N workload")
                    numeric_costs.pop("useful_MN_terms")
'''


def make_fixture(root,cost_value):
    config=json.loads((HERE/'config.json').read_text())
    config['stages']['confirmation']['attempts_per_profile']=2
    profile=dict(architecture='bitplane_segment',M=4,N=16,g=1,code='TEC',L=1,p=9.2e-5,
                 layout='uniform_width',input_family='synthetic_fullrange')
    plan=plan_jobs.make_plan(config,'confirmation',[profile])
    (root/'confirmation').mkdir()
    (root/'confirmation/plan.json').write_text(json.dumps(plan))
    # Schema keys follow src/backend.py/kernel.cpp; these synthetic metadata
    # values are not proposed operation-count measurements.
    costs=dict(MAJ=256,COPY=768,NOT=0,INIT=1024,capture_bits=1024,capture_field_bytes=128,
               normal_verification_terms=96,external_data_adds=16,external_check_adds=0,
               W_packed_bits=512,W_allocated_bits=512,R_allocated_bits=3072,R_packed_bits=3072,
               R_generation_terms=384,R_reuse_count=1,max_source_bits=8,max_accumulator_bits=8,
               scratch_peak_bits_bound=80)
    if cost_value is not None:costs['useful_MN_terms']=cost_value
    for job in plan['jobs']:
        folder=root/'confirmation/jobs'/job['job_id'];folder.mkdir(parents=True)
        (folder/'result.json').write_text(json.dumps(dict(status='DONE',completed_attempts=2,costs=costs)))
        with gzip.open(folder/'trials.jsonl.gz','wt') as stream:
            for trial in range(2):
                payload=dict(output=[100,200,-300,400],gold=[100,200,-300,400],error=[0,0,0,0],
                    squared_error=0,squared_norm=300000,quality1=True,quality2=True,quality3=True,returned=True)
                row=dict(trial=trial,policies={label:payload for label in job['policy_labels']},costs=costs,
                    policy_costs={label:{**costs,'alarm_decode_calls':0,'solver_supports_tried':0,'changed_fields':0,'guard_compares':0}
                                  for label in job['policy_labels']},
                    counters=dict(tuples=16,DUE=0,corrected=0,miscorrected=0,guard_rejections=0))
                stream.write(json.dumps(row)+'\n')


def selftest():
    relative=str((HERE/'reporting.py').relative_to(REPO))
    frozen=subprocess.check_output(['git','show','817793d:'+relative],cwd=REPO)
    current=(HERE/'reporting.py').read_bytes()
    assert hashlib.sha256(frozen).hexdigest()==OLD_SHA
    assert frozen.decode().count(NEEDLE)==1
    assert frozen.decode().replace(NEEDLE,NEEDLE+INSERT,1).encode()==current
    assert hashlib.sha256(current).hexdigest()==NEW_SHA
    for cost_value in (64,None):
        with tempfile.TemporaryDirectory(prefix='exp30_report_cost_schema_regression_') as tmp:
            root=Path(tmp);make_fixture(root,cost_value)
            receipt=reporting.aggregate(root)
            with (root/'costs.csv').open() as stream:
                reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            assert fields.count('useful_MN_terms')==1
            assert len(rows)==4 and all(int(r['useful_MN_terms'])==64 for r in rows)
            if cost_value is not None:
                assert all(float(r['observed_mean.useful_MN_terms'])==64 for r in rows)
            assert receipt['measured_policy_rows']==4
    with tempfile.TemporaryDirectory(prefix='exp30_report_cost_mismatch_regression_') as tmp:
        root=Path(tmp);make_fixture(root,65)
        try:reporting.aggregate(root)
        except ValueError as error:
            assert 'observed useful_MN_terms differs' in str(error)
        else:raise AssertionError('mismatched producer workload cost accepted')
    assert reporting.selftest()['status']=='PASS'
    return dict(status='PASS',physical_attempts=0,scope='TemporaryDirectory actual-backend-schema metadata only',
        frozen_reporting_sha256=OLD_SHA,repaired_reporting_sha256=NEW_SHA,
        source_change='exact four-line guard/pop only; kernels/decoders/sampling untouched',
        tests=['actual useful_MN_terms schema accepts equal workload','exactly one output workload field',
               'observed per-trial workload field retained separately','absent older cost field remains compatible',
               'mismatched workload raises instead of dropping evidence','frozen Git817 blob + exact permitted patch',
               'existing13 numerical/CI controls unchanged'])


if __name__=='__main__':
    print(json.dumps(selftest()))
