#!/usr/bin/env python3
"""Check the RTL-only export against the existing independent short38 fixtures.

The output directory must be fresh. No synthesis, license, or wall-time cap is
required. MAPPED selects the testbench's parameter-free DUT instantiation;
the DUT compiled here is the exported RTL, not a gate-level netlist.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess


REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO / 'source_code/PIM/pim_sec60_mc_fast_rtl'
EXPORT = REPO / 'source_code/PIM/pim_sec60_short38_rtl'
REFERENCE = REPO / '30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/runs/default_short38_rtl'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command, log):
    result = subprocess.run(command, capture_output=True, text=True, cwd=log.parent)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}): {log}')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error('choose a fresh output directory')
    out.mkdir(parents=True, exist_ok=True)
    report = dict(status='STARTING', started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  wall_time_limit=None, export=str(EXPORT), reference_run=str(REFERENCE),
                  scope='Existing independent Fraction-oracle fixtures and exact historical RTL trace comparison; no formal equivalence or timing claim',
                  simulator='Icarus Verilog 11.0', simulation_clock_period_ns=10,
                  timing_verified_in_simulation=False)
    try:
        golden = json.loads((REFERENCE / 'summary.json').read_text())
        assert golden['status'] == 'PASS' and golden['variant'] == 'short38'
        assert set(p.name for p in EXPORT.iterdir()) == {
            'sec60_fast_top.sv', 'sec60_fast_syndrome.sv',
            'sec60_parallel_corrector.sv', 'sec60_coeffs.vh'}
        for relative, expected in golden['source_sha256'].items():
            assert sha(SOURCE / relative) == expected, f'reference source drift: {relative}'
        vectors = REFERENCE / 'vectors.txt'
        tb = SOURCE / 'verification/tb_sec60_mc.sv'
        assert sha(vectors) == golden['vectors_sha256']
        before = {str(p): sha(p) for p in [*sorted(EXPORT.iterdir()), tb, vectors, Path(__file__).resolve()]}
        canonical = json.loads((SOURCE / 'coefficients.json').read_text())['anchors']
        original_header = (SOURCE / 'generated/sec60_coeffs.vh').read_text()
        exported_header = (EXPORT / 'sec60_coeffs.vh').read_text()
        for axis, suffix in enumerate(('a', 'b')):
            pattern = rf'function integer sec60_anchor_{suffix};.*?endfunction'
            body = re.search(pattern, exported_header, re.S)[0]
            assert body == re.search(pattern, original_header, re.S)[0]
            entries = {int(k): int(v) for k, v in re.findall(
                rf'(\d+): sec60_anchor_{suffix} = (\d+);', body)}
            assert [entries[k] for k in range(30)] == [v[axis] for v in canonical]
        params = golden['parameters']
        command = ['iverilog', '-g2012', '-Wall', '-DMAPPED', '-s', 'tb_sec60_mc',
                   '-I', str(EXPORT),
                   *[f'-Ptb_sec60_mc.{key}={value}' for key, value in params.items()],
                   '-o', str(out / 'export.vvp'),
                   *map(str, sorted(EXPORT.glob('*.sv'))), str(tb)]
        report.update(source_sha256=before, fixed_selection=params, compile_command=command,
                      coefficients_match_canonical=True, rtl_only_four_files=True)
        execute(command, out / 'compile.log')

        def mode(stalls):
            trace = out / f'trace_stalls{stalls}.csv'
            run = ['vvp', str(out / 'export.vvp'), f'+VECTORS={vectors}',
                   f'+TRACE={trace}', f'+STALLS={stalls}']
            stdout = execute(run, out / f'simulation_stalls{stalls}.log')
            expected = next(item for item in golden['runs'] if item['stalls'] == stalls)
            assert expected['stdout'] in stdout, f'protocol counts differ: stalls={stalls}'
            assert trace.read_bytes() == (REFERENCE / trace.name).read_bytes(), f'trace mismatch: stalls={stalls}'
            rows = list(csv.DictReader(trace.open()))
            assert len(rows) == golden['vectors_per_mode']
            return dict(stalls=stalls, status='PASS', command=run,
                        transactions=len(rows), trace_sha256=sha(trace),
                        exact_reference_trace_match=True,
                        protocol_counts=expected['protocol_counts'])

        with ThreadPoolExecutor(max_workers=2) as pool:
            report['runs'] = list(pool.map(mode, (0, 1)))
        assert before == {name: sha(Path(name)) for name in before}, 'verification input drift'
        report.update(status='PASS', verification_inputs_unchanged=True,
                      checked_fixture_transactions=golden['checked_transactions'],
                      completed_transactions_including_turnover=golden['total_completed_transactions_including_turnover'],
                      normal_verdict_cycles=1, correctable_data_cycles_at_one_cycle_mc_read=5,
                      healthy_ii_cycles=2, reset_sequences=2*golden['reset_scenarios_per_mode'])
    except Exception as error:
        report.update(status='FAILED', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        report['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        (out / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in (
        'status', 'checked_fixture_transactions', 'completed_transactions_including_turnover',
        'normal_verdict_cycles', 'healthy_ii_cycles', 'reset_sequences')}, indent=2))


if __name__ == '__main__':
    main()
