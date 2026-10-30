"""Reproduce final EXP30-03 combined reports into a NEW directory.

Input plans/raw data are read-only. No simulator, RNG, trial sampling or prior
report overwrite is performed. Published scalar metrics can reproduce numerical
quality/CI tables if dense vectors were externalized; that fallback is explicit.
"""
from datetime import datetime
import argparse
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

sys.dont_write_bytecode=True
for _thread_variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_thread_variable]='1'
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import archive_evidence
import reporting

STAGES=('safety','pilot','refinement','confirmation')


def load(path):
    return json.loads(Path(path).read_text())


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def sha(path):
    return archive_evidence.digest(path)


def inside(path,root):
    if not Path(path).resolve(strict=False).is_relative_to(root):
        raise ValueError('report input path escapes the declared run: '+str(path))


def choose_plans(root):
    choices={}
    for stage in STAGES:
        ordinary=root/stage/'plan.json'
        extra=(root/'refinement_extra_points/combined_plan.json' if stage=='refinement' else
               root/'confirmation_supplement/combined_plan.json' if stage=='confirmation' else ordinary)
        source=extra if extra.exists() else ordinary
        if source.exists():
            inside(source,root)
            choices[stage]=source
    if not choices:raise ValueError('no stage plans exist in the supplied run')
    return choices


def snapshot_record(path,root):
    info=path.stat()
    return dict(path=str(path.relative_to(root)),bytes=info.st_size,mtime_ns=info.st_mtime_ns,
                mode=info.st_mode,sha256=sha(path))


def validate_reporter_provenance(root,synthetic_metadata=False):
    source_hashes=root/'source_hashes.json'
    if not source_hashes.exists():
        if synthetic_metadata:return dict(status='ISOLATED_METADATA_TEST_NO_FROZEN_SOURCE')
        raise ValueError('restore original source_hashes.json before reproducing real run reports')
    relative=str((HERE/'reporting.py').relative_to(HERE.parents[1]))
    initial=load(source_hashes).get(relative);current=sha(HERE/'reporting.py')
    if initial==current:return dict(status='UNCHANGED_FROZEN_REPORTER',sha256=current)
    old='ba70a34b0520cb47e110b9e51a98ad41182520f149e2a0a5e1b493011f2cc2be'
    repaired='5f97ca6e7b81f450d278fb1a29845d314553a7c5a64c18843bcccd8404970926'
    if initial!=old or current!=repaired:raise ValueError('unapproved reporter source differs from the run')
    from postprocessing_provenance import validate_postprocessing_repair
    proof=validate_postprocessing_repair(root)
    if (proof.get('status')!='PASS_POSTRUN_REPORTER_ONLY' or proof.get('allowed_path')!=relative or
            proof.get('original_sha256')!=old or proof.get('repaired_sha256')!=repaired):
        raise ValueError('strict postrun reporter repair proof differs')
    return proof


def rebase_output(path,view,root,output,aliases):
    """No output factor/error path may reference the disposable metadata view."""
    if path.suffix=='.gz':
        with gzip.open(path,'rt') as stream:lines=stream.read().splitlines()
        rebased=[]
        for line in lines:
            if not line.strip():continue
            row=json.loads(line)
            if isinstance(row,dict) and 'residual_factor_file' in row:
                raw=root/row['residual_factor_file'];inside(raw,root)
                if not raw.exists():raise ValueError('residual covariance factor points to unavailable dense data: '+str(raw))
                row['residual_factor_file']=os.path.relpath(raw,output)
            text=json.dumps(row,separators=(',',':'))
            for alias,actual in aliases.items():text=text.replace(alias,os.path.relpath(actual,output))
            text=text.replace(str(view),os.path.relpath(root,output))
            rebased.append(text)
        with gzip.open(path,'wt') as stream:
            for line in rebased:stream.write(line+'\n')
    elif path.suffix in ('.json','.csv','.md','.txt','.log'):
        text=path.read_text()
        for alias,actual in aliases.items():text=text.replace(alias,os.path.relpath(actual,output))
        path.write_text(text.replace(str(view),os.path.relpath(root,output)))


def render(run,output,stopped_check=None):
    root=Path(run).resolve(strict=True)
    output=Path(output).absolute()
    if output.is_symlink():raise ValueError('output cannot be a symlink')
    output=output.resolve(strict=False)
    if output==root or output.is_relative_to(root):
        raise ValueError('output must be separate from the read-only input run')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise FileExistsError('output must be a new or empty directory; prior reports are never overwritten')
    preflight=stopped_check(root) if stopped_check else archive_evidence.quiescence(root)
    reporter_provenance=validate_reporter_provenance(root,synthetic_metadata=stopped_check is not None)
    choices=choose_plans(root)
    output.mkdir(parents=True,exist_ok=True)
    available=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{available[0]})
    records={};plans={};fallback=[];unavailable=[];aliases={};scalar_coordinate_stats={}
    def record(path):
        inside(path,root)
        if path.exists() and path.is_file():records[str(path.relative_to(root))]=snapshot_record(path,root)
    for name in ('manifest.json','config_snapshot.json','implementation_commit.json','source_hashes.json',
                 'postprocessing_repair_predeclaration.json','postprocessing_repair_receipt.json'):
        record(root/name)
    with tempfile.TemporaryDirectory(prefix='exp30_reproduce_readonly_view_') as tmp:
        view=Path(tmp)
        for stage,source in choices.items():
            record(source);plan=load(source);plans[stage]=plan
            stage_view=view/stage;stage_view.mkdir();save(stage_view/'plan.json',plan)
            (stage_view/'jobs').mkdir()
            ids=[j['job_id'] for j in plan['jobs']]
            if len(ids)!=len(set(ids)):raise ValueError('duplicate planned job IDs')
            for job in plan['jobs']:
                jid=job['job_id']
                if Path(jid).name!=jid or jid in ('.','..'):raise ValueError('unsafe job identifier')
                actual=root/stage/'jobs'/jid;inside(actual,root)
                if not actual.exists():
                    unavailable.append(dict(stage=stage,job_id=jid,reason='job directory absent'))
                    continue
                record(actual/'result.json')
                dense=actual/'trials.jsonl.gz';metrics=actual/'metrics.jsonl.gz'
                job_view=stage_view/'jobs'/jid
                if dense.exists():
                    record(dense);job_view.symlink_to(actual,target_is_directory=True)
                elif metrics.exists():
                    # Alias original saved physical-attempt scalar records,
                    # without inventing vectors or creating a new sample.
                    record(metrics);job_view.mkdir()
                    for name in ('result.json','job.json'):
                        source_file=actual/name
                        if source_file.exists():
                            inside(source_file,root);(job_view/name).symlink_to(source_file)
                    (job_view/'trials.jsonl.gz').symlink_to(metrics)
                    aliases[str(job_view/'trials.jsonl.gz')]=metrics
                    coordinate={}
                    with gzip.open(metrics,'rt') as stream:
                        try:
                            for line in stream:
                                row=json.loads(line)
                                for policy,payload in row.get('policies',{}).items():
                                    value=coordinate.setdefault(policy,dict(known_zero_count=True,zero_coordinate_error_attempts=0,
                                        known_max=True,max_relative=0.))
                                    if 'nonzero_error_at_zero_gold_coordinates' in payload:
                                        value['zero_coordinate_error_attempts']+=int(payload['nonzero_error_at_zero_gold_coordinates']>0)
                                    else:value['known_zero_count']=False
                                    if payload.get('max_coordinate_relative_error') is not None:
                                        value['max_relative']=max(value['max_relative'],payload['max_coordinate_relative_error'])
                                    else:value['known_max']=False
                        except (OSError,EOFError,json.JSONDecodeError):
                            # The immutable reporter marks readable prefixes as
                            # partial/corrupt; unknown diagnostics remain NA.
                            for value in coordinate.values():value['known_zero_count']=value['known_max']=False
                    for policy,value in coordinate.items():scalar_coordinate_stats[stage,jid,policy]=value
                    fallback.append(dict(stage=stage,job_id=jid,source_metrics_path=os.path.relpath(metrics,output),
                        source_metrics_sha256=sha(metrics),samples='same original saved trials, not resampling',
                        limitation='no dense error vectors: mean/covariance factors cannot be recovered from scalar metrics'))
                else:
                    job_view.symlink_to(actual,target_is_directory=True)
                    unavailable.append(dict(stage=stage,job_id=jid,reason='neither dense nor scalar records restored'))
        receipt=reporting.aggregate(view)
        for path in view.iterdir():
            if path.name in STAGES:continue
            if path.is_dir():
                shutil.copytree(path,output/path.name)
            elif path.is_file():
                rebase_output(path,view,root,output,aliases)
                shutil.copy2(path,output/path.name)
        # The frozen dense evaluator cannot derive coordinate diagnostics from
        # missing vectors. Restore saved scalar diagnostics where available;
        # otherwise mark NA rather than silently using a fabricated zero.
        if scalar_coordinate_stats:
            with (output/'frontier.csv').open() as stream:
                reader=csv.DictReader(stream);fields=reader.fieldnames;frontier=list(reader)
            for row in frontier:
                values=scalar_coordinate_stats.get((row['stage'],row['job_id'],row['policy']))
                if values is not None:
                    row['infinite_coordinate_relative_error_attempts']=values['zero_coordinate_error_attempts'] if values['known_zero_count'] else 'NA'
                    row['max_nonzero_coordinate_relative_error']=values['max_relative'] if values['known_max'] else 'NA'
            with (output/'frontier.csv').open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(frontier)
        # These are immutable input metadata copies, never source/raw copies.
        plan_dir=output/'input_plans';plan_dir.mkdir()
        for stage,plan in plans.items():save(plan_dir/(stage+'.json'),plan)
        for relative,recorded in records.items():
            source=root/relative;current=source.stat()
            if current.st_size!=recorded['bytes'] or current.st_mtime_ns!=recorded['mtime_ns'] or current.st_mode!=recorded['mode']:
                raise RuntimeError('input changed while reproducing reports: '+relative)
        with gzip.open(output/'source_records.jsonl.gz','wt') as stream:
            for relative,recorded in sorted(records.items()):
                stream.write(json.dumps({**recorded,'source_path_from_report':os.path.relpath(root/relative,output)},separators=(',',':'))+'\n')
        reproduction=dict(status='PASS',generated_at=datetime.now().astimezone().isoformat(),
            source_run_from_report=os.path.relpath(root,output),input_run_modified=False,statistical_resampling=False,
            physical_attempts_executed=0,
            selected_plans={stage:dict(source_relative_path=str(path.relative_to(root)),sha256=sha(path)) for stage,path in choices.items()},
            metadata_view='temporary read-only aliases; disposed after generation; all output references rebased to actual input ROOT',
            scalar_fallback_jobs=fallback,unavailable_jobs=unavailable,
            covariance_scope='dense jobs only; scalar fallback does not fabricate residual vectors/mean/covariance',
            scalar_coordinate_scope='saved scalar zero-coordinate/max-relative diagnostics restored where present; absent diagnostics are NA',
            reproduced_reporting_receipt=receipt,
            report_combined_source_sha256=sha(__file__),
            frozen_reporting_source_sha256=reporter_provenance.get('original_sha256',sha(HERE/'reporting.py')),
            postprocessing_reporting_source_sha256=sha(HERE/'reporting.py'),
            reporter_provenance=reporter_provenance,
            strict_repair_receipt='postprocessing_repair_receipt.json' if (root/'postprocessing_repair_receipt.json').exists() else None,
            strict_repair_receipt_sha256=sha(root/'postprocessing_repair_receipt.json') if (root/'postprocessing_repair_receipt.json').exists() else None,
            preflight=preflight)
        save(output/'report_reproduction.json',reproduction)
        with (output/'RESULT_ANALYSIS.md').open('a') as stream:
            stream.write('\n## Read-only combined-report reproduction\n\n'
                'This report uses saved physical-attempt records only; no simulator or statistical sampling was executed. '
                'The selected combined refinement/confirmation plans are identified and copied under `input_plans/`; '
                'original input plans and all prior reports remain untouched. Replay/covariance factor paths resolve to the original run '
                'relative to this report directory, not to the disposable metadata view.\n')
            if reporter_provenance.get('status')=='PASS_POSTRUN_REPORTER_ONLY':
                stream.write('\nThe original sampling-phase reporter hash is preserved. The current report code includes only '
                    'the strict recorded postrun duplicate-workload-key guard/pop repair. Sampling core, decoder, seeds, '
                    'final-output arithmetic and confidence arithmetic are unchanged; the receipt and its hash are recorded '
                    'in `report_reproduction.json`.\n')
            if fallback:
                stream.write(f'\n**{len(fallback)} jobs use retained scalar metrics because dense vectors were not restored.** '
                    'Exact squared error/reference norms still reproduce final quality counts and confidence intervals. '
                    'No unavailable residual mean/covariance vector is fabricated; restore the indexed dense archive/server originals '
                    'to reproduce those factors. See `report_reproduction.json` for each data source.\n')
            if unavailable:
                stream.write(f'\n{len(unavailable)} jobs lack restored attempt records; their cells remain unmeasured/NA.\n')
        # The frozen report's temporary input checksums are replaced by hashes
        # of actual output artifacts; source hashes have their separate index.
        checks={str(p.relative_to(output)):sha(p) for p in sorted(output.rglob('*'))
                if p.is_file() and p.name!='report_checksums.json'}
        save(output/'report_checksums.json',checks)
        # Strong check: no final text/factor points into the destroyed view.
        for path in output.rglob('*'):
            if not path.is_file():continue
            if path.suffix=='.gz':
                with gzip.open(path,'rt') as stream:text=stream.read()
            elif path.suffix in ('.json','.csv','.md','.txt','.log'):text=path.read_text()
            else:continue
            if str(view) in text:raise AssertionError('ephemeral report-view path leaked into output')
    return reproduction


def selftest():
    import plan_jobs
    with tempfile.TemporaryDirectory(prefix='exp30_combined_report_selftest_') as tmp:
        root=Path(tmp)/'source';root.mkdir();output=Path(tmp)/'report'
        config=load(HERE/'config.json')
        config['stages']['confirmation']['attempts_per_profile']=2
        config['stages']['refinement']['attempts_per_profile']=2
        base=dict(architecture='bitplane_segment',M=4,N=16,g=1,code='TEC',L=1,p=9.2e-5,
                  layout='uniform_width',input_family='synthetic_fullrange')
        ordinary={stage:plan_jobs.make_plan(config,stage,[base]) for stage in ('refinement','confirmation')}
        combined={stage:plan_jobs.make_plan(config,stage,[base,{**base,'L':2}]) for stage in ordinary}
        save(root/'manifest.json',dict(experiment_id='EXP-20261030-03',status='DONE_BOUNDED'))
        for stage,plan in ordinary.items():
            (root/stage).mkdir();save(root/stage/'plan.json',plan)
        for stage,relative in (('refinement','refinement_extra_points/combined_plan.json'),
                               ('confirmation','confirmation_supplement/combined_plan.json')):
            source=root/relative;source.parent.mkdir();save(source,combined[stage])
        original_plan_hashes={str(path.relative_to(root)):sha(path) for path in root.rglob('plan.json')}
        dense_files=[]
        for stage,plan in combined.items():
            for job in plan['jobs']:
                folder=root/stage/'jobs'/job['job_id'];folder.mkdir(parents=True)
                save(folder/'result.json',dict(status='DONE',completed_attempts=2,
                    costs=dict(MAJ=10,capture_field_bytes=4,normal_verification_terms=0)))
                with gzip.open(folder/'trials.jsonl.gz','wt') as stream:
                    for trial in range(2):
                        stream.write(json.dumps(dict(trial=trial,policies={policy:dict(output=[100],gold=[100],error=[0],
                            squared_error=0,squared_norm=10000,quality1=True,quality2=True,quality3=True,returned=True)
                            for policy in job['policy_labels']}))+'\n')
                dense_files.append(folder/'trials.jsonl.gz')
        before={str(p.relative_to(root)):(sha(p),p.stat().st_mode) for p in root.rglob('*') if p.is_file()}
        first=render(root,output,stopped_check=lambda r:dict(status='ISOLATED_METADATA_UNIT_TEST'))
        assert all(source['source_relative_path']!='refinement/plan.json' for stage,source in first['selected_plans'].items() if stage=='refinement')
        assert first['reproduced_reporting_receipt']['policy_rows']==16
        with gzip.open(output/'residual_moments.jsonl.gz','rt') as stream:
            for line in stream:
                row=json.loads(line)
                assert not Path(row['residual_factor_file']).is_absolute()
                assert (output/row['residual_factor_file']).resolve().is_file()
        for relative,digest in original_plan_hashes.items():assert sha(root/relative)==digest
        assert before=={str(p.relative_to(root)):(sha(p),p.stat().st_mode) for p in root.rglob('*') if p.is_file()}
        try:render(root,output,stopped_check=lambda r:{})
        except FileExistsError:pass
        else:raise AssertionError('prior report overwritten')
        try:render(root,root/'new_report',stopped_check=lambda r:{})
        except ValueError:pass
        else:raise AssertionError('input run was used as writable output')
        # Metadata-only fresh checkout: same sample metrics, no fabricated vectors.
        for path in dense_files:
            with gzip.open(path,'rt') as stream:rows=[json.loads(line) for line in stream]
            for row in rows:
                for payload in row['policies'].values():
                    for key in ('output','gold','error'):payload.pop(key)
            with gzip.open(path.with_name('metrics.jsonl.gz'),'wt') as stream:
                for row in rows:stream.write(json.dumps(row)+'\n')
            path.unlink()
        scalar_output=Path(tmp)/'scalar_report'
        before_scalar={str(p.relative_to(root)):(sha(p),p.stat().st_mode) for p in root.rglob('*') if p.is_file()}
        second=render(root,scalar_output,stopped_check=lambda r:dict(status='ISOLATED_METADATA_UNIT_TEST'))
        assert len(second['scalar_fallback_jobs'])==len(dense_files)
        assert second['reproduced_reporting_receipt']['policy_rows']==first['reproduced_reporting_receipt']['policy_rows']
        assert before_scalar=={str(p.relative_to(root)):(sha(p),p.stat().st_mode) for p in root.rglob('*') if p.is_file()}
        def quality_table(path):
            with path.open() as stream:rows=list(csv.DictReader(stream))
            names=('complete_attempts','successful_1pct','successful_2pct','successful_3pct','estimate_1pct',
                   'lower95','upper95','lower_one_sided95','E2_p95','E2_p99','target_99','target_95','target_90')
            return {(r['stage'],r['job_id'],r['policy']):tuple(r[k] for k in names) for r in rows}
        assert quality_table(scalar_output/'frontier.csv')==quality_table(output/'frontier.csv')
        for target in (output,scalar_output):
            for relative,digest in load(target/'report_checksums.json').items():assert sha(target/relative)==digest
    return dict(status='PASS',physical_attempts=0,scope='TemporaryDirectory metadata only',
        checks=['combined refinement and confirmation plans','original inputs/plans unchanged','no prior report overwrite',
                'relative covariance references resolve actual ROOT','no ephemeral view references','scalar exact-norm fallback without resampling',
                'explicit missing covariance scope','final output checksums'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--selftest',action='store_true')
    args=parser.parse_args()
    if args.selftest:print(json.dumps(selftest()))
    else:
        if args.run is None or args.output is None:parser.error('--run ROOT and --output NEW_EMPTY_DIR required')
        print(json.dumps(render(args.run,args.output)))
