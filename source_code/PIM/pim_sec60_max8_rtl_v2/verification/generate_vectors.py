#!/usr/bin/env python3
"""Directed functional vectors, plus deterministic bounded interface stress.

This is a functional RTL validation fixture, not a fault-rate/Monte Carlo
campaign. Every expected payload is calculated by reference.py.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

from reference import CHECK, CORRECTED, DUE, INT32_MAX, INT32_MIN, PASS, Code, decode


def limbs(total: int) -> tuple[int, int]:
    low = ((total + 128) % 256) - 128
    high = (total - low) // 256
    assert INT32_MIN <= high <= INT32_MAX
    return low, high


def cases(code: Code, seed: int) -> list[dict]:
    rng = random.Random(seed)
    result: list[dict] = []

    def add(name: str, words: tuple | list, valid: int = 60, category: str = "directed",
            expect: int | None = None, ground_truth: tuple | list | None = None) -> None:
        words = tuple(int(x) for x in words)
        assert len(words) == 64
        assert all(INT32_MIN <= x <= INT32_MAX for x in words)
        verdict = decode(code, words, valid)
        if expect is not None:
            assert verdict.status == expect, (name, verdict)
        record = {"id": len(result), "name": name, "category": category,
                  "valid_count": valid, "physical_words": words, **verdict.json()}
        if ground_truth is not None:
            record["returns_original_truth"] = list(verdict.output) == list(ground_truth[:valid])
        result.append(record)

    bases = [[0] * 60, [((i * 137) % 2001) - 1000 for i in range(60)],
             [INT32_MIN if i % 2 else INT32_MAX for i in range(60)],
             [INT32_MAX] * 60, [INT32_MIN] * 60,
             [rng.randint(INT32_MIN, INT32_MAX) for _ in range(60)]]
    for bi, data in enumerate(bases):
        for valid in (60, 16):
            add(f"pass_base{bi}_valid{valid}", code.encode(data), valid, "pass", PASS)

    logical_to_physical = {logical: 4 * bank + lane
                           for bank, indices in enumerate(code.bank_to_logical)
                           for lane, logical in enumerate(indices)}
    for logical in range(60):
        for valid in (60, 16):
            for variant, data, replacement in (
                    ("small", bases[1], bases[1][logical] + (-37 if logical % 2 else 41)),
                    ("min_to_max", [INT32_MIN] * 60, INT32_MAX),
                    ("max_to_min", [INT32_MAX] * 60, INT32_MIN)):
                words = list(code.encode(data))
                words[logical_to_physical[logical]] = replacement
                add(f"data{logical}_{variant}_valid{valid}", words, valid,
                    "single_data", CORRECTED, data)

    for limb in range(4):
        for replacement in (1, -1, INT32_MIN, INT32_MAX):
            for valid in (60, 16):
                words = list(code.encode(bases[0]))
                words[60 + limb] = replacement
                add(f"check_limb{limb}_value{replacement}_valid{valid}", words, valid,
                    "single_check_limb", CHECK, bases[0])

    # Both axes, both polarities, include magnitudes exceeding signed32.
    for axis in (0, 1):
        for total in (17, -19, (1 << 38) + 255, -(1 << 38) - 255):
            words = [0] * 64
            words[60 + 2 * axis:62 + 2 * axis] = limbs(total)
            add(f"check_axis{axis}_total{total}", words, 60, "check_axis", CHECK)

    for sign in (-1, 1):
        words = [0] * 64
        words[60:62] = limbs(-sign * 11)
        words[62:64] = limbs(-sign * 13)
        add(f"no_slope_sign{sign}", words, 60, "no_match_due", DUE)

    for error in (INT32_MAX + 2, INT32_MIN - 1):
        words = [0] * 64
        words[60:62] = limbs(-error)
        words[62:64] = limbs(-error)
        add(f"correction_out_of_fit_error{error}", words, 60, "out_of_fit_due", DUE)

    # Two DATA errors can collapse to an axis: these are CHECK *candidates*.
    words = list(code.encode(bases[0]))
    words[logical_to_physical[0]] = 1
    words[logical_to_physical[1]] = 1
    add("two_data_axis_alias", words, 60, "two_error_axis_alias", CHECK, bases[0])
    assert not result[-1]["returns_original_truth"]

    # h0 + h2 = (2,3), exactly h12: accepted wrong one-symbol correction.
    words = list(code.encode(bases[0]))
    words[logical_to_physical[0]] = 1
    words[logical_to_physical[2]] = 1
    add("two_data_single_column_miscorrection", words, 60, "two_error_miscorrection",
        CORRECTED, bases[0])
    assert result[-1]["index"] == 12 and not result[-1]["returns_original_truth"]

    words = [0] * 64
    words[60] = -1
    words[62] = -1
    add("two_check_single_column_miscorrection", words, 16, "two_error_miscorrection",
        CORRECTED, bases[0])
    assert not result[-1]["returns_original_truth"]

    # Deterministic bounded arbitrary corrupt physical signed32 words test the
    # whole input domain, including CHECK limb sign extension.
    for i in range(48):
        words = [rng.randint(INT32_MIN, INT32_MAX) for _ in range(64)]
        add(f"arbitrary_physical_{i}", words, 16 if i % 3 == 0 else 60, "arbitrary_physical")
    for axis in (0, 1):
        for sign in (-1, 1):
            data = [INT32_MAX if sign * pair[axis] > 0 else INT32_MIN
                    for pair in code.coefficients]
            checks = [INT32_MIN, INT32_MIN, INT32_MIN, INT32_MIN]
            if sign < 0:
                checks = [INT32_MAX] * 4
            add(f"syndrome_extreme_axis{axis}_sign{sign}", code.physical_words(data, checks),
                60, "syndrome_extreme")
    # Preserve the complete v1 fixture prefix, then append small syndromes in
    # nontrivial full-range DATA contexts. Row-serial shared arithmetic must
    # distinguish an exactly zero axis from +/-1 without stale row state.
    assert len(result) == 471
    for axis in (0, 1):
        for syndrome in (-1, 1):
            for valid in (60, 16):
                words = list(code.encode(bases[5]))
                words[60 + 2 * axis] -= syndrome
                add(f"nearzero_check_axis{axis}_syndrome{syndrome}_valid{valid}", words, valid,
                    "nearzero_check_axis", CHECK, bases[5])
                assert result[-1]["syndrome"][axis] == syndrome
                assert result[-1]["syndrome"][1-axis] == 0
    for error in (-1, 1):
        for valid in (60, 16):
            words = list(code.encode(bases[0]))
            words[logical_to_physical[0]] = error
            add(f"nearzero_data_error{error}_valid{valid}", words, valid,
                "nearzero_data", CORRECTED, bases[0])
    return result


def generate(coefficients: Path, output: Path, seed: int = 0x60_04_08,
             mapping: str | None = None) -> dict:
    code = Code.load(coefficients, mapping)
    vectors = cases(code, seed)
    output.mkdir(parents=True, exist_ok=True)
    # Flat arrays avoid simulator-specific JSON support and preserve logical
    # output order independently of physical placement.
    streams = {"input_words.hex": [], "expected_words.hex": [], "expected_status.hex": [],
               "expected_s0.hex": [], "expected_s1.hex": [], "expected_index.hex": [],
               "expected_patch.hex": [], "valid_count.hex": []}
    for item in vectors:
        streams["input_words.hex"] += [f"{x & 0xFFFFFFFF:08x}" for x in item["physical_words"]]
        payload = item["output"] + [0] * (60 - item["valid_count"])
        streams["expected_words.hex"] += [f"{x & 0xFFFFFFFF:08x}" for x in payload]
        streams["expected_status.hex"].append(f"{item['status_code']:x}")
        for axis in (0, 1):
            streams[f"expected_s{axis}.hex"].append(f"{item['syndrome'][axis] & ((1 << 41) - 1):011x}")
        streams["expected_index.hex"].append(f"{item['index'] if item['index'] is not None else 63:02x}")
        streams["expected_patch.hex"].append(f"{(item['patch'] or 0) & 0xFFFFFFFF:08x}")
        streams["valid_count.hex"].append(f"{item['valid_count']:02x}")
    for name, values in streams.items():
        (output / name).write_text("\n".join(values) + "\n")
    mode_vectors = [0, next(v["id"] for v in vectors if v["category"] == "pass" and v["valid_count"] == 60),
                    next(v["id"] for v in vectors if v["category"] == "pass" and v["valid_count"] == 16),
                    next(v["id"] for v in vectors if v["category"] == "single_data" and v["valid_count"] == 60),
                    next(v["id"] for v in vectors if v["category"] == "no_match_due")]
    (output / "mode_vectors.hex").write_text("\n".join(f"{i:08x}" for i in mode_vectors) + "\n")
    axis_names = ["pass_base0_valid60", "nearzero_check_axis0_syndrome1_valid60",
                  "nearzero_check_axis1_syndrome-1_valid60", "nearzero_data_error1_valid60",
                  "pass_base1_valid60", "nearzero_check_axis0_syndrome-1_valid60",
                  "nearzero_check_axis1_syndrome1_valid60", "nearzero_data_error-1_valid60",
                  "pass_base0_valid16", "nearzero_check_axis0_syndrome1_valid16",
                  "nearzero_check_axis1_syndrome-1_valid16", "nearzero_data_error1_valid16",
                  "no_slope_sign1", "two_data_axis_alias", "two_check_single_column_miscorrection",
                  "pass_base5_valid60"]
    by_name = {item["name"]: item["id"] for item in vectors}
    (output / "axis_vectors.hex").write_text("\n".join(f"{by_name[name]:08x}" for name in axis_names) + "\n")
    (output / "vectors.json").write_text(json.dumps(vectors, indent=2) + "\n")
    manifest = {"seed": seed, "mapping": mapping or json.loads(coefficients.read_text())["default_mapping"],
                "coefficient_sha256": hashlib.sha256(coefficients.read_bytes()).hexdigest(),
                "count": len(vectors), "legacy_fixture_count": 471,
                "legacy_prefix_sha256": hashlib.sha256(json.dumps(vectors[:471], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                "axis_stream_vectors": len(axis_names),
                "categories": dict(Counter(v["category"] for v in vectors)),
                "statuses": dict(Counter(v["status"] for v in vectors)),
                "full_count": sum(v["valid_count"] == 60 for v in vectors),
                "tail_count": sum(v["valid_count"] == 16 for v in vectors),
                "model": "unbounded Python int + exhaustive Fraction column enumeration",
                "scope": "deterministic functional fixtures; not reliability or Monte Carlo evidence"}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coefficients", type=Path, default=Path(__file__).resolve().parents[1] / "coefficients.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0x60_04_08)
    parser.add_argument("--mapping", choices=("factored", "sequential"))
    args = parser.parse_args()
    print(json.dumps(generate(args.coefficients, args.output, args.seed, args.mapping), sort_keys=True))


if __name__ == "__main__":
    main()
