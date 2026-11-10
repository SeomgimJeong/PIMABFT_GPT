# EXP-20261110-02 — PIM 60+2 SEC의 저장·곱셈·누산 덧셈·출력 혼합 오류

**DONE / 독립 감사 PASS — 2026-11-10 16:22KST.** 사용자 지시로 전체 sweep을 수행했다. 2000개 독립 root cluster, 160000조건부 node, 3360000수치 leaf, 1008조건/3024행이다. 63개 실제 worker, CPU63 예약, 무시간/RAM 상한으로 실행했고 완료 후 모든 저장 수치·가중치·분모·해시 감사를 통과했다. [완료 결과](results/campaign_20261110T162126_577856+0900/RESULTS.md) · [전체 CSV](results/campaign_20261110T162126_577856+0900/summary.csv) · [재현/추정량/출력 포맷](EXECUTION.md). 원격 입력 read EPERM으로 중단한 초기 run/940완료root와 수정 검증은 보존하고 새 통계에 합치지 않았다. 공용 로컬 cache는 원본47파일의 SHA를 확인해 한 번 생성한다. 아래 NOT_STARTED는 원래 GitHub 명세의 상태다.


2026-11-10 KST · **USER_REQUESTED_VSC_HANDOFF / NOT_STARTED**

기존 [62+2 SEC C++ 실험](../2026-11-09_pim_sec_62plus2_storage_compute_sweep/EXECUTION.md)의 실제 OPT 데이터·실행 흐름·독립 감사를 기반으로, **60 DATA + 논리 CHECK 2개의 SEC**에서 네 오류원을 동시에 평가한다. 기존 C++ 커널과 [캠페인 실행기](../2026-11-09_pim_sec_62plus2_storage_compute_sweep/campaign.py)를 출발점으로 새 실험 경로를 구성한다.

**체크섬 산술 설계 근거:** [모듈러 없이 작은 정수 계수로 논리 CHECK당 기존 INT8 MAC 2개를 사용하는 60 DATA + 4 물리 CHECK 구상](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md). 정수 rank·signed8 2-limb 폭은 정적 검토했으며, 실제 LPDDR6-PIM 동시 실행 및 PPA는 미검증이다. 이 링크는 현 실험 명세의 상태(NOT_STARTED)·오류 확률·코드를 변경하지 않는다.

## 본 실험 설정

| 항목 | 고정 설정 |
|---|---|
| 입력 | 기존 OPT-6.7B 실제 decode INT8 W/x, 6개 projection과 24-prompt held-out split, clean INT64 GEMV gold 재사용 |
| 물리 매핑 | 16 banks × 4 lanes = 64. DATA 60 + CHECK0 limb 2 + CHECK1 limb 2. 논리 CHECK마다 물리 lane 두 개를 전용으로 배치한다. |
| L | 64, 128, 256, 512, 1024, 2048, 4096. 각 L항 구간은 독립 ACC reset, 검사 후 trusted exact merge. |
| Storage p_W | **1e−11, 1e−10, 1e−9**. 시행 시작에 W의 실제 저장 비트당 한 번 XOR하고 해당 GEMV 동안 유지. 공유 x와 clean W로 사전 생성한 CHECK R은 정상. |
| 곱셈 p_mul | **1e−12, 1e−11, 1e−10, 1e−9**. signed INT8×INT8 곱의 16비트 결과 비트당, B8 합산 전에 XOR. |
| 누산 덧셈 p_add | **1e−12, 1e−11, 1e−10, 1e−9**. B8 ACC32 업데이트 직후 결과 비트당 XOR. 이전 실험의 ACC32 주입점과 같다. B8 내부 7개 tree-adder 중간값은 별도 주입 지점이다. |
| 출력 p_out | **1e−12, 1e−11, 1e−10**. checkpoint마다 출력 레지스터와 Bank I/O를 거친 32비트 물리 출력에 비트당 한 번 XOR. 외부 검사기 입력 직전에 두 경로를 합친 유효 확률. |
| 고장과 비교 정책 | **H0**, 영구 고장 없음. **M0 DATA-only / RAW 60+2 보호 배치 정정 OFF / SEC 60+2 정정 ON**, 무재시도. |

네 확률 축을 **독립적으로 교차**한다. 3 × 4 × 4 × 3 = **144개 확률 조합**, L 7개를 포함해 **1,008개 실험 조건**, M0/RAW/SEC를 펼치면 **3,024개 본 집계 행**이다. 이는 통계 표본 수가 아니다. 무오류·오류원 단독 검증은 본 sweep과 별개다. [고정 설정과 K](config.json)

## 수치 계약과 오류 전파

- 4,096개 DATA 출력은 69개 그룹에 배치한다. 마지막 그룹은 실제 DATA 16개와 활성 zero-padding 44개다. padding의 연산·출력 오류는 syndrome에 반영하고 실제 출력 BER/L2의 분모에서는 제외한다.
- CHECK 행렬 K는 각 DATA 열의 두 계수가 0이 아니고 기울기가 서로 다른 compact integer 행렬이다. H=[K|−I₂]의 임의 두 열이 독립이므로, 정확한 산술·입력과 정상 검사/merge 경계에서 한 논리 심볼 오류를 정정할 수 있다. 두 CHECK의 clean R은 각각 [−26624,26416], [−27285,27285]이고, signed radix-256 INT8 limb 2개씩에 정확히 담긴다. 물리 ACC32 네 값을 INT64 경로에서 두 CHECK 값으로 복원한다. 이 명세의 정적 검토에서 1,891개 열 쌍과 두 가중치 범위의 정확한 limb 복원을 확인했다. 다중 심볼 오류에서는 DUE와 오정정을 별도로 계수한다.
- 주입 순서는 **저장 W 손상 → signed 16비트 곱 결과 XOR → 8개 곱의 합과 ACC32 wrap/갱신 → ACC32 XOR → 구간 최종 물리 출력 XOR → CHECK 재구성·SEC → trusted merge**다. 저장 오류와 곱 오류가 같은 곱에 겹치면 손상된 W로 곱한 결과에 mask를 적용한다. ACC 오류는 다음 업데이트로 전파한다. 희소 경로는 곱 오류가 있는 B8 블록을 재계산하고, 순차 literal 경로와 동일해야 한다.
- 곱셈·누산·출력 오류는 실제 DATA/활성 padding/CHECK limb에 적용한다. 출력 확률은 한 번의 readout 전체를 대표한다. 출력 레지스터와 Bank I/O에 각각 같은 p_out을 적용하면 노출을 중복 계산하게 된다. M0는 같은 L에 DATA partial readout을 모델링하며, RAW와 SEC는 같은 입력·오류 위치를 공유한다. M0와 보호 모드에서 공통되는 실제 DATA 위치의 오류를 짝지어 비교하되, 서로 다른 padding/CHECK 노출은 각 정책 분모대로 기록한다.
- 보호 배치의 후보 노출은 GEMV당 W 134,217,728비트, 곱 결과 289,406,976비트, ACC32 갱신 결과 72,351,744비트, 출력 141,312 × (4096/L)비트다. M0의 곱·ACC·출력 노출은 config에 분리했다. 실제 커널의 활성 위치 수와 대조한다.

## 실행 전 검증과 보고

1. **기존 경로 회귀.** 같은 입력·오류 위치로 기존 62+2의 H0 W/ACC32 경로를 대조한다. 새 60+2는 실제 OPT p=0에서 각 L의 gold·syndrome·padding 및 CHECK limb 재구성을 검증한다.
2. **주입 지점 검증.** 네 위치에서 강제 단일 flip으로 M0/RAW/SEC의 예상 결과를 대조한다. W+곱 오류의 동일 위치 중첩, ACC 상태 전파, 마지막 update와 출력의 중첩, CHECK limb와 padding, 다중 심볼 오정정·DUE 반례까지 포함한다. 이 검증은 본 통계에 합산하지 않는다.
3. **표본화.** 네 오류원의 count law를 독립으로 유지하고, 각 count에 균일한 고유 위치를 추출한다. 기존 조건부 희귀사건 표본화·가중 흐름을 확장하되, 네 확률의 이항 질량을 곱해 혼합 경우의 전체 확률을 복원한다. 오류가 적은 영역은 0건·1건·다건과 오류원 중첩을 충분히 표본화한다. tail 누락 질량과 독립 root 단위의 표본오차를 분리해 기록하고, 재사용 draw/내부 분기를 독립 시행으로 더하지 않는다.
4. **지표.** 최종 반환 출력의 INT32 bit mismatch / 반환 출력 bit 수로 BER을 집계하고, SDC와 DUE는 전체 GEMV 시도 수로 나눈다. 최종 평균 상대 L2는 반환조건부와 DUE 진단용 raw 벡터 포함값을 분리한다. 정정 시도와 clean gold 기준 정정 성공·오정정을 따로 세고, M0의 DUE는 N/A로 표시한다. 각 셀의 확률·L·정책·실제 표본/가중치·코드와 입력 해시·노출·검증 결과를 함께 남긴다.

기존 [완료 결과와 감사](../publication/2026-11-09_pim_highp_and_sec62_DONE/README.md)는 비교 자료다. 현재 상태는 명세와 설정이 등록된 **NOT_STARTED**다.
