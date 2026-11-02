"""SEC stage-separated quality/cost tables and paired-input identity checks."""
from __future__ import annotations
import argparse
import csv
import gzip
import json
from pathlib import Path
from sec_runtime import plan, reporter, save, sha, stamp, timing

def aggregate(root, output_dir=None, make_plots=True):
    """Qualified exact quality arithmetic, with SEC-specific scope metadata."""
    result = reporter.aggregate(root, output_dir, make_plots)
    destination = Path(output_dir or root)
    path = destination/'RESULT_ANALYSIS.md'
    text = path.read_text().replace('# Actual CS-1 SEC/DEC/TEC fully-PuM frontier',
        '# Actual CS-1 SEC small-group fully-PuM confirmation')
    text += '\nThis campaign newly samples SEC only; other code strengths in qualification controls are not new SEC/DEC/TEC comparative Monte Carlo evidence.\n'
    path.write_text(text)
    result['generated_files']['RESULT_ANALYSIS.md'] = sha(path)
    result['strength'] = 'SEC'
    result['SEC_adapter_sha256'] = sha(__file__)
    save(destination/'reporting_receipt.json', result)
    return result

def rows(path):
    if not path.exists():
        return []
    with path.open() as stream:
        return list(csv.DictReader(stream))

def summarize(root):
    root = Path(root).resolve()
    manifest = json.loads((root/'manifest.json').read_text())
    grid = json.loads((root/'frozen_grid.json').read_text())
    assert grid['profiles'] and all(p['t'] == 1 and p['code'] == 'SEC'
        and p['code_variant'] == 'sec_signed_slopes_v1' for p in grid['profiles'])
    areas = rows(root/'rtl/area.csv')
    frontier, joined, coverage, anchors, audit_status = [], [], [], {}, []
    for p in grid['profiles']:
        cell = root/'cells'/f"SEC_g{p['g']}_L{p['L']}"
        relative = str(cell.relative_to(root))
        m = json.loads((cell/'manifest.json').read_text()) if (cell/'manifest.json').exists() else {}
        fr = rows(cell/'frontier.csv')
        lat = rows(cell/'timing/latency_summary.csv')
        cost_rows = rows(cell/'costs.csv')
        costs = {}
        for value in cost_rows:
            key = (value['stage'], value['job_id'], value['policy'])
            assert key not in costs, 'duplicate observed-cost producer key'
            assert json.loads(value['profile']) == p, 'cost profile differs from frozen cell'
            costs[key] = value
        ap = cell/'audit/postrun/audit_receipt.json'
        ar = json.loads(ap.read_text()) if ap.exists() else {}
        audit_status.append(dict(cell=relative, status=ar.get('status', 'UNAVAILABLE'),
                                 receipt_sha256=sha(ap) if ap.exists() else None))
        coverage.append(dict(profile_key=plan.digest(p), g=p['g'], L=p['L'], code='SEC',
            status=m.get('status', 'NOT_STARTED'), planned_confirmation_n=2000,
            completed_confirmation_n=m.get('stages', {}).get('confirmation', {}).get('completed_attempts', 0),
            audit_status=ar.get('status', 'UNAVAILABLE'), reference=relative))
        for value in fr:
            assert json.loads(value['profile']) == p, 'quality profile differs from frozen cell'
            row = dict(value, cell=relative, profile_key=plan.digest(p))
            frontier.append(row)
            key = (row['stage'], row['job_id'], row['policy'])
            cost = costs.get(key, {})
            if cost:
                assert int(cost['n']) == int(row['n']), 'observed cost and quality sample counts differ'
            matches = [v for v in lat if v['stage'] == row['stage'] and v['job_id'] == row['job_id']
                and v['policy'] == row['policy'] and v['profile_key'] == plan.digest(p)
                and v['barrier'] == 'group_subtree']
            assert len(matches) <= 1, 'ambiguous MODEL scope for a quality row'
            for latency in matches or [{}]:
                compatible = [a for a in areas if a['profile_key'] == plan.digest(p)
                    and a['scenario_id'] == latency.get('scenario_id')] if row['policy'] == 'P0' else []
                assert len(compatible) <= 1, 'ambiguous matched circuit'
                area = compatible[0] if compatible else {}
                if area:
                    assert area['matrix_sha256'] == p['code_hash'] and int(area['g']) == p['g'] and int(area['t']) == 1
                joined.append(dict(row,
                    **{'observed_'+k:v for k,v in cost.items() if k.endswith(('_mean', '_sum', '_observed_n'))},
                    **{'MODEL_'+k:v for k,v in latency.items()},
                    **{'area_'+k:v for k,v in area.items()},
                    observed_cost_quality_n_match=bool(cost and int(cost['n']) == int(row['n'])),
                    latency_quality_n_match=bool(latency and int(latency['n']) == int(row['n'])),
                    cost_scope='actual software work/counters; finite MODEL latency; exact generic digital-service binding; native/PDK/frequency unavailable',
                    counter_semantics='miscorrected/wrong_accepted are pre-fit candidates; published_wrong_tuples/committed innovations are actual written harm',
                    matrix_variant=p['code_variant']))
        for result_path in sorted(cell.glob('*/jobs/*/result.json')):
            result = json.loads(result_path.read_text())
            if result.get('status') != 'DONE':
                continue
            assert result['profile'] == p, 'raw producer differs from frozen cell'
            with gzip.open(result_path.parent/result['trial_file'], 'rt') as stream:
                for line in stream:
                    sample = json.loads(line)
                    key = (result['stage'], result['seed_namespace'], sample['trial_id'])
                    identity = dict(seeds=sample['seeds'], W=sample['fixture_W_hash'], x=sample['fixture_x_hash'],
                        gold=sample['gold'], M0={field:sample[field]['M0'] for field in
                            ('outputs', 'counters', 'policy_costs', 'fault_stream_hashes')})
                    fingerprint = plan.digest(identity)
                    if key in anchors:
                        assert anchors[key]['hash'] == fingerprint, f'paired fixture or M0 mismatch: {key}'
                    else:
                        anchors[key] = dict(hash=fingerprint, cells=[])
                    assert relative not in anchors[key]['cells'], 'duplicate replay is not an extra sample'
                    anchors[key]['cells'].append(relative)
    if manifest['status'] == 'DONE':
        assert len(coverage) == len(grid['profiles'])
        assert all(r['completed_confirmation_n'] == 2000 and r['audit_status'] == 'PASS' for r in coverage)
        assert len(anchors) == 2001 and all(len(v['cells']) == len(grid['profiles']) for v in anchors.values())
        confirmation = [r for r in frontier if r['stage'] == 'confirmation']
        assert len(confirmation) == 9*len(grid['profiles'])
        assert all(int(r['n']) == 2000 and r['status'] == 'DONE' for r in confirmation)
        assert all(r['latency_quality_n_match'] and r['observed_cost_quality_n_match']
                   for r in joined if r['stage'] == 'confirmation')
        assert all(r.get('area_matrix_sha256') == json.loads(r['profile'])['code_hash']
                   for r in joined if r['stage'] == 'confirmation' and r['policy'] == 'P0')
    timing.write_csv(root/'grid_quality.csv', frontier)
    timing.write_csv(root/'grid_cost_quality.csv', joined)
    timing.write_csv(root/'grid_coverage.csv', coverage)
    save(root/'paired_fixture_audit.json', dict(status='PASS', paired_ids=len(anchors),
        identities=[dict(stage=k[0], namespace=k[1], trial_id=k[2], **v) for k,v in sorted(anchors.items())],
        samples_not_pooled=True, new_MC_samples=0))
    lines = ['# SEC small-group confirmation', '', f"Status: {manifest['status']}. Overall wall time and RAM allocation caps: none.", '',
        'Fresh signed INT8 4096² W/x, p1.7e-6 graph-IID proxy; T=0, no retry, entire raw DATA+CHECK tuple on DUE/unmaterializable patch.',
        'Pointwise one-sided 95% exact Clopper-Pearson intervals. Benchmarks and confirmations remain separate.',
        'M0 is natural unprotected computation; M1 is correction-disabled protected computation; P0 is actual SEC.',
        'The code is sec_signed_slopes_v1; matrix SHA binds each g independently.', '',
        '| g | L | epsilon | P0 successes/n | 95% lower | 95% upper | evidence for 99% |',
        '|---|---|---|---|---|---|---|']
    for row in frontier:
        if row['stage'] == 'confirmation' and row['policy'] == 'P0':
            lower, upper = float(row['lower_one_sided_95']), float(row['upper_one_sided_95'])
            complete = int(row['n']) == 2000 and row['status'] == 'DONE'
            label = ('SUPPORTED' if lower >= .99 else 'EXCLUDED' if upper < .99 else 'UNRESOLVED') if complete else 'INCOMPLETE_NOT_CERTIFIED'
            lines.append(f"| {row['producer_g']} | {row['L']} | {row['epsilon_percent']}% | {row['successes']}/{row['n']} | {lower:.6f} | {upper:.6f} | {label} |")
    lines += ['', 'See grid_cost_quality.csv for actual software work/counters, matching MODEL latency and exact generic-area bindings.',
        'miscorrected/wrong_accepted counters score decoder candidates before physical-fit fallback; published_wrong_tuples and committed innovations identify actual written harm.',
        'P0−M1 is a net overlapped critical-path difference. Generic cells are unweighted counts, not PDK area.',
        '500 MHz is a model parameter, not achieved frequency. R=KW setup and fixed-W amortization are separate cost proxies.',
        'No native MIMDRAM timing, physical BER calibration, model accuracy, pooled SEC/DEC sample, or across-grid simultaneous 99% guarantee is claimed.',
        'Full node reconstruction covers predeclared benchmark trial0 per cell; other trials receive vector and event-envelope audits.', '']
    (root/'RESULT_ANALYSIS.md').write_text('\n'.join(lines))
    receipt = dict(status='PASS', generated_at=stamp(), campaign_status=manifest['status'], strength='SEC',
        configurations=len(grid['profiles']), planned_confirmation_attempts=2000*len(grid['profiles']),
        coverage=coverage, independent_audits=audit_status, new_MC_samples=0,
        generated_files={name:sha(root/name) for name in ('grid_quality.csv', 'grid_cost_quality.csv',
            'grid_coverage.csv', 'paired_fixture_audit.json', 'RESULT_ANALYSIS.md')})
    save(root/'summary_receipt.json', receipt)
    return receipt

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', required=True, type=Path)
    print(json.dumps(summarize(p.parse_args().run), indent=2))
