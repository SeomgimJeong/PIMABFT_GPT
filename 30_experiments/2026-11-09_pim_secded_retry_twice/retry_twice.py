"""Run the two-retry extension against the November 8 audited campaign."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
import csv
from functools import lru_cache
import gzip
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from replay import ROOT, LEGACY, POLICY, SECOND_METRICS, SECOND_SEED, base, previous, replay, weighted_add

PUBLISHED = ROOT.parent / 'publication/2026-11-09_completed_results/PIM_RETRY_DONE'


def run_chunk(task):
    binary, data, output, archived, receipt, draws = task
    if shutil.disk_usage(output).free < previous.CONFIG['minimum_free_disk_gib'] * 1024**3:
        raise RuntimeError('minimum free-disk guard reached')
    path = archived / receipt['file']
    if base.sha_file(path) != receipt['sha256']:
        raise RuntimeError('archived chunk hash mismatch: ' + path.name)
    final = output / 'chunks' / path.name
    temp = final.with_suffix('.tmp')
    pairs = tuple(itertools.product(base.LS, base.MODES))
    with tempfile.TemporaryDirectory(dir=str(output)) as scratch, \
            gzip.open(str(path), 'rt') as source, gzip.open(str(temp), 'wt') as dest:
        fixture = Path(scratch) / 'fixture.bin'
        for draw in draws:
            rows = [json.loads(next(source)) for _ in pairs]
            for row, (L, mode) in zip(rows, pairs):
                for field in ('draw_key', 'g', 'F', 'module', 'array_row', 'hard_lane'):
                    if row[field] != draw[field]:
                        raise RuntimeError('frozen first-draw binding mismatch: ' + path.name)
                if (row['L'], row['mode']) != (L, mode):
                    raise RuntimeError('archived L/mode coverage mismatch: ' + path.name)
            if any(row['first_failed'] for row in rows):
                _, binding = base.prepare_fixture(data, output / 'R_cache', draw['module'],
                                                  draw['array_row'], draw['g'], fixture)
                if any(row['fixture_sha256'] != binding['fixture_sha256'] for row in rows):
                    raise RuntimeError('frozen fixture binding mismatch: ' + path.name)
                with previous.kernel_session(binary, fixture) as query:
                    estimates = [replay(query, row, draw, int(binding['gold_squared_norm'])) for row in rows]
            else:
                estimates = [row['estimates']['SECDED_RETRY_ONCE'] for row in rows]
            for (L, mode), metrics in zip(pairs, estimates):
                record = dict(g=draw['g'], F=draw['F'], draw_key=draw['draw_key'], L=L, mode=mode,
                              estimates=metrics)
                dest.write(json.dumps(record, separators=(',', ':'), allow_nan=False) + '\n')
        if next(source, None) is not None:
            raise RuntimeError('unexpected extra archived outcomes: ' + path.name)
    os.replace(str(temp), str(final))
    result = dict(file=final.name, sha256=base.sha_file(final), draws=len(draws),
                  baseline_chunk_sha256=receipt['sha256'])
    base.atomic(final.with_suffix('.receipt.json'), result)
    return result


@lru_cache(maxsize=None)
def first_weights(g, p):
    stratum = base.strata(g)[p]
    return tuple(map(float, stratum['weights'])), float(stratum['tail'])


def summarize(output, receipts, reference, draws_per_F=2000):
    sums, samples = defaultdict(Counter), Counter()
    for receipt in receipts:
        path = output / 'chunks' / receipt['file']
        if base.sha_file(path) != receipt['sha256']:
            raise RuntimeError('output chunk hash mismatch: ' + path.name)
        with gzip.open(str(path), 'rt') as stream:
            for line in stream:
                row = json.loads(line)
                key = (row['g'], row['L'], row['mode'], row['F'])
                samples[key] += 1
                for p, metrics in row['estimates'].items():
                    sums[key + (p,)].update(metrics)
    with reference.open(newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        originals = list(reader)
    expected = set(itertools.product(base.GS, base.LS, base.MODES, previous.POLICIES, base.PS))
    keys = {(int(r['g']), int(r['L']), r['hard_mode'], r['policy'], r['p_eff']) for r in originals}
    if len(originals) != len(expected) or keys != expected:
        raise RuntimeError('invalid published baseline summary coverage')
    added = []
    for original in originals:
        if original['policy'] != 'SECDED_RETRY_ONCE':
            continue
        g, L, mode, p = int(original['g']), int(original['L']), original['hard_mode'], original['p_eff']
        key = (g, L, mode)
        if any(samples[key + (F,)] != draws_per_F for F in range(8)):
            raise RuntimeError('incomplete first-attempt stratum: ' + str(key))
        weights, first_tail = first_weights(g, p)
        totals = Counter()
        for F, weight in enumerate(weights):
            weighted_add(totals, sums[key + (F, p)], weight / draws_per_F)
        for metric in ('first_due', 'first_due_group_segments', 'first_corrected_group_segments'):
            archived = original[metric if metric == 'first_due' else 'mean_' + metric]
            if not math.isclose(totals[metric], float(archived), rel_tol=2e-10, abs_tol=2e-12):
                raise RuntimeError('published initial metric mismatch: ' + str((key, p, metric)))
        if not math.isclose(totals['retry2_triggered'], float(original['final_due']),
                            rel_tol=2e-10, abs_tol=1e-25):
            raise RuntimeError('second-retry trigger must match the one-retry DUE: ' + str((key, p)))
        row = dict(original, policy=POLICY, weighted_retry_tail=totals['retry_omitted_tail'])
        row.update({metric: totals[metric] for metric in previous.BINARY_METRICS})
        row['final_due_given_first_due'] = totals['final_due'] / totals['first_due'] if totals['first_due'] else ''
        for metric in ('final_due', 'wrong_accepted', 'accepted_exact'):
            row[metric + '_tail_only_upper'] = min(1.0, totals[metric] + first_tail + totals['retry_omitted_tail'])
        row.update({'mean_' + metric: totals[metric] for metric in previous.COST_METRICS
                    if not metric.endswith('_squared')})
        for scope in ('group', 'wave'):
            metric = 'retry_' + scope + '_mac_updates'
            row[metric + '_fraction_of_nominal'] = totals[metric] / int(original['nominal_mac_updates'])
            row[metric + '_stddev'] = math.sqrt(max(0, totals[metric + '_squared'] - totals[metric]**2))
        row.update({metric: totals[metric] for metric in SECOND_METRICS})
        added.append(row)
    with (output / 'summary.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields + list(SECOND_METRICS))
        writer.writeheader()
        writer.writerows(originals + added)
    return len(originals) + len(added)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--one-retry-run', type=Path, required=True, help='completed campaign with raw chunks/')
    parser.add_argument('--draws', type=Path, required=True, help='original confirmation/frozen_draws.jsonl.gz')
    parser.add_argument('--data', type=Path, required=True, help='verified OPT capture root')
    parser.add_argument('--output', type=Path, required=True, help='new run directory')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    affinity = sorted(os.sched_getaffinity(0))
    if not 1 <= args.workers <= min(63, len(affinity) - 1):
        parser.error('choose 1..min(63, available CPUs minus one reserved CPU)')
    archived, draws_path, data, output = (path.resolve() for path in
                                          (args.one_retry_run, args.draws, args.data, args.output))
    if any(root == output or root in output.parents for root in (archived, data)):
        parser.error('output must be separate from the completed campaign and operand dataset')
    audit_path = PUBLISHED / 'independent_audit.json'
    audit = base.load(audit_path)
    if audit['status'] != 'PASS' or audit['unique_first_draws'] != 48000:
        raise RuntimeError('missing published completion audit')
    reference = PUBLISHED / 'summary.csv'
    monitored = {base.REPO / path: digest for path, digest in audit['source_sha256'].items()}
    monitored.update({ROOT / name: base.sha_file(ROOT / name) for name in ('replay.py', 'retry_twice.py')})
    monitored.update({audit_path: base.sha_file(audit_path), draws_path: previous.FROZEN_DRAWS_SHA,
                      reference: audit['summary_sha256'], PUBLISHED / 'chunks.json': audit['chunks_manifest_sha256'],
                      PUBLISHED / 'dataset_gate.json': audit['dataset_gate_sha256'],
                      data / 'manifest.json': base.EXPECTED_CAPTURE})
    gate = base.load(PUBLISHED / 'dataset_gate.json')
    for item in gate['checked_files']:
        monitored[data / item['file']] = item['sha256']

    def check_inputs():
        for path, digest in monitored.items():
            if base.sha_file(path) != digest:
                raise RuntimeError('input hash mismatch: ' + str(path))

    check_inputs()
    with gzip.open(str(draws_path), 'rt') as stream:
        draws = [json.loads(line) for line in stream]
    receipts = base.load(PUBLISHED / 'chunks.json')
    if len(receipts) != 6000 or len(draws) != 48000 or any(
            r['file'] != '{:05d}.jsonl.gz'.format(i) or r['draws'] != 8 for i, r in enumerate(receipts)):
        raise RuntimeError('unexpected published chunks or frozen draw count')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'chunks').mkdir()
    manifest = dict(status='RUNNING', command=sys.argv, started_at=base.now(), workers=args.workers,
                    affinity=affinity[:-1], reserved_cpu=affinity[-1], retry_limit=2,
                    second_seed_namespace=SECOND_SEED, inputs_sha256={str(k): v for k, v in monitored.items()},
                    python_version=sys.version)
    manifest_path = output / 'run_receipt.json'
    base.atomic(manifest_path, manifest)
    try:
        if shutil.disk_usage(output).free < previous.CONFIG['minimum_free_disk_gib'] * 1024**3:
            raise RuntimeError('minimum free-disk guard reached')
        os.sched_setaffinity(0, affinity[:-1])
        binary = output / 'kernel'
        command = ['g++', '-O3', '-std=c++17', str(LEGACY / 'retry_kernel.cpp'), '-o', str(binary)]
        subprocess.run(command, check=True)
        manifest.update(build_command=command, binary_sha256=base.sha_file(binary))
        base.atomic(manifest_path, manifest)
        tasks = ((binary, data, output, archived / 'chunks', receipt, draws[i*8:(i+1)*8])
                 for i, receipt in enumerate(receipts))
        completed = []
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            pending = {pool.submit(run_chunk, task) for task in itertools.islice(tasks, args.workers)}
            try:
                while pending:
                    done, pending = wait(pending, return_when=FIRST_COMPLETED)
                    completed.extend(job.result() for job in done)
                    pending.update(pool.submit(run_chunk, task) for task in itertools.islice(tasks, len(done)))
            finally:
                for job in pending:
                    job.cancel()
        completed.sort(key=lambda item: item['file'])
        if len(completed) != len(receipts) or sum(item['draws'] for item in completed) != len(draws):
            raise RuntimeError('incomplete output chunks')
        base.atomic(output / 'chunks.json', completed)
        count = summarize(output, completed, reference)
        check_inputs()
        if base.sha_file(binary) != manifest['binary_sha256']:
            raise RuntimeError('retry kernel changed during execution')
        manifest.update(status='DONE', summary_rows=count, summary_sha256=base.sha_file(output / 'summary.csv'),
                        chunks_sha256=base.sha_file(output / 'chunks.json'), finished_at=base.now())
    except BaseException as error:
        manifest.update(status='FAILED', error=repr(error), finished_at=base.now())
        raise
    finally:
        base.atomic(manifest_path, manifest)


if __name__ == '__main__':
    main()
