# Checksum lane 연구: 전체 입력·scale 지원

2026-11-15 사용자 확정: **59 DATA + 5 CHECK에서 모든 INT8 입력과 UINT8 scale 값에 대해 동작해야 한다.**
[최신 요구사항](../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)을 우선한다.

입력 범위, 특정 scale 패턴, 공약수, trace별 packing 성공을 요구하는 설계·인증 코드와 결과를 삭제했다.
이 폴더에 남은 연구는 전체 입력에서 CHECK 표현이 가능한 기준선과 그 한계다.

- [블록별 임의 scale와 전체 입력 요구](2026-11-15_block_varying_scales_4_5_lanes.md)
- [Modulo 원리와 59+5 범용 입력 기준선](2026-11-15_modulo_uint8_scale_4_5_lanes.md)
- [일반 exact3+modulo 참조 코드](scripts/heterogeneous_scale_hybrid.py), [기존 결과](results/heterogeneous_scale_hybrid_results.json)
- [전체 범위 계수·one-limb 비교](scripts/four_lane_coefficients.py), [기존 결과](results/2026-11-15_four_lane_coefficients.json)
- [기존 modulus 산술 비교](scripts/five_lane_verification.py), [기존 결과](results/2026-11-15_five_lane_verification.json)
- [유지한 원본 실행 manifest](results/2026-11-15_manifest.json)

후자의 계수/bit 산술 비교는 역사적 근거이며 N-bit 목표로 연구를 되돌리는 권고가 아니다.
Python 참조 구현은 정상 정수 산술을 가정한다. 전체 입력에서 긴 L의 정상 ACC32 wrap을 해결한 native 구현으로 해석하지 않는다.
기존 결과 수치는 재실행 성능이나 실제 모델 성공률이 아니다.
