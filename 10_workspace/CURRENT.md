# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research. Keep it short and current.

**Last checked:** 2026-10-08 (Asia/Seoul). Final design proposals remain unconfirmed; execution status is tracked in the experiment queue.

## User operating rule — GitHub saving

Upload/update ideas, analysis, notes, handoffs or plans only after an explicit user saving request or acceptance of a concrete saving proposal following the necessary discussion. When recording would help avoid forgetting, ask and wait for approval. Direct writes to main are the destination for authorized work, not blanket permission. Prior scheduled-task authorization applies only to its stated scope. See `AGENT_WORKFLOW.md` and `RESEARCH_CONTEXT.md` for the project rule.

## Active research question
Independent exploration: under the currently confirmed PIEC scope, what reliability architecture/code organization best supports safe correction of correctable PIM faults—especially a full MAC-lane fault—while sending uncertain/uncorrectable cases to retry?

Daytime extension under review: can coarse, offline-calibrated layer/dtype/configuration threshold profiles reduce PIM verification/retry costs while preserving a stated end-to-end quality and failure budget? This is a PROPOSED policy, not an adopted approximate-acceptance guarantee.

## Current hypothesis / candidate design
No final code/group/checksum organization is confirmed.

Current boundaries to preserve:
- ABFT/checksum-based PIM reliability.
- OD-ECC is not intended to remain as the primary protection mechanism; possible redundancy reuse is under study.
- Correct when sufficiently safe; otherwise retry.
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
- As recorded by the current queue/campaign README: EXP-20261008-01 is **DONE** for the specified operation-level software campaign; EXP-20261008-02 is **APPROVED**, with implementation/validation/pilot completed and the million-event-per-class target unexecuted.
- These statuses do not confirm physical mapping, checksum feasibility, FP calibration or end-to-end quality. New heavy proposals still require daytime review.

## Latest relevant experiment/result
A server campaign is now saved under `30_experiments/2026-10-08_mac_lane_abft_safety/`. Its README records the operation-level full run for 01 and finite-field exhaustive checks/pilot for 02. The current threshold review has checked the queue and campaign index, not independently reproduced or audited the results. The model is integer/finite-field; FP8 thresholds, actual retry and hardware cost remain outside that campaign.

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
- Whether to adopt application-quality-aware acceptance and static threshold profiles; quality/failure budgets, calibration coverage and profile granularity remain OPEN.
- Mapping of data and checksum work onto physical PUs/MAC lanes.
- Exact target fault model and what is correction vs. retry.
- Which heavy experiments should be approved for Linux execution.

## Nightly priority
Do independent reliability research, not a recap. Develop the strongest current direction, try to break it, search for a genuinely different alternative, and end with decision-oriented experiment proposals.

For the latest daytime proposal, stress the distinction between rounding tolerance and task tolerance, harmful multi-output/checksum cancellation, calibration shift/recurring faults, and the measured cost advantage over cached V-ABFT. See the linked static-threshold review; do not adopt its profile policy or add heavy runs as APPROVED overnight.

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
