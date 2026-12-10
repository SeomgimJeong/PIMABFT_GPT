#!/usr/bin/env python3
"""Check parameter elaboration of the two corrector arithmetic backends."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from toolchain import get_toolchain  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    if (out / "summary.json").exists():
        parser.error("Choose a fresh output directory to preserve evidence")
    out.mkdir(parents=True, exist_ok=True)
    tc = get_toolchain()
    records = []
    for shift in (0, 1):
        directory = out / f"shift{shift}"
        directory.mkdir()
        script = directory / "elaborate.ys"
        script.write_text(f"read_verilog -sv -I{ROOT}/generated {ROOT}/rtl/sec60_corrector.sv\n"
                          f"chparam -set SHIFT_ERROR {shift} sec60_corrector\n"
                          "hierarchy -check -top sec60_corrector\nproc\nopt\ncheck -assert\n"
                          f"write_json {directory}/elaborated.json\n")
        command = [str(tc.yosys), "-Q", "-T", "-s", str(script)]
        run = subprocess.run(command, env=tc.environment(), capture_output=True, text=True)
        (directory / "elaboration.log").write_text(run.stdout + run.stderr)
        if run.returncode or "ERROR:" in run.stdout + run.stderr:
            raise RuntimeError(f"Elaboration failed: {directory / 'elaboration.log'}")
        module = json.loads((directory / "elaborated.json").read_text())["modules"]["sec60_corrector"]
        names = set(module["netnames"]) | set(module["cells"])
        bezout_names = sorted(name for name in names if "g_bezout" in name or
                              "sec60_sorted_u$" in name or "sec60_sorted_v$" in name)
        counts = Counter(cell["type"] for cell in module["cells"].values())
        assert bool(bezout_names) == (shift == 0)
        assert counts.get("$mul", 0) == counts.get("$div", 0) == 0
        records.append({"shift_error": shift, "status": "PASS", "command": command,
                        "bezout_datapath_names": bezout_names, "cell_types": dict(counts),
                        "register_bits": sum(len(cell["connections"]["Q"])
                                             for cell in module["cells"].values()
                                             if "dff" in cell["type"]),
                        "arithmetic_shift_cells": counts.get("$sshr", 0)})
    result = {"status": "PASS", "scope": "Elaborated/proc/opt graph, not mapped PPA",
              "rtl_sha256": hashlib.sha256((ROOT / "rtl/sec60_corrector.sv").read_bytes()).hexdigest(),
              "runs": records}
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "runs": [{k: v for k, v in row.items()
                                                    if k not in ("command", "bezout_datapath_names")}
                                                   for row in records]}, indent=2))


if __name__ == "__main__":
    main()
