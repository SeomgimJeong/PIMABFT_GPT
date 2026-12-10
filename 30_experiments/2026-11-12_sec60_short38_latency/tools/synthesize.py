#!/usr/bin/env python3
"""Native UMC28 synthesis with matched constraints and immutable run receipts."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = Path('/media/0/LogicLibraries/UMC/28nm/35hs/hsl/lvt/latest/liberty/logic_synth/um28nchllogl35hsl140f_ssgwc0p9v125c.db')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def field(pattern, text, convert=float):
    match = re.search(pattern, text, re.M)
    if not match:
        raise ValueError(f'Missing report field: {pattern}')
    return convert(match[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rtl-dir', type=Path, required=True)
    parser.add_argument('--variant', required=True)
    parser.add_argument('--period', type=float, required=True)
    parser.add_argument('--optimize-period', type=float)
    parser.add_argument('--cores', type=int, default=4)
    parser.add_argument('--check', action='store_true', help='native analysis/elaboration/link only')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    opt = args.period if args.optimize_period is None else args.optimize_period
    if args.period <= 0 or opt <= 0:
        parser.error('periods must be positive')
    if not 1 <= args.cores <= min(63, max(1, (os.cpu_count() or 2)-1)):
        parser.error('leave one logical CPU free; at most63 cores')
    source = args.rtl_dir.resolve()
    files = sorted([*source.glob('*.sv'), *source.glob('*.vh')])
    if not files or not LIBRARY.is_file():
        parser.error('RTL/library unavailable')
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error('choose a fresh output directory')
    out.mkdir(parents=True, exist_ok=True)
    script = out/'synthesize.tcl'
    shutil.copy2(ROOT/'dc/synthesize.tcl', script)
    dc = shutil.which('dc_shell-xg-t')
    if not dc:
        parser.error('dc_shell-xg-t not available')
    env = os.environ.copy()
    env.update(SEC60LAT_RTL=str(source), SEC60LAT_LIBRARY=str(LIBRARY),
               SEC60LAT_CORES=str(args.cores), SEC60LAT_PERIOD=str(args.period),
               SEC60LAT_OPT_PERIOD=str(opt), SEC60LAT_CHECK='1' if args.check else '0')
    command = [dc, '-f', str(script)]
    receipt = dict(status='RUNNING', started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   variant=args.variant, rtl_dir=str(source), source_sha256={str(p):sha(p) for p in files},
                   library=str(LIBRARY), library_sha256=sha(LIBRARY), script_sha256=sha(script),
                   command=command, cores=args.cores, wall_time_limit=None,
                   period_ns=args.period, optimization_period_ns=opt,
                   analysis_check_only=args.check,
                   io_constraints=dict(input_delay_ns=0.1, output_delay_ns=0.1,
                                       transition_ns=0.02, output_load_ff=2.0, setup_uncertainty_ns=0),
                   scope='UMC28 SS0.9V125C pre-layout DC setup STA; ideal clock/ZeroWLM; MC DATA payload buffer excluded; no P&R/SDF/physical signoff')
    def save():
        (out/'manifest.json').write_text(json.dumps(receipt, indent=2)+'\n')
    save()
    print(f'Running {args.variant}: optimize={opt}ns, analyze={args.period}ns; {out}', flush=True)
    try:
        with (out/'dc_shell.log').open('w') as log:
            result = subprocess.run(command, cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT)
        receipt['returncode'] = result.returncode
        receipt['source_unchanged'] = receipt['source_sha256']=={str(p):sha(p) for p in files}
        text = (out/'dc_shell.log').read_text(errors='replace')
        errors = re.findall(r'^Error:.*$', text, re.M)
        receipt['dc_errors'] = errors
        assert result.returncode==0 and not errors and receipt['source_unchanged'], f'Failed; see {out}'
        expected_status='CHECK_PASSED' if args.check else 'SYNTHESIS_COMPLETED'
        assert (out/'STATUS.txt').read_text().strip()==expected_status
        if args.check:
            receipt['status']='CHECK_PASSED'
            print(f'Native RTL analysis/link PASS: {args.variant}',flush=True)
            return
        critical = json.loads((out/'critical_path.json').read_text())
        assert critical['clock_period_ns']==args.period
        area = field(r'^Total cell area:\s*([\d.]+)', (out/'area.rpt').read_text())
        nand = float((out/'nand2_area.txt').read_text())
        qor = (out/'qor.rpt').read_text()
        metrics = dict(variant=args.variant, period_ns=args.period, optimization_period_ns=opt,
                       setup_wns_ns=critical['slack_ns'], critical_arrival_ns=critical['arrival_ns'],
                       setup_met=critical['slack_ns']>=0,
                       setup_tns_ns=field(r'^\s*Total Negative Slack:\s*([-\d.]+)', qor),
                       setup_violating_paths=field(r'^\s*No. of Violating Paths:\s*(\d+)',qor,int),
                       total_cell_area_library_units=area, nand2_area_library_units=nand,
                       nand2_equivalents=area/nand,
                       leaf_cells=field(r'^\s*Leaf Cell Count:\s*(\d+)',qor,int),
                       sequential_cells=field(r'^\s*Sequential Cell Count:\s*(\d+)',qor,int),
                       library_sha256=receipt['library_sha256'], source_sha256=receipt['source_sha256'])
        (out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
        receipt['status']='SYNTHESIS_COMPLETED'
        receipt['netlist_sha256']=sha(out/'sec60_fast_top.netlist.v')
        receipt['ddc_sha256']=sha(out/'sec60_fast_top.ddc')
        print(json.dumps({k:metrics[k] for k in ['variant','period_ns','setup_wns_ns','setup_met','nand2_equivalents']},indent=2),flush=True)
    except Exception as error:
        receipt.update(status='FAILED',error=f'{type(error).__name__}: {error}')
        raise
    finally:
        receipt['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        save()


if __name__=='__main__':
    main()
