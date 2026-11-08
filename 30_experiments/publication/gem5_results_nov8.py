#!/usr/bin/env python3
"""Export completed native cases and explicit live snapshots without simulations."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
from export_evidence import Export

REPO = Path(__file__).resolve().parents[2]
EXP = REPO/'30_experiments'
OLD = EXP/'runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900'
FIRST = EXP/'2026-11-07_gem5_mat16_L1_L2_parallel/runs/run_20261107T182534_844537+0900'
RESUME = EXP/'2026-11-08_gem5_L1_L2_resume/runs/run_20261108T172957_215935+0900'
PREFIX = 'system.mem_ctrl.dram.'


def load(p): return json.loads(Path(p).read_text())
def digest(data): return hashlib.sha256(data).hexdigest()
def sha(p): return digest(Path(p).read_bytes())
def save(p, value): Path(p).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')
def now(): return datetime.now(timezone(timedelta(hours=9))).isoformat()
def require(ok, message):
    if not ok: raise RuntimeError(message)


def source_binding(inventory):
    transition = load(EXP/'2026-11-08_gem5_log_cleanup/logging_policy_transition.json')
    result = []
    for relative, expected in inventory.items():
        current = REPO/relative
        if current.exists() and sha(current) == expected:
            resolved, kind = current, 'CURRENT_BYTES_MATCH_EXECUTED_SOURCE'
        else:
            change = transition['source_changes'].get(relative, {})
            resolved = REPO/change.get('preserved_source', '__missing__')
            require(change.get('before_sha256') == expected and resolved.is_file() and sha(resolved) == expected,
                    'executed source bytes unavailable: '+relative)
            kind = 'ARCHIVED_EXECUTED_SOURCE_BEFORE_LOGGING_CHANGE'
        result.append(dict(original_path=relative, expected_sha256=expected,
                           resolved_path=str(resolved.relative_to(REPO)), resolution=kind))
    return result


def check_case(read, folder, fixture_bytes):
    c = json.loads(read(folder+'/result.json'))
    r = c['result']
    require(c['actual_gem5_exit_code'] == 0 and r['status'] == 'PASS' and r['golden_match'], 'case exit/gold')
    require(c['M'] == c['N'] == 4096 and c['scenario'] == 'HEALTHY_P0', 'case scope')
    require(c['fixture_manifest_sha256'] == digest(fixture_bytes), 'fixture manifest binding')
    fm = json.loads(fixture_bytes)
    require(digest(struct.pack('<'+'q'*len(r['values']), *r['values'])) == fm['files']['golden.i64le']['sha256'], 'all DATA vs saved independent gold')
    command = json.loads(read(folder+'/command.json'))
    require(command['status'] == 'PASS' and command['returncode'] == 0, 'actual command exit')
    stdout = read(folder+'/stdout.log')
    lines = [s.split(' ',1)[1] for s in stdout.decode().splitlines() if s.startswith('PIEC_GEMV_RESULT ')]
    require(len(lines) == 1 and json.loads(lines[0]) == r and digest(stdout) == c['output_sha256'], 'stdout/result SHA')
    raw_roi = read(folder+'/roi_stats.json')
    require(digest(raw_roi) == c['ROI_stats_sha256'], 'ROI SHA')
    roi = json.loads(raw_roi); stats = roi['stats']
    require(roi['selected_section'] == c['ROI_stats_section'] == 0 and stats['simFreq'] == 10**12, 'explicit ROI/timebase')
    require(stats['simTicks'] == c['ROI_sim_ticks'], 'ROI tick identity')
    for counter, key in [('piecSignedMultiplies','multiply_commands'), ('piecSignedAdds','add_commands'),
                         ('piecLCCommands','LC_MOV'), ('piecGBCommands','GB_MOV')]:
        require(stats[PREFIX+counter] == r[key], 'native/guest counter '+counter)
    checked = c['mode'] in ('CHECK_ONLY_HEALTHY','P0_FULL')
    require(stats[PREFIX+'piecCheckpointOffers'] == (r['checkpoints'] if checked else 0), 'logical versus captured offers')
    require(r['PASS'] == (r['checkpoints'] if checked else 0), 'healthy PASS count')
    require(r['alarms'] == r['CORRECTED'] == r['DUE'] == r['unmaterializable'] == r['synthetic_symbol_controls'] == 0, 'healthy scope')
    if c['mode'] != 'M0_DATA_ONLY': require(r['CHECK_golden_match'], 'CHECK gold flag')
    require(stats[PREFIX+'piecCheckpointMaxRing'] <= 16, 'Q16 bound')
    life = json.loads(read(folder+'/lifecycle_validation.json'))
    for key in ('piecDrainLedgerBalance','piecDrainOutstandingDataEvents','piecDrainInternalReadPending','piecDrainReadEntries','piecDrainWriteEntries'):
        require(life[key] == stats[PREFIX+key] == 0, 'final DRAIN '+key)
    require(life['piecDrainChecks'] == life['piecDrainCommands'] == 1, 'final DRAIN count')
    require(c['native_binary_sha256'] == '6c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf', 'native ELF identity')
    return dict(L=c['L'], mode=c['mode'], ROI_sim_ticks=c['ROI_sim_ticks'],
        ROI_sim_seconds=c['ROI_sim_ticks']/10**12, checkpoints=r['checkpoints'], captured_PASS=r['PASS'],
        multiply_commands=r['multiply_commands'], add_commands=r['add_commands'], LC_MOV=r['LC_MOV'], GB_MOV=r['GB_MOV'],
        checkpoint_batches=r['checkpoint_batches'], actual_max_capture_ring=stats[PREFIX+'piecCheckpointMaxRing'],
        result_sha256=digest(read(folder+'/result.json')), ROI_stats_sha256=c['ROI_stats_sha256'],
        guest_sha256=c['guest_sha256'], native_binary_sha256=c['native_binary_sha256'], status='PASS')


def observe():
    processes = []
    for p in Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            argv = [s.decode() for s in (p/'cmdline').read_bytes().split(b'\0') if s]
            if not argv or Path(argv[0]).name != 'gem5.opt': continue
            if not any(str(root) in ' '.join(argv) for root in (OLD,RESUME)): continue
            f = (p/'stat').read_text().rsplit(')',1)[1].split()
            processes.append(dict(pid=int(p.name),start_tick=int(f[19]),state=f[0],
                cpu_affinity=sorted(os.sched_getaffinity(int(p.name))),argv=argv))
        except (OSError,UnicodeError): pass
    original = load(OLD/'manifest.json'); pid = original['controller_pid']
    try:
        f=(Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()
        identity=int(f[19])==original['controller_start_tick'] and f[0]!='Z'
    except OSError: identity=False
    return dict(observed_at=now(), original_root_manifest_status=original['status'],
        original_outer_controller_identity_matches=identity,
        original_note='Root RUNNING is stale after outer-controller exit; actual driver/native child is observed separately.',
        continuation_status=load(RESUME/'manifest.json')['status'], actual_native_processes=processes,
        whole_campaign_complete=False, new_simulations=0, processes_modified=False)


def export(output):
    output.mkdir(parents=True,exist_ok=False)
    cases = load(OLD/'native_full/artifacts/gemv_cases.json')
    baselines = [load(p)['native_record'] for p in sorted((FIRST/'full').glob('*/worker_receipt.json')) if load(p)['status']=='PASS']
    groups = [('ORIGINAL_COMPLETED',OLD,cases,'PARTIAL_COMPLETED_WITH_ACTIVE_NATIVE_CHILD'),
              ('L1_L2_BASELINES',FIRST,baselines,'PARTIAL_DISK_GUARD_FOUR_COMPLETED')]
    catalog=[];items=[];sources={}
    names={'result.json','roi_stats.json','lifecycle_validation.json','command.json','geometry_config.json','stats.txt','stdout.log','config.json','config.ini'}
    top=('manifest.json','pid.json','source_hashes.json','experiment_spec_snapshot.json','environment.json','reproduction.sh',
         'completion.json','failure.txt','guest_build.json','validation_receipt.json','input_audit.json','dag_validation.json','LAUNCH_VERIFICATION.json')
    for name,root,records,status in groups:
        e=Export(root,output/name)
        e.select(root/p for p in top)
        if root==OLD:
            e.select(root.glob('fixtures/*/fixture_manifest.json'))
            e.add(root/'native_full/artifacts/gemv_cases.json')
        else:
            e.select((root/'full').glob('*/execution.json'))
            e.select((root/'full').glob('*/spec.json'))
        for c in records:
            folder=Path(c['path']);relative=str(folder.relative_to(root))
            e.select(p for p in folder.iterdir() if p.is_file() and p.name in names)
            if root==FIRST: e.add(folder.parent.parent/'worker_receipt.json')
            catalog.append(dict(export=name,folder=relative,L=c['L'],mode=c['mode']))
        items.append(e.finish(status,'Closed case evidence only; detailed logs intentionally deleted by user, arrays/ELF/builds retained on server.'))
        sources[name]=source_binding(load(root/'source_hashes.json'))
    e=Export(RESUME,output/'QUIET_CONTINUATION_LIVE')
    e.select(RESUME/p for p in ('manifest.json','source_hashes.json','resume_binding.json','resume_validation.json','full_plan.json','LAUNCH_VERIFICATION.json','reproduction.sh'))
    for name in ('spec.json','execution.json','command.json','geometry_config.json','config.ini','config.json'):
        e.select((RESUME/'full').rglob(name))
    items.append(e.finish('RUNNING_FOUR_QUIET_NATIVE_CASES','Immutable launch/configuration and as-of status only; unfinished ROI/results are excluded.'))
    sources['QUIET_CONTINUATION_LIVE']=source_binding(load(RESUME/'source_hashes.json'))
    save(output/'case_catalog.json',catalog);save(output/'source_resolutions.json',sources);save(output/'LIVE_STATE.json',observe())
    save(output/'PUBLICATION_INDEX.json',dict(created_at=now(),base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        collector_sha256=sha(__file__),items=items,new_simulations=0,arrays_copied=False,raw_deleted_by_export=False,
        derived_files=[dict(path=n,sha256=sha(output/n)) for n in ('case_catalog.json','source_resolutions.json','LIVE_STATE.json')]))
    result,rows=verify(output)
    with (output/'completed_cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    save(output/'PUBLICATION_VERIFICATION.json',result)
    return result


def verify(output):
    index=load(output/'PUBLICATION_INDEX.json')
    require(index['collector_sha256']==sha(__file__) and index['new_simulations']==0,'collector/index')
    for p in index['derived_files']: require(sha(output/p['path'])==p['sha256'],'derived file SHA')
    restored={};count=size=0
    for item in index['items']:
        root=output/Path(item['export']).name
        require(sha(root/'EXPORT_MANIFEST.json')==(root/'EXPORT_MANIFEST.sha256').read_text().split()[0],'export manifest SHA')
        m=load(root/'EXPORT_MANIFEST.json');blobs={}
        for r in m['files']:
            p=(root/r['published_relative_path']).resolve();require(root.resolve() in p.parents,'export path traversal')
            raw=p.read_bytes();require(len(raw)==r['published_bytes'] and digest(raw)==r['published_sha256'],'published bytes/SHA')
            data=gzip.decompress(raw) if r['encoding']=='gzip_original_bytes' else raw
            require(len(data)==r['original_bytes'] and digest(data)==r['original_sha256'],'restored bytes/SHA')
            blobs[r['original_relative_path']]=data;count+=1;size+=len(raw)
        restored[root.name]=blobs
    for group,bindings in load(output/'source_resolutions.json').items():
        original=json.loads(restored[group]['source_hashes.json'])
        require(len(bindings)==len(original),'source binding count')
        for r in bindings:
            require(original[r['original_path']]==r['expected_sha256'] and sha(REPO/r['resolved_path'])==r['expected_sha256'],'executed source SHA')
    fixture=restored['ORIGINAL_COMPLETED']['fixtures/fullrange/fixture_manifest.json']
    rows=[]
    for c in load(output/'case_catalog.json'):
        row=check_case(lambda name:restored[c['export']][name],c['folder'],fixture)
        require((row['L'],row['mode'])==(c['L'],c['mode']),'catalog identity')
        rows.append(dict(export=c['export'],**row))
    require(len({(r['L'],r['mode']) for r in rows})==len(rows),'duplicate configurations')
    rows.sort(key=lambda r:(r['L'],r['mode']))
    return dict(status='PASS',verified_at=now(),copied_files_verified=count,published_bytes=size,
        completed_native_configurations=len(rows),all_completed_DATA_values_match_gold=True,
        native_counters_and_final_DRAIN_verified=True,current_and_archived_executed_sources_verified=True,
        unfinished_continuation_configurations=4,new_simulations=0,new_MC_samples=0,
        scope='Healthy synthetic INT8 native timing; explicit mapping/DDR/controller MODEL boundaries remain. No faulted reliability inference.'),rows


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('export','verify'));p.add_argument('directory',type=Path)
    a=p.parse_args();result=export(a.directory.resolve()) if a.mode=='export' else verify(a.directory.resolve())[0]
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
