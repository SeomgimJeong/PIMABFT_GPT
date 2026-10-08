# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research. Keep it short and current.

**Last checked:** 2026-10-08 (Asia/Seoul). Research proposals remain unapproved.

## Active research question
Independent exploration: under the currently confirmed PIEC scope, what reliability architecture/code organization best supports safe correction of correctable PIM faults—especially a full MAC-lane fault—while sending uncertain/uncorrectable cases to retry?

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

The October 7 handoff is historical context. Carry forward the October 8 findings and unresolved questions instead of restarting the first-night agenda.

## Experiment queue
- `30_experiments/QUEUE.md`
- The 07:00 synthesis pass may add PROPOSED heavy experiments.
- EXP-20261008-01 (MAC-lane propagation) and EXP-20261008-02 (decoder/checksum safety) are **PROPOSED**, with no executed run directories.
- Daytime review decides whether to APPROVE them for VS Code Codex/Linux execution.

## Latest relevant experiment/result
No executed PIEC experiment. `30_experiments/runs/` contains only its README; queued parameters are proposals, not results.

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
- Mapping of data and checksum work onto physical PUs/MAC lanes.
- Exact target fault model and what is correction vs. retry.
- Which heavy experiments should be approved for Linux execution.

## Nightly priority
Do independent reliability research, not a recap. Develop the strongest current direction, try to break it, search for a genuinely different alternative, and end with decision-oriented experiment proposals.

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
