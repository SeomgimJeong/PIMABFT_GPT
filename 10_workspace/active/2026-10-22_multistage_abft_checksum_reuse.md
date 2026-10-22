# 중간 단계 ABFT — 같은 checksum 계수로 곱셈·부분합·reduction 검사

- 날짜: 2026-10-22, Asia/Seoul.
- 사용자 아이디어: ABFT를 마지막 한 번이 아니라 곱셈→덧셈→reduction의 중간 경계들에서 여러 번 수행할 수 있는지, 한 번 준비한 checksum을 재사용할 수 있는지 검토한다.
- 저장·인계 승인: “이 아이디어도 기록해줘. 밤연구에서도 이어가게.”
- 상태: **PROPOSED / 다음 분석 과제**. 특정 검사 간격·구현·code·T를 선택하거나 실험 실행을 승인한 것이 아니다.
- 확인한 main: ea166f49212418bfc1f55f9e253379926cdb6f1c.
- 관련 인계: [PuM 동작별 위험·erasure 논의](2026-10-21_pum_operations_erasure_abft_handoff.md), [CURRENT](../CURRENT.md).

## 1. 핵심 구분: 재사용하는 R과 단계별 기대값

정상 원본 W에서 host가 한 번 준비한 checksum 계수 R=CW는 재사용할 수 있다. 입력 x에 따른 기대값 z=Rx와 각 중간 기대값은 실행 중 진행 상태에 맞춰 계산한다. 이는 threshold 통계를 실행 중 생성한다는 뜻이 아니다. 사전 metadata T와 기존 checksum correction 방향은 그대로다.

정확한 선형 산술에서, 현재 계산을 마친 내적 구간 S에 대해

\[
a_S=\sum_{k\in S} W_{:,k}x_k,\qquad
q_S=\sum_{k\in S} R_{:,k}x_k,\qquad
C a_S=q_S.
\]

- 곱셈 묶음 k: p_k=W_{:,k}x_k와 q_k=R_{:,k}x_k를 비교한다.
- 부분합 S: 데이터 부분합과 checksum 부분합을 같은 S로 맞춰 검사한다.
- 두 부분합의 reduction: a_(S∪T)=a_S+a_T와 독립적인 q_(S∪T)=q_S+q_T를 비교한다. 겹치거나 누락한 구간을 숨겨서 더하지 않는다.
- 최종 출력: C y=z를 검사한다.

같은 C/R가 모든 명령 스케줄의 임의 시점에서 자동으로 invariant를 제공하지는 않는다. 각 출력/check의 진행 구간, grouping, scale, representation, operand capture와 완료 시점이 일치해야 한다. 최종 z 몇 개만 보관했다면 과거 각 구간의 q_S를 공짜로 복원할 수 없다. R의 구간 접근, partial 기대값 계산/보관 또는 추가 관측을 비용으로 기록한다.

## 2. 대화의 정확한 산술 예시 — 합 checksum 하나, 검출 원리만 설명

\[
W=\begin{bmatrix}1&2&3&4\\5&6&7&8\end{bmatrix},
\quad x=(2,3,4,5)^T,\quad C=(1,1),\quad R=(6,8,10,12).
\]

| 경계 | 데이터 결과 | 데이터 결과의 합 | R에서 전파한 기대값 |
|---|---|---:|---:|
| 곱셈 k1 | (2,10) | 12 | 6×2=12 |
| 곱셈 k2 | (6,18) | 24 | 8×3=24 |
| 곱셈 k3 | (12,28) | 40 | 10×4=40 |
| 곱셈 k4 | (20,40) | 60 | 12×5=60 |
| 앞 두 묶음 덧셈 | (8,28) | 36 | 12+24=36 |
| 뒤 두 묶음 덧셈 | (32,68) | 100 | 40+60=100 |
| 두 부분합 reduction | (40,96) | 136 | 36+100=136 |

예를 들어 첫 부분합이 (8,29)이면 실제 합37과 기대값36의 차이를 그 경계에서 검출할 수 있다. R은 바뀌지 않고 비교 기대값이 단계에 따라 달라진다.

이 수치는 작은 산술 예시이며 PuM 구현·fault campaign·정정 보장이 아니다. 합 checksum 하나는 다중 오류 상쇄나 위치 불확실성을 해결하지 않는다. 정정을 원하면 별도 독립 가중 checksum과 그 실제 code/decoder/footprint 조건이 필요하다.

## 3. 안전 조건과 반례

1. **기대값의 출처:** 오류가 난 중간 결과에서 q_S를 새로 만들어 신뢰하면 이전 오류를 reference에 흡수한다. 원래 R과 보호된 입력에서 기대값을 전파하거나, 정확히 검증된 상태에서만 다음 관계를 구성한다.
2. **검사 경로 독립성:** 데이터와 check가 같은 고장 난 multiplier/adder/reducer/scratch/return 경로를 공유하면 일관되게 틀릴 수 있다. C, R, q_S, verifier와 실제 operand/capture의 complete ownership을 그린다. 기존 건강한 입력 x 경계를 보존한다.
3. **검사 지점과 진행 정렬:** 서로 다른 k 범위·iteration·tile의 data/check를 비교하면 정상 실행도 실패하거나 잘못된 상태가 통과할 수 있다. 정상 명령·주소/control의 초기 경계는 유지하면서 실제 배치/스케줄의 정합성을 분석한다.
4. **오류 전파와 정정:** 자주 검사해도 같은 구간에서 한 owner가 여러 data/check 좌표를 손상시키면 기존 오정정 한계가 남는다. 비정상 syndrome은 자동 정정 승인이 아니다. 실패를 검출한 뒤 필요한 state restore·실제 재실행/정정을 정의한다.
5. **그룹 축과 내적 축:** 같은 출력 그룹 C에 대해 k 구간의 partial 기대값을 만들 수 있다는 사실은 임의의 출력 sub-group checksum까지 제공한다는 뜻이 아니다. G32의 전역 R만으로 매번 출력4개를 독립 검사한다고 가정하지 않는다. grouping을 바꾸면 추가 reference/접근/계산을 명시한다.
6. **PuM 내부 primitive:** 완성된 곱셈 결과 벡터나 수치 부분합의 관계를 MAJ/AND/OR/carry bit 하나하나에 그대로 적용하지 않는다. Boolean nonlinear stage, FP exponent/normalization/rounding 단계 등은 별도의 상태 관계/검사가 필요하다.
7. **첫 실패의 의미:** 이전 검사가 통과했다는 사실은 그 시점의 모든 fault 부재를 증명하지 않는다. 상쇄, 지원 범위 밖 오류, T 이하의 오차와 latent storage damage를 구분한다. 적절한 coverage/healthy-check 조건에서만 실패 구간을 좁히는 근거로 쓴다.
8. **FP와 threshold:** 위 invariant는 exact 기준이다. 각 단계의 rounding, reduction order, saturation/quantization와 residual scale을 정의한다. 같은 숫자의 T를 모든 중간 raw residual에 그대로 붙이지 않는다. 사전 scale/profile과 단일 허용 기준을 검토하되 필수 이중 runtime threshold나 실행 중 평균/분산 계산을 추가하지 않는다. 실제 FP/T/품질 calibration은 계속 사용자-DEFERRED다.
9. **중간 상태와 복구:** 파괴적 PuM 연산은 source/scratch를 바꿀 수 있다. 검사 전후 readout·보관·restore 위치와 쓰기 권한, stale operand 무효화, partial sum 이중 누적 방지를 포함한다. 출력 복구는 원래 W/R 저장 복구와 별개다.

## 4. 비용을 분리해서 비교할 것

R 재인코딩 없이 검증을 늘릴 가능성과 전체 비용 절감은 다른 주장이다.

- 저장: canonical R, 각 구간의 expected/check accumulator, 진행 상태, retained intermediate 및 checkpoint/보호 비용.
- 계산: 기본 numerical/check 경로에 이미 포함된 연산과 추가 C*a_S/비교/revalidation을 분리. 같은 기대값을 불필요하게 다시 계산하지 않는 후보도 실제 dataflow로 설명한다.
- 이동·명령: PuM 중간 결과 노출을 위한 row read/copy, cross-column reduction, 반환 traffic, barrier/동기화 및 check 경로 배치.
- 복구: 초기 오류 발견이 줄이는 재실행 구간과 반복 고장/오정정/DUE 비용. 영구 lane은 같은 경로 재실행만으로 회복되지 않는다.
- 정밀도: partial/check/return의 실제 bit 폭과 overflow/rounding을 포함한다.

최종 한 번 검사, 곱셈 묶음/부분합 경계, reduction 경계, 더 성긴 tile/구간 간격을 같은 code·원래 연산·fault 모델에서 비교한다. 검사 횟수만 비교하거나 작은 R payload를 전체 overhead로 제시하지 않는다.

## 5. 밤연구에서 이어갈 구체적 질문

기존 operation-level PuM 분석을 아래 질문으로 확장한다.

1. 구체적인 작은 GEMV tile과 정상 스케줄에서, 어느 중간 state가 같은 C/R의 검사 관계를 유지하는가? 각 지점의 S, bit-plane/precision, data/check owner, capture와 실제 검증 시점을 표시한다.
2. 곱셈 완료·local add·partial sum·reduction 완료 중 검사 가능한 경계와 불가능한 경계를 구분한다. primitive별 추가 불변식이 필요하면 별도 제안으로 남긴다.
3. 같은 R로 q_S를 전파하는 최소 계산·보관·이동 구조와, 그 원본을 검증하지 못하는 common-path 반례를 제시한다.
4. 하나의 in-scope initiating fault를 각 지점에 두었을 때 초기 trigger, coordinate footprint, 검출/오정정/erasure/replay 행동이 어떻게 달라지는가? 명령당 검사와 numerical boundary 검사를 혼동하지 않는다.
5. checksum-only lane bound를 벗어나는 주장을 하면, 추가 관측/검사/side information 또는 footprint 변경을 정확히 적는다.
6. 검증 간격별 reliability·저장·연산·이동·복구 비용의 표를 만들고, FP/T/quality의 실제 수치 검증은 유예 상태로 유지한다.
7. 최신 PuM destructive-schedule 제안이 관련되면 대응 부분을 검토하되, 이 기록을 실험 승인이나 새로운 EXP-ID 생성 의무로 해석하지 않는다.

Pass별 산출물:
- Explore: 단계별 invariant와 기대값 dataflow, 재사용 가능한 R/상태·보관 구조.
- Stress: 진행 불일치, check 공통 고장, 출력 sub-group 오해, nonlinear boundary, destructive retry의 최소 반례와 fault-scope 분류.
- Alternatives: checksum 재인코딩·추가 저장 없이 가능한 검사 경계/간격과 실제 비용 비교. 추가 정보가 필요하면 숨기지 않는다.
- Synthesis: 가능한 보호 경계와 미확정 native 조건을 정리하고 정보 가치가 높은 후속 검증을 제안한다. 무거운 실행은 별도 승인 전 진행하지 않는다.

## 6. 선행연구와 증거 범위

[Chen–Dongarra, Algorithm-Based Fault Tolerance for Fail-Stop Failures](https://www.netlib.org/utk/people/JackDongarra/PAPERS/193_2008_algorithm-based-fault-tolerance-for-fail-stop-failures.pdf), §§2–3: 최종 checksum 관계가 중간에 항상 유지되는 것은 아니며, 적절한 outer-product 실행에서는 유지할 수 있음을 분석한다. 이는 분산 fail-stop 연구이고 PuM transient/영구 연산 fault나 native FP 안전성의 증거는 아니다.

앞의 GEMV 단계별 식과 숫자는 대화에서 전개한 선형 산술 예시다. 특정 PuM 명령열 구현, 독립된 중간 verifier, 측정된 검사 비용이나 새로운 알고리즘의 신규성은 입증하지 않았다.

이번 변경은 GitHub 문서 인계만 수행한다. 별도 예약을 만들거나 scheduler를 변경하지 않고, canonical 설계/실험 상태를 승격하지 않는다.
