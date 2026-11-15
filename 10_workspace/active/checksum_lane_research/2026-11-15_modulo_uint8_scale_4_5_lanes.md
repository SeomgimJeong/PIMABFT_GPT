# Modulo 원리와 59+5 전체 입력 기준선

2026-11-15 사용자 정리 요청 반영. 입력·scale 제한이 필요한 제안은 제거했다.
[요구사항](../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)을 우선한다.

## 입력과 폭

W_ij,x_j는 signed INT8 전체 범위 [-128,127], S_i,b는 UINT8 전체 범위 [0,255]다.
U_ij=S_i,b(j)W_ij.
signed INT8 radix256 두 조각의 연속 범위는 [-32896,32639], 세 조각은 [-8421504,8355711]이다.
59 DATA의 정확한 합 R0_j=sum_i U_ij는 [-1925760,1910715]이므로 세 조각에 항상 들어간다.
L은 j방향 내적 길이이며 이 열별 CHECK 입력 폭을 직접 줄이지 않는다.

## exact3 + mod2

b_i=i+1, i=0..58로 두고 R1_j=rep_p(sum_i b_i U_ij)를 두 조각에 저장한다.
p65521에는 rep_p(v)=-32896+((v+32896) modp)를 사용한다.
Centered residue의 양수 끝은 두 signed INT8 조각 범위를 넘으므로 그대로 쓰지 않는다.
기존 p63157도 가능한 비교 상수다.

R1_original,j=R1_j+p*t_j이면 sum_j(R1_original,j-R1_j)x_j는 p의 배수다.
따라서 정확한 정상 산술에서 DATA weighted sum과 CHECK는 modulo p에서 일치한다.

한 DATA 출력 i의 오류량 e에 대해 s0=e, s1=b_i e modp.
p가 e를 나누지 않으면 서로 다른 위치가 구별되며 exact s0로 전체 오류량을 복구한다.
e의 크기가 p 이상이어도 정정 가능하다.
p배수는 검출되지만 위치가 모호할 수 있다. 오정정 대신 DUE로 남긴다.

## CHECK 손상과 정상 범위

Exact CHECK의 r번째 physical limb 오류 d는 s0=-256^r*d, s1=0을 만든다.
Modular CHECK 오류는 s0=0이므로 정상 DATA를 보존한다.
DATA 후보 하나만 보고 수정하지 말고 모든 가능한 physical CHECK 고장 가설을 포함한다.
모든 남은 가설이 같은 DATA를 요구할 때만 해당 결과를 반환한다.

범위/gcd metadata를 입력으로부터 계산해 후보를 검사하는 것은 허용된다.
어떤 합법 입력도 거부하거나 입력값을 바꾸지 않아야 한다.
특정 입력의 인증 성공을 설계 지원의 전제로 삼는 연구는 삭제했다.

## 긴 L의 미해결 조건

정상 한 항의 범위는 [-4145280,4177920]이다.
L4096의 최악 양수17112760320은 signed INT32를 넘는다.
전체 입력 CHECK packing 보장만으로 긴 L의 정상 ACC 동작까지 해결되는 것은 아니다.
native overflow/wrap/saturation/rounding과 체크섬 관계를 모든 합법 입력에 대해 처리하는 방법은 OPEN이다.
입력 크기 제한, 특정 scale 구조 또는 작은 L로 현재 요구사항을 대체하지 않는다.

## 유지한 재현 자료

- [전체 scale을 받는 hybrid 참조 구현](scripts/heterogeneous_scale_hybrid.py)
- [기존 합성 결과](results/heterogeneous_scale_hybrid_results.json)
- [기존 계수 비교](scripts/four_lane_coefficients.py)
- [기존 modulus 산술 비교](scripts/five_lane_verification.py)

이 코드는 정확한 정상 정수 산술 아래의 참조이며 실제 장치의 긴-L 전체 입력 구현이 아니다.
기존 N-bit 비교는 역사적 보조 근거다. 현재 목표는 임의 INT32 오류이며 실제 실패 확률·RTL/PPA는 미측정이다.
