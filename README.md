# PIMABFT_GPT

Research workspace for the PIEC project.

## Core loop
This repository is organized around a day/night research loop with a weekly professor-meeting checkpoint.

1. **Daytime discussion:** GPT and the user work in `10_workspace/active/`. Important confirmed decisions/results are promoted to `RESEARCH_CONTEXT.md` and `00_core/`.
2. **Professor meeting:** weekly meeting notes go to `10_workspace/meetings/`. Meeting feedback is treated as high-priority input but is not automatically promoted to confirmed project state until reviewed.
3. **Nightly research:** the scheduled researcher reads the canonical state plus `10_workspace/CURRENT.md` and only the linked/relevant files. Nightly research may use multiple staged passes when useful instead of a single run.
4. **Next-day review:** GPT and the user review the newest nightly outputs, accept/reject proposals, promote validated material, and update `CURRENT.md` for the next cycle.
5. **Archival:** superseded exploratory material can move to `90_archive/`. Negative experimental results remain with the experiment because they are evidence, not clutter.

## Reading order
1. `RESEARCH_CONTEXT.md` — canonical confirmed state.
2. `00_core/ROADMAP.md`, `OPEN_QUESTIONS.md`, `CLAIMS_EVIDENCE.md`.
3. `10_workspace/CURRENT.md` — compact handoff describing what is active now and what the nightly run should read.
4. The latest relevant professor meeting note, when listed in `CURRENT.md`.
5. Only the files explicitly linked from `CURRENT.md`, plus same-night prior passes when continuing a nightly sequence.
6. `20_design/`, `30_experiments/`, `40_paper/`, and `50_references/` only as needed.

The repository intentionally starts flat. Add subdirectories only when real file volume makes them useful.
See `AGENT_WORKFLOW.md` for operating rules.
