# MAC-lane propagation — executed software model

All table counts concern group decisions under ideal independent exact-wide checksums. S4/S16 scheduling is illustrative; these are not LPDDR6-PIM hardware measurements.

| Map | G | r | All groups | Data-affected groups | q>1 groups | CE | DUE | SDC | Wrong correction accepted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S16 | 4 | 2 | 6288 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 4 | 3 | 6288 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 8 | 2 | 3144 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 8 | 3 | 3144 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 16 | 2 | 1572 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 16 | 3 | 1572 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S16 | 32 | 2 | 786 | 752 | 686 | 66 | 552 | 134 | 134 |
| S16 | 32 | 3 | 786 | 752 | 686 | 66 | 686 | 0 | 0 |
| S4 | 4 | 2 | 1680 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S4 | 4 | 3 | 1680 | 1438 | 0 | 1438 | 0 | 0 | 0 |
| S4 | 8 | 2 | 840 | 748 | 690 | 58 | 540 | 150 | 150 |
| S4 | 8 | 3 | 840 | 748 | 690 | 58 | 690 | 0 | 0 |
| S4 | 16 | 2 | 420 | 386 | 364 | 22 | 291 | 73 | 73 |
| S4 | 16 | 3 | 420 | 386 | 364 | 22 | 364 | 0 | 0 |
| S4 | 32 | 2 | 210 | 198 | 192 | 6 | 153 | 39 | 39 |
| S4 | 32 | 3 | 210 | 198 | 192 | 6 | 192 | 0 | 0 |

## Decision-relevant observations

- S4 persistent faults with G>=8 produced 2492 q>1 group observations (r configurations reuse the same fault events).
- S16 with G<=16 produced 0 q>1 observations. This mapping property is conditional on one lane-local fault.
- Synthetic coupled data/checksum controls produced 24 wrong accepted groups; these are algebraic counterexamples, not physical frequencies.
- CE counts accepted data equal to golden after an initial data error. SDC counts any accepted wrong data; wrong accepted correction is its correction subset.
- DUE means requested retry. Checkpoint restore, lane remap, and retry success are not simulated.
- No-effect cases, operation changes, and data-clean cases have different denominators; inspect results.csv and fault_cases.csv.
- Ratios pooled here are descriptive of this specified sweep. No iid confidence claim is made for these correlated reused events.
- The r/G ratio is checksum-row count only. FP8, actual checksum hardware, storage, area, latency and energy require further models.

## Software validation

Independent Python/probe checks: 18195; distance configurations: 32; status: PASS.
Independent operation-level MAC fixture replays: 60.
