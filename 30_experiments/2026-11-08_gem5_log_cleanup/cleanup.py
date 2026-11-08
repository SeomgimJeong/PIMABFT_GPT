#!/usr/bin/env python3
"""Remove closed verbose gem5 logs while retaining results and a deletion ledger."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def open_files():
    result = {}
    for proc in Path('/proc').iterdir():
        if not proc.name.isdigit():
            continue
        try:
            for fd in (proc/'fd').iterdir():
                try:
                    st = fd.stat()
                    result.setdefault((st.st_dev, st.st_ino), []).append(int(proc.name))
                except OSError:
                    pass
        except OSError:
            pass
    return result


def free_bytes():
    st = os.statvfs(REPO)
    return st.f_bavail*st.f_frsize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    target = HERE/'runs'/datetime.now(timezone(timedelta(hours=9))).strftime('cleanup_%Y%m%dT%H%M%S_%f%z')
    target.mkdir(parents=True, exist_ok=False)
    opened = open_files()
    tracked = set(subprocess.check_output(['git', 'ls-files', '-z', '--', '*native_debug.log'], cwd=REPO).decode().split('\0'))
    selected, skipped, preserved = [], [], {}
    for p in sorted((REPO/'30_experiments').rglob('native_debug.log')):
        if p.is_symlink():
            continue
        st = p.stat()
        relative = str(p.relative_to(REPO))
        reason = 'OPEN_FILE' if (st.st_dev, st.st_ino) in opened else 'TRACKED_COMPACT_EVIDENCE' if relative in tracked else None
        if reason:
            skipped.append(dict(path=relative, reason=reason, bytes=st.st_size,
                                owners=opened.get((st.st_dev, st.st_ino), [])))
            continue
        for name in ('result.json', 'roi_stats.json', 'lifecycle_validation.json', 'command.json', 'stats.txt'):
            q = p.parent/name
            if q.is_file():
                preserved[str(q.relative_to(REPO))] = digest(q)
        with p.open('rb') as f:
            head = f.read(65536)
            f.seek(max(0, st.st_size-8192))
            tail = f.read()
        record = dict(path=relative, bytes=st.st_size, allocated_bytes=st.st_blocks*512,
            inode=st.st_ino, mtime_ns=st.st_mtime_ns, head_64KiB_sha256=hashlib.sha256(head).hexdigest(),
            tail_8KiB_sha256=hashlib.sha256(tail).hexdigest(), full_log_hashed=False)
        # Allocator mapping is actual validation evidence; retain the sparse
        # mapping statements and original raw SHA before dropping the trace.
        if p.parent.name == 'geometry_control':
            lines = []
            with p.open(errors='replace') as f:
                for line in f:
                    if any(s in line for s in ('Inserting entry for huge page', 'HugePagePoolRange', 'Mapped huge page pool')):
                        lines.append(line)
            evidence = target/('mapping_'+hashlib.sha256(relative.encode()).hexdigest()[:16]+'.log')
            evidence.write_text(''.join(lines))
            record.update(mapping_evidence=str(evidence.relative_to(REPO)), mapping_evidence_sha256=digest(evidence),
                          original_raw_sha256=digest(p), full_log_hashed=True)
        selected.append(record)
    before = free_bytes()
    plan = dict(created_at=now(), execute=args.execute, free_bytes_before=before, selected=selected,
                skipped=skipped, preserved_result_sha256=preserved,
                policy='Only closed, untracked native_debug.log; retain results, statistics, configuration, seeds, raw numerical data, active descriptors and builds.')
    (target/'plan.json').write_text(json.dumps(plan, indent=2)+'\n')
    removed = []
    if args.execute:
        fresh_open = open_files()
        for record in selected:
            p = REPO/record['path']
            st = p.stat()
            if (st.st_dev, st.st_ino) in fresh_open:
                skipped.append(dict(path=record['path'], reason='OPENED_SINCE_PLAN'))
                continue
            if (st.st_ino, st.st_size, st.st_mtime_ns) != (record['inode'], record['bytes'], record['mtime_ns']):
                raise RuntimeError('log changed after plan: '+str(p))
            p.unlink()
            removed.append(record)
    for relative, expected in preserved.items():
        if digest(REPO/relative) != expected:
            raise RuntimeError('preserved result changed: '+relative)
    receipt = dict(status='DONE' if args.execute else 'PLAN_ONLY', finished_at=now(),
        deleted_files=len(removed), deleted_allocated_bytes=sum(r['allocated_bytes'] for r in removed),
        free_bytes_before=before, free_bytes_after=free_bytes(), preserved_results_verified=len(preserved),
        skipped=skipped, removed_paths=[r['path'] for r in removed],
        numeric_outputs_deleted=False, active_files_deleted=False, experiment_processes_modified=False)
    (target/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(receipt=str(target/'receipt.json'), **receipt), indent=2))


if __name__ == '__main__':
    main()
