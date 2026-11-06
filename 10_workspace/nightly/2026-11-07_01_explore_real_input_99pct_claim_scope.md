# Explore — 실제 입력 L1의 99.280%가 어느 g/L 선택을 뒷받침하는가?

- 날짜: **2026-11-07, Asia/Seoul**. Trigger: 2026-11-06T15:58:22.897Z.
- 읽기 기준: main **504477ac74343585b9c1ad1ec1de7aa512da4127**.
- 상태: **완료 결과의 공개 요약 분석·수학 검산 완료**. 상세 pair별 cut/seed binding·native 비용은 아래 범위에서 OPEN이다.
- SOURCE-BACKED / DERIVED / INFERENCE / PROPOSED를 구분한다. 새 제안을 CONFIRMED로 승격하지 않는다.
- 이번 heartbeat의 report 작성·main 직접 commit은 해당 report의 명시적 게시 승인이다. D35의 일반 사전 승인 정책을 변경하지 않는다. 새 MC·GPU·native build·서버 polling·재실행·scheduler 변경은0이다.

## 1. 단 하나의 우선 질문과 답

> **실제 고정10입력의 L1 pooled 성공률99.280%를, 99% 목표의 g/L 선택 근거로 어디까지 사용할 수 있는가?**

**INFERENCE — 정확한 현재 표현은 “이10개 고정 integer W/x 쌍의 등가중 관측 성공률99.280%”다.** 모든 pair의99% 인증, 모든 실제 decode 입력의99%, 모델 accuracy/PPL 또는 native 성능으로 확대할 수 없다. 기존 후보 선택에는 **평균 대상과 독립 표본 단위**를 명시해야 한다.

새 결과로부터 바로 얻는 중요한 결론은 두 가지다.

1. **DERIVED:** L1의1% cut 실패는144/20,000이다. 각 pair2000회·one-sided95% exact binomial 하한으로99%를 지원하려면 실패≤12여야 한다. 144>10×12이므로 **열 pair 전부가 이 pointwise 인증을 통과하는 것은 불가능**하다. 이는 참 성공확률이99% 미만인 pair가 반드시 있다는 결론과 다르다.
2. **DERIVED / 조건부:** 20,000개의 fault 결과가 서로 독립이면, pair별 확률이 달라도 등가중 평균에 대한 보수적95% lower bound는 **99.1237%**다. 그러나 pair 사이 fault stream coupling을 확인하지 않은 상태에서 그 가정을 확정할 수 없다. pair 안의2000회 독립성만 사용하고 pair 사이 임의 의존을 허용한 더 약한 bound는 **98.7145%**다.

따라서 L1은 현재 실제10입력의 **평균 품질 후보**로 중요하다. L2보다 관측1% 성공률이 **2.735%p** 높다. 이 결과를 근거로 기본 평가군 g4/L4·8·12를 없애거나, L1을 유일한 최종 설정으로 승격하지 않는다. 다른 g/L·비용의 최종 순위도 상세 증거를 읽지 않고 만들지 않는다.

## 2. main의 최신 완료 결과와 읽기 범위

**SOURCE-BACKED:** 최신 CURRENT와 직접 연결된 publication README는 다음을 제공한다.

| 항목 | 게시된 상태·분모 |
|---|---|
| DEC g4/L1·2 실제·난수 | **DONE44,000/44,000**,5500/5500job,2026-11-06 08:16:17KST 종료 |
| 실제 입력 | 사전 선택10 W/x 쌍, 각 L·각 pair2000회: L당20,000회 |
| 난수 입력 | fresh uniform signed INT8 W/x, 각 L2000회 |
| outputs | M0/M1/P0 최종 vector132,000개, 원본 감사·게시 SHA 검증 PASS |
| 기존 실제 L4/8/12 | 60,000회 완료 결과 보존 |
| gem5 | smoke15건·full L4 M0/M1/CHECK_ONLY_HEALTHY3건 golden PASS, **P0_FULL 진행 snapshot**; 전체완료 아님 |

[CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/10_workspace/CURRENT.md), [최종 L1/2·gem5 게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md), [L1/2 입력·정책·pairing 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md).

publication README의 **P0 whole-vector relative L2** 비율을 정수 건수로 환산했다. n=20,000이면0.005%가1회이므로 게시한 세 자리 %로 각 정수 건수를 복원할 수 있다.

| 입력·L | n | ≤1% 성공 / 실패 | ≤2% 성공 / 실패 | ≤3% 성공 / 실패 |
|---|---:|---:|---:|---:|
| 실제10쌍·L1 |20,000|19,856 / **144**|19,903 / **97**|19,931 / **69**|
| 실제10쌍·L2 |20,000|19,309 / **691**|19,526 / **474**|19,659 / **341**|
| fresh 난수·L1 |2000|2000 /0|2000 /0|2000 /0|
| fresh 난수·L2 |2000|2000 /0|2000 /0|2000 /0|

이는 **게시된 완료 결과**다. 새 sampling 결과가 아니다. 옛11,312회 RUNNING snapshot을 현재 상태로 재사용하지 않는다.

**읽기 경계:** 위 README가 다시 연결하는 cuts.csv/trial_metrics/seed manifest는 CURRENT에 직접 연결되어 있지 않아 이번 pass에서 재귀적으로 읽지 않았다. 따라서 어떤 이름의 pair가 실패했는지, 두 L의 실제 discordant table, 실제 alarm/repair 비용은 아직 확인하지 않았다. README의 “독립 감사 PASS”는 검증 계산의 독립성을 말하며, 그 표현만으로 모든 Monte Carlo draw의 통계적 독립성을 증명하지 않는다. job5500개·vector132,000개를 독립 trial 수로 사용하지 않는다.

PIM H0/H1 완료 게시도 CURRENT의 새 증거로 확인했다. 그 조건부-F 재가중·p_eff는 PuD MAJ 확률과 다른 실험이다. 관련 문서는 기존 PuD 야간 focus를 보존하므로, 오늘은 이 PuD g/L 선택에 집중한다. [PIM 별도 완료 경계](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md).

## 3. 99%의 대상부터 수학적으로 고정한다

**SOURCE-BACKED:** 현재 PuD는4096² signed INT8, DEC g4/t2/r4, p=1.7×10⁻⁶의 homogeneous IID MAJ bit-output flip proxy다. R=KW의 정상 exact 전처리, full product·전체 tree reduction의 PuD 실행, 정확 T=0, 정상 별도 corrector, no retry, 전체 raw DATA+CHECK DUE 유지, atomic full-tuple feedback 후 부모 진행을 유지한다. [기본 구조](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [실제 L1/2 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md).

고정 pair i의 gold를 y_i, fault realization을 F라 하자. c는 g,L,code,폭,DAG,decoder/feedback을 포함한 설정이다.

$$
p_i(c,\epsilon)
=\Pr_F\left[
\mathrm{return}\land
\frac{\|\widehat y_i(c,F)-y_i\|_2}{\|y_i\|_2}
\le\epsilon
\right].
$$

실제10쌍을 각2000회 반복한 관측 평균은 다음 대상의 불편 추정량이 될 수 있다.

$$
\mu_c=\frac1{10}\sum_{i=1}^{10}p_i(c,\epsilon).
$$

독립성은 평균의 기대값보다 **신뢰구간과 검정**을 정하는 데 중요하다. 실제 운영 weight가 w_i이면 대상은 μ_c(w)=Σ_i w_i p_i이며, 현재 같은 quota가 그 weight를 자동 재현하지 않는다.

| 99% 주장 | 수학적 대상 | 이번 pooled 비율만으로 가능한 것 |
|---|---|---|
| 이10쌍 등가중 평균 | μ_c | 관측값은 계산 가능. CI는 seed 의존 계약에 조건부 |
| 이10쌍 중 최악 pair | min_i p_i | pooled만으로 개별값 불명. 아래 count 제약은 가능 |
| 열 pair가 한 번씩 모두 성공 | Pr(∩_i success_i) | 평균이나 min과 다름. joint fault coupling 필요 |
| 전체 decode bank/새 prompt | 새 operand 분포에 대한 기대 | 선택10쌍을 넘어서는 일반화 증거 필요 |
| 모델 품질·native 신뢰성 | 모델/task·물리 channel·실제 실행 | raw-int MC와 별도 OPEN |

이 구분은 **모든 pair99%를 새 필수 목표로 지정하는 것**이 아니다. 사용자 목표가 등가중 평균인지 다른 workload 평균인지에 맞춰 claim을 붙여야 한다. worst-pair 조건은 다른 검토 대상이다.

DUE는 raw 결과를 계속 반환할 수 있다. 그 결과가 ε 안이면 numeric quality 성공일 수 있으나 exact repair로 부르지 않는다. wrong accepted·오정정·DUE 카운터를 numeric cut으로 지우지 않는다. zero norm 및 invalid/partial result의 기존 사전 분류를 보존한다. q_proj/out_proj의 scale/bias/requantization 이후 품질, accuracy/PPL은 여기의 raw metric에 포함되지 않는다.

## 4. aggregate만으로도 알 수 있는 pair별 인증 한계

### 4.1 n2000의 정확한 gate

**REFERENCE:** Clopper–Pearson은 해당 binomial sampling model에서 tail을 역산해 repeated-sampling coverage를 구성한다. 서로 다른 p_i의 stratified 고정 quota 합을 무조건 하나의 exact binomial로 부를 수 없다. [Clopper–Pearson1934, 원 논문 DOI](https://doi.org/10.1093/biomet/26.4.404), [NIST one-sided exact-binomial 문서](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm).

**DERIVED:** 고정 pair에서 m=2000 독립 동일-law fault trials, 실패 f일 때 one-sided95% lower bound≥0.99를 지원하는 최대 f는 **12**다. p_success=0.99의 경계에서

$$
\Pr_{\mathrm{Bin}(2000,0.01)}(F\le12)
=0.03830767761,
$$

$$
\Pr_{\mathrm{Bin}(2000,0.01)}(F\le13)
=0.06517772367.
$$

tail inversion의 lower bound는 각각 **99.02968055%**와 **98.96855319%**다. 고정 L1·1% cut에서 모든10pair가 통과하려면 총실패≤120이 필요하다. 게시된144는 이 필요조건을 넘는다.

**결론의 정확한 세기:** “전 pair를 이 절차로 인증할 수 없다”다. “참 p_i가 모두99%일 가능성이 없다”거나 “99%를 못 하는 물리 하드웨어다”라는 주장은 아니다.

### 4.2 같은 pooled 수치가 숨길 수 있는 범위

**DERIVED / 가능한 배분 예시, 실제 pair 결과가 아님:**

- 실패를 [15,15,15,15,14,14,14,14,14,14]로 나누면 총144다. 모든 empirical 성공률은99%를 넘지만 **각 pair의 pointwise99% 인증은0개**다.
- [144,0,0,0,0,0,0,0,0,0]이면 같은 pooled99.280%지만 인증9개, 최악 empirical 성공률은 **92.8%**다.

총144만 알 때 최악 empirical pair 성공률의 sharp 범위는

$$
92.8\%\le\min_i\widehat p_i\le99.25\%.
$$

이는 empirical 범위이며 참 min_i p_i의 confidence interval이 아니다.

같은 방식으로 실패13개 이상이면 해당 gate를 통과하지 못한다는 count 제약을 적용하면 다음을 얻는다.

| L1 quality cut | 총실패 | pointwise99% 인증 pair 수의 가능한 범위 |
|---|---:|---:|
|1%|144|**0–9**|
|2%|97|**3–10**|
|3%|69|**5–10**|

예를 들어97개 실패로 인증을 못 하는 pair를8개 만들려면 최소8×13=104개가 필요하므로 적어도3개는 통과해야 한다. 이름을 알 수는 없다. 이 표는 알려진 시험절차에서 **통과 가능한 개수의 산술 제약**이며, 이름 모를 참 성공확률 벡터에 대한 joint95% 주장이 아니다.

### 4.3 fixed-L conjunction에는 불필요한 multiplicity 비용을 붙이지 않는다

**DERIVED:** 고정 L에 대해 “모든 p_i>0.99”라는 하나의 threshold 결론을 원하면

$$
H_0:\min_i p_i\le0.99
$$

의 intersection–union test를 쓸 수 있다. 모든 pointwise α=0.05 검정을 통과할 때만 H0를 기각한다. H0 아래에는 적어도 하나의 i0가 p_i0≤0.99이므로

$$
\Pr(\text{전부 통과})
\le\Pr(i_0\text{의 오기각})\le0.05.
$$

이 **고정-L 단일 conjunction**에는 pair 간 독립성이나 Bonferroni 보정이 필요하지 않다. min_i b_i는 참 최악 index를 사용해 min_i p_i의 유효한 one-sided lower bound가 된다. 반면 각 p_i의 모든 interval이 동시에 덮인다는 vector coverage, 관측 뒤 L을 선택하는 절차, 미래 열 번의 joint success는 다른 주장이다.

따라서 여기의 gate 실패를 설명하는 데 불필요하게 더 엄격한 family correction을 도입하지 않는다. 이미144>120이라 fixed-L IUT도 통과할 수 없다.

## 5. 평균99%는 독립성 계약에 따라 판정이 달라진다

### 5.1 20,000개가 모두 독립이면

**REFERENCE + DERIVED:** 독립 Bernoulli의 평균 확률을 μ라 하면, 개별 확률이 달라도 exponential MGF의 concavity로

$$
\Pr(\widehat\mu\ge x)
\le\exp[-N D(x\|\mu)],
\qquad x>\mu,
$$

$$
D(x\|\mu)=
x\log\frac{x}{\mu}
+(1-x)\log\frac{1-x}{1-\mu}.
$$

를 얻는다. 독립성으로 MGF를 분해한 뒤 평균 mean으로 bound하는 원리는 [Hoeffding1963, §4/Eqs.(4.3)–(4.7)](https://doi.org/10.1080/01621459.1963.10500830)에 근거한다. [원문 PDF](https://www.cs.rpi.edu/academics/courses/spring06/random/hoefding.pdf). 현재 수치·고정 fixture 해석은 이 보고서의 조건부 계산이다.

N=20,000,x=0.9928,μ=0.99이면 tail 상한은 **0.0001546213**이다. N D(x||b)=log20을 푼 one-sided95% lower b는 **0.9912367364**다. 이 bound는 heterogeneous fixture p_i를 허용한다. common-p pooled Clopper–Pearson을 임의로 exact라고 부르는 방식과 구분한다.

다만 모든20,000개 draw의 독립성, 각 trial의 frozen law와 분모가 확인되어야 한다. 같은 seed를 L1/L2 사이 공유하는 것은 각 L의 marginal 독립성을 곧바로 깨지는 않지만, **다른 fixture 사이** stream을 공유하는지는 별도로 확인해야 한다.

### 5.2 각 pair 안의2000회 독립성만 쓰면

**DERIVED — dependence를 허용한 보수적 balanced-block bound.** S_i가 pair i의 성공 횟수이고 m=2000,J=10이라 하자. pair 사이에는 임의의 의존을 허용하되, 각 pair 내부는 Bin(m,p_i)인 조건이다. Hölder 부등식으로

$$
\mathbb E e^{\lambda m\widehat\mu}
=\mathbb E\prod_i e^{\lambda S_i/J}
\le\prod_i
\left(\mathbb E e^{\lambda S_i}\right)^{1/J}
\le(1-\mu+\mu e^\lambda)^m.
$$

따라서 같은 KL 형태를 **N=m=2000**의 exponent로 얻는다. 이는 generic effective-n 대입법이 아니라, 동일 quota의 특별한 보수적 유도다. 공통 seed가 다른 index와 복잡하게 얽혀도 pair 내부 law가 유지되면 이 bound를 사용할 수 있다.

L1·1%에서 μ≤0.99 아래의 tail 상한은 **0.4158406387**, lower95% bound는 **0.9871445685**다. 이 bound로 평균99%를 지원할 수 없다. bound가 보수적이라 true mean이99% 미만이라고 결론낼 수도 없다.

### 5.3 cut별 조건부 평균 lower bound

| L1 cut | 관측 평균 | 전20,000 draw 독립:95% lower | pair 내부만 독립·pair간 임의 의존:95% lower |
|---|---:|---:|---:|
|1%|99.280%|**99.1237%**|**98.7145%**|
|2%|99.515%|99.3847%|99.0304%|
|3%|99.655%|99.5434%|99.2285%|

각 칸은 **해당 sampling 조건의 pointwise bound**다. 선택 뒤에 여러 칸을 골라 family 전체를 인증했다는 결과가 아니다. 보수적 의존 bound 아래에서도2/3%의 fixed-mixture 결과는1%와 다른 결론을 낼 수 있다.

L2는 동일한 pair-내 독립 조건의 upper95% bound를 계산해도1/2/3%가 각각 **97.4533% /98.3697% /98.9101%**다. 그 조건에서 등가중 평균99%를 지원하지 않는다는 방향의 증거다. 이 수치를 native·새 prompt의 불가능성으로 이전하지 않는다.

fresh 난수2000/2000의 one-sided95% exact lower는 각 L에서 **99.85032551%**다. 그 fresh W/x+fault joint law의 결과다. 실제10pair의 누락된 개별 cut을 채워 주거나, 실제 입력이 난수보다 항상 쉽거나 어렵다는 보편적 순서를 만들지는 않는다.

## 6. operational weight와 paired 개선을 구분한다

### 6.1 작은 weight 변경도 pooled claim의 대상을 바꾼다

**DERIVED / empirical sensitivity:** 총실패 F=144<2000이고 pair별 f_i는 모른다. 새 weight w_i에 대한 empirical failure는

$$
\widehat r(w)=\sum_iw_i\frac{f_i}{2000}.
$$

aggregate만으로 허용되는 sharp 범위는

$$
\frac{144}{2000}\min_iw_i
\le\widehat r(w)\le
\frac{144}{2000}\max_iw_i.
$$

모든144개를 한 pair에 배분할 수 있기 때문이다. uniform w_i=0.1에서는0.72%로 고정된다. 한 pair weight가0.2라면 가능한 최악 empirical failure는1.44%, 성공은 **98.56%**다. 새 workload에서 실제로 그렇다는 예측은 아니며, 현재 pooled 비율이 그 weight에 대한 보장도 아니라는 산술 예시다.

aggregate만으로 모든 가능한 실패 배분에서 empirical≥99%를 보장하려면 max w_i≤**5/36≈0.1388889**가 필요하다. 이 조건은 **참 probability certificate가 아니며** 실제 운영 weight를 이렇게 제한하자는 정책도 아니다. 기존 pair별 결과를 읽으면 훨씬 덜 보수적으로 재가중할 수 있다. ten-pair support 밖의 입력에는 이 식 자체로 일반화할 수 없다.

### 6.2 L1의 평균 개선이 “regression0”을 뜻하지 않는다

**SOURCE-BACKED:** 동일 실제 pair·L의 반복은 fresh 오류를 쓰며, L1/L2 비교는 같은 frozen seed로 paired다. 기존 난수 L4/8과 새 난수 L1/2는 다른 namespace이므로 그 campaign 간 비교는 unpaired다. [L1/2 재현 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md).

**DERIVED:** 1% cut에서 j를 두 L 모두 실패한 건수라 하면, 알려진 marginals만으로

$$
0\le j\le144,\qquad
n_{10}=691-j,\qquad
n_{01}=144-j.
$$

여기서 n10은 L1만 성공, n01은 L2만 성공이다. 따라서

- L1만 성공: **547–691회**.
- L2만 성공: **0–144회**.
- discordants: **547–835회**.
- net gain은 항상547/20,000=**2.735%p**.

실제 j를 읽지 않고 “L1이 어떤 seed에서도 나빠지지 않았다”라고 할 수 없다. paired CI나 exact McNemar p-value도 실제 joint table·적용 가능한 독립 paired-unit/null 계약 없이 복원하지 않는다. 같은 seed라는 표현만으로 모든 공통 MAJ site에 같은 fault가 발생했다는 pathwise 결합도 성립하지 않는다.

또한 큰 평균 개선과 “L1 자체가99%다”는 다른 검정이다. 직접 개선량을 측정했더라도 absolute cut의 target support를 별도로 보고한다.

## 7. g/L의 신뢰성·비용 선택표에 반영한다

### 7.1 같은 산술·자원 기준을 유지한다

**SOURCE-BACKED + DERIVED:** M=N=4096,t2,r4,g4이므로 G=1024다. DATA source8, CHECK[10,11,11,11], full product16/18·19, clean nominal root28/30·31을 사용한다. R=KW는 정상 exact 전처리다. packed W16MiB+R21.5MiB=**37.5MiB/module**는 원본 논리 payload이며 padding·transpose·scratch/frontier/Q16/metadata를 제외한다.

DATA+CHECK numeric products는 **33,554,432**, binary numeric ADD는 **33,546,240**이다. MAJ 수는 역할 폭별 실제 signed lowering에서 따로 계수한다. L1은 곱 사이 leaf ADD를 없애지만 multiplier 내부와 모든 upper ADD는 남는다. 이 보고서는 잔류 오류의 원인을 새로 측정하지 않았다. [폭·DAG·finite resource 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

첫 검사 leaf B=ceil(N/L), 이후 모든 upper merge를 검사하면 총 calls=G(2B−1)이다.

| M,N;t,g,L | calls/GEMV | normal1lane II1·500MHz의 service work | 현재 quality 근거·선택 해석 |
|---|---:|---:|---|
|4096,4096;2,4,1|**8,387,584**|16.775168ms|실제 pooled1%99.280%; 평균 CI는 seed 계약에 조건부. 전 pair99% 인증 불가 |
|동일;L2|**4,193,280**|8.386560ms|실제 pooled1%96.545%; 적은 calls와 낮은 관측 품질의 tradeoff |
|동일;L4|2,096,128|4.192256ms|기본 평가군, 실제 MC 완료; 이번 허용 문서에서 상세 최신 cut 미열람 |
|동일;L8|1,047,552|2.095104ms|기본 평가군, 같은 상세결과 경계 |
|동일;L12|699,392|1.398784ms|기본 평가군,341×12+4 tail; 다른 DAG/폭 검증을 count로 대체하지 않음 |

500MHz는 문서의 **ASSUMED_SENSITIVITY**이며 achieved frequency가 아니다. 위 시간은 normal engine의 calls/수락률로 계산한 service work다. PuD와 overlap될 수 있으므로 **추가 GEMV latency**로 그대로 쓰지 않는다. alarm core1·Q16 ordered ring, capture/RMW·atomic feedback·HOL/backpressure·full drain을 실제 latency에 포함해야 한다.

같은 code/40-bit transport/Q16 g4 회로를 공유하는 범위에서 기존 generic primitive **152,334**는 회로 reference다. 실제 workload alarm mix·L12 faulted-state fit·물리 area/native MHz를 인증하지 않는다. [기본 평가군과 비용 reference](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

### 7.2 claim별 선택 규칙 — PROPOSED

실제 평균 workload weight w를 사용하는 선택은 다음처럼 쓸 수 있다.

$$
c^*\in\arg\min_c
\mathrm{Cost}_c(w)
\quad\text{s.t.}\quad
\mathrm{LCB}[\mu_c(w)]\ge0.99.
$$

Cost는 추가 end-to-end latency, 실제 repair 동작, 회로 비용의 vector/Pareto 비교다. alarm mix가 operand에 의존하므로 품질을 real weight로 평가하면서 비용만 다른 입력 분포의 평균으로 확정하지 않는다. 정상 calls는 계산할 수 있지만 실제 alarm·전송·대기 시간은 읽은 증거에서 OPEN이다.

사용자 목표가 fixed-fixture worst case라면 제약은 min_i b_i(c)≥0.99가 된다. 다른 제약의 최적값을 원래 목표의 최적값으로 부르지 않는다. 오늘은 그 목표를 새로 지정하거나 runtime 입력별 L selector를 채택하지 않는다.

**현재 판단:** g4/L1은 현재10쌍 평균 후보로 유지할 가치가 크며, 관측 평균에서는 L2보다 높다. 평균1%99%의 확정 문구에는 seed 독립성/claim scope를 붙인다. 개별 pair99%를 원하면 현재 aggregate만으로 전부 지원할 수 없다는 점은 이미 결정적이다. g4/L4·8·12는 사용자 기본 평가군으로 보존하며, 자세한 cut·동일 자원 비용을 읽기 전 전체 winner를 만들지 않는다.

## 8. 가정과 미해결 위험

| 항목 | 상태·해석 |
|---|---|
| main 완료 결과의 무결성 | 게시된 job/source/report SHA 감사 PASS. 이번 pass는 원시 vector를 재전수 감사하지 않음 |
| pair 내부 trial law | 고정 W/x·fresh 오류 반복이라는 선언에 근거. 이를 위반하면 개별 binomial gate도 재검토 |
| pair 간 RNG coupling | 정확한 field/key/stream construction 미열람. 전20k 독립 bound는 조건부 |
| 개별 pair 이름·cut·joint table | CURRENT 직접 링크 밖이므로 이번에 열람하지 않음 |
| 목표 weight | 현재는10pair등가중. module/prompt 균형이나 deployment weight로 가정하지 않음 |
| source p | MAJ1.7e-6 IID proxy. 실제 physical BER로 이전하지 않음 |
| 복구 정책 | T0/no retry/raw whole-tuple DUE/atomic commit 유지. gold 대체·clipping·T>0로 성공률을 올리지 않음 |
| faulted-state 산술 | clean 폭·p0 pass와 faulted DUE/ADD closure를 구분. L12 및 old MC/native graph 호환성 OPEN |
| raw metric의 범위 | quantized model endpoint·accuracy/PPL과 다름. 성공률이 높아도 wrong accepted/DUE 기록 보존 |
| 비용 | native full 진행 snapshot. 500MHz/generic cells는 MODEL/reference |
| post-selection | fixed-L inference와 결과를 보고 L을 고르는 family/heldout 절차를 구분 |
| 새로운 오류 원인 | control/feedback/storage를 현재 건강한 경계 밖의 새 fault로 추가하지 않음 |

## 9. 가장 작은 다음 작업 하나

**PROPOSED — 완료 cuts와 RNG binding의 read-only claim 감사 한 번.**

CURRENT가 해당 상세 자료를 직접 지시하는 범위가 마련되면, 기존 완료 자료만으로 (fixture hash,L,trial seed,pass cut)를 결합하고 fault stream의 fixture/rep/role key를 확인해 **한 개의 scope-labelled qualification table**을 만든다. 새 MC·서버 active-run 조회·fault 재생·재합성은 필요하지 않다.

그 표에는 pair별 n/pass/pointwise bound, fixed-L min bound/IUT, 실제10pairweight 평균과 적절한 dependence bound, L1/L2 discordants 및 적용 가능한 선택 family를 함께 둔다. 전20k 독립인지 shared-seed 구조인지 확정하지 못하면 두 조건부 bound를 보존한다. root/cut 자료로 multiplier 원인이나 causal MAJ trace를 만들어 내지 않는다.

이것이 오늘 새 실험을 추가하는 것보다 작은 다음 작업이다. 현재 main에 이미 있는44,000개 결과가 지지하는 문구를 정밀하게 만들 수 있다. 이번 pass에서는 재귀 읽기를 하지 않았으며 audit/queue/scheduler를 새로 실행·등록하지 않았다.

## 10. 읽기·계산 provenance

RESEARCH_CONTEXT, 00_core 세 파일 전부, CURRENT를 먼저 main에서 가져왔다. context v0.23/core/workflow는 이전 읽기와 SHA가 동일함을 확인했고, CURRENT의 Nov6 완료·게시 추가 내용을 읽었다. 이후에는 CURRENT가 직접 연결한 아래 관련 파일만 선택했다. publication의 하위 CSV/manifest나 다른 tree를 재귀 탐색하지 않았다. D35는 본 heartbeat가 명시적으로 승인한 report 저장 범위에서 준수한다.

| main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/10_workspace/CURRENT.md) | dd34d4e672158f1bde8d764394dcfd7f98b94ff2 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) | bb980978aa9273a76bd68ab1fae0ac600f588e16 |
| [30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md) | ada358c74b6199e9d9974ff9aee4cb22ae68c163 |
| [30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE/README.md) | e64a5d98a30f34168c4f923ebb37e5ac992f5556 |
| [30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md) | 9ab8e0a430496704b34830450fc96f93c06b4962 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/504477ac74343585b9c1ad1ec1de7aa512da4127/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |

결정론적 검산: 게시 percent→정수 건수; Bin(2000,.01) recurrence의 cutoff12/13; 가능한 실패 배분과 인증 개수 범위; KL tail/양측 방향의 one-sided bound 수치; paired Fréchet 범위; 재가중 bound; G(2B−1)·500MHz service work. 새 Monte Carlo 표본을 만든 계산이 아니다.

문헌이 뒷받침하는 것은 exact-binomial 절차와 independent bounded-variable의 exponential bound다. fixed-fixture interpretation·Hölder 보수 bound·aggregate의 인증 한계·선택 규칙은 이 보고서의 명시적 조건부 유도/PROPOSED다. 어떤 proposal도 CONFIRMED로 승격하지 않았다.
