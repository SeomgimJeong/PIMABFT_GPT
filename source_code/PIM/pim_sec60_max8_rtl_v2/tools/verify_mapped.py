#!/usr/bin/env python3
"""Validate one complete mapped decoder with Liberty-derived functional cells.

Reads a combined run with completed RTL simulation and one completed mapping:
its immutable mapping, reference/TB snapshot, coefficient source and seed. The
remaining synthesis sweep may continue. The caller selects a completed configuration;
its full parameters and frozen reference testbench are retained. Zero-delay simulation makes no timing claim.
Existing evidence is never overwritten; subprocesses have no wall-time cap.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from toolchain import DEFAULT_ROOT, get_toolchain
from simulate import TOP_PARAMETERS,config_key




def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def snapshot_file(source: Path, destination: Path) -> str:
    content = source.read_bytes()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    if sha(source) != digest:
        raise RuntimeError(f"Input changed during staging: {source}")
    return digest


def cell_smoke() -> str:
    return """`timescale 1ns/1ps
module tb_cellmodels;
reg ck=0,rn=1,sn=1,d=0; wire qr,qnr,qs,qns;
DFFR_X1 r(.CK(ck),.RN(rn),.D(d),.Q(qr),.QN(qnr));
DFFS_X1 s(.CK(ck),.SN(sn),.D(d),.Q(qs),.QN(qns));
initial begin
  #1;rn=0;sn=0;
  #1;if(qr!==0||qnr!==1||qs!==1||qns!==0)$fatal(1,"clockless async reset/preset");
  #1;ck=1;
  #1;if(qr!==0||qnr!==1||qs!==1||qns!==0)$fatal(1,"async reset/preset hold");
  ck=0;rn=1;sn=1;d=1;#1;ck=1;
  #1;if(qr!==1||qnr!==0||qs!==1||qns!==0)$fatal(1,"capture one");
  ck=0;d=0;#1;ck=1;
  #1;if(qr!==0||qnr!==1||qs!==0||qns!==1)$fatal(1,"capture zero");
  ck=0;#1;rn=0;sn=0;
  #1;if(qr!==0||qnr!==1||qs!==1||qns!==0)$fatal(1,"repeat clockless async reset/preset");
  $display("ASYNC_CELL_MODELS_PASS");$finish;
end
endmodule
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True,
                        help="combined run with completed RTL simulation and target mapping")
    parser.add_argument("--config",default="auto",help="configuration name/label, or auto from selection.json")
    parser.add_argument("--output", type=Path, help="fresh proof directory; default RUN/mapped_validation")
    parser.add_argument("--tool-root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    combined = args.run.resolve()
    output = (args.output or combined / "mapped_validation").resolve()
    if output.exists() and any(output.iterdir()):
        parser.error("Choose a fresh empty proof directory to preserve prior evidence")
    output.mkdir(parents=True, exist_ok=True)
    receipt_path = output / "summary.json"
    receipt = {"status": "RUNNING", "started_at_utc": now(), "combined_run": str(combined),
               "config_request": args.config,
               "scope": "One selected complete mapped graph; zero-delay functionality, no SDF or timing claim",
               "resource_policy": {"wall_time_cap": None, "parallel_simulators": 1},
               "commands": [], "workloads": []}

    def save() -> None:
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")

    def run(command, log: str, *, env=None) -> str:
        command = list(map(str, command))
        start = time.monotonic()
        with (output / log).open("w") as handle:
            handle.write("COMMAND " + json.dumps(command) + "\n")
            handle.flush()
            proc = subprocess.run(command, cwd=output, env=env,
                                  stdout=handle, stderr=subprocess.STDOUT)
        record = {"command": command, "cwd": str(output), "log": log,
                  "returncode": proc.returncode, "elapsed_seconds": time.monotonic() - start}
        receipt["commands"].append(record)
        save()
        if proc.returncode:
            raise RuntimeError(f"Command failed: inspect {output / log}")
        return (output / log).read_text()

    save()
    try:
        simulation = combined / "simulation"
        synthesis = combined / "synthesis"
        simulation_receipt_bytes = (simulation / "verification_summary.json").read_bytes()
        synthesis_receipt_bytes = (synthesis / "synthesis_summary.json").read_bytes()
        sim_receipt = json.loads(simulation_receipt_bytes)
        synth_receipt = json.loads(synthesis_receipt_bytes)
        if sim_receipt["status"] != "PASS" or synth_receipt["status"] not in ("RUNNING", "DONE"):
            raise RuntimeError("Completed RTL simulation and a running/completed synthesis campaign are required")
        # Other mapping jobs may still append to the campaign receipt. Freeze
        # the exact metadata read here; the selected metrics/netlist and staged
        # RTL are independently checked below and must already be complete.
        (output / "inputs").mkdir(parents=True, exist_ok=True)
        (output / "inputs/simulation_summary_at_start.json").write_bytes(simulation_receipt_bytes)
        (output / "inputs/synthesis_summary_at_start.json").write_bytes(synthesis_receipt_bytes)
        receipt["campaign_synthesis_status_at_start"] = synth_receipt["status"]
        receipt["campaign_synthesis_receipt"] = str(synthesis / "synthesis_summary.json")
        tb_snapshot = simulation / "source_snapshot"
        rtl_snapshot = synthesis / "staged_source"
        requested=args.config
        if requested=="auto":
            selection=json.loads((combined/"selection.json").read_text())
            chosen=selection.get("winner") or selection.get("provisional_cycle_only_candidate")
            if chosen is None:
                raise RuntimeError("No eligible/cycle-only candidate in selection.json; choose --config explicitly")
            requested=chosen["name"] if isinstance(chosen,dict) else str(chosen)
        matches=[r for r in synth_receipt["runs"] if r.get("name")==requested or r.get("label")==requested]
        if len(matches)!=1 or matches[0].get("status")!="DONE":
            raise RuntimeError("The requested mapped configuration must have completed exactly once")
        target=matches[0]
        receipt["config"]=target["name"]
        receipt["parameters"]={"FETCH_MODE":target["fetch_mode"],**{v:target[k] for k,v in TOP_PARAMETERS.items()}}
        mapped = synthesis / target["name"]
        metrics = json.loads((mapped / "metrics.json").read_text())
        assert metrics["status"] == "DONE"
        assert config_key(metrics)==config_key(target), "Mapped parameter key differs from selected target"
        tool = get_toolchain(args.tool_root)
        tool_metadata = tool.metadata()
        assert sha(tool.liberty) == synth_receipt["toolchain"]["liberty"]["sha256"], \
            "Functional models must use the same Liberty as mapping"
        assert tool_metadata["tool_binary_sha256"]["yosys"] == \
            synth_receipt["toolchain"]["tool_binary_sha256"]["yosys"], \
            "Functional model generator must use the pinned mapping Yosys"
        for name, digest in synth_receipt["source_sha256"].items():
            assert sha(rtl_snapshot / name) == digest, f"Mapped source changed: {name}"
            if name in sim_receipt["source_sha256"]:
                assert sim_receipt["source_sha256"][name] == digest, \
                    f"Simulation and mapping source differ: {name}"
        for name, digest in sim_receipt["source_sha256"].items():
            assert sha(tb_snapshot / name) == digest, f"Simulation source changed: {name}"

        seed = sim_receipt["seed"]
        receipt.update({"seed": seed, "toolchain": tool_metadata,
                        "mapped_cells": metrics["cells"],
                        "mapped_sequential_cell_counts": {name: count for name, count in metrics["cell_counts"].items()
                                                          if name.startswith(("DFF", "SDFF", "DLH", "DLL"))},
                        "base_commit": sim_receipt.get("base_commit")})
        sources = [mapped / "mapped.json", mapped / "mapped.v", mapped / "metrics.json",
                   output / "inputs/simulation_summary_at_start.json",
                   output / "inputs/synthesis_summary_at_start.json",
                   tb_snapshot / "verification/tb_sec60.sv", tb_snapshot / "verification/reference.py",
                   tb_snapshot / "verification/generate_vectors.py", rtl_snapshot / "coefficients.json",
                   tool.liberty, tool.yosys, Path(__file__).resolve(), Path(__file__).with_name("toolchain.py")]
        receipt["input_sha256"] = {str(path): sha(path) for path in sources}
        staged_hashes = {}
        for source, name in ((Path(__file__).resolve(), "invoked_verify_mapped.py"),
                             (Path(__file__).with_name("toolchain.py"), "invoked_toolchain.py"),
                             (mapped / "mapped.v", "mapped.v"),
                             (rtl_snapshot / "coefficients.json", "inputs/coefficients.json"),
                             (tb_snapshot / "verification/tb_sec60.sv", "inputs/tb_sec60.sv"),
                             (tb_snapshot / "verification/reference.py", "inputs/reference.py"),
                             (tb_snapshot / "verification/generate_vectors.py", "inputs/generate_vectors.py")):
            staged_hashes[name] = snapshot_file(source, output / name)
        receipt["staged_sha256"] = staged_hashes
        save()

        model_script = output / "generate_cellmodels.ys"
        # These quoted strings are parsed by Yosys, never interpolated into a
        # shell command. They permit proof directories containing spaces.
        model_script.write_text(f"read_liberty -ignore_miss_func {json.dumps(str(tool.liberty))}\n"
                                f"write_verilog -noattr {json.dumps(str(output / 'cellmodels.v'))}\n")
        run([tool.yosys, "-Q", "-T", "-s", model_script], "generate_cellmodels.log", env=tool.environment())
        models = (output / "cellmodels.v").read_text()
        for module, event, assignment in (("DFFR_X1", "RN", "IQ <= 0;"),
                                           ("DFFS_X1", "SN", "IQ <= 1;")):
            body = models.split(f"module {module}(", 1)[1].split("endmodule", 1)[0]
            assert f"always @(posedge CK or negedge {event})" in body and assignment in body
        receipt["cellmodels"] = {"method": "Pinned Yosys read_liberty -ignore_miss_func without -lib; write_verilog -noattr",
                                 "liberty_sha256": sha(tool.liberty), "verilog_sha256": sha(output / "cellmodels.v"),
                                 "delays": "none; functional zero-delay models"}
        (output / "tb_cellmodels.sv").write_text(cell_smoke())
        run(["iverilog", "-g2012", "-s", "tb_cellmodels", "-o", "cellmodels_smoke.vvp",
             "cellmodels.v", "tb_cellmodels.sv"], "cellmodels_compile.log")
        assert "ASYNC_CELL_MODELS_PASS" in run(["vvp", "cellmodels_smoke.vvp"], "cellmodels_smoke.log")
        receipt["async_cell_models_smoke"] = "PASS"

        original_tb=(output / "inputs/tb_sec60.sv").read_text()
        pattern=r"sec60_top\s*#\(.*?\)\s+dut\s*\("
        assert len(re.findall(pattern,original_tb,re.S))==1
        adapted=re.sub(pattern,"sec60_top dut (",original_tb,flags=re.S)
        # Yosys flattened generated scopes retain public aliases as escaped
        # identifiers. Preserve the exact observation/assertion behavior by
        # changing only their spelling; never drop the phase-reset probes.
        aliases=[]
        def flatten_probe(match):
            aliases.append(match.group(1))
            return "dut.\\"+match.group(1)+" "
        adapted=re.sub(r"\bdut\.([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+)",flatten_probe,adapted)
        telemetry="if (dut.raw_req_valid && !dut.raw_req_ready) candidate_wait_cycles = candidate_wait_cycles + 1;"
        assert adapted.count(telemetry)==1
        adapted=adapted.replace(telemetry,"// Internal ready node is optimized away; coverage is unavailable here.")
        adapted=adapted.replace('$display("CANDIDATE_WAIT_CYCLES=%0d", candidate_wait_cycles);',
            '$display("CANDIDATE_WAIT_CYCLES=UNAVAILABLE_OPTIMIZED_INTERNAL_NODE");')
        assert adapted.count("$fatal")==original_tb.count("$fatal"),"A functional assertion was removed"
        (output / "tb_sec60_mapped.sv").write_text(adapted)
        receipt["testbench_adapter"]={"original_sha256":sha(output/"inputs/tb_sec60.sv"),
            "adapted_sha256":sha(output/"tb_sec60_mapped.sv"),
            "change":"Remove mapped DUT parameter override; spell generated-scope probes as Yosys escaped public aliases. Functional assertions/reset probes/stimulus unchanged; unavailable internal coverage counter explicitly omitted.",
            "flattened_probe_aliases":aliases,
            "candidate_wait_coverage":"UNAVAILABLE: ABC removes the internal ready node; measured in RTL only",
            "functional_assertions_preserved":adapted.count("$fatal")==original_tb.count("$fatal")}
        mapping="factored" if target["mapping"] else "sequential"
        vectors=output/("vectors_"+mapping)
        text=run([sys.executable,output/"inputs/generate_vectors.py","--coefficients",
            output/"inputs/coefficients.json","--output",vectors,"--seed",str(seed),"--mapping",mapping],"generate_vectors.log")
        manifest=json.loads(text.splitlines()[-1]);vector_count=manifest["count"]
        assert vector_count==sim_receipt["vector_manifests"][str(target["mapping"])]["count"]
        receipt["vector_manifest"]=manifest
        receipt["fixture_sha256"]={str(path.relative_to(output)):sha(path) for path in sorted(vectors.glob("*")) if path.is_file()}
        for path in vectors.glob("*.hex"):
            assert sha(path)==sha(simulation/("vectors_"+mapping)/path.name),f"Regenerated fixture differs: {path.name}"
        run(["iverilog","-V"],"iverilog_version.log")
        command=["iverilog","-g2012","-s","tb_sec60"]
        command += [f"-Ptb_sec60.{name}={value}" for name,value in receipt["parameters"].items()]
        command += ["-o","mapped_testbench.vvp","cellmodels.v","mapped.v","tb_sec60_mapped.sv"]
        run(command,"compile.log")
        total_groups=0
        for name,mode,stalls in (("functional",0,1),("stream_full",1,0),("axis_arrival",5,1)):
            sim_matches=[r for r in sim_receipt["runs"] if config_key(r)==config_key(target) and r["workload"]==name]
            assert len(sim_matches)==1 and sim_matches[0]["status"]=="PASS"
            count=sim_matches[0]["groups"];total_groups+=count
            metrics_path=output/f"{name}_cycles.csv"
            text=run(["vvp","mapped_testbench.vvp",f"+VECTORS={vectors}",f"+VECTOR_COUNT={vector_count}",
                f"+COUNT={count}",f"+MODE={mode}",f"+RANDOM_STALL={stalls}",f"+SEED={seed}",f"+METRICS={metrics_path}"],f"{name}.log")
            assert "TESTBENCH_PASS" in text,f"Missing PASS marker: {name}"
            with metrics_path.open() as handle: rows=list(csv.DictReader(handle))
            assert len(rows)==count
            original_metrics=simulation/target["name"]/f"{name}_cycles.csv"
            assert metrics_path.read_bytes()==original_metrics.read_bytes(),f"Mapped/RTL cycle difference: {name}"
            receipt["workloads"].append({"workload":name,"status":"PASS","groups":count,"mode":mode,
                "random_stall":stalls,"status_counts":{str(s):sum(int(row["status"])==s for row in rows) for s in range(4)},
                "metrics_sha256":sha(metrics_path),"mapped_vs_rtl_cycle_csv_byte_equal":True,
                "read_conflicts":int(re.search(r"READ_CONFLICTS=(\d+)",text).group(1))})
            save()
        drift = [str(path) for path in sources if sha(path) != receipt["input_sha256"][str(path)]]
        assert not drift, f"Source drift: {drift}"
        assert all(sha(output / name) == digest for name, digest in staged_hashes.items())
        receipt.update({"source_drift": drift, "status": "PASS", "total_groups": total_groups,
                        "completed_at_utc": now()})
        # Explicit output list excludes external redirected stdout, which may
        # still be open when the final receipt is printed. No self-hash cycle.
        artifact_names = ["mapped.v", "cellmodels.v", "generate_cellmodels.ys", "tb_cellmodels.sv",
                          "tb_sec60_mapped.sv", "invoked_verify_mapped.py", "invoked_toolchain.py"]
        artifact_names += [item["log"] for item in receipt["commands"]]
        artifact_names += [f"{name}_cycles.csv" for name in ("functional", "stream_full")]
        receipt["artifact_sha256"] = {name: sha(output / name) for name in sorted(set(artifact_names))}
        save()
        print(json.dumps({"status": "PASS", "config_request": args.config, "groups": total_groups,
                          "receipt": str(receipt_path), "scope": receipt["scope"]}))
    except BaseException as error:
        receipt.update({"status": "FAILED", "error": repr(error), "completed_at_utc": now()})
        save()
        raise


if __name__ == "__main__":
    main()
