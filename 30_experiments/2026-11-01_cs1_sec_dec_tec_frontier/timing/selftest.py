"""Tiny real-producer representation and bounded-import controls; zero research MC."""
from pathlib import Path
import argparse,gzip,hashlib,json,shutil,tempfile,time
from src import backend,codegen,events
from . import replay,packed,streaming

def run():
    build=backend.prepare();model=replay.prepare();compared=0;negatives=0;native_controls=0;started=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='cs1_timing_controls_') as temporary:
        root=Path(temporary)
        for t in (1,2,3):
            for codec in ('full_v1','state_delta_v1'):
                p=dict(M=4,N=8,g=4,L=2,t=t,architecture='wx_pud_hierarchical_checked_tree',schedule='balanced_tree_growing_level_width',graph_version='canonical_full_tree_v1',p=1.0,input_family='synthetic_fullrange',code_hash=codegen.digest(codegen.design.coefficients(4,t)),code_variant=codegen.code_variant(4,t),events_enabled=True,event_codec=codec,attribution_vectors=True)
                directory=root/f't{t}_{codec}';cfg=dict(profile=p,stage='deterministic_control',job_id='tiny',producer_id='tiny',chunk_id='tiny0',seed_namespace='TINY_DETERMINISTIC_P1_IMPLEMENTATION_CONTROL',trial_ids=[0],seeds=[dict(W=1,x=2,data=3,check=4)],policies=['M0','M1','P0'])
                backend.run_chunk(cfg,directory,build);native_controls+=1
                path=directory/'events.jsonl.gz';all_events=list(events.iter_service_events(cfg,path));lean=packed.load_events(path,[0],p)[0]
                for policy in ('M1','P0'):
                    reference=[v for v in all_events if v['policy']==policy]
                    for barrier in (False,True):
                        a=replay.replay_trial(p,reference,build=model,policy=policy,barrier=barrier);b=replay.replay_trial(p,lean,build=model,policy=policy,barrier=barrier)
                        a.pop('host_replay_seconds');b.pop('host_replay_seconds');assert a==b,(t,codec,policy,barrier)
                        compared+=1
                try:packed.load_events(path,[0],p,max_bytes=1)
                except packed.TimingEventMemoryLimit:negatives+=1
                else:raise AssertionError('preallocation bytecap bypass')
                if t==2:
                    for label,record,field,bad in [('code','trace_header','code_hash','bad'),('variant','trace_header','code_variant','wrong'),('graph','trace_header','graph_version','wrong'),('kernel','trace_header','kernel_input_sha256','bad'),('boundary','trial_boundary','all_native_events_precede_this_boundary',False),('footer','trace_footer','status','FAILED')]:
                        damaged=root/f'{codec}_{label}';shutil.copytree(directory,damaged)
                        rows=[json.loads(line) for line in gzip.open(path,'rt')]
                        row=next(v for v in rows if v['record_type']==record);row[field]=bad
                        altered=damaged/'events.jsonl.gz'
                        with gzip.open(altered,'wt') as f:
                            for value in rows:f.write(json.dumps(value)+'\n')
                        result=json.loads((damaged/'result.json').read_text());result['events_sha256']=streaming.digest(altered);(damaged/'result.json').write_text(json.dumps(result))
                        try:streaming.import_chunk(damaged/'config.json',altered,damaged/'spools',[0])
                        except ValueError:negatives+=1
                        else:raise AssertionError('corrupt binding accepted: '+label)
    return dict(status='PASS',zero_new_research_MC=True,deterministic_native_endpoint_controls=native_controls,codec_policy_barrier_exact_comparisons=compared,negative_bound_or_envelope_controls=negatives,new_MC_samples=0,elapsed_seconds=time.monotonic()-started,
      source_hashes={str(Path(__file__).parent/name):hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in ('replay.py','packed.py','streaming.py','scheduler.cpp')})

if __name__=='__main__':print(json.dumps(run(),indent=2))
