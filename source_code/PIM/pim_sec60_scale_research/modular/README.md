# 모든 입력을 받는 modulo 기준선

현재 요구사항은 [59+5 전체 입력·scale 지원](../../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)이다.
입력 조건을 통과한 구간만 받는 exact2/normalization 경로는 제거했다.

59 DATA, U=S*W에서 정확한 합 R0=sum U의 범위는 [-1925760,1910715]다.
따라서 세 signed INT8 radix256 digits에 항상 들어간다.
나머지 두 CHECK에는 b_i=i+1(i=0..58)의 weighted sum을 p65521로 줄여 넣는다.
rep(v)=-32896+((v+32896) mod65521)는 [-32896,32624]이므로 두 digits에 항상 들어간다.
p63157은 기존 비교 상수이며, bit-count 특성을 full-INT32 목표의 대용으로 삼지 않는다.

정확한 정상 정수 산술에서 s0=e, s1=b_i e modp다.
p의 배수가 아닌 모든 단일 DATA 오류량을 정정하며, 오류량이 p보다 크다고 실패하는 것은 아니다.
p배수는 exact syndrome으로 검출하되, 여러 DATA/CHECK 가설이 남으면 DUE다.
한 CHECK 출력 오류에는 정상 DATA를 보존하는 것을 목표로 한다.

[일반 참조 구현](../../../../10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py)은
입력을 선별하지 않고 전체 UINT8 scale로 CHECK를 표현한다.
다만 정상 ACC32에 정확한 값이 들어오는 산술 모델이며, 모든 입력에서 긴 L의 정상 wrap까지 해결한 구현은 아니다.

L4096 전체 입력의 정상 누산은 signed32를 넘을 수 있다.
native 동작과 모든 입력에 유효한 처리는 OPEN이다.
입력을 작게 제한하거나 특정 scale/공약수를 요구해 이 문제를 해결했다고 하지 않는다.

p251/L8 및 p239/L448 문서는 과거 제한적 bit 정리와 wrap 반례만 보존한 것이다.
현재의 임의 INT32 정정 완료 증거 또는 짧은 L의 채택 권고가 아니다.
