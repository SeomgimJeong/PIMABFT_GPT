# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research. Keep it short and current.

**Last checked:** 2026-10-08 (Asia/Seoul; host delivery and weight-dependent threshold follow-up). Architecture/code details remain open. Static metadata threshold with checksum correction is a confirmed direction; its numerical/quality validation is deferred. Execution status is tracked in the experiment queue.

## User operating rule — GitHub saving

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal following the necessary discussion. When recording would help avoid forgetting, ask and wait for approval. Direct writes to main are the destination for authorized work, not blanket permission. Prior scheduled-task authorization applies only to its stated scope. See `AGENT_WORKFLOW.md` and `RESEARCH_CONTEXT.md` for the project rule.

## Active research question
Independent exploration: under the currently confirmed PIEC scope, what reliability architecture/code organization best supports safe correction of correctable PIM faults—especially a full MAC-lane fault—while sending uncertain/uncorrectable cases to retry?

Daytime direction confirmed: keep checksum correction and prestore one generous acceptance threshold in metadata, intended to be well above rounding residuals. Do not recalculate weight/activation statistics to generate it at runtime; do not substitute RangeGuard representatives or require separate numerical/task runtime thresholds. Condition-specific values and quality/correction validation are **DEFERRED by the user** to GPU simulation and larger simulators. No effect or safety guarantee is established.

Follow-up recorded: assess actual weight magnitude/scale/outliers/signed composition and representative activations to determine T and profile sharing. Host selection/delivery is the discussed candidate; compare with host-generated/cached-weight V-ABFT when inputs are available and account for transfer when activations reside in PIM. Protocol, profile count and numerical values remain open; empirical work remains deferred.

## Current hypothesis / candidate design
No final code/group/checksum organization is confirmed.

Current boundaries to preserve:
- ABFT/checksum-based PIM reliability.
- OD-ECC is not intended to remain as the primary protection mechanism; possible redundancy reuse is under study.
- Correct through checksums when sufficiently safe; otherwise retry. Representative-value replacement is excluded.
- Threshold direction: one preselected metadata acceptance criterion; no per-execution mean/variance-based threshold generation. Tensor/value-range/dtype/layer granularity and comparator scale handling remain open.
- Full MAC-lane failure is an important target.
- RowHammer and other explicitly out-of-scope faults should not drive tonight's work.
- LPDDR6-PIM is the current concrete architecture context.
- Checksum count, group size, precision, physical mapping, and retry granularity remain open.

## Relevant meeting / feedback inputs
None currently linked.

## Files the next nightly run should read
- `RESEARCH_CONTEXT.md`
- `00_core/ROADMAP.md`
- `00_core/OPEN_QUESTIONS.md`
- `00_core/CLAIMS_EVIDENCE.md`
- `10_workspace/active/2026-10-07_nightly_handoff.md`
- `30_experiments/QUEUE.md`
- The four reports listed below, including the Synthesis reconciliation addendum.
- `10_workspace/active/2026-10-08_repository_audit.md` for save/recovery and automation status.
- `10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md` for the latest daytime threshold/tolerance proposal.
- `30_experiments/2026-10-08_mac_lane_abft_safety/README.md` and its linked analyses for subsequently saved server work.

The October 7 handoff is historical context. Carry forward the October 8 findings and unresolved questions instead of restarting the first-night agenda.

## Experiment queue
- `30_experiments/QUEUE.md`
- The 07:00 synthesis pass may add PROPOSED heavy experiments.
- As recorded by the freshly read queue: EXP-20261008-01 and EXP-20261008-02 are **DONE** for their specified operation-level / exact decoder software campaigns; the 02 million-event-per-partition full target is recorded as executed. This is reported queue status, not an independent rerun/audit in this daytime discussion.
- EXP-20261008-03 records future static-threshold calibration/quality/correction validation as **PROPOSED, scheduling DEFERRED by user**. It is not APPROVED or ready for automatic execution.
- These statuses do not confirm physical mapping, checksum feasibility, FP calibration or end-to-end quality. New heavy proposals still require daytime review.

## Latest relevant experiment/result
A server campaign is saved under `30_experiments/2026-10-08_mac_lane_abft_safety/`. The freshly read queue records full execution for both 01 and 02 and links the full synthesis. This daytime work has not independently reproduced or audited those results. The model is integer/finite-field; FP8 threshold calibration, actual retry, hardware cost and end-to-end quality remain outside that campaign.

## Latest nightly sequence to carry forward
2026-10-08, all saved on `main`:

- [01 Explore](nightly/2026-10-08_01_explore_fault_aligned_mac_lane.md)
- [02 Stress](nightly/2026-10-08_02_stress_lane_checksum_common_mode.md)
- [03 Alternatives](nightly/2026-10-08_03_alternatives_lane_fault_reliability.md)
- [04 Synthesis](nightly/2026-10-08_04_summary_fault_domain_mapping.md)

The original 02/03/04 runs could not read all predecessors on `main`; this was not a completed sequential self-review. The 04 addendum reconciles the recovered reports without adopting their candidate designs.

## GitHub / automation status
- 01/02/03 were merged to `main` at 11:54 KST; 04 and the two queue proposals were recovered at 11:57 KST on 2026-10-08.
- The Synthesis conversation reported write blocking and an automatic pause at 07:08 KST. At 11:58 KST the user explicitly requested reactivation and direct writes to `main`.
- Actual scheduler ACTIVE/PAUSED state and its updated prompt are **not verified** by this repository audit. Thread idle status and successful manual GitHub saving do not establish scheduled-run activation or future write success.

## Open decisions for user review
- Protection domain / group size.
- Checksum/code structure and checksum count.
- Checksum precision and FP verification/correction policy.
- Condition-specific values and metadata granularity for the confirmed static acceptance threshold; quality/failure budgets, calibration coverage and correction validation remain OPEN and **deferred** to GPU/large-simulator follow-up.
- Weight/tensor/input-dependent profile sharing, validity after model/quantization changes, host delivery and comparison with host-generated/cached-weight V-ABFT.
- Mapping of data and checksum work onto physical PUs/MAC lanes.
- Exact target fault model and what is correction vs. retry.
- Which heavy experiments should be approved for Linux execution.

## Nightly priority
Do independent reliability research, not a recap. Develop the strongest current direction, try to break it, search for a genuinely different alternative, and end with decision-oriented experiment proposals.

Preserve the confirmed threshold direction and the recorded weight/host follow-up in the linked review. Do not assume V-ABFT requires DRAM-local threshold generation or claim an unmeasured hardware advantage from host placement. Numerical values, tensor/value-range calibration, task-quality impact and correction validation are deferred to later GPU/large-simulator work; do not launch that campaign or mark it APPROVED overnight. Architectural reasoning may retain cancellation/recurring-fault questions and the distinction between numerical residual and task tolerance, but do not turn it into two compulsory runtime thresholds, input-statistics computation or representative-value recovery.

## Suggested nightly depth
The intended nightly sequence remains 01/03/05/07 KST, subject to verified scheduler activation:
1. Explore / derive
2. Stress / falsify
3. Alternative search
4. Synthesis / experiment planning

## Do not spend time on
- Topics explicitly marked out of scope in `RESEARCH_CONTEXT.md`.
- Historical workspace or meeting files not linked above unless new evidence requires revisiting them.
- Heavy Linux-server experiments that should instead be queued for daytime execution.
- Repeating prior discussion without producing a new implication, counterexample, alternative, or experiment.
