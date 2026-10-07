# PIMABFT_GPT

Research workspace for the PIEC project.

## Core loop
This repository is organized around a day/night research loop with a weekly professor-meeting checkpoint and a separate heavy-experiment execution path.

1. **Daytime discussion:** GPT and the user work in `10_workspace/active/`. Important confirmed decisions/results are promoted to `RESEARCH_CONTEXT.md` and `00_core/`.
2. **Professor meeting:** useful meeting/feedback material goes to `10_workspace/meetings/`. It is one input stream, not the canonical project state.
3. **Nightly research:** the scheduled researcher reads the canonical state plus `10_workspace/CURRENT.md` and only linked/relevant files. The four passes explore, falsify, search alternatives, and synthesize.
4. **Experiment queue:** if a high-value experiment is too heavy, long, server-specific, or token-expensive for the nightly run, the 07:00 synthesis pass writes a PROPOSED item to `30_experiments/QUEUE.md` instead of pretending to execute it.
5. **Linux execution:** during daytime, the user can ask VS Code Codex on the Linux server to execute approved queue items against this repository and write reproducible results under `30_experiments/runs/`.
6. **Next-day review:** GPT and the user review nightly outputs and completed server experiments, accept/reject proposals, promote validated material, and update `CURRENT.md`.
7. **Archival:** superseded exploratory material can move to `90_archive/`. Negative experimental results remain with the experiment because they are evidence.

## Reading order
1. `RESEARCH_CONTEXT.md` — canonical confirmed state.
2. `00_core/ROADMAP.md`, `OPEN_QUESTIONS.md`, `CLAIMS_EVIDENCE.md`.
3. `10_workspace/CURRENT.md` — compact handoff describing what is active now and what the nightly run should read.
4. Relevant meeting/active/design/reference files linked from `CURRENT.md`.
5. `30_experiments/QUEUE.md` when planning or reviewing server work.
6. Same-night prior reports when continuing a nightly sequence.
7. `20_design/`, `30_experiments/runs/`, `40_paper/`, and `50_references/` only as needed.

The repository intentionally starts flat. Add subdirectories only when real file volume makes them useful.
See `AGENT_WORKFLOW.md` for operating rules.
