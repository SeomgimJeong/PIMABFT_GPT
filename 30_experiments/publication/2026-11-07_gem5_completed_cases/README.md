# gem5-CIMD MAT16 완료 구성 중간 게시 — 2026-11-07

사용자의 “실험 끝난거 있으면 정리하고 push” 요청에 따른 완료분 게시다. 원격 main의 야간 연구4커밋을 먼저 fast-forward pull했다. 관측 시각은 **2026-11-07 17:58 KST**, 원래 campaign은 **RUNNING**이다. 전체4096²12구성 중7구성이 완료됐고 **L8 P0_FULL이 실행 중**이다. 뒤이어 L12 네 구성과 cancellation/tail 대조6구성이 예정돼 있다. 진행 중 프로세스·실험 소스·표본·자원·scheduler를 변경하지 않았다.

지난 [11월6일 게시](../2026-11-06_local_L1_L2_and_gem5/README.md) 이후 새 완료분은 **L4 P0_FULL, L8 M0/M1/CHECK_ONLY_HEALTHY** 네 구성이다. 이전에 완료·게시한 실제/난수 DEC·SEC Monte Carlo와 PIM H0/H1을 재실행하거나 중복 집계하지 않았다. 새 야간 PROPOSED 감사는 실행하지 않았다.

## 완료 결과

아래 값은 명시적 ROI의 `simTicks / 10^12`로 계산한 **시뮬레이션 시간**이다. 서버에서 기다린 wall time이 아니다. 실제 tick·guest 시간·명령 수·검사 수와 결과 SHA는 [completed_cases.csv](completed_cases.csv), 비교 계산은 [comparisons.csv](comparisons.csv)에 있다. 진행 중 구성의 임시 stats는 최종 결과에 포함하지 않았다.

| L | M0 DATA only | M1 DATA+CHECK, 검사 우회 | CHECK_ONLY 정상 검사 | P0_FULL | CHECK_ONLY/M0 |
|---|---:|---:|---:|---:|---:|
| 4 | 260.218706472초 | 627.538151793초 | 694.016676526초 | 692.752501776초 | 2.667051배 |
| 8 | 258.300042731초 | 622.020583774초 | 656.033905760초 | **실행 중** | 2.539813배 |
| 12 | 미완료 | 미완료 | 미완료 | 미완료 | 미측정 |

CSV의 M1 `checkpoints`는 보호 스케줄의 논리적 검사 위치 수다. M1은 검사 경로를 우회하므로 실제 capture·PASS 수는0이다. CHECK_ONLY/P0의 검사 수와 혼동하지 않는다.

7구성 모두 실제 gem5 명령 exit0, AP/AAP 경로 실행, DATA4096개 전부 독립 gold 일치다. CHECK를 계산하는 구성은 guest의 전체 CHECK gold 검증도 통과했다. 이번 본 실험은 전부 **HEALTHY_P0 / 오류 삽입 없음**이다. L4 P0의2,096,128개 검사와 L8 CHECK_ONLY의1,047,552개 검사는 전부 PASS이며 alarm·CORRECTED·DUE·unmaterializable·feedback burst는0이다. 따라서 정정 성공률·BER/오류 시 지연을 측정한 결과로 쓰지 않는다. 작은 smoke의 synthetic single-symbol 제어는 별도 기능 검증이다.

## 현재 해석

1. **L4→L8에서 정상 검사 부담이 줄었다.** 검사 횟수는2,096,128→1,047,552회다. 동일 L의 M1과 CHECK_ONLY 차이는66.478525→34.013322초로48.836% 줄었다. M1 대비 정상 경로 증분은10.594%→5.468%다. 전체 CHECK_ONLY 시간은5.473% 줄었다. 이는 해당 저장 실행의 비교이며 신뢰도·품질까지 L8이 우수하다는 결론은 아니다.
2. **남은 주요 차이는 보호 배치·CHECK 연산·이동 등을 포함한 단계에 있다.** L8에서 M0→M1은363.720541초, M1→CHECK_ONLY는34.013322초다. 전자가 전체 증분의91.448%다. M0는16MAT 모두 DATA에 써서32출력/배치이고, 보호 모드는 DATA8MAT+CHECK8MAT으로16DATA+16CHECK/배치다. 보호 모드의8/10/11비트 명령은 순차 발행하고 합산은4열 단위로 수행하므로 자원 분할만으로 모든 차이를 설명할 수 없다. 이 분해는 matched 모드의 시간 차이며 개별 하드웨어 요소의 독립 서비스 시간 측정은 아니다.
3. **L4 P0와 CHECK_ONLY의 작은 차이에 정정 효과를 부여하지 않는다.** P0는 CHECK_ONLY보다1.264175초(0.182%) 짧지만 양쪽 모두 오류가 없고 정정0회다. 모드별 한 번의 실행이며 차이의 상세 원인은 이 게시에서 분해하지 않았다. 정정기가 성능을 개선한다거나 반복 실행의 분산을 측정했다는 의미가 아니다.
4. **이 게시 시점의 건전한 정상 경로에서는 Q16이 가득 차지 않았다.** L4 P0와 L8 CHECK_ONLY의 실제 max ring은2, ring-full/HOL 대기0, alarm 작업0이다. 큰 요청 수를16개 검사 엔진 또는 실제 버퍼 포화의 증거로 해석하지 않는다. 게스트의 whole-wave 완료 대기는 별도로 존재한다.

## 입력·배치·모델 범위

- **이번 native gem5 입력은 실제 OPT가 아닌 synthetic signed INT8 W[4096,4096], x[4096]**다. fullrange seed20261103, `splitmix64-counter-v1`이며 모든 모드/L이 같은 fixture를 쓴다. [fixture manifest](EVIDENCE/fixtures/fullrange/fixture_manifest.json)에 RNG 도메인·배열 SHA·K·부호폭을 저장했다. 실제 OPT W/x10쌍을 사용한 기존 품질 MC와 합치지 않는다.
- DEC t2/r4/g4, T0. K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], matrix SHA `72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083`. R=KW 생성은 측정 밖이다.
- active chip0·한 subarray·16MAT, 각1024행×512열. L4/8은128항/MAT·256항/내적타일·16타일, M0출력배치32/보호배치16이다. DATA8비트/CHECK10,11,11,11비트와 완성곱·증가하는 부분합 폭을 유지한다.
- ROI는 backing→working staging/bit packing, PuD 곱·합산, LC/GB, 검사·대기, 최종 읽기와 DRAM drain을 포함한다. 순수 array arithmetic 시간만의 측정이 아니다.
- 원형은 `tud-ccc/gem5-CIMD@f430790813eaefdd092335f1a03c632cb6c53a85`이며 원래 event/lifecycle 수정 버전을 그대로 사용한다. MAT 선택은 ideal MODEL, LC/GB는 직렬 DDR transaction MODEL,500MHz capture/corrector 및 whole-wave barrier는 controller MODEL이다. `fully_native_capture=false`, `whole_top_rtl_equivalent=false`, silicon calibration=false를 유지한다. LPDDR6/HBM 실측 성능·RTL 구현 전체·모델 PPL·실제 오류 확률의 증거가 아니다.

## 검증과 보존

[PUBLICATION_VERIFICATION.json](PUBLICATION_VERIFICATION.json): **PASS**. 본 실험7+smoke15의28,912개 최종 DATA 출력, case index/result/stdout/입력 gold, actual command exit0, 첫 explicit ROI와 raw stats, guest/native 명령·capture 카운터, Q≤16, 마지막 DRAIN의 대기·ledger0을 대조했다. build/validate/smoke 완료 receipt도 확인했다.

[INPUT_AND_SOURCE_AUDIT.json](INPUT_AND_SOURCE_AUDIT.json): 동결 source50개·guest/native ELF SHA와 네 fixture의 W/x/R/gold 전체 bytes/SHA를 다시 확인했다. 독립 NumPy INT64로 W@x **4,133개 DATA 내적** 및 K@W **16,879,608개 CHECK 가중치 값**을 재계산해 전부 일치했다. K의 절댓값과 항 수에 따른 INT64 안전 범위를 검사했다. 기존 full-vector MC를 새로 읽거나 새 fault 표본을 생성한 검증이 아니다.

게시하는 원본 증거298파일은 무손실 압축 후 약8.06MiB다. [EXPORT_MANIFEST](EVIDENCE/EXPORT_MANIFEST.json)에 각 원본·게시 bytes/SHA, 원본 경로와 압축법을 기록했다. 대형 ELF/build/cache/원시 W/x/R/gold/debug는 서버에 보존한다. 진행 중 구성에서는 고정 command/config만 수집했다. 원래 run의 manifest나 결과를 덮어쓰지 않았다.

원본 run:

```text
30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/
```

## 다시 확인하거나 재현하기

저장된 게시 bytes와 결과 관계를 검증한다. simulator나 원시 모델 배열이 없는 checkout에서도 가능하다.

```bash
python3 30_experiments/publication/gem5_result_evidence.py verify \
  30_experiments/publication/2026-11-07_gem5_completed_cases
```

같은 서버에서 동결 source·guest/native ELF SHA도 다시 대조하려면 `--check-local`을 추가한다. NumPy를 쓰는 독립 W@x/K@W 검증은 `export` 시 수행하며 그 결과와 원본 배열 SHA는 위 audit에 남긴다.

향후 완료분을 새 폴더에 수집하려면 다음과 같이 실행한다. 기존 폴더를 덮어쓰지 않으며 새 simulation은 수행하지 않는다.

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
python3 30_experiments/publication/gem5_result_evidence.py export \
  30_experiments/publication/NEW_GEM5_RESULT_DIRECTORY
```

실제 실험 재실행은 [실험 README](../../2026-11-03_gem5_cimd_mat16_gemv/README.md)의 `./run.sh full`을 사용한다. 별도 실행은 새로운 output을 만들고 source/build cache는 재사용한다. 현재 돌아가는 run에는 추가 실행을 걸지 않았다.

위험·미완료: L8 P0, L12와 cancellation/tail은 이 관측에서 미완료다. 새 fault injection·graph 호환성 감사·physical timing·RTL whole-top·새 품질 실험은 수행하지 않았다. 전체 campaign 완료 상태는 [LIVE_STATE.json](LIVE_STATE.json)의 관측과 원본의 최종 receipt를 구분해서 확인한다.
