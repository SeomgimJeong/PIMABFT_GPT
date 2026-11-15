#!/usr/bin/env python3
"""Bounded offline target/rival co-validity for scale range/GCD certification.

Retains the same fault-support assignment AND shared remainder activations
for the received target and each competing physical row. All other columns
and blocks are included as disjoint exact or conservative remainder sets.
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
import scale_pruning_certificate as coarse
import scale_joint_certificate as previous

DEFAULT_LIMITS = {**previous.DEFAULT_LIMITS, "max_shared_coordinates": 1,
                  "max_pair_trials_per_query": 65536,
                  "max_pair_trials": 1000000}


def covalid_rows_possible(target_row, target_metadata, target_shift,
                          rival_row, rival_metadata, rival_shift,
                          start, solutions, budget, counts):
    """True: unresolved co-validity; False: excluded; None: resource refusal.

    Fault-support assignments stay paired. Outside that support, coordinates
    affecting BOTH rows share one activation in the enumeration. Coordinates
    affecting just one row form disjoint independent remainder sets, including
    same-block zero fault weights and every untouched block. Exact reachability
    can be replaced only by a safe interval/GCD superset, never by truncation.
    The bounds count all offset-pair/shared-assignment trials before querying.
    """
    indices, activations = solutions
    selected = tuple(start+i for i in indices)
    selected_set = set(selected)
    offsets = {(sum(target_row[j]*x for j, x in zip(selected, assignment)),
                sum(rival_row[j]*x for j, x in zip(selected, assignment)))
               for assignment in activations}
    counts["covalid_queries"] += 1
    counts["conditioned_offset_pairs"] += len(offsets)
    if not offsets:
        return False
    shared = tuple(j for j, (a, b) in enumerate(zip(target_row, rival_row))
                   if j not in selected_set and a and b)
    counts["shared_coordinates_seen"] += len(shared)
    if len(shared) > budget["max_shared_coordinates"]:
        counts["shared_coordinate_limit_refusals"] += 1
        return None
    trials = len(offsets)*256**len(shared)
    if (trials > budget["max_pair_trials_per_query"] or
            trials > budget["remaining_pair_trials"]):
        counts["pair_trial_limit_refusals"] += 1
        return None
    # Reserve a complete query, even if an early survivor ends the loop. This
    # makes budget behavior deterministic and avoids claiming partial exclusion.
    budget["remaining_pair_trials"] -= trials
    counts["pair_trials_reserved"] += trials
    target_only = tuple(a for j, (a, b) in enumerate(zip(target_row, rival_row))
                        if j not in selected_set and a and not b)
    rival_only = tuple(b for j, (a, b) in enumerate(zip(target_row, rival_row))
                       if j not in selected_set and b and not a)
    models = [previous.remainder_model(row, budget["max_remainder_span"], counts)
              for row in (target_only, rival_only)]
    for target_offset, rival_offset in sorted(offsets):
        for values in itertools.product(range(-128, 128), repeat=len(shared)):
            counts["pair_trials_executed"] += 1
            target_value = target_offset+sum(target_row[j]*x for j, x in zip(shared, values))
            if not previous.shifted_remainder_possible(target_value, target_shift,
                                                       models[0], target_metadata):
                continue
            rival_value = rival_offset+sum(rival_row[j]*x for j, x in zip(shared, values))
            if previous.shifted_remainder_possible(rival_value, rival_shift,
                                                   models[1], rival_metadata):
                counts["covalid_survivor_queries"] += 1
                return True
    counts["covalid_excluded_queries"] += 1
    return False


def certify_block(trace, encoded, lane, block_index, modulus, fault_class, budget, counts):
    baseline = coarse.certify_block(trace, encoded, lane, block_index, modulus, fault_class)
    if baseline["status"] == "CERTIFIED":
        return baseline
    block = trace["block_size"]; start = block_index*block; stop = start+block
    weights = tuple(trace["weights"][lane][start:stop])
    scale = trace["scales"][lane][block_index]
    targets = {q: coarse.blind_dots(weights, q)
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
            if not coarse.target_may_be_valid(new*dot, rest, encoded[5][lane]):
                counts["joint_stage_target_exclusions"] += 1
                continue
            competitors = coarse.possible_competitors(lane, error, encoded)
            if not competitors:
                counts["joint_stage_coarse_competitor_exclusions"] += 1
                continue
            if dot not in slices:
                slices[dot] = previous.support_solutions(weights, dot, budget, counts)
            solutions = slices[dot]
            if solutions is None:
                return {"status":"NO_CERTIFICATE", "basis":"covalid_support_resource_limit",
                        "witness":{"block_dot":dot,"replacement_scale":new,"error":error,
                                   "possible_competitors":competitors,"is_full_DUE_witness":False}}
            remaining = []
            resource_refused = []
            for label in competitors:
                row, metadata, shift = previous.competitor_row(encoded, lane, error, label)
                # Preserve cheap earlier joint exclusions before using the new
                # co-validity budget. A refused co-validity query is unresolved.
                if not previous.joint_row_possible(row, metadata, start, solutions, shift,
                                                   budget["max_remainder_span"], counts):
                    counts["joint_excluded_"+("DATA" if label.startswith("DATA") else "CHECK")] += 1
                    continue
                possible = covalid_rows_possible(encoded[0][lane], encoded[5][lane], error,
                                                  row, metadata, shift, start, solutions,
                                                  budget, counts)
                if possible is None:
                    resource_refused.append(label)
                elif possible:
                    remaining.append(label)
                else:
                    counts["covalid_excluded_"+("DATA" if label.startswith("DATA") else "CHECK")] += 1
            if remaining or resource_refused:
                return {"status":"NO_CERTIFICATE",
                        "basis":"covalid_resource_limit" if resource_refused else "covalid_unresolved",
                        "witness":{"block_dot":dot,"replacement_scale":new,"error":error,
                                   "possible_competitors":remaining+resource_refused,
                                   "resource_refused_competitors":resource_refused,
                                   "is_full_DUE_witness":False}}
    return {"status":"CERTIFIED", "basis":"target_rival_covalidity"}


def certify_trace(trace, modulus=63157, fault_class="scale_byte", **limits):
    if fault_class not in ("scale_byte", "scale_bit"):
        raise ValueError("fault class must be scale_byte or scale_bit")
    if any(k not in DEFAULT_LIMITS or type(v) is not int or v < 0 for k, v in limits.items()):
        raise ValueError("limits must be known nonnegative integers")
    budget = {**DEFAULT_LIMITS, **limits}
    limits = budget.copy(); budget["remaining_slice_trials"] = budget["max_slice_trials"]
    budget["remaining_pair_trials"] = budget["max_pair_trials"]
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
            "criterion":"existing range/GCD pruning plus bounded target/rival remainder co-validity",
            "modulus":modulus,"fault_class":fault_class,"L":len(trace["weights"][0]),
            "block_size":trace["block_size"],"blocks_checked":sum(bases.values()),
            "block_bases":dict(bases),"counts":dict(counts),"limits":limits,
            "failed_blocks":len(failures),"first_failures":failures[:8],
            "physical_lanes":{"DATA":60,"CHECK":4},
            "packing":"exact2+mod2" if modulus>256 else "exact3+mod1",
            "scope":"one DATA execution scale for one whole block; intended metadata and CHECK trusted",
            "limitations":"sufficient only; shared remainder coordinates and pair trials bounded; disjoint remainder may use a safe superset; no shared/control/CHECK-scale/persistent-multiblock guarantee",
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
                                 for p in (__file__,base.__file__,previous.__file__,coarse.__file__)})
    output=json.dumps(result,indent=2)+"\n"
    if args.output: args.output.write_text(output)
    print(output,end="")


if __name__ == "__main__":
    main()
