#!/usr/bin/env python3
"""Synthetic strict target/rival remainder-correlation gap; no decoder change.

All-activation proof uses exhaustive two-coordinate support classification,
every blind event including every remainder activation, and the existing
nonblind unit-slope theorem. Large classified totals are NOT decoder calls.
"""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import platform
import sys

import scale_byte_certificate as base
import scale_joint_certificate as joint
import scale_pruning_certificate as coarse

sys.path.insert(0, str(Path(__file__).resolve().parent / 'review'))
import scale_pruning_independent_audit as physical_oracle

encode, candidates = physical_oracle.encode, physical_oracle.candidates

P = 63157
SOURCE_MAIN = '3203cdb2487e40731d0a469549b1987fd56cc53d'


def fixture(sign=1, remainder_scale=129):
    """One active DATA row; all values are synthetic, explicitly supplied."""
    assert sign in (-1, 1) and remainder_scale in (127, 129)
    trace = {'weights': [[0]*16 for _ in range(60)],
             'scales': [[0, 0] for _ in range(60)],
             'block_size': 8, 'signs': [1, -1]*30}
    trace['weights'][0][0:2] = [127, 126]
    trace['weights'][0][8] = 1
    trace['scales'][0] = [1, remainder_scale]
    trace['signs'][0] = sign
    return trace


def permitted(value, metadata):
    lo, hi, gcd = metadata
    return lo <= value <= hi and (value % gcd == 0 if gcd else value == 0)


def support_classification():
    counts = Counter()
    blind = []
    for a, b in itertools.product(range(-128, 128), repeat=2):
        u = 127*a+126*b
        counts['enumerated_support_assignments'] += 1
        if u == 0:
            counts['zero_dot_support_assignments'] += 1
        elif u % 461 == 0:
            blind.append((a, b, u))
            counts['blind_support_assignments'] += 1
            counts['critical_support_assignments' if abs(u) == 461 else
                   'width_excluded_support_assignments'] += 1
    assert counts == {'enumerated_support_assignments': 65536,
                      'zero_dot_support_assignments': 3,
                      'blind_support_assignments': 142,
                      'critical_support_assignments': 4,
                      'width_excluded_support_assignments': 138}
    assert base.replacement_classes(1, P, 'scale_byte') == {63157: 0, 461: 138}
    assert base.replacement_classes(129, P, 'scale_byte') == {63157: 0}
    assert max(map(abs, base.reachable_dots((127, 126))[:2])) < P
    # This is an analytic count over all 256^3 effective activations and
    # 255 changed bytes at each of the TWO active block positions, per sign.
    block0 = (65536-3)*256*255
    block1 = 65536*255*255
    blind_events = len(blind)*256
    counts.update(nonmasked_changed_bytes_classified_per_sign=block0+block1,
                  blind_events_classified_per_sign=blind_events,
                  nonblind_theorem_cases_per_sign=block0+block1-blind_events,
                  masked_changed_bytes_per_sign=3*256*255+65536*255)
    return counts, blind


def physical_event(trace, encoded, a, b, z, block, new, counts):
    x = [a, b]+[0]*6+[z]+[0]*7
    rows = encoded[0]+encoded[1]
    gold = [sum(w*v for w, v in zip(row, x)) for row in rows]
    start = 8*block
    dot = sum(w*v for w, v in zip(trace['weights'][0][start:start+8], x[start:start+8]))
    error = (new-trace['scales'][0][block])*dot
    if not error:
        counts['masked_or_unchanged_controls'] += 1
        return None
    assert all(base.MIN32 <= v <= base.MAX32 for v in gold)
    observed = gold.copy(); observed[0] += error
    assert base.MIN32 <= observed[0] <= base.MAX32
    helper = base.physical_candidates(observed, encoded, P)
    answer, roles = candidates(observed, encoded, P)
    assert helper == answer and tuple(gold[:60]) in answer
    counts['nonmasked_events'] += 1
    counts['existing_helper_calls'] += 1
    counts['independent_64_location_oracle_calls'] += 1
    counts['CORRECTED' if len(answer) == 1 else 'DUE'] += 1
    return gold, observed, roles, answer


def verify_sign(sign, blind):
    trace = fixture(sign)
    encoded = base.validate_trace(trace, P)
    assert encode(trace, P) == encoded
    rows = encoded[0]+encoded[1]
    assert all(all(v == 0 for j, v in enumerate(row) if j not in (0, 1, 8))
               for row in rows+trace['weights'])
    assert all(all(v == 0 for v in row) for row in trace['weights'][1:])
    assert encoded[0][0] == [127, 126]+[0]*6+[129]+[0]*7
    assert encoded[1][0] == [sign*127, sign*126]+[0]*6+[-sign*127]+[0]*7
    assert encoded[1][1] == [0]*8+[sign]+[0]*7
    assert encoded[1][2:] == encoded[1][:2]
    assert encoded[5][0] == (-48896, 48514, 1)
    assert encoded[6][0][1]-encoded[6][0][0] == 96900
    result = joint.certify_trace(trace)
    assert result['status'] == 'NO_CERTIFICATE'
    assert result['first_failures'][0]['basis'] == 'joint_projection_unresolved'
    assert result['first_failures'][0]['witness'] == {
        'block_dot': -461, 'replacement_scale': 138, 'error': -P,
        'possible_competitors': ['CHECK0'], 'is_full_DUE_witness': False}
    assert result['counts']['slice_prefix_trials'] == 256
    assert result['counts']['remainder_exact_bitsets'] == 1
    assert result['counts'].get('slice_budget_refusals', 0) == 0
    assert result['counts'].get('remainder_interval_fallbacks', 0) == 0
    assert base.certify_trace(trace, P, 'scale_bit')['status'] == 'CERTIFIED'
    projections = []
    for u in (-461, 461):
        target = [z for z in range(-128, 128)
                  if permitted(138*u+129*z, encoded[5][0])]
        rival = [z for z in range(-128, 128)
                 if permitted(sign*(138*u-127*z), encoded[6][0])]
        assert target and rival and not set(target) & set(rival)
        assert (target, rival) == ((list(range(115, 128)), list(range(-128, -118))) if u < 0 else
                                   (list(range(-128, -117)), list(range(120, 128))))
        projections.append({'block_dot': u, 'replacement_scale': 138,
                            'target_valid_z': target, 'CHECK0_valid_z': rival,
                            'common_z': [], 'each_projection_is_exact': True})
    blind_counts = Counter()
    for a, b, u in blind:
        k = u//461
        assert k and abs(k) < 256 and (P*k) % 256 != 0
        # All 59 other DATA singleton rows and both modular CHECK rows
        # are impossible; CHECK1 cannot account for the exact syndrome.
        assert all(not coarse.shifted_overlap(P*k, m) for m in encoded[5][1:])
        if abs(k) >= 2:
            assert abs(P*k) > encoded[6][0][1]-encoded[6][0][0]
        for z in range(-128, 128):
            event = physical_event(trace, encoded, a, b, z, 0, 138, blind_counts)
            assert len(event[3]) == 1 and event[2] == [0]
    assert blind_counts['nonmasked_events'] == 36352
    assert blind_counts['DUE'] == 0
    controls = Counter()
    directed = [(-128, -128, -128), (127, 127, 127), (0, 0, 0),
                (-43, 47, -128), (-43, 47, 127), (-83, 80, -128),
                (-83, 80, 127), (126, -127, 1)]
    for a, b, z in directed:
        for block in (0, 1):
            for new in range(256):
                event = physical_event(trace, encoded, a, b, z, block, new, controls)
                if event is not None:
                    assert len(event[3]) == 1 and event[2] == [0]
    assert controls['DUE'] == 0
    return {'packing_sign': sign, 'joint_certificate': result,
            'projection_table': projections, 'blind_events': dict(blind_counts),
            'directed_every_byte_controls': dict(controls)}


def due_controls():
    results = []
    for sign in (1, -1):
        trace = fixture(sign, 127)
        encoded = base.validate_trace(trace, P)
        result = joint.certify_trace(trace)
        assert result['status'] == 'NO_CERTIFICATE'
        counts = Counter()
        gold, observed, roles, answer = physical_event(trace, encoded, -43, 47, -128, 0, 138, counts)
        assert roles == [0, 60] and len(answer) == 2
        assert (gold[0], observed[0]) == (-15795, 47362)
        results.append({'packing_sign': sign, 'remainder_scale': 127,
                        'X': [-43, 47]+[0]*6+[-128]+[0]*7,
                        'gold_DATA0': gold[0], 'received_DATA0': observed[0],
                        'normal_CHECK0': gold[60], 'alternative_CHECK0': gold[60]+sign*P,
                        'surviving_roles': roles, 'status': 'DUE',
                        'certificate_status': result['status'], 'counts': dict(counts)})
    return results


def resource_controls():
    trace = fixture()
    fallback = joint.certify_trace(trace, max_remainder_span=0)
    assert fallback['status'] == 'NO_CERTIFICATE'
    assert fallback['first_failures'][0]['basis'] == 'joint_projection_unresolved'
    refused = joint.certify_trace(trace, max_trials_per_slice=255)
    assert refused['status'] == 'NO_CERTIFICATE'
    assert refused['first_failures'][0]['basis'] == 'joint_resource_limit'
    return {'forced_interval_fallback': fallback['first_failures'][0]['basis'],
            'insufficient_support_budget': refused['first_failures'][0]['basis'],
            'main_gap_uses_default_limits_and_exact_remainder': True,
            'neither_status_is_a_DUE_proof': True}


def main():
    trace_path = Path(__file__).with_name('scale_remainder_gap_trace.json')
    saved_trace = json.loads(trace_path.read_text())
    assert all(saved_trace[key] == value for key, value in fixture().items())
    classified, blind = support_classification()
    cases = [verify_sign(sign, blind) for sign in (1, -1)]
    due = due_controls()
    total = Counter()
    for case in cases:
        total.update(case['blind_events'])
        total.update(case['directed_every_byte_controls'])
    for case in due:
        total.update(case['counts'])
    result = {'status': 'PASS', 'source_main': SOURCE_MAIN,
              'scope': 'one synthetic L16 trace, two packing signs; exact W8A8/UINT8 arithmetic',
              'support_classification': dict(classified), 'cases': cases,
              'preserved_nearby_DUE_controls': due, 'resource_controls': resource_controls(),
              'executed_event_accounting': dict(total),
              'proof_covers_each_fixture': 'all INT8 activations; every changed byte at every lane/block',
              'classification_is_not_decoder_execution': True, 'wrong_DATA': 0,
              'actual_trace_runs': 0, 'additional_runtime_decoder_operations': 0,
              'additional_PIM_MAC_rounds': 0, 'python': platform.python_version(),
              'synthetic_input_sha256': hashlib.sha256(trace_path.read_bytes()).hexdigest(),
              'source_sha256': {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                for p in (__file__, base.__file__, joint.__file__, coarse.__file__,
                                          physical_oracle.__file__)}}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
