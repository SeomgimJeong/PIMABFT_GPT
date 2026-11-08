# gem5 완료15구성·로그 정리·미완료 구성 재실행 — 2026-11-08

사용자의 “GitHub 새 실험 수행, 끝난 결과 push” 요청으로 최신 main을 먼저 pull한 뒤 완료된 native 결과를 검증·수집했다. **완료15구성**과 **실행 중5구성**을 구분한다. 이 수집에서 새 simulation·오류 표본은0이다. 원시 입력/ELF/build는 서버에 보존하며 대형 주소 변환 로그는 별도 사용자 승인에 따라 삭제했다.

## 완료 결과

같은 synthetic fullrange signed INT8 W[4096,4096], x[4096], seed20261103·DEC g4/r4·MAT16이다. 원래 L4/8/12와 L1/2용 guest 확장을 구분해 source/ELF/ROI를 결합했다. 실제 OPT 입력 품질 MC·PIM 재시도 실험과 합치지 않는다. 단위는 **명시적 ROI simTicks/10^12의 시뮬레이션 초**이고, 서버 wall time이 아니다.

| L | M0_DATA_ONLY | M1 검사 우회 | CHECK_ONLY | P0_FULL | CHECK/M0 |
|---|---:|---:|---:|---:|---:|
| 1 | 263.878192001 | 640.615204472 | 재실행 중 | 재실행 중 | 미측정 |
| 2 | 263.144316508 | 633.953763155 | 재실행 중 | 재실행 중 | 미측정 |
| 4 | 260.218706472 | 627.538151793 | 694.016676526 | 692.752501776 | 2.667051 |
| 8 | 258.300042731 | 622.020583774 | 656.033905760 | 654.773225708 | 2.539813 |
| 12 | 258.605528154 | 622.981441104 | 646.443980471 | 실행 중 | 2.499730 |

숫자·tick·명령 수·capture 수·guest/result/ROI SHA는 [completed_cases.csv](completed_cases.csv)에 있다. 모든15구성은 실제 command exit0, DATA4096개 전체 gold 일치, native/guest 명령 카운터와 마지막 DRAIN의 대기·ledger0을 확인했다. CHECK 연산 구성의 guest CHECK-gold 검증도 PASS다.

이번15구성은 **HEALTHY_P0 / 오류 삽입0, alarm·CORRECTED·DUE0**이다. P0도 실제 정정이 발생하지 않은 정상 경로이며 작은 CHECK/P0 시간 차이를 정정 효과나 통계적 개선으로 해석하지 않는다. 새 재실행4개나 원래 L12 P0의 중간 stats를 최종 측정값으로 채우지 않았다.

## 읽을 수 있는 결론과 한계

| L | 보호 스케줄 검사 위치 | CHECK−M1 | M1 대비 정상 경로 증분 |
|---|---:|---:|---:|
| 4 | 2,096,128 | 66.478525초 | 10.5935% |
| 8 | 1,047,552 | 34.013322초 | 5.4682% |
| 12 | 699,392 | 23.462539초 | 3.7662% |

M1의 logical 검사 위치 수는 실제 capture가 아니다. M1 capture/PASS는0이고, CHECK/P0에서만 해당 위치가 실제 capture/all-PASS가 된다. L4→L12에서 CHECK_ONLY 시간은6.8547% 줄었다. M0→M1은 이미 약2.41배이고, 해당 단계의 시간 차이가 전체 추가 시간의약85~94%다. DATA/CHECK MAT 분할·넓은 CHECK 산술·비트폭별 순차발행·이동·CPU staging/제출 등을 함께 바꾼 모드 차이이며 독립적인 하드웨어 단계 서비스 시간 분해는 아니다.

이 실행은 healthy latency만 보여준다. 기존 logical MAJ Monte Carlo의 actual OPT 품질과 이 synthetic native F0 timing을 같은 joint 실험처럼 결합하지 않는다. MAT selection은 ideal MODEL, LC/GB는 serial DDR transaction MODEL, capture/check/feedback·500MHz/Q16/whole-wave barrier도 controller MODEL이다. physical BER·LPDDR6/HBM 측정·whole-top RTL·faulted L12 산술 계약과 비용 전이는 별도 OPEN이다.

## 현재 실행과 실패 보존

[LIVE_STATE.json](LIVE_STATE.json)은 관측 시점의 실제 PID/start tick/인자/affinity를 기록한다.

- 기존 L12 P0: 원래 outer controller2636389는 종료됐다. root manifest의 RUNNING을 정상 관리 상태로 취급하지 않고 실제 native child2912054와 driver2639811을 구분한다. 완료11개 결과는 유효하며 나머지 원래 full matrix/추가 대조 전체 완료는 주장하지 않는다.
- L1/2 첫 run: M0/M1네 구성 완료 후2026-11-08 08:20 free-disk20GiB guard로 CHECK/P0네 구성 중단. PARTIAL_OR_FAILED·실패 원인·개별 execution과 source/guest binding을 보존했다. 준비 단계 CLI 수정 후 중단한 더 이른 run도 원본에 보존한다.
- [별도 사용자 승인 재실행](../../2026-11-08_gem5_L1_L2_resume/README.md): 네 CHECK/P0만 새 output에서 처음부터 재실행 중이며 CPU0/1/2/3에 한 process씩 고정했다. 기존 baseline4개는 재사용하고 같은 guest/native ELF·W/x를 유지한다. 새 명령에 HugePage/RowOp debug 옵션은 없다. 완료 후 이전4+새4의 origin별 CSV/요약을 생성한다.

local gem5 continuation의 기존 내부 ID 접두사 `EXP-20261108-02_gem5_L1_L2_manual_continuation`은 원래 기록 그대로 보존한다. 새 GitHub PIM SECDED retry의 canonical `EXP-20261108-02`와 다른 run namespace다. 검색·보고에서는 항상 전체 slug와 source/run 경로를 쓴다.

## 로그 삭제와 역사적 source

[사용자 승인 정리·재검증](../../2026-11-08_gem5_log_cleanup/README.md): 닫힌 상세 로그64개, 약214.45GiB 삭제·보존 결과264SHA 확인. 초기 physical mapping 근거는 compact로 보존했고 새 본 실험은 detailed debug OFF다. 출력·수치 데이터·ELF/build/입력은 보존한다. 현재 실행 중인 원래 L12 P0는 launch 당시 옵션이므로 그 열린 로그는 그대로다.

기존 driver/runner는 로그 정책 때문에 현재 파일과 실행 당시 SHA가 달라졌다. [source_resolutions.json](source_resolutions.json)은 **현재 bytes 일치**와 **변경 전 실제 source 사본 일치**를 구분한다. 정확한 expected SHA만 수용하며 source guard를 완화하지 않는다. 보존된 사본은 `2026-11-08_gem5_log_cleanup/source_before/`와 `logging_policy_transition.json`에 연결된다. 과거 source inventory를 덮어쓰지 않았다.

## 게시 자료와 재검증

[PUBLICATION_VERIFICATION.json](PUBLICATION_VERIFICATION.json): **PASS,207파일/약7.15MiB**, 무손실 원본 복원·source/ELF/fixture/result/stdout/명시적 ROI 결합·15개 DATA output vectors·native 카운터/capture/Q16/final DRAIN 검증. 입력 행렬 곱이나 원시 MC를 다시 실행하지 않았다. 상세 삭제 로그는 복원 가능한 artifact로 포함했다고 주장하지 않는다.

```bash
python3 30_experiments/publication/gem5_results_nov8.py verify \
  30_experiments/publication/2026-11-08_gem5_completed_update
```

`ORIGINAL_COMPLETED/`와 `L1_L2_BASELINES/`는 닫힌 결과, `QUIET_CONTINUATION_LIVE/`는 시작 metadata와 고정 command/config만 담는다. 각 `EXPORT_MANIFEST.json`은 원본 경로·bytes/SHA·압축 복원법을 기록한다. future run을 덮어쓰거나 자동 재시작하지 않는다. 현재 전체 campaign 종료 여부는 서버의 실제 final receipt/프로세스와 이 관측 시점을 구분해서 확인한다.
