"""One-limb modulus certificates and focused physical-CHECK/range audit.

Standard-library Python 3.10+.  Synthetic arithmetic, not physical BER or PPA.
All faults are isolated to one physical output; expected metadata is trusted.
No extra PIM rounds/replay: only offline modulus selection and existing pruning.
Run without --trace for reproducible validation; --trace accepts actual W/S.
"""

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random


MIN32, MAX32 = -(1 << 31), (1 << 31) - 1
ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT / "10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py"
PRIMES = [p for p in range(129, 257)
          if all(p % d for d in range(2, math.isqrt(p) + 1))]


def bounds(length, check=False):
    return (-16256 * length, 16384 * length) if check else (-4145280 * length, 4177920 * length)


def signed32(word):
    word &= (1 << 32) - 1
    return word if word <= MAX32 else word - (1 << 32)


def bit_patterns(max_bits=2):
    """Every assignment of the flipped sites, including signed bit31.

    An assignment determines the exact integer error and a fixed-bit constraint
    on the original word.  This is not a sample of original word values.
    """
    for count in range(1, max_bits + 1):
        for sites in itertools.combinations(range(32), count):
            mask = sum(1 << bit for bit in sites)
            for old in itertools.product((0, 1), repeat=count):
                pattern = sum(value << bit for bit, value in zip(sites, old))
                error = sum((1 - 2 * value) * (-(1 << 31) if bit == 31 else 1 << bit)
                            for bit, value in zip(sites, old))
                yield {"bits": list(sites), "mask": mask, "old_pattern": pattern, "error": error}


def first_unsigned_with_bits(lo, hi, mask, pattern):
    """Exact 32-bit digit DP: find a matching word in an inclusive interval."""
    if lo > hi:
        return None

    @lru_cache(None)
    def visit(bit, tight_lo, tight_hi):
        if bit < 0:
            return 0
        lower, upper = (lo >> bit) & 1, (hi >> bit) & 1
        choices = ((pattern >> bit) & 1,) if (mask >> bit) & 1 else (0, 1)
        for choice in choices:
            if (tight_lo and choice < lower) or (tight_hi and choice > upper):
                continue
            suffix = visit(bit - 1, tight_lo and choice == lower, tight_hi and choice == upper)
            if suffix is not None:
                return (choice << bit) | suffix
        return None

    return visit(31, True, True)


def first_signed_with_bits(lo, hi, mask, pattern):
    intervals = []
    if lo <= min(hi, -1):
        intervals.append(((1 << 32) + lo, (1 << 32) + min(hi, -1)))
    if max(lo, 0) <= hi:
        intervals.append((max(lo, 0), hi))
    for lower, upper in intervals:
        found = first_unsigned_with_bits(lower, upper, mask, pattern)
        if found is not None:
            return signed32(found)
    return None


def range_bit_audit(p, length, check=False, max_bits=2):
    """Exhaustively decide whether a p-blind bit pattern can stay in range."""
    lo, hi = bounds(length, check)
    assert MIN32 <= lo <= hi <= MAX32
    examined = blind = 0
    inside = []
    for case in bit_patterns(max_bits):
        examined += 1
        error = case["error"]
        if error % p:
            continue
        blind += 1
        lower, upper = max(lo, lo - error), min(hi, hi - error)
        old = first_signed_with_bits(lower, upper, case["mask"], case["old_pattern"]) if lower <= upper else None
        if old is not None:
            new = signed32(old ^ case["mask"])
            assert new - old == error and lo <= old <= hi and lo <= new <= hi
            inside.append({**case, "old": old, "new": new})
    return {"modulus": p, "L": length, "physical_kind": "CHECK" if check else "DATA",
            "bounds": [lo, hi], "patterns_examined": examined,
            "p_blind_patterns": blind, "inside_range_blind_patterns": len(inside),
            "first_inside_witness": inside[0] if inside else None}


def certify(weights, scales, block_size=8, require_two_output_bits=True, fault_class="weight_byte"):
    """Sufficient correction certificate; failure is not an impossibility claim.

    W: 60 x L signed INT8, S: 60 x (L/block_size) raw UINT8.
    Weight-byte predicate is necessary and sufficient for absence of nonzero
    p-multiple DATA errors for all INT8 activations, within primes128<p<=251.
    It does not certify arbitrary CHECK-byte or scale-byte corruption.
    """
    assert fault_class in ("weight_byte", "weight_bit")
    assert len(weights) == len(scales) == 60
    length = len(weights[0])
    assert length in range(8, 513, 8) and block_size >= 1 and length % block_size == 0
    assert all(len(row) == length for row in weights)
    assert all(len(row) == length // block_size for row in scales)
    assert all(type(w) is int and -128 <= w <= 127 for row in weights for w in row)
    assert all(type(s) is int and 0 <= s <= 255 for row in scales for s in row)
    active_scales = set()
    maximum_delta = 0
    for i, row in enumerate(weights):
        for j, weight in enumerate(row):
            scale = scales[i][j // block_size]
            if scale:
                active_scales.add(scale)
                maximum_delta = max(maximum_delta, weight + 128, 127 - weight)
    candidates = []
    rejected = {}
    for p in PRIMES:
        reasons = []
        if p in active_scales:
            reasons.append("active_scale_equals_modulus")
        if fault_class == "weight_byte" and p <= maximum_delta:
            reasons.append("weight_replacement_can_have_delta_plus_or_minus_p")
        if require_two_output_bits and range_bit_audit(p, length)["inside_range_blind_patterns"]:
            reasons.append("two_output_bit_range_certificate_failed")
        if reasons:
            rejected[str(p)] = reasons
        else:
            candidates.append(p)
    return {"status": "CERTIFIED" if candidates else "NO_CERTIFICATE",
            "fault_class": fault_class, "L": length, "block_size": block_size,
            "require_two_output_bits": require_two_output_bits,
            "max_active_weight_byte_delta": maximum_delta,
            "candidate_primes": candidates, "selected_modulus": max(candidates) if candidates else None,
            "rejected": rejected,
            "scope": ("one DATA " + fault_class + " fault" +
                      (" OR up to two bits in one final physical output" if require_two_output_bits else "") +
                      "; not simultaneous faults; no arbitrary-timing ACC guarantee"),
            "additional_PIM_MAC_rounds": 0}


def load_reference():
    spec = importlib.util.spec_from_file_location("existing_hybrid", REFERENCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def oracle_data_candidates(y, z, p, dm, cm):
    """Independent complete physical-location hypothesis oracle.

    Only output DATA is deduplicated. A modular-CHECK fault needs a feasible
    original CHECK value, computed with a congruence/interval intersection.
    """
    def valid(value, meta):
        lo, hi, gcd = meta
        return lo <= value <= hi and (value % gcd == 0 if gcd else value == 0)

    def all_valid(values, metas):
        return all(valid(value, meta) for value, meta in zip(values, metas))

    exact = sum(y) - sum((256 ** r) * z[r] for r in range(3))
    residue = (sum((i + 1) * v for i, v in enumerate(y)) - z[3]) % p
    possible = set()
    if all_valid(z, cm):
        for i in range(len(y)):
            if (i + 1) * exact % p != residue:
                continue
            candidate = y.copy()
            candidate[i] -= exact
            if all_valid(candidate, dm):
                possible.add(tuple(candidate))
    if all_valid(y, dm):
        if residue == 0:
            for r in range(3):
                if exact % (256 ** r):
                    continue
                candidate = z.copy()
                candidate[r] += exact // (256 ** r)
                if all_valid(candidate, cm):
                    possible.add(tuple(y))
        if exact == 0 and all(valid(z[r], cm[r]) for r in range(3)):
            lo, hi, gcd = cm[3]
            target = (z[3] + residue) % p
            if gcd == 0:
                exists = lo <= 0 <= hi and target == 0
            else:
                common = math.gcd(gcd, p)
                exists = False
                if target % common == 0:
                    reduced = p // common
                    k0 = (target // common * pow(gcd // common, -1, reduced)) % reduced if reduced > 1 else 0
                    value, period = gcd * k0, gcd * reduced
                    first = value + ((lo - value + period - 1) // period) * period
                    exists = first <= hi
            if exists:
                possible.add(tuple(y))
    return possible


def self_test():
    ref = load_reference()
    counts = Counter()
    # Independently brute-force the digit-DP helper on small signed intervals.
    for lo, hi in ((-40, 40), (-63, -1), (0, 63), (17, 59)):
        for mask in range(1, 64):
            pattern = mask
            expected = next((n for n in range(lo, hi + 1) if (n & mask) == pattern), None)
            actual = first_signed_with_bits(lo, hi, mask, pattern)
            assert actual == expected
            counts["digit_DP_bruteforce_crosschecks"] += 1

    # Factorwise exhaustive byte proof: all W/replacement pairs; all S/x pairs.
    for p in PRIMES:
        for weight in range(-128, 128):
            blind = False
            for replacement in range(-128, 128):
                if replacement == weight:
                    continue
                blind |= (replacement - weight) % p == 0
                counts["weight_delta_residue_checks"] += 1
            assert (not blind) == (128 - p <= weight <= p - 129)
        for scale in range(1, 256):
            for activation in range(-128, 128):
                if activation == 0:
                    continue
                assert ((scale * activation) % p == 0) == (scale == p)
                counts["scale_activation_factor_checks"] += 1

    audits = [range_bit_audit(p, length, check)
              for p in (239, 251) for length in (8, 16, 64, 512) for check in (False, True)]
    for audit in audits:
        if audit["modulus"] == 239 or audit["L"] == 8 or audit["physical_kind"] == "CHECK":
            assert audit["inside_range_blind_patterns"] == 0
        else:
            assert audit["inside_range_blind_patterns"] > 0
    assert range_bit_audit(251, 8, max_bits=3)["inside_range_blind_patterns"] > 0

    rng = random.Random(0x251239)
    fixture_counts = []
    for p in (239, 251):
        for block_size in (1, 8):
            length = 8
            weights = [[rng.randint(128 - p, p - 129) for _ in range(length)] for _ in range(60)]
            allowed_scales = [s for s in range(256) if s != p]
            scales = [[rng.choice(allowed_scales) for _ in range(length // block_size)] for _ in range(60)]
            u = [[w * scales[i][j // block_size] for j, w in enumerate(row)] for i, row in enumerate(weights)]
            x = [rng.randrange(-128, 128) for _ in range(length)]
            y, z, dm, cm = ref.encode(u, x, p)
            assert p in certify(weights, scales, block_size)["candidate_primes"]
            clean = y + z
            c = Counter()

            def verify(location, changed, kind, guarantee=True):
                if changed == clean[location]:
                    c["masked_faults"] += 1
                    return
                assert MIN32 <= changed <= MAX32
                observed = clean.copy()
                observed[location] = changed
                data, checks = observed[:60], observed[60:]
                got, status = ref.decode(data, checks, p, dm, cm)
                candidates = oracle_data_candidates(data, checks, p, dm, cm)
                assert tuple(y) in candidates
                expected = list(next(iter(candidates))) if len(candidates) == 1 else None
                assert got == expected
                assert got is None or got == y
                if guarantee:
                    assert got == y
                if kind in ("one_bit_physical_cases", "two_bit_physical_cases"):
                    # The new bit guarantee needs only universal physical
                    # intervals, not activation-specific/actual-W metadata.
                    universal_dm = [(*bounds(length), 1)] * 60
                    universal_cm = [(*bounds(length, True), 1)] * 4
                    assert ref.decode(data, checks, p, universal_dm, universal_cm)[0] == y
                    c["universal_range_decoder_crosschecks"] += 1
                c[kind] += 1
                c[status] += 1

            for location in range(64):
                for bit in range(32):
                    verify(location, signed32(clean[location] ^ (1 << bit)), "one_bit_physical_cases")
                # Full 496 two-bit masks for p251/B8: strongest new claim.
                pairs = itertools.combinations(range(32), 2) if (p == 251 and block_size == 8) else ((0, 25), (6, 31))
                for low, high in pairs:
                    verify(location, signed32(clean[location] ^ (1 << low) ^ (1 << high)), "two_bit_physical_cases")
                for changed in (MIN32, MAX32, clean[location] + p, clean[location] - p):
                    if MIN32 <= changed <= MAX32:
                        verify(location, changed, "arbitrary_or_p_multiple_cases", False)
            for location in range(60):
                column = location % length
                weight, scale = weights[location][column], scales[location][column // block_size]
                for replacement in range(-128, 128):
                    error = (replacement - weight) * scale * x[column]
                    assert error == 0 or error % p
                    verify(location, y[location] + error, "DATA_weight_byte_cases")
            fixture_counts.append({"modulus": p, "block_size": block_size, "counts": dict(c)})
            counts.update(c)

    witnesses = []
    # Both are valid B8 scale traces, with no reference-dependent synthetic bounds.
    for length, row, x, original, changed, bits in (
        (8, [5, 1] + [0] * 6, [1] + [0] * 7, 5, 256, [0, 2, 8]),
        (16, [32385] * 8 + [32131] * 7 + [253], [0] * 16, 0, 33554433, [0, 25]),
    ):
        y, z, dm, cm = ref.encode([row.copy() for _ in range(60)], x, 251)
        assert y[0] == original and signed32(original ^ sum(1 << bit for bit in bits)) == changed
        data = y.copy()
        data[0] = changed
        result, status = ref.decode(data, z, 251, dm, cm)
        candidates = oracle_data_candidates(data, z, 251, dm, cm)
        assert result is None and status == "DUE" and len(candidates) >= 2
        witnesses.append({"L": length, "modulus": 251, "U_row": row, "activation": x,
                          "old": original, "new": changed, "bits": bits,
                          "data_metadata": dm[0], "distinct_DATA_hypotheses": len(candidates), "status": status})

    # Two valid input codewords and single-output faults give the SAME packet.
    # This is a boundary for a decoder that uses W/S-derived metadata, not x itself.
    p = 251
    u = [[0] * 8 for _ in range(60)]
    u[0][0], u[1][0] = p, -p
    first = ref.encode(u, [0] * 8, p)
    second = ref.encode(u, [1] + [0] * 7, p)
    assert first[1] == second[1] == [0, 0, 0, 0]
    received = [p, 0] + [0] * 58
    assert ref.decode(received, first[1], p, first[2], first[3])[0] is None
    witnesses.append({"kind": "scale_equals_modulus_two_input_ambiguity", "modulus": p,
                      "gold_A_prefix": first[0][:2], "gold_B_prefix": second[0][:2],
                      "received_prefix": received[:2], "physical_CHECKs": first[1],
                      "DATA_error": p, "status": "DUE"})

    # The existing fixed-positive-exact-sum uniform-word lower bound is unchanged.
    lower_bounds = []
    for length in (8, 16, 64, 512):
        for p in (239, 251):
            width = 8323200 * length
            lower_bounds.append({"L": length, "modulus": p, "bad_values_upper": width // p,
                                 "denominator": (1 << 32) - 1,
                                 "correct_lower_percent": 100 * (1 - (width // p) / ((1 << 32) - 1))})
    for p in PRIMES:
        lo, hi = -127, 385
        for value in range(lo, hi + 1):
            direct = sum(other != value and (other - value) % p == 0 for other in range(lo, hi + 1))
            formula = (value - lo) // p + (hi - value) // p
            assert direct == formula <= (hi - lo) // p
            counts["uniform_bound_integer_crosschecks"] += 1

    return {"status": "PASS", "scope": "synthetic exact integer arithmetic; no RTL/PPA/physical BER claims",
            "seed": "0x251239", "reference_path": str(REFERENCE.relative_to(ROOT)),
            "reference_sha256": hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "counts": dict(counts), "range_bit_audits": audits, "fixtures": fixture_counts,
            "counterexamples": witnesses, "uniform_word_bounds": lower_bounds,
            "prime_byte_intervals": [{"p": p, "safe_weight_min": 128-p, "safe_weight_max": p-129} for p in PRIMES]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, help="JSON with weights, scales, block_size; 60 DATA rows")
    parser.add_argument("--fault-class", choices=("weight_byte", "weight_bit"), default="weight_byte")
    parser.add_argument("--allow-two-bit-gaps", action="store_true", help="Do not require a two-output-bit certificate")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.trace:
        trace = json.loads(args.trace.read_text())
        result = certify(trace["weights"], trace["scales"], trace.get("block_size", 8),
                         not args.allow_two_bit_gaps, args.fault_class)
        result["input_sha256"] = hashlib.sha256(args.trace.read_bytes()).hexdigest()
    else:
        result = self_test()
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    print(rendered)


if __name__ == "__main__":
    main()
