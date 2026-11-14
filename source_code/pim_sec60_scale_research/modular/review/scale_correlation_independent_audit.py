#!/usr/bin/env python3
"""Independent all-activation audit of one synthetic correlation-gap fixture.

The encoder, metadata, and 64-location equation solver below are independent.
Existing implementation imports are comparison targets only. The full 2D
INT8 activation domain and every UINT8 execution-scale replacement are
classified; every nonzero blind fault is evaluated by the direct oracle.
No production decoder change, native trace, BER, or PPA claim is made.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import platform
import sys

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent.parent))
import scale_byte_certificate as existing_decoder
import scale_pruning_certificate as existing_certificate

P = 63157
DOMAIN = range(-128, 128)
SCALE = 137
W = [14, 85, 0, 0, 0, 0, 0, 0]


def row_metadata(coefficients):
    lower = sum(min(-128 * c, 127 * c) for c in coefficients)
    upper = sum(max(-128 * c, 127 * c) for c in coefficients)
    divisor = 0
    for c in coefficients:
        divisor = math.gcd(divisor, abs(c))
    return lower, upper, divisor


def valid(value, metadata):
    lo, hi, divisor = metadata
    return lo <= value <= hi and (value % divisor == 0 if divisor else value == 0)


def signed_digits(value):
    """Compute each signed byte from its residue, then divide the remainder."""
    digits = []
    for _ in range(2):
        digit = value % 256
        if digit >= 128:
            digit -= 256
        digits.append(digit)
        assert (value - digit) % 256 == 0
        value = (value - digit) // 256
    assert value == 0, 'exact two-byte packing failed'
    return digits


def make_trace(lane=0, weights=W, scale=SCALE):
    rows = [[0] * 8 for _ in range(60)]
    scales = [[0] for _ in range(60)]
    rows[lane] = list(weights)
    scales[lane] = [scale]
    return {'weights': rows, 'scales': scales, 'block_size': 8,
            'signs': [1, -1] * 30}


def encode(trace):
    """Reconstruct physical CHECK rows and normal metadata from supplied W/S."""
    signs = trace['signs']
    slopes = [m * s for m in range(1, 31) for s in (1, -1)]
    data = [[w * trace['scales'][i][0] for w in row]
            for i, row in enumerate(trace['weights'])]
    checks = [[] for _ in range(4)]
    for column in range(8):
        exact = sum(signs[i] * data[i][column] for i in range(60))
        weighted = sum(slopes[i] * signs[i] * data[i][column] for i in range(60))
        residue = weighted % P
        while residue > -32896 + P - 1:
            residue -= P
        while residue < -32896:
            residue += P
        digits = signed_digits(exact) + signed_digits(residue)
        for r, digit in enumerate(digits):
            checks[r].append(digit)
    metadata = [row_metadata(row) for row in data + checks]
    assert all(-(1 << 31) <= lo <= hi < (1 << 31) for lo, hi, _ in metadata)
    return data, checks, signs, slopes, 2, metadata[:60], metadata[60:]


def words_for(encoded, activation):
    return [sum(c * x for c, x in zip(row, activation))
            for row in encoded[0] + encoded[1]]


def direct_location_oracle(words, encoded):
    """Substitute a single unknown into both defining equations at all 64 sites.

    This deliberately does not use the existing decoder's syndrome-to-role
    classification or the certificate's independent interval overlaps.
    This bounded audit invokes it only for a nonzero single DATA error, so
    exact syndrome is nonzero and neither modular CHECK site can solve it.
    """
    _, _, signs, slopes, _, dm, cm = encoded
    metadata = dm + cm
    a = signs + [-1, -256, 0, 0]
    b = [s * t for s, t in zip(signs, slopes)] + [0, 0, -1, -256]
    exact_sum = sum(c * y for c, y in zip(a, words))
    modular_sum = sum(c * y for c, y in zip(b, words))
    assert exact_sum != 0
    invalid = {i for i, (y, meta) in enumerate(zip(words, metadata)) if not valid(y, meta)}
    solutions, accepted_roles, rejected = set(), [], Counter()
    for location in range(64):
        if invalid - {location}:
            rejected['unchanged_word_invalid'] += 1
            continue
        other_exact = exact_sum - a[location] * words[location]
        if a[location] == 0:
            assert other_exact != 0
            rejected['unchangeable_exact_equation'] += 1
            continue
        if (-other_exact) % a[location]:
            rejected['nonintegral_exact_solution'] += 1
            continue
        replacement = (-other_exact) // a[location]
        if (modular_sum + b[location] * (replacement - words[location])) % P:
            rejected['modular_equation'] += 1
            continue
        if not valid(replacement, metadata[location]):
            rejected['replacement_range_or_gcd'] += 1
            continue
        repaired = words.copy()
        repaired[location] = replacement
        assert sum(c * y for c, y in zip(a, repaired)) == 0
        assert sum(c * y for c, y in zip(b, repaired)) % P == 0
        assert all(valid(y, meta) for y, meta in zip(repaired, metadata))
        solutions.add(tuple(repaired[:60]))
        accepted_roles.append(location)
    assert len(accepted_roles) + sum(rejected.values()) == 64
    return solutions, accepted_roles, rejected


def check_one(activation, replacement_scale, lane, encoded):
    clean = words_for(encoded, activation)
    dot = sum(w * x for w, x in zip(W, activation))
    error = (replacement_scale - SCALE) * dot
    assert error
    observed = clean.copy()
    observed[lane] += error
    assert all(-(1 << 31) <= v < (1 << 31) for v in observed)
    expected, roles, rejected = direct_location_oracle(observed, encoded)
    assert expected == {tuple(clean[:60])}, (activation, replacement_scale, lane, roles)
    assert roles == [lane]
    assert existing_decoder.physical_candidates(observed, encoded, P) == expected
    return rejected


def exhaustive_audit():
    traces = [make_trace(lane) for lane in (0, 1)]
    encodings = [encode(trace) for trace in traces]
    certificates = []
    for lane, (trace, encoded) in enumerate(zip(traces, encodings)):
        assert encoded == existing_decoder.validate_trace(trace, P)
        assert encoded[0][lane] == [1918, 11645, 0, 0, 0, 0, 0, 0]
        assert encoded[1][0][:2] == ([126, 125] if lane == 0 else [-126, -125])
        assert encoded[1][1][:2] == ([7, 45] if lane == 0 else [-7, -45])
        assert encoded[5][lane] == (-1736064, 1722501, 137)
        assert all(meta == (0, 0, 0) for i, meta in enumerate(encoded[5]) if i != lane)
        certificate = existing_certificate.certify_trace(trace, P, 'scale_byte')
        assert certificate['status'] == 'NO_CERTIFICATE'
        assert certificate['failed_blocks'] == 1
        witness = certificate['first_failures'][0]['witness']
        assert witness['possible_competitors'] == ['CHECK0']
        assert witness['replacement_scale'] == 0
        assert abs(witness['error']) == P
        assert witness['is_full_DUE_witness'] is False
        certificates.append({'target_lane': lane, 'packing_sign': trace['signs'][lane],
                             'status': certificate['status'], 'unresolved_witness': witness})

    # Enumerate every replacement delta independently of the certifier.
    periods = {new: P // math.gcd(P, abs(new - SCALE))
               for new in range(256) if new != SCALE}
    assert periods[0] == 461
    assert all(period == P for new, period in periods.items() if new != 0)
    assert P == 137 * 461
    assert all(math.gcd(s, P) == 1 for s in encodings[0][3])
    assert all(math.gcd(a - b, P) == 1 for i, a in enumerate(encodings[0][3])
               for b in encodings[0][3][i + 1:])

    counts = Counter()
    rejection_totals = Counter()
    blind_k_counts = Counter()
    critical = []
    min_dot, max_dot = 10**9, -10**9
    observed_min, observed_max = 10**9, -10**9
    for x0 in DOMAIN:
        for x1 in DOMAIN:
            activation = [x0, x1, 0, 0, 0, 0, 0, 0]
            dot = 14 * x0 + 85 * x1
            min_dot, max_dot = min(min_dot, dot), max(max_dot, dot)
            counts['effective_activation_pairs'] += 1
            if dot == 0:
                counts['zero_dot_activations'] += 1
            for replacement_scale in range(256):
                counts['activation_replacement_pairs'] += 1
                error = (replacement_scale - SCALE) * dot
                observed = replacement_scale * dot
                observed_min, observed_max = min(observed_min, observed), max(observed_max, observed)
                if error == 0:
                    counts['masked_or_unchanged'] += 1
                elif error % P:
                    counts['nonzero_nonblind'] += 1
                else:
                    assert replacement_scale == 0 and dot % 461 == 0
                    k = dot // 461
                    assert k != 0 and -27 <= k <= 27
                    blind_k_counts[k] += 1
                    counts['nonzero_blind'] += 1
                    for lane, encoded in enumerate(encodings):
                        rejection_totals.update(check_one(activation, replacement_scale, lane, encoded))
                        counts['blind_direct_oracle_calls'] += 1
                    if abs(k) == 1:
                        high = 7 * x0 + 45 * x1
                        low = 126 * x0 + 125 * x1
                        hypothetical_low = low - P * k
                        assert hypothetical_low == -256 * high
                        assert not (-32128 <= hypothetical_low <= 31877)
                        critical.append({'k': k, 'x0': x0, 'x1': x1,
                                         'CHECK0': low, 'CHECK1': high,
                                         'hypothetical_CHECK0': hypothetical_low})
            # A nonblind scale delta of +1 exercises the direct all-location
            # oracle at every nonzero-dot activation, in both packing signs.
            if dot:
                assert dot % P != 0
                for lane, encoded in enumerate(encodings):
                    rejection_totals.update(check_one(activation, 138, lane, encoded))
                    counts['nonblind_direct_oracle_calls'] += 1

    assert (min_dot, max_dot) == (-12672, 12573)
    assert counts['effective_activation_pairs'] == 256**2
    assert counts['activation_replacement_pairs'] == 256**3
    assert counts['masked_or_unchanged'] + counts['nonzero_nonblind'] + counts['nonzero_blind'] == 256**3
    assert len(critical) == 6
    assert {(r['x0'], r['x1']) for r in critical if r['k'] == 1} == {(124, -15), (39, -1), (-46, 13)}
    assert {r['CHECK1'] for r in critical if r['k'] == 1} == {193, 228, 263}
    assert counts['blind_direct_oracle_calls'] == 2 * counts['nonzero_blind']
    # Check all k permitted by the interval, including unreachable k, for the
    # two generic exact-CHECK exclusions used by the written proof.
    check0_width = encodings[0][6][0][1] - encodings[0][6][0][0]
    assert check0_width == 64005
    for k in range(-27, 28):
        if k:
            assert (P * k) % 256 != 0
            if abs(k) >= 2:
                assert abs(P * k) > check0_width

    return {'counts': dict(counts), 'both_packing_signs_tested': [1, -1],
            'arithmetic_domain_shared_between_sign_variants': True,
            'dot_range': [min_dot, max_dot], 'faulty_DATA_range_all_replacements': [observed_min, observed_max],
            'full_activation_dimension': 8, 'effective_activation_dimension': 2,
            'ignored_dimensions_reason': 'W and every DATA/CHECK coefficient are zero in columns 2..7',
            'physical_hypotheses_per_oracle_call': 64,
            'oracle_rejection_totals': dict(rejection_totals),
            'blind_k_activation_counts': {str(k): blind_k_counts[k] for k in sorted(blind_k_counts)},
            'critical_abs_k_1_activations': critical,
            'independently_reconstructed_metadata': [
                {'lane': lane, 'DATA': list(encoded[5][lane]),
                 'CHECK_rows': encoded[1], 'CHECK_metadata': [list(m) for m in encoded[6]]}
                for lane, encoded in enumerate(encodings)],
            'existing_certificate_results': certificates,
            'wrong_DATA': 0, 'DUE': 0}


def due_controls():
    results = []
    weights = [127, 127, 127, 126, 0, 0, 0, 0]
    activation = [-43, 0, 0, 47, 0, 0, 0, 0]
    for lane in (0, 1):
        trace = make_trace(lane, weights, 1)
        encoded = encode(trace)
        assert encoded == existing_decoder.validate_trace(trace, P)
        clean = words_for(encoded, activation)
        observed = clean.copy()
        dot = sum(w * x for w, x in zip(weights, activation))
        assert dot == 461
        observed[lane] = 138 * dot
        candidates, roles, _ = direct_location_oracle(observed, encoded)
        assert roles == [lane, 60] and len(candidates) == 2
        assert tuple(clean[:60]) in candidates and tuple(observed[:60]) in candidates
        assert existing_decoder.physical_candidates(observed, encoded, P) == candidates
        assert existing_certificate.certify_trace(trace, P, 'scale_byte')['status'] == 'NO_CERTIFICATE'
        results.append({'target_lane': lane, 'packing_sign': trace['signs'][lane],
                        'error': P, 'gold_DATA': clean[lane], 'observed_DATA': observed[lane],
                        'surviving_physical_locations': roles, 'distinct_DATA_results': len(candidates),
                        'status': 'genuine_CHECK0_DUE_preserved'})
    return results


def review_primary_results(audit):
    """Bind the primary artifacts to independently computed expected results.

    The primary script is inspected but never imported to generate answers.
    Its negative fixture flips DATA0's sign; the main audit above also tests
    the distinct DATA1/slope -1 case with the original alternating signs.
    """
    primary_source = HERE.parent.parent / 'scale_correlation_gap.py'
    primary_json = HERE.parent.parent / 'scale_correlation_gap_results.json'
    primary = json.loads(primary_json.read_text())
    assert primary['status'] == 'PASS' and primary['wrong_DATA'] == 0
    for name, digest in primary['source_sha256'].items():
        path = HERE.parent.parent / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    c = audit['counts']
    assert primary['totals']['effective_activations'] == 2 * c['effective_activation_pairs']
    assert primary['totals']['nonmasked_changed_bytes_classified'] == 2 * (c['nonzero_nonblind'] + c['nonzero_blind'])
    assert primary['totals']['blind_events_full_physical_oracle'] == 2 * c['nonzero_blind']
    assert primary['totals']['nonblind_changed_bytes_by_theorem'] == 2 * c['nonzero_nonblind']
    direct_calls = Counter()
    for case in primary['cases']:
        sign = case['packing_sign']
        trace = make_trace()
        trace['signs'][0] = sign
        encoded = encode(trace)
        assert encoded == existing_decoder.validate_trace(trace, P)
        assert case['normal_DATA0_metadata'] == list(encoded[5][0])
        assert case['normal_CHECK_metadata'] == [list(m) for m in encoded[6]]
        independently_expected = []
        for x0 in DOMAIN:
            for x1 in DOMAIN:
                dot = 14 * x0 + 85 * x1
                if dot and dot % 461 == 0:
                    activation = [x0, x1, 0, 0, 0, 0, 0, 0]
                    check_one(activation, 0, 0, encoded)
                    direct_calls['blind_primary_fixture_oracle_calls'] += 1
                    if abs(dot) == 461:
                        clean = words_for(encoded, activation)
                        independently_expected.append({'x0': x0, 'x1': x1, 'dot': dot,
                            'normal_CHECK0': clean[60], 'normal_CHECK1': clean[61],
                            'hypothetical_CHECK0_repair': -256 * clean[61]})
        assert independently_expected == case['correlation_cases']
        for x0 in (-128, 0, 127):
            for x1 in (-128, 0, 127):
                if 14 * x0 + 85 * x1:
                    for new_scale in range(256):
                        if new_scale != SCALE:
                            check_one([x0, x1, 0, 0, 0, 0, 0, 0], new_scale, 0, encoded)
                            direct_calls['nonzero_primary_control_oracle_calls'] += 1
    assert direct_calls['blind_primary_fixture_oracle_calls'] == 276
    assert direct_calls['nonzero_primary_control_oracle_calls'] == 4080
    return {'status': 'PASS', 'primary_source_sha256': hashlib.sha256(primary_source.read_bytes()).hexdigest(),
            'primary_results_sha256': hashlib.sha256(primary_json.read_bytes()).hexdigest(),
            'primary_recorded_source_hashes_match': True, 'additional_direct_checks': dict(direct_calls),
            'primary_code_imported_for_expected_results': False}


def markdown(result):
    audit = result['correlation_gap']
    c = audit['counts']
    rows = '\n'.join(f"| {r['k']} | {r['x0']} | {r['x1']} | {r['CHECK1']} | {r['hypothetical_CHECK0']} |"
                     for r in audit['critical_abs_k_1_activations'])
    return f"""# Independent audit: all-activation correlation gap

**PASS.** The supplied synthetic L8/B8 window is correctly decoded for every
signed INT8 activation and every UINT8 replacement of its one DATA execution
scale, although the existing interval/GCD offline certificate returns
`NO_CERTIFICATE`. The gap is in a sufficient offline certificate; this audit
adds no runtime decoder operation and changes no production source.

The sole active row has W=[14,85,0,0,0,0,0,0], S=137. All other W/S are zero.
Signs are [1,-1] repeated 30 times; the audit checks DATA0 and an otherwise
identical DATA1 variant, giving both packing signs. Intended W/S, CHECK
precompute, and normal metadata are trusted. A fault changes one DATA scale
for one whole B8 block. This is not a shared, persistent, CHECK-scale, or
control fault claim.

## Independent reconstruction and proof

The audit reconstructs signed-byte packing, every DATA/CHECK row, and each
normal range/GCD without calling the implementation under review. For DATA0,
the intended coefficients are [1918,11645]. Exact CHECK0/1 coefficients are
[126,125] and [7,45]; the modular CHECK rows are the same. The DATA metadata
is [-1736064,1722501], gcd 137. CHECK0 is [-32128,31877], gcd 1, width 64005;
CHECK1 is [-6656,6604], gcd 1. The negative-sign exact CHECK rows and ranges
are reflected. All other DATA rows have singleton normal value zero.

Let u=14x0+85x1. Its range is [-12672,12573]. Since 63157=137*461,
S'-137 lies in [-137,118], and |u|<63157, a nonzero blind error is possible
only for S'=0 and u=461k, giving e=-63157k with 1<=|k|<=27. All remaining
nonzero faults have distinct DATA syndromes: every slope and every pairwise
slope difference is invertible modulo 63157. Exact CHECK alternatives require
zero modular syndrome; modular CHECK alternatives cannot repair a nonzero
exact syndrome. Thus nonblind errors uniquely restore the injected DATA row.

For a blind error, every other DATA hypothesis requires a nonzero value in
a singleton-zero row and fails. CHECK1 requires 256|63157k, hence 256|k,
which is impossible. CHECK0 fails its width bound when |k|>=2. Only k=+/-1
requires correlation between the activation and the original CHECK output.
The exhaustive signed INT8 solutions and hypothetical CHECK0 repairs are:

| k | x0 | x1 | original CHECK1 | hypothetical CHECK0 |
|---:|---:|---:|---:|---:|
{rows}

Each repair equals -256*CHECK1 and lies outside CHECK0's normal range.
Negative packing signs negate these exact CHECK values and preserve the
exclusion. Therefore every nonzero fault has only the intended DATA result.
Masked or unchanged faults leave the golden words unchanged.

The interval/GCD certificate nevertheless permits CHECK0 at |k|=1 because
63157<=64005 and gcd=1. It does not condition that overlap on the same x that
realizes u=+/-461. Its unresolved witness is expressly not a full DUE witness.
The audit confirms `NO_CERTIFICATE` and a sole CHECK0 relaxation candidate for
both signs, without modifying that existing certifier.

## Reproducible bounded verification

`python3 source_code/pim_sec60_scale_research/modular/review/scale_correlation_independent_audit.py`

The standalone script writes its neighboring JSON and this review. It
enumerates {c['effective_activation_pairs']:,} effective activation pairs and
all 256 replacements ({c['activation_replacement_pairs']:,} tuples), classifies
{c['nonzero_blind']:,} nonzero blind tuples, and independently solves both
defining equations at all 64 physical locations for every blind tuple in
both sign variants ({c['blind_direct_oracle_calls']:,} calls). The same oracle
also checks replacement S'=138 at every nonzero-dot activation in both sign
variants ({c['nonblind_direct_oracle_calls']:,} calls). Every oracle result is
compared with the existing full physical-candidate helper. Nonblind coverage
for the other replacements follows the algebra above, not a claim that all
{c['activation_replacement_pairs']:,} tuples ran through the decoder. Columns
2..7 are identically zero in every physical row, so all 256^8 full activation
vectors are covered by the 256^2 effective combinations. Faulty DATA remains
within [{audit['faulty_DATA_range_all_replacements'][0]},
{audit['faulty_DATA_range_all_replacements'][1]}], inside signed32.

The primary script and saved result were also inspected and hash-bound.
Their exact positive and negative DATA0 fixtures were independently rebuilt;
all 276 blind cases plus all 4,080 deterministic primary controls were rerun
through the independent oracle. Metadata, six correlation cases per sign,
and classification counts match the saved primary result. The primary code
was not imported to compute expected answers. Its negative variant flips
DATA0's packing sign; the main audit additionally covers active DATA1 with
slope -1 and the original alternating signs.

Two genuine prior CHECK0-DUE controls are preserved: W=[127,127,127,126,0,0,0,0],
S=1->138, x=[-43,0,0,47,0,0,0,0], for positive and negative signs. Each retains
two distinct DATA outputs (461 and 63618) under physical locations DATA and
CHECK0. This establishes that the independent oracle retains CHECK hypotheses.

All inputs are synthetic. There are zero actual UINT8 W/S trace runs, no
native scale-placement verification, no empirical BER estimate, and no PPA
measurement. Source hashes and exact counters are in the adjacent JSON.
"""


def main():
    audit = exhaustive_audit()
    result = {'status': 'PASS', 'scope': 'synthetic all-activation correlation gap, exact2+mod2, p63157',
              'correlation_gap': audit, 'genuine_DUE_controls': due_controls(),
              'primary_implementation_review': review_primary_results(audit),
              'additional_runtime_decoder_operations': 0, 'additional_PIM_MAC_rounds': 0,
              'actual_UINT8_trace_runs': 0, 'python': platform.python_version(),
              'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (HERE, Path(existing_decoder.__file__),
                                          Path(existing_certificate.__file__))}}
    json_path, md_path = HERE.with_suffix('.json'), HERE.with_suffix('.md')
    json_path.write_text(json.dumps(result, indent=2) + '\n')
    md_path.write_text(markdown(result))
    print(json.dumps({'status': result['status'], 'counts': result['correlation_gap']['counts'],
                      'json': str(json_path), 'markdown': str(md_path)}, indent=2))


if __name__ == '__main__':
    main()
