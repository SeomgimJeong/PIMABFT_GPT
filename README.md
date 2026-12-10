# PIMABFT_GPT

Research workspace for the PIEC project.

## 2026-12-06 PuM ABFT 연구 시작

PIMtegrity 논문과 병행하는 새 PuM ABFT 연구의 시작일은 2026-12-06 (KST)이다. [연구 방향과 첫 평가 절차](10_workspace/active/2026-12-06_pum_abft_research_kickoff.md)에 기존 $g$·$L$ 개념, PIMtegrity 기준의 비교와 이전 PuM 결과의 참고 범위를 기록했다.

## 이전 PIM 연구 기록

59+5 PIM design requirement (2026-11-15): [59+5, all INT8 inputs and UINT8 scales](20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md). Input-restricted and special-scale research paths have been removed. Arbitrary INT32 recovery at long L remains an open design goal.

[MAC·cell·PuD 오류 확률의 문헌과 sweep 검토](30_experiments/2026-11-05_pim_error_probability_sweep/README.md) — 확률 단위별 제안과 재현 가능한 노출 계산, 새 fault campaign 미실행.

PIM SECDED discussion (2026-11-05): [SECDED design and verified scope](10_workspace/active/2026-11-05_pim_secded_study_and_publication.md), [report/code/RTL and full evidence](30_experiments/2026-11-04_pim_secded_study/README.md), [VSC handoff](30_experiments/2026-11-04_pim_secded_study/VSC_TASK.md).

## Repository

The active GitHub repository is [SeomgimJeong/PIMABFT_GPT](https://github.com/SeomgimJeong/PIMABFT_GPT), restored at the user's request on 2026-10-08. Authorized uploads target its `main` branch. The Linux working directory remains `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT`; its `origin` points to this repository.

Merged `position_results.csv` files under `30_experiments/**/runs/<experiment>/<run>/` are tracked with Git LFS so full experiment results can exceed GitHub's regular-file size limit. Install Git LFS before cloning or pulling this repository, then run `git lfs install` and `git lfs pull` to obtain the full CSV contents. Existing build-directory and Python-cache exclusions remain in effect.

The [initial migration record](90_archive/2026-10-08_repository_migration.json) and [return record](90_archive/2026-10-08_repository_return.json) document the repository changes, original-to-LFS commit mapping, and local history backups.

## Latest implementation discussion

[2026-11-03: gem5-CIMD MAT16 4K² GEMV 및 correction overhead VSC 인계](30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) — 현재 논의·매핑과 상세 실행 지시. Simulator source/정적 검증 완료, gem5 build/run 및 새 MC 미실행.

[2026-11-01: CS-1 p1.7e-6 SEC/DEC/TEC g,L 확장 VSC 인계](30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md) — 완전 PuD GEMV, 추가 지연·실제 정정 횟수·회로 크기로 비교. 5869회·fresh2000×2완료,독립감사PASS;99%지원점0/TEC확인미배정의PARTIAL결과. 신규DEC4회로실합성과MODEL결과/한계는링크된분석참조.

[2026-10-29: PuD output quality, model tolerance and experiment/implementation plan](10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) — actual decoder residuals and yield first, followed by model sensitivity and group/checkpoint cost selection. Preserves T=0, separate correction and no PIEC retry; numerical targets and new mechanisms remain proposals.

## Core loop
This repository is organized around a day/night research loop with a weekly professor-meeting checkpoint and a separate heavy-experiment execution path.

1. **Daytime discussion:** GPT and the user discuss the research. After the user requests or approves saving, authorized material goes to `10_workspace/active/`; important confirmed decisions/results may be promoted to `RESEARCH_CONTEXT.md` and `00_core/` within that saving scope.
2. **Professor meeting:** useful meeting/feedback material goes to `10_workspace/meetings/`. It is one input stream, not the canonical project state.
3. **Nightly research:** the scheduled researcher reads the canonical state plus `10_workspace/CURRENT.md` and only linked/relevant files. The intended schedule is **01:00 Explore / 03:00 Stress / 05:00 Alternatives / 07:00 Synthesis (Asia/Seoul)**. A documented schedule does not establish that all four automations are active or that a sequential review completed.
4. **Experiment queue:** if a high-value experiment is too heavy, long, server-specific, or token-expensive for the nightly run, the 07:00 synthesis pass writes a PROPOSED item to `30_experiments/QUEUE.md` instead of pretending to execute it.
5. **Linux execution:** during daytime, the user can ask VS Code Codex on the Linux server to execute approved queue items against this repository. Each experiment gets `30_experiments/<YYYY-MM-DD>_<short-name>/` with its summary results in `results/`; large raw outputs stay in the local-only `30_experiments/runs/` (see [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md)).
6. **Next-day review:** GPT and the user review nightly outputs and completed server experiments, accept/reject proposals, promote validated material, and update `CURRENT.md`.
7. **Archival:** superseded exploratory material can move to `90_archive/`. Negative experimental results remain with the experiment because they are evidence.

## Reading order
1. `RESEARCH_CONTEXT.md` — canonical confirmed state.
2. `00_core/ROADMAP.md`, `OPEN_QUESTIONS.md`, `CLAIMS_EVIDENCE.md`.
3. `10_workspace/CURRENT.md` — compact handoff describing what is active now and what the nightly run should read.
4. Relevant meeting/active/design/reference files linked from `CURRENT.md`.
5. `30_experiments/QUEUE.md` when planning or reviewing server work.
6. Same-night prior reports when continuing a nightly sequence.
7. `20_design/`, `30_experiments/<experiment>/results/`, `40_paper/`, and `50_references/` only as needed.

The repository intentionally starts flat. Add subdirectories only when real file volume makes them useful.
Save research material to `main` when the task explicitly includes publication or the user approves that upload. Record conclusions, evidence, unresolved points and next steps while preserving CONFIRMED/PROPOSED/OPEN distinctions. Verify each saved report on `main`. See [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md) for the publication rules.

The 2026-10-08 reports are present, but their original staged handoff was incomplete. See [the repository audit](10_workspace/active/2026-10-08_repository_audit.md) and `10_workspace/CURRENT.md` for recovery and automation-status limits.

See `AGENT_WORKFLOW.md` for operating rules.



