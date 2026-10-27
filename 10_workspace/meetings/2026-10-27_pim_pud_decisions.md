# 2026-10-27 미팅: PIM / PuD 연구 방향 갱신

상태: **사용자가 전달한 미팅 결정과 코멘터리**. 아래의 '확정'은 연구 범위·목표의 확정이며, 성능·정정률·LP6 구현 가능성을 입증했다는 뜻이 아니다. 상세 계산과 실험 순서는 [당일 분석](../active/2026-10-27_pim61_pud_maj_research_plan.md)을 따른다. 과거 r=3/erasure/FP 분석 결과는 기록으로 보존하되 이 문서와 [CURRENT](../CURRENT.md)의 최신 범위가 우선한다.

## PIM: 확정된 방향

| 항목 | 결정 / 경계 |
|---|---|
| 조직 | **뱅크마다 PU/MAC unit 하나, PU당 MAC lane 4개**를 연구 설계로 확정. 기존 Mobile 초안의 뱅크 두 개당 PU 하나와 구별. 16 bank/subchannel × 4 = **64 물리 MAC lane/subchannel**. 해당 4-lane Edge/Server 조합은 사용자 결정이며 LP6 초안의 세부 Edge 구현 규정이라는 뜻은 아니다. |
| 코드 | 물리 64개 lane을 사용하는 **61 data + 3 checksum 출력값 그룹**을 목표로, 위치 미지 출력 심볼 1개 정정 + 2개 오류 탐지·거부(SECDED)를 연구한다. Checksum row는 세 개. |
| 하드웨어 | **추가로 설치한 checksum 전용 MAC lane 없음**. 그룹의 3 checksum 출력은 기존 lane/시간 자원을 사용하며, 실제 배치·재사용·동시성은 미정. 61+3을 64+3으로 오독하지 않는다. |
| 정정 장소 | 미결정. PU 내부 출력 누산기 뒤, 뱅크 주변 공유 정정 블록, 메모리 컨트롤러/호스트 중에 데이터 이동·접근 가능성과 면적·지연을 비교한다. |
| erasure | **이번 설계·정량 검증에서 제외**. 논문에는 알려진 위치를 사용하는 이론상 후속 옵션으로 간단히 언급 가능. 이전 erasure+DED 목표와 관련 실험은 과거 근거이지 현행 실험 요구가 아니다. |
| 성능 | 파이프라인 가능성을 **가설**로 두고 GEMV 전용 추적에서 throughput, 검증·정정 지연, 명령/대역폭/면적을 측정. LP6-PIM 전용 소형 모델 우선, 구현이 불가하면 다른 PIM 모델은 제약을 명시한 대리 평가로 사용. |

**LP6 초안과의 충돌 검사:** 제공된 `02-tg426_9-20260317-1899.99-Micron-LPDDR6_PIM_Standard_DRAFT.pdf`의 §4.1 Table 1은 Mobile/Compute 0.5 PU/bank, Edge/Server 1.0 PU/bank(세부 TBD)를 적는다. §5.1–5.2의 16 bank/subchannel 및 even/odd 8-bank command 설명과 §7.5의 **N=4 lane/PU는 Mobile 예시**다. **사용자가 뱅크별 PU에 4 lane을 두는 Edge/Server 연구 구성을 확정했다.** 다만 이는 초안이 Edge lane 수를 확정했다는 뜻이 아니며, 양 bank set의 동시 실행·LdMAC 명령·register·축적 타이밍은 여전히 초안에서 자동으로 따라오지 않는다. 이 동작을 명시적으로 모델링해야 61+3과 throughput을 해석할 수 있다.

## PuD: 확정된 방향

| 항목 | 결정 / 경계 |
|---|---|
| 복구 정책 | **Retry 없이 correction**. 정정 불가능한 사건은 실패 또는 DUE로 분리하여 보고한다. 실패한 값을 정상 결과로 간주하지 않는다. |
| 보호 강도 | DEC(미지 2심볼 정정), TEC(미지 3심볼 정정) 등 checksum 수를 늘린 구성 탐색. 정확 선형 심볼 코드의 필요 조건은 각각 r≥4, r≥6, 실제 코드와 그룹 내 파급까지 검증. |
| 목표 | MAJ 연산의 오류가 직렬 연산을 거치며 누적되는 문제를 정량화하고, **정정 성공률 99% 이상**을 목표로 한다. 분모(전체 실행 성공률과 실제 오류 조건부 정정률)를 반드시 분리. 현재 MAJ의 실제 P_e 수치는 확정되지 않음. |
| 확률 모델 | 우선 독립 동일 확률 MAJ 오류를 `F~Binomial(n,p)`로 모델링하여 n번 직렬 연산에서 오류 발생과 t개 이하 오류 확률을 산출. 실제 잘못된 출력 심볼 수, 상관관계, 전파는 별도로 추적. |
| 검증 간격 | 일정 수 MAJ마다 중간 검증·정정하는 설계를 탐색. 중간 수치 결과/partial sum이 완성되는 경계에서 사용 가능한 checksum 관계식과 faultable checker를 구성. 개별 MAJ 내부에 최종 GEMV 신드롬이 자동 적용되지는 않음. |
| 정정 하드웨어 | 뱅크 수준 OD-ECC 정정 경로 부근에 배치하는 것을 1차 후보로 평가. 그 경로가 PuD 중간 row/bitline 상태를 실제로 읽고 수정하는지는 미확인이고, decoding logic·배선·버퍼 면적을 계산. |
| 성능 | PuD 시뮬레이터 또는 MAJ 명령 추적으로 N개 정상 MAJ 대비 추가 MAJ·row activation·이동·verify·correction latency/energy를 계수. 단순 MAJ 연산 수만으로 전체 성능이라고 주장하지 않음. |

## 공통: 확정된 방향

1. **부동소수점(FP) 경로 중단. 정수(INT)로 연구.** 과거 FP8 threshold/13–17 bit 탐색은 역사적 비교이며 현행 기본 실험이 아니다. 필요한 정수 checksum 폭은 별도로 계산한다.
2. `T=0`인 정확 정수 신드롬과 `T>0` 허용 threshold를 모두 비교. Threshold 자체가 정수 교환법칙을 바꾸지는 않지만 오차 허용, 포화·오버플로·양자화가 ABFT 등식과 정정 보장을 깨뜨릴 수 있다. 검증 전에는 T>0에서 정확한 SECDED/DEC/TEC 보장을 주장하지 않는다.
3. 저장 셀, MAC, 연산별 BER로 먼저 세분하지 않고 **높은 수준의 오류 확률 p를 sweep**하여 보호 성공률·DUE·오정정을 측정. p의 주입 단위(비트/MAJ/exposure/출력 심볼)를 명시하고 서로 다른 단위의 값을 동일 BER로 혼용하지 않는다.

## 즉시 검증해야 할 미결정 사항

1. PIM 한 명령에서 실제 동시에 동작하는 lane 수와 데이터·checksum 그룹의 출력 소유권, 물리 lane 재사용 시 그룹당 오염 심볼 개수 `q_g`. `q_g>1`이면 3-check SECDED의 해당 lane 사건 정정 보장은 없다.
2. PIM cross-bank checksum 검증·정정 위치, checksum 출력의 물리적 위치, 정정된 output의 commit 시점, checksum 연산과 데이터 연산의 pipeline 충돌.
3. PuD MAJ fault → 최종 또는 체크포인트 그룹의 `(data,checksum)` 심볼 오류 분포, 검증 가능 경계, 실제 복구 가능한 state.
4. PuD 99%의 확률 분모와 목표 p,n/workload 범위, 무재시도 상황에서 DUE 수용 정책.
5. INT checksum/accumulator/syndrome 폭, overflow semantics, T=0/T>0 오정정·미검출의 경험적 차이.

## 이전 기록의 처리

- 2026-10-26 software MODEL의 r=3 코드 확인, erasure/model 검증 결과는 **historical evidence**로 유지한다. 모바일 32-lane·30+2·32+2·32+8, 사후 erasure+DED, retry 기반 PuD, FP threshold sweep을 **현행 목표로 재실행하지 않는다**.
- 연구 방향 기록은 시뮬레이션 실행 승인이나 기존 밤연구 일정 변경이 아니다. [QUEUE](../../30_experiments/QUEUE.md)의 완료 상태·증거는 수정하지 않는다.
