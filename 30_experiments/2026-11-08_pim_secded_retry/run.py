"""Replay one failed SECDED checkpoint once, with pinned first-attempt draws."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from contextlib import contextmanager
import csv
from decimal import Decimal, localcontext
from functools import lru_cache
import gzip
import itertools
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-05_pim_h0_h1_peff_mc'
sys.path.insert(0, str(OLD))
import common as base
from qualification import dataset_gate

CONFIG = base.load(ROOT / 'config.json')
FROZEN_DRAWS_SHA = '691b7509ff990cc8720746ca16c67ea6bc9f3536846791cf8371a7edb854c0da'
PREVIOUS = ROOT.parent / 'publication/2026-11-06_pim_h0_h1_peff_DONE'
POLICIES = ('SECDED_NO_RETRY', 'SECDED_RETRY_ONCE')
if (tuple(CONFIG['group_sizes']) != base.GS or tuple(CONFIG['checkpoints']) != base.LS
        or tuple(CONFIG['p_eff']) != base.PS or CONFIG['matrix'] != [4096, 4096]
        or CONFIG['retries_per_failed_group_segment'] != 1
        or CONFIG['retry_nonzero_draws_per_first_trial_per_F'] < 1):
    raise RuntimeError('configuration must match the frozen 4K B8 model and one-retry contract')
BINARY_METRICS = ('first_due', 'final_due', 'accepted_exact', 'wrong_accepted',
                  'accepted_l2_le_1pct', 'accepted_l2_le_2pct', 'accepted_l2_le_3pct')
COST_METRICS = ('first_due_group_segments', 'first_corrected_group_segments', 'retry_group_segments', 'retry_waves', 'retry_group_acc_resets',
                'retry_group_rechecks', 'retry_group_capture_bits', 'retry_group_mac_updates',
                'retry_wave_mac_updates', 'retry_group_mac_updates_squared',
                'retry_wave_mac_updates_squared', 'retry_due_group_segments',
                'retry_successful_group_segments', 'retry_corrected_group_segments')


@lru_cache(maxsize=None)
def retry_weights(exposure, p):
    with localcontext() as ctx:
        ctx.prec = 60
        q = Decimal(p)
        values = [(Decimal(exposure) * (1 - q).ln()).exp()]
        covered = values[0]
        while 1 - covered > Decimal(CONFIG['omitted_tail_budget_per_stage']):
            count = len(values)
            values.append(values[-1] * (exposure - count + 1) * q / (count * (1 - q)))
            covered += values[-1]
        return tuple(map(float, values)), float(max(Decimal(0), 1 - covered))


@contextmanager
def kernel_session(binary, fixture):
    with subprocess.Popen([str(binary), 'session', str(fixture)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, universal_newlines=True) as proc:
        def query(*fields):
            proc.stdin.write(' '.join(map(str, fields)) + '\n')
            proc.stdin.flush()
            line = proc.stdout.readline()
            if not line:
                raise RuntimeError('PIM retry kernel stopped before returning a result')
            return json.loads(line)
        try:
            yield query
        finally:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError('PIM retry kernel exited with an error')


def retry_once(query, L, mode, lane, failed, root_delta, sites, sites_per_checkpoint, g,
               literal=False):
    local_sites = [[] for _ in failed]
    for site in sites:
        owner, offset = divmod(site, sites_per_checkpoint)
        local_sites[owner].append(offset)
    delta = dict(root_delta)
    statuses = []
    for (group, segment, _, old_delta), events in zip(failed, local_sites):
        result = query('retry', L, mode, lane, group, segment, int(literal), *events)
        state = result['state']
        statuses.append(state)
        if not events and (state >= 2 or result['delta']):
            raise RuntimeError('hard-only retry violated the single-role protection gate')
        if state < 2:
            for row, value in old_delta:
                key = group * g + row
                delta[key] = delta.get(key, 0) - value
            for row, value in result['delta']:
                key = group * g + row
                delta[key] = delta.get(key, 0) + value
    return statuses, delta


def classify(delta, due, Q):
    sse = sum(int(value)**2 for value in delta.values())
    accepted = not due
    return dict(final_due=bool(due), accepted_exact=accepted and not sse,
                wrong_accepted=accepted and bool(sse),
                **{'accepted_l2_le_{}pct'.format(c): accepted and 10000 * sse <= c * c * Q
                   for c in (1, 2, 3)})


def trial(query, draw, L, mode, Q):
    g, lane = draw['g'], draw['hard_lane']
    first = query('first', L, mode, lane, *draw['soft_sites'])
    failed = first['failed']
    delta = dict(first['delta'])
    first_due = bool(failed)
    if not draw['F'] and (first_due or delta):
        raise RuntimeError('initial hard-only control failed')
    original = classify(delta, first_due, Q)
    original.update(first_due=first_due, first_due_group_segments=len(failed),
                    first_corrected_group_segments=first['corrected'])
    fields = g + sum(base.code(g)[0]['base128_limb_counts'])
    groups = base.exposure(g)['groups']
    groups_per_wave = 64 // (g + 3)
    waves = {(group // groups_per_wave, segment) for group, segment, _, _ in failed}
    # A wider issue can re-execute adjacent groups. Their already committed results are kept.
    wave_groups = sum(min(groups_per_wave, groups - wave * groups_per_wave) for wave, _ in waves)
    updates = fields * (L // 8)
    sites_per_checkpoint = updates * 32
    exposed = len(failed) * sites_per_checkpoint
    counts = dict(first_due_group_segments=len(failed),
                  first_corrected_group_segments=first['corrected'],
                  retry_group_segments=len(failed), retry_waves=len(waves),
                  retry_group_acc_resets=len(failed), retry_group_rechecks=len(failed),
                  retry_group_capture_bits=len(failed) * fields * 32,
                  retry_group_mac_updates=len(failed) * updates,
                  retry_wave_mac_updates=wave_groups * updates,
                  retry_group_mac_updates_squared=(len(failed) * updates)**2,
                  retry_wave_mac_updates_squared=(wave_groups * updates)**2)
    estimates = {'SECDED_NO_RETRY': {}, 'SECDED_RETRY_ONCE': {}}
    retry_strata = []
    if failed:
        maximum = max(len(retry_weights(exposed, p)[0]) - 1 for p in base.PS)
        for F in range(maximum + 1):
            n = CONFIG['retry_nonzero_draws_per_first_trial_per_F'] if F else 1
            totals = Counter()
            for rep in range(n):
                key = '{}|{}|{}|{}|{}|{}'.format(CONFIG['retry_seed_namespace'],
                                                 draw['draw_key'], L, mode, F, rep)
                rng = random.Random(int(base.sha_bytes(key.encode())[:32], 16))
                sites = sorted(rng.sample(range(exposed), F))
                states, repaired = retry_once(query, L, mode, lane, failed, delta, sites,
                                              sites_per_checkpoint, g)
                still_due = sum(state >= 2 for state in states)
                totals.update(classify(repaired, still_due, Q))
                totals['retry_due_group_segments'] += still_due
                totals['retry_successful_group_segments'] += len(states) - still_due
                totals['retry_corrected_group_segments'] += states.count(1)
            retry_strata.append(dict(F=F, n=n, sums=dict(totals)))
    for p in base.PS:
        estimates[POLICIES[0]][p] = dict(original, retry_omitted_tail=0.0)
        if not failed:
            estimates[POLICIES[1]][p] = dict(original, retry_omitted_tail=0.0)
            continue
        weights, tail = retry_weights(exposed, p)
        result = dict(counts, first_due=True, retry_omitted_tail=tail)
        for metric in BINARY_METRICS[1:] + COST_METRICS[-3:]:
            result[metric] = sum(w * row['sums'].get(metric, 0) / row['n']
                                 for w, row in zip(weights, retry_strata))
        estimates[POLICIES[1]][p] = result
    return dict(g=g, L=L, F=draw['F'], mode=base.MODES[mode], draw_key=draw['draw_key'],
                first_corrected=first['corrected'], first_failed=failed,
                first_failed_wave_segments=sorted(waves), retry_exposed_sites=exposed,
                retry_strata=retry_strata, estimates=estimates)


def run_chunk(task):
    binary, data, output, index, draws = task
    output = Path(output)
    if shutil.disk_usage(output).free < CONFIG['minimum_free_disk_gib'] * 1024**3:
        raise RuntimeError('minimum free-disk guard reached')
    final = output / 'chunks' / '{:05d}.jsonl.gz'.format(index)
    tmp = final.with_suffix('.tmp')
    with tempfile.TemporaryDirectory(dir=str(output)) as directory, gzip.open(str(tmp), 'wt') as stream:
        fixture = Path(directory) / 'fixture.bin'
        for draw in draws:
            gold, binding = base.prepare_fixture(data, output/'R_cache', draw['module'],
                                                  draw['array_row'], draw['g'], fixture)
            Q = int(binding['gold_squared_norm'])
            with kernel_session(binary, fixture) as query:
                for L in base.LS:
                    for mode in range(len(base.MODES)):
                        row = trial(query, draw, L, mode, Q)
                        row.update(fixture_sha256=binding['fixture_sha256'], module=draw['module'],
                                   array_row=draw['array_row'], hard_lane=draw['hard_lane'])
                        stream.write(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n')
    os.replace(str(tmp), str(final))
    receipt = dict(file=final.name, sha256=base.sha_file(final), draws=len(draws))
    base.atomic(final.with_suffix('.receipt.json'), receipt)
    return receipt


def summarize(output, receipts, draws_per_F=2000):
    sums, samples = defaultdict(Counter), Counter()
    for receipt in receipts:
        path = output/'chunks'/receipt['file']
        if base.sha_file(path) != receipt['sha256']:
            raise RuntimeError('corrupted chunk '+str(path))
        with gzip.open(str(path), 'rt') as stream:
            for line in stream:
                row = json.loads(line)
                key = (row['g'], row['L'], row['mode'], row['F'])
                samples[key] += 1
                for policy, probabilities in row['estimates'].items():
                    for p, metrics in probabilities.items():
                        sums[key+(policy, p)].update(metrics)
    rows = []
    for g, L, mode, policy, p in itertools.product(base.GS, base.LS, base.MODES, POLICIES, base.PS):
        cfg = (g, L, mode)
        stratum = base.strata(g)[p]
        if any(samples[cfg+(F,)] != draws_per_F for F in range(8)):
            raise RuntimeError('incomplete or duplicated first-attempt stratum: '+str(cfg))
        totals = Counter()
        for F, weight in enumerate(map(float, stratum['weights'])):
            key = cfg+(F,)
            for metric, value in sums[key+(policy, p)].items():
                totals[metric] += weight * value / samples[key]
        first_tail = float(stratum['tail'])
        retry_tail = totals['retry_omitted_tail']
        normal = base.exposure(g)['native_channels'] * 512
        row = dict(g=g, L=L, hard_mode=mode, policy=policy, p_eff=p,
                   first_draws_per_F=draws_per_F, first_tail=first_tail, weighted_retry_tail=retry_tail,
                   nominal_mac_updates=normal, nominal_checks=base.exposure(g)['groups']*(4096//L))
        row.update({metric: totals[metric] for metric in BINARY_METRICS})
        row['final_due_given_first_due'] = totals['final_due']/totals['first_due'] if totals['first_due'] else ''
        for metric in ('final_due', 'wrong_accepted', 'accepted_exact'):
            row[metric+'_tail_only_upper'] = min(1.0, totals[metric]+first_tail+retry_tail)
        row.update({'mean_'+metric: totals[metric] for metric in COST_METRICS if not metric.endswith('_squared')})
        for scope in ('group', 'wave'):
            metric = 'retry_'+scope+'_mac_updates'
            row[metric+'_fraction_of_nominal'] = totals[metric] / normal
            row[metric+'_stddev'] = math.sqrt(max(0, totals[metric+'_squared']-totals[metric]**2))
        rows.append(row)
    with (output/'summary.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def audit_original_finalists(output):
    metrics = dict(first_due='due_covered_estimate',
                   accepted_exact='exact_accepted_covered_estimate',
                   wrong_accepted='wrong_accepted_covered_estimate')
    key_fields = ('g', 'L', 'hard_mode', 'p_eff')
    with (PREVIOUS/'confirmation/report/summary.csv').open(newline='') as stream:
        reference = {tuple(row[field] for field in key_fields): row
                     for row in csv.DictReader(stream) if row['policy'] == 'M2'}
    checked = 0
    maximum_delta = 0.0
    with (output/'summary.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[field] for field in key_fields)
            if row['policy'] != POLICIES[0] or key not in reference:
                continue
            for current, original in metrics.items():
                difference = abs(float(row[current]) - float(reference[key][original]))
                maximum_delta = max(maximum_delta, difference)
                if difference > 1e-11:
                    raise RuntimeError('legacy finalist probability mismatch: '+str((key, current, difference)))
            checked += 1
    if checked != 72:
        raise RuntimeError('missing legacy finalist comparison cells')
    base.atomic(output/'legacy_parity.json', dict(status='PASS', compared_cells=checked,
                                                 metrics=metrics, max_abs_difference=maximum_delta))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws', required=True, type=Path, help='original confirmation/frozen_draws.jsonl.gz')
    parser.add_argument('--data', required=True, type=Path, help='verified OPT decode capture root')
    parser.add_argument('--output', required=True, type=Path, help='new run directory')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    affinity = sorted(os.sched_getaffinity(0))
    workers = min(args.workers, len(affinity) - 1, 63)
    if workers < 1 or args.workers != workers:
        parser.error('choose 1..min(63, available CPUs minus one reserved CPU)')
    draws_path, data, output = (p.resolve() for p in (args.draws, args.data, args.output))
    if base.sha_file(draws_path) != FROZEN_DRAWS_SHA:
        parser.error('first-attempt confirmation draws do not match the published SHA256')
    if not data.is_dir():
        parser.error('OPT decode capture is missing')
    os.sched_setaffinity(0, affinity[:-1])
    output.mkdir(parents=True, exist_ok=False)
    (output/'chunks').mkdir()
    binary = output/'kernel'
    receipt_path = output/'run_receipt.json'
    manifest = dict(status='RUNNING', config=CONFIG, draws_sha256=FROZEN_DRAWS_SHA, workers=workers,
                    command=sys.argv, start_time=base.now(), reserved_cpu=affinity[-1], affinity=affinity[:-1])
    base.atomic(receipt_path, manifest)
    try:
        if shutil.disk_usage(output).free < CONFIG['minimum_free_disk_gib'] * 1024**3:
            raise RuntimeError('minimum free-disk guard reached')
        gate = dataset_gate(data, output, workers)
        split = base.load(output/'input_split.json')
        source_paths = [ROOT/name for name in ('run.py', 'retry_kernel.cpp', 'config.json')]
        prior_hashes = base.load(PREVIOUS/'source_hashes.json')
        prior_paths = [OLD/'src/kernel.cpp', OLD/'common.py', OLD/'qualification.py',
                       base.REQUEST/'frozen_codes.json']
        for path in prior_paths:
            if base.sha_file(path) != prior_hashes[str(path.relative_to(base.REPO))]:
                raise RuntimeError('predecessor source hash mismatch: '+str(path))
        manifest['sources'] = {str(path.relative_to(base.REPO)): base.sha_file(path)
                               for path in source_paths+prior_paths}
        command = ['g++', '-O3', '-std=c++17', str(ROOT/'retry_kernel.cpp'), '-o', str(binary)]
        manifest['build_command'] = command
        manifest['compiler'] = subprocess.check_output(['g++', '--version'], universal_newlines=True).splitlines()[0]
        subprocess.run(command, check=True)
        manifest['binary_sha256'] = base.sha_file(binary)
        base.atomic(receipt_path, manifest)
        with gzip.open(str(draws_path), 'rt') as stream:
            draws = [json.loads(line) for line in stream]
        if len(draws) != 48000 or len({row['draw_key'] for row in draws}) != 48000:
            raise RuntimeError('first-attempt draw coverage mismatch')
        if Counter((row['g'], row['F']) for row in draws) != Counter(
                {(g, F): 2000 for g in base.GS for F in range(8)}):
            raise RuntimeError('first-attempt stratum coverage mismatch')
        for row in draws:
            module, record = row['module'], row['array_row']
            sites = row['soft_sites']
            if (record not in split['records']['confirmation'][module]
                    or row['prompt_id'] not in split['confirmation_prompts']
                    or not 0 <= row['hard_lane'] < 64
                    or len(sites) != row['F'] or sites != sorted(set(sites))
                    or any(not 0 <= site < base.exposure(row['g'])['E'] for site in sites)):
                raise RuntimeError('invalid frozen first-attempt binding')
        tasks = ((binary, data, output, start//8, draws[start:start+8])
                 for start in range(0, len(draws), 8))
        receipts = []
        with ProcessPoolExecutor(max_workers=workers) as pool:
            pending = {pool.submit(run_chunk, task) for task in itertools.islice(tasks, workers)}
            try:
                while pending:
                    done, pending = wait(pending, return_when=FIRST_COMPLETED)
                    for job in done:
                        receipts.append(job.result())
                    pending.update(pool.submit(run_chunk, task)
                                   for task in itertools.islice(tasks, len(done)))
            finally:
                for job in pending:
                    job.cancel()
        receipts.sort(key=lambda item: item['file'])
        if sum(item['draws'] for item in receipts) != len(draws):
            raise RuntimeError('incomplete chunk coverage')
        if any(base.sha_file(base.REPO/name) != digest for name, digest in manifest['sources'].items()):
            raise RuntimeError('frozen source changed during execution')
        if base.sha_file(binary) != manifest['binary_sha256'] or base.sha_file(draws_path) != FROZEN_DRAWS_SHA:
            raise RuntimeError('frozen binary or draw file changed during execution')
        for item in gate['checked_files']:
            if base.sha_file(data/item['file']) != item['sha256']:
                raise RuntimeError('frozen operand file changed during execution')
        base.atomic(output/'chunks.json', receipts)
        summary_rows = summarize(output, receipts)
        audit_original_finalists(output)
        manifest.update(status='DONE', summary_rows=summary_rows,
                        summary_sha256=base.sha_file(output/'summary.csv'), finish_time=base.now())
        base.atomic(receipt_path, manifest)
    except BaseException as error:
        manifest.update(status='FAILED', complete_chunks=len(list((output/'chunks').glob('*.jsonl.gz'))),
                        error=repr(error), finish_time=base.now())
        base.atomic(receipt_path, manifest)
        raise


if __name__ == '__main__':
    main()
