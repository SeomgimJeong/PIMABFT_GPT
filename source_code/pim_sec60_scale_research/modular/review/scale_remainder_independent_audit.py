#!/usr/bin/env python3
"""Independent bounded audit of the synthetic L16 remainder-correlation gap.

Expected results use this file's encoder and direct 64-location equations.
The primary gap script and its oracle are not imported. Existing certificate
and decoder imports are comparison targets only. Large classified counts are
analytical counts, not claims of executed decoder calls.
"""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
import scale_byte_certificate as implementation
import scale_joint_certificate as joint

P = 63157
INT8 = range(-128, 128)
MIN32, MAX32 = -(1 << 31), (1 << 31)-1


def metadata(row):
    return (sum(min(-128*c, 127*c) for c in row),
            sum(max(-128*c, 127*c) for c in row),
            math.gcd(*row))


def valid(value, meta):
    lo, hi, divisor = meta
    return lo <= value <= hi and (value % divisor == 0 if divisor else value == 0)


def digits(value):
    answer = []
    for _ in range(2):
        remainder = value % 256
        signed = remainder if remainder < 128 else remainder-256
        answer.append(signed)
        value = (value-signed)//256
    assert value == 0
    return answer


def fixture(sign, remainder_scale=129):
    w = [[0]*16 for _ in range(60)]
    scales = [[0, 0] for _ in range(60)]
    w[0][0], w[0][1], w[0][8] = 127, 126, 1
    scales[0] = [1, remainder_scale]
    signs = [1, -1]*30
    signs[0] = sign
    return dict(weights=w, scales=scales, signs=signs, block_size=8)


def encode(trace):
    """Rebuild DATA, signed CHECK bytes, and normal range/GCD from W/S."""
    signs = trace['signs']
    slopes = [m*s for m in range(1, 31) for s in (1, -1)]
    data = [[w*trace['scales'][i][j//8] for j, w in enumerate(row)]
            for i, row in enumerate(trace['weights'])]
    checks = [[] for _ in range(4)]
    for column in zip(*data):
        exact = sum(s*c for s, c in zip(signs, column))
        weighted = sum(s*t*c for s, t, c in zip(signs, slopes, column))
        residue = weighted % P
        while residue > -32896+P-1:
            residue -= P
        while residue < -32896:
            residue += P
        for row, byte in zip(checks, digits(exact)+digits(residue)):
            row.append(byte)
    dm, cm = list(map(metadata, data)), list(map(metadata, checks))
    assert all(MIN32 <= lo <= hi <= MAX32 for lo, hi, _ in dm+cm)
    return data, checks, signs, slopes, 2, dm, cm


def words(encoded, activation):
    return [sum(c*x for c, x in zip(row, activation))
            for row in encoded[0]+encoded[1]]


def oracle(received, encoded):
    """Solve each physical single-unknown hypothesis from defining equations.

    For a nonzero DATA fault, the exact equation is nonzero. Thus a location
    absent from that equation (modular CHECK2/3) cannot solve it. All other
    locations have exactly one rational candidate; require integrality,
    the modular equation, and every unchanged/replaced word's range/GCD.
    """
    _, _, signs, slopes, _, dm, cm = encoded
    meta = dm+cm
    exact_coeff = signs+[-1, -256, 0, 0]
    modular_coeff = [s*t for s, t in zip(signs, slopes)]+[0, 0, -1, -256]
    exact = sum(c*y for c, y in zip(exact_coeff, received))
    modular = sum(c*y for c, y in zip(modular_coeff, received))
    assert exact != 0
    bad = {i for i, (y, m) in enumerate(zip(received, meta)) if not valid(y, m)}
    outputs, roles, rejected = set(), [], Counter()
    for location in range(64):
        if bad-{location}:
            rejected['unchanged_word_invalid'] += 1
            continue
        coefficient = exact_coeff[location]
        residual = exact-coefficient*received[location]
        if coefficient == 0:
            assert residual != 0
            rejected['unchangeable_exact_equation'] += 1
            continue
        if (-residual) % coefficient:
            rejected['nonintegral_exact_solution'] += 1
            continue
        candidate = (-residual)//coefficient
        if (modular+modular_coeff[location]*(candidate-received[location])) % P:
            rejected['modular_equation'] += 1
            continue
        if not valid(candidate, meta[location]):
            rejected['replacement_range_or_gcd'] += 1
            continue
        repaired = received.copy()
        repaired[location] = candidate
        assert sum(c*y for c, y in zip(exact_coeff, repaired)) == 0
        assert sum(c*y for c, y in zip(modular_coeff, repaired)) % P == 0
        assert all(valid(y, m) for y, m in zip(repaired, meta))
        outputs.add(tuple(repaired[:60]))
        roles.append(location)
    assert len(roles)+sum(rejected.values()) == 64
    return outputs, roles, rejected


def check_event(encoded, remainder_scale, a, b, z, block, new, counts, expected_due=False):
    activation = [a, b]+[0]*6+[z]+[0]*7
    clean = words(encoded, activation)
    dot = 127*a+126*b if block == 0 else z
    old = 1 if block == 0 else remainder_scale
    error = (new-old)*dot
    received = clean.copy()
    received[0] += error
    assert all(MIN32 <= value <= MAX32 for value in received)
    if error == 0:
        assert received == clean
        assert implementation.physical_candidates(received, encoded, P) == {tuple(clean[:60])}
        counts['zero_error_helper_controls'] += 1
        return None
    expected, roles, rejected = oracle(received, encoded)
    assert tuple(clean[:60]) in expected
    assert roles == ([0, 60] if expected_due else [0])
    assert len(expected) == (2 if expected_due else 1)
    assert implementation.physical_candidates(received, encoded, P) == expected
    counts['nonzero_direct_64_location_calls'] += 1
    counts['nonzero_existing_helper_comparisons'] += 1
    counts['DUE' if expected_due else 'CORRECTED'] += 1
    counts['blind_calls' if error % P == 0 else 'nonblind_calls'] += 1
    return clean, received, roles, rejected


def classify():
    blind, critical = [], []
    zero = 0
    for a, b in itertools.product(INT8, repeat=2):
        u = 127*a+126*b
        zero += u == 0
        if u and u % 461 == 0:
            blind.append((a, b, u))
            if abs(u) == 461:
                critical.append([a, b, u])
    periods0 = {new: P//math.gcd(P, abs(new-1)) for new in range(256) if new != 1}
    periods1 = {new: P//math.gcd(P, abs(new-129)) for new in range(256) if new != 129}
    assert P == 137*461
    assert {new: q for new, q in periods0.items() if q != P} == {138: 461}
    assert set(periods1.values()) == {P}
    assert zero == 3 and len(blind) == 142 and len(critical) == 4
    assert all(0 < abs(u//461) <= 70 for _, _, u in blind)
    active_nonzero = (256**2-zero)*256*255 + 256**2*255*255
    active_zero = zero*256*255 + 256**2*255
    inactive_zero = 118*256**3*255
    total = 120*256**3*255
    assert active_nonzero+active_zero+inactive_zero == total
    return blind, dict(support_assignments_enumerated=256**2,
        zero_dot_support_assignments=zero, blind_support_assignments=len(blind),
        critical_support_assignments=critical,
        effective_activations=256**3, full_activation_dimension=16,
        changed_byte_events_all_120_positions_per_sign=total,
        nonzero_changed_byte_events_per_sign=active_nonzero,
        zero_error_active_position_events_per_sign=active_zero,
        zero_error_inactive_position_events_per_sign=inactive_zero,
        blind_events_per_sign=len(blind)*256,
        nonblind_theorem_events_per_sign=active_nonzero-len(blind)*256,
        bit_fault_blind_events=0, classified_counts_are_not_decoder_calls=True)


def audit_sign(sign, blind, classification):
    trace = fixture(sign)
    encoded = encode(trace)
    assert encoded == implementation.validate_trace(trace, P)
    data, checks, _, slopes, _, dm, cm = encoded
    assert data[0] == [127, 126]+[0]*6+[129]+[0]*7
    assert checks[0] == [sign*127, sign*126]+[0]*6+[-sign*127]+[0]*7
    assert checks[1] == [0]*8+[sign]+[0]*7
    assert checks[2:] == checks[:2]
    assert dm[0] == (-48896, 48514, 1)
    assert cm[0][1]-cm[0][0] == 96900
    assert all(m == (0, 0, 0) for m in dm[1:])
    assert all(c == 0 for row in data+checks for j, c in enumerate(row) if j not in (0, 1, 8))
    assert all(math.gcd(t, P) == 1 for t in slopes)
    assert all(math.gcd(a-b, P) == 1 for i, a in enumerate(slopes) for b in slopes[i+1:])

    result = joint.certify_trace(trace)
    assert result['status'] == 'NO_CERTIFICATE' and result['failed_blocks'] == 1
    assert result['first_failures'][0]['basis'] == 'joint_projection_unresolved'
    assert result['first_failures'][0]['witness'] == dict(block_dot=-461,
        replacement_scale=138, error=-P, possible_competitors=['CHECK0'], is_full_DUE_witness=False)
    counters = result['counts']
    assert counters['slice_prefix_trials'] == 256 and counters['slice_solutions'] == 2
    assert counters['remainder_exact_bitsets'] == 1 and counters['remainder_bitset_span_sum'] == 256
    assert not counters.get('slice_budget_refusals', 0)
    assert not counters.get('remainder_interval_fallbacks', 0)
    assert implementation.certify_trace(trace, P, 'scale_bit')['status'] == 'CERTIFIED'
    assert 138 not in [1 ^ (1 << bit) for bit in range(8)]

    projections = []
    for u in (-461, 461):
        target = [z for z in INT8 if valid(138*u+129*z, dm[0])]
        rival = [z for z in INT8 if valid(sign*(138*u-127*z), cm[0])]
        assert target and rival and set(target).isdisjoint(rival)
        assert (target[0], target[-1], rival[0], rival[-1]) == (
            (115, 127, -128, -119) if u < 0 else (-128, -118, 120, 127))
        projections.append(dict(dot=u, target_valid_z=[target[0], target[-1]],
                                check0_valid_z=[rival[0], rival[-1]], common_z=[]))

    counts, rejections = Counter(), Counter()
    for a, b, u in blind:
        k = u//461
        assert (P*k) % 256 != 0
        if abs(k) >= 2:
            assert abs(P*k) > cm[0][1]-cm[0][0]
        for z in INT8:
            event = check_event(encoded, 129, a, b, z, 0, 138, counts)
            rejections.update(event[3])
    assert counts['blind_calls'] == classification['blind_events_per_sign'] == 36352

    # Different directed controls from the primary: every byte on both active
    # blocks at each critical support solution and each projection boundary,
    # plus extrema and all three zero-support solutions.
    supports = [(a, b) for a, b, _ in classification['critical_support_assignments']]
    supports += [(-128, -128), (127, 127), (0, 0), (126, -127), (-126, 127)]
    controls = Counter()
    for a, b in supports:
        for z in (-128, -119, -118, 0, 114, 115, 119, 120, 127):
            for block in (0, 1):
                for new in range(256):
                    check_event(encoded, 129, a, b, z, block, new, controls)
    assert controls['nonblind_calls'] > 0 and controls['DUE'] == 0
    return dict(packing_sign=sign, normal_DATA0_metadata=dm[0], CHECK_metadata=cm,
        joint_certificate=result, exact_projection_intervals=projections,
        exhaustive_blind_calls=dict(counts), exhaustive_blind_role_rejections=dict(rejections),
        directed_every_byte_controls=dict(controls))


def controls():
    due = []
    for sign in (1, -1):
        encoded = encode(fixture(sign, 127))
        assert encoded == implementation.validate_trace(fixture(sign, 127), P)
        counts = Counter()
        clean, received, roles, _ = check_event(encoded, 127, -43, 47, -128, 0, 138, counts, True)
        assert (clean[0], received[0]) == (-15795, 47362)
        assert joint.certify_trace(fixture(sign, 127))['status'] == 'NO_CERTIFICATE'
        due.append(dict(sign=sign, golden_DATA0=clean[0], received_DATA0=received[0],
            CHECK0_before=clean[60], CHECK0_alternative=clean[60]+sign*P,
            surviving_locations=roles, counters=dict(counts)))
    fallback = joint.certify_trace(fixture(1), max_remainder_span=0)
    refusal = joint.certify_trace(fixture(1), max_trials_per_slice=255)
    assert fallback['status'] == refusal['status'] == 'NO_CERTIFICATE'
    assert fallback['first_failures'][0]['basis'] == 'joint_projection_unresolved'
    assert fallback['counts']['remainder_interval_fallbacks'] == 1
    assert refusal['first_failures'][0]['basis'] == 'joint_resource_limit'
    assert refusal['counts']['slice_budget_refusals'] == 1
    return dict(nearby_S127_DUE=due, forced_fallback=fallback, forced_refusal=refusal)


def bounds():
    # Linear forms over the complete INT8 cube attain extrema at corners.
    normal = metadata([127, 126, 129])[:2]
    faulty0 = metadata([255*127, 255*126, 129])[:2]
    faulty1 = metadata([127, 126, 255])[:2]
    error_bound = 254*128*(127+126)
    physical_bound = max(map(abs, faulty0+faulty1))
    # At most two DATA words are nonzero in any one-location hypothesis.
    # Their absolute sum is <= faulty DATA bound + maximum error. The
    # modular slope is at most 30. CHECK weighted sum is <=48513+256*128.
    decoder_abs_sum_bound = 30*(physical_bound+error_bound)+48513+256*128
    assert normal == (-48896, 48514)
    assert faulty0 == (-8274432, 8209788)
    assert faulty1 == (-65024, 64516)
    assert decoder_abs_sum_bound < MAX32
    return dict(normal_DATA0=normal, all_block0_replacements_DATA0=faulty0,
        all_block1_replacements_DATA0=faulty1, max_absolute_error=error_bound,
        conservative_decoder_equation_and_prefix_abs_bound=decoder_abs_sum_bound,
        signed32_max=MAX32, all_physical_MAC_and_decoder_prefix_sums_fit_signed32=True)


def main():
    blind, classification = classify()
    cases = [audit_sign(sign, blind, classification) for sign in (1, -1)]
    control_result = controls()
    primary_path = ROOT/'scale_remainder_gap_results.json'
    primary = json.loads(primary_path.read_text())
    assert primary['status'] == 'PASS'
    saved_trace = json.loads((ROOT/'scale_remainder_gap_trace.json').read_text())
    assert {key: saved_trace[key] for key in fixture(1)} == fixture(1)
    assert hashlib.sha256((ROOT/'scale_remainder_gap_trace.json').read_bytes()).hexdigest() == primary['synthetic_input_sha256']
    expected_counts = dict(enumerated_support_assignments=65536,
        zero_dot_support_assignments=3, blind_support_assignments=142,
        critical_support_assignments=4, width_excluded_support_assignments=138,
        nonmasked_changed_bytes_classified_per_sign=classification['nonzero_changed_byte_events_per_sign'],
        blind_events_classified_per_sign=36352,
        nonblind_theorem_cases_per_sign=classification['nonblind_theorem_events_per_sign'],
        masked_changed_bytes_per_sign=classification['zero_error_active_position_events_per_sign'])
    assert primary['support_classification'] == expected_counts
    for primary_case, case in zip(primary['cases'], cases):
        assert primary_case['joint_certificate'] == case['joint_certificate']
        assert primary_case['blind_events']['nonmasked_events'] == 36352
        assert primary_case['directed_every_byte_controls']['nonmasked_events'] == 3315
        assert primary_case['directed_every_byte_controls']['masked_or_unchanged_controls'] == 781
    assert primary['executed_event_accounting']['nonmasked_events'] == 79336
    assert primary['executed_event_accounting']['CORRECTED'] == 79334
    assert primary['executed_event_accounting']['DUE'] == 2
    for name, digest in primary['source_sha256'].items():
        path = HERE.parent/name if name == 'scale_pruning_independent_audit.py' else ROOT/name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    paths = [HERE, ROOT/'scale_remainder_gap.py', primary_path,
             ROOT/'scale_remainder_gap_trace.json', ROOT/'scale_remainder_gap.md',
             Path(implementation.__file__), Path(joint.__file__),
             ROOT/'scale_pruning_certificate.py', ROOT/'acc_update_certificate.py',
             HERE.parent/'scale_pruning_independent_audit.py']
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    totals = Counter()
    for case in cases:
        totals.update(case['exhaustive_blind_calls'])
        totals.update(case['directed_every_byte_controls'])
    for item in control_result['nearby_S127_DUE']:
        totals.update(item['counters'])
    result = dict(status='PASS', reviewed_source_main=primary['source_main'],
        independence='Fresh in-file encoder/metadata/direct equations; primary gap/oracle not imported; existing code compared only.',
        classification=classification, cases=cases, controls=control_result,
        overflow_bounds=bounds(), actual_executed_calls=dict(totals),
        primary_saved_result_matches=True, source_and_input_sha256=hashes,
        actual_trace_runs=0, additional_runtime_decoder_operations=0,
        additional_PIM_MAC_rounds=0, python=platform.python_version())
    HERE.with_suffix('.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(status='PASS', actual_executed_calls=dict(totals),
                          classification=classification), indent=2))


if __name__ == '__main__':
    main()
