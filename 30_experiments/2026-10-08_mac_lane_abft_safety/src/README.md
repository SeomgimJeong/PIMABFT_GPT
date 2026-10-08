# PIEC experiment code

These implementations execute the two October 8 proposals. Folder names match
the corresponding workspace reports; reusable arithmetic and validation live in
`common/`. All models are exact integer / prime field. FP8, physical LPDDR6-PIM
placement, DRAM timing, real retry, area and energy are not implemented here.

## Requirements

Linux, Bash, Python >=3.10 (standard library), and GCC/g++ with C++17 and 128-bit
integer support. This server was checked with Python 3.10.12 and GCC 12.3.0.
No package installation or download is needed. Matplotlib is optional for plots.

## Run

From this directory:

```bash
./run.sh validate
./run.sh smoke
```

`validate` uses UndefinedBehaviorSanitizer, independent arithmetic checks and a
small injection/sample run. `smoke` runs a 10-tile-per-family MAC smoke test and
256 events per decoder class/config. Every profile builds and runs self-tests and
Python reference validation before experiment execution.

Each experiment also has its own `run.sh`. For example:

```bash
./2026-10-08_01_explore_fault_aligned_mac_lane/run.sh pilot
./2026-10-08_02_stress_lane_checksum_common_mode/run.sh pilot
```

Profiles:

| Profile | MAC tiles per seed/family | MAC seeds | Decoder sampled events/class/config | Decoder seeds |
|---|---:|---:|---:|---:|
| validate | 1 | 1 | 64 | 1 |
| smoke | 10 | 1 | 256 | 1 |
| pilot | 10 | 5 | 1,000 | 3 |
| full | 100 | 5 | 1,000,000 | 3 |

Decoder profiles additionally enumerate all GF(257), G=4, <=2-symbol nonzero
full-codeword faults, for both r=2 and r=3. Fixed seed lists are in `runner.py`.
`full` is selectable explicitly; a successful smoke run does not imply that the
full campaign was executed. Measure pilot costs before a large campaign.

## Simulation workers

All profiles read `30_experiments/core_config.txt`. One positive integer sets the
maximum concurrent single-threaded C++ simulation processes. An empty,
comment-only or missing file selects available logical CPUs minus one (minimum
one), respecting CPU affinity. Zero, negative, malformed or multiple values fail.
The configuration is read at the start of each experiment; it does not resize
an already running pool. Set `1` for sequential execution.

MAC jobs partition seed and input family (15 jobs in full mode). Decoder jobs
partition field, G, r and seed (96 sampled jobs in full mode, plus one exhaustive
job). Constructed cases execute once per field/G/r, and exhaustive cases once
per run. Sampling seeds and event counts remain identical to sequential runs.
The worker count is capped by the number of jobs. Builds, independent reference
checks and summary generation remain sequential; the two experiments also run
sequentially, so their pools do not multiply the configured limit.

Merged CSV/JSONL evidence preserves the original engine ordering and bounded
example selection. `shards/` contains per-job data, actual configs and logs;
`parallel.json` records commands, status, worker counts and the observed peak
number of launched jobs. `manifest.json` and `source_snapshot/core_config.txt`
preserve the chosen setting. Historical runs are unchanged.

For a temporary setting, experiment-specific scripts accept
`--core-config /path/to/file`. The shared file is the normal entry point.

Pass engine overrides to the experiment-specific script. Example:

```bash
./2026-10-08_01_explore_fault_aligned_mac_lane/run.sh smoke --tiles 2 --seeds 20261008
./2026-10-08_02_stress_lane_checksum_common_mode/run.sh smoke --events 100
```

`--out /absolute/new/directory` selects a new output directory; existing
directories are rejected to preserve prior evidence. Default outputs are under
`30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-.../<profile>_<timestamp>/`, not mixed with sources.
The MAC wrapper requires positive `--fixtures`. The default 64 captures all 60
family/map/mode scenarios; smaller overrides reduce independent replay coverage,
and actual fixture counts/coverage remain in `validation.json`.

## Reproduction and interpretation

Runs save exact commands, actual configuration, source snapshot and SHA256
hashes, Git HEAD plus working-tree state, compiler/environment, logs, wall/CPU
timings, validation results, denominated CSVs and analysis. HEAD alone does not
identify uncommitted source. `manifest.json` marks failures explicitly.
Builds, reference validation and analysis execute from the saved source snapshot.

Checksum and data outputs both participate in the full codeword H=[C|-I]. The
decoder corrects only a unique one-symbol syndrome explanation. A correction
that restores the check equations can still be wrong; acceptance is compared
against the golden output. DUE is a **request for retry**, not successful replay.

In small fields, codeword residues and original signed integers are distinct
correctness targets. Raw reconstruction subtracts the centered inferred error
residue; results record its failures separately from field-space recovery.
Common-mode errors satisfying e_z=C e_y can pass with incorrect outputs.
Zero sampled SDC is not a physical reliability guarantee.
