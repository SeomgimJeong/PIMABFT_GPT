# EXP-20261011-02_spatial_mac_planes — validate

Run status: **DONE**. Completed jobs: 2/2.

The gate is counted as a separate job. Only independently validated DONE shards enter the summary; failed/partial shards remain available separately.

| Recorded outcome | Case records |
|---|---:|
| CORRECTED | 2181 |
| PASS | 1026 |

| Candidate | Scope | Method | Records | Wrong publication | Storage rewrites | Completed recovery records |
|---|---|---|---:|---:|---:|---:|
| B4_N16 | control | direct | 2 | 2 | 0 | 0 |
| B4_N16 | control | subtractive | 2 | 2 | 0 | 0 |
| D2 | control | d2 | 1 | 1 | 0 | 1 |
| D2 | supported | d2 | 310 | 0 | 0 | 51 |
| F4 | supported | direct | 294 | 0 | 0 | 0 |
| F4 | supported | subtractive | 294 | 0 | 0 | 0 |
| F4_PARTIAL_REUSE | control | direct | 1 | 1 | 0 | 0 |
| F4_PARTIAL_REUSE | control | subtractive | 1 | 1 | 0 | 0 |
| F4_PRIMARY_REUSE | control | direct | 1 | 1 | 0 | 0 |
| F4_PRIMARY_REUSE | control | subtractive | 1 | 1 | 0 | 0 |
| L2_N16 | supported | direct | 286 | 0 | 0 | 0 |
| L2_N16 | supported | subtractive | 286 | 0 | 0 | 0 |
| L2_P8 | supported | direct | 294 | 0 | 0 | 0 |
| L2_P8 | supported | subtractive | 294 | 0 | 0 | 0 |
| R4_N16 | supported | direct | 282 | 0 | 0 | 0 |
| R4_N16 | supported | subtractive | 282 | 0 | 0 | 0 |
| R4_P8 | supported | direct | 286 | 0 | 0 | 0 |
| R4_P8 | supported | subtractive | 286 | 0 | 0 | 0 |
| R4_P8_LEAK | control | direct | 1 | 1 | 0 | 0 |
| R4_P8_LEAK | control | subtractive | 1 | 1 | 0 | 0 |
| SHARED_RECOMBINER | control | direct | 1 | 1 | 0 | 0 |
| SHARED_RECOMBINER | control | subtractive | 1 | 1 | 0 | 0 |

These are recorded policy outcomes, including paired comparator rows and explicitly labeled negative controls. They are not independent physical error-rate samples.

Detailed per-case results and witnesses: `gate/` and `shards/`. Source/binary hashes, configuration, commands and validation receipts are retained; source files and executables are not copied per run.

Exact integer T=0 software evidence only. Native FP8 matching, empirical thresholds, task quality, hardware dispatch and physical latency/area/energy remain unvalidated.
