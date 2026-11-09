"""Stream and independently audit saved PIM retry ledgers (stdlib only).

This is a reporting/provenance audit, not an independent numerical replay of
the kernel.  In particular, saved retry strata contain aggregate outcomes,
not sampled sites or output vectors.  See the receipt's limitations.
"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from functools import lru_cache
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
GS = (13, 29, 61)
LS = (64, 128, 256, 512, 1024, 2048, 4096)
PS = ('1e-12', '1e-11', '1e-10', '1e-9')
MODES = ('none', 'product_zero', 'product_negate', 'ACC_bit0_stuck0',
         'ACC_bit0_stuck1', 'ACC_sign_stuck1')
POLICIES = ('SECDED_NO_RETRY', 'SECDED_RETRY_ONCE')
BINARY = ('first_due', 'final_due', 'accepted_exact', 'wrong_accepted',
          'accepted_l2_le_1pct', 'accepted_l2_le_2pct', 'accepted_l2_le_3pct')
COST = ('first_due_group_segments', 'first_corrected_group_segments',
        'retry_group_segments', 'retry_waves', 'retry_group_acc_resets',
        'retry_group_rechecks', 'retry_group_capture_bits',
        'retry_group_mac_updates', 'retry_wave_mac_updates',
        'retry_group_mac_updates_squared', 'retry_wave_mac_updates_squared',
        'retry_due_group_segments', 'retry_successful_group_segments',
        'retry_corrected_group_segments')
RETRY_COUNTS = COST[-3:]
FROZEN_SHA = '691b7509ff990cc8720746ca16c67ea6bc9f3536846791cf8371a7edb854c0da'
CODE_PATH = REPO/'30_experiments/2026-11-05_pim_h0_h1_peff_request/frozen_codes.json'
PREVIOUS = REPO/'30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE'
TOLERANCE = dict(rel_tol=2e-10, abs_tol=2e-12)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    with Path(path).open() as stream:
        return json.load(stream)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(4*1024**2), b''):
            digest.update(block)
    return digest.hexdigest()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def finite(value, label):
    require(isinstance(value, (int, float)) and math.isfinite(value),
            'non-finite/non-numeric '+label)
    return float(value)


def integer(value, label, minimum=0):
    require(type(value) is int and value >= minimum, 'invalid integer '+label)
    return value


def close(actual, expected, label, differences):
    actual, expected = finite(actual, label), finite(expected, label)
    difference = abs(actual-expected)
    differences['maximum_absolute'] = max(differences['maximum_absolute'], difference)
    differences['maximum_scaled'] = max(differences['maximum_scaled'],
                                         difference/max(1.0, abs(expected)))
    require(math.isclose(actual, expected, **TOLERANCE),
            '{} mismatch: saved {!r}, recomputed {!r}'.format(label, actual, expected))


@lru_cache(maxsize=None)
def binomial(exposure, p):
    """Independent high precision recurrence, stopped by an absolute tail budget."""
    require(exposure > 0, 'binomial exposure must be positive')
    with localcontext() as context:
        context.prec = 75
        q = Decimal(p)
        weights = [(1-q)**exposure]
        mass = weights[0]
        count = 0
        while Decimal(1)-mass > Decimal('1e-12'):
            count += 1
            require(count <= exposure, 'invalid binomial support')
            weights.append(weights[-1]*Decimal(exposure-count+1)/Decimal(count)*q/(1-q))
            mass += weights[-1]
        tail = max(Decimal(0), Decimal(1)-mass)
        require(tail <= Decimal('1e-12'), 'binomial tail budget violated')
        return tuple(float(weight) for weight in weights), float(tail)


def command_path(manifest, option, override=None):
    if override is not None:
        return Path(override).resolve()
    command = manifest.get('command', [])
    require(option in command and command.index(option)+1 < len(command),
            'manifest lacks '+option+'; provide an explicit path override')
    return Path(command[command.index(option)+1]).resolve()


def check_binary(values, first_due, label, differences):
    for metric in BINARY:
        require(metric in values, 'missing '+label+'/'+metric)
        require(values[metric] in (False, True, 0, 1), 'not a binary first outcome '+label+'/'+metric)
    require(bool(values['first_due']) == first_due, 'first DUE mismatch '+label)
    require(values['final_due'] == first_due, 'no-retry final DUE mismatch '+label)
    require(sum(values[metric] for metric in ('final_due', 'accepted_exact', 'wrong_accepted')) == 1,
            'no-retry outcomes do not partition '+label)
    require(values['accepted_exact'] <= values['accepted_l2_le_1pct']
            <= values['accepted_l2_le_2pct'] <= values['accepted_l2_le_3pct']
            <= 1-values['final_due'], 'invalid numerical quality order '+label)
    close(values.get('retry_omitted_tail', 0), 0, label+'/no-retry tail', differences)


def reconstruct(row, codes, config, differences):
    """Reconstruct weights and all costs; trust only documented outcome aggregates."""
    g, L, F, mode = row['g'], row['L'], row['F'], row['mode']
    require(g in GS and L in LS and mode in MODES and type(F) is int and 0 <= F <= 7,
            'invalid row configuration')
    groups = (4096+g-1)//g
    fields = g+sum(codes[str(g)]['base128_limb_counts'])
    P = 64//(g+3)
    failed = row['first_failed']
    require(isinstance(failed, list), 'first_failed must be a list')
    locations = []
    for item in failed:
        require(isinstance(item, list) and len(item) == 4, 'bad failed checkpoint')
        group, segment, state, delta = item
        require(type(group) is int and 0 <= group < groups
                and type(segment) is int and 0 <= segment < 4096//L
                and type(state) is int and state in (2, 3), 'invalid failed checkpoint location/state')
        locations.append((group, segment))
        require(isinstance(delta, list), 'failed delta is not a list')
        rows = []
        for entry in delta:
            require(isinstance(entry, list) and len(entry) == 2, 'invalid failed delta item')
            r, value = entry
            require(type(r) is int and 0 <= r < min(g, 4096-group*g)
                    and type(value) is int and value != 0, 'invalid failed delta value')
            rows.append(r)
        require(rows == sorted(set(rows)), 'duplicate/unsorted failed delta rows')
    require(locations == sorted(set(locations)), 'duplicate/unsorted failed checkpoints')
    require(len(failed) <= F, 'more failed checkpoints than first soft-fault sites')
    waves = sorted({(group//P, segment) for group, segment in locations})
    require(row['first_failed_wave_segments'] == [list(item) for item in waves],
            'wave deduplication mismatch')
    corrected = integer(row['first_corrected'], 'first_corrected')
    require(corrected+len(failed) <= groups*(4096//L), 'too many first checkpoint statuses')
    per_checkpoint = fields*(L//8)*32
    exposed = len(failed)*per_checkpoint
    require(row['retry_exposed_sites'] == exposed, 'retry union exposure mismatch')
    wave_groups = sum(min(P, groups-wave*P) for wave, _ in waves)
    updates = fields*(L//8)
    deterministic = dict(first_due_group_segments=len(failed),
                         first_corrected_group_segments=corrected,
                         retry_group_segments=len(failed), retry_waves=len(waves),
                         retry_group_acc_resets=len(failed), retry_group_rechecks=len(failed),
                         retry_group_capture_bits=len(failed)*fields*32,
                         retry_group_mac_updates=len(failed)*updates,
                         retry_wave_mac_updates=wave_groups*updates,
                         retry_group_mac_updates_squared=(len(failed)*updates)**2,
                         retry_wave_mac_updates_squared=(wave_groups*updates)**2)
    original = row['estimates'][POLICIES[0]]
    require(set(row['estimates']) == set(POLICIES), 'unexpected policy coverage')
    require(set(original) == set(PS) and set(row['estimates'][POLICIES[1]]) == set(PS),
            'unexpected p coverage')
    reference = original[PS[0]]
    check_binary(reference, bool(failed), 'no-retry', differences)
    require(F != 0 or (not failed and reference['accepted_exact']), 'first F0 clean gate failed')
    original_cost = dict(first_due_group_segments=len(failed), first_corrected_group_segments=corrected)
    for p in PS:
        require(original[p] == reference, 'no-retry result depends on p')
        for metric in COST:
            close(original[p].get(metric, 0), original_cost.get(metric, 0),
                  'original/'+metric, differences)
    strata = row['retry_strata']
    expected = {POLICIES[0]: {}, POLICIES[1]: {}}
    if not failed:
        require(strata == [], 'retry strata exist without a failed checkpoint')
        for p in PS:
            expected[POLICIES[0]][p] = dict(reference)
            expected[POLICIES[1]][p] = dict(reference)
    else:
        maximum = max(len(binomial(exposed, p)[0])-1 for p in PS)
        require(len(strata) == maximum+1, 'retry F coverage mismatch')
        for retry_F, stratum in enumerate(strata):
            n = 1 if retry_F == 0 else config['retry_nonzero_draws_per_first_trial_per_F']
            require(stratum['F'] == retry_F and stratum['n'] == n, 'retry stratum/n mismatch')
            counts = stratum['sums']
            require(set(counts) <= set(BINARY[1:]+RETRY_COUNTS), 'unexpected retry aggregate metric')
            for metric in BINARY[1:]+RETRY_COUNTS:
                value = counts.get(metric, 0)
                # Counter's first dict update preserves bool values for n=1.
                # These are 0/1 counts; later updates produce ordinary ints.
                if type(value) is bool and n == 1 and metric in BINARY[1:]:
                    value = int(value)
                integer(value, 'retry sum '+metric)
            require(sum(counts.get(metric, 0) for metric in
                        ('final_due', 'accepted_exact', 'wrong_accepted')) == n,
                    'retry outcomes do not partition')
            require(counts.get('accepted_exact', 0) <= counts.get('accepted_l2_le_1pct', 0)
                    <= counts.get('accepted_l2_le_2pct', 0) <= counts.get('accepted_l2_le_3pct', 0)
                    <= n-counts.get('final_due', 0), 'retry quality order violated')
            due = counts.get('retry_due_group_segments', 0)
            success = counts.get('retry_successful_group_segments', 0)
            require(due+success == n*len(failed), 'retry checkpoint status total mismatch')
            require(counts.get('final_due', 0) <= due <= len(failed)*counts.get('final_due', 0),
                    'whole GEMV/checkpoint DUE relation mismatch')
            require(counts.get('retry_corrected_group_segments', 0) <= success,
                    'more corrected retry checkpoints than successful checkpoints')
            if retry_F == 0:
                require(due == 0 and counts.get('final_due', 0) == 0,
                        'hard-only retry DUE violates the single-role gate')
                if mode == 'none':
                    require(counts.get('retry_corrected_group_segments', 0) == 0,
                            'fault-free H0 retry reported corrections')
        for p in PS:
            weights, tail = binomial(exposed, p)
            result = dict(deterministic, first_due=True, retry_omitted_tail=tail)
            for metric in BINARY[1:]+RETRY_COUNTS:
                result[metric] = math.fsum(weight*stratum['sums'].get(metric, 0)/stratum['n']
                                          for weight, stratum in zip(weights, strata))
            expected[POLICIES[0]][p] = dict(reference)
            expected[POLICIES[1]][p] = result
            close(sum(result[m] for m in ('final_due', 'accepted_exact', 'wrong_accepted'))+tail,
                  1, 'conditional probability partition', differences)
    for policy in POLICIES:
        for p in PS:
            saved, recomputed = row['estimates'][policy][p], expected[policy][p]
            require(set(saved) <= set(BINARY+COST+('retry_omitted_tail',)), 'unexpected saved metric')
            for metric in BINARY+COST+('retry_omitted_tail',):
                close(saved.get(metric, 0), recomputed.get(metric, 0), policy+'/'+p+'/'+metric, differences)
    return expected


def audit(output, expected_per_F, draws_override=None, data_override=None, skip_legacy=False):
    started = timestamp()
    require(expected_per_F > 0, 'expected-per-F must be positive')
    require(not skip_legacy or expected_per_F != 2000, '--skip-legacy is only allowed for a pilot')
    manifest_path = output/'run_receipt.json'
    manifest = load(manifest_path)
    require(manifest['status'] == 'DONE', 'run receipt is not DONE')
    config = load(HERE/'config.json')
    require(manifest['config'] == config, 'run/config mismatch')
    require(config['matrix'] == [4096, 4096] and tuple(config['group_sizes']) == GS
            and tuple(config['checkpoints']) == LS and tuple(config['p_eff']) == PS
            and config['omitted_tail_budget_per_stage'] == '1e-12'
            and config['retries_per_failed_group_segment'] == 1, 'unsupported scientific contract')
    require(type(manifest['workers']) is int and 1 <= manifest['workers'] <= 63
            and len(manifest['affinity']) >= manifest['workers']
            and manifest['reserved_cpu'] not in manifest['affinity'], 'CPU reservation/cap mismatch')
    codes = load(CODE_PATH)['codes']
    published_sources = load(PREVIOUS/'source_hashes.json')
    require(sha(CODE_PATH) == published_sources[str(CODE_PATH.relative_to(REPO))],
            'published coefficient hash mismatch')
    monitored = {manifest_path:sha(manifest_path), CODE_PATH:sha(CODE_PATH)}
    for relative, digest in manifest['sources'].items():
        path = (REPO/relative).resolve()
        require(REPO in path.parents and sha(path) == digest, 'source hash mismatch '+relative)
        monitored[path] = digest
    binary = output/'kernel'
    require(sha(binary) == manifest['binary_sha256'], 'binary hash mismatch')
    monitored[binary] = manifest['binary_sha256']
    draws_path = command_path(manifest, '--draws', draws_override)
    require(sha(draws_path) == FROZEN_SHA == manifest['draws_sha256'], 'frozen draw hash mismatch')
    monitored[draws_path] = FROZEN_SHA
    draws = {}
    with gzip.open(str(draws_path), 'rt') as stream:
        for line in stream:
            draw = json.loads(line)
            key = draw['draw_key']
            require(key not in draws, 'duplicate frozen draw key')
            draws[key] = (draw['g'], draw['F'], draw['module'], draw['array_row'], draw['hard_lane'])
    require(len(draws) == 48000 and Counter((d[0], d[1]) for d in draws.values()) ==
            Counter({(g, F):2000 for g in GS for F in range(8)}), 'original frozen draw coverage mismatch')
    data = command_path(manifest, '--data', data_override)
    gate_path = output/'dataset_gate.json'
    gate = load(gate_path)
    require(gate['status'] == 'PASS', 'dataset gate did not pass')
    monitored[gate_path] = sha(gate_path)
    data_bytes = 0
    for item in gate['checked_files']:
        path = (data/item['file']).resolve()
        require(data in path.parents and sha(path) == item['sha256'], 'operand end hash mismatch '+item['file'])
        data_bytes += path.stat().st_size
    chunk_path = output/'chunks.json'
    receipts = load(chunk_path)
    monitored[chunk_path] = sha(chunk_path)
    require(len(receipts) == len({r['file'] for r in receipts}), 'duplicate chunk manifests')
    require({p.name for p in (output/'chunks').glob('*.jsonl.gz')} == {r['file'] for r in receipts},
            'unlisted/missing compressed chunks')
    masks, coverage, totals = {}, Counter(), defaultdict(Counter)
    all_bits = (1 << (len(LS)*len(MODES)))-1
    differences = dict(maximum_absolute=0.0, maximum_scaled=0.0)
    rows_seen = retry_strata_seen = failed_seen = 0
    fixture_hashes = {}
    for receipt in sorted(receipts, key=lambda r:r['file']):
        name = receipt['file']
        require(Path(name).name == name, 'unsafe chunk filename')
        path = output/'chunks'/name
        require(sha(path) == receipt['sha256'], 'chunk hash mismatch '+name)
        sidecar = path.with_suffix('.receipt.json')
        require(load(sidecar) == receipt, 'chunk/sidecar receipt mismatch '+name)
        count, chunk_draws = 0, set()
        with gzip.open(str(path), 'rt') as stream:
            for line in stream:
                row = json.loads(line)
                key = row['draw_key']
                require(key in draws, 'unknown first draw key')
                require((row['g'], row['F'], row['module'], row['array_row'], row['hard_lane']) == draws[key],
                        'frozen input/lane binding mismatch')
                require(row['L'] in LS and row['mode'] in MODES, 'unexpected L/mode')
                bit = 1 << (LS.index(row['L'])*len(MODES)+MODES.index(row['mode']))
                require(not masks.get(key, 0) & bit, 'duplicate (g,L,mode,draw_key) outcome')
                masks[key] = masks.get(key, 0) | bit
                fixture_key = (row['g'], row['module'], row['array_row'])
                require(len(row['fixture_sha256']) == 64, 'invalid fixture digest')
                require(fixture_hashes.setdefault(fixture_key, row['fixture_sha256']) == row['fixture_sha256'],
                        'inconsistent fixture digest for the same input/g')
                values = reconstruct(row, codes, config, differences)
                configuration = (row['g'], row['L'], row['mode'], row['F'])
                coverage[configuration] += 1
                for policy in POLICIES:
                    for p in PS:
                        totals[configuration+(policy, p)].update(values[policy][p])
                rows_seen += 1
                retry_strata_seen += len(row['retry_strata'])
                failed_seen += len(row['first_failed'])
                count += 1
                chunk_draws.add(key)
        require(count == receipt['draws']*42 and len(chunk_draws) == receipt['draws'],
                'chunk draw/row coverage mismatch '+name)
        require(sha(path) == receipt['sha256'], 'chunk changed during audit '+name)
    expected_draws = len(GS)*8*expected_per_F
    require(rows_seen == expected_draws*42 and len(masks) == expected_draws
            and all(mask == all_bits for mask in masks.values()), 'full unique outcome coverage mismatch')
    require(expected_per_F != 2000 or set(masks) == set(draws), 'full first draw set mismatch')
    require(coverage == Counter({(g, L, mode, F):expected_per_F for g in GS
                                 for L in LS for mode in MODES for F in range(8)}),
            'per-stratum outcome coverage mismatch')
    summary_path = output/'summary.csv'
    require(sha(summary_path) == manifest['summary_sha256'], 'summary end hash mismatch')
    monitored[summary_path] = manifest['summary_sha256']
    with summary_path.open(newline='') as stream:
        saved_summary = list(csv.DictReader(stream))
    require(len(saved_summary) == manifest['summary_rows'] == 1008, 'summary row count mismatch')
    summary_keys = set()
    recomputed_summary = {}
    for saved in saved_summary:
        g, L, mode, policy, p = (int(saved['g']), int(saved['L']), saved['hard_mode'], saved['policy'], saved['p_eff'])
        require(g in GS and L in LS and mode in MODES and policy in POLICIES and p in PS,
                'unexpected summary configuration')
        key = (g, L, mode, policy, p)
        require(key not in summary_keys, 'duplicate summary configuration')
        summary_keys.add(key)
        fields = g+sum(codes[str(g)]['base128_limb_counts'])
        groups = (4096+g-1)//g
        weights, first_tail = binomial(groups*fields*512*32, p)
        require(len(weights) <= 8, 'first omitted F outside frozen support')
        aggregate = Counter()
        for F, weight in enumerate(weights):
            for metric, value in totals[(g, L, mode, F, policy, p)].items():
                aggregate[metric] += weight*value/expected_per_F
        retry_tail = aggregate['retry_omitted_tail']
        normal = groups*fields*512
        calculated = dict(first_draws_per_F=expected_per_F, first_tail=first_tail,
                          weighted_retry_tail=retry_tail, nominal_mac_updates=normal,
                          nominal_checks=groups*(4096//L))
        calculated.update({metric:aggregate[metric] for metric in BINARY})
        if aggregate['first_due']:
            calculated['final_due_given_first_due'] = aggregate['final_due']/aggregate['first_due']
        else:
            require(saved['final_due_given_first_due'] == '', 'undefined conditional DUE must be empty')
        for metric in ('final_due', 'wrong_accepted', 'accepted_exact'):
            calculated[metric+'_tail_only_upper'] = min(1.0, aggregate[metric]+first_tail+retry_tail)
        calculated.update({'mean_'+metric:aggregate[metric] for metric in COST if not metric.endswith('_squared')})
        for scope in ('group', 'wave'):
            metric = 'retry_'+scope+'_mac_updates'
            calculated[metric+'_fraction_of_nominal'] = aggregate[metric]/normal
            calculated[metric+'_stddev'] = math.sqrt(max(0.0, aggregate[metric+'_squared']-aggregate[metric]**2))
        require(set(saved) == set(calculated)|{'g', 'L', 'hard_mode', 'policy', 'p_eff'}
                | ({'final_due_given_first_due'} if not aggregate['first_due'] else set()),
                'unexpected/missing summary columns')
        for metric, value in calculated.items():
            close(float(saved[metric]), value, 'summary/'+str(key)+'/'+metric, differences)
        close(aggregate['final_due']+aggregate['accepted_exact']+aggregate['wrong_accepted']
              + first_tail+retry_tail, 1, 'nested probability partition', differences)
        recomputed_summary[key] = calculated
    legacy_cells = 0
    if not skip_legacy:
        require(expected_per_F == 2000, 'legacy comparison requires the full n2000 campaign')
        legacy_path = PREVIOUS/'confirmation/report/summary.csv'
        with legacy_path.open(newline='') as stream:
            for row in csv.DictReader(stream):
                if row['policy'] != 'M2':
                    continue
                key = (int(row['g']), int(row['L']), row['hard_mode'], POLICIES[0], row['p_eff'])
                require(key in recomputed_summary, 'missing legacy finalist')
                for new, old in (('first_due', 'due_covered_estimate'),
                                 ('accepted_exact', 'exact_accepted_covered_estimate'),
                                 ('wrong_accepted', 'wrong_accepted_covered_estimate')):
                    close(recomputed_summary[key][new], float(row[old]), 'legacy/'+new, differences)
                legacy_cells += 1
        require(legacy_cells == 72, 'legacy finalist cell count mismatch')
    for path, digest in monitored.items():
        require(sha(path) == digest, 'monitored input changed during audit '+str(path))
    result = dict(status='PASS', experiment_namespace='EXP-20261108-02_pim_secded_retry',
                  started_utc=started, finished_utc=timestamp(), expected_draws_per_g_F=expected_per_F,
                  unique_first_draws=len(masks), unique_outcomes=rows_seen, chunks=len(receipts),
                  summary_rows=len(saved_summary), legacy_cells=legacy_cells,
                  saved_retry_strata=retry_strata_seen, first_failed_group_segments=failed_seen,
                  fixture_bindings_checked=len(fixture_hashes), operand_files_rehashed=len(gate['checked_files']),
                  operand_bytes_rehashed=data_bytes, frozen_draws_sha256=FROZEN_SHA,
                  source_files_rehashed=len(manifest['sources']), binary_sha256=manifest['binary_sha256'],
                  run_receipt_sha256=sha(manifest_path), source_sha256=manifest['sources'],
                  frozen_codes_sha256=sha(CODE_PATH), dataset_gate_sha256=sha(gate_path),
                  legacy_summary_sha256=(sha(PREVIOUS/'confirmation/report/summary.csv')
                                         if not skip_legacy else None),
                  chunks_manifest_sha256=sha(chunk_path), summary_sha256=sha(summary_path),
                  auditor_sha256=sha(Path(__file__)), tolerances=TOLERANCE,
                  numerical_comparison=differences,
                  independent_checks=['streamed compressed chunk and sidecar hashes',
                                      'unique complete first-draw x L x mode Cartesian coverage',
                                      'original input/lane binding and consistent fixture hashes',
                                      'failed checkpoint coordinates, DATA tails and wave deduplication',
                                      'full padded DATA and CHECK limb work/capture/exposure accounting',
                                      'retry stratum integer partitions and hard-only no-DUE gate',
                                      'independent Decimal binomial recurrence at both stages',
                                      'reconstructed saved estimates and all summary probabilities/cost moments',
                                      'nested probability mass and original no-retry finalist parity',
                                      'source, binary, frozen draws and operand end hashes'],
                  limitations=['Reporting audit uses saved numerical outcome aggregates; it does not independently execute the decoder or GEMV.',
                               'Raw retry sites and retry output vectors are not saved; this audit cannot independently replay retry seeds from aggregate strata.',
                               'The complete initial root delta is not saved; no-retry exactness and numerical-quality flags are checked for consistency and legacy parity, not reconstructed from output vectors.',
                               'Separate actual-input literal arithmetic/decoder and per-draw historical parity gates provide numerical validation.',
                               'Probability estimates retain sampling error. Tail-only upper values are not confidence bounds, and internal retry repetitions are not independent GEMV samples.',
                               'No native timing, physical BER, hardware correctness or model-quality claim is established.'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='completed run directory')
    parser.add_argument('--expected-per-F', type=int, default=2000)
    parser.add_argument('--draws', type=Path, help='override original frozen draw path for a relocated run')
    parser.add_argument('--data', type=Path, help='override operand root path for a relocated run')
    parser.add_argument('--skip-legacy', action='store_true', help='balanced pilot only; forbidden for n2000')
    args = parser.parse_args()
    output = args.output.resolve()
    receipt_path = output/'independent_audit.json'
    try:
        result = audit(output, args.expected_per_F, args.draws, args.data, args.skip_legacy)
    except BaseException as error:
        result = dict(status='FAILED', experiment_namespace='EXP-20261108-02_pim_secded_retry',
                      finished_utc=timestamp(), auditor_sha256=sha(Path(__file__)), error=repr(error))
        temp = receipt_path.with_suffix('.json.tmp')
        temp.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
        temp.replace(receipt_path)
        raise
    temp = receipt_path.with_suffix('.json.tmp')
    temp.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n')
    temp.replace(receipt_path)
    print(json.dumps(dict(status=result['status'], unique_outcomes=result['unique_outcomes'],
                          summary_rows=result['summary_rows'], receipt=str(receipt_path))))


if __name__ == '__main__':
    main()
