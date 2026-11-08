# EXP-20261108-01 실행 결과

**PASS_SCOPED_PROJECTION / 실측 원인 비용은 PARTIAL·UNIDENTIFIABLE.** 완료 L4 M0/M1/CHECK의 저장 증거와 동결 원본 source로 감사했다. 별도 구현이나 성능 향상을 선택하지 않았다.

최종 run: [audit_20261108T085456_717951Z](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/decision_and_missing_fields.md). [검증](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/validation.json), [독립 artifact 검증](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/independent_validation.json), [원본 binding](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/source_input_ELF_ROI_bindings.json), [단위별 ledger](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/mode_roi_counter_ledger.csv), [정확히 빠진 필드](../runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/missing_granularity.json).

| 항목 | 결과와 해석 |
|---|---|
| Whole ROI M0 / M1 / CHECK | 260.218706472 / 627.53815179275 / 694.016676526초 |
| M1−M0 / CHECK−M1 | 367.31944532075 / 66.47852473325초. 분리된 stage 서비스 시간이 아니다. |
| 공정한 baseline | M0도 16 MAT 전체와 32출력/bundle의 작업을 모두 유지한다. 보호 모드는 16출력/bundle다. |
| 저장 증거 | 첫 post-reset ROI 선택·정확 ticks, ELF 2개, 동결 source 50개, final DRAIN snapshot PASS. 원래 driver는 logging 변경 전 보존 사본으로 exact SHA를 연결했다. |
| Static 범위 | 첫 출력 16개·첫 256항 tile, 787명령·14 ordered AP/AAP template·508 checkpoint·7 wave. 실제 timeline 재구성이 아니다. |
| 정적 일관성 | 779개 pinned output write 검사의 충돌 0, 전체 native AP/AAP count를 모든 output bundle을 포함한 tree 수식과 대조해 일치했다. |
| 정확 controls | 90 interleaving × 64 semantic flip mask = 5,760개 raw-state 동일. fault-law·service·Q/ACK·17/Q16 순환대기·stale epoch/child 반례도 PASS. 모두 결정적 MODEL이다. |
| Width context | MAT별 8/10/11-bit 함수와 full tuple/epoch ACK를 유지하는 조건부 후보다. 실제 engine 수·C/A·bank·IO·context/join 비용은 OPEN이다. |
| Capture 후보 | 첫 2 tuple의 202개 별도 64B read에서 119개 unique symbolic 주소를 확인했다. 83개 반복 read의 조건부 기회이며, 실제 이득이 아니다. |
| 추가 자원 | 위 2 tuple은 Q16 중 2 credit·payload 80B다. 전체 burst union을 cache하는 구현이라면 별도 7,616B와 tags/packing/ports가 필요하다. |
| 미확정 | 실제 물리 주소·명령/자원/의존 구간·동적 version·setup/packing/wait/feedback 비용과 실제 OPT 품질/합성 healthy timing 연결은 UNIDENTIFIABLE이다. |
| 실행 자원 | CPU62 단일 worker/thread, CPU63 예약, 2.01초, peak own RSS 448,307,200B, output 528,515B, free 약 226.71GiB. 전체/stage/RAM/AS 상한 없음. |

승인된 정리에서 해당 세 완료 case의 native_debug.log가 삭제됐음을 cleanup plan/receipt와 연결했다. 크기와 head/tail sample SHA는 주소·시간 ledger를 복원하지 못한다. 저장된 가상 workspace 주소를 실제 물리 주소로 취급하지 않는다. 임의의 외부 archive 전체를 검색했다고 주장하지 않는다.

새 MC·fault draw·native/gem5·build·producer replay·W@x/K@W·full array 검증·live polling·source 변경은 모두 0이다. 입력 배열을 새로 읽지 않고 원래 manifest와 11월 7일 독립 검증 receipt를 재사용했다. 같은 날 앞선 `audit_20261108T084833_391038Z`와 `audit_20261108T085130_606042Z`는 개발 중 수행한 작은 정적 check로 보존한다. 위 최종 run은 실행된 negative-progress 모델·독립 검증·감사 스크립트 SHA와 even/odd MAT별 global term interval·semantic fault-ID 좌표를 모두 포함한 완료 결과다. 자동 retry/resume은 없었다.

재현은 [README](README.md)와 최종 run의 `reproduction.sh`를 따른다. 최종 `OUTPUT_HASHES.json` SHA256은 `08fc93cfade4fbab8bcb7c02721d016e27504ffe85ad3c1c0cf026e12eb36af2`이며, 포함된 20개 출력의 저장 SHA 검증도 PASS다.
