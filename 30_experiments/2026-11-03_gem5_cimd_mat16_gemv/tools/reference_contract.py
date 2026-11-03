#!/usr/bin/env python3
"""Static exact-integer/DAG contract. NOT gem5, timing, or a fault sampler."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = [[1, -1, -1, -1], [1, 2, -2, 1],
     [3, -2, 1, 2], [2, 2, -3, -1]]
SOURCE_BITS = [8, 8, 8, 8, 10, 11, 11, 11]


def ceil_log2(n):
    if n <= 0:
        raise ValueError("positive span required")
    return (n - 1).bit_length()


def determinant(a):
    if not a:
        return 1
    return sum((-1)**j * a[0][j] * determinant(
        [row[:j] + row[j+1:] for row in a[1:]]) for j in range(len(a)))


@dataclass
class Node:
    lo: int
    hi: int
    checked: bool = False
    left: object = None
    right: object = None

    @property
    def size(self):
        return self.hi - self.lo


def merge(a, b, checked):
    if a.hi != b.lo:
        raise AssertionError("nonadjacent or duplicated terms")
    return Node(a.lo, b.hi, checked, a, b)


def pair_reduce(nodes, checked=False):
    nodes = list(nodes)
    while len(nodes) > 1:
        nxt = [merge(nodes[i], nodes[i+1], checked)
               for i in range(0, len(nodes)-1, 2)]
        if len(nodes) % 2:
            nxt.append(nodes[-1])
        nodes = nxt
    return nodes[0]


def regular_tree(lo, hi, L):
    if hi-lo == 1:
        return Node(lo, hi)
    if (hi-lo) & (hi-lo-1):
        raise ValueError("canonical case requires power-of-two N")
    mid = (lo+hi)//2
    return merge(regular_tree(lo, mid, L), regular_tree(mid, hi, L), hi-lo >= L)


def l12_proposal(N):
    """120 terms/MAT, pair240, tail16; adjacent pair with odd carry."""
    tile_roots = []
    for start in range(0, N, 240):
        mat_roots = []
        for mat_start in range(start, min(start+240, N), 120):
            stop = min(mat_start+120, N)
            blocks = []
            for p in range(mat_start, stop, 12):
                end = min(p+12, stop)
                node = pair_reduce([Node(k, k+1) for k in range(p, end)])
                node.checked = True
                blocks.append(node)
            mat_roots.append(pair_reduce(blocks, checked=True))
        tile_roots.append(pair_reduce(mat_roots, checked=True))
    return pair_reduce(tile_roots, checked=True)


def walk(node):
    yield node
    if node.left is not None:
        yield from walk(node.left)
        yield from walk(node.right)


def depth(node):
    return 0 if node.left is None else 1+max(depth(node.left), depth(node.right))


def validate_spans(node):
    if node.left is None:
        assert node.size == 1 and node.right is None
        return
    assert node.lo == node.left.lo and node.hi == node.right.hi
    assert node.left.hi == node.right.lo
    validate_spans(node.left)
    validate_spans(node.right)


def numeric_check(node):
    """One 4-output group, independent W/R generation and root dot oracle."""
    if node.left is None:
        k = node.lo
        x = (7*k+3) % 256 - 128
        w = [(17*i+13*k+11) % 256 - 128 for i in range(4)]
        r = [sum(a*b for a, b in zip(row, w)) for row in K]
        return tuple(a*x for a in w+r)
    a, b = numeric_check(node.left), numeric_check(node.right)
    out = tuple(x+y for x, y in zip(a, b))
    for value, source_bits in zip(out, SOURCE_BITS):
        bits = source_bits+8+ceil_log2(node.size)
        assert -(1 << (bits-1)) <= value < (1 << (bits-1))
    if node.checked:
        assert [sum(x*y for x, y in zip(row, out[:4])) for row in K] == list(out[4:])
    return out


def plan(L, M=4096, N=4096):
    if M % 16 or L not in (4, 8, 12):
        raise ValueError("contract requires M multiple16 and L4/8/12")
    root = l12_proposal(N) if L == 12 else regular_tree(0, N, L)
    validate_spans(root)
    nodes = list(walk(root))
    checked = [n for n in nodes if n.checked]
    hist = Counter(n.size for n in checked)
    payload = (M//4)*sum(139+8*ceil_log2(n.size) for n in checked)
    T = 240 if L == 12 else 256
    waves = ((N+T-1)//T)*(M//16)
    coeff_bits = (128 if L != 12 else 120)*4
    return dict(scope="STATIC_REFERENCE_NOT_NATIVE_TIMING_OR_MC", M=M, N=N, g=4, L=L,
                mapping="mat16_t240_l12_proposal_v1" if L == 12 else "mat16_t256_v1",
                active_mats=16, data_outputs_per_batch=16, groups_per_batch=4,
                valid_columns_per_mat=coeff_bits,
                data_product_slots=8*coeff_bits, check_product_slots=8*coeff_bits,
                product_waves=waves, data_scalar_products=M*N,
                check_scalar_products=M*N,
                binary_add_nodes_per_stream=len(nodes)-N,
                checked_nodes_per_group=len(checked), checks_per_GEMV=len(checked)*(M//4),
                first_checked_blocks_per_group=sum(n.size <= L for n in checked),
                checked_span_histogram=dict(sorted(hist.items())),
                longest_add_path=depth(root), capture_valid_bits=payload,
                capture_valid_MiB=payload/8/(1 << 20),
                K_matrix_sha256=hashlib.sha256(json.dumps(K, separators=(",", ":")).encode()).hexdigest())


def selftest():
    if not __debug__:
        raise RuntimeError("validation requires Python without -O")
    cfg = json.loads((ROOT/"experiment_spec.json").read_text())
    assert cfg["code"]["g"] == 4 and cfg["resources"]["total_wall_seconds"] is None
    assert cfg["workload"]["M"] == cfg["workload"]["N"] == 4096
    kdoc = cfg["code"]
    assert kdoc["K"] == K and kdoc["source_role_bits"] == SOURCE_BITS
    preflight = json.loads((ROOT/"validation/static_preflight.json").read_text())
    minor_count = 0
    for size in range(1, 5):
        for rr in combinations(range(4), size):
            for cc in combinations(range(4), size):
                assert determinant([[K[i][j] for j in cc] for i in rr]) != 0
                minor_count += 1
    assert minor_count == 69
    # Output indices are a bijection; each row's tile/half intervals partition N.
    indices = [16*b+4*j+u for b in range(256) for j in range(4) for u in range(4)]
    assert sorted(indices) == list(range(4096))
    spans = [(256*t+128*v, 256*t+128*v+128) for t in range(16) for v in range(2)]
    assert spans[0][0] == 0 and spans[-1][1] == 4096
    assert all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    for a in range(-128, 128):
        for b in range(-128, 128):
            p = a*b
            assert -(1 << 15) <= p < (1 << 15)
    assert ((-128 * -128) & 255) == 0 and (-128 * -128) == 16384
    expected = {4:(2096128, 341578752, 12), 8:(1047552, 179049472, 12),
                12:(699392, 125117440, 14)}
    plans = []
    for L in (4, 8, 12):
        p = plan(L)
        assert (p["checks_per_GEMV"], p["capture_valid_bits"], p["longest_add_path"]) == expected[L]
        profile = next(x for x in cfg["variants"] if x["L"] == L)
        assert profile["expected_checks"] == p["checks_per_GEMV"]
        assert profile["expected_product_waves"] == p["product_waves"]
        assert profile.get("expected_logical_capture_bits", profile.get("proposed_DAG_logical_capture_bits")) == p["capture_valid_bits"]
        assert p["K_matrix_sha256"] == kdoc["matrix_sha256"]
        root = l12_proposal(4096) if L == 12 else regular_tree(0, 4096, L)
        shape = []
        for node in sorted((n for n in walk(root) if n.checked), key=lambda n:(n.lo,n.size)):
            children = [] if node.size <= L else [(node.left.lo,node.left.size),(node.right.lo,node.right.size)]
            shape.append(dict(start=node.lo, terms=node.size, children=children))
        shape_hash = hashlib.sha256(json.dumps(shape, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
        audited = next(x for x in preflight["variants"] if x["L"] == L)["checkpoint_DAG"]
        assert shape_hash == audited["graph_shape_sha256"], "independent DAG edge mismatch"
        p["checkpoint_graph_shape_sha256"] = shape_hash
        actual = numeric_check(root)[:4]
        gold = tuple(sum(((17*i+13*k+11) % 256-128)*((7*k+3) % 256-128)
                         for k in range(4096)) for i in range(4))
        assert actual == gold
        plans.append(p)
    return dict(status="PASS_STATIC_REFERENCE_ONLY", native_execution=False, monte_carlo=False,
                controls=["69 exact nonzero K minors", "output/term partition bijection",
                          "65536 signed INT8 product range controls", "truncation negative control",
                          "three complete DAGs and widths; independent checkpoint edge hash equality", "one-group exact W/R numeric checksum and independent dot"],
                plans=plans)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--L", type=int, choices=(4, 8, 12), default=4)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    result = selftest() if args.selftest else plan(args.L)
    text = json.dumps(result, ensure_ascii=False, indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()

