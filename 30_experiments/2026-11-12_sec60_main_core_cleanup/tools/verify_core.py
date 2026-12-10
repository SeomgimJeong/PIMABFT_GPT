#!/usr/bin/env python3
"""Independent minimal-interface SEC60 RTL/MC protocol regression.

Regenerates the existing 2,937 Fraction-oracle fixtures from the frozen original
generator. Full DATA remains in the testbench MC, never in this decoder.
All simulation is functional/zero-delay; frequency is verified separately by STA.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


EXPERIMENT = Path(__file__).resolve().parents[1]
REPO = EXPERIMENT.parents[1]
ORIGINAL = REPO / 'source_code/PIM/pim_sec60_mc_fast_rtl'
sys.path.insert(0, str(ORIGINAL / 'tools'))
from verify import generate, packed  # Independent Fraction-oracle generator.
from reference import NAMES, CORRECTED

DEFAULT_MODEL = Path('/media/0/LogicLibraries/UMC/28nm/35hs/hsl/lvt/latest/verilog/3.0/um28nchllogl35hsl140f.v')
DEFINES = ['VIRL_functiononly', 'SNPS_SEQ_DELAY=0', 'SNPS_COMBO_DELAY=0',
           'SNPS_CKGT_DELAY=0', 'SNPS_CKGTLT_DELAY=0', 'SNPS_LAT_DELAY=0']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command, log):
    result = subprocess.run(command, cwd=log.parent, capture_output=True, text=True)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    return result.stdout


def histogram(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rtl-dir', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--include-dir', type=Path, action='append', default=[])
    p.add_argument('--expected-normal-cycles', type=int)
    p.add_argument('--expected-corrected-cycles', type=int)
    p.add_argument('--healthy-ii', type=int, default=2)
    p.add_argument('--mc-read-cycles', type=int, default=1,
                   help='minimum MC response cycles after candidate request; default1, zero is a separate early-valid stress')
    p.add_argument('--seed', type=int, default=20261111)
    p.add_argument('--workers', type=int, choices=(1, 2), default=2)
    p.add_argument('--simulator', choices=('iverilog', 'vcs'), default='iverilog')
    p.add_argument('--netlist', type=Path, help='optional actual mapped graph, top sec60_fast_top')
    p.add_argument('--cell-model', type=Path, default=DEFAULT_MODEL)
    p.add_argument('--fixture-limit', type=int,
                   help='explicit subset only; omitted means all2937; reset/turnover tests always run')
    args = p.parse_args()
    if args.healthy_ii < 1 or args.mc_read_cycles < 0:
        p.error('healthy II must be positive and MC delay nonnegative')
    if args.fixture_limit is not None and args.fixture_limit < 1:
        p.error('fixture-limit must be positive')
    rtl, out = args.rtl_dir.resolve(), args.output.resolve()
    if out.exists() and any(out.iterdir()):
        p.error('choose a fresh output directory; prior attempts are never overwritten')
    out.mkdir(parents=True, exist_ok=True)
    summary = dict(status='STARTING', started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   rtl_dir=str(rtl), simulator=args.simulator, wall_time_limit=None,
                   simulation_clock_period_ns=10, timing_verified_in_simulation=False,
                   healthy_ii_cycles=args.healthy_ii, mc_read_cycles=args.mc_read_cycles,
                   candidate_read_model='Candidate handshake to response minimum as specified; stall mode adds deterministic pseudo-random0..7 cycles',
                   measurement='Accepted C0 to first rsp_valid, plus separately reported input-stage-inclusive pipeline intervals. Zero postaccept cycles is not zero physical latency.',
                   scope='Minimal interface: actual status/patch/read address/count plus reset/stalls/turnover against independent Fraction oracle; deleted ID/syndrome/patch-valid ports are not checked or fabricated; no formal/SDF timing claim',
                   checked_dut_fields=['rsp_status','patch_index_if_corrected','patch_value_if_corrected','raw_req_index','handshakes'],
                   removed_ports_not_checked=['req_id','rsp_id','raw_req_id','rsp_s0','rsp_s1','patch_valid'],
                   fixture_id_is_testbench_label=True)
    summary_path = out / 'summary.json'
    try:
        tb = EXPERIMENT / 'verification/tb_sec60_core.sv'
        includes = [rtl, *[d.resolve() for d in args.include_dir]]
        rtl_files = sorted(rtl.glob('*.sv'))
        assert rtl_files and tb.is_file()
        tracked = set(rtl_files + [tb, Path(__file__).resolve(), ORIGINAL / 'tools/verify.py',
                      ORIGINAL / 'tools/variants.py', ORIGINAL / 'verification/reference.py',
                      ORIGINAL / 'coefficients.json'])
        for directory in includes:
            tracked.update(directory.glob('*.vh'))
        files = rtl_files
        mapped = args.netlist is not None
        if mapped:
            files = [args.netlist.resolve(), args.cell_model.resolve()]
            assert all(f.is_file() for f in files)
            tracked.update(files)
        before = {str(path): sha(path) for path in sorted(tracked)}
        vectors = generate(args.seed, narrow=True)
        full_count = len(vectors)
        if args.fixture_limit is not None:
            vectors = vectors[:args.fixture_limit]
        vector_path = out / 'vectors.txt'
        with vector_path.open('w') as handle:
            for n, obj in enumerate(vectors):
                v = obj['expected']
                index = v.candidate if v.candidate is not None else -1
                patch = v.patch if v.patch is not None else 0
                handle.write(f'{(n*113+19)&0xffff:04x} {packed(obj["data"]):0480x} '
                             f'{packed(obj["checks"]):032x} {v.status} {index} '
                             f'{patch&0xffffffff:08x} {v.s0&((1<<41)-1):011x} '
                             f'{v.s1&((1<<41)-1):011x} {int(v.read)}\n')
        (out / 'fixture_labels.json').write_text(json.dumps([v['label'] for v in vectors]) + '\n')
        parameters = {'HEALTHY_II': args.healthy_ii, 'MC_READ_CYCLES': args.mc_read_cycles}
        binary = out / ('simv' if args.simulator == 'vcs' else 'tb_sec60_core.vvp')
        if args.simulator == 'vcs':
            command = [shutil.which('vcs'), '-full64', '-sverilog', '-timescale=1ns/1ps', '-j2',
                       '-top', 'tb_sec60_core', *[f'+incdir+{d}' for d in includes],
                       *[f'+define+{d}' for d in DEFINES if mapped],
                       *[f'-pvalue+tb_sec60_core.{k}={v}' for k, v in parameters.items()],
                       '-o', str(binary), *map(str, files), str(tb)]
        else:
            command = ['iverilog', '-g2012', '-Wall', '-s', 'tb_sec60_core',
                       *[item for directory in includes for item in ('-I', str(directory))],
                       *[f'-D{d}' for d in DEFINES if mapped],
                       *[f'-Ptb_sec60_core.{k}={v}' for k, v in parameters.items()],
                       '-o', str(binary), *map(str, files), str(tb)]
        summary.update(seed=args.seed, source_sha256=before, compile_command=command,
                       mapped_graph=mapped, cell_model_copied=False,
                       vectors_per_mode=len(vectors), full_fixture_count=full_count,
                       fixture_subset=args.fixture_limit is not None,
                       vectors_sha256=sha(vector_path), fixture_labels=dict(Counter(v['label'] for v in vectors)))
        execute(command, out / 'compile.log')

        def run_mode(stalls):
            trace = out / f'trace_stalls{stalls}.csv'
            command_run = ([] if args.simulator == 'vcs' else ['vvp']) + [
                str(binary), f'+VECTORS={vector_path}', f'+TRACE={trace}', f'+STALLS={stalls}']
            stdout = execute(command_run, out / f'simulation_stalls{stalls}.log')
            assert 'MC_SEC60_CORE PASS' in stdout, 'missing simulator completion marker'
            rows = list(csv.DictReader(trace.open()))
            assert len(rows) == len(vectors)
            for i, (row, obj) in enumerate(zip(rows, vectors)):
                assert int(row['case']) == i
                assert int(row['status']) == obj['expected'].status
                assert int(row['raw_reads']) == int(obj['expected'].read)
                assert int(row['verdict_latency']) >= 0
            counts = {key: int(value) for key, value in re.findall(r'(\w+)=(\d+)', stdout)}
            assert counts['healthy_turnovers'] == 64 and counts['mixed_turnovers'] == 64
            return dict(stalls=stalls, status='PASS', command=command_run, stdout=stdout.strip(),
                        protocol_counts=counts, trace_sha256=sha(trace)), rows

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(run_mode, (0, 1)))
        summary['runs'] = [result[0] for result in results]
        rows0, rows1 = [result[1] for result in results]
        normal = [int(row['verdict_latency']) for row, obj in zip(rows0, vectors) if obj['expected'].status in (0, 1)]
        single = [(row, obj) for row, obj in zip(rows0, vectors) if obj['label'].startswith('single_data')]
        single_latencies = [int(row['verdict_latency']) for row, obj in single]
        assert all(obj['expected'].status == CORRECTED and obj['restored_original'] for row, obj in single)
        if args.expected_normal_cycles is not None:
            assert set(normal) == {args.expected_normal_cycles}, f'normal latency: {set(normal)}'
        if args.expected_corrected_cycles is not None and single_latencies:
            assert set(single_latencies) == {args.expected_corrected_cycles}, f'corrected latency: {set(single_latencies)}'
        assert before == {name: sha(Path(name)) for name in before}, 'verification source drift'
        status_hist = {NAMES[status]: histogram(int(row['verdict_latency']) for row in rows0 if int(row['status']) == status)
                       for status in range(4)}
        summary.update(status='PASS', source_unchanged=True, checked_transactions=2*len(vectors),
                       total_completed_transactions_including_turnover=2*len(vectors)+256,
                       reset_sequences=sum(r['protocol_counts']['resets'] for r in summary['runs']),
                       normal_verdict_latency_histogram_cycles=histogram(normal),
                       normal_verdict_cycles=min(normal) if normal else None,
                       single_data_positions=len({obj['position'] for row, obj in single}),
                       single_data_all_restored=True,
                       single_data_verdict_latency_histogram_cycles=histogram(single_latencies),
                       single_data_verdict_latency_min_cycles=min(single_latencies) if single_latencies else None,
                       single_data_verdict_latency_max_cycles=max(single_latencies) if single_latencies else None,
                       status_verdict_latency_histogram_no_stalls=status_hist,
                       input_stage_inclusive_normal_pipeline_intervals=min(normal)+1 if normal else None,
                       input_stage_inclusive_corrected_pipeline_intervals=min(single_latencies)+1 if single_latencies else None,
                       payload_bus_poison_after_accept=True,
                       mc_response_delay_effect={'delayed_cases': sum(int(b['verdict_latency'])>int(a['verdict_latency']) for a,b in zip(rows0,rows1)),
                                                 'maximum_added_cycles': max(int(b['verdict_latency'])-int(a['verdict_latency']) for a,b in zip(rows0,rows1))})
    except Exception as error:
        summary.update(status='FAILED', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        summary['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        summary_path.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({key: summary[key] for key in ('status', 'checked_transactions',
        'normal_verdict_cycles', 'healthy_ii_cycles', 'single_data_verdict_latency_histogram_cycles')}, indent=2))


if __name__ == '__main__':
    main()
