# EXP-20261011-01_cell_repair_epochs — pilot

Run status: **DONE**. Completed jobs: 12/12.

The gate is counted as a separate job. Only independently validated DONE shards enter the summary; failed/partial shards remain available separately.

| Recorded outcome | Case records |
|---|---:|
| ACCEPTED | 239608 |
| DUE | 5628 |

| Candidate | Scope | Method | Records | Wrong publication | Storage rewrites | Completed recovery records |
|---|---|---|---:|---:|---:|---:|
| cell | control | M0_E1 | 96 | 24 | 0 | 0 |
| cell | control | M1_E1 | 96 | 0 | 0 | 24 |
| cell | control | M2_E1 | 96 | 0 | 0 | 24 |
| cell | control | M3_E1 | 96 | 0 | 0 | 24 |
| cell | control | M3_E4 | 24 | 0 | 0 | 0 |
| cell | primary | M0_E1 | 58952 | 0 | 0 | 0 |
| cell | primary | M1_E1 | 58952 | 0 | 12448 | 11400 |
| cell | primary | M2_E1 | 58952 | 0 | 12448 | 11400 |
| cell | primary | M3_E1 | 58952 | 0 | 29476 | 0 |
| cell | primary | M3_E4 | 9020 | 0 | 4510 | 1170 |

These are recorded policy outcomes, including paired comparator rows and explicitly labeled negative controls. They are not independent physical error-rate samples.

Detailed per-case results and witnesses: `gate/` and `shards/`. Source/binary hashes, configuration, commands and validation receipts are retained; source files and executables are not copied per run.

Exact integer T=0 software evidence only. Native FP8 matching, empirical thresholds, task quality, hardware dispatch and physical latency/area/energy remain unvalidated.
