#!/usr/bin/env python3
"""Map the complete decoder to pinned Nangate45 cells and run common-corner STA.

All configurations use the same immutable RTL staging, bank snapshot storage,
candidate reader, output window, output width and reference-cell constraints.
This is pre-layout standard-cell evidence, not a DRAM-process PPA estimate.
No clock-period search, retries, physical implementation or RTL changes occur.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from toolchain import DEFAULT_ROOT, get_toolchain

ROOT = Path(__file__).resolve().parents[1]
FETCH = {"LOCAL4": 0, "LOCAL2": 1, "POOL16": 2, "POOL8": 3, "POOL4": 4}
CONSTRAINTS = {"period_ns": 2.0, "input_delay_ns": 0.1, "output_delay_ns": 0.1,
               "input_transition_ns": 0.02, "output_load_ff": 2.0,
               "abc_delay_target_ps": 2000,
               "abc_driving_cell": "BUF_X1", "abc_output_load_ff": 2.0,
               "abc_mapping": "constrained standard script including buffer/upsize/dnsize",
               "clock": "ideal; zero uncertainty/latency",
               "wires": "ideal; no placement, routing or extracted parasitics",
               "reset": "asynchronous rst_n paths false-pathed; all data/control IO constrained"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def configs(matrix):
    if matrix == "smoke":
        return [{"config": "LOCAL4", "fetch_mode": 0, "slots": 2, "mapping": 1, "factoring": 1}]
    if matrix == "mapping":
        return [{"config": name, "fetch_mode": FETCH[name], "slots": 2,
                 "mapping": mapping, "factoring": factoring}
                for name, mapping, factoring in (("LOCAL4", 1, 0), ("LOCAL4", 0, 1),
                                                  ("LOCAL2", 0, 0), ("LOCAL2", 0, 1),
                                                  ("POOL16", 0, 1))]
    result = [{"config": name, "fetch_mode": mode, "slots": slots, "mapping": 1, "factoring": 1}
              for name, mode in FETCH.items() for slots in (1, 2)]
    result += [{"config": "LOCAL2", "fetch_mode": 1, "slots": slots, "mapping": 1, "factoring": 0}
               for slots in (1, 2)]
    result += [{"config": "LOCAL4", "fetch_mode": 0, "slots": 2, "mapping": 0, "factoring": 0}]
    assert len(result) == 13
    return result


def run_name(config):
    return (f"{config['config']}_slots{config['slots']}_mapping{config['mapping']}"
            f"_factoring{config['factoring']}")


def stage_source(output):
    stage = output / "staged_source"
    paths = sorted((ROOT / "rtl").glob("*.sv"))
    paths += sorted((ROOT / "generated").glob("*.vh")) + [ROOT / "coefficients.json"]
    hashes = {}
    for source in paths:
        relative = source.relative_to(ROOT)
        content = source.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        destination = stage / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        if sha256(source) != digest:
            raise RuntimeError(f"Source changed during staging: {source}")
        destination.chmod(0o444)
        hashes[str(relative)] = digest
    (stage / "manifest.json").write_text(json.dumps(hashes, indent=2) + "\n")
    return stage, hashes


def liberty_cells(path):
    """Parse outer cell blocks, area and stored-bit declarations from Liberty."""
    text = re.sub(r"/\*.*?\*/", "", path.read_text(), flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    result = {}
    pattern = re.compile(r'\bcell\s*\(\s*"?([^"\s)]+)"?\s*\)\s*\{')
    for match in pattern.finditer(text):
        depth, index, quoted, escaped = 1, match.end(), False, False
        while depth:
            char = text[index]
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
            index += 1
        body = text[match.end():index - 1]
        area = re.search(r"\barea\s*:\s*([0-9.eE+-]+)\s*;", body)
        ff = re.findall(r"\bff\s*\([^)]*\)\s*\{", body)
        latch = re.findall(r"\blatch\s*\([^)]*\)\s*\{", body)
        if re.search(r"\b(?:ff_bank|latch_bank)\s*\(", body):
            raise RuntimeError("Add explicit bank-width parsing before using banked Liberty cells")
        input_capacitance, output_max_capacitance = {}, {}
        pins = list(re.finditer(r'\bpin\s*\(\s*"?([^"\s)]+)"?\s*\)\s*\{', body))
        for pin_index, pin in enumerate(pins):
            pin_body = body[pin.end():pins[pin_index + 1].start() if pin_index + 1 < len(pins) else len(body)]
            direction = re.search(r"\bdirection\s*:\s*(\w+)", pin_body)
            cap = re.search(r"\bcapacitance\s*:\s*([0-9.eE+-]+)", pin_body)
            max_cap = re.search(r"\bmax_capacitance\s*:\s*([0-9.eE+-]+)", pin_body)
            if direction and direction[1] == "input" and cap:
                input_capacitance[pin[1]] = float(cap[1])
            if direction and direction[1] == "output" and max_cap:
                output_max_capacitance[pin[1]] = float(max_cap[1])
        result[match[1]] = {"area": float(area[1]) if area else 0.0,
                            "sequential": bool(ff or latch),
                            "flop_bits": len(ff), "latch_bits": len(latch),
                            "input_capacitance_ff": input_capacitance,
                            "output_max_capacitance_ff": output_max_capacitance}
    if not result:
        raise RuntimeError("No Liberty cells parsed")
    return result


def mapped_metrics(path, library):
    netlist = json.loads(path.read_text())
    top = netlist["modules"]["sec60_top"]
    cells = top["cells"]
    counts = Counter(cell["type"] for cell in cells.values())
    unknown = sorted(set(counts) - library.keys())
    residual = {name: count for name, count in counts.items() if name.startswith("$")}
    if unknown:
        raise RuntimeError(f"Unmapped or unknown final cell types: {unknown}")
    total = sum(library[name]["area"] * count for name, count in counts.items())
    sequential = sum(library[name]["area"] * count for name, count in counts.items()
                     if library[name]["sequential"])
    flops = sum(library[name]["flop_bits"] * count for name, count in counts.items())
    latches = sum(library[name]["latch_bits"] * count for name, count in counts.items())
    loads, fanout, drivers = Counter(), Counter(), {}
    for cell_name, cell in cells.items():
        lib = library[cell["type"]]
        for pin, bits in cell["connections"].items():
            if len(bits) != 1 or not isinstance(bits[0], int):
                continue
            if pin in lib["input_capacitance_ff"]:
                loads[bits[0]] += lib["input_capacitance_ff"][pin]
                fanout[bits[0]] += 1
            if pin in lib["output_max_capacitance_ff"]:
                drivers[bits[0]] = (cell_name, pin, lib["output_max_capacitance_ff"][pin])
    for port in top["ports"].values():
        if port["direction"] == "output":
            for bit in port["bits"]:
                if isinstance(bit, int):
                    loads[bit] += CONSTRAINTS["output_load_ff"]
    worst_net = max(drivers, key=lambda bit: loads[bit])
    over_limit = [bit for bit, (_, _, limit) in drivers.items() if loads[bit] > limit]
    return {"total_area_liberty_units": total, "combinational_area_liberty_units": total - sequential,
            "sequential_area_liberty_units": sequential, "cells": sum(counts.values()),
            "flops": flops, "latches": latches, "register_bits": flops + latches,
            "cell_counts": dict(sorted(counts.items())), "residual_internal_cells": residual,
            "residual_mul": sum(count for name, count in counts.items() if "$mul" in name),
            "residual_div": sum(count for name, count in counts.items() if "$div" in name),
            "internal_max_load_ff": loads[worst_net], "internal_max_load_fanout": fanout[worst_net],
            "internal_max_load_driver": drivers[worst_net][0] + "." + drivers[worst_net][1],
            "internal_capacitance_limit_violations": len(over_limit),
            "mapped_buffer_cells": sum(count for name, count in counts.items() if name.startswith("BUF_")),
            "public_wire_bits": sum(len(wire["bits"]) for wire in top["netnames"].values()
                                    if not wire.get("hide_name", 0)),
            "top_ports": {name: {"direction": port["direction"], "width": len(port["bits"])}
                          for name, port in top["ports"].items()}}


def emit_sta_netlist(mapped_json, destination):
    """Serialize the mapped graph using the scalar syntax old OpenSTA accepts.

    Yosys 0.9 writes some continuous aliases with concatenated left-hand sides;
    OpenSTA 2.0.17 rejects that legal Verilog. This exporter preserves every
    mapped cell, pin/net edge, primary port bit and constant exactly, but omits
    unused public alias wires. It performs no graph optimization or buffering.
    """
    top = json.loads(mapped_json.read_text())["modules"]["sec60_top"]
    used = {bit for port in top["ports"].values() for bit in port["bits"] if isinstance(bit, int)}
    used.update(bit for cell in top["cells"].values() for bits in cell["connections"].values()
                for bit in bits if isinstance(bit, int))
    constant_outputs = []

    def bit_name(bit):
        if isinstance(bit, int):
            return f"n{bit}"
        if bit not in ("0", "1"):
            raise RuntimeError(f"Undefined mapped net bit: {bit}")
        return f"1'b{bit}"

    lines = ["// Exact mapped-JSON graph; scalar aliases for OpenSTA 2.0.17.\n",
             "module sec60_top(" + ", ".join(top["ports"]) + ");\n"]
    for name, port in top["ports"].items():
        width = len(port["bits"])
        span = f"[{width - 1}:0] " if width > 1 else ""
        lines.append(f"  {port['direction']} {span}{name};\n")
    lines.extend(f"  wire n{bit};\n" for bit in sorted(used))
    for name, port in top["ports"].items():
        for index, bit in enumerate(port["bits"]):
            pin = f"{name}[{index}]" if len(port["bits"]) > 1 else name
            if port["direction"] == "input":
                lines.append(f"  assign {bit_name(bit)} = {pin};\n")
            elif port["direction"] == "output":
                lines.append(f"  assign {pin} = {bit_name(bit)};\n")
                if isinstance(bit, str):
                    constant_outputs.append(pin)
            else:
                raise RuntimeError("This measured top must have no bidirectional ports")
    instances = {}
    for index, (original, cell) in enumerate(top["cells"].items()):
        alias = f"c{index}"
        pins = []
        for pin, bits in sorted(cell["connections"].items()):
            if len(bits) != 1:
                raise RuntimeError(f"Reference mapped cell has non-scalar pin {cell['type']}.{pin}")
            pins.append(f".{pin}({bit_name(bits[0])})")
        lines.append(f"  {cell['type']} {alias} (" + ", ".join(pins) + ");\n")
        instances[alias] = original
    lines.append("endmodule\n")
    destination.write_text("".join(lines))
    destination.with_suffix(".instances.json").write_text(json.dumps(instances, separators=(",", ":")) + "\n")
    return {"method": "exact cell/pin/net graph serialization from mapped JSON; scalar aliases only",
            "mapped_json_sha256": sha256(mapped_json), "sta_verilog_sha256": sha256(destination),
            "cells_preserved": len(instances), "scalar_nets": len(used),
            "constant_output_bits": constant_outputs}


def run_tool(command, log, environment, cpus):
    # taskset avoids unsafe preexec_fn calls from the parallel worker threads.
    full_command = ["taskset", "-c", ",".join(map(str, cpus))] + list(map(str, command))
    started = time.monotonic()
    with log.open("w") as handle:
        handle.write("COMMAND " + json.dumps(full_command) + "\n")
        handle.flush()
        process = subprocess.run(full_command, env=environment, stdout=handle, stderr=subprocess.STDOUT)
    text = log.read_text()
    if process.returncode or re.search(r"^Error:|^ERROR:", text, re.M):
        raise RuntimeError(f"Tool failed: returncode={process.returncode}; inspect {log}")
    return {"command": full_command, "elapsed_seconds": time.monotonic() - started,
            "returncode": process.returncode}, text


def timing_script(liberty, mapped, directory, constant_outputs=()):
    # The old pinned OpenSTA calls the option -group_count, and its worst-slack
    # command has no -max option. Every numerical constraint is common to runs.
    common = "-path_delay max -format full_clock_expanded -digits 6 -group_count 3 -endpoint_count 1"
    constant_exceptions = "".join(f"set_false_path -to [get_ports {{{port}}}]\n"
                                   for port in constant_outputs)
    return f"""read_liberty {liberty}
read_verilog {mapped}
link_design sec60_top
create_clock -name core -period 2.0 [get_ports clk]
set_clock_uncertainty 0.0 [get_clocks core]
set data_inputs [all_inputs]
foreach skip [get_ports {{clk rst_n}}] {{
    set index [lsearch -exact $data_inputs $skip]
    if {{$index >= 0}} {{ set data_inputs [lreplace $data_inputs $index $index] }}
}}
set_input_delay 0.1 -clock core $data_inputs
set_input_delay 0.0 -clock core [get_ports rst_n]
set_input_transition 0.02 [all_inputs]
set_output_delay 0.1 -clock core [all_outputs]
set_load 2.0 [all_outputs]
set_false_path -from [get_ports rst_n]
{constant_exceptions}
puts "__SETUP_CHECKS_BEGIN__"
check_setup -verbose
puts "__SETUP_CHECKS_END__"
puts "__ALL_PATHS_BEGIN__"
report_checks {common}
puts "__ALL_PATHS_END__"
puts "__REG_REG_BEGIN__"
report_checks {common} -from [all_registers -output_pins] -to [all_registers -data_pins]
puts "__REG_REG_END__"
puts "__INPUT_REG_BEGIN__"
report_checks {common} -from $data_inputs -to [all_registers -data_pins]
puts "__INPUT_REG_END__"
puts "__REG_OUTPUT_BEGIN__"
report_checks {common} -from [all_registers -output_pins] -to [all_outputs]
puts "__REG_OUTPUT_END__"
puts "__INPUT_OUTPUT_BEGIN__"
report_checks {common} -from $data_inputs -to [all_outputs]
puts "__INPUT_OUTPUT_END__"
puts "__MAX_TRANSITION_BEGIN__"
report_check_types -max_transition -all_violators -digits 6
puts "__MAX_TRANSITION_END__"
report_worst_slack -digits 6
report_tns -digits 6
write_sdc {directory}/constraints.sdc
exit
"""


def parse_path(text, category):
    block = text.split(f"__{category}_BEGIN__", 1)[1].split(f"__{category}_END__", 1)[0]
    if "Startpoint:" not in block:
        return None
    first = block.split("Startpoint:", 1)[1].split("Startpoint:", 1)[0]
    start = first.splitlines()[0].strip()
    end = re.search(r"^Endpoint:\s*(.*)", first, re.M)
    arrival = re.search(r"([-+0-9.]+)\s+data arrival time", first)
    required = re.search(r"([-+0-9.]+)\s+data required time", first)
    slack = re.search(r"([-+0-9.]+)\s+slack\s*\(", first)
    if not all((end, arrival, required, slack)):
        raise RuntimeError(f"Incomplete timing path: {category}")
    return {"startpoint": start, "endpoint": end[1], "data_arrival_ns": float(arrival[1]),
            "data_required_ns": float(required[1]), "slack_ns": float(slack[1]),
            "required_cycle_ns_at_same_io_constraints": 2.0 - float(slack[1])}


def annotate_register_boundaries(paths, mapped_json):
    top = json.loads(mapped_json.read_text())["modules"]["sec60_top"]
    ordered_cells = list(top["cells"].items())
    descriptions = {}
    for path in paths.values():
        if path is None:
            continue
        for boundary in ("startpoint", "endpoint"):
            alias = path[boundary].split()[0]
            if not re.fullmatch(r"c[0-9]+", alias):
                continue
            if alias not in descriptions:
                original, cell = ordered_cells[int(alias[1:])]
                bits = {bit for pin, connected in cell["connections"].items()
                        if cell["port_directions"][pin] == "output" for bit in connected}
                signals = []
                for name, wire in top["netnames"].items():
                    if wire.get("hide_name", 0) or name.startswith("$"):
                        continue
                    for index, bit in enumerate(wire["bits"]):
                        if bit in bits:
                            signals.append(name if len(wire["bits"]) == 1 else
                                           f"{name}[{index + wire.get('offset', 0)}]")
                descriptions[alias] = {"mapped_cell_name": original, "type": cell["type"],
                                       "q_signal_aliases": sorted(signals, key=lambda name: (len(name), name))[:12]}
            path[boundary + "_register"] = descriptions[alias]
    return paths


def synthesize(config, stage, output, toolchain, library, cpus):
    directory = output / run_name(config)
    directory.mkdir()
    if shutil.disk_usage(output).free < 1 << 30:
        raise RuntimeError("Less than 1GiB free disk before synthesis")
    started = utc_now()
    script = directory / "synth.ys"
    abc_constraints = directory / "abc.constr"
    # Yosys's ABC -constr contract specifies load in femtofarads; this matches
    # Liberty capacitive_load_unit (1,ff). -D is separately in picoseconds.
    abc_constraints.write_text("set_driving_cell BUF_X1\nset_load 2.0\n")
    source_paths = sorted((stage / "rtl").glob("*.sv"))
    script.write_text(f"read_verilog -sv -I{stage}/generated " + " ".join(map(str, source_paths)) + "\n"
                      f"chparam -set FETCH_MODE {config['fetch_mode']} -set SLOTS {config['slots']} "
                      f"-set MAPPING {config['mapping']} -set FACTORED {config['factoring']} sec60_top\n"
                      "synth -top sec60_top -flatten -noabc\n"
                      f"write_json {directory}/generic.json\n"
                      f"dfflibmap -liberty {toolchain.liberty}\n"
                      f"abc -exe {toolchain.abc} -liberty {toolchain.liberty} "
                      f"-constr {abc_constraints} -D 2000\n"
                      f"read_liberty -lib -ignore_miss_func {toolchain.liberty}\n"
                      "clean\ncheck -assert\n"
                      f"stat -liberty {toolchain.liberty}\n"
                      f"write_json {directory}/mapped.json\n"
                      f"write_verilog -noattr -noexpr {directory}/mapped.v\n")
    environment = toolchain.environment()
    environment.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
    execution, synthesis = run_tool([toolchain.yosys, "-Q", "-T", "-s", script],
                                    directory / "synth.log", environment, cpus)
    result = {**config, **mapped_metrics(directory / "mapped.json", library),
              "name": run_name(config), "started_at_utc": started,
              "synthesis_execution": execution,
              "raw_snapshot_bits": config["slots"] * 64 * 32,
              "raw_data_bits": config["slots"] * 60 * 32,
              "raw_check_bits": config["slots"] * 4 * 32,
              "output_payload_bits": 256, "output_words_per_cycle": 8,
              "central_physical_input_port_bits": 2048,
              "checker_fetch_words_per_beat": [64, 32, 16, 8, 4][config["fetch_mode"]],
              "checker_data_bus_note": "LOCAL: distributed bank ports; POOL: physical bank selection inside top"}
    generic = json.loads((directory / "generic.json").read_text())["modules"]["sec60_top"]
    result["generic_register_bits"] = sum(len(cell["connections"]["Q"])
                                           for cell in generic["cells"].values()
                                           if cell["type"].startswith(("$_DFF", "$_SDFF", "$_DLATCH")))
    area_matches = re.findall(r"Chip area for module .*?:\s*([0-9.]+)", synthesis)
    if not area_matches or abs(float(area_matches[-1]) - result["total_area_liberty_units"]) > 0.001:
        raise RuntimeError("Independent per-cell area sum disagrees with Yosys stat")
    sta_netlist = directory / "sta_mapped.v"
    compatibility = emit_sta_netlist(directory / "mapped.json", sta_netlist)
    timing_tcl = directory / "timing.tcl"
    timing_tcl.write_text(timing_script(toolchain.liberty, sta_netlist, directory,
                                       compatibility["constant_output_bits"]))
    sta_execution, timing = run_tool([toolchain.sta, "-no_splash", "-exit", timing_tcl],
                                     directory / "timing.log", environment, cpus)
    worst = re.search(r"^worst slack\s+([-+0-9.]+)", timing, re.M)
    tns = re.search(r"^tns\s+([-+0-9.]+)", timing, re.M)
    if not worst or not tns:
        raise RuntimeError("No worst slack or TNS reported")
    paths = {category.lower(): parse_path(timing, category) for category in
             ("ALL_PATHS", "REG_REG", "INPUT_REG", "REG_OUTPUT", "INPUT_OUTPUT")}
    annotate_register_boundaries(paths, directory / "mapped.json")
    warnings = re.findall(r"^Warning:.*(?:\n  [^\n]+)*", timing, re.M)
    transition_report = timing.split("__MAX_TRANSITION_BEGIN__", 1)[1].split("__MAX_TRANSITION_END__", 1)[0]
    result.update({"sta_execution": sta_execution, "wns_ns": float(worst[1]),
                   "tns_ns": float(tns[1]), "timing_met": float(worst[1]) >= 0,
                   "critical_required_cycle_ns": 2.0 - float(worst[1]), "paths": paths,
                   "timing_warnings": warnings, "sta_netlist_compatibility": compatibility,
                   "max_transition_violations": transition_report.count("(VIOLATED)"),
                   "completed_at_utc": utc_now(), "status": "DONE",
                   "constraint_status": "MET" if float(worst[1]) >= 0 else "TIMING_FAILED"})
    (directory / "metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def write_summary(output, receipt):
    (output / "synthesis_summary.json").write_text(json.dumps(receipt, indent=2) + "\n")
    rows = [{key: value for key, value in row.items()
             if not isinstance(value, (dict, list))} for row in receipt["runs"]]
    fields = sorted({key for row in rows for key in row})
    if fields:
        with (output / "ppa_summary.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tool-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--matrix", choices=("smoke", "full", "mapping"), default="full")
    parser.add_argument("--workers", type=int, metavar="1..63", default=3)
    parser.add_argument("--expected-top-sha256")
    parser.add_argument("--reserved-cpu", type=int,
                        help="CPU already excluded by an external launcher; use the remaining affinity unchanged")
    args = parser.parse_args()
    if not 1 <= args.workers <= 63:
        parser.error("--workers must be between 1 and 63")
    output = args.output.resolve()
    if any(any(char.isspace() for char in str(path)) for path in
           (output, args.tool_root.resolve(), ROOT)):
        parser.error("Output, tool-root and source paths must not contain whitespace (Yosys/Tcl script paths)")
    if (output / "synthesis_summary.json").exists() or (output / "staged_source").exists():
        parser.error("Choose a fresh output directory to preserve prior evidence")
    output.mkdir(parents=True, exist_ok=True)
    if args.expected_top_sha256 and sha256(ROOT / "rtl/sec60_top.sv") != args.expected_top_sha256:
        parser.error("Live top does not match the authorized frozen SHA256")
    toolchain = get_toolchain(args.tool_root)
    library = liberty_cells(toolchain.liberty)
    stage, source_hashes = stage_source(output)
    available = sorted(os.sched_getaffinity(0))
    if args.reserved_cpu is not None:
        if args.reserved_cpu in available:
            parser.error("--reserved-cpu must already be excluded from the current process affinity")
        reserve = args.reserved_cpu
        worker_cpus = available[:63]
        reservation_source = "external launcher"
    else:
        reserve = available[-1]
        worker_cpus = available[:-1][:63]
        reservation_source = "standalone synthesis runner"
    if not worker_cpus:
        parser.error("At least two allowed CPUs are needed to reserve one")
    selected = configs(args.matrix)
    workers = min(args.workers, len(selected), len(worker_cpus))
    partitions = [worker_cpus[index::workers] for index in range(workers)]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    shutil.copyfile(Path(__file__), output / "invoked_synthesize.py")
    shutil.copyfile(Path(__file__).with_name("toolchain.py"), output / "invoked_toolchain.py")
    receipt = {"status": "RUNNING", "matrix": args.matrix, "started_at_utc": utc_now(),
               "expected_top_sha256": args.expected_top_sha256,
               "base_commit": commit, "source_sha256": source_hashes,
               "runner_sha256": sha256(Path(__file__)),
               "toolchain_helper_sha256": sha256(Path(__file__).with_name("toolchain.py")),
               "toolchain": toolchain.metadata(), "constraints": CONSTRAINTS,
               "resource_policy": {"workers": workers, "max_workers": 63,
                                   "worker_affinities": partitions, "reserved_cpu": reserve,
                                   "reservation_source": reservation_source,
                                   "wall_time_cap": None, "minimum_free_disk_bytes": 1 << 30},
               "scope": "Complete RTL mapped to Nangate45 typical reference cells; pre-layout, not DRAM PDK",
               "runs": []}
    write_summary(output, receipt)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pending = {pool.submit(synthesize, config, stage, output, toolchain, library,
                               partitions[index % workers]): config
                   for index, config in enumerate(selected)}
        for future in as_completed(pending):
            config = pending[future]
            try:
                result = future.result()
            except Exception as error:
                result = {**config, "name": run_name(config), "status": "FAILED", "error": str(error)}
            receipt["runs"].append(result)
            receipt["runs"].sort(key=lambda item: item["name"])
            write_summary(output, receipt)
            print(json.dumps({key: value for key, value in result.items()
                              if key in ("name", "status", "error", "total_area_liberty_units",
                                         "cells", "flops", "wns_ns", "constraint_status")}), flush=True)
    if any(sha256(stage / path) != digest for path, digest in source_hashes.items()):
        raise RuntimeError("Immutable staged source changed during synthesis")
    receipt["status"] = "DONE" if all(row["status"] == "DONE" for row in receipt["runs"]) else "FAILED"
    receipt["all_timing_met"] = all(row.get("timing_met", False) for row in receipt["runs"])
    receipt["source_changed_since_staging"] = [path for path, digest in source_hashes.items()
                                              if sha256(ROOT / path) != digest]
    receipt["completed_at_utc"] = utc_now()
    write_summary(output, receipt)
    raise SystemExit(0 if receipt["status"] == "DONE" else 1)


if __name__ == "__main__":
    main()
