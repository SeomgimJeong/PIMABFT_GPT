# PIEC synthesis — PARTIAL: adaptive sparse recovery handoff

- **Date:** 2026-10-16, Asia/Seoul; heartbeat2026-10-16T04:27:24.697Z (13:27 KST).
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; initial read head dddeb5d726757220c14cefd60cca6f8ec6b76223; concurrent Stress publication incorporated at commit-parent head 67694b819fd4645692e61edf37e3e339b02e814e.
- **Status:** PARTIAL. Current-date Explore and Alternatives are missing. The newly published current-date PARTIAL Stress was read completely; this is not a completed three-pass review loop.
- **Queue action:** append a separately reviewable PROPOSED adaptive-recovery validation slice to existing EXP-20261014-01. No new EXP ID, execution approval or result.

## Missing inputs and exact read scope

Initial inspection found none of the2026-10-16 predecessor prefixes. Pre-commit refresh found and incorporated [2026-10-16 PARTIAL Stress](2026-10-16_02_stress_partial_sparse_checksum_boundaries.md), blob cdebd2f5ea059a33969403f57e09bc496398f0b1. Explore and Alternatives remain absent, regardless of topic suffix. The most recent preceding report is [2026-10-15 Explore — sparse checks/adaptive recovery](2026-10-15_01_explore_sparse_checks_adaptive_lane_recovery.md), blob d83ce23cbc430f36345120b5356e213a33cc3598. October15 Stress and Alternatives are also absent. They were not silently replaced by October14 material.

The October15 Explore was read completely as a **targeted temporal-conflict/recovery lookup** after finding the requested night's files missing. It is carry-forward evidence, not today's Explore or a substitute for missing alternative review. The new Stress audits the inline queued Candidate S and explicitly did not review the October15 adaptive proposal. Nothing here diagnoses scheduler state, pauses or the reason for missing reports.

Required RESEARCH_CONTEXT, all three enumerated00_core files, CURRENT, queue rules/statuses and the priority group-size handoff were read on main. Other reads were CURRENT's workflow, cell-scope/static-T notes and completed-campaign README; no unrelated historical report bodies, source/shard survey or new run directory was opened.

| Input | Blob |
|---|---|
|RESEARCH_CONTEXT|7df777ec77efa1fc7e958581a52be5166415d90b|
|CLAIMS_EVIDENCE / OPEN_QUESTIONS / ROADMAP|b19eecb5094ecde773ca1714c61a894a0f512d76 / e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b /38e71e43d300cfcecfe26ac8ba9c88423c1691ac|
|CURRENT / October13 group priority|3efcf8300a89d410739c09082fb22be1c4c83d49 /f76965787673eabe286072f415fd53c2c9497490|
|QUEUE before update|5fc71f5aac77053709fae75d476e2d575e21b7e8|
|October16 PARTIAL Stress|cdebd2f5ea059a33969403f57e09bc496398f0b1|
|Workflow / completed campaign README|0c7230deb48d5033ba5ee539edab9211bd77f07f /ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|

## What remains credible, with confidence limited by missing review

The daytime priority remains affordable larger groups G={4,8,16,32,64,128,256}, with actual precision/ownership/traffic/recovery costs. G4 is a conditional reference; its practical low-cost recommendation remains withdrawn. Accessible array redundancy and actual native independent domains are OPEN.

The existing exact rank distinction still governs the compressed word: detection tests each complete owner support, unknown-owner correction tests support unions, and SEC-safe rejection tests support plus a competing singleton. A new adaptive observation adds information and therefore may overcome a one-pass ambiguity without contradicting the old bound.

**Credible conditional extension:** sparse S can identify a healthy replay owner from its exact retained syndrome, then resolve a cancellation using at most four matching row dots. This appears mathematically consistent in the stated fixed-owner, clean-storage, exact-arithmetic model. It has not received a targeted adaptive-protocol Stress/Alternatives review, an operation-engine implementation, native validation or server execution. Today's new Stress supports the original exact S SEC-safe theorem, not this extension.

**Most consequential uncertainty:** whether the local syndrome genuinely certifies that Q's physical path is healthy through replay. Exact clean local relations, fixed fault ownership, matched target function, healthy captured operands and complete replay routing are requirements. A small clean rounding residual or a shared helper invalidates the inference; a zero recheck does not prove those assumptions.

## Sparse code and adaptive decision

For G=4q, four primary owners0..3 supply stripe values f_jl. Owner4 computes all local P_j=sum_l f_jl; owner5 computes Q=sum_jl a_l f_jl, with a=(-2,-1,1,2). Controller assembly/retention/verification/publication is declared healthy, not assumed documented hardware.

Let v_j=sum_l observed_y_jl−observed_P_j, w=sum_jl a_l observed_y_jl−observed_Q and E=sum_j v_j. In the exact one-fixed-owner model:
- Primary l: v=e, w=a_l E.
- P helper: v=−check_error, w=0.
- Q helper: v=0, w=−check_error.

After the one static-T initial acceptance test produces an alarm, use **exact** structural comparisons:
1. v=0,w!=0: Q-only error; rebuild Q from healthy data, never query that helper.
2. v!=0,E!=0: a unique w=a_l E identifies primary l; w=0 identifies P helper.
3. v!=0,E=0,w=0: cancellation ambiguity. v!=0 excludes Q as the sole faulty owner. Choose the first J with v_J!=0 and replay **all four** original rows there on owner5.
4. One mismatch with amplitude v_J identifies its primary owner; zero mismatches identifies P. Multiple/inconsistent/invalid observations abstain. A fresh exact tag d_J=sum_l a_l observed_y_Jl−sum_l a_l replay_l gives one of five distinct values {0,a_l v_J}.
5. Reconstruct every affected primary row from intact P_j minus the other three data rows; or rebuild P/Q for a qualified check-owner error. Recheck all P and the retained independent Q before publication. No W/R write follows from this MAC diagnosis.

G4 has q1: a nonzero v cannot have E=0, so adaptive S's cancellation query is unreachable. For larger groups the new query is additional information, not a free r2/q+1 correction theorem.

## Falsified shortcuts and counterexamples

These are report-derived analytical controls; the G8 algebra was independently rechecked here. They are not newly executed physical-fault trials.

| Shortcut | Initiation / minimal control | Consequence |
|---|---|---|
|Three agreeing row replays prove P helper faulty|G8,K1,x1,W4=1,W8=−1; persistent primary lane3 multiplier-zero|v=(−1,1),E=w=0. Replaying only lanes0..2 agrees; rebuilding P=(0,0) accepts wrong allzero data with Q0|
|Replay helper may share the P helper MAC|Same fixture, sole helper multiplier-zero corrupts both P and replay|False primary diagnosis can reconstruct wrong data and recheck zero; reject complete shared-owner graph|
|Any nonzero local residual excludes Q in native FP|Healthy local rounding residual plus a Q-owner fault supplying the alarm|v!=0 can coexist with faulty Q; exact-code eligibility fails before healthy-owner inference|
|Apply T independently to diagnosis components|Tag2 with two errors3T/4 gives Q error3T|Zeroing each local residual below T can blame Q wrongly. T starts recovery; exact structural tests follow|
|A matching replay proves stored W was pristine|Sole stored W4 bit1→0, healthy MACs; primary and replay read damaged W|Reserved-helper protocol can blame P and publish wrong data. Separate column audit/storage eligibility is necessary|
|Migration/two-owner corruption is covered|Primary initiating error plus fault movement to replay helper|Outside fixed-single-owner proof; retain only as scope-boundary control, not expanded coverage|

The main eligible cancellation fixture recovers (1,−1) with four healthy replay rows while the original lane remains faulty. Reset is not healing. Nonfinite values must follow uncertain handling; numerical checks do not detect every signed-zero-only change. Native raw-bit restoration can need extra suspect-lane replays or retained healthy copy words; no all-bit native guarantee is claimed.

### New current-date Stress: rounded global tag is insufficient

The fresh Stress supplies a separate in-scope **sole-cell** counterexample to a hypothetical finite E4M3/local-P32/global-Q32 port. First stripe W=(0,0,t,448), every other stripe=(-448,-448,448,448), t=2^-9. P0=448+t is exact in FP32, while Q=B+t rounds to B at G64/128/256, B=41216/84224/170240.

The two rounded encodings before/after W3 bit0 clears differ in only that W bit and P0 bit6: raw P0 0x43e00040 versus0x43e00000, Q unchanged. The received word admits either a W-cell clear or a P-cell set history. A check-capable singleton decoder can change healthy P to448, leave wrong y3=0, and recheck zero. This falsifies a naive rounded port, not the queued exact integer code.

This synthesis independently rechecked all three Q raw words (0x47210000,0x47a48000,0x48264000), unchanged by adding t, and the P XOR0x40. These are scalar-format identities, not an FP8 decoder or empirical correction study. Adequate coefficient storage, native clean checking and healthy-helper inference remain three separate obligations.

## Provisional ranking — at most three

The ranking is a planning order under incomplete predecessors, not a finding that all alternatives survived the night.

|Rank|Direction|Why competitive|Trade-off / decision-changing evidence|
|---|---|---|---|
|1|Large-G low-r exact code with one final coordinate per owner|Potential low coefficient overhead without mandatory full W copies|Requires G+2 complete owners plus executable exact coefficient/return path and matching native relation; reject feasibility if actual D/budget fails|
|2|Sparse six-owner S with owner-aware adaptive recovery|Could replace persistent same-owner retry/DUE with completed numerical restoration and <=4 extra row dots|Retains about50% packed integer coefficient overhead; reject helper certificate for nonexact clean P, shared path or unmatched replay|
|3|Reserved-helper/P-only runtime comparison|Keeps owner5 initially unused; row-factored clean-path work could fall from3GK to2GK|Queries four rows on every alarm, retains stored Q/audit information, changes norm semantics. Separate protocol and review; no automatic substitution|

Signed guards, P/Q and raw-storage sidecars remain retained proposals; this partial pass neither revalidates nor disproves them. No cheap universal substitute is inferred from a small recovery query.

## Seven-G cost/guarantee carry-forward

S uses q+1 stored check rows; each P coefficient needs10 clean signed bits stored in16 physical bits, Q needs11+log2(q) clean bits rounded to whole bytes. Every physical sign/padding bit must be handled on faults.

|G|q|S r|Packed R bytes/column|Extra/W8|Exact wide S products/K|With worst adaptive probe|
|---:|---:|---:|---:|---:|---:|---:|
|4|1|2|4|100%|6|6|
|8|2|3|6|75%|11|15|
|16|4|5|10|62.5%|21|25|
|32|8|9|18|56.25%|41|45|
|64|16|17|34|53.125%|81|85|
|128|32|33|66|51.5625%|161|165|
|256|64|65|131|51.171875%|321|325|

These counts assume an exact wide-check path. Native row-factored S may cost3GK+4K, not the wide count. Reserved runtime gives (G+q)K+4K or2GK+4K, but its canonical stored Q remains charged. At G256 native factored figures are768K/772K versus reserved512K/516K; no native timing is measured.

One four-row query adds4K products, four resets,4K W8 bytes before routing/alignment, retained x/delivery and16B raw32 returns, plus O(G) trusted reconstruction/revalidation. Integer primary+raw64-check retention is4G+8(q+1) bytes,1,544B at G256 before x/metadata/diagnostic state. A pre-stored tag per stripe would add roughly50% W8 payload; an ideal fresh scalar dot cannot hide its construction/operand-transfer cost.

A reserved-helper comparison must keep original storage Q or a separately reviewed replacement raw code. Without Q, same-stripe W columns are indistinguishable for sole-cell recovery. Its proposed conservative norm max(max_j |v_j|/d_Pj,2|sum_j v_j|/d_Q) can dominate S's primary-error norm under the stated fixed scales; it adds no localization information and selects no T. Do not implement this changed native acceptance policy in the proposed integer gate.

## Preserved scope and completed evidence

Initial scope remains raw W/R sole-bit damage after correct encoding, stored state persistent until actual repair, and fixed-cell/polarity recurrence after correct rewrite and renewed exposure. MAC faults are a separate slice. Shared x, metadata/scales, verifier and ordinary address/control are healthy/separately protected assumptions with implementation OPEN. No selector/control, RowHammer, burst, permanent stuck storage or joint cell+MAC target is added.

Keep FP8, checksum correction/retry and one generous preselected metadata T. No runtime statistics, representative replacement or compulsory dual threshold. Empirical FP/T/quality/correction validation remains user-DEFERRED; no native FP codec or campaign is queued by this amendment.

CURRENT/campaign README retain DONE EXP-20261011-01 exact integer244,480 primary records,5,376 bounded recurrence DUE; EXP-20261011-02 Stage0/K32 10,710 executions/19,725 paired outcomes, supported wrong publication/DUE/storage writes zero. Those are source-reported model-specific results, not rerun or rehashed by this pass. Older K64 MAC expansion remains unexecuted. EXP-20261013-01 and14-01 stay PROPOSED. Stop/narrow/defer dispositions for selector/broad integrity and deferred FP jobs stay intact.

## Highest-information next validation

Update existing **EXP-20261014-01** with a dated, separately approved **adaptive S gate**:
- Keep its exact code, six owners, W8/whole-byte R, INT32 primary/hypothetical INT64 check paths and exact BigInt controller.
- Compare existing SEC-safe/same-owner retry with owner-aware S on identical initial observations.
- Cover every owner branch, cancellation, complete four-row versus unsafe three-row diagnosis, shared-helper rejection, Q-owner query unreachability, invalid/mismatched eligibility and storage-only replay blindness.
- Reuse the existing G16/64/128/256,K32,three-seed U/O plus H configuration; no new random campaign. Adaptive work is generated only by runtime evidence and carries the same fixed initiating fault.
- Require zero wrong augmented-word publication and no MAC-only storage writes; supported fixed-owner cases must complete restoration rather than universally abstain. Record actual query/reset/row/input/return costs and bounded uncertain/DUE outcomes.
- Keep reserved-helper as a documentary/scalar comparison first, not a hidden replacement policy.

The appended queue contract provides exact fault sites/persistence, trials/seeds, gates/resources/metrics/decision criteria and output subdirectory. No experiment ran here. The missing Explore/Alternatives must be reconciled, and the adaptive extension still needs its own explicit adversarial review before selection. Current PARTIAL Stress reviewed only queued baseline S. Absence is not approval or a scientific result.

## Work receipt and potential paper material

Only isolated BigInt equations/payload arithmetic ran. This pass rechecked the G8 cancellation v=(−1,1),E=w=0; the five distinct tag diagnostics; successful four-row survivor reconstruction; wrong three-agreeing-row check rebuilding; all seven coefficient/work rows, and the three fresh Stress rounded-tag raw-word collisions. No decoder/operation engine, Monte Carlo, Linux/GPU/native job, threshold calibration or actual replay implementation ran.

Selective recomputation is established ABFT practice; it is not claimed as novelty. [Smith et al., Towards ABFT for BLIS GEMM, §§4–5](https://www.cs.utexas.edu/~flame/pubs/FLAWN76.pdf). Different compliant floating-point execution organizations can produce different results, supporting the matched-target requirement rather than native PIEC eligibility. [NVIDIA, Floating Point and IEEE754, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html).

Only after validation, a figure could compare original S rejection/same-owner retry with adaptive completed recovery, showing conditional owner graph, branch/query count, actual traffic and identical initiating faults. A claim would be limited to a declared fixed-owner exact numerical protocol with a certified healthy replay path. Missing peer passes, native FP relation/T/quality, physical confinement, actual redundancy, hardware cost, raw-bit completeness and storage repair remain unresolved.

## Single next-day review item

Review **whether exact local syndrome truly certifies Q's physical replay path as healthy**, reconciling the missing Explore/Alternatives and obtaining adaptive-specific adversarial review before approving or selecting S.
