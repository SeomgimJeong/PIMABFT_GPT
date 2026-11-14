#!/usr/bin/env python3
"""Bounded offline joint-reachability extension of scale range/GCD certification.

Retains (fault block dot, competing physical row output) correlation. All
unconditioned columns, including other blocks, are included in the remainder.
Resource limits fail closed to NO_CERTIFICATE, never an exclusion. Runtime
and PIM computation are unchanged. A surviving projection is not a DUE proof.
"""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform

import scale_byte_certificate as base
import scale_pruning_certificate as previous

DEFAULT_LIMITS = {"max_slice_trials": 1000000, "max_trials_per_slice": 65536,
                  "max_remainder_span": 1000000}


def support_solutions(weights, target, budget, counts):
    """Exact solutions on NONZERO support, or None when a trial limit binds.

    weights is the full block row. Returns (indices, solutions); each solution
    has one activation for each index. One pivot is solved algebraically.
    budget contains the three DEFAULT_LIMITS plus remaining_slice_trials.
    """
    indices = tuple(i for i, w in enumerate(weights) if w)
    if not indices:
        return (indices, ((),)) if target == 0 else (indices, ())
    trials = 256**(len(indices)-1)
    if trials > budget["max_trials_per_slice"] or trials > budget["remaining_slice_trials"]:
        counts["slice_budget_refusals"] += 1
        return None
    budget["remaining_slice_trials"] -= trials
    counts["slice_prefix_trials"] += trials
    counts["slices_constructed"] += 1
    pivot = max(indices, key=lambda i: abs(weights[i]))
    free = tuple(i for i in indices if i != pivot)
    answers = []
    for prefix in itertools.product(range(-128, 128), repeat=len(free)):
        residual = target-sum(weights[i]*x for i, x in zip(free, prefix))
        if residual % weights[pivot]:
            continue
        value = residual//weights[pivot]
        if not -128 <= value <= 127:
            continue
        assigned = dict(zip(free, prefix)); assigned[pivot] = value
        answers.append(tuple(assigned[i] for i in indices))
    counts["slice_solutions"] += len(answers)
    return indices, tuple(answers)


def remainder_model(coefficients, max_span, counts):
    """Exact GCD-compressed bitset when bounded; otherwise range/GCD superset."""
    coefficients = tuple(c for c in coefficients if c)
    metadata = base.row_metadata(coefficients)
    gcd = metadata[2]
    if not gcd:
        return metadata, (0, 0, 1), 1
    reduced = tuple(c//gcd for c in coefficients)
    span = 255*sum(map(abs, reduced))
    if span > max_span:
        counts["remainder_interval_fallbacks"] += 1
        return metadata, None, gcd
    counts["remainder_exact_bitsets"] += 1
    counts["remainder_bitset_span_sum"] += span+1
    return metadata, base.reachable_dots(reduced), gcd


def shifted_remainder_possible(offset, shift, model, row_metadata):
    """Existence in the exact remainder set, or conservative interval/GCD set."""
    metadata, reach, gcd = model
    contribution = offset+shift
    if not previous.target_may_be_valid(contribution, metadata, row_metadata):
        return False
    if reach is None:
        return True
    lo, hi, bits = reach
    lower = max(lo, -((-(row_metadata[0]-contribution))//gcd))
    upper = min(hi, (row_metadata[1]-contribution)//gcd)
    return lower <= upper and bool((bits >> (lower-lo)) & ((1 << (upper-lower+1))-1))


def joint_row_possible(row, metadata, start, solutions, shift, max_remainder_span, counts):
    """Does any x with this block dot permit the competitor's shifted value?

    Exact on fault support. All other coordinates remain independent of that
    support, including W=0 coordinates INSIDE the fault block. Only remainder
    fallback relaxes reachability; target/competitor co-validity is not tested.
    """
    indices, activations = solutions
    selected = tuple(start+i for i in indices)
    selected_set = set(selected)
    rest = tuple(c for j, c in enumerate(row) if j not in selected_set)
    model = remainder_model(rest, max_remainder_span, counts)
    offsets = {sum(row[j]*x for j, x in zip(selected, assignment)) for assignment in activations}
    counts["joint_row_queries"] += 1
    counts["conditioned_row_values"] += len(offsets)
    return any(shifted_remainder_possible(value, shift, model, metadata) for value in offsets)


def competitor_row(encoded, lane, error, label):
    """Physical candidate's normal coefficients, metadata and proposed shift."""
    data, checks, signs, _, ne, dm, cm = encoded
    if label.startswith("DATA"):
        j = int(label[4:]); assert j != lane
        return data[j], dm[j], -signs[j]*signs[lane]*error
    r = int(label[5:]); assert 0 <= r < ne and error % (256**r) == 0
    return checks[r], cm[r], signs[lane]*error//(256**r)


def certify_block(trace, encoded, lane, block_index, modulus, fault_class, budget, counts):
    coarse = previous.certify_block(trace, encoded, lane, block_index, modulus, fault_class)
    if coarse["status"] == "CERTIFIED":
        return coarse
    block = trace["block_size"]; start = block_index*block; stop = start+block
    weights = tuple(trace["weights"][lane][start:stop])
    scale = trace["scales"][lane][block_index]
    targets = {q: previous.blind_dots(weights, q)
               for q in base.replacement_classes(scale, modulus, fault_class)}
    rest = base.row_metadata(encoded[0][lane][:start]+encoded[0][lane][stop:])
    replacements = range(256) if fault_class == "scale_byte" else [scale^(1<<k) for k in range(8)]
    slices = {}
    for new in replacements:
        delta = new-scale
        if not delta:
            continue
        period = modulus//math.gcd(modulus, abs(delta))
        for dot in targets[period]:
            error = delta*dot
            counts["joint_stage_blind_pairs"] += 1
            if not previous.target_may_be_valid(new*dot, rest, encoded[5][lane]):
                counts["joint_stage_target_exclusions"] += 1
                continue
            competitors = previous.possible_competitors(lane, error, encoded)
            if not competitors:
                counts["joint_stage_coarse_competitor_exclusions"] += 1
                continue
            if dot not in slices:
                slices[dot] = support_solutions(weights, dot, budget, counts)
            solutions = slices[dot]
            if solutions is None:
                return {"status":"NO_CERTIFICATE", "basis":"joint_resource_limit",
                        "witness":{"block_dot":dot,"replacement_scale":new,"error":error,
                                   "possible_competitors":competitors,"is_full_DUE_witness":False}}
            remaining = []
            for label in competitors:
                row, metadata, shift = competitor_row(encoded, lane, error, label)
                if joint_row_possible(row, metadata, start, solutions, shift,
                                      budget["max_remainder_span"], counts):
                    remaining.append(label)
                else:
                    counts["joint_excluded_"+("DATA" if label.startswith("DATA") else "CHECK")] += 1
            if remaining:
                return {"status":"NO_CERTIFICATE", "basis":"joint_projection_unresolved",
                        "witness":{"block_dot":dot,"replacement_scale":new,"error":error,
                                   "possible_competitors":remaining,"is_full_DUE_witness":False}}
    return {"status":"CERTIFIED", "basis":"joint_reachability"}


def certify_trace(trace, modulus=63157, fault_class="scale_byte", **limits):
    if fault_class not in ("scale_byte", "scale_bit"):
        raise ValueError("fault class must be scale_byte or scale_bit")
    if any(k not in DEFAULT_LIMITS or type(v) is not int or v < 0 for k, v in limits.items()):
        raise ValueError("limits must be known nonnegative integers")
    budget = {**DEFAULT_LIMITS, **limits}
    limits = budget.copy(); budget["remaining_slice_trials"] = budget["max_slice_trials"]
    try:
        encoded = base.validate_trace(trace, modulus)
    except ValueError as exc:
        if str(exc) == "exact CHECK packing certificate failed":
            return {"status":"NO_CERTIFICATE", "reason":"exact_CHECK_packing"}
        raise
    failures, bases, counts = [], Counter(), Counter()
    for lane in range(60):
        for b in range(len(trace["scales"][lane])):
            result = certify_block(trace, encoded, lane, b, modulus, fault_class, budget, counts)
            bases[result["basis"]] += 1
            if result["status"] != "CERTIFIED":
                failures.append({"lane":lane,"block":b,**result})
    return {"status":"CERTIFIED" if not failures else "NO_CERTIFICATE",
            "criterion":"existing range/GCD pruning plus bounded joint physical-row reachability",
            "modulus":modulus,"fault_class":fault_class,"L":len(trace["weights"][0]),
            "block_size":trace["block_size"],"blocks_checked":sum(bases.values()),
            "block_bases":dict(bases),"counts":dict(counts),"limits":limits,
            "failed_blocks":len(failures),"first_failures":failures[:8],
            "physical_lanes":{"DATA":60,"CHECK":4},
            "packing":"exact2+mod2" if modulus>256 else "exact3+mod1",
            "scope":"one DATA execution scale for one whole block; intended metadata and CHECK trusted",
            "limitations":"sufficient only; independent target/competitor projections; bounded offline cost; no shared/control/CHECK-scale/persistent-multiblock guarantee",
            "additional_PIM_MAC_rounds":0,"additional_runtime_decoder_operations":0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace",type=Path,required=True)
    parser.add_argument("--modulus",type=int,choices=base.MODULI,default=63157)
    parser.add_argument("--fault-class",choices=("scale_byte","scale_bit"),default="scale_byte")
    parser.add_argument("--output",type=Path)
    for key,value in DEFAULT_LIMITS.items():
        parser.add_argument("--"+key.replace("_","-"),type=int,default=value)
    args = parser.parse_args(); raw=args.trace.read_bytes()
    result=certify_trace(json.loads(raw),args.modulus,args.fault_class,
                         **{key:getattr(args,key) for key in DEFAULT_LIMITS})
    result.update(input_sha256=hashlib.sha256(raw).hexdigest(),python=platform.python_version(),
                  source_sha256={Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                 for p in (__file__,base.__file__,previous.__file__)})
    output=json.dumps(result,indent=2)+"\n"
    if args.output: args.output.write_text(output)
    print(output,end="")


if __name__ == "__main__":
    main()
