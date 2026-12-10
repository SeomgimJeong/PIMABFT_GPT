# PIM checksum 연구: 모든 입력·scale 지원

2026-11-15 사용자 지시로 입력 제한 및 scale 구조에 의존하는 연구를 제거했다.
디렉터리의 과거 sec60 명칭과 관계없이 현재 목표는 **59 DATA + 5 CHECK**다.
[확정 요구사항](../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)을 먼저 읽는다.

## 현재 목표

모든 signed INT8 W/x와 UINT8 scale, 허용되는 block별 임의 scale 조합에서 동작해야 한다.
한 INT32 출력의 임의 손상 정정이 목표이며, 불가피한 modulo 배수 예외는 명시적으로 DUE 처리한다.
최대 N-bit 보장이나 작은 L, 입력별 통과 인증으로 목표를 대체하지 않는다.
조건부 packing, magnitude bound, 특정 scale 제외, 공약수/정규화/상관관계 인증은 후속 연구 경로가 아니다.

## 보존할 설계 후보 — joint exact+mod p281581

사용자가 정상 DATA overflow를 분석에서 제외하고 후보 하나로 보존하도록 승인했다.
[59+5 공동 표현 p281581](joint_exact_mod_p281581/README.md)은 모든 INT8 W/x·UINT8 scale에 대한 CHECK packing과 단일 DATA의 p 비배수 오류 정정을 보장하고, 배수는 기본 DUE로 처리한다.
4 CHECK 비교는 60+4 p1069, 59+4 p1097이다. L4096 산술 검증 PASS; 입력 선별, 추가 PIM MAC pass, retry 없음.
[디코딩 비용](joint_exact_mod_p281581/DECODER_COMPARISON.md)은 분리형과의 구조 비교이며 RTL/PPA는 미측정이다.
**후보 보존이며 최종 설계 채택이나 native overflow 해결을 뜻하지 않는다.**

## 유지한 범용 입력 근거

- [Modulo 기준선과 한계](modular/README.md): exact3+mod2의 전체 입력 CHECK packing과 배수 예외.
- [일반 범위에 의한 후보 검사](pruning/range_pruning_bounds.md): 입력을 거부하지 않고 DATA/CHECK 가설을 함께 검사하는 안전 조건.
- [기존 4-lane 범위 비교](frontier/README.md): 전체 입력 범위의 과거 분석이며 현재의 full-INT32 목표를 달성한 결과가 아니다.
- [p251 최종 출력 경계](modular/p251_l8_range_certificate.md), [중간 ACC와 wrap 반례](modular/acc_update_timing_certificate.md): 일반 입력에서의 과거 제한적 정리/반례. 짧은 L 또는 N-bit 연구를 재개하라는 권고가 아니다.
- [범용 4/5-lane 참조 코드](../../../10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py): 실제 입력값의 크기/scale 패턴으로 입장을 제한하지 않는 exact3+modulo 경로. 정상 산술 모델의 한계는 별도다.
- [정리 기록](PROGRESS.md).

## 다음 연구 우선순위

1. 모든 입력·scale를 받는 59+5에서 임의 INT32 정정의 가능 범위와 불가피한 배수 예외를 증명한다.
2. 긴 L에서 정상 overflow/wrap/rounding/saturation을 모든 합법 입력에 대해 처리하는 산술 계약을 확인한다.
3. CHECK 손상을 포함한 오정정 방지와 실제 decoder/전송 비용을 평가한다.
4. 입력별 certificate 성공률이나 특정 합성 trace 인증을 진전의 주 지표로 삼지 않는다.

전체 입력 CHECK packing은 달성했지만 긴 L의 native 정상 산술과 예외 없는 full correction은 OPEN이다.
시간별 연구는 이 최신 요구사항을 적용한다. 예약 시각/활성화 상태는 이번 변경에서 수정하지 않았다.
