# 20261026T160724_090569+0900 results

All 10 planned software stages completed and their independent validators passed. Latest r3 and common validation scope was selected by the user on 2026-10-26. Older r2-exclusive large matrices are excluded. Execution DONE applies to these stage slices, not to every historical proposal or native readiness.

| Stage | Independently checked cases | Seconds | Payload MiB |
|---|---:|---:|---:|
| r3_gate | 19,899 | 1.67 | 1.95 |
| r3 | 5,805 | 0.81 | 4.09 |
| routing_gate | 1,282,419 | 3.08 | 0.84 |
| routing | 25,317 | 2.22 | 17.96 |
| checkpoint | 16,048 | 2.73 | 7.11 |
| interleave | 6,186 | 0.81 | 4.41 |
| raw | 129,678 | 1.21 | 11.71 |
| authority | 1,116 | 9.06 | 0.40 |
| pum_gate | 336 | 0.91 | 1.08 |
| pq | 24,600 | 0.81 | 3.19 |

## r3_gate

19,899 exact pure-erasure/DED rejection checks passed. Selected augmented triple ranks and signed coefficient endpoints passed; constant-times-syndrome checked128 is bounded. The syndrome-quadratic shortcut is deliberately rejected for overflow. Native128 and physical owner containment remain OPEN.

[Saved stage artifacts](../../../2026-10-24_r3_format_owner/runs/EXP-20261024-01_checked_profile_gate/full_20261026T160724_090569+0900/Stage0/)

## r3

5,778 faulty records + 27 clean controls; wrong publication 0, DUE 0, source writes 0. The defective owner stays fixed over the full GEMV. Masked faults stay in the denominator. Whole-coordinate software ownership is enforced; native limbs, carries, merges and placement remain OPEN.

[Saved stage artifacts](../../../2026-10-24_r3_format_owner/runs/EXP-20261024-01_checked_profile_gate/full_20261026T160724_090569+0900/Stage1/)

## routing_gate

1,282,419 exact pure-erasure/DED rejection checks passed. Selected augmented triple ranks and signed coefficient endpoints passed; constant-times-syndrome checked128 is bounded. The syndrome-quadratic shortcut is deliberately rejected for overflow. Native128 and physical owner containment remain OPEN.

[Saved stage artifacts](../../../2026-10-26_erasure_routing/runs/EXP-20261026-01_cost_directed_erasure/full_20261026T160724_090569+0900/Stage0/)

## routing

25,272 faulty records + 45 clean controls; wrong publication 0, DUE 0, source writes 0. The defective owner stays fixed over the full GEMV. Masked faults stay in the denominator. Routing uses GIVEN_MODEL_INPUT, not independently established physical diagnosis. Policies are paired counterfactual comparisons.

[Saved stage artifacts](../../../2026-10-26_erasure_routing/runs/EXP-20261026-01_cost_directed_erasure/full_20261026T160724_090569+0900/Stage1/)

## checkpoint

13,936 logical cases = 1,872 singleton corrections + 9,256 two-word rejections + 2,808 GIVEN erasure cases. 2,112 transfer records = W 1,368 / R 372 / N 372; N is UNAVAILABLE in 186 opaque-object records. Wrong accepted outputs: 0 in these matrices. 14 W records are locally corrected but rejected by the one-correction-global policy; their candidate bytes are not a global publication. R uses one protected full-object reload (274 records). 46 additional boundary controls retain before-encode/coherent/shared-preparation escapes and after-last-check unobservability. Different stream lengths and policies are separate denominators; protected encode/commit/source retention are MODEL assumptions.

[Saved stage artifacts](../../../2026-10-24_migration_checkpoint/runs/EXP-20261024-02_common_word_gate/full_20261026T160724_090569+0900/model/)

## interleave

6,174 main window records + 12 adverse controls. The 2,667 qualified INTERLEAVE L<=D records have 0 initial failures. Across all main windows: CONTIG initially restores 495/3,087, then reloads 2,520; 72 q>=3 cases incorrectly accept a wrong tuple without triggering reload. INTERLEAVE initially restores 2,667/3,087 and reloads 420 q2 cases, ending with exact originals. The 6 persistent-stride controls remain DUE after one exposed reload. Contiguous locality is an assumed complete-slot MODEL, not physical qualification.

[Saved stage artifacts](../../../2026-10-26_migration_interleaving/runs/EXP-20261026-02_qualified_footprints/full_20261026T160724_090569+0900/model/)

## raw

43,200 StageA exposures (21,600 active), compared under N/BE/BL = 129,600 method records. All methods restored exact raw storage and preserved neighbors; protected reference/audit and a sole-cell model are prerequisites. R0 adds 78 method records: 24 reused exposures + 2 clean controls times 3 methods, not independent additional evidence. This is static storage repair, not a full chronology/recurrence or query-coverage campaign.

[Saved stage artifacts](../../../2026-10-19_raw_repair_information/runs/EXP-20261019-01_indexed_raw_repair/full_20261026T160724_090569+0900/StageA_and_R0/)

## authority

60 clean + 768 persistent + 288 transient records. Unsafe U made 12 false writes among 276 U records despite a same-path numerical recheck. The 840 PE/DA/TW/PL records made 0 writes and damaged no storage. TW and PL are protected/unreachable-path clean controls; faults target only reachable U/PE/DA audit operations. This r2 audit pilot validates write authority prerequisites; it does not select an r2 GEMV architecture.

[Saved stage artifacts](../../../2026-10-18_repair_authority/runs/EXP-20261018-01_authority_freshness_watch/full_20261026T160724_090569+0900/StageA/)

## pum_gate

336 destructive MAJ/COPY/NOT scalar arithmetic cases passed an independent interpreter. Literal scratch allocation is recorded. Only this arithmetic subgate is complete; complete G4 S/A/V ownership, primitive-fault/source-epoch matrices and native commands remain unexecuted/OPEN. This does not pass the full EXP22 Stage0.

[Saved stage artifacts](../../../2026-10-22_pum_owner_cost/runs/EXP-20261022-01_destructive_schedule/full_20261026T160724_090569+0900/Stage0_arithmetic/)

## pq

24,600 exact raw32 codec mutations reconstructed the full original word; 5 separate controls preserve the expected two-word miscorrection, conflicting-byte rejection, mismatched native-target escape and opaque NaN-looking bit patterns. Part B is complete. Native Part A remains OPEN. Part C is not executed: retained F4 validation samples do not cover the full requested physical matrix.

[Saved stage artifacts](../../../2026-10-13_native_word_checks/runs/EXP-20261013-01_pq_eligibility/full_20261026T160724_090569+0900/PartB/)

## Evidence limits

Exact integer T=0 / opaque bytes only. No FP8/T calibration, task-quality, GPU, native PIM, RTL, area, latency or energy result. Source, x, ordinary control, accepted-object association, retained references, checker/correction/publication paths are protected where declared. The checked128 software verifier and logical owner graph do not establish native implementation feasibility. Repeated runs use the same finite fixtures and do not add independent statistical evidence.
