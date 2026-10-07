# Current Working Handoff

This file is the compact bridge between daytime discussion and nightly research. Keep it short and current.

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
None linked for tonight.

## Files the next nightly run should read
- `RESEARCH_CONTEXT.md`
- `00_core/ROADMAP.md`
- `00_core/OPEN_QUESTIONS.md`
- `00_core/CLAIMS_EVIDENCE.md`
- `10_workspace/active/2026-10-07_nightly_handoff.md`
- `30_experiments/QUEUE.md`

Today is expected to contain mostly paper-reading discussion, so do not assume that lack of a new active design note means there is nothing to research. Use the handoff above to work independently from the existing project state.

## Experiment queue
- `30_experiments/QUEUE.md`
- The 07:00 synthesis pass may add PROPOSED heavy experiments.
- Daytime review decides whether to APPROVE them for VS Code Codex/Linux execution.

## Latest relevant experiment/result
No new PIEC experiment linked for tonight.

## Latest nightly sequence to carry forward
None yet; tonight starts the first full four-pass sequence.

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
Use the full 4-pass sequence tonight:
1. Explore / derive
2. Stress / falsify
3. Alternative search
4. Synthesis / experiment planning

## Do not spend time on
- Topics explicitly marked out of scope in `RESEARCH_CONTEXT.md`.
- Historical workspace or meeting files not linked above unless new evidence requires revisiting them.
- Heavy Linux-server experiments that should instead be queued for daytime execution.
- Repeating prior discussion without producing a new implication, counterexample, alternative, or experiment.
