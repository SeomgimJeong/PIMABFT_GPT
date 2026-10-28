# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research.

**Last checked:** 2026-10-28 (Asia/Seoul; user-authorized PuDGhost BER / native C2M RAW then XOR-ECC / partial-output correction analysis and publication). Analytical results COMPLETE; native functional work NOT RUN here.

## GitHub write authorization

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal. Direct writes to main specify the destination, not blanket permission. See `AGENT_WORKFLOW.md`. The user explicitly authorized the October10 fault scope, October13 group-size handoff, October21 discussion/status update, October22 intermediate-stage checksum reuse and the latest October22 global single-lane/full-GEMV-reuse/dimension analysis, October23 PDF/GitHub explanation, 30+2/32+2 comparison, the 32+8 per-PU checker-lane comparison, and the October23 checksum-precision/partial-verification discussion, followed by the explicit October23 decision to study three independent checksum rows per group and 13–17+ bit precision in PIM/PuM, and the subsequent user-approved GitHub record of separate PIM hard-lane and PuM operation/migration correction goals.

## Latest analysis — 2026-10-28: read before historical execution request

[Discussion](active/2026-10-28_pudghost_mimdram_c2m_ber.md) · [Reproduction](../30_experiments/2026-10-28_pudghost_ber_analysis/README.md) · [VSC follow-up](../30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md).

- User: use PuDGhost9.2e-5 as a simple reference, analyze **native C2M counting without XOR-ECC first**, then XOR-ECC separately; correction symbol is one partial output. Store conversation and quantitative forecasts on main.
- Verified source:9.2e-5 is Base post-screen execution MAJ3 BER, not universal AAP/copy BER; best screening reports91x reduction. IID/transfer to architectural MIMDRAM is an explicit assumption.
- Analytical raw exposure for M256/N64: MIM19006 MAJ/53583 rowops; C2M virtualJ1001 generic lowering17017/42042. Uniform all-rowops exposure/output99.2773%/97.9101%, not measured output failures.
- Data/check symbols both faultable in SEC–QEC ideal-code forecasts. g8, each complete term corrected, MAJ-only whole-job TEC/QEC: MIM41.7336%/90.5090%; C2M virtual55.8100%/94.1487%. Equal-check-exposure and clean-state-restoration assumptions apply.
- XOR wrapper has single-fault escapes under uniform MAJ p; the paper's very low residual relies on homogeneous000/111 being rare. Boolean analysis is separate from native rowECC/GEMV.
- Scripts/results and independent numerical checks are complete. VSC follow-up specification is ready; no new native/heavy campaign launched. EXP28-01 keeps its original PROPOSED status. Existing PIEC no-retry, INT, C2M+PIEC execution exclusion and deferred PIM simulator remain.
- October27 pilots actually completed and were published; see [EXECUTION](../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md). Initial NOT RUN statements below are historical. Whole request remains PARTIAL due native/precision/scale gaps.

## Historical user execution request (2026-10-27)

[Entry point](../30_experiments/2026-10-27_pum_throughput_ber_request/README.md) · [Throughput](../30_experiments/2026-10-27_pum_throughput_ber_request/PUM_THROUGHPUT.md) · [BER protocol](../30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md) · [VSC task](../30_experiments/2026-10-27_pum_throughput_ber_request/VSC_TASK.md) · [QUEUE](../30_experiments/QUEUE.md).

- **EXP-20261027-02 — APPROVED / NOT RUN:** same MIMDRAM arithmetic/geometry, PIEC protection vs C2M ECC protection adaptation. Reproduce C2M RCA+ECC logic, FR/parity lifecycle and actual replay costs. No native Johnson-counter comparison; C2M+PIEC excluded. p0 throughput first, then error-dependent exact-goodput.
- **EXP-20261027-03 — APPROVED / NOT RUN:** PuM SEC/DEC/TEC/QEC, t1/2/3/4 and minimum r2/4/6/8 candidates; exact INT, data/check faults, valid numeric checkpoints, no PIEC retry. Fixed-F propagation and binomial reweight only on fixed N; dynamic recovery directMC. Tail/CI and whole-GEMV metrics required.
- **EXP-20261027-04 — APPROVED / NOT RUN:** PIM61+3 simulator-independent functional probability engine, accumulator/storage BER and full-GEMV persistent single-lane support. **PIM simulator selection/installation and native PIM throughput deferred by user.**

User explicitly requested immediate GitHub experiment registration for VSC GPT. This supersedes conflicting old simulator-selection/prior-native/DEC-TEC-only instructions and is not a run result. No erasure/FP/C2M+PIEC/scheduler work added. Old EXP-20261027-01 remains PROPOSED and is not promoted by this request. The old ZIP is superseded by unpacked source/specs in the entry point; do not execute its conflicting scopes.

## Meeting snapshot — October27 before the latest follow-up (historical where conflicting)

The user explicitly authorized this October27 GitHub update. [Meeting decision ledger](meetings/2026-10-27_pim_pud_decisions.md) · [Math, architecture and simulator plan](active/2026-10-27_pim61_pud_maj_research_plan.md). **Read these before October23 or earlier proposals.** The previous group r3-erasure+DED, PuD retry and FP/13–17-bit baseline are superseded as current objectives; preserve their results as past evidence.

**PIM:** use the user-confirmed design of one PU/MAC unit per bank and four MAC lanes per PU, resulting in 64 physical lanes for 16 banks/subchannel, with **61 data + 3 check outputs**, no extra dedicated checker MAC hardware. Exact INT SECDED is a *one-unknown-output-symbol* correction plus two-symbol detection/rejection under full-spark H and q_g≤1 per affected group. No erasure validation (paper comment only). Decide where group-wide correction can access outputs: PU output/shared bank logic, bank-level OD-ECC-adjacent path, or controller/host. The draft's Edge 1PU/bank has TBD details; Mobile 4-lane LdMAC and 8-bank even/odd command do not establish 64 simultaneous lanes. Measure GEMV command scheduling, pipeline throughput and correction costs with a small LP6-PIM trace/timing model or a clearly labeled proxy.

**PuD:** no retry; use many checksums to seek DEC/TEC (r≥4/r≥6 in an exact full-spark symbol code), tune intermediate numeric checkpoint spacing, correct at a plausible bank-level OD-ECC-adjacent path after checking actual state access and area. Start with `F~Binomial(m,p)` for independent MAJ primitive faults, trace their output/check symbol propagation instead of equating F with q_g, and report success/corrected/DUE/wrong accept. Pursue ≥99% with explicit p,n and success denominator. Count extra MAJ operations and row commands and evaluate in a PuD timing model.

**Common:** INT only, compare exact T=0 vs permissive T>0 with overflow/scale controls; sweep an abstract high-level error probability with a defined per-exposure unit, before allocating cell/MAC/operation shares. T>0 does not inherit exact minimum-distance guarantees. Historical source-specific experiments remain reference material, not today's sweep contract.

## Confirmed boundaries to preserve — October27

- PIM 61+3 is logical grouping over existing physical compute resource; three checks consume capacity/time, even without extra checker hardware. A persistent lane can be reused across several outputs, so count q_g for each group over full GEMV and checker execution.
- PuD correction-only means uncorrectable patterns are DUE/failures, never successful correction. Correction near OD-ECC is an architectural **candidate**, not proof that its decoder can read and write PuD intermediate bitlines.
- The 2026-10-26 r3/erasure and earlier W/R/MAC MODEL campaigns remain reproducible software evidence; no result establishes new 61+3 native LP6-PIM or PuD hardware guarantee. Do not delete the historical audit trail or recast DONE as new proof.
- No additional nightly schedule or simulator run is requested here. Existing queue completed statuses remain, but old PROPOSED FP/erasure/retry work should not be promoted based on superseded priorities.
- Present unresolved checksum integer widths, Edge-profile command/concurrency details and exact threshold semantics as questions; PU lane count is **four by user decision**, while signed INT8 G61 power coefficients (1,i,i²) require at least 14/19/25 bits for R before packing. Old G29/G32 width figures cannot be reused for G61.

## Files for the next research pass

- `RESEARCH_CONTEXT.md` — v0.11, especially D15–D23 and §§4–7.
- [Checksum precision, r=3, PIM hard-lane SECDED/erasure+DED and PuM operation/migration correction — October23](active/2026-10-23_checksum_precision_partial_verification.md), the latest authorized objectives and conditional analysis.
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

**Latest checked executed set:** [2026-10-26 campaign analysis](../30_experiments/2026-10-26_backlog_validation/RESULT_ANALYSIS.md) and [QUEUE execution ledger](../30_experiments/QUEUE.md). The chosen old r3/common-model slices were completed (e.g. 19,899 r3 logical checks and 5,778 MAC-fault records; pure-erasure MODEL also DONE). These are heterogeneous MODEL checks, not independent physical fault-rate samples. They precede this meeting and do not validate the proposed 61+3 hardware or PuD DEC/TEC. Native routing, LP6 timing, PUM migration/MAJ stages, area remain OPEN.

The following paragraphs on earlier October21 evidence and proposal statuses are a **dated historical snapshot**; for a status today use the October26 QUEUE ledger. Old PROPOSED entries are not automatically approved or active merely because a prior nightly pass listed them.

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

**Latest execution priorities are EXP-20261027-02/03/04 above. The following list is an older snapshot, not authority to restart deferred PIM simulator/erasure/FP work.**

1. Start with the **PIM prediagnosis SECDED / postdiagnosis erasure+DED and PuM corrected-event** objectives, the **r=3 baseline and 13–17+ bit goal** in the updated October23 checksum-precision note. Treat the 30+2 versus added-hardware 32+2/32+8 appendix in [the October23 step-by-step/source-backed clarification](active/2026-10-23_lane_reuse_explained_and_sources.md) and [the October22 single-lane/full-GEMV analysis](active/2026-10-22_single_lane_gemv_reuse.md): record N/P/A, M/K, actual data/check/partial ownership and every visit of the same faulty physical lane. Compare whole-M checking with repeated independent small groups; do not claim two global checks cover arbitrary output reuse.
2. For each actual r=3 group and coefficient code, compare b_R=13–17 and >=18 (mixed widths where useful), with independent checks of accumulator/syndrome range, physical PIM access and PuM bit-serial/bit-plane cost; do not reinterpret the historical r=2 budget tables as r=3. Separate repeated accumulation into the SAME output from reuse for DIFFERENT outputs. Track K-dependent work, R coefficient storage and output/accumulator range without multiplying final-error coordinates by K. Recalculate support if K is spatially split or reductions change owners.
3. Re-evaluate physical r=3 options (29+3 reserve, 32+3 add, time-share, and 32+8 with three independent equations where feasible) against bank/layout/commands/scales; retain LP6 30+2/32+2 and 32+8 local1/pair2/global8/pool2 as labeled historical comparisons. Keep HBM inner-product versus output-per-SIMD-lane reference. Count added hardware/area and delivery path, widened checks/limbs/reconstruction, first diagnosis, metadata, copies, movement, comparisons and recovery. Scalar checksum count is not total physical storage or performance.
4. For PuM, specify in-scope operation/migration site, persistence and source/reference ownership before fault injection; trace group-local q_g and recovery checkpoint, then quantify corrected-event fraction versus G, R precision, bit-serial movement and rollback cost. Use [the October21 operation map](active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [the October22 intermediate-stage idea](active/2026-10-22_multistage_abft_checksum_reuse.md) to refine the operation/capture/partial-boundary obligations. Same-R reuse does not increase code capacity or supply mismatched intermediate expectations.
5. Preserve completed evidence and storage-authority/query-capture deductions as components. No whole-PU/control-fault expansion, scan-removal claim, schedule replacement or unapproved native/server/GPU campaign. FP/T/quality calibration stays deferred.
Cell rates, polarity layout, recurrence timing and density remain OPEN for later appropriate simulation. Shared-input protection, metadata/verifier assumptions and physical recovery mechanisms must be stated; do not assume they already exist.

Do not launch deferred threshold/quality calibration or any unapproved heavy job. Do not turn the input boundary into an automatic requirement for new address-binding hardware.

## Workflow and automation history

The intended research passes remain Explore / Falsify / Alternatives / Synthesis. The user asked for this priority to be recorded in GitHub instead of creating a separate automation. Existing nightly schedules were not changed or verified as active; do not create a replacement schedule from this handoff. The earlier save/recovery and scheduler uncertainty are recorded in [the October 8 audit](active/2026-10-08_repository_audit.md); successful documentation saving alone does not establish scheduler activation.

Historical reports and completed experiment artifacts remain evidence for their original stated models, even where the current primary scope is narrower.

