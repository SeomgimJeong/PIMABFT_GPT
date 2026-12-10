# 59+5 PIM: 모든 입력과 scale 값에 대한 요구사항

2026-11-15 Asia/Seoul. **사용자 확정 요구사항 / 설계 달성 여부는 OPEN.**

## 후속 사용자 지정 분석 범위와 보존 후보

사용자는 이후 wrap을 제외하고 정상 DATA INT32 누산에는 overflow가 없다고 가정하여 exact+mod의 p를 최대화하도록 지시했다.
이 가정에서 [p281581 공동 표현](../source_code/PIM/pim_sec60_scale_research/joint_exact_mod_p281581/README.md)을 비교 후보 하나로 보존하도록 승인했다. 최종 설계 채택은 아니다.
이 후보는 모든 입력에 대해 CHECK를 표현하며 입력 통과 인증을 사용하지 않는다.
실제 장치에서 모든 입력·긴 L의 정상 산술을 처리하는 문제는 아래와 같이 OPEN이나, 이 분석에 native overflow 해결을 선행 조건으로 추가하지 않는다.

## 지원해야 하는 값과 오류

- 59 DATA + 5 CHECK physical MAC lanes를 기준으로 한다.
- signed INT8 W와 x의 전체 범위 [-128,127], UINT8 정수 scale의 전체 범위 [0,255]를 지원해야 한다.
- 허용되는 scale block granularity에서 행별·블록별 scale 조합을 제한하지 않는다.
- 한 DATA INT32의 임의 손상을 정정하는 것이 목표다. CHECK 한 출력 손상 시 정상 DATA를 보존한다.
- 완전 정정이 확보되지 않으면 명시한 modulus 배수 오류만 남는 대안을 검토하되, 모호한 경우 DUE로 표시한다. 배수의 실제 발생 확률을 근거 없이 1/p로 가정하지 않는다.
- 최대 N-bit 정정 보장으로 임의 INT32 정정 목표를 대체하지 않는다.
- L을 잘게 나누는 것을 주해법으로 삼지 않는다. 추가 PIM MAC pass, replay, retry는 현재 주경로에서 제외한다.

## 제거한 연구 방향

작은 |W| 또는 |SW|, 특정 scale 제외, 공약수·분리 가능한 scale 구조, 실제 trace의 packing 성공 여부를 지원의 전제로 삼는 구성은 제외한다.
조건부 exact2+exact3, 조건부 exact2+mod2/mod3, scale 정규화 및 입력별 통과 구간만 선택하는 인증 연구를 현행 소스·결과·권고에서 제거한다.
계수 최적화나 입력으로부터 CHECK/metadata를 계산하는 행위 자체를 금지하는 것은 아니다.
어떤 합법적인 입력도 거부하거나 변경하지 않고 성립함을 증명해야 한다.
입력 clipping, scale 변경, 입력별 미지원 처리, 정상 overflow가 없는 입력만 선별하는 것으로 요구사항을 만족했다고 하지 않는다.

## 남아 있는 범용 입력 기준선과 한계

U_ij=S_i,b(j)W_ij, R0_j=sum_i U_ij.
59 DATA에서 R0는 [-1925760,1910715]이므로 signed INT8 세 조각에 항상 들어간다.
다른 두 CHECK lanes에는 weighted sum의 modulo 대표값을 넣을 수 있다.
예: p65521의 rep(v)=-32896+((v+32896) mod65521)는 항상 두 signed INT8 조각에 들어간다.

정상 결과와 CHECK가 정확한 정수 관계를 유지하는 산술 모델에서 s0=e, s1=b_i e modp이다.
따라서 p의 배수가 아닌 임의 크기의 단일 DATA 오류를 정정한다.
배수 오류는 검출되지만 위치가 모호할 수 있고 CHECK 오류 가설까지 함께 검사해야 한다.
이는 **전체 입력에 대한 CHECK operand packing 보장**이며, 긴 L의 정상 ACC32 동작까지 완성됐다는 뜻은 아니다.

L4096의 전체 범위 최악값은 정상 signed INT32 누산을 넘을 수 있다.
모든 입력에 대해 실제 overflow/wrap/saturation/rounding 동작과 체크섬 관계를 처리하는 방식은 OPEN이다.
이를 입력 제한 또는 작은 L로 숨기지 않는다. native numerical semantics와 명시적인 보장 범위를 확인한다.
현재 모든 입력·scale, 긴 L, 임의 INT32 손상의 예외 없는 정정을 동시에 달성했다고 주장하지 않는다.

## 이후 보고 형식

각 후보마다 지원 입력 전체 범위, 오류 정정 조건과 미정정 예외, L/정상 산술 조건, 추가 비용, 증명·실험·미확인 항목을 함께 기록한다.
실제 W/S trace는 비용·대표 오류율 평가에 사용할 수 있지만 지원 가능한 입력을 선별하는 수단으로 사용하지 않는다.
이번 변경은 기존 연구 방향 삭제 및 요구사항 정리다. 새 대형 실험·RTL·scheduler 변경의 승인이 아니다.
