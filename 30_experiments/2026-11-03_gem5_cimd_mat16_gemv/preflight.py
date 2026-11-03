#!/usr/bin/env python3
"""Independent stdlib static audit of the proposed 16-MAT DEC GEMV mapping.

No gem5 launch, timing prediction, fault sampling or empirical quality claim.
The L12 graph is an explicit NEW proposed local120/tile240/temporal graph.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

M = N = 4096
G = R = 4
MATS = 16
COLS = 512
K = ((1, -1, -1, -1), (1, 2, -2, 1), (3, -2, 1, 2), (2, 2, -3, -1))
EXPECTED_K_HASH = "72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083"
EXPECTED = {
    4: {"checks": 2096128, "capture_bits": 341578752},
    8: {"checks": 1047552, "capture_bits": 179049472},
    12: {"checks": 699392, "capture_bits": 125117440},
}


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def signed_bits(lo: int, hi: int) -> int:
    b = 1
    while lo < -(1 << (b - 1)) or hi >= 1 << (b - 1):
        b += 1
    return b


def ceil_log2(n: int) -> int:
    check(n > 0, "positive span required")
    return (n - 1).bit_length()


def det(matrix) -> int:
    n = len(matrix)
    if n == 1:
        return matrix[0][0]
    return sum((-1) ** j * matrix[0][j] * det([row[:j] + row[j + 1:] for row in matrix[1:]]) for j in range(n))


def code_audit():
    check(digest(K) == EXPECTED_K_HASH, "coefficient matrix hash mismatch")
    ranges = []
    widths = [8] * G
    for row in K:
        lo = sum(k * (-128 if k > 0 else 127) for k in row)
        hi = sum(k * (127 if k > 0 else -128) for k in row)
        b = signed_bits(lo, hi)
        widths.append(b)
        ranges.append({"lo": lo, "hi": hi, "signed_bits": b})
    check(widths == [8, 8, 8, 8, 10, 11, 11, 11], "unexpected source widths")
    minor_count = 0
    for size in range(1, 5):
        for rows in itertools.combinations(range(4), size):
            for cols in itertools.combinations(range(4), size):
                check(det([[K[i][j] for j in cols] for i in rows]) != 0, "singular compact K minor")
                minor_count += 1
    check(minor_count == 69, "minor enumeration mismatch")
    return {"K": K, "matrix_sha256": digest(K), "source_role_bits": widths,
            "check_source_extrema": ranges, "nonzero_square_minors_checked": minor_count,
            "scope": "code structure and source extrema; not decoder hardware validation"}, widths


def mapping_audit(terms_per_mat: int):
    tile_terms = 2 * terms_per_mat
    tiles = (N + tile_terms - 1) // tile_terms
    seen_data = bytearray(16 * N)
    seen_check = bytearray(16 * N)
    full_tile_cells = None
    for t in range(tiles):
        occupied = set()
        for v in (0, 1):
            for h in range(terms_per_mat):
                k = t * tile_terms + v * terms_per_mat + h
                if k >= N:
                    continue
                for j in range(4):
                    for u in range(4):
                        i = 4 * j + u
                        col = 4 * h + u
                        loc = (2 * j + v, col)
                        check(col < COLS and loc not in occupied, "DATA physical column overlap")
                        occupied.add(loc)
                        idx = i * N + k
                        check(seen_data[idx] == 0, "duplicate DATA product")
                        seen_data[idx] = 1
                    for a in range(4):
                        loc = (8 + 2 * a + v, 4 * h + j)
                        check(loc[1] < COLS and loc not in occupied, "CHECK physical column overlap")
                        occupied.add(loc)
                        idx = (4 * a + j) * N + k
                        check(seen_check[idx] == 0, "duplicate CHECK product")
                        seen_check[idx] = 1
        if t == 0:
            full_tile_cells = len(occupied)
    check(all(seen_data) and all(seen_check), "one-batch product coverage hole")
    check(full_tile_cells == 16 * 4 * terms_per_mat, "full-tile column count")
    check(M % 16 == 0 and (M // 16) * len(seen_data) == M * N, "batch extension mismatch")
    return {"terms_per_mat": terms_per_mat, "tile_terms": tile_terms, "tiles_per_batch": tiles,
            "output_batches": M // 16, "data_outputs_per_batch": 16,
            "enumerated_DATA_products_one_batch": sum(seen_data),
            "enumerated_CHECK_products_one_batch": sum(seen_check),
            "DATA_products_entire_GEMV": M * N, "CHECK_products_entire_GEMV": M * N,
            "full_tile_DATA_products": 8 * 4 * terms_per_mat,
            "full_tile_CHECK_products": 8 * 4 * terms_per_mat,
            "full_tile_columns_per_mat": 4 * terms_per_mat,
            "full_tile_padding_columns_per_mat": COLS - 4 * terms_per_mat,
            "coverage_method": "enumerate one16-output block; translate bijectively over256 disjoint output batches"}


def graph_audit(L: int, terms_per_mat: int, widths):
    nodes = {}
    first_leaves = []
    tile_roots = []

    def leaf(start, terms):
        key = (start, terms)
        check(key not in nodes, "duplicate checkpoint leaf")
        nodes[key] = {"start": start, "terms": terms, "children": [], "kind": "first_checkpoint"}
        first_leaves.append(key)
        return key

    def merge(left, right, kind):
        check(left[0] + left[1] == right[0], "noncontiguous or overlapping tree children")
        key = (left[0], left[1] + right[1])
        check(key not in nodes, "duplicate merge checkpoint")
        nodes[key] = {"start": key[0], "terms": key[1], "children": [left, right], "kind": kind}
        return key

    def pairwise(items, kind):
        while len(items) > 1:
            items = [merge(items[i], items[i + 1], kind) if i + 1 < len(items) else items[i]
                     for i in range(0, len(items), 2)]
        return items[0]

    tile_terms = 2 * terms_per_mat
    for tile_start in range(0, N, tile_terms):
        halves = []
        for v in (0, 1):
            start = tile_start + v * terms_per_mat
            end = min(start + terms_per_mat, N)
            if start >= end:
                continue
            leaves = [leaf(s, min(L, end - s)) for s in range(start, end, L)]
            halves.append(pairwise(leaves, "within_MAT"))
        tile_roots.append(pairwise(halves, "MAT_pair"))

    # Online binary carry over equal numbers of tiles; final fold oldest to newest.
    frontier = {}
    peak_retained = 0
    for root in tile_roots:
        order = 0
        while order in frontier:
            root = merge(frontier.pop(order), root, "temporal_tile_merge")
            order += 1
        frontier[order] = root
        peak_retained = max(peak_retained, len(frontier))
    remaining = [frontier[o] for o in sorted(frontier, reverse=True)]
    root = remaining[0]
    for right in remaining[1:]:
        root = merge(root, right, "temporal_final_fold")
    check(root == (0, N), "root does not cover the full inner dimension")
    check(len(nodes) == 2 * len(first_leaves) - 1, "binary tree node count mismatch")
    check(sum(n[1] for n in first_leaves) == N, "first leaf term coverage mismatch")
    parents = {}
    for node in nodes.values():
        for child in node["children"]:
            check(child in nodes and child not in parents, "missing or multiply consumed checkpoint child")
            parents[child] = (node["start"], node["terms"])
    check(len(parents) == len(nodes) - 1 and root not in parents, "not a single rooted checkpoint tree")
    sorted_leaves = sorted(first_leaves)
    check(sorted_leaves == [(s, min(L, N - s)) for s in range(0, N, L)], "global first checkpoint intervals differ")
    groups = M // G
    bits_per_group = sum(sum(b + 8 + ceil_log2(n["terms"]) for b in widths) for n in nodes.values())
    checks = len(nodes) * groups
    capture_bits = bits_per_group * groups
    check(checks == EXPECTED[L]["checks"], "whole GEMV checkpoint count mismatch")
    if "capture_bits" in EXPECTED[L]:
        check(capture_bits == EXPECTED[L]["capture_bits"], "whole GEMV payload mismatch")
    serialized = [nodes[key] for key in sorted(nodes)]
    shape = [{k: node[k] for k in ("start", "terms", "children")} for node in serialized]
    return {"graph_id": f"proposed_mat{terms_per_mat}_tile{tile_terms}_firstL{L}_online_temporal_v1",
            "graph_sha256": digest(serialized),
            "graph_shape_sha256": digest(shape),
            "graph_status": "PROPOSED_LOGICAL_DAG; native command/row mapping not validated",
            "first_leaves_per_group": len(first_leaves), "last_first_leaf_terms": sorted_leaves[-1][1],
            "checkpoint_nodes_per_group": len(nodes), "checkpoint_nodes_per_GEMV": checks,
            "logical_capture_bits": capture_bits, "logical_capture_MiB": capture_bits / 8 / (1 << 20),
            "root_role_bits": [b + 8 + ceil_log2(N) for b in widths],
            "maximum_retained_tile_frontier_entries": peak_retained,
            "tree_validation": "all children unique; contiguous spans; full coverage; one root; all parents checked",
            "L12_caution": "local120/tile240 parent DAG differs from a global adjacent-leaf pairwise tree" if L == 12 else None}


def row_audit(rows: int, native_rows: int):
    records = []
    for b, forest, scratch in [(8, 102, 216), (10, 110, 232), (11, 114, 240)]:
        source = 16 * (b + 8)
        product = b + 8
        total = source + forest + scratch + product
        records.append({"source_bits": b, "source_rows": source, "retained_frontier_rows": forest,
                        "scratch_estimate_rows": scratch, "separate_product_rows": product,
                        "proposed_total_rows": total, "fits_requested_rows": total <= rows,
                        "fits_upstream_allocator_rows": total <= native_rows,
                        "scope": "L4/L8 inherited analytic budget; not a physical allocator proof"})
    return {"requested_rows_per_mat": rows, "upstream_allocator_rows_per_subarray": native_rows, "upstream_controller_default_rows_per_subarray": 1024,
            "requested_geometry_status": "EXPLICIT_MODELED_VARIANT" if rows != native_rows else "UPSTREAM_ALLOCATOR_ROW_COUNT_ONLY_CONTROLLER_MISMATCH_UNRESOLVED",
            "role_budgets": records,
            "L12_row_budget_status": "REQUIRES_NEW_ALLOCATION;18 source tiles and padding must be accounted",
            "requested_budget_fits": all(r["fits_requested_rows"] for r in records),
            "upstream_allocator_budget_fits": all(r["fits_upstream_allocator_rows"] for r in records)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows-per-mat", type=int, default=1024,
                        help="explicit proposed geometry, not the upstream default")
    parser.add_argument("--native-rows-per-subarray", type=int, default=256,
                        help="source-audited allocator row count; controller default is1024; metadata only")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    check(args.rows_per_mat > 0 and args.native_rows_per_subarray > 0, "positive row counts required")
    code, widths = code_audit()
    variants = []
    for L, mat_terms in [(4, 128), (8, 128), (12, 120)]:
        variants.append({"L": L, "mapping": mapping_audit(mat_terms), "checkpoint_DAG": graph_audit(L, mat_terms, widths)})
    rows = row_audit(args.rows_per_mat, args.native_rows_per_subarray)
    result = {"schema": "piecg_mat16_static_preflight_v1", "status": "PASS_STATIC_MODEL_ONLY" if rows["requested_budget_fits"] else "REJECTED_REQUESTED_ROW_BUDGET",
              "scope": "static mapping, integer widths, code structure, checkpoint DAG and row-budget arithmetic only",
              "native_execution_qualified": False, "timing_or_quality_simulated": False,
              "shape": {"M": M, "N": N, "g": G, "r": R, "MATs": MATS, "columns_per_MAT": COLS},
              "code": code, "variants": variants, "row_budget": rows,
              "native_blockers": ["per-MAT selection and LC/GB command dispatch need source-backed extensions",
                                  "signed unequal-width full products and destructive row allocation need execution validation",
                                  "upstream256-row allocator budget does not fit the proposed resident source/frontier/scratch plan",
                                  "capture/feedback path and closed-loop finite correction service need implementation"]}
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0 if rows["requested_budget_fits"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

