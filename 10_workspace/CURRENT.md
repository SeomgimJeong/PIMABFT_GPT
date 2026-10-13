# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research.

**Last checked:** 2026-10-13 (Asia/Seoul; user-requested group-size guarantee/cost priority and GitHub handoff). No new experiment was run. Existing nightly schedules were not modified by this handoff; saving does not establish scheduler activation.

## GitHub write authorization

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal. Direct writes to main specify the destination, not blanket permission. See `AGENT_WORKFLOW.md`. The user explicitly authorized the October10 fault-scope recording and this October13 group-size research handoff.

## Active research question

For **raw single-cell errors in stored W/R and realistic MAC faults**, what correction, detection and safe-rejection guarantees are possible at each group size, under which checksum precision/count and physical mapping, and at what storage/compute/transfer/recovery cost?

**Next-night priority — user instruction, 2026-10-13:** read [the group-size guarantee and cost handoff](active/2026-10-13_group_size_guarantees_and_cost.md) first. Compare analytical G={4,8,16,32,64,128,256}, with larger low-cost candidates prioritized. Do not treat G4/r2 as an adopted low-cost design: it is a conditional exact-model reference with 100% W8/R16 or 200% W8/R32 extra coefficient payload. The assistant's practical G4 recommendation was withdrawn. Preserve completed evidence; do not choose a candidate from zero observed SDC or checksum-count ratio alone.

The user narrowed the earlier RangeGuard/ECC-PIM-plus-MAC discussion: **do not adopt every fault in those papers**. Address-decoder/column-selector and arbitrary shared control faults are not additional initial targets. RowHammer remains excluded.

## Confirmed boundaries to preserve

- Checksum-based PIM reliability; correct sufficiently supported cases, otherwise retry.
- OD-ECC is not intended to remain the primary protection mechanism; possible redundancy reuse remains under study.
- Initial cell targets: stored W and checksum coefficients R=CW, with faults injected after correct encoding. Do not regenerate the reference from corrupted W.
- Cell spatial model: raw single-cell/single-bit, with W/R and bit-position results separated.
- Cell temporal cases: one-time stored corruption that remains until correct repair; recurring weak/retention-cell failure after rewrite and renewed retention exposure. Re-reading does not redraw or XOR the fault again. Recurrence is not a permanent stuck-at model.
- For unknown true/anti-cell layout, evaluate logical retention directions separately with fixed per-cell polarity. Do not invent a measured LPDDR6 mixture or borrow DDR5 FIT/BER as PIEC rates.
- Initial cell protection claim covers W/R. Shared x must be correct or separately protected; its cell corruption can coherently affect y and z and leave the ideal ABFT residual zero. The input-protection implementation remains OPEN.
- Full MAC-lane failure remains a protection goal, not an established guarantee. The exact MAC injection catalogue and physical data/checksum footprint remain OPEN.
- Output correction does not repair stored W/R. The completed exact-integer campaign supplies a software repair/readback/recurrence reference; actual PIM storage repair, bounded retry and repeated-failure implementation remain OPEN.
- LPDDR6-PIM remains the concrete digital-PU context; PUM applicability is a conditional extension, not automatic adoption of every PUM fault.
- Initial FP8 direction remains. Checksum count, precision, group size, mapping and retry granularity are undecided.

Keep **one generous preselected metadata threshold** and checksum correction. No representative-value replacement, per-execution mean/variance threshold generation or compulsory numerical/task dual runtime thresholds. Tensor/value-range/dtype/layer calibration, task quality and FP correction validation remain **DEFERRED by the user** to GPU/large simulators. Host profile delivery and a fair host-generated/cached-weight V-ABFT comparison remain follow-up questions, without measured hardware benefit.

## Files for the next research pass

- `RESEARCH_CONTEXT.md` — v0.6, especially D15–D17 and §6.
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

The queue and campaign README were read at main head `80925bf04a8e5ebbcc788cf76ad8a523e9d4cdb1` (results published October13):

- EXP-20261008-01/02 are **DONE** for their specified integer operation-level and exact-decoder campaigns. Their ideal independent checksum oracle/requested-retry limits remain.
- EXP-20261011-01 is **DONE** for the declared exact-integer gate, K64 deterministic and K128 follow-up. Main primary records: 244,480; zero wrong publication/misrepair; 5,376 recurring-fault records exhausted bounded recovery and ended DUE. These are policy records, not independent physical-rate samples.
- EXP-20261011-02 is **DONE for Stage0/K32 only**; the older K64 expansion was not executed. Fifteen fixtures produced 10,710 physical execution trials and 19,725 paired outcomes. Six supported candidates had zero wrong publication/DUE/storage writes. Negative controls remain separately labeled. Native FP8, physical feasibility and hardware costs remain unvalidated.
- EXP-20261008-03 is **PROPOSED; scheduling DEFERRED by user**. No GPU/large-simulator execution approval.
- Earlier EXP-20261009-01/02 and EXP-20261010-01 dispositions below remain in force.
- EXP-20261013-01 remains **PROPOSED**, not selected. P/Q and other alternatives must be compared against the new group-size guarantee/cost priority before inheriting a highest priority from historical nightly rankings.
- This recording adds a research priority, not experimental results or approval. Queue statuses and completed artifacts are unchanged. Earlier nightly PROPOSED snapshots must not override later completed run evidence.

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

- [2026-10-09 synthesis](nightly/2026-10-09_04_summary_trigger_recovery_provenance.md): faultable checksum execution and actual fixed-lane recovery need explicit schedules, retained observations and trusted-state assumptions. Candidate two-pass/checksum-majority mechanisms remain PROPOSED.
- [2026-10-10 synthesis](nightly/2026-10-10_04_summary_verified_consumption.md): shared selection can preserve checksum consistency in an abstract model. This is a boundary counterexample, not an established LPDDR6 decoder fault or a selected PIEC protection target.

Keep the in-scope implications—independent reference preparation, shared-input blindness and the distinction between output correction and stored-state repair—without expanding the primary fault model to arbitrary addressing/control mechanisms.

## Next priorities and open decisions

1. Follow the [October13 handoff](active/2026-10-13_group_size_guarantees_and_cost.md): compare G/r/precision/mapping guarantees and costs, prioritizing affordable larger groups instead of adopting G4.
2. Separate code-symbol capacity from each actual lane's full data/checksum footprint; distinguish detection-only, correction-enabled safe rejection and known-location recovery. Include complete checks/partials/reconstruction and minimal in-scope counterexamples.
3. Establish accessible redundancy and coefficient-width conditions. Charge copies, widened MAC work, transfer, retained objects and audits separately; do not infer hardware benefit from payload ratios.
4. Preserve W/R storage restoration and bounded recurrence/retry as separate outcomes. Existing exact results are evidence for their stated models; empirical FP/T/quality and heavy new campaigns remain deferred or require later approval.

Cell rates, polarity layout, recurrence timing and density remain OPEN for later appropriate simulation. Shared-input protection, metadata/verifier assumptions and physical recovery mechanisms must be stated; do not assume they already exist.

Do not launch deferred threshold/quality calibration or any unapproved heavy job. Do not turn the input boundary into an automatic requirement for new address-binding hardware.

## Workflow and automation history

The intended research passes remain Explore / Falsify / Alternatives / Synthesis. The user asked for this priority to be recorded in GitHub instead of creating a separate automation. Existing nightly schedules were not changed or verified as active; do not create a replacement schedule from this handoff. The earlier save/recovery and scheduler uncertainty are recorded in [the October 8 audit](active/2026-10-08_repository_audit.md); successful documentation saving alone does not establish scheduler activation.

Historical reports and completed experiment artifacts remain evidence for their original stated models, even where the current primary scope is narrower.
