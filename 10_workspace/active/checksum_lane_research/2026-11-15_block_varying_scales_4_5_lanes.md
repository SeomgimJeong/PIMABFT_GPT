# 블록별 scale 변화: 모든 입력을 받는 59+5 요구

2026-11-15. 사용자 요청으로 이 문서의 조건부 packing/sign balancing, exact5 인증,
scale/GCD 정규화, residual budget 및 CHECK native-scale 표현 경로를 삭제했다.
[확정 요구사항](../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)이 이전 권고를 대체한다.

Y_i=sum_b S_i,b sum_(j in b) W_ij x_j.
W와 x는 signed INT8 전체 범위, S는 UINT8 전체 범위이며 허용되는 block 사이에서 임의로 바뀔 수 있다.
일부 scale 값 제외, 크기 제한, 분리 가능한 scale 배열, 실제 trace의 certificate 통과를 요구하지 않는다.

현재 남은 59+5 기준선은 exact sum3 + modular weighted sum2다.
모든 W/S에서 CHECK operand는 표현 가능하며, 정확한 정상 산술 아래 modulus 배수가 아닌 임의 INT32 DATA 오류를 정정한다.
배수 예외와 CHECK 가설의 모호성은 명시적 DUE로 남길 수 있다.
이것을 모든 오류의 완전 정정이라고 하지 않는다.

전체 범위에서 긴 L의 정상 ACC32 overflow/wrap 처리는 별도 미해결 문제다.
L을 줄이거나 입력을 선별해 해결했다고 하지 않는다.
다음 연구는 이 일반 입력 조건을 유지한 임의 INT32 정정과 정상 산술 계약에 집중한다.
[일반 modulo 설명](2026-11-15_modulo_uint8_scale_4_5_lanes.md).
