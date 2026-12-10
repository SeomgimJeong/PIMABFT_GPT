#!/usr/bin/env python3
"""Run native Design Compiler without a wall-time limit; preserve each attempt."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from variants import VARIANTS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entry', type=Path, default=ROOT/'dc')
    parser.add_argument('--rtl-dir',type=Path,
                        help='isolated candidate RTL directory; recorded with exact source hashes')
    parser.add_argument('--variant', choices=VARIANTS, default=(ROOT/'SELECTED_VARIANT').read_text().strip())
    parser.add_argument('--period', type=float)
    parser.add_argument('--optimize-period', type=float,
                        help='tighter compilation target, final reports/DDC use --period or config period')
    parser.add_argument('--cores', type=int, default=4)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not 1 <= args.cores <= min(63, max(1, (os.cpu_count() or 2)-1)):
        parser.error('cores must leave one CPU free and be at most 63')
    if args.period is not None and args.period <= 0:
        parser.error('period must be positive')
    if args.optimize_period is not None and args.optimize_period <= 0:
        parser.error('optimize-period must be positive')
    dc = shutil.which(os.environ.get('DC_CMD', 'dc_shell-xg-t'))
    if not dc:
        parser.error('DC_CMD/dc_shell-xg-t is unavailable')
    entry = args.entry.resolve()
    mode = 'check' if args.check else 'full'
    if args.output:
        out = args.output.resolve()
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            parser.error('output must be fresh; previous evidence is never overwritten')
    else:
        base = entry/'OUTPUT'
        base.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        out = Path(tempfile.mkdtemp(prefix=f'{stamp}_{args.variant}_{mode}_', dir=base))
    scripts = out/'scripts'
    scripts.mkdir()
    for name in ('script.tcl','launch.py','record_run.py','run.synthesis','open_design.tcl','run.open'):
        shutil.copy2(ROOT/'dc'/name, scripts/name)
    config = Path(os.environ.get('SEC60G_CONFIG_TCL', entry/'config.tcl'))
    shutil.copy2(config, scripts/'config.tcl')
    env = os.environ.copy()
    rtl_dir=(args.rtl_dir or ROOT/'rtl').resolve()
    if not rtl_dir.is_dir(): parser.error('rtl-dir must exist')
    env.update(SEC60G_SOURCE_ROOT=str(ROOT), SEC60G_RTL_DIR=str(rtl_dir),
               SEC60G_GENERATED_DIR=str(ROOT/'generated'), SEC60G_MODE=mode,
               SEC60G_VARIANT=args.variant, SEC60G_CORES=str(args.cores),
               SEC60G_CONFIG_TCL=str(scripts/'config.tcl'),
               SEC60G_PARAMETERS=','.join(f'{k}={v}' for k,v in VARIANTS[args.variant].items()))
    if args.period is not None:
        env['SEC60G_PERIOD_NS'] = str(args.period)
    if args.optimize_period is not None:
        env['SEC60G_OPTIMIZE_PERIOD_NS'] = str(args.optimize_period)
    def latest(name):
        link=entry/name
        if link.exists() and not link.is_symlink(): return
        temporary=entry/f'.{name}.{os.getpid()}.tmp'
        temporary.symlink_to(out,target_is_directory=True)
        os.replace(temporary,link)
    latest('LATEST_RUN')
    recorder = [sys.executable,'-B',str(scripts/'record_run.py')]
    subprocess.run([*recorder,'begin',str(out)],env=env,check=True)
    print(f'Variant: {args.variant}\nResults: {out}',flush=True)
    with (out/'dc_shell.log').open('w') as log:
        result = subprocess.run([dc,'-f',str(scripts/'script.tcl')],cwd=out,env=env,stdout=log,stderr=subprocess.STDOUT)
    subprocess.run([*recorder,'finish',str(out),str(result.returncode),'0'],env=env,check=True)
    for name in ('LATEST_CHECK' if args.check else 'LATEST_COMPLETED',f'LATEST_{args.variant}'):
        latest(name)
    print(f'Completed: {out}',flush=True)

if __name__ == '__main__':
    main()
