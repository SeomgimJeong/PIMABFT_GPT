#!/usr/bin/env python3
"""Analytical structural checks only; no Monte Carlo, hardware timing or RTL."""
import argparse
import hashlib
import importlib.util
import json
from decimal import Decimal, getcontext
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
getcontext().prec = 65


def load_design(config):
    repo = ROOT.parent.parent
    path = repo / config["source_snapshot"]["design_path"]
    payload = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()
    expected = config["source_snapshot"]["design_git_blob_sha"]
    if blob != expected:
        raise RuntimeError("Analytical dependency differs from pinned git blob; reconcile explicitly")
    spec = importlib.util.spec_from_file_location("pinned_design", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, blob


def overload_probability(exposures, strength, p):
    probabilities = [Decimal(1)]
    for exposure in exposures:
        q = 1 - (1 - p) ** exposure
        updated = [Decimal(0)] * (len(probabilities) + 1)
        for k, value in enumerate(probabilities):
            updated[k] += value * (1 - q)
            updated[k + 1] += value * q
        probabilities = updated
    return sum(probabilities[strength + 1:])


def arbitrary_received_syndrome_widths(d, g, t, source_bits, N):
    """Syndrome only; NOT a bound for solver/adjugate/repair intermediates."""
    widths = [b + 8 + (N - 1).bit_length() for b in source_bits]
    result = []
    for row, check_width in zip(d.coefficients(g, t), widths[g:]):
        lo = -(1 << (check_width - 1)) + 1
        hi = 1 << (check_width - 1)
        for coefficient, width in zip(row, widths[:g]):
            a, b = -(1 << (width - 1)), (1 << (width - 1)) - 1
            lo += min(coefficient * a, coefficient * b)
            hi += max(coefficient * a, coefficient * b)
        result.append(d.bits(lo, hi))
    return widths, result


def hierarchical(d, g, t, L, p, M=4096, N=4096):
    if M % g or N % L or L < 1 or L & (L - 1) or N & (N - 1):
        raise ValueError("Divisible power-of-two model required")
    p = Decimal(str(p))
    source_bits = d.widths(g, t)
    lower = Decimal(1)
    failure_union = Decimal(0)
    maj = checks = 0
    stage_rows = []
    ell = (L - 1).bit_length()
    leaves = N // L
    for h in range(leaves.bit_length()):
        count = (M // g) * (leaves >> h)
        exposures = ([d.tree_exposure(b, L) for b in source_bits] if h == 0
                     else [3 * (b + 8 + ell + h) for b in source_bits])
        failure = overload_probability(exposures, t, p)
        lower *= (1 - failure) ** count
        failure_union += count * failure
        maj += count * sum(exposures)
        checks += count
        stage_rows.append({"stage": h, "nodes": count,
                           "local_exposure_overload_probability": str(failure)})
    # Every binary-tree ADD is counted exactly once, regardless of checkpoint L.
    full_maj = (M // g) * sum(d.tree_exposure(b, N) for b in source_bits)
    assert maj == full_maj
    assert checks == (M // g) * (2 * (N // L) - 1)
    assert lower >= 1 - failure_union
    root_bits, syndrome_bits = arbitrary_received_syndrome_widths(d, g, t, source_bits, N)
    return {
        "g": g, "t": t, "L": L, "p": str(p), "M": M, "N": N,
        "total_checks": checks, "path_check_stages": leaves.bit_length(),
        "full_tree_MAJ_sites": maj,
        "root_role_bits": root_bits, "arbitrary_received_syndrome_bits": syndrome_bits,
        "solver_intermediate_widths": "OPEN: derive separately before RTL",
        "candidate_supports_up_to_t": sum(comb(g + 2 * t, k) for k in range(1, t + 1)),
        "conditional_whole_exact_sufficient_lower": str(lower) if t == 3 else None,
        "conditional_whole_exact_union_lower": str(1 - failure_union) if t == 3 else None,
        "illustrative_normal_service_us_1GHz_II1_P16": checks / 16000,
        "illustration_is_added_latency": False,
        "stage_rows": stage_rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    config = json.loads((ROOT / "config.json").read_text())
    assert config["status"] == "PROPOSED_HANDOFF_READY_EXECUTION_NOT_STARTED"
    assert config["objective"]["shape"] == [4096, 4096]
    assert not config["policies"]["retry"]
    d, blob = load_design(config)
    code_checks = d.validate_codes()
    points = [hierarchical(d, 8, 1, 4, "0.0000026"),
              hierarchical(d, 4, 3, 2, "0.0000026"),
              hierarchical(d, 4, 3, 4, "0.0000017")]
    assert points[0]["total_checks"] == 1048064
    assert points[0]["path_check_stages"] == 11
    assert points[0]["arbitrary_received_syndrome_bits"] == [32, 34]
    assert points[1]["total_checks"] == 4193280
    assert Decimal(points[1]["conditional_whole_exact_sufficient_lower"]) > Decimal(".99625")
    result = {
        "status": "PASS_ANALYTICAL_PREFLIGHT_ONLY",
        "new_MC_attempts": 0, "native_latency": "UNAVAILABLE", "RTL_area": "UNAVAILABLE",
        "dependency_git_blob": blob, "code_minor_checks": code_checks, "points": points,
        "interpretation": [
            "All roles with any active MAJ fault are pessimistically counted as wrong.",
            "Independent identical MAJ3 flips; healthy MOV/capture/corrector/feedback.",
            "Checked children feed each checked parent; all upper merges/root protected.",
            "The bound is an exact-event sufficient probability, not an MC estimate.",
            "Physical CS calibration, native schedules and synthesized area remain OPEN.",
            "Source widths are not universal syndrome/solver intermediate widths."
        ],
    }
    payload = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload)
    print(json.dumps({"status": result["status"], "new_MC_attempts": 0,
                      "validated_code_profiles": len(code_checks),
                      "output": str(args.output) if args.output else None}))


if __name__ == "__main__":
    main()

