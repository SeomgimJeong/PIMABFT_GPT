#!/usr/bin/env python3
"""Publish closed Nov 8 outputs; never launch simulations or modify live runs.

The previous fifteen gem5 cases are referenced and verified in place. Only the
seven newly closed cases and compact PIM receipts/summary are copied. Remote raw
chunks and model operands are deliberately excluded.
"""
import argparse
import csv
import gzip
import hashlib
import io
import itertools
import json
from pathlib import Path
import struct
import subprocess

from export_evidence import Export
import gem5_results_nov8 as previous

REPO = previous.REPO
EXP = previous.EXP
PRIOR = EXP / 'publication/2026-11-08_gem5_completed_update'
PIM = Path('/home/wjdtjarla4/PIM_ABFT/2026-11-08_pim_secded_retry_tera8002/server/checkout/30_experiments/runs/EXP-20261108-02_pim_secded_retry/campaign_20261108T174657_288455+0900')
NAMES = {'result.json', 'roi_stats.json', 'lifecycle_validation.json', 'command.json',
         'geometry_config.json', 'stats.txt', 'stdout.log', 'config.json', 'config.ini'}
sha = previous.sha
digest = previous.digest
load = previous.load
save = previous.save
require = previous.require


def restore(root):
    require(sha(root / 'EXPORT_MANIFEST.json') == (root / 'EXPORT_MANIFEST.sha256').read_text().split()[0], 'manifest hash')
    manifest = load(root / 'EXPORT_MANIFEST.json')
    blobs = {}
    for r in manifest['files']:
        p = (root / r['published_relative_path']).resolve()
        require(root.resolve() in p.parents, 'publication path traversal')
        raw = p.read_bytes()
        require(len(raw) == r['published_bytes'] and digest(raw) == r['published_sha256'], 'published bytes/hash')
        data = gzip.decompress(raw) if r['encoding'] == 'gzip_original_bytes' else raw
        require(len(data) == r['original_bytes'] and digest(data) == r['original_sha256'], 'restored bytes/hash')
        blobs[r['original_relative_path']] = data
    return blobs, sum(r['published_bytes'] for r in manifest['files'])


def check_native(blobs, entry):
    folder = entry['folder']
    read = lambda name: blobs[folder + '/' + name]
    raw = read('result.json')
    c = json.loads(raw)
    r = c['result']
    fm_bytes = blobs['fixtures/' + c['fixture'] + '/fixture_manifest.json']
    fm = json.loads(fm_bytes)
    require((c['M'], c['N']) == (fm['M'], fm['N']) == (r['M'], r['N']), 'fixture dimensions')
    require(c['scenario'] == 'HEALTHY_P0' and c['actual_gem5_exit_code'] == 0, 'native scope/exit')
    require(c['fixture_manifest_sha256'] == digest(fm_bytes), 'fixture binding')
    require(r['status'] == 'PASS' and r['golden_match'] and r['CHECK_golden_match'], 'native DATA/CHECK gold flags')
    require(len(r['values']) == fm['M'], 'DATA length')
    require(digest(struct.pack('<' + 'q' * len(r['values']), *r['values'])) == fm['files']['golden.i64le']['sha256'], 'all DATA vs independent gold')
    command = json.loads(read('command.json'))
    require(command['status'] == 'PASS' and command['returncode'] == 0, 'command exit')
    stdout = read('stdout.log')
    lines = [s.split(' ', 1)[1] for s in stdout.decode().splitlines() if s.startswith('PIEC_GEMV_RESULT ')]
    require(len(lines) == 1 and json.loads(lines[0]) == r and digest(stdout) == c['output_sha256'], 'stdout binding')
    roi_bytes = read('roi_stats.json')
    require(digest(roi_bytes) == c['ROI_stats_sha256'], 'ROI hash')
    roi = json.loads(roi_bytes)
    stats = roi['stats']
    require(roi['selected_section'] == c['ROI_stats_section'] == 0 and stats['simFreq'] == 10**12, 'ROI timebase')
    require(stats['simTicks'] == c['ROI_sim_ticks'], 'ROI ticks')
    for counter, key in [('piecSignedMultiplies', 'multiply_commands'), ('piecSignedAdds', 'add_commands'),
                         ('piecLCCommands', 'LC_MOV'), ('piecGBCommands', 'GB_MOV')]:
        require(stats[previous.PREFIX + counter] == r[key], 'native/guest counter ' + counter)
    require(c['mode'] == 'P0_FULL' and stats[previous.PREFIX + 'piecCheckpointOffers'] == r['PASS'] == r['checkpoints'], 'healthy checkpoint capture')
    require(r['alarms'] == r['CORRECTED'] == r['DUE'] == r['unmaterializable'] == r['synthetic_symbol_controls'] == 0, 'healthy scope')
    require(stats[previous.PREFIX + 'piecCheckpointMaxRing'] <= 16, 'Q16')
    life = json.loads(read('lifecycle_validation.json'))
    for key in ('piecDrainLedgerBalance', 'piecDrainOutstandingDataEvents', 'piecDrainInternalReadPending', 'piecDrainReadEntries', 'piecDrainWriteEntries'):
        require(life[key] == stats[previous.PREFIX + key] == 0, 'final DRAIN ' + key)
    require(life['piecDrainChecks'] == life['piecDrainCommands'] == 1, 'DRAIN count')
    require(c['native_binary_sha256'] == '6c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf', 'native ELF')
    require(c['guest_sha256'] == '1007c6332db729aee6297aeab7829150faa0955cab44fa0a8dec62eb66050e8e', 'original guest ELF')
    require((c['fixture'], c['L'], c['mode']) == (entry['fixture'], entry['L'], entry['mode']), 'catalog identity')
    return dict(export='NEW_GEM5_COMPLETED', fixture=c['fixture'], M=c['M'], N=c['N'],
                L=c['L'], mode=c['mode'], ROI_sim_ticks=c['ROI_sim_ticks'],
                ROI_sim_seconds=c['ROI_sim_ticks'] / 10**12, checkpoints=r['checkpoints'],
                captured_PASS=r['PASS'], multiply_commands=r['multiply_commands'], add_commands=r['add_commands'],
                LC_MOV=r['LC_MOV'], GB_MOV=r['GB_MOV'], checkpoint_batches=r['checkpoint_batches'],
                actual_max_capture_ring=stats[previous.PREFIX + 'piecCheckpointMaxRing'],
                result_sha256=digest(raw), ROI_stats_sha256=c['ROI_stats_sha256'],
                guest_sha256=c['guest_sha256'], native_binary_sha256=c['native_binary_sha256'], status='PASS')


def csv_bytes(rows):
    f = io.StringIO(newline='')
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def verify(root):
    index = load(root / 'PUBLICATION_INDEX.json')
    require(index['collector_sha256'] == sha(__file__), 'collector hash')
    for item in index['pinned_files']:
        require(sha(REPO / item['path']) == item['sha256'], 'pinned file ' + item['path'])
    prior_receipt, old_rows = previous.verify(PRIOR)
    require(prior_receipt['status'] == 'PASS' and len(old_rows) == 15, 'previous closed native cases')
    gem, gem_size = restore(root / 'NEW_GEM5_COMPLETED')
    pim, pim_size = restore(root / 'PIM_RETRY_DONE')
    sources = load(root / 'source_resolutions.json')
    for bindings in sources.values():
        for r in bindings:
            require(sha(REPO / r['resolved_path']) == r['expected_sha256'], 'executed source binding')
    require({x['original_path']: x['expected_sha256'] for x in sources['original_gem5']} == json.loads(gem['source_hashes.json']), 'complete original source inventory')
    require({x['original_path']: x['expected_sha256'] for x in sources['live_continuation']} == load(previous.RESUME / 'source_hashes.json'), 'complete live source inventory')
    stage = json.loads(gem['native_full/artifacts/receipt.json'])
    require(stage['status'] == 'PASS' and stage['actual_full_GEMV_completed'] and stage['returncode'] == 0, 'native stage completion')
    require(not stage['full_A_to_F_contract_completed'], 'research contract remains open')
    catalog = load(root / 'new_case_catalog.json')
    new_rows = [check_native(gem, c) for c in catalog]
    require(len(new_rows) == 7, 'new native records')
    rows = [dict(export=r.pop('export'), fixture='fullrange', M=4096, N=4096, **r) for r in old_rows] + new_rows
    rows.sort(key=lambda r: (r['fixture'], r['L'], r['mode']))
    require(len({(r['fixture'], r['L'], r['mode']) for r in rows}) == len(rows) == 22, 'unique native cases')
    require(sum(r['fixture'] == 'fullrange' for r in rows) == 16, 'primary count')
    require((root / 'completed_gem5_cases.csv').read_bytes() == csv_bytes(rows), 'derived native CSV')
    receipt, audit, parity = [json.loads(pim[n]) for n in ('run_receipt.json', 'independent_audit.json', 'legacy_parity.json')]
    controller = load(root / 'PIM_CONTROLLER_DONE.json')
    require(controller['status'] == receipt['status'] == 'DONE' and audit['status'] == parity['status'] == 'PASS', 'PIM completion/audit/parity')
    for key, name in [('independent_audit_sha256', 'independent_audit.json'), ('summary_sha256', 'summary.csv')]:
        require(controller[key] == digest(pim[name]), 'controller hash ' + name)
    for key, name in [('summary_sha256', 'summary.csv'), ('run_receipt_sha256', 'run_receipt.json'),
                      ('chunks_manifest_sha256', 'chunks.json'), ('dataset_gate_sha256', 'dataset_gate.json')]:
        require(audit[key] == digest(pim[name]), 'audit hash ' + name)
    require(receipt['summary_sha256'] == digest(pim['summary.csv']), 'summary receipt hash')
    require(audit['auditor_sha256'] == sha(EXP / '2026-11-08_pim_secded_retry/independent_audit.py'), 'auditor source hash')
    require(audit['source_sha256'] == receipt['sources'], 'audit/executed source hashes')
    for path, expected in receipt['sources'].items():
        require(sha(REPO / path) == expected, 'PIM executed source ' + path)
    chunks = json.loads(pim['chunks.json'])
    require(len(chunks) == audit['chunks'] == 6000 and sum(x['draws'] for x in chunks) == audit['unique_first_draws'] == 48000, 'frozen draw/chunk counts')
    require(len({x['file'] for x in chunks}) == len(chunks), 'unique chunk files')
    summary = list(csv.DictReader(io.StringIO(pim['summary.csv'].decode())))
    expected = set(itertools.product(('13', '29', '61'), ('64', '128', '256', '512', '1024', '2048', '4096'),
                   ('none', 'product_zero', 'product_negate', 'ACC_bit0_stuck0', 'ACC_bit0_stuck1', 'ACC_sign_stuck1'),
                   ('SECDED_NO_RETRY', 'SECDED_RETRY_ONCE'), ('1e-12', '1e-11', '1e-10', '1e-9')))
    actual = [(r['g'], r['L'], r['hard_mode'], r['policy'], r['p_eff']) for r in summary]
    require(len(summary) == receipt['summary_rows'] == audit['summary_rows'] == 1008 and set(actual) == expected and len(set(actual)) == len(actual), 'summary Cartesian coverage')
    gate = json.loads(pim['dataset_gate.json'])
    require(gate['status'] == 'PASS' and len(gate['checked_files']) == 46 and gate['independently_recomputed_outputs'] == 24576000, 'actual dataset/gold gate')
    require(gate['input_split_sha256'] == digest(pim['input_split.json']), 'input split hash')
    require(parity['compared_cells'] == audit['legacy_cells'] == 72 and audit['unique_outcomes'] == 2016000, 'paired replay/legacy counts')
    return dict(status='PASS', verified_at=previous.now(), newly_published_native_cases=7,
                total_verified_native_cases=22, primary_4096_square_cases=16, auxiliary_native_cases=6,
                pim_summary_rows=1008, pim_chunks=6000, frozen_first_draws=48000, paired_outcomes=2016000,
                prior_publication_reverified=True, newly_exported_bytes=gem_size + pim_size,
                all_frozen_executed_sources_match=True, new_simulations=0,
                remote_raw_chunks_rehashed_for_this_export=False,
                audit_scope='Closed remote full postrun audit is preserved and hash-bound; this export verifies selected bytes, source hashes, completion/coverage and derived native CSV. It does not rerun decoding, resample faults or rehash omitted raw chunks.')


def export(root):
    root.mkdir(parents=True, exist_ok=False)
    _, old_rows = previous.verify(PRIOR)
    prior_keys = {('fullrange', r['L'], r['mode']) for r in old_rows}
    records = [c for c in load(previous.OLD / 'native_full/artifacts/gemv_cases.json') if (c['fixture'], c['L'], c['mode']) not in prior_keys]
    e = Export(previous.OLD, root / 'NEW_GEM5_COMPLETED')
    e.select(previous.OLD / n for n in ('manifest.json', 'source_hashes.json', 'environment.json',
             'native_full/artifacts/receipt.json', 'native_full/artifacts/gemv_cases.json'))
    e.select((previous.OLD / 'fixtures').glob('*/fixture_manifest.json'))
    catalog = []
    for c in records:
        folder = Path(c['path'])
        e.select(p for p in folder.iterdir() if p.is_file() and p.name in NAMES)
        catalog.append(dict(folder=str(folder.relative_to(previous.OLD)), fixture=c['fixture'], L=c['L'], mode=c['mode']))
    items = [e.finish('NATIVE_STAGE_PASS_OUTER_MANIFEST_STALE', 'Seven newly completed cases; earlier fifteen verified by reference. Raw logs/arrays/builds remain on server. Native PASS does not close the full A-to-F research contract.')]
    e = Export(PIM, root / 'PIM_RETRY_DONE')
    e.select(PIM / n for n in ('summary.csv', 'run_receipt.json', 'independent_audit.json', 'legacy_parity.json', 'chunks.json', 'dataset_gate.json', 'input_split.json'))
    items.append(e.finish('DONE_INDEPENDENT_AUDIT_PASS', 'Closed 6000-chunk audit and 1008-row summary. Raw chunks, cache and kernel remain remote; no new Monte Carlo sampling.'))
    controller = Path(str(PIM) + '.controller.json')
    before = controller.read_bytes()
    (root / 'PIM_CONTROLLER_DONE.json').write_bytes(before)
    require(controller.read_bytes() == before, 'closed controller stable')
    sources = dict(original_gem5=previous.source_binding(load(previous.OLD / 'source_hashes.json')),
                   live_continuation=previous.source_binding(load(previous.RESUME / 'source_hashes.json')))
    save(root / 'source_resolutions.json', sources)
    save(root / 'new_case_catalog.json', catalog)
    save(root / 'LIVE_STATE.json', previous.observe())
    gem, _ = restore(root / 'NEW_GEM5_COMPLETED')
    rows = [dict(export=r.pop('export'), fixture='fullrange', M=4096, N=4096, **r) for r in old_rows]
    rows += [check_native(gem, c) for c in catalog]
    rows.sort(key=lambda r: (r['fixture'], r['L'], r['mode']))
    (root / 'completed_gem5_cases.csv').write_bytes(csv_bytes(rows))
    pins = [PRIOR / 'PUBLICATION_INDEX.json', PRIOR / 'PUBLICATION_VERIFICATION.json', Path(previous.__file__),
            EXP / 'publication/export_evidence.py', EXP / '2026-11-08_pim_secded_retry/independent_audit.py']
    pins += [root / n for n in ('source_resolutions.json', 'new_case_catalog.json', 'PIM_CONTROLLER_DONE.json', 'LIVE_STATE.json', 'completed_gem5_cases.csv')]
    save(root / 'PUBLICATION_INDEX.json', dict(created_at=previous.now(), base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
         collector_sha256=sha(__file__), exports=items, prior_publication=str(PRIOR.relative_to(REPO)),
         pinned_files=[dict(path=str(p.relative_to(REPO)), sha256=sha(p)) for p in pins],
         simulations_started=0, live_sources_modified=False, raw_chunks_copied=False))
    result = verify(root)
    save(root / 'PUBLICATION_VERIFICATION.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('export', 'verify'))
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    print(json.dumps((export if args.mode == 'export' else verify)(args.directory.resolve()), indent=2))
