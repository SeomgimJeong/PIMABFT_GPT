# Agent Workflow

This repository separates volatile research work from confirmed project state.

## Before every research run
1. Read `RESEARCH_CONTEXT.md`.
2. Read `00_core/ROADMAP.md` and `00_core/OPEN_QUESTIONS.md`.
3. Read the latest relevant files in `10_workspace/active/` and `10_workspace/nightly/`.
4. Read only the design/experiment/paper files relevant to the current question.

## During work
- Put exploratory work, counterexamples, derivations, literature notes, and intermediate analyses in `10_workspace/`.
- Put experiment configurations/scripts/results in `30_experiments/`.
- Do not promote an assistant proposal to a confirmed decision.
- Prefer falsification: actively search for cases that break the current design or claimed correction guarantee.
- Every experiment should record configuration, fault model, arithmetic/decoder assumptions, seed/trial count, and output path.

## After work
- Write a dated note under `10_workspace/nightly/` for scheduled runs, or `10_workspace/active/` for interactive work.
- Move only validated/curated material into `20_design/`, `30_experiments/processed/`, or `40_paper/`.
- Update `RESEARCH_CONTEXT.md` and `00_core/DECISIONS.md` only after an explicit user decision or a verified result that belongs in the canonical state.
- Record paper-facing claims and their evidence status in `00_core/CLAIMS_EVIDENCE.md`.

## Large files
Git should contain the material needed to reproduce and understand the research: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized when they become unwieldy and referenced from a manifest in the corresponding experiment directory.
