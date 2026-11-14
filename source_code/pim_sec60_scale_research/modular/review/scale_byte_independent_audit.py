#!/usr/bin/env python3
"""Independent exact arithmetic review of one DATA execution-scale fault.

No model traces, probabilities, runtime changes, RTL, or PPA are measured.
Only the final comparison imports the implementation under review. Core
reachability uses full 256-choice convolution, not its binary-choice code.
"""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import sys


def factor(n):
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


@lru_cache(maxsize=128)
def dotset(weights, domain=range(-128, 128)):
    """All reachable dots by bounded multiple-choice bitset convolution.

    Inductively, bit j means sum=min_sum+j. For each weight, OR one
    shifted copy for EVERY legal activation. This is exact, including holes.
    The state count is at most 255*sum(abs(W))+1, not 256**len(W).
    """
    offset, bits = 0, 1
    for w in weights:
        terms = {w * x for x in domain}
        base = min(terms)
        nxt = 0
        for term in terms:
            nxt |= bits << (term - base)
        offset += base
        bits = nxt
    return offset, offset + bits.bit_length() - 1, bits


def has(bits, index):
    return index >= 0 and bool((bits >> index) & 1)


def nonzero_multiples(weights, q):
    lo, hi, bits = dotset(weights)
    return [v for v in range(-((-lo) // q) * q, hi + 1, q)
            if v and has(bits, v - lo)]


def universal_target(products, target, count):
    """Find count legal (W,x) products summing to target using deficit DP.

    Every term <=ceiling, so deficits are nonnegative; discarding deficits
    above count*ceiling-target cannot remove a solution. Zero W permits
    support <=count. No assumption that W or x is symmetric is used.
    """
    ceiling = max(products)
    deficit = count * ceiling - target
    if deficit < 0:
        return None
    options = {ceiling - v: pair for v, pair in products.items()
               if ceiling - v <= deficit}
    mask = (1 << (deficit + 1)) - 1
    layers = [1]
    for _ in range(count):
        nxt = 0
        for d in options:
            nxt |= layers[-1] << d
        layers.append(nxt & mask)
    if not has(layers[-1], deficit):
        return None
    result, total = [], 0
    for layer in range(count, 0, -1):
        for d, pair in options.items():
            if d <= deficit and has(layers[layer - 1], deficit - d):
                result.append(pair)
                total += ceiling - d
                deficit -= d
                break
        else:
            raise AssertionError("DP backtracking failed")
    assert deficit == 0
    assert total == target
    return result


def universal_multiple(q, count, magnitude):
    products = {w * x: (w, x)
                for w in range(-magnitude, min(magnitude, 127) + 1)
                for x in range(-128, 128)}
    low, high = count * min(products), count * max(products)
    for target in range(q, high + 1, q):
        witness = universal_target(products, target, count)
        if witness:
            assert sum(w * x for w, x in witness) == target
            return witness
    # Negate the product values, retaining the original legal W/x pairs.
    # This handles the asymmetric -128 edge without assuming symmetry.
    reversed_products = {-v: pair for v, pair in products.items()}
    for target in range(q, -low + 1, q):
        witness = universal_target(reversed_products, target, count)
        if witness:
            assert sum(w * x for w, x in witness) == -target
            return witness
    return None


def sharp_boundaries():
    expected = {
        461: [None, 3, 2, 1, 1, 1, 1, 1],
        63157: [None, None, None, 128, 101, 83, 72, 63],
        65521: [None, None, None, None, 105, 87, 74, 66],
    }
    rows, tested = [], 0
    for q in expected:
        assert min(factor(q)) > 128
        for count in range(1, 9):
            first, found = None, None
            # With one term q|W*x implies a prime factor >128 divides W
            # or x; impossible for a nonzero product of signed INT8s.
            if count > 1:
                lower = (q + 128 * count - 1) // (128 * count)
                for magnitude in range(lower, 129):
                    tested += 1
                    found = universal_multiple(q, count, magnitude)
                    if found:
                        first = magnitude
                        break
            assert first == expected[q][count - 1]
            rows.append({"dot_period": q, "maximum_support": count,
                         "largest_universally_safe_magnitude": 128 if first is None else first - 1,
                         "first_unsafe_magnitude": first,
                         "witness_weights": [w for w, _ in found] if found else None,
                         "witness_activations": [x for _, x in found] if found else None})
    return rows, tested


def independent_candidates(words, encoded, p):
    """Solve each physical hypothesis, then check the defining equations.

    This uses direct corrected-word equations, not slope*syndrome matching.
    The fixtures have nonzero exact discrepancy, so modular CHECK faults
    cannot repair the exact equation and are excluded by that equation.
    """
    _, _, signs, slopes, exact_count, dm, cm = encoded
    assert exact_count == 2
    def valid(value, meta):
        lo, hi, gcd = meta
        return lo <= value <= hi and (value % gcd == 0 if gcd else value == 0)
    def equations(candidate):
        data, checks = candidate[:60], candidate[60:]
        if not all(valid(v, m) for v, m in zip(candidate, dm + cm)):
            return False
        return (sum(s * v for s, v in zip(signs, data)) == checks[0] + 256 * checks[1]
                and (sum(s * t * v for s, t, v in zip(signs, slopes, data))
                     - checks[2] - 256 * checks[3]) % p == 0)
    exact = words[60] + 256 * words[61]
    data_total = sum(s * v for s, v in zip(signs, words[:60]))
    assert exact != data_total
    answers = set()
    for lane in range(62):
        candidate = list(words)
        if lane < 60:
            other = sum(signs[j] * words[j] for j in range(60) if j != lane)
            candidate[lane] = signs[lane] * (exact - other)
        else:
            unit = 256 ** (lane - 60)
            other = sum(words[60 + j] * 256 ** j for j in range(2) if 60 + j != lane)
            numerator = data_total - other
            if numerator % unit:
                continue
            candidate[lane] = numerator // unit
        if equations(candidate):
            answers.add(tuple(candidate[:60]))
    return answers


def fixture(weights, activations, replacement):
    weights = weights + [0] * (8 - len(weights))
    activations = activations + [0] * (8 - len(activations))
    return {"weights": [weights.copy(), weights.copy()] + [[0] * 8 for _ in range(58)],
            "scales": [[1] for _ in range(60)], "block_size": 8,
            "signs": [1, -1] + [1] * 58}, activations, replacement


def audit_main(main_path):
    sys.path.insert(0, str(main_path.parent))
    spec = importlib.util.spec_from_file_location("scale_main_under_review", main_path)
    main = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(main)
    rng = random.Random(6315765521)
    vectors = [(), (0,) * 8, (-128,) * 8, (127,) * 8,
               (-3, 1, 0, 0, 0, 0, 0, 0), (127, 127, 127, 126, 0, 0, 0, 0)]
    vectors += [tuple(rng.randrange(-128, 128) for _ in range(8)) for _ in range(24)]
    for weights in vectors:
        assert dotset(weights) == main.reachable_dots(weights)
    replacements, bit_replacements = 0, 0
    for p in (63157, 65521):
        for scale in range(256):
            classes = set()
            bit_classes = set()
            for new in range(256):
                if new == scale:
                    continue
                delta = new - scale
                observed = p // math.gcd(p, delta)
                expected = 461 if p == 63157 and abs(delta) == 137 else p
                assert observed == expected
                classes.add(observed)
                replacements += 1
            for bit in range(8):
                new = scale ^ (1 << bit)
                delta = new - scale
                assert abs(delta) == 1 << bit
                assert math.gcd(p, delta) == 1
                bit_classes.add(p // math.gcd(p, delta))
                bit_replacements += 1
            assert classes == set(main.replacement_classes(scale, p, "scale_byte"))
            assert bit_classes == set(main.replacement_classes(scale, p, "scale_bit"))
            if p == 63157:
                assert (461 not in classes) == (119 <= scale <= 136)
    comparisons = 0
    for weights in vectors:
        for p in (63157, 65521):
            for scale in (0, 1, 118, 119, 136, 137, 255):
                for kind in ("scale_byte", "scale_bit"):
                    expected = any(nonzero_multiples(weights, q)
                                   for q in main.replacement_classes(scale, p, kind))
                    result = main.certify_block(weights, scale, p, kind)
                    assert (result["status"] == "BLIND_REACHABLE") == expected
                    if expected:
                        w = result["witness"]
                        assert all(-128 <= x <= 127 for x in w["activation"])
                        assert sum(a * x for a, x in zip(weights, w["activation"])) == w["block_dot"]
                    comparisons += 1
    cases = [
        ("p63157_byte", 63157, "scale_byte",
         fixture([127, 127, 127, 126], [-43, 0, 0, 47], 138)),
        ("p63157_bit", 63157, "scale_bit",
         fixture([-63, -63, -63, -63, -63, 63, -62, 60],
                 [-128, -128, -128, -128, -128, 127, -128, 115], 0)),
        ("p65521_bit", 65521, "scale_bit",
         fixture([-66, -66, -66, -66, -66, -66, 66, 61],
                 [-128, -128, -128, -128, -128, -128, 124, 109], 0)),
    ]
    witness_results = []
    for name, p, kind, (trace, x, replacement) in cases:
        encoded = main.validate_trace(trace, p)
        physical = encoded[0] + encoded[1]
        golden = [sum(w * a for w, a in zip(row, x)) for row in physical]
        words = golden.copy()
        words[0] *= replacement
        answer = independent_candidates(words, encoded, p)
        assert answer == main.physical_candidates(words, encoded, p)
        assert tuple(golden[:60]) in answer and len(answer) == 2
        assert main.certify_trace(trace, p, kind)["status"] == "NO_CERTIFICATE"
        witness_results.append({"name": name, "modulus": p, "fault_class": kind,
                                "weights": trace["weights"][0], "activation": x,
                                "intended_scale": 1, "replacement_scale": replacement,
                                "block_dot": golden[0], "error": words[0] - golden[0],
                                "observed_first_two_DATA": words[:2],
                                "candidate_first_two_DATA": sorted([list(v[:2]) for v in answer]),
                                "candidate_count": len(answer), "exact2_mod2_packing": "PASS"})
    return {"full_reachable_bitset_comparisons": len(vectors),
            "byte_replacement_classifications": replacements,
            "bit_replacement_classifications": bit_replacements,
            "block_certificate_comparisons": comparisons,
            "packing_certified_decoder_DUE_witnesses": witness_results,
            "reviewed_main_sha256": hashlib.sha256(main_path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert factor(63157) == [137, 461]
    assert factor(65521) == [65521]
    tiny = 0
    for weights in itertools.product(range(-3, 4), repeat=3):
        explicit = {sum(w * x for w, x in zip(weights, xs))
                    for xs in itertools.product(range(-2, 3), repeat=3)}
        lo, hi, bits = dotset(weights, range(-2, 3))
        assert explicit == {v for v in range(lo, hi + 1) if has(bits, v - lo)}
        tiny += 1
    boundaries, checked = sharp_boundaries()
    result = {"status": "PASS", "scope": "independent exact finite arithmetic audit",
              "actual_UINT8_scale_trace_count": 0, "BER": "unmeasured", "RTL_PPA": "unmeasured",
              "factorizations": {"63157": [137, 461], "65521": [65521]},
              "tiny_domain_vectors": tiny, "universal_boundary_DP_instances": checked,
              "sharp_B8_boundaries": boundaries,
              "implementation_review": audit_main(Path(__file__).resolve().parents[1] / "scale_byte_certificate.py")}
    result["source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
