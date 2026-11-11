#!/usr/bin/env python3
"""Check the actual DC-mapped UMC graph using compiled VCS and true vendor models.

Vendor Verilog is referenced locally, never copied into the source/evidence.
All model delays are explicitly zero: this checks function/protocol/cycles,
not SDF timing or physical implementation. No wall-clock timeout is imposed.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = Path('/media/0/LogicLibraries/UMC/28nm/35hs/hsl/lvt/latest/verilog/3.0/um28nchllogl35hsl140f.v')
DEFINES = ['VIRL_functiononly', 'SNPS_SEQ_DELAY=0', 'SNPS_COMBO_DELAY=0',
           'SNPS_CKGT_DELAY=0', 'SNPS_CKGTLT_DELAY=0', 'SNPS_LAT_DELAY=0']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(command, log):
    result = subprocess.run(command, capture_output=True, text=True, cwd=log.parent)
    log.write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dc-run', required=True, type=Path)
    parser.add_argument('--rtl-run', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--cell-model', type=Path, default=DEFAULT_MODEL)
    parser.add_argument('--compile-jobs',type=int,choices=range(1,5),default=2)
    parser.add_argument('--workers', type=int, choices=(1,2), default=2,
                        help='independent stall-mode simulations run concurrently')
    args = parser.parse_args()
    dc, rtl, out = args.dc_run.resolve(), args.rtl_run.resolve(), args.output.resolve()
    model = args.cell_model.resolve()
    vcs=shutil.which('vcs')
    if not vcs:parser.error('vcs unavailable')
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Choose a fresh output directory; prior attempts are preserved')
    out.mkdir(parents=True, exist_ok=True)
    summary = {'status': 'STARTING', 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'dc_run': str(dc), 'rtl_run': str(rtl), 'cell_model': str(model),
               'defines': DEFINES, 'wall_time_limit': None,
               'simulator':'VCS V-2023.12-SP2 Full64', 'compile_jobs':args.compile_jobs,
               'independent_simulation_workers':args.workers,
               'scope': 'Actual DC graph, vendor functional models, zero delay, no SDF timing claim'}
    summary_path = out / 'summary.json'
    try:
        dc_info = json.loads((dc / 'manifest.json').read_text())
        rtl_info = json.loads((rtl / 'summary.json').read_text())
        assert dc_info['status'] == 'SYNTHESIS_COMPLETED'
        assert rtl_info['status'] == 'PASS'
        assert dc_info['variant'] == rtl_info['variant'], 'RTL/netlist variant mismatch'
        netlist = dc / 'sec60_1g_top.netlist.v'
        vectors = rtl / 'vectors.txt'
        tb = ROOT / 'verification/tb_sec60_mc.sv'
        assert model.is_file() and netlist.is_file() and tb.is_file()
        assert sha(vectors) == rtl_info['vectors_sha256']
        assert sha(tb) == rtl_info['source_sha256']['verification/tb_sec60_mc.sv']
        for name, expected in dc_info['source_sha256'].items():
            path = Path(name)
            assert sha(path) == expected, f'DC source drift: {path}'
            relative = str(path.relative_to(ROOT))
            assert rtl_info['source_sha256'][relative] == expected, f'RTL/DC source mismatch: {relative}'
        before = {str(path): sha(path) for path in [netlist, model, tb, vectors, Path(__file__).resolve()]}
        cells = sorted(set(re.findall(r'^\s*(STQ_\w+)\s+\S+\s*\(', netlist.read_text(), re.M)))
        available = set(re.findall(r'^module\s+(STQ_\w+)\s*\(', model.read_text(), re.M))
        assert cells and not set(cells) - available, f'Missing vendor cell models: {set(cells)-available}'
        summary.update(source_sha256=dc_info['source_sha256'], inputs_sha256=before,
                       mapped_cell_types=cells, mapped_cell_type_count=len(cells),
                       proprietary_cell_model_copied=False, commands=[])

        # Exercise the real vendor sequential UDP models, including asynchronous
        # reset/set while CK is held low. No hand-written flop replacement is used.
        smoke = out / 'tb_vendor_reset.sv'
        smoke.write_text('''`timescale 1ns/1ps
module tb_vendor_reset;
  reg ck=0, d=0, rd=1, sd=1;
  wire q, qr, qs;
  STQ_FDPQ_V2_1 plain_ff(.Q(q),.CK(ck),.D(d));
  STQ_FDPRBQ_V2_1 reset_ff(.Q(qr),.CK(ck),.D(d),.RD(rd));
  STQ_FDPSBQ_1 set_ff(.Q(qs),.CK(ck),.D(d),.SD(sd));
  initial begin
    #1; rd=0; sd=0;
    #1; if(qr!==0 || qs!==1) $fatal(1,"vendor asynchronous reset/set failed");
    rd=1; sd=1;
    #1; ck=1;
    #1; if(q!==0 || qr!==0 || qs!==0) $fatal(1,"vendor zero capture failed");
    ck=0; d=1;
    #1; ck=1;
    #1; if(q!==1 || qr!==1 || qs!==1) $fatal(1,"vendor one capture failed");
    ck=0; d=0;
    #1; rd=0; sd=0;
    #1; if(qr!==0 || qs!==1) $fatal(1,"vendor no-clock reset/set failed");
    $display("VENDOR_ASYNC_SMOKE PASS"); $finish;
  end
endmodule
''')
        flags = [vcs,'-full64','-sverilog','-timescale=1ns/1ps',f'-j{args.compile_jobs}',*[f'+define+{x}' for x in DEFINES]]
        smoke_binary = out / 'vendor_reset_simv'
        smoke_compile = [*flags, '-top', 'tb_vendor_reset', '-o', str(smoke_binary), str(model), str(smoke)]
        execute(smoke_compile, out / 'vendor_reset_compile.log')
        smoke_command = [str(smoke_binary)]
        smoke_stdout = execute(smoke_command, out / 'vendor_reset_simulation.log')
        assert 'VENDOR_ASYNC_SMOKE PASS' in smoke_stdout
        summary['vendor_async_model_smoke'] = 'PASS'
        summary['commands'].extend([smoke_compile, smoke_command])
        print('Vendor true asynchronous reset/set model smoke PASS', flush=True)

        binary = out / 'mapped_simv'
        compile_command = [*flags, '+define+MAPPED', '-top', 'tb_sec60_mc',
                           *[f'-pvalue+tb_sec60_mc.{name}={value}'
                             for name,value in rtl_info['parameters'].items()],
                           '-o', str(binary), str(netlist), str(model), str(tb)]
        summary['commands'].append(compile_command)
        execute(compile_command, out / 'compile.log')
        summary['runs'] = []
        def run_mode(stalls):
            trace = out / f'trace_stalls{stalls}.csv'
            command = [str(binary), f'+VECTORS={vectors}', f'+TRACE={trace}', f'+STALLS={stalls}']
            stdout = execute(command, out / f'simulation_stalls{stalls}.log')
            assert 'MC_SEC60 PASS' in stdout, 'Missing full-top completion marker'
            reference = rtl / f'trace_stalls{stalls}.csv'
            assert trace.read_bytes() == reference.read_bytes(), f'Mapped/RTL trace mismatch for stalls={stalls}'
            rows = list(csv.DictReader(trace.open()))
            assert len(rows) == rtl_info['vectors_per_mode']
            return {'stalls': stalls, 'status': 'PASS', 'trace_identical_to_rtl': True,
                    'transactions': len(rows), 'trace_sha256': sha(trace), 'stdout': stdout.strip(),
                    'command':command}
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures=[pool.submit(run_mode,stalls) for stalls in (0,1)]
            for future in as_completed(futures):
                result=future.result();summary['runs'].append(result)
                summary['commands'].append(result['command'])
                print(f"Mapped full regression stalls={result['stalls']}: {result['transactions']} transactions, exact RTL trace match", flush=True)
        summary['runs'].sort(key=lambda item:item['stalls'])
        assert before == {name: sha(Path(name)) for name in before}, 'Mapped verification input drift'
        summary.update(status='PASS', inputs_unchanged=True,
                       fixture_transactions=2 * rtl_info['vectors_per_mode'],
                       healthy_turnover_transactions=2 * rtl_info['runs'][0]['protocol_counts']['healthy_turnovers'],
                       reset_sequences=rtl_info['reset_sequences'],
                       reset_inflight_cancellations=rtl_info['reset_inflight_cancellations'],
                       mixed_turnover_transactions=2*rtl_info['runs'][0]['protocol_counts']['mixed_turnovers'],
                       variant=rtl_info['variant'], parameters=rtl_info['parameters'],
                       normal_verdict_cycles=rtl_info['normal_verdict_cycles'],
                       healthy_ii_cycles=rtl_info['healthy_ii_cycles'])
    except Exception as error:
        summary.update(status='FAILED', error=f'{type(error).__name__}: {error}')
        raise
    finally:
        summary['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        summary_path.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k: summary[k] for k in ['status', 'fixture_transactions',
                      'healthy_turnover_transactions', 'normal_verdict_cycles', 'healthy_ii_cycles']}, indent=2))


if __name__ == '__main__':
    main()
