#!/usr/bin/env python3
"""Independent MC-backed 1GHz SEC60 RTL regression; no wall-clock timeout.

Runs a deterministic exact-integer/Fraction specification and a reusable HDL
MC-buffer model. Raw vectors/binaries stay in the selected evidence directory.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'verification'))
from reference import I32_MIN, I32_MAX, NAMES, CORRECTED, decode, encode, checks_for_sums

# Each implementation uses the same independent Fraction oracle. Narrow
# variants may reject an impossible signed32 repair before asking the MC.
from variants import VARIANTS


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def packed(values):
    return sum((x & 0xffffffff) << (32 * i) for i, x in enumerate(values))


def generate(seed, narrow=False):
    anchors = json.loads((ROOT / 'coefficients.json').read_text())['anchors']
    columns = tuple((a, sign*b) for a, b in anchors for sign in (1, -1))
    assert len(columns) == 60 and sum(a for a, b in columns) == 214
    assert sum(abs(b) for a, b in columns) == 220
    rng = random.Random(seed)
    vectors = []

    def append(label, data, checks=None, original=None, position=None):
        data = tuple(data)
        checks = tuple(checks if checks is not None else encode(data, columns))
        v = decode(data, checks, columns)
        if narrow and v.s0 and v.s1:
            high = abs(v.s0) >= 1 << 35 or abs(v.s1) >= 1 << 35
            excessive_error = (v.candidate is not None and
                               abs(v.s0 // columns[v.candidate][0]) > 0xffffffff)
            if high or excessive_error:
                assert v.status == 3, 'early range guard must not reject a valid repair'
                v = replace(v, candidate=None, patch=None, read=False)
        fixed = list(data)
        if v.status == CORRECTED:
            fixed[v.candidate] = v.patch
        restored = None if original is None else tuple(fixed) == tuple(original)
        vectors.append(dict(label=label, data=data, checks=checks, expected=v,
                            position=position, restored_original=restored))

    patterns = [[0]*60, [I32_MIN]*60, [I32_MAX]*60,
                [I32_MIN if i % 2 else I32_MAX for i in range(60)],
                [I32_MIN if c[1] < 0 else I32_MAX for c in columns]]
    patterns += [[rng.randint(I32_MIN, I32_MAX) for _ in range(60)] for _ in range(24)]
    for p in patterns:
        append('healthy', p)

    # Every position, both directions, including full signed32-span errors.
    for i in range(60):
        for original_word in (I32_MIN, 0, I32_MAX):
            for raw_word in (I32_MIN, 0, I32_MAX):
                if original_word == raw_word:
                    continue
                original = [0]*60
                original[i] = original_word
                data = list(original)
                data[i] = raw_word
                append('single_data_extreme', data, encode(original, columns), original, i)
        for direction in (-1, 1):
            original = [rng.randint(-(1 << 24), 1 << 24) for _ in range(60)]
            data = list(original)
            data[i] += direction*rng.randint(1, (1 << 24))
            append('single_data_random', data, encode(original, columns), original, i)

    for limb in range(4):
        original = [rng.randint(I32_MIN, I32_MAX) for _ in range(60)]
        checks = encode(original, columns)
        for replacement in (I32_MIN, -1, 0, 1, I32_MAX):
            if replacement == checks[limb]:
                continue
            corrupted = list(checks)
            corrupted[limb] = replacement
            append('single_check_limb', original, corrupted, original)

    # Exact direction but a candidate outside signed32 must still read the raw
    # word and then produce DUE, with no patch. Cover all60 directions/signs.
    for i, (a, b) in enumerate(columns):
        for raw_word, error in ((I32_MIN, 1), (I32_MAX, -1)):
            data = [0]*60
            data[i] = raw_word
            sums = [sum(c[k]*x for c, x in zip(columns, data)) for k in (0, 1)]
            checks = checks_for_sums((sums[0]-a*error, sums[1]-b*error))
            append('patch_range_rejection', data, checks, position=i)

    # Explicit multi-error aliases document SEC scope rather than assuming
    # that a successful codeword patch restores the original multi-error data.
    for label, changes in [
        ('multi_alias_corrected', {0: 3, 1: 1}),
        ('multi_alias_pass', {0: -3, 1: 1, 2: 2}),
        ('multi_alias_check', {0: 1, 1: -1}),
    ]:
        data = [0]*60
        for i, value in changes.items():
            data[i] = value
        append(label, data, (0, 0, 0, 0), [0]*60)
    for _ in range(400):
        original = [rng.randint(-(1 << 24), 1 << 24) for _ in range(60)]
        data = list(original)
        for i in rng.sample(range(60), rng.choice((2, 3, 4))):
            data[i] = rng.randint(I32_MIN, I32_MAX)
        append('multi_data', data, encode(original, columns), original)

    # Non-column slopes and fractional near-neighbours, represented by actual
    # CHECK limbs; no direct injection into the RTL's syndrome wires.
    for s0 in range(-16, 17):
        for s1 in range(-16, 17):
            append('small_syndrome_grid', [0]*60, checks_for_sums((-s0, -s1)))
    for axis in (0, 1):
        for sign in (-1, 1):
            data = [I32_MAX if c[axis]*sign > 0 else I32_MIN for c in columns]
            checks = [I32_MIN if sign > 0 else I32_MAX]*4
            append('unrestricted_domain_extreme', data, checks)
    for _ in range(300):
        append('unrestricted_raw', [rng.randint(I32_MIN, I32_MAX) for _ in range(60)],
               [rng.randint(I32_MIN, I32_MAX) for _ in range(4)])

    # Directed width/early-rejection boundaries, encoded as actual MC input
    # limbs rather than internal syndrome injection. Every lane/sign is used.
    for i, (a, b) in enumerate(columns):
        for magnitude in ((1 << 32)-2, (1 << 32)-1, 1 << 32, (1 << 32)+1):
            for sign in (-1, 1):
                error = sign * magnitude
                data = [0] * 60
                data[i] = I32_MAX if sign > 0 else I32_MIN
                sums = [sum(c[k]*x for c,x in zip(columns,data)) for k in (0,1)]
                checks = checks_for_sums((sums[0]-a*error, sums[1]-b*error))
                append('error_width_boundary', data, checks, position=i)
    for magnitude in ((1 << 35)-1, 1 << 35, (1 << 35)+1):
        for axis in (0,1):
            for sign in (-1,1):
                syndrome = [1,1]
                syndrome[axis] = magnitude * sign
                append('syndrome_width_boundary', [0]*60,
                       checks_for_sums(tuple(-x for x in syndrome)))
    return vectors


def run_command(command, log):
    result = subprocess.run(command, capture_output=True, text=True)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--seed', default=20261111, type=int)
    parser.add_argument('--variant', choices=VARIANTS, default='prefix-pipe')
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Choose a fresh output directory; prior evidence is preserved')
    out.mkdir(parents=True, exist_ok=True)
    sources = sorted((ROOT/'rtl').glob('*.sv')) + [ROOT/'generated/sec60_coeffs.vh',
               ROOT/'coefficients.json', ROOT/'verification/reference.py',
               ROOT/'verification/tb_sec60_mc.sv', ROOT/'tools/variants.py', Path(__file__).resolve()]
    for p in sources:
        if not p.is_file():
            raise SystemExit(f'Missing source: {p}')
    before = {str(p.relative_to(ROOT)):sha(p) for p in sources}
    params = VARIANTS[args.variant]
    vectors = generate(args.seed, True)
    vector_path = out/'vectors.txt'
    with vector_path.open('w') as handle:
        for n, obj in enumerate(vectors):
            v = obj['expected']
            index = v.candidate if v.candidate is not None else -1
            patch = v.patch if v.patch is not None else 0
            handle.write(f'{(n*113+19)&0xffff:04x} {packed(obj["data"]):0480x} '
                         f'{packed(obj["checks"]):032x} {v.status} {index} '
                         f'{patch&0xffffffff:08x} {v.s0&((1<<41)-1):011x} '
                         f'{v.s1&((1<<41)-1):011x} {int(v.read)}\n')
    labels = Counter(v['label'] for v in vectors)
    statuses = Counter(NAMES[v['expected'].status] for v in vectors)
    boundary = Counter((v['label'], NAMES[v['expected'].status], v['restored_original'])
                       for v in vectors if v['label'].startswith('multi'))
    binary = out/'tb_sec60_mc.vvp'
    command = ['iverilog','-g2012','-Wall','-s','tb_sec60_mc','-I',str(ROOT/'generated'),
               *[f'-Ptb_sec60_mc.{name}={value}' for name,value in params.items()],
               '-o',str(binary),*[str(p) for p in sorted((ROOT/'rtl').glob('*.sv'))],
               str(ROOT/'verification/tb_sec60_mc.sv')]
    run_command(command, out/'compile.log')
    rows_by_mode = {}
    runs = []
    for stalls in (0, 1):
        trace = out/f'trace_stalls{stalls}.csv'
        command_run = ['vvp',str(binary),f'+VECTORS={vector_path}',f'+TRACE={trace}',f'+STALLS={stalls}']
        stdout = run_command(command_run, out/f'simulation_stalls{stalls}.log')
        if 'MC_SEC60 PASS' not in stdout:
            raise RuntimeError('Simulator did not print completion marker')
        print(stdout, end='')
        rows = list(csv.DictReader(trace.open()))
        assert len(rows) == len(vectors)
        for i, (row, obj) in enumerate(zip(rows, vectors)):
            assert int(row['case']) == i and int(row['status']) == obj['expected'].status
            assert int(row['raw_reads']) == int(obj['expected'].read)
        rows_by_mode[stalls] = rows
        protocol_counts={name:int(value) for name,value in
                         re.findall(r'(\w+)=(\d+)', stdout)}
        assert protocol_counts['healthy_turnovers']==64
        assert protocol_counts['mixed_turnovers']==64
        runs.append(dict(stalls=stalls, status='PASS', command=command_run,
                         protocol_counts=protocol_counts,
                         stdout=stdout.strip(), trace_sha256=sha(trace)))
    rows = rows_by_mode[0]
    normal = [int(row['verdict_latency']) for row,obj in zip(rows,vectors)
              if obj['expected'].status in (0, 1)]
    expected_normal = 1 + params['LEAF_PIPE'] + params['REDUCE_PIPE']
    assert set(normal) == {expected_normal}, sorted(set(normal))
    single = [(row,obj) for row,obj in zip(rows,vectors) if obj['label'].startswith('single_data')]
    assert len({obj['position'] for row,obj in single}) == 60
    assert all(obj['expected'].status == CORRECTED and obj['restored_original'] for row,obj in single)
    hist = Counter(int(row['verdict_latency']) for row,obj in single)
    expected_corrected = expected_normal + 5 + params['MATCH_PIPE'] - params['EARLY_READ']
    assert set(hist) == {expected_corrected}, (dict(hist),expected_corrected)
    status_latency = {name: {'min':min(values),'max':max(values)}
                      for name in NAMES
                      if (values := [int(row['verdict_latency']) for row,obj in zip(rows,vectors)
                                     if NAMES[obj['expected'].status] == name])}
    after = {str(p.relative_to(ROOT)):sha(p) for p in sources}
    assert before == after, 'source changed while verifying'
    summary = {
        'status':'PASS', 'variant':args.variant, 'parameters':params,
        'seed':args.seed, 'vectors_per_mode':len(vectors),
        'functional_simulations':2, 'checked_transactions':2*len(vectors),
        'total_completed_transactions_including_turnover':2*len(vectors)+256,
        'simulation_clock_period_ns':10,
        'timing_verified_in_simulation':False,
        'labels':dict(labels), 'expected_status_counts_per_mode':dict(statuses),
        'single_data_positions':60, 'single_data_all_restored':True,
        'normal_verdict_cycles':expected_normal, 'healthy_turnover_groups_per_mode':64,
        'healthy_ii_cycles':expected_normal+1,
        'reset_scenarios_per_mode':runs[0]['protocol_counts']['resets'],
        'protocol_totals_by_mode': {str(run['stalls']):run['stdout'] for run in runs},
        'mixed_turnover_groups_per_mode':64,
        'early_range_guard':True,
        'expected_corrected_cycles':expected_corrected,
        'reset_inflight_cancellations_per_mode':runs[0]['protocol_counts']['resets']-3,
        'single_data_verdict_latency_min_cycles':min(hist),
        'single_data_verdict_latency_max_cycles':max(hist),
        'single_data_verdict_latency_histogram_cycles':dict(sorted(hist.items())),
        'status_verdict_latency_no_stalls':status_latency,
        'status_handshake_latency_no_stalls': {
            name: {'min':min(values),'max':max(values)}
            for name in NAMES if (values := [int(row['handshake_latency'])
                for row,obj in zip(rows,vectors) if NAMES[obj['expected'].status] == name])},
        'mc_response_delay_effect': {
            'scope':'Combined candidate-request stalls and MC response wait; not response latency alone',
            'delayed_cases':sum(int(b['verdict_latency'])>int(a['verdict_latency'])
                                for a,b in zip(rows_by_mode[0],rows_by_mode[1])),
            'maximum_added_cycles':max(int(b['verdict_latency'])-int(a['verdict_latency'])
                                for a,b in zip(rows_by_mode[0],rows_by_mode[1]))},
        'mc_candidate_response':'Model provides zero-latency-valid held to ready, plus randomized response delays',
        'payload_bus_poison_after_accept':True,
        'multi_error_scope_boundary':[{'label':label,'status':status,'restored_original':restored,'count':n}
                                      for (label,status,restored),n in sorted(boundary.items())],
        'scope':'Exact SEC decoder function and protocol; multi-error aliases are classified, not claimed corrected',
        'compile_command':command, 'runs':runs, 'source_sha256':before,
        'source_unchanged':True, 'vectors_sha256':sha(vector_path),
        'wall_time_limit':None,
    }
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['status','vectors_per_mode','checked_transactions',
          'normal_verdict_cycles','healthy_ii_cycles','single_data_verdict_latency_min_cycles',
          'single_data_verdict_latency_max_cycles']},indent=2))


if __name__ == '__main__':
    main()
