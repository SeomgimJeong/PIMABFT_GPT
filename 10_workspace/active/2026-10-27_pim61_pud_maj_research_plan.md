# 2026-10-27 분석: 61+3 PIM SECDED와 고강도 PuD 중간 정정

상태: 미팅에서 확정된 **연구 목표**와 그로부터 도출한 **조건부 분석/제안**. 확정 내용은 [미팅 원문 정리](../meetings/2026-10-27_pim_pud_decisions.md), 지난 소프트웨어 모델 결과는 [2026-10-26 분석](../../30_experiments/2026-10-26_backlog_validation/RESULT_ANALYSIS.md). 아래의 실험은 계획이며 실행 또는 수치 보장은 아니다.

## 1. 먼저 맞춰야 할 세 단위: bank, PU/MAC lane, output symbol

LP6-PIM 제공 초안 `02-tg426_9-20260317-1899.99-Micron-LPDDR6_PIM_Standard_DRAFT.pdf`: 16 banks/subchannel, Mobile은 2 bank당 PU1개 × 4 lane = 32 물리 lane/subchannel, 짝수 또는 홀수 bank-set 8개를 선택한다. Edge/Server의 표는 **PU/bank=1.0**을 표시하지만 PU lane 수 및 해당 profile의 상세 명령은 TBD다. 이번 PIM **확정 설계 결정**은 bank당 PU1개 및 PU당 MAC lane4개, 즉 **16×4=64 물리 MAC lane/subchannel**이다. 이는 Edge의 lane4를 LP6 초안이 명시했다는 뜻은 아니다. 이를 61 data 결과+3 check 결과로 배정한다. 이는 초안에서 검증된 64-lane 동시 LdMAC이 아니다. 특히 기존 even/odd 8-bank set LdMAC이 그대로라면 한 명령에서 실행 lane은 8×4=32, full 61+3을 위해 두 bank set/두 단계의 누산, buffer, epoch/tag, 결과 결합과 추가 시간이 필요하다. 실제 Edge 명령 또는 수정 아키텍처를 고정한 후 throughput을 주장한다.

checksum 전용 MAC **하드웨어를 추가하지 않는다**는 것은 3 check 결과의 계산이 무료라는 뜻이 아니다. 같은 64 lane의 3개를 그룹별로 checks에 사용(고정 역할이 아닌 스케줄 재배정도 가능)한다면 피크 data 결과는 61개다. 다른 시간에 순차 실행하면 data 64개+추가 3개 수행이므로 '61+3 동시'와 다른 설계다. 물리 조직·checksum weight 저장 위치·activation broadcast·cross-bank 수집을 도식화해야 한다.

임의의 그룹에서 61개의 데이터 결과 `y=W x`, 3개의 checksum weight `R=C W`, checksum 결과 `z=R x`, residual `s=C y-z`. 실제 출력 `(y+e_y,z+e_z)`이면 `s=[C|-I_3](e_y,e_z)^T`. 정확 정수 산술에서 `H=[C|-I_3]`의 임의 3열 독립성이 증명되면 symbol distance4: 미지 오류 1개를 정정하고 **2개는 검출·거부**, 3개는 오정정 가능. bit 1개/MAJ 1개/물리 lane 1개와 symbol 1개는 동치가 아니다. checksum 결과 3개도 오류 대상에 포함한다. 물리 hard lane이 GEMV의 W/R 방문을 통해 같은 그룹의 출력 여러 개를 오염시키면 `q_g>1`이므로 이 보장은 적용되지 않는다. 위 구성을 통해 물리 hard lane의 `q_g≤1`을 전체 K 방향 재사용과 checksum 실행까지 추적해서 입증한다.

### 저장 비율·정밀도의 1차 하한

`G=61`, `r=3`, data weight INT8이라고 가정하고 matrix에 출력 row별 weight가 K개씩 저장된다면 논리적 checker coefficient 수는 `3K` 대 data `61K`, **계수 수 오버헤드 `3/61≈4.92%`**이다. 모두 같은 8-bit이면 저장 bit도 4.92%; 3개 모두 13-bit라고 단순 가정하면 `3×13/(61×8)=7.99%`. 그러나 넓힌 정확 checksum coefficients를 무턱대고 13-bit로 저장할 수 없다. `C_{j,i}=i^j` for i=1..61,j=0..2, signed INT8 W=-128..127의 최악값에서 R의 signed 최소 폭은 **14/19/25 bits** (각 `128 Σ_i i^j` 범위). 이상적 bit packing 시 `(14+19+25)/(61×8)=11.89%`; byte/16-bit packing, extra buffers/accumulators, metadata, physical placement는 별도. 계수 재설계로 폭을 줄일 수 있으나 H 전열의 3열 독립성과 실제 overflow-free 구현을 같이 확인해야 한다. PIM INT4·INT8, x INT8·INT16, output accumulator·신드롬/검증기 폭을 각각 계산한다.

### 61+3에서 추가되는 syndrome reduction과 파이프라인

`R x`의 세 checker 출력 `z`를 구하는 것 외에도 실제 데이터 출력 61개에서 `C y`의 세 값을 형성해야 한다. `s_j=Σ_{i=1}^{61}C_{j,i} y_i-z_j`에는 그룹 전체를 가로지르는 수집, 가중 정수 합산(계수에 따른 shift/add 또는 곱셈), 넓은 누산기, checksum fault 보호와 완성된 결과를 기다리는 장벽이 필요하다. 기존 data MAC lane을 checksum 전용으로 **증설하지 않아도** 이 reduction과 decode 경로의 하드웨어 또는 명령 비용은 남는다. 위치·출력 순서를 바꿔 스트리밍으로 누적할 수 있는지와 검사기의 공통 원인 오류는 함께 확인한다.

두 bank set을 직렬로 읽는 경우 checker 세 개를 동시 64 lane처럼 가정하면 처리율을 과대평가한다. 명령 레벨 baseline/추가 비용은 `T_load, T_data, T_check, T_Cy, T_decode, T_commit, T_transfer` 및 even/odd serialization·bank conflict로 분해한다. 충분한 독립 GEMV 그룹 사이에 pipeline이 성립하고 자원이 분리된 경우에만 정상상태 throughput의 주기 하한이 각 stage의 최대값에 가까워진다. 단일 그룹의 결과 지연은 모든 필요한 stage와 집합 장벽을 거쳐야 한다. '파이프라이닝이 될 것'은 별도 trace로 검증할 가설이다.

### PIM correction 위치 비교 실험

| 경로 | 필요한 data visibility | 성능·면적 질문 |
|---|---|---|
| PU의 MAC output register 후단/shared bank logic | 동일 그룹 61+3 결과에 접근; 정정 후 store 또는 RD-R | cross-bank 수집·신드롬·역행렬/나눗셈 또는 lookup·buffer·pipeline stage의 비용? |
| 기존 bank-level OD-ECC 부근 | OD-ECC codeword 외에 PU 결과·세 checker 결과를 얻고 다시 쓸 수 있어야 함 | OD-ECC data path에 ABFT 통로가 실제 존재하는지, bank 간 이동과 rollback 비용? 별도 코드의 기능 혼동 금지 |
| 메모리 컨트롤러/host | 결과와 checker 전체를 RD-R로 전달하고 검증 | 외부 대역폭/latency 손실과 구현 용이성, local correction 대비 throughput? |

**우선 판단:** group-complete numeric partial sum이 모두 보이는 위치에서, 결과 외부 전송 이전에 검증·정정이 가장 타당한 가설이다. 현행 LP6 draft에 해당 블록이 구현됐다는 주장은 아니다. 정상 실행·hard lane 단일 고장·두 그룹 오류·checker fault·cross-bank interleaving을 추적하고 `corrected`, `DUE`, `wrong accepted`, `miscorrected`로 분리한다.

## 2. PuD: MAJ 확률, code strength, checkpoint의 연결

**첫 확률 근사:** 한 독립 MAJ의 오류 확률 p, 직렬 MAJ n개에서 발생한 primitive 오류 수 `F~Binomial(n,p)`. `Pr(F≥1)=1-(1-p)^n`이고 50% 이상이 되는 n은 `n≥ceil(log(0.5)/log(1-p))`. 임의의 예로 p=0.01이면 n=69부터 50%를 넘는다. 이 예는 측정된 PuD p가 아니다. 체크포인트 구간 m개의 오류가 최대 t개라면 `B_t(m,p)=Σ_{j=0}^t binom(m,j)p^j(1-p)^(m-j)`. 독립 구간 L=ceil(n/m)개의 **모든 구간이 정정되는** 이상화 근사는 `B_t(m,p)^L`. partial 마지막 구간의 실제 길이를 쓰고, 오류가 없을 때와 오류가 있었을 때 성공률을 각각 보고한다.

**확률과 code를 직접 연결할 때의 함정:** DEC/TEC에서 t는 *손상된 data 또는 checker 출력 심볼 수*이고, 위 F는 *MAJ primitive 사건 수*다. 한 MAJ 오류가 carry/bit-serial/migration/reduction을 통해 여러 출력으로 퍼질 수 있고 한 출력에 여러 사건이 상쇄될 수 있다. checker 연산 실패, 공유 입력 손상, 상관된 burst도 있다. `F≤t`를 정정 가능 사건과 같다고 놓지 말고 `F → q_g=‖(e_y,e_z)‖_0`의 추적 기반 조건부 분포를 측정한 뒤 `Pr(q_g≤t)`와 실제 decoded rate를 산출한다. 'p가 크다', '곧 50% 초과', '99% 달성'은 범위·단위·전파를 정하기 전에는 가설이다.

**선형 정수 체크포인트:** PuD가 실제로 부분 GEMV `y^(k)=W[:,0:k]x[0:k]`와 별도 checksum partial `z^(k)=R[:,0:k]x[0:k]`을 완성했다면 `C y^(k)-z^(k)=0`이며 같은 C/R을 각 k에서 재사용할 수 있다. 매 검사에서 y와 z는 **동일한 prefix**여야 한다. 오류 난 intermediate를 덮어쓰거나 checker가 data와 같은 오류를 공유하면 correction 불가능. 개별 비트의 MAJ는 비선형이므로 임의 MAJ 직후 숫자 수준 GEMV 신드롬이 자동 성립하지 않는다. completed bitplane/carry 또는 numeric partial boundary를 정하고 보존되는 피연산자·checksum partial·복구 writeback을 검증한다. 매 체크포인트마다 check row를 새로 추가하는 것이 아니라, 같은 코드식을 더 자주 실행하므로 작업량·checker 오류 기회가 늘어난다.

**코드·무재시도 운영:** 심볼 수준 full-spark r개의 식에서 t개 미지 오류 정정은 `2t≤r`. DEC는 최소 r4, TEC는 최소 r6. 't개 정정 + 추가 u개 오류 안전 거부'는 `r≥2t+u`; 예컨대 DEC+추가1 검출 r5, TEC+추가1 검출 r7. r4 DEC decoder에 세 오류가 생기면 오정정할 수 있다. retry가 없으므로 각 (p,m,r)에서 **최종 exact 성공률, 실제 fault 조건부 correction, DUE, wrong accepted, miscorrection**을 모두 보고하고 99%가 어느 지표인지 명시해야 한다. OD-ECC 부근 decoder는 후보일 뿐이며 bitline state로부터 syndrome을 수집하고 안전하게 writeback하는 route, r가 클 때 decode logic/배선/버퍼 면적을 추산한다.

## 3. INT threshold의 정확한 의미

**T=0 기준선:** 정확히 표현된 INT W/R/x와 충분히 넓은 곱·누산·신드롬에서 항등식이 성립한다. 포화·오버플로·rounding/requantization이 있다면 순서에 따라 결과가 달라지고 `C(Wx)=(CW)x`가 일반적으로 성립하지 않으므로 산술 모델을 먼저 정해야 한다. LP6 block scale이 row마다 다르면 유효 W에 scale을 포함하거나 scale 단계 앞의 값을 비교한다. 체크 계수와 `H` rank 검증은 사용 산술 영역(정수 혹은 선택한 finite field)에 맞춘다.

**T>0 탐색:** `|s_j|≤T_j`를 오류 없이 통과로 간주하면 `0<|s_j|≤T_j`인 오류도 통과 가능하고 minimum-distance의 exact 보장이 사라진다. INT의 교환법칙 자체를 threshold가 변경하는 것은 아니다. 그래서 0과 양의 정수 threshold에서 비용/오탐/미탐/오정정/출력 오차를 비교하며 T>0을 논문 핵심 정정 보장에 사용하기 전 경계를 별도로 증명한다. 앞선 'host가 FP threshold metadata를 제공' 방향은 **이번 FP 제외 결정으로 현행 기본값이 아니다**.

## 4. 최소 연구·실험 순서와 판정 기준

| 순서 | 산출물 | 다음 단계로 가는 관문 |
|---|---|---|
| A. 아키텍처 계약 | 확정된 1PU/bank×4 lane을 LP6 Edge/Server 모델에 적용; bank-set concurrency·W/R mapping·명령/epoch·GEMV k loop 명세 | 실제 61+3 output group 경계와 각 MAC fault의 `q_g` 추적 가능 |
| B. 정수 code 설계 | INT4/8 and input precision 별 H full-spark, R bits·accum/syndrome widths·physical storage, checker fault cases | exact T=0에서 q_g=1 전수 정정, q_g=2 전수 거부; 위험한 q_g≥3 반례 공개 |
| C. correction 경로 | PU 후단 vs bank-level ECC 근처 vs host의 값 접근·수집·수정·commit 설계/면적 견적 | 최소 한 경로에서 cross-bank 61+3을 안전하게 수집 가능 |
| D. PIM timing | 소형 GEMV command/timing model로 baseline, check, correction cycle/throughput, bank conflicts 및 pipeline overlap | 명령 스케줄로 overlapping 가능성을 보여주고 수치 도출 |
| E. PuD MAJ trace | MAJ/NOT/transfer 별 명령 trace, 독립 p sweep과 전파된 `q_g`, read/write checkpoint | 단위별 p와 symbol count 연결, checker fault 포함 |
| F. PuD r,m 탐색 | DEC/TEC 또는 강화 코드, checkpoint interval, no-retry end-to-end success vs area/perf Pareto | target p,n 범위에서 99% metric 검증 및 비용 제시 |
| G. INT threshold | T=0 vs T>0 bit width/overflow/syndrome 결과 | 최소 정확성과 threshold 미검출 경계 식별 |

**PIM 시뮬레이터 shortlist (코드 확인 전 후보):** (1) [Ramulator 2.1](https://github.com/CMU-SAFARI/ramulator2)의 LPDDR6 timing/명령 모델을 기반으로 **GEMV-only PIM command trace extension**을 최소 구현한다. LPDDR6 지원은 있지만 LP6-PIM PU/ABFT가 기본 제공되는 것으로 확인되지 않았다. (2) [PIMsimulator](https://github.com/ersin-cukurtas/PIMsimulator)는 GEMV test와 even/odd bank mapping이 있어 기존 PIM-GEMV timing/dataflow를 먼저 재현하기 좋으나 LP6-PIM 사양은 아니다. (3) [HBM3-PIM Ramulator 2.0 repo](https://github.com/hello-carry/HBM-PIM/tree/main/HBM3_PIM)는 GEMV trace와 controller를 보여주지만 LP6 대리 결과로 한정. GEMV가 우선이면 full-system PIMID/ramulator-pim보다 trace extension의 개발량을 먼저 평가한다. Native LP6-PIM GEMV 전용 공개 시뮬레이터는 이 조사에서 확인되지 않았음.

**PuD 시뮬레이터 shortlist:** [MIMDRAM](https://github.com/CMU-SAFARI/MIMDRAM)은 PuD 실제 모델·성능 대상으로 유력하지만 gem5 기반 설치·변경 비용이 크다. [SIMDRAM 논문](https://arxiv.org/abs/2105.12839)의 MAJ/NOT microprogram 규칙을 먼저 명령 카운터/trace에 구현하여 `additional MAJ per baseline MAJ`를 얻고, 이어서 MIMDRAM timing 모델에 필요한 연산/전송/checkpoint 경로를 이식하거나 비교한다. 서로 다른 장치의 절대 성능을 같은 LP6 결과처럼 보고하지 않는다.

**오류 주입 범위:** 셀/MAC/연산 별 원인 혼합 비율을 정하지 않고, 실험 단위가 명확한 abstract per-exposure p를 sweep. PuD에서는 MAJ primitive의 p 및 output-symbol q_g와의 변환을 기록. PIM은 전체 GEMV의 단일 persistent lane fault model을 유지하며, 추가 high-level independent fault probability sweep은 별도 분모를 명시한다. `BER`을 bit당 오류율 의미로 쓸 경우 operation p와 구분한다. 기존 2026-10-26 MODEL PASS는 새로운 61+3 물리 배치나 PuD DEC/TEC 성능 검증이 아니다.
