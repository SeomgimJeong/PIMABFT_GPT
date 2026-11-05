# Agent Workflow

This repository separates confirmed state, high-churn exploration, evidence, meeting/feedback material, and heavy server experiments.

## Experiment wall-time policy — user instruction, 2026-11-02

- The user removed the maximum duration per experiment launch, for this task and future experiments. Default overall and stage wall-time caps are **none** (`null`), including validation, saved-event auditing, MODEL replay and RTL synthesis. Do not invent a six-hour budget, reserve a publication window by truncating sampling, or skip approved configurations based on predicted runtime.
- Keep applicable CPU, RAM, output-size and free-disk safeguards. A resource failure, user cancellation or validation failure must preserve completed evidence and report PARTIAL/FAILED accurately. Unlimited duration does not authorize extra experiments, automatic retries/resumes, or scheduler changes.
- Keep frozen historical sources/configurations and completed bounded results intact. New work must use an unlimited-duration launcher rather than a legacy bounded controller. The approved small-DEC continuation uses [the November 2 launcher](30_experiments/2026-11-02_dec_small_group_confirmation/README.md).
- Runtime estimates are informational. A later explicit user time limit can override this default for that particular task.

## GitHub write authorization — user instruction, 2026-11-05

- The user explicitly requested uploading the current PIM study and gave standing authorization: “앞으로도 큰 대화 줄기가 있으면 업로드해줘.” For substantial PIEC discussion threads, this supersedes the 2026-10-08 requirement to ask separately before saving each daytime idea.
- At a natural discussion milestone, save the important research direction, design decision, analysis/proof, verified result or experiment handoff directly to main without asking again. Prefer one topic/day note and update CURRENT, relevant canonical state and evidence links as warranted. State what was saved and provide the resulting commit/link.
- Record conclusions, evidence, unresolved questions and next steps. Preserve CONFIRMED/PROPOSED/OPEN distinctions; publication is not acceptance of an assistant recommendation or proof of native feasibility. Do not log every small question or unrelated personal conversation.
- If the user explicitly excludes a discussion from publication, honor that restriction. For unrelated outputs outside this standing PIEC scope, obtain a concrete saving request or explicit acceptance as before.
- This standing publication authorization does not authorize new experiments, extra sampling, automatic retries/resumes, scheduling changes, fault-scope expansion or destructive actions. It is a conversation workflow, not a request for a new background monitor or timer. Preserve existing experiment-publication authorization below.
- Every storage, promotion, CURRENT or queue edit follows the applicable authorization scope. Verify the remote main state and preserve concurrent changes using an expected-head non-force update. [November5 record](10_workspace/active/2026-11-05_pim_secded_study_and_publication.md).

### Standing experiment-publication authorization — user instruction, 2026-10-28

- After each user-authorized experiment, the user explicitly requires committing and pushing its code/configuration, validation, results and analysis. This standing instruction supplies GitHub saving approval for those experiment outputs; do not ask again after each run.
- Before publication, verify actual completed/partial/failed status, preserve provenance and negative results, and update the relevant experiment index. Publish partial and failed outcomes with their limitations; do not label an unfinished experiment DONE.
- Fetch/pull and reconcile remote changes while preserving local work and other agents' reports. Commit the experiment-scoped changes directly to `main`, push without force, then verify the live remote commit and local synchronization. Report the resulting commit or any concrete publication failure.
- Keep source/build caches and very large raw trees out of Git. Preserve original local evidence and publish compact summaries or losslessly archived records with checksums, extraction instructions and reproducibility links.
- This instruction does not approve new experiments, expand research scope, promote hypotheses to confirmed decisions, or create/change schedulers. Unrelated daytime ideas still follow the saving-authorization rule above.

## Daytime interactive work
1. Start from `RESEARCH_CONTEXT.md`, `00_core/`, and `10_workspace/CURRENT.md`.
2. For substantial PIEC discussion threads covered by the November5 standing authorization, or another explicit saving request, put the authorized ongoing work in `10_workspace/active/` without asking again. Prefer updating one topic/day file over creating many tiny notes.
3. Within the authorized saving scope, update `10_workspace/CURRENT.md` when the active question, important file set, experiment state, relevant meeting/feedback, or next-night priority changes.
4. Promote only explicit user decisions or verified results to `RESEARCH_CONTEXT.md` and `00_core/`.
5. Move reusable, sufficiently mature design material to `20_design/`; reproducible experiments belong in `30_experiments/`.
6. `40_paper/` is only a paper-direction lens during exploration, not a fixed manuscript structure.

## Professor meeting / feedback workflow
- Store useful meeting-related material in `10_workspace/meetings/`, but do not assume a meeting note is complete or authoritative.
- Meeting material is one input stream among others. Important ideas may come from daytime discussion, literature, experiments, or later reflection.
- Do not automatically treat every professor suggestion as a confirmed project decision.
- Nightly research reads meeting material only when `CURRENT.md` links it as relevant.

## Nightly scheduled research
Default schedule (Asia/Seoul):
- **01:00 — Explore**
- **03:00 — Stress / Falsify**
- **05:00 — Alternative Search**
- **07:00 — Synthesis / Experiment Planner**

The four passes form a self-review loop rather than four repetitions of the same task. These times describe the intended schedule; verify activation in the actual scheduler. GitHub Actions is not the scheduler for this repository.

### Current nightly focus — user instruction, 2026-10-29

The authoritative immediate question is: **At exact T=0, with a separate corrector for PuD, how should group size g and checkpoint interval L be selected for W[M,N]?** Read [the focused handoff](10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) and CURRENT first. PuD-executed syndrome/decoding/correction is a later or occasional fallback idea, not a required baseline axis. Existing INT/no-PIEC-retry and SEC–QEC comparisons remain; T>0 is deferred.

For this focus, Explore derives the M,N,t,g,L comparison; Stress tests assumptions that can change that choice; Alternatives first varies g,L, placement and external-corrector sharing within the same design; Synthesis returns the selection table/rule and at most one decision-relevant next task. Broader code/cone/CRT/bit-frontier proposals are secondary and must not block this deliverable. Do not manufacture a new alternative or queue item each night. A parametric cost/coverage table with explicit OPEN fields is useful progress; complete native/RTL or every speculative stress test is not a universal prerequisite.

This focus overrides conflicting general pass wording below. It records user-authorized repository instructions, not new experiment approval or scheduler changes.

### Output-quality discussion addendum — authorized recording, 2026-10-29

Read [the latest experiment/implementation plan](10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) with CURRENT. Preserve D27's exact T=0, external-corrector, no-PIEC-retry baseline; add proposed numeric/model-quality and yield evaluation to the g,L decision. First proposed implementation is actual decoder residual/return accounting. Keep computable parametric tables moving without requiring later GPU/native/RTL completion. Bit checkpoints and low/high-bit mechanisms remain conditional candidates, not required baseline axes. Do not treat 1% GEMV error or 0.5%p accuracy loss as verified tolerances, or radius forecasts as actual DUE/SDC. This saved plan does not itself approve new heavy runs or change scheduling.

### Research-priority handoff — user instruction, 2026-10-13

The user requested group-size correction/detection exploration through a GitHub handoff and explicitly rejected the assistant-created extra one-time automation. Record this authorized priority in an active note and CURRENT so the existing nightly workflow can read it. Do not create a substitute automation because the existing scheduler is not visible. A research-priority recording is not a request to change schedule times or cadence; schedule creation/changes need an explicit scheduling request. GitHub saving and actual scheduler activation remain separate facts.

### GitHub saving and failure handling

- For writes authorized under the rule above, read and write `main` directly. The user explicitly requested this on 2026-10-08; do not create a fallback branch merely because a write fails.
- Save the dated report, record its resulting commit, and read it back from `main`. A generated file, declared permission, or commit on another branch is not a successful main handoff.
- Before updating an existing file, read its current blob SHA. For a multi-file commit, preserve the current tree and update `main` without force, using its expected head; re-read and reconcile if the head changed.
- If saving fails, retain a recoverable copy where available and report the exact failed operation and unverified files. Do not report the report/queue as saved, completed, or reviewed by a later pass.
- Later passes must list any missing predecessor reports and mark their work PARTIAL. Daytime review reconciles recovered reports and updates `CURRENT.md`.
- A write failure and an automation pause are separate states. Record any pause and user request to resume; verify the actual scheduler state before claiming reactivation. Follow explicit user instructions for schedule changes.

### Required inputs
Each pass reads:
- `RESEARCH_CONTEXT.md`
- all files in `00_core/`
- `10_workspace/CURRENT.md`
- only meeting/feedback files explicitly linked in `CURRENT.md`
- only active/design/experiment/reference files named in `CURRENT.md`
- earlier reports from the same night when continuing the staged sequence

Do not rescan the entire repository, all historical workspace files, or all meeting history by default.

### Fault-scope gate — user-confirmed, 2026-10-10

- The latest user-confirmed fault scope in RESEARCH_CONTEXT and CURRENT governs all four passes. An older report or queue item's priority does not override the current daytime disposition.
- Before using a counterexample, classify its initiating fault, location and persistence as inside the confirmed model or outside it. Keep a single physical fault distinct from several corrupted symbols or a compound fault.
- An in-scope counterexample challenges a candidate's stated guarantee. An out-of-scope counterexample is a boundary note: it does not automatically expand the protection target, refute a narrower conditional guarantee or require a new guard mechanism.
- Alternative search may change the architecture/code/recovery mechanism within the confirmed target scope. “Step outside the current design” is not permission to add arbitrary address, selector or control faults.
- Preserve original reports and completed evidence. Carry forward relevant results and mark obsolete priorities as superseded or out of current scope, without treating every historical proposal as selected or falsified.
- Rank and propose experiments for the current in-scope uncertainty. Broader coverage remains a separate user decision; nightly work must not promote that expansion or restart a deferred direction on its own.

### Pass 1 — Explore / derive
Investigate the primary open question deeply: literature, math, architecture options, fault propagation, code choices, and candidate mechanisms. Distinguish source-backed facts, inference, and new proposals.

### Pass 2 — Falsify / stress
Attack the strongest in-scope candidate from pass 1. Check counterexamples, aliasing, SDC/miscorrection, checksum corruption, propagation and invalid assumptions that change the active decision. Historical FP/threshold/retry questions apply only if current user scope includes them; do not reintroduce deferred work.

### Pass 3 — Alternative search
Follow the current focus before widening the design. For the October29 task, first explore group sizes, completed-term checkpoint intervals and separate-corrector resource choices within the fixed baseline. Different codes, bit-level checkpoints or PuD correction may be brief secondary ideas only when a demonstrated bottleneck motivates them. No alternative is required merely to fill this pass.

### Pass 4 — Synthesis / experiment planner
Compare what survived all three passes and first deliver the active decision output. For the October29 task, return the M,N,t,g,L cost/reliability table and selection rule, then at most one smallest decision-relevant next task. Do not substitute a list of new code/architecture campaigns for that table. Any experiment proposal states the fault model, parameters, metrics, success/failure criteria and what result would change the choice.

If the useful next experiment is heavy, long-running, server-specific, or would consume excessive interactive/nightly resources, **do not attempt to execute it in the scheduled task**. Add or update a PROPOSED item in `30_experiments/QUEUE.md` with enough detail for the user's VS Code Codex on the Linux server to execute it reproducibly.

Small analytical checks, lightweight scripts, or experiment scaffolds may still be created at night when useful. Never fabricate results.

### Output naming
- `YYYY-MM-DD_01_explore_<topic>.md`
- `YYYY-MM-DD_02_stress_<topic>.md`
- `YYYY-MM-DD_03_alternatives_<topic>.md`
- `YYYY-MM-DD_04_summary_<topic>.md`

Nightly runs must not promote their own proposals to CONFIRMED or edit canonical state merely because they prefer a design.

## Heavy experiment handoff
`30_experiments/QUEUE.md` is the contract between nightly research and Linux-server execution.

Nightly GPT:
- proposes only experiments that answer a concrete decision-relevant question,
- specifies exact parameters, metrics, success/failure criteria, expected runtime/resource class when estimable, and required output paths,
- marks them `PROPOSED`,
- does not claim they ran.

User + daytime GPT:
- review the proposal,
- mark it `APPROVED`, `REJECTED`, or revise it,
- ask VS Code Codex on the Linux server to execute approved jobs.

VS Code Codex / Linux server:
- pulls the repository,
- executes the approved experiment,
- writes code/config/results under `30_experiments/runs/<EXP-ID>_<short-name>/`,
- updates the queue status to `RUNNING`, `DONE`, or `BLOCKED`,
- records exact commands, environment, commit/version, seed/trial count, and output locations.

Daytime GPT + user:
- review the returned evidence before changing canonical project claims or decisions.

## Next-day review
1. Review the newest nightly sequence, especially the final summary.
2. Review new/changed items in `30_experiments/QUEUE.md` and any completed runs.
3. Mark each proposal as accepted, rejected, needs experiment, or deferred.
4. If accepted/verified, update canonical state or reusable design/evidence files.
5. Update `CURRENT.md` so the next nightly run starts from a compact, accurate handoff.

## Large files
Git should contain what is needed to understand and reproduce the work: source, configs, compact logs, CSV/JSON results, summaries, and figures. Very large traces, checkpoints, binaries, or raw datasets should be externalized and referenced from the corresponding experiment run.

