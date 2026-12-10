#!/usr/bin/env python3
"""Prove only old/new combinational read-window equivalence using pinned SAT.

The exact read_window declarations/logic are extracted without rewriting from
the two top sources. All stored bits and the three-bit beat are unconstrained;
read_slot is constrained to zero only for the one-slot configuration. This is
not a proof of the whole decoder FSM, handshake behavior, or physical timing.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from toolchain import DEFAULT_ROOT, get_toolchain  # noqa: E402


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def extract(source: bytes) -> bytes:
    starts = [source.find(marker) for marker in (b"  reg [255:0] read_window;", b"  wire [255:0] read_window;")]
    starts = [index for index in starts if index >= 0]
    if len(starts) != 1:
        raise ValueError("Expected exactly one read_window declaration")
    start = starts[0]
    end_marker = b"  // Forward only a completed PASS/CHECK verdict into the first output beat."
    end = source.find(end_marker, start)
    if end < 0:
        raise ValueError("Cannot locate exact end of isolated read-window block")
    block = source[start:end]
    if b"raw_store" not in block or b"read_beat" not in block or b"read_slot" not in block:
        raise ValueError("Unexpected read-window block dependencies")
    return block


def wrapper(name: str, block: bytes, slots: int, mapping: int) -> str:
    raw_bits = slots * 2048
    return f"""module {name}(
  input wire [{raw_bits-1}:0] raw_flat,
  input wire [2:0] read_beat,
  input wire read_slot,
  output wire [255:0] result
);
  localparam integer SLOTS={slots}, MAPPING={mapping}, SW=1;
  `include "sec60_coeffs.vh"
  wire [127:0] raw_store [0:SLOTS*16-1];
  genvar raw_word;
  generate for(raw_word=0;raw_word<SLOTS*16;raw_word=raw_word+1) begin: arbitrary_storage
    assign raw_store[raw_word]=raw_flat[raw_word*128+:128];
  end endgenerate
""" + block.decode() + "  assign result=read_window;\nendmodule\n"


def miter(previous: bytes, current: bytes, slots: int, mapping: int) -> str:
    raw_bits = slots * 2048
    text = wrapper("previous_window", previous, slots, mapping)
    text += wrapper("current_window", current, slots, mapping)
    text += f"""
module reorder_miter(
  input wire [{raw_bits-1}:0] raw_flat,
  input wire [2:0] read_beat,
  input wire read_slot,
  output wire [255:0] previous_result,
  output wire [255:0] current_result,
  output wire ok
);
  previous_window previous(.raw_flat(raw_flat),.read_beat(read_beat),.read_slot(read_slot),.result(previous_result));
  current_window current(.raw_flat(raw_flat),.read_beat(read_beat),.read_slot(read_slot),.result(current_result));
  assign ok=(previous_result==current_result);
endmodule
"""
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-top", type=Path, required=True)
    parser.add_argument("--current-top", type=Path, default=ROOT / "rtl/sec60_top.sv")
    parser.add_argument("--previous-include", type=Path)
    parser.add_argument("--current-include", type=Path)
    parser.add_argument("--tool-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    previous_path, current_path = args.previous_top.resolve(), args.current_top.resolve()
    old_include = args.previous_include or previous_path.parents[1] / "generated/sec60_coeffs.vh"
    new_include = args.current_include or current_path.parents[1] / "generated/sec60_coeffs.vh"
    previous, current = previous_path.read_bytes(), current_path.read_bytes()
    previous_block, current_block = extract(previous), extract(current)
    include = new_include.read_bytes()
    if old_include.read_bytes() != include:
        parser.error("old and new generated mapping functions differ")
    output = args.output.resolve()
    if output.exists():
        parser.error("choose a fresh proof output directory to preserve prior evidence")
    output.mkdir(parents=True)
    source = output / "sources"
    source.mkdir()
    (source / "previous_top.sv").write_bytes(previous)
    (source / "current_top.sv").write_bytes(current)
    (source / "previous_read_window.svfrag").write_bytes(previous_block)
    (source / "current_read_window.svfrag").write_bytes(current_block)
    (source / "sec60_coeffs.vh").write_bytes(include)
    shutil.copy2(Path(__file__), source / "invoked_prove.py")
    shutil.copy2(ROOT / "tools/toolchain.py", source / "invoked_toolchain.py")
    tools = get_toolchain(args.tool_root)
    allowed = sorted(os.sched_getaffinity(0))
    if len(allowed) < 2:
        parser.error("at least two allowed logical CPUs are required to leave one unused")
    proof_cpu, reserve = allowed[0], allowed[-1]
    environment = tools.environment()
    environment.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    receipt = {"status": "RUNNING", "started_at_utc": datetime.now(timezone.utc).isoformat(),
               "scope": "Combinational read_window equivalence only; not decoder FSM, handshakes, sequential equivalence, or physical timing",
               "method": "Exact extracted old/new blocks; Yosys SAT miter proves all 256 result bits equal for every defined input",
               "previous_top_sha256": sha(previous), "current_top_sha256": sha(current),
               "previous_block_sha256": sha(previous_block), "current_block_sha256": sha(current_block),
               "mapping_include_sha256": sha(include), "runner_sha256": sha(Path(__file__).read_bytes()),
               "toolchain": tools.metadata(), "proof_cpu": proof_cpu, "reserved_cpu": reserve,
               "wall_time_cap_seconds": None, "runs": []}
    receipt_path = output / "summary.json"

    def save():
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")

    save()
    try:
        for slots in (1, 2):
            for mapping in (0, 1):
                directory = output / f"slots{slots}_mapping{mapping}"
                directory.mkdir()
                text = miter(previous_block, current_block, slots, mapping)
                # The inserted blocks must remain literal source substrings.
                assert previous_block in text.encode() and current_block in text.encode()
                (directory / "miter.sv").write_text(text)
                legal_slot = " -set read_slot 0" if slots == 1 else ""
                script = ("read_verilog -sv -I../sources miter.sv\n"
                          "prep -top reorder_miter -flatten\n"
                          "memory_map\nopt -full\nwreduce\nopt -full\n"
                          f"sat -prove ok 1 -verify -set-def-inputs{legal_slot} "
                          "-show-inputs -show-outputs -dump_vcd counterexample.vcd\n")
                (directory / "proof.ys").write_text(script)
                command = ["taskset", "-c", str(proof_cpu), str(tools.yosys), "-Q", "-T", "-s", "proof.ys"]
                with (directory / "proof.log").open("w") as handle:
                    handle.write("COMMAND " + json.dumps(command) + "\n")
                    handle.flush()
                    process = subprocess.run(command, cwd=directory, env=environment,
                                             stdout=handle, stderr=subprocess.STDOUT)
                log = (directory / "proof.log").read_text()
                passed = process.returncode == 0 and "SAT proof finished - no model found: SUCCESS!" in log
                run = {"slots": slots, "mapping": mapping, "raw_store_bits": slots * 2048,
                       "result_bits": 256, "read_beat_domain": "all 3-bit values 0..7",
                       "read_slot_domain": "0" if slots == 1 else "all one-bit values 0,1",
                       "status": "PASS" if passed else "FAILED", "returncode": process.returncode,
                       "command": command, "directory": directory.name,
                       "miter_sha256": sha((directory / "miter.sv").read_bytes()),
                       "script_sha256": sha((directory / "proof.ys").read_bytes()),
                       "log_sha256": sha((directory / "proof.log").read_bytes())}
                receipt["runs"].append(run)
                save()
                print(json.dumps(run), flush=True)
                if not passed:
                    raise RuntimeError(f"SAT proof failed: {directory / 'proof.log'}")
        if current_path.read_bytes() != current or previous_path.read_bytes() != previous:
            raise RuntimeError("Top source changed during proof")
        if new_include.read_bytes() != include or old_include.read_bytes() != include:
            raise RuntimeError("Generated mapping functions changed during proof")
        receipt.update(status="PASS", completed_at_utc=datetime.now(timezone.utc).isoformat())
        save()
    except BaseException as error:
        receipt.update(status="FAILED", error=repr(error), completed_at_utc=datetime.now(timezone.utc).isoformat())
        save()
        raise


if __name__ == "__main__":
    main()
