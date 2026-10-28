# VSC 후속 작업: 출력 심볼 확률과 native C2M 분리

2026-10-28 사용자 요청의 분석·기록은 이 패키지에서 완료했다. 아래는 **구현 준비 명세**다. 새 heavy/native campaign은 이 문서만으로 실행 완료나 자동 실행 승인으로 표시하지 않는다. 기존 APPROVED EXP27-02/03/04의 범위를 존중하며, 이번에 명시적으로 요청된 native C2M 무보호→XOR 보호 분석을 별도 이름으로 유지한다. 기존 EXP28-01 proposal의 승인 상태를 바꾸지 않는다.

## 0. 먼저 재현할 것

README의 네 명령으로 분석 산출물을 재생성하고 diff한다. `results/independent_validation.json`의 검증 범위는 산술 및 작은 Boolean 모델이다. physical/native PASS로 승격하지 않는다. 분석용 C2M의 checkpoint window가 uninterrupted virtual schedule를 나눈 값임을 확인한다.

실험 arm 이름을 반드시 구분한다.

| arm | 의미 |
|---|---|
| MIMDRAM_RAW | MIMDRAM/SIMDRAM arithmetic µprogram, PIEC 없음 |
| C2M_NATIVE_RAW | Johnson/high-radix counting 그 자체, XOR/ECC/FR/retry 없음 |
| MIMDRAM_PIEC_SEC/DEC/TEC/QEC | 같은 MIM 산술에 output-symbol 코드와 중간 정정 |
| C2M_NATIVE_XOR_ECC | native counting에 논문의 XOR wrapper와 row ECC, 실제 검출·재실행 |
| MIMDRAM_C2M_ECC_ADAPTED | 기존 same-engine 보호법 adapter; native counting과 별도 |

기존 C2M+PIEC 실행 제외 결정은 보존한다. 이 분석의 C2M에 대한 이상적 output-code forecast는 정책 민감도 계산이며 실제 새 C2M+PIEC campaign 채택을 뜻하지 않는다.

## 1. 정상 실행 trace와 비용

- W[M,N], x[N], 출력M을 명시한다. 초기 smoke는 UINT8, M8/N2→M8/N16, 전체 분석 예시는 M256/N64. random과 all-W255/x1 입력을 별도 기록한다. 최종 차원은 실제 row/capacity gate에 따라 확정한다.
- 같은 정답 산술, overflow/zero extension, signedness 및 bit width를 고정한다. 8×8→16 full product를 검증한다.
- MIM 곱셈: 663 rowops/232 MAJ. a-bit add:8a+1 rowops/3a MAJ. 이는 공식 code template의 수치이고 새 구현의 실제 trace와 대조해야 한다.
- C2M은 digit radix/width, mask bit slices, scaled x, zero digit skip, IARM/deferred overflow, host-dependent branch, pending state를 구현한다. 모든 prefix의 value decode를 독립 정수 oracle과 비교한다.
- J1001에17/42를 곱해 native 완결 비용으로 끝내지 않는다. physical µprogram lowering, k-ary optimization, carry mask generation, all-active/unused column, init, flush, conversion, readout을 기록한다.
- AAP/AP 이름만으로 MAJ 여부를 판정하지 않는다. 실제 source/destination address group과 sensing 동작을 해석한다. 한 command에서 B bitlines가 동작하면 B개의 declared fault sites다.
- MAT512 columns/1024 rows를 사용한다면 data/check 비트폭과 전체 bitplanes, scratch, tiling, LC/GB movements 및 동시성까지 검사한다. old source cache/build cap을 무단 확대하지 않는다.

## 2. 오류 모델을 섞지 말 것

Primary scalar point p=9.2e-5, sensitivity p=0,1e-6,1e-5,9.2e-5,1e-4. 추가 sweep은 bounded pilot 결과로 필요한 점만 선택한다.

- Uniform-all-rowops: 한 AAP/AP 결과의 bitline별 오류. 복사와 MAJ-bearing AAP를 이중 계수하지 않는다. 합성 모델임을 명시한다.
- Uniform-MAJ-only: MAJ sense 결과 한 번을 뒤집고, 파괴적 연산이 덮어쓰는 모든 참여 cells에 같은 faulty sense 값을 일관되게 기록한다. 뒤 단계가 실제 손상 상태를 읽도록 한다.
- Paper-pattern: MAJ000/111 p_rare와 나머지 p를 별도로 설정. p_rare=0 극한과1e-20 가정을 명시한다. uniform 결과와 pooling 금지.
- PuDGhost의 상관/입력 의존 모델은 후속 sensitivity이며, 논문 평균 p 하나로 joint law를 복원했다고 주장하지 않는다. 공유 주소·제어 fault 등 기존 범위 밖 고장을 새 주입 대상으로 자동 확대하지 않는다.

## 3. output 단위 정정과 정상 상태 복원

- group g=4/8 우선,16/32는 decoder/cost gate 후. t=1/2/3/4와 r≥2t. 데이터와 checksum에 모두 오류를 넣는다.
- R=CW는 정상 원본에서 생성한다. 정상 prefix에서 z=Cy가 정확히 성립해야 한다. H=[C|-I]의 필요한 minor/거리 및 실제 decoder를 검증한다. 임의 계수 r개를 MDS로 간주하지 않는다.
- Oracle가 관측한 Q≤t로 정정 성공을 판정하지 않는다. decoder가 실제 관측값으로 위치/크기를 찾고, 독립 gold는 사후 채점에만 쓴다.
- 정정 반경 밖은 실제 E/D/S로 기록한다. 같은 syndrome 재검사만으로 안전 승인했다고 하지 않는다. no-retry PIEC 정책은 유지한다.
- L은 완전한 입력 항 또는 수학적으로 검증된 partial-contribution 경계다. 명령10% 위치를 numeric checkpoint로 대체하지 않는다.
- 정정 후 data/check accumulator, future-consumed carry/scratch, writeback을 복구한다. C2M은 pending overflow와 host virtual state를 포함한다. reset으로 schedule가 바뀌면 실제 후속 count를 재측정한다.
- N0 fixed fault strata와 adaptive state/retry trace를 구분한다. 동적 XOR recovery는 direct MC 또는 정확한 adaptive state enumeration을 사용한다. 큰 미해결 tail을 성공으로 채우지 않는다.

## 4. XOR-ECC 별도 단계

무보호 native C2M 정상 결과와 fault propagation이 먼저 통과해야 한다. 그 뒤 actual encoded data+parity rows, nonlinear parity lifecycle, FR check, checkpoint rollback, retry limit를 구현한다. 복사/NOT/검사용 row도 선택한 모델에 맞게 faultable하게 한다. 기존 adapter 구현은 참고이며 native 검증을 대신하지 않는다.

필수 반례: AND input00에서 IR_AND만 flip, IR_OR=0이면 FR=0으로 오류가 가려진다. OR input11도 대칭이다. Uniform 모델에서는 반드시 이 first-order escape를 재현한다. Paper-pattern에서는 homogeneous faults를 rare로 분류했을 때의 차이를 보여준다. 이 반례는 보호법이 모든 모델에서 무효라는 뜻이 아니라 모델 의존성을 검증하는 negative control이다.

XOR toy의 per-wrapper m과 논문의 total FR checks/µprogram count를 구분한다. scalar residual을 native MAJ 총수에 곱해 전체 GEMV 잔류 오류율로 대체하지 않는다. row code의 multi-bit alias/SDC, parity faults, detected retry와 exhausted DUE를 측정한다.

## 5. 반드시 내보낼 결과

- `normal_trace_counts.csv`: engine/input/frontier/operation/width/active-bitline/event-ID 및 no-ECC 여부.
- `output_error_histogram.csv`: frontier별 E_data,E_check, bit-error count, injected fault count를 별도 필드로 저장.
- `checkpoint_outcomes.csv`: 정상/오류 유무, 실제 decoder 결과, 정정 후 numeric/codeword/live state, E/D/S, 비용.
- `whole_gemv_summary.csv`: output당 오류율, 모든M 출력 exact 성공, 조건부 data correction, checksum-only correction, DUE/SDC, retry 별 분모·CI.
- `xor_ecc_summary.csv`: uniform/paper-pattern 분리, retry별 실제 event count, wrong-accept, retry exhaustion 및 평균/tail 시간.
- `packing_cost.csv`: g,r,L과 실제 data/check width, MAT/row/column footprint, serial steps, verification/readout/decode/writeback/flush.
- 입력/코드/명령/환경/seed/trial count/hash, 고정 sample 정책, CI와 rare SDC 상한을 보존한다.

성공 기준은 preset target(99/99.9/99.99%)을 **전체 GEMV exact-no-retry**와 **그룹·checkpoint**에 각각 적용한다. 두 분모를 혼동하지 않는다. 적합 구성이 없으면 infeasible-in-declared-grid로 보고한다. 이것은 물리적 불가능성 증명이 아니다.

현재 문서와 analytical results는 바로 검토할 수 있다. native 기능·오류 주입·throughput·hardware 측정 결과는 아직 없다.
