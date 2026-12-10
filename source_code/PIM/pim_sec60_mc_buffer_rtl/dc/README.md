# UMC 28nm manual synthesis

Run this maintained flow directly:

```bash
cd source_code/PIM/pim_sec60_mc_buffer_rtl/dc
./run.synthesis --check
./run.synthesis
```

Or install the separate manual workspace copied from the previous SEC60 flow:

```bash
python3 source_code/PIM/pim_sec60_mc_buffer_rtl/tools/install_dc_workspace.py
cd /home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN
./run.synthesis
```

The installer preserves the original SEC60, excludes its completed outputs,
and links the new RTL and shared scripts into the new workspace. Re-running
the installer preserves existing outputs and the local `SYN/config.tcl`.

Edit `config.tcl` or pass `--period NS`. The default is 5 ns, setup uncertainty
0 ns, input/output delay 0.1 ns, input transition 0.02 ns and output load 2 fF.
The exact requested UMC28 `.db` is used; time/capacitance units and NAND2
reference area are queried from the actual loaded library. Clock/reset are
excluded from ordinary DATA input constraints and reset is false-pathed.

The compile command is `compile -map_effort high`. DC performs pre-layout
timing analysis and saves area, timing, constraint, QoR, reference and unit
reports, plus Verilog netlist, DDC and SDC. No extracted wiring, post-route
SDF or PrimeTime signoff is included. The MC's payload buffer, ports, patch
application and output path are outside this synthesized decoder boundary.

Every launch creates `OUTPUT/<UTC timestamp>_<mode>_<unique>/`; no earlier run
is deleted and no RTL snapshot is copied per run. Small scripts/config copies
and source/library SHA256 values preserve provenance. Failed and interrupted
runs remain distinguishable from completed synthesis; successful compilation
does not itself mean setup timing or every design constraint passed.

```bash
less LATEST_COMPLETED/sec60_mc_top.area.rpt
less LATEST_COMPLETED/sec60_mc_top.timing.rpt
cat LATEST_COMPLETED/metrics.json
./run.open  # Requires X11/display support.
```

`metrics.json` includes NAND2 equivalents, worst reported setup slack, actual
clock period and the source hashes. NAND2 equivalents are total cell area
divided by the actual `STQ_ND2_1` reference cell area, not a literal NAND count.
`max_area=0` is an area-minimization target and appears violated for any
nonzero-area circuit. Read `all_viol.rpt` for other remaining constraints.
