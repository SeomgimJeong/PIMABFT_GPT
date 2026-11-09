# PIM 오류 확률·L2 오차·비용 전체 결과

**이 폴더는 11월8일 캠페인의 과거 분석이다.** 아래의 재시도 평균 L2 `NOT_RECORDED`는 그 원래 결과의 기록 상태를 뜻한다. 이후 동일 동결 표본을 최대1회·2회 재시도로 재생해 연속 SSE/L2/NMSE를 저장·검증했다. **최신 평균 L2와 정책 비교는 [새 완료 결과](../2026-11-09_pim_retry_l2_mc/RESULTS_KO.md)를 사용한다.** 과거 source·Excel·검증 receipt는 변경하지 않고 보존한다.

원래 완료 결과를 읽어 metric과 분모를 분리한 분석이다. 원래 실험 source/config/결과와 실행 중인 gem5는 변경하지 않았다. 새 simulation과 오류 표본은 0개다.

## 전체 파일

- [전체 Excel](output/spreadsheet/PIM_all_results.xlsx): ErrorRates/L2Quality/RetryCosts 각1,008행, PriorMeans1,728행, 원본 RetryRaw와 정의·출처 포함. 각 sheet에서 g/L/고장/정책/p_eff를 필터링한다. 확률·비용의 `_pct` 열은 0~100 수치이고 작은 값도 과학 표기로 표시한다.
- [오류 확률 전체 표](output/spreadsheet/ALL_ERROR_RATES.md), [CSV](output/spreadsheet/retry_error_rates.csv): 3g×7L×6고장×2정책×4p=1,008행을 504개 정책 쌍으로 비교한다.
- [L2 품질 기준 전체 표](output/spreadsheet/ALL_L2_QUALITY.md), [CSV](output/spreadsheet/retry_l2_quality.csv): 반환과 relative L2≤1/2/3%의 결합 확률 및 반환 조건부 확률. 현재 재시도의 평균 L2/NMSE는 미기록이다.
- [이전 실험 평균 absolute/relative L2·NMSE 전체 표](output/spreadsheet/ALL_PRIOR_MEAN_L2.md), [CSV](output/spreadsheet/prior_mean_l2.csv): discovery1,512행과 confirmation216행. 표본 수·정책·cohort를 구분한다.
- [재시도 비용 CSV](output/spreadsheet/retry_costs.csv): 원래 DATA+CHECK 보호 MAC 작업량 대비 추가 MAC 비율. 오류 확률·L2와 별도다.

## %의 의미

`p_eff`는 활성 ACC32 bit/update당 일시 오류 확률이다. 이에 비해 DUE와 SDC는 **GEMV 전체의 결과**에 대한 확률이다. 실제 물리 BER을 측정한 값은 아니다.

- DUE% = 100×Pr(검출했지만 복구하지 못해 결과를 거부).
- SDC% = 100×Pr(잘못된 결과를 반환). DUE와 서로 배타적이다.
- 정확 반환% = 100×Pr(반환하고 모든 DATA 값이 gold와 정확히 일치).
- `rejected_or_wrong_pct` = DUE%+SDC%. 정확한 결과를 반환하지 못한 확률이다.
- 위 세 사건은 계산한 covered probability mass를 분할한다. 원래 이항 tail이 생략돼 합이 정확히100%가 아닐 수 있다. tail-only upper는 sampling 신뢰구간이 아니다.
- group/wave MAC% = 100×E[재시도 추가 MAC]/원래 protected GEMV MAC. 전체 실행 시간 증가율과 구분한다.

예를 들어 g61/L4096/product_zero/p_eff=1e-9에서 재시도 전 DUE7.17098%는 GEMV의 약7.17%가 거부된다는 뜻이다. 재시도 후 DUE0.0082741%는 약0.00827%가 여전히 거부된다는 뜻이다. 추가 MAC0.109427%는 원래 보호 연산 대비 재시도 작업량이다. 이 숫자들은 L2 오차 크기를 나타내지 않는다.

## L2 정의와 현재 기록의 범위

각 시행의 gold를 y, 비교할 결과를 y_hat이라 하면:

```text
absolute L2 = sqrt(sum_i (y_hat[i]-y[i])^2)
relative L2 = absolute L2 / sqrt(sum_i y[i]^2)
relative L2 (%) = 100 * relative L2
NMSE = relative L2^2
```

여러 시행의 평균은 각 시행의 값을 먼저 구한 뒤 이항 F 가중치를 적용한 arithmetic mean이다. **E[NMSE]는 E[relative L2]^2와 다르다.** 모든 값을 상대 L21% 이하로 볼 확률과 평균 L2도 다른 metric이다. 드문 큰 ACC 비트 오류는 평균에 크게 영향을 준다.

현재 재시도 실행의 `classify()`는 SSE를 내부에서 계산했으나, 저장한 것은 exact/SDC 여부와 L2≤1/2/3%의 boolean 및 집계값뿐이다. retry raw chunk에도 연속 SSE, 최종 delta, L2 합계가 저장되지 않았다. 따라서 **재시도 후 평균 absolute/relative L2·NMSE는 기존 파일에서 복원할 수 없다.** 이를0으로 채우지 않고 `NOT_RECORDED`로 표시했다. 연속 오차를 추가 저장하며 동일한 동결 draw와 seed를 재생해야 이 평균을 얻을 수 있다.

L2Quality의 `returned_AND_relative_L2_le_*pct_pct`는 전체 GEMV를 분모로 하는 결합 확률이다. DUE는 결과 반환에 실패하므로 이 metric의 성공으로 세지 않는다. `*_GIVEN_returned_pct`는 exact_accepted+wrong_accepted의 covered mass를 분모로 하는 조건부 확률이다. 후자가100%에 가까워도 DUE 확률이 낮다는 뜻은 아니다. 부동소수점 합산에서 극소 SDC가 near-one 품질 확률의 마지막 자릿수보다 작을 수 있으므로 SDC 열의 직접 추정치를 따로 읽는다.

## 이전 평균 L2의 분모

PriorMeans는 이전 EXP-20261105-02의 저장된 F별 합계와 이항 가중치에서 평균 absolute L2를 복원하고, relative L2와 NMSE는 기존 게시 평균과 재대조한 결과다. 원시 MC를 다시 실행하지 않았다.

- discovery: 8개 prompt의 F별128회, 3g×7L×6고장×3정책×4p=1,512행.
- confirmation: 24개 prompt의 F별2,000회, g13/L512·g29/L512·g61/L4096×6고장×3정책×4p=216행.
- M0: DATA-only 기준. M1: 보호 배치의 정정 전 DATA. M2: SECDED 무재시도 결과.
- 기존 M2 평균은 **DUE에서 내부적으로 보존된 raw 결과 벡터까지 포함**한다. 이 결과가 실제로 반환/수락됐다는 뜻이 아니다. returned-only 평균 또는 현재 retry 평균과 섞지 않는다.
- discovery와 confirmation은 표본과 prompt cohort가 다르다. 현재 retry 실험과 같은 draw의 확인 parity는 기존 세 finalist 설정의72셀에서만 검증돼 있다. 다른 L의 discovery 평균을 최신2,000회 확인 평균으로 옮겨 쓰지 않는다.

예를 들어 confirmation의 g61/L4096/product_zero/p_eff=1e-9에서 기존 M2의 평균 relative L2는42.3864(=4238.64%), 평균 NMSE는432707이다. 동시에 SDC point estimate는0이고 DUE는7.17098%다. 이는 DUE로 거부한 내부 결과에 큰 오차가 있었음을 포함한 평균이며, 반환된 모든 결과의 평균 오차가4238.64%라는 뜻이 아니다.

## 재현과 검증

```bash
cd 30_experiments/2026-11-09_pim_results_analysis
./run.sh
```

Python3, pandas, openpyxl, LibreOffice가 필요하다. 생성된 산출물만 이 분석 폴더에서 갱신한다. 기존 원격 mount·모델·kernel·simulation은 사용하지 않는다. CPU를 고정하려면 `taskset -c CPU_ID ./run.sh`로 실행한다.

[분석 검증](output/spreadsheet/ANALYSIS_VERIFICATION.json)은 입력 SHA와 coverage, 기존 평균 복원 일치를 기록한다. [엑셀 검증](output/spreadsheet/WORKBOOK_VERIFICATION.json)은 LibreOffice 재계산 후 전체 파생 표의74,880개 값과18,144개 cached formula를 CSV와 대조한 PASS다. 원본 결과의 감사는 [11월9일 완료 게시](../publication/2026-11-09_completed_results/README.md)를 따른다. 새 derived 표는 Monte Carlo sampling CI를 추가로 만들지 않는다.
