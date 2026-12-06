# PuM ABFT 연구 시작과 PIMtegrity 평가 기준

**연구 시작일 2026-12-06 (KST)**

PIMtegrity 논문과 병행해 PuM ABFT를 새로운 연구로 시작한다. PIMtegrity의 오류 평가 방식과 판정 기준을 이어받고, PuM의 보호 그룹과 검사 시점은 in-DRAM 연산과 오류 전파를 바탕으로 설계한다. 기존 MAT16 매핑, SEC·DEC 검토, 짧은 검사 간격 실험은 설계 후보와 회귀 검증의 근거로 활용한다.

## 연구 질문과 설계 변수

PuM의 저장 오류와 bit-serial 연산 오류가 한 보호 그룹의 DATA·CHECK 심벌 몇 개에 어떤 크기로 남는가? 그 분포에서 어떤 그룹 크기와 검사 시점이 실패율을 줄이면서 CHECK 계산·이동·정정 비용을 감당할 수 있는가?

- $g$는 보호 그룹당 DATA 출력 수다. 논리 CHECK 수 $r$, CHECK 저장 폭과 물리 MAT·열 배치는 별도 설계 변수다.
- $L$은 한 검사 구간의 내적 항 수다. 트리에서 처음 $L$항을 합친 뒤 검사하는 설계는 상위 병합의 검사 위치도 따로 기록한다.
- 초기 워크로드는 4,096×4,096 signed INT8 GEMV로 잡는다. MIMDRAM 계열 매핑과 기존 OPT decode W/x를 초기 검증 후보로 사용한다. 정답은 정상 W/x에서 넓은 정수 산술로 구한다.
- 첫 비교 조건은 **$L=4096$, 전체 내적 후 그룹별 검사·가능한 정정 1회, 재시도 0회**다. 이 조건에서 PIMtegrity와 검사 시점을 맞춘다. 최종 $g$, $L$, 코드 강도, CHECK 배치와 정정기의 위치는 설계·측정으로 결정한다.

## PIMtegrity와 같은 판정 기준

PIMtegrity의 Fig. 6은 4K GEMV에서 저장 비트 BER과 ACC32 갱신 결과 비트 BER을 변화시키고, 전체 내적을 마친 뒤 그룹별로 검사한다. 원 논문 코드의 $L=4096$은 논문 표기에서 8항씩 512번 갱신에 해당한다. PuM에서 $L$의 단위는 내적 항을 사용한다. [Fig. 6 실험 설명](https://github.com/SeomgimJeong/ISCA-27-PIMtegrity/blob/bf0e46973cda95f0812228ec8842418e787c57d0/Reliability/BER_sweep/abft_odecc/README.ko.md)

| GEMV 결과 | 판정 |
|---|---|
| CE (Correct Execution) | DUE 보고가 없고 최종 DATA 벡터가 정답과 정확히 일치한다. 무오류, 마스킹, 정정 성공을 포함한다. |
| DUE (Detected Uncorrectable Error) | 하나 이상의 그룹이 DUE를 보고한다. 진단용 raw DATA가 정답과 같아도 DUE로 센다. |
| SDC (Silent Data Corruption) | DUE 보고 없이 수락한 최종 DATA 벡터가 정답과 다르다. |

- Fig. 6에 대응하는 실패율은 $(N_{\mathrm{DUE}}+N_{\mathrm{SDC}})/N_{\mathrm{GEMV}}=1-P(\mathrm{CE})$이다. 분모는 해당 확률 조건에서 완료한 전체 GEMV 시행 수다.
- PuM의 보조 지표로 수락 출력 BER을 기록한다. 분자는 DUE 없이 수락한 최종 DATA와 정답의 비트 불일치 수이고 분모는 같은 벡터들의 전체 DATA 비트 수다. 비교에는 동일하게 명시한 출력 비트 폭을 쓰고, 수락 건수가 0이면 BER은 미정의로 둔다. 상대 L2는 오류의 수치 영향을 보는 보조 지표로 기록한다.

## PuM 평가 절차

1. **Fig. 6에 대응하는 확률 sweep.** 저장 시점의 DATA weight와 CHECK weight에는 저장 비트당 $p_{\mathrm{storage}}$를 적용하고, DATA·CHECK 경로의 논리 MAJ 결과에는 평가 대상 결과 비트당 $p_{\mathrm{MAJ}}$를 적용한다. 정상 W에서 CHECK를 먼저 생성한다. 초기 범위는 영구 고장이 없는 경우다. 오류 주입 단위, 대상 비트 수와 공유 경로를 기록한다. ACC32 갱신당 BER과 MAJ 결과 비트당 BER의 단위 차이를 반영해 PuM의 확률 범위를 정한다.
2. **Table 3에 대응하는 패턴별 실험.** 한 보호 그룹에서 유효한 DATA·CHECK 역할을 대상으로 S(저장), C(연산), SS(저장 두 곳), SC(저장과 연산), CC(연산 두 곳)를 강제 주입한다. 두 심벌 패턴은 서로 다른 역할을 대상으로 한다. 주입 위치, 비트 마스크, 개별 오류의 전파와 결과 심벌 수를 기록한다. 강제 패턴의 조건부 CE/DUE/SDC 비율은 패턴을 충족한 시행을 분모로 삼고, 정정을 끈 참조에서 목표 역할의 오류가 마스킹되어 다시 추출한 건수를 기록한다. 하나의 물리적 오류가 여러 심벌에 전파된 경우도 확률 sweep에서 집계한다.
3. **기능 검증 후 비교.** 무오류에서 DATA-only와 ABFT가 정답에 일치하는지 확인하고, 고정 오류로 DATA·CHECK 단일 심벌, 다중 심벌, DUE 경로를 확인한다. 이후 전체 내적 후 1회 검사하는 기준점의 오류 전파와 CE/DUE/SDC를 측정한다. 같은 입력의 DATA-only 기준과 비교해 CHECK 저장량, 추가 MAJ와 복사·이동, 검사·정정 지연을 집계한다. 그 결과로 $g$와 조기 검사 시점 후보를 좁힌다.

Table 3 원본은 실제 최종 출력과 DUE 보고를 채점하고, 무보호 참조에서 마스킹된 저장 오류는 다시 추출한다. [Table 3 실험 설명](https://github.com/SeomgimJeong/ISCA-27-PIMtegrity/blob/bf0e46973cda95f0812228ec8842418e787c57d0/Reliability/monte_carlo/fault_sim/README.md)

## 이전 자료와 현재 상태

- 기존 PuM DEC $g=8$, $L=1$의 **5.33%**는 실제 OPT decode 입력 10쌍에 대한 논리 MAJ-only 결과의 재집계다. 20,000 GEMV 중 root 실패 플래그 1,061건과 플래그 없는 오류 출력 5건을 합산했다. 이 구성은 첫 완성곱에서부터 검사하며 상위 병합과 root에서도 검사한다. [기존 검사의 범위](../../30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/README.md) · [분모와 결과 건수](../../30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/results/campaign_20261109T224455_496090+0900/DUE_and_SDC_rates.csv)
- 기존 MAT16의 DATA/CHECK 배치와 연산·이동으로부터 가능한 주입 위치를 도출한다. 코드 선택과 실제 레이아웃에서의 오류 전파·비용은 새 구성에서 검증한다. [MAT16 매핑 참고](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md)
- 12월 6일에 평가 방법과 첫 비교점을 기록했다. 새 PuM MAJ·저장 오류 sweep과 $L=4096$의 수치 결과는 측정 전이다.
