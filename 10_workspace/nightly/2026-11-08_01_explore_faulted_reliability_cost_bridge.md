# Explore — 정상 native timing과 fault 품질을 같은 g/L 선택으로 연결할 수 있는가?

- 날짜: **2026-11-08, Asia/Seoul**. Trigger: 2026-11-07T16:04:40.806Z.
- 기준 main: **2de36b2f4eed77f2fc17935ff027a102005f9aa6**.
- 상태: **새 완료 timing의 분석·조건부 모델·산술 검산 완료**. faulted native latency와 joint reliability–cost qualification은 OPEN이다.
- SOURCE-BACKED / DERIVED / INFERENCE / PROPOSED를 구분한다. 새 제안을 CONFIRMED로 승격하지 않는다.
- 본 heartbeat의 report 작성·main 직접 commit은 이 파일의 task-scoped 게시 승인이다. D35의 일반 사전 승인 정책을 변경하지 않는다. 새 simulation·MC·build·서버 polling·프로세스/source/config/표본·scheduler 변경은0이다.

## 1. 단 하나의 우선 질문과 답

> **새 L4/L8 정상 gem5 timing을 실제 오류 품질과 결합하여, 99% 목표의 g/L 비용 선택을 할 수 있는가?**

**INFERENCE — 정상 경로의 비용 선택은 진전됐지만, 현재 결과를 합쳐 동일 profile의99% 신뢰성·faulted latency를 검증했다고 할 수는 없다.** 새7개 full-size 구성은 모두 **HEALTHY_P0 / 오류 주입0**이다. 이름이 P0_FULL인 완료 case도 alarm·CORRECTED·DUE·feedback0이다. 기존 실제 OPT 품질 MC의 입력/오류 graph와 이번 synthetic native fixture의 비용을 같은 joint 측정으로 취급하면 안 된다.

그럼에도 즉시 유용한 결과가 있다. L8의 CHECK_ONLY−M0 증분397.734초 중 **363.721초,91.448%**는 M0→M1 mode 차이에 있다. matched M1→정상 검사 증분은 **34.013초**다. 따라서 현재의 큰 overhead를 normal 검사기 한 cycle 또는 alarm core 수만으로 설명할 근거가 없다. 다음 비용 검토는 보호 배치·넓은 CHECK 산술·staging/이동·동기화를 포함한 **이미 완료된 mode 차이**에서 시작하는 것이 합리적이다.

이 결론은 CHECK 연산을 삭제하자는 제안이 아니다. M1의 CHECK는 부호 신뢰성을 위해 필요한 일을 포함한다. 기본 평가군 g4/L4·8·12와 별도 L1/2 비교를 보존하고, 실제 품질·추가 지연·repair 동작·전체 회로 비용을 같은 범위로 붙여 선택한다.

## 2. 새로 완료된 증거의 정확한 범위

**SOURCE-BACKED — 2026-11-07 17:58KST 게시 snapshot:**

| L | M0 DATA only | M1 DATA+CHECK·검사 우회 | CHECK_ONLY_HEALTHY | P0_FULL |
|---|---:|---:|---:|---:|
|4|260.218706472s|627.538151793s|694.016676526s|692.752501776s|
|8|258.300042731s|622.020583774s|656.033905760s|실행 중|
|12|미완료|미완료|미완료|미완료|

시간은 명시적 ROI의 **simTicks/10¹²**이며 host wall time이 아니다. 이7건과 smoke15건의 command exit0·golden 결과·카운터·최종 DRAIN, 동결 source50개/ELF/입력 SHA 및 게시298파일 검증 PASS가 기록되어 있다. 전체12구성 및 cancellation/tail6개가 모두 끝난 상태는 아니다. [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/10_workspace/CURRENT.md), [직접 읽은 최신 게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/publication/2026-11-07_gem5_completed_cases/README.md).

다음 조건을 유지한다.

- **입력:** 실제 OPT가 아닌 synthetic signed INT8 fullrange seed20261103, splitmix64-counter-v1. 모든 mode/L은 같은 fixture를 사용한다.
- **구조:**4096², DEC t2/r4/g4, exact T0. R=KW 준비는 측정 ROI 밖이다.
- **배치:**16MAT. M0는16MAT 모두 DATA로32출력/배치. 보호 mode는8DATA+8CHECK MAT으로16DATA+16CHECK/배치다.
- **산술:**DATA8/CHECK10·11·11·11, 완성곱·증가하는 부분합 폭. 폭별 명령은 순차 발행하며 합산은4열 단위다.
- **ROI:**backing→working staging/bit packing, PuD MUL/ADD, LC/GB, 검사/대기, 최종 읽기와 DRAM drain 포함.
- **MODEL 경계:**MAT 선택 ideal MODEL, LC/GB 직렬 DDR transaction MODEL,500MHz capture/corrector·whole-wave barrier controller MODEL. fully_native_capture=false, whole_top_rtl_equivalent=false, silicon calibration=false.

**오류 경계가 특히 중요하다.** L4 P0의2,096,128개 검사와 L8 CHECK_ONLY의1,047,552개 검사는 전부 PASS다. alarm·CORRECTED·DUE·unmaterializable·feedback burst는0이다. 관측 max ring2, ring-full/HOL wait0은 이 정상 실행의 사실이다. 오류 시 성공률이나 alarm 조건부 지연의 표본이 아니다.

M1의 논리 checkpoint count는 schedule 위치 수다. M1은 실제 capture/PASS를 수행하지 않는다. 그것을 CHECK_ONLY/P0의 실제 검사 수로 중복 계수하지 않는다.

읽기는 CURRENT가 직접 연결한 README까지로 제한했다. 그 문서의 completed_cases.csv·case result/stats·trace는 재귀적으로 읽지 않았다. 따라서 아래 계산은 게시된 timing/범위의 재계산이며, 원시 ROI를 이번 pass에서 다시 감사한 결과는 아니다.

## 3. 비용을 분해하되 독립 서비스 시간으로 오해하지 않는다

**DERIVED:** 동일 L의 시간 차이를 다음처럼 정의한다.

$$
D_{\rm protected}=T_{\rm M1}-T_{\rm M0},
\qquad
D_{\rm check}=T_{\rm CHECK}-T_{\rm M1}.
$$

$$
T_{\rm CHECK}-T_{\rm M0}
=D_{\rm protected}+D_{\rm check}.
$$

이 등식은 **mode 간 회계적 차이의 항등식**이다. 각 항이 독립적으로 켜고 끌 수 있는 하드웨어 서비스 시간이라는 뜻은 아니다.

| 계산 | L4 | L8 |
|---|---:|---:|
| M1−M0 |367.319445321s|363.720541043s|
| CHECK−M1 |66.478524733s|34.013321986s|
| CHECK−M0 |433.797970054s|397.733863029s|
| CHECK/M0 |2.667051×|2.539813×|
| M1/M0 |2.411580×|2.408132×|
| 전체 증분 중 M1−M0 비율 |84.6752%|**91.4482%**|
| CHECK 전체 시간 중 CHECK−M1 비율 |9.5788%|**5.1847%**|

M0의 DATA 자원 활용을 보호 mode와 같게8MAT만 쓰도록 강제로 제한하면 총-overhead 분모가 달라진다. 현재 M0는 같은16MAT 한도에서32출력/배치를 사용하는 DATA-only 경로다. 비교할 때 이 차이를 보존한다.

M0→M1에는 넓은 CHECK product/ADD, 보호 배치의 DATA 병렬도, staging·packing·LC/GB와 명령 스케줄 등이 함께 바뀐다.16→8DATA MAT의 요인 하나로367/364초를 전부 설명할 수 없다. 원본 논리 storage는 W16MiB+R21.5MiB=37.5MiB지만, byte 비율이 latency 비율이나 area 비율은 아니다.

### 3.1 normal checker만 빨라졌다는 가상의 endpoint

**DERIVED / 제한된 counterfactual:** 보호된 M1 경로가 그대로이며 CHECK−M1 증분만 완전히 사라진다고 가정하면 endpoint는 M1이다.

$$
S_{\rm check\ only\ removed}
=\frac{T_{\rm CHECK}}{T_{\rm M1}}
=
\begin{cases}
1.105935 & (L4),\\
1.054682 & (L8).
\end{cases}
$$

L8에서는 그 가정 아래 CHECK 전체 시간의5.1847%만 제거되고 M1/M0≈2.408배는 남는다. 이것은 **조건부 회계 endpoint**다. 배치·명령·이동·overlap까지 함께 바꾸는 다른 설계의 보편적 speedup 상한이 아니다. 또한 decoder/capture 최적화가 이 차이 전부를 제거할 수 있다는 실험도 아니다.

normal lane 복제나 clock 증대가 큰 문제를 자동 해결한다는 결론보다, 어떤 protected-path 비용이 실제 critical path를 차지하는지 확인해야 한다는 추론을 지지한다. 새 회로 복제/합성·최종 매핑 변경을 채택하지 않는다.

### 3.2 P0가 정상 검사보다 조금 빠른 이유는 확인되지 않았다

L4의 P0−CHECK는 **−1.264174750s**, CHECK의 약−0.1822%다. 양쪽 모두 무오류·alarm0·feedback0이고 mode별1회다. 이 차이를 정정 덕분의 speedup, faulted mode의 성능 동등성, 반복 실행 분산의 추정으로 해석하지 않는다. 차이를 오류나 noise라고 단정할 근거도 이 요약에는 없다.

## 4. 검사 횟수는 설명 변수이지만 지연 모델 전체가 아니다

M=N4096,g4이므로 G=1024다. 첫 검사 leaf B개와 모든 binary upper merge를 검사하면 C=G(2B−1)이다. L4/L8의 C는2,096,128/1,047,552다.

**DERIVED:** D_check/C는 각각

$$
31.714917\ \mu s,\qquad32.469340\ \mu s
$$

다. 이것은 **전체 mode 차이를 semantic checkpoint 수로 나눈 값**이다. 실제 normal hardware II·단일 tuple service·isolated capture latency로 부르면 안 된다.

문서의 ideal normal1cycle/II1·500MHz에서는 C개의 수락에 필요한 service work가 각각 **4.192256ms /2.095104ms**다. 측정 mode 증분은 그보다 약15,857/16,235배다. 같은 simulated 시간 단위를 사용한 계산으로, simple1-cycle normal 산술만으로66/34초를 설명하기 어렵다는 추론을 준다. transport·packing·barrier·controller scheduling 등의 실제 기여를 분리 측정한 것은 아니다. [현재 서비스·Q16 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

### 4.1 두 점에서 얻는 fit은 검증된 extrapolation이 아니다

**DERIVED / 진단용 fit:** D_check=a+bC로 두 관측을 맞추면

$$
a=1.579823539s,\qquad
b=30.961230037\ \mu s/\mathrm{call}.
$$

두 parameter·두 점이므로 residual0은 구성상 당연하다. validation 자유도가 없다. 첫 검사 위치·tuple 폭/level 분포·burst padding·동기화가 C와 함께 바뀐다. L1/L2는 현재 native timing이 없고, L12는240항 타일/별도 DAG·tail·폭 계약도 다르다.

이 식을 L1/L2에 그대로 넣으면 normal 증분261.270/131.409초 같은 숫자가 나오지만, **이 보고서는 이를 latency 추정치로 채택하지 않는다.** M1의 L1/L2도 측정되지 않았으며 total runtime·alarm 비용·confidence interval이 아니다.

더 일반적으로 fit f(C)에 κ(C−C4)²(C−C8)², κ≥0을 더한 함수도 두 관측과 정확히 일치하고 다른 C에서 임의로 커질 수 있다. 물리적 모델 제안이 아니라 **두 숫자만으로 transfer 상한을 정할 수 없다는 식별성 예시**다. 계산 가능한 call table은 유지하되 누락된 timing을 fit으로 채우지 않는다.

## 5. 품질과 비용의 joint claim을 연결하는 최소 계약

**DERIVED:** 설정 c, 입력 u, fault realization F, 자원/스케줄 h에서 결과와 시간을 각각 Y(c,u,F), T(c,u,F,h)라 하자. 선택에는 동일 범위의

$$
Q_c^\mu(\epsilon)
=\Pr_{u\sim\mu,F}[
\mathrm{return}\land E_2(Y,y^*)\le\epsilon]
$$

와

$$
\mathrm{Cost}_c^\mu=
\left(
\mathbb E[T_c-T_{\rm M0}],
\mathbb E[N_{\rm repair,c}],
\mathrm{Area}_c
\right)
$$

를 사용한다. mean 대신 tail/deadline metric이 필요하면 그것도 같은 입력·fault·반환 분모로 명시해야 한다. 현재 사용자의 raw numeric 목표에 새 deadline 요구를 추가하지 않는다.

새 native 결과는 T(c,u0,F=0,h)의 관측이다. real MC의 Q는 다른 μ와 논리 fault execution의 결과다. shape·g·code hash 일치만으로 둘이 같은 joint profile이 되지 않는다.

| 맞출 항목 | 확인할 내용 | 현재 요약의 상태 |
|---|---|---|
| 입력·gold | W/x/R bytes/hash, layout·signedness, fixture 분포 | native synthetic와 real10pair는 다름 |
| 연산 graph | complete product/upper merge·논리 구간·tail·graph hash | L4/8 count 공유는 확인, MC/native fault-equivalence는 OPEN |
| 산술 | 역할/노드별 폭, sign extension·wrap·candidate fit | clean gold 검증과 faulted-state closure를 구분 |
| 부호·정책 | 같은 K, exact syndrome/decoder, raw whole-tuple DUE, full feedback | 기준 정책은 공유. 실제 producer 소비 상태까지 확인 필요 |
| fault channel | MAJ site/bit indexing·p, 건강한 source/MOV/control/transport | native7case는 무주입. old MC p를 삽입한 timing이 아님 |
| 자원·ROI | 총MAT16, DATA/CHECK 배치, capture·normal/alarm·Q·ACK/drain | 게시된 healthy model 범위에 한정 |
| outcome ledger | raw→decoder→published, alarm service·feedback·parent-ready | full-size faulted timing 증거 없음 |
| claim | exact/quality/yield/latency/area·통계 단위 | 각각의 SOURCE/MODEL/OPEN 표시 필요 |

gem5 원문은 functional 실행과 timing 모델의 분리를 설명한다. fixed-timestamp trace에는 기록 당시 시스템의 동작이 반영되므로, 시스템 변경 시 실행 의존성을 무시한 재생이 유효하지 않을 수 있다. 이것이 본 PuM fault model을 검증해 주는 것은 아니다. [gem5 Version20.0+, §§1.3/2.8, v2 2020-09-30](https://arxiv.org/html/2007.03152v2).

### 5.1 scoped MODEL은 지금도 유용하다

위 항목을 모두 새 대형 프로젝트로 끝내야만 g/L 표를 만들 수 있다는 요구는 하지 않는다. 현재처럼 healthy native baseline, 실제 quality MC, generic RTL·parameterized alarm sensitivity를 **구분하여 병기**할 수 있다. 호환되지 않는 outcome 재사용은 timing proxy라고 표시하고, 같은 입력/graph로 검증한 faulted 실행인 것처럼 쓰지 않는다.

동일 semantic DAG·정의된 산술·같은 fault sites를 결합하고, 부모가 committed full tuple을 소비하며 waiting 중 새 오류가 없는 경우에는, 독립 노드의 실행 시각을 바꾸어도 최종 numeric 값은 topological induction으로 보존된다. 이것은 **rescheduling의 조건부 품질 보존**이다. L 변경, 폭/graph 변경, 다른 MUL lowering 또는 shared-state fault에는 자동 적용되지 않는다.

현재 모델의 p는 MAJ output당이고 transport/storage/control은 건강하다. 올바른 backpressure로 기다리는 시간 자체가 새로운 bit fault를 만든다고 추가하지 않는다. delay와 numeric quality는 구분하되, overwrite·stale ACK·부분 feedback은 기존 상태 계약 위반으로 검사한다.

## 6. healthy maxQ2는 alarm 때의 Q16 능력을 정하지 못한다

**SOURCE-BACKED:** 완료 healthy 경로에서 max ring2, ring-full/HOL wait0, alarm0이 관측됐다. whole-wave 완료 대기는 별도다. 이를 Q16이나 alarm core가 과다/충분하다는 결정으로 확대할 수 없다. capture 또는 producer barrier가 입장을 제한한 trace도 낮은 점유를 만들 수 있다.

**DERIVED:** A(t)를 ring slot이 실제 예약/점유되는 누적 수, D(t)를 ACK 후 slot이 실제 해제되는 누적 수로 두면

$$
Q(t)=A(t)-D(t).
$$

ordered ring에서는 core 계산이 끝나도 앞 alarm이나 feedback ACK 때문에 slot이 남을 수 있다. 따라서 service completion을 D로 사용하면 live capacity를 과소평가할 수 있다.

평균 alarm arrival λ_a와 평균 서비스 h로 λ_a E[h]<1을 만족하더라도 burst·finite delay·HOL·feedback을 증명하지 못한다. 현 healthy trace는 λ_a나 h의 faulted 관측 자체가 없다. 오류를 주입하지 않은 실행의 alarm0을 ‘수백만 faulted 기회 중0회’로 취급하여 binomial alarm-rate 상한을 만들지 않는다. 단순히 “오류율×명령 수×평균 지연”을 healthy runtime 뒤에 더하는 방식으로 closed-loop 실행을 대체하지 않는다.

### 6.1 적용 가능한 queue envelope와 그 가정

**REFERENCE:** arrival curve α는 평균이 아니라 모든 시간 구간의 도착량을 제약한다. service curve β가 주어지면 backlog는 sup_s[α(s)−β(s)]로 상계된다. affine arrival σ+ρt와 rate-latency R(t−τ)^+에서 ρ≤R이면 bound는 σ+ρτ다. [Le Boudec–Thiran, Network Calculus, Def.1.2.1/Thm.1.4.1, printed pp.7/22–24, author edition2022-08-23](https://leboudec.github.io/netcal/latex/netCalBook.pdf).

**DERIVED / 적용 조건:** 본 ring에 쓰려면 단위를 tuple/시간으로 통일하고, β의 departure를 실제 slot release까지 포함해야 한다. alarm·정상 PASS·feedback·ordered commit이 섞인 상태의 유효 β를1cycle normal II에서 바로 가져올 수 없다. 현재 σ,ρ,R,τ의 faulted envelope는 OPEN이다.

제시한 backlog 식으로 Q16의 무대기 능력을 논하려면 해당 offered/admitted flow와 envelope를 먼저 정의해야 한다. 실제 backpressure가 있으면 ring 안은16 이하로 유지하고 **나머지 ready 상태를 MAT 행에 보관**할 수 있다. “한 wave의 tuple 수>16”은 곧 overflow나 품질 실패가 아니다. 다만 upstream stall·row lifetime·alias 방지·최종 drain 비용을 포함해야 한다. 현재 maxQ2만으로 이 비용의 tail을 상계할 수 없다.

동일 이유로 alarm core 증설·Q16 확대·node-ready scheduling이 신뢰성을 보존하며 이득을 준다는 결론도, fault/상태 계약과 해당 비용 범위를 붙여 검토한다. 오늘 새 자원 구성을 채택하거나 실행하지 않는다.

## 7. 현재 g/L 선택표 — joint winner를 꾸며 넣지 않는다

기준은 M=N4096,t2,r4,g4, source DATA8/CHECK10·11·11·11, clean nominal root28/30·31이다. 전체 DATA+CHECK numeric products33,554,432·ADD33,546,240과 원본 packed payload37.5MiB는 공통 계산 기준이다. faulted L12 ADD/returned-state 표현 범위, 실제 padding/행/traffic은 별도다.

| L | 검사/GEMV | 실제 품질의 현재 근거 | 새 native healthy 비용 | joint 선택 상태 |
|---:|---:|---|---|---|
|1|8,387,584|실제10pair pooled1%99.280%; 평균/개별 pair claim 범위 구분|미측정|품질 후보, native 비용·faulted bridge OPEN|
|2|4,193,280|같은 cohort pooled1%96.545%|미측정|현재 real 평균에서1%99% 지원 근거 부족; 비용 단독 이득으로 목표를 대체하지 않음|
|4|2,096,128|기존 실제 MC 완료; 이번 상세 cut 재귀 미열람|M0 260.219s, M1 627.538s, CHECK694.017s; P0도healthy|사용자 기본군 유지. healthy timing과 faulted 품질의 joint qualification OPEN|
|8|1,047,552|기존 실제 MC 완료; 같은 읽기 경계|M0 258.300s, M1 622.021s, CHECK656.034s; P0진행 snapshot|정상 비용은 낮음. reliability까지 우수하다는 결론 아님|
|12|699,392|기존 실제 MC 완료; 다른 DAG/폭 범위 보존|미완료|기본군 유지, native 결과와 faulted closure OPEN|

L1/L2의 수치는 [완료 real/random 게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md)에서 가져왔다. 이 비율은 선택10 W/x의 기술 통계다. 전20k 독립/seed coupling·pair별 bound·새 prompt 일반화 문제를 normal timing으로 해결하지 않는다.

기존40-bit transport/Q16 compact DEC g4의 generic primitive152,334는 회로 reference다. actual MHz/PDKarea/native whole-top 또는 faulted queue 구현의 인증이 아니다. [기본 평가군·회로 경계](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

**PROPOSED 선택 규칙:** 동일 μ,p,산술/부호/상태·자원 범위에서99% 품질을 지원하는 후보 중 added GEMV latency·실제 repair·전체 회로 비용의 nondominated 구성을 선택한다. 지금의 healthy 결과로는 L4→L8의 정상 비용 감소를 인정할 수 있다. L1의 실제 품질 장점과 L8의 healthy 비용을 합쳐 “그 비용으로99%”라는 구성을 만들지는 않는다.

## 8. 가정·미해결 위험

| 항목 | 상태·해석 |
|---|---|
|7case 완료·gold·무결성|게시된 검증 PASS. 이 pass는 raw stats/배열 재전수 감사 아님|
|P0_FULL 명칭|완료 L4도HEALTHY_P0. mode 이름만으로 faulted evidence가 되지 않음|
|baseline 공정성|동일16MAT 한도에서 M0출력32 vs 보호출력16. idle MAT baseline으로 분모를 바꾸지 않음|
|R setup|측정 밖. fixed-W 재사용/초기 적재·전처리 amortization은 별도|
|finite queue|healthy peak2는 사례 관측. alarm burst·service·ACK release envelope 미측정|
|산술·fault graph|clean output 동일성과 실제 MAJ fault-equivalence 구분. 폭/bit-index/decoder/feedback 호환 필요|
|quality 범위|MC의 real10pair와 native synthetic fixture는 다름. raw INT와 model endpoint/PPL도 별도|
|비용 분해|mode 차이는 독립 서비스가 아님. shared resource/overlap 때문에 단순 합산·삭제의 causal 해석 주의|
|clock/모델|500MHz sensitivity·controller/직렬DDR/ideal MAT 모델. silicon calibration 없음|
|extrapolation|두 점 fit은 L1/L2·L12 latency 추정/오차범위가 아님|
|진행 상태|L8P0·L12·추가 controls 미완료는 관측 시점 상태. 이 pass는 live polling하지 않음|
|범위 확장|storage/control/feedback fault·retry/T>0·새 code를 비용을 위해 도입하지 않음|

## 9. 가장 작은 다음 작업 하나

**PROPOSED — 기존 완료 L4의 M0/M1/CHECK ROI+counter differential ledger 한 개.**

CURRENT가 개별 저장 증거를 직접 지시하는 범위가 마련되면, 이미 끝난 세 mode의 기록만 read-only로 묶는다. case/DATA hash와 ROI 시작·종료, MAT 배치/출력 batch 수, packing/staging, MUL/ADD, LC/GB·capture·normal CHECK/ACK·whole-wave wait·drain, 제외된 R-prep를 동일 단위의 **한 표**에 배치한다.

이 표의 목적은 큰 M1−M0 증분과 CHECK−M1 증분의 범위를 설명하는 것이다. interval이 보존된 곳만 overlap/critical path를 판단하고, aggregate counters만으로 component 시간을 독립 복원하지 않는다. 누락된 원인은 UNIDENTIFIABLE/OPEN으로 둔다. real MC와 native fixture/µProgram의 알려진 차이는 scope 열에 적고, 새 대형 campaign을 prerequisite로 만들지 않는다.

이는 이미 physical payload/handshake가 없어 식별 불가였던 과거 trace 전체를 다시 재구성하자는 요청이 아니다. 새 MC·fault 재생·native build·실행 중 L8P0 조회가 필요하지 않다. 기존 자료 한 번의 mode 비교가 “추가 checker보다 보호 계산/배치/이동을 먼저 볼 것인가”를 직접 바꿀 수 있다. 오늘은 하위 기록을 재귀적으로 읽거나 이 제안을 queue/scheduler에 등록하지 않았다.

## 10. 읽기·검산 provenance

RESEARCH_CONTEXT·00_core 세 파일 전부·CURRENT를 먼저 main에서 가져왔다. context v0.23/core/workflow는 이전 읽기와 SHA가 같음을 확인했고, CURRENT의 Nov7 gem5 완료7구성 추가를 읽었다. 이후 CURRENT가 직접 연결한 아래 관련 파일만 선택했다. publication의 하위 CSV/stats/source tree를 재귀 탐색하지 않았다. 문헌은 위 primary source 두 개의 해당 모델/queue 정리만 사용했다.

| main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/10_workspace/CURRENT.md) | db4a6eba5f0d7f9b8c0159590fc1024a5cc58651 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/publication/2026-11-07_gem5_completed_cases/README.md) | 2f168c949b46b396c03614f4faae6733c2b75676 |
| [30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) | bb980978aa9273a76bd68ab1fae0ac600f588e16 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/2de36b2f4eed77f2fc17935ff027a102005f9aa6/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |

결정론적 검산: 네 mode의 시간 차이·비율·증분 share, same-timebase per-call·II1 service work, 두 점 affine fit, g4 binary-tree call 수. 이는 새 simulation 또는 fault 품질 sampling이 아니다.

문헌 사실은 gem5의 functional/timing·trace 경계와 network-calculus의 가정 있는 backlog 정리다. 여기의 mode 차이 해석·conditional endpoint·fit의 식별성·joint-profile 조건·후속 ledger는 보고서의 DERIVED/INFERENCE/PROPOSED다. 새 결과·제안을 CONFIRMED로 승격하지 않았다.
