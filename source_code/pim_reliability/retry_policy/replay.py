"""Paired extension of the audited PIM SECDED campaign to a second retry."""
from collections import Counter
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
LEGACY = ROOT.parent / '2026-11-08_pim_secded_retry'
sys.path.insert(0, str(LEGACY))
import run as previous

base = previous.base
POLICY = 'SECDED_RETRY_TWICE'
SECOND_SEED = 'pim_secded_retry_20261109_attempt2_v1'
SECOND_METRICS = ('retry2_triggered', 'retry2_group_segments', 'retry2_waves',
                  'retry2_group_mac_updates', 'retry2_wave_mac_updates', 'final_due_group_segments')


def sampled_sites(namespace, key, exposure, count):
    seed = int(base.sha_bytes('|'.join(map(str, (namespace,) + key)).encode())[:32], 16)
    return sorted(random.Random(seed).sample(range(exposure), count))


def outcomes(states, delta, gold_norm):
    due = sum(state >= 2 for state in states)
    result = Counter(previous.classify(delta, due, gold_norm))
    result.update(retry_due_group_segments=due, retry_successful_group_segments=len(states) - due,
                  retry_corrected_group_segments=states.count(1))
    return result


def weighted_add(totals, values, weight):
    for metric, value in values.items():
        totals[metric] += weight * value


def second_issue(unresolved, g, L, sites_per_checkpoint):
    groups = (4096 + g - 1) // g
    per_wave = 64 // (g + 3)
    waves = {(group // per_wave, segment) for group, segment, _, _ in unresolved}
    wave_groups = sum(min(per_wave, groups - wave * per_wave) for wave, _ in waves)
    updates = sites_per_checkpoint // 32
    count = len(unresolved)
    return dict(retry2_triggered=1, retry2_group_segments=count, retry2_waves=len(waves),
                retry2_group_mac_updates=count * updates, retry2_wave_mac_updates=wave_groups * updates,
                retry_group_segments=count, retry_waves=len(waves),
                retry_group_acc_resets=count, retry_group_rechecks=count,
                retry_group_capture_bits=count * sites_per_checkpoint // (L // 8),
                retry_group_mac_updates=count * updates, retry_wave_mac_updates=wave_groups * updates)


def second_retry(query, key, L, mode, lane, unresolved, repaired, sites_per_checkpoint,
                 g, gold_norm):
    exposed = len(unresolved) * sites_per_checkpoint
    weights = {p: previous.retry_weights(exposed, p) for p in base.PS}
    results = {p: Counter() for p in base.PS}
    for count in range(max(len(w[0]) for w in weights.values())):
        repeats = previous.CONFIG['retry_nonzero_draws_per_first_trial_per_F'] if count else 1
        totals = Counter()
        for rep in range(repeats):
            sites = sampled_sites(SECOND_SEED, key + (count, rep), exposed, count)
            states, delta = previous.retry_once(query, L, mode, lane, unresolved, repaired,
                                                sites, sites_per_checkpoint, g)
            result = outcomes(states, delta, gold_norm)
            result['final_due_group_segments'] = result['retry_due_group_segments']
            totals.update(result)
        for p, (probabilities, _) in weights.items():
            if count < len(probabilities):
                weighted_add(results[p], totals, probabilities[count] / repeats)
    issue = second_issue(unresolved, g, L, sites_per_checkpoint)
    for p, result in results.items():
        result.update(issue)
        result['retry_omitted_tail'] = weights[p][1]
    return results


def replay(query, row, draw, gold_norm):
    first_retry = row['estimates']['SECDED_RETRY_ONCE']
    failed = row['first_failed']
    if not failed:
        return first_retry
    g, L, lane = row['g'], row['L'], row['hard_lane']
    mode = base.MODES.index(row['mode'])
    first = query('first', L, mode, lane, *draw['soft_sites'])
    if first['failed'] != failed or first['corrected'] != row['first_corrected']:
        raise RuntimeError('initial checkpoint replay mismatch: ' + row['draw_key'])
    exposed = row['retry_exposed_sites']
    sites_per_checkpoint = exposed // len(failed)
    weights = {p: previous.retry_weights(exposed, p) for p in base.PS}
    results = {}
    for p, metrics in first_retry.items():
        # These issue costs are incurred before observing the first retry's outcome.
        results[p] = Counter({m: metrics[m] for m in previous.COST_METRICS[:-3] + ('first_due',)})
        results[p]['retry_omitted_tail'] = weights[p][1]
    for stratum in row['retry_strata']:
        count, repeats = stratum['F'], stratum['n']
        parity = Counter()
        for rep in range(repeats):
            key = (row['draw_key'], L, mode, count, rep)
            sites = sampled_sites(previous.CONFIG['retry_seed_namespace'], key, exposed, count)
            states, repaired = previous.retry_once(query, L, mode, lane, failed, first['delta'],
                                                   sites, sites_per_checkpoint, g)
            first_result = outcomes(states, repaired, gold_norm)
            parity.update(first_result)
            unresolved = [checkpoint for checkpoint, state in zip(failed, states) if state >= 2]
            if unresolved:
                # The retry kernel kept the original delta of each unresolved checkpoint.
                # Replacing only those deltas preserves all previously accepted contributions.
                branches = second_retry(query, key, L, mode, lane, unresolved, repaired,
                                        sites_per_checkpoint, g, gold_norm)
            else:
                branches = {p: Counter(first_result) for p in base.PS}
            for p, (probabilities, _) in weights.items():
                if count >= len(probabilities):
                    continue
                branch = branches[p]
                if unresolved:
                    for metric in previous.COST_METRICS[-3:]:
                        branch[metric] += first_result[metric]
                    for scope in ('group', 'wave'):
                        metric = 'retry_' + scope + '_mac_updates'
                        extra = branch[metric]
                        branch[metric + '_squared'] = 2 * first_retry[p][metric] * extra + extra**2
                weighted_add(results[p], branch, probabilities[count] / repeats)
        if dict(parity) != stratum['sums']:
            raise RuntimeError('published first-retry stratum mismatch: ' + row['draw_key'])
    for result in results.values():
        mass = sum(result[m] for m in ('final_due', 'accepted_exact', 'wrong_accepted',
                                       'retry_omitted_tail'))
        if not math.isclose(mass, 1.0, rel_tol=0, abs_tol=1e-12):
            raise RuntimeError('nested retry probability mass mismatch')
    return results
