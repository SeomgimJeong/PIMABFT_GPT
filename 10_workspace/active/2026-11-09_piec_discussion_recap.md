# PIEC 연구 논의 및 실험 인계 — 2026-11-09 KST

이 문서는 현재 대화와 확인 가능한 PIEC 이전 대화, 저장소의 결정·실험 기록을 주제별로 정리한다. 프로젝트 전체 대화 원문의 열람이나 전사본의 완전성은 확인되지 않았다. 수치의 전체 구성과 재현 자료는 각 실험 보고서에서 확인한다.

## 연구 방향과 설계 결정

- PIEC는 GEMV의 DATA와 별도 checksum 연산을 비교해 연산 오류를 검출·정정하는 ABFT 연구다. 초기 FP8/고정밀 checksum 및 두 검사식 안은 연구 이력이다. 현재 완료된 PIM·PuM 실험은 signed INT8 GEMV를 중심으로 한다.
- 초기 PIM 범위는 저장된 W/R의 raw cell 오류와 MAC/datapath 오류다. 공통 입력 x 오류는 DATA와 CHECK에 일관되게 전파될 수 있어 별도 보호 경계로 둔다. RowHammer와 주소/제어 오류는 초기 범위에서 제외했다. 아래 PIM 혼합 오류 실험은 고정 MAC lane 고장과 ACC32 일시 오류의 조합이다. 저장 cell sweep은 별도의 후속 검토다.
- PIM의 검증 구성은 그룹당 3개의 논리 checksum을 사용하는 SECDED다. 한 물리 lane 고장을 정정하려면 같은 그룹의 오염 역할이 하나 이하여야 하고, checksum 행렬의 rank, 실제 산술 폭과 상태 계약도 맞아야 한다. `g=61`은 기능 모델의 64 lane에 DATA 61개와 CHECK 3개를 채우는 최대 그룹 크기다. 같은 조건을 만족하는 더 작은 `g`도 단일 lane 고장을 정정할 수 있다. 4,096개 출력은 61개씩 67그룹과 마지막 실제 DATA 9개 그룹으로 나뉜다.
- PuM의 확정 DEC 기준은 DATA `g=4`, CHECK 4개다. PIM의 SECDED 3개와 PuM DEC 4개는 각각의 보호 강도에 해당한다.

[결정 이력과 모델 경계](../../RESEARCH_CONTEXT.md) · [PIM SECDED 정수 모델·폭·기능 검증·RTL](../../30_experiments/2026-11-04_pim_secded_study/README.md) · [PuM 확정 기준](2026-11-04_pud_gemv_baseline_confirmed.md)

## 이전 논의에서 이어진 항목

- 9월~10월 초에는 FP8/V-ABFT, 기존 MAC 재사용, 고정밀 checksum, 단일 허용 기준을 검토했다. 수치 정밀도와 FP에서의 bit-exact 복원 보장은 미확정이다.
- 10월 중순~하순에는 단일 물리 lane 재사용 범위를 추적하고 30+2, 32+2, 32+8 물리 배치를 비교했다. 이후 논리 검사식 3개를 PIM/PuM 공통 연구 기준으로 삼았고, 개별 DEC 등 추가 검사를 쓰는 구성은 코드별로 구분했다. R의 저장 계수 폭, accumulator 폭, syndrome 폭은 별개다. 독립 진단이 있을 때의 erasure 처리와 공통 모드 오류도 별도 검토 항목으로 남겼다.
- PuM 비교에서는 SIMDRAM을 기능 모델의 출발점으로 삼고 MIMDRAM의 MAT 제어·이동을 검토했다. Count2Multiply의 counting 및 XOR-ECC 검사는 비교군이다. MAJ 오류 전파, partial sum 단위의 보호, SEC/DEC/TEC/QEC와 공유 정정기 비용을 비교했다. 특정 코드·체크포인트의 우월성은 입력·오류 모델·비용 분모에 따라 판단한다.

[영구 lane 재사용](2026-10-22_single_lane_gemv_reuse.md) · [검사식과 산술 폭 논의](2026-10-23_checksum_precision_partial_verification.md) · [PuDGhost·MIMDRAM·C2M 오류 전파 비교](2026-10-28_pudghost_mimdram_c2m_ber.md)

## PIM 신뢰성 — 실제 OPT 입력과 SECDED 재시도

- 4,096×4,096 가중치 `W`와 길이 4,096 입력 `x`에는 OPT-6.7B decode의 6개 projection에서 추출한 signed INT8 데이터를 사용했다. 실험 grid는 `g ∈ {13, 29, 61}`, `L ∈ {64, 128, 256, 512, 1024, 2048, 4096}`이다. 여기서 `L`은 한 번에 누산하고 검사하는 내적 항의 개수다.
- `p_eff`는 **활성 MAC lane의 ACC32 업데이트 한 번당 각 비트에 주입하는 독립 일시 오류 확률**이다. B8은 INT8 곱 8개의 합을 ACC32에 한 번 반영한다. 업데이트 결과에 flip mask를 적용하며, 영구 stuck 비트가 있으면 그 값을 다시 강제한다. DATA와 CHECK가 같은 확률을 사용한다. 완료 sweep은 1e−12, 1e−11, 1e−10, 1e−9 네 점이다. 그보다 높은 p는 별도의 제안 sweep에 있다.
- H0는 고정 오류 없음이다. H1은 한 MAC lane에 고정한 다섯 가지 fault 함수다. 최초 실행과 재시도에서 영구 고장 종류·lane은 유지하고, 일시 오류만 새로 뽑는다. H0와 H1은 각 조건의 별도 결과로 집계한다.
- 최초 SECDED 검사에서 DUE인 **그룹과 L항 구간**만 리셋하고 다시 계산한다. 1차 후에도 DUE인 구간만 2차를 실행한다. 최대 2회는 그룹·구간당 한도이므로 최초 실행을 합쳐 최대 3번 계산한다. `L=4096`이면 그 그룹의 전체 내적을 다시 계산한다.
- DATA-only 무정정 M0와 SECDED 무재시도는 서로 다른 기준이다. M0는 checksum을 계산하지 않는다. SECDED 무재시도는 checksum 검사와 가능한 정정을 수행하고 재실행 없이 종료한다.
- **DUE 포함 L2**는 성공해 반환된 벡터와 최종 DUE로 거부된 진단용 벡터를 모두 포함한다. 최종 실패 구간에는 최초 실패 값이 남고, 먼저 성공한 다른 구간은 유지된다. **반환 결과만 L2**는 반환된 GEMV의 조건부 평균이다. 평균 상대 L2는 각 GEMV의 `||y_hat-y||₂ / ||y||₂`를 먼저 구한 뒤 가중 평균한다. DUE는 검출됐지만 정정되지 않은 오류이며, 잘못된 결과가 통과하는 SDC와 따로 집계한다.

### `g=61`, `L=4096`, `p_eff=10⁻⁹` 결과

모든 수치는 %. L2 열은 평균 상대 L2이며, 마지막 열은 GEMV당 최종 DUE 추정치다.

| 고정 오류 조건 | DATA-only L2 | 최대 1회 L2 · DUE 포함 | 최대 2회 L2 · DUE 포함 | 최대 2회 L2 · 반환 결과만 | 최대 2회 최종 DUE |
|---|---:|---:|---:|---:|---:|
| 없음 (H0) | 4,394.13 | 3.467e-6 | 2.172e-12 | 1.199e-24 | 1.235e-15 |
| 곱 결과 0 고정 (H1) | 4,404.68 | 4.72 | 0.0052783 | 1.132e-19 | 9.211e-6 |
| 곱 결과 부호 반전 (H1) | 4,415.29 | 4.71 | 0.0052271 | 1.475e-25 | 9.224e-6 |
| ACC32 최하위 비트 0 고정 (H1) | 4,395.23 | 4.76 | 0.0053177 | 6.576e-20 | 9.197e-6 |
| ACC32 최하위 비트 1 고정 (H1) | 4,395.23 | 4.84 | 0.005373 | 0 | 9.326e-6 |
| ACC32 부호 비트 1 고정 (H1) | 6,885,451.63 | 47.87 | 0.053291 | 4.012e-9 | 4.873e-6 |

부호 비트 stuck-at-1 모델은 32비트 wraparound를 적용한 후 부호 비트를 1로 고정한다. 리셋부터 적용한다. 일시 오류가 없을 때 해당 lane의 정상 출력이 0 이상이면 출력당 오차가 정확히 −2³¹이고, 음수 출력은 그대로다. 일시 오류가 0건인 2,000회에서도 M0 평균 상대 L2가 6,879,745.56%였다. 이 수치는 재양자화 전 정수 GEMV 출력에 대한 모델 결과다.

1·2회 캠페인은 동결한 최초 draw 48,000개를 재사용해 총 1,512개 집계 행을 완료하고 검증했다. `g=61`, `L=4096`, `p_eff=10⁻⁹`에서 최악 최종 DUE는 1회 0.008392382%에서 2회 9.32636e−6%로 내려갔다. 최악 추가 wave MAC 작업량은 원래 보호 연산 대비 0.1108729%에서 0.1109963%로 변했다. 각 지표는 독립적으로 최악 모드를 고른 값이다. 극소 추정치와 0은 유한 표본·이항 가중 기반 집계 결과다. 물리 BER, native latency, 실제 모델 정확도의 측정은 별도다.

[DATA-only 원본 CSV](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fe375c0f7381c4886228cbb5bcc1765ece2aab57/30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE/confirmation/report/summary.csv) · [0건 일시 오류 집계](../../30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE/confirmation/report/stratum_stats.csv#L362) · [L2 원본 CSV](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fe375c0f7381c4886228cbb5bcc1765ece2aab57/30_experiments/2026-11-09_pim_retry_l2_mc/results/campaign_20261109T141800_607816%2B0900/l2_errors.csv) · [DUE 원본 CSV](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fe375c0f7381c4886228cbb5bcc1765ece2aab57/30_experiments/2026-11-09_pim_retry_l2_mc/results/campaign_20261109T141800_607816%2B0900/error_rates.csv) · [재시도 보고서·비용·재현](../../30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md) · [PIM/PuM 오류 확률 문헌·후속 제안](../../30_experiments/2026-11-05_pim_error_probability_sweep/README.md)

## PuM/MIMDRAM — DATA-only, DATA+CHECK, MAT16

- 확정 기준은 DEC `g=4`, `L ∈ {4, 8, 12}`의 4K² INT8 GEMV다. 완성곱과 MAT 내부·MAT 간·타일 간 트리 reduction을 PuM 안에서 수행한다. `L`은 최초 검사 전 합치는 완성곱 항 수이며 이후 상위 병합과 root도 검사한다. 호스트는 정확한 `R=KW`를 준비하고 PuM이 CHECK를 계산한다. 별도 공유 검사·정정기가 tuple을 받아 필요한 정정을 반영한 다음 부모 연산이 진행된다. 이 PuM 기준의 복구 정책은 `T=0`, 재시도 없음, DUE 시 raw tuple 유지다.
- MAT16 구현에서 DATA-only는 전체 MAT에 DATA를 배치한다. 보호 모드는 DATA MAT와 CHECK MAT를 분리하고 같은 입력 구간의 부분합을 계산한 뒤 함께 검사한다. 대표 배치는 8 DATA MAT와 8 CHECK MAT이고, 처리하는 출력 묶음은 순차적으로 넘긴다. 산술과 이동을 분리해서 읽는다. MAJ는 bit-serial 산술의 논리 연산이고 AP/AAP는 실행에 사용하는 DRAM 연산 시퀀스다. LC/GB 이동은 MAT 사이의 부분합 전달에 사용된다.
- 품질 Monte Carlo는 논리 MAJ3 결과당 IID p=1.7e−6을 CS-1 참고 기준으로 사용한다. 정상 MOV와 전처리를 가정하는 현재 모델에 AP/AAP/MOV 각각의 별도 독립 실측 BER을 대입하는 계약은 확정되지 않았다. PuDGhost MAJ3의 Base 9.2e−5 및 민감도 값은 실험 조건과 단위를 구분한다.
- gem5 비교는 DATA-only(M0), DATA+CHECK 계산 후 검사 우회(M1), 정상 검사(CHECK_ONLY), 전체 정정 경로(P0)를 나눈다. L4/8/12의 4K² 네 모드가 완료됐고, 11월 9일 14:58 KST 기록상 L2 CHECK/P0도 PASS, L1 CHECK/P0는 진행 중이었다. 성능 본 실행의 정상 경로와 별도 오류 검증 control을 구분한다. 대규모 오류 주입의 품질 결과는 별도 Monte Carlo에서 읽는다.
- 실제 OPT 입력과 난수 입력의 오차 분포는 분리한다. 같은 절대 오차도 정상 출력의 L2 norm이 작으면 상대 오차가 커진다. DEC g4 L1/2의 실제 입력 10쌍 혼합에서 상대 L2 1% 이내 비율은 99.280%/96.545%였다. fresh 난수는 해당 표본에서 둘 다 100%였다. 이 결과는 기본 L4/8/12의 대체 최적안이나 모델 PPL 검증으로 승격하지 않는다.

[MAT16 배치와 gem5 구성](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) · [gem5 완료 구성·ROI](../../30_experiments/publication/2026-11-09_completed_results/README.md) · [실제·난수 입력 비교](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) · [CS-1 품질 탐색](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md)

## LPDDR6-PIM 성능 — 대상과 남은 검증

- 이후 PIM 성능 대상은 **LPDDR6-PIM 서버 E-Profile, 1 bank–1 PU** 방향이다. 기존 HBM/AiM과 모바일 매핑은 비교 이력으로 남긴다. INT8은 연구 workload의 요구다. 실제 서버 프로파일의 INT8 명령·데이터 경로 지원은 검증 대상이다.
- 검토한 LPDDR6-PIM-TeamA 코드는 DRAM timing 기반으로 사용할 후보이며, PIM 명령, x 전달과 long MAC, accumulator reset/readout, checksum/정정 및 결과 반환을 연결한 GEMV 완료 사이클은 아직 확인되지 않았다.
- 성능 비교안은 컨트롤러 요청부터 최종 y가 호스트에서 읽힐 때까지의 4K² GEMV completion CK다. 먼저 DATA-only와 오류 없는 ABFT를 비교하고, 정정 가능 오류와 DUE 재시도 경로를 추가한다. x 전달과 MAC, capture·검사·readout의 중첩 및 그룹/wave 재발행 범위를 명시해야 한다. PIM 기능 모델의 추가 MAC 작업량은 별도 지표다.

[검토한 LPDDR6-PIM-TeamA 저장소](https://github.com/SeomgimJeong/LPDDR6-PIM-TeamA) · [PIM 기능 실험의 범위](../../30_experiments/2026-11-09_pim_retry_l2_mc/README.md)

## 찾는 위치

| 자료 | 경로 |
|---|---|
| 대화에서 정리한 설계와 결과 해석 | `10_workspace/active/2026-11-09_piec_discussion_recap.md` |
| 현재 작업 인계와 실행 상태 | [10_workspace/CURRENT.md](../CURRENT.md) |
| 사용자 확정 설계의 결정 이력 | [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) |
| 재현 코드·실험 보고서·집계 CSV | [30_experiments](../../30_experiments/) |

이번 커밋은 대화 인계 및 기존 증거의 위치를 기록한다. 대화 원문, 첨부 자료, 원격 대형 입력·raw 파일의 복제는 포함하지 않는다.
