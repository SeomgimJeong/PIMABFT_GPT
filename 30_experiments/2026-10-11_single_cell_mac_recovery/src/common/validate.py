#!/usr/bin/env python3
"""Independent exact Python reference and validation of compact engine receipts.

The references are derived from the queue's equations and operation ownership.
They neither import the C++ implementation nor use its classifier to make choices.
Python integers and fractions avoid the C++ arithmetic/overflow implementation.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
import itertools
import json
from fractions import Fraction
from pathlib import Path
import re
import sys


class ValidationError(RuntimeError):
    pass


def require(ok, message):
    if not ok:
        raise ValidationError(message)


def signed(raw, bits):
    raw &= (1 << bits) - 1
    return raw - (1 << bits) if raw >= (1 << (bits - 1)) else raw


def force_bit(value, bits, bit, direction):
    require(0 <= bit < bits and direction in (0, 1), "invalid bit exposure")
    raw = value & ((1 << bits) - 1)
    mask = 1 << bit
    return signed((raw | mask) if direction else (raw & ~mask), bits)


def rows(values, count, K):
    if len(values) == count and isinstance(values[0], list):
        require(all(len(v) == K for v in values), "wrong row shape")
        return [list(v) for v in values]
    require(len(values) == count * K, "wrong flattened shape")
    return [list(values[i * K:(i + 1) * K]) for i in range(count)]


def encode(W, group_size=4):
    return [
        [sum((1 if t == 0 else j + 1) * W[g + j][k]
             for j in range(group_size)) for k in range(len(W[0]))]
        for g in range(0, len(W), group_size) for t in range(2)
    ]


def H(group_size):
    return [[1] * group_size + [-1, 0],
            list(range(1, group_size + 1)) + [0, -1]]


def syndrome(word, group_size):
    return [sum(a * b for a, b in zip(h, word)) for h in H(group_size)]


def rank(matrix):
    if not matrix or not matrix[0]:
        return 0
    a = [[Fraction(x) for x in row] for row in matrix]
    pivot = 0
    for col in range(len(a[0])):
        hit = next((i for i in range(pivot, len(a)) if a[i][col]), None)
        if hit is None:
            continue
        a[pivot], a[hit] = a[hit], a[pivot]
        scale = a[pivot][col]
        a[pivot] = [x / scale for x in a[pivot]]
        for i in range(len(a)):
            if i != pivot and a[i][col]:
                scale = a[i][col]
                a[i] = [x - scale * y for x, y in zip(a[i], a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot


def singleton(s, group_size):
    if not any(s):
        return None
    answers = []
    h = H(group_size)
    for coordinate in range(group_size + 2):
        col = [h[t][coordinate] for t in range(2)]
        first = next(t for t in range(2) if col[t])
        delta = Fraction(s[first], col[first])
        if delta.denominator == 1 and delta and all(col[t] * delta == s[t] for t in range(2)):
            answers.append((coordinate, int(delta)))
    return answers[0] if len(answers) == 1 else None


def recover_word(observed, group_size, method="subtractive", K=None):
    s = syndrome(observed, group_size)
    if not any(s):
        return "PASS", list(observed), None
    found = singleton(s, group_size)
    if found is None:
        return "DUE", None, None
    index, delta = found
    result = list(observed)
    if method in ("direct", "direct_survivor"):
        if index < group_size:
            result[index] = result[group_size] - sum(result[j] for j in range(group_size) if j != index)
        else:
            t = index - group_size
            result[index] = sum((1 if t == 0 else j + 1) * result[j] for j in range(group_size))
    else:
        result[index] -= delta
    if any(syndrome(result, group_size)):
        return "DUE", None, found
    if K is not None:
        limits = [K * 16384] * group_size + [group_size * K * 16384,
                  group_size * (group_size + 1) // 2 * K * 16384]
        if any(abs(v) > bound for v, bound in zip(result, limits)):
            return "DUE", None, found
    return "CORRECTED", result, found


def audit_column(column):
    """Return raw one-bit reversal without an intended image or output oracle."""
    found = singleton(syndrome(column, 4), 4)
    if found is None:
        return None
    row, delta = found
    bits = 8 if row < 4 else 16
    repaired = column[row] - delta
    if not -(1 << (bits - 1)) <= repaired < (1 << (bits - 1)):
        return None
    oldraw = column[row] & ((1 << bits) - 1)
    newraw = repaired & ((1 << bits) - 1)
    changed = oldraw ^ newraw
    if not changed or changed & (changed - 1):
        return None
    bit = changed.bit_length() - 1
    if abs(delta) != 1 << bit:
        return None
    candidate = list(column)
    candidate[row] = repaired
    if any(syndrome(candidate, 4)):
        return None
    return {"row": row, "bit": bit, "delta": delta, "before": column[row], "after": repaired}


def canonical_candidate(name):
    n = name.upper().replace("-", "_").replace(" ", "_")
    n = n.replace("CONTAINED_", "").replace("_CONTAINED", "")
    if "D2" in n:
        return "D2"
    if "SHARED" in n and "RECOMB" in n:
        return "SHARED_RECOMBINER"
    if "LEAK" in n:
        return "P8_LEAK"
    if "F4" in n:
        if "PRIMARY" in n:
            return "F4_PRIMARY_REUSE"
        if "CROSS" in n or "PARTIAL" in n:
            return "F4_CROSS_REUSE"
        return "F4"
    for base in ("R4", "L2", "B4"):
        if base in n:
            return base + ("_P8" if "P8" in n else "_N16")
    raise ValidationError(f"unknown candidate {name}")


def instruction_graph(candidate, W, x):
    """Construct dispatched dots from the proposal, independent of output trace."""
    c = canonical_candidate(candidate)
    K = len(x)
    gs = 2 if c.startswith("L2") else 4
    R = encode(W, gs)
    dots = []
    def add(owner, group, coordinate, values, stage, plane="", source_row=None):
        dots.append({"id": len(dots), "owner": owner, "group": group,
                     "coordinate": coordinate, "values": list(values),
                     "stage": stage, "plane": plane, "source_row": source_row})
    if c == "D2":
        for stage in ("A", "B"):
            for i in range(8):
                add(4 * (i // 4) + (i % 4 + (stage == "B")) % 4,
                    i // 4, i % 4, W[i], stage, source_row=i)
        return gs, dots
    for i in range(8):
        g = i // gs
        owner = 4 * (i // 4) + (i % 2 if gs == 2 else i % 4)
        add(owner, g, i % gs, W[i], "data", source_row=i)
    if c == "F4_PRIMARY_REUSE":
        return gs, dots
    for g in range(8 // gs):
        for t in range(2):
            if gs == 2:
                owner = 4 * (g // 2) + 2 + t
            elif c.startswith("B4"):
                owner = 4 * g + t
            else:
                owner = 4 * (1 - g) + t
            if c.startswith("F4"):
                if c == "F4_CROSS_REUSE" and t == 1:
                    continue
                for j in range(4):
                    actual_owner = owner
                    if c == "F4_CROSS_REUSE" and t == 1:
                        actual_owner = 4 * (1 - g)
                    if c == "F4_PRIMARY_REUSE":
                        actual_owner = 4 * g + j
                    add(actual_owner, g, gs + t, W[g * gs + j], "copy", str(t), g * gs + j)
            elif c.endswith("P8") or c == "P8_LEAK":
                high = [(v + 128) // 256 for v in R[2 * g + t]]
                low = [v - 256 * h for v, h in zip(R[2 * g + t], high)]
                require(all(-128 <= v <= 127 for v in high + low), "clean coefficient cannot use signed8 planes")
                low_owner = 4 * (1 - g) if c == "P8_LEAK" else owner
                add(low_owner, g, gs + t, low, "check", "low")
                add(owner, g, gs + t, high, "check", "high")
            else:
                add(owner, g, gs + t, R[2 * g + t], "check")
    return gs, dots


def owner_supports(candidate):
    c = canonical_candidate(candidate)
    W = [[0] for _ in range(8)]
    gs, dots = instruction_graph(c, W, [1])
    supports = [[set() for _ in range(8)] for _ in range(8 // gs)]
    if c == "D2":
        return gs, []
    for dot in dots:
        supports[dot["group"]][dot["owner"]].add(dot["coordinate"])
    if c == "SHARED_RECOMBINER":
        supports[0][0].update((0, 4, 5))
    if c == "F4_CROSS_REUSE":
        for group in supports:
            for support in group:
                if 4 in support:
                    support.add(5)
    if c == "F4_PRIMARY_REUSE":
        for g in range(2):
            for i in range(4):
                supports[g][4 * g + i].update((i, 4, 5))
    return gs, supports


def support_certificate(candidate):
    gs, supports = owner_supports(candidate)
    if not supports:
        return {"kind": "retained_D2_owners", "valid": True, "supports": [], "failures": []}
    failures = []
    h = H(gs)
    for g, group in enumerate(supports):
        for a in range(8):
            for b in range(a, 8):
                union = sorted(group[a] | group[b])
                actual_rank = rank([[row[i] for i in union] for row in h])
                if actual_rank != len(union):
                    failures.append({"group": g, "owners": [a, b], "union": union, "rank": actual_rank})
    return {"kind": "H_pair_union", "valid": not failures,
            "supports": [[sorted(v) for v in group] for group in supports], "failures": failures}


def mode_name(mode):
    name = mode.lower().replace("-", "_")
    if name in ("none", "clean", "no_fault", ""):
        return "none", None, None
    if "zero" in name or name in ("mul0", "multiplier_stuck0", "mul_stuck0"):
        return "zero", None, None
    if "sign" in name or name in ("mul_neg", "mul_invert"):
        return "sign", None, None
    if "acc" in name or "stuck" in name:
        b = re.search(r'(?:bit|_b|b|bit_)(\d+)', name)
        if b is None:
            nums = re.findall(r'\d+', name)
            require(len(nums) >= 2, f"unknown accumulator mode {mode}")
            bit = int(nums[-1])
        else:
            bit = int(b.group(1))
        d = re.search(r'(?:stuck|sa)_?([01])', name)
        if d is None:
            d = re.search(r'acc_?([01])', name)
        require(d is not None, f"unknown stuck direction {mode}")
        return "acc", bit, int(d.group(1))
    raise ValidationError(f"unknown mode {mode}")


def dot_reference(values, x, owner, dot_id, fault):
    mode, bit, direction = mode_name(str(fault.get("mode", "none")))
    faulty = owner == fault.get("owner", -1)
    transient = bool(fault.get("transient", False)) or str(fault.get("persistence", "")) == "transient" or fault.get("dot", -1) >= 0
    acc = force_bit(0, 32, bit, direction) if faulty and mode == "acc" else 0
    changes = 0
    for k, (w, activation) in enumerate(zip(values, x)):
        product = w * activation
        active = faulty and (not transient or (dot_id == fault.get("dot", fault.get("dot_id")) and k == fault.get("k")))
        if active and mode == "zero":
            product = 0
        elif active and mode == "sign":
            product = -product
        new = signed(acc + product, 32)
        if active and mode == "acc":
            new = force_bit(new, 32, bit, direction)
        changes += int(new != signed(acc + w * activation, 32))
        acc = new
    return acc, changes


def d2_select(A, B, W, x, fault=None, same_owner=False):
    selected = list(A)
    selections = []
    recoveries = []
    for pu in range(2):
        mismatch = [i for i in range(4) if A[pu * 4 + i] != B[pu * 4 + i]]
        suspects = [{i, (i + 1) % 4} for i in mismatch]
        detail = {"pu": pu, "disagreements": mismatch, "suspect_sets": [sorted(s) for s in suspects]}
        if len(mismatch) == 2:
            intersection = set.intersection(*suspects)
            if len(intersection) != 1:
                return "DUE", None, selections + [detail], recoveries
            bad = next(iter(intersection))
            detail["excluded_owner"] = 4 * pu + bad
            for i in mismatch:
                selected[4 * pu + i] = A[4 * pu + i] if i != bad else B[4 * pu + i]
        elif len(mismatch) == 1:
            i = mismatch[0]
            chosen = i if same_owner else min(set(range(4)) - suspects[0])
            owner = 4 * pu + chosen
            val, _ = dot_reference(W[4 * pu + i], x, owner, 10000 + 4 * pu + i, fault or {})
            detail["recovery_owner"] = owner
            detail["recovery_row"] = 4 * pu + i
            detail["recovery_value"] = val
            recoveries.append(detail.copy())
            if abs(val) > len(x) * 16384 or val not in (A[4 * pu + i], B[4 * pu + i]):
                return "DUE", None, selections + [detail], recoveries
            selected[4 * pu + i] = val
        elif len(mismatch) > 2:
            return "DUE", None, selections + [detail], recoveries
        selections.append(detail)
    return ("PASS" if A == B else "CORRECTED"), selected, selections, recoveries


def mac_reference(candidate, W, x, fault, same_owner=False):
    c = canonical_candidate(candidate)
    gs, graph = instruction_graph(c, W, x)
    vals = [dot_reference(d["values"], x, d["owner"], d["id"], fault)[0] for d in graph]
    golden_data = [sum(w * v for w, v in zip(row, x)) for row in W]
    if c == "D2":
        status, selected, details, rec = d2_select(vals[:8], vals[8:], W, x, fault, same_owner)
        return {"observed_A": vals[:8], "observed_B": vals[8:], "status": status,
                "published_rows": selected, "golden_rows": golden_data, "selections": details,
                "products": (16 + len(rec)) * len(x), "resets": 16 + len(rec)}
    observed = [[0] * (gs + 2) for _ in range(8 // gs)]
    for dot, value in zip(graph, vals):
        g, coord = dot["group"], dot["coordinate"]
        factor = 256 if dot["plane"] == "high" else 1
        if c.startswith("F4") and coord >= gs:
            t = coord - gs
            j = dot["source_row"] % gs
            factor = 1 if t == 0 else j + 1
        observed[g][coord] += factor * value
        if c == "F4_CROSS_REUSE" and coord == gs:
            observed[g][gs + 1] += (dot["source_row"] % gs + 1) * value
    if c == "F4_PRIMARY_REUSE":
        for word in observed:
            word[gs] = sum(word[:gs])
            word[gs + 1] = sum((j + 1) * v for j, v in enumerate(word[:gs]))
    if c == "SHARED_RECOMBINER":
        mode, bit, direction = mode_name(str(fault.get("mode", "none")))
        for t in range(2):
            acc = force_bit(0, 32, bit, direction) if fault.get("owner") == 0 and mode == "acc" else 0
            acc = signed(acc + observed[0][gs + t], 32)
            if fault.get("owner") == 0 and mode == "acc":
                acc = force_bit(acc, 32, bit, direction)
            observed[0][gs + t] = acc
    golden = [golden_data[i:i + gs] + [sum(golden_data[i:i + gs]),
                sum((j + 1) * v for j, v in enumerate(golden_data[i:i + gs]))]
              for i in range(0, 8, gs)]
    return {"observed_groups": observed, "golden_groups": golden,
            "syndrome": [syndrome(w, gs) for w in observed],
            "products": len(graph) * len(x), "resets": len(graph), "graph": graph}


def splitmix_fixture(seed, family, K=32):
    mask = (1 << 64) - 1
    state = seed ^ {"U": 1, "O": 2, "H": 3}[family]
    def draw():
        nonlocal state
        state = (state + 0x9E3779B97F4A7C15) & mask
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        return (z ^ (z >> 31)) & mask
    if family == "H":
        return [[127] * K for _ in range(8)], [127] * K
    W = [[(draw() & 255) - 128 for _ in range(K)] for _ in range(8)]
    if family == "U":
        x = [(draw() & 255) - 128 for _ in range(K)]
    else:
        x = [0] * K
        value = 0
        while value == 0:
            value = (draw() & 255) - 128
        x[seed % K] = value
    return W, x


def self_checks():
    checks = 0
    for gs in (2, 4):
        h = H(gs)
        for a, b in itertools.combinations(range(gs + 2), 2):
            require(h[0][a] * h[1][b] - h[1][a] * h[0][b] != 0, "H pair collision")
            checks += 1
    for bits in (8, 16):
        for value in (-(1 << (bits - 1)), -1, 0, (1 << (bits - 1)) - 1):
            for bit in range(bits):
                for direction in (0, 1):
                    after = force_bit(value, bits, bit, direction)
                    require(force_bit(after, bits, bit, direction) == after, "exposure toggled on repeat")
                    require(force_bit(after, bits, bit, 1 - direction) == force_bit(value, bits, bit, 1 - direction), "bit rewrite fails")
                    checks += 1
    for candidate in ("R4_N16", "R4_P8", "L2_N16", "L2_P8", "F4"):
        require(support_certificate(candidate)["valid"], f"expected certified {candidate}")
        checks += 1
    for candidate in ("B4_N16", "P8_LEAK", "SHARED_RECOMBINER", "F4_PRIMARY_REUSE", "F4_CROSS_REUSE"):
        require(not support_certificate(candidate)["valid"], f"unsafe certificate {candidate}")
        checks += 1
    W = [[3], [-1], [0], [0], [2], [5], [-2], [1]]
    for candidate in ("R4_N16", "R4_P8", "L2_N16", "L2_P8", "F4", "D2"):
        for owner in range(8):
            for mode in ("mul_zero", "mul_sign", "acc_stuck0_b0", "acc_stuck1_b0", "acc_stuck0_b8", "acc_stuck1_b8", "acc_stuck0_b30", "acc_stuck1_b30"):
                ref = mac_reference(candidate, W, [1], {"owner": owner, "mode": mode})
                if candidate == "D2":
                    require(ref["published_rows"] == ref["golden_rows"], "D2 original word fail")
                else:
                    for observed, golden in zip(ref["observed_groups"], ref["golden_groups"]):
                        for method in ("subtractive", "direct"):
                            _, published, _ = recover_word(observed, len(golden) - 2, method, 1)
                            require(published == golden, "singleton recovery fails")
                checks += 1
    return checks


def read_json(path):
    return json.loads(path.read_text())


def validate_mac_case(case):
    K = int(case["K"])
    W = rows(case["W"], 8, K)
    x = case["x"]
    require(len(x) == K, "MAC activation shape")
    require(all(-128 <= v <= 127 for row in W for v in row) and all(-128 <= v <= 127 for v in x), "MAC input outside signed8")
    candidate = case["candidate"]
    c = canonical_candidate(candidate)
    fault = dict(case.get("fault", {}))
    ref = mac_reference(candidate, W, x, fault, same_owner=case.get("fixture") == "same_owner_recovery")
    checks = 1
    if c == "D2":
        require(case["A"] == ref["observed_A"] and case["B"] == ref["observed_B"], "D2 retained actual owner arithmetic")
        expected_groups = [ref["published_rows"][i:i + 4] for i in (0, 4)] if ref["published_rows"] else []
        require(case["published_groups"] == expected_groups, "D2 publication differs from actual-owner reference")
        require(case["status"] == ref["status"], "D2 outcome status")
        require(case["cost"]["products"] == ref["products"] and case["cost"]["resets"] == ref["resets"], "D2 selective work not charged")
        for supplied, expected in zip(case["selection"], ref["selections"]):
            require(supplied["disagreements"] == expected["disagreements"], "D2 disagreement rows")
            require([{x - 4 * expected["pu"] for x in v} for v in supplied["suspect_sets"]] == [set(v) for v in expected["suspect_sets"]], "D2 suspect owner sets")
            if "excluded_owner" in expected:
                require(supplied["excluded_owner"] == expected["excluded_owner"], "D2 unique owner intersection")
            if "recovery_owner" in expected:
                require((supplied["selected_owner"], supplied["row"], supplied["recovery_value"]) ==
                        (expected["recovery_owner"], expected["recovery_row"], expected["recovery_value"]), "D2 outside-owner recovery dispatch/result")
        require(case["storage_writes"] == 0, "D2 storage write")
        require(case["cost"]["verifier_ops"] == 8 and case["cost"]["int64_combines"] == 0 and case["cost"]["reconstruction_ops"] == 0, "D2 raw equality/check cost")
        return checks + 8
    for field in ("observed_groups", "golden_groups", "syndrome"):
        if field in case:
            require(case[field] == ref[field], f"{candidate} {field} differs from exact operation replay")
            checks += 1
    gs = 2 if c.startswith("L2") else 4
    method = case.get("method", "subtractive")
    published = []
    statuses = []
    for observed in ref["observed_groups"]:
        status, word, _ = recover_word(observed, gs, method, K)
        if status == "DUE":
            # One same graph retry is clean for a completed transient and
            # identical for a persistent fault. It does not heal stuck bits.
            retry_fault = {} if fault.get("transient") or fault.get("persistence") == "transient" or fault.get("dot", -1) >= 0 else fault
            retry = mac_reference(candidate, W, x, retry_fault)
            index = len(published)
            status, word, _ = recover_word(retry["observed_groups"][index], gs, method, K)
        published.append(word)
        statuses.append(status)
    if "published_groups" in case:
        require(case["published_groups"] == published, "published whole codeword differs from reference")
        checks += 1
    certificate = support_certificate(candidate)
    require(case.get("certified") == certificate["valid"], "case certificate contradicts complete support ranks")
    if "cost" in case and not case.get("retries", 0):
        graph = ref["graph"]
        extras = 2 if c == "SHARED_RECOMBINER" else 0
        cost = case["cost"]
        require(cost["products"] == len(graph) * K, "row/plane/copy products not fully charged")
        require(cost["resets"] == len(graph) + extras and cost["returns"] == len(graph) + extras, "reset/result costs omit execution")
        require(cost["updates"] == len(graph) * K + extras, "update count")
        require(cost["row_dispatches"] == len(graph), "physical row dispatch count")
        operand_bytes = sum(K * (2 if d["stage"] == "check" and not d["plane"] else 1) for d in graph)
        require(cost["consumed_operand_bytes"] == operand_bytes and cost["consumed_x_bytes"] == len(graph) * K, "actual operand width/activation traffic")
        remote_bytes = sum(K * (2 if d["stage"] == "check" and not d["plane"] else 1)
                           for d in graph if d["owner"] // 4 != (d["group"] // 2 if gs == 2 else d["group"]))
        if "remote_operand_stream_bytes" in cost:
            require(cost["remote_operand_stream_bytes"] == remote_bytes, "remote routing byte ledger")
            checks += 1
        combine_ops = extras
        for dot in graph:
            if dot["coordinate"] < gs:
                continue
            if dot["plane"] == "high":
                combine_ops += 2
            elif c.startswith("F4"):
                factor = 1 if dot["coordinate"] == gs else dot["source_row"] % gs + 1
                combine_ops += 1 if factor == 1 else 2
                if c == "F4_CROSS_REUSE":
                    combine_ops += 2
        if c == "F4_PRIMARY_REUSE":
            combine_ops += 3 * gs * (8 // gs)
        verifier_ops = 0
        reconstruction_ops = 0
        for word in ref["observed_groups"]:
            sy = syndrome(word, gs)
            found = singleton(sy, gs)
            verifier_ops += 3 * gs + 2
            if any(sy) and found is not None:
                verifier_ops += 3 * gs + 2
                reconstruction_ops += 1 if method == "subtractive" else gs - 1 if found[0] < gs else 2 * gs
        for field, expected in (("int64_combines", combine_ops), ("verifier_ops", verifier_ops), ("reconstruction_ops", reconstruction_ops)):
            if field in cost:
                require(cost[field] == expected, f"actual controller arithmetic counter {field}")
                checks += 1
        checks += 6
    expected_status = "DUE" if any(word is None for word in published) else "CORRECTED" if "CORRECTED" in statuses else "PASS"
    require(case["status"] == expected_status, "publication status differs from online decoder")
    data_correct = expected_status != "DUE" and all(word[:gs] == golden[:gs] for word, golden in zip(published, ref["golden_groups"]))
    whole_correct = expected_status != "DUE" and published == ref["golden_groups"]
    require(case["data_correct"] == data_correct and case["augmented_correct"] == whole_correct, "MAC original data/whole-word classification")
    checks += 3
    if certificate["valid"]:
        require(all(word == golden for word, golden in zip(published, ref["golden_groups"])), "certified wrong publication")
        checks += 1
    if "storage_writes" in case:
        require(case["storage_writes"] == 0, "MAC-only storage write")
        checks += 1
    return checks


def validate_cell_case(case):
    K = int(case["K"])
    W = rows(case["W"], 4, K)
    R = rows(case.get("R", encode(W)), 2, K)
    require(R == encode(W), "initial R not pristine C*W")
    require(all(-128 <= v <= 127 for row in W for v in row), "cell initial signed8 range")
    require(all(-32768 <= v <= 32767 for row in R for v in row), "cell initial signed16 range")
    checks = 2
    target = case.get("target")
    original = [row[:] for row in W + R]
    state = [row[:] for row in original]
    writes = case.get("writes", [])
    require(len(writes) <= 1, "more than one corrective rewrite in episode")
    require(not writes or case["method"] != "M0", "output-only policy wrote storage")
    require(case.get("retry_performed", 0) <= 1, "unbounded retry")
    mac = case.get("mac", "none")
    require(mac == "none" or not writes, "compute-only alarm wrote healthy storage")
    checks += 4
    events = case.get("events", [])
    require(bool(events), "missing cell protocol events")
    scenario = case.get("scenario", "stable")
    initial_exposed = scenario not in ("clean", "during_first", "before_operand", "after_last_mac", "after_post_word_read") and mac == "none"
    initial = [row[:] for row in state]
    if initial_exposed:
        r, col = target["row"], target["column"]
        initial[r][col] = force_bit(initial[r][col], 8 if r < 4 else 16, target["bit"], target["direction"])
    for name, expected, count in (("observed_W", initial[:4], 4), ("observed_R", initial[4:], 2)):
        if name in case:
            require(rows(case[name], count, K) == expected, "wrong pre-task received image")
            checks += 1
    task_reads = []
    probe_reads = []
    probes = []
    audit_reads = {}
    last_audit_column = None
    bytes_read = 0
    bytes_written = 0
    expose_count = 0
    actual_writes = []
    publications = []
    actual_inputs = []
    reset_count = 0
    mac_transient_used = False
    last_task = None
    last_input = None
    last_readback_ok = None
    for event_number, event in enumerate(events):
        if isinstance(event, list):
            require(len(event) in (6, 8) and event[0] == "read", "unknown compact event")
            event = dict(zip(("event", "kind", "row", "column", "bytes", "value", "offset", "unit_offset"), event))
            if isinstance(event["kind"], int):
                event["kind"] = ("task", "probe", "audit", "repair", "readback")[event["kind"]]
            if "offset" not in event:
                r, col = event["row"], event["column"]
                event["offset"] = r * K + col if r < 4 else 4 * K + 2 * ((r - 4) * K + col)
                event["unit_offset"] = event["offset"] // 16 * 16 if case["granularity"] == "unit16" else event["offset"]
        kind = event["event"]
        if kind == "exposure":
            r, col = int(event["row"]), int(event["column"])
            require((r, col, event["bit"], event["direction"]) ==
                    (target["row"], target["column"], target["bit"], target["direction"]), "exposure retargeted/redrawn")
            before = state[r][col]
            after = force_bit(before, 8 if r < 4 else 16, event["bit"], event["direction"])
            require((event["before"], event["after"]) == (before, after), "exposure is not fixed-direction raw bit set")
            if expose_count:
                require(event["label"] in ("RB", "USE", "LATER") and len(actual_writes) == 1, "renewal without corrective write")
                if event["label"] == "USE":
                    require(last_readback_ok is True, "USE recurrence before verified readback")
                if event["label"] == "LATER":
                    require(bool(publications), "LATER recurrence before successful publication")
            state[r][col] = after
            expose_count += 1
            checks += 3
        elif kind == "read":
            r, col = int(event["row"]), int(event["column"])
            offset = r * K + col if r < 4 else 4 * K + 2 * ((r - 4) * K + col)
            unit = case["granularity"] == "unit16"
            nbytes = 16 if unit else (1 if r < 4 else 2)
            require(event["value"] == state[r][col], "read changed/misreported persistent cell")
            require((event["offset"], event["unit_offset"], event["bytes"]) ==
                    (offset, offset // 16 * 16 if unit else offset, nbytes), "raw word offset/physical unit ledger")
            bytes_read += nbytes
            if event["kind"] == "task":
                task_reads.append((r, col, event["value"]))
            elif event["kind"] == "probe":
                probe_reads.append((r, col, event["value"]))
            elif event["kind"] == "audit":
                audit_reads[(r, col)] = event["value"]
                if r == 5 and all((j, col) in audit_reads for j in range(6)):
                    last_audit_column = (col, [audit_reads[(j, col)] for j in range(6)])
            checks += 2
        elif kind == "compute":
            sequence = probe_reads if event["kind"] == "probe" else task_reads
            require([(r, col) for r, col, _ in sequence] == list(itertools.product(range(6), range(K))), "compute did not consume complete ordered raw operands")
            activation = event["x"]
            require(len(activation) == K, "compute input shape")
            expected = [0] * 6
            for r, col, value in sequence:
                product = value * activation[col]
                if mac == "balanced_persistent" and r in (0, 4):
                    product = 0
                elif mac == "sign_persistent" and r == 0:
                    product = -product
                elif mac == "sign_transient" and r == 0 and not mac_transient_used:
                    product = -product
                    mac_transient_used = True
                expected[r] += product
                require(-(1 << 31) <= expected[r] < (1 << 31), "cell task/probe signed32 overflow")
            require(event["outputs"] == expected, "task/probe arithmetic differs from consumed words")
            if event["kind"] == "task":
                last_task = expected
                last_input = activation
                task_reads.clear()
                probes.clear()
            else:
                q = len(probes)
                require(activation == [2 * ((j // (64 ** q)) % 64) + 1 for j in range(K)], "locator probe pattern/order does not match declared odd radix")
                probes.append(expected)
                probe_reads.clear()
            checks += 3
        elif kind == "write":
            write = event["record"]
            r, col = int(write["row"]), int(write["column"])
            require(len(actual_writes) == 0 and case["method"] != "M0" and mac == "none", "write budget/authority")
            require(all((j, col) in audit_reads for j in range(6)), "write without complete independently consumed candidate column")
            diagnosis = audit_column([audit_reads[(j, col)] for j in range(6)])
            require(diagnosis is not None, "write without raw one-bit column diagnosis")
            require((r, write["bit"], write["delta"], write["before"], write["after"]) ==
                    (diagnosis["row"], diagnosis["bit"], diagnosis["delta"], diagnosis["before"], diagnosis["after"]), "write not independent raw-bit reversal")
            require(write["before"] == state[r][col], "write stale received value")
            if case["method"] in ("M1", "M2"):
                require(last_task is not None and any(syndrome(last_task, 4)), "residual policy made oracle-triggered write")
            if case["method"] == "M2":
                suggested = 0
                common = None
                p = 1
                while 64 ** p < K:
                    p += 1
                require(len(probes) == p, "locator omitted required probe digits")
                for q, value in enumerate(probes):
                    direction = singleton(syndrome(value, 4), 4)
                    require(direction is not None, "locator lacked unique runtime direction")
                    probe_row, amp = direction
                    magnitude = abs(amp)
                    exponent = (magnitude & -magnitude).bit_length() - 1
                    odd = magnitude >> exponent
                    require(1 <= odd <= 127 and odd % 2, "locator odd amplitude digit invalid")
                    identity = (probe_row, exponent, -1 if amp < 0 else 1)
                    require(common is None or common == identity, "locator probe identities disagree")
                    common = identity
                    suggested += (odd - 1) // 2 * 64 ** q
                require((r, col, write["bit"], write["delta"]) == (common[0], suggested, common[1], common[2] * (1 << common[1])), "candidate audit/write not authorized by actual locator observations")
                checks += p + 2
            else:
                require(all((j, k) in audit_reads for j in range(6) for k in range(K)), "full-audit repair without complete group scan")
                nonzero = [k for k in range(K) if any(syndrome([audit_reads[(j, k)] for j in range(6)], 4))]
                require(nonzero == [col], "full-audit repair lacks unique nonzero candidate column")
                checks += 2
            state[r][col] = write["after"]
            expected_n = 16 if case["granularity"] == "unit16" else (1 if r < 4 else 2)
            require(write["unit_bytes"] == expected_n, "write unit byte count")
            bytes_written += expected_n
            actual_writes.append(write)
            last_readback_ok = None
            checks += 5
        elif kind == "readback_verified":
            col = event["column"]
            observed = [image[col] for image in state]
            require(event["symbols"] == observed, "readback verification used stale/ideal column")
            require(last_audit_column == (col, observed), "readback without fresh full column")
            expected_ok = bool(actual_writes) and state[actual_writes[-1]["row"]][col] == actual_writes[-1]["after"] and not any(syndrome(observed, 4))
            require(event["ok"] == expected_ok, "readback status disagrees with current raw storage")
            last_readback_ok = expected_ok
            checks += 3
        elif kind == "reset":
            require(event["data_accumulators"] == [0] * 4 and event["checksum_accumulators"] == [0] * 2 and
                    event["partials_cleared"] and event["discard_tentative"], "retry reset stale partials/accumulators")
            reset_count += 1
            checks += 1
        elif kind == "publication":
            word = event["outputs"]
            require(last_task is not None, "publication before actual compute")
            if case["method"] == "M0":
                _, eligible, _ = recover_word(last_task, 4)
                require(word == eligible, "M0 publication not observed-word singleton correction")
            elif case["method"] != "M3":
                require(word == last_task and not any(syndrome(word, 4)), "task publication bypassed residual")
            publications.append(word)
            # M3 releases retained epoch inputs; recorded publication_inputs is
            # checked separately because several compute records precede release.
            actual_inputs.append(last_input)
            checks += 2
        else:
            raise ValidationError(f"unknown cell protocol event {kind} at {event_number}")
    require(actual_writes == writes, "write receipts disagree with protocol")
    require(publications == case.get("published_outputs", []), "publication receipt mismatch")
    require(bytes_read == case["read_bytes"] and bytes_written == case["write_bytes"], "traffic totals differ from actual event accesses")
    require(reset_count == case.get("retry_performed", 0), "retry count/reset event mismatch")
    require(rows(case["final_W"], 4, K) + rows(case["final_R"], 2, K) == state, "final state differs from event replay")
    checks += 5
    for r in range(6):
        for col in range(K):
            if target and (r, col) == (target["row"], target["column"]):
                continue
            require(state[r][col] == original[r][col], "unaffected byte changed")
    inputs = case.get("publication_inputs", actual_inputs)
    require(len(inputs) == len(publications), "publication input denominator mismatch")
    wrong = any(word != [sum(v * a for v, a in zip(image, activation)) for image in original]
                for word, activation in zip(publications, inputs))
    damaged = state != original
    require(case["accepted_wrong"] == wrong and case["storage_damaged"] == damaged, "classifier raw word/storage flags incorrect")
    if "misrepair" in case:
        misrepair = any(write["after"] != original[write["row"]][write["column"]] for write in actual_writes)
        require(case["misrepair"] == misrepair, "raw intended-word misrepair classification")
    if mac == "none" and "secondary" not in scenario:
        require(not wrong, "wrong supported cell-only publication")
    if case["scenario"] == "clean":
        require(not writes and not wrong and not damaged and case["outcome"] != "DUE", "clean false repair/rejection")
    return checks + 4


def validate_outputs(experiment, run_dir):
    counts = {"reference_self_checks": self_checks(), "cases": 0, "case_assertions": 0,
              "ownership_assertions": 0, "summary_rows": 0}
    cases_path = run_dir / "validator_cases.jsonl"
    require(cases_path.is_file(), "missing validator_cases.jsonl")
    fn = validate_mac_case if experiment == "mac" else validate_cell_case
    with cases_path.open() as case_stream:
        case_lines = enumerate(case_stream, 1)
        for number, line in case_lines:
            if not line.strip():
                continue
            case = json.loads(line)
            try:
                counts["case_assertions"] += fn(case)
            except Exception as exc:
                raise ValidationError(f"case line {number}, {case.get('case_id', '')}: {exc}") from exc
            counts["cases"] += 1
    require(counts["cases"] > 0, "empty independent case receipt")
    cert_path = run_dir / "ownership_certificate.json"
    if experiment == "mac" and cert_path.exists():
        cert = read_json(cert_path)
        entries = cert.get("candidates", cert) if isinstance(cert, dict) else cert
        if isinstance(entries, dict):
            entries = [dict(value, candidate=key) for key, value in entries.items() if isinstance(value, dict)]
        for item in entries:
            candidate = item.get("candidate", item.get("name"))
            if candidate is None:
                continue
            expected = support_certificate(candidate)
            supplied = item.get("valid", item.get("certified"))
            if supplied is not None:
                require(supplied == expected["valid"], f"ownership rank validity differs: {candidate}")
                counts["ownership_assertions"] += 1
            gs, graph = instruction_graph(candidate, [[0] for _ in range(8)], [1])
            require(len(item["dots"]) == len(graph), f"certificate omits/duplicates dots: {candidate}")
            for supplied_dot, expected_dot in zip(item["dots"], graph):
                for key, source in (("id", "id"), ("owner", "owner"), ("group", "group"), ("coord", "coordinate")):
                    require(supplied_dot[key] == expected_dot[source], f"certificate dot {key} differs: {candidate}")
                for field in ("reset_owner", "update_owner", "return_owner"):
                    require(supplied_dot[field] == expected_dot["owner"], f"unconfined {field}: {candidate}")
                counts["ownership_assertions"] += 7
            if "supports" in item and canonical_candidate(candidate) != "D2":
                require(item["supports"] == expected["supports"], f"complete owner supports differ: {candidate}")
                require(item["H_columns"] == [[h[j] for h in H(gs)] for j in range(gs + 2)], "recorded H columns differ")
                counts["ownership_assertions"] += 2
                seen = set()
                for receipt in item["pair_union_ranks"]:
                    g, a, b = receipt["group"], receipt["l"], receipt["h"]
                    require((g, a, b) not in seen, "duplicate pair-union rank receipt")
                    seen.add((g, a, b))
                    union = sorted(set(expected["supports"][g][a]) | set(expected["supports"][g][b]))
                    actual = rank([[h[j] for j in union] for h in H(gs)])
                    require(receipt["union"] == union and receipt["rank"] == actual and receipt["required"] == len(union), "pair-union rank not independently correct")
                    counts["ownership_assertions"] += 3
                require(len(seen) == (8 // gs) * 36, "incomplete full-lane pair coverage")
            if canonical_candidate(candidate) == "D2":
                require(item["A_owners"] == list(range(8)), "D2 A dispatch certificate")
                require(item["B_owners"] == [4 * (i // 4) + (i % 4 + 1) % 4 for i in range(8)], "D2 B actual remap certificate")
                require(item["retained_raw_bytes"] == 64, "D2 retained words")
                alternative = item.get("full_third_pass_alternative")
                if alternative is not None:
                    require(alternative["executed_in_this_slice"] is False and alternative["base_product_terms"] == "24K", "analytical thirdpass promoted to executed result")
                    Cowners = alternative["C_owners"]
                    require(len(Cowners) == 8, "third pass owner list")
                    for row, owner in enumerate(Cowners):
                        pair = {row, 4 * (row // 4) + (row % 4 + 1) % 4}
                        require(owner // 4 == row // 4 and owner not in pair, "third pass shares a row's suspect owners")
                    require(item.get("full_third_pass_products_per_K", 24) == 24, "third pass term count")
                    counts["ownership_assertions"] += 9
                counts["ownership_assertions"] += 3
    event_catalog = run_dir / "fault_event_catalog.json"
    if experiment == "mac" and event_catalog.exists():
        catalog = read_json(event_catalog)
        K = catalog["K"]
        indices = sorted(set((0, K // 2, K - 1)))
        for entry in catalog["candidates"]:
            candidate = entry["candidate"]
            _, graph = instruction_graph(candidate, [[0] * K for _ in range(8)], [0] * K)
            expected = {(dot["owner"], dot["id"], k) for dot in graph for k in indices}
            actual = {(event["owner"], event["dot"], event["k"]) for event in entry["reachable_transient_events"]}
            require(actual == expected and len(actual) == len(entry["reachable_transient_events"]), "transient event catalog omits/duplicates actual products")
            require(entry["persistent_trials"] == 64 and entry["reachable_transient_count"] == len(expected), "fault event catalog denominator")
            for event in entry["unreachable_recovery_transient_events"]:
                require(event["k"] in indices, "invalid unreachable recovery product index")
            counts["ownership_assertions"] += 3
    results_path = run_dir / "results.csv"
    require(results_path.is_file(), "missing results.csv")
    metrics = read_json(run_dir / "metrics.json")
    tally = Counter()
    strata = Counter()
    physical_ids = set()
    cert_cache = {}
    with results_path.open(newline="") as stream:
        for item in csv.DictReader(stream):
            counts["summary_rows"] += 1
            if experiment == "mac":
                physical_ids.add(int(item["physical_id"]))
                candidate = item["candidate"]
                cert = int(item["certified"])
                if candidate not in cert_cache:
                    cert_cache[candidate] = support_certificate(candidate)["valid"]
                require(not cert or cert_cache[candidate], "CSV grants invalid support certificate")
                require(int(item["storage_writes"]) == 0, "MAC CSV storage writes")
                require(not cert or item["status"] != "DUE", "certified MAC universally abstained/failed recovery")
                require(not cert or int(item["augmented_correct"]) == 1, "certified wrong augmented-word publication")
                require(not cert or int(item["data_correct"]) == 1, "certified wrong data publication")
                tally["outcome_rows"] += 1
                tally[candidate + "|" + item["method"] + "|" + item["status"]] += 1
                tally["data_correct"] += int(item["data_correct"])
                tally["augmented_correct"] += int(item["augmented_correct"])
                tally["wrong_publication"] += int(item["wrong_publication"])
                tally["zero_alarm_wrong"] += int(item["zero_alarm_wrong"])
                tally["DUE"] += item["status"] == "DUE"
                tally["retry_attempts"] += int(item["retries"])
                tally["selective_recovery"] += int(item["selective_recovery"])
                if "ineffective" in item:
                    tally["ineffective"] += int(item["ineffective"])
                if "checksum_only_repair" in item:
                    tally["correct_checksum_only_repair"] += int(item["checksum_only_repair"])
            else:
                require(int(item["writes"]) <= 1 and int(item["retry_performed"]) <= 1, "CSV repair/retry budget exceeded")
                require(item["method"] != "M0" or int(item["writes"]) == 0, "CSV output-only write")
                require(item["scenario"] != "mac_only" or int(item["writes"]) == 0, "CSV compute-only healthy storage write")
                require(item["scenario"] == "mac_only" or int(item["accepted_wrong"]) == 0, "CSV supported cell wrong publication")
                reads = sum(int(item[key]) for key in ("task_read_bytes", "audit_read_bytes", "probe_read_bytes", "repair_read_bytes", "readback_read_bytes"))
                require(reads == int(item["read_bytes"]), "CSV byte ledger component sum")
                K = int(item["K"])
                unit = item["granularity"] == "unit16"
                write_unit = 16 if unit else (1 if int(item["row"]) < 4 else 2)
                require(int(item["write_bytes"]) == write_unit * int(item["writes"]), "CSV logical/physical write granularity")
                for product_key, read_key in (("task_products", "task_read_bytes"), ("probe_products", "probe_read_bytes")):
                    products = int(item[product_key])
                    require(products % (6 * K) == 0, "partial six-row task/probe product count")
                    require(int(item[read_key]) == products // (6 * K) * (96 * K if unit else 8 * K), "task/probe operand traffic omitted R16 products")
                require(int(item["retained_input_bytes"]) == int(item["epoch"]) * K, "epoch checkpoint count")
                require(int(item["retained_output_bytes"]) == int(item["epoch"]) * 24, "epoch result count")
                for field, source in (("manifested_all_cases", "manifested"), ("accepted_wrong_all_cases", "accepted_wrong"),
                                      ("storage_damaged_all_cases", "storage_damaged"), ("storage_rewrites_all_cases", "writes"),
                                      ("completed_retries_all_cases", "retry_completed")):
                    tally[field] += int(item[source])
                tally["DUE_all_cases"] += item["outcome"] == "DUE"
                strata[item["method"] + "_E" + item["epoch"] + "|" + item["granularity"] + "|" + item["scenario"] + "|" +
                       item["input"] + "|" + item["object"] + "|bit" + item["bit"] + "|d" + item["direction"] + "|" + item["outcome"]] += 1
                if item.get("domain", "primary" if item["scenario"] not in ("clean", "mac_only") else "control") == "primary":
                    tally["primary_completed_cases"] += 1
                    if "primary_accepted_wrong" in metrics:
                        tally["primary_accepted_wrong"] += int(item["accepted_wrong"])
                if "misrepair_all_cases" in metrics:
                    tally["misrepair_all_cases"] += int(item["misrepair"])
    require(counts["summary_rows"] > 0, "empty results.csv")
    if experiment == "mac":
        require(metrics["outcome_rows"] == counts["summary_rows"], "MAC outcome-row denominator mismatch")
        require(metrics["physical_trials"] == len(physical_ids), "MAC physical trial denominator conflates paired methods")
        for key, value in metrics["counts"].items():
            require(tally[key] == value, f"MAC stratified metric differs from CSV: {key}")
        require(metrics["storage_writes"] == 0, "MAC metrics record storage edits")
    else:
        require(metrics["all_completed_cases"] == counts["summary_rows"], "cell completed-row denominator mismatch")
        require(metrics["validator_case_count"] == counts["cases"], "cell representative receipt denominator mismatch")
        for key, value in tally.items():
            require(metrics[key] == value, f"cell stratified count differs from CSV: {key}")
        require(metrics["strata"] == dict(strata), "cell metric strata differ from CSV")
        require(metrics["primary_planned_cases"] == metrics["primary_completed_cases"], "cell silently downscaled primary matrix")
        expected = {"gate": 348, "smoke": 924, "deterministic": 218880, "followup": 2560}
        require(metrics["primary_planned_cases"] == expected[metrics["profile"]], "cell declared primary matrix differs from queue/profile")
        require(metrics["supported_invariant_violations"] == 0, "supported cell invariant violation")
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment", choices=("mac", "cell"), required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    report = {"validator": "independent Python arbitrary-precision/reference ownership model",
              "experiment": args.experiment, "status": "FAIL",
              "limits": ["Physical/native capabilities are not validated.",
                         "Representative raw receipts are independently replayed; full CSV outcomes are not every-operation replays.",
                         "Cell timing/transport implementation is checked through receipts and bounded protocol invariants."]}
    try:
        report["checks"] = validate_outputs(args.experiment, args.run_dir)
        report["status"] = "PASS"
    except Exception as exc:
        report["error"] = str(exc)
    (args.run_dir / "independent_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
