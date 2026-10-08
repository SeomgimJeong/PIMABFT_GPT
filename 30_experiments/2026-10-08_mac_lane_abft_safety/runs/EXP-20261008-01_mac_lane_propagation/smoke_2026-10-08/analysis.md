# MAC-lane propagation — executed software model

All table counts concern group decisions under ideal independent exact-wide checksums. S4/S16 scheduling is illustrative; these are not LPDDR6-PIM hardware measurements.

| Map | G | r | All groups | Data-affected groups | q>1 groups | CE | DUE | SDC | Wrong correction accepted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S16 | 4 | 2 | 66240 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 4 | 3 | 66240 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 8 | 2 | 33120 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 8 | 3 | 33120 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 16 | 2 | 16560 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 16 | 3 | 16560 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S16 | 32 | 2 | 8280 | 7604 | 6860 | 744 | 5297 | 1563 | 1563 |
| S16 | 32 | 3 | 8280 | 7604 | 6860 | 744 | 6860 | 0 | 0 |
| S4 | 4 | 2 | 20160 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S4 | 4 | 3 | 20160 | 14464 | 0 | 14464 | 0 | 0 | 0 |
| S4 | 8 | 2 | 10080 | 7603 | 6861 | 742 | 5301 | 1560 | 1560 |
| S4 | 8 | 3 | 10080 | 7603 | 6861 | 742 | 6861 | 0 | 0 |
| S4 | 16 | 2 | 5040 | 4004 | 3658 | 346 | 2894 | 764 | 764 |
| S4 | 16 | 3 | 5040 | 4004 | 3658 | 346 | 3658 | 0 | 0 |
| S4 | 32 | 2 | 2520 | 2118 | 1911 | 207 | 1559 | 352 | 352 |
| S4 | 32 | 3 | 2520 | 2118 | 1911 | 207 | 1911 | 0 | 0 |

## Decision-relevant observations

- S4 persistent faults with G>=8 produced 24860 q>1 group observations (r configurations reuse the same fault events).
- S16 with G<=16 produced 0 q>1 observations. This mapping property is conditional on one lane-local fault.
- Synthetic coupled data/checksum controls produced 240 wrong accepted groups; these are algebraic counterexamples, not physical frequencies.
- CE counts accepted data equal to golden after an initial data error. SDC counts any accepted wrong data; wrong accepted correction is its correction subset.
- DUE means requested retry. Checkpoint restore, lane remap, and retry success are not simulated.
- No-effect cases, operation changes, and data-clean cases have different denominators; inspect results.csv and fault_cases.csv.
- Ratios pooled here are descriptive of this specified sweep. No iid confidence claim is made for these correlated reused events.
- The r/G ratio is checksum-row count only. FP8, actual checksum hardware, storage, area, latency and energy require further models.

## Software validation

Independent Python/probe checks: 18195; distance configurations: 32; status: PASS.
Independent operation-level MAC fixture replays: 60.
