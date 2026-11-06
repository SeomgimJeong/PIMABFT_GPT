# 로컬 서버 결과 전체 게시 — 2026-11-06

사용자의 “그러면 다 push” 요청으로 로컬 L1/2의 최종 완료 결과와 gem5의 최신 실행 기록을 추가한다. 원격 main을 먼저 pull했고 원본·실행 프로세스·source/config는 보존했다. 새 MC·build·재실행·scheduler 변경은0이다.

| 실험 | 실제 상태 | 게시 자료 |
|---|---|---|
| DEC g4 L1/2, 실제·난수 | **DONE 44,000/44,000회,5,500/5,500job**, 11월6일08:16:17KST 완료 | [최종 보고서](L1_L2_DONE/report/report.md), [전체 품질/평균 L2/NMSE](L1_L2_DONE/report/quality.csv), [1/2/3%와 CI](L1_L2_DONE/report/cuts.csv), [집계](L1_L2_DONE/report/overall_descriptive.csv), [그림](L1_L2_DONE/report/success_by_fixture.png), [재현 코드](../../2026-11-05_dec_g4_L1_L2_random_real/README.md) |
| gem5-CIMD MAT16 GEMV | **RUNNING**, PID/start tick을 live 확인. smoke15건과 full-size 대조군3건 완료, L4 P0_FULL 실행 중 | [관측 시점 상태](GEM5_RUNNING_SNAPSHOT/LIVE_STATE.json), [원래 manifest](GEM5_RUNNING_SNAPSHOT/manifest.json), [완료 full-size case](GEM5_RUNNING_SNAPSHOT/native_full/artifacts/gemv_cases.json), [명령·설정](GEM5_RUNNING_SNAPSHOT/native_full/command.json) |

L1/2의 원래 source/build·검증·seed·input·최종 report를 보존했다. 모든44,000시행의 최종 M0/M1/P0 vector132,000개(정수 좌표540,672,000개)는 실행 시 독립 감사 뒤 DONE으로 처리했다. 이번 게시에서도5,500job 전체의 audit/execution/config SHA, 상태·분모와 raw fingerprint를 최종 보고서와 대조했다. [검증 결과](L1_L2_DONE/PUBLICATION_JOB_AUDIT.json)와 [원시 job SHA inventory](L1_L2_DONE/raw_job_inventory.jsonl.gz)를 포함한다.

최종 보고서가 사용하는 두 정상 SHA 검증 경로(warm cache 재검증 및 첫 gzip/CRC 읽기)를 모두 확인했다. 게시 수집기의 첫 시도는 두 번째 표기를 인식하지 못해 멈췄고, 해당 임시 export를 `PIM_ABFT/launch_logs/`에 보존한 뒤 두 source 경로를 확인해 새 빈 폴더에 다시 수집했다. 실험 원본·표본·결과는 변경하지 않았다.

## L1/2 입력과 결과 읽기

실제 모델은 이전 L4/8/12와 동일한 OPT W8A8 decode10쌍이다. 각 고정 W/x·각L에2,000회씩40,000회다. 난수는 매 시행 새로운 uniform signed INT8 W/x를 만들며 각L2,000회씩4,000회다. M0/M1/P0와L 비교는 paired이며 입력 모집단을 합치지 않는다. 실제 입력은10개 고정 pair의 기술 통계이고 새로운 prompt 모집단의 보장은 아니다. 이전 난수 L4/8과는 namespace가 달라 paired가 아니다.

P0의 전체 vector 상대L2 cut 결과:

| 입력 | L | n | ≤1% | ≤2% | ≤3% |
|---|---:|---:|---:|---:|---:|
| 실제10쌍 혼합 | 1 | 20,000 | 99.280% | 99.515% | 99.655% |
| 실제10쌍 혼합 | 2 | 20,000 | 96.545% | 97.630% | 98.295% |
| fresh 난수 | 1 | 2,000 | 100% | 100% | 100% |
| fresh 난수 | 2 | 2,000 | 100% | 100% | 100% |

100%는 해당 표본의 관측 비율이며 실제 실패확률0을 뜻하지 않는다. 실제 pair별 및 난수 cohort별 CI는 `cuts.csv`에 있다. 평균 상대L2·평균NMSE=mean(E/Q)·절대L2·quantile·pooled energy는 각각의 열을 따른다. [trial_metrics.csv.gz](L1_L2_DONE/report/trial_metrics.csv.gz)에 모든 시행의 개별 metrics를 보존한다. 4096² signed INT8, 논리 MAJ3 출력당 IID p1.7e-6, DEC t2/r4/g4, T0/정상 외부 corrector/no retry/raw whole-tuple DUE 조건이다. 모델PPL·물리 BER·native AP/AAP timing 결과와 구분한다.

## gem5와 이전 게시물

gem5 전체 완료를 주장하지 않는다. 현재 snapshot의 completed full-size case는 L4 M0_DATA_ONLY/M1_MATCHED_CHECK_COMPUTE_BYPASS/CHECK_ONLY_HEALTHY이며 exit0·golden match PASS다. 진행 중 P0_FULL의 command/config와 빈/중간 stats도 당시 상태로 남겼다. 개별 완성 case의 result/ROI/lifecycle 검증과 stats를 포함하며, active case의 빈/중간 stats를 최종 ROI로 사용하지 않는다. capture/corrector·LC/GB timing에는 명시적인 controller/DDR MODEL 경계가 남아 있다. 현재 live 상태는 원본 run을 확인한다.

기존 게시 결과도 유지한다.

- [실제 DEC L4/8/12 60,000회와 이전 난수 DEC24,000·SEC8,000회](../2026-11-05_execution_update/README.md). 여기에 있던 L1/2·gem5 중간 snapshot은 역사적 시점이며 이 폴더의 최신 기록이 우선한다.
- [tera:8002 PIM H0/H1 완료 결과](../2026-11-06_pim_h0_h1_peff_DONE/README.md).
- [기존 timing MODEL I/O 수정 source 보완](../../runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/timing_postmortem/compatibility_repair/README.md). 기존 before/after receipt SHA에 맞는 원본5개를 추가했으며 새실행은0이다.

## 원본·재현·검증

[PUBLICATION_INDEX.json](PUBLICATION_INDEX.json)과 각 `EXPORT_MANIFEST.json`에 source/run 경로·bytes·SHA를 기록했다. L1/2 원본은 `30_experiments/2026-11-05_dec_g4_L1_L2_random_real/runs/campaign_20261105T144849_377131+0900/`, gem5 원본은 `30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/`다. 대형 raw vector/debug log/ELF/build/WXY는 그대로 서버에 보존한다. 원시 vector는 실행 시 전수 감사했고, 이번 게시에서는 기존 SHA·현재 receipt SHA·fingerprint를 확인하며 변경된 fingerprint만 raw SHA를 다시 읽는다. 전체13개 최종 report output의 SHA도 대조했다.

큰 JSON은 lossless `.json.gz`로 압축한다. 예를 들어 `gzip -dc L1_L2_DONE/report/summary.json.gz`로5,500job provenance와 raw SHA를 볼 수 있다. 기존 gzip은 그대로 보존했다. 다음 명령은 게시 bytes/복원 SHA/source/report와 완료 분모·job 감사 inventory·gem5 snapshot의 검증을 수행하며 새 simulation은 하지 않는다.

```bash
python3 30_experiments/publication/local_result_evidence.py verify \
  30_experiments/publication/2026-11-06_local_L1_L2_and_gem5
```

[PUBLICATION_VERIFICATION.json](PUBLICATION_VERIFICATION.json)에 이번 검증을 저장했다. 새 야간 실험 요청의 PROPOSED 상태와 기존 실행·scheduler는 변경하지 않았다.
