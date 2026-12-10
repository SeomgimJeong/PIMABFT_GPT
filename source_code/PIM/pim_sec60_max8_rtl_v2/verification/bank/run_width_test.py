#!/usr/bin/env python3
"""Compare generated bank/subtree width functions with direct ACC32 intervals."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def interval(coefficients):
    low, high = -(1 << 31), (1 << 31) - 1
    lo = sum(c * (low if c >= 0 else high) for c in coefficients)
    hi = sum(c * (high if c >= 0 else low) for c in coefficients)
    width = 1
    while lo < -(1 << (width - 1)) or hi >= (1 << (width - 1)):
        width += 1
    return {"pos_sum": sum(c for c in coefficients if c > 0),
            "neg_sum": -sum(c for c in coefficients if c < 0),
            "abs_sum": sum(abs(c) for c in coefficients), "min": lo, "max": hi, "width": width}


def literal(value):
    return f"-64'sd{-value}" if value < 0 else f"64'sd{value}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("/tmp/sec60_v2_width_verification"))
    args = parser.parse_args()
    out = args.output.resolve()
    if (out / "summary.json").exists():
        parser.error("Choose a fresh proof directory")
    out.mkdir(parents=True, exist_ok=True)
    model = json.loads((ROOT / "coefficients.json").read_text())
    lines = ['module tb;', '`include "sec60_coeffs.vh"', 'integer bits;', 'initial begin']
    rows, totals = [], {}
    for mapping, name in enumerate(("sequential", "factored")):
        leaves = [[], []]
        widths = []
        for bank, ids in enumerate(model["mappings"][name]):
            (a0, b0), (a1, b1) = [model["anchors"][i] for i in ids]
            for axis, coefficients in enumerate(((a0, a0, a1, a1), (b0, -b0, b1, -b1))):
                leaves[axis].append(coefficients)
                result = interval(coefficients)
                widths.append(result["width"])
                args_sv = f"{axis},{mapping},{bank}"
                for suffix, value in result.items():
                    lines.append(f'if(sec60_bank_{suffix}({args_sv}) !== {literal(value)}) $fatal(1,"bank {args_sv} {suffix}");')
                rows.append({"kind": "bank", "axis": axis, "mapping": mapping, "bank": bank, **result})
        totals[name] = sum(widths)
        assert totals[name] == {"sequential": 1085, "factored": 1084}[name]
        for axis in range(2):
            leaves[axis].append((-1, -256))
            for start in range(17):
                for count in range(17 - start):
                    coefficients = [c for leaf in leaves[axis][start:start+count] for c in leaf]
                    result = interval(coefficients)
                    args_sv = f"{axis},{mapping},{start},{count}"
                    for suffix, value in result.items():
                        lines.append(f'if(sec60_subtree_{suffix}({args_sv}) !== {literal(value)}) $fatal(1,"subtree {args_sv} {suffix}");')
                    rows.append({"kind": "subtree", "axis": axis, "mapping": mapping,
                                 "start_leaf": start, "leaf_count": count, **result})
        lines += ["bits=0;", f"for(integer b=0;b<15;b=b+1) bits=bits+sec60_bank_width(0,{mapping},b)+sec60_bank_width(1,{mapping},b);",
                  f'if(bits!={totals[name]})$fatal(1,"register bit total mapping={mapping}");']
    for positive, negative in [(p, n) for p in range(17) for n in range(17)] + [(0, 1 << p) for p in range(10)]:
        result = interval([1] * positive + [-1] * negative)
        lines.append(f'if(sec60_signed_width({positive},{negative})!={result["width"]})$fatal(1,"generic width {positive},{negative}");')
        lines.append(f'if(sec60_range_min({positive},{negative})!=={literal(result["min"])} || sec60_range_max({positive},{negative})!=={literal(result["max"])})$fatal(1,"generic interval");')
        rows.append({"kind": "generic", "positive": positive, "negative": negative, **result})
    lines += [f'$display("WIDTH_HELPERS_PASS cases={len(rows)}");$finish;', 'end endmodule']
    (out / "tb_widths.sv").write_text("\n".join(lines) + "\n")
    (out / "expected_ranges.json").write_text(json.dumps(rows, indent=2) + "\n")
    commands = [["iverilog", "-g2012", f"-I{ROOT / 'generated'}", "-s", "tb", "-o", "widths.vvp", "tb_widths.sv"],
                ["vvp", "widths.vvp"]]
    for command, logfile in zip(commands, ("compile.log", "simulation.log")):
        proc = subprocess.run(command, cwd=out, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (out / logfile).write_text("COMMAND " + json.dumps(command) + "\n" + proc.stdout)
        if proc.returncode:
            raise RuntimeError(f"failed: {out / logfile}")
    assert "WIDTH_HELPERS_PASS" in (out / "simulation.log").read_text()
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    files = [ROOT / "coefficients.json", ROOT / "generated/sec60_coeffs.vh", Path(__file__).resolve()]
    result = {"status": "PASS", "cases": len(rows), "bank_sum_register_bits": totals,
              "baseline_bank_sum_register_bits": 1110,
              "commands": commands, "source_sha256": {str(p): sha(p) for p in files},
              "artifact_sha256": {p.name: sha(p) for p in (out / "tb_widths.sv", out / "expected_ranges.json")}}
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
