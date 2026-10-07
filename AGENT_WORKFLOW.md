# Agent Workflow

This repository separates confirmed state, high-churn exploration, and evidence.

## Daytime interactive work
1. Start from `RESEARCH_CONTEXT.md`, `00_core/`, and `10_workspace/CURRENT.md`.
2. Put meaningful ongoing work in `10_workspace/active/`. Prefer updating one topic/day file over creating many tiny notes.
3. Update `10_workspace/CURRENT.md` when the active question, important file set, experiment state, or next-night priority changes.
4. Promote only explicit user decisions or verified results to `RESEARCH_CONTEXT.md` and `00_core/`.
5. Move reusable, sufficiently mature design material to `20_design/`; reproducible experiments belong in `30_experiments/`.
6. `40_paper/` is only a paper-direction lens during exploration, not a fixed manuscript structure.

## Nightly scheduled research
1. Read:
   - `RESEARCH_CONTEXT.md`
   - all files in `00_core/`
   - `10_workspace/CURRENT.md`
   - only the active/design/experiment/reference files named in `CURRENT.md`
   - the latest nightly report only when it is relevant to continuity
2. Do **not** rescan the entire repository or all historical workspace files by default.
3. Select one primary unresolved reliability question. Prefer questions that can change a design decision, expose a counterexample, or define a needed experiment.
4. Actively try to falsify the current hypothesis before strengthening it.
5. Produce one dated report in `10_workspace/nightly/`.
6. The nightly run may create exploratory scripts/configs/results if useful, but it must not promote its own proposal to CONFIRMED.
7. Do not edit `RESEARCH_CONTEXT.md` or `00_core/` merely because the nightly analysis prefers a design. Promotion happens during daytime review.

## Nightly report requirements
Each report should contain:
- Primary question
- Why it matters
- Inputs/files read
- Analysis and counterexamples
- Evidence found
- Proposed design implication
- Proposed experiment, including measurable success/failure criteria
- What could become a paper claim/figure **if validated**
- Items requiring user review
- Recommended next priority

## Next-day review
1. Review the newest nightly report against the current design and evidence.
2. Mark each important proposal as accepted, rejected, needs experiment, or deferred.
3. If accepted/verified, update canonical state or reusable design/evidence files.
4. Update `CURRENT.md` so the next nightly run starts from a compact, accurate handoff.
5. Archive superseded exploratory notes when they no longer help active reasoning. Keep negative experiment results in place.

## Large files
Git should contain what is needed to understand and reproduce the work: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized and referenced from the corresponding experiment run.
