#!/usr/bin/env python3
"""Exact bounded affine-line compression of shared scale-fault remainders.

Offline sufficient certificate only. Runtime decoder/PIM work is unchanged.
Paired support offsets and every shared activation remain correlated. Private
coordinates use exact reachable values or an explicitly safe range/GCD superset.
Any incomplete shared construction or exhausted query budget fails closed.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import platform

import scale_byte_certificate as base
import scale_pruning_certificate as coarse
import scale_joint_certificate as previous

DEFAULT_LIMITS = {
    **previous.DEFAULT_LIMITS,
    'max_line_span': 1000000,
    'max_offset_states': 65536,
    'max_offset_transitions_per_query': 1000000,
    'max_offset_transitions': 4000000,
    'max_lines_per_query': 65536,
    'max_lines': 1000000,
    'max_private_values': 4096,
    'max_mask_terms_per_query': 1000000,
    'max_mask_terms': 4000000,
}


def _set_bits(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length()-1
        bits ^= bit


def shared_lines(pairs, budget, counts):
    """Return (direction, scalar reachability, exact paired offsets), or None.

    Choose one collinear group as a bitset-valued line parameter. Every other
    coordinate is folded into paired offsets by eight exact binary Minkowski
    updates for x=-128+sum(2**k*b_k). No unproved lattice filling is used.
    """
    groups = {}
    for a,b in pairs:
        g = math.gcd(abs(a),abs(b))
        d = (a//g,b//g)
        if d[0] < 0: d=(-d[0],-d[1]);g=-g
        groups.setdefault(d,[]).append(g)
    counts['shared_coordinates_seen'] += len(pairs)
    if not groups:
        return (0,0),(0,0,1),((0,0),)
    # Largest collinear group reduces the number of offset coordinates. Tie
    # break by direction for deterministic, permutation-independent grouping.
    pivot = min(groups,key=lambda d:(-len(groups[d]),d))
    coefficients = groups[pivot]
    divisor = math.gcd(*map(abs,coefficients))
    reduced = tuple(c//divisor for c in coefficients)
    span = 255*sum(map(abs,reduced))
    if span > budget['max_line_span']:
        counts['line_span_refusals'] += 1
        return None
    reach = base.reachable_dots(reduced)
    direction = (pivot[0]*divisor,pivot[1]*divisor)
    counts['line_bitset_span_sum'] += span+1
    counts['line_reachable_scalar_values'] += reach[2].bit_count()
    other = [(d[0]*c,d[1]*c) for d,cs in sorted(groups.items()) if d != pivot for c in sorted(cs)]
    offsets = {(-128*sum(a for a,b in other),-128*sum(b for a,b in other))}
    if len(offsets) > budget['max_offset_states']:
        counts['offset_state_refusals'] += 1
        return None
    used = 0
    counts['offset_states_peak'] = max(counts['offset_states_peak'],len(offsets))
    for a,b in other:
        for k in range(8):
            work = len(offsets)
            if (used+work > budget['max_offset_transitions_per_query'] or
                    work > budget['remaining_offset_transitions']):
                counts['offset_transition_refusals'] += 1
                return None
            used += work
            budget['remaining_offset_transitions'] -= work
            counts['offset_transitions_reserved'] += work
            next_offsets = set(offsets)
            da,db = a*(1<<k),b*(1<<k)
            for u,v in sorted(offsets):
                counts['offset_transitions_executed'] += 1
                next_offsets.add((u+da,v+db))
                if len(next_offsets) > budget['max_offset_states']:
                    counts['offset_state_refusals'] += 1
                    return None
            offsets = next_offsets
            counts['offset_states_peak'] = max(counts['offset_states_peak'],len(offsets))
    counts['shared_line_models'] += 1
    counts['paired_offsets_constructed'] += len(offsets)
    return direction,reach,tuple(sorted(offsets))


def _bounded_linear_mask(lo,hi,d,lower,upper,modulus,residue):
    """Bits for lower<=d*t<=upper and d*t==residue (mod modulus).

    Bit zero represents lo. Modulus zero means no additional congruence;
    the exact zero-row condition is already imposed by its interval [0,0].
    """
    left,right = lo,hi
    if d > 0:
        left=max(left,-((-lower)//d));right=min(right,upper//d)
    elif d < 0:
        left=max(left,-((-upper)//d));right=min(right,lower//d)
    elif not lower <= 0 <= upper:
        return 0
    if left > right:return 0
    step=1;first=left
    if modulus:
        g=math.gcd(abs(d),modulus)
        if residue % g:return 0
        step=modulus//g
        if step > 1:
            r=((residue//g)*pow((d//g)%step,-1,step))%step
            first=left+(r-left)%step
    if first > right:return 0
    n=(right-first)//step+1
    if n==1:return 1<<(first-lo)
    return (((1<<(n*step))-1)//((1<<step)-1))<<(first-lo)


def private_model(coefficients,budget,counts):
    metadata,reach,gcd = previous.remainder_model(coefficients,budget['max_remainder_span'],counts)
    if reach is not None and reach[2].bit_count() <= budget['max_private_values']:
        values=tuple((reach[0]+i)*gcd for i in _set_bits(reach[2]))
        counts['private_exact_models'] += 1
        counts['private_exact_values'] += len(values)
        return metadata,values
    # A safe projection, never an incomplete exact set. In addition to its
    # interval retain gcd(private_gcd,row_gcd) in each line-row query.
    counts['private_range_gcd_supersets'] += 1
    return metadata,None


def line_row_mask(offset,shift,d,reach,model,row_metadata,counts):
    lo,hi,_ = reach
    lower,upper,row_gcd = row_metadata
    private_metadata,values = model
    c=offset+shift
    if values is None:
        counts['mask_terms_executed'] += 1
        pl,ph,pg = private_metadata
        return _bounded_linear_mask(lo,hi,d,lower-c-ph,upper-c-pl,
                                    math.gcd(pg,row_gcd),-c)
    mask=0
    for p in values:
        counts['mask_terms_executed'] += 1
        mask |= _bounded_linear_mask(lo,hi,d,lower-c-p,upper-c-p,row_gcd,-c-p)
    return mask


def compressed_rows_possible(target_row,target_metadata,target_shift,
                             rival_row,rival_metadata,rival_shift,
                             start,solutions,budget,counts):
    """True unresolved, False excluded, None resource refusal. No DUE claim."""
    indices,activations=solutions
    selected=tuple(start+i for i in indices);selected_set=set(selected)
    offsets={(sum(target_row[j]*x for j,x in zip(selected,assignment)),
              sum(rival_row[j]*x for j,x in zip(selected,assignment)))
             for assignment in activations}
    counts['compressed_queries'] += 1
    counts['conditioned_offset_pairs'] += len(offsets)
    if not offsets:return False
    shared=[(a,b) for j,(a,b) in enumerate(zip(target_row,rival_row))
            if j not in selected_set and a and b]
    lines=shared_lines(shared,budget,counts)
    if lines is None:return None
    direction,reach,shared_offsets=lines
    target_only=tuple(a for j,(a,b) in enumerate(zip(target_row,rival_row))
                      if j not in selected_set and a and not b)
    rival_only=tuple(b for j,(a,b) in enumerate(zip(target_row,rival_row))
                     if j not in selected_set and b and not a)
    models=[private_model(row,budget,counts) for row in (target_only,rival_only)]
    number=len(offsets)*len(shared_offsets)
    terms=number*sum(1 if m[1] is None else len(m[1]) for m in models)
    if number > budget['max_lines_per_query'] or number > budget['remaining_lines']:
        counts['line_trial_refusals'] += 1
        return None
    if terms > budget['max_mask_terms_per_query'] or terms > budget['remaining_mask_terms']:
        counts['mask_term_refusals'] += 1
        return None
    budget['remaining_lines'] -= number;budget['remaining_mask_terms'] -= terms
    counts['line_trials_reserved'] += number;counts['mask_terms_reserved'] += terms
    for a,b in sorted(offsets):
        for u,v in shared_offsets:
            counts['line_trials_executed'] += 1
            mask=reach[2] & line_row_mask(a+u,target_shift,direction[0],reach,
                                         models[0],target_metadata,counts)
            if not mask:continue
            mask &= line_row_mask(b+v,rival_shift,direction[1],reach,
                                  models[1],rival_metadata,counts)
            if mask:
                counts['compressed_survivor_queries'] += 1
                return True
    counts['compressed_excluded_queries'] += 1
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
                return {"status":"NO_CERTIFICATE", "basis":"compressed_support_resource_limit",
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
                possible = compressed_rows_possible(encoded[0][lane], encoded[5][lane], error,
                                                  row, metadata, shift, start, solutions,
                                                  budget, counts)
                if possible is None:
                    resource_refused.append(label)
                elif possible:
                    remaining.append(label)
                else:
                    counts["compressed_excluded_"+("DATA" if label.startswith("DATA") else "CHECK")] += 1
            if remaining or resource_refused:
                return {"status":"NO_CERTIFICATE",
                        "basis":"compressed_resource_limit" if resource_refused else "compressed_unresolved",
                        "witness":{"block_dot":dot,"replacement_scale":new,"error":error,
                                   "possible_competitors":remaining+resource_refused,
                                   "resource_refused_competitors":resource_refused,
                                   "is_full_DUE_witness":False}}
    return {"status":"CERTIFIED", "basis":"compressed_target_rival_covalidity"}


def certify_trace(trace, modulus=63157, fault_class="scale_byte", **limits):
    if fault_class not in ("scale_byte", "scale_bit"):
        raise ValueError("fault class must be scale_byte or scale_bit")
    if any(k not in DEFAULT_LIMITS or type(v) is not int or v < 0 for k, v in limits.items()):
        raise ValueError("limits must be known nonnegative integers")
    budget = {**DEFAULT_LIMITS, **limits}
    limits = budget.copy()
    for name in ("slice_trials", "offset_transitions", "lines", "mask_terms"):
        budget["remaining_"+name] = budget["max_"+name]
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
            "criterion":"existing range/GCD pruning plus exact bounded affine-line shared compression",
            "modulus":modulus,"fault_class":fault_class,"L":len(trace["weights"][0]),
            "block_size":trace["block_size"],"blocks_checked":sum(bases.values()),
            "block_bases":dict(bases),"counts":dict(counts),"limits":limits,
            "failed_blocks":len(failures),"first_failures":failures[:8],
            "physical_lanes":{"DATA":60,"CHECK":4},
            "packing":"exact2+mod2" if modulus>256 else "exact3+mod1",
            "scope":"one DATA execution scale for one whole block; intended metadata and CHECK trusted",
            "limitations":"sufficient only; shared line span, paired offset states/transitions, line queries and mask terms bounded; private remainder may use a safe range/GCD superset; no shared/control/CHECK-scale/persistent-multiblock guarantee",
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
