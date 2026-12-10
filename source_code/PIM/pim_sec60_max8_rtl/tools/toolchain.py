#!/usr/bin/env python3
"""Pinned, unpack-only native mapping/STA tools and Nangate45 reference library.

No global package installation is performed. Ubuntu amd64 packages are fetched
with apt-get download and unpacked under PIM_ABFT/.tools/sec60_rtl by default.
The Liberty is fetched from its pinned official OpenROAD repository revision.
This is a reference standard-cell flow, not a DRAM-process area/timing model.

Import get_toolchain(), then use its yosys/abc/sta/liberty Paths and
environment(). CLI --provision creates the isolated tree; --smoke verifies an
enabled registered adder through mapping and STA and rejects Tcl errors even
when the old OpenSTA executable returns zero.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.request

DEFAULT_ROOT = Path(__file__).resolve().parents[5] / ".tools/sec60_rtl"
PACKAGES = {
    "yosys": ("0.9-2", "b9f27c0a999753ecc12efa31ebdf97de5a0ca4f970780ddf580b8668a47e8a20"),
    "berkeley-abc": ("1.01+20211229git48498af+dfsg-2",
                     "5f9d897a2a215d36dc1526cf377910deeccf8ba62749e7abdab92a520a310219"),
    "opensta": ("0~20191111gitc018cb2+dfsg-1build1",
                "b1272a4816bc2c67098872f39820f27b4dddf640205e09a31444c71c9fe41e9e"),
}
LIB_COMMIT = "9275989ffcad3e17a1be884b31e5c9bb4a42c06e"
LIB_SHA256 = "8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1"
LIB_FILENAME = "NangateOpenCellLibrary_typical.lib"
LIB_URL = ("https://raw.githubusercontent.com/The-OpenROAD-Project/"
           f"OpenROAD-flow-scripts/{LIB_COMMIT}/flow/platforms/nangate45/lib/{LIB_FILENAME}")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_run(command, *, env=None, cwd=None) -> str:
    run = subprocess.run([str(x) for x in command], env=env, cwd=cwd,
                         text=True, capture_output=True, check=True)
    output = run.stdout + run.stderr
    if re.search(r"^Error:", output, re.M):
        raise RuntimeError(output)
    return output


@dataclass(frozen=True)
class Toolchain:
    root: Path

    @property
    def yosys(self):
        return self.root / "root/usr/bin/yosys"

    @property
    def abc(self):
        return self.root / "root/usr/bin/berkeley-abc"

    @property
    def sta(self):
        return self.root / "root/usr/bin/sta"

    @property
    def data_dir(self):
        return self.root / "root/usr/share/yosys"

    @property
    def liberty(self):
        return self.root / "lib" / LIB_FILENAME

    def environment(self):
        env = os.environ.copy()
        env["YOSYS_DATDIR"] = str(self.data_dir)
        # Explicit ABC -exe is still recommended; this permits direct commands.
        env["PATH"] = str(self.yosys.parent) + os.pathsep + env.get("PATH", "")
        return env

    def metadata(self):
        env = self.environment()
        versions = {
            "yosys": checked_run([self.yosys, "-V"], env=env).strip(),
            "abc": checked_run([self.abc, "-c", "version"], env=env).strip(),
            "opensta": checked_run([self.sta, "-version"], env=env).strip(),
        }
        return {
            "root": str(self.root),
            "paths": {name: str(getattr(self, name))
                      for name in ("yosys", "abc", "sta", "data_dir", "liberty")},
            "environment_override": {"YOSYS_DATDIR": str(self.data_dir),
                                     "PATH_prepend": str(self.yosys.parent)},
            "versions": versions,
            "tool_binary_sha256": {name: sha256(getattr(self, name))
                                   for name in ("yosys", "abc", "sta")},
            "packages": {name: {"version": version, "deb_sha256": digest}
                         for name, (version, digest) in PACKAGES.items()},
            "liberty": {"source_url": LIB_URL, "source_commit": LIB_COMMIT,
                        "sha256": sha256(self.liberty), "corner": "typical / TypTyp",
                        "temperature_c": 25.0, "voltage_v": 1.10,
                        "time_unit": "ns", "capacitance_unit": "fF",
                        "scope": "Nangate45 reference standard cells; not a DRAM PDK"},
        }


def provision(root: Path = DEFAULT_ROOT) -> Toolchain:
    root = root.resolve()
    package_dir = root / "packages"
    package_dir.mkdir(parents=True, exist_ok=True)
    extraction = root / "root"
    extraction.mkdir(exist_ok=True)
    if checked_run(["dpkg", "--print-architecture"]).strip() != "amd64":
        raise RuntimeError("Pinned native packages require amd64")
    for package, (version, digest) in PACKAGES.items():
        archive = package_dir / f"{package}_{version}_amd64.deb"
        if not archive.exists():
            checked_run(["apt-get", "download", f"{package}={version}"], cwd=package_dir)
        if sha256(archive) != digest:
            raise RuntimeError(f"Unexpected package SHA256: {archive}")
        checked_run(["dpkg-deb", "-x", archive, extraction])
    library = root / "lib" / LIB_FILENAME
    library.parent.mkdir(exist_ok=True)
    if not library.exists():
        request = urllib.request.Request(LIB_URL, headers={"User-Agent": "sec60-rtl-toolchain"})
        with urllib.request.urlopen(request) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != LIB_SHA256:
            raise RuntimeError("Downloaded Liberty SHA256 mismatch")
        library.write_bytes(content)
    toolchain = get_toolchain(root)
    metadata = toolchain.metadata()
    metadata["verified_at_utc"] = datetime.now(timezone.utc).isoformat()
    (root / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return toolchain


def get_toolchain(root: Path = DEFAULT_ROOT) -> Toolchain:
    toolchain = Toolchain(Path(root).resolve())
    for path in (toolchain.yosys, toolchain.abc, toolchain.sta,
                 toolchain.data_dir / "techmap.v", toolchain.liberty):
        if not path.exists():
            raise RuntimeError(f"Missing {path}; run tools/toolchain.py --provision")
    if sha256(toolchain.liberty) != LIB_SHA256:
        raise RuntimeError("Existing Liberty SHA256 mismatch")
    return toolchain


def smoke(toolchain: Toolchain, output: Path):
    output.mkdir(parents=True, exist_ok=True)
    output = output.resolve()
    design = output / "smoke.sv"
    design.write_text("module smoke(input clk,rst_n,en,input [7:0] a,b,"
                      "output reg[7:0] q);always @(posedge clk or negedge rst_n)"
                      "if(!rst_n)q<=0;else if(en)q<=a+b;endmodule\n")
    ys = output / "synth.ys"
    ys.write_text(f"read_verilog -sv {design}\nsynth -top smoke -noabc\n"
                  f"dfflibmap -liberty {toolchain.liberty}\n"
                  f"abc -exe {toolchain.abc} -liberty {toolchain.liberty}\nclean\n"
                  f"stat -liberty {toolchain.liberty}\n"
                  f"write_verilog -noattr -noexpr {output}/mapped.v\n")
    synthesis = checked_run([toolchain.yosys, "-Q", "-T", "-s", ys],
                            env=toolchain.environment())
    (output / "synth.log").write_text(synthesis)
    tcl = output / "timing.tcl"
    tcl.write_text(f"read_liberty {toolchain.liberty}\nread_verilog {output}/mapped.v\n"
                   "link_design smoke\ncreate_clock -name core -period 1.0 [get_ports clk]\n"
                   "set_input_delay 0.1 -clock core [get_ports {a* b* en}]\n"
                   "set_input_delay 0.0 -clock core [get_ports rst_n]\n"
                   "set_input_transition 0.02 [all_inputs]\n"
                   "set_output_delay 0.1 -clock core [all_outputs]\n"
                   "set_load 2.0 [all_outputs]\nset_false_path -from [get_ports rst_n]\n"
                   "check_setup -verbose\n"
                   "report_checks -path_delay max -format full_clock_expanded -digits 4 -group_count 3\n"
                   "report_worst_slack -digits 4\nreport_tns -digits 4\nexit\n")
    timing = checked_run([toolchain.sta, "-no_splash", "-exit", tcl],
                         env=toolchain.environment())
    (output / "timing.log").write_text(timing)
    area = re.search(r"Chip area for module .*?:\s*([0-9.]+)", synthesis)
    slack = re.search(r"^worst slack\s+([-+0-9.]+)", timing, re.M)
    if not area or not slack or "Warning:" in timing:
        raise RuntimeError("Smoke did not produce complete, warning-free timing/area evidence")
    result = {"status": "PASS", "area_liberty_units": float(area[1]),
              "wns_ns": float(slack[1]), "period_ns": 1.0,
              "scope": "tool smoke only; ideal clock, no extracted wire parasitics"}
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--provision", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    toolchain = provision(args.root) if args.provision else get_toolchain(args.root)
    metadata = toolchain.metadata()
    if args.smoke:
        metadata["smoke"] = smoke(toolchain, args.output or toolchain.root / "smoke")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
