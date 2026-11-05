#!/usr/bin/env python3
"""Verify a publication offline without launching simulations or altering runs."""
import argparse
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def original(directory, name):
    path = directory / name
    if path.exists():
        return path.read_bytes()
    return gzip.decompress((directory / (name + '.gz')).read_bytes())


def load(directory, name):
    return json.loads(original(directory, name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('publication', type=Path)
    parser.add_argument('--receipt', type=Path, help='Write a new verification receipt; existing files are refused.')
    args = parser.parse_args()
    root = args.publication.resolve()
    repo = Path(__file__).resolve().parents[2]
    index = load(root, 'PUBLICATION_INDEX.json')
    assert index['new_simulations'] == 0
    assert not index['live_sources_modified'] and not index['raw_evidence_deleted']
    checked_files = 0
    checked_bytes = 0
    source_files = {}
    expected = {
        'real_decode_L4_L8_L12_DONE': ('completed_trials', 60000),
        'DEC_RANDOM_DONE': ('new_confirmation_attempts', 24000),
        'SEC_RANDOM_DONE': ('new_confirmation_attempts', 8000),
    }
    statuses = {}
    for item in index['items']:
        name = Path(item['export']).name
        directory = root / name
        manifest_bytes = (directory / 'EXPORT_MANIFEST.json').read_bytes()
        assert sha(manifest_bytes) == (directory / 'EXPORT_MANIFEST.sha256').read_text().split()[0], name
        manifest = json.loads(manifest_bytes)
        assert manifest['exporter_sha256'] == sha((Path(__file__).parent / 'export_evidence.py').read_bytes()), name
        assert manifest['source_status'] == item['status'], name
        assert len(manifest['files']) == item['files'], name
        published_bytes = 0
        for record in manifest['files']:
            path = (directory / record['published_relative_path']).resolve()
            assert directory.resolve() in path.parents, path
            saved = path.read_bytes()
            assert len(saved) == record['published_bytes'], path
            assert sha(saved) == record['published_sha256'], path
            data = gzip.decompress(saved) if record['encoding'] == 'gzip_original_bytes' else saved
            assert len(data) == record['original_bytes'], path
            assert sha(data) == record['original_sha256'], path
            published_bytes += len(saved)
            checked_files += 1
            checked_bytes += len(saved)
        assert published_bytes == item['published_bytes'], name
        statuses[name] = item['status']
        if name in expected:
            completion = load(directory, 'completion.json')
            field, count = expected[name]
            assert completion['status'] == 'DONE' and completion[field] == count, name
            if name == 'real_decode_L4_L8_L12_DONE':
                summary = load(directory / 'report', 'summary.json')
                assert summary['status'] == 'DONE' and summary['completed_trials'] == count and not summary['errors']
                for output, digest in summary['output_sha256'].items():
                    assert sha(original(directory / 'report', output)) == digest, output
            else:
                for receipt in ('summary_receipt.json', 'independent_validation.json', 'paired_fixture_audit.json'):
                    assert load(directory, receipt)['status'] == 'PASS', (name, receipt)
        if name in ('real_decode_L4_L8_L12_DONE', 'L1_L2_RUNNING_SNAPSHOT'):
            for relative, digest in load(directory, 'source_hashes.json').items():
                assert source_files.setdefault(relative, digest) == digest, relative
        if name in ('L1_L2_RUNNING_SNAPSHOT', 'GEM5_RUNNING_SNAPSHOT'):
            assert load(directory, 'manifest.json')['status'] == 'RUNNING', name
        if name == 'L1_L2_RUNNING_SNAPSHOT':
            progress = load(directory, 'manifest.json')
            assert 0 < progress['completed_trials'] < progress['expected_trials'] == 44000
            assert not progress['failures']
    # Read-only check of the exact scientific sources used by the two MC runs.
    for relative, digest in source_files.items():
        path = (repo / relative).resolve()
        assert repo in path.parents, relative
        assert sha(path.read_bytes()) == digest, 'frozen source mismatch: ' + relative
    result = dict(status='PASS', verified_at=datetime.now().astimezone().isoformat(),
                  publication=str(root), files_verified=checked_files, published_bytes_verified=checked_bytes,
                  frozen_source_files_verified=len(source_files), statuses=statuses,
                  new_simulations=0, omitted_raw_rehashed=False,
                  scope='Published bytes, lossless decompression, closed campaign counts/receipts, final report output SHA, frozen MC sources. Existing raw audit receipts retained; omitted raw files not reaudited.')
    if args.receipt:
        with args.receipt.open('x') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
