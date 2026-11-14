#!/usr/bin/env python3
"""New post-B8 timing tests only; synthetic W/S, no replay of old suites."""
from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform

import acc_update_certificate as cert
import one_limb_fault_certificate as prior


def fixture(length, modulus):
    if modulus == 251:
        weights = [[-128] * (length - 1) + [-127] for _ in range(60)]
        scales = [[251] * (length // 8) for _ in range(60)]
        x = [0] * length
        x[8] = 100
    else:
        active = min(length, 456)
        row = [127] * (active - 1) + [126] + [0] * (length - active)
        weights = [row.copy() for _ in range(60)]
        sr = [255] * (active // 8 - 1) + [253] + [0] * ((length - active) // 8)
        scales = [sr.copy() for _ in range(60)]
        x = [127] * active + [0] * (length - active)
    return {"weights": weights, "scales": scales, "block_size": 8}, x


def transitions():
    reference = prior.load_reference()
    masks = [sum(1 << k for k in sites) for size in (1, 2)
             for sites in itertools.combinations(range(32), size)]
    total = Counter()
    outputs = []
    for modulus, length in ((251, 16), (239, 448), (239, 456), (239, 512)):
        trace, x = fixture(length, modulus)
        u = [[w * trace["scales"][i][j // 8] for j, w in enumerate(row)]
             for i, row in enumerate(trace["weights"])]
        y, z, dm, cm = reference.encode(u, x, modulus)
        golden = y + z
        counts = Counter()
        for after_update in sorted({1, length // 8 - 1}):
            cut = after_update * 8
            py, pz, _, _ = reference.encode([row[:cut] for row in u], x[:cut], modulus)
            for lane, before in enumerate(py + pz):
                for mask in masks:
                    changed = prior.signed32((before & 0xffffffff) ^ mask)
                    suffix = golden[lane] - before
                    observed = prior.signed32(changed + suffix)
                    received = golden.copy()
                    received[lane] = observed
                    result, status = reference.decode(received[:60], received[60:], modulus, dm, cm)
                    assert result is None or result == y, (modulus, length, lane, after_update, mask)
                    if modulus == 239 and length <= 448:
                        assert result == y
                    # Full independent all-physical-hypothesis comparison for
                    # every p-blind case, including CHECK faults and all DUE.
                    error = observed - golden[lane]
                    if error % modulus == 0 or result is None:
                        oracle = prior.oracle_data_candidates(received[:60], received[60:], modulus, dm, cm)
                        assert tuple(y) in oracle
                        assert (result is not None) == (len(oracle) == 1)
                        counts["complete_oracle_cases"] += 1
                    counts[status] += 1
                    counts["cases"] += 1
                    counts["DATA_faults" if lane < 60 else "CHECK_faults"] += 1
                    counts["faulty_path_wraps"] += observed != changed + suffix
                    counts["final_Hamming_exceeds_injected_bits"] += ((observed & 0xffffffff) ^ (golden[lane] & 0xffffffff)).bit_count() > mask.bit_count()
        outputs.append({"modulus": modulus, "L": length, "timings": sorted({1, length // 8 - 1}), "counts": dict(counts)})
        total.update(counts)
    return {"total": dict(total), "fixtures": outputs, "wrong_DATA": 0}


def trace_interfaces():
    results = []
    for modulus, bits, length, expected in ((239,2,448,"CERTIFIED"), (239,2,456,"NO_CERTIFICATE"),
                                           (251,2,8,"NO_CERTIFICATE"), (63157,5,352,"CERTIFIED"),
                                           (63157,5,360,"NO_CERTIFICATE"), (65521,2,512,"CERTIFIED")):
        trace = {"weights": [[127]*length for _ in range(60)],
                 "scales": [[255]*(length//8) for _ in range(60)], "block_size":8}
        if modulus > 256:
            trace["signs"] = [(-1)**i for i in range(60)]
        result = cert.certify_trace(trace, modulus, bits)
        assert result["status"] == expected
        results.append(result)
    bad_cases = []
    base = {"weights": [[1]*8 for _ in range(60)], "scales": [[1] for _ in range(60)], "block_size":8}
    mutations = [("noninteger_weight", lambda t: t["weights"][0].__setitem__(0, 1.5)),
                 ("scale_out_of_range", lambda t: t["scales"][0].__setitem__(0, 256)),
                 ("missing_weight", lambda t: t["weights"][0].pop()),
                 ("scale_inside_B8", lambda t: t.__setitem__("block_size", 1))]
    for name, mutate in mutations:
        t = copy.deepcopy(base)
        mutate(t)
        try:
            cert.certify_trace(t, 239, 2)
        except ValueError:
            bad_cases.append(name)
        else:
            raise AssertionError(name)
    try:
        cert.certify_trace(base, 63157, 5)
    except ValueError:
        bad_cases.append("missing_packing_signs")
    else:
        raise AssertionError("missing_packing_signs")
    unfit = copy.deepcopy(base)
    unfit["weights"] = [[127]*8 for _ in range(60)]
    unfit["scales"] = [[255] for _ in range(60)]
    unfit["signs"] = [1]*60
    assert cert.certify_trace(unfit, 63157, 5)["reason"] == "exact_CHECK_packing"
    return {"synthetic_interface_cases": results, "schema_rejections": bad_cases,
            "unfit_packing_rejected": True, "actual_trace_runs": 0}


def main():
    result = {"status": "PASS", "scope": "synthetic post-B8 ACC fault validation; no measured BER/native scaling",
              "transitions": transitions(), "trace_interface": trace_interfaces(),
              "python": platform.python_version(),
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (Path(__file__), Path(cert.__file__), Path(prior.__file__), prior.REFERENCE)}}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
