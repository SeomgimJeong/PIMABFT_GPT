# EXP-20261109-02 — PIM 62+2 SEC 및 저장·연산 혼합 오류 실험 요청

**완료 현황: DONE / 독립 감사 PASS — 2026-11-09 22:27:31 KST.** 총4분56초,독립 root8,000개/500 chunk,전체1,008행·저장 범주 포함5,040행을 완료했다. [전체 결과·Korean 요약·검증](../publication/2026-11-09_pim_highp_and_sec62_DONE/README.md), [실행 코드·표본·재현](EXECUTION.md). 아래 NOT_STARTED는 원래 요청을 게시한 시점의 기록이며 요청 내용은 보존한다.

2026-11-09 KST · **USER_REQUESTED_VSC_HANDOFF / NOT_STARTED**

기존 4K×4K signed INT8 PIM 신뢰성 실험을 바탕으로, 두 물리 MAC lane을 CHECK 전용으로 사용하는 SEC 설계와 저장·연산 혼합 오류를 평가한다.

## 실험 설정

| 항목 | 설정 |
|---|---|
| 보호 구성 | **62 DATA + 2 CHECK = 64 physical MAC lanes**. 두 CHECK lane은 DATA를 처리하지 않는다. |
| 정정 방식 | **SEC**, 그룹·구간당 위치 미상 DATA 또는 CHECK 출력 심볼 하나를 정확 정정하는 목표. |
| g | **62**. DATA 출력마다 전용 lane 하나를 할당하고 CHECK 전용 lane 둘을 예약하는 64-lane 모델의 최댓값. 4,096개 실제 출력은 66개 full group과 4개 DATA의 tail group이다. |
| L | **64, 128, 256, 512, 1024, 2048, 4096**. 기존 PIM 그리드를 초기 비교군으로 사용한다. L은 한 구간의 내적 항 수이며 B8 업데이트 수는 L/8이다. |
| 입력 | 기존 OPT-6.7B decode의 6개 4,096×4,096 INT8 projection 및 INT8 x. 기존 데이터와 clean gold, manifest 및 hash를 재사용한다. |
| 저장 오류 | **p_storage = 1e−9 / 저장 input bit**. DATA W와 공유 x의 clean INT8 저장본에 독립적으로 XOR flip을 적용한다. |
| 연산 오류 | **p_op ∈ {1e−12, 1e−11, 1e−10, 1e−9, 1e−8, 1e−7, 1e−6}**. 기존 B8 MAC 누산의 활성 ACC32 update 직후 각 비트에 적용한다. DATA와 실제 CHECK limb를 모두 노출한다. |
| 고정 lane | 기존 H0(없음) 및 H1(한 물리 lane의 기존 영구 고장 5종)을 유지한다. 각 H1 lane과 고장 함수는 전체 GEMV와 같은 CHECK의 모든 limb phase에서 고정한다. |
| 처리 | L항 누산 후 검사·가능한 정정, trusted wide merge. 1차 비교는 SEC 무재시도로 두어 기존 재시도 정책과 분리한다. |

L grid, H0/H1 대조, 오류 단위 및 무재시도 기준은 기존 실험에서 이어받은 초기 실행 계약이다. 보호 성능과 L 선택은 측정 후 판단한다.

## 62+2에서 한 물리 lane 고장을 정정하는 조건

- 각 group/segment에서 DATA role과 두 CHECK role의 물리 owner를 고정한다. 한 lane이 여러 독립 그룹에 재사용될 수 있다. 같은 그룹에서는 시간 재사용과 모든 limb phase를 통틀어 한 논리 심볼만 소유해야 한다(q ≤ 1).
- 정확 정수의 초기 계수 후보는 C0 = Σ yᵢ, C1 = Σ aᵢ yᵢ이며 aᵢ는 서로 다른 62개 비영 계수 −31,…,−1,+1,…,+31이다. H = [K | −I₂]에서 DATA 열은 (1, aᵢ)이고 CHECK 열은 두 좌표축이다. 임의 두 열의 determinant가 0이 아님을 확인했다(2,016쌍). 정확 syndrome과 충분한 폭, 정상 입력·정정/merge 경계를 조건으로 오염 심볼 하나의 위치와 크기를 결정할 수 있다.
- CHECK0과 CHECK1에 각각 물리 lane 한 개를 전용으로 할당한다. 정상 checksum이 ACC32를 넘을 수 있으므로 **같은 owner lane에서 시간 분할로 signed INT8 limb를 누산**하고, 신뢰 가능한 넓은 정수 경로에서 정확 재구성하는 기능 기준안을 검증한다. `R = KW`의 full-range 보수 한계는 각각 |R0| ≤ 7,936, |R1| ≤ 126,976이다. signed base-128 digits(−64…63)로 2/3개 limb에 담을 수 있고, limb당 clean ACC 절댓값은 L=4096에서도 2²⁵ 이하이다. 재구성은 fault가 포함된 ACC32 raw 값까지 수용하는 폭을 쓴다. phase·reset·capture·추가 MAC 비용을 세고 구현 전 native 동시성이나 타이밍을 단정하지 않는다.
- 정확 모델에서 두 CHECK만으로 다중 심볼 오류를 항상 검출하거나 거부할 수 없다. 예를 들어 C1 계수 1과 3의 두 DATA에 각각 +1 오류가 나면 C1 계수 2의 DATA 한 개에 +2가 생긴 것과 syndrome이 같다. 이 경우를 오정정 negative control로 넣는다. decoder는 두 syndrome 식을 정확히 만족하는 유일한 단일 심볼 후보를 확인하고 정정 결과의 표현 범위를 검사한다. 후보가 없거나 범위를 넘으면 DUE로 표시하고 진단용 raw DATA를 보존한다. 고정 lane과 storage/연산 오류가 겹칠 때 실제 DUE·SDC·오정정은 따로 측정한다.
- tail의 실제 DATA 출력은 4개다. padding, CHECK 위치, lane fault 노출과 출력 분모를 고정해 기록한다. 신뢰성 결과와 64-lane 시간 분할의 native 구현 가능성은 별도로 판단한다.

## 두 오류 주입의 상태와 분모

1. **Storage.** 한 GEMV trial을 시작할 때 W/x의 저장 bit마다 p_storage로 독립 후보를 뽑고, 손상된 값을 모든 B8 update와 L 구간에서 일관되게 사용한다. 같은 x의 bit flip은 broadcast하는 모든 DATA·CHECK 계산에 공통으로 전파된다. W flip은 그 저장 weight를 읽는 DATA 경로에서 나타난다. CHECK용 R은 **정상 W에서 미리 만들어 이 실험에서는 정상 저장**으로 둔다. R에 대한 별도 storage fault sweep은 이번 입력 모델 밖이다. 깨끗한 W/x의 정확 출력이 품질 기준이며, 공통 x 오류가 syndrome을 만들지 않는 경우도 clean gold와 비교해 SDC로 기록한다. W, x, 둘 다, 어느 쪽도 아님을 층별로 나눠 보고한다.
2. **Compute.** 저장 오류 draw와 독립으로 p_op에 따라 실제 DATA 및 CHECK의 ACC32 update 비트에 flip을 주입한다. B8은 8개 곱을 누산하는 한 update다. 32비트 wrap과 기존 H1 고정 bit 제약을 보존한다. 중복 주입을 피하도록 곱 결과·adder·최종 출력에 같은 p를 다시 적용하지 않는다. 사용된 padding과 각 CHECK limb의 실제 노출을 ledger에 별도 기록한다.
3. **비교와 표본.** M0는 DATA-only로 같은 W/x storage draw를 재사용한다. 가능한 공통 DATA site는 동일 난수로 비교하되 물리 매핑과 전체 노출은 각 정책대로 센다. clean storage/clean compute gate와 storage-only(p_op=0) 대조를 별도로 둔다. 기존 낮은 p용 고정 F 상한을 그대로 재사용하면 상단 p에 대한 이항 질량을 놓친다. 구현 시 실제 노출 기준 Bernoulli 또는 storage/compute의 적절한 조건부 표본화와 가중을 사용하고 미포함 tail 질량을 기록한다. 같은 조건부 draw를 여러 p로 재가중해도 독립 표본으로 중복 집계하지 않는다.

## 구현 전 검증과 결과물

1. rank·폭·산술·lane ownership과 tail 검증. H0 clean 및 H1 영구 고장 단독에서 기존 5개 고장 함수와 64개 물리 lane을 대상으로 정정 검증을 수행한다. 실제 clean OPT gold와 일치하는지 확인한다.
2. W 단독, x 단독, ACC 단독, storage+compute 중첩, CHECK limb 단독, H1+다른 심볼 오류 및 SEC 오정정 control을 각각 확인한다. 저장 bit 주입기의 반복 접근·broadcast 지속성과 고장 없는 data 경로의 parity도 확인한다.
3. g62 및 각 L, p_op, H0/H1 유형에 대해 전체 GEMV 정확률, 반환률, DUE, SDC, 오정정, 최종 상대 L2 및 1/2/3% 이내 비율을 보고한다. 반환 결과와 DUE 포함 진단용 벡터의 평균을 분리한다. M0와 보호 결과, CHECK limb·MAC update·검사·정정·이동/재구성 비용, 실제 분모와 표본오차를 함께 저장한다. 기존 SECDED 결과는 오류 모델과 노출이 다른 참조 자료로 연결한다.

[기존 PIM 신뢰성 소스](../../source_code/PIM/pim_reliability/README.md) · [기존 H0/H1 실험 설정 및 실제 입력](../2026-11-05_pim_h0_h1_peff_request/README.md) · [기존 SECDED 검증](../2026-11-04_pim_secded_study/README.md) · [기존 재시도 결과](../2026-11-09_pim_retry_l2_mc/RESULTS_KO.md)

이번 게시물은 새 실험 요청이다. 구현과 서버 실행 상태는 NOT_STARTED다.
