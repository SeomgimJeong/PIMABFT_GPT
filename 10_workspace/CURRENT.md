# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research.

**Last checked:** 2026-10-10 (Asia/Seoul; user-confirmed initial cell/MAC fault scope). This update records decisions and boundaries; no experiment or scheduler action was performed.

## GitHub write authorization

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal. Direct writes to main specify the destination, not blanket permission. See `AGENT_WORKFLOW.md`. The user explicitly authorized this fault-scope recording.

## Active research question

For **raw single-cell errors in stored W/R and realistic MAC faults**, which checksum/group/mapping organization supports safe correction and sends unsupported cases to retry?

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
- Output correction does not repair stored W/R. Storage repair, bounded retry and repeated-failure handling still need design.
- LPDDR6-PIM remains the concrete digital-PU context; PUM applicability is a conditional extension, not automatic adoption of every PUM fault.
- Initial FP8 direction remains. Checksum count, precision, group size, mapping and retry granularity are undecided.

Keep **one generous preselected metadata threshold** and checksum correction. No representative-value replacement, per-execution mean/variance threshold generation or compulsory numerical/task dual runtime thresholds. Tensor/value-range/dtype/layer calibration, task quality and FP correction validation remain **DEFERRED by the user** to GPU/large simulators. Host profile delivery and a fair host-generated/cached-weight V-ABFT comparison remain follow-up questions, without measured hardware benefit.

## Files for the next research pass

- `RESEARCH_CONTEXT.md` — v0.6, especially D15–D17 and §6.
- `00_core/ROADMAP.md`, `00_core/OPEN_QUESTIONS.md`, `00_core/CLAIMS_EVIDENCE.md`.
- [Confirmed cell scope and literature basis](active/2026-10-10_fault_model_cell_scope.md).
- [Static threshold, host and weight-profile discussion](active/2026-10-08_static_threshold_rangeguard_review.md).
- `30_experiments/QUEUE.md`.
- [Existing operation-level/exact-decoder campaign](../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) and its linked full synthesis.
- The two synthesis reports below, for prior analytical findings and their evidence limits.

No relevant professor meeting/feedback input is currently linked.

## Existing evidence and experiment state

The queue was read for this handoff at main head `0783f8e1ba967ed4d8b676fd00f44b250d7b5677`:

- EXP-20261008-01/02 are **DONE** for their specified integer operation-level and exact decoder software campaigns. Their independent exact-wide checksum oracle and retry requests do not demonstrate faultable checksum execution, actual recovery, storage repair, FP threshold safety or physical LPDDR6 mapping.
- EXP-20261008-03 is **PROPOSED; scheduling DEFERRED by user**. No GPU/large-simulator execution approval.
- EXP-20261009-01/02 and EXP-20261010-01 remain **PROPOSED**, with no implementation/execution recorded by their proposing passes.
- This recording adds no experimental result and changes no queue status.

Existing source/selector proposals must be reconciled with the narrower fault scope before further planning. Their prior HIGH priority is not current user approval or an obligation to cover selectors.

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

1. Trace raw W/R single-cell propagation in the selected storage layout and arithmetic, including checksum storage faults.
2. Specify realistic multiplier/accumulator/lane fault modes and whether the same fault affects checksum work. Keep one physical fault distinct from the number of erroneous output symbols.
3. Select group/code/mapping candidates and test supported correction against multi-error miscorrection. Two independent cells in one group are a secondary stress candidate, not an approved campaign.
4. Define actual storage repair and retry boundaries; distinguish requested retry, completed retry and repeated failure.

Cell rates, polarity layout, recurrence timing and density remain OPEN for later appropriate simulation. Shared-input protection, metadata/verifier assumptions and physical recovery mechanisms must be stated; do not assume they already exist.

Do not launch deferred threshold/quality calibration or any unapproved heavy job. Do not turn the input boundary into an automatic requirement for new address-binding hardware.

## Workflow and automation history

The intended research passes remain Explore / Falsify / Alternatives / Synthesis. No scheduler state was inspected or changed in this update. The earlier save/recovery and scheduler uncertainty are recorded in [the October 8 audit](active/2026-10-08_repository_audit.md); successful documentation saving alone does not establish scheduler activation.

Historical reports and completed experiment artifacts remain evidence for their original stated models, even where the current primary scope is narrower.
