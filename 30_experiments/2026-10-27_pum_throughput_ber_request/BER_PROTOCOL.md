# EXP-20261027-03 / 04: binomial and BER sweep

상태: **APPROVED / NOT RUN**. PuM은 SEC·DEC·TEC·QEC 전부 필수. PIM은 simulator-independent INT 61+3 기능 실험부터 진행한다.

## 1. 식·단위·보장 조건

W[M,K], x[K], y=Wx. 보호 그룹 G개 data outputs에 R=CW, z=Rx를 따로 계산한다. 동일 numeric checkpoint에서 s=C*yhat-zhat, H=[C|-I_r]. data/check 모두 fault 대상이다. gold result와 injected 위치는 평가 라벨에만 쓰고 decoder에는 주지 않는다.

| PuM arm | t | r_primary | optional r_with_one_extra_reject | 필수 검사 |
|---|---:|---:|---:|---|
| SEC | 1 | 2 | 3 | 1symbol 정정, 범위 밖 오정정 측정 |
| DEC | 2 | 4 | 5 | 2symbol 정정, 범위 밖 오정정 측정 |
| TEC | 3 | 6 | 7 | 3symbol 정정, 범위 밖 오정정 측정 |
| QEC | 4 | 8 | 9 | 4symbol 정정, 범위 밖 오정정 측정 |

minimum r=2t는 필요조건이다. H의 임의 2t열 독립성과 정확 decoder가 있어야 t정정이 보장된다. r=2t+1 후보는 t정정 후 t+1개의 오류까지 안전 거부하기 위한 코드 거리 조건이며 그보다 큰 모든 오류의 안전 검출을 뜻하지 않는다. PIM은 별도로 G61,r3 SECDED 목표다. t는 bit/MAJ 사건 수가 아닌 잘못된 출력 symbol 수다.

정수 golden 후보로 `C[j,i]=i^j`, i=1..G, j=0..r-1를 사용할 수 있다. 양의 서로 다른 i에서 필요한 C square minors는 generalized Vandermonde의 비영 성질을 이용해 H의 독립성을 증명하고 작은 경우 exact determinant/decoder로 교차 확인한다. 단순 rank(C)=r 또는 float rank만 확인하고 충분하다고 하지 않는다. 이 후보는 실험용 exact code이며 최신 대화의 다른 coefficient를 채택했다고 주장하지 않는다. 더 작은 폭의 코드가 원문/저장소에 있으면 정확 C·증거·hash와 함께 별도 arm으로 비교한다.

모든 R/product/accumulator/syndrome의 최대범위를 계산한다. QEC의 power coefficients는 64bit를 넘을 수 있다. 예컨대 G64,K4096,W/x INT8의 r8 moment 후보는 R 일부가 54bit 수준, z 일부가 73bit 수준까지 필요할 수 있으므로 실제 범위를 다시 계산하고 Python arbitrary integer 또는 multiprecision을 쓴다. uint64 overflow를 오류 masking으로 세지 않는다. 실물 timing은 padded bitwidth/limb와 재결합·이동 비용을 포함한다.

작은G4/8 exact support-enumeration decoder를 independent oracle로 먼저 구현한다. full G64 QEC에서 매 syndrome마다 support 조합·유리수 연산을 무작정 전수 탐색하지 않는다. precomputed support solvers/caching을 작은G에 쓰고, 큰G에는 구조적 bounded-distance decoder를 구현·oracle 대조한다. finite field로 가속하면 H의 해당 field 독립성, modulus, coefficient 분모/스케일, 실제 정수 오류량 복원 범위를 증명해야 한다. residue만 복구한 것을 원래 INT 출력 exact correction으로 계수하지 않는다.

## 2. PuM fault 모델

primary: **한 MAJ primitive가 한 physical active column/bitline에 sense-result를 생성하는 시행당 p**. 명령이 B개의 active columns를 계산하면 B개 기회다. AP/AAP 중 실제 MAJ를 식별해 센다. TRA 결과를 세 row에 쓸 때 한 fault의 결과를 관련 row 모두에 일관되게 쓴다.

PuM 첫 sweep은 MAJ-only p이며 NOT/copy/move p=0을 명시하되 시간·bytes는 포함한다. 별도 sensitivity에서 copy/migration 결과 bit당 p를 켠다. primitive별 원인 혼합 비율을 임의로 요구하거나 설정하지 않는다. 비활성 논리 mask와 실제 sensing/쓰기 active mask를 구분한다.

MP arm은 data/check compute 모두 주입한다. MC arm은 원래 산술뿐 아니라 complementary/FR/parity-column 계산에 같은 primary p를 준다. 각 arm의 실제 N 차이를 유지한다. bank verifier/ECC encoder 정상 가정은 primary에 동일하게 두고 faulty bank logic은 필수 확장하지 않는다.

common iid와 paper-informed를 별도 실행한다. 후자는 C2M의 000/111·NOT/copy unlikely 조건과 row granularity를 재현한다. iid 모델의 결과를 원문 제한 모델 보장의 반증으로 쓰거나 그 반대로 해석하지 않는다.

검사는 m개 K 항의 numeric partial이 완성된 위치에서 한다. 'MAJ n개마다'는 실제 가능한 경계까지의 primitive counts로 보고하며 임의 microstep에 최종 GEMV 항등식을 적용하지 않는다. y/z prefix·carry가 맞아야 한다. 정상 부분합 commit 후 reset하는 정책과 live state repair를 구분하고 모든 live state가 다음 구간에 정상인지 검사한다.

## 3. PIM fault 모델: simulator 선정 없이 실행

기능 engine은 signed INT8 W/x, 명시한 product·accumulator 폭, target 16banks×1PU/bank×4lanes/PU, logical G61+r3를 설정할 수 있게 한다. 64개 lane 동시 명령 가능성은 여기서 입증하지 않는다. mapping은 `(bank,PU,lane,logical time)->(group,data/check output,K or limb)` 로그를 생성한다. 물리 구현 미검증인 기능 mapping임을 명시한다.

필수 세 패널:

1. **PIM-A iid accumulator BER**: 한 physical lane MAC update 직후 accumulator의 결과 bit마다 p. N=sum(update별 faultable result width). fault 후 누산을 계속해 masking/cancellation·다음 연산 전파를 계산한다. checksum을 넓게 계산하면 그 경로의 실제 update/bit 기회도 포함한다.
2. **PIM-B persistent lane**: 단일 physical lane을 전체 GEMV 동안 고정 고장. lane0..63과 sign inversion/product stuck0/accumulator selected-bit stuck0/1를 작은 pilot에서 순회하고 data/check 모두의 방문을 포함한다. 각 그룹 Qdata/Qcheck, affected groups 및 전체 exact 성공률을 보고한다. 이 패널에 binomial p를 억지로 붙이지 않는다.
3. **PIM-C storage BER**: stored W와 R의 bit를 선언한 retention window에 주입하고 다음 rewrite까지 오염을 유지한다. per-read 새 Bernoulli와 구분한다. 초기엔 abstract iid xor flip으로 보고하고 VRT/Codeword Flip prior 재현은 후속 선택 패널이다. 이번 요청에서 새 PIM simulator나 ECC-PIM native 시스템을 구현할 필요는 없다.

시작은 G61r3,K64→256→4096, M61→122→244→4096이다. 4096의 마지막 그룹 padding은 유효 data 수에서 제외한다. lane이 동일 그룹의 여러 output/limb를 방문하는 경우를 실제로 계산한다. q_g≤1을 가정으로 강제하지 않는다. single physical fault가 여러 그룹 각각 q_g=1을 만드는 경우와 한 그룹 q_g>1을 만드는 경우를 구분한다.

wide checksum을 limb로 구현한 기능 모델이 준비되기 전, exact wide oracle로 계산하는 버전은 `IDEAL_WIDE_CHECK`로 표시한다. 그 결과를 기존 INT8 lane만 사용한 구현 가능성의 증거로 쓰지 않는다. 정수 code correctness와 physical-lane scheduling subgate를 따로 완료할 수 있다.

## 4. Binomial 계산과 실제 coverage

N개의 고정 iid 시행에서 F~Binomial(N,p). Qdata/Qcheck는 검사 직전 틀린 출력 수이다. 둘은 다른 변수이고 개별 시행에서 같을 수도 있다. 다음 세 결과를 분리한다.

1. **분석 reference:** P(F≤t), P(F≥1), E[F]=Np. 이벤트 수의 확률이며 실제 정정률 아님.
2. **기능 전파:** P(Qdata,Qcheck | F=f), 실제 decoder corrected/DUE/wrong-accepted.
3. **시스템 결과:** 전체 GEMV exact accepted, 조건부 correction, goodput(타이밍이 있는 PuM만).

output 오류율 q를 가정한 `Q~Binomial(G+r,q)` toy를 보조 검증으로 쓸 수는 있으나 primitive BER p와 동일시하지 않는다. checksum 길이/계산량·column 간 이동으로 독립 동일 q가 성립하지 않을 수 있다.

## 5. 빠른 fixed-F 층화와 직접 MC

고정 workload/mapping/scheme/m/r의 trace가 N개의 고정 기회를 가진 경우, F=f 조건에서는 N개 중 f개 위치의 부분집합이 균일하다. 그 위치에서 **실제 primitive 결과를 뒤집고 이후 연산을 실행**한다. a[f,o]=P(outcome=o|F=f)를 측정한 뒤

`P_p(o)=Σ_f BinomPMF(N,f;p)*a[f,o]`

로 여러 p를 재사용한다. 각 scheme의 N은 실제 operation/width를 반영해 다르게 둔다. 저장·compute 패널은 별도 N/단위로 실행한다. fixed-F 시행의 p는 null이고 재가중한 결과 행에 p를 기록한다.

- PuM의 f pilot은 **0..10**을 초기 집합으로 한다. QEC가 추가됐는데 f0..6에서 자동 종료하지 않는다.
- 각 p의 미측정 확률 질량 ≤1e-4가 되도록 fmax를 늘린다. tail이 크거나 f가 높아 비용이 급증하면 direct MC로 전환한다. max f는 configurable이며 높은 p에서 tail을 성공으로 간주하지 않는다.
- f0는 p0 실제 reference 검증이다. f>t, f>2t도 넣어 masking/오정정/범위 밖 오류를 측정한다.
- 첫 bounded pilot: seeds3개, 각 f당 총1000 trials를 seeds에 분할. runtime 부담이 크면 pilot target을 줄이고 실제 수와 CI를 명시하며 t4 자체를 생략하지 않는다.
- 차후 각 f의 outcome 분산과 binomial weight가 큰 층에 표본을 추가한다. 기본 정확도 목표는 주 success curve 95% CI halfwidth≤0.002, 최대 trial/time budget 도달 시 현재 CI와 PARTIAL 기록. 아주 작은 SDC율까지 같은 표본으로 주장하지 않는다.

fault가 명령 수를 바꾸면 fixed N 전체 재가중은 금지다. MC의 replay·조기 종료, faultable PIEC correction/writeback, source 재오염 등은 실행 중 생성되는 실제 기회에 Bernoulli를 주는 **p별 direct MC**를 사용한다. 고정 첫 시도 prefix의 층화 결과와 full recovery MC를 구분한다. retained u/v와 live scratch 복원도 실제 상태로 다룬다.

representative p2~3개를 선택해 fixed schedule의 재가중과 direct MC가 CI 안에서 일치하는지 확인한다. 동적 path에서 정상 trace의 N 하나로 곡선을 만든 것을 validation이라고 하지 않는다.

## 6. p grid·workload·확대 순서

동일 플랫폼/config에서 M0 기준 N_ref를 먼저 측정한다. pilot p는 `lambda_ref={1e-3,1e-2,0.1,0.3,1,3,10}`에 대해 p=lambda_ref/N_ref로 만들고 p=0을 포함한다. **동일 p grid를 모든 scheme/t에 적용**한다. 각 arm의 Np를 같게 맞춰 protection이 만든 exposure 차이를 지우지 않는다. actual p와 N_i,N_i*p를 모두 기록한다. p 범위는 [0,1]로 제한하고 기존 paper anchor p1e-6/1e-4/1e-2는 작은 feasible 설정의 추가 sensitivity로만 사용한다.

Stage0: G4/8,K16,m4/final에서 모든 t와 checksum faults/exact decoder 검증.
Stage1: G16,K64/256,m16/64/final의 PuM t1..4, PIM G61 K64/256; p 전이·Q 분포 pilot.
Stage2: 선택한 Pareto 후보에서 G32/64,K4096,m16/64/256/final, multi-group GEMV 및 PuM timing 연결. QEC의 width/decoder/native timing이 열려 있으면 tiny probability와 scalable/timing 결과 상태를 따로 보고한다.

입력은 dense random, sparse x90%, high magnitude/alternating sign, one-hot control. seeds 기본20261027..20261031 중 bringup3개/main5개. 입력별 trace N이 다르면 각각 조건부 표를 만들고 명시한 workload weight로 합친다.

## 7. 결과 지표·분모

- **whole_GEMV_exact_accepted:** 전체 attempted GEMV 중 데이터 전체가 exact하고 정상 승인된 비율.
- **conditional_data_correction:** 검사 전 실제 data 오류가 있었던 checkpoint 중 정확히 복구·승인한 비율.
- **codeword_restoration:** data+check/live state 전체의 정확 복구. data만 정확한 것과 구분.
- **checksum_only_correction:** data 정상/check 오류 checkpoint의 복구.
- **masking:** injected fault는 있으나 검사 시 대상 codeword가 정상.
- **DUE:** 정정/복구하지 못해 거부.
- **SDC:** 잘못된 데이터 정상 승인. miscorrected-and-accepted는 SDC의 부분집합.
- F,Qdata/Qcheck histogram, stage first divergence, per-group와 whole-GEMV 결과.

strata CSV의 outcome partition은 `f,trials,exact_accepted,due,wrong_accepted`다. 추가로 `prewrong_data,corrected_data_accepted,prewrong_codeword,restored_codeword_accepted,checksum_only_wrong,checksum_only_restored,injected_any,masked_codeword`를 남겨 조건부 확률의 numerator/denominator를 각각 재가중한다. exact_accepted에는 masking과 오류 없는 실행도 있으므로 그대로 correction rate라고 하지 않는다. helper는 3-way outcomes 재가중만 제공하며 추가 지표·CI는 aggregation 단계에 구현한다.

99% 목표는 주지표와 조건부 정정률 모두를 보고하고, 달성 선언은 해당 지표의 one-sided95% lower confidence bound≥0.99와 tail bound를 함께 만족할 때 한다. 각 층의 MC CI와 tail completion 범위를 구별한다. helper의 completion_low/high는 MC CI가 아니다. 모두 성공/SDC0건인 층에서 단순 percentile bootstrap이나 Wald CI가 폭0을 내는 결과를 신뢰구간으로 쓰지 않는다. exact one-sided binomial bounds 등 경계에서도 유효한 층별 구간을 만들고 Bonferroni 등의 simultaneous coverage를 확보한 뒤 양의 binomial weights로 합성한다: L=Σw_f L_f, U=Σw_f U_f+missing_mass. 조건부 비율의 보수적 하한은 numerator 하한/denominator 상한으로 계산하고 분모0은 NA다. 비경계 표본의 strata bootstrap은 교차 확인·대안으로 사용할 수 있으나 rare-event 상한을 제거하지 않는다.

iid 시행 n개에서 SDC0건이면 one-sided95% upper bound `1-0.05^(1/n)≈3/n`을 보고한다. 영구 fault 위치에 여러 x를 넣은 결과는 device 독립 표본이 아니므로 location별 clustering을 사용한다. 그룹99%를 전체 GEMV99%로 바꾸지 않는다.

## 8. 필수 output

각 EXP run directory에 manifest.json, environment.json, exact_commands.txt, config/coeff/mapping hash, code_proof/, propagation.csv, strata.csv, reweighted.csv, direct_mc.csv, confidence_intervals.csv, summary.csv, figures/, RESULT_ANALYSIS.md, LIMITATIONS.md를 저장한다. large raw traces는 외부 경로+hash와 재생 명령만 저장한다.

필수 figures: p 대 whole-GEMV success/DUE/SDC, t/m/G 대 success-overhead Pareto(PuM), F→Q heatmap, conditional correction와 masking 분리, PIM hard-lane group support. PIM은 numeric reliability curves만 만들고 native LP6/HBM throughput을 생성하지 않는다.
