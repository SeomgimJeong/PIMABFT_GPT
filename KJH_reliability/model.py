"""59 DATA + 5 CHECK-limb physical-lane PIM reliability functional model.

Adapted from source_code/PIM/pim_reliability/baseline/{common.py,src/kernel.cpp}.
The architecture, B=8 ACC32 updates, two's-complement wrap, base-128 lowering,
independent L-term checkpoints, and sparse bit-flip sites follow that reference.
This is NOT a native DRAM timing or physical BER simulator.
"""

import math
from collections import defaultdict

import numpy as np


DATA_LANES = 59
CHECK_LIMBS = (2, 3)
PHYSICAL_LANES = DATA_LANES + sum(CHECK_LIMBS)
PRODUCTS_PER_UPDATE = 8
LOWERING_BASE = 128
ACC_MASK = (1 << 32) - 1
MIN_I32 = -(1 << 31)
MAX_I32 = (1 << 31) - 1
ALPHA = tuple(list(range(-29, 0)) + list(range(1, 31)))

assert PHYSICAL_LANES == 64 and len(ALPHA) == DATA_LANES
assert len(set(ALPHA)) == DATA_LANES and 0 not in ALPHA
COEFFICIENT_TO_INDEX = {value: index for index, value in enumerate(ALPHA)}
CHECK_LANE_RANGES = ((59, 61), (61, 64))


def signed32(value):
    """Interpret a two's-complement ACC32 word as an exact signed integer."""
    result = int(value) & ACC_MASK
    return result if result < (1 << 31) else result - (1 << 32)


def flip_int8(value, bit):
    if not 0 <= bit < 8:
        raise ValueError("storage error bit must be 0..7")
    unsigned = (int(value) & 255) ^ (1 << bit)
    return unsigned if unsigned < 128 else unsigned - 256


def checksum_from_physical(physical):
    """Assemble two exact logical checks from five raw signed-32 MAC results."""
    return np.asarray((
        int(physical[59]) + 128 * int(physical[60]),
        int(physical[61]) + 128 * int(physical[62])
        + 16384 * int(physical[63]),
    ), dtype=np.int64)


def syndrome(data, checks):
    d = np.asarray(data, dtype=np.int64)
    return (
        int(np.sum(d, dtype=np.int64)) - int(checks[0]),
        sum(a * int(v) for a, v in zip(ALPHA, d)) - int(checks[1]),
    )


def decode(data, checks):
    """Attempt a single-logical-symbol correction.

    Returns (state, corrected_data, corrected_checks), where state is CLEAN,
    PATCHED, or DUE.  With only two checks, multiple-symbol errors can alias
    to a single-symbol syndrome; the decoder cannot guarantee DED.
    """
    s0, s1 = syndrome(data, checks)
    d = np.asarray(data, dtype=np.int64).copy()
    c = np.asarray(checks, dtype=np.int64).copy()
    if (s0, s1) == (0, 0):
        return "CLEAN", d, c
    if s0 and not s1:
        c[0] += s0  # faulty C0
    elif s1 and not s0:
        c[1] += s1  # faulty C1
    elif s0 and s1:
        if s1 % s0 != 0 or (s1 // s0) not in COEFFICIENT_TO_INDEX:
            return "DUE", d, c
        d[COEFFICIENT_TO_INDEX[s1 // s0]] -= s0
    else:
        raise AssertionError("unreachable syndrome case")
    if np.any(d < MIN_I32) or np.any(d > MAX_I32):
        return "DUE", np.asarray(data, dtype=np.int64).copy(), np.asarray(checks, dtype=np.int64).copy()
    # Full 4096-term worst-case ranges: C0 signed33, C1 signed37.
    if not (-(1 << 32) <= int(c[0]) < (1 << 32)):
        return "DUE", np.asarray(data, dtype=np.int64).copy(), np.asarray(checks, dtype=np.int64).copy()
    if not (-(1 << 36) <= int(c[1]) < (1 << 36)):
        return "DUE", np.asarray(data, dtype=np.int64).copy(), np.asarray(checks, dtype=np.int64).copy()
    if syndrome(d, c) != (0, 0):
        raise AssertionError("nonzero residual after single-symbol patch")
    return "PATCHED", d, c


class Prepared:
    def __init__(self, W, x):
        W = np.asarray(W)
        x = np.asarray(x)
        if W.dtype != np.int8 or x.dtype != np.int8:
            raise ValueError("W and x must be signed INT8")
        if W.ndim != 2 or x.ndim != 1 or W.shape[1] != x.size:
            raise ValueError("expected W[M,N] and x[N]")
        if x.size == 0 or x.size % PRODUCTS_PER_UPDATE:
            raise ValueError("N must be a positive multiple of B=8")

        self.W = W
        self.x = x
        self.M, self.N = W.shape
        self.G = (self.M + DATA_LANES - 1) // DATA_LANES
        self.U = self.N // PRODUCTS_PER_UPDATE
        self.storage_bit_sites = self.M * self.N * 8
        self.compute_bit_sites = self.G * PHYSICAL_LANES * self.U * 32

        # Preprocessing is healthy: R = K W before any storage fault is applied.
        padded_W = np.zeros((self.G * DATA_LANES, self.N), dtype=np.int8)
        padded_W[:self.M] = W
        grouped_W = padded_W.reshape(self.G, DATA_LANES, self.N)
        K = np.asarray((([1] * DATA_LANES), ALPHA), dtype=np.int64)
        R = np.einsum("ag,Ggn->Gan", K, grouped_W.astype(np.int64), optimize=False)
        if not (R[:, 0].min() >= -(1 << 13) and R[:, 0].max() < (1 << 13)):
            raise ValueError("C0 weight source exceeds signed14")
        if not (R[:, 1].min() >= -(1 << 17) and R[:, 1].max() < (1 << 17)):
            raise ValueError("C1 weight source exceeds signed18")

        digits = []
        for a, count in enumerate(CHECK_LIMBS):
            reconstructed = np.zeros((self.G, self.N), dtype=np.int64)
            for b in range(count):
                shifted = R[:, a] >> (7 * b)
                part = shifted if b == count - 1 else shifted & 127
                if part.min() < -128 or part.max() > 127:
                    raise ValueError("checksum limb is not signed8")
                digits.append(np.asarray(part, dtype=np.int8))
                reconstructed += part * (LOWERING_BASE ** b)
            if not np.array_equal(reconstructed, R[:, a]):
                raise AssertionError("R reconstruction failed")
        lowered_checks = np.stack(digits, axis=1)

        physical_weights = np.concatenate((grouped_W, lowered_checks), axis=1)
        if physical_weights.shape != (self.G, 64, self.N):
            raise AssertionError("physical layout is not 59+5")
        products = physical_weights.astype(np.int32) * x.astype(np.int32)[None, None, :]
        blocks = products.reshape(self.G * 64, self.U, 8).sum(axis=2, dtype=np.int64)
        if np.any(blocks < MIN_I32) or np.any(blocks > MAX_I32):
            raise ValueError("raw B8 update overflow")
        self.blocks = np.asarray(blocks, dtype=np.int32)
        self.prefix = np.empty((self.G * 64, self.U + 1), dtype=np.int64)
        self.prefix[:, 0] = 0
        self.prefix[:, 1:] = np.cumsum(self.blocks, axis=1, dtype=np.int64)
        if np.any(self.prefix < MIN_I32) or np.any(self.prefix > MAX_I32):
            raise ValueError("healthy ACC32 overflow")
        self.gold = W.astype(np.int64) @ x.astype(np.int64)
        self._validate_clean()

    def _validate_clean(self):
        for group in range(self.G):
            begin = group * 64
            values = self.prefix[begin:begin + 64, self.U]
            data = values[:DATA_LANES]
            checks = checksum_from_physical(values)
            if syndrome(data, checks) != (0, 0):
                raise AssertionError("healthy checksum invariant fails")
            real = min(DATA_LANES, self.M - group * DATA_LANES)
            if not np.array_equal(data[:real], self.gold[group * DATA_LANES:group * DATA_LANES + real]):
                raise AssertionError("healthy input/gold mismatch")

    def check_all_segments(self, Ls):
        """No-error gate for every requested checkpoint length."""
        for L in Ls:
            self.check_L(L)
            span = L // 8
            for group in range(self.G):
                begin = group * 64
                for start in range(0, self.U, span):
                    values = self.prefix[begin:begin + 64, start + span] - self.prefix[begin:begin + 64, start]
                    if syndrome(values[:DATA_LANES], checksum_from_physical(values)) != (0, 0):
                        raise AssertionError("clean L checkpoint invariant fails")

    def check_L(self, L):
        if L < PRODUCTS_PER_UPDATE or L % PRODUCTS_PER_UPDATE or self.N % L:
            raise ValueError("L must divide N and be a multiple of B=8")


def _sum_storage_deltas(ch_deltas, start, end):
    return sum(delta for update, delta in ch_deltas.items() if start <= update < end)


def _faulty_accum(prepared, channel, start, end, storage_deltas, bit_masks):
    """Literal-equivalent sparse replay of old kernel's ACC32-after-B8 flips."""
    state = 0
    cursor = start
    updates = sorted({u for u in storage_deltas if start <= u < end}
                     | {u for u in bit_masks if start <= u < end})
    for update in updates:
        increment = int(prepared.prefix[channel, update + 1] - prepared.prefix[channel, cursor])
        increment += _sum_storage_deltas(storage_deltas, cursor, update + 1)
        state = (state + increment) & ACC_MASK
        state ^= bit_masks.get(update, 0)
        cursor = update + 1
    increment = int(prepared.prefix[channel, end] - prepared.prefix[channel, cursor])
    increment += _sum_storage_deltas(storage_deltas, cursor, end)
    state = (state + increment) & ACC_MASK
    return signed32(state)


def evaluate(prepared, L, storage_sites=(), compute_sites=()):
    """Evaluate one full GEMV trial with pre-MAC W faults and ACC32 bit flips.

    Sites are flattened bit indices:
      storage: (((row*N)+column)*8 + bit), on DATA W only.
      compute: (((group*64+physical_lane)*U+update)*32 + bit).

    CE, DUE and SDC classify checkpoint outcomes. DUE is a decoder rejection;
    an undetected or miscorrected DATA result is SDC, not DUE. DUE checkpoints
    retain raw DATA for L2 diagnostic output (not accepted for consumption).
    """
    prepared.check_L(L)
    span = L // 8
    segments = prepared.N // L
    storage_sites = [int(site) for site in storage_sites]
    compute_sites = [int(site) for site in compute_sites]
    if len(set(storage_sites)) != len(storage_sites):
        raise ValueError("duplicate storage bit site")
    if len(set(compute_sites)) != len(compute_sites):
        raise ValueError("duplicate compute bit site")
    if any(site < 0 or site >= prepared.storage_bit_sites for site in storage_sites):
        raise ValueError("storage site outside real W")
    if any(site < 0 or site >= prepared.compute_bit_sites for site in compute_sites):
        raise ValueError("compute site outside issued physical lanes")

    storage_masks = defaultdict(int)
    for site in storage_sites:
        cell, bit = divmod(site, 8)
        storage_masks[divmod(cell, prepared.N)] ^= (1 << bit)

    increments = defaultdict(dict)  # physical_channel -> {B8_update: sum(delta W*x)}
    for (row, column), mask in storage_masks.items():
        old = int(prepared.W[row, column])
        new = (old & 255) ^ mask
        new = new if new < 128 else new - 256
        delta = (new - old) * int(prepared.x[column])
        if delta:
            channel = (row // DATA_LANES) * 64 + row % DATA_LANES
            update = column // 8
            increments[channel][update] = increments[channel].get(update, 0) + delta

    masks = defaultdict(dict)  # physical_channel -> {B8_update: bit_xor_mask}
    for site in compute_sites:
        acc_update, bit = divmod(site, 32)
        channel, update = divmod(acc_update, prepared.U)
        masks[channel][update] = masks[channel].get(update, 0) ^ (1 << bit)

    touched = defaultdict(set)  # (group,segment) -> channel IDs
    for channel, changes in increments.items():
        for update in changes:
            touched[channel // 64, update // span].add(channel)
    for channel, changes in masks.items():
        for update in changes:
            touched[channel // 64, update // span].add(channel)

    counts = dict(CE=0, DUE=0, SDC=0, clean=prepared.G * segments,
                  detector_alarm=0, logical_miscorrection=0, masked_fault_checkpoints=0,
                  raw_data_corrupted_checkpoints=0, raw_check_corrupted_checkpoints=0,
                  padded_only_wrong_accepted_checkpoints=0)
    raw_delta = np.zeros(prepared.M, dtype=np.int64)
    out_delta = np.zeros(prepared.M, dtype=np.int64)
    for (group, segment), channels in sorted(touched.items()):
        first_update, last_update = segment * span, (segment + 1) * span
        first_ch = group * 64
        truth = prepared.prefix[first_ch:first_ch + 64, last_update] - prepared.prefix[first_ch:first_ch + 64, first_update]
        faulty = truth.copy()
        for channel in channels:
            faulty[channel - first_ch] = _faulty_accum(
                prepared, channel, first_update, last_update,
                increments.get(channel, {}), masks.get(channel, {}))
        raw_D, raw_C = faulty[:DATA_LANES].copy(), checksum_from_physical(faulty)
        true_D, true_C = truth[:DATA_LANES], checksum_from_physical(truth)
        start_row = group * DATA_LANES
        real = min(DATA_LANES, prepared.M - start_row)
        if np.any(raw_D != true_D):
            counts["raw_data_corrupted_checkpoints"] += 1
        if np.any(raw_C != true_C):
            counts["raw_check_corrupted_checkpoints"] += 1
        state, decoded_D, decoded_C = decode(raw_D, raw_C)
        if state != "CLEAN":
            counts["detector_alarm"] += 1
        elif np.array_equal(raw_D, true_D) and np.array_equal(raw_C, true_C):
            counts["masked_fault_checkpoints"] += 1
        if state == "DUE":
            counts["DUE"] += 1
            counts["clean"] -= 1
            emitted_D = raw_D
        elif state == "PATCHED" and np.array_equal(decoded_D, true_D) and np.array_equal(decoded_C, true_C):
            counts["CE"] += 1
            counts["clean"] -= 1
            emitted_D = decoded_D
        else:
            emitted_D = decoded_D
            if state == "PATCHED" and (not np.array_equal(decoded_D, true_D)
                                       or not np.array_equal(decoded_C, true_C)):
                counts["logical_miscorrection"] += 1
            if np.any(emitted_D[:real] != true_D[:real]):
                counts["SDC"] += 1
                counts["clean"] -= 1
            elif np.any(emitted_D[real:] != true_D[real:]):
                counts["padded_only_wrong_accepted_checkpoints"] += 1
        raw_delta[start_row:start_row + real] += raw_D[:real] - true_D[:real]
        out_delta[start_row:start_row + real] += emitted_D[:real] - true_D[:real]

    if sum(counts[name] for name in ("CE", "DUE", "SDC", "clean")) != prepared.G * segments:
        raise AssertionError("nonexclusive/omitted checkpoint classification")
    Q = sum(int(value) ** 2 for value in prepared.gold)

    def relative_l2(delta):
        sse = sum(int(value) ** 2 for value in delta)
        return math.sqrt(sse / Q) if Q else (0.0 if sse == 0 else None)

    return dict(
        L=L, groups=prepared.G, total_checkpoints=prepared.G * segments,
        storage_bit_faults=len(storage_sites), compute_bit_faults=len(compute_sites),
        storage_cells_changed=len(storage_masks), **counts,
        CE_any_vector=bool(counts["CE"]), DUE_any_vector=bool(counts["DUE"]),
        SDC_any_vector=bool(counts["SDC"]),
        raw_relative_L2=relative_l2(raw_delta),
        corrected_relative_L2=relative_l2(out_delta),
        corrected_output_exact=not np.any(out_delta),
        accepted=not counts["DUE"],
    )


def sample_bit_sites(rng, size, F):
    """Choose F independent Bernoulli bit-error locations conditional on F."""
    if F < 0 or F > size:
        raise ValueError("invalid conditional bit error count")
    if F == 0:
        return ()
    return tuple(int(site) for site in rng.choice(size, size=F, replace=False))


def binomial_weights(n, p, tail_limit=1e-12):
    """Exact Binomial(N,p) recurrence. No arbitrary high-F cutoff."""
    if not 0 <= p < 1 or n < 0:
        raise ValueError("invalid binomial parameters")
    if n == 0 or p == 0:
        return [1.0], 0.0
    weights = [math.exp(n * math.log1p(-p))]
    cumulative = weights[0]
    f = 0
    while 1.0 - cumulative > tail_limit and f < n:
        weight = weights[-1] * (n - f) / (f + 1) * p / (1 - p)
        weights.append(weight)
        cumulative = math.fsum(weights)
        f += 1
    return weights, max(0.0, 1.0 - cumulative)


def sample_storage_sites(rng, prepared, p_storage):
    F = int(rng.binomial(prepared.storage_bit_sites, p_storage))
    return sample_bit_sites(rng, prepared.storage_bit_sites, F)
