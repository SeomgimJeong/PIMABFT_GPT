#!/usr/bin/env python3
"""Independent arbitrary-precision oracle for the operation/decoder pilots.

The C++ decoder receives arbitrary observed full codewords, not a Python-generated
decoder answer.  Field agreement and recovery of the original integer values are
checked separately.  This script uses only Python's standard library.
"""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import random
import subprocess
import time


FIELDS = (0, 257, 65521, (1 << 61) - 1)
GROUPS = (4, 8, 16, 32)


def h_columns(g: int, r: int) -> list[tuple[int, ...]]:
    return [tuple(j ** k for k in range(r)) for j in range(1, g + 1)] + [
        tuple(-int(k == c) for k in range(r)) for c in range(r)
    ]


def syndromes(cw: list[int], g: int, r: int, p: int) -> list[int]:
    cols = h_columns(g, r)
    s = [sum(cw[j] * cols[j][k] for j in range(g + r)) for k in range(r)]
    return [v % p for v in s] if p else s


def reference_decode(cw: list[int], g: int, r: int, p: int) -> dict:
    """Search every full-codeword column; do not privilege data symbols."""
    cols = h_columns(g, r)
    s = syndromes(cw, g, r, p)
    normalized = [v % p for v in cw] if p else list(cw)
    result = {
        "decision": "PASS", "position": -1, "delta": 0, "candidates": 0,
        "syndrome": s, "codeword": normalized, "integer_codeword": list(cw),
    }
    if not any(s):
        return result
    candidates = []
    for position, col in enumerate(cols):
        # Exact arithmetic requires divisibility; a field requires an inverse.
        pivot = next(k for k, v in enumerate(col) if (v % p if p else v) != 0)
        if p:
            delta = s[pivot] * pow(col[pivot] % p, -1, p) % p
            matches = all((delta * col[k] - s[k]) % p == 0 for k in range(r))
        else:
            if s[pivot] % col[pivot]:
                continue
            delta = s[pivot] // col[pivot]
            matches = all(delta * col[k] == s[k] for k in range(r))
        if matches:
            candidates.append((position, delta))
    result["candidates"] = len(candidates)
    result["decision"] = "RETRY"
    if len(candidates) != 1:
        return result
    position, delta = candidates[0]
    proposed = list(normalized)
    proposed[position] -= delta
    if p:
        proposed[position] %= p
    if any(syndromes(proposed, g, r, p)):
        return result
    lifted_delta = delta - p if p and delta > p // 2 else delta
    integer = list(cw)
    integer[position] -= lifted_delta
    result.update(decision="CORRECTED", position=position, delta=delta,
                  codeword=proposed, integer_codeword=integer)
    return result


def determinant(matrix: list[list[int]]) -> int:
    """Small exact determinant independent of the C++ syndrome implementation."""
    n = len(matrix)
    total = 0
    for perm in permutations(range(n)):
        inversions = sum(perm[i] > perm[j] for i in range(n) for j in range(i + 1, n))
        product = 1
        for i, j in enumerate(perm):
            product *= matrix[i][j]
        total += (-1 if inversions % 2 else 1) * product
    return total


def verify_column_distances() -> list[dict]:
    """Exhaust all subsets of <=r columns and their minors, not sampled deltas.

    Independent columns imply d=r+1 for this rank-r parity check matrix.  For
    r=3 this certifies rejection of all visible two-symbol errors by a bounded
    one-symbol decoder.  It does not promise correction of two errors, nor does
    it say that two physical faults produce only two codeword errors.
    """
    report = []
    for g in GROUPS:
        for r in (2, 3):
            columns = h_columns(g, r)
            for p in FIELDS:
                checked = Counter()
                for size in range(1, r + 1):
                    for selected in combinations(range(g + r), size):
                        nonzero_minor = False
                        for rows in combinations(range(r), size):
                            matrix = [[columns[col][row] for col in selected] for row in rows]
                            value = determinant(matrix)
                            if value % p if p else value:
                                nonzero_minor = True
                                break
                        if not nonzero_minor:
                            raise AssertionError(f"dependent columns: G={g}, r={r}, p={p}, {selected}")
                        checked[str(size)] += 1
                report.append({"g": g, "r": r, "p": p, "distance": r + 1,
                               "column_subsets_checked": dict(checked)})
    return report


def golden_codeword(y: list[int], r: int) -> list[int]:
    return list(y) + [sum(v * ((j + 1) ** k) for j, v in enumerate(y)) for k in range(r)]


def with_errors(cw: list[int], errors: list[tuple[int, int]]) -> list[int]:
    result = list(cw)
    for position, delta in errors:
        result[position] += delta
    return result


def generate_cases() -> list[dict]:
    rng = random.Random(20261008)
    cases = []

    def add(label, g, r, p, observed, golden=None, errors=None, expectation=None):
        cases.append({"label": label, "g": g, "r": r, "p": p,
                      "observed": observed, "golden": golden,
                      "errors": errors or [], "expectation": expectation})

    for g in GROUPS:
        for r in (2, 3):
            y = [rng.randrange(-8192, 8193) for _ in range(g)]
            cw = golden_codeword(y, r)
            for p in FIELDS:
                add("no_fault", g, r, p, cw, cw, expectation="PASS")
                for position in range(g + r):
                    for delta in (-65536, -256, -1, 1, 256, 65536):
                        errors = [(position, delta)]
                        observed = with_errors(cw, errors)
                        expected = "PASS" if p and delta % p == 0 else "CORRECTED"
                        add("single_data" if position < g else "single_checksum", g, r, p,
                            observed, cw, errors, expected)
                for a, b in combinations(range(g + r), 2):
                    for da, db in ((1, 1), (1, -1)):
                        label = "two_data" if b < g else "two_checksum" if a >= g else "data_checksum"
                        errors = [(a, da), (b, db)]
                        add(label, g, r, p, with_errors(cw, errors), cw, errors,
                            "RETRY" if r == 3 else None)
                # Arbitrary syndromes catch oracle/probe disagreements that valid
                # codeword + small error fixtures alone would not exercise.
                for _ in range(20):
                    arbitrary = [rng.randrange(-(1 << 31), (1 << 31)) for _ in range(g + r)]
                    add("arbitrary_observed", g, r, p, arbitrary)
                for multiplicity in (1, 2, 3):
                    for _ in range(12):
                        positions = rng.sample(range(g + r), multiplicity)
                        errors = [(pos, rng.choice((-1, 1)) * rng.randrange(1, 1 << 31)) for pos in positions]
                        add(f"random_{multiplicity}_symbols", g, r, p,
                            with_errors(cw, errors), cw, errors)
                # The checksum oracle shares exactly the corrupted data's linear
                # changes.  These are deliberately common-mode synthetic events.
                changes = [(0, 1)] + [(g + k, 1) for k in range(r)]
                add("common_mode_cancellation", g, r, p, with_errors(cw, changes),
                    cw, changes, "PASS")
                if p:
                    add("modulus_alias", g, r, p, with_errors(cw, [(0, p)]),
                        cw, [(0, p)], "PASS")
                    add("nonunique_integer_lift", g, r, p,
                        with_errors(cw, [(0, p + 1)]), cw, [(0, p + 1)], "CORRECTED")
    for r in (2, 3):
        cw = golden_codeword([11, 22, 33, 44], r)
        errors = [(0, 1), (2, 1)]
        add("named_r2_miscorrection" if r == 2 else "named_r3_two_error_rejection",
            4, r, 0, with_errors(cw, errors), cw, errors,
            "CORRECTED" if r == 2 else "RETRY")
    # Probe intermediate products exceed 64 bits at the wide field boundary.
    wide = (1 << 61) - 1
    cw = golden_codeword([wide - 13, -(wide - 11), 3, 9], 3)
    # These raw checksums stay within signed64, while modular multiplication in
    # the decoder still requires wide intermediate arithmetic.
    assert all(-(1 << 63) <= v < (1 << 63) for v in cw)
    add("wide_intermediate", 4, 3, wide, with_errors(cw, [(0, wide - 7)]), cw,
        [(0, wide - 7)], "CORRECTED")
    return cases


def compare_probe(probe: Path, cases: list[dict]) -> tuple[dict, list[dict]]:
    lines = [" ".join(map(str, [c["g"], c["r"], c["p"], *c["observed"]])) for c in cases]
    start = time.monotonic()
    proc = subprocess.run([str(probe)], input="\n".join(lines) + "\n", text=True,
                          capture_output=True, check=False, timeout=120)
    if proc.returncode:
        raise AssertionError(f"probe failed ({proc.returncode}): {proc.stderr[-4000:]}")
    outputs = proc.stdout.splitlines()
    if len(outputs) != len(cases):
        raise AssertionError(f"probe returned {len(outputs)} lines for {len(cases)} cases; stderr={proc.stderr}")
    counts = Counter()
    examples = []
    for index, (case, line) in enumerate(zip(cases, outputs)):
        actual = json.loads(line)
        expected = reference_decode(case["observed"], case["g"], case["r"], case["p"])
        for key, value in expected.items():
            if actual.get(key) != value:
                raise AssertionError(f"case {index} {case['label']} G={case['g']} r={case['r']} p={case['p']}: "
                                     f"{key}: C++={actual.get(key)!r}, Python={value!r}; input={case['observed']}")
        if case["expectation"] and actual["decision"] != case["expectation"]:
            raise AssertionError(f"case {index}: {case['label']} expected {case['expectation']}, got {actual}")
        label = case["label"]
        counts[f"{label}/{actual['decision']}"] += 1
        golden = case["golden"]
        if golden is not None:
            raw_data_correct = actual["integer_codeword"][:case["g"]] == golden[:case["g"]]
            raw_codeword_correct = actual["integer_codeword"] == golden
            p = case["p"]
            field_correct = all((a - b) % p == 0 if p else a == b
                                for a, b in zip(actual["codeword"], golden))
            if actual["decision"] != "RETRY":
                counts[f"{label}/accepted_raw_data_{'correct' if raw_data_correct else 'wrong'}"] += 1
                counts[f"{label}/accepted_raw_codeword_{'correct' if raw_codeword_correct else 'wrong'}"] += 1
                counts[f"{label}/accepted_field_codeword_{'correct' if field_correct else 'wrong'}"] += 1
            visible_positions = {pos for pos, delta in case["errors"]
                                 if (delta % p if p else delta) != 0}
            if len(visible_positions) == 1:
                assert actual["decision"] == "CORRECTED" and field_correct
            elif len(visible_positions) == 2 and case["r"] == 3:
                assert actual["decision"] == "RETRY"
            if label == "named_r2_miscorrection":
                assert actual["position"] == 1 and actual["delta"] == 2
                assert not raw_data_correct and not field_correct
            if label in ("common_mode_cancellation", "modulus_alias", "nonunique_integer_lift"):
                assert not raw_data_correct
            if label in ("modulus_alias", "nonunique_integer_lift"):
                assert field_correct
            if label in ("named_r2_miscorrection", "named_r3_two_error_rejection") or (
                    case["g"] == 4 and label in ("common_mode_cancellation", "modulus_alias", "nonunique_integer_lift")):
                examples.append({"label": label, "g": case["g"], "r": case["r"], "p": p,
                                 "golden": golden, "observed": case["observed"], "result": actual,
                                 "raw_data_correct": raw_data_correct,
                                 "raw_codeword_correct": raw_codeword_correct,
                                 "field_codeword_correct": field_correct})
    return {"cases": len(cases), "elapsed_seconds": time.monotonic() - start,
            "counts": dict(sorted(counts.items()))}, examples


def signed32(value: int) -> int:
    value &= (1 << 32) - 1
    return value - (1 << 32) if value >= (1 << 31) else value


def replay_mac_fixture(fixture: dict) -> dict:
    x = fixture["x"]
    weights = fixture["weights"]
    golden = []
    observed = []
    attempted = changed = 0
    rows = len(fixture["golden"])
    width = len(x)
    assert len(weights) == rows * width
    mode = fixture["mode"]
    for row in range(rows):
        plain = faulty = 0
        for k, xv in enumerate(x):
            product = weights[row * width + k] * xv
            plain += product
            active = (mode != "none" and row % fixture["lanes"] == fixture["lane"])
            if mode == "transient_sign":
                active = active and row == fixture["transient_row"] and k == fixture["transient_k"]
            modified = product
            if active:
                attempted += 1
                if mode == "multiplier_zero":
                    modified = 0
                elif mode in ("multiplier_sign", "transient_sign"):
                    modified = -product
                elif not mode.startswith(("acc_stuck0_b", "acc_stuck1_b")):
                    raise AssertionError(f"unknown MAC mode {mode}")
                if modified != product:
                    changed += 1
            faulty = signed32(faulty + modified)
            if active and mode.startswith(("acc_stuck0_b", "acc_stuck1_b")):
                bit = int(mode.rsplit("_b", 1)[1])
                mask = 1 << bit
                modified_acc = signed32(faulty & ~mask if mode.startswith("acc_stuck0_") else faulty | mask)
                if modified_acc != faulty:
                    changed += 1
                faulty = modified_acc
        golden.append(plain)
        observed.append(faulty)
    return {"golden": golden, "observed": observed,
            "operations_attempted": attempted, "operations_changed": changed}


def verify_mac_fixtures(path: Path) -> dict:
    start = time.monotonic()
    count = 0
    modes = Counter()
    maps = Counter()
    families = Counter()
    checksum_equations = 0
    max_footprints = Counter()
    for line_number, line in enumerate(path.read_text().splitlines(), start=1):
        if not line.strip():
            continue
        fixture = json.loads(line)
        expected = replay_mac_fixture(fixture)
        for key, value in expected.items():
            if fixture.get(key) != value:
                raise AssertionError(f"MAC fixture {line_number} {fixture['mode']} mismatch for {key}")
        assert all(-127 <= v <= 127 for v in fixture["x"] + fixture["weights"])
        assert all(-(1 << 31) <= v < (1 << 31) for v in expected["golden"] + expected["observed"])
        width = len(fixture["x"])
        rows = len(expected["golden"])
        for g in GROUPS:
            assert rows % g == 0
            for start in range(0, rows, g):
                for r in (2, 3):
                    for check in range(r):
                        # Form each row of CW from the actual input matrix, then
                        # execute its dot product.  This route does not encode
                        # the already calculated GEMV outputs.
                        checksum_weight = [
                            sum((j + 1) ** check * fixture["weights"][(start + j) * width + k]
                                for j in range(g))
                            for k in range(width)
                        ]
                        z_cwx = sum(w * x for w, x in zip(checksum_weight, fixture["x"]))
                        z_cy = sum((j + 1) ** check * expected["golden"][start + j] for j in range(g))
                        assert z_cwx == z_cy, f"MAC fixture {line_number}: (CW)x != Cy G={g}, r={r}"
                        checksum_equations += 1
                q = sum(a != b for a, b in zip(expected["golden"][start:start + g],
                                              expected["observed"][start:start + g]))
                max_bound = 1 if fixture["mode"] == "transient_sign" else (g + fixture["lanes"] - 1) // fixture["lanes"]
                assert q <= max_bound, f"MAC fixture {line_number}: lane footprint exceeded logical map"
                key = f"lanes={fixture['lanes']}/G={g}"
                max_footprints[key] = max(max_footprints[key], q)
        count += 1
        modes[fixture["mode"]] += 1
        maps[str(fixture["lanes"])] += 1
        families[fixture["family"]] += 1
    if not count:
        raise AssertionError(f"no MAC fixtures in {path}")
    return {"fixtures": count, "modes": dict(modes), "lane_maps": dict(maps),
            "families": dict(families), "checksum_equations_checked": checksum_equations,
            "observed_max_group_footprints": dict(max_footprints),
            "elapsed_seconds": time.monotonic() - start}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mac-fixtures", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    distances = verify_column_distances()
    decoder, examples = compare_probe(args.probe.resolve(), generate_cases())
    report = {"status": "PASS", "python_arithmetic": "arbitrary_precision_integer",
              "column_distance_verification": distances, "decoder_comparison": decoder,
              "limitations": [
                  "Distance proofs concern codeword symbols over the stated field, not physical faults.",
                  "A distance-4 code with this bounded decoder corrects one field symbol and rejects two; it does not correct arbitrary two-symbol faults.",
                  "Field acceptance does not establish recovery of the original integer values; modular aliases and ambiguous lifts are explicitly tested.",
                  "Common-mode data/checksum corruption can be a valid wrong codeword with zero syndrome.",
                  "MAC fixture replay is independent operation-level software validation, not hardware timing or fault-domain validation."]}
    if args.mac_fixtures:
        report["mac_replay"] = verify_mac_fixtures(args.mac_fixtures)
    report["total_elapsed_seconds"] = time.monotonic() - started
    (args.out / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    (args.out / "validation_counterexamples.json").write_text(json.dumps(examples, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "decoder_cases": decoder["cases"],
                      "distance_configs": len(distances),
                      "mac_fixtures": report.get("mac_replay", {}).get("fixtures", 0),
                      "elapsed_seconds": report["total_elapsed_seconds"]}))


if __name__ == "__main__":
    main()
