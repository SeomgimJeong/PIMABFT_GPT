"""PIM 61+3 functional fault model; no native timing or limb-feasibility claim.

All source words are frozen before exposure. Each dot product is assigned to one
of 64 existing logical physical owners, including all K visits and resets. Check
coefficients require a wider scalar MAC and are labelled IDEAL_WIDE_CHECK.
"""
from bisect import bisect_right
from functools import lru_cache
import hashlib
import json
import math
import random

G = 61
R = 3
MASK64 = (1 << 64) - 1


def signed_bits(low, high):
    bits = 1
    while low < -(1 << (bits - 1)) or high >= 1 << (bits - 1):
        bits += 1
    return bits


def wrap(value, bits):
    raw = value & ((1 << bits) - 1)
    return raw - (1 << bits) if raw & (1 << (bits - 1)) else raw


def columns(g):
    assert 1 <= g <= G
    return tuple((1, i, i * i) for i in range(1, g + 1)) + ((-1, 0, 0), (0, -1, 0), (0, 0, -1))


def syndrome(values, g):
    return tuple(sum((i + 1) ** a * value for i, value in enumerate(values[:g])) - values[g + a] for a in range(R))


def decode(values, g, widths=None):
    """Protected exact direction decoder. Neither gold nor fault identity enters."""
    values = list(values)
    s = syndrome(values, g)
    if not any(s):
        return "PASS", values, s
    matches = []
    for j, h in enumerate(columns(g)):
        pivot = next(k for k, value in enumerate(h) if value)
        amplitude, rem = divmod(s[pivot], h[pivot])
        if not rem and amplitude and all(s[a] == h[a] * amplitude for a in range(R)):
            matches.append((j, amplitude))
    if len(matches) != 1:
        return "DUE", values, s
    j, amplitude = matches[0]
    repaired = values[:]
    repaired[j] -= amplitude
    if widths is not None and not -(1 << (widths[j] - 1)) <= repaired[j] < (1 << (widths[j] - 1)):
        return "DUE", values, s
    assert not any(syndrome(repaired, g))
    return "CORRECTED", repaired, s


def independent_decode(values, g, widths=None):
    """Independent P-code locator cases, without generic column scans."""
    v = list(values)
    s0 = sum(v[:g]) - v[g]
    s1 = sum(i * x for i, x in enumerate(v[:g], 1)) - v[g + 1]
    s2 = sum(i * i * x for i, x in enumerate(v[:g], 1)) - v[g + 2]
    s = (s0, s1, s2)
    if s == (0, 0, 0):
        return "PASS", v, s
    j = None
    amount = None
    if s0 == s1 == 0:
        j, amount = g + 2, -s2
    elif s0 == s2 == 0:
        j, amount = g + 1, -s1
    elif s1 == s2 == 0:
        j, amount = g, -s0
    elif s0 and s1 % s0 == 0:
        locator = s1 // s0
        if 1 <= locator <= g and s2 == locator * locator * s0:
            j, amount = locator - 1, s0
    if j is None:
        return "DUE", v, s
    v[j] -= amount
    if widths and not -(2 ** (widths[j] - 1)) <= v[j] <= 2 ** (widths[j] - 1) - 1:
        return "DUE", list(values), s
    checks = [sum((i + 1) ** a * x for i, x in enumerate(v[:g])) for a in range(3)]
    if checks != v[g:]:
        return "DUE", list(values), s
    return "CORRECTED", v, s


def source_bounds(g=G):
    rows = []
    for a in range(R):
        weight = sum(i ** a for i in range(1, g + 1))
        low, high = -128 * weight, 127 * weight
        rows.append((low, high, signed_bits(low, high)))
    return rows


def width_contract(k, requested=None):
    source = [8] + [v[2] for v in source_bounds()]
    coefficients = [(-128, 127)] + [(lo, hi) for lo, hi, _ in source_bounds()]
    product_ranges = [(min(lo * -128, lo * 127, hi * -128, hi * 127),
                       max(lo * -128, lo * 127, hi * -128, hi * 127)) for lo, hi in coefficients]
    accum_ranges = [(min(0, k * low), max(0, k * high)) for low, high in product_ranges]
    bits = [signed_bits(lo, hi) for lo, hi in accum_ranges]
    if requested is not None:
        supplied = [int(requested)] * 4 if isinstance(requested, int) else list(map(int, requested))
        if len(supplied) != 4 or any(a < b for a, b in zip(supplied, bits)):
            raise ValueError("accumulator_bits cannot represent every healthy prefix; required " + str(bits))
        bits = supplied
    return dict(source_bits=source, product_bits=[v + 8 for v in source],
                accumulator_bits=bits, healthy_product_ranges=product_ranges,
                healthy_prefix_ranges=accum_ranges, R_minimum_signed_bits=source[1:],
                overflow_policy="forbid healthy overflow; explicitly wrap faulted fixed-width state and count it",
                check_implementation="IDEAL_WIDE_CHECK; whole scalar owner; no native INT8 limb schedule")


def _random_values(seed):
    state = seed & MASK64
    while True:
        state = (state + 0x9e3779b97f4a7c15) & MASK64
        value = state
        value = ((value ^ (value >> 30)) * 0xbf58476d1ce4e5b9) & MASK64
        value = ((value ^ (value >> 27)) * 0x94d049bb133111eb) & MASK64
        yield value ^ (value >> 31)


@lru_cache(maxsize=96)
def fixture(m, k, name, seed):
    if m < 1 or k < 1:
        raise ValueError("positive M and K required")
    if name not in ("dense", "sparse90", "alternating", "high_magnitude", "one_hot", "zero", "basis"):
        raise ValueError("unknown fixture " + name)
    stream = _random_values(seed ^ (m << 32) ^ k)
    w = []
    for i in range(m):
        row = []
        for j in range(k):
            value = (next(stream) & 255) - 128
            if name == "zero":
                value = 0
            elif name == "basis":
                value = int(i == j == 0)
            elif name in ("alternating", "high_magnitude"):
                value = -128 if (i + j) % 2 == 0 else 127
            row.append(value)
        w.append(tuple(row))
    x = []
    for j in range(k):
        value = next(stream)
        signed = (value & 255) - 128
        if name == "sparse90" and value % 10 < 9:
            signed = 0
        elif name in ("alternating", "high_magnitude"):
            signed = -128 if j % 2 == 0 else 127
        elif name == "one_hot":
            signed = 127 if j == seed % k else 0
        elif name == "basis":
            signed = int(j == 0)
        elif name == "zero":
            signed = 1
        x.append(signed)
    return tuple(w), tuple(x)


def owner_for(mapping, group, coordinate, g):
    role = coordinate if coordinate < g else G + coordinate - g
    if mapping in ("identity", "normal"):
        return role
    if mapping in ("permuted", "rotating"):
        return (17 * role + 7 * group) % 64
    if mapping in ("time_reused", "reused32"):
        return role % 32
    if mapping in ("shared_checker", "shared_owner"):
        return role if coordinate < g else 63
    if mapping == "shared_data_checker":
        return role if coordinate < g else 0
    raise ValueError("unknown mapping " + mapping)


@lru_cache(maxsize=96)
def prepare(m=61, k=64, name="dense", seed=20261027, mapping="identity", requested=None):
    w, x = fixture(m, k, name, seed)
    contract = width_contract(k, requested)
    groups = []
    dots = []
    accum_ends = []
    storage_ends = []
    na = ns = 0
    for group, start in enumerate(range(0, m, G)):
        g = min(G, m - start)
        sources = [tuple(row) for row in w[start:start + g]]
        for a in range(R):
            sources.append(tuple(sum((i + 1) ** a * sources[i][j] for i in range(g)) for j in range(k)))
        gold = [sum(value * xj for value, xj in zip(row, x)) for row in sources]
        assert not any(syndrome(gold, g))
        indices = []
        for coordinate, source in enumerate(sources):
            which = 0 if coordinate < g else coordinate - g + 1
            sw = contract["source_bits"][which]
            aw = contract["accumulator_bits"][which]
            for value in source:
                assert -(1 << (sw - 1)) <= value < (1 << (sw - 1))
            indices.append(len(dots))
            dots.append(dict(group=group,coordinate=coordinate,g=g,owner=owner_for(mapping,group,coordinate,g),
                role="data" if which == 0 else "check" + str(which-1),source=source,source_bits=sw,
                product_bits=contract["product_bits"][which],accumulator_bits=aw,
                accum_start=na,storage_start=ns))
            na += k * aw
            ns += k * sw
            accum_ends.append(na)
            storage_ends.append(ns)
        groups.append(dict(group=group,start=start,g=g,gold=gold,dot_indices=indices))
    canonical = json.dumps(dict(W=w,x=x,mapping=mapping,contract=contract),sort_keys=True,separators=(",",":"))
    return dict(M=m,K=k,fixture=name,seed=seed,mapping=mapping,W=w,x=x,groups=groups,dots=dots,
                accum_ends=accum_ends,storage_ends=storage_ends,N_accumulator=na,N_storage=ns,
                N_ref_accumulator=m*k*contract["accumulator_bits"][0],N_ref_storage=m*k*8,
                contract=contract,fixture_mapping_sha256=hashlib.sha256(canonical.encode()).hexdigest())


def sample_sites(n, family, f, p, rng):
    if family == "fixed_f":
        if f is None or int(f) != f or not 0 <= int(f) <= n:
            raise ValueError("fixed f must be an integer in [0,N]")
        return sorted(rng.sample(range(n),int(f)))
    if family != "direct_mc":
        raise ValueError("unknown stochastic family " + family)
    if p is None or not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError("p must be finite and in [0,1]")
    if p == 0:
        return []
    if p == 1:
        return list(range(n))
    # Geometric skip is exactly the independent Bernoulli set, without O(N)
    # random draws at the low p grid. Distinct locations arise by construction.
    result = []
    index = -1
    log_survival = math.log1p(-p)
    while True:
        gap = int(math.log1p(-rng.random()) / log_survival)
        index += gap + 1
        if index >= n:
            return result
        result.append(index)


def locate(prepared, panel, sites):
    accumulator = panel == "accumulator_iid"
    ends = prepared["accum_ends" if accumulator else "storage_ends"]
    changes = {}
    for site in sites:
        if not 0 <= site < ends[-1]:
            raise ValueError("fault location outside measured exposure N")
        dot = bisect_right(ends,site)
        d = prepared["dots"][dot]
        width = d["accumulator_bits" if accumulator else "source_bits"]
        start = d["accum_start" if accumulator else "storage_start"]
        k,bit = divmod(site-start,width)
        changes.setdefault(dot,{})[k] = changes.setdefault(dot,{}).get(k,0) ^ (1 << bit)
    return changes


def _force(raw, width, bit, direction):
    if bit >= width:
        return raw
    return (raw | (1 << bit)) if direction else (raw & ~(1 << bit))


def execute(prepared, panel, sites=(), lane=-1, mode=None, bit=0, independent=False):
    if independent:
        from .oracle import execute as reference_execute
        return reference_execute(prepared,panel,sites,lane,mode,bit)
    if panel not in ("accumulator_iid", "storage_iid", "persistent_lane"):
        raise ValueError("unknown panel " + panel)
    if panel == "persistent_lane" and not 0 <= lane < 64:
        raise ValueError("one permanent lane ID in [0,63] required")
    changes = {} if panel == "persistent_lane" else locate(prepared,panel,sites)
    received = [[] for _ in prepared["groups"]]
    source_changes = 0
    injected_groups = {prepared["dots"][j]["group"] for j in changes}
    if panel == "persistent_lane":
        injected_groups = {d["group"] for d in prepared["dots"] if d["owner"] == lane}
    manifested_updates = 0
    overflow_updates = 0
    touched_dots = 0
    resets = 0
    k = prepared["K"]
    # The alternate interpreter uses modular arithmetic and division rather than
    # the production bitmask/sign conversion; the inputs/fault sites are shared.
    def finite(value,width):
        if independent:
            return (value + 2**(width-1)) % (2**width) - 2**(width-1)
        return wrap(value,width)
    for ordinal,dot in enumerate(prepared["dots"]):
        active = panel == "persistent_lane" and dot["owner"] == lane
        mutations = changes.get(ordinal,{})
        width = dot["accumulator_bits"]
        state = 0
        resets += 1
        if active and mode in ("accumulator_selected_bit_stuck0","accumulator_selected_bit_stuck1","accumulator_stuck0","accumulator_stuck1"):
            state = finite(_force(0,width,bit,mode.endswith("1")),width)
        touched_dots += int(active or bool(mutations))
        captured_source = list(dot["source"])
        if panel == "storage_iid":
            # A single frozen dirty storage image is prepared before reads; the
            # same captured word persists until rewrite, never XOR-on-read.
            for term,mask in mutations.items():
                captured_source[term] = finite((captured_source[term] % (1 << dot["source_bits"])) ^ mask,dot["source_bits"])
                source_changes += 1
        for term,(coefficient,x) in enumerate(zip(captured_source,prepared["x"])):
            product = coefficient*x
            if active and mode in ("product_stuck0","product0"):
                product = 0
            elif active and mode in ("product_sign_inversion","product_sign"):
                product = -product
            product = finite(product,dot["product_bits"])
            unbounded = state + product
            overflow_updates += int(not -(1 << (width-1)) <= unbounded < (1 << (width-1)))
            before_fault = finite(unbounded,width)
            state = before_fault
            if panel == "accumulator_iid" and term in mutations:
                state = finite((state % (1 << width)) ^ mutations[term],width)
            if active and mode in ("accumulator_selected_bit_stuck0","accumulator_selected_bit_stuck1","accumulator_stuck0","accumulator_stuck1"):
                state = finite(_force(state % (1 << width),width,bit,mode.endswith("1")),width)
            manifested_updates += int(state != before_fault)
        received[dot["group"]].append(state)
    records = []
    for group,values in zip(prepared["groups"],received):
        widths = [prepared["dots"][j]["accumulator_bits"] for j in group["dot_indices"]]
        decoder = independent_decode if independent else decode
        status,published,s = decoder(values,group["g"],widths)
        g = group["g"]
        qdata = sum(a != b for a,b in zip(values[:g],group["gold"][:g]))
        qcheck = sum(a != b for a,b in zip(values[g:],group["gold"][g:]))
        records.append(dict(group=group["group"],g=g,received=values,published=published if status != "DUE" else [],
            syndrome=list(s),status=status,Q_data=qdata,Q_check=qcheck,
            exact_data=status != "DUE" and published[:g] == group["gold"][:g],
            exact_codeword=status != "DUE" and published == group["gold"],
            corrected_data_accepted=bool(qdata) and status != "DUE" and published[:g] == group["gold"][:g],
            checksum_only_wrong=qdata == 0 and qcheck > 0))
    due = any(r["status"] == "DUE" for r in records)
    exact = not due and all(r["exact_data"] for r in records)
    wrong = not due and not exact
    return dict(groups=records,exact_accepted=int(exact),due=int(due),wrong_accepted=int(wrong),
        miscorrected_accepted=int(wrong and any(r["status"] == "CORRECTED" for r in records)),
        alarm=int(any(any(r["syndrome"]) for r in records)),prewrong_data=sum(r["Q_data"] > 0 for r in records),
        corrected_data_accepted=sum(r["corrected_data_accepted"] for r in records),
        prewrong_codeword=sum(r["Q_data"] + r["Q_check"] > 0 for r in records),
        restored_codeword_accepted=sum(r["exact_codeword"] and r["Q_data"] + r["Q_check"] > 0 for r in records),
        checksum_only_wrong=sum(r["checksum_only_wrong"] for r in records),
        checksum_only_restored=sum(r["checksum_only_wrong"] and r["exact_codeword"] for r in records),
        injected_any=int(bool(sites) or panel == "persistent_lane"),
        masked_codeword=int((bool(sites) or panel == "persistent_lane") and all(r["Q_data"] + r["Q_check"] == 0 for r in records)),
        injected_checkpoints=len(injected_groups),
        masked_checkpoints=sum(r["group"] in injected_groups and r["Q_data"] + r["Q_check"] == 0 for r in records),
        source_changed_words=source_changes,manifested_updates=manifested_updates,
        overflow_updates=overflow_updates,touched_dots=touched_dots,resets=resets,updates=len(prepared["dots"])*k)
