# PIMABFT_GPT

Research workspace for the PIEC project.

## Core loop
This repository is organized around a day/night research loop:

1. **Daytime discussion:** GPT and the user work in `10_workspace/active/`. Important confirmed decisions/results are promoted to `RESEARCH_CONTEXT.md` and `00_core/`.
2. **Nightly research:** the scheduled researcher reads the canonical state plus `10_workspace/CURRENT.md` and only the linked/relevant working files, then writes one focused report to `10_workspace/nightly/`.
3. **Next-day review:** GPT and the user review the nightly report, accept/reject its proposals, promote validated material, and update `CURRENT.md` for the next cycle.
4. **Archival:** superseded exploratory material can move to `90_archive/`. Negative experimental results remain with the experiment because they are evidence, not clutter.

## Reading order
1. `RESEARCH_CONTEXT.md` — canonical confirmed state.
2. `00_core/ROADMAP.md`, `OPEN_QUESTIONS.md`, `CLAIMS_EVIDENCE.md`.
3. `10_workspace/CURRENT.md` — compact handoff describing what is active now and what the nightly run should read.
4. Only the files explicitly linked from `CURRENT.md`, plus the latest relevant nightly report/experiment.
5. `20_design/`, `30_experiments/`, `40_paper/`, and `50_references/` only as needed.

The repository intentionally starts flat. Add subdirectories only when real file volume makes them useful.
See `AGENT_WORKFLOW.md` for operating rules.
