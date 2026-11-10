# EXP-20261110-01 — PuM DEC g=4, L=1·2의 MAJ·AAP·MOV·W 저장 오류

**2026-11-10 사용자 중단: CANCELLED_BY_USER.** g8 정상 완료 뒤 자동 시작한 본 run은 사용자 지시로 종료했다. 완료 판정된4,512회/564chunk와 미완료63chunk의 부분 증거를 보존했다. 후속 실행 관리 PID3790325 및 campaign4099938의 소유 process group을 PID/start tick으로 확인해 종료했고, 살아 있는 PuM 실험 프로세스0개를 확인했다. 자동 재시도·재개는 없다. [중단 기록](execution_artifacts/USER_CANCELLATION_20261110.json). 아래 QUEUED/NOT_STARTED는 이전 시점 기록이다.


2026-11-10 01:02 KST · **USER_APPROVED / QUEUED_AFTER_G8**

사용자 지시로 구현·빌드·작은 독립 전파 및 기존 MAJ 재현/보고 검증을 완료하고,
기존 g8의 정상 종료 뒤 딱 한 번 이어서 실행하는 대기 프로세스를 시작했다.
PID3790325/start1999460451, 확인 상태 `WAITING_G8`. g8의 DONE·최종 감사·소스
해시를 확인한 뒤 실제 입력 검증/대조60개를 수행하고, 통과하면 본40000조건을
시작한다. 아직 본 표본은 시작하지 않았다. [실행·재현·정확한 기능 모델 범위](EXECUTION.md).
`config.json`의 NOT_STARTED는 원래 GitHub 요청의 상태로 보존한다.

기존 MAJ3 오류 실험에 AAP, LC-MOV, GB-MOV와 최초 W 저장 오류를 함께 넣는다. 실제 OPT 입력에서 L=1과 L=2의 최종 상대 L2 오차 및 검사·정정 부담을 비교한다. [고정 설정](config.json)과 [기존 실제 OPT L1/L2 실험](../2026-11-05_dec_g4_L1_L2_random_real/README.md)을 사용한다.

## 고정 설정

| 항목 | 설정 |
|---|---|
| Workload | 실제 SmoothQuant W8A8 OPT-6.7B decode의 signed INT8 4096×4096 GEMV. 기존 [고정 W/x 10쌍](../2026-11-05_real_decode_dec_g4_mc/planning/input_manifest.json)과 clean gold를 재사용 |
| 보호 | compact DEC g=4, DATA 4개와 CHECK 4개, 최대 두 심볼 정정. 호스트에서 clean W로 R=KW를 정확히 계산하고 넓은 CHECK 계수를 유지 |
| 배치 | 기존 MAT16, 512열/MAT, 128항/MAT, 256항/타일. PuM 내부에서 완성곱과 전체 reduction을 수행 |
| 검사 | L=1은 완성곱 직후, L=2는 인접한 두 완성곱의 합 직후 첫 검사. 양쪽 모두 모든 상위 병합과 root를 검사 |
| 정책 | M0 DATA-only, M1 보호 배치에서 정정 OFF, P0 DEC. 정확 정수 T=0, 정상 외부 정정기와 원자적 feedback, 재시도 0회 |
| 표본 | 실제 입력 10쌍 × L 2개 × 2,000회 = **혼합 오류 40,000개 입력쌍·L·반복 조합**. 같은 입력쌍·반복 번호의 20,000개 기본 draw를 두 L과 정책에 공유 |

## 주입 계약

| 오류원 | 확률과 단위 | 상태 변경 |
|---|---|---|
| 최초 W 저장 | **1e−9 / 저장 비트** | 시행 시작 때 W의 실제 INT8 저장 비트에 한 번 XOR mask를 적용한다. 손상된 W는 그 시행의 모든 읽기에서 유지한다. x와 사전 계산된 R의 초기 저장은 정상으로 둔다. |
| MAJ3 | **1.7e−6 / 논리 결과 비트** | 현재 operand에서 구한 MAJ 결과를 뒤집고, 같은 sense 결과를 받는 destructive 갱신 행에 일관되게 반영한다. |
| AAP | **1e−10 / 복사 목적지 비트** | 현재 source의 값을 복사한 뒤 목적지 비트를 뒤집는다. 원본은 보존하고 목적지의 오류는 다음 읽기 또는 overwrite까지 상태에 남긴다. |
| LC-MOV | **1e−10 / 이동 목적지 비트** | MAT 내부 이동 완료 시 실제 목적지 비트를 뒤집는다. |
| GB-MOV | **1e−10 / 이동 목적지 비트** | MAT 간 이동 완료 시 실제 목적지 비트를 뒤집는다. |

저장 오류 노출은 W의 4096×4096×8 = 134,217,728비트/GEMV다. 기대 반전 수는 0.134217728이며 적어도 한 비트가 반전될 모델 확률은 약 12.5600%다. 시행 간에는 독립적으로 새 위치를 뽑는다. 영구 고장과 실행 중 retention·read-disturb는 이 실험의 주입 범위 밖이다. x·R의 초기 저장을 정상으로 두어도, 그 값을 계산 중에 복사하거나 옮기는 AAP·MOV에는 해당 연산 오류를 적용한다.

각 물리 실행 이벤트를 MAJ 결과, AAP 복사, LC-MOV, GB-MOV로 분해해 해당 노출을 한 번씩 센다. 합쳐진 MAJ+copy 시퀀스에서는 MAJ 결과를 한 번 만든 뒤 실제로 그 결과를 복사하는 목적지만 AAP 노출로 센다. 동일 MOV의 ACT/RD/WR/PRE 단계에 AAP나 MOV 오류를 다시 뽑지 않는다. AAP로 실행한 상수 초기화와 scratch 준비는 실제 복사 대상에 포함한다. 독립적인 INIT/NOT 및 정정기 capture/feedback에는 추가 오류를 주입하지 않는다. 마스크로 쓰지 않은 열은 노출에서 제외하고, 실행된 padding·scratch·CHECK는 실제 쓰기와 소비 관계에 따라 기록한다. 이 확률은 기능 MC 입력값이다.

## 구현 및 검증

1. [기존 C++ MC](../2026-11-05_dec_g4_L1_L2_random_real/README.md)의 고정 입력·정정기·보고를 재사용하고, [AP/AAP 기능 참조](../2026-11-03_gem5_cimd_mat16_gemv/src/piec_primitive.hpp)와 [MAT16 이동 매핑](../2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md#53-movement와-scheduling)으로 이벤트를 연결한다. 각 site에는 연산 ID, 종류, DATA/CHECK 역할, node, MAT·행·열 및 bit plane을 기록한다. AAP와 MOV 오류는 해당 위치에 반영한 뒤 후속 연산을 실행한다.
2. 실제 입력과 clean R/gold의 해시를 검증하고 모든 확률 0에서 gold와 bit-exact 일치를 확인한다. 정상 DEC의 검사 호출 기대값은 GEMV당 L=1에서 **8,387,584**, L=2에서 **4,193,280**이다. 이 수치는 논리 검사 횟수이며 물리 명령 개수가 아니다.
3. 작은 타일에서 W bit flip의 지속성, x/R 초기 상태 보존, AAP 목적지 오류가 다음 MAJ로 전파되는 경우, LC/GB 목적지 오류가 부모 ADD로 전파되는 경우를 각기 고정 주입해 참조 상태와 대조한다. 합쳐진 MAJ+copy에서 MAJ 결과가 한 번만 주입되는지 확인한다. 정정 후 부모는 commit된 tuple을 읽는다. DUE 또는 표현 불가 후보는 전체 원래 DATA+CHECK tuple을 사용한다.
4. 같은 입력쌍·반복 번호는 W overlay를 L 및 정책 간에 공유한다. MAJ/AAP/LC/GB는 분리된 seed stream을 사용하고, 서로 대응하는 것으로 검증한 공통 연산 site만 정책·L 간에 pair한다. 64비트 이상의 노출 카운터를 사용한다. 희소 주입은 종류별 노출에서 이항 개수를 뽑아 서로 다른 위치를 균등 추출하거나 동치인 Bernoulli 표본을 사용한다. 임의로 큰 오류 개수를 자르지 않는다.
5. 비교군은 기존 MAJ-only 조건이다. 새 주입기를 0으로 했을 때 기존과 **같은 MAJ site와 결과**가 재현되면 완료된 MAJ-only 결과를 재사용한다. site나 마이크로프로그램이 다르면 새 엔진에서 동일 입력·공통 MAJ draw로 MAJ-only 기준군을 함께 계산한다. 이때 기준군은 같은 L=1·2의 paired 참조 40,000개 조합이며 독립 표본 수에 합치지 않는다. 합성 검증과 실제 입력 gate는 본 통계와 구분한다.

## 결과와 실행 인계

- 최종 DATA는 clean W/x의 exact gold와 비교한다. 입력쌍·L·정책·오류 프로필별 평균 상대 L2, 평균 NMSE, 상대 L2 1%·2%·3% 이내 비율, exact 및 DUE를 기록한다. DUE raw가 포함된 전체 평균과 DUE가 없었던 시행의 조건부 평균을 구분한다. 오정정은 clean 참조와의 checkpoint 비교에서 별도 집계한다.
- 오류원별 실제 노출·반전 수, 검사·정정·피드백 횟수와 표본 분모를 남긴다. 동일 draw를 사용한 정책과 두 L은 paired 결과로 기록한다. 실행기, build/config/input/seed 해시, 검증·완료 receipt, CSV를 [실행 출력 경로](../runs/README.md) 아래 새 `EXP-20261110-01_pum_dec_g4_L1_L2_mixed_faults/`에 기록한다.
- 실제 입력과 오류 주입 gate를 통과하면 Linux 서버에서 본 표본을 실행할 수 있다. 기존 단일 스레드 worker와 디스크 보호를 적용하고 전체·단계 시간 상한은 두지 않는다. 이번 상태는 실험 인계이며 결과 판정에는 실행 receipt와 독립 검증을 사용한다.
