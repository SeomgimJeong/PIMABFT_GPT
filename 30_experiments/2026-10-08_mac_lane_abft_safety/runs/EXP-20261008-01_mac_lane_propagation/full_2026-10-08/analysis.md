# MAC-lane propagation — executed software model

All table counts concern group decisions under ideal independent exact-wide checksums. S4/S16 scheduling is illustrative; these are not LPDDR6-PIM hardware measurements.

| Map | G | r | All groups | Data-affected groups | q>1 groups | CE | DUE | SDC | Wrong correction accepted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S16 | 4 | 2 | 3312000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 4 | 3 | 3312000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 8 | 2 | 1656000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 8 | 3 | 1656000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 16 | 2 | 828000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 16 | 3 | 828000 | 729017 | 0 | 729017 | 0 | 0 | 0 |
| S16 | 32 | 2 | 414000 | 381907 | 347110 | 34797 | 265450 | 81660 | 81660 |
| S16 | 32 | 3 | 414000 | 381907 | 347110 | 34797 | 347110 | 0 | 0 |
| S4 | 4 | 2 | 1008000 | 729030 | 0 | 729030 | 0 | 0 | 0 |
| S4 | 4 | 3 | 1008000 | 729030 | 0 | 729030 | 0 | 0 | 0 |
| S4 | 8 | 2 | 504000 | 381891 | 347139 | 34752 | 268277 | 78862 | 78862 |
| S4 | 8 | 3 | 504000 | 381891 | 347139 | 34752 | 347139 | 0 | 0 |
| S4 | 16 | 2 | 252000 | 200504 | 184344 | 16160 | 146598 | 37746 | 37746 |
| S4 | 16 | 3 | 252000 | 200504 | 184344 | 16160 | 184344 | 0 | 0 |
| S4 | 32 | 2 | 126000 | 105967 | 95550 | 10417 | 78506 | 17044 | 17044 |
| S4 | 32 | 3 | 126000 | 105967 | 95550 | 10417 | 95550 | 0 | 0 |

## Decision-relevant observations

- S4 persistent faults with G>=8 produced 1254066 q>1 group observations (r configurations reuse the same fault events).
- S16 with G<=16 produced 0 q>1 observations. This mapping property is conditional on one lane-local fault.
- Synthetic coupled data/checksum controls produced 12000 wrong accepted groups; these are algebraic counterexamples, not physical frequencies.
- CE counts accepted data equal to golden after an initial data error. SDC counts any accepted wrong data; wrong accepted correction is its correction subset.
- DUE means requested retry. Checkpoint restore, lane remap, and retry success are not simulated.
- No-effect cases, operation changes, and data-clean cases have different denominators; inspect results.csv and fault_cases.csv.
- Ratios pooled here are descriptive of this specified sweep. No iid confidence claim is made for these correlated reused events.
- The r/G ratio is checksum-row count only. FP8, actual checksum hardware, storage, area, latency and energy require further models.

## Software validation

Independent Python/probe checks: 18195; distance configurations: 32; status: PASS.
Independent operation-level MAC fixture replays: 60.
