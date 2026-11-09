#!/usr/bin/env python3
"""Generate a static PIM experiment request. Never launches fault/native jobs."""
import argparse
import csv
from decimal import Decimal, localcontext
import hashlib
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dump_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def binomial_strata(E, p, tolerance):
    """Stable near-one F0 and tiny tails; returned weights are MODEL only."""
    with localcontext() as ctx:
        ctx.prec = 60
        probability = Decimal(str(p))
        weight = (Decimal(E) * (1 - probability).ln()).exp()
        weights = [weight]
        cumulative = weight
        F = 0
        while 1 - cumulative > Decimal(str(tolerance)):
            F += 1
            if F > E or F > 128:
                raise ValueError('Unexpected stratum count; review probability unit')
            weight *= Decimal(E - F + 1) * probability / (Decimal(F) * (1 - probability))
            weights.append(weight)
            cumulative += weight
        tail = max(Decimal(0), 1 - cumulative)
        return [str(w) for w in weights], str(tail)


def determinant(a, b, c):
    return (a[0] * (b[1]*c[2] - b[2]*c[1])
            - b[0] * (a[1]*c[2] - a[2]*c[1])
            + c[0] * (a[1]*b[2] - a[2]*b[1]))


def generate(config_path, output):
    c = json.loads(config_path.read_text())
    codes = json.loads((config_path.parent / c['code']['catalog']).read_text())['codes']
    grid = c['grid']['main']
    assert grid['g'] == [13, 29, 61]
    assert grid['L'] == [64, 128, 256, 512, 1024, 2048, 4096]
    assert grid['p_eff'] == [1e-12, 1e-11, 1e-10, 1e-9]
    assert c['grid']['gate_p_eff'] == 0
    assert c['workload']['M'] == c['workload']['N'] == 4096
    assert c['execution_model']['B'] == 8
    assert c['faults']['p_eff']['unit'] == 'per_bit_after_each_active_ACC32_update'
    assert c['inputs']['primary'] == 'REAL_OPT67B_W8A8_DECODE'
    assert c['inputs']['vectors_per_module'] == 1000
    assert c['inputs']['split_unit'] == 'prompt_id'
    assert c['inputs']['discovery_prompts'] + c['inputs']['confirmation_prompts'] == 32
    assert c['code']['r'] == 3 and c['code']['primary_lowering'] == 'base128_signed8'
    assert c['checkpoint']['policy'] == 'independent_reset_segments_then_trusted_external_merge'
    assert not c['execution_authorized']  # This publication task never launches a campaign.
    assert c['publication']['github_write_authorized']
    modes = c['faults']['hard']['modes']
    assert len(set(modes)) == 5
    output.mkdir(parents=True, exist_ok=True)
    nominal, families, gates, jobs, exposures, probability_rows = [], [], [], [], [], []
    triple_count = owner_count = 0
    for g in grid['g']:
        code = codes[str(g)]
        K, hs = code['K'], code['base128_limb_counts']
        assert K[0] == [1] * g and all(len(row) == g for row in K)
        assert hashlib.sha256(json.dumps(K, separators=(',', ':')).encode()).hexdigest() == code['K_sha256']
        assert hs == [max(1, math.ceil((bits-1)/7)) for bits in code['source_bits']]
        H = list(zip(*K)) + [(-1, 0, 0), (0, -1, 0), (0, 0, -1)]
        for columns in itertools.combinations(H, 3):
            assert determinant(*columns) != 0
            triple_count += 1
        groups = math.ceil(4096 / g)
        slots = 4 * math.ceil((g+3)/4)
        parallel = 64 // slots
        assert parallel * (g+3) == 64
        for group in range(groups):
            owners = [(group % parallel)*slots+role for role in range(g+3)]
            assert len(set(owners)) == g+3 and all(0 <= lane < 64 for lane in owners)
            owner_count += 1
        data_updates = groups*g*512
        check_updates = groups*sum(hs)*512
        E = 32*(data_updates+check_updates)
        widths = [32+7*(h-1)+int(h>1) for h in hs]
        maxF = 0
        for p in grid['p_eff']:
            weights, tail = binomial_strata(E, p, c['sampling']['tail_mass_limit'])
            maxF = max(maxF, len(weights)-1)
            assert Decimal(tail) <= Decimal(str(c['sampling']['tail_mass_limit']))
            for F, weight in enumerate(weights):
                probability_rows.append(dict(g=g, p_eff=p, issued_bit_sites=E, F=F,
                    binomial_weight=weight, Fmax=len(weights)-1, omitted_tail=tail,
                    weight_type='MODEL_NOT_OBSERVED', F0_policy='proof_plus_separate_p0_gate'))
        exposures.append(dict(g=g, groups=groups, tail_actual=4096 % g or g,
            slots_per_group=slots, groups_per_wave_MODEL=parallel, active_lanes=64,
            DATA_updates=data_updates, CHECK_limb_updates=check_updates, bit_sites=E,
            CHECK_limbs='/'.join(map(str, hs)), CHECK_transport_bits='/'.join(map(str, widths)),
            R_native_limb_bytes=groups*4096*sum(hs),
            capture_raw_bits_per_full_tuple=32*(g+sum(hs)),
            assembled_tuple_bits=32*g+sum(widths),
            MAC_work_ratio_to_M0=(data_updates+check_updates)/(4096*512),
            max_F_across_requested_p=maxF, K_sha256=code['K_sha256']))
        for L in grid['L']:
            assert L > 32 and L % 8 == 0 and 4096 % L == 0
            for Hcase in ['H0', 'H1']:
                for mode in (['none'] if Hcase == 'H0' else modes):
                    common = dict(g=g, L=L, H=Hcase, hard_mode=mode,
                        normal_checks=groups*(4096//L), bit_sites=E,
                        external_merge_terms=4096*(4096//L),
                        tail_policy='issued_full_g_zero_padding',
                        status='REQUESTED_NOT_RUN')
                    gates.append(dict(**common, p_eff=0, minimum_real_inputs=6,
                        hard_lane_sites=(1 if Hcase == 'H0' else 64),
                        proof_required='H3_rank_owner_q1_width_reset_limb_state'))
                    for F in range(1, maxF+1):
                        jobs.append(dict(**common, F=F,
                            discovery_trials=c['sampling']['discovery_trials_per_nonzero_F_family'],
                            count_unit='unique_conditional_trial_NOT_per_p',
                            lane_distribution=('none' if Hcase == 'H0' else 'uniform64_active'),
                            input_cohort='discovery8prompts', pairing='shared_H0_and_L_within_g'))
                    for p in grid['p_eff']:
                        families.append(dict(**common, p_eff=p,
                            sampler='conditional_F_with_probability_weights',
                            H0_reuse='count_once_across5_H1modes'))
                for p in grid['p_eff']:
                    nominal.append(dict(g=g, L=L, H=Hcase, p_eff=p,
                        normal_checks=groups*(4096//L), bit_sites=E, status='REQUESTED_NOT_RUN'))
    assert len(nominal) == 168 and len(families) == 504 and len(gates) == 126
    assert len({(r['g'],r['L'],r['H'],r['hard_mode'],r['F']) for r in jobs}) == len(jobs)
    for name, rows in [('nominal_grid.csv', nominal), ('mode_families.csv', families),
                       ('p0_gate_grid.csv', gates), ('conditional_jobs.csv', jobs),
                       ('exposure_and_mapping.csv', exposures), ('probability_weights.csv', probability_rows)]:
        dump_csv(output/name, rows)
    receipt = dict(status='PASS_STATIC_REQUEST_ONLY', experiment_id=c['experiment_id'],
        main_nominal_conditions=len(nominal), main_mode_families=len(families),
        p0_gate_families=len(gates), exact_H3_determinants_checked=triple_count,
        groups_with_injective_role_ownership_checked=owner_count,
        discovery_conditional_job_families=len(jobs),
        proposed_unique_discovery_trials=sum(r['discovery_trials'] for r in jobs),
        real_WX_loaded_in_this_validation=False, new_fault_trials=0,
        native_runs=0, GPU_runs=0, server_runs=0,
        config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),
        warning='Counts and probability weights are a plan; no correction outcome is measured.')
    (output/'PLAN_VALIDATION.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT/'config.json')
    parser.add_argument('--output', type=Path, default=ROOT/'generated')
    args = parser.parse_args()
    generate(args.config, args.output)
