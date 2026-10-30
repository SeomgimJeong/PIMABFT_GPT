"""Lossless, verified EXP30-03 evidence publication without deleting raw trees.

Archive only a quiescent run. Individual raw files remain at their original
server locations; publication routes are explicit (direct/archive/server-only).
No source tree or executable is copied into an evidence archive.
"""
from collections import Counter
from datetime import datetime
import argparse
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
RAW_ROOTS=('safety/jobs','pilot/jobs','refinement/jobs','confirmation/jobs',
           'refinement_parallel_completion/fragments','confirmation_supplement/primary_reports')
ACTORS={'run_campaign.py','confirmation_supplement.py','refinement_parallel_completion.py',
        'refinement_extra_points.py','reconcile_completion.py','postrun_audit.py','report_combined.py','plot_frontier.py',
        'postprocessing_provenance.py'}
GENERATED={'publication_manifest.json','publication_checksums.json','publication_summary.json',
           'publication_file_index.jsonl.gz','RAW_RECORDS.md','.gitignore','.archive_evidence.lock'}
ROOT_MARKDOWN={'RESULT_ANALYSIS.md','RAW_RECORDS.md'}
RAW_CAP=5*1024**3
COMPACT_CAP=100*1024**2
SOFT_COMPACT_CAP=95*1024**2
SOURCE_SUFFIXES={'.py','.cpp','.cc','.c','.h','.hpp','.sh','.o','.a','.so','.bin'}


def now():
    return datetime.now().astimezone().isoformat()


def load(path):
    return json.loads(Path(path).read_text())


def save(path,value):
    path=Path(path);temporary=path.with_name(path.name+'.writing')
    temporary.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n');temporary.replace(path)


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024**2),b''):h.update(block)
    return h.hexdigest()


def inside(path,root):
    try:Path(path).resolve(strict=True).relative_to(root)
    except (ValueError,FileNotFoundError) as error:raise ValueError(f'path escapes/missing ROOT: {path}') from error


def regular_inventory(root):
    """lstat first: no symlink traversal, devices or paths outside ROOT."""
    root=Path(root).resolve()
    result=[]
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in dirs+files:
            path=Path(directory)/name;info=path.lstat()
            if stat.S_ISLNK(info.st_mode):
                raise ValueError(f'symlink evidence is refused (never followed): {path}')
            inside(path,root)
            if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                raise ValueError(f'non-regular evidence is refused: {path}')
        for name in files:
            path=Path(directory)/name
            if stat.S_ISREG(path.lstat().st_mode):result.append(path)
    return sorted(result)


def total_bytes(root):
    return sum(p.stat().st_size for p in regular_inventory(root))


def process_rows():
    rows=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit():continue
        try:
            args=[a.decode(errors='replace') for a in (entry/'cmdline').read_bytes().split(b'\0') if a]
            if not args:continue
            try:cwd=(entry/'cwd').resolve(strict=True)
            except (FileNotFoundError,PermissionError):cwd=None
            rows.append(dict(pid=int(entry.name),args=args,cwd=str(cwd) if cwd else None))
        except (FileNotFoundError,ProcessLookupError,PermissionError):pass
    return rows


def quiescence(root):
    root=Path(root).resolve();manifest=load(root/'manifest.json')
    if manifest.get('experiment_id')!='EXP-20261030-03':raise ValueError('not an EXP30-03 run')
    # No signal is sent: uncertain ownership or still-live actors means refusal.
    own=os.getpid();rows=process_rows();live=[]
    pid_files=[root/'pid.json']+list(root.glob('*/pid.json'))
    recorded={}
    for path in pid_files:
        if path.exists():
            data=load(path)
            if isinstance(data.get('pid'),int):recorded[data['pid']]=str(path.relative_to(root))
    for row in rows:
        if row['pid']==own:continue
        args=row['args'];script_tokens=[a for a in args if Path(a).name in ACTORS and a.endswith('.py')]
        native=any(Path(a).name in ('kernel','gem5.opt','gem5.fast') for a in args[:1])
        mentions_root=any(str(root) in a for a in args)
        cwd_in_root=bool(row['cwd']) and Path(row['cwd']).is_relative_to(root)
        # Default primary argv omits its generated ROOT; identity/cwd closes
        # that gap. Conservatively refuse another same-campaign controller.
        campaign_actor=bool(script_tokens) and (row['pid'] in recorded or mentions_root or row['cwd']==str(HERE))
        if campaign_actor or native and (mentions_root or cwd_in_root):
            live.append(dict(pid=row['pid'],args=args,recorded_identity=recorded.get(row['pid'])))
    for path in root.glob('*/jobs/*/execution.json'):
        data=load(path);pid=data.get('pid')
        if data.get('status')=='RUNNING' and pid:
            row=next((r for r in rows if r['pid']==pid),None)
            if row and (any(Path(a).name in ACTORS for a in row['args']) or any(str(root) in a for a in row['args'])):
                live.append(dict(pid=pid,execution=str(path.relative_to(root)),args=row['args']))
    if live:raise RuntimeError('run is not quiescent; no archives written: '+json.dumps(live[:12]))
    active_statuses={'RUNNING','APPROVED_PREPARING','PREPARING','RUNNING_EXACT_REPLAY','PRESPECIFIED_READY','STARTING'}
    state_files=[root/'manifest.json']+[p for p in root.glob('*/manifest.json') if p.parent.name not in ('evidence_archives',)]
    active_states=[]
    for path in state_files:
        data=load(path)
        if data.get('status') in active_statuses:active_states.append(str(path.relative_to(root))+': '+data['status'])
        if path==root/'manifest.json':
            for stage,value in data.get('stages',{}).items():
                if value.get('status') in active_statuses:active_states.append('stage '+stage+': '+value['status'])
    if active_states:raise RuntimeError('reconcile active/stale run states before archiving: '+str(active_states))
    for name in ('.confirmation_supplement.lock','.refinement_parallel_completion.lock','.execution.lock'):
        path=root/name
        if path.exists():
            with path.open('r') as stream:
                try:fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError as error:raise RuntimeError('live controller holds '+str(path)) from error
                finally:
                    try:fcntl.flock(stream,fcntl.LOCK_UN)
                    except OSError:pass
    return dict(status='PASS',checked_at=now(),controller_native_helper_processes_live=0,
                active_stage_states=[],signals_sent=0,recorded_pid_files=[str(p.relative_to(root)) for p in pid_files if p.exists()])


def under_raw(path,root):
    relative=str(Path(path).relative_to(root))
    return any(relative==prefix or relative.startswith(prefix+'/') for prefix in RAW_ROOTS)


def require_postprocessing_complete(root):
    """Archive-only gate; read-only report generation is itself postprocessing."""
    manifest=load(Path(root)/'manifest.json')
    if 'postprocessing_status' in manifest and manifest['postprocessing_status'] not in ('VERIFIED','DONE'):
        raise RuntimeError('postprocessing must be VERIFIED/DONE before archiving; current='+str(manifest['postprocessing_status']))


def dense_vector(path):
    # Nested backups retain the original basename; flat backups may prepend
    # original_ or append .bak/.original. Scalar metrics are never classified dense.
    name=Path(path).name.lower()
    if name=='trials.jsonl.gz':return True
    if name.endswith('trials.jsonl.gz'):
        prefix=name[:-len('trials.jsonl.gz')]
        return bool(re.match(r'^(?:original|orig|backup|bak|pre)[._-]',prefix))
    return bool(re.match(r'^trials\.jsonl\.gz[._-](?:original|orig|backup|bak|pre|\d)',name) or
                re.match(r'^trials[._-](?:original|orig|backup|bak)[._-]?\.jsonl\.gz$',name))


def normalize_generated_markdown(root):
    changes=[]
    for name in sorted(ROOT_MARKDOWN):
        path=root/name
        if not path.exists() or not stat.S_IMODE(path.stat().st_mode)&0o222:continue
        previous=path.read_bytes()
        normalized=b'\n'.join(line.rstrip(b' \t\r') for line in previous.splitlines())+b'\n'
        if previous!=normalized:
            path.write_bytes(normalized)
            changes.append(dict(path=name,before_sha256=hashlib.sha256(previous).hexdigest(),after_sha256=digest(path),
                                scope='generated ROOT Markdown only; no raw/immutable file changed'))
    return changes


def entry(path,root):
    info=path.stat()
    return dict(path=str(path.relative_to(root)),bytes=info.st_size,sha256=digest(path),
                mode=stat.S_IMODE(info.st_mode),mtime_ns=info.st_mtime_ns,server_path=str(path))


def refuse_source_or_binary(path):
    if path.suffix.lower() in SOURCE_SUFFIXES or path.stat().st_mode&0o111:
        raise ValueError('source/executable is not an evidence-archive member: '+str(path))
    with path.open('rb') as stream:
        if stream.read(4)==b'\x7fELF':raise ValueError('ELF executable is not an evidence-archive member: '+str(path))


class ArchiveBudgetExceeded(RuntimeError):pass


class LimitedWriter:
    def __init__(self,path,limit):
        self.path=Path(path);self.limit=max(0,int(limit));self.bytes=0;self.stream=self.path.open('xb')
    def write(self,value):
        if self.bytes+len(value)>self.limit:raise ArchiveBudgetExceeded(f'compressed archive would exceed {self.limit} available bytes')
        n=self.stream.write(value);self.bytes+=n;return n
    def flush(self):self.stream.flush()
    def tell(self):return self.bytes
    def close(self):self.stream.close()


def write_archive(root,records,target,limit):
    """Only derived partial output is removed on failure, never an input."""
    root=Path(root);target=Path(target)
    temporary=target.with_name(target.name+'.partial')
    writer=LimitedWriter(temporary,limit)
    directories=set()
    for record in records:
        path=root/record['path']
        refuse_source_or_binary(path)
        for parent in path.parents:
            if parent==root:break
            if parent!=root:directories.add(parent)
    try:
        with gzip.GzipFile(fileobj=writer,mode='wb',compresslevel=6,mtime=0,filename='') as compressed:
            with tarfile.open(fileobj=compressed,mode='w',format=tarfile.PAX_FORMAT) as archive:
                for path in sorted(directories,key=lambda p:(len(p.parts),str(p))):
                    info=tarfile.TarInfo(str(path.relative_to(root)));info.type=tarfile.DIRTYPE
                    info.mode=stat.S_IMODE(path.stat().st_mode);info.mtime=path.stat().st_mtime
                    archive.addfile(info)
                for record in records:
                    path=root/record['path'];inside(path,root)
                    info=tarfile.TarInfo(record['path']);info.size=record['bytes'];info.mode=record['mode']
                    info.mtime=record['mtime_ns']/1e9
                    with path.open('rb') as stream:archive.addfile(info,stream)
        writer.close()
        temporary.replace(target)
    except BaseException:
        writer.close()
        # Invalid derived gzip data is not scientific source evidence. Record
        # the budget/error in the manifest; preserve every untouched original.
        temporary.unlink(missing_ok=True)
        raise
    return dict(path=str(target.relative_to(root)),bytes=target.stat().st_size,sha256=digest(target),members=len(records))


def safe_member_name(name):
    path=Path(name)
    if not name or path.is_absolute() or '..' in path.parts:
        raise ValueError('unsafe archive member: '+name)
    return path


def verify_archive(root,archive_path,records):
    """Compare EVERY uncompressed archived byte with its original immediately."""
    expected={r['path']:r for r in records};seen=set()
    with tarfile.open(archive_path,'r:gz') as archive:
        for member in archive:
            safe_member_name(member.name)
            if member.isdir():continue
            if not member.isfile():raise ValueError('link/special archive member refused')
            if member.name not in expected or member.name in seen:raise ValueError('unexpected/duplicate member '+member.name)
            record=expected[member.name];path=root/member.name;inside(path,root)
            if member.size!=record['bytes'] or member.mode!=record['mode']:raise ValueError('size/mode changed in archive')
            archived=archive.extractfile(member);h=hashlib.sha256()
            with path.open('rb') as original:
                while True:
                    block=archived.read(1024**2)
                    if not block:break
                    if block!=original.read(len(block)):raise ValueError('archive bytes differ from original: '+member.name)
                    h.update(block)
                if original.read(1):raise ValueError('archive source grew: '+member.name)
            if h.hexdigest()!=record['sha256']:raise ValueError('source SHA changed: '+member.name)
            if stat.S_IMODE(path.stat().st_mode)!=record['mode']:raise ValueError('original mode changed')
            seen.add(member.name)
    if seen!=set(expected):raise ValueError('archive omitted expected files')
    return dict(status='PASS',members_verified=len(seen),verification='uncompressed byte-for-byte comparison + SHA256 + file mode; all sources untouched')


def write_indexes(root,inventory,metadata_paths,dense_paths,publish_dense,archive_dir):
    member_path=archive_dir/'member_index.jsonl.gz';all_path=root/'publication_file_index.jsonl.gz'
    counts=Counter()
    with gzip.open(member_path,'wt',compresslevel=6) as members,gzip.open(all_path,'wt',compresslevel=6) as all_files:
        for record in inventory:
            relative=record['path'];kind='metadata' if relative in metadata_paths else 'dense' if relative in dense_paths else None
            if kind=='metadata':
                route='published_via_archive';archive='evidence_archives/metadata.tar.gz'
            elif kind=='dense' and publish_dense:
                route='published_via_archive';archive='evidence_archives/dense_records.tar.gz'
            elif kind=='dense':
                route='server_only_original';archive=None
            else:
                route='published_directly';archive=None
            row={**record,'publication_route':route,'published_directly':route=='published_directly',
                 'published_indirectly':route=='published_via_archive','archive':archive,
                 'member':relative if archive else None,
                 'original_untouched':True,
                 'replay_reference':'RAW_RECORDS.md: exact job.json + immutable backend/seeds; never overwrite the original output'}
            text=json.dumps(row,separators=(',',':'))+'\n';all_files.write(text)
            if kind:members.write(text)
            counts[route]+=1
    return dict(counts=counts,member_index_sha256=digest(member_path),file_index_sha256=digest(all_path))


def generated_ignore(previous,publish_dense):
    marker='# BEGIN EXP30-03 VERIFIED EVIDENCE ARCHIVES'
    original=previous.split(marker)[0].rstrip()
    lines=[original] if original else []
    lines += [marker,'# Original byte-for-byte raw trees remain on this server; restore from verified archives.']
    lines += ['/'+name+'/' for name in RAW_ROOTS]
    if not publish_dense:lines.append('/evidence_archives/dense_records.tar.gz')
    lines += ['/evidence_archives/*.partial','/.archive_evidence.lock','# END EXP30-03 VERIFIED EVIDENCE ARCHIVES']
    return '\n'.join(lines)+'\n'


def routes_for_files(root,inventory,metadata_paths,dense_paths,publish_dense):
    """Return exact direct members after managed outputs have been written."""
    excluded=metadata_paths|dense_paths
    files=[]
    for path in regular_inventory(root):
        relative=str(path.relative_to(root))
        if relative in excluded or path.name=='.archive_evidence.lock' or relative=='publication_checksums.json':continue
        if relative=='evidence_archives/dense_records.tar.gz' and not publish_dense:continue
        files.append(path)
    return files


def git_ignored(paths):
    relevant=[]
    for path in paths:
        try:path.relative_to(REPO)
        except ValueError:continue
        relevant.append(path)
    if not relevant:return []
    completed=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=REPO,
        input=b'\0'.join(str(p).encode() for p in relevant)+b'\0',capture_output=True)
    if completed.returncode not in (0,1):raise RuntimeError('cannot verify Git ignore routes: '+completed.stderr.decode(errors='replace'))
    return [Path(p.decode()) for p in completed.stdout.split(b'\0') if p]


def package(root,raw_cap=RAW_CAP,compact_cap=COMPACT_CAP,soft_compact_cap=SOFT_COMPACT_CAP,stopped_check=None):
    root=Path(root).resolve(strict=True)
    if not root.is_dir():raise ValueError('ROOT must be a run directory')
    require_postprocessing_complete(root)
    check=stopped_check(root) if stopped_check else quiescence(root)
    existing=regular_inventory(root)
    if any(str(p.relative_to(root)).startswith('evidence_archives/') for p in existing) or (root/'evidence_archives').exists():
        raise FileExistsError('evidence_archives already exists; no automatic overwrite/restart')
    normalized=normalize_generated_markdown(root)
    original_manifest_sha=digest(root/'manifest.json') if (root/'manifest.json').exists() else None
    previous_ignore=(root/'.gitignore').read_text() if (root/'.gitignore').exists() else ''
    files=[p for p in regular_inventory(root) if str(p.relative_to(root)) not in GENERATED]
    inventory=[entry(p,root) for p in files]
    metadata=[r for r in inventory if under_raw(root/r['path'],root) and not dense_vector(r['path'])]
    dense=[r for r in inventory if under_raw(root/r['path'],root) and dense_vector(r['path'])]
    metadata_paths={r['path'] for r in metadata};dense_paths={r['path'] for r in dense}
    direct=[r for r in inventory if r['path'] not in metadata_paths|dense_paths]
    before=total_bytes(root)
    if before>=raw_cap:raise RuntimeError('original combined raw cap already reached; no duplicate archive is permitted')
    archive_dir=root/'evidence_archives';archive_dir.mkdir()
    reserve=min(16*1024**2,max(64*1024,int(raw_cap*.01)))
    manifest=dict(status='ARCHIVING',started_at=now(),source_run=str(root),original_manifest_sha256=original_manifest_sha,
        preflight=check,limits=dict(original_combined_raw_bytes=raw_cap,compact_bytes=compact_cap,optional_dense_soft_bytes=soft_compact_cap),
        original_files=len(inventory),metadata_original_files=len(metadata),dense_original_files=len(dense),
        original_evidence_bytes=sum(r['bytes'] for r in inventory),archive_source_roots=list(RAW_ROOTS),
        original_files_deleted=False,original_raw_files_modified=False,normalized_root_markdown=normalized,
        source_code_copied=False,executables_copied=False,symlinks_followed=False,
        archiver_source_sha256=digest(__file__))
    save(archive_dir/'archive_manifest.json',manifest)
    try:
        room=raw_cap-total_bytes(root)-reserve
        if room<=0:raise ArchiveBudgetExceeded('not enough original raw-budget headroom for mandatory metadata archive')
        meta=write_archive(root,metadata,archive_dir/'metadata.tar.gz',room)
        meta['published_directly']=True
        meta['verification']=verify_archive(root,archive_dir/'metadata.tar.gz',metadata)
        manifest['metadata_archive']=meta
        # First write complete hashes/routes with vectors explicitly server-only.
        index=write_indexes(root,inventory,metadata_paths,dense_paths,False,archive_dir)
        direct_bytes=sum(r['bytes'] for r in direct)+meta['bytes']+(archive_dir/'member_index.jsonl.gz').stat().st_size+(root/'publication_file_index.jsonl.gz').stat().st_size
        compact_reserve=min(5*1024**2,max(32*1024,compact_cap//20))
        if direct_bytes+compact_reserve>=compact_cap:
            raise ArchiveBudgetExceeded('mandatory metadata/direct evidence exceeds compact publication cap; preserve originals and report failure')
        dense_info=None;dense_skip=None
        if dense:
            raw_room=raw_cap-total_bytes(root)-reserve
            compact_room=soft_compact_cap-direct_bytes-compact_reserve
            limit=min(raw_room,compact_room)
            if limit<=0:
                dense_skip='NO_ORIGINAL_RAW_OR_SOFT_COMPACT_HEADROOM'
            else:
                try:
                    dense_info=write_archive(root,dense,archive_dir/'dense_records.tar.gz',limit)
                    dense_info['verification']=verify_archive(root,archive_dir/'dense_records.tar.gz',dense)
                    dense_info['published_directly']=True
                except ArchiveBudgetExceeded as error:
                    dense_skip=str(error)
        publish_dense=dense_info is not None
        if publish_dense:index=write_indexes(root,inventory,metadata_paths,dense_paths,True,archive_dir)
        manifest.update(status='VERIFIED',finished_at=now(),metadata_archive=meta,dense_archive=dense_info,
            dense_archive_skip_reason=dense_skip,dense_originals_server_only=not publish_dense and bool(dense),
            member_index=dict(path='evidence_archives/member_index.jsonl.gz',sha256=index['member_index_sha256']),
            all_original_file_index=dict(path='publication_file_index.jsonl.gz',sha256=index['file_index_sha256']),
            publication_routes=dict(index['counts']))
        save(archive_dir/'archive_manifest.json',manifest)
        (root/'.gitignore').write_text(generated_ignore(previous_ignore,publish_dense))
        instructions=['# Verified raw evidence archives and exact replay','',
            'All original files remain untouched at this server run directory:','',f'`{root}`','',
            '`publication_file_index.jsonl.gz` records every original file path, size, SHA256, mode and explicit route. '
            'Individual raw trees are Git-ignored; `published_via_archive` means their bytes are included indirectly in the named verified archive. '
            '`server_only_original` is never labeled directly or indirectly published. '
            '`publication_checksums.json` lists the final direct publication files; earlier report_checksums files are report-time snapshots.','',
            '## Restore in a fresh checkout','',
            'Restore into the corresponding run directory in the fresh checkout. The ignored raw paths must be absent; '
            'published plans/reports may already exist. The safe extractor refuses overwriting files, links and path traversal.','',
            '```bash',
            'python3 30_experiments/2026-10-30_dec_tec_quality_frontier/archive_evidence.py \\',
            '  --restore-to NEW_CHECKOUT_RUN_DIRECTORY \\',
            '  --archive CURRENT_RUN_DIRECTORY/evidence_archives/metadata.tar.gz \\',
            '  --member-index CURRENT_RUN_DIRECTORY/evidence_archives/member_index.jsonl.gz',
            '```','',
            'The extractor verifies every member hash and restores recorded read permissions, including immutable0444 backups. '
            'Read `evidence_archives/archive_manifest.json` for whole-archive SHA256 and byte-for-byte verification receipts.','']
        if publish_dense:
            instructions+=['The dense vectors also fit the compact budget. Add '
                '`--archive CURRENT_RUN_DIRECTORY/evidence_archives/dense_records.tar.gz` to the same extraction command.','']
        elif dense:
            instructions+=['## Dense vectors retained on the original server','',
                'Dense duplicate archives were omitted to respect the original5GiB raw and/or95MiB soft compact budgets. '
                'Every original dense path/SHA/size appears in both compressed indexes. Copy those exact originals from their '
                '`server_path` entries if needed; verify SHA256 after copying. No dense vector was deleted.','']
        instructions+=['## Exact original-job replay','',
            'The metadata archive retains every job.json, kernel_input.txt, scalar metrics/seeds/costs, result, logs, negative/partial records '
            'and nested/flat original backups, plus the frozen primary-report Markdown/CSV/PNG snapshot tree. '
            'Snapshot bytes and modes are preserved, including original Markdown whitespace. Restore it first. '
            'Use the frozen implementation commit/source hashes and compiler receipt; '
            'build with `src.backend.prepare(new_build_dir)`, then load a saved job.json, explicitly set '
            '`job["build_dir"]=str(new_build_dir.resolve())` and call `src.backend.run_job(job, NEW_OUTPUT_DIRECTORY)`. '
            'The saved absolute old-server build_dir is provenance, not a portable cache path; compare rebuilt binary/source/solver hashes '
            'with the frozen receipts and validate any environment differences before asserting identical replay. '
            'Do not overwrite any restored/original output. For a fragment, its saved trial_offset/namespace reproduces that exact existing trial. '
            'No source/binary cache was copied into these archives; build/source hashes identify them.','',
            '## Reproduce the final combined reports','',
            'Use the read-only combined-plan wrapper rather than the original primary-plan-only report command. '
            'It overlays the predeclared extra refinement and supplemental confirmation plans, preserves this input run, '
            'and writes a separate new report directory. No statistical samples or simulator jobs are executed.','',
            '```bash',
            'python3 30_experiments/2026-10-30_dec_tec_quality_frontier/report_combined.py \\',
            '  --run CURRENT_RUN_DIRECTORY \\',
            '  --output NEW_EMPTY_REPORT_DIRECTORY',
            '```','',
            'NEW_EMPTY_REPORT_DIRECTORY must be outside CURRENT_RUN_DIRECTORY and contain no previous report. '
            'If only metadata/scalar records are restored, the wrapper reproduces exact numerical success/CI tables '
            'and explicitly marks dense residual/covariance information unavailable. Restore/copy the indexed dense originals '
            'to reproduce those factors; no vectors are fabricated. Covariance/replay references resolve to this actual run, '
            'not to a disposable metadata view.','',
            'The entire run is a bounded functional/model experiment. Archiving does not promote partial samples, change confidence '
            'labels, alter policies, manufacture native timing or add statistical attempts.','']
        (root/'RAW_RECORDS.md').write_text('\n'.join(instructions)+'\n')
        publication=dict(status='VERIFIED_COMPACT_PUBLICATION',generated_at=now(),
            publication_stage='prepared for parent commit/push; this tool performs no Git mutations',git_push_performed=False,
            archive_manifest='evidence_archives/archive_manifest.json',
            original_evidence_file_count=len(inventory),original_evidence_bytes=sum(r['bytes'] for r in inventory),
            original_raw_tree_files_ignored=len(metadata)+len(dense),
            publication_routes=dict(index['counts']),scalar_seed_cost_metadata_archive_published=True,
            dense_archive_published=publish_dense,server_only_original_dense_files=0 if publish_dense else len(dense),
            individual_raw_files_published_directly=False,originals_deleted=False,original_raw_files_modified=False,
            source_or_binary_copies=False,original_combined_raw_cap_bytes=raw_cap,
            compact_publication_cap_bytes=compact_cap,dense_soft_cap_bytes=soft_compact_cap,
            direct_file_list_in='publication_checksums.json',all_original_routes_in='publication_file_index.jsonl.gz')
        save(root/'publication_manifest.json',publication)
        direct_files=routes_for_files(root,inventory,metadata_paths,dense_paths,publish_dense)
        ignored=git_ignored(direct_files)
        if ignored:raise RuntimeError('direct publication artifacts are unexpectedly Git-ignored: '+str(ignored[:12]))
        checks={str(p.relative_to(root)):dict(bytes=p.stat().st_size,sha256=digest(p),published_directly=True)
                for p in direct_files}
        # Final managed manifests are small; account for their final serialization.
        compact=sum(v['bytes'] for v in checks.values())
        publication.update(compact_evidence_bytes_before_checksum_index=compact,direct_published_files_excluding_checksum_index=len(checks),
                           total_server_bytes_after_archiving=total_bytes(root))
        save(root/'publication_manifest.json',publication)
        checks['publication_manifest.json']=dict(bytes=(root/'publication_manifest.json').stat().st_size,
            sha256=digest(root/'publication_manifest.json'),published_directly=True)
        save(root/'publication_checksums.json',checks)
        compact_final=sum(v['bytes'] for v in checks.values())+(root/'publication_checksums.json').stat().st_size
        server_final=total_bytes(root)
        if compact_final>compact_cap or server_final>raw_cap:
            raise ArchiveBudgetExceeded(f'final cap exceeded: compact={compact_final}, server={server_final}')
        if publish_dense and compact_final>=soft_compact_cap:
            raise ArchiveBudgetExceeded('dense archive unexpectedly exceeds the strict95MiB soft inclusion budget')
        summary=dict(status='PASS',metadata_members=len(metadata),dense_members=len(dense),
            dense_archive_published=publish_dense,compact_final_bytes=compact_final,total_server_bytes=server_final,
            original_files_deleted=False,original_raw_files_modified=False,direct_checksum_entries=len(checks),
            original_manifest_sha256=original_manifest_sha,member_index=manifest['member_index'],
            archiver_source_sha256=digest(__file__))
        save(root/'publication_summary.json',summary)
        # Include the final summary as a direct file, then verify every final hash.
        checks['publication_summary.json']=dict(bytes=(root/'publication_summary.json').stat().st_size,
            sha256=digest(root/'publication_summary.json'),published_directly=True)
        # Serialization lengths stabilize quickly; iterate so final byte totals
        # include the summary/checksum themselves rather than understating them.
        for _ in range(6):
            publication['direct_published_files_excluding_checksum_index']=len(checks)
            publication['final_compact_bytes']=summary['compact_final_bytes']
            publication['final_server_bytes']=summary['total_server_bytes']
            save(root/'publication_manifest.json',publication)
            checks['publication_manifest.json']=dict(bytes=(root/'publication_manifest.json').stat().st_size,
                sha256=digest(root/'publication_manifest.json'),published_directly=True)
            checks['publication_summary.json']=dict(bytes=(root/'publication_summary.json').stat().st_size,
                sha256=digest(root/'publication_summary.json'),published_directly=True)
            save(root/'publication_checksums.json',checks)
            final_compact=sum(v['bytes'] for v in checks.values())+(root/'publication_checksums.json').stat().st_size
            final_server=total_bytes(root)
            if summary['compact_final_bytes']==final_compact and summary['total_server_bytes']==final_server:
                break
            summary.update(compact_final_bytes=final_compact,total_server_bytes=final_server,direct_checksum_entries=len(checks))
            save(root/'publication_summary.json',summary)
        else:raise RuntimeError('final publication byte accounting did not stabilize')
        if final_compact>compact_cap or final_server>raw_cap:
            raise ArchiveBudgetExceeded('final checksum/summary exceeds original raw/compact cap')
        if publish_dense and final_compact>=soft_compact_cap:
            raise ArchiveBudgetExceeded('final dense-inclusive evidence does not fit strictly below95MiB')
        ignored=git_ignored([root/name for name in checks]+[root/'publication_checksums.json'])
        if ignored:raise RuntimeError('final direct files are Git-ignored: '+str(ignored[:12]))
        for name,value in checks.items():
            if digest(root/name)!=value['sha256']:raise AssertionError('final publication checksum changed: '+name)
        # Raw originals, including immutable backups, remain byte/mode identical.
        for record in metadata+dense:
            path=root/record['path']
            if digest(path)!=record['sha256'] or stat.S_IMODE(path.stat().st_mode)!=record['mode']:
                raise AssertionError('original raw evidence changed: '+record['path'])
        return summary
    except BaseException as error:
        manifest.update(status='FAILED_PUBLICATION_ARCHIVE',error=type(error).__name__+': '+str(error),finished_at=now(),
                        original_files_deleted=False,original_raw_files_modified=False)
        save(archive_dir/'archive_manifest.json',manifest)
        if (root/'publication_manifest.json').exists():
            publication=load(root/'publication_manifest.json')
            publication.update(status='FAILED_PUBLICATION_ARCHIVE',error=manifest['error'],ready_for_publication=False)
            save(root/'publication_manifest.json',publication)
        raise


def restore_archives(archives,destination,index_path):
    """Safe extraction into absent raw paths, preserving0444 backup bytes."""
    destination=Path(destination).resolve();destination.mkdir(parents=True,exist_ok=True)
    with gzip.open(index_path,'rt') as stream:records=[json.loads(line) for line in stream]
    directories={};verified=[]
    for archive_path in map(Path,archives):
        expected={r['member']:r for r in records if r.get('archive') and Path(r['archive']).name==archive_path.name}
        if not expected:raise ValueError('archive has no published members in the given index')
        seen=set()
        with tarfile.open(archive_path,'r:gz') as archive:
            for member in archive:
                relative=safe_member_name(member.name);target=destination/relative
                # Reject existing symlink parents as well as malicious tar links.
                for parent in [target,*target.parents]:
                    if parent==destination.parent:break
                    if parent.exists() and parent.is_symlink():raise ValueError('restore path contains a symlink')
                if not target.resolve(strict=False).is_relative_to(destination):raise ValueError('restore path escapes destination')
                if member.isdir():
                    if target.exists() and not target.is_dir():raise FileExistsError(str(target))
                    created=not target.exists();target.mkdir(parents=True,exist_ok=True)
                    if created:directories[target]=member.mode&0o777
                    continue
                if not member.isfile():raise ValueError('archive links/special files are refused')
                if member.name not in expected or member.name in seen:raise ValueError('unexpected/duplicate member')
                if target.exists():raise FileExistsError('never overwrite existing restored evidence: '+str(target))
                record=expected[member.name]
                if member.size!=record['bytes'] or member.mode!=record['mode']:raise ValueError('member metadata differs from index')
                target.parent.mkdir(parents=True,exist_ok=True)
                source=archive.extractfile(member);h=hashlib.sha256()
                with target.open('xb') as stream:
                    for block in iter(lambda:source.read(1024**2),b''):stream.write(block);h.update(block)
                if h.hexdigest()!=record['sha256']:raise ValueError('restored member SHA mismatch')
                target.chmod(member.mode&0o777);seen.add(member.name);verified.append(str(relative))
        if seen!=set(expected):raise ValueError('archive omitted indexed members')
    for path,mode in sorted(directories.items(),key=lambda item:len(item[0].parts),reverse=True):path.chmod(mode)
    return dict(status='PASS',restored_files=len(verified),destination=str(destination),all_member_hashes_verified=True)


def selftest():
    # Isolated synthetic metadata only, while the real campaign can keep running.
    assert dense_vector('original_trials.jsonl.gz') and dense_vector('trials.jsonl.gz.original')
    assert not dense_vector('selected_trials.jsonl.gz') and not dense_vector('trial_seeds.jsonl.gz')
    with tempfile.TemporaryDirectory(prefix='exp30_archive_postprocessing_guard_') as tmp:
        root=Path(tmp)
        for pending in ('REPAIR_IN_PROGRESS','PENDING_AUDIT','FAILED'):
            save(root/'manifest.json',dict(postprocessing_status=pending))
            try:require_postprocessing_complete(root)
            except RuntimeError:pass
            else:raise AssertionError('archive allowed before postprocessing verification')
        for verified in ('VERIFIED','DONE'):
            save(root/'manifest.json',dict(postprocessing_status=verified));require_postprocessing_complete(root)
        save(root/'manifest.json',{});require_postprocessing_complete(root)
    with tempfile.TemporaryDirectory(prefix='exp30_archive_selftest_') as tmp:
        root=Path(tmp)/'run';root.mkdir()
        save(root/'manifest.json',dict(experiment_id='EXP-20261030-03',status='PARTIAL',stages={}))
        (root/'RESULT_ANALYSIS.md').write_text('Measured report.  \nNo native claim.\t\n')
        originals={}
        for relative,payload in [
            ('safety/jobs/a/result.json',b'{"status":"DONE"}\n'),
            ('pilot/jobs/b/metrics.jsonl.gz',gzip.compress(b'{"trial":0,"quality1":false}\n')),
            ('refinement/jobs/c/pre_parallel_completion_original/result.json',b'{"status":"PARTIAL"}\n'),
            ('refinement/jobs/c/pre_parallel_completion_original/RESULT_ANALYSIS.md',b'IMMUTABLE original Markdown.  \n'),
            ('refinement/jobs/c/pre_parallel_completion_original/trials.jsonl.gz',gzip.compress(b'{"trial":0,"error":[5]}\n')),
            ('confirmation/jobs/d/original_trials.jsonl.gz',gzip.compress(b'{"trial":0,"error":[7]}\n')),
            ('confirmation_supplement/primary_reports/RESULT_ANALYSIS.md',b'FROZEN primary report.  \n'),
            ('confirmation_supplement/primary_reports/frontier.csv',b'L,n,success\n1,2000,1996\n'),
            ('confirmation_supplement/primary_reports/figures/original.png',b'\x89PNG\r\n\x1a\nimmutable figure bytes'),
            ('refinement_parallel_completion/fragments/c/trial_000000/job.json',b'{"trial_offset":0}\n')]:
            path=root/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
            if 'original' in relative or '/primary_reports/' in relative:path.chmod(0o444)
            originals[relative]=(payload,stat.S_IMODE(path.stat().st_mode))
        backup=root/'refinement/jobs/c/pre_parallel_completion_original';backup.chmod(0o555)
        (root/'confirmation_supplement/primary_reports').chmod(0o555)
        receipt=package(root,raw_cap=8*1024**2,compact_cap=4*1024**2,soft_compact_cap=3*1024**2,
                        stopped_check=lambda r:dict(status='UNIT_TEST_ISOLATED_NO_PROCESSES'))
        assert receipt['dense_archive_published']
        assert 'report_combined.py' in (root/'RAW_RECORDS.md').read_text() and 'primary-plan-only' in (root/'RAW_RECORDS.md').read_text()
        assert (root/'RESULT_ANALYSIS.md').read_text()=='Measured report.\nNo native claim.\n'
        for name,(payload,mode) in originals.items():
            assert (root/name).read_bytes()==payload and stat.S_IMODE((root/name).stat().st_mode)==mode
        archived=load(root/'evidence_archives/archive_manifest.json')
        assert archived['metadata_archive']['verification']['members_verified']==8
        assert archived['dense_archive']['verification']['members_verified']==2
        with gzip.open(root/'publication_file_index.jsonl.gz','rt') as stream:index=[json.loads(line) for line in stream]
        assert all(not r['published_directly'] and r['published_indirectly'] for r in index if r['path'] in originals)
        assert all(not any(str(p).startswith(prefix+'/') for prefix in RAW_ROOTS) for p in load(root/'publication_checksums.json'))
        assert '/confirmation_supplement/primary_reports/' in (root/'.gitignore').read_text()
        assert (root/'confirmation_supplement/primary_reports/RESULT_ANALYSIS.md').read_bytes()==b'FROZEN primary report.  \n'
        restored=Path(tmp)/'restored'
        restored_info=restore_archives([root/'evidence_archives/metadata.tar.gz',root/'evidence_archives/dense_records.tar.gz'],
            restored,root/'evidence_archives/member_index.jsonl.gz')
        assert restored_info['restored_files']==len(originals)
        for name,(payload,mode) in originals.items():
            assert (restored/name).read_bytes()==payload and stat.S_IMODE((restored/name).stat().st_mode)==mode
        try:restore_archives([root/'evidence_archives/metadata.tar.gz'],restored,root/'evidence_archives/member_index.jsonl.gz')
        except FileExistsError:pass
        else:raise AssertionError('restore overwrote existing evidence')
        for bad in ('/outside','../outside','a/../../outside'):
            try:safe_member_name(bad)
            except ValueError:pass
            else:raise AssertionError('unsafe archive member accepted')
    with tempfile.TemporaryDirectory(prefix='exp30_archive_budget_selftest_') as tmp:
        root=Path(tmp)/'run';root.mkdir();save(root/'manifest.json',dict(experiment_id='EXP-20261030-03',status='PARTIAL'))
        path=root/'pilot/jobs/a/trials.jsonl.gz';path.parent.mkdir(parents=True)
        path.write_bytes(os.urandom(200*1024));metadata=path.with_name('result.json');metadata.write_text('{"status":"PARTIAL"}\n')
        before=path.read_bytes()
        receipt=package(root,raw_cap=2*1024**2,compact_cap=256*1024,soft_compact_cap=100*1024,
                        stopped_check=lambda r:dict(status='UNIT_TEST_ISOLATED_NO_PROCESSES'))
        assert not receipt['dense_archive_published'] and path.read_bytes()==before
        assert not (root/'evidence_archives/dense_records.tar.gz').exists()
        assert '/pilot/jobs/' in (root/'.gitignore').read_text()
        with gzip.open(root/'publication_file_index.jsonl.gz','rt') as stream:
            dense=next(json.loads(line) for line in stream if 'trials.jsonl.gz' in line)
        assert dense['publication_route']=='server_only_original' and not dense['published_directly'] and not dense['published_indirectly']
    with tempfile.TemporaryDirectory(prefix='exp30_archive_safety_selftest_') as tmp:
        root=Path(tmp);outside=root/'outside';outside.write_text('unchanged')
        run=root/'run';run.mkdir();(run/'link').symlink_to(outside)
        try:regular_inventory(run)
        except ValueError:pass
        else:raise AssertionError('outside symlink accepted')
        assert outside.read_text()=='unchanged'
    with tempfile.TemporaryDirectory(prefix='exp30_archive_rawcap_selftest_') as tmp:
        root=Path(tmp)/'run';root.mkdir();save(root/'manifest.json',dict(experiment_id='EXP-20261030-03',status='PARTIAL'))
        path=root/'pilot/jobs/a/trials.jsonl.gz';path.parent.mkdir(parents=True);payload=os.urandom(200*1024);path.write_bytes(payload)
        path.with_name('result.json').write_text('{"status":"PARTIAL"}\n')
        receipt=package(root,raw_cap=360*1024,compact_cap=4*1024**2,soft_compact_cap=3*1024**2,
                        stopped_check=lambda r:dict(status='UNIT_TEST_ISOLATED_NO_PROCESSES'))
        assert not receipt['dense_archive_published'] and path.read_bytes()==payload
        assert receipt['total_server_bytes']<=360*1024
        assert not list((root/'evidence_archives').glob('*.partial'))
    return dict(status='PASS',physical_attempts=0,scope='TemporaryDirectory synthetic metadata only',
        checks=['all archived member bytes/SHA/modes','0444 flat/nested backups unchanged and restored','safe no-overwrite restore',
                'metadata/dense publication routes','dense budget skip with originals preserved','raw ignore routes',
                'outside symlink refusal','path traversal refusal','root Markdown only normalization','final direct checksums',
                'original combined raw cap prevents duplicate dense archive','immutable Markdown backups never normalized',
                'combined-plan report reproduction instructions','primary MD/CSV/PNG snapshots archived and restored byte-exact',
                'snapshot Markdown whitespace never normalized','archive-only verified postprocessing gate'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--selftest',action='store_true')
    parser.add_argument('--restore-to',type=Path)
    parser.add_argument('--archive',type=Path,action='append')
    parser.add_argument('--member-index',type=Path)
    args=parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest()));return
    if args.restore_to:
        if not args.archive or not args.member_index:parser.error('restore requires --archive and --member-index')
        print(json.dumps(restore_archives(args.archive,args.restore_to,args.member_index)));return
    if args.run is None:parser.error('--run ROOT or --selftest required')
    root=args.run.resolve(strict=True)
    lock_path=root/'.archive_evidence.lock'
    descriptor=os.open(lock_path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    with os.fdopen(descriptor,'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print(json.dumps(package(root)))


if __name__=='__main__':
    main()
