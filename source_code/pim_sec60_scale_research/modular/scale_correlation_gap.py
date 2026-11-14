#!/usr/bin/env python3
"""Exhaustive small-support witness for the offline scale-certificate gap.

SYNTHETIC arithmetic, not a model trace. The unchanged complete physical
decoder restores DATA for all INT8 activations and all lane-local one-block
scale-byte replacements on these fixtures. The existing interval/GCD offline
certificate cannot prove this because it forgets CHECK output / block-dot
correlation. Nonblind events use the existing slope-unit theorem; every blind
event is explicitly checked with the complete physical candidate enumerator.
"""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import platform

import scale_byte_certificate as base
import scale_pruning_certificate as relaxation

P = 63157


def fixture(sign=1):
    assert sign in (-1, 1)
    trace = {"weights": [[0]*8 for _ in range(60)],
             "scales": [[0] for _ in range(60)],
             "block_size": 8, "signs": [1, -1]*30}
    trace["weights"][0][:2] = [14, 85]
    trace["scales"][0] = [137]
    trace["signs"][0] = sign
    return trace


def valid(value, metadata):
    lo, hi, gcd = metadata
    return lo <= value <= hi and (value % gcd == 0 if gcd else value == 0)


def verify_fixture(sign):
    trace = fixture(sign)
    encoded = base.validate_trace(trace, P)
    rows = encoded[0]+encoded[1]
    metadata = encoded[5]+encoded[6]
    previous = relaxation.certify_trace(trace, P, "scale_byte")
    assert previous["status"] == "NO_CERTIFICATE"
    assert previous["first_failures"][0]["witness"]["possible_competitors"] == ["CHECK0"]
    assert base.certify_trace(trace, P, "scale_bit")["status"] == "CERTIFIED"
    assert rows[60][:2] == [sign*126, sign*125]
    assert rows[61][:2] == [sign*7, sign*45]
    # These zero columns remove six activation dimensions EXACTLY, including
    # faulty DATA computations. This is not sampled activation coverage.
    assert all(all(v == 0 for v in row[2:]) for row in rows+trace["weights"])
    assert all(all(v == 0 for v in row) for row in trace["weights"][1:])
    classes = base.replacement_classes(137, P, "scale_byte")
    assert classes == {461: 0, 63157: 1}
    assert max(abs(v) for v in base.reachable_dots((14, 85))[:2]) < P
    counts = Counter()
    small_blind = []
    blind_k = set()
    max_fault_magnitude = 0
    # Algebraically classify all 255 changed bytes for each of 256**2
    # effective activations; explicitly enumerate every blind event.
    for x0, x1 in itertools.product(range(-128, 128), repeat=2):
        words = [row[0]*x0+row[1]*x1 for row in rows]
        assert all(valid(v, m) for v, m in zip(words, metadata))
        dot = 14*x0+85*x1
        counts["effective_activations"] += 1
        if dot == 0:
            counts["active_lane_masked_changed_bytes"] += 255
            continue
        counts["nonmasked_changed_bytes_classified"] += 255
        is_blind = dot % 461 == 0
        counts["nonblind_changed_bytes_by_theorem"] += 255-int(is_blind)
        max_fault_magnitude = max(max_fault_magnitude, abs(255*dot))
        if not is_blind:
            continue
        k = dot//461
        blind_k.add(k)
        observed = words.copy()
        observed[0] = 0  # the unique blind replacement S'=0
        error = -137*dot
        assert error == -P*k
        candidates = base.physical_candidates(observed, encoded, P)
        assert candidates == {tuple(words[:60])}
        counts["blind_events_full_physical_oracle"] += 1
        counts["blind_corrected"] += 1
        assert abs(k) < 256 and error % 256 != 0  # exact CHECK1 impossible
        assert not relaxation.shifted_overlap(error, encoded[5][1])
        if abs(k) >= 2:
            assert abs(error) > encoded[6][0][1]-encoded[6][0][0]
            counts["blind_excluded_by_CHECK0_width"] += 1
        else:
            proposed = words[60]+sign*error
            assert proposed == -256*words[61]
            assert not valid(proposed, encoded[6][0])
            assert relaxation.target_may_be_valid(0, (0, 0, 0), encoded[5][0])
            assert relaxation.possible_competitors(0, error, encoded) == ["CHECK0"]
            counts["blind_excluded_only_after_joint_activation_analysis"] += 1
            small_blind.append({"x0": x0, "x1": x1, "dot": dot,
                                "normal_CHECK0": words[60], "normal_CHECK1": words[61],
                                "hypothetical_CHECK0_repair": proposed})
    assert len(small_blind) == 6
    assert counts["effective_activations"] == 65536
    assert counts["nonmasked_changed_bytes_classified"] == (
        counts["nonblind_changed_bytes_by_theorem"]+counts["blind_events_full_physical_oracle"])
    # Focused direct decoder controls for every byte at nine deterministic
    # activation pairs, supplementing rather than replacing the proof above.
    for x0, x1 in itertools.product((-128, 0, 127), repeat=2):
        words = [row[0]*x0+row[1]*x1 for row in rows]
        dot = 14*x0+85*x1
        for new_scale in range(256):
            if new_scale == 137 or dot == 0:
                continue
            observed = words.copy()
            observed[0] = new_scale*dot
            assert base.physical_candidates(observed, encoded, P) == {tuple(words[:60])}
            counts["additional_full_physical_control_events"] += 1
    assert max_fault_magnitude < base.MAX32
    return {"packing_sign": sign, "status": "ALL_ACTIVATION_DATA_CORRECTION_PROVED",
            "synthetic": True, "old_offline_status": previous["status"],
            "old_first_failure": previous["first_failures"][0],
            "effective_support": [0, 1], "counts": dict(counts),
            "blind_k_values": sorted(blind_k), "correlation_cases": small_blind,
            "normal_DATA0_metadata": encoded[5][0], "normal_CHECK_metadata": encoded[6],
            "nonblind_basis": "unit slopes and unit slope differences; exact CHECK requires zero modular syndrome",
            "inactive_lanes_basis": "all weights zero, so every scale replacement is masked",
            "zero_tail_basis": "all DATA/CHECK coefficients and faulty DATA weights are zero in columns2..7",
            "max_abs_substituted_DATA0": max_fault_magnitude}


def due_control():
    trace = fixture()
    trace["weights"][0] = [127, 127, 127, 126, 0, 0, 0, 0]
    trace["scales"][0] = [1]
    encoded = base.validate_trace(trace, P)
    x = [-43, 0, 0, 47, 0, 0, 0, 0]
    words = [sum(w*a for w, a in zip(row, x)) for row in encoded[0]+encoded[1]]
    observed = words.copy()
    observed[0] = 138*461
    candidates = base.physical_candidates(observed, encoded, P)
    assert candidates == {tuple(words[:60]), tuple(observed[:60])}
    assert relaxation.certify_trace(trace, P)["status"] == "NO_CERTIFICATE"
    return {"status": "DUE", "source": "preserved prior CHECK0 competitor",
            "candidate_DATA0_values": sorted(c[0] for c in candidates),
            "error": P, "physical_oracle_calls": 1}


def main():
    cases = [verify_fixture(sign) for sign in (1, -1)]
    totals = Counter()
    for case in cases:
        totals.update(case["counts"])
    result = {"status": "PASS", "source_main": "797563310eae1fd21751fcbed04dd948f80dda71",
              "scope": "synthetic L8 traces, one DATA-lane execution-scale byte for one complete block",
              "all_activation_claim": "all 256**8 INT8 activations via exact six-zero-column reduction",
              "actual_trace_runs": 0, "cases": cases, "totals": dict(totals),
              "intentional_DUE_control": due_control(), "wrong_DATA": 0,
              "new_runtime_decoder_operations": 0, "new_PIM_MAC_rounds": 0,
              "limitations": "trusted intended metadata and CHECK precompute/execution; exact arithmetic; no shared/control/CHECK-scale/persistent-multiblock guarantee; no native/BER/PPA claim",
              "python": platform.python_version(),
              "source_sha256": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                for p in (__file__, base.__file__, relaxation.__file__)}}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
