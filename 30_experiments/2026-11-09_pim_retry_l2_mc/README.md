# EXP-20261109-01 — PIM 최대 1회·2회 재시도와 연속 L2 측정

[최종 한국어 분석·DUE/L2/비용 비교·Excel](RESULTS_KO.md). 사용자2026-11-09명시적요청으로관련실행코드·결과·검증을정리해GitHub에게시한다. 대형raw는원격에보존하며게시대상은소형표·그림·재현코드·원본hash목록이다.

**DONE / 2026-11-09 14:57:52 KST / 결과 검증 PASS.** 전체39분52초,6,000/6,000chunk와1,512행을완료했다. 동일표본의무재시도·1회·2회결과와연속L2/오류확률/비용을저장했고,모든raw delta·SSE·Q·단계별Decimal가중및기존1,008셀parity검증PASS다. [전체결과](results/campaign_20261109T141800_607816+0900/RESULTS.md), [전체CSV](results/campaign_20261109T141800_607816+0900/summary.csv), [결과검증](results/campaign_20261109T141800_607816+0900/independent_audit.json). 최종보고서SHA를확인해소형결과를로컬에보존했으며대형raw는원격에유지한다. 아래RUNNING은시작시점기록이다.

사용자가 두 정책의 실제 실험과 L2·DUE 등 전체 지표를 요청했다. 기존 산술·정정기·입력·최초 오류 및 1차 재시도 seed를 보존하고 새 측정 코드를 별도 폴더에 구성했다. 같은 최초 시도와 1차 재시도를 공유하며 2회 정책만 남은 DUE 구간을 다시 계산한다. 정책별 결과는 분리하고 독립 표본 수로 더하지 않는다.

## 실행

2026-11-09 14:18:00 KST, **tera:8002의 39 workers에서 전체 실행을 시작했다.** 서버는 20 physical cores/40 logical CPUs이며 CPU0..38을 사용하고 logical CPU39를 예약한다. BLAS/OMP1, RAM/AS 및 wall-time 상한 없음, free disk20GiB guard다. 실행 controller PID3324/start4621873902이며 detached 프로세스다. 완료된 이전 run과 실행 중인 로컬 gem5는 변경하지 않았다.

연결·상태 폴더:

```text
/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_retry_l2_tera8002/
  status.sh
  connection.json
  FULL_LAUNCH.json
  server/                 # SSHFS로 연결한 이번 전용 원격 루트
    latest_run/           # 상대 symlink, 이번 run
    actual_gate/
    full.log
    checkout/             # 이번 배포 source, 이후 run에서도 재사용
```

원격 output은 `checkout/30_experiments/runs/EXP-20261109-01_pim_retry_l2_mc/campaign_20261109T141800_607816+0900/`이다. `status.sh`는 현재 snapshot만 읽고 반복 조회·재시작을 하지 않는다. 실제 실행/완료 여부는 `run_receipt.json`의 RUNNING/AUDITING/DONE/FAILED로 구분한다.

## 고정 조건과 표본

- 실제 OPT-6.7B decode INT8 W[4096,4096]/x[4096], 기존24prompt 확인 cohort.
- SECDED DATA g + CHECK3, g13/29/61, L64/128/256/512/1024/2048/4096.
- B8/ACC32, H0와 고정 lane 영구 고장5종, active ACC bit/update당 p_eff1e-12/1e-11/1e-10/1e-9.
- 최초 draw48,000개(각g/F별2,000, F0..7)를 이전 SHA 그대로 재사용한다. 각 draw의7L×6mode=2,016,000 paired first outcome이며 세 정책의1,512 summary행을 만든다.
- 무재시도 기준을 추가 난수 없이 함께 기록한다. 1회 정책은 기존 완료1,008행과 binary metric parity를 확인한다. 2차 재시도 진입 확률은 1회 정책의 최종 DUE와 같아야 한다.
- 영구 고장과 lane은 두 재시도에서 유지한다. 최초 시도·1차 seed는 이전 것 그대로, 2차 seed는 GitHub 요청의 `pim_secded_retry_20261109_attempt2_v1`이다. 각 재시도의 F=0은1회, 양수 F stratum은4회 위치 표본을 사용하고 조건부 이항 가중치를 적용한다. 내부 표본은 독립 GEMV로 더하지 않는다.

## 연속 오차 저장과 분모

각 raw leaf에 **정확 정수 SSE, 정답 제곱 norm Q, sparse 최종 DATA delta, absolute L2, relative L2, NMSE, Linf**를 저장한다. Q와 sparse delta에서 모든 수치 오차를 다시 계산할 수 있다.

```text
absolute L2 = sqrt(SSE)
relative L2 = sqrt(SSE/Q)
NMSE = SSE/Q
```

평균은 각 표본의 오차를 먼저 구한 뒤 단계별 이항 가중치를 적용한다. 평균 NMSE와 평균 relative L2의 제곱은 다르다.

`mean_*_covered`는 생략 tail을 제외한 전체 완료 벡터의 가중 moment다. **최종 DUE로 거부된 진단용 raw 벡터도 포함한다.** 실패한 재시도의 raw를 임의로 commit하지 않고 원래 실패 구간의 raw를 유지하며, 앞서 성공한 구간은 보존한다. `accepted_mean_*`는 반환된 결과만을 분모로, `DUE_raw_mean_*`는 거부된 결과만을 분모로 계산한다. DUE를 오차0으로 처리하지 않는다. 조건부 분모가0이면 빈 값이다. `max_observed_*`는 모든 표본 stratum의 관측 최대이며 확률적 상한은 아니다.

추가 재시도 비용은 실패 그룹과 전체 wave 재발행을 따로 계산하고, 1·2차 작업량·reset·재검사·capture bits 및 작업량 2차 moment를 저장한다. 이미 성공한 같은 wave의 결과는 보존하고 재실행 결과를 폐기하는 기능 가정이다. 발행 작업은 이후 stratum에서 tail을 생략해도 이미 발생한 비용으로 계산한다.

## 검증

- 로컬·원격 synthetic: **104,164개 수치 leaf, 1,512 summary행 PASS**. 큰 정수 SSE, Q0 거부, 강제 두 단계 DUE/복구·부분 보존, 기존1차 seed와 binary parity, 2차 upstream parity, 독립 Decimal 가중 및 누적 작업량 2차 moment를 확인했다.
- 실제 OPT gate: g별 동결 F2 draw1개, L64/512/4096×H0/product_zero/ACC_sign_stuck1의 **27셀·1,232개 수치 leaf PASS**. 실제 fixture/gold norm 및 기존1회·요청된2회 binary 결과와 독립 수치 재구성을 대조했다. 이 gate를 새 통계 표본으로 더하지 않는다.
- 원래 검증된 C++ kernel을 그대로 재사용한다. SHA256 `7c438b4819ce0da1346a472b98237005550af84c8ef2bb4c4ad574ac57bbfca7`이다. 실행 전후에 기존 source7개·신규 source·입력46파일·draw와 binary SHA를 검사한다. 이전 literal 산술/decoder gate는 원래 완료 감사에 보존돼 있다.
- 전체 실행 후 자동 독립 audit는 모든 chunk SHA/coverage, exact delta→SSE/Q, 수치·품질 flag, 단계별 Decimal 이항 가중과 요약값, 기존1,008셀 parity, 2차 진입과 DUE 감소를 확인한다. 이 audit는 decoder를 다시 실행하는 검증과 구분한다.

## 재현 명령

기존과 같은 Python3.7+/NumPy 환경에서:

```bash
cd 30_experiments/2026-11-09_pim_retry_l2_mc
./run.sh validate
./run.sh gate --one-retry-run "$ONE_RETRY_RUN" --draws "$DRAWS" --data "$DATA" --output "$NEW_GATE"
./run.sh full --one-retry-run "$ONE_RETRY_RUN" --draws "$DRAWS" --data "$DATA" --output "$NEW_RUN" --workers 39
```

`ONE_RETRY_RUN`은 이전 `2026-11-08_pim_secded_retry_tera8002/checkout/30_experiments/runs/EXP-20261108-02_pim_secded_retry/campaign_20261108T174657_288455+0900`이다. `DRAWS`와 `DATA`는 [이전 실행 안내](../2026-11-08_pim_secded_retry/EXECUTION.md)의 동일 경로다. `--workers`는 기본63이며 실제 사용은 `min(요청,63,가용logicalCPU-1)`이다. 기존 output을 받지 않으며 자동 재시작·재개가 없다. source/build/모델을 run마다 복제하지 않고 output만 새로 만든다. 각 run의 R_cache는 건강한 W 유래 전처리 캐시다.

## 자동 결과 파일

- `summary.csv`: 모든 지표와 분모, 1,512행.
- `error_rates.csv`: 최초/최종 DUE, SDC, exact/yield와 tail-only upper.
- `l2_errors.csv`: SSE·absolute/relative L2·NMSE·Linf의 전체/반환/거부 평균과 관측 최대, 임계값 품질.
- `retry_costs.csv`: 라운드별·합계 재발행 비용과 작업량 표준편차.
- `RESULTS.md`, `REPORT_HASHES.json`: 전체 표와 파생 파일 SHA.
- `chunks/*.jsonl.gz`: 연속 수치·분기 seed index·가중치 재구성 정보, sparse delta와 Q.
- `independent_audit.json`, `COMPLETED.json`, `run_receipt.json`: 사후 감사와 완료 신호. 감사 통과 뒤 DONE이다.

이항 tail-only upper는 sampling confidence interval이 아니다. 평균과 확률의 표본오차는 남고 sampling CI는 이번 코드에서 주장하지 않는다. 기능적 B8/ACC32 모델의 결과이며 native PIM latency·물리 BER·silicon correctness·모델 PPL 결과와 구분한다. 현재 요청은 실행과 결과 보존이며 GitHub 게시 여부는 별도 승인 정책을 따른다.

## 게시 자료 재검증

사용자의 후속 게시 승인에 따라 한국어 분석, 전체 Excel, 정책 비교 CSV와 그림을 추가했다. 저장소 루트에서 다음 명령은 게시한 원본 보고서 SHA, 실행 source15개, 전체1,512셀 coverage, 분모별 L2 moment와 Excel 계산값을 검증한다. 원격 모델·raw mount 없이 실행할 수 있으며 새 실험을 시작하지 않는다.

```bash
python3 30_experiments/publication/pim_retry_l2_results.py verify
```

[게시 검증 기록](analysis/PUBLICATION_VERIFICATION.json)에 포함된 파일 SHA와 원래 전체 raw 결과 검증을 구분한다. 대형 raw를 이번 게시에서 다시 전수 읽었다고 주장하지 않는다.
