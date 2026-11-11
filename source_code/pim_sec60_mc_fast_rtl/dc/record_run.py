#!/usr/bin/env python3
"""Record actual source/library provenance and parse compact DC metrics."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    rtl = Path(os.environ['SEC60FAST_RTL_DIR'])
    generated = Path(os.environ['SEC60FAST_GENERATED_DIR'])
    paths = sorted(rtl.glob('*.sv'))
    paths.extend([generated / 'sec60_coeffs.vh', Path(os.environ['SEC60FAST_SOURCE_ROOT'])/'coefficients.json'])
    return {str(p.resolve()): digest(p) for p in paths}


def field(pattern, text, cast=float):
    match = re.search(pattern, text, re.M)
    if not match:
        raise ValueError(f'Missing report field: {pattern}')
    return cast(match[1])


action, directory, *codes = sys.argv[1:]
run = Path(directory)
manifest = run / 'manifest.json'
if action == 'begin':
    config = (run / 'scripts/config.tcl').read_text()
    library = Path(re.search(r'^set cell_library (.+)$', config, re.M)[1])
    if not library.is_file():
        raise SystemExit(f'Library missing: {library}')
    data = {
        'status': 'STARTING', 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'mode': os.environ['SEC60FAST_MODE'], 'variant': os.environ['SEC60FAST_VARIANT'],
        'parameters': os.environ['SEC60FAST_PARAMETERS'], 'period_ns_override': os.environ.get('SEC60FAST_PERIOD_NS'),
        'optimization_period_ns_override': os.environ.get('SEC60FAST_OPTIMIZE_PERIOD_NS'),
        'source_root': os.environ['SEC60FAST_SOURCE_ROOT'],
        'library': str(library), 'library_realpath': str(library.resolve()), 'library_sha256': digest(library),
        'source_sha256': sources(),
        'scripts_sha256': {p.name: digest(p) for p in sorted((run / 'scripts').iterdir())},
        'scope': 'MC buffer excluded; UMC28 pre-layout DC synthesis, ideal clock, no extracted routing',
        'wall_time_limit': None,
    }
    manifest.write_text(json.dumps(data, indent=2) + '\n')
elif action == 'finish':
    data = json.loads(manifest.read_text())
    log = (run / 'dc_shell.log').read_text(errors='replace')
    errors = re.findall(r'^Error:.*$', log, re.M)
    marker = (run / 'STATUS.txt').read_text().strip() if (run / 'STATUS.txt').exists() else 'MISSING'
    unchanged = sources() == data['source_sha256']
    expected = 'CHECK_PASSED' if data['mode'] == 'check' else 'SYNTHESIS_COMPLETED'
    passed = codes == ['0', '0'] and marker == expected and not errors and unchanged
    data.update(status=expected if passed else 'FAILED',
                finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                dc_returncode=int(codes[0]), tee_returncode=int(codes[1]),
                dc_errors=errors, source_unchanged=unchanged)
    manifest.write_text(json.dumps(data, indent=2) + '\n')
    if not passed:
        raise SystemExit(f'Run failed: marker={marker}, dc/tee={codes}, errors={len(errors)}, source_unchanged={unchanged}; see {run}/dc_shell.log')
    if data['mode'] == 'full':
        config = dict(line.split('=', 1) for line in (run / 'resolved_config.txt').read_text().splitlines() if '=' in line)
        name = config['design_name']
        area = (run / f'{name}.area.rpt').read_text()
        timing = (run / f'{name}.timing.rpt').read_text()
        qor = (run / f'{name}.qor.rpt').read_text()
        violations = (run / f'{name}.all_viol.rpt').read_text()
        nand = float((run / 'NAND2_AREA.txt').read_text())
        total = field(r'^Total cell area:\s*([\d.]+)', area)
        slack = field(r'^\s*slack\s+\([^)]*\)\s+([-\d.]+)', timing)
        arrival = field(r'^\s*data arrival time\s+([-\d.]+)', timing)
        critical = json.loads((run/'critical_path.json').read_text()) if (run/'critical_path.json').exists() else {}
        slack = critical.get('slack_ns', slack)
        arrival = critical.get('arrival_ns', arrival)
        period = float(config['clock_period_ns'])
        metrics = {
            'status': 'SYNTHESIS_COMPLETED', 'top': name, 'variant': data['variant'],
            'parameters': data['parameters'],
            'total_cell_area_library_units': total,
            'nand2_reference': (run / 'NAND2_CELL.txt').read_text().strip(),
            'nand2_area_library_units': nand, 'nand2_equivalents': total / nand, 'kGE': total / nand / 1000,
            'leaf_cells': field(r'^\s*Leaf Cell Count:\s*(\d+)', qor, int),
            'sequential_cells': field(r'^\s*Sequential Cell Count:\s*(\d+)', qor, int),
            'clock_period_ns': period, 'worst_reported_setup_slack_ns': slack,
            'optimization_period_ns': float(config.get('optimization_period_ns',period)),
            'setup_timing_met': slack >= 0,
            'setup_total_negative_slack_ns': field(r'^\s*Total Negative Slack:\s*([-\d.]+)', qor),
            'setup_violating_paths': field(r'^\s*No. of Violating Paths:\s*(\d+)', qor, int),
            'critical_path_arrival_ns': arrival,
            'same_mapping_inferred_required_period_ns': period - slack,
            'constraint_violation_entries': violations.count('(VIOLATED)'),
            'scope': data['scope'], 'source_sha256': data['source_sha256'],
            'library_sha256': data['library_sha256'],
        }
        (run / 'metrics.json').write_text(json.dumps(metrics, indent=2) + '\n')
        print(json.dumps({k: metrics[k] for k in ('total_cell_area_library_units', 'nand2_equivalents', 'clock_period_ns', 'worst_reported_setup_slack_ns', 'setup_timing_met')}, indent=2))
else:
    raise SystemExit(f'Unknown action: {action}')
