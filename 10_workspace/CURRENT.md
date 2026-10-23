# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research.

**Last checked:** 2026-10-23 (Asia/Seoul; user-confirmed per-group r=3 and PIM/PuM checksum width 13–17 bit+ research goal). No physical lane/code/format or numerical threshold value has been validated. No new experiment or nightly review; scheduler/queue statuses remain unchanged and the dated nightly-status review below remains the October21 snapshot.

## GitHub write authorization

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal. Direct writes to main specify the destination, not blanket permission. See `AGENT_WORKFLOW.md`. The user explicitly authorized the October10 fault scope, October13 group-size handoff, October21 discussion/status update, October22 intermediate-stage checksum reuse and the latest October22 global single-lane/full-GEMV-reuse/dimension analysis, October23 PDF/GitHub explanation, 30+2/32+2 comparison, the 32+8 per-PU checker-lane comparison, and the October23 checksum-precision/partial-verification discussion, followed by the explicit October23 decision to study three independent checksum rows per group and 13–17+ bit precision in PIM/PuM.

## Active research question

**Newest confirmed study baseline — October23:** use **r=3 independent logical checksum rows per protected group** for PIM and for applicable linear PuM ABFT checks. Sweep stored R coefficient widths **13,14,15,16,17 and higher**, including per-row mixed widths; pick no final number yet. Separate b_R from MAC accumulator/syndrome width, FP exponent/mantissa and physical packing; for signed INT8 W, G30 and C=(1,i,i²), exact integer R needs 13/17/22 bit per row, so the third checksum can require >17. Exact full-spark r3 detects3 in detection-only mode or corrects1 and safely rejects2; a 3-error pattern can miscorrect under 1-correction decoding. With independently trusted one-symbol erasure, choose e1+t1 correction or e1 correction+two additional error rejections, not both at once. A lane may touch multiple data/check symbols in one group. See [the updated precision/partial-verification note](active/2026-10-23_checksum_precision_partial_verification.md#6-사용자-결정-그룹당-checksum-row-3개와-bit-폭-탐색). Physical r3 options (29+3 reserve, 32+3 add, time sharing, pooled 32+8) need mapping, rank, numerical and full-cost study; earlier 30+2/32+2/32+8 tables are historical r2/physical comparisons and must not be reported as r3 measurements. Threshold/quality calibration stays deferred; this is documentation of a study direction, not approval for execution.

**Checksum precision and repeated partial verification — October23:** read the [dated discussion note](active/2026-10-23_checksum_precision_partial_verification.md) before the next intermediate-stage ABFT pass. W8/R32 and 25–100% were illustrative coefficient-storage budgets, not required R precision or die overhead; distinguish stored R, MAC accumulator and verifier widths. Under an exact full-rank r-check code, detect-only ≤r symbols, unknown correction ≤floor(r/2), and a t-correction decoder safely rejects t<u≤r−t; each faultable checksum output counts as a symbol. A single R row can be reused on successive **K-input ranges** to check all grouped outputs' aligned partial sums; repeated times do not add independent equations or make r=1 locate an unknown erroneous output. Computing R_B x_B still needs a MAC operation, which can time-share existing lanes or use added hardware; C p_B can use add/shift for suitable coefficients. A failed physical lane's data+check visits, checkpoint observation/reset, precision/scale and full cost remain OPEN. This is a conceptual handoff, not a selected architecture or empirical guarantee.

**Historical r=2 / physical 32+8 comparison — October23:** the user explicitly requests a candidate with *one added physical checker MAC lane per PU* (N16: 8 PU×(4 data+1 checker) = **32 data+8 check physical lanes**, 40 total), alongside 30+2 and32+2. Read the [same active note's new 32+8 / diagnosed-erasure addendum](active/2026-10-23_lane_reuse_explained_and_sources.md). Physical check lanes are not per-group independent checksum equations. One local check per4 data can detect one or correct a **trusted known erasure** but cannot locate/correct an unknown data lane; two-check paired-PU 8+2 groups can conditionally correct one unknown lane. For M4096, paired and global8/local1 mappings all generate1024 R rows (100% extra coefficient storage under W8/R32), whereas pooling only two of8 added checkers for global32+2 rows256 leaves six check lanes unused in that round. Keep per-group equations, physical 8 added lanes, checker faults, cross-PU gather, bank/R delivery and area/performance separate. If a lane is **independently and correctly diagnosed**, two checks retained can correct the known erasure and detect/reject one other unknown symbol in its group by a projected residual; it cannot also correct the second. This is an exact-model derivation, not selected code/native result or expansion of the primary one-physical-lane fault injection. PDF snapshot/queue/scheduler/deferred FP/T remain unchanged.

**Historical r=2 hardware comparison — October23:** compare both the *existing 32 physical lanes split 30 data + 2 checksum* and the *32 existing data lanes + 2 additional physical checksum MAC lanes* as live PROPOSED options. Read the [October23 explanation's post-PDF comparison appendix](active/2026-10-23_lane_reuse_explained_and_sources.md). Adding hardware is allowed for comparison, not selected/verified. For N16/M4096, the exact-model counts are 137 groups/274 check rows versus 128 groups/256 check rows; assumed W8/R32 coefficient storage is 26.76% versus 25% of W. The extra 2/32 physical MAC lanes is not a die-area estimate. Compare complete native mapping, checker/verifier integrity, storage and command/movement costs and throughput under the SAME one-lane fault; diagnosed erasure and one-check re-encoding are separate cases. The linked PDF is an earlier 10-page snapshot and does not contain this appended comparison. Do not change queue/scheduler or claim a measured FP/native result.

**Source-backed clarification and PDF — October23:** read [the step-by-step explanation and existing reuse evidence](active/2026-10-23_lane_reuse_explained_and_sources.md) and its linked PDF with the October22 analysis. LP6 draft §7.5.4/Figure6 (PDF p.21) explicitly illustrates four distinct matrix rows; §7.5.5/Figures7–9 (pp.23–25) provides IR/OR reuse schedules and auto-increment rules. Figure8 and its prose have an OR-setting discrepancy, so preserve the example/status boundary. Samsung fixed-code GEMV and FACIL document the 8-output ×128-input chunk with16 partial sums per output; one physical lane can visit all8 output contexts. Use these existing schedules as the baseline and trace actual data/check/partial/OR visits. The 30+2 arrangement is our proposed protection mapping, not a standard-mandated ABFT schedule. K-spatial partitioning and actual precision/command costs remain OPEN.

**Latest user priority — October22:** analyze **ONE persistent physical MAC lane across the complete set of P=N/2 PUs and the entire y=Wx execution**, including repeated use for different outputs, every inner-product tile and faultable checksum operations. Do not make whole-PU failure the current primary target. Read [the single-lane / full-GEMV-reuse analysis](active/2026-10-22_single_lane_gemv_reuse.md) and its linked calculator/CSV. Define W as M output rows by K inner-product columns, x length K, and distinguish group-local r from total check rows. This records the user's analysis scope, not a final physical defect catalogue or native guarantee.

For balanced, output-contained data+check ownership over D disjoint output sets, the conditional exact checksum-only totals are detect-only/known erasure ceil(M/(D-1)) and unknown correction 2*ceil(M/(D-2)). Small independent groups use one/two checks each and reuse the same physical lanes across ALL groups. N16/M4096 gives LP6 D32:133/274; HBM output-per-SIMD-lane candidate D128:33/66. A conventional HBM inner-product final-output reference can have D=P=8, not128; its footprint and native cost must be verified. These are analytical rank/count envelopes, not selected hardware/FP codes or measured results.

**Continuing PuM objective:** for each operation in a concrete tile, connect fault site/persistence to complete final data/checksum footprint, evidence, supported action and total cost. Preserve raw W/R sole-cell plus separate-MAC scope and classify proposed PuM extensions and healthy/excluded boundaries.

**Additional user-requested handoff — October22:** read [intermediate-stage ABFT and checksum reuse](active/2026-10-22_multistage_abft_checksum_reuse.md) with the operation map. Investigate whether the SAME pre-encoded R=CW can supply matching expected values at completed product, local-add/partial-sum and reduction boundaries. Define each actual intermediate invariant, progress/capture alignment, complete data/check owners, FP/scale boundary, early-failure recovery and total cost. R reuse is not reuse of an unchanged final z, automatic primitive checking, or increased correction capacity. Preserve PROPOSED status, the single static metadata T and deferred FP/T/quality calibration; do not create a new automation or execute an unapproved job.

**Current user-requested analysis — October21:** start with [the PuM operations / erasure handoff](active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [the nightly review through October21](active/2026-10-21_nightly_progress_review.md). A requested operation-by-operation risk analysis is not adoption of every PuM fault or a switch to a selected architecture. Carry forward the larger-G guarantee/cost task below; storage-authority/capture optimization is a component, not the whole research question.

**Continuing group-size priority — user instruction, 2026-10-13:** also read [the group-size guarantee and cost handoff](active/2026-10-13_group_size_guarantees_and_cost.md). Compare analytical G={4,8,16,32,64,128,256}, with larger low-cost candidates prioritized. Do not treat G4/r2 as an adopted low-cost design: it is a conditional exact-model reference with 100% W8/R16 or 200% W8/R32 extra coefficient payload. The assistant's practical G4 recommendation was withdrawn. Preserve completed evidence; do not choose a candidate from zero observed SDC or checksum-count ratio alone.

The user narrowed the earlier RangeGuard/ECC-PIM-plus-MAC discussion: **do not adopt every fault in those papers**. Address-decoder/column-selector and arbitrary shared control faults are not additional initial targets. RowHammer remains excluded.

## Confirmed boundaries to preserve

- Checksum-based PIM reliability; correct sufficiently supported cases, otherwise retry.
- OD-ECC is not intended to remain the primary protection mechanism; possible redundancy reuse remains under study.
- Initial cell targets: stored W and checksum coefficients R=CW, with faults injected after correct encoding. Do not regenerate the reference from corrupted W.
- Cell spatial model: raw single-cell/single-bit, with W/R and bit-position results separated.
- Cell temporal cases: one-time stored corruption that remains until correct repair; recurring weak/retention-cell failure after rewrite and renewed retention exposure. Re-reading does not redraw or XOR the fault again. Recurrence is not a permanent stuck-at model.
- For unknown true/anti-cell layout, evaluate logical retention directions separately with fixed per-cell polarity. Do not invent a measured LPDDR6 mixture or borrow DDR5 FIT/BER as PIEC rates.
- Initial cell protection claim covers W/R. Shared x must be correct or separately protected; its cell corruption can coherently affect y and z and leave the ideal ABFT residual zero. The input-protection implementation remains OPEN.
- The latest analysis targets exactly one permanent physical MAC lane among ALL participating PUs, fixed over the full GEMV and its data/checksum reuse. Whole-PU failure is not the current primary target. Exact injection catalogue, complete partial/merge/wide-check ownership and native guarantees remain OPEN; this does not alter the separate W/R cell scope.
- Output correction does not repair stored W/R. The completed exact-integer campaign supplies a software repair/readback/recurrence reference; actual PIM storage repair, bounded retry and repeated-failure implementation remain OPEN.
- LPDDR6-PIM remains the prior concrete digital-PU context. The user now explicitly requests PuM operation-level risk/ABFT analysis. A PuM architecture, complete primitive catalogue and expanded guaranteed fault set remain OPEN; distinguish column bit-serial lanes from the draft's four dedicated MAC outputs.
- Trusted first diagnosis plus a remembered physical owner and CURRENT mapping can enable erasure recovery; location memory alone supplies no missing values and no storage saving. Additional initial observations, persistent diagnosis validity and native cost remain OPEN. Coefficient choice does not lift general checksum-count/distance bounds.
- Initial FP8 direction remains; **r=3 logical checksum rows per group are now the user-selected study baseline**. The optimal stored checksum width (13–17 bit or above), per-row format, group size, physical mapping and retry granularity remain undecided.

Keep **one generous preselected metadata threshold** and checksum correction. No representative-value replacement, per-execution mean/variance threshold generation or compulsory numerical/task dual runtime thresholds. Tensor/value-range/dtype/layer calibration, task quality and FP correction validation remain **DEFERRED by the user** to GPU/large simulators. Host profile delivery and a fair host-generated/cached-weight V-ABFT comparison remain follow-up questions, without measured hardware benefit.

## Files for the next research pass

- `RESEARCH_CONTEXT.md` — v0.11, especially D15–D23 and §§4–7.
- [Checksum bit width, r-check guarantees, MAC reuse and K-chunk partial verification — October23](active/2026-10-23_checksum_precision_partial_verification.md), the latest authorized conceptual analysis.
- [Step-by-step lane reuse / LP6 and HBM existing-source evidence — October23](active/2026-10-23_lane_reuse_explained_and_sources.md), with a downloadable PDF.
- [Single persistent physical MAC lane / full GEMV reuse / dimensions — October22](active/2026-10-22_single_lane_gemv_reuse.md), the latest first-priority analysis; linked calculator and CSV are arithmetic-only.
- [Intermediate-stage ABFT / checksum reuse — October22](active/2026-10-22_multistage_abft_checksum_reuse.md), the current additional nightly question.
- [Current PuM operations / erasure discussion](active/2026-10-21_pum_operations_erasure_abft_handoff.md).
- [Nightly progress review through October21](active/2026-10-21_nightly_progress_review.md).
- [October21 synthesis](nightly/2026-10-21_04_summary_query_capture_closure.md); its linked same-night predecessors have COMPLETE source coverage according to their ledgers. The latest review links October17–20 findings and incomplete chronology.
- `00_core/ROADMAP.md`, `00_core/OPEN_QUESTIONS.md`, `00_core/CLAIMS_EVIDENCE.md`.
- [Confirmed cell scope and literature basis](active/2026-10-10_fault_model_cell_scope.md).
- [Static threshold, host and weight-profile discussion](active/2026-10-08_static_threshold_rangeguard_review.md).
- `30_experiments/QUEUE.md`.
- [Group-size guarantees and cost — next-night priority](active/2026-10-13_group_size_guarantees_and_cost.md).
- [Completed single-cell and MAC/checksum campaign](../30_experiments/2026-10-11_single_cell_mac_recovery/README.md), including its linked analyses and provenance.
- [October11 synthesis](nightly/2026-10-11_04_summary_single_cell_mac_footprint.md), [October12 synthesis](nightly/2026-10-12_04_summary_native_checksum_recovery.md), [October13 synthesis](nightly/2026-10-13_04_summary_native_word_checks.md), for conditional guarantees, arithmetic/ownership obligations and costs.
- [Existing operation-level/exact-decoder campaign](../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) and its linked full synthesis.
- The two synthesis reports below, for prior analytical findings and their evidence limits.

No relevant professor meeting/feedback input is currently linked.

## Existing evidence and experiment state

The queue and campaign README were rechecked at main head `ada0149ac346caa61d0fe33d098f9755e9c74827` on October21 (the completed results were published October13):

- EXP-20261008-01/02 are **DONE** for their specified integer operation-level and exact-decoder campaigns. Their ideal independent checksum oracle/requested-retry limits remain.
- EXP-20261011-01 is **DONE** for the declared exact-integer gate, K64 deterministic and K128 follow-up. Main primary records: 244,480; zero wrong publication/misrepair; 5,376 recurring-fault records exhausted bounded recovery and ended DUE. These are policy records, not independent physical-rate samples.
- EXP-20261011-02 is **DONE for Stage0/K32 only**; the older K64 expansion was not executed. Fifteen fixtures produced 10,710 physical execution trials and 19,725 paired outcomes. Six supported candidates had zero wrong publication/DUE/storage writes. Negative controls remain separately labeled. Native FP8, physical feasibility and hardware costs remain unvalidated.
- EXP-20261008-03 is **PROPOSED; scheduling DEFERRED by user**. No GPU/large-simulator execution approval.
- Earlier EXP-20261009-01/02 and EXP-20261010-01 dispositions below remain in force.
- EXP-20261013-01 remains **PROPOSED**, not selected. P/Q and other alternatives must be compared against the new group-size guarantee/cost priority before inheriting a highest priority from historical nightly rankings.
- EXP-20261014-01/17-01/18-01/19-01/21-01 remain **PROPOSED**. October20 amended the existing19-01 readiness/R0 contract; it did not create a separate20-01 experiment. No new campaign implementation/result was added after the previously reviewed October16 head.
- There are **53 dated nightly reports** through October21;20 were added October17–21. October20 has four files now but its original Stress/Alternatives/Synthesis review remains PARTIAL. October21 has complete same-night predecessor coverage according to the report ledgers.
- This recording updates discussion and research priority, not experiment results or approval. Queue statuses and completed artifacts are unchanged. Earlier nightly PROPOSED snapshots must not override later completed run evidence.

Existing source/selector proposals must remain reconciled with the narrower scope. A historical HIGH priority is not current execution approval or an obligation to cover selectors.

## Daytime disposition of earlier nightly work — 2026-10-10

The user accepted this carry-forward policy and requested that nightly research be able to read it. Preserve original reports and completed experiment artifacts; classify their relevance instead of deleting them.

| Earlier work / proposal | Current disposition | Instruction for nightly research |
|---|---|---|
| MAC-lane/checksum fault and miscorrection analysis; EXP-20261009-01 | RETAIN FOR REVISION; still PROPOSED | Review realistic MAC modes, the physical data/checksum footprint and feasible recovery schedules. No final schedule or execution is approved. |
| Source/input/retained-record integrity; EXP-20261009-02 | NARROW AND DEFER | Retain the correct-input boundary and independent pristine-reference requirement. Defer the full hash/version/identity-guard mechanism as a primary research direction. |
| Address/column-selector and actual-consumption verification; EXP-20261010-01 | STOP IN CURRENT SCOPE | Preserve as historical out-of-scope analysis. Do not rank it as the next primary experiment or require its proposed hardware/protocol for W/R cell/MAC work. |
| Output correction versus W/R storage repair; recurring faults and retry | RETAIN | Use these implications in the current single-cell/MAC recovery questions, without importing arbitrary row damage or additional control faults. |
| Completed EXP-20261008-01/02 | PRESERVE AS MODEL-SPECIFIC EVIDENCE | Keep results and limitations; do not relabel them as invalid, unexecuted or end-to-end validation. |

These daytime dispositions supersede the old proposals' historical HIGH priorities. Formal queue statuses remain unchanged; none of this approves execution. The current W/R single-cell + MAC scope governs all four nightly passes.

## Recent nightly findings — reference, not adoption

**October17–21 review:** see [the dated review](active/2026-10-21_nightly_progress_review.md) for source coverage, cost ledgers, exact completed evidence and queue state.

- October17: larger-group D2 with two matching complete remapped executions plus at most one qualified outside-owner query has a conditional fixed-owner proof. It pays2GK clean work and retained alternatives; it does not contradict checksum-only bounds or replace the user's checksum policy.
- October18: a MAC-exposed audit can fabricate a storage-repair warrant; independent raw authority/write inhibition and fresh postwrite operands are necessary conditions for the proposed selective repair.
- October19: parity detects but does not locate; named rounded FP histories have identical resident bytes/parity and different correct repairs. Indexed original-bit information or a real authoritative source is a proposed storage-layer comparison, not a MAC-protection replacement.
- October20: streaming/local raw-code and post-use-audit ideas were added, but the original staged review is PARTIAL because inputs were unavailable at its read snapshots. Do not retroactively relabel COMPLETE because files later arrived.
- October21: selected final operand captures may save a post-use W scan only with complete later-query coverage, matching numerical semantics and exact once-only byte association. Query vetoes, retained indexed history, frozen operands and split R remain PROPOSED; native raw taps/protection are OPEN.
- These are analytical reports and proposed contracts, not new native/PuM/FP8 campaigns. Large-group, storage-authority and capture mechanisms have not been adopted.

### Earlier retained boundary findings


- [2026-10-09 synthesis](nightly/2026-10-09_04_summary_trigger_recovery_provenance.md): faultable checksum execution and actual fixed-lane recovery need explicit schedules, retained observations and trusted-state assumptions. Candidate two-pass/checksum-majority mechanisms remain PROPOSED.
- [2026-10-10 synthesis](nightly/2026-10-10_04_summary_verified_consumption.md): shared selection can preserve checksum consistency in an abstract model. This is a boundary counterexample, not an established LPDDR6 decoder fault or a selected PIEC protection target.

Keep the in-scope implications—independent reference preparation, shared-input blindness and the distinction between output correction and stored-state repair—without expanding the primary fault model to arbitrary addressing/control mechanisms.

## Next priorities and open decisions

1. Start with the **r=3 user-selected baseline and the 13–17+ bit precision goal** in the October23 checksum-precision note. Treat the 30+2 versus added-hardware 32+2/32+8 appendix in [the October23 step-by-step/source-backed clarification](active/2026-10-23_lane_reuse_explained_and_sources.md) and [the October22 single-lane/full-GEMV analysis](active/2026-10-22_single_lane_gemv_reuse.md): record N/P/A, M/K, actual data/check/partial ownership and every visit of the same faulty physical lane. Compare whole-M checking with repeated independent small groups; do not claim two global checks cover arbitrary output reuse.
2. For each actual r=3 group and coefficient code, compare b_R=13–17 and >=18 (mixed widths where useful), with independent checks of accumulator/syndrome range, physical PIM access and PuM bit-serial/bit-plane cost; do not reinterpret the historical r=2 budget tables as r=3. Separate repeated accumulation into the SAME output from reuse for DIFFERENT outputs. Track K-dependent work, R coefficient storage and output/accumulator range without multiplying final-error coordinates by K. Recalculate support if K is spatially split or reductions change owners.
3. Re-evaluate physical r=3 options (29+3 reserve, 32+3 add, time-share, and 32+8 with three independent equations where feasible) against bank/layout/commands/scales; retain LP6 30+2/32+2 and 32+8 local1/pair2/global8/pool2 as labeled historical comparisons. Keep HBM inner-product versus output-per-SIMD-lane reference. Count added hardware/area and delivery path, widened checks/limbs/reconstruction, first diagnosis, metadata, copies, movement, comparisons and recovery. Scalar checksum count is not total physical storage or performance.
4. Use [the October21 operation map](active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [the October22 intermediate-stage idea](active/2026-10-22_multistage_abft_checksum_reuse.md) to refine the operation/capture/partial-boundary obligations. Same-R reuse does not increase code capacity or supply mismatched intermediate expectations.
5. Preserve completed evidence and storage-authority/query-capture deductions as components. No whole-PU/control-fault expansion, scan-removal claim, schedule replacement or unapproved native/server/GPU campaign. FP/T/quality calibration stays deferred.
Cell rates, polarity layout, recurrence timing and density remain OPEN for later appropriate simulation. Shared-input protection, metadata/verifier assumptions and physical recovery mechanisms must be stated; do not assume they already exist.

Do not launch deferred threshold/quality calibration or any unapproved heavy job. Do not turn the input boundary into an automatic requirement for new address-binding hardware.

## Workflow and automation history

The intended research passes remain Explore / Falsify / Alternatives / Synthesis. The user asked for this priority to be recorded in GitHub instead of creating a separate automation. Existing nightly schedules were not changed or verified as active; do not create a replacement schedule from this handoff. The earlier save/recovery and scheduler uncertainty are recorded in [the October 8 audit](active/2026-10-08_repository_audit.md); successful documentation saving alone does not establish scheduler activation.

Historical reports and completed experiment artifacts remain evidence for their original stated models, even where the current primary scope is narrower.
