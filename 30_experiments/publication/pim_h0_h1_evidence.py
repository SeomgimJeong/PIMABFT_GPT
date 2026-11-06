#!/usr/bin/env python3
"""Publish or verify closed PIM H0/H1 evidence; never launches simulations."""
import argparse
import csv
from datetime import datetime, timezone, timedelta
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def timestamp():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def export(source, inventory, output):
    source = source.absolute()
    inventory = inventory.absolute()
    completion = load(source/'completion.json')
    assert completion['status'] == 'DONE' and not completion['failures']
    assert load(source/'POSTRUN_VERIFICATION.json')['status'] == 'PASS'
    output.mkdir(parents=True, exist_ok=False)
    records = []

    def add(path, relative=None, derived=False):
        if not path.is_file() or path.is_symlink():
            return
        relative = Path(relative) if relative else path.relative_to(source)
        before = path.stat()
        data = path.read_bytes()
        after = path.stat()
        assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns), path
        assert not data.startswith(b'\x7fELF'), path
        compressed = len(data) > 1024**2 and path.suffix in ('.json', '.txt', '.log')
        destination = output/(str(relative)+('.gz' if compressed else ''))
        destination.parent.mkdir(parents=True, exist_ok=True)
        saved = gzip.compress(data, compresslevel=6, mtime=0) if compressed else data
        destination.write_bytes(saved)
        assert (gzip.decompress(saved) if compressed else saved) == data
        records.append(dict(original_relative_path=str(relative),
            published_relative_path=str(destination.relative_to(output)),
            source_kind='publication_inventory' if derived else 'closed_run',
            source_remote_path=str(inventory.name+'/'+path.name) if derived else completion['run']+'/'+str(relative),
            original_bytes=len(data), original_sha256=sha(data),
            published_bytes=len(saved), published_sha256=sha(saved),
            encoding='gzip_original_bytes' if compressed else 'original_bytes', source_mtime_ns=before.st_mtime_ns))

    for path in sorted(source.iterdir()):
        if path.is_file() and (path.suffix in ('.json', '.log', '.txt', '.md') or path.name == 'DONE'):
            add(path)
    for path in sorted((source/'validation').rglob('*')):
        if 'synthetic_report_run' in path.parts:
            continue  # Deliberately corrupted negative-control fixture, not a result.
        if path.is_file() and path.suffix in ('.json', '.gz', '.txt', '.log', '.csv', '.png'):
            add(path)
    for path in sorted((source/'R_cache').glob('*.json')):
        add(path)  # W-derived coefficient hashes, not the NPY cache.
    for phase in ('discovery', 'confirmation'):
        for name in ('completion.json', 'plan.json', 'jobs.json', 'frozen_draws.jsonl.gz'):
            add(source/phase/name)
        report = source/phase/'report'
        receipt = load(report/'REPORT_RECEIPT.json')
        assert receipt['status'] == 'DONE'
        for name, digest in receipt['report_sha256'].items():
            assert sha((report/name).read_bytes()) == digest, (phase, name)
        for path in sorted(report.iterdir()):
            if path.is_file() and not path.name.startswith('.'):
                add(path)
    for name in ('job_sha256.jsonl.gz', 'INVENTORY_RECEIPT.json'):
        add(inventory/name, Path('raw_inventory')/name, derived=True)
    manifest = dict(schema='closed_PIM_H0_H1_publication_v1', status='DONE',
        experiment_id='EXP-20261105-02', publication_date_KST='2026-11-06', created_at=timestamp(),
        host='tera.skku.edu', port=8002, remote_source_root=completion['run'],
        remote_inventory_root='/home/wjdtjarla4/PIM_ABFT/2026-11-05_pim_h0_h1_peff_tera8002/control/publication_2026-11-06',
        base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=str(REPO), universal_newlines=True).strip(),
        exporter_sha256=sha(Path(__file__).read_bytes()), files=records,
        omitted_raw_policy='Full per-job MC vector-delta chunks/bindings, model operands, R NPY caches and build remain on server. Raw SHA inventory comes from original DONE receipts and preserved POSTRUN audit; omitted payload bytes were not rehashed for this publication.',
        new_simulations=0, original_files_modified=False, raw_deleted=False)
    dump(output/'EXPORT_MANIFEST.json', manifest)
    (output/'EXPORT_MANIFEST.sha256').write_text(sha((output/'EXPORT_MANIFEST.json').read_bytes())+'  EXPORT_MANIFEST.json\n')
    result = verify(output)
    dump(output/'PUBLICATION_VERIFICATION.json', result)
    return result


def verify(root):
    manifest_bytes = (root/'EXPORT_MANIFEST.json').read_bytes()
    assert sha(manifest_bytes) == (root/'EXPORT_MANIFEST.sha256').read_text().split()[0]
    manifest = json.loads(manifest_bytes)
    assert manifest['status'] == 'DONE' and manifest['new_simulations'] == 0
    assert not manifest['original_files_modified'] and not manifest['raw_deleted']
    saved = {}
    published_bytes = 0
    for record in manifest['files']:
        path = (root/record['published_relative_path']).resolve()
        assert root.resolve() in path.parents, path
        data = path.read_bytes()
        assert len(data) == record['published_bytes'] and sha(data) == record['published_sha256'], path
        original = gzip.decompress(data) if record['encoding'] == 'gzip_original_bytes' else data
        assert len(original) == record['original_bytes'] and sha(original) == record['original_sha256'], path
        key = record['original_relative_path']
        assert key not in saved
        saved[key] = record
        published_bytes += len(data)

    def original(name):
        record = saved[name]
        data = (root/record['published_relative_path']).read_bytes()
        return gzip.decompress(data) if record['encoding'] == 'gzip_original_bytes' else data

    def read(name):
        return json.loads(original(name))

    completion = read('completion.json')
    assert completion['status'] == 'DONE' and not completion['failures']
    postrun = read('POSTRUN_VERIFICATION.json')
    assert postrun['status'] == 'PASS'
    frozen = read('source_hashes.json')
    for relative, digest in frozen.items():
        path = (REPO/relative).resolve()
        assert REPO in path.parents and sha(path.read_bytes()) == digest, relative
    assert read('validation/p0_gate.json')['H0_cases'] == 126
    assert read('validation/p0_gate.json')['H1_cases'] == 40320
    for name in ('qualification.json', 'dataset_gate.json', 'sparse/sparse_literal_parity.json',
                 'synthetic/synthetic_controls.json', 'reporting/reporting_controls.json'):
        assert read('validation/'+name)['status'] == 'PASS', name
    assert sha(original('validation/input_split.json')) == read('validation/dataset_gate.json')['input_split_sha256']
    inventory_receipt = read('raw_inventory/INVENTORY_RECEIPT.json')
    assert sha(original('raw_inventory/job_sha256.jsonl.gz')) == inventory_receipt['inventory_sha256']
    assert sha(original('completion.json')) == inventory_receipt['source_completion_sha256']
    assert sha(original('POSTRUN_VERIFICATION.json')) == inventory_receipt['original_postrun_verification_sha256']
    inventory = [json.loads(line) for line in gzip.decompress(original('raw_inventory/job_sha256.jsonl.gz')).splitlines()]
    index = {(r['phase'], r['job_id']):r for r in inventory}
    assert len(index) == len(inventory) == inventory_receipt['jobs'] == 6384
    phases = {}
    for phase, expected in (('discovery', (384, 3072, 129024)), ('confirmation', (6000, 48000, 288000))):
        plan = read(phase+'/plan.json')
        assert sha(original(phase+'/jobs.json')) == plan['jobs_sha256']
        assert sha(original(phase+'/frozen_draws.jsonl.gz')) == plan['frozen_draws_sha256']
        jobs = read(phase+'/jobs.json')
        draws = outcomes = 0
        for job in jobs:
            item = index[(phase, job['id'])]
            assert (job['g'], job['F'], job['Ls']) == (item['g'], item['F'], item['Ls'])
            n = len(job['draws'])*len(job['Ls'])*6
            assert item['base_draws'] == len(job['draws']) and item['configuration_outcomes'] == n
            assert len(item['files']) == 2 and all(len(r['sha256']) == 64 for r in item['files'])
            draws += len(job['draws'])
            outcomes += n
        assert (len(jobs), draws, outcomes) == expected
        assert (plan['jobs'], plan['base_draws'], plan['protected_outcomes']) == expected
        assert read(phase+'/completion.json')['status'] == 'DONE'
        assert read(phase+'/completion.json')['protected_outcomes'] == outcomes
        receipt = read(phase+'/report/REPORT_RECEIPT.json')
        assert receipt['status'] == 'DONE' and receipt['unique_policy_condition_records'] == outcomes
        for name, digest in receipt['report_sha256'].items():
            assert sha(original(phase+'/report/'+name)) == digest
        rows = list(csv.DictReader(io.StringIO(original(phase+'/report/coverage.csv').decode())))
        assert rows and all(r['status'] == 'DONE' and r['expected'] == r['completed'] for r in rows)
        phases[phase] = dict(jobs=len(jobs), paired_base_draws=draws, configuration_outcomes=outcomes,
                            three_policy_vectors=3*outcomes, status='PASS')
    return dict(status='PASS', verified_at=timestamp(), files_verified=len(saved),
        published_bytes=published_bytes, frozen_scientific_sources_verified=len(frozen),
        raw_job_inventory_entries=len(inventory), phases=phases,
        new_simulations=0, omitted_raw_payloads_rehashed=False,
        scope='Published bytes/lossless decompression, frozen sources, original report SHA, completion/coverage, seed and job plans, closed raw SHA inventory. Original full-vector postrun audit preserved.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('export')
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--inventory', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    p = sub.add_parser('verify')
    p.add_argument('snapshot', type=Path)
    args = parser.parse_args()
    result = export(args.source, args.inventory, args.output) if args.command == 'export' else verify(args.snapshot)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
