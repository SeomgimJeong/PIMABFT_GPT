# EXP-20261109-03 — PuM DEC g=8 실제 OPT 입력 L1·L2·L4

2026-11-10 사용자 push 지시에 따라 [완료60,000회 결과](results/campaign_20261109T224455_496090+0900/report.md)와 [paired g4/g8 비교](results/campaign_20261109T224455_496090+0900/comparison_g4_g8.csv), 완료·검증 receipt를 게시한다. 큰 raw 벡터·per-trial/cache는 서버에 보존한다. 아래 RUNNING은 실행 당시 기록이다.


**DONE — 2026-11-10T12:37:36.661397+09:00**. 본60000회와 최종 보고/독립 비교가 완료됐다. 11월10일 PuM 종료 지시 시 이미 정상 종료된 run이므로 완료 결과를 그대로 보존했다. 아래 RUNNING은 실행 당시 기록이다.


**실행 현황: RUNNING — 2026-11-09 22:46:12 KST 본 60,000회 배정 시작.** 이 서버에서 61 workers, CPU2…62를 사용하고 CPU63과 기존 gem5 CPU0/1을 보존한다. actual benchmark60개·독립 연산/decoder·실제 입력 검증 PASS 후 시작했다. [실행·검증·지표·재현](EXECUTION.md), [시작 증거](execution_artifacts/LAUNCH_VERIFICATION.json). 아래 NOT_STARTED는 원래 인계 당시 기록이다.

2026-11-09 KST · **USER_REQUESTED_VSC_HANDOFF / NOT_STARTED**

기존 PuM DEC g=4 실제 OPT 실험을 같은 입력으로 확장한다. 이번 모집단은 기존에 고정한 실제 OPT 입력 10쌍이다.

## 고정 조건

| 항목 | 설정 |
|---|---|
| Workload | 4,096×4,096 signed INT8 GEMV. 기존 SmoothQuant W8A8 OPT-6.7B decode의 6개 projection에서 고정한 W/x 10쌍을 재사용한다. |
| 코드 | **DEC g=8, t=2, CHECK 4개**. 기존 g8 난수 확인 실험의 `dec_compact_prefix4_v1` 행렬을 고정하고, 새 actual cohort를 생성하지 않는다. |
| 검사 간격 | **L=1,2,4**. 각각 완성곱 1·2·4항 직후 처음 검사하고, 이후 모든 상위 병합과 root도 검사한다. 128항/MAT·256항 타일 및 완성곱·균형 트리·정확 정수 검사의 기존 논리 경로를 유지한다. |
| 오류 모델 | DATA와 CHECK의 논리 MAJ3 결과 비트당 IID flip **p=1.7e−6**. 기존 정상 MOV·입력 저장·호스트 전처리·정정기·feedback 경계를 따른다. |
| 복구 정책 | T=0, 별도 정정기, no retry. 정정 가능한 DATA/CHECK를 원자적으로 반영한 뒤 부모 연산이 소비한다. DUE 또는 범위를 벗어난 수정 후보는 기존과 같이 전체 원래 raw tuple을 유지한다. |
| 배정 | **10쌍 × 3개 L × 2,000회 = 60,000 시행**. M0 DATA-only, M1 같은 보호 연산·정정 비활성, P0 DEC의 paired 출력 180,000개를 저장한다. |

[config.json](config.json)은 10쌍의 ID·source hash, 30조건, DEC 행렬과 seed namespace를 고정한다. 각 조건에서 새로운 W/x를 생성하는 입력 cohort는 없다. 입력이 없거나 hash가 다르면 데이터 복구 전까지 실행을 보류한다.

## 실행기에 연결할 때 지켜야 할 조건

1. **실제 입력과 g8 경로를 결합한다.** [최신 실제 g4 L1/2 실행기](../2026-11-05_dec_g4_L1_L2_random_real/README.md)의 fixed-fixture 입출력·검증·보고를 재사용하고, [실제 g4 L4 실행기](../2026-11-05_real_decode_dec_g4_mc/README.md)의 L4 논리 그래프를 대조한다. 실제 입력 코드와 독립 검증기의 g4 고정 부분을 함께 일반화한다. [기존 g8 DEC 엔진·행렬](../2026-11-02_dec_small_group_confirmation/README.md)의 산술과 decoder를 대조한다. 과거 run/source를 덮어쓰지 않는 별도 실험 경로를 쓴다.
2. **입력·폭·체크포인트를 먼저 검증한다.** 원본 manifest와 W/x/gold hash, 고정 fixture ID, clean INT64 `W @ x`의 전체 출력 일치를 확인한다. 정상 호스트 `R = KW`를 g8 행렬로 재생성하고 INT8로 clipping하지 않는다. 고정 계수의 full-range CHECK source는 4행 모두 signed 13비트다. 이는 CHECK 곱·부분합·신드롬 폭이 아니므로 해당 폭은 별도로 계산하고 finite-word wrap과 fit guard를 검증한다. 요청을 작성할 때 H=[K|−I₄]의 4열 minor 495개를 모두 확인했다. 그룹 512개의 논리 검사 총수는 L1/L2/L4에서 각각 4,193,792 / 2,096,640 / 1,048,064다. 실행 경로의 실제 카운터와 대조한다.
3. **비교 가능한 오류 표본을 연결한다.** DATA seed는 기존 실제 g4의 fixture key·rep ID·namespace를 재사용한다. CHECK는 g8 전용 namespace로 생성하고 세 L에 동일한 draw ID를 사용한다. 기존 SHA256 seed recipe를 따른다. 동일 DATA seed는 pairing의 필요조건이다. g/L 간 DATA의 논리 오류 site 매핑과 같은 ID의 M0 출력 parity를 먼저 검증하고, 그 검증 범위에서만 paired 차이를 보고한다. CHECK는 폭·개수·매핑이 달라 g4와 같은 site로 취급하지 않는다.
4. **본 표본 이전에 gate를 통과한다.** actual fixture p=0의 L1/2/4에서 gold와 M0/M1/P0가 일치하고, g8의 DATA/CHECK 1·2심볼 오류 정정, fit/DUE/raw 경로 및 완전한 feedback 순서를 검증한다. g4 기존 경로와 기존 난수 g8의 검증 자료를 회귀 기준으로 읽되 난수 W/x 캠페인을 추가하지 않는다. 각 gate 및 benchmark를 본 60,000회와 분리한다.

## 보고 및 비교

- 각 fixture·L·정책의 평균 상대 L2, 평균 NMSE, 상대 L2 1/2/3% 이내 빈도, exact·DUE·오정정과 고정 입력별 신뢰구간을 저장한다. 실제 10쌍 혼합치는 기술 통계로 명시한다.
- 기존 g4의 같은 L과 비교할 수 있도록 fixture/rep·seed·코드/폭 hash와 검사·MAJ·실제 정정·feedback 카운터를 저장한다. 원본 결과와 동결 소스는 보존한다. 실행 후 실제 완료 시행 수와 정책별 출력 수를 별도 기록한다.
- 이 요청은 **논리 오류 Monte Carlo**를 조직한 인계다. 실행기는 아직 통합 전이며 서버 실행 및 gem5 성능 측정 상태는 NOT_STARTED다.

[실제 g4 L1/2 완료 결과](../publication/2026-11-06_local_L1_L2_and_gem5/README.md) · [실제 g4 L4 및 난수 g8의 완료 기록](../publication/2026-11-05_execution_update/README.md) · [원래 실제 입력 manifest](../2026-11-05_real_decode_dec_g4_mc/planning/input_manifest.json)
