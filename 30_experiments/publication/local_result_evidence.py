#!/usr/bin/env python3
"""Archive finished local L1/L2 results and a live gem5 snapshot, without runs."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone, timedelta
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

from export_evidence import Export

REPO = Path(__file__).resolve().parents[2]
EXP = REPO/'30_experiments'
MC = EXP/'2026-11-05_dec_g4_L1_L2_random_real/runs/campaign_20261105T144849_377131+0900'
GEM5 = EXP/'runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')


def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()


def mc_export(output):
    assert load(MC/'completion.json')['status'] == 'DONE'
    receipt = load(MC/'final_report_receipt.json')
    summary = load(MC/'report/summary.json')
    assert receipt['completed_trials'] == summary['completed_trials'] == 44000
    assert summary['completed_jobs'] == 5500 and not summary['errors'] and not summary['pending_jobs']
    assert not load(MC/'completion.json')['failures']
    for name, digest in summary['output_sha256'].items():
        assert sha(MC/'report'/name) == digest, name
    e = Export(MC, output/'L1_L2_DONE')
    e.select(p for p in MC.iterdir() if p.is_file() and (p.suffix in ('.json', '.gz') or p.name == 'DONE'))
    e.select(p for p in (MC/'report').iterdir() if p.is_file() and not p.name.startswith('.'))
    e.select(p for p in (MC/'validation').rglob('*.json') if '/report_controls/' not in str(p))
    e.add(MC/'validation/report_controls/qualification.json')
    for folder in ('benchmark', 'random_benchmark'):
        e.select(p for p in (MC/folder).rglob('*') if p.is_file() and
                 (p.suffix in ('.json', '.txt') or p.name == 'trials.jsonl.gz'))
    derived = output/'L1_L2_DONE/raw_job_inventory.jsonl.gz'
    audits = trials = coordinates = rehashed = 0
    cache_modes = Counter()
    with gzip.open(str(derived), 'wt') as stream:
        for provenance in summary['completed_job_provenance']:
            binding = provenance['binding']
            job = binding['job']
            trial = MC/provenance['trial_file']
            audit = MC/job['directory']/'saved_vector_audit.json'
            execution = MC/job['status_file']
            cache_mode = provenance['cache_verification']
            assert cache_mode in ('SHA256_BYTES_VERIFIED', 'SHA256_BYTES_VERIFIED_DURING_GZIP_CRC_READ'), cache_mode
            cache_modes[cache_mode] += 1
            assert sha(audit) == binding['audit_sha256']
            assert sha(execution) == binding['execution_sha256']
            a, x = load(audit), load(execution)
            assert a['status'] == 'PASS' and x['status'] == 'DONE' and x['returncode'] == 0
            assert a['trial_ids'] == list(range(job['start'], job['start']+job['count']))
            assert x['complete_trials'] == job['count']
            assert a['trial_file_sha256'] == x['trial_file_sha256'] == provenance['trial_file_sha256']
            assert a['all_final_integer_output_coordinates'] == job['count']*3*4096
            for relative, digest in binding['configs'].items():
                assert sha(MC/relative) == digest
            st = trial.stat()
            fingerprint = [st.st_size, st.st_mtime_ns, st.st_ino]
            payload_rehashed = fingerprint != binding['fingerprint']
            if payload_rehashed:
                assert sha(trial) == provenance['trial_file_sha256']
                rehashed += 1
            record = dict(job_id=job['job_id'], L=job['L'], fixture_key=job['fixture_key'],
                start=job['start'], count=job['count'], trial_file=provenance['trial_file'],
                trial_file_sha256=provenance['trial_file_sha256'], bytes=st.st_size,
                current_fingerprint=fingerprint, published_report_fingerprint=binding['fingerprint'],
                audit_relative_path=str(audit.relative_to(MC)), audit_sha256=binding['audit_sha256'],
                execution_relative_path=str(execution.relative_to(MC)), execution_sha256=binding['execution_sha256'],
                saved_full_vector_audit_status=a['status'], payload_rehashed_now=payload_rehashed)
            record['original_final_report_byte_verification'] = cache_mode
            stream.write(json.dumps(record, separators=(',', ':'))+'\n')
            audits += 1
            trials += job['count']
            coordinates += a['all_final_integer_output_coordinates']
    assert audits == 5500 and trials == 44000 and coordinates == 540672000
    audit_receipt = output/'L1_L2_DONE/PUBLICATION_JOB_AUDIT.json'
    dump(audit_receipt, dict(status='PASS', jobs=audits, trials=trials,
        saved_final_policy_vectors=132000, saved_integer_coordinates=coordinates,
        audit_execution_config_hashes_freshly_checked=True,
        unchanged_payload_fingerprints=audits-rehashed, changed_fingerprint_payloads_rehashed=rehashed,
        original_final_report_byte_verification_counts=dict(cache_modes),
        raw_payload_policy='Original full-vector audits verified byte SHA. Current audit/execution/config SHA and raw size/mtime/inode checked; only changed fingerprints trigger fresh raw payload SHA.',
        inventory_sha256=sha(derived), new_MC_samples=0))
    result = e.finish('DONE', '44,000 final trials, 5,500 saved-vector audits PASS; real/fresh-random cohorts kept separate. Frozen seeds, all per-trial metrics, final report and raw SHA provenance included.')
    return result, [derived, audit_receipt]


def gem5_export(output):
    e = Export(GEM5, output/'GEM5_RUNNING_SNAPSHOT')
    skipped = []
    names = {'receipt.json', 'validation_receipt.json', 'execution.json', 'command.json', 'stats.txt',
        'config.ini', 'config.json', 'geometry_config.json', 'gemv_cases.json', 'gemv_smoke.json',
        'gemv_full.json', 'analysis.json', 'result.json', 'roi_stats.json', 'lifecycle_validation.json',
        'feature_matrix.json', 'stdout.log', 'stderr.log'}
    paths = set(p for p in GEM5.iterdir() if p.is_file())
    paths.update(p for p in GEM5.rglob('*') if p.is_file() and p.name in names and p.stat().st_size < 8*1024**2)
    for path in sorted(paths):
        try:
            e.add(path)
        except RuntimeError:
            skipped.append(str(path.relative_to(GEM5)))
    m = load(GEM5/'manifest.json')
    pid = m['controller_pid']
    proc = Path('/proc/{}/stat'.format(pid))
    fields = proc.read_text().rsplit(')', 1)[1].split() if proc.exists() else []
    identity = bool(fields and fields[19] == str(m['controller_start_tick']))
    assert m['status'] == 'RUNNING' and identity and fields[0] != 'Z'
    cases = load(GEM5/'native_full/artifacts/gemv_cases.json')
    assert all(c['actual_gem5_exit_code'] == 0 and c['result']['status'] == 'PASS' and c['result']['golden_match'] for c in cases)
    active = [p.name for p in (GEM5/'native_full/artifacts').iterdir() if p.is_dir()
              and p.name.startswith('gemv_') and not (p/'result.json').exists()]
    runtime = output/'GEM5_RUNNING_SNAPSHOT/LIVE_STATE.json'
    dump(runtime, dict(status='VERIFIED_RUNNING_SNAPSHOT', observed_at=now(),
        controller_pid=pid, controller_start_tick=m['controller_start_tick'], controller_identity_matches=identity,
        controller_state=fields[0], full_stage_status=m['stages']['native_full']['status'],
        native_smoke_cases=len(load(GEM5/'native_smoke/artifacts/gemv_cases.json')),
        completed_full_size_cases=[{k:c.get(k) for k in ('L', 'M', 'N', 'mode', 'scenario', 'actual_gem5_exit_code')} for c in cases],
        active_case_directories=active, full_campaign_completed=False, skipped_mutable_files=skipped,
        new_simulations=0, processes_modified=False))
    result = e.finish('RUNNING', 'Controller PID/start tick live-verified. Complete smoke and completed full-size cases plus current command/config/stat snapshots. Full GEMV contract is not complete; active-case stats are not final ROI results.')
    return result, [runtime]


def verify(output):
    index = load(output/'PUBLICATION_INDEX.json')
    assert index['new_simulations'] == 0 and not index['source_files_modified'] and not index['raw_deleted']
    count = size = 0
    manifests = {}
    for item in index['items']:
        root = output/Path(item['export']).name
        assert sha(root/'EXPORT_MANIFEST.json') == (root/'EXPORT_MANIFEST.sha256').read_text().split()[0]
        m = load(root/'EXPORT_MANIFEST.json')
        assert m['source_status'] == item['status']
        assert m['exporter_sha256'] == sha(Path(__file__).with_name('export_evidence.py'))
        manifests[root.name] = {r['original_relative_path']:r for r in m['files']}
        for r in m['files']:
            path = (root/r['published_relative_path']).resolve()
            assert root.resolve() in path.parents
            b = path.read_bytes()
            assert len(b) == r['published_bytes'] and hashlib.sha256(b).hexdigest() == r['published_sha256']
            original = gzip.decompress(b) if r['encoding'] == 'gzip_original_bytes' else b
            assert len(original) == r['original_bytes'] and hashlib.sha256(original).hexdigest() == r['original_sha256']
            count += 1
            size += len(b)
    for d in index['derived_files']:
        assert sha(output/d['path']) == d['sha256']
    def original(root, name):
        r = manifests[root][name]
        b = (output/root/r['published_relative_path']).read_bytes()
        return gzip.decompress(b) if r['encoding'] == 'gzip_original_bytes' else b
    def read(root, name):
        return json.loads(original(root, name))
    mc = 'L1_L2_DONE'
    assert read(mc, 'completion.json')['status'] == 'DONE'
    s = read(mc, 'report/summary.json')
    assert s['completed_trials'] == 44000 and s['completed_jobs'] == 5500 and not s['errors']
    for name, digest in s['output_sha256'].items():
        assert hashlib.sha256(original(mc, 'report/'+name)).hexdigest() == digest
    frozen = read(mc, 'source_hashes.json')
    for relative, digest in frozen.items():
        assert sha(REPO/relative) == digest, relative
    audits = load(output/mc/'PUBLICATION_JOB_AUDIT.json')
    assert audits['status'] == 'PASS' and audits['jobs'] == 5500 and audits['trials'] == 44000
    with gzip.open(str(output/mc/'raw_job_inventory.jsonl.gz'), 'rt') as stream:
        records = [json.loads(line) for line in stream]
    assert len(records) == len({r['job_id'] for r in records}) == 5500
    assert sum(r['count'] for r in records) == 44000
    assert all(r['saved_full_vector_audit_status'] == 'PASS' for r in records)
    live = load(output/'GEM5_RUNNING_SNAPSHOT/LIVE_STATE.json')
    assert live['controller_identity_matches'] and not live['full_campaign_completed']
    return dict(status='PASS', verified_at=now(), copied_files_verified=count, published_bytes=size,
        frozen_sources_verified=len(frozen), local_MC_trials=44000, local_saved_vector_audits=5500,
        local_final_vectors=132000, gem5_snapshot_status='RUNNING',
        gem5_completed_full_size_cases=len(live['completed_full_size_cases']), new_simulations=0,
        scope='Copied bytes/lossless restore, source SHA, original final report SHA, completion and fresh job audit/execution/config receipts. Raw vectors audited at execution; current fingerprints checked without redundant rehash unless changed. Live gem5 is an as-of snapshot.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('export', 'verify'))
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    root = args.directory.resolve()
    if args.command == 'export':
        root.mkdir(parents=True, exist_ok=False)
        mc, mc_derived = mc_export(root)
        gem5, gem5_derived = gem5_export(root)
        derived = mc_derived+gem5_derived
        dump(root/'PUBLICATION_INDEX.json', dict(created_at=now(), publication_date_KST='2026-11-06',
            collector_sha256=sha(Path(__file__)), items=[mc, gem5],
            derived_files=[dict(path=str(p.relative_to(root)), sha256=sha(p)) for p in derived],
            base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=str(REPO), universal_newlines=True).strip(),
            new_simulations=0, source_files_modified=False, raw_deleted=False))
    result = verify(root)
    if args.command == 'export':
        dump(root/'PUBLICATION_VERIFICATION.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
