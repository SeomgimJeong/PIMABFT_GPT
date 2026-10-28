#!/usr/bin/env python3
"""Lossless publication archives; leave the original server job tree intact."""
from __future__ import annotations
import argparse
from datetime import datetime
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile
from zoneinfo import ZoneInfo


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):digest.update(block)
    return digest.hexdigest()


def create(root):
    root=Path(root).resolve()
    manifest=json.loads((root/'manifest.json').read_text())
    if manifest['status']!='DONE_PILOT':
        raise ValueError('Only a completed, inactive pilot can be archived')
    source=root/'jobs'
    files=sorted(p for p in source.rglob('*') if p.is_file())
    if not files or any(p.is_symlink() for p in source.rglob('*')):
        raise ValueError('Nonempty regular-file job tree required; symlinks rejected')
    destination=root/'job_records.tar.gz'
    index=root/'job_records_index.jsonl.gz'
    if destination.exists() or index.exists():
        raise FileExistsError('Archive already exists; use verify rather than overwriting it')
    total=0
    with destination.open('wb') as raw, index.open('wb') as raw_index:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as compressed, \
             gzip.GzipFile(filename='',fileobj=raw_index,mode='wb',mtime=0,compresslevel=6) as index_stream:
            with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as archive:
                for path in files:
                    payload=path.read_bytes();name=str(path.relative_to(root))
                    info=archive.gettarinfo(str(path),arcname=name)
                    archive.addfile(info,io.BytesIO(payload))
                    entry=dict(path=name,bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())
                    index_stream.write((json.dumps(entry,separators=(',',':'))+'\n').encode())
                    total+=len(payload)
    record=dict(status='ARCHIVED_ORIGINALS_PRESERVED',created_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
        experiment_id=manifest['experiment_id'],job_count=manifest['completed_jobs'],file_count=len(files),
        uncompressed_bytes=total,original_local_tree='jobs/',original_files_deleted=0,
        archive=dict(path=destination.name,bytes=destination.stat().st_size,sha256=sha(destination)),
        file_index=dict(path=index.name,bytes=index.stat().st_size,sha256=sha(index)),
        archive_tool_sha256=sha(Path(__file__)))
    (root/'jobs_archive.json').write_text(json.dumps(record,indent=2)+'\n')
    (root/'JOB_RECORDS.md').write_text(
        '# Per-job evidence archive\n\n'
        f"All {len(files):,} files from {manifest['completed_jobs']:,} completed jobs are retained losslessly in "
        '`job_records.tar.gz`. `job_records_index.jsonl.gz` records the original SHA256 and byte size of every file. '
        'The original `jobs/` directory remains on the execution server and is ignored by Git; no original files were deleted. '
        'Summaries, plots, manifests, source hashes and this archive are published.\n\n'
        'After cloning, extract from this run directory before using per-job links, auditing raw records, aggregating again or resuming:\n\n'
        '```bash\ntar -xzf job_records.tar.gz\n```\n\n'
        'Verify archive/file hashes without extraction using the campaign utility:\n\n'
        '```bash\npython3 /path/to/2026-10-27_pum_throughput_ber_request/publication/archive_jobs.py verify /path/to/this/run\n```\n\n'
        'The utility also checks any corresponding local files. Archive publication changes neither outcomes nor original manifests.\n')
    return verify(root)


def verify(root):
    root=Path(root).resolve();record=json.loads((root/'jobs_archive.json').read_text())
    for key in ('archive','file_index'):
        entry=record[key];path=root/entry['path']
        if path.stat().st_size!=entry['bytes'] or sha(path)!=entry['sha256']:
            raise ValueError('Archive/index hash mismatch: '+str(path))
    count=total=local=0
    with gzip.open(root/record['file_index']['path'],'rt') as stream, \
         tarfile.open(root/record['archive']['path'],'r|gz') as archive:
        entries=iter(stream)
        for member in archive:
            expected=json.loads(next(entries))
            if not member.isfile() or member.name!=expected['path']:
                raise ValueError('Archive/index path mismatch')
            path=Path(member.name)
            if not path.parts or path.parts[0]!='jobs' or path.is_absolute() or '..' in path.parts:
                raise ValueError('Unsafe archive path')
            payload=archive.extractfile(member).read()
            digest=hashlib.sha256(payload).hexdigest()
            if len(payload)!=expected['bytes'] or digest!=expected['sha256']:
                raise ValueError('Archived evidence differs from original: '+member.name)
            on_disk=root/member.name
            if on_disk.exists():
                if sha(on_disk)!=digest:raise ValueError('Local evidence differs: '+member.name)
                local+=1
            count+=1;total+=len(payload)
        if next(entries,None) is not None:raise ValueError('Index has unarchived files')
    if count!=record['file_count'] or total!=record['uncompressed_bytes']:
        raise ValueError('Archive denominator mismatch')
    receipt=dict(status='PASS',verified_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(),
                 verified_files=count,verified_bytes=total,local_originals_compared=local,
                 archive_sha256=record['archive']['sha256'],index_sha256=record['file_index']['sha256'])
    (root/'jobs_archive_validation.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(experiment_id=record['experiment_id'],**receipt)))
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('create','verify'));parser.add_argument('run',type=Path)
    args=parser.parse_args()
    (create if args.command=='create' else verify)(args.run)
