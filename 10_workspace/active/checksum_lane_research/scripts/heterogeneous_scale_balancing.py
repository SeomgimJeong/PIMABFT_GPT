"""Synthetic, reproducible sign balancing for exact 59 DATA + 5 CHECK.

Each chosen sign is fixed across one entire checkpoint. The arithmetic verifier
certifies the resulting 2-limb and 3-limb checksum weights and single-DATA
correction. Optimization failure means unverified packing, never a valid code.
"""

import argparse
import json
import math
from pathlib import Path
import random
import time


N = 59
SLOPES = [sign * magnitude for magnitude in range(1, 30) for sign in [1, -1]] + [30]
NARROW = (-32896, 32639)
WIDE = (-8421504, 8355711)


def excess(value, limits):
    return max(limits[0] - value, value - limits[1], 0)


def energy(narrow, wide):
    return sum((excess(n, NARROW) / 32768)**2 + (excess(w, WIDE) / 8388608)**2 for n, w in zip(narrow, wide))


def checksum_weights(weights, signs):
    length = len(weights[0])
    narrow = [sum(signs[i] * weights[i][j] for i in range(N)) for j in range(length)]
    wide = [sum(SLOPES[i] * signs[i] * weights[i][j] for i in range(N)) for j in range(length)]
    return narrow, wide


def solve(weights, seed, restarts, steps):
    rng = random.Random(seed)
    best = None
    best_energy = float("inf")
    attempts = 0
    for restart in range(restarts):
        signs = [rng.choice([-1, 1]) for _ in range(N)]
        narrow, wide = checksum_weights(weights, signs)
        current_energy = energy(narrow, wide)
        for step in range(steps):
            attempts += 1
            if current_energy < best_energy:
                best_energy = current_energy
                best = signs.copy()
            if current_energy == 0:
                return signs, attempts, restart, best_energy
            position = rng.randrange(N)
            change = -2 * signs[position]
            new_narrow = [value + change * w for value, w in zip(narrow, weights[position])]
            new_wide = [value + change * SLOPES[position] * w for value, w in zip(wide, weights[position])]
            new_energy = energy(new_narrow, new_wide)
            temperature = 0.8 * (0.002 / 0.8)**(step / max(1, steps - 1))
            if new_energy <= current_energy or rng.random() < math.exp((current_energy - new_energy) / temperature):
                signs[position] *= -1
                narrow, wide = new_narrow, new_wide
                current_energy = new_energy
        if current_energy < best_energy:
            best_energy = current_energy
            best = signs.copy()
    return best, attempts, restarts, best_energy


def limbs(value, count):
    digits = []
    remainder = value
    for _ in range(count):
        digit = (remainder + 128) % 256 - 128
        digits.append(digit)
        remainder = (remainder - digit) // 256
    assert remainder == 0
    assert all(-128 <= digit <= 127 for digit in digits)
    assert sum(digit * 256**index for index, digit in enumerate(digits)) == value
    return digits


def verify(weights, signs, seed):
    narrow, wide = checksum_weights(weights, signs)
    physical_weights = []
    for values, width in [(narrow, 2), (wide, 3)]:
        packed = [limbs(value, width) for value in values]
        physical_weights.extend([[digits[index] for digits in packed] for index in range(width)])
    rng = random.Random(seed)
    x = [rng.randrange(-128, 128) for _ in weights[0]]
    for row in weights + physical_weights:
        lower = sum(min(-128 * value, 127 * value) for value in row)
        upper = sum(max(-128 * value, 127 * value) for value in row)
        assert -(2**31) <= lower <= upper < 2**31
    y = [sum(w * value for w, value in zip(row, x)) for row in weights]
    physical_checks = [sum(w * value for w, value in zip(row, x)) for row in physical_weights]
    clean_words = y + physical_checks
    assert all(-(2**31) <= word < 2**31 for word in clean_words)
    check_narrow = physical_checks[0] + 256 * physical_checks[1]
    check_wide = physical_checks[2] + 256 * physical_checks[3] + 65536 * physical_checks[4]
    assert check_narrow == sum(signs[i] * y[i] for i in range(N))
    assert check_wide == sum(SLOPES[i] * signs[i] * y[i] for i in range(N))

    def decode(words):
        read_narrow = words[N] + 256 * words[N + 1]
        read_wide = words[N + 2] + 256 * words[N + 3] + 65536 * words[N + 4]
        s1 = sum(signs[i] * words[i] for i in range(N)) - read_narrow
        s0 = sum(SLOPES[i] * signs[i] * words[i] for i in range(N)) - read_wide
        if s0 == 0 and s1 == 0:
            return "CLEAN", words[:N]
        if s0 == 0 or s1 == 0:
            return "DATA_SAFE", words[:N]
        matches = [i for i in range(N) if s0 == SLOPES[i] * s1]
        if len(matches) != 1:
            return "DUE", words[:N]
        position = matches[0]
        corrected = words[position] - signs[position] * s1
        if not -(2**31) <= corrected < 2**31:
            return "DUE", words[:N]
        result = words[:N]
        result[position] = corrected
        return "CORRECTED", result

    assert decode(clean_words) == ("CLEAN", y)
    checks = 0
    for location in range(len(clean_words)):
        original = clean_words[location]
        bit_flips = [((original & 0xffffffff) ^ (1 << bit)) for bit in range(32)]
        bit_flips = [value if value < 2**31 else value - 2**32 for value in bit_flips]
        replacements = bit_flips + [-(2**31), 2**31 - 1, 0, rng.randrange(-(2**31), 2**31)]
        for changed in replacements:
            if changed == original:
                continue
            corrupted = clean_words.copy()
            corrupted[location] = changed
            status, decoded = decode(corrupted)
            assert decoded == y
            assert status == ("CORRECTED" if location < N else "DATA_SAFE")
            checks += 1
    return checks


def make_weights(length, seed, block):
    rng = random.Random(seed)
    rows = []
    for _ in range(N):
        scales = [rng.randrange(256) for _ in range((length + block - 1) // block)]
        rows.append([scales[j // block] * rng.randrange(-128, 128) for j in range(length)])
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixtures", type=int, default=8)
    parser.add_argument("--restarts", type=int, default=16)
    parser.add_argument("--steps", type=int, default=2500)
    parser.add_argument("--block", type=int, default=1)
    parser.add_argument("--lengths", type=int, nargs="+", default=[8, 16, 32, 64])
    parser.add_argument("--output", default="research/heterogeneous_scale_balancing_results.json")
    parser.add_argument("--revalidate", nargs="+", help="Revalidate saved certificates using physical MAC outputs and all 64 fault positions.")
    args = parser.parse_args()
    if args.revalidate:
        for filename in args.revalidate:
            path = Path(filename)
            payload = json.loads(path.read_text(encoding="utf-8"))
            total = 0
            for result in payload["results"]:
                if result["certified"]:
                    weights = make_weights(result["L"], result["seed"], result["scale_block_length"])
                    result["decoder_cases"] = verify(weights, result["signs"], result["seed"] + 200000)
                    total += result["decoder_cases"]
            payload["verification"] = {"physical_mac_inputs": "All CHECK inputs are signed INT8 limbs, CHECK scale=1", "normal_acc32_overflow_checked": True,
                "fault_positions": "All 59 DATA and 5 physical CHECK outputs", "fault_cases": "Each of 32 bit flips, INT32 minimum, INT32 maximum, zero, one random replacement", "total_cases": total}
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(json.dumps({"file": filename, "certified_cases_verified": total}), flush=True)
        return
    results = []
    for length in args.lengths:
        for fixture in range(args.fixtures):
            seed = 2026111500 + length * 10 + fixture
            weights = make_weights(length, seed, args.block)
            baseline_narrow, baseline_wide = checksum_weights(weights, [1] * N)
            baseline = energy(baseline_narrow, baseline_wide) == 0
            started = time.monotonic()
            signs, attempts, restart, best_energy = solve(weights, seed + 100000, args.restarts, args.steps)
            narrow, wide = checksum_weights(weights, signs)
            certified = energy(narrow, wide) == 0
            checks = verify(weights, signs, seed + 200000) if certified else 0
            result = {
                "L": length, "fixture": fixture, "seed": seed,
                "scale_block_length": args.block, "certified": certified,
                "baseline_fixed_signs_certified": baseline,
                "narrow_range": [min(narrow), max(narrow)],
                "wide_range": [min(wide), max(wide)],
                "best_energy": best_energy, "steps": attempts,
                "restarts": restart, "seconds": round(time.monotonic() - started, 3),
                "decoder_cases": checks, "signs": signs if certified else None,
            }
            results.append(result)
            print(json.dumps({key: result[key] for key in ["L", "fixture", "certified", "seconds", "best_energy"]}), flush=True)
    summary = [{"L": length, "certified": sum(r["certified"] for r in results if r["L"] == length), "fixtures": args.fixtures,
                "baseline_certified": sum(r["baseline_fixed_signs_certified"] for r in results if r["L"] == length)} for length in args.lengths]
    payload = {"model": "Synthetic independent uniform signed INT8 weights and UINT8 scales. No actual-model coverage claim.",
               "coefficients": "(t_i epsilon_i, epsilon_i), distinct t_i in +1,-1,...,+29,-29,+30; epsilon fixed across checkpoint",
               "settings": vars(args), "summary": summary, "results": results}
    Path(args.output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
