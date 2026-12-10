#!/usr/bin/env python3
"""Direct corrector regression, independent of sorted tables and Bezout RTL.

Expected answers enumerate all sixty logical columns using Fraction. Inputs
include legal-domain syndrome extremes and random backpressure in the HDL TB.
Only the authoritative logical anchor list is shared with the implementation.
"""
from fractions import Fraction
import argparse
import hashlib
import json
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
    args = parser.parse_args()
    sources = [ROOT / "rtl/sec60_corrector.sv", ROOT / "generated/sec60_coeffs.vh",
               ROOT / "coefficients.json", Path(__file__).resolve(),
               Path(__file__).with_name("tb_corrector.sv")]
    source_hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in sources}
    anchors = json.loads((ROOT / "coefficients.json").read_text())["anchors"]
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

    counts = {name: 0 for name in ("PASS", "CHECK_CANDIDATE", "CORRECTED", "DUE")}
    vectors = []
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
        vectors.append(f"{s0 & ((1<<41)-1):011x} {s1 & ((1<<41)-1):011x} "
                       f"{raw & 0xffffffff:08x} {status} {index} {patch & 0xffffffff:08x} "
                       f"{need_read}\n")

    def execute(out):
        out.mkdir(parents=True, exist_ok=True)
        vector_path = out / "vectors.txt"
        vector_path.write_text("".join(vectors))
        binary = out / "corrector.vvp"
        compile_cmd = ["iverilog", "-g2012", "-Wall", "-s", "tb_corrector",
                       "-I", str(ROOT / "generated"), "-o", str(binary),
                       str(ROOT / "rtl/sec60_corrector.sv"),
                       str(Path(__file__).with_name("tb_corrector.sv"))]
        subprocess.run(compile_cmd, check=True)
        run = subprocess.run(["vvp", str(binary), f"+VECTORS={vector_path}"],
                             check=True, capture_output=True, text=True)
        print(run.stdout, end="")
        result = {"status": "PASS", "seed": args.seed, "vectors": len(vectors),
                  "expected_status_counts": counts, "simulator_output": run.stdout,
                  "compile_command": compile_cmd, "source_sha256": source_hashes,
                  "vector_sha256": hashlib.sha256(vector_path.read_bytes()).hexdigest(),
                  "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                          cwd=ROOT, text=True).strip(),
                  "source_unchanged": all(hashlib.sha256(path.read_bytes()).hexdigest()
                                          == source_hashes[str(path.relative_to(ROOT))] for path in sources)}
        if not result["source_unchanged"]:
            raise RuntimeError("Corrector source changed during direct regression")
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ("compile_command", "simulator_output", "source_sha256")}))

    if args.output:
        execute(args.output.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="sec60_corrector_") as directory:
            execute(Path(directory))


if __name__ == "__main__":
    main()
