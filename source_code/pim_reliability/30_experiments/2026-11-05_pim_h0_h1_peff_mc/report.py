"""Conditional-F estimates; simultaneous strata intervals and explicit tails."""
import csv
import gzip
from collections import defaultdict
from functools import lru_cache

from common import *
from scipy.stats import beta


def dump_csv(path, rows):
    path = Path(path)
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else ['status'])
        writer.writeheader()
        writer.writerows(rows)


@lru_cache(maxsize=None)
def cp(n, k, alpha):
    if not n:
        return 0.0, 1.0
    lower = 0.0 if not k else (alpha/2)**(1/n) if k == n else float(beta.ppf(alpha/2, k, n-k+1))
    upper = 1.0 if k == n else 1-(alpha/2)**(1/n) if not k else float(beta.ppf(1-alpha/2, k+1, n-k))
    return lower, upper


def new_stats():
    return dict(n=0, exact=0, accepted=0, exact_accepted=0, due=0, wrong_accepted=0, raw_corrupt=0, recovered_raw=0,
        cut1=0, cut2=0, cut3=0, accepted_cut1=0, accepted_cut2=0, accepted_cut3=0,
        rel_sum=0.0, nmse_sum=0.0, absolute_sum=0.0, SSE_sum=0, Q_sum=0,
        alarm_sum=0, patch_sum=0, effective_flip_sum=0, max_q=0, max_absolute_error=0)


def add(s, result, policy):
    m = result['metrics'][policy]
    s['n'] += 1
    s['exact'] += m['exact']
    s['accepted'] += m['accepted'] is True
    s['exact_accepted'] += m['accepted'] is True and m['exact']
    s['due'] += result['due'] > 0 if policy == 'M2' else 0
    s['wrong_accepted'] += m['wrong_accepted']
    s['raw_corrupt'] += result['raw_numeric_corruption']
    s['recovered_raw'] += result['raw_numeric_corruption'] and m['exact']
    for cut in (1, 2, 3):
        success = m['cuts'][str(cut)]
        s['cut'+str(cut)] += success
        s['accepted_cut'+str(cut)] += success and (policy != 'M2' or m['accepted'])
    s['rel_sum'] += float(m['relative_L2'])
    s['nmse_sum'] += float(m['NMSE'])
    s['absolute_sum'] += m['absolute_L2']
    s['SSE_sum'] += int(m['SSE'])
    s['Q_sum'] += int(result['gold_squared_norm'])
    s['alarm_sum'] += result['alarm'] if policy != 'M0' else 0
    s['patch_sum'] += result['patch'] if policy == 'M2' else 0
    s['effective_flip_sum'] += result['M0_soft_effective_bits'] if policy == 'M0' else result['soft_effective_bits']
    s['max_q'] = max(s['max_q'], max(i for i, n in enumerate(result['q_hist']) if n))
    s['max_absolute_error'] = max(s['max_absolute_error'], m['max_absolute_error'])


def collect(run, phase):
    cells = defaultdict(new_stats)
    modules = defaultdict(new_stats)
    roles = defaultdict(new_stats)
    receipt_files = sorted((Path(run)/phase/'jobs').glob('*/receipt.json'))
    seen_outcomes = set()
    for receipt_file in receipt_files:
        receipt = load(receipt_file)
        assert receipt['status'] == 'DONE'
        path = receipt_file.parent/'trials.jsonl.gz'
        assert sha_file(path) == receipt['sha256']
        observed = 0
        with gzip.open(str(path), 'rt') as stream:
            for line in stream:
                r = json.loads(line)
                assert r['outcome_key'] not in seen_outcomes, 'duplicate paired output counted twice'
                seen_outcomes.add(r['outcome_key'])
                observed += 1
                base = (r['g'], r['L'], r['H'], r['hard_mode'], r['F'])
                for policy in ('M0', 'M1', 'M2'):
                    add(cells[base+(policy,)], r, policy)
                    add(modules[base+(policy, r['module'])], r, policy)
                    add(roles[base+(policy, r['hard_role'])], r, policy)
        assert observed == receipt['completed_outcomes']
    return cells, modules, roles


def generate(run, phase, complete=False):
    run = Path(run)
    output = run/phase/'report'
    output.mkdir(parents=True, exist_ok=True)
    cells, modules, roles = collect(run, phase)
    phase_jobs = load(run/phase/'jobs.json')
    expected_cells = {}
    for job in phase_jobs:
        for L in job['Ls']:
            for mode in MODES:
                key = (job['g'], L, 'H0' if mode == 'none' else 'H1', mode, job['F'])
                expected_cells[key] = expected_cells.get(key, 0)+len(job['draws'])
    coverage = []
    expected_modules = load(run/'validation/input_split.json')['modules']
    for key, expected in sorted(expected_cells.items()):
        g, L, H, mode, F = key
        actual = cells.get(key+('M2',), {}).get('n', 0)
        assert actual <= expected
        coverage.append(dict(g=g, L=L, H=H, hard_mode=mode, F=F,
            expected=expected, completed=actual, status='DONE' if actual == expected else 'PARTIAL' if actual else 'NOT_RUN'))
        for policy in ('M0', 'M1', 'M2'):
            for module in expected_modules:
                modules.setdefault(key+(policy, module), new_stats())
            for role in (('none',) if H == 'H0' else ('DATA', 'CHECK')):
                roles.setdefault(key+(policy, role), new_stats())
    dump_csv(output/'coverage.csv', coverage)
    if complete:
        assert coverage and all(r['status'] == 'DONE' for r in coverage)
    rows = []
    dataset = load(run/'validation/dataset_gate.json')
    minQ = min(int(m['minimum_gold_squared_norm']) for m in dataset['modules'])
    max_gold = max(m['maximum_abs_gold'] for m in dataset['modules'])
    configurations = sorted({key[:4]+(key[5],) for key in cells})
    for g, L, H, mode, policy in configurations:
        weights = strata(g)
        maxF = max(len(v['weights'])-1 for v in weights.values())
        available = {F:cells.get((g, L, H, mode, F, policy)) for F in range(maxF+1)}
        if not all(s and s['n'] for s in available.values()):
            continue
        alpha = 0.05/(maxF if policy == 'M2' else maxF+1)
        for p, values in weights.items():
            ws = [float(w) for w in values['weights']]
            tail = float(values['tail'])
            row = dict(phase=phase, status='DONE' if complete else 'PARTIAL', g=g, L=L, H=H,
                hard_mode=mode, policy=policy, p_eff=p, E=exposure(g)['E'], M0_E=exposure(g)['M0_E'],
                Fmax=len(ws)-1, omitted_tail_decimal=values['tail'],
                unique_family_trials=sum(s['n'] for s in available.values()),
                CI_scope='pointwise cell/metric95pct; simultaneous F strata; empirical prompt cohort',
                F0_M2='structural theorem plus separately recorded real controls')
            for metric in ('exact', 'accepted', 'exact_accepted', 'due', 'wrong_accepted', 'cut1', 'cut2', 'cut3',
                           'accepted_cut1', 'accepted_cut2', 'accepted_cut3'):
                if policy != 'M2' and (metric in ('accepted', 'exact_accepted', 'due', 'wrong_accepted') or metric.startswith('accepted_')):
                    for suffix in ('covered_estimate', 'CI_lower', 'CI_upper'):
                        row[metric+'_'+suffix] = None
                    continue
                point = lower = upper = 0.0
                for F, weight in enumerate(ws):
                    s = available[F]
                    proportion = s[metric]/s['n']
                    exact_stratum = policy == 'M2' and (F == 0 or (H == 'H0' and F == 1))
                    no_wrong_accept = policy == 'M2' and metric == 'wrong_accepted' and F <= (2 if H == 'H0' else 1)
                    if exact_stratum or no_wrong_accept:
                        value = 0.0 if metric in ('due', 'wrong_accepted') else 1.0
                        assert proportion == value
                        lo = hi = proportion = value
                    else:
                        lo, hi = cp(s['n'], s[metric], alpha)
                    point += weight*proportion
                    lower += weight*lo
                    upper += weight*hi
                row[metric+'_covered_estimate'] = point
                row[metric+'_CI_lower'] = max(0.0, lower)
                row[metric+'_CI_upper'] = min(1.0, upper+tail)
            covered_rel = sum(w*available[F]['rel_sum']/available[F]['n'] for F, w in enumerate(ws))
            covered_nmse = sum(w*available[F]['nmse_sum']/available[F]['n'] for F, w in enumerate(ws))
            row['relative_L2_covered_mean'] = covered_rel
            row['NMSE_covered_mean'] = covered_nmse
            raw_mass = sum(w*available[F]['raw_corrupt']/available[F]['n'] for F, w in enumerate(ws))
            recovered_mass = sum(w*available[F]['recovered_raw']/available[F]['n'] for F, w in enumerate(ws))
            row['raw_DATA_corruption_covered_mass'] = raw_mass
            row['exact_recovery_given_raw_corruption_point'] = recovered_mass/raw_mass if raw_mass else None
            # These are omitted-tail bounds, not confidence intervals on sample means.
            bound = math.sqrt(4096/minQ)*((4096//L)*2**31+max_gold)
            row['relative_L2_tail_only_upper_mean'] = covered_rel+tail*bound
            row['NMSE_tail_only_upper_mean'] = covered_nmse+tail*bound*bound
            row['mean_uncertainty'] = 'finite-MC arithmetic mean; tail envelope shown; no mean sampling CI claimed'
            row['theorem_strata'] = 'M2 exact H0:F<=1,H1:F0; no wrong acceptance H0:F<=2,H1:F<=1, from H3/q bound/fit; observed values asserted'
            row['alarm_covered_mean'] = sum(w*available[F]['alarm_sum']/available[F]['n'] for F, w in enumerate(ws))
            row['patch_covered_mean'] = sum(w*available[F]['patch_sum']/available[F]['n'] for F, w in enumerate(ws))
            row['MAC_updates'] = 4096*512 if policy == 'M0' else exposure(g)['DATA_updates']+exposure(g)['CHECK_updates']
            row['normal_checks'] = 0 if policy == 'M0' else exposure(g)['groups']*(4096//L)
            row['R_storage_bytes'] = 0 if policy == 'M0' else exposure(g)['R_storage_bytes']
            row['capture_raw_bits'] = 0 if policy == 'M0' else exposure(g)['capture_raw_bits']
            row['trusted_merge_terms'] = 4096*(4096//L)
            row['native_latency'] = 'OPEN'
            rows.append(row)
    dump_csv(output/'summary.csv', rows)
    def details(stats, extra=None):
        out = []
        for key, value in sorted(stats.items()):
            g, L, H, mode, F, policy = key[:6]
            row = dict(g=g, L=L, H=H, hard_mode=mode, F=F, policy=policy)
            if extra:
                row[extra] = key[6]
            row.update(value)
            row['cut1_pointwise95_lower'], row['cut1_pointwise95_upper'] = cp(value['n'], value['cut1'], 0.05)
            row['CI_scope'] = 'within F empirical subgroup; not weighted-grid simultaneous'
            out.append(row)
        return out
    dump_csv(output/'stratum_stats.csv', details(cells))
    dump_csv(output/'per_module_F.csv', details(modules, 'module'))
    dump_csv(output/'per_role_F.csv', details(roles, 'hard_role'))
    atomic(output/'probability_weights.json', {str(g):strata(g) for g in GS})
    frontier = []
    for g, L in sorted({(r['g'], r['L']) for r in rows}):
        panel = [r for r in rows if r['g'] == g and r['L'] == L and r['policy'] == 'M2' and r['p_eff'] == '1e-9']
        if len(panel) != 6:
            continue
        frontier.append(dict(g=g, L=L, MAC_ratio=(exposure(g)['DATA_updates']+exposure(g)['CHECK_updates'])/(4096*512),
            normal_checks=exposure(g)['groups']*(4096//L),
            worst_mode_quality_failure=1-min(r['cut1_covered_estimate'] for r in panel),
            worst_mode_DUE=max(r['due_covered_estimate'] for r in panel),
            worst_mode_wrong_accepted=max(r['wrong_accepted_covered_estimate'] for r in panel),
            selection_p='1e-9', mode_aggregation='worst across H0 and each H1 function; no inferred mode prevalence'))
    fields = ('MAC_ratio', 'normal_checks', 'worst_mode_quality_failure', 'worst_mode_DUE', 'worst_mode_wrong_accepted')
    for a in frontier:
        a['pareto'] = not any(all(b[k] <= a[k] for k in fields) and any(b[k] < a[k] for k in fields) for b in frontier)
    dump_csv(output/'pareto.csv', frontier)
    counts = dict(status='DONE' if complete else 'PARTIAL', phase=phase, summary_rows=len(rows),
        unique_policy_condition_records=sum(s['n'] for key, s in cells.items() if key[5] == 'M2'),
        unique_H0_condition_records=sum(s['n'] for key, s in cells.items() if key[5] == 'M2' and key[2] == 'H0'),
        H0_counted_once_across_five_H1_modes=True, completed_jobs=len(list((run/phase/'jobs').glob('*/receipt.json'))),
        new_simulations=0, native_PIM_measured=False,
        report_sha256={p.name:sha_file(p) for p in output.iterdir() if p.is_file() and p.name != 'REPORT_RECEIPT.json'})
    atomic(output/'REPORT_RECEIPT.json', counts)
    text = '# PIM H0/H1 conditional-F {}\n\n'.format(phase)
    text += 'Status: {}. Functional B8/ACC32 MODEL; native LP6/HBM latency OPEN.\n\n'.format(counts['status'])
    text += 'Raw integer outputs before bias/scale/requantization. Probability is per active ACC32 bit/update.\n'
    text += 'H0 is counted once; p and L reuse paired trials. F0 controls and nonzero-F draws are separate.\n'
    text += 'Conditional weighted probability intervals include simultaneous-F coverage and omitted tail. '
    text += 'Means are arithmetic Monte Carlo estimates with a tail-only envelope, not sampling confidence bounds.\n\n'
    text += '|g|L|MAC work/M0|normal checks|worst 1% quality failure at p=1e-9|worst DUE|Pareto|\n|---|---|---|---|---|---|---|\n'
    for r in frontier:
        text += '|{g}|{L}|{MAC_ratio:.5f}|{normal_checks}|{worst_mode_quality_failure:.8g}|{worst_mode_DUE:.8g}|{pareto}|\n'.format(**r)
    text += '\nSee summary.csv, stratum_stats.csv, per_module_F.csv and per_role_F.csv. '
    text += 'Missing/NOT_RUN cells remain in the preregistered job plan; PARTIAL reports are not final confirmation.\n'
    (output/'REPORT.md').write_text(text)
    if complete and frontier:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for g in sorted({r['g'] for r in frontier}):
            panel = sorted([r for r in frontier if r['g'] == g], key=lambda r:r['L'])
            axes[0].plot([r['L'] for r in panel], [r['worst_mode_quality_failure'] for r in panel], marker='o', label='g='+str(g))
            axes[1].plot([r['normal_checks'] for r in panel], [r['worst_mode_DUE'] for r in panel], marker='o', label='g='+str(g))
        axes[0].set_xscale('log', base=2)
        axes[0].set_xlabel('Checkpoint interval L')
        axes[0].set_ylabel('Worst-mode Pr(relative L2 > 1%)')
        axes[1].set_xscale('log')
        axes[1].set_xlabel('Normal checks per GEMV')
        axes[1].set_ylabel('Worst-mode Pr(any DUE)')
        for ax in axes:
            ax.legend()
            ax.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(str(output/'quality_cost.png'), dpi=160)
        plt.close(fig)
        fig, ax = plt.subplots(figsize=(8, 4))
        pairs = sorted({(r['g'], r['L']) for r in rows if r['policy'] == 'M2'})
        for g, L in pairs:
            if len(pairs) > 3 and L not in (64, 512, 4096):
                continue
            rates = []
            for p in PS:
                panel = [r for r in rows if r['g'] == g and r['L'] == L and r['p_eff'] == p and r['policy'] == 'M2']
                rates.append(max(r['due_covered_estimate'] for r in panel))
            ax.plot(list(map(float, PS)), rates, marker='o', label='g{} L{}'.format(g, L))
        ax.set_xscale('log')
        ax.set_xlabel('Candidate bit-flip probability per active ACC32 update')
        ax.set_ylabel('Worst-mode Pr(any DUE)')
        ax.legend(fontsize=7, ncol=3)
        fig.tight_layout()
        fig.savefig(str(output/'peff_curves.png'), dpi=160)
        plt.close(fig)
        g_values = sorted({r['g'] for r in frontier})
        l_values = sorted({r['L'] for r in frontier})
        grid = np.full((len(g_values), len(l_values)), np.nan)
        for r in frontier:
            grid[g_values.index(r['g']), l_values.index(r['L'])] = r['worst_mode_quality_failure']
        fig, ax = plt.subplots(figsize=(8, 3))
        picture = ax.imshow(grid, aspect='auto')
        ax.set_xticks(range(len(l_values)))
        ax.set_xticklabels(l_values)
        ax.set_yticks(range(len(g_values)))
        ax.set_yticklabels(g_values)
        ax.set_xlabel('L')
        ax.set_ylabel('DATA group size g')
        fig.colorbar(picture, ax=ax, label='Worst-mode Pr(relative L2 > 1%), p=1e-9')
        fig.tight_layout()
        fig.savefig(str(output/'gL_heatmap.png'), dpi=160)
        plt.close(fig)
    # Hash after REPORT.md/figure creation; all output receipts describe final bytes.
    counts['report_sha256'] = {p.name:sha_file(p) for p in output.iterdir() if p.is_file() and p.name != 'REPORT_RECEIPT.json'}
    atomic(output/'REPORT_RECEIPT.json', counts)
    return frontier, counts


def select_finalists(frontier):
    pool = [r for r in frontier if r['pareto']]
    assert pool
    low = min(pool, key=lambda r:(r['MAC_ratio'], r['normal_checks'], r['worst_mode_quality_failure'], r['g'], r['L']))
    high = min(pool, key=lambda r:(r['worst_mode_quality_failure'], r['worst_mode_DUE'], r['MAC_ratio'], r['normal_checks'], r['g'], r['L']))
    fields = ('MAC_ratio', 'normal_checks', 'worst_mode_quality_failure', 'worst_mode_DUE')
    limits = {k:(min(r[k] for r in pool), max(r[k] for r in pool)) for k in fields}
    def score(row):
        return sum((row[k]-lo)/(hi-lo) if hi > lo else 0 for k, (lo, hi) in limits.items())
    balanced = min(pool, key=lambda r:(score(r), r['g'], r['L']))
    selected = []
    for name, row in [('low_work', low), ('high_quality', high), ('balanced', balanced)]:
        if not any((r['g'], r['L']) == (row['g'], row['L']) for r in selected):
            selected.append(dict(g=row['g'], L=row['L'], reason=name, discovery_metrics=row))
    return selected
