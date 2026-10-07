# Agent Workflow

This repository separates high-churn exploration from confirmed project state.

## Before every research run
1. Read `RESEARCH_CONTEXT.md`.
2. Read `00_core/ROADMAP.md`, `00_core/OPEN_QUESTIONS.md`, and `00_core/CLAIMS_EVIDENCE.md`.
3. Read the latest relevant files in `10_workspace/active/` and `10_workspace/nightly/`.
4. Read only the design, experiment, and reference files relevant to the selected question.

## During work
- Put exploratory work, counterexamples, derivations, literature notes, and alternative designs in `10_workspace/`.
- Scheduled runs normally write a dated note to `10_workspace/nightly/`.
- Interactive GPT/user work normally goes to `10_workspace/active/`.
- Promote material to `20_design/` only when it is mature enough to guide repeated experiments.
- Put reproducible campaigns in `30_experiments/runs/`; each campaign can create its own substructure as needed.
- Use `40_paper/` only as a research-to-paper lens: candidate problem statement, possible contributions, likely figures/tables, missing evidence, and alternative stories. Do not force the research to fit an early paper outline.
- Do not promote an assistant proposal to a confirmed decision.
- Prefer falsification: actively search for cases that break the current design or claimed correction guarantee.

## After work
- Record what was learned, what remains uncertain, and the next concrete experiment.
- Update `RESEARCH_CONTEXT.md` only for explicit user decisions or verified results that belong in canonical state.
- Update `00_core/CLAIMS_EVIDENCE.md` when evidence for or against a candidate claim changes.
- Archive superseded material instead of deleting useful research history.

## Large files
Git should contain the material needed to understand and reproduce the work: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized and referenced from the corresponding experiment run.
