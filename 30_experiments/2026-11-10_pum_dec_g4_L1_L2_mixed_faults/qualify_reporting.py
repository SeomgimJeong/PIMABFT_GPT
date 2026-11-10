"""Hand-computable variable-norm reporting controls; not research samples."""
from pathlib import Path
import gzip
import hashlib
import importlib.util
import json
import math
import struct
import sys

HERE=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d)+'\n')


def qualify(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    spec=importlib.util.spec_from_file_location('_small_L_report_control',HERE/'report.py')
    reporter=importlib.util.module_from_spec(spec);sys.modules[spec.name]=reporter;spec.loader.exec_module(reporter)
    fixtures=[dict(key='fixed_control',module='SYNTHETIC_REPORT_ONLY',input_kind='actual_decode',input_family='actual_decode_fixed'),
              dict(key='random_fullrange',module='SYNTHETIC_REPORT_ONLY',input_kind='random',input_family='random_fresh_Wx_each_trial')]
    save(out/'input_manifest.json',dict(fixtures=fixtures))
    save(out/'config_snapshot.json',dict(input_pairs=2,L=[1,2],trials_per_fixture_L=2,scope='SYNTHETIC_REPORT_CONTROL_NOT_RESEARCH'))
    jobs=[]
    for fixture in fixtures:
        for L in (1,2):
            key=fixture['key'];jid=f'{key}_L{L}';directory='jobs/'+jid;d=out/directory;d.mkdir(parents=True)
            rows=[];seeds=[];bindings={}
            for rep in (0,1):
                random=fixture['input_kind']=='random';g=1000 if random and rep else 100
                gold=[g,0];patch=3 if random and rep else 1+rep
                s=dict(W=101+rep if random else 0,x=201+rep if random else 0,data=1001+rep,check=2001+rep);seeds.append(s)
                ys=dict(M0=[g+5,0],M1=[g+5,0],P0=[g+patch,0])
                r=dict(record_type='trial',trial_id=rep,fixture_key=key,L=L,seeds=s,gold=gold,outputs=ys,
                       fixture_W_hash=f'w{rep if random else 0}',fixture_x_hash=f'x{rep if random else 0}',
                       check_source_hash=f'r{rep if random else 0}',source_role_bits=[8]*4+[10,11,11,11],
                       build_source_signature='SYNTHETIC_REPORT_CONTROL',counters={p:{} for p in ys},policy_costs={p:{} for p in ys})
                r['exact_quality']={}
                for p,y in ys.items():
                    E=sum((a-b)**2 for a,b in zip(y,gold));Q=sum(v*v for v in gold)
                    r['exact_quality'][p]=dict(E=E,Q=Q,exact=E==0,quality1=10000*E<=Q,quality2=2500*E<=Q,quality3=10000*E<=9*Q)
                if random:
                    b=dict(status='PASS',trial_id=rep,W_seed=s['W'],x_seed=s['x'],
                           gold_sha256=hashlib.sha256(struct.pack('<qq',*gold)).hexdigest(),gold_squared_norm=g*g,
                           **{k:r[k] for k in ('fixture_W_hash','fixture_x_hash','check_source_hash')})
                    name=f'bindings/r{rep}.json';save(out/name,b);bindings[name]=sha(out/name)
                rows.append(r)
            save(d/'config.json',dict(profile={'L':L},trial_ids=[0,1],seeds=seeds))
            with gzip.open(d/'trials.jsonl.gz','wt') as f:
                for r in rows:f.write(json.dumps(r)+'\n')
            rawsha=sha(d/'trials.jsonl.gz')
            save(d/'saved_vector_audit.json',dict(status='PASS',trial_ids=[0,1],trial_file_sha256=rawsha,random_input_bindings=bindings))
            save(d/'execution.json',dict(status='DONE',returncode=0,complete_trials=2,trial_file_sha256=rawsha,audit_sha256=sha(d/'saved_vector_audit.json')))
            jobs.append(dict(job_id=jid,fixture_key=key,L=L,start=0,count=2,directory=directory,
                             trial_file=directory+'/trials.jsonl.gz',status_file=directory+'/execution.json',config_file=directory+'/config.json'))
    save(out/'jobs.json',dict(jobs=jobs))
    receipt=reporter.report_run(out,final=True)
    assert receipt['status']=='DONE' and receipt['completed_trials']==8 and not receipt['errors']
    s=json.loads((out/'report/summary.json').read_text())
    for L in (1,2):
        q=next(q for q in s['quality'] if q['fixture_key']=='random_fullrange' and q['L']==L and q['policy']=='P0')
        assert math.isclose(q['relative_L2_mean'],.0065,abs_tol=1e-16)
        assert math.isclose(q['mean_normalized_squared_error'],.0000545,abs_tol=1e-16)
        assert q['mean_absolute_L2']==2
        assert math.isclose(q['pooled_energy_ratio'],10/1010000,abs_tol=1e-16)
        c=next(c for c in s['cuts'] if c['fixture_key']=='random_fullrange' and c['L']==L and c['policy']=='P0' and c['cut_percent']==1)
        assert c['successes']==2 and c['denominator']==2 and abs(c['lower_one_sided_95']-math.sqrt(.05))<1e-13
        fixed=next(c for c in s['cuts'] if c['fixture_key']=='fixed_control' and c['L']==L and c['policy']=='P0' and c['cut_percent']==1)
        assert fixed['successes']==1 and fixed['denominator']==2
    assert {r['input_family'] for r in s['overall_descriptive']}=={'actual_decode_fixed','random_fresh_Wx_each_trial'}
    # Corrupt completed raw bytes after the cache was written: it must be rejected.
    p=out/jobs[0]['trial_file'];p.write_bytes(p.read_bytes()+b'BAD')
    bad=reporter.report_run(out,final=True)
    assert bad['errors'] and bad['status']!='DONE'
    result=dict(status='PASS',new_research_MC_samples=0,hand_computable_trials=8,
                variable_Q_relative_mean_NMSE_and_pooled_ratio='PASS',exact_threshold_and_CP='PASS',
                families_not_pooled='PASS',completed_raw_mutation_rejected='PASS',
                scope='synthetic report arithmetic controls, not operand/native qualification')
    save(out/'qualification.json',result);return result
