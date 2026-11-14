"""Conditional four-lane exact signed sum plus modulo-63157 checksum.

Scales may differ at every weight coordinate. Fixed per-row signs are searched
offline and admitted only after exact two-signed-byte packing certification.
Synthetic search success is not an actual-model or global feasibility claim.
"""

import argparse
import json
import math
from pathlib import Path
import random
import time

from scale_factored_sec import signed32, split_signed8


COUNT = 60
MODULUS = 63157
SLOPES = [sign * magnitude for magnitude in range(1, 31) for sign in (1, -1)]
LOWER, UPPER = -32896, 32639


def penalty(values):
    return sum((max(LOWER - value, value - UPPER, 0) / 32768)**2 for value in values)


def exact_weights(weights, signs):
    return [sum(signs[i] * weights[i][j] for i in range(COUNT))
            for j in range(len(weights[0]))]


def solve(weights, seed, restarts, steps):
    rng = random.Random(seed)
    best_signs = [1] * COUNT
    best_energy = penalty(exact_weights(weights, best_signs))
    for restart in range(restarts):
        signs = [rng.choice((-1, 1)) for _ in range(COUNT)]
        values = exact_weights(weights, signs)
        energy = penalty(values)
        for step in range(steps):
            if energy < best_energy:
                best_signs, best_energy = signs.copy(), energy
            if energy == 0:
                return signs, best_energy, restart * steps + step
            index = rng.randrange(COUNT)
            change = -2 * signs[index]
            proposed = [value + change * weight for value, weight in zip(values, weights[index])]
            proposed_energy = penalty(proposed)
            temperature = 0.8 * (0.002 / 0.8)**(step / max(1, steps - 1))
            if proposed_energy <= energy or rng.random() < math.exp((energy - proposed_energy) / temperature):
                signs[index] *= -1
                values, energy = proposed, proposed_energy
        if energy < best_energy:
            best_signs, best_energy = signs.copy(), energy
    return best_signs, best_energy, restarts * steps


def make_fixture(length, seed, block):
    rng = random.Random(seed)
    scales = [[rng.randrange(256) for _ in range((length + block - 1) // block)]
              for _ in range(COUNT)]
    raw = [[rng.randrange(-128, 128) for _ in range(length)] for _ in range(COUNT)]
    weights = [[scales[i][j // block] * raw[i][j] for j in range(length)]
               for i in range(COUNT)]
    return weights, raw, scales


def minimum_modulus_signed_weight():
    """NAF minimizes weight among signed binary expansions; it is a lower bound
    when expansions are additionally restricted to the 32 physical bit sites.
    """
    minimum = 33
    witness = None
    multiples = ((1 << 32) - 1) // MODULUS
    for multiplier in range(1, multiples + 1):
        value = multiplier * MODULUS
        remaining = value
        weight = 0
        while remaining:
            if remaining & 1:
                remaining -= 2 - remaining % 4
                weight += 1
            remaining //= 2
        if weight < minimum:
            minimum, witness = weight, value
    assert minimum == 6
    return {"positive_multiples_checked": multiples, "minimum_signed_weight": minimum,
            "witness": witness, "witness_multiplier": witness // MODULUS}


def verify(weights, raw, scales, block, signs, seed):
    rng = random.Random(seed)
    length = len(weights[0])
    activation = [rng.randrange(-128, 128) for _ in range(length)]
    exact = exact_weights(weights, signs)
    assert all(LOWER <= value <= UPPER for value in exact)
    modular = [sum(SLOPES[i] * signs[i] * weights[i][j] for i in range(COUNT))
               for j in range(length)]
    modular = [(value + MODULUS // 2) % MODULUS - MODULUS // 2 for value in modular]
    physical_weights = []
    for row in (exact, modular):
        digits = [split_signed8(value) for value in row]
        physical_weights.extend([[pair[d] for pair in digits] for d in range(2)])
    data = [sum(w * x for w, x in zip(row, activation)) for row in weights]
    checks = [sum(w * x for w, x in zip(row, activation)) for row in physical_weights]
    clean = data + checks
    assert all(-(1 << 31) <= value < (1 << 31) for value in clean)

    def decode(words):
        s0 = sum(signs[i] * words[i] for i in range(COUNT)) - words[60] - 256 * words[61]
        s1 = (sum(SLOPES[i] * signs[i] * words[i] for i in range(COUNT))
              - words[62] - 256 * words[63]) % MODULUS
        if s0 == 0:
            return words[:COUNT], "PASS" if s1 == 0 else "CHECK"
        if s0 % MODULUS == 0:
            return None, "DUE"
        if s1 == 0:
            return words[:COUNT], "CHECK"
        locations = [i for i, slope in enumerate(SLOPES) if (slope * s0) % MODULUS == s1]
        if len(locations) != 1:
            return None, "DUE"
        index = locations[0]
        result = words[:COUNT]
        result[index] -= signs[index] * s0
        if not -(1 << 31) <= result[index] < (1 << 31):
            return None, "DUE"
        return result, "CORRECTED"

    assert decode(clean) == (data, "PASS")
    counts = {"physical_fault_cases": 0, "guaranteed_bit_cases": 0,
              "data_modulus_exception_cases": 0, "check_ambiguity_cases": 0,
              "single_weight_byte_cases": 0}
    for location in range(64):
        original = clean[location]
        guaranteed = {signed32((original & 0xffffffff) ^ (1 << bit)) for bit in range(32)}
        for bits in (2, 3, 4, 5):
            for _ in range(8):
                mask = sum(1 << bit for bit in rng.sample(range(32), bits))
                guaranteed.add(signed32((original & 0xffffffff) ^ mask))
        arbitrary = {-(1 << 31), (1 << 31) - 1, 0, -1, 1,
                     signed32(original + MODULUS), signed32(original - MODULUS)}
        arbitrary.update(rng.randrange(-(1 << 31), 1 << 31) for _ in range(8))
        for replacement in guaranteed | arbitrary:
            if replacement == original:
                continue
            damaged = clean.copy()
            damaged[location] = replacement
            result, status = decode(damaged)
            counts["physical_fault_cases"] += 1
            if replacement in guaranteed:
                assert result == data, (location, replacement, status)
                counts["guaranteed_bit_cases"] += 1
            if location < COUNT:
                if (replacement - original) % MODULUS == 0:
                    assert status == "DUE"
                    counts["data_modulus_exception_cases"] += 1
                else:
                    assert result == data and status == "CORRECTED"
            elif status == "DUE":
                counts["check_ambiguity_cases"] += 1
            else:
                assert result == data
    # A faulty INT8 weight remains INT8. Nonzero delta*x*S has no factor 461.
    for location in range(COUNT):
        column = rng.randrange(length)
        original_weight = raw[location][column]
        for replacement in range(-128, 128):
            error = (replacement - original_weight) * activation[column] * scales[location][column // block]
            damaged = clean.copy()
            damaged[location] += error
            assert -(1 << 31) <= damaged[location] < (1 << 31)
            assert error == 0 or error % MODULUS != 0
            assert decode(damaged)[0] == data
            counts["single_weight_byte_cases"] += 1
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lengths", type=int, nargs="+", default=[8, 16, 32, 64])
    parser.add_argument("--fixtures", type=int, default=4)
    parser.add_argument("--restarts", type=int, default=8)
    parser.add_argument("--steps", type=int, default=1600)
    parser.add_argument("--output", default="research/heterogeneous_scale_four_hybrid_results.json")
    args = parser.parse_args()
    # Differences of distinct location labels have magnitude <=60, below 137 and 461.
    assert MODULUS == 137 * 461
    assert all(math.gcd(a - b, MODULUS) == 1 for i, a in enumerate(SLOPES) for b in SLOPES[i + 1:])
    bit_certificate = minimum_modulus_signed_weight()
    results = []
    for block in (1, 8):
        for length in args.lengths:
            for fixture in range(args.fixtures):
                seed = 2026111520 + block * 10000 + length * 10 + fixture
                weights, raw, scales = make_fixture(length, seed, block)
                started = time.monotonic()
                signs, energy, attempts = solve(weights, seed + 100000, args.restarts, args.steps)
                exact = exact_weights(weights, signs)
                certified = all(LOWER <= value <= UPPER for value in exact)
                verification = verify(weights, raw, scales, block, signs, seed + 200000) if certified else None
                result = {"L": length, "scale_block_length": block, "fixture": fixture,
                          "seed": seed, "certified": certified, "best_energy": energy,
                          "attempts": attempts, "seconds": round(time.monotonic() - started, 3),
                          "exact_range": [min(exact), max(exact)],
                          "signs": signs if certified else None, "verification": verification}
                results.append(result)
                print(json.dumps({k: result[k] for k in ("L", "scale_block_length", "fixture", "certified", "seconds")}), flush=True)
    summary = [{"L": length, "scale_block_length": block,
                "certified": sum(r["certified"] for r in results if r["L"] == length and r["scale_block_length"] == block),
                "fixtures": args.fixtures} for block in (1, 8) for length in args.lengths]
    payload = {"model": "Synthetic uniform INT8 W, UINT8 scale, per-term or B8 scale variation; exact arithmetic",
               "layout": "60 DATA + 2 exact signed-sum limbs + 2 modulo-63157 limbs",
               "scope": "Actual-checkpoint packing certificate; one physical output fault; no replay",
               "guarantees": {"nonzero_data_errors": "All e with 63157 not dividing e",
                              "five_bit_basis": bit_certificate,
                              "single_weight_byte": "deltaW*x*S has no factor 461; all nonzero errors correct with exact no-overflow arithmetic"},
               "settings": vars(args), "summary": summary, "results": results}
    Path(args.output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
