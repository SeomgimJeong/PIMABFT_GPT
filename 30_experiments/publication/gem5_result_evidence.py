#!/usr/bin/env python3
"""Publish completed gem5 cases without changing or restarting their producer."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

from export_evidence import Export

REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO/'30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900'
PREFIX = 'system.mem_ctrl.dram.'
MODES = ('M0_DATA_ONLY', 'M1_MATCHED_CHECK_COMPUTE_BYPASS', 'CHECK_ONLY_HEALTHY', 'P0_FULL')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024**2), b''):
            h.update(block)
    return h.hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')


def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def write_csv(path, rows):
    with Path(path).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def audit_inputs(source):
    # Signed INT8 and the recorded small integer K make these int64 references
    # exact: even the conservative 4096*128*128*max(sum(abs(K_row))) < 2**63.
    import numpy as np
    receipts = []
    for p in sorted((source/'fixtures').glob('*/fixture_manifest.json')):
        m = load(p)
        for name, binding in m['files'].items():
            f = p.parent/name
            require(f.stat().st_size == binding['bytes'] and sha(f) == binding['sha256'], 'input SHA/size: '+str(f))
        M, N = m['M'], m['N']
        w = np.fromfile(p.parent/'W.i8', dtype=np.int8).reshape(M, N).astype(np.int64)
        x = np.fromfile(p.parent/'x.i8', dtype=np.int8).astype(np.int64)
        gold = np.fromfile(p.parent/'golden.i64le', dtype='<i8')
        require(np.array_equal(w @ x, gold), 'independent W@x: '+str(p))
        padded = np.zeros(((M+3)//4*4, N), dtype=np.int64)
        padded[:M] = w
        k = np.asarray(m['K'], dtype=np.int64)
        require(N*128*128*int(np.abs(k).sum(axis=1).max()) < 2**63, 'reference overflow bound')
        expected_r = np.einsum('ab,gbk->gak', k, padded.reshape(-1, 4, N))
        r = np.fromfile(p.parent/'R.i16le', dtype='<i2').reshape(-1, 4, N)
        require(np.array_equal(expected_r, r), 'independent K@W: '+str(p))
        receipts.append(dict(manifest=str(p.relative_to(source)), manifest_sha256=sha(p),
            M=M, N=N, input_files=m['files'], independent_all_DATA_dots=M,
            independent_all_CHECK_weight_values=int(r.size), status='PASS'))
    return receipts


def observe(source, cases):
    m = load(source/'manifest.json')
    pid = m['controller_pid']
    stat = Path('/proc/{}/stat'.format(pid))
    fields = stat.read_text().rsplit(')', 1)[1].split() if stat.exists() else []
    matches = bool(fields and fields[19] == str(m['controller_start_tick']))
    if m['status'] == 'RUNNING':
        require(matches and fields[0] != 'Z', 'RUNNING manifest without matching live controller')
    processes = []
    for d in Path('/proc').iterdir():
        if not d.name.isdigit():
            continue
        try:
            argv = (d/'cmdline').read_bytes().split(b'\0')
            if argv and Path(argv[0].decode()).name == 'gem5.opt' and str(source).encode() in b' '.join(argv):
                ps = (d/'stat').read_text().rsplit(')', 1)[1].split()
                processes.append(dict(pid=int(d.name), start_tick=int(ps[19]), state=ps[0],
                                      argv=[a.decode() for a in argv if a]))
        except (OSError, UnicodeError, ValueError):
            continue
    active = [p.name for p in (source/'native_full/artifacts').glob('gemv_*')
              if p.is_dir() and not (p/'result.json').exists()]
    return dict(observed_at=now(), campaign_status=m['status'], controller_pid=pid,
        controller_start_tick=m['controller_start_tick'], controller_identity_matches=matches,
        controller_state=fields[0] if fields else None, active_gem5_processes=processes,
        active_case_directories=active, completed_full_stage_cases=len(cases),
        completed_4096_square_cases=sum(c['M'] == c['N'] == 4096 for c in cases),
        required_4096_square_cases=12, full_campaign_completed=m.get('actual_native_GEMV_completed', False),
        new_simulations=0, processes_modified=False)


def export(output):
    output.mkdir(parents=True, exist_ok=False)
    full = load(SOURCE/'native_full/artifacts/gemv_cases.json')
    smoke = load(SOURCE/'native_smoke/artifacts/gemv_cases.json')
    live = observe(SOURCE, full)
    frozen = load(SOURCE/'source_hashes.json')
    for name, digest in frozen.items():
        require(sha(REPO/name) == digest, 'frozen source changed: '+name)
    inputs = audit_inputs(SOURCE)
    binaries = {}
    for stage in ('native_full', 'native_smoke'):
        binary = SOURCE/stage/'artifacts/guests/piec_gemv'
        binaries[str(binary)] = sha(binary)
    native_paths = {load(Path(c['path'])/'command.json')['command'][0] for c in full+smoke}
    for name in sorted(native_paths):
        binary = Path(name)
        binaries[str(binary)] = sha(binary)
    for c in full+smoke:
        require(c['guest_sha256'] in binaries.values(), 'guest ELF SHA mismatch')
        require(c['native_binary_sha256'] in binaries.values(), 'native ELF SHA mismatch')
    e = Export(SOURCE, output/'EVIDENCE')
    e.select(SOURCE/name for name in ('manifest.json', 'pid.json', 'source_hashes.json',
        'experiment_spec_snapshot.json', 'environment.json', 'reproduction.sh', 'handoff_snapshot_20261104.json'))
    e.select(SOURCE.glob('fixtures/*/fixture_manifest.json'))
    names = {'receipt.json', 'execution.json', 'command.json', 'result.json', 'roi_stats.json',
             'lifecycle_validation.json', 'validated_control.json', 'config.ini', 'config.json',
             'geometry_config.json', 'stats.txt', 'stdout.log', 'stderr.log', 'feature_matrix.json'}
    for stage in ('allocator256_negative', 'native_build', 'native_validate', 'native_smoke'):
        e.select(p for p in (SOURCE/stage).rglob('*') if p.is_file() and p.name in names)
    e.add(SOURCE/'native_smoke/artifacts/gemv_cases.json')
    e.add(SOURCE/'native_full/artifacts/gemv_cases.json')
    e.add(SOURCE/'native_full/command.json')
    for c in full:
        e.select(p for p in Path(c['path']).iterdir() if p.is_file() and p.name in names)
    for name in live['active_case_directories']:
        # Only immutable launch/configuration records from unfinished cases.
        for filename in ('command.json', 'geometry_config.json', 'config.json', 'config.ini'):
            e.add(SOURCE/'native_full/artifacts'/name/filename)
    item = e.finish(live['campaign_status'], 'Completed case results/ROI/lifecycle and closed controls. Active cases contribute immutable command/config only; no active stats/results are presented as final.')
    dump(output/'LIVE_STATE.json', live)
    dump(output/'INPUT_AND_SOURCE_AUDIT.json', dict(status='PASS', checked_at=now(),
        frozen_sources=len(frozen), binary_sha256=binaries, fixtures=inputs,
        new_simulations=0, scope='Fresh source/input/ELF SHA and independent exact W@x and K@W; no producer execution.'))
    rows = []
    for c in full:
        r = c['result']
        rows.append(dict(L=c['L'], mode=c['mode'], M=c['M'], N=c['N'], scenario=c['scenario'],
            ROI_sim_ticks=c['ROI_sim_ticks'], ROI_sim_seconds=c['ROI_sim_ticks']/10**12,
            guest_elapsed_seconds=r['steady_GEMV_ns']/10**9, checkpoints=r['checkpoints'],
            captured_PASS=r['PASS'], alarms=r['alarms'], corrected=r['CORRECTED'], DUE=r['DUE'],
            multiply_commands=r['multiply_commands'], add_commands=r['add_commands'],
            LC_MOV=r['LC_MOV'], GB_MOV=r['GB_MOV'], source_staging_bytes=r['source_staging_bytes'],
            result_sha256=sha(Path(c['path'])/'result.json'), ROI_stats_sha256=c['ROI_stats_sha256']))
    write_csv(output/'completed_cases.csv', rows)
    comparisons = []
    for L in sorted({r['L'] for r in rows}):
        matched = {r['mode']:r for r in rows if r['L'] == L and r['M'] == r['N'] == 4096}
        if not all(mode in matched for mode in MODES[:3]):
            continue
        a, b, c = (matched[mode]['ROI_sim_seconds'] for mode in MODES[:3])
        comparisons.append(dict(L=L, M0_seconds=a, M1_seconds=b, CHECK_ONLY_seconds=c,
            P0_seconds=matched['P0_FULL']['ROI_sim_seconds'] if 'P0_FULL' in matched else '',
            CHECK_ONLY_over_M0=c/a, M1_over_M0=b/a, CHECK_ONLY_over_M1=c/b,
            matched_layout_compute_increment_seconds=b-a, normal_path_increment_seconds=c-b,
            normal_path_increment_percent_of_M1=100*(c-b)/b,
            compute_layout_share_of_total_increment=(b-a)/(c-a)))
    write_csv(output/'comparisons.csv', comparisons)
    derived = ['LIVE_STATE.json', 'INPUT_AND_SOURCE_AUDIT.json', 'completed_cases.csv', 'comparisons.csv']
    dump(output/'PUBLICATION_INDEX.json', dict(schema='gem5_completed_case_publication_v1',
        created_at=now(), base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
        collector_sha256=sha(__file__), item=item,
        derived_files=[dict(path=p, sha256=sha(output/p)) for p in derived],
        new_simulations=0, experiment_sources_modified=False, raw_deleted=False))
    return verify(output, check_local=True)


def verify(output, check_local=False):
    index = load(output/'PUBLICATION_INDEX.json')
    require(index['collector_sha256'] == sha(__file__), 'publication collector changed')
    for p in index['derived_files']:
        require(sha(output/p['path']) == p['sha256'], 'derived bytes: '+p['path'])
    root = output/'EVIDENCE'
    require(sha(root/'EXPORT_MANIFEST.json') == (root/'EXPORT_MANIFEST.sha256').read_text().split()[0], 'export manifest SHA')
    manifest = load(root/'EXPORT_MANIFEST.json')
    records = {r['original_relative_path']:r for r in manifest['files']}
    require(len(records) == len(manifest['files']), 'duplicate exported source path')
    def original(name):
        r = records[name]
        data = (root/r['published_relative_path']).read_bytes()
        return gzip.decompress(data) if r['encoding'] == 'gzip_original_bytes' else data
    def read(name):
        return json.loads(original(name))
    size = 0
    for name, r in records.items():
        p = (root/r['published_relative_path']).resolve()
        require(root.resolve() in p.parents, 'export path escapes evidence root')
        data = p.read_bytes()
        require(len(data) == r['published_bytes'] and hashlib.sha256(data).hexdigest() == r['published_sha256'], 'exported bytes: '+name)
        raw = original(name)
        require(len(raw) == r['original_bytes'] and hashlib.sha256(raw).hexdigest() == r['original_sha256'], 'restored bytes: '+name)
        size += len(data)
    source = Path(manifest['source_root'])
    frozen = read('source_hashes.json')
    if check_local:
        for name, digest in frozen.items():
            require(sha(REPO/name) == digest, 'live frozen source SHA: '+name)
    input_audit = load(output/'INPUT_AND_SOURCE_AUDIT.json')
    require(input_audit['status'] == 'PASS' and input_audit['frozen_sources'] == len(frozen), 'source/input audit')
    if check_local:
        for p, digest in input_audit['binary_sha256'].items():
            require(sha(p) == digest, 'local ELF SHA: '+p)
    fixtures = {}
    for name in records:
        if name.startswith('fixtures/') and name.endswith('/fixture_manifest.json'):
            fixtures[records[name]['original_sha256']] = read(name)
    for audited in input_audit['fixtures']:
        require(records[audited['manifest']]['original_sha256'] == audited['manifest_sha256'], 'audited fixture manifest SHA')
        require(fixtures[audited['manifest_sha256']]['files'] == audited['input_files'], 'audited fixture file bindings')
    for stage in ('native_build', 'native_validate', 'native_smoke'):
        gate = read(stage+'/artifacts/receipt.json')
        require(gate['status'] == 'PASS' and gate['returncode'] == 0, 'native gate receipt: '+stage)
    receipts = []
    for stage in ('native_smoke', 'native_full'):
        cases = read(stage+'/artifacts/gemv_cases.json')
        require(len({c['path'] for c in cases}) == len(cases), 'duplicate completed case')
        for c in cases:
            relative = str(Path(c['path']).relative_to(source))
            require(read(relative+'/result.json') == c, 'result/index mismatch: '+relative)
            command = read(relative+'/command.json')
            require(command['returncode'] == 0 and command['status'] == 'PASS', 'actual command exit status')
            require(c['native_binary_sha256'] == input_audit['binary_sha256'][command['command'][0]], 'native ELF binding')
            require(c['guest_sha256'] in input_audit['binary_sha256'].values(), 'guest ELF binding')
            require(records[relative+'/stdout.log']['original_sha256'] == c['output_sha256'], 'stdout SHA')
            require(records[relative+'/roi_stats.json']['original_sha256'] == c['ROI_stats_sha256'], 'ROI SHA')
            stdout = original(relative+'/stdout.log').decode()
            lines = [s[len('PIEC_GEMV_RESULT '):] for s in stdout.splitlines() if s.startswith('PIEC_GEMV_RESULT ')]
            require(len(lines) == 1 and json.loads(lines[0]) == c['result'], 'stdout/result mismatch')
            r = c['result']
            require(c['actual_gem5_exit_code'] == 0 and r['status'] == 'PASS' and r['golden_match'], 'case completion')
            require((r['M'], r['N'], r['L'], r['mode']) == (c['M'], c['N'], c['L'], c['mode']), 'case identity')
            require(c['fixture_manifest_sha256'] in fixtures, 'fixture binding missing')
            fm = fixtures[c['fixture_manifest_sha256']]
            require((fm['M'], fm['N']) == (c['M'], c['N']), 'fixture dimensions')
            values = r['values']
            import struct
            require(hashlib.sha256(struct.pack('<'+'q'*len(values), *values)).hexdigest() == fm['files']['golden.i64le']['sha256'], 'all returned DATA values vs gold')
            if c['mode'] != 'M0_DATA_ONLY':
                require(r['CHECK_golden_match'], 'CHECK gold')
            roi = read(relative+'/roi_stats.json')
            require(roi['selected_section'] == 0 and c['ROI_stats_section'] == 0, 'wrong ROI section')
            stats = roi['stats']
            # Re-read the raw FIRST statistics block; the exit block includes
            # offline scoring and must not silently replace the explicit ROI.
            text = original(relative+'/stats.txt').decode()
            require(text.count('Begin Simulation Statistics') >= 2, 'missing ROI/exit stats blocks')
            first = text.split('Begin Simulation Statistics', 1)[1].split('End Simulation Statistics', 1)[0]
            raw_counters = {}
            for line in first.splitlines():
                fields = line.split('#', 1)[0].split()
                if len(fields) == 2 and (fields[0] in ('simTicks', 'simFreq') or fields[0].startswith(PREFIX+'piec')):
                    raw_counters[fields[0]] = int(fields[1])
            for key, value in raw_counters.items():
                require(stats[key] == value, 'raw stats/ROI integer mismatch: '+key)
            require(stats['simTicks'] == c['ROI_sim_ticks'] and stats['simFreq'] == 10**12, 'ROI tick binding')
            require(abs(stats['simTicks']/1000-r['steady_GEMV_ns']) <= 1000, 'guest/ROI elapsed time')
            for counter, field in [('piecSignedMultiplies', 'multiply_commands'), ('piecSignedAdds', 'add_commands'),
                                   ('piecLCCommands', 'LC_MOV'), ('piecGBCommands', 'GB_MOV')]:
                require(stats[PREFIX+counter] == r[field], 'native/guest counter: '+counter)
            checked = c['mode'] in ('CHECK_ONLY_HEALTHY', 'P0_FULL')
            require(stats[PREFIX+'piecCheckpointOffers'] == (r['checkpoints'] if checked else 0), 'capture count')
            require(stats[PREFIX+'piecCheckpointMaxRing'] <= 16, 'Q16 capacity')
            require(r['valid_DATA_products'] == c['M']*c['N'], 'DATA product coverage')
            if c['L'] in (4, 8) and c['N'] % c['L'] == 0:
                expected = 0 if c['mode'] == 'M0_DATA_ONLY' else (2*c['N']//c['L']-1)*((c['M']+3)//4)
                require(r['checkpoints'] == expected, 'independent checkpoint count')
            if c['scenario'] == 'HEALTHY_P0':
                require(r['alarms'] == r['CORRECTED'] == r['DUE'] == r['unmaterializable'] == 0, 'healthy outcomes')
                require(r['PASS'] == (r['checkpoints'] if checked else 0), 'healthy PASS coverage')
            lifecycle = read(relative+'/lifecycle_validation.json')
            for key in ('piecDrainInternalReadPending', 'piecDrainLedgerBalance', 'piecDrainOutstandingDataEvents',
                        'piecDrainReadEntries', 'piecDrainWriteEntries'):
                require(lifecycle[key] == stats[PREFIX+key] == 0, 'final DRAIN: '+key)
            require(lifecycle['piecDrainChecks'] == lifecycle['piecDrainCommands'] == 1, 'final DRAIN count')
            require(stats[PREFIX+'nrMaj3'] > 0 and stats[PREFIX+'nrRowClones'] > 0, 'native AP/AAP absent')
            receipts.append(dict(stage=stage, L=c['L'], mode=c['mode'], scenario=c['scenario'],
                status='PASS', full_DATA_outputs_checked=len(values), checkpoint_count=r['checkpoints']))
    with (output/'completed_cases.csv').open() as f:
        rows = list(csv.DictReader(f))
    full = read('native_full/artifacts/gemv_cases.json')
    require(len(rows) == len(full), 'summary row count')
    for row, c in zip(rows, full):
        require(int(row['L']) == c['L'] and row['mode'] == c['mode'], 'summary identity')
        require(int(row['ROI_sim_ticks']) == c['ROI_sim_ticks'], 'summary timing')
    live = load(output/'LIVE_STATE.json')
    require(live['completed_full_stage_cases'] == len(full), 'live completed count')
    return dict(status='PASS', verified_at=now(), copied_files_verified=len(records), published_bytes=size,
        frozen_sources=len(frozen), local_source_and_ELF_SHA_rechecked=check_local,
        native_smoke_cases=sum(r['stage'] == 'native_smoke' for r in receipts),
        native_full_stage_cases=len(full), full_DATA_outputs_checked=sum(r['full_DATA_outputs_checked'] for r in receipts),
        new_simulations=0, experiment_sources_modified=False, cases=receipts,
        scope='Lossless bytes/SHA; stdout/result/index/input-gold identity; explicit ROI and native/guest counters; healthy coverage; Q16 and final DRAIN. Fresh input/source/ELF and exact W@x/K@W audit at export. Not physical BER, native corrector RTL or silicon calibration.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=('export', 'verify'))
    p.add_argument('directory', type=Path)
    p.add_argument('--check-local', action='store_true')
    a = p.parse_args()
    output = a.directory.resolve()
    result = export(output) if a.command == 'export' else verify(output, a.check_local)
    if a.command == 'export':
        dump(output/'PUBLICATION_VERIFICATION.json', result)
    print(json.dumps({k:v for k,v in result.items() if k != 'cases'}, indent=2))


if __name__ == '__main__':
    main()
