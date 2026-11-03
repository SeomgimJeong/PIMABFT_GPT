"""Read-only identity/service audit; fail closed at missing physical-storage gate."""
from __future__ import annotations
import argparse
from collections import Counter
import csv
from datetime import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import sys
import tempfile
import time
from reference import K,decode_syndrome,quality,syndrome,controls

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
MISSING=[
 'Per-node physical result-storage allocation, owner/version and last-consumer lifetime are not recorded.',
 'Original scheduler has no finite child-payload/destination allocator to match across policies.',
 'Large-target scheduler omits digital capture/admit/response/commit/ACK timestamps (it emits those only for n<=256).',
 'Physical row/MAT ownership, finite payload capacity and destination allocation cannot be inferred from aggregate queues.',
 'Compact events preserve aggregate local innovation, syndrome, candidate patch and fault counts, not individual semantic MAJ-site sample records.',
 'Original full W/x bytes and all clean internal numeric tuples are not included in this n1 record; this audit does not execute an input exporter or producer.',
]

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()
def load(path):return json.loads(Path(path).read_text())
def stamp():return datetime.now().astimezone().isoformat()
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    with os.fdopen(fd,'w') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def write_csv(path,rows):
    with Path(path).open('w',newline='') as f:
        keys=list(dict.fromkeys(k for row in rows for k in row))
        w=csv.DictWriter(f,keys,lineterminator='\n');w.writeheader();w.writerows(rows)
def record(path):
    with gzip.open(path,'rt') as f:
        first=json.loads(next(f));assert next(f,None) is None,'n1 raw stream has multiple records'
        return first
def inventory(folder,names):
    return {name:dict(path=str((folder/name).relative_to(REPO)),bytes=(folder/name).stat().st_size,
        mode=(folder/name).stat().st_mode&0o777,sha256=sha(folder/name)) for name in names}

def identify(config):
    root=REPO/config['source_run'];folder=root/config['source_chunk']
    frozen=load(root/'benchmark/plan.json')
    found=[j for j in frozen['jobs'] if (j['profile']['g'],j['profile']['L'],j['profile']['t'])==(4,1,2)]
    assert len(found)==1 and found[0]['attempts']==1 and found[0]['trial_ids']==[0]
    cfg=load(folder/'config.json');result=load(folder/'result.json');p=cfg['profile']
    assert cfg['job_id']==found[0]['job_id'] and cfg['profile']==found[0]['profile']
    assert cfg['seed_namespace']==found[0]['seed_namespace'] and cfg['trial_ids']==[0]
    assert result['status']=='DONE' and result['native_returncode']==0 and result['CRC_EOF_verified'] is True
    assert result['completed_trial_ids']==[0] and result['event_trace_complete'] is True
    assert (p['M'],p['N'],p['g'],p['L'],p['t'],p['p'])==(4096,4096,4,1,2,1.7e-6)
    assert p['graph_version']=='canonical_full_tree_v1' and p['event_codec']=='state_delta_v1'
    assert p['code_hash']==config['matrix_sha256'] and p['code_variant']=='dec_compact_prefix4_v1'
    assert hashlib.sha256(canonical(K).encode()).hexdigest()==config['matrix_sha256']
    assert result['graph']['K']==[list(row) for row in K]
    assert result['graph']['role_source_bits']==[8,8,8,8,10,11,11,11]
    assert result['graph']['runtime_bounds']['root_role_bits']==[28,28,28,28,30,31,31,31]
    build=load(root/'build_receipt.json')
    assert build['source_signature']==config['source_signature']
    assert result['raw_sha256']==config['source_raw_sha256'] and sha(folder/result['trial_file'])==config['source_raw_sha256']
    assert result['events_sha256']==config['source_events_sha256'] and sha(folder/result['events_file'])==config['source_events_sha256']
    native_sources={rel:expected for rel,expected in build['source_hashes'].items()}
    assert all(sha(REPO/rel)==expected for rel,expected in native_sources.items()),'frozen native source changed'
    # The read-only audit uses none of the postrun reporter changes.
    initial=load(root/'source_hashes.json')
    later_changes=[rel for rel,expected in initial.items() if sha(REPO/rel)!=expected]
    assert later_changes==['30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/reporting.py'] or not later_changes
    row=record(folder/result['trial_file'])
    assert row['trial_id']==row['trial']==0 and row['seeds']==cfg['seeds'][0]
    expected_seeds={key:int.from_bytes(hashlib.sha256(canonical([cfg['seed_namespace'],0,key]).encode()).digest()[:8],'big') for key in ('W','x','data','check')}
    assert row['seeds']==expected_seeds
    c=row['counters']['P0']
    assert c['tuples']==c['decoder_calls']==config['expected_normal_requests']
    assert c['alarm_calls']==config['expected_alarm_requests']
    assert c['solver_steps']+4*c['alarm_calls']==config['expected_isolated_core_spacing_work_cycles']
    assert c['published_wrong_tuples']==c['miscorrected']==c['wrong_accepted']==0
    assert c['exact_restored_tuples']==config['expected_normal_requests']
    names=['config.json','result.json','kernel_input.txt',result['trial_file'],result['events_file'],result['metrics_file']]
    return root,folder,cfg,result,row,dict(status='IDENTIFIED',source_run=str(root),source_chunk=str(folder),
        job_id=cfg['job_id'],trial_id=0,profile=p,seed_namespace=cfg['seed_namespace'],seeds=row['seeds'],
        native_source_signature=build['source_signature'],native_source_hashes=native_sources,
        original_sampling_git_anchor='b5868c0',original_manifest_base_commit=load(root/'manifest.json').get('base_commit'),
        later_reporter_only_changes=later_changes,reporter_executed=False,native_binary_executed=False,
        fixture_W_hash=row['fixture_W_hash'],fixture_x_hash=row['fixture_x_hash'],
        semantic_fault_stream_hashes=row['fault_stream_hashes'],original_files=inventory(folder,names))

def dense(pairs):
    assert isinstance(pairs,list)
    assert [p[0] for p in pairs]==sorted(set(p[0] for p in pairs))
    out=[0]*8
    for role,value in pairs:
        assert type(role) is int and 0<=role<8 and type(value) is int and value!=0
        out[role]=value
    return tuple(out)

def scan(config,folder,cfg,result,row):
    stream=folder/result['events_file'];counts=Counter();seen=set();header=None;footer=None;boundary=None
    level_counts=Counter();P0_hash=hashlib.sha256();decoder_hash=hashlib.sha256()
    for role in ('M1','P0'):
        assert row['counters'][role]['faults']==row['counters'][role]['data_faults']+row['counters'][role]['check_faults']
    with gzip.open(stream,'rt') as f:
        for line in f:
            x=json.loads(line);kind=x['record_type']
            if kind=='trace_header':
                assert header is None and not seen;header=x
                assert x['config_sha256']==sha(folder/'config.json') and x['kernel_input_sha256']==sha(folder/'kernel_input.txt')
                assert x['build_source_signature']==config['source_signature'] and x['code_hash']==config['matrix_sha256']
                assert x['graph_version']=='canonical_full_tree_v1' and x['codec']=='state_delta_v1' and x['trial_ids']==[0]
            elif kind=='state_delta_event':
                assert header is not None and boundary is None and footer is None
                v=x['v'];assert len(v)==10 and all(type(z) is int for z in v)
                trial,policy,first,start,terms,level,state,steps,flags,F=v
                assert trial==0 and policy in (0,1) and flags&~15==0
                assert first%4==0 and 0<=first<4096 and terms==1<<level and 0<=level<=12
                assert start%terms==0 and start+terms<=4096 and F>=0 and steps>=0
                key=(policy,first,start,terms);assert key not in seen;seen.add(key)
                eta=dense(x['eta']);patch=dense(x['patch']);s=tuple(x['syndrome'])
                assert len(s)==4 and all(type(z) is int for z in s)
                assert bool(flags&4)==any(s)
                label=('M1','P0')[policy];counts[label+'_events']+=1;counts[label+'_faults']+=F
                if policy==0:
                    assert state==-1 and steps==0 and patch==(0,)*8 and not flags&3
                else:
                    result_ref=decode_syndrome(s)
                    assert result_ref['state']==state and result_ref['steps']==steps
                    assert patch==tuple(-v for v in result_ref['error'])
                    # This fixed trace has exact committed tuples at every node.
                    # With exact children, the stored local eta is its raw residual;
                    # the qualified codec emits every nonzero eta/alarm/fault node.
                    assert syndrome(eta)==s
                    committed_delta=tuple(a+b if flags&1 else a for a,b in zip(eta,patch))
                    assert committed_delta==(0,)*8
                    assert not flags&2
                    if any(s):
                        counts['P0_alarms']+=1;counts['P0_solver_steps']+=steps;counts['P0_core_spacing_work']+=steps+4
                        assert flags&1 and state==1
                        counts['P0_feedback_bits']+=sum(b+8+level for b in (8,8,8,8,10,11,11,11))
                    else:assert state==0 and steps==0 and not flags&1
                    level_counts[level]+=1
                    P0_hash.update(canonical([first,start,terms,eta,patch,s,flags]).encode()+b'\n')
                    decoder_hash.update(canonical([first,start,terms,result_ref]).encode()+b'\n')
            elif kind=='trial_boundary':
                assert boundary is None and x['trial_id']==0 and x['all_native_events_precede_this_boundary'] is True
                assert x['event_records']==len(seen);boundary=x
            elif kind=='trace_footer':
                assert footer is None and boundary is not None
                assert x['status']=='DONE' and x['completed_trial_ids']==[0] and x['event_records']==len(seen)
                footer=x
            else:raise AssertionError('unexpected trace record '+kind)
    assert header and footer and boundary
    assert len(seen)==result['event_records']==row['sparse_event_count']
    for label in ('M1','P0'):
        assert counts[label+'_events']==result['event_records_by_policy'][label]
        assert counts[label+'_faults']==row['counters'][label]['faults']
    assert counts['P0_alarms']==config['expected_alarm_requests']
    assert counts['P0_solver_steps']==row['counters']['P0']['solver_steps']
    assert counts['P0_core_spacing_work']==config['expected_isolated_core_spacing_work_cycles']
    assert counts['P0_feedback_bits']==row['policy_costs']['P0']['feedback_bits']
    checks=(4096//4)*(2*4096-1);assert checks==config['expected_normal_requests']
    q=quality(row['outputs']['P0'],row['gold']);assert q['exact']
    return dict(status='PASS_SAVED_STREAM_AND_SYMBOLIC_RESIDUAL_AUDIT',**dict(counts),normal_requests=checks,
        gzip_CRC_EOF_verified=True,trial_boundaries=1,explicit_P0_event_levels=dict(level_counts),
        original_P0_exact_root_quality=q,P0_residual_induction_sha256=P0_hash.hexdigest(),
        independent_decoder_decisions_sha256=decoder_hash.hexdigest(),
        exact_intrinsic_spacing_work_interpretation='sum(m+4) for recorded alarms; not elapsed/root latency',
        residual_scope='Exact source-code omission rule plus each saved P0 eta/patch gives zero residual inductively; full numeric internal words and alternate-schedule publication/consumer equality remain unverified',
        no_original_or_new_producer_execution=True,no_new_fault_draws=True,new_independent_MC_samples=0)

def execute(args):
    config=load(HERE/'config.json');started=time.monotonic()
    affinity=sorted(os.sched_getaffinity(0));cpu=affinity[0]
    os.sched_setaffinity(0,{cpu})
    out=(args.output or HERE.parent/'runs'/config['experiment_id']/datetime.now().astimezone().strftime('audit_%Y%m%dT%H%M%S_%f%z')).resolve()
    out.mkdir(parents=True,exist_ok=False)
    manifest=dict(experiment_id=config['experiment_id'],status='RUNNING',mode=args.mode,started_at=stamp(),
        pid=os.getpid(),cpu=cpu,workers=1,reserved_logical_cpus=affinity[-1:] if len(affinity)>1 else [],
        wall_seconds_cap=None,RAM_cap_bytes=None,new_MC_samples=0,producer_execution=False)
    save(out/'manifest.json',manifest);save(out/'config_snapshot.json',config)
    save(out/'source_hashes.json',{str(p.relative_to(REPO)):sha(p) for p in sorted(HERE.iterdir()) if p.suffix in ('.py','.json','.sh')})
    try:
        protocol=controls();save(out/'protocol_controls.json',protocol)
        if args.mode=='validate':
            manifest['status']='VALIDATION_ONLY_PASS'
        else:
            assert shutil.disk_usage(out).free>=config['host']['minimum_free_disk_bytes'],'disk free reserve'
            root,folder,cfg,result,row,identity=identify(config)
            save(out/'approved_slice.json',identity)
            checked=scan(config,folder,cfg,result,row);save(out/'saved_trace_validation.json',checked)
            assert inventory(folder,list(identity['original_files']))==identity['original_files'],'original evidence changed'
            missing=dict(status='UNIDENTIFIABLE_PHYSICAL_MATCHED_RESOURCE_TIMING',source_trace_identified=True,
                saved_node_delta_and_service_audit='PASS',native_or_fault_replay_executed=False,
                all_internal_numeric_publications_and_consumers_compared=False,missing=MISSING,
                policies=config['policies'],new_MC_samples=0)
            save(out/'trace_identity_and_reconstructability.json',missing)
            save(out/'publication_consumer_equivalence.json',dict(status='UNVERIFIED_NOT_RUN',reason=MISSING,
                zero_residual_original_P0_verified=True,alternate_schedule_word_comparison_performed=False))
            save(out/'critical_path_and_last_root.json',dict(status='UNIDENTIFIABLE',actual_last_root_latency=None,
                actual_policy_speedup=None,reason='No original matched payload/destination-resource and full-handshake evidence',
                deterministic_protocol_controls={k:v['last_root_ACK'] for k,v in protocol['complete_seven_node'].items()},
                new_MC_samples=0))
            save(out/'resources_and_missing_fields.json',dict(status='PARTIAL',missing=MISSING,host_policy=config['host'],
                original_files_read_only=True,peak_RSS_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024))
            write_csv(out/'three_policy_timeline_metrics.csv',[dict(policy=p,status='UNIDENTIFIABLE',
                last_root_latency_cycles='',speedup_percent='',source_normal_requests=8387584,
                source_alarm_requests=19088,source_isolated_alarm_work=168261,physical_storage_budget='UNRECORDED') for p in config['policies']])
            write_csv(out/'credit_payload_destination_accounting.csv',[dict(policy=p,descriptor_usable_credits=16,
                descriptor_topology='2x8_group_affine' if p=='two_shards' else 'pooled16',
                actual_payload_capacity='UNRECORDED',actual_destination_allocation='UNRECORDED',
                actual_consumer_lifetime='UNRECORDED',matched_physical_resource_claim=False) for p in config['policies']])
            write_csv(out/'protocol_fixture_timeline.csv',[dict(fixture=k,node=e['node'],event=e['event'],cycle=e['cycle'])
                for k,v in protocol['complete_seven_node'].items() for e in v['timeline']])
            manifest['status']='PARTIAL_RECONSTRUCTABILITY_GATE'
            (out/'RESULT_ANALYSIS.md').write_text('\n'.join([
                '# Saved DEC trace: identity and protocol audit', '',
                '**PARTIAL: actual matched-resource three-policy timing is UNIDENTIFIABLE. No speedup claim.**', '',
                'The exact closed g4/L1 benchmark trial0 was identified and hashed. The saved compact stream was fully read through gzip CRC/EOF. Independent integer decoding reproduced saved P0 state/support-work/candidate patches and verified the original zero-residual recurrence.',
                'Measured source counters: V=8,387,584, A=19,088, sum(m+4)=168,261 cycles. The last number is isolated intrinsic work, not elapsed GEMV latency.',
                'The original full P0 output equals its saved gold. No new sampling, producer execution, input exporter, MAJ draws, fault reassignment or quality certification occurred.', '',
                '## Why the timing gate does not pass', '',*['- '+x for x in MISSING], '',
                'Three policy rows remain UNIDENTIFIABLE instead of inventing arrival order, live storage, publication words, physical queues or latency.', '',
                '## Deterministic protocol controls', '',
                'Ownership/generation/epoch/full-ACK, raw-DUE/fit fallback and destination deadlock controls passed. Fixed-ready A/B/C ACKs are global41/42/43, two-shard41/3/42 and tagged41/3/4. Complete seven-node MODEL controls reproduce19→16 when ordering is critical and30→30 when the late alarm remains critical. These are controls, not source-trace speedups.', '',
                '## Reproduce', '',f'`bash {HERE.relative_to(REPO)}/run.sh full --output /absolute/path/to/new-output`',
                'Original raw data remains at the approved_slice.json references; this output contains no duplicate source trace or executable.', '']))
        manifest.update(finished_at=stamp(),elapsed_seconds=time.monotonic()-started,
            peak_RSS_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
        assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<config['host']['output_cap_bytes']
        save(out/'manifest.json',manifest);save(out/'RESULT.json',dict(manifest,completed_audit=True,full_timing_completed=False,
            artifacts={str(p.relative_to(out)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in out.rglob('*') if p.is_file()}))
        print(json.dumps(dict(output=str(out),status=manifest['status'],new_MC_samples=0)),flush=True)
        return 0
    except BaseException as exc:
        manifest.update(status='FAILED',error=f'{type(exc).__name__}: {exc}',finished_at=stamp(),elapsed_seconds=time.monotonic()-started)
        save(out/'manifest.json',manifest);save(out/'failure.json',manifest);raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('doctor','validate','full'),nargs='?',default='full')
    p.add_argument('--output',type=Path);args=p.parse_args()
    if args.mode=='doctor':
        config=load(HERE/'config.json');*_,identity=identify(config)
        print(json.dumps(dict(status='IDENTIFIED_READ_ONLY',identity=identity,missing=MISSING),indent=2));return 0
    return execute(args)

if __name__=='__main__':raise SystemExit(main())
