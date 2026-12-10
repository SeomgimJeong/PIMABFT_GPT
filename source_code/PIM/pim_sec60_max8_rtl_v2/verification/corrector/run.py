#!/usr/bin/env python3
"""Direct corrector regression, independent of sorted tables and Bezout RTL.

Expected answers enumerate all sixty logical columns using Fraction. Inputs
include legal-domain syndrome extremes and random backpressure in the HDL TB.
Only the authoritative logical anchor list is shared with the implementation.
"""
from fractions import Fraction
import argparse
import csv
import hashlib
import json
from math import gcd
from pathlib import Path
import random
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
I32_MIN, I32_MAX = -(1 << 31), (1 << 31) - 1
S0_MAX, S1_MAX = 471 << 31, 477 << 31


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20261110)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--legacy-rtl", type=Path,
                        default=ROOT.with_name("pim_sec60_max8_rtl") / "rtl/sec60_corrector.sv")
    args = parser.parse_args()
    sources = [ROOT / "rtl/sec60_corrector.sv", ROOT / "generated/sec60_coeffs.vh",
               ROOT / "coefficients.json", Path(__file__).resolve(),
               Path(__file__).with_name("tb_corrector.sv")]
    source_hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in sources}
    anchors = json.loads((ROOT / "coefficients.json").read_text())["anchors"]
    def power2(value):
        return value in (1, 2, 4, 8)
    assert all(gcd(a, b) == 1 and (power2(a) or power2(b)) for a, b in anchors)
    columns = [(a, sign * b) for a, b in anchors for sign in (1, -1)]
    rng = random.Random(args.seed)
    cases = [(0, 0, 0)]
    for extent0 in (-S0_MAX, -1, 1, S0_MAX):
        cases.append((extent0, 0, I32_MIN))
    for extent1 in (-S1_MAX, -1, 1, S1_MAX):
        cases.append((0, extent1, I32_MAX))
    for a, b in columns:
        # Both raw and original extremes, including errors ±(2^32-1).
        for original in (I32_MIN, 0, I32_MAX):
            for raw in (I32_MIN, 0, I32_MAX):
                error = raw - original
                cases.append((a * error, b * error, raw))
        # Exact boundary candidates whose patches are one beyond signed32.
        cases += [(a, b, I32_MIN), (-a, -b, I32_MAX)]
        limit = min(S0_MAX // a, S1_MAX // abs(b))
        for error in (-limit, -(1 << 32), -1, 1, 1 << 32, limit):
            cases.append((a * error, b * error, rng.randint(I32_MIN, I32_MAX)))
        for _ in range(20):
            raw, original = (rng.randint(I32_MIN, I32_MAX) for _ in range(2))
            error = raw - original
            cases.append((a * error, b * error, raw))
    # Exhaust a small integer square, including near-miss rational directions.
    cases += [(s0, s1, rng.randint(I32_MIN, I32_MAX))
              for s0 in range(-32, 33) for s1 in range(-32, 33)]
    cases += [(rng.randint(-S0_MAX, S0_MAX), rng.randint(-S1_MAX, S1_MAX),
               rng.randint(I32_MIN, I32_MAX)) for _ in range(5000)]
    original_count = len(cases)
    assert original_count == 11454
    targeted_exact = targeted_remainders = 0
    for a, b in columns:
        # Exact negative/positive divisions, including all negative-b columns.
        for error in range(-17, 18):
            if error:
                for raw in (I32_MIN, -1, 0, 1, I32_MAX):
                    cases.append((a * error, b * error, raw))
                    targeted_exact += 1
        use_s0 = power2(a)
        divisor = a if use_s0 else abs(b)
        limit = min(S0_MAX // a, S1_MAX // abs(b))
        for error in (-limit, -limit + 1, -17, -9, -3, -1, 1, 3, 9, 17, limit - 1, limit):
            # Non-integral neighbours must never be accepted by rounded shift
            # arithmetic. The Fraction oracle may find a different exact
            # column, in which case only that different candidate is legal.
            for remainder in range(1, divisor):
                for direction in (-1, 1):
                    s0, s1 = a * error, b * error
                    if use_s0:
                        s0 += direction * remainder
                    else:
                        s1 += direction * remainder
                    if abs(s0) <= S0_MAX and abs(s1) <= S1_MAX:
                        cases.append((s0, s1, rng.choice((I32_MIN, -1, 0, 1, I32_MAX))))
                        targeted_remainders += 1

    counts = {name: 0 for name in ("PASS", "CHECK_CANDIDATE", "CORRECTED", "DUE")}
    vectors = []
    expected_reads = []
    for s0, s1, raw in cases:
        assert abs(s0) <= S0_MAX and abs(s1) <= S1_MAX
        index, patch, need_read = -1, 0, 0
        if not s0 and not s1:
            status = 0
        elif not s0 or not s1:
            status = 1
        else:
            matches = [(i, Fraction(s0, a)) for i, (a, b) in enumerate(columns)
                       if Fraction(s0, a) == Fraction(s1, b)]
            assert len(matches) <= 1
            status = 3
            if matches:
                index, error = matches[0]
                assert error.denominator == 1
                need_read = 1
                candidate = raw - error.numerator
                if I32_MIN <= candidate <= I32_MAX:
                    patch, status = candidate, 2
        counts[list(counts)[status]] += 1
        expected_reads.append(need_read)
        vectors.append(f"{s0 & ((1<<41)-1):011x} {s1 & ((1<<41)-1):011x} "
                       f"{raw & 0xffffffff:08x} {status} {index} {patch & 0xffffffff:08x} "
                       f"{need_read}\n")

    def execute(out):
        out.mkdir(parents=True, exist_ok=True)
        if (out / "summary.json").exists():
            raise RuntimeError("Choose a fresh output directory to preserve completed evidence")
        vector_path = out / "vectors.txt"
        vector_path.write_text("".join(vectors))
        runs, traces = [], {}

        def simulate(label, rtl, tb, include, shift, stalls):
            directory = out / label
            directory.mkdir()
            binary = directory / "corrector.vvp"
            command = ["iverilog", "-g2012", "-Wall", "-s", "tb_corrector",
                       f"-Ptb_corrector.SHIFT_ERROR={shift}", "-I", str(include),
                       "-o", str(binary), str(rtl), str(tb)]
            compile_run = subprocess.run(command, capture_output=True, text=True)
            (directory / "compile.log").write_text(compile_run.stdout + compile_run.stderr)
            if compile_run.returncode:
                raise RuntimeError(f"Compile failed: {directory / 'compile.log'}")
            trace = directory / "trace.csv"
            run_command = ["vvp", str(binary), f"+VECTORS={vector_path}",
                           f"+TRACE={trace}", f"+STALLS={stalls}"]
            run = subprocess.run(run_command, capture_output=True, text=True)
            (directory / "simulation.log").write_text(run.stdout + run.stderr)
            if run.returncode or "CORRECTOR PASS" not in run.stdout:
                raise RuntimeError(f"Simulation failed: {directory / 'simulation.log'}")
            with trace.open() as handle:
                rows = list(csv.DictReader(handle))
            assert len(rows) == len(vectors)
            runs.append({"name": label, "shift_error": shift, "stalls": stalls,
                         "status": "PASS", "compile_command": command,
                         "run_command": run_command, "simulator_output": run.stdout,
                         "trace_sha256": hashlib.sha256(trace.read_bytes()).hexdigest()})
            traces[label] = rows
            print(run.stdout, end="")

        for shift in (0, 1):
            for stalls in (0, 1):
                simulate(f"shift{shift}_stalls{stalls}", ROOT / "rtl/sec60_corrector.sv",
                         Path(__file__).with_name("tb_corrector.sv"), ROOT / "generated", shift, stalls)
        functional_keys = ("case", "status", "patch_valid", "index", "value", "comparisons")
        for stalls in (0, 1):
            for base, shifted in zip(traces[f"shift0_stalls{stalls}"], traces[f"shift1_stalls{stalls}"]):
                assert all(base[key] == shifted[key] for key in functional_keys)
        latency_histogram = {}
        for index, (base, shifted) in enumerate(zip(traces["shift0_stalls0"], traces["shift1_stalls0"])):
            saved = int(base["latency"]) - int(shifted["latency"])
            assert saved == 2 * expected_reads[index], (index, saved, expected_reads[index])
            latency_histogram[saved] = latency_histogram.get(saved, 0) + 1

        # Compile the immutable pre-v2 source against the same new vectors and
        # TB. Only remove the parameter binding from a temporary TB copy.
        legacy_rtl = args.legacy_rtl.resolve()
        if not legacy_rtl.exists():
            raise RuntimeError(f"Immutable legacy RTL is required for baseline equivalence: {legacy_rtl}")
        legacy_tb = out / "tb_legacy.sv"
        text = Path(__file__).with_name("tb_corrector.sv").read_text()
        old = "sec60_corrector #(.SHIFT_ERROR(SHIFT_ERROR)) dut"
        assert old in text
        legacy_tb.write_text(text.replace(old, "sec60_corrector dut"))
        simulate("legacy_stalls0", legacy_rtl, legacy_tb, legacy_rtl.parent.parent / "generated", 0, 0)
        assert traces["legacy_stalls0"] == traces["shift0_stalls0"]
        result = {"status": "PASS", "seed": args.seed, "vectors": len(vectors),
                  "original_vector_count": original_count,
                  "targeted_exact_cases": targeted_exact,
                  "targeted_nonzero_remainder_cases": targeted_remainders,
                  "expected_status_counts": counts, "runs": runs,
                  "source_sha256": source_hashes,
                  "original_vectors_sha256": hashlib.sha256("".join(vectors[:original_count]).encode()).hexdigest(),
                  "legacy_baseline": {"rtl": str(legacy_rtl), "sha256": hashlib.sha256(legacy_rtl.read_bytes()).hexdigest(),
                                      "functional_and_unstalled_cycle_match": True},
                  "unstalled_cycles_saved_histogram": latency_histogram,
                  "vector_sha256": hashlib.sha256(vector_path.read_bytes()).hexdigest(),
                  "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                          cwd=ROOT, text=True).strip(),
                  "source_unchanged": all(hashlib.sha256(path.read_bytes()).hexdigest()
                                          == source_hashes[str(path.relative_to(ROOT))] for path in sources)}
        if not result["source_unchanged"]:
            raise RuntimeError("Corrector source changed during direct regression")
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ("runs", "source_sha256")}))

    if args.output:
        execute(args.output.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="sec60_corrector_") as directory:
            execute(Path(directory))


if __name__ == "__main__":
    main()
