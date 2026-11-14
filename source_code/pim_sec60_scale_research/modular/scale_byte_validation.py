#!/usr/bin/env python3
"""Focused new scale execution-fault tests; synthetic data, no physical BER."""
from collections import Counter
import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import random

import scale_byte_certificate as c


def paired_trace(length, max_weight, scale, seed):
    rng = random.Random(seed)
    weights, scales = [], []
    for pair in range(30):
        row = [rng.randint(-max_weight, max_weight) for _ in range(length)]
        sr = [scale if scale is not None else rng.randrange(256) for _ in range(length//8)]
        weights.extend([row.copy(), row.copy()])
        scales.extend([sr.copy(), sr.copy()])
    return {"weights":weights, "scales":scales, "signs":[1,-1]*30, "block_size":8}


def output(trace, x, modulus):
    encoded = c.validate_trace(trace, modulus)
    words = [sum(a*b for a, b in zip(row, x)) for row in encoded[0]+encoded[1]]
    return encoded, words


def inject_all(trace, x, modulus):
    encoded, words = output(trace, x, modulus)
    gold = tuple(words[:60])
    count = Counter()
    for lane, row in enumerate(trace["weights"]):
        for block, scale in enumerate(trace["scales"][lane]):
            dot = sum(a*b for a,b in zip(row[8*block:8*(block+1)], x[8*block:8*(block+1)]))
            for replacement in range(256):
                error = (replacement-scale)*dot
                if not error:
                    count["masked_or_unchanged"] += 1
                    continue
                observed = words.copy()
                observed[lane] += error
                assert c.MIN32 <= observed[lane] <= c.MAX32
                candidates = c.physical_candidates(observed, encoded, modulus)
                assert gold in candidates
                if error % modulus:
                    assert candidates == {gold}
                if len(candidates) == 1:
                    count["CORRECTED"] += 1
                else:
                    count["DUE"] += 1
                count["blind_nonzero"] += error % modulus == 0
                count["scale_bit_cases"] += (scale ^ replacement).bit_count() == 1
                count["nonmasked_faults"] += 1
    count["wrong_DATA"] = 0
    return dict(count)


def ambiguity(modulus, fault_class):
    length = 8
    trace = paired_trace(length, 0, 1, 0)
    if fault_class == "scale_byte":
        row, x, scale, replacement = [127,127,127,126,0,0,0,0], [-43,0,0,47,0,0,0,0], 1, 138
    else:
        if modulus == 63157:
            row = [-63,-63,-63,-63,-63,63,-62,60]
            x = [-128,-128,-128,-128,-128,127,-128,115]
        else:
            row = [-66,-66,-66,-66,-66,-66,66,61]
            x = [-128,-128,-128,-128,-128,-128,124,109]
        scale, replacement = 1,0
    trace["weights"][0] = row.copy()
    trace["weights"][1] = row.copy()
    trace["scales"][0][0] = trace["scales"][1][0] = scale
    encoded, words = output(trace, x, modulus)
    dot = sum(a*b for a,b in zip(row[:8], x[:8]))
    error = (replacement-scale)*dot
    observed = words.copy()
    observed[0] += error
    candidates = c.physical_candidates(observed, encoded, modulus)
    assert len(candidates) == 2 and tuple(words[:60]) in candidates and error % modulus == 0
    if fault_class == "scale_bit":
        assert (replacement ^ scale).bit_count() == 1
    return trace, x, {"modulus":modulus, "fault_class":fault_class, "L":length,
                      "W_rows0_1":row, "X":x, "S_rows0_1":trace["scales"][0],
                      "replacement_scale":replacement, "error":error,
                      "gold_DATA0_1":words[:2], "observed_DATA0_1":observed[:2],
                      "normal_DATA0_range_gcd":encoded[5][0], "physical_CHECK":words[60:],
                      "surviving_DATA0_1":sorted([list(v[:2]) for v in candidates]),
                      "status":"DUE", "packing":"exact2+mod2", "all_other_W":0}


def finite_checks():
    rows = assignments = 0
    for length in range(4):
        for weights in itertools.product(range(-3,4), repeat=length):
            expected = {sum(w*x for w,x in zip(weights, xs)) for xs in itertools.product(range(-2,2), repeat=length)}
            lo, hi, bits = c.reachable_dots(weights, 2)
            actual = {lo+i for i in range(hi-lo+1) if (bits >> i) & 1}
            assert actual == expected
            rows += 1
            assignments += 4**length
    differences = 0
    for modulus in c.MODULI:
        for old in range(256):
            expected = set()
            for new in range(256):
                if new == old:
                    continue
                delta = new-old
                q = modulus // math.gcd(modulus, abs(delta))
                expected.add(q)
                if modulus == 63157:
                    assert q == (461 if abs(delta) == 137 else 63157)
                if modulus == 65521:
                    assert q == 65521
                differences += 1
            assert expected == set(c.replacement_classes(old, modulus, "scale_byte"))
            if modulus == 63157:
                assert (461 not in expected) == (119 <= old <= 136)
            assert set(c.replacement_classes(old, modulus,"scale_bit")) == {modulus}
    return {"small_alphabet_weight_rows":rows, "explicit_activation_assignments":assignments,
            "all_scale_replacement_classifications":differences}


def interfaces():
    results=[]
    for modulus, cap, scale, fault_class in ((63157,0,1,"scale_byte"),(63157,1,128,"scale_byte"),
                                            (63157,62,1,"scale_bit"),(65521,65,1,"scale_byte")):
        trace=paired_trace(8,cap,scale,modulus)
        result=c.certify_trace(trace,modulus,fault_class)
        assert result["status"] == "CERTIFIED"
        results.append(result)
    # A no-blind rejection need not be a decoder failure: at S=0 the correct
    # DATA row is known zero and an observed nonzero value is out of range.
    trace=paired_trace(8,0,0,0)
    trace["weights"][0]=[3,1,0,0,0,0,0,0]
    x=[127,80,0,0,0,0,0,0]
    assert c.certify_trace(trace,63157,"scale_byte")["status"] == "NO_CERTIFICATE"
    encoded, words=output(trace,x,63157)
    observed=words.copy(); observed[0]=63157
    assert c.physical_candidates(observed,encoded,63157)=={tuple(words[:60])}
    bad=[]
    base=paired_trace(8,1,1,0)
    changes=[("float_weight",lambda t:t["weights"][0].__setitem__(0,1.5)),
             ("out_of_range_scale",lambda t:t["scales"][0].__setitem__(0,256)),
             ("bad_block",lambda t:t.__setitem__("block_size",1)),
             ("missing_signs",lambda t:t.pop("signs")),
             ("missing_weight",lambda t:t["weights"][0].pop())]
    for name,change in changes:
        trace=copy.deepcopy(base); change(trace)
        try: c.certify_trace(trace,63157)
        except ValueError: bad.append(name)
        else: raise AssertionError(name)
    unfit={"weights":[[127]*8 for _ in range(60)],"scales":[[255] for _ in range(60)],"block_size":8,"signs":[1]*60}
    assert c.certify_trace(unfit,63157)["reason"] == "exact_CHECK_packing"
    return {"passing_synthetic_certificates":results,"schema_rejections":bad,"packing_rejection":True,
            "NO_CERTIFICATE_can_still_correct":True,"actual_trace_runs":0}


def main():
    total=Counter(); fixtures=[]; witnesses=[]
    for modulus in c.MODULI:
        for length,cap,scale in ((8,1,128),(16,127,None)):
            trace=paired_trace(length,cap,scale,modulus+length)
            rng=random.Random(modulus-length)
            x=[rng.randrange(-128,128) for _ in range(length)]
            result=inject_all(trace,x,modulus)
            fixtures.append({"modulus":modulus,"L":length,"counts":result})
            total.update(result)
    for modulus,fault_class in ((63157,"scale_byte"),(63157,"scale_bit"),(65521,"scale_bit")):
        trace,x,witness=ambiguity(modulus,fault_class)
        witnesses.append(witness)
        result=inject_all(trace,x,modulus)
        fixtures.append({"modulus":modulus,"witness":fault_class,"counts":result})
        total.update(result)
    result={"status":"PASS","scope":"synthetic lane-local execution scale faults; intended metadata/precompute trusted",
            "finite_checks":finite_checks(),"interfaces":interfaces(),"total":dict(total),
            "fixtures":fixtures,"DUE_witnesses":witnesses,"python":platform.python_version(),
            "source_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(c.__file__))}}
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
