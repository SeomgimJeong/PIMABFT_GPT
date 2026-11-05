# Explore — 완성곱 checkpoint를 L1/2까지 당겼을 때의 신뢰성 경계

- 날짜: **2026-11-06, Asia/Seoul**. Trigger: 2026-11-05T15:58:29.527Z.
- 기준 main: **fac598dc2c33ef50209b835053878ce4c815cdf6**.
- 상태: **분석·결정론적 검산 완료 / 실제 성공률·원인별 빈도는 아래 근거 범위에 한정**.
- 새 제안은 **PROPOSED**다. 어떤 설계도 CONFIRMED로 승격하지 않는다. 이 heartbeat의 report 작성·main 직접 commit 지시는 해당 파일의 명시적 게시 승인이다. D35의 일반 사전 승인 정책을 자동 게시 권한으로 확대하지 않는다.
- 이번 실행: 허용 문서와 공개 원문 읽기, 작은 exact 산술/유한 확률 검산만 수행. 새 fault MC·GPU·native build·서버 상태 polling·재시작·sampling·scheduler 변경은0이다.

## 1. 단 하나의 우선 질문

> **완성곱 뒤의 검사를 L1/2까지 당길 때, 99% 품질 목표를 판단할 올바른 신뢰성 경계는 무엇인가?**

**INFERENCE — L1은 완성곱 내부의 오류 노출을 없애지 않지만, 그 사실만으로 99% 품질의 실패 바닥을 주장할 수는 없다.** L을 줄이면 첫 검사 전 묶이는 곱과 ADD가 줄어든다. 이미 실행하는 모든 상위 ADD와 각 완성곱 내부의 MAJ는 남는다. 각 checkpoint가 정정 반경 안에서 시작·종료하면 전체 exact 복구를 보장하는 충분조건을 계산할 수 있다. 그 조건 밖에서는 DUE·오정정·상쇄·마지막 numeric quality를 실제로 구분해야 한다.

이 질문을 택한 직접 이유는 최신 CURRENT가 **실제 L4/8/12 MC 완료**와 **L1/2 비교 진행**을 함께 게시했기 때문이다. 이제 “L을 더 줄이면 자동 해결된다” 또는 “L1에서도 틀리면 곱셈기의 고유 한계다”라는 해석이 선택을 왜곡할 수 있다. 둘 다 현재 증거만으로 성립하지 않는다. 기존 기본 평가군 g4/L4·8·12는 보존하고, 새 L1/2를 이미 승인된 별도 비교로 다룬다.

### 최신 상태를 과거 서술보다 우선한다

**SOURCE-BACKED — 게시 snapshot 2026-11-05 19:24 KST:**

| 항목 | 게시된 실제 상태 | 해석 경계 |
|---|---|---|
| 실제 OPT decode DEC g4/L4·8·12 | **DONE 60,000/60,000**; 사전 선택10쌍×3L×각2000 | 여섯 W/1000입력 전체가 아니라 **고정10 W/x 쌍의 조건부 반복** |
| 난수 DEC g2/4/8×L1/2/4/8 | **DONE 24,000**;12셀 각 fresh2000 | benchmark12개 별도, 실제 입력과 합치지 않음 |
| 난수 SEC g2/4×L1/2 | **DONE 8,000** | DEC와 다른 campaign/code, 독립 표본 |
| 후속 g4/L1·2 실제·난수 | **RUNNING snapshot 11,312/44,000** | 중간 상태이며 이번 pass에서 현재 서버 상태를 조회하지 않음 |
| gem5-CIMD | native controls·15-case smoke DONE, **native_full RUNNING** | MC 완료와 native 전체 완료·물리 BER·PPL은 별개 |

근거: [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/10_workspace/CURRENT.md), [게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/publication/2026-11-05_execution_update/README.md), [L1/2 실행·검증 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md), [완료 DEC](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-02_dec_small_group_confirmation/README.md), [완료 SEC](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-02_sec_small_group_confirmation/README.md).

**읽기 경계:** CURRENT가 직접 연결한 위 문서는 읽었으나, publication README가 다시 연결하는 세부 report/CSV/raw를 재귀적으로 열지 않았다. 따라서 이 pass는 최신 완료 표본의 실제 cut별 성공 건수·평균·winner를 추측하지 않는다. DONE은 실행 완료이지 99% 충족이라는 뜻이 아니다. 오래된 pilot16회가 새 fixed2000을 대신하지도 않는다.

PIM H0/H1·낮은 p_eff 요청도 최신 context에 있으나, 그 기록은 **기존 PuD 야간 focus를 보존**한다고 명시한다. 오늘은 T=0 외부 정정기 기준 PuD g/L 선택에 집중한다.

## 2. 보호하는 것은 MAJ 개수가 아니라 numeric tuple의 오류 좌표다

**SOURCE-BACKED:** 현재 baseline은 4096² signed INT8, 완성곱과 전체 tree reduction을 PuD에서 수행한다. DEC g4/t2/r4이며 R=KW는 건강한 호스트의 exact 전처리다. DATA와 CHECK는 각자의 넓은 폭으로 계산한다. 첫 L항 이후 **모든 upper merge/root**도 검사한다. T=0, no retry, DUE/표현 불가 후보는 **원래 raw DATA+CHECK 전체**, 성공 정정은 full tuple atomic commit 후 부모 진행이다. MOV/input storage/control/capture/external corrector/feedback은 현재 fault-free 가정이며 무비용 가정은 아니다. [기본 구조](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [고정 fault/복구 config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json).

그룹·노드 v의 정상값을 다음처럼 쓴다.

$$
z_v^*=
\begin{bmatrix}y_v^*\\Ky_v^*\end{bmatrix},
\qquad
H=[K\mid-I_4],
\qquad Hz_v^*=0.
$$

8개 integer 좌표 중 DATA/CHECK를 합쳐 실제 다른 값이 된 수가 Q_v다. 정확한 H에서 임의4열이 독립이면 **Q_v≤2**의 임의 값 오류를 정정할 수 있다. 이는 “MAJ fault 두 개”나 “DATA 두 개+CHECK 추가 오류”의 보장이 아니다.

초기 ABFT 원문도 계산 배치가 고장 영향을 제한해야 한다고 설명하며, 고장 모듈 재사용이 여러 결과를 오염시키거나 checksum-consistent 패턴을 만들 수 있음을 다룬다. 현대 PuD MAJ proxy로의 이전은 별도의 전파 가정이다. [Huang–Abraham 1984, §§II–III/V, pp.519/521/525–526](https://doi.org/10.1109/TC.1984.1676475), [확인한 원문 PDF](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2019/algo_hpc/articles-2019/abft.pdf).

최소거리와 정정 반경의 구분은 표준 부호 이론의 2t<d 조건이다. 이를 현재 exact integer H에 적용하는 근거는 kernel의 nonzero vector가 최소5좌표를 차지한다는 rank 조건이지, 유한체 decoder를 그대로 사용한다는 가정이 아니다. [Forney, MIT RLE TR440, §2.1/Eq.(11), 1965](https://ntrs.nasa.gov/citations/19660011586).

**구별할 사건:**

- F: 실제 주입한 MAJ bit-output flip 수.
- A_i: 역할 i의 새 계산 cone에 적어도 하나의 주입이 있음.
- Q: gold와 실제 다른 numeric DATA/CHECK 좌표 수.
- decoder outcome: PASS/CORRECTED/DUE/표현 불가, 실제 committed tuple.
- 최종 outcome: exact 또는 wrong, 상대 L2 1/2/3% pass/fail.

상위 노드에 이미 wrong child가 들어오면 Q는 새로운 fault만의 함수가 아니다. DUE 후 raw가 나중에 상쇄/복구될 수도 있고, wrong codeword가 syndrome0으로 남을 수도 있다. 정정 반경 이탈을 곧바로 최종 품질 실패로 세지 않는다.

## 3. L1이 바꾸는 위치와 바꾸지 않는 일

**DERIVED / 단일 역할의 논리 tree:** N항을 첫 검사 leaf B=ceil(N/L)개로 나눈다. 각 leaf 길이를 ℓ_b라 하면 Σℓ_b=N이다.

$$
\text{첫 검사 전 ADD 수}
=\sum_b(\ell_b-1)=N-B,
$$

$$
\text{검사된 upper ADD 수}=B-1,
\qquad
\text{전체 ADD 수}=N-1.
$$

L1에서는 완성곱마다 첫 검사하므로 leaf 내부의 **곱 사이 ADD가0**이다. 그러나 multiplier 내부 partial-product/carry/ADD 작업은 아직 같은 완성곱 cone 안에 있다. 이후 N−1개의 upper ADD는 각각 검사하지만 여전히 PuD에서 실행한다. **ADD를 외부로 옮기거나 없앤 구조가 아니다.**

검사 횟수는 group당 B+(B−1)=2B−1이다. 첫 L항만 검사하고 upper reduction을 무보호로 두는 다른 경로에 단순 G·ceil(N/L)식을 적용하는 것과 구분한다.

| L | 첫 검사 leaf/group | leaf 내부 곱 사이 ADD/역할 | 검사하는 upper ADD/역할 | 전체 검사/GEMV |
|---:|---:|---:|---:|---:|
| 1 |4096|0|4095|**8,387,584**|
| 2 |2048|2048|2047|**4,193,280**|
| 4 |1024|3072|1023|**2,096,128**|
| 8 |512|3584|511|**1,047,552**|
| 12 |342|3754|341|**699,392**|

여기서 G=4096/4=1024다. L12는 341×12+4이고 tail도 검사하는 현행 leaf 구성의 count다. count가 같아도 internal/temporal DAG가 같다는 뜻이 아니다. 120/MAT·240/tile 제안과 global adjacent tree를 fault-equivalent로 합치지 않는다. L1/2는 공개 README상 기존128/MAT·256/tile, first check 위치를 확장한 비교다. [L1/2 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md), [L12/폭/DAG 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

같은 full-output 역할 수를 유지하면 DATA+CHECK numeric products는 **33,554,432**, numeric ADD는 **33,546,240**이다. MAJ 수는 폭·signed µProgram·DAG·materialization에 따라 따로 계수해야 한다. 특히 upstream unsigned mul8의 계수를 signed full8/10/11×8의 실제 계수로 전용하지 않는다. 명령 수와 실제 DATA 오류율도 같은 값이 아니다.

## 4. 계산 가능한 충분조건 — 첫 wrong commit의 hazard

### 4.1 가정

아래는 **DERIVED / 조건부 분석 MODEL**이며 실제 MC failure estimator가 아니다.

1. 같은 구간에 대응하는 8개 역할이 시작 시 exact하다. parent에는 실제 commit된 exact children이 들어온다.
2. 각 역할의 fresh PuD cone은 알려진 U_vi개의 faultable MAJ output 기회를 갖는다. cone 사이 MAJ fault sites는 겹치지 않고 p=1.7×10⁻⁶로 독립 반전된다.
3. source·MOV·capture·decoder·feedback은 현재처럼 건강하다. faulted bit pattern은 정의된 signed integer로 materialize되고, syndrome/후보/정정 산술은 정확하며 정답 tuple은 실제 폭에 들어간다.
4. 수정 후 전체 tuple이 소비 상태에 원자적으로 반영된다. 다른 그룹/epoch와 alias하지 않고, 유한 queue/backpressure는 진행과 drain을 보장한다.
5. 고정 graph에서 U를 빠짐없이 계수한다. width나 condition-dependent lowering이 바뀌면 그 조건의 U로 재계산한다.

shared scratch 또는 하나의 faultable operation이 여러 역할로 fanout하면 가정2의 독립-cone 식을 쓰면 안 된다. healthy 공유 x를 읽는 것 자체와 faultable 공유 내부 상태는 다르다. 새로운 control/feedback fault를 현재 model에 추가해 설명하지 않는다.

### 4.2 역할 노출로부터 first escape를 상계한다

**DERIVED:**

$$
q_{vi}=\Pr(A_{vi})=1-(1-p)^{U_{vi}}.
$$

이 식은 **주입이 한 번 이상 있음**의 확률이다. masking/overwrite/cancellation이 있으므로 실제 symbol 오류 확률로 동일시하지 않는다. clean-entry에서 Q_v≤Σ_i 1(A_vi)이고, 그 합이2이하면 DEC가 exact 복구한다. 따라서 local first wrong publication의 확률은 다음보다 작거나 같다.

$$
T_{3,v}
=\Pr\!\left[
\operatorname{PoissonBin}(q_{v1},\ldots,q_{v8})\ge3
\right].
$$

모든 checkpoint를 topological order로 놓고 **최초 wrong committed tuple**을 생각하면 그 이전 children은 exact다. root가 wrong이면 그 전에 적어도 하나의 wrong commit이 있었다. union bound와 clean-entry induction으로

$$
\Pr(\text{root wrong})
\le \Pr(\exists\text{ wrong commit})
\le \sum_{v\in V}T_{3,v}.
$$

유효 실행/반환과 위 가정이 보장될 때 ΣT3≤0.01은 **whole-GEMV exact success≥99%**의 충분조건이며, 따라서 raw numeric quality에도 충분하다. 이 bound가0.01보다 크면 **인증 불가인 상한**일 뿐, 실제99% 달성 불가가 아니다. 첫 wrong commit 후 healing을 무시하고, 실제 Q 대신 exposed roles를 세므로 보수적이다.

### 4.3 작은 p에서 유용한 closed form

e3를 세 원소 곱의 합이라 하자.

$$
T_{3,v}\le
e_3(q_v)
=\sum_{i<j<k}q_{vi}q_{vj}q_{vk}
\le p^3e_3(U_v).
$$

첫 부등식은 exposed roles의 triple 개수에 Markov/union bound를 적용한 것이고, 두 번째는 q_i≤pU_i를 사용한다. 작은 p에서 T3=p³e3(U)+O(p⁴)이나, 이 leading term을 실제 failure로 부르지 않는다.

현재 역할 폭이 DATA4개와 CHECK10 하나/CHECK11 세 개인 동일 길이 cone에서 counts가 (A,A,A,A,B,C,C,C)라면

$$
e_3(U)=
4A^3+6A^2B+18A^2C+12ABC
+12AC^2+3BC^2+C^3.
$$

넓은 CHECK의 contribution을 DATA8과 같은 u로 처리하지 않는 데 이 식을 쓸 수 있다. 전역 score H_exp=Σ_v e3(U_v)에 대해

$$
p^3H_{\rm exp}\le0.01
\quad\Longleftarrow\quad
H_{\rm exp}\le
2.035416242621616\times10^{15}
\quad(p=1.7\times10^{-6})
$$

는 위 exact-success 충분조건을 충족한다. 숫자는 **MAJ 기회수의 triple score budget**이며 측정 DUE 건수·MAJ 개수·오류확률이 아니다. 이번 read 범위에는 frozen producer의 모든 역할/노드 U가 없으므로 각 L의 score 충족 여부는 OPEN이다.

T3 자체는 256개 패턴을 매번 열거할 필요가 없다. P0/P1/P2와 tail T를 보관하고 각 q에 대해 **동시에** 갱신한다.

~~~text
T_new  = T + P2*q
P2_new = P2*(1-q) + P1*q
P1_new = P1*(1-q) + P0*q
P0_new = P0*(1-q)
~~~

네 고정 q 패널에서 이 recurrence와 2⁸개 상태의 직접 합을 검산했다. 예를 들어 q_i=0.001일 때 T3=5.579033572012×10⁻⁸이고 e3(q)=5.6×10⁻⁸이다. 이는 **알고리즘 검산용 입력**이며 실제 역할 q나 새 fault MC 결과가 아니다.

## 5. L 감소가 줄이는 bound와 남기는 노출

**DERIVED / 설명용 축약 MODEL:** 모든 역할의 complete-product count를 u, ADD count를 a=ηu로 같게 둔다. 실제 넓은 CHECK·level-dependent ADD를 대체하는 모델이 아니다. leaf ℓ의 cone은

$$
U_{\rm leaf}(\ell)=\ell u+(\ell-1)a
$$

이고, checked upper ADD 하나의 fresh cone은 a다. 이때 전역 p³e3 상한의 leading score는

$$
56Gp^3u^3
\left[
\sum_{b=1}^{B}
\{\ell_b+\eta(\ell_b-1)\}^3
+(B-1)\eta^3
\right].
$$

다음은 **L1 대비 score 비**다. 실제 성공률, speedup 또는 측정 tail의 비가 아니다.

| L | η=0: 곱 cone만 계수 | η=1/4: 동일 ADD proxy 포함 |
|---:|---:|---:|
|1|1|1|
|2|4|5.6154|
|4|16|26.3847|
|8|64|114.0773|
|12|143.875|263.0773|

L12의 정확한341×12+4 tail을 포함했다. η=0에서 긴 구간은 대략 B×(Lu)³∝N L²이므로, 적은 checkpoint가 local 반경 이탈의 보수적 score를 키울 수 있다. 하지만 이 표로 실제 L12가 L1보다143.875배 더 자주 실패한다고 말하면 안 된다.

**L1의 남는 항**은 G N개의 product-only cone score와 G(N−1)개의 upper ADD score다. L을1보다 더 짧게 만드는 것은 현재의 **완성곱 항 단위** 정의 안에서는 불가능하다. 그렇다고 미세 bit checkpoint·다른 code·복제를 새 필수안으로 요구하지 않는다.

**가장 중요한 경계:** L1의 u>0, 또는 적어도3 exposed roles 사건의 양의 확률은 **exposure의 잔존**이다. numeric failure의 양의 하한을 증명하려면 실제 reachable 잘못된 symbol pattern, decoder publication, 이후 continuation 및 최종 ε 초과까지 이어지는 사건과 그 확률을 보여야 한다. 이 pass는 그 하한을 얻지 않았다. 최종 L1 failure만 보고 multiplier가 원인이라고 분류해서도 안 된다. exact DEC는 두 좌표의 오류 크기 자체에는 제한을 두지 않는다. 저장된 first-product control에서 raw Q≤2인데 published tuple이 wrong이라면, 큰 multiplier 오류라는 설명보다 code/폭/decoder/publication 계약의 불일치를 먼저 확인해야 한다.

M,N을 늘리면 같은 local score라도 G=ceil(M/g), leaf/upper 수가 늘어 whole-GEMV 충분조건은 더 엄격해진다. g를 키우면 group 수는 줄지만 길이 g+4의 exposed triples와 CHECK 계수/폭이 늘 수 있다. 같은 role count u라는 단순 모델조차 (M/g)·C(g+4,3) 항이 생기므로 “g가 크면 항상 유리”하지 않다. 현재 g4 평가를 유지하며 새로운 g sweep을 등록하지 않는다.

## 6. 더 잦은 검사의 실제 품질은 단조라고 보장되지 않는다

**DERIVED — algebraic witness, MAJ-site 재현 결과 아님.**

현재 compact g4 matrix hash는 **72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083**다. 연결 VSC 계약의 이 profile을 사용하며, 다음 K에 대해 exact determinant70개를 검산했다. nonzero 전부, 절댓값 최소1/최대26이다.

$$
K=
\begin{bmatrix}
1&-1&-1&-1\\
1&2&-2&1\\
3&-2&1&2\\
2&2&-3&-1
\end{bmatrix}.
$$

tuple 순서는 DATA4, CHECK4이고 두 자식의 정상값은0이라고 하자. precheck raw error를 다음처럼 둔다.

$$
a=(1,0,0,0,\ 0,0,3,2),
\qquad
c=(-1,1,1,0,\ 0,0,-3,-2).
$$

- **coarse check:** 자식은 검사하지 않고 건강한 ADD 후 검사한다. a+c=(0,1,1,0,0,0,0,0)는2-sparse이므로 DEC가 정확한0으로 정정한다.
- **extra child checks:** a의 syndrome은 (1,1,0,0)이고 유일한 반경2 후보는 b=(0,0,0,0,−1,−1,0,0)다. 따라서 a−b=z=(1,0,0,0,1,1,3,2), Hz=0인 **wrong codeword**로 오정정된다.
- c의 syndrome은 (−3,−1,−1,−1)이고 반경2 integer 후보가 없어 DUE/raw다.
- 부모는 z+c=(0,1,1,0,1,1,0,0)를 받는다. 같은 syndrome으로 반경2 후보가 없어 DUE/raw이며 DATA가 wrong이다.

모든1/2-support를 열거해 full4식·정수 divisibility를 검사했고 위 결과를 확인했다. 값은 작아서 이 예시의 저장 fit이 원인이 아니다. full raw DUE와 atomic feedback을 그대로 적용했다.

**fault 분류:** a는3좌표, c는5좌표의 **복합 symbol 오류**다. 현재 IID MAJ model에서 이 raw tuple을 만드는 실제 µProgram/site/bit pattern과 확률은 확인하지 않았다. 따라서 실제 L1/L2의 통계적 순위나 최소 MAJ fault 수에 대한 반례가 아니며, DEC의 Q≤2 보장을 반박하지 않는다. 다만 반경 밖의 추가 검사에 대해 **보편적인 품질 단조 정리**를 사용할 수 없음을 보여준다. 정확히 반대인 두 raw 오류 a와−a라면 동일한 odd syndrome-only decoder 아래에서는 정정 후에도 상쇄될 수 있으므로, 그 단순 사례를 비단조 반례로 쓰지 않는다.

## 7. 현재 g/L 선택에 연결하는 방법

### 7.1 비용·산술·증거 상태

| M,N;t,g,L | source/clean root 폭 | 원본 논리 저장·전체 numeric 연산 | 검사·외부 비용의 변화 | 현재 판단 |
|---|---|---|---|---|
|4096,4096;2,4,1|DATA8/CHECK10·11; root28/30·31|W16MiB+R21.5MiB; products33,554,432·ADD33,546,240|8,387,584 calls; product마다 capture/check/commit|별도 실제·난수 후속 비교. multiplier 노출 제거 아님|
|동일; L2|동일 clean 기준|동일 논리 payload·numeric count|4,193,280 calls|L1 대비 절반 수준 calls와 실제 tail을 함께 판단|
|동일; L4|동일 clean 기준|동일|2,096,128 calls|사용자 기본 평가군 유지; 실제10쌍 MC 완료|
|동일; L8|동일 clean 기준|동일|1,047,552 calls|사용자 기본 평가군 유지; 실제10쌍 MC 완료|
|동일; L12|clean 기준과 faulted-state closure 구분|논리 원본 payload 동일; 실제 DAG/행/폭 별도|699,392 calls; tail/temporal mapping 별도|기본 평가군 유지; 실제 MC 완료가 native 폭/graph 호환성 증명은 아님|

저장량은 packed W/R만으로 padding·transpose·scratch·frontier·Q16·metadata·physical reservation을 제외한다. width는 **clean nominal**이며 비균형 L12 raw-DUE/표현 가능한 후보·faulted ADD 폭 문제는 별도 OPEN이다. 실제 데이터가 작다는 이유로 그 계약을 축소하지 않는다. [폭/매핑 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

이 count 모델에서 L1은 L4보다 약4배의 normal tuple 검사를 요구한다. shared normal lane1/II1이라는 기존 MODEL에서 normal issue만의 점유 하한은 calls 수다. 실제 capture·alarm·feedback overlap, CHECK 열 RMW, ordered Q16/HOL·backpressure·마지막 drain이 전체 latency를 정한다. 이것을 calls 비율의 latency 배율로 바꾸지 않는다. 실제 correction/오정정/DUE 빈도는 calls와 구분한다.

동일 matrix/40-bit transport/Q16 회로를 공유하는 범위에서 기존 **generic primitive152,334**는 g4 회로 reference다. L1/L2의 achieved MHz·native 지연·물리 면적 또는 L12 faulted-width fit을 새로 검증한 값은 아니다. [기본 평가군/비용 reference](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

**선택 규칙 / PROPOSED:** 고정한 workload·p·산술/decoder/graph·성공 metric에서 99%를 지원하는 L 중, 실제 added GEMV latency·실제 repair 동작·전체 회로 비용의 nondominated 구성을 선택한다. 위 sufficient exposure bound는 추가 certificate가 될 수 있으나, 그 bound를 통과해야만 유효한 MC 결과를 발표할 수 있다는 새 prerequisite는 아니다. native/physical/모델 품질 결과가 없는 칸은 각각 OPEN으로 남긴다.

### 7.2 existing saved root로 할 수 있는 비교

**DERIVED:** 동일 fixture의 M0 baseline error를 e0=M0−gold, correction innovation을 d_L=P0_L−M0라 하자. 그러면

$$
E_L=\|e_0+d_L\|_2^2
=\|e_0\|_2^2+\|d_L\|_2^2+2\langle e_0,d_L\rangle.
$$

L1/L2의 M0 동일성을 실제 audit한 경우,

$$
E_{L1}-E_{L2}
=\|d_1\|_2^2-\|d_2\|_2^2
+2\langle e_0,d_1-d_2\rangle.
$$

이는 더 많은 수정이 항상 작은 최종 energy를 만든다고 할 수 없는 이유를 root 수준에서 정량화한다. signed cross term은 **동일 출력 벡터 안에서의 실제 상쇄**이며, 다른 시행의 signed 평균으로 실패를 숨기는 계산이 아니다.

저장 root/innovation 벡터만으로 이 식과 paired pass/fail은 계산할 수 있다. 그러나 어떤 multiplier 또는 node가 최초 wrong publication을 만들었는지는 복원할 수 없다. CORRECTED/DUE 총수나 최종 norm만으로 원인 비율을 할당하지 않는다.

### 7.3 같은 seed와 같은 fault는 다르다

**SOURCE-BACKED:** 새 L1/L2 README는 동일 실제10쌍·기존 real DATA/CHECK seed namespace, 같은 fresh-random L1/L2 pairing을 보존한다. 기존 Nov2 난수 L4/8은 다른 seed campaign이므로 이 새 난수와 paired가 아니다. M0/M1의 DATA 출력은 같다. [pairing 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md).

**DERIVED:** seed pair들이 시행 간 독립이면 L1/L2의 동일 fixture·seed 결과는 유효한 paired 통계가 될 수 있다. 하지만 같은 seed가 “모든 공통 MAJ site에서 똑같은 flip”이라는 경로 결합을 자동 보장하지는 않는다. RNG 소비 순서·graph·lowering을 확인하지 않고 pathwise 우열이나 최초 원인을 주장하지 않는다.

같은 fixture에서 n10=L1만 pass, n01=L2만 pass를 세면 paired 성공률 차이는 (n10−n01)/n이다. exact McNemar는 discordants 조건부의 동률 검정에 쓸 수 있지만 **99% 인증 검정이 아니다**. 각 L의 absolute 성공률과 pointwise one-sided95% exact binomial bound를 별도로 보고한다. 실제10쌍을 pooled로 평균냈다고 각 쌍의99%가 입증되지 않는다.

relative L2는 sqrt(E/Q_gold), NMSE는 E/Q_gold다. 정확 cut 판정은 j=1,2,3에 대해 **10000E≤j²Q_gold**다. 평균 상대 L2나 평균 NMSE가 작다는 것과 99% 시행이 cut 안에 들어온다는 것은 다르다. zero norm·invalid/partial output의 사전 분류를 보존하고, 반환된 좋은 sample만으로 분모를 줄이지 않는다. 같은 raw cut의 1/2/3% 사건은 nested이지만, module/fixture/L 사이 동시 신뢰 주장은 별도 multiplicity 계약이 필요하다.

## 8. 남은 가정·미해결 위험

| 항목 | 현재 해석 |
|---|---|
| p=1.7e-6 | 사용자 고정 homogeneous IID MAJ proxy. 실제 MIMDRAM physical rate가 아님 |
| complete-product cone의 U | source 폭8/10/11·signed full product별 실제 count 필요. unsigned8 계수로 채우지 않음 |
| role cone 독립성 | 독립 MAJ sites·faultable 공유 상태 없음이 조건. physical fanout/correlation으로 자동 확대하지 않음 |
| full-tuple materialization/decoder | exact integer syndrome·fit·atomic publication·width/wrap contract 필요 |
| L12 폭/DAG | clean MC/healthy native pass와 faulted-state closure·동일 fault graph는 구분 |
| L1 실패의 원인 | completed-product/leaf 경로일 수도, fresh upper ADD/상속 오류일 수도 있음. 현 모델의 healthy transport를 새 fault 원인으로 만들지 않음 |
| phase attribution | full-node control도 primitive phase hooks가 없으면 MUL와 staging/leaf-ADD 분해가 안 될 수 있음 |
| main44k의 event 증거 | README는 small controls의 literal full-node 비교와 main의 root/counter audit를 구분. 모든 main 노드를 저장·재구성했다고 하지 않음 |
| 실제 입력 범위 | 여섯 W에서 사전 선택한10 W/x 쌍의 conditional repeat. 전체1000단계/새 prompt/긴 context와 다름 |
| raw→model endpoint | q_proj requantization·out_proj FP32/bias 및 실제 quant buffers의 계약은 계속 별도. raw1%는 accuracy/PPL 보장이 아님 |
| 비용 | finite capture/normal/alarm/feedback/queue/drain을 포함. worker63은 corrector63개가 아님 |
| 완료 상태 | 게시 snapshot 기준. RUNNING을 DONE으로 바꾸거나 active run을 조회·변경하지 않음 |

## 9. 가장 작은 다음 작업 하나

**PROPOSED — 이미 승인된 L1/2 실행의 완료 자료가 게시된 뒤, 기존 saved-root 기반 paired 결정표 하나를 read-only로 만든다.** 새 실험·추가 표본·fault 재생을 시작하는 제안이 아니다.

동일10개 실제 fixture와 새 random cohort를 분리하고, 기존2000개의 frozen seed/완료 receipt/source binding을 먼저 대조한다. 각 fixture/L/epsilon의 n·pass/LCB/UCB, L1/L2 discordants, baseline 동일성, 위 innovation/cross-term identity를 **한 표**로 묶는다. 마지막에는 실제 normal/repair/feedback와 검증된 비용 reference의 출처를 붙여 “더 짧은 L이 품질 선택을 바꾸는가”를 판단한다. 새 random과 과거 L4/8의 비교는 unpaired라고 표시한다.

이미 보존된 full-node control이 같은 fixture/seed를 제공하는 경우에만, 실제 committed children을 사용한 무새fault ADD reference와 raw→decoded→published 차이를 보조한다. 그 자료가 없으면 multiplier-origin/first-escape 빈도는 **UNIDENTIFIABLE**로 남긴다. final vectors만으로 causal trace를 만들어 내지 않는다. 이 한 번의 기존결과 감사는 품질 차이를 판정할 수 있지만, 그것만으로 physical multiplier failure floor를 인증하지는 않는다.

이 pass는 실행 중 실험을 기다리며 반복 polling하지 않았고, 위 후속을 queue/scheduler에 등록하지 않았다. 현재 허용된 문서만으로 새 fixed2000 성공 건수나 winner를 꾸며 넣지 않는다.

## 10. 읽기·검산 provenance

먼저 RESEARCH_CONTEXT와 00_core 세 파일 전부, CURRENT를 main에서 가져왔다. 이전에 읽은 본문과 비교하여 최신 v0.23/D32–D36 및 core/CURRENT 변경을 읽었고, unchanged 내용은 이전 읽기와 SHA를 함께 재사용했다. AGENT_WORKFLOW의 최신 D35·main 직접 저장·야간 범위도 확인했다. 이후에는 CURRENT가 직접 연결한 아래 관련 문서만 선택했다. 새 PIM 실행 요청의 하위 tree나 publication의 세부 raw/report를 재귀 탐색하지 않았다.

| 읽은 main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/10_workspace/CURRENT.md) | db7e261514084eb0d89a3dbc297590865038eb3a |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/publication/2026-11-05_execution_update/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/publication/2026-11-05_execution_update/README.md) | 42e787151ceb6da5990a34020f19c4ef3a2a0561 |
| [30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md) | 1e74473ac38f79993005b1ffdb2101eb10a287bb |
| [30_experiments/2026-11-02_dec_small_group_confirmation/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-02_dec_small_group_confirmation/README.md) | a1f37b0107809bc938a9916bdf784a3a098e6a98 |
| [30_experiments/2026-11-02_sec_small_group_confirmation/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-02_sec_small_group_confirmation/README.md) | d2875cbda3b67a95b22fb032173739007027575a |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) | c97c5525cba7ecfb14f3cf76deb81b91798866dd |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fac598dc2c33ef50209b835053878ce4c815cdf6/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |

**결정론적 검산:** N4096 leaf/tail·ADD/check counts와 L비 score; compact H의70개4열 minors; integer support≤2 decoder 전체 support enumeration에 의한 비단조 tuple 예시; 네 고정 q 패널의 capped recurrence와256-state 합. 실제 fault MC 표본이나 서버 실험을 추가한 검산이 아니다.

**REFERENCE와 새 추론의 경계:** Huang–Abraham의 원래 module fault/배치 한계 및 Forney의 distance 정리는 문헌 사실이다. 현재8-role independent-cone 식·first wrong commit 상한·score budget·toy의 PuD 해석·후속 감사안은 이 보고서의 조건부 추론/PROPOSED다. 실제 MAJ-site reachability, physical reliability, native latency 및 모델 accuracy는 확정하지 않았다.
