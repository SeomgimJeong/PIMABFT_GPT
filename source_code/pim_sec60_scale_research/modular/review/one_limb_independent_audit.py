"""Small, exhaustive arithmetic certificates; no repository writes on execution.

Run from repository root:
  python source_code/pim_sec60_scale_research/modular/review/one_limb_independent_audit.py

Scope: fixed exact unweighted sum plus one modulus p <= 256, 60 DATA
coefficients, one arbitrary physical output. This is a syndrome-only frontier,
not an impossibility theorem for decoders using input-specific side information.
"""
import importlib.util
import itertools
import json
import math
from pathlib import Path


def signed_errors(max_bits=3):
    """Every realizable absolute signed-INT32 delta from <=max_bits flips.

    The difference is a signed sum of distinct powers, including bit31.
    Negating all signs preserves gcd, so fix the first sign positive.
    Each such assignment is realizable by two signed INT32 bit patterns.
    """
    result = []
    for count in range(1, max_bits + 1):
        for positions in itertools.combinations(range(32), count):
            for tail in itertools.product((-1, 1), repeat=count - 1):
                signs = (1,) + tail
                delta = sum(sign * (1 << bit) for bit, sign in zip(positions, signs))
                if delta < 0:
                    delta, signs = -delta, tuple(-s for s in signs)
                assert 0 < delta < 2**32
                # Construct an actual signed-INT32 bit flip pair for this delta.
                before = 0
                for bit, sign in zip(positions, signs):
                    if (sign < 0) != (bit == 31):
                        before |= 1 << bit
                after = before ^ sum(1 << bit for bit in positions)
                signed = lambda w: w if w < 2**31 else w - 2**32
                assert signed(after) - signed(before) == delta
                result.append((count, delta, positions, signs))
    return sorted(result)


def prime(p):
    return p > 1 and all(p % d for d in range(2, math.isqrt(p) + 1))


def main():
    errors = signed_errors()
    two_errors = [e for k, e, _, _ in errors if k <= 2]
    witnesses, eligible = [], []
    for p in range(2, 257):
        if all(p // math.gcd(p, e) >= 61 for e in two_errors):
            eligible.append(p)
            # Exact CHECK limb r scales the physical bit-error delta by 256^r.
            # No DATA coefficient can explain its axis syndrome.
            assert all((c * 256**r * e) % p for c in range(1, 61)
                       for r in range(3) for e in two_errors)
        # Strictly less than 60 suffices for a DATA/DATA collision, even
        # without invoking a CHECK fault or the reserved coefficient zero.
        k, e, positions, signs = next(item for item in errors
                                    if p // math.gcd(p, item[1]) < 60)
        witnesses.append({"p": p, "bits": k, "delta": e,
                          "effective_modulus": p // math.gcd(p, e),
                          "positions": positions, "signs": signs})
    assert len(witnesses) == 255 and max(w["bits"] for w in witnesses) == 3
    assert max(eligible) == 249 and max(p for p in eligible if prime(p)) == 239

    # Range-assisted p251, L8: all two-bit blind errors have separation25.
    p251_blind = sorted(set(e for e in two_errors if e % 251 == 0))
    assert p251_blind == [2**k * (2**25 + 1) for k in range(7)]
    data_lo, data_hi = -4145280 * 8, 4177920 * 8
    assert max(data_hi, -data_lo - 1) < 2**25 + 1
    assert data_hi - data_lo < 2**31 + 64
    # The physical exact-CHECK interval is even safe through L512.
    check_lo, check_hi = -16256 * 512, 16384 * 512
    assert max(check_hi, -check_lo - 1) < 2**25 + 1
    assert check_hi - check_lo < 2**31 + 64

    # Exact enumeration of all byte replacements, independently checking the
    # proposed central-weight certificate for every prime 128 < p <= 251.
    central = []
    tested = 0
    for p in range(129, 252):
        if not prime(p):
            continue
        for w in range(-128, 128):
            changes = [(changed - w) % p == 0
                       for changed in range(-128, 128) if changed != w]
            blind = any(changes)
            assert (not blind) == (128 - p <= w <= p - 129)
            tested += len(changes)
        central.append({"p": p, "safe_W": [128-p, p-129],
                        "syndrome_only_two_output_bits": p in eligible,
                        "range_assisted_L8_two_output_bits": p in eligible or p == 251})

    root = Path(__file__).resolve().parents[4]
    path = root / "10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py"
    spec = importlib.util.spec_from_file_location("hybrid_audited", path)
    hybrid = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hybrid)
    x = [1] + [0] * 7
    # Actual INT8 W, raw UINT8 S=239: W1 -> W3 is one stored-weight bit.
    u = [[239] * 8 for _ in range(60)]
    y, z, dm, cm = hybrid.encode(u, x, 239)
    received = list(y)
    received[0] += 478
    assert hybrid.decode(received, z, 239, dm, cm) == (None, "DUE")
    weight_witness = {"W_before": 1, "W_after": 3, "S": 239, "x": 1,
                      "delta": 478, "status": "DUE"}
    # Three output flips 17 -> 256 give delta239; all physical bounds/gcd pass.
    u = [[17, 1] + [0] * 6 for _ in range(60)]
    y, z, dm, cm = hybrid.encode(u, x, 239)
    received = list(y)
    received[0] = 256
    assert (17 ^ 256).bit_count() == 3
    assert hybrid.decode(received, z, 239, dm, cm) == (None, "DUE")
    output_witness = {"before": 17, "after": 256, "bits": 3,
                      "delta": 239, "status": "DUE"}

    more_witnesses = []
    for length, row, x, after in [
        # First B8 scale255; second B8 scale253. W127 except last W1.
        (16, [32385] * 8 + [32131] * 7 + [253], [0] * 16, 33554433),
        (8, [5, 1] + [0] * 6, [1] + [0] * 7, 256),
    ]:
        u = [row] * 60
        y, z, dm, cm = hybrid.encode(u, x, 251)
        received = list(y)
        received[0] = after
        assert hybrid.decode(received, z, 251, dm, cm) == (None, "DUE")
        more_witnesses.append({"p": 251, "L": length, "U_row": row, "x": x,
                               "before": y[0], "after": after,
                               "bits": (y[0] ^ after).bit_count(),
                               "row_metadata": dm[0], "status": "DUE"})

    # A different fault model: two intermediate ACC bits before later terms.
    # This is an arithmetic witness, not a claim about internal hardware sites.
    u = [[-32128] * 7 + [-31877]] + [[31877] * 7 + [31626] for _ in range(59)]
    x = [0, 100] + [0] * 6
    y, z, dm, cm = hybrid.encode(u, x, 251)
    received = list(y)
    received[0] += 33554433
    assert hybrid.decode(received, z, 251, dm, cm) == (None, "DUE")
    intermediate = {"p": 251, "L": 8, "scale": 251,
                    "row0_W": [-128] * 7 + [-127],
                    "other_W": [127] * 7 + [126], "x": x,
                    "intermediate_before": 0, "intermediate_after": 33554433,
                    "final_before": y[0], "final_after": received[0],
                    "final_bits": ((y[0] & 0xffffffff) ^ received[0]).bit_count(),
                    "status": "DUE"}

    print(json.dumps({"status": "PASS", "signed_error_representations": len(errors),
                      "two_bit_moduli": eligible,
                      "two_bit_primes": [p for p in eligible if prime(p)],
                      "all_moduli_upper_bound_witnesses": witnesses,
                      "central_weight_certificates": central,
                      "byte_replacement_pairs_checked": tested,
                      "p251_range_assisted_L8_two_bit": "PROVED",
                      "p251_two_bit_blind_deltas": p251_blind,
                      "different_intermediate_ACC_model_witness": intermediate,
                      "physical_decoder_counterexamples": [weight_witness, output_witness] + more_witnesses}, indent=2))


if __name__ == "__main__":
    main()
