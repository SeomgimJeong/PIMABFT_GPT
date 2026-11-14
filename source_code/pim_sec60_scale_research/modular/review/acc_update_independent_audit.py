"""Independent ACC-update arithmetic audit; stdout JSON only.

Fixtures are synthetic INT8 W/UINT8 S with one scale per native B8 block.
This checks the proposed scaled extension of the repository's uint32 update
semantics, not measured native scale support, physical timing, or fault rates.
"""
import hashlib
import importlib.util
import itertools
import json
import math
from collections import Counter
from pathlib import Path


RING = 1 << 32
ROOT = Path(__file__).resolve().parents[4]
HYBRID = ROOT / "10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py"
PRIMARY = Path(__file__).resolve().parents[1] / "acc_update_certificate.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def signed(value):
    return (value + (1 << 31)) % RING - (1 << 31)


def integer_digit_weight(target, width):
    """Minimum signed-digit weight for INTEGER equality, with bounded digits.

    Independent target-division recurrence. At each step choose an allowed
    least-significant digit and divide the remaining integer by two. Final
    remaining target must be zero; carry is never discarded in this routine.
    """
    states = {abs(target): 0}
    for _ in range(width):
        next_states = {}
        for remaining, cost in states.items():
            for digit in ((-1, 1) if remaining % 2 else (0,)):
                following = (remaining - digit) // 2
                new_cost = cost + (digit != 0)
                if new_cost < next_states.get(following, width + 1):
                    next_states[following] = new_cost
        states = next_states
    return states.get(0, width + 1)


def modular_digit_weight(target, width):
    ring = 1 << width
    target %= ring
    # A sum with digits -1/0/1 at positions0..width-1 has magnitude<ring.
    # These are its only two possible integer lifts of a nonzero residue.
    return min(integer_digit_weight(target, width),
               integer_digit_weight(target - ring, width))


def enumerate_blind_two_bit(modulus):
    values, representations = set(), 0
    for count in (1, 2):
        for positions in itertools.combinations(range(32), count):
            for signs in itertools.product((-1, 1), repeat=count):
                delta = sum(sign * (1 << bit) for bit, sign in zip(positions, signs))
                # Realize every signed difference as an actual signed32 XOR.
                before = sum(1 << bit for bit, sign in zip(positions, signs)
                             if (sign < 0) != (bit == 31))
                mask = sum(1 << bit for bit in positions)
                assert signed(before ^ mask) - signed(before) == delta
                representations += 1
                for quotient in (-1, 0, 1):
                    error = delta - quotient * RING
                    if 0 < abs(error) < RING and error % modulus == 0:
                        values.add(abs(error))
    return sorted(values), representations


def check_radii(primary):
    checked_integer_targets = 0
    for width in range(1, 9):
        integer_best = {}
        for digits in itertools.product((-1, 0, 1), repeat=width):
            value = sum(d * (1 << i) for i, d in enumerate(digits))
            weight = sum(d != 0 for d in digits)
            integer_best[value] = min(integer_best.get(value, width + 1), weight)
        for target, expected in integer_best.items():
            assert integer_digit_weight(target, width) == expected
            checked_integer_targets += 1
        for target in range(1 << width):
            assert modular_digit_weight(target, width) == primary.cyclic_weight(target, width)

    results = []
    for modulus, bits, expected, expected_count in (
        (239, 2, 3759144960, 5), (251, 2, 33554433, 9),
        (63157, 5, 2950695040, 28), (65521, 2, 4293984256, 1),
    ):
        if bits == 2:
            errors, scanned = enumerate_blind_two_bit(modulus)
            method = "2048_signed_XOR_differences_and_three_integer_lifts"
        else:
            errors = [error for error in range(modulus, RING, modulus)
                      if modular_digit_weight(error, 32) <= bits]
            scanned = (RING - 1) // modulus
            method = "positive_modulus_multiples_and_two_bounded_integer_targets"
        actual = primary.radius_certificate(modulus, bits)
        assert actual["blind_positive_errors"] == errors
        assert min(errors) == expected and len(errors) == expected_count
        results.append({"modulus": modulus, "bits": bits, "radius": min(errors),
                        "positive_blind_errors": errors, "cases": scanned,
                        "independent_method": method})
    return {"integer_targets_checked": checked_integer_targets,
            "radius_crosschecks": results}


def check_rows(u, modulus):
    rows = [[] for _ in range(4)]
    for column in zip(*u):
        value = sum(column)
        digits = []
        for _ in range(3):
            digit = ((value + 128) & 255) - 128
            digits.append(digit)
            value = (value - digit) // 256
        assert value == 0
        digits.append((sum((i + 1) * v for i, v in enumerate(column)) + 128) % modulus - 128)
        for row, digit in zip(rows, digits):
            assert -128 <= digit <= 127
            row.append(digit)
    return rows


def oracle(y, z, modulus, dm, cm):
    """Independently reconstruct every allowed single physical location."""
    def fits(value, bounds):
        low, high, gcd = bounds
        return low <= value <= high and (value % gcd == 0 if gcd else value == 0)

    def residue_fits(target, bounds):
        low, high, lattice = bounds
        if lattice == 0:
            return low <= 0 <= high and target % modulus == 0
        divisor = math.gcd(lattice, modulus)
        if target % divisor:
            return False
        period = modulus // divisor
        first = ((target // divisor) * pow(lattice // divisor, -1, period)) % period if period > 1 else 0
        lowest_k, highest_k = -((-low) // lattice), high // lattice
        first += -((first - lowest_k) // period) * period
        return first <= highest_k

    exact_error = sum(y) - sum(v * (1 << (8 * j)) for j, v in enumerate(z[:3]))
    residue_error = (sum((i + 1) * v for i, v in enumerate(y)) - z[3]) % modulus
    outputs = set()
    for location in range(64):
        if location < 60:
            if (location + 1) * exact_error % modulus != residue_error:
                continue
            proposed = list(y)
            proposed[location] -= exact_error
            proposed_check = z
        elif location < 63:
            if residue_error:
                continue
            factor = 1 << (8 * (location - 60))
            if exact_error % factor:
                continue
            proposed, proposed_check = y, list(z)
            proposed_check[location - 60] += exact_error // factor
        else:
            if exact_error:
                continue
            target = sum((i + 1) * v for i, v in enumerate(y)) % modulus
            if (all(fits(v, bounds) for v, bounds in zip(y + z[:3], dm + cm[:3]))
                    and residue_fits(target, cm[3])):
                outputs.add(tuple(y))
            continue
        if sum(proposed) != sum(v * (1 << (8 * j)) for j, v in enumerate(proposed_check[:3])):
            continue
        if (sum((i + 1) * v for i, v in enumerate(proposed)) - proposed_check[3]) % modulus:
            continue
        if all(fits(v, bounds) for v, bounds in zip(proposed + list(proposed_check), dm + cm)):
            outputs.add(tuple(proposed))
    if len(outputs) != 1:
        return None
    return list(next(iter(outputs)))


def fixture(modulus, length):
    if modulus == 251:
        row = [-32128] * (length - 1) + [-31877]
        x = [0] * length
        x[8 if length > 8 else 0] = 100
        scales = [251] * (length // 8)
        weights = [-128] * (length - 1) + [-127]
    else:
        row = [32385] * (length - 8) + [32131] * 7 + [31878]
        x = [127] * length
        scales = [255] * (length // 8 - 1) + [253]
        weights = [127] * (length - 1) + [126]
    assert row == [w * scales[j // 8] for j, w in enumerate(weights)]
    return [row[:] for _ in range(60)], x, weights, scales


def run_physical_cases(hybrid):
    masks = [sum(1 << bit for bit in positions) for count in (1, 2)
             for positions in itertools.combinations(range(32), count)]
    summary, witnesses = [], []
    for modulus, length in ((251, 8), (251, 16), (239, 448), (239, 456), (239, 512)):
        u, x, weights, scales = fixture(modulus, length)
        y, z, dm, cm = hybrid.encode(u, x, modulus)
        rows = u + check_rows(u, modulus)
        golden = y + z
        assert golden == [sum(w * a for w, a in zip(row, x)) for row in rows]
        counts = Counter()
        for boundary in sorted({8, length}):
            prefix = [sum(w * a for w, a in zip(row[:boundary], x[:boundary])) for row in rows]
            for location, (before, final) in enumerate(zip(prefix, golden)):
                suffix = final - before
                for mask in masks:
                    changed = signed((before % RING) ^ mask)
                    after = signed(changed + suffix)
                    delta, error = changed - before, after - final
                    assert error and (error - delta) % RING == 0
                    assert (delta - error) // RING in (-1, 0, 1)
                    received = golden[:]
                    received[location] = after
                    decoded, status = hybrid.decode(received[:60], received[60:], modulus, dm, cm)
                    independently_decoded = oracle(received[:60], received[60:], modulus, dm, cm)
                    assert decoded == independently_decoded
                    assert decoded is None or decoded == y
                    if modulus == 239 and length <= 448 or modulus == 251 and length == 8:
                        assert decoded == y
                    if location >= 60:
                        assert decoded == y
                    counts[status] += 1
                    counts["DATA_cases" if location < 60 else "CHECK_cases"] += 1
                    counts["wrap_changed_error"] += delta != error
                    counts["cases"] += 1
                    target = ((modulus == 239 and mask == (1 << 20) + (1 << 29)) or
                              (modulus == 251 and length == 16 and mask == (1 << 0) + (1 << 25)))
                    if location == 0 and boundary == 8 and target:
                        witnesses.append({"p": modulus, "L": length,
                                          "synthetic_W_row": weights,
                                          "synthetic_S_blocks": scales, "x": x,
                                          "fault_after_terms": boundary,
                                          "flipped_bits": [i for i in range(32) if mask >> i & 1],
                                          "ACC_before": before, "ACC_after_XOR": changed,
                                          "initial_signed_delta": delta,
                                          "normal_final": final, "faulty_final": after,
                                          "final_error": error,
                                          "final_Hamming_distance": ((final % RING) ^ (after % RING)).bit_count(),
                                          "DATA_metadata": dm[0], "CHECK_metadata": cm,
                                          "normal_CHECK": z,
                                          "possible_CHECK2_original": z[2] + error // 65536 if error % 65536 == 0 else None,
                                          "status": status})
        summary.append({"p": modulus, "L": length, "boundaries": sorted({8, length}),
                        "counts": dict(counts)})
    # The earliest B8 counterexample extends to every supported longer length
    # using genuine zero-W blocks; this leaves all interval/gcd metadata fixed.
    padded_lengths = []
    base_u, base_x, _, _ = fixture(239, 456)
    for length in range(456, 513, 8):
        padding = length - 456
        y, z, dm, cm = hybrid.encode([row + [0] * padding for row in base_u],
                                     base_x + [0] * padding, 239)
        observed = y[:]
        observed[0] = signed(observed[0] + (1 << 29) - (1 << 20))
        assert hybrid.decode(observed, z, 239, dm, cm) == (None, "DUE")
        padded_lengths.append(length)
    return {"fixtures": summary, "witnesses": witnesses,
            "zero_padded_L456_DUE_lengths": padded_lengths}


def check_trace_interface(primary):
    tests = []
    for modulus, bits, length, value, expected in (
        (239, 2, 448, 127, "CERTIFIED"),
        (239, 2, 456, 127, "NO_CERTIFICATE"),
        (251, 2, 8, 127, "NO_CERTIFICATE"),
        (251, 2, 512, 1, "CERTIFIED"),
        (63157, 5, 352, 127, "CERTIFIED"),
        (63157, 5, 360, 127, "NO_CERTIFICATE"),
        (65521, 2, 512, 127, "CERTIFIED"),
    ):
        scale = 1 if value == 1 else 255
        trace = {"weights": [[value] * length for _ in range(60)],
                 "scales": [[scale] * (length // 8) for _ in range(60)],
                 "block_size": 8, "signs": [1, -1] * 30}
        actual = primary.certify_trace(trace, modulus, bits)
        assert actual["status"] == expected, (modulus, bits, length, actual)
        tests.append({"p": modulus, "bits": bits, "L": length, "W": value,
                      "S": scale, "expected": expected})
    return tests


def main():
    primary, hybrid = load(PRIMARY, "acc_primary_reviewed"), load(HYBRID, "hybrid_reviewed")
    result = {"status": "PASS", "scope": "independent synthetic arithmetic audit; no native measurement",
              "radius_audit": check_radii(primary),
              "physical_update_audit": run_physical_cases(hybrid),
              "trace_interface_audit": check_trace_interface(primary),
              "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (Path(__file__), PRIMARY, HYBRID)}}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
