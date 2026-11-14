#!/usr/bin/env python3
"""Offline sufficient scale-fault certificate using existing range/GCD pruning.

One DATA execution scale changes for one whole block; intended metadata and
all CHECK computation remain trusted. All signed INT8 activations are covered.
No runtime decoder operation or PIM operation is added. NO_CERTIFICATE is not
a DUE witness: the remaining interval/GCD alternatives can be unreachable.
"""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import platform

import scale_byte_certificate as base


@lru_cache(maxsize=256)
def blind_dots(weights, period):
    lo, hi, reach = base.reachable_dots(weights)
    return tuple(u for u in range(-((-lo)//period)*period, hi+1, period)
                 if u and (reach >> (u-lo)) & 1)


def shifted_overlap(delta, metadata):
    """Necessary for two valid values in one row to differ by nonzero delta."""
    lo, hi, gcd = metadata
    return bool(gcd and abs(delta) <= hi-lo and delta % gcd == 0)


def target_may_be_valid(new_block_dot, rest_metadata, row_metadata):
    """Necessary condition only; rest's exact reachable set is relaxed.

    Normal row gcd divides rest gcd. Both congruences then require the block
    contribution divisible by row gcd. gcd=0 means the exact singleton {0}.
    """
    rest_lo, rest_hi, rest_gcd = rest_metadata
    lo, hi, gcd = row_metadata
    if gcd == 0:
        assert rest_gcd == 0 and rest_lo == rest_hi == lo == hi == 0
        return new_block_dot == 0
    assert rest_gcd % gcd == 0
    if new_block_dot % gcd:
        return False
    lower = max(rest_lo, lo-new_block_dot)
    upper = min(rest_hi, hi-new_block_dot)
    if lower > upper:
        return False
    if rest_gcd == 0:
        return lower <= 0 <= upper
    return -((-lower)//rest_gcd)*rest_gcd <= upper


def possible_competitors(lane, error, encoded):
    """Overapproximate ALL alternative physical hypotheses for a blind e.

    DATA signs change only shift direction, irrelevant to overlap width/GCD.
    Every modular CHECK hypothesis is excluded by the nonzero exact syndrome.
    """
    _, _, _, _, exact_count, dm, cm = encoded
    candidates = [f"DATA{j}" for j, meta in enumerate(dm)
                  if j != lane and shifted_overlap(error, meta)]
    for r in range(exact_count):
        unit = 256**r
        if error % unit == 0 and shifted_overlap(error//unit, cm[r]):
            candidates.append(f"CHECK{r}")
    return candidates


def certify_block(trace, encoded, lane, block_index, modulus, fault_class):
    block = trace["block_size"]
    start, stop = block_index*block, (block_index+1)*block
    weights = tuple(trace["weights"][lane][start:stop])
    scale = trace["scales"][lane][block_index]
    classes = base.replacement_classes(scale, modulus, fault_class)
    targets = {q: blind_dots(weights, q) for q in classes}
    if not any(targets.values()):
        return {"status":"CERTIFIED", "basis":"no_nonzero_blind_error"}
    if encoded[5][lane][2] == 0:
        # A nonzero scale error must leave the singleton normal row {0}.
        return {"status":"CERTIFIED", "basis":"intended_zero_row"}
    intended_row = encoded[0][lane]
    rest = base.row_metadata(intended_row[:start]+intended_row[stop:])
    replacements = range(256) if fault_class == "scale_byte" else [scale ^ (1 << k) for k in range(8)]
    counts = Counter()
    for new in replacements:
        delta = new-scale
        if not delta:
            continue
        period = modulus//math.gcd(modulus, abs(delta))
        for dot in targets[period]:
            error = delta*dot
            counts["blind_pairs_examined"] += 1
            if not target_may_be_valid(new*dot, rest, encoded[5][lane]):
                counts["excluded_by_target_range_gcd"] += 1
                continue
            competitors = possible_competitors(lane, error, encoded)
            if not competitors:
                counts["excluded_all_competitors"] += 1
                continue
            return {"status":"NO_CERTIFICATE", "basis":"unresolved_relaxation", "counts":dict(counts),
                    "witness": {"block_activation":base.activation_witness(weights,dot),
                                "block_dot":dot, "intended_scale":scale, "replacement_scale":new,
                                "error":error, "possible_competitors":competitors,
                                "is_full_DUE_witness":False}}
    return {"status":"CERTIFIED", "basis":"existing_range_gcd_pruning", "counts":dict(counts)}


def certify_trace(trace, modulus=63157, fault_class="scale_byte"):
    if fault_class not in ("scale_byte", "scale_bit"):
        raise ValueError("fault class must be scale_byte or scale_bit")
    try:
        encoded = base.validate_trace(trace, modulus)
    except ValueError as exc:
        if str(exc) == "exact CHECK packing certificate failed":
            return {"status":"NO_CERTIFICATE", "reason":"exact_CHECK_packing"}
        raise
    failed, bases, counts = [], Counter(), Counter()
    for lane in range(60):
        for block_index in range(len(trace["scales"][lane])):
            result = certify_block(trace, encoded, lane, block_index, modulus, fault_class)
            bases[result["basis"]] += 1
            counts.update(result.get("counts",{}))
            if result["status"] != "CERTIFIED":
                failed.append({"lane":lane, "block":block_index, **result})
    return {"status":"CERTIFIED" if not failed else "NO_CERTIFICATE",
            "criterion":"no blind error OR existing complete physical range/GCD pruning proves unique DATA",
            "modulus":modulus, "fault_class":fault_class, "L":len(trace["weights"][0]),
            "block_size":trace["block_size"], "blocks_checked":sum(bases.values()),
            "block_bases":dict(bases), "counts":dict(counts), "failed_blocks":len(failed),
            "first_failures":failed[:8], "physical_lanes":{"DATA":60,"CHECK":4},
            "packing":"exact2+mod2" if modulus>256 else "exact3+mod1",
            "scope":"one DATA execution scale for one whole block; intended metadata/precompute trusted",
            "limitations":"sufficient only; no shared/control/CHECK-scale/persistent-multiblock guarantee",
            "additional_PIM_MAC_rounds":0, "additional_runtime_decoder_operations":0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace",type=Path,required=True)
    parser.add_argument("--modulus",type=int,choices=base.MODULI,default=63157)
    parser.add_argument("--fault-class",choices=("scale_byte","scale_bit"),default="scale_byte")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    raw=args.trace.read_bytes()
    result=certify_trace(json.loads(raw),args.modulus,args.fault_class)
    result.update(input_sha256=hashlib.sha256(raw).hexdigest(),python=platform.python_version(),
                  source_sha256={Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                 for p in (__file__,base.__file__)})
    output=json.dumps(result,indent=2)+"\n"
    if args.output:
        args.output.write_text(output)
    print(output,end="")


if __name__ == "__main__":
    main()
