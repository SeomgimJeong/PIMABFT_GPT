# Agent Workflow

This repository separates confirmed state, high-churn exploration, evidence, and meeting/feedback material.

## Daytime interactive work
1. Start from `RESEARCH_CONTEXT.md`, `00_core/`, and `10_workspace/CURRENT.md`.
2. Put meaningful ongoing work in `10_workspace/active/`. Prefer updating one topic/day file over creating many tiny notes.
3. Update `10_workspace/CURRENT.md` when the active question, important file set, experiment state, relevant meeting/feedback, or next-night priority changes.
4. Promote only explicit user decisions or verified results to `RESEARCH_CONTEXT.md` and `00_core/`.
5. Move reusable, sufficiently mature design material to `20_design/`; reproducible experiments belong in `30_experiments/`.
6. `40_paper/` is only a paper-direction lens during exploration, not a fixed manuscript structure.

## Professor meeting / feedback workflow
- Store useful meeting-related material in `10_workspace/meetings/`, but do not assume a meeting note is complete or authoritative.
- A meeting may be represented by one dated Markdown file, several dated files, or a dated subdirectory when there are multiple artifacts.
- Preserve raw notes when available, but it is acceptable for meeting records to be partial.
- Meeting material is one input stream among others. Important ideas may come from daytime discussion, literature, experiments, or later reflection.
- Do not automatically treat every professor suggestion as a confirmed project decision.
- During later daytime discussion, extract only the useful consequences: accepted changes, questions to test, critiques, action items, or directions to ignore/defer.
- If a meeting appears to overturn a major assumption, first compare it against current evidence before discarding prior work.
- Nightly research reads meeting material only when `CURRENT.md` links it as relevant.

## Nightly scheduled research
Default schedule (Asia/Seoul):
- **01:00 — Explore**
- **03:00 — Stress / Falsify**
- **05:00 — Alternative Search**
- **07:00 — Synthesis / Experiment Planner**

The four passes form a self-review loop rather than four repetitions of the same task.

### Required inputs
Each pass reads:
- `RESEARCH_CONTEXT.md`
- all files in `00_core/`
- `10_workspace/CURRENT.md`
- only meeting/feedback files explicitly linked in `CURRENT.md`
- only active/design/experiment/reference files named in `CURRENT.md`
- earlier reports from the same night when continuing the staged sequence

Do not rescan the entire repository, all historical workspace files, or all meeting history by default.

### Pass 1 — Explore / derive
Investigate the primary open question deeply: literature, math, architecture options, fault propagation, code choices, and candidate mechanisms. Distinguish source-backed facts, inference, and new proposals.

### Pass 2 — Falsify / stress
Attack the strongest candidate from pass 1. Search for counterexamples, aliasing, SDC/miscorrection paths, checksum corruption, persistent lane/accumulator faults, shared-path failures, FP/threshold corner cases, invalid assumptions, and cases where retry would not trigger or help.

### Pass 3 — Alternative search
Deliberately step outside the current design. Search for genuinely different checksum/code constructions, group mappings, retry policies, redundancy uses, or problem formulations. Do not invent alternatives for novelty alone; an alternative should change a meaningful trade-off, resolve a stress-pass weakness, or motivate a discriminating experiment.

### Pass 4 — Synthesis / experiment planner
Compare what survived all three passes. Rank at most three candidate directions, identify the most decision-relevant uncertainty, and design the highest-information next experiment with explicit fault model, parameters, metrics, success/failure criteria, and the result that would change the design decision. Create experiment scaffolds only when useful; never fabricate results.

### Output naming
- `YYYY-MM-DD_01_explore_<topic>.md`
- `YYYY-MM-DD_02_stress_<topic>.md`
- `YYYY-MM-DD_03_alternatives_<topic>.md`
- `YYYY-MM-DD_04_summary_<topic>.md`

Nightly runs may create exploratory scripts/configs/results, but they must not promote their own proposals to CONFIRMED or edit canonical state merely because they prefer a design.

## Nightly report requirements
Each report should contain:
- Primary question
- Why it matters
- Inputs/files read
- Analysis and counterexamples
- Evidence found
- Proposed design implication
- Proposed experiment, including measurable success/failure criteria
- What could become a paper claim/figure if validated
- Items requiring user review
- Recommended next priority

## Next-day review
1. Review the newest nightly sequence, especially the final summary.
2. Mark each important proposal as accepted, rejected, needs experiment, or deferred.
3. If accepted/verified, update canonical state or reusable design/evidence files.
4. Update `CURRENT.md` so the next nightly run starts from a compact, accurate handoff.
5. Archive superseded exploratory notes when they no longer help active reasoning. Keep negative experiment results in place.

## Large files
Git should contain what is needed to understand and reproduce the work: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized and referenced from the corresponding experiment run.
