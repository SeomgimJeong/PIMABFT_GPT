#!/usr/bin/env python3
"""Export compact, hashed evidence without modifying or restarting experiments.

Run --output NEW_DIRECTORY once. Closed outputs are copied, large textual JSON
is gzip-compressed losslessly, and live reports are copied under their report
lock. Native vectors, event streams, ELF binaries, model operands and debug logs
remain on the server. Every retained original is identified by its SHA256.
"""
import argparse
from contextlib import nullcontext
from datetime import datetime
import fcntl
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

REPO=Path(__file__).resolve().parents[2]
EXP=REPO/'30_experiments'


def sha(data):return hashlib.sha256(data).hexdigest()
def load(path):return json.loads(Path(path).read_text())


class Export:
    def __init__(self,source,target):
        self.source=Path(source);self.target=Path(target);self.target.mkdir(parents=True,exist_ok=False)
        self.records=[]

    def add(self,path):
        path=Path(path)
        if not path.is_file() or path.is_symlink():return
        relative=path.relative_to(self.source)
        before=path.stat();data=path.read_bytes();after=path.stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
            raise RuntimeError('mutable file changed while exporting: '+str(path))
        if data.startswith(b'\x7fELF'):return
        compressed=len(data)>1024**2 and path.suffix in ('.json','.csv','.log','.txt','.v')
        destination=self.target/(str(relative)+('.gz' if compressed else ''))
        destination.parent.mkdir(parents=True,exist_ok=True)
        saved=gzip.compress(data,compresslevel=5,mtime=0) if compressed else data
        destination.write_bytes(saved)
        if (gzip.decompress(saved) if compressed else saved)!=data:raise AssertionError('lossless export failed')
        self.records.append(dict(original_relative_path=str(relative),published_relative_path=str(destination.relative_to(self.target)),
            original_bytes=len(data),original_sha256=sha(data),published_bytes=len(saved),published_sha256=sha(saved),
            encoding='gzip_original_bytes' if compressed else 'original_bytes',source_mtime_ns=before.st_mtime_ns))

    def select(self,paths):
        for path in sorted(set(paths)):self.add(path)

    def finish(self,status,note):
        data=dict(schema='compact_server_evidence_export_v1',created_at=datetime.now().astimezone().isoformat(),
            source_root=str(self.source),source_status=status,note=note,
            exporter_sha256=sha(Path(__file__).read_bytes()),files=self.records,
            omitted_raw_policy='Original full vectors/events/binaries/debug logs remain at source_root; selected metadata and previously recorded raw SHA inventories are published. Omitted raw bytes were not rehashed for this export.')
        path=self.target/'EXPORT_MANIFEST.json';path.write_text(json.dumps(data,indent=2)+'\n')
        (self.target/'EXPORT_MANIFEST.sha256').write_text(sha(path.read_bytes())+'  EXPORT_MANIFEST.json\n')
        return dict(status=status,source=str(self.source),export=str(self.target),files=len(self.records),
            published_bytes=sum(r['published_bytes'] for r in self.records))


def real_campaign(source,target,live=False):
    exporter=Export(source,target)
    names=['manifest.json','completion.json','config_snapshot.json','input_manifest.json','source_hashes.json',
           'build_receipt.json','provenance.json','final_report_receipt.json','main_started.json','START_VERIFICATION.json',
           'jobs.json','frozen_fault_seeds.jsonl.gz']
    exporter.select(source/name for name in names)
    exporter.select(p for p in (source/'validation').rglob('*.json') if '/report_controls/' not in str(p))
    for folder in ('benchmark','random_benchmark'):
        exporter.select(p for p in (source/folder).rglob('*') if p.is_file() and
            (p.suffix in ('.json','.txt') or p.name=='trials.jsonl.gz'))
    report=source/'report'
    if report.exists():
        with (report/'.report.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            summary=load(report/'summary.json')
            if not live:
                assert summary['status']=='DONE' and summary['completed_trials']==60000 and not summary['errors']
                for name,h in summary['output_sha256'].items():assert sha((report/name).read_bytes())==h,name
            exporter.select(p for p in report.iterdir() if p.is_file() and not p.name.startswith('.'))
    if not live:
        exporter.select((source/'final_review_20261105T141135+0900').glob('*'))
    return exporter.finish(load(source/'manifest.json')['status'],
        'Live immutable publication snapshot; progress files may have slightly different observation times; no final completion claimed.' if live else
        'Closed 60,000-trial actual decode campaign; final report file SHA checked. Full per-job vector SHA remain in report/summary.json[.gz].')


def small_grid(source,target):
    exporter=Export(source,target);assert load(source/'completion.json')['status']=='DONE'
    assert load(source/'summary_receipt.json')['status']=='PASS'
    assert load(source/'independent_validation.json')['status']=='PASS'
    exporter.select(p for p in source.iterdir() if p.is_file() and p.suffix in ('.json','.csv','.md'))
    for cell in (source/'cells').iterdir():
        if not cell.is_dir():continue
        exporter.select(p for p in cell.iterdir() if p.is_file() and
            (p.suffix in ('.json','.csv','.md') or p.name=='quality_samples.jsonl.gz'))
        exporter.select((cell/'figures').glob('*.png'))
        exporter.select((cell/'audit').glob('*.json'))
    exporter.select(p for p in (source/'rtl').rglob('*') if p.is_file() and p.suffix in ('.json','.csv','.sv','.v','.ys','.txt','.log','.md'))
    exporter.select(p for p in (source/'resource_changes').rglob('*.json'))
    return exporter.finish('DONE','Closed DEC/SEC grid: compact cell metrics retain individual confirmation outcomes; full per-job event/vector trees remain at source_root. MODEL/generic RTL are not native timing/PDK area.')


def saved_controls(source,target):
    exporter=Export(source,target)
    exporter.select(p for p in source.rglob('*') if p.is_file() and p.suffix in ('.json','.md','.txt','.csv'))
    return exporter.finish('SAVED_CONTROL_EVIDENCE','Existing deterministic node-ready audit controls; no new simulation.')


def gem5_snapshot(source,target):
    exporter=Export(source,target)
    exporter.select(p for p in source.iterdir() if p.is_file() and p.suffix in ('.json','.md','.txt'))
    exporter.select(p for p in source.rglob('*') if p.is_file() and p.name in
        ('receipt.json','validation_receipt.json','execution.json','command.json','stats.txt','config.ini','config.json',
         'gemv_cases.json','gemv_smoke.json','gemv_full.json','analysis.json') and p.stat().st_size<8*1024**2)
    m=load(source/'manifest.json')
    return exporter.finish(m['status'],'Read-only status/gate snapshot; live native run is not declared complete. Large debug logs, native binaries, physical fixtures and mutable raw ledgers stay on server.')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);items=[]
    real=EXP/'2026-11-05_real_decode_dec_g4_mc/runs/campaign_20261105T010748_942171+0900'
    running=EXP/'2026-11-05_dec_g4_L1_L2_random_real/runs/campaign_20261105T144849_377131+0900'
    items.append(real_campaign(real,out/'real_decode_L4_L8_L12_DONE'))
    items.append(real_campaign(running,out/'L1_L2_RUNNING_SNAPSHOT',live=True))
    for name,path in [('DEC_RANDOM_DONE','EXP-20261102-02_dec_small_group_confirmation/campaign_20261102T165449_993381+0900'),
                      ('SEC_RANDOM_DONE','EXP-20261102-03_sec_small_group_confirmation/campaign_after_dec_20261102T220029_407651+0900')]:
        items.append(small_grid(EXP/'runs'/path,out/name))
    for name in ('control_20261103_setup','control_20261103_final'):
        items.append(saved_controls(EXP/'runs/EXP-20261103-01_node_ready_trace_audit'/name,out/name))
    items.append(gem5_snapshot(EXP/'runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900',out/'GEM5_RUNNING_SNAPSHOT'))
    failed=EXP/'2026-11-05_dec_g4_L1_L2_random_real/runs/campaign_20261105T144603_585307+0900'
    exporter=Export(failed,out/'L1_L2_SETUP_FAILURE_PRESERVED')
    exporter.select(failed/name for name in ('manifest.json','completion.json','build_receipt.json','config_snapshot.json','failure.txt','SETUP_FIX.json'))
    exporter.add(failed/'validation/qualification/qualification.json')
    items.append(exporter.finish('SETUP_FAILED_ZERO_MAIN_TRIALS','Legacy comparison wrapper L4/L8-only guard was fixed and revalidated before the current run; no statistical trial discarded.'))
    index=dict(schema='execution_publication_index_v1',created_at=datetime.now().astimezone().isoformat(),
               base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),items=items,
               new_simulations=0,live_sources_modified=False,raw_evidence_deleted=False)
    (out/'PUBLICATION_INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
    print(json.dumps(dict(files=sum(i['files'] for i in items),published_MiB=sum(i['published_bytes'] for i in items)/2**20,items=[{'status':i['status'],'files':i['files'],'directory':str(Path(i['export']).name)} for i in items]),indent=2))


if __name__=='__main__':main()
