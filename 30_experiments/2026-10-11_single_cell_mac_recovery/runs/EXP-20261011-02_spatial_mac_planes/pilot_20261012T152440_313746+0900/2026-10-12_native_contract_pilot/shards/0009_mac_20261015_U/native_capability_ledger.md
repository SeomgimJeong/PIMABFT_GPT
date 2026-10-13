# Native capability obligations

| Obligation | Model | Hardware evidence |
|---|---|---|
| signed8 W/x products | defined exact integer software | OPEN |
| R16*x8 native product (N16) | hypothetical mixed width | OPEN |
| P8 signed-byte decomposition | exact clean-only low/high, INT32 dots | OPEN |
| row/plane reset and INT32 wrap/stuck persistence | explicit owner per operation | OPEN |
| remote checksum/copy placement or streaming | software PU ownership, byte ledger | OPEN |
| F4 independent pristine copies | separate operand vectors per dot, no primary/partial reuse | native copy/audit/refresh OPEN |
| healthy reconstruction/verifier/result storage | exact INT64 trusted boundary | physical protection/owner/traffic OPEN |
| matching arithmetic order/rounding | k-increasing exact INT32 software | FP/native contract OPEN |
| D2 actual A/B row remap | software row owners, retained64 bytes | command/minimum kernel/selective dispatch OPEN |
| D2 selective recovery | one row on lowest owner outside suspect pair | native row dispatch OPEN; analytical certified full third-pass uses C outside each A/B pair, publishes C only for disagreements after verification, costs24K total products, and is not executed here |
| storage audit | pristine W/R in MAC-only scope | audit/re-encode/copy bandwidth and amortization OPEN |

No trial here measures native area, energy or cycles, covers every physical full-lane failure, chooses FP8/T, or changes the user's publication policy. D2 remains a comparison requiring later design approval. W/R storage writes=0 in all modeled cases.
