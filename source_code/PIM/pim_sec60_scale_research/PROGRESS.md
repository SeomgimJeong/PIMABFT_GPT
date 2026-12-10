# 연구 방향 정리

## 2026-11-15 — 사용자 요청에 따른 입력 제한 연구 삭제

사용자 지시: “모든 Input,scale값에 대해 동작하도록 해야해. github에 그런 방향 연구가 있다면 지워줘.”

59+5의 전체 INT8 입력·UINT8 scale 지원을 현재 요구사항으로 기록했다.
조건부 exact packing, 작은 weight/유효 weight, 특정 scale 배제, 공약수·분리 구조,
출력 정규화, 특정 trace의 scale-fault 인증과 그 상관관계/공유 remainder 압축 연구의
소스·결과·독립 감사 및 활성 권고를 제거했다.

범용 exact3+modulo 입력 표현, 전체 범위 후보 검사, 정상/오류 wrap의 일반 반례는 유지했다.
특정 입력의 통과 여부를 지원의 전제로 삼지 않는 참조 코드는 유지했다.
혼합 문서는 조건부 설계 부분을 제거하고 요구사항과 일반 한계만 남겼다.

[확정 요구사항](../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md).
이는 연구 방향 삭제이며 새 full-correction 설계나 native 검증 완료를 뜻하지 않는다.
이전 commit의 보존 이력은 변경하지 않았다.
