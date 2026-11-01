"""Independent literal/Fraction reference snapshot for EXP-20261101-01.

Origin: EXP31-02 SHA c07df4663041775de80fe298a39f2e110c8f1ebeb6b44c9459ee984c91ef4d12.
Only declared DEC coefficients and decoder test enumeration are extended.

No production imports: code constants are transcribed from the declared design,
solvers use rectangular Fraction RREF, and faulted arithmetic uses addressed
destructive bit cells.  Gold uses only original inputs, never repaired outputs.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb, lcm
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import time


COMPACT = {
    2: ((1, 1), (1, -1), (1, 2), (1, -2), (2, 1), (2, -1)),
    4: ((1, -1, -1, -1), (1, 2, -2, 1), (3, -2, 1, 2),
        (2, 2, -3, -1), (2, -3, -1, 1), (2, 1, 2, -3)),
    8: ((1, -1, -1, -1, -6, 4, -6, 2), (1, 2, -2, 1, 3, -3, -5, 6),
        (3, -2, 1, 2, 4, 6, -5, 2), (2, 2, -3, -1, 1, 5, 2, 3),
        (2, -3, -1, 1, -5, 2, 4, -6), (2, 1, 2, -3, 5, -1, -6, -5)),
}


def coefficients(g, t, parent_g=None):
    if parent_g is not None:
        if not 1 <= g <= parent_g:
            raise ValueError("invalid tail columns")
        return tuple(row[:g] for row in coefficients(parent_g, t))
    if g < 2 or g % 2 or t not in (1, 2, 3):
        raise ValueError("declared code supports even g>=2 and SEC/DEC/TEC")
    if t == 1:
        return ((1,) * g, tuple(range(-g // 2, 0)) + tuple(range(1, g // 2 + 1)))
    if g in COMPACT:
        return COMPACT[g][:2*t]
    if t==2:
        return tuple(tuple(i ** a for i in range(1, g + 1)) for a in range(4))
    raise ValueError("large-g TEC is undeclared/unsupported")


def parity_matrix(g, t, parent_g=None):
    return tuple(row + tuple(-int(a == j) for a in range(2 * t))
                 for j, row in enumerate(coefficients(g, t, parent_g)))


def encode(data, t, parent_g=None):
    data = tuple(data)
    return data + tuple(sum(a * b for a, b in zip(row, data))
                        for row in coefficients(len(data), t, parent_g))


def syndrome(values, g, t, parent_g=None):
    return tuple(sum(a * b for a, b in zip(row, values))
                 for row in parity_matrix(g, t, parent_g))


def rational_rank(matrix):
    a = [list(map(Fraction, row)) for row in matrix]
    rank = 0
    for col in range(len(a[0]) if a else 0):
        pivot = next((j for j in range(rank, len(a)) if a[j][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        scale = a[rank][col]
        a[rank] = [v / scale for v in a[rank]]
        for j in range(rank + 1, len(a)):
            scale = a[j][col]
            a[j] = [x - scale * y for x, y in zip(a[j], a[rank])]
        rank += 1
        if rank == len(a):
            break
    return rank


@lru_cache(None)
def elimination_maps(g, t, parent_g=None):
    """Every <=t support, including check locations; all 2t equations retained.

    Integer maps are a lossless encoding of the Fraction RREF, independent of
    production pivot-minor/adjugate choices and production solver tables.
    """
    h = parity_matrix(g, t, parent_g)
    r = 2 * t
    out = []
    for size in range(1, t + 1):
        for support in combinations(range(g + r), size):
            a = [[Fraction(row[k]) for k in support] +
                 [Fraction(int(i == j)) for j in range(r)]
                 for i, row in enumerate(h)]
            for col in range(size):
                pivot = next((j for j in range(col, r) if a[j][col]), None)
                if pivot is None:
                    raise AssertionError((g, t, "dependent support", support))
                a[col], a[pivot] = a[pivot], a[col]
                scale = a[col][col]
                a[col] = [v / scale for v in a[col]]
                for j in range(r):
                    if j != col and a[j][col]:
                        scale = a[j][col]
                        a[j] = [x - scale * y for x, y in zip(a[j], a[col])]
            maps = []
            for row in a:
                rhs = row[size:]
                denominator = lcm(*(x.denominator for x in rhs))
                maps.append((tuple(int(x * denominator) for x in rhs), denominator))
            out.append((support, tuple(maps)))
    return tuple(out)


def decode(values, g, t, parent_g=None):
    """T=0 bounded integer correction. DUE publishes the entire original tuple."""
    values = tuple(values)
    if len(values) != g + 2 * t:
        raise ValueError("received tuple geometry")
    s = syndrome(values, g, t, parent_g)
    if not any(s):
        return dict(status="PASS", published=values, changed=())
    for support, maps in elimination_maps(g, t, parent_g):
        errors = []
        for k, (row, denominator) in enumerate(maps):
            numerator = sum(a * b for a, b in zip(row, s))
            if k >= len(support):
                if numerator:
                    break
            elif numerator % denominator or not numerator:
                break
            else:
                errors.append(numerator // denominator)
        else:
            out = list(values)
            for k, e in zip(support, errors):
                out[k] -= e
            assert not any(syndrome(out, g, t, parent_g))
            return dict(status="CORRECTED", published=tuple(out), changed=support)
    return dict(status="DUE", published=values, changed=())


def signed(value, width):
    if width < 1:
        raise ValueError("positive bit width required")
    value %= 1 << width
    return value - (1 << width) if value >= 1 << (width - 1) else value


def signed_bits(lo, hi):
    width = 1
    while lo < -(1 << (width - 1)) or hi >= 1 << (width - 1):
        width += 1
    return width


def role_ranges(g, t, parent_g=None):
    result = [(-128, 127)] * g
    for row in coefficients(g, t, parent_g):
        result.append((sum(c * (-128 if c > 0 else 127) for c in row),
                       sum(c * (127 if c > 0 else -128) for c in row)))
    return result


def role_widths(g, t, parent_g=None):
    return [signed_bits(lo, hi) for lo, hi in role_ranges(g, t, parent_g)]


class LiteralRows:
    """Addressed one-bit cells; faulty MAJ overwrites all three operands.

    No bitwise full-adder formula or clean adder bypass occurs here. Copying a
    value creates an address; each majority reads three addresses and writes the
    same sensed bit to all three, preserving the destructive-cell semantics.
    """
    def __init__(self, sites=(), all_faults=False):
        self.rows = {}
        self.next_row = 0
        self.sites = set(sites)
        self.all_faults = all_faults
        self.counts = Counter()
        self.events = []

    def put(self, value):
        row = self.next_row
        self.next_row += 1
        self.rows[row] = int(value) & 1
        self.counts["INIT"] += 1
        return row

    def copy(self, row):
        self.counts["COPY"] += 1
        return self.put(self.rows[row])

    def invert(self, row):
        self.counts["NOT"] += 1
        return self.put(1 - self.rows[row])

    def majority(self, a, b, c):
        if len({a, b, c}) != 3:
            raise ValueError("destructive MAJ requires three distinct scratch cells")
        index = self.counts["MAJ"]
        before = tuple(self.rows[row] for row in (a, b, c))
        result = sorted(before)[1]
        fault = self.all_faults or index in self.sites
        if fault:
            result = 1 - result
            self.counts["faults"] += 1
        for row in (a, b, c):
            self.rows[row] = result
        self.events.append((index, (a, b, c), before, result, fault))
        self.counts["MAJ"] += 1
        assert self.rows[a] == self.rows[b] == self.rows[c]
        return a

    def and_word(self, coefficient, width, xb):
        out = 0
        for b in range(width):
            w, x, zero = self.put((coefficient >> b) & 1), self.put(xb), self.put(0)
            a, c, d = self.copy(w), self.copy(x), self.copy(zero)
            bit = self.majority(a, c, d)
            out |= self.rows[bit] << b
        return signed(out, width)

    def add_word(self, left, right, width, carry=0):
        out = 0
        carry_row = self.put(carry)
        for bit in range(width):
            a = self.put((left >> bit) & 1)
            b = self.put((right >> bit) & 1)
            negative_carry = self.invert(carry_row)
            co = self.majority(self.copy(a), self.copy(b), self.copy(carry_row))
            tmp = self.majority(self.copy(a), self.copy(b), self.copy(negative_carry))
            not_co = self.invert(co)
            result = self.majority(not_co, self.copy(tmp), self.copy(carry_row))
            out |= self.rows[result] << bit
            carry_row = co
        return signed(out, width)

    def product(self, coefficient, x, width):
        value = self.and_word(coefficient, width, x & 1)
        for h in range(1, 8):
            partial = self.and_word(coefficient, width, (x >> h) & 1)
            upper = self.add_word(value >> h,
                                  ~partial if h == 7 else partial,
                                  width + 1, int(h == 7))
            value = signed((upper << h) | (value & ((1 << h) - 1)), width + h + 1)
        return value

    def reduction(self, values, width, topology="balanced_tree_growing_level_width"):
        values = list(values)
        if not values:
            raise ValueError("empty reduction")
        final_width = width + (len(values) - 1).bit_length()
        if topology.startswith("serial_"):
            acc = values[0]
            for k, value in enumerate(values[1:], 2):
                b = final_width if topology == "serial_fixed_final_width" else width + (k - 1).bit_length()
                acc = self.add_word(acc, value, b)
            return acc
        if topology != "balanced_tree_growing_level_width":
            raise ValueError(topology)
        level = 0
        while len(values) > 1:
            level += 1
            values = [self.add_word(values[k], values[k + 1], width + level)
                      if k + 1 < len(values) else values[k]
                      for k in range(0, len(values), 2)]
        return values[0]

    def full_segment(self, source, x, width, topology="balanced_tree_growing_level_width"):
        if len(source) != len(x):
            raise ValueError("segment shape")
        return self.reduction([self.product(a, b, width) for a, b in zip(source, x)], width + 8, topology)

    def mv_segment(self, source, x, width, B,
                   topology="balanced_tree_growing_level_width", unsigned_source=False):
        """MAJ3-only declared row-copy + signed-x partial-add lowering.

        x*bit(source) is constructed through healthy input-controlled copies;
        every declared binary-column reduction ADD is still faultable. Both
        source sign and x sign are reconstructed at their respective positions.
        Chunk merges and weighting are healthy external integer operations.
        """
        if len(source) != len(x) or not source or B < 1:
            raise ValueError("MVDRAM segment geometry")
        total = 0
        for first in range(0, len(source), B):
            u, v = source[first:first + B], x[first:first + B]
            for bit in range(width):
                partials = [xx if (ww >> bit) & 1 else 0 for ww, xx in zip(u, v)]
                value = self.reduction(partials, 8, topology)
                weight = -(1 << bit) if bit == width - 1 and not unsigned_source else 1 << bit
                total += weight * value
        return total


def feedback_materialization(received, decoded, widths):
    """The explicitly declared finite-word feedback closure, without clipping.

    This is separate from bounded decoding: a codeword correction that cannot
    be represented by the declared physical feedback words falls back to the
    complete raw tuple, and retains its decoder status for accounting.
    """
    received = tuple(received)
    if len(widths) != len(received):
        raise ValueError("feedback width geometry")
    candidate = tuple(decoded["published"])
    if decoded["status"] == "DUE":
        assert candidate == received
        return received, False
    unmaterializable = any(signed(value, b) != value for value, b in zip(candidate, widths))
    return (received if unmaterializable else candidate), unmaterializable


def binary_chunk_integer_reference(source, x, source_width):
    """MVDRAM definition: signed source decomposed BEFORE binary partial sums.

    Logical binary dot planes have unsigned output range0..B. A positive
    guard/sign bit is therefore part of the signed scratch ADD width.
    """
    if len(source) != len(x) or not source:
        raise ValueError("binary chunk geometry")
    partial_width = 1 + len(source).bit_length()
    reconstructed = 0
    for a in range(source_width):
        wa = -1 << a if a == source_width - 1 else 1 << a
        for b in range(8):
            xb = -128 if b == 7 else 1 << b
            values = []
            for u, v in zip(source, x):
                values.append(((u >> a) & 1) & ((v >> b) & 1))
            count = sum(values)
            assert 0 <= count <= len(source)
            assert signed(count, partial_width) == count
            reconstructed += wa * xb * count
    return reconstructed


def metric(output, gold):
    if len(output) != len(gold):
        raise ValueError("output/gold geometry")
    error = [a - b for a, b in zip(output, gold)]
    e, q = sum(v * v for v in error), sum(v * v for v in gold)
    return dict(error=error, squared_error=e, squared_norm=q,
                success1=(e == 0 if q == 0 else 10000 * e <= q),
                success2=(e == 0 if q == 0 else 2500 * e <= q),
                success3=(e == 0 if q == 0 else 10000 * e <= 9 * q), exact=e == 0)


def independent_numpy_gold(W_column_major, x, M, N):
    """Blocked int64 accumulation; avoids a full INT8-matrix->INT64 copy."""
    import numpy as np
    W = np.asarray(W_column_major, dtype=np.int8)
    x = np.asarray(x, dtype=np.int8)
    if W.size != M * N or x.size != N or N * 16384 >= 2 ** 63:
        raise ValueError("gold geometry/int64 bound")
    W = W.reshape(N, M)
    result = np.zeros(M, dtype=np.int64)
    for first in range(0, N, 128):
        result += W[first:first + 128].astype(np.int64).T @ x[first:first + 128].astype(np.int64)
    return result.tolist()


def fnv1a64(raw):
    value = 14695981039346656037
    for byte in memoryview(raw).cast("B"):
        value = ((value ^ int(byte)) * 1099511628211) & ((1 << 64) - 1)
    return format(value, "x")


def export_and_validate_gold(exporter, M, N, seeds, record, family="synthetic_fullrange"):
    """Input hash agreement is mandatory BEFORE the independent matrix product.

    The input-only C++ RNG is a specification reproduction, not an independent
    RNG algorithm test. Every gold coordinate is evaluated in blocked NumPy
    int64 arithmetic; exact bound N*16384 makes the sum order irrelevant.
    Original fixture matrices exist only inside TemporaryDirectory.
    """
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[key] = "1"
    import numpy as np
    W_seed = seeds["W"] if isinstance(seeds, dict) else seeds.W
    x_seed = seeds["x"] if isinstance(seeds, dict) else seeds.x
    expected_w = record.get("W_hash", record.get("fixture_W_hash"))
    expected_x = record.get("x_hash", record.get("fixture_x_hash"))
    if expected_w is None or expected_x is None:
        raise AssertionError("actual producer fixture hashes required")
    with tempfile.TemporaryDirectory(prefix="f31-gold-") as temp:
        prefix = Path(temp) / "fixture"
        completed = subprocess.run([str(exporter), str(M), str(N), str(W_seed), str(x_seed), str(prefix), family],
                                   check=True, text=True, capture_output=True, timeout=90)
        metadata = json.loads(completed.stdout)
        Wraw, xraw = Path(str(prefix) + ".W.bin").read_bytes(), Path(str(prefix) + ".x.bin").read_bytes()
        assert len(Wraw) == M * N and len(xraw) == N
        assert metadata["W_hash"] == expected_w == fnv1a64(Wraw)
        assert metadata["x_hash"] == expected_x == fnv1a64(xraw)
        W = np.frombuffer(Wraw, dtype=np.int8)
        x = np.frombuffer(xraw, dtype=np.int8)
        actual = independent_numpy_gold(W, x, M, N)
        assert actual == record["gold"], "actual producer gold differs from NumPy matrix product"
        return dict(status="PASS", M=M, N=N, coordinates=M, input_family=family,W_seed=W_seed, x_seed=x_seed,
                    W_hash=expected_w, x_hash=expected_x,
                    W_sha256=hashlib.sha256(Wraw).hexdigest(), x_sha256=hashlib.sha256(xraw).hexdigest(),
                    integer_abs_bound=N * 16384, matrix_copy="INT8 raw plus <=128-term INT64 block",
                    RNG_scope="declared population reproduction, not independent RNG verification")


def rank_gates():
    profiles = []
    for t, groups in ((1, (2, 4, 8, 16, 32, 64)), (2, (2, 4, 8, 16, 32, 64)), (3, (2, 4, 8))):
        for g in groups:
            h = parity_matrix(g, t)
            minors = 0
            # H=[K|-I]. All square K minors nonzero implies every 2t
            # H-column subset independent by expansion on identity columns.
            k = coefficients(g, t)
            for size in range(1, min(g, 2 * t) + 1):
                for rows in combinations(range(2 * t), size):
                    for columns in combinations(range(g), size):
                        assert rational_rank([[k[a][b] for b in columns] for a in rows]) == size
                        minors += 1
            supports = elimination_maps(g, t)
            expected = sum(comb(g + 2 * t, a) for a in range(1, t + 1))
            assert len(supports) == expected
            profiles.append(dict(g=g, t=t, all_square_data_minors=minors,
                                 all_supported_locations=expected, source_bits=role_widths(g, t)))
    return profiles


def decoder_cases(include_tails=True):
    """Deterministic actual-decoder workload; no random trials or gold input.

    Expected values are kept only in the validator and must never be sent to the
    production decoder command. Each used support is tested in both directions.
    """
    for t, groups in ((1, (2, 4, 8, 16, 32, 64)), (2, (2, 4, 8, 16, 32, 64)), (3, (2, 4, 8))):
        for parent in groups:
            actuals = {parent}
            if include_tails:
                actuals.update((1, min(3, parent - 1), parent - 1))
            for actual in sorted(actuals):
                original = encode(tuple((i * 37) % 257 - 128 for i in range(actual)), t, parent)
                spec = dict(parent_g=parent, g=actual, t=t)
                yield spec | dict(received=list(original)), decode(original, actual, t, parent)
                for support, _ in elimination_maps(actual, t, parent):
                    for sign in (-1, 1):
                        received = list(original)
                        for j, location in enumerate(support):
                            received[location] += sign * (2 ** (17 + j * 13) + 17 * j + 1)
                        yield spec | dict(received=received), dict(status="CORRECTED", published=original, changed=support)
                for shift in range(3):
                    received = list(original)
                    for j in range(t + 1):
                        received[(shift + j) % len(received)] += 43 * (j + 1) + shift
                    yield spec | dict(received=received), decode(received, actual, t, parent)
                alternative = encode((original[0] + 1,) + original[1:actual], t, parent)
                nonzero = [k for k, (a, b) in enumerate(zip(original, alternative)) if a != b]
                received = list(original)
                for location in nonzero[:t + 1]:
                    received[location] = alternative[location]
                result = decode(received, actual, t, parent)
                assert result["status"] == "CORRECTED" and result["published"] == alternative
                yield spec | dict(received=received), result
                yield spec | dict(received=list(alternative)), decode(alternative, actual, t, parent)


def field_cases():
    """Selected all-site product replays and ragged/multiwidth whole reductions."""
    for w, x in ((1, 1), (-128, -128), (127, -127), (-113, 71)):
        sites = [()] + [(i,) for i in range(253)]
        for fault_sites in sites:
            machine = LiteralRows(fault_sites)
            output = machine.full_segment([w], [x], 8)
            yield dict(kind="wx", coefficients=[w], x=[x], bits=8, fault_sites=list(fault_sites),
                       reduction="balanced_tree_growing_level_width"), dict(output=output, MAJ=machine.counts["MAJ"],
                                                                             injected=machine.counts["faults"])
    for width in (8, 11, 19, 42):
        for length in (2, 3, 4, 5, 8, 17):
            source = [signed(i * 197 - (1 << (width - 1)), width) for i in range(length)]
            x = [signed(i * 61 - 128, 8) for i in range(length)]
            for reduction in ("serial_fixed_final_width", "serial_growing_prefix_width",
                              "balanced_tree_growing_level_width"):
                base = LiteralRows()
                base.full_segment(source, x, width, reduction)
                n = base.counts["MAJ"]
                for sites in ((), (0,), (n // 2,), (n - 1,), (0, n // 2, n - 1)):
                    machine = LiteralRows(sites)
                    output = machine.full_segment(source, x, width, reduction)
                    yield dict(kind="wx", coefficients=source, x=x, bits=width,
                               fault_sites=list(sites), reduction=reduction), dict(output=output, MAJ=n,
                                                                                 injected=machine.counts["faults"])


def reduction_widths(n, leaf_width, reduction):
    """Hand-accounted executed ADD word sizes, including ragged carried nodes."""
    if reduction == "serial_fixed_final_width":
        return [leaf_width + (n - 1).bit_length()] * (n - 1)
    if reduction == "serial_growing_prefix_width":
        return [leaf_width + (k - 1).bit_length() for k in range(2, n + 1)]
    if reduction != "balanced_tree_growing_level_width":
        raise ValueError(reduction)
    nodes, widths = [1] * n, []
    while len(nodes) > 1:
        after = []
        for k in range(0, len(nodes), 2):
            if k + 1 == len(nodes):
                after.append(nodes[k])
            else:
                size = nodes[k] + nodes[k+1]
                widths.append(leaf_width + (size-1).bit_length())
                after.append(size)
        nodes = after
    return widths


def wx_field_counts(bits, n, reduction):
    widths = reduction_widths(n, bits + 8, reduction)
    # Each product:8 b-bit destructive ANDs,7 (b+1)-bit full-adders,
    # one extra (b+1)-bit NOT for the signed activation MSB, preserved source
    # b+8 initialization. One shared healthy zero row belongs to the field.
    return dict(MAJ=n*(29*bits+21)+3*sum(widths),
                COPY=n*(80*bits+56)+8*sum(widths),
                NOT=n*15*(bits+1)+2*sum(widths),
                INIT=1+n*(96*bits+86)+10*sum(widths)+len(widths))


def mv_field_cases():
    for width in (8, 13, 19):
        for length, B in ((1, 1), (3, 4), (4, 4), (5, 4), (17, 8)):
            source = [signed(i * 197 - (1 << (width - 1)), width) for i in range(length)]
            x = [signed(i * 61 - 128, 8) for i in range(length)]
            for reduction in ("serial_fixed_final_width", "serial_growing_prefix_width",
                              "balanced_tree_growing_level_width"):
                base = LiteralRows()
                base.mv_segment(source, x, width, B, reduction)
                n = base.counts["MAJ"]
                site_sets = [()] if not n else [(), (0,), (n // 2,), (n - 1,), (0, n // 2, n - 1)]
                for sites in site_sets:
                    machine = LiteralRows(sites)
                    output = machine.mv_segment(source, x, width, B, reduction)
                    yield dict(kind="mv", coefficients=source, x=x, bits=width, B=B,
                               fault_sites=list(sites), reduction=reduction), dict(output=output, MAJ=n,
                                                                                 injected=machine.counts["faults"])


def _single_cpu():
    import resource
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))


def validate_code_table(path):
    """Independently parse every table record and prove every selected inverse.

    Uses direct matrix multiplication, no generator determinant/cofactor code.
    Bounds include arbitrary finite-width faulty words at a full4096 prefix,
    not just clean values. This gate does not authorize larger TEC codes.
    """
    tokens = iter(map(int, Path(path).read_text().split()))
    profiles = []
    solver_count = 0
    max_intermediate = 0
    seen = set()
    while True:
        try:
            parent = next(tokens)
        except StopIteration:
            break
        t, g, r, count = (next(tokens) for _ in range(4))
        assert (t in (1, 2) and parent in (2, 4, 8, 16, 32, 64)) or (t == 3 and parent in (2, 4, 8))
        assert 1 <= g <= parent and r == 2 * t and (parent, t, g) not in seen
        seen.add((parent, t, g))
        K = tuple(tuple(next(tokens) for _ in range(g)) for _ in range(r))
        assert K == coefficients(g, t, parent)
        H = parity_matrix(g, t, parent)
        widths = role_widths(g, t, parent)
        assert max(b+20 for b in widths)<63, "native int64 physical fields require exact bound"
        # Source b + signed INT8 product + ceil(log2(full4096prefix)).
        bound = [1 << (b + 8 + 12 - 1) for b in widths]
        syndrome_bound = [sum(abs(K[a][j]) * bound[j] for j in range(g)) + bound[g+a]
                          for a in range(r)]
        if t == 1:
            for location in range(g+r):
                pivot = next(a for a in range(r) if H[a][location])
                error_bound = syndrome_bound[pivot] // abs(H[pivot][location]) + 1
                corrected_bound = bound[:]
                corrected_bound[location] += error_bound
                candidate_bounds = [sum(abs(H[a][j]) * corrected_bound[j] for j in range(g+r))
                                    for a in range(r)]
                comparison_bounds = [abs(H[a][location]) * error_bound for a in range(r)]
                max_intermediate = max(max_intermediate, *candidate_bounds, *comparison_bounds)
                assert max(candidate_bounds + comparison_bounds) < 2 ** 127
        supports = set()
        for _ in range(count):
            size = next(tokens)
            assert 1 <= size <= t
            support = tuple(next(tokens) for _ in range(size))
            pivots = tuple(next(tokens) for _ in range(size))
            d = next(tokens)
            adj = [[next(tokens) for _ in range(size)] for _ in range(size)]
            assert support == tuple(sorted(set(support))) and max(support) < g + r
            assert pivots == tuple(sorted(set(pivots))) and min(pivots) >= 0 and max(pivots) < r
            assert support not in supports and d
            assert abs(d)<2**127 and all(abs(x)<2**127 for row in adj for x in row)
            supports.add(support)
            for i in range(size):
                for j in range(size):
                    assert sum(H[pivots[i]][support[k]] * adj[k][j] for k in range(size)) == d * (i == j)
            error_bounds = []
            for i in range(size):
                numerator = sum(abs(adj[i][j]) * syndrome_bound[pivots[j]] for j in range(size))
                max_intermediate = max(max_intermediate, numerator)
                assert numerator < 2 ** 127
                error_bounds.append(numerator // abs(d) + 1)
            corrected_bound = bound[:]
            for location, error in zip(support, error_bounds):
                corrected_bound[location] += error
            recheck_bound = [sum(abs(H[a][j]) * corrected_bound[j] for j in range(g + r))
                             for a in range(r)]
            max_intermediate = max(max_intermediate, *recheck_bound)
            assert max(recheck_bound) < 2 ** 127
            solver_count += 1
        expected = set() if t == 1 else {s for size in range(1, t+1)
                                        for s in combinations(range(g+r), size)}
        assert supports == expected
        max_intermediate = max(max_intermediate, *syndrome_bound)
        assert max(syndrome_bound) < 2 ** 127
        profiles.append(dict(parent_g=parent, g=g, t=t, solver_count=count,
                             source_bits=widths))
    expected_profiles = {(parent, t, g) for t, groups in ((1, (2, 4, 8, 16, 32, 64)),
                                                        (2, (2, 4, 8, 16, 32, 64)),
                                                        (3, (2, 4, 8)))
                         for parent in groups for g in range(1, parent+1)}
    assert seen == expected_profiles
    return dict(status="PASS", profiles=profiles, code_profiles=len(profiles),
                solver_records=solver_count, signed128_intermediate_bound=max_intermediate,
                signed128_bits_required=1 + max_intermediate.bit_length(),
                arithmetic_scope="arbitrary finite-width faulty words at N4096; implemented codes only")


def _batch(binary, code_table, command, lines, timeout=180):
    completed = subprocess.run([str(binary), str(code_table), command],
                               input="\n".join(lines) + "\n", capture_output=True, text=True,
                               timeout=timeout, check=True, preexec_fn=_single_cpu)
    if completed.stderr:
        raise AssertionError("validation probe wrote stderr: " + completed.stderr[:1000])
    return [json.loads(line) for line in completed.stdout.splitlines()]


def validate_core(code_table, build_dir, out_dir):
    """Compile direct production probes and compare independent exact answers.

    This gate covers code, correction and primitive/field schedules. Whole-run
    checkpoint/gold/seed/resource gates are explicitly separate requirements.
    """
    started = time.monotonic()
    here = Path(__file__).resolve().parent
    build_dir, out_dir = Path(build_dir), Path(out_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    source_paths = (here / "independent.py", here / "probe.cpp", here.parent / "src/core.hpp",
                    here.parent / "src/wx.hpp", here.parent / "src/mvdram.hpp", here.parent / "src/mvdram_plane.hpp",
                    here.parent / "pilot/original_kernel.cpp", Path(code_table))
    frozen = {str(path.resolve()):hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths}
    binary = build_dir / "independent_probe"
    completed = subprocess.run(["g++", "-std=c++17", "-O2", str(here / "probe.cpp"), "-o", str(binary)],
                               capture_output=True, text=True, check=True, timeout=180, preexec_fn=_single_cpu)
    (out_dir / "probe_build.log").write_text(completed.stdout + completed.stderr)
    assert frozen == {str(path.resolve()):hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths},"source changed while probe compiled"
    reference_receipt = selftest()
    table_receipt = validate_code_table(code_table)
    code_lines = [f'{p["parent_g"]} {p["t"]} {p["g"]}' for p in table_receipt["profiles"]]
    loaded_codes = _batch(binary, code_table, "codes", code_lines)
    assert len(loaded_codes) == len(code_lines)
    for profile, loaded in zip(table_receipt["profiles"], loaded_codes):
        assert loaded["K"] == [list(row) for row in coefficients(profile["g"], profile["t"], profile["parent_g"])]
        assert loaded["source_bits"] == profile["source_bits"]
        assert loaded["solver_count"] == profile["solver_count"]
    cases = list(decoder_cases())
    lines = [" ".join(map(str, (spec["parent_g"], spec["t"], spec["g"], *spec["received"])))
             for spec, _ in cases]
    actuals = _batch(binary, code_table, "decode", lines)
    assert len(actuals) == len(cases)
    decoder_counts = Counter()
    for (spec, expected), actual in zip(cases, actuals):
        assert actual["status"] == expected["status"], (spec, expected, actual)
        assert tuple(actual["published"]) == expected["published"], (spec, expected, actual)
        assert set(actual["changed"]) == set(expected["changed"]), (spec, expected, actual)
        decoder_counts[actual["status"]] += 1
    closure = _batch(binary, code_table, "materialize", ["2 1 2 127 -1 127 -129 8 8 9 9"])[0]
    assert closure["status"] == "CORRECTED" and closure["published"] == [128, -1, 127, -129]
    assert closure["unmaterializable"] and closure["feedback"] == [127, -1, 127, -129]
    clean = _batch(binary, code_table, "clean_products", [], timeout=90)[0]
    assert clean["status"] == "PASS" and clean["cases"] == 65536
    fields = [(spec, expected) for spec, expected in field_cases() if spec["kind"] == "wx"]
    field_lines = []
    for spec, _ in fields:
        for scalar in (0, 1):
            field_lines.append(" ".join(map(str, (spec["bits"], len(spec["x"]), spec["reduction"], scalar,
                                                  len(spec["fault_sites"]), *spec["coefficients"],
                                                  *spec["x"], *spec["fault_sites"]))))
    field_actuals = _batch(binary, code_table, "wx", field_lines)
    assert len(field_actuals) == 2 * len(fields)
    for i, (spec, expected) in enumerate(fields):
        optimized, scalar = field_actuals[2*i:2*i+2]
        assert optimized == scalar, (spec, optimized, scalar)
        for key in ("output", "MAJ", "injected"):
            assert optimized[key] == expected[key], (spec, key, expected, optimized)
        for key, value in wx_field_counts(spec["bits"], len(spec["x"]), spec["reduction"]).items():
            assert optimized[key] == value, (spec, key, value, optimized)
    add_cases = []
    for width in (2, 4, 8, 19, 42, 62):
        a, b = -(1 << (width - 1)), (1 << (width - 1)) - 1
        for carry in (0, 1):
            for sites in ((), (0,), (3*width//2,), (3*width-1,), (0, 3*width-1)):
                reference = LiteralRows(sites)
                output = reference.add_word(a, b, width, carry)
                for scalar in (0, 1):
                    line = " ".join(map(str, (width, a, b, carry, scalar, len(sites), *sites)))
                    add_cases.append((line, output, width, len(sites)))
    add_actuals = _batch(binary, code_table, "add", [case[0] for case in add_cases])
    assert len(add_actuals) == len(add_cases)
    for actual, (_, expected, width, faults) in zip(add_actuals, add_cases):
        assert actual["output"] == expected and actual["injected"] == faults
        assert actual["MAJ"] == 3 * width and actual["COPY"] == 8 * width
        assert actual["NOT"] == 2 * width and actual["INIT"] == 10 * width + 1
    mv_cases = []
    for n in (1, 2, 3, 4, 5, 8, 17):
        values = [signed(k * 71 - 128, 8) if k % 3 else 0 for k in range(n)]
        for reduction in ("serial_fixed_final_width", "serial_growing_prefix_width",
                          "balanced_tree_growing_level_width"):
            base = LiteralRows();base.reduction(values, 8, reduction);count = base.counts["MAJ"]
            choices = [()] if not count else [(), (0,), (count//2,), (count-1,)]
            for sites in choices:
                reference = LiteralRows(sites)
                expected = reference.reduction(values, 8, reduction)
                for scalar in (0, 1):
                    line = " ".join(map(str, (n, reduction, scalar, len(sites), *values, *sites)))
                    mv_cases.append((line, expected, count, len(sites)))
    mv_actuals = _batch(binary, code_table, "mv_reduce", [case[0] for case in mv_cases])
    assert len(mv_actuals) == len(mv_cases)
    for actual, (_, expected, count, faults) in zip(mv_actuals, mv_cases):
        assert actual["output"] == expected and actual["MAJ"] == count and actual["injected"] == faults
    assert frozen == {str(path.resolve()):hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths},"source changed during core gate"
    receipt = dict(status="PASS", scope="production code/decoder/primitive and field gate; full-attempt gate separate",
                   reference=reference_receipt, code_table=table_receipt,
                   actual_decoder_cases=len(cases), decoder_outcomes=dict(decoder_counts),
                   actual_clean_products=65536, literal_wx_field_cases=len(fields),
                   scalar_optimized_wx_replays=len(field_actuals), literal_fulladder_replays=len(add_actuals),
                   literal_mv_reduction_replays=len(mv_actuals), actual_feedback_closure_controls=1,
                   binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                   source_sha256=frozen,
                   seconds=time.monotonic() - started)
    (out_dir / "core_validation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


def endpoint_attempt_reference(record, profile):
    """Whole actual p=0/1 replay from source W/x, never from evaluator gold.

    Gold is evaluated separately after producer replay. At p=1 every MAJ is
    faulty, including every carry dependency, later prefix and upper root.
    Decoder inputs are only the computed received tuples.
    """
    p = profile["p"]
    assert p in (0, 1)
    M, N, parent, t, L = (profile[k] for k in ("M", "N", "g", "t", "L"))
    architecture, reduction = profile["architecture"], profile["reduction"]
    B = profile.get("B", 128)
    fixture = record["fixture"]
    W, x = fixture["W_column_major"], fixture["x"]
    assert len(W) == M*N and len(x) == N
    assert fnv1a64(bytes(v & 255 for v in W)) == record["fixture_W_hash"]
    assert fnv1a64(bytes(v & 255 for v in x)) == record["fixture_x_hash"]
    outputs = {label:[0]*M for label in ("M0", "M1", "P0")}
    primitive = {label:Counter() for label in outputs}
    captures = {label:Counter() for label in outputs}
    expected_trace = []

    def add_count(counts, width):
        counts.update(MAJ=3*width, COPY=8*width, NOT=2*width, INIT=10*width+1)

    def captured(label, widths):
        captures[label]["capture_bits"] += sum(widths)
        captures[label]["capture_field_bytes"] += sum((b+7)//8 for b in widths)

    for first in range(0, M, parent):
        g = min(parent, M-first)
        bs = role_widths(g, t, parent)
        role_count = g + 2*t
        original = [LiteralRows(all_faults=p==1) for _ in range(role_count)]
        protected = [LiteralRows(all_faults=p==1) for _ in range(role_count)]
        raw_counts, protected_counts = [Counter() for _ in range(role_count)], [Counter() for _ in range(role_count)]
        raw_state, protected_state = (0,)*role_count, (0,)*role_count
        leaves = []

        def clean_interval(start, terms):
            return encode(tuple(sum(W[j*M+first+i]*x[j] for j in range(start,start+terms))
                                for i in range(g)), t, parent)

        def source_columns(start, terms):
            data = [[W[(start+k)*M+first+i] for k in range(terms)] for i in range(g)]
            return data + [[sum(c*data[i][k] for i,c in enumerate(row)) for k in range(terms)]
                           for row in coefficients(g,t,parent)]

        def field(machine, counts, source, xs, bits):
            if architecture == "mvdram_integer_reconstruct_then_decode":
                value = machine.mv_segment(source,xs,bits,B,reduction)
                for begin in range(0,len(source),B):
                    n = min(B,len(source)-begin)
                    widths = reduction_widths(n,8,reduction)
                    counts.update(MAJ=bits*3*sum(widths),COPY=bits*(8*n+8*sum(widths)),
                                  NOT=bits*2*sum(widths),INIT=bits*(8*n+10*sum(widths)+len(widths)))
                return value
            value = machine.full_segment(source,xs,bits,reduction)
            values=wx_field_counts(bits,len(xs),reduction)
            if profile.get("graph_version")=="canonical_full_tree_v1" and start:values["INIT"]-=1
            counts.update(values)
            return value

        def checkpoint(raw, widths, kind, start, terms, level, before=()):
            decoded = decode(raw,g,t,parent)
            if kind == "fresh_external":
                published, closed = decoded["published"], False
            else:
                published, closed = feedback_materialization(raw,decoded,widths)
                if decoded["status"] == "CORRECTED" and not closed:
                    for counts,b in zip(protected_counts,widths):
                        counts.update(COPY=b,INIT=b)
            clean = clean_interval(start,terms)
            expected_trace.append(dict(policy="P0",kind=kind,first=first,start=start,terms=terms,
                                       level=level,before=list(before),raw=list(raw),clean=list(clean),
                                       published=list(published),decoder_state={"PASS":0,"CORRECTED":1,"DUE":2}[decoded["status"]],
                                       unmaterializable=closed,widths=list(widths)))
            captured("M1",widths);captured("P0",widths)
            return tuple(published)

        for start in range(0,N,L):
            terms = min(L,N-start)
            source, xs = source_columns(start,terms), x[start:start+terms]
            raw = tuple(field(m,c,s,xs,b) for m,c,s,b in zip(original,raw_counts,source,bs))
            widths = [b+8+(terms-1).bit_length() for b in bs]
            if architecture in ("wx_tree_blocks_external_merge", "mvdram_integer_reconstruct_then_decode"):
                published = checkpoint(raw,widths,"fresh_external",start,terms,0)
                for i in range(g):
                    outputs["M0"][first+i] += raw[i]
                    outputs["M1"][first+i] += raw[i]
                    outputs["P0"][first+i] += published[i]
                if architecture == "wx_tree_blocks_external_merge":
                    captured("M0",widths[:g])
                else:
                    # Actual physicalB capture, independent of logicalL.
                    for offset in range(0,terms,B):
                        u = 8+(min(B,terms-offset)-1).bit_length()
                        for label,roles in (("M0",g),("M1",role_count),("P0",role_count)):
                            captures[label]["capture_bits"] += u*sum(bs[:roles])
                            captures[label]["capture_field_bytes"] += u*sum((b+7)//8 for b in bs[:roles])
                    # checkpoint() charged reconstructed-word capture, which
                    # is external; remove it because onlyB captures are physical.
                    for label in ("M1","P0"):
                        captures[label]["capture_bits"] -= sum(widths)
                        captures[label]["capture_field_bytes"] -= sum((b+7)//8 for b in widths)
                continue
            repaired = tuple(field(m,c,s,xs,b) for m,c,s,b in zip(protected,protected_counts,source,bs))
            if architecture == "wx_pud_prefix_feedback":
                end = start+terms
                before_raw = raw_state
                widths = [b+8+((N if reduction=="serial_fixed_final_width" else end)-1).bit_length() for b in bs]
                raw = tuple(m.add_word(a,b,w) for m,a,b,w in zip(original,raw_state,raw,widths))
                repaired = tuple(m.add_word(a,b,w) for m,a,b,w in zip(protected,protected_state,repaired,widths))
                for counts,w in zip(raw_counts,widths):add_count(counts,w)
                for counts,w in zip(protected_counts,widths):add_count(counts,w)
                before = protected_state
                raw_state = raw
                protected_state = checkpoint(repaired,widths,"prefix_feedback",0,end,0,before)
                expected_trace.append(dict(policy="M1",kind="prefix_feedback",first=first,start=0,terms=end,
                                           level=0,before=list(before_raw),raw=list(raw),clean=list(clean_interval(0,end)),
                                           published=list(raw),decoder_state=-1,unmaterializable=False,widths=widths))
            elif architecture == "wx_pud_hierarchical_checked_tree":
                expected_trace.append(dict(policy="M1",kind="checked_leaf",first=first,start=start,terms=terms,
                                           level=0,before=[],raw=list(raw),clean=list(clean_interval(start,terms)),
                                           published=list(raw),decoder_state=-1,unmaterializable=False,widths=widths))
                published = checkpoint(repaired,widths,"checked_leaf",start,terms,0)
                leaves.append(dict(raw=raw,published=published,start=start,terms=terms,level=0))
            else:
                raise ValueError("unavailable architecture reference")
        if architecture == "wx_pud_hierarchical_checked_tree":
            nodes = leaves
            while len(nodes)>1:
                after = []
                for k in range(0,len(nodes),2):
                    if k+1 == len(nodes):
                        after.append(nodes[k]);continue
                    a,b=nodes[k:k+2]
                    terms=a["terms"]+b["terms"];level=max(a["level"],b["level"])+1
                    widths=[bit+8+(terms-1).bit_length() for bit in bs]
                    raw=tuple(m.add_word(u,v,w) for m,u,v,w in zip(original,a["raw"],b["raw"],widths))
                    received=tuple(m.add_word(u,v,w) for m,u,v,w in zip(protected,a["published"],b["published"],widths))
                    for counts,w in zip(raw_counts,widths):add_count(counts,w)
                    for counts,w in zip(protected_counts,widths):add_count(counts,w)
                    expected_trace.append(dict(policy="M1",kind="checked_upper_root",first=first,start=a["start"],terms=terms,
                                               level=level,before=list(a["raw"]+b["raw"]),raw=list(raw),
                                               clean=list(clean_interval(a["start"],terms)),published=list(raw),
                                               decoder_state=-1,unmaterializable=False,widths=widths))
                    published=checkpoint(received,widths,"checked_upper_root",a["start"],terms,level,a["published"]+b["published"])
                    after.append(dict(raw=raw,published=published,start=a["start"],terms=terms,level=level))
                nodes=after
            raw_state,protected_state=nodes[0]["raw"],nodes[0]["published"]
        if architecture in ("wx_pud_prefix_feedback","wx_pud_hierarchical_checked_tree"):
            for i in range(g):
                outputs["M0"][first+i]=raw_state[i];outputs["M1"][first+i]=raw_state[i]
                outputs["P0"][first+i]=protected_state[i]
            captured("M0",[b+8+(N-1).bit_length() for b in bs[:g]])
        else:
            protected_counts=raw_counts
        for role in range(role_count):
            primitive["M1"].update(raw_counts[role]);primitive["P0"].update(protected_counts[role])
            assert original[role].counts["MAJ"] == raw_counts[role]["MAJ"]
            if role<g:primitive["M0"].update(raw_counts[role])
    assert outputs == record["outputs"], "whole endpoint producer/decoder replay differs"
    assert independent_numpy_gold(W,x,M,N) == record["gold"]
    assert len(expected_trace) == len(record["trace"])
    for expected,actual in zip(expected_trace,record["trace"]):
        assert expected == actual, (expected,actual)
    for label in outputs:
        for key,value in primitive[label].items():
            assert record["policy_costs"][label].get(key,0) == value,(label,key,value,record["policy_costs"][label])
        for key,value in captures[label].items():
            assert record["policy_costs"][label].get(key,0) == value,(label,key,value,record["policy_costs"][label])
        assert record["counters"][label].get("faults",0) == (primitive[label]["MAJ"] if p==1 else 0)
    return dict(status="PASS",checkpoints=len(expected_trace),
                DUE=sum(c["decoder_state"]==2 for c in expected_trace if c["policy"]=="P0"),
                unmaterializable=sum(c["unmaterializable"] for c in expected_trace),
                exact_all_policies=all(v==record["gold"] for v in outputs.values()))


def validate_trial_decoder(record, profile):
    """Actual received tuples independently decoded without production helpers."""
    M,N,parent,t=(profile[k] for k in ("M","N","g","t"))
    seen_prefix={};output={label:[0]*M for label in ("M0","M1","P0")}
    expected_counters=Counter();expected_costs=Counter();published_nodes={}
    due=corrected=unmaterializable=0
    for c in record["trace"]:
        if c["policy"] != "P0":
            continue
        g=min(parent,M-c["first"])
        d=decode(c["raw"],g,t,parent)
        assert c["decoder_state"] == {"PASS":0,"CORRECTED":1,"DUE":2}[d["status"]]
        external=c["kind"]=="fresh_external" or c["kind"].startswith("mvdram_plane_h")
        published,unclosed=(d["published"],False) if external else feedback_materialization(c["raw"],d,c["widths"])
        assert tuple(c["published"]) == tuple(published) and c["unmaterializable"] == unclosed
        due+=d["status"]=="DUE";corrected+=d["status"]=="CORRECTED";unmaterializable+=unclosed
        expected_counters["tuples"]+=1
        expected_counters["decoder_DUE"]+=d["status"]=="DUE"
        expected_counters["decoder_CORRECTED"]+=d["status"]=="CORRECTED"
        expected_counters["alarm_calls"]+=d["status"]!="PASS"
        expected_counters["changed_fields"]+=len(d["changed"])
        expected_counters["wrong_accepted"]+=d["status"]!="DUE" and tuple(d["published"])!=tuple(c["clean"])
        expected_counters["miscorrected"]+=d["status"]=="CORRECTED" and tuple(d["published"])!=tuple(c["clean"])
        expected_counters["exact_restored_tuples"]+=tuple(d["published"])==tuple(c["clean"])
        expected_counters["Q_data"]+=sum(a!=b for a,b in zip(c["raw"][:g],c["clean"][:g]))
        expected_counters["Q_check"]+=sum(a!=b for a,b in zip(c["raw"][g:],c["clean"][g:]))
        expected_costs["normal_verification_terms"]+=g*2*t
        expected_costs["postrepair_verification_terms"]+=g*2*t*(d["status"]=="CORRECTED")
        if not external:
            expected_counters["feedback_unmaterializable"]+=unclosed
            expected_counters["physical_raw_fallbacks"]+=d["status"]=="DUE" or unclosed
            expected_counters["published_wrong_tuples"]+=tuple(published)!=tuple(c["clean"])
            if d["status"]=="CORRECTED" and not unclosed:
                expected_counters["full_tuple_feedbacks"]+=1
                expected_costs["feedback_bits"]+=sum(c["widths"])
                expected_costs["feedback_field_bytes"]+=sum((b+7)//8 for b in c["widths"])
        if d["status"]=="DUE" or unclosed:
            assert c["published"]==c["raw"],"partial tuple mutation on raw fallback"
        if c["kind"]=="prefix_feedback":
            assert c["before"]==seen_prefix.get(c["first"],[0]*(g+2*t))
            seen_prefix[c["first"]]=c["published"]
        if c["kind"]=="checked_upper_root":
            children=[(start,terms,values) for (first,start,terms),values in published_nodes.items()
                      if first==c["first"] and start>=c["start"] and start+terms<=c["start"]+c["terms"]]
            found=False
            for a,na,va in children:
                for b,nb,vb in children:
                    if a==c["start"] and b==a+na and na+nb==c["terms"] and va+vb==c["before"]:
                        found=True
            assert found,"upper merge did not use both original complete child states"
        if c["kind"] in ("checked_leaf","checked_upper_root"):
            published_nodes[c["first"],c["start"],c["terms"]]=c["published"]
        if external:
            weight=(-128 if c["level"]==7 else 1<<c["level"]) if c["kind"].startswith("mvdram_plane_h") else 1
            for i in range(g):output["P0"][c["first"]+i]+=weight*published[i]
        elif c["start"]==0 and c["terms"]==N:
            for i in range(g):output["P0"][c["first"]+i]=published[i]
    assert output["P0"] == record["outputs"]["P0"]
    for key,value in expected_counters.items():
        assert record["counters"]["P0"].get(key,0)==value,(key,value,record["counters"]["P0"])
    for key,value in expected_costs.items():
        assert record["policy_costs"]["P0"].get(key,0)==value,(key,value,record["policy_costs"]["P0"])
    for first in range(0,M,parent):
        cp=[c for c in record["trace"] if c["policy"]=="P0" and c["first"]==first]
        if profile["architecture"]=="wx_pud_prefix_feedback":
            assert cp[-1]["terms"]==N
            assert len(cp)==(N+profile["L"]-1)//profile["L"]
        if profile["architecture"]=="wx_pud_hierarchical_checked_tree":
            assert cp[-1]["start"]==0 and cp[-1]["terms"]==N,"root was not checked"
    return dict(checkpoints=len(record["trace"]),DUE=due,CORRECTED=corrected,
                unmaterializable=unmaterializable,diverged=record["outputs"]["M1"]!=record["outputs"]["P0"])


def _run_line(profile, scalar, seeds=(1,2,3,4)):
    return " ".join(map(str,(profile["architecture"],profile["reduction"],profile["M"],profile["N"],
                             profile["g"],profile["L"],profile.get("B",4),profile["t"],profile["p"],scalar,
                             profile.get("input_family","synthetic_fullrange"),*seeds)))


def validate_attempts(code_table, probe_binary, out_dir):
    """Bounded real production calls: endpoints, tails, feedback, full gold.

    These deterministic validation controls are excluded from every MC sample
    and confirmation denominator. No selection depends on their numerical
    quality. Both stateful policies execute their own actual operands.
    """
    started=time.monotonic();out_dir=Path(out_dir);out_dir.mkdir(parents=True,exist_ok=True)
    architectures=("wx_tree_blocks_external_merge","mvdram_integer_reconstruct_then_decode",
                   "wx_pud_prefix_feedback","wx_pud_hierarchical_checked_tree")
    reductions=("serial_fixed_final_width","serial_growing_prefix_width","balanced_tree_growing_level_width")
    base=dict(M=5,N=17,g=4,L=4,B=4,t=1,input_family="synthetic_fullrange")
    profiles=[]
    for architecture in architectures:
        for reduction in reductions:
            for p in (0,1):profiles.append(base|dict(architecture=architecture,reduction=reduction,p=p))
        for g in (2,4,8,64):
            for p in (0,1):
                profiles.append(base|dict(architecture=architecture,reduction=reductions[2],M=g+1,N=5,g=g,
                                         t=1 if g==64 else 3,p=p))
        for family in ("zero_output","synthetic_narrow_signed","positive","cancellation","near_zero_output"):
            for N in ((16,17) if family in ("cancellation","near_zero_output") else (17,)):
                profiles.append(base|dict(architecture=architecture,reduction=reductions[2],p=0,input_family=family,N=N))
    lines=[_run_line(profile,scalar) for profile in profiles for scalar in (0,1)]
    records=_batch(probe_binary,code_table,"run",lines,timeout=180)
    assert len(records)==len(lines)
    controls=[]
    for i,profile in enumerate(profiles):
        optimized,scalar=records[2*i:2*i+2]
        assert optimized==scalar,(profile,"scalar/optimized whole-attempt mismatch")
        r=endpoint_attempt_reference(optimized,profile)
        validate_trial_decoder(optimized,profile)
        if profile["p"]==0:assert r["exact_all_policies"]
        if profile["input_family"] in ("zero_output","cancellation"):
            assert not any(optimized["gold"])
        controls.append(dict(profile=profile,**r))
    # Frozen random validation controls exercise the actual feedback histories
    # when corrections and DUE coexist. Per-checkpoint RREF, raw fallback and
    # complete final coverage are checked; no random-sampler independence is
    # inferred from comparing scalar and optimized evaluations.
    noisy=[]
    for architecture in architectures:
        for p in (.0003,.001,.01):
            for seed in (3,19):
                noisy.append((base|dict(architecture=architecture,reduction=reductions[2],p=p),(1,2,seed,seed+1)))
    lines=[_run_line(profile,scalar,seeds) for profile,seeds in noisy for scalar in (0,1)]
    actuals=_batch(probe_binary,code_table,"run",lines,timeout=120)
    assert len(actuals)==len(lines)
    noisy_controls=[]
    for i,(profile,seeds) in enumerate(noisy):
        actual,scalar=actuals[2*i:2*i+2]
        assert actual==scalar,(profile,seeds,"random-mask scalar/optimized mismatch")
        checked=validate_trial_decoder(actual,profile)
        assert independent_numpy_gold(actual["fixture"]["W_column_major"],actual["fixture"]["x"],profile["M"],profile["N"])==actual["gold"]
        # Execute a separately instantiated natural-width t=0 companion, not
        # just an alias of the protected producer's saved data output.
        companion=_batch(probe_binary,code_table,"run",[_run_line(profile|dict(t=0),0,seeds)])[0]
        assert companion["outputs"]["M0"]==actual["outputs"]["M0"]==actual["outputs"]["M1"]
        assert companion["policy_costs"]["M0"]==actual["policy_costs"]["M0"]
        assert companion["fault_stream_hashes"]["M0"]==actual["fault_stream_hashes"]["M0"]
        noisy_controls.append(dict(profile=profile,seeds=seeds,**checked))
    stateful=[c for c in noisy_controls if c["profile"]["architecture"] in architectures[2:]]
    assert any(c["diverged"] for c in stateful),"no actual stateful trajectory divergence control"
    assert any(c["DUE"] for c in stateful),"no actual stateful DUE control"
    receipt=dict(status="PASS",scope="actual production end-to-end functional controls, excluded from MC",
                 endpoint_profiles=len(profiles),endpoint_actual_executions=2*len(profiles),
                 endpoint_checkpoints=sum(c["checkpoints"] for c in controls),
                 literal_full_attempt_controls=controls,random_mask_profiles=len(noisy_controls),
                 random_scalar_optimized_actual_executions=2*len(noisy_controls),
                 independently_instantiated_M0_controls=len(noisy_controls),
                 random_mask_decoder_checkpoints=sum(c["checkpoints"] for c in noisy_controls),
                 stateful_diverged_controls=sum(c["diverged"] for c in stateful),
                 stateful_DUE_controls=sum(bool(c["DUE"]) for c in stateful),
                 random_mask_controls=noisy_controls,seconds=time.monotonic()-started,
                 independent_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 probe_binary_sha256=hashlib.sha256(Path(probe_binary).read_bytes()).hexdigest())
    (out_dir/"attempt_validation.json").write_text(json.dumps(receipt,indent=2)+"\n")
    return receipt


def plane_source_widths(g,t,parent):
    return [1]*g + [signed_bits(sum(min(0,c) for c in row),sum(max(0,c) for c in row))
                    for row in coefficients(g,t,parent)]


def _mv_counts(bits,n,B,reduction):
    result=Counter()
    for first in range(0,n,B):
        size=min(B,n-first);widths=reduction_widths(size,8,reduction)
        result.update(MAJ=bits*3*sum(widths),COPY=bits*(8*size+8*sum(widths)),
                      NOT=bits*2*sum(widths),INIT=bits*(8*size+10*sum(widths)+len(widths)))
    return result


def endpoint_plane_reference(record,profile):
    M,N,parent,t,L,B=(profile[k] for k in ("M","N","g","t","L","B"))
    reduction=profile["reduction"];p=profile["p"];assert p in (0,1)
    W,x=record["fixture"]["W_column_major"],record["fixture"]["x"]
    expected={label:[0]*M for label in ("M0","M1","P0")}
    counts={label:Counter() for label in expected};capture={label:Counter() for label in expected};trace=[]
    for first in range(0,M,parent):
        g=min(parent,M-first);bs=plane_source_widths(g,t,parent)
        for start in range(0,N,L):
            terms=min(L,N-start);xs=x[start:start+terms]
            for i in range(g):
                source=[W[k*M+first+i] for k in range(start,start+terms)]
                engine=LiteralRows(all_faults=p==1)
                expected["M0"][first+i]+=engine.mv_segment(source,xs,8,B,reduction)
                counts["M0"].update(_mv_counts(8,terms,B,reduction))
                for offset in range(0,terms,B):
                    u=8+(min(B,terms-offset)-1).bit_length()
                    capture["M0"]["capture_bits"]+=8*u;capture["M0"]["capture_field_bytes"]+=u
            for h in range(8):
                data=[[((W[k*M+first+i]&255)>>h)&1 for k in range(start,start+terms)] for i in range(g)]
                source=data+[[sum(c*data[i][k] for i,c in enumerate(row)) for k in range(terms)]
                             for row in coefficients(g,t,parent)]
                raw=[]
                for role,(values,b) in enumerate(zip(source,bs)):
                    machine=LiteralRows(all_faults=p==1)
                    raw.append(machine.mv_segment(values,xs,b,B,reduction,unsigned_source=role<g))
                    for label in ("M1","P0"):
                        counts[label].update(_mv_counts(b,terms,B,reduction))
                        for offset in range(0,terms,B):
                            u=8+(min(B,terms-offset)-1).bit_length()
                            capture[label]["capture_bits"]+=b*u
                            capture[label]["capture_field_bytes"]+=((b+7)//8)*u
                clean=encode(tuple(sum(a*b for a,b in zip(values,xs)) for values in data),t,parent)
                d=decode(raw,g,t,parent);widths=[(8 if i<g else b+8)+(terms-1).bit_length() for i,b in enumerate(bs)]
                trace.append(dict(policy="P0",kind=f"mvdram_plane_h{h}",first=first,start=start,terms=terms,
                                  level=h,before=[],raw=raw,clean=list(clean),published=list(d["published"]),
                                  decoder_state={"PASS":0,"CORRECTED":1,"DUE":2}[d["status"]],
                                  unmaterializable=False,widths=widths))
                weight=-128 if h==7 else 1<<h
                for i in range(g):
                    expected["M1"][first+i]+=weight*raw[i]
                    expected["P0"][first+i]+=weight*d["published"][i]
    assert expected==record["outputs"],(profile,"plane endpoint final output mismatch")
    assert trace==record["trace"],(profile,"plane endpoint raw/check/source-width mismatch")
    assert expected["M0"]==expected["M1"]
    assert independent_numpy_gold(W,x,M,N)==record["gold"]
    for label in expected:
        for key,value in (counts[label]+capture[label]).items():
            assert record["policy_costs"][label].get(key,0)==value,(label,key,value,record["policy_costs"][label])
        assert record["counters"][label].get("faults",0)==(counts[label]["MAJ"] if p==1 else 0)
    return dict(checkpoints=len(trace),DUE=sum(c["decoder_state"]==2 for c in trace))


def validate_plane(code_table,probe_binary,out_dir):
    started=time.monotonic();out_dir=Path(out_dir);out_dir.mkdir(parents=True,exist_ok=True)
    architecture="mvdram_plane_encode_then_decode";reductions=("serial_fixed_final_width","serial_growing_prefix_width","balanced_tree_growing_level_width")
    base=dict(architecture=architecture,M=5,N=17,g=4,L=8,B=4,t=1,input_family="synthetic_fullrange")
    profiles=[base|dict(reduction=reduction,p=p,t=t) for reduction in reductions for p in (0,1) for t in (1,3)]
    profiles += [base|dict(reduction=reductions[2],p=p,g=g,M=g+1,N=5,t=t,L=4)
                 for g,t in ((2,3),(8,3),(64,1)) for p in (0,1)]
    profiles += [base|dict(reduction=reductions[2],p=0,input_family=family)
                 for family in ("zero_output","cancellation","near_zero_output","synthetic_narrow_signed")]
    lines=[_run_line(profile,scalar) for profile in profiles for scalar in (0,1)]
    actuals=_batch(probe_binary,code_table,"run",lines,timeout=150)
    assert len(actuals)==len(lines)
    controls=[]
    for i,profile in enumerate(profiles):
        actual,scalar=actuals[2*i:2*i+2];assert actual==scalar
        result=endpoint_plane_reference(actual,profile);validate_trial_decoder(actual,profile)
        if not profile["p"]:assert all(v==actual["gold"] for v in actual["outputs"].values())
        assert actual["fault_stream_hashes"]["M0"]["data"]==actual["fault_stream_hashes"]["M1"]["data"]
        controls.append(dict(profile=profile,**result))
    noisy=[]
    for p in (.0003,.001,.01):
        for t in (1,3):
            profile=base|dict(reduction=reductions[2],p=p,t=t)
            actual,scalar=_batch(probe_binary,code_table,"run",[_run_line(profile,scalar) for scalar in (0,1)])
            assert actual==scalar;checked=validate_trial_decoder(actual,profile)
            plain=_batch(probe_binary,code_table,"run",[_run_line(profile|dict(t=0),0)])[0]
            assert plain["outputs"]["M0"]==actual["outputs"]["M0"]==actual["outputs"]["M1"]
            assert plain["policy_costs"]["M0"]==actual["policy_costs"]["M0"]
            assert plain["fault_stream_hashes"]["M0"]==actual["fault_stream_hashes"]["M0"]
            noisy.append(dict(profile=profile,**checked))
    receipt=dict(status="PASS",scope="actual original-plane R_h=K*W_h; no bit_h(KW) substitution",
                 endpoint_profiles=len(profiles),scalar_optimized_actual_executions=2*len(profiles),
                 literal_checkpoints=sum(c["checkpoints"] for c in controls),endpoint_controls=controls,
                 random_mask_controls=noisy,independently_instantiated_M0_controls=len(noisy),
                 carry_counterexample=dict(original_data=[127,127],integer_check=254,integer_check_bit0=0,plane_check0=2),
                 unsigned_data_source_width=1,secondary_physical_packing="MODEL separate-plane/role rounded fields; not native validated",
                 seconds=time.monotonic()-started,independent_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 plane_source_sha256=hashlib.sha256((Path(__file__).resolve().parents[1]/"src/mvdram_plane.hpp").read_bytes()).hexdigest())
    (out_dir/"plane_validation.json").write_text(json.dumps(receipt,indent=2)+"\n")
    return receipt


def selftest():
    started = time.monotonic()
    profiles = rank_gates()
    supported = due = outside_aliases = 0
    for p in profiles:
        g, t = p["g"], p["t"]
        original = encode(tuple((i * 37) % 257 - 128 for i in range(g)), t)
        assert decode(original, g, t)["status"] == "PASS"
        for support, _ in elimination_maps(g, t):
            for sign in (-1, 1):
                received = list(original)
                for j, location in enumerate(support):
                    received[location] += sign * (2 ** (17 + j * 13) + 17 * j + 1)
                copy_before = tuple(received)
                result = decode(received, g, t)
                assert tuple(received) == copy_before
                assert result["status"] == "CORRECTED" and result["published"] == original
                assert set(result["changed"]) == set(support)
                supported += 1
        # A weight2t+1 codeword permits a deterministic >t-error miscorrection:
        # move t+1 coordinates toward it, leaving only t from that codeword.
        alternative = encode((original[0] + 1,) + original[1:g], t)
        changed = [k for k, (a, b) in enumerate(zip(original, alternative)) if a != b]
        assert len(changed) == 2 * t + 1
        alias = list(original)
        for location in changed[:t + 1]:
            alias[location] = alternative[location]
        result = decode(alias, g, t)
        assert result["status"] == "CORRECTED" and result["published"] == alternative
        assert decode(alternative, g, t)["status"] == "PASS"
        outside_aliases += 1
        # Errors outside radius may produce DUE or another codeword; neither is
        # claimed as guaranteed detection. Whole tuples remain raw on DUE.
        for shift in range(8):
            received = list(original)
            for j in range(t + 1):
                received[(shift + j) % len(received)] += (j + 1) * 43 + shift
            before = tuple(received)
            result = decode(received, g, t)
            assert tuple(received) == before
            if result["status"] == "DUE":
                assert result["published"] == before and result["changed"] == ()
                due += 1
            elif result["published"] != original:
                outside_aliases += 1
                assert not any(syndrome(result["published"], g, t))
    tail_supported = 0
    for p in profiles:
        parent_g, t = p["g"], p["t"]
        for actual in sorted({1, min(3, parent_g - 1), parent_g - 1}):
            original = encode(tuple(i * 23 - 19 for i in range(actual)), t, parent_g)
            for support, _ in elimination_maps(actual, t, parent_g):
                received = list(original)
                for j, location in enumerate(support):
                    received[location] -= 2 ** (13 + 7 * j) + j
                result = decode(received, actual, t, parent_g)
                assert result["status"] == "CORRECTED" and result["published"] == original
                tail_supported += 1
    and_cases = add_cases = product_cases = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                for fault in (False, True):
                    machine = LiteralRows((0,) if fault else ())
                    cells = [machine.put(x) for x in (a, b, c)]
                    machine.majority(*cells)
                    expected = sorted((a, b, c))[1] ^ fault
                    assert all(machine.rows[row] == expected for row in cells)
                    and_cases += 1
    for width in (2, 3, 4):
        for a in range(-(1 << (width - 1)), 1 << (width - 1)):
            for b in range(-(1 << (width - 1)), 1 << (width - 1)):
                for carry in (0, 1):
                    machine = LiteralRows()
                    assert machine.add_word(a, b, width, carry) == signed(a + b + carry, width)
                    assert machine.counts["MAJ"] == 3 * width
                    add_cases += 1
    for width in (8, 11, 13, 17, 42):
        for w in (-(1 << (width - 1)), -1, 0, 1, (1 << (width - 1)) - 1):
            for x in (-128, -127, -1, 0, 1, 2, 127):
                machine = LiteralRows()
                assert machine.product(w, x, width) == w * x
                assert machine.counts["MAJ"] == 29 * width + 21
                product_cases += 1
    for length in (1, 2, 3, 4, 5, 8, 17):
        for topology in ("serial_fixed_final_width", "serial_growing_prefix_width",
                         "balanced_tree_growing_level_width"):
            values = [(-1) ** i * (127 - i) for i in range(length)]
            assert LiteralRows().reduction(values, 8, topology) == sum(values)
        for width in (8, 13, 19):
            source = [signed((i * 193) ^ 719, width) for i in range(length)]
            x = [signed(i * 71 - 128, 8) for i in range(length)]
            assert binary_chunk_integer_reference(source, x, width) == sum(a*b for a,b in zip(source,x))
            assert LiteralRows().mv_segment(source, x, width, 4) == sum(a*b for a,b in zip(source,x))
    closure_raw = (127, -1, 127, -129)
    closure_decode = decode(closure_raw, 2, 1)
    assert closure_decode["status"] == "CORRECTED" and closure_decode["published"][0] == 128
    feedback, rejected = feedback_materialization(closure_raw, closure_decode, (8, 8, 9, 9))
    assert rejected and feedback == closure_raw
    assert feedback_materialization(closure_raw, dict(status="DUE", published=closure_raw), (8, 8, 9, 9)) == (closure_raw, False)
    assert metric((10 ** 100, -10 ** 100), (0, 0))["success1"] is False
    assert metric((0, 0), (0, 0))["success3"] is True
    assert metric((0,), (100,))["success3"] is False
    assert metric((99,), (100,))["success1"] is True
    # Signed planes must represent integer K*W, not K applied separately to W's
    # bits: carries make those checks differ even when both are valid codes.
    data = (127, 127)
    integer_R = encode(data, 1)[2:]
    encoded_planes = [encode(tuple((x >> h) & 1 for x in data), 1)[2:]
                      for h in range(8)]
    assert any(((integer_R[0] >> h) & 1) != encoded_planes[h][0] for h in range(8))
    for g in (2, 4, 8, 16, 32, 64):
        for t in (1, 3):
            ranges = role_ranges(g, t)
            bits = role_widths(g, t)
            for (lo, hi), b in zip(ranges, bits):
                assert signed(lo, b) == lo and signed(hi, b) == hi
                if b > 1:
                    assert lo < -(1 << (b - 2)) or hi >= 1 << (b - 2)
    g64 = role_widths(64, 3)
    assert max(g64) == 42 and max(g64) + 8 + 12 == 62
    return dict(status="PASS", scope="independent reference selftest; actual backend not exercised",
                code_profiles=profiles, supported_corrections=supported, raw_DUE_controls=due,
                tail_supported_corrections=tail_supported,
                outside_radius_aliases=outside_aliases, destructive_majority_cases=and_cases,
                clean_fulladder_cases=add_cases, clean_signed_product_cases=product_cases,
                large_TEC_runtime="UNAVAILABLE until production arithmetic/decoder gates pass",
                seconds=time.monotonic() - started,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.selftest:
        parser.error("--selftest required; actual backend bridge is a separate gate")
    receipt = selftest()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
