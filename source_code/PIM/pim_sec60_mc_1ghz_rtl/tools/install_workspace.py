#!/usr/bin/env python3
"""Install a frozen, self-contained copy in a NEW timestamped STEP2 directory.

Sources are copied once on installation. Repeated verify/synth runs use the
same sources and create output directories only. Existing designs are untouched.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import shutil
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path)
    parser.add_argument('--step2', type=Path, default=Path('/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2'))
    parser.add_argument('--evidence', type=Path, help='compact published experiment folder, excludes raw runs')
    args = parser.parse_args()
    stamp = datetime.datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y-%m-%d_%H%M%S')
    destination = (args.destination or args.step2/f'{stamp}_SEC60_MC_1GHz').resolve()
    if destination.exists():
        parser.error('destination exists; select a NEW directory to preserve all work')
    destination.mkdir(parents=True)
    for name in ('rtl','generated','verification','tools','dc'):
        shutil.copytree(ROOT/name, destination/name, ignore=shutil.ignore_patterns('OUTPUT','LATEST*','__pycache__','*.pyc'))
    if (ROOT/'comparisons').is_dir():shutil.copytree(ROOT/'comparisons',destination/'comparisons')
    for name in ('README.md','RESULTS.md','DESIGN_REVIEW.md','ORIGIN.json','SELECTED_VARIANT','coefficients.json','run.sh'):
        if (ROOT/name).is_file(): shutil.copy2(ROOT/name, destination/name)
    evidence = args.evidence or (ROOT/'REPORTS' if (ROOT/'REPORTS').is_dir() else
        ROOT.parents[2]/'30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl')
    if evidence.is_dir():
        shutil.copytree(evidence,destination/'REPORTS',
                        ignore=shutil.ignore_patterns('runs','.gitignore','__pycache__'))
        # Keep local documentation links usable without the repository layout.
        for path in destination.glob('*.md'):
            text=path.read_text()
            text=text.replace('../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl','REPORTS')
            path.write_text(text)
        for path in (destination/'REPORTS').glob('*.md'):
            text=path.read_text().replace('../../source_code/PIM/pim_sec60_mc_1ghz_rtl','..')
            path.write_text(text)
    # Keep the familiar STEP2 names in addition to the portable package layout.
    (destination/'RTL').symlink_to('rtl', target_is_directory=True)
    (destination/'SYN').symlink_to('dc', target_is_directory=True)
    files = sorted(p for p in destination.rglob('*') if p.is_file() and not p.is_symlink())
    source_hashes = {str(p.relative_to(destination)):sha(p) for p in files}
    manifest = dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    canonical_source=str(ROOT), destination=str(destination),
                    kind='one_time_source_copy_not_per_run_snapshot', source_sha256=source_hashes,
                    compact_report_source=str(evidence) if evidence.is_dir() else None,
                    documentation_links_rebased_for_standalone_workspace=evidence.is_dir(),
                    excluded=['dc/OUTPUT','dc/LATEST*','RUNS','__pycache__'],
                    library_copied=False, proprietary_models_copied=False)
    (destination/'COPY_ORIGIN.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (destination/'.gitignore').write_text('dc/OUTPUT/\ndc/LATEST*\nRUNS/\n**/__pycache__/\n')
    print(destination)

if __name__ == '__main__':
    main()
