#!/usr/bin/env python3
"""Offline no-blind certificate for ONE lane-local execution scale fault.

Intended W/S, CHECK precompute and decoder metadata stay trusted. Exactly one
DATA scale byte used by one whole block changes to another UINT8 value. This
is a distinct conditional model, not protection of shared scale/control or
an existing trusted-execution-scale theorem. No runtime operation is added.
"""
import argparse
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import platform

from acc_update_certificate import limbs, row_metadata, MIN32, MAX32

MODULI = (239, 251, 63157, 65521)


def validate_trace(trace, modulus):
    if modulus not in MODULI:
        raise ValueError("supported moduli:239,251,63157,65521")
    w, s, block = trace["weights"], trace["scales"], trace["block_size"]
    if type(block) is not int or block < 8 or block % 8 or len(w) != 60 or len(s) != 60:
        raise ValueError("require60 rows and positive B8-aligned block size")
    length = len(w[0])
    if not 8 <= length <= 512 or length % block:
        raise ValueError("require L8..512 and complete scale blocks")
    if any(len(r) != length for r in w) or any(len(r) != length // block for r in s):
        raise ValueError("W/S shape mismatch")
    if any(type(v) is not int or not -128 <= v <= 127 for r in w for v in r):
        raise ValueError("weights must be signed INT8")
    if any(type(v) is not int or not 0 <= v <= 255 for r in s for v in r):
        raise ValueError("scales must be supplied UINT8 integers")
    signs = trace.get("signs") if modulus > 256 else [1] * 60
    if not isinstance(signs, list) or len(signs) != 60 or any(type(v) is not int or v not in (-1, 1) for v in signs):
        raise ValueError("two-limb modulus requires60 supplied packing signs")
    slopes = [(-1 if i % 2 else 1) * (i // 2 + 1) for i in range(60)] if modulus > 256 else list(range(1, 61))
    assert all(math.gcd(t, modulus) == 1 for t in slopes)
    assert all(math.gcd(a-b, modulus) == 1 for i, a in enumerate(slopes) for b in slopes[i+1:])
    u = [[v * s[i][j // block] for j, v in enumerate(r)] for i, r in enumerate(w)]
    exact_count = 2 if modulus > 256 else 3
    rows = [[] for _ in range(4)]
    for column in zip(*u):
        exact = sum(a*b for a, b in zip(signs, column))
        weighted = sum(a*b*c for a, b, c in zip(signs, slopes, column))
        low = -32896 if modulus > 256 else -128
        residue = low + (weighted-low) % modulus
        for r, digit in zip(rows, limbs(exact, exact_count) + limbs(residue, 4-exact_count)):
            r.append(digit)
    dm, cm = list(map(row_metadata, u)), list(map(row_metadata, rows))
    if not all(MIN32 <= lo <= hi <= MAX32 for lo, hi, _ in dm+cm):
        raise ValueError("normal physical range exceeds signed32")
    return u, rows, signs, slopes, exact_count, dm, cm


@lru_cache(maxsize=128)
def reachable_dots(weights, activation_bits=8):
    """Exact integer bitset; bit k iff min_dot+k is attainable.

    Translate each signed activation to z in[0,2**bits-1], reversing z for
    negative W. Eight binary choices represent every UINT8 z exactly once.
    No independent-activation probability or continuous-interval assumption.
    """
    a = 1 << (activation_bits-1)
    lo = -a*sum(max(v, 0) for v in weights) - (a-1)*sum(max(-v, 0) for v in weights)
    reach = 1
    for weight in weights:
        for bit in range(activation_bits):
            reach |= reach << (abs(weight) << bit)
    hi = lo + ((1 << activation_bits)-1)*sum(map(abs, weights))
    assert reach.bit_length() == hi-lo+1
    return lo, hi, reach


def activation_witness(weights, target):
    """Backtrack exact prefix reachability; output a legal signed INT8 x."""
    prefixes = [reachable_dots(tuple(weights[:i])) for i in range(len(weights)+1)]
    answer = []
    for i in range(len(weights)-1, -1, -1):
        lo, hi, bits = prefixes[i]
        for x in range(-128, 128):
            rest = target-weights[i]*x
            if lo <= rest <= hi and (bits >> (rest-lo)) & 1:
                answer.append(x)
                target = rest
                break
        else:
            raise AssertionError("unreachable witness target")
    assert target == 0
    return answer[::-1]


def replacement_classes(scale, modulus, fault_class):
    if fault_class not in ("scale_byte", "scale_bit"):
        raise ValueError("fault class must be scale_byte or scale_bit")
    replacements = range(256) if fault_class == "scale_byte" else [scale ^ (1 << k) for k in range(8)]
    classes = {}
    for new in replacements:
        delta = new-scale
        if delta:
            q = modulus // math.gcd(modulus, abs(delta))
            classes.setdefault(q, new)
    return classes


def certify_block(weights, scale, modulus, fault_class):
    lo, hi, reach = reachable_dots(tuple(weights))
    classes = replacement_classes(scale, modulus, fault_class)
    for q, new in sorted(classes.items()):
        for u in range(-((-lo)//q)*q, hi+1, q):
            if u and (reach >> (u-lo)) & 1:
                x = activation_witness(weights, u)
                error = (new-scale)*u
                assert sum(w*v for w, v in zip(weights, x)) == u and error and error % modulus == 0
                return {"status": "BLIND_REACHABLE", "dot_periods": sorted(classes),
                        "witness": {"activation": x, "block_dot": u, "intended_scale": scale,
                                    "replacement_scale": new, "error": error}}
    return {"status": "NO_NONZERO_BLIND_ERROR", "dot_periods": sorted(classes)}


def certify_trace(trace, modulus=63157, fault_class="scale_byte"):
    # Validate CHECK packing before emitting a correction certificate.
    try:
        _, _, _, _, _, dm, cm = validate_trace(trace, modulus)
    except ValueError as exc:
        if str(exc) == "exact CHECK packing certificate failed":
            return {"status": "NO_CERTIFICATE", "reason": "exact_CHECK_packing"}
        raise
    block = trace["block_size"]
    failed, scanned = [], 0
    for lane, weights in enumerate(trace["weights"]):
        for b, scale in enumerate(trace["scales"][lane]):
            result = certify_block(weights[b*block:(b+1)*block], scale, modulus, fault_class)
            scanned += 1
            if result["status"] == "BLIND_REACHABLE":
                failed.append({"lane": lane, "block": b, **result})
    return {"status": "CERTIFIED" if not failed else "NO_CERTIFICATE",
            "criterion": "exact all-INT8-activation absence of nonzero modulus-multiple error",
            "modulus": modulus, "fault_class": fault_class, "L": len(trace["weights"][0]),
            "block_size": block, "blocks_checked": scanned, "failed_blocks": len(failed),
            "first_failures": failed[:8], "physical_lanes": {"DATA":60, "CHECK":4},
            "packing": "exact2+mod2" if modulus > 256 else "exact3+mod1",
            "normal_range_checked": True, "max_physical_range_width": max(hi-lo for lo, hi, _ in dm+cm),
            "scope": "one DATA execution scale for one whole block; intended metadata/precompute trusted",
            "limitations": "failure is not decoder failure; no shared scale, metadata, CHECK-scale or persistent-multiblock guarantee",
            "additional_PIM_MAC_rounds":0, "additional_runtime_decoder_operations":0}


def physical_candidates(words, encoded, modulus):
    """Test-only restatement of existing full physical range/GCD pruning.

    For nonzero exact syndrome enumerate all DATA and exact CHECK hypotheses.
    Zero exact syndrome cannot hide a nonzero single DATA error. This helper
    adds no production decoder and does not use knowledge of injected faults.
    """
    _, _, signs, slopes, ne, dm, cm = encoded
    y, z = words[:60], words[60:]
    valid = lambda v, m: m[0] <= v <= m[1] and (v % m[2] == 0 if m[2] else v == 0)
    a = sum(s*v for s, v in zip(signs, y)) - sum(z[r]*256**r for r in range(ne))
    b = (sum(t*s*v for t, s, v in zip(slopes, signs, y)) - sum(z[ne+r]*256**r for r in range(4-ne))) % modulus
    bad = {i for i, v in enumerate(y) if not valid(v, dm[i])}
    if not a:
        return {tuple(y)} if not bad else set()
    results = set()
    if all(valid(v, m) for v, m in zip(z, cm)):
        for i in range(60):
            if bad <= {i} and slopes[i]*a % modulus == b and valid(y[i]-signs[i]*a, dm[i]):
                repaired = y.copy()
                repaired[i] -= signs[i]*a
                results.add(tuple(repaired))
    if not bad and not b:
        for r in range(ne):
            unit = 256**r
            if a % unit == 0 and valid(z[r]+a//unit, cm[r]) and all(valid(v, cm[k]) for k, v in enumerate(z) if k != r):
                results.add(tuple(y))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--modulus", type=int, choices=MODULI, default=63157)
    parser.add_argument("--fault-class", choices=("scale_byte", "scale_bit"), default="scale_byte")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = args.trace.read_bytes()
    result = certify_trace(json.loads(raw), args.modulus, args.fault_class)
    result.update(input_sha256=hashlib.sha256(raw).hexdigest(), python=platform.python_version(),
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    output = json.dumps(result, indent=2)+"\n"
    if args.output:
        args.output.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    main()
