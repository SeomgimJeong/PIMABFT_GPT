# Experiments

**2026-11-05 실행 상태·게시:** [완료 결과와 진행 중 snapshot](publication/2026-11-05_execution_update/README.md). 실제 OPT decode DEC g4 L4/8/12 60,000회, 난수 DEC24,000회·SEC8,000회는 DONE/검증 PASS다. [후속 L1/2 실제·난수44,000회](2026-11-05_dec_g4_L1_L2_random_real/README.md)는 RUNNING(게시 시점11,312회). 코드·고정 config·seed·L2/NMSE·원본 경로/SHA·압축 복원 안내를 함께 보존했다.

- [2026-11-03 gem5-CIMD MAT16 4K² GEMV와 correction-overhead 연동](2026-11-03_gem5_cimd_mat16_gemv/README.md) — Nov4 event 수정 뒤 native controls·15-case smoke DONE, native_full RUNNING. [게시 시점 manifest](publication/2026-11-05_execution_update/GEM5_RUNNING_SNAPSHOT/manifest.json). 전체 native GEMV/throughput 완료를 뜻하지 않는다.

Keep each experiment campaign in a dated directory:

```text
30_experiments/
  QUEUE.md
  YYYY-MM-DD_<campaign_name>/
    README.md
    run.sh
    src/
    runs/
    analysis/
```

`QUEUE.md` remains the global proposal/execution index. A campaign contains its
code, configuration, every saved run, validation, analysis, figures and command
entry point. Related EXP IDs can share one campaign and common implementation.
Create another dated campaign for a substantively different experiment; repeated
executions within one campaign get their own timestamped run directories.

## Current campaign

- **2026-11-04 실제 모델 입력 확보 완료:** [OPT-6.7B 실제 decode W/X](real_int8_wx_capture/DECODE_README.md), `COMPLETE_REAL_W8A8_DECODE`. 블록0/15/31 q_proj/out_proj,6개4096²INT8 W와각1000개 실제 single-token decode X,전체 INT64 재검증 두 차례 PASS. [분석](real_int8_wx_capture/RESULTS_DECODE_20261104.md)·[검증 기록/복원](real_int8_wx_capture/evidence/README.md). 기존 prefill은 별도 보존, 새 ABFT/MC/gem5 실행은 하지 않았다.

- **2026-11-03 SEC 완료:** [작은 SEC fixed2000](2026-11-02_sec_small_group_confirmation/README.md),EXP-20261102-03. g2/4 × L1/2,4셀 각2000회/총8000회 DONE. DEC 종료·검증 뒤 one-time queue로 실행했고 독립 감사·MODEL·generic RTL·최종 요약 PASS다. [결과 분석](publication/2026-11-05_execution_update/SEC_RANDOM_DONE/RESULT_ANALYSIS.md). CPU1개예약/최대63worker/시간·RAM·AS 상한없음.

- **2026-11-03 DEC 완료:** [작은 DEC fixed2000](2026-11-02_dec_small_group_confirmation/README.md), EXP-20261102-02. g2/4/8 × L1/2/4/8,각2000회/총24000회 DONE. 독립 감사·MODEL·generic RTL·최종 요약 PASS. [분석·자원 변경 이력](publication/2026-11-05_execution_update/DEC_RANDOM_DONE/RESULT_ANALYSIS.md). 진행 중 사용자 승인으로 최대63worker/CPU1개예약/시간·RAM·AS 상한없음으로 확장했으며 완료 ID는 보존했다. source/설정/자원 변경 기록과 이전 결과를 유지한다.

- **2026-11-01 최신 요청:** [CS-1 단일 p의 SEC/DEC/TEC g,L 확장](2026-11-01_cs1_sec_dec_tec_frontier/README.md) · [VSC_TASK](2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md). p1.7e-6, g2..64/L1..4096,234개 후보/93개 coarse 요청. **PARTIAL, 독립 감사 PASS:**5869회/17607출력,SEC4/L1·DEC64/L1 fresh2000씩완료;99%지원점0,SEC3%미해결,TEC확인미배정. DEC64MODEL8000records와신규DEC4종합성/기존6종검증재사용. 실제결과/후속제안은위README,이전run보존.

- [2026-10-31 fully-PUM tree latency, repair frequency and corrector area](2026-10-31_pum_tree_latency_area/README.md) — EXP31-03 PARTIAL with saved-evidence auditPASS:1325attempts,5300MODELrecords,6genericRTLvariants; heldout NOT_STARTED andStage0 3/16. See its linked actual results; predecessor sources/runs unchanged.

- [2026-10-31 SEC-first4K² architecture frontier](2026-10-31_architecture_sec_tec_frontier/README.md) — EXP31-02 bounded discovery DONE (32 noisy attempts plus3p0;4 per cell, not99% confirmation). Includes primary-source/graph screening distinctions, MVDRAM/internal-reduction comparison, compact evidence and concrete VSC task. Long comparative execution DONE_BOUNDED with13503attempts andindependent auditPASS; native timing andphysicalarea remain OPEN.

- [2026-10-30 independent ChatGPT TEC Monte Carlo replication](2026-10-30_chatgpt_tec_replication/README.md) — EXP30-04 DONE:49 profiles/8,960 complete attempts, fresh512-attempt256² and64-attempt1024² panels; actual MAJ producer/exact TEC/raw DUE passthrough, full integer-output audit plus98 independent NumPy gold checks. Records 1/2/3% probabilities and confidence separately from the concurrently completed EXP30-03 campaign; full raw vectors are preserved through the linked archive.

- [2026-10-30 small-g / large-L DEC–TEC quality frontier](2026-10-30_dec_tec_quality_frontier/README.md) — EXP30-03 DONE_BOUNDED;51,788 unique physical attempts/114,668 policy outputs, full postrun audit PASS. Includes A/B/C, M0/M1 and P0/P1, raw DUE passthrough,12 heldout producer configurations plus9 deduplicated M0 controls at2,000 attempts each. The three large shapes have64-attempt exploratory evidence, not heldout certification; native timing/physical calibration/real-model accuracy remain OPEN. Source history retains the strictly recorded postrun reporter-only cost-key repair. Combined-report/heatmap/archive commands and restore/replay instructions are linked in the campaign README.

- [2026-10-30 retained TEC residual/return and external-service accounting](2026-10-30_residual_callback_accounting/README.md) — EXP30-01 scoped same-trial replay completed:1,001 retained attempts,4,004 independent checkpoint checks. Returned residuals were zero in this subset; higher fixed-F strata lose return yield through DUE. Native callback/ACK/commit/queue/timing remain OPEN. One worker, original binary/source/input preserved; `./run.sh` saves analysis and plots automatically.
- [2026-10-30 large-matrix partial-bit/per-bit reliability](2026-10-30_bitwise_reliability_validation/README.md) — user-requested software/model validation completed, including actual faultable MAJ/checksum decoding and integrated adaptive precision; physical reliability/efficiency and model accuracy remain unverified. Negative mixed-protection outcomes and full reproduction receipts are preserved.
- [2026-10-27 MIMDRAM protection throughput and PuM/PIM BER](2026-10-27_pum_throughput_ber_request/EXECUTION.md) — implementation and independent validation complete; all17,234 bounded-pilot jobs finished without job failures. Native timing, primary large-G QEC/precision/main scaling and proxy-cost reconciliation remain explicit PARTIAL/BLOCKED subgates. The maximum shared worker cap is63 with one reserved logical CPU.
- [2026-10-26 latest r3 and common backlog validation](2026-10-26_backlog_validation/README.md) — user-selected latest-r3/common scope executed; 10 bounded software stages and independent validators passed. [Results and remaining scope](2026-10-26_backlog_validation/RESULT_ANALYSIS.md) preserve the unsafe audit-write and outside-envelope interleaving counterexamples. `./run.sh full` repeats all selected stages with automatic analysis; native interfaces and unexecuted historical components remain explicit.
- [2026-10-11 single-cell repair and MAC/checksum execution](2026-10-11_single_cell_mac_recovery/README.md) — both declared integer campaigns completed on 2026-10-12: MAC Stage0/K32 pilot and cell K64 deterministic/K128 follow-up. All 28 independent validations passed. Run `./run.sh` from that campaign to repeat the bounded pilot, or `./run.sh validate` for build/gate/smoke checks only. Source, fixtures, per-case results and validation receipts are retained.
- [2026-10-08 MAC-lane propagation and ABFT decoder safety](2026-10-08_mac_lane_abft_safety/README.md)
- [Research analysis](2026-10-08_mac_lane_abft_safety/ANALYSIS.md)
- [Completed million-per-class full results](2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md)
- [Executed validation report](2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md)

Run from that campaign directory with `./run.sh smoke` or `./run.sh validate`.
Experiment-specific scripts inside `src/` support custom arguments.

## Parallel execution

Edit [core_config.txt](core_config.txt) to set the maximum concurrent simulation
processes. Put one positive integer in the file, for example `16`. Empty,
comment-only or missing files select `max(1, available logical CPUs - 1)` using
the process CPU affinity. Invalid values fail before a run is created.

The October 8 campaign reads this file automatically for all profiles, including
`./run.sh full`. Experiments run sequentially; independent seed/configuration
jobs within an experiment run in parallel. The number of jobs can limit actual
concurrency. Every run records the configuration, actual worker count and job
commands. Changes to this file apply to the next experiment invocation.

The October 11/12 campaign also reads this file, with the proposal's additional
cap of four concurrent processes and 600 seconds per experiment. Its shared
build cache avoids source/executable copies for repeated runs.

The October 26 batch reads the same file with its proposals' stricter one-worker
cap. It executes stages serially and records both configured and actual workers.

## Execution and evidence

Proposals alone are not experimental evidence. Heavy server work follows the
user's daytime instructions. Completed runs must record actual parameters,
fault/arithmetic assumptions, seed/trials, exact commands, environment, code
version/source snapshot, outputs and conclusions. Keep negative and interrupted
runs unless the user explicitly requests cleanup; record the selection and
deleted-run provenance. Incomplete runs do not enter research-result denominators.

Never overwrite an earlier run. Large binaries/datasets need not be committed;
record their local/external locations. Promote research decisions only after
reviewing evidence with the user.

