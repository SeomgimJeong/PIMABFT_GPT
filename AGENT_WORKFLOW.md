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
- A meeting may be represented by:
  - one dated Markdown file,
  - several dated files such as raw notes + follow-up interpretation,
  - or a dated subdirectory when there are slides, figures, transcripts, or multiple artifacts.
- Preserve raw notes when available, but it is acceptable for meeting records to be partial.
- Meeting material is **one input stream among others**. Important ideas may come from daytime discussion, literature, experiments, or later reflection and do not need to be forced into the meeting note.
- Do not automatically treat every professor suggestion as a confirmed project decision.
- During later daytime discussion, extract only the useful consequences: accepted changes, questions to test, critiques, action items, or directions to ignore/defer.
- If a meeting appears to overturn a major assumption, first compare it against current evidence before discarding prior work. Preserve useful old results even if the research direction changes.
- Nightly research reads meeting material only when `CURRENT.md` links it as relevant.

## Nightly scheduled research
Nightly research may run multiple staged passes when useful. Repeating the same prompt without advancing the work is discouraged.

### Required inputs
Each pass reads:
- `RESEARCH_CONTEXT.md`
- all files in `00_core/`
- `10_workspace/CURRENT.md`
- only the meeting/feedback files explicitly linked in `CURRENT.md`
- only the active/design/experiment/reference files named in `CURRENT.md`
- earlier reports from the **same night** when continuing a staged sequence

Do **not** rescan the entire repository, all historical workspace files, or all meeting history by default.

### Recommended multi-pass sequence
Use 1–4 passes depending on the problem:

1. **Explore / derive** — investigate the primary open question, literature, math, architecture options, and candidate mechanisms.
2. **Falsify / stress** — attack the strongest candidate from pass 1; search for counterexamples, aliasing, SDC/miscorrection paths, invalid assumptions, and unfavorable edge cases.
3. **Experiment / evidence design** — translate unresolved points into concrete experiments with measurable success/failure criteria, configs, metrics, and expected paper relevance.
4. **Synthesize** — optional final pass that summarizes what survived, what failed, what requires user judgment, and the highest-value next step.

Not every night requires all four passes. A later pass must consume and improve on earlier same-night work rather than repeat it.

### Output
- Write dated reports to `10_workspace/nightly/`.
- Suggested naming:
  - `YYYY-MM-DD_01_explore_<topic>.md`
  - `YYYY-MM-DD_02_stress_<topic>.md`
  - `YYYY-MM-DD_03_experiment_<topic>.md`
  - `YYYY-MM-DD_04_summary_<topic>.md`
- A nightly pass may create exploratory scripts/configs/results if useful.
- Nightly runs must not promote their own proposals to CONFIRMED.
- Nightly runs should not edit `RESEARCH_CONTEXT.md` or `00_core/` merely because they prefer a design.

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
1. Review the newest nightly sequence, especially the final summary when present.
2. Mark each important proposal as accepted, rejected, needs experiment, or deferred.
3. If accepted/verified, update canonical state or reusable design/evidence files.
4. Update `CURRENT.md` so the next nightly run starts from a compact, accurate handoff.
5. Archive superseded exploratory notes when they no longer help active reasoning. Keep negative experiment results in place.

## Large files
Git should contain what is needed to understand and reproduce the work: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized and referenced from the corresponding experiment run.
