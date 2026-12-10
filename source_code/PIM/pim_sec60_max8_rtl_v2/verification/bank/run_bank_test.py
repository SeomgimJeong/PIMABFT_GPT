#!/usr/bin/env python3
"""Independent signed32 bank arithmetic regression with retained evidence.

Reads only authoritative coefficients.json. Covers every bank, mapping,
factoring setting, width setting, and LOCAL2/LOCAL4 path, plus both runtime POOL
mappings and the streamed row-folded bank pipeline.
The expected values are direct Python integer linear forms; no generated
lookup table, RTL pipeline, odd-factor arithmetic, or fixed-width arithmetic
is used to compute them. Verilog checks the final signed37 bit patterns.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
CONFIGS = list(itertools.product(range(2), range(2), range(2), range(2), range(15)))
ROW_CONFIGS = list(itertools.product(range(2), range(2), range(2), range(15)))
WIDTH = 128 + (len(CONFIGS) + len(ROW_CONFIGS)) * 74 + 148
MODULES = len(CONFIGS) + len(ROW_CONFIGS) + 2
RESULTS_PER_CASE = len(CONFIGS) + 2 * len(ROW_CONFIGS) + 2


def expected(model: dict, mapping: int, bank: int, data: tuple[int, ...]) -> tuple[int, int]:
    ids = model["mappings"][("sequential", "factored")[mapping]][bank]
    (a0, b0), (a1, b1) = [model["anchors"][anchor] for anchor in ids]
    x0, x1, x2, x3 = data
    return a0 * x0 + a0 * x1 + a1 * x2 + a1 * x3, \
        b0 * x0 - b0 * x1 + b1 * x2 - b1 * x3


def bank_widths(model: dict, mapping: int, bank: int) -> tuple[int, int]:
    ids = model["mappings"][("sequential", "factored")[mapping]][bank]
    (a0, b0), (a1, b1) = [model["anchors"][anchor] for anchor in ids]
    widths = []
    for coefficients in ((a0, a0, a1, a1), (b0, -b0, b1, -b1)):
        lo = sum(c * (-(1 << 31) if c >= 0 else (1 << 31) - 1) for c in coefficients)
        hi = sum(c * ((1 << 31) - 1 if c >= 0 else -(1 << 31)) for c in coefficients)
        width = 1
        while lo < -(1 << (width - 1)) or hi >= (1 << (width - 1)):
            width += 1
        widths.append(width)
    return tuple(widths)


def vectors(model: dict, cases: list[tuple[int, ...]]) -> str:
    rows = []
    for ci, data in enumerate(cases):
        fields = [(sum((word & 0xffffffff) << (32 * (3 - i))
                       for i, word in enumerate(data)), 128)]
        for mapping, _factored, _local2, _narrow, bank in CONFIGS:
            fields += [(word & ((1 << 37) - 1), 37)
                       for word in expected(model, mapping, bank, data)]
        for mapping, _factored, _narrow, bank in ROW_CONFIGS:
            fields += [(word & ((1 << 37) - 1), 37)
                       for word in expected(model, mapping, bank, data)]
        for mapping in range(2):
            fields += [(word & ((1 << 37) - 1), 37)
                       for word in expected(model, mapping, ci % 15, data)]
        bits = 0
        for value, width in fields:
            bits = (bits << width) | value
        rows.append(f"{bits:0{(WIDTH + 3) // 4}x}")
    return "\n".join(rows) + "\n"


def checker(index: int, offset: int) -> str:
    return f"""
  always @(posedge clk) begin
    #1;
    if (!rst_n && v{index}) $fatal(1, "valid survived reset cfg={index}");
    if (rst_n && checking && v{index}) begin
      if (a{index} !== vectors[ci][{offset + 73}:{offset + 37}] ||
          b{index} !== vectors[ci][{offset + 36}:{offset}]) begin
        $display("FAIL case=%0d cfg={index} got=(%0d,%0d) expected=(%0d,%0d)",
          ci,a{index},b{index},$signed(vectors[ci][{offset + 73}:{offset + 37}]),
          $signed(vectors[ci][{offset + 36}:{offset}]));
        $fatal(1, "bank arithmetic mismatch");
      end
      checks = checks + 1;
    end
  end
"""


def row_checker(index: int, offset: int) -> str:
    return f"""
  integer expected_row{index}=0;
  always @(posedge clk) begin
    #1;
    if (!rst_n && v{index}) $fatal(1,"row valid survived reset cfg={index}");
    if (rst_n && checking && v{index}) begin
      if (r{index} !== expected_row{index}[0]) $fatal(1,"row tag/order cfg={index}");
      if ((!r{index} && a{index} !== vectors[ci][{offset+73}:{offset+37}]) ||
          (r{index} && a{index} !== vectors[ci][{offset+36}:{offset}]))
        $fatal(1,"row arithmetic mismatch case=%0d cfg={index} row=%0d got=%0d",ci,r{index},a{index});
      expected_row{index}=1-expected_row{index};
      checks=checks+1;
    end
  end
"""


def testbench(count: int, model: dict) -> str:
    sv = [f"""module tb;
  reg clk=0; always #5 clk=~clk;
  reg rst_n=0, valid=0, phase=0, checking=0;
  reg [127:0] words=0;
  wire signed [31:0] d0=words[127:96], d1=words[95:64];
  wire signed [31:0] d2=words[63:32], d3=words[31:0];
  reg [3:0] bid=0;
  integer ci=0, checks=0, gaps=0;
  reg [{WIDTH - 1}:0] vectors[0:{count - 1}];
"""]
    for index, (mapping, factored, local2, narrow, bank) in enumerate(CONFIGS):
        valid = "1'b1" if local2 else "!phase"
        x0, x1 = ("phase?d2:d0", "phase?d3:d1") if local2 else ("d0", "d1")
        aw, bw = bank_widths(model, mapping, bank) if narrow else (37, 37)
        sv += [f"""
  wire v{index}; wire signed [36:0] a{index},b{index};
  wire signed [{aw-1}:0] na{index};wire signed [{bw-1}:0] nb{index};
  assign a{index}={{{{{37-aw}{{na{index}[{aw-1}]}}}},na{index}}};
  assign b{index}={{{{{37-bw}{{nb{index}[{bw-1}]}}}},nb{index}}};
  sec60_bank #(.BANK_ID({bank}),.MAPPING({mapping}),.LOCAL2({local2}),.FACTORED({factored}),
    .NARROW({narrow}),.SUM0_W({aw}),.SUM1_W({bw}))
    u{index}(clk,rst_n,valid & {valid},phase,{x0},{x1},d2,d3,v{index},na{index},nb{index});
""", checker(index, WIDTH - 128 - 74 * (index + 1))]
    for row_index, (mapping, factored, narrow, bank) in enumerate(ROW_CONFIGS):
        index = len(CONFIGS) + row_index
        width = max(bank_widths(model, mapping, bank)) if narrow else 37
        sv += [f"""
  wire v{index},r{index};wire signed [{width-1}:0] n{index};wire signed [36:0] a{index};
  assign a{index}={{{{{37-width}{{n{index}[{width-1}]}}}},n{index}}};
  sec60_row_bank #(.BANK_ID({bank}),.MAPPING({mapping}),.FACTORED({factored}),.NARROW({narrow}),.OUT_W({width}))
    u{index}(clk,rst_n,valid,phase,d0,d1,d2,d3,v{index},r{index},n{index});
""", row_checker(index, WIDTH - 128 - 74 * (index + 1))]
    for mapping in range(2):
        index = len(CONFIGS) + len(ROW_CONFIGS) + mapping
        sv += [f"""
  wire v{index}; wire signed [36:0] a{index},b{index};
  sec60_pool_bank #(.MAPPING({mapping}))
    u{index}(clk,rst_n,valid & !phase,bid,d0,d1,d2,d3,v{index},a{index},b{index});
""", checker(index, (1 - mapping) * 74)]
    sv.append(f"""
  initial begin
    $readmemh("bank_vectors.hex",vectors);
    if (!$value$plusargs("GAPS=%d",gaps)) gaps=0;
    repeat(2) @(negedge clk);
    // Flush a partially fetched group, then prove clean recovery below.
    rst_n=1; valid=1; phase=0;
    @(negedge clk); rst_n=0; valid=0;
    repeat(4) @(negedge clk);
    rst_n=1; checking=1;
    for(ci=0;ci<{count};ci=ci+1) begin
      @(negedge clk);
      words=vectors[ci][{WIDTH - 1}:{WIDTH - 128}];
      bid=ci%15; valid=1; phase=0;
      @(negedge clk); valid=0;
      if(gaps) repeat(ci%4) @(negedge clk);
      valid=1; phase=1;
      @(negedge clk); valid=0;
      repeat(4) @(negedge clk);
    end
    if(checks!={count * RESULTS_PER_CASE}) $fatal(1,"result count %0d",checks);
    $display("PASS %0d bank arithmetic results gaps=%0d",checks,gaps);
    $finish;
  end
endmodule
""")
    return "\n".join(sv)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], output: Path, log: str) -> str:
    result = subprocess.run(command, cwd=output, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, check=False)
    (output / log).write_text(result.stdout)
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}); see {output / log}")
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("/tmp/sec60_bank_verification"))
    parser.add_argument("--random-cases", type=int, default=200)
    parser.add_argument("--seed", type=int, default=1138)
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    args = parser.parse_args()
    if args.random_cases < 0:
        parser.error("--random-cases must be nonnegative")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    model = json.loads((ROOT / "coefficients.json").read_text())
    rng = random.Random(args.seed)
    values = [-(1 << 31), (1 << 31) - 1, -1, 0, 1]
    cases = list(itertools.product(values, repeat=4))
    cases += [tuple(rng.randrange(-(1 << 31), 1 << 31) for _ in range(4))
              for _ in range(args.random_cases)]
    (output / "bank_vectors.hex").write_text(vectors(model, cases))
    (output / "bank_tb.sv").write_text(testbench(len(cases), model))
    compiler = shutil.which(args.iverilog) or args.iverilog
    runtime = shutil.which(args.vvp) or args.vvp
    command = [compiler, "-g2012", f"-I{ROOT / 'generated'}", "-s", "tb", "-o",
               "bank_test.vvp", str(ROOT / "rtl/sec60_bank.sv"),
               str(ROOT / "rtl/sec60_row_bank.sv"), "bank_tb.sv"]
    run(command, output, "compile.log")
    logs = [run([runtime, "bank_test.vvp", f"+GAPS={gaps}"], output, f"gaps{gaps}.log")
            for gaps in (0, 1)]
    for log in logs:
        if f"PASS {len(cases) * RESULTS_PER_CASE} bank arithmetic results" not in log:
            raise RuntimeError("missing expected PASS result")
    sources = [ROOT / "coefficients.json", ROOT / "rtl/sec60_bank.sv", ROOT / "rtl/sec60_row_bank.sv",
               ROOT / "generated/sec60_coeffs.vh", Path(__file__).resolve()]
    summary = {"status": "PASS", "seed": args.seed, "cases": len(cases),
               "cartesian_extreme_cases": 625, "random_cases": args.random_cases,
               "modules": MODULES, "bank_modules": len(CONFIGS), "row_modules": len(ROW_CONFIGS),
               "results_per_run": len(cases) * RESULTS_PER_CASE,
               "total_checked_results": 2 * len(cases) * RESULTS_PER_CASE,
               "interphase_gap_cycles": [0, 1, 2, 3], "reset_partial_group_flush": True,
               "compile_command": command,
               "iverilog_version": run([compiler, "-V"], output, "iverilog_version.log").splitlines()[0],
               "source_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sources},
               "artifact_sha256": {name: sha(output / name)
                                   for name in ("bank_tb.sv", "bank_vectors.hex")}}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
