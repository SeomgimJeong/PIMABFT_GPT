# EXP-20261011-01_cell_repair_epochs — validate

Run status: **DONE**. Completed jobs: 2/2.

The gate is counted as a separate job. Only independently validated DONE shards enter the summary; failed/partial shards remain available separately.

| Recorded outcome | Case records |
|---|---:|
| ACCEPTED | 1100 |
| DUE | 240 |

| Candidate | Scope | Method | Records | Wrong publication | Storage rewrites | Completed recovery records |
|---|---|---|---:|---:|---:|---:|
| cell | control | M0_E1 | 16 | 4 | 0 | 0 |
| cell | control | M1_E1 | 16 | 0 | 0 | 4 |
| cell | control | M2_E1 | 16 | 0 | 0 | 4 |
| cell | control | M3_E1 | 16 | 0 | 0 | 4 |
| cell | control | M3_E4 | 4 | 0 | 0 | 0 |
| cell | primary | M0_E1 | 288 | 0 | 0 | 0 |
| cell | primary | M1_E1 | 288 | 0 | 112 | 64 |
| cell | primary | M2_E1 | 288 | 0 | 112 | 64 |
| cell | primary | M3_E1 | 288 | 0 | 144 | 0 |
| cell | primary | M3_E4 | 120 | 0 | 60 | 36 |

These are recorded policy outcomes, including paired comparator rows and explicitly labeled negative controls. They are not independent physical error-rate samples.

Detailed per-case results and witnesses: `gate/` and `shards/`. Source/binary hashes, configuration, commands and validation receipts are retained; source files and executables are not copied per run.

Exact integer T=0 software evidence only. Native FP8 matching, empirical thresholds, task quality, hardware dispatch and physical latency/area/energy remain unvalidated.
