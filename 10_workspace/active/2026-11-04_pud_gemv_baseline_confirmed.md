# PuD ABFT GEMV 기준 구조 확정 — 2026-11-04

- 상태: **CONFIRMED — 연구·평가 기준 구조**
- 결정 근거: 사용자가 아래 구조를 재확인하고 이 정리를 GitHub에 저장하도록 요청함.
- 적용 범위: PIEC의 PuD GEMV 및 DEC 기본 평가. 수치 품질·성능 보장이나 최종 물리 매핑의 입증과 구분한다.

## 1. 사용자 확인 내용

> PuD에서 ABFT 적용은 4K² 기준 g=4, L=4·8·12로 하고, MIMDRAM 기반 GEMV를 트리 구조로 수행한다. MAT을 DATA와 CHECK용으로 나누어 병렬 연산하며, 출력 묶음씩 순차적으로 처리한다.

이 구조를 앞으로의 기본 연구·평가 기준으로 기록한다. 기존 [DEC 기본 평가군 결정](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md)에 MAT 분할·트리 reduction·출력 묶음 실행 원칙을 함께 명시한 것이다.

## 2. 확정한 기준

| 항목 | 현재 기준 |
|---|---|
| Workload | W는4096×4096, x는4096×1, y는4096×1인 GEMV |
| 입력·산술 | W와 x는 signed INT8. CHECK source와 부분합은 필요한 더 넓은 정수 폭을 사용 |
| ABFT | DEC, g=4: 그룹당 DATA 출력4개와 CHECK4개 |
| 기본 평가군 | L∈{4,8,12}. 세 설정을 비교하며 단일 최적 설정이 입증된 것은 아님 |
| PuD 구조 | MIMDRAM식 MAT 제어·이동을 기반으로 완성된 정수 곱과 전체 reduction을 PuD 내부에서 수행 |
| Reduction | 부분합을 트리 구조로 합침. MAT 내부, MAT 간, 시간 타일 간 병합도 전체 실행에 포함 |
| MAT 분할 | 서로 다른 MAT 집합에 DATA와 CHECK를 배치하여 병렬 진행 |
| 출력 처리 | 현재 출력 묶음의 전체4096항 계산·검사·반영과 최종 결과 확정을 끝낸 뒤 다음 출력 묶음으로 진행 |
| CHECK 준비 | 호스트가 정상 exact 전처리로 R=KW를 준비. 실행 중 CHECK의 곱·누산은 PuD가 수행 |
| 검사·정정 | 별도 공유 검사·정정 회로가 tuple을 처리하고, 정정 결과를 MAT에 반영한 뒤 그 값을 사용하는 부모 ADD 진행 |
| 복구 정책 | 정확 정수 T=0, no retry. DUE 또는 표현 불가 정정 후보는 전체 raw DATA+CHECK tuple 유지 |

g는 **그룹당 DATA 출력 수**이며 MAT 수가 아니다. 따라서 g=4가 MAT4개를 뜻하지 않는다. CHECK는 별도의 PuD 연산 결과이고, 오류가 있는 DATA 부분합으로부터 검사 때마다 정상값을 다시 생성하는 방식이 아니다.

## 3. L과 상위 노드 검사의 의미

L은 첫 검사까지 합치는 **완성된 scalar product의 항 수**다. 입력 bit별 검사 간격이나 물리 MAT/tile 크기와 구분한다.

L항 부분합을 처음 검사한 뒤, 그 결과를 사용하는 모든 상위 트리 병합과 최종 root도 검사한다. 첫 L항만 검사하고 이후를 무보호 누산하는 경로는 현재 기준이 아니다.

DATA와 CHECK는 같은 k 구간·같은 논리 노드에 대응해야 한다. 부모 ADD는 필요한 자식 tuple이 PASS/raw DUE/정정 후 상태로 commit된 뒤 실행한다. full-tuple 정정과 CHECK의 다른 그룹 열 보존을 포함한 feedback 비용을 반영한다.

## 4. 아직 구체적인 구현안인 항목

| 항목 | 상태 |
|---|---|
| 총 MAT 수·DATA/CHECK MAT 비율·출력 묶음 크기 | 물리 매핑과 성능 검증에 따라 정할 구현 파라미터 |
| MAT16·출력16개씩·128항/MAT·256항 타일 | 현재 첫 구현·평가에 사용한 구체적인 매핑안. 일반 설계의 유일한 최종 값으로 확정하지 않음 |
| L12의120항/MAT·240항 타일 | 경계 처리를 위한 실행용 제안. 내부12항 트리·상위 병합·마지막 짧은 구간과 산술 폭을 별도로 검증 |
| 정상 검사 lane 수·alarm engine 수·큐 깊이·검사기 위치 | 실제 병목과 회로/전송 비용으로 비교할 구현 파라미터. 공유 정정 원칙과 자원 개수의 확정을 구분 |
| 동시 실행의 실제 범위 | 비트폭별 µProgram, MAT 명령 범위, engine·버스·행 자원과 검사 대기를 반영해 검증 |
| 품질 성공률·추가 지연·달성 MHz·물리 면적 | 실제 구성별 증거와 측정 범위로 판단 |

DATA/CHECK의 병렬 배치는 모든 역할의 완성곱이 한 명령 또는 같은 cycle에 끝난다는 뜻이 아니다. 서로 다른 폭의 명령과 유한 자원 경합을 성능 모델에 반영한다.

L12는 기존 power-of-two 트리의 L 숫자만 바꾸지 않는다. 논리 구간과 graph hash, partial-sum 저장 폭, fault 이후 값의 표현 범위를 명시하고 기존 L4/L8 결과와 구분한다.

## 5. 실행 상태와 저장 범위

이번 변경은 위 기준 구조의 기록이다. 새 시뮬레이션·Monte Carlo·합성·서버 프로세스·scheduler를 시작하거나 진행 중인 실행의 source/config/표본을 수정하지 않는다.

현재 gem5 실행·실패·재검증 상태는 [CURRENT](../CURRENT.md), 해당 run manifest와 receipt를 따른다. 이전 인계의 NOT_STARTED 문구를 현재 실행 상태로 재사용하지 않는다. 구체적인 실행 설정을 변경하려면 새로운 run/config와 provenance로 구분한다.

## 관련 문서

- [기존 MAT16 전체 GEMV 논의](2026-11-03_mat16_gemv_gem5_cimd_handoff.md)
- [gem5-CIMD VSC 실행 지시](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md)
- [Capture·정정·feedback 계약](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md)
- [현재 작업 인계](../CURRENT.md)
