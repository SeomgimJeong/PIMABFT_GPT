# Stress / Falsify — CHECK-only copy 오류가 만드는 P0 DATA 오정정

- 날짜: **2026-11-10, Asia/Seoul**. Trigger: 2026-11-09T18:05:00.704Z.
- 읽기 기준 main: **be76bd34199e60a1a03d89ad72a53026e7d62ff2**.
- 대상: [오늘 Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/be76bd34199e60a1a03d89ad72a53026e7d62ff2/10_workspace/nightly/2026-11-10_01_explore_mixed_copy_fault_containment.md)의 runtime-copy containment·shared-input 분석과 §4.3의 column-norm E2 식.
- 결과: **shared-copy blind-error 분석과 W_ONLY 충분조건은 유지된다. column-norm 식은 pre-decoder로 제한해야 하며, 최종 P0 품질식으로는 반례가 있다.**
- SOURCE-BACKED는 읽은 저장 문서, DERIVED는 정확 정수/유한 모델 검산, INFERENCE는 구현 적용 판단이다. conditional site와 실제 관측 고장을 구분한다.
- heartbeat의 이 보고서 main 게시 승인을 사용한다. D35·canonical/core·기존 실험/표본/source/config·queue·scheduler는 변경하지 않는다. 새 MC/native/build/producer·SMALL gate·서버/live 조회는0이다. 새 제안은 CONFIRMED가 아니다.

## 1. 가장 중요한 판정

**DERIVED — CHECK에만 영향을 주는 한 runtime copy bit가 정상 DATA를 오정정하게 할 수 있다.** 모든8role에 공유되는 x-copy까지 필요하지 않다. 세 CHECK role에만 전파되는 conditional site로 충분하다.

아래 정확 예에서 DATA는 raw 상태까지 정답인데 DEC가 이를 바꾸어 최종 상대 L2를 **10.4828%**로 만든다. 수정된 tuple의 syndrome은0이며 DUE는 없다. L1의 완성곱 직후 검사와 이후 모든 parent/root 검사도 이 wrong codeword를 검출하지 못한다. L2에서도 같은 예가 성립한다.

따라서 Explore §4.3의

\[
E_{2,s}=\frac{|\delta|\|W_{0,G_s}[:,k]\|_2}{\|W_0x_0\|_2}
\]

는 **직접 생긴 raw/pre-decoder DATA perturbation 또는 정정 OFF M1의 해당 조건부 값**으로 쓰면 맞지만, 일반적인 **최종 P0 E2**로 쓰면 맞지 않는다. Explore의 “실제 E2”라는 표현을 최종 품질로 적용하기 전에 이 제한을 명시해야 한다. 이것은 shared-copy kernel 정리나 DEC의 Q≤2 정정 보장을 반박하는 결론이 아니다.

**INFERENCE — initiating fault family는 새 계약 안이지만 실제 site는 UNBOUND다.** source x의 초기 저장은 정상이다. 실행 중 eligible AAP/LC/GB destination bit가 손상되고 그 destination을 세 CHECK가 함께 소비한다는 조건이다. 실제 microprogram이 모든 관련 copy를 private하게 두어 그 경로를 배제한다면 이 예는 그 구현의 단일-fault 경로가 아니다. 이번 읽기 범위에는 그 consumer graph가 없다. 발생률·물리 BER·40,000회 결과를 만들어내지 않는다.

## 2. 이번 모델의 경계와 현재 증거

**SOURCE-BACKED:** [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/be76bd34199e60a1a03d89ad72a53026e7d62ff2/10_workspace/CURRENT.md), [EXP-20261110-01 README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/be76bd34199e60a1a03d89ad72a53026e7d62ff2/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [고정 config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/be76bd34199e60a1a03d89ad72a53026e7d62ff2/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json)는 새 혼합 계획을 **NOT_STARTED**로 둔다.

| 항목 | 현재 계약 |
|---|---|
| 대상 | 실제 OPT decode 고정10 W/x pair,4096² signed INT8,DEC g4/t2/r4,L1·2 |
| 기준 | clean W0로 먼저 R0=KW0·gold를 준비; 그 뒤 W 저장 overlay |
| W_INIT | 1e−9/저장bit,134,217,728bits. 시행 시작 XOR가 그 시행의 읽기에 지속 |
| MAJ | 1.7e−6/논리 result bit. 같은 result를 받는 destructive destinations에 일관되게 반영 |
| AAP/LC/GB | 각각1e−10/eligible destination-bit write. current source를 사용하고 destination state를 변경 |
| 정상 경계 | initial x/R,별도 corrector,capture/atomic feedback. 독립 INIT/NOT fault 추가 없음 |
| 복구 | exact T0,no retry,DUE/fit reject는 전체 원래 raw DATA+CHECK 유지 |
| 분모 | 20,000 fixture/rep base draw; 두 L의40,000 평가. policy와 optional MAJ-only 참조는 paired |

**이번 specific profile에서는 runtime x/R copy가 eligible이다.** 예전 MAJ-only의 정상 MOV 가정을 들어 이 경로를 모델 밖으로 제외하면 안 된다. 반대로 capture/feedback가 MOV와 opcode를 공유한다고 blanket fault를 더하면 새 계약도 위반한다. phase/purpose와 actual write occurrence를 구분해야 한다.

읽은 것은 계획·설정과 관련 인계다. deterministic SMALL validation·site binding·혼합 exposure ledger·실제 mixed outcome은 이 문서들에서 완료되지 않았다. 별도 PIM의 완료 결과와 PuM/gem5의 관측 상태를 새 혼합 실험의 증거로 합치지 않았다.

## 3. 정확 반례: 세 CHECK fanout이 raw DATA 0%를 P0 10.48%로 바꾼다

### 3.1 source와 조건

**DERIVED / conditional single-copy event.** config에 literal로 있는

\[
K=\begin{pmatrix}
1&-1&-1&-1\\
1&2&-2&1\\
3&-2&1&2\\
2&2&-3&-1
\end{pmatrix},\quad H=[K|-I_4]
\]

를 그대로 쓴다. DATA column을 w=(8,1,5,1)ᵀ, clean x_k=1로 두면

\[
Kw=(1,1,29,2)^T,\qquad
z=(8,1,5,1;\ 1,1,29,2),\qquad Hz=0.
\]

semicolon 앞은 DATA0…3, 뒤는 CHECK0…3이다. W/R 초기값과 다른 모든 fault mask는 정상이다. 단 하나의 eligible runtime x-copy destination에서 bit0가1→0이 되고, 그 dirty value를 **CHECK0/1/3만** 소비한다고 가정한다. DATA와 CHECK2는 각각 정상 copy의1을 소비한다.

이것은 source x 전체를 바꾸는 initial-x fault, address/control fault, 세 개의 독립 CHECK-bit injection이 아니다. 하나의 destination state와 그 세 consumer를 가정한 것이다. 이후 별도 copy가 있으면 dirty source를 정상 복사하며 그 추가 destination flip mask는0이다.

### 3.2 syndrome와 유일한 decoder action

그 완성곱의 raw tuple은

\[
r=(8,1,5,1;\ 0,0,29,0),\qquad Hr=(1,1,0,2).
\]

raw DATA는 gold와 정확히 같다. raw error는 세 CHECK에만 존재하여 Q=3이다.

exact decoder에는 다음 설명이 성립한다.

\[
c_{\mathrm{DATA0}}=1,\qquad c_{\mathrm{CHECK2}}=3,\qquad Hc=Hr.
\]

모든8single+28double support를 정수 divisibility·네 식 전체로 열거했을 때 **이 후보 하나만** 나온다. H의70개 four-column minor도 모두 nonzero이며 절댓값 범위는1…26이다. BigInt 검산과 독립 정수 계산이 일치했다.

decoder가 r−c를 commit하면

\[
\hat z=(7,1,5,1;\ 0,0,26,0)
       =E(7,1,5,1),\qquad H\hat z=0.
\]

후보는 작고 모든 선언된 DATA/CHECK 폭에 들어간다. raw DATA SSE는0이었지만 corrected DATA SSE는1이다. gold norm²=8²+1²+5²+1²=91이므로

\[
E_{2,\mathrm{P0}}=\frac1{\sqrt{91}}
=0.10482848367219
=\mathbf{10.4828483672\%}.
\]

Q=3은 t=2 보장 밖이다. 실제 오류의 세 CHECK를 알아내는 oracle은 decoder에 없다. 이것은 정상 corrector의 반경 밖 **miscorrection**이지 decoder 고장이나 fit/overflow 결함이 아니다.

### 3.3 최종 P0와 L1/L2 embedding

합법적인4096² INT8 예로 첫 group의 column k에 w를 두고 x_k=1, 나머지 W/x 기여를0으로 둔다. 해당 완성곱 뒤로 더해지는 정상 sibling은0이다.

- L1은 위 raw product를 즉시 오정정한다. 이후 상위 노드는 \(\hat z+0\)을 받아 모두 syndrome0 PASS한다.
- L2는 같은 raw product와 정상0 product를 합친 뒤 검사하므로 같은 후보를 선택한다.
- 같은 source lifetime과 post-copy-fault 값이 소비된다는 조건에서 두 L 모두 최종 DATA가 (7,1,5,1;나머지0)이다.

이는 실제 OPT fixture의 관측 결과가 아니라 **typed consumer 경로의 정확한 full-size integer embedding**이다. 실제10pair의 column/gold norm이나 이 경로의 존재·빈도는 아직 없다. 그 값으로 실제1/2/3% 통과율을 예측하지 않는다.

첫 alarm은 CORRECTED로 끝나고 DUE가 없다. 뒤의 checksum 재검사도 wrong valid codeword를 다시 PASS한다. 따라서 DUE에만 반응하는 가상의 retry도 이 경로에서는 발동하지 않는다. 현 PuM 정책은 retry0이다.

## 4. column-norm 식의 정확한 적용 경계

**DERIVED:** single-copy의 직접 raw error를

\[
e_s=\delta\,\operatorname{diag}(m)(w;Kw)
\]

라 쓰고 DATA projection을 P_D라 하자. Explore의 식은 \(\|P_De_s\|_2/\|y^*\|_2\)를 계산한다. CHECK-only mask이면 direct DATA set Gs는 비어 있어 **0**이 나온다.

그러나 decoder가 선택한 correction vector를 c(z+e_s)라 하면 해당 checkpoint의 실제 published residual은

\[
e_{\rm pub}=e_s-c(z+e_s),\qquad
e_{\rm pub,D}=P_De_s-P_Dc(z+e_s).
\]

PASS/DUE에는 이 표기에서 c=0을 사용한다. 정상 gold와 해당 state를 비교한 식이며 gold나 실제 fault 위치를 runtime decoder에 주는 것은 아니다.

이번 예에서는 P_De_s=0인데 P_Dc=(1,0,0,0)이다. 이 subtraction 때문에 final error가 생긴다. **Gs를 post-decoder의 affected DATA={0}로 다시 정의해도 원래 column 식은 고쳐지지 않는다.** 그러면 \(|\delta|\,|w_0|/\sqrt{91}=8/\sqrt{91}=83.8628\%\)를 내어 실제10.4828%보다8배 크다. decoder가 만든 residual은 원래 column의 단순한 일부가 아니다.

| 계산 대상 | 위 예의 값 | 판정 |
|---|---:|---|
| 직접 raw/M1 DATA error |0|column-norm 식 적용 가능 |
| P0 published DATA error |1/√91=10.4828%|decoder action 포함 필요 |
| Gs를 사후DATA0로 바꾼 원래 식 |8/√91=83.8628%|일반 final-P0 식이 아님 |

큰 state graph에서는 checkpoint별 decoder/fit/raw-DUE 및 이후 실제 continuation까지 따라가야 한다. 위 single-checkpoint 식 자체를 여러 node의 독립 오차 합이나 최종 품질 분포로 바꾸지 않는다. Explore가 의도한 것이 raw exposure 크기였다면 그 의미는 살아남으며, **pre-decoder/M1이라는 qualifier를 붙이는 것으로 수학적 범위를 명확히 할 수 있다.**

## 5. full sharing만 배제해서는 충분하지 않다: 256 conditional masks 검산

**DERIVED / exhaustive finite structural control, MC가 아님.** clean x=1에서 한 copy bit가1→0으로 바뀔 때, 8role 중 그 dirty copy를 소비하는 mask m을 전부 열거했다. 각 mask마다 raw \(r_i=(1-m_i)a_i\), a=(w;Kw)를 구성하고 exact radius2 decoder를 실행했다. **각 mask는 가상의 consumer topology 조건**이다. 실제 site256개, 균등 확률,256개의 독립 시행을 뜻하지 않는다.

| 입력 column w | exact PASS/CORRECTED | wrong CORRECTED | wrong PASS | DUE |
|---|---:|---:|---:|---:|
|(1,0,0,0)|128|120|8|0|
|(1,2,3,4), Explore의 예|37|36|1|182|

첫 행의 codeword는 (1,0,0,0;1,1,3,2)로 nonzero support가5개다. 나머지3개의 zero coordinate 때문에 같은 numeric raw state가 여러 mask에서 반복된다. Q0…5의 mask 수는 각각 **8,40,80,80,40,8**이다.

- Q≤2이면 원래 codeword로 복원된다.
- Q=3/4이면 raw 자체가0 codeword에서≤2좌표 떨어져 있어, decoder가 **0으로 오정정**한다.
- Q=5이면 raw0이 즉시 PASS한다.
- 따라서 이 구조에서는 어떤 mask에서도 DUE가 없다. 이 사실이 실제 DUE율0을 뜻하지는 않는다.

예를 들어 CHECK0/1/3만 소비하는 mask0xb0에서 raw는 (1,0,0,0;0,0,3,0), syndrome은(1,1,0,2), correction은(DATA0=1,CHECK2=3), published state는0이다. DATA는 깨끗하게 들어왔다가100% 오차가 된다. **단일 event의 fanout3에서 이미 충분하다.**

반면 w=(1,2,3,4)와 같은 mask0xb0이면 raw=(1,2,3,4;0,0,10,0), syndrome=(−8,3,0,−7)이며 반경2 정수 후보가 없어 **DUE**다. raw DATA는 이 경우도 정답이다. 같은 Q=3·같은 역할·같은 initiating bit라도 operand에 따라 DUE와 miscorrection이 달라진다. cardinality만으로 outcome 또는 quality를 정할 수 없다.

이 검산은 Explore의 “Q3–4는 syndrome nonzero이나 DUE/오정정을 실제 decoder로 분류해야 한다”는 표를 지지한다. “한 copy fault=한 symbol” 또는 “multi-role visible error면 안전한 DUE”라는 더 강한 해석은 배제한다.

## 6. 살아남은 W_ONLY bound와 혼합 시 전용하면 안 되는 이유

### 6.1 W_ONLY의 충분조건은 검산을 통과했다

**DERIVED:** clean R0를 먼저 만들고 W만 overlay하며 다른 모든 channel을0으로 둔 조건이다. 한 Wbit가 한 DATA row의 한 first leaf만 오염시키고 exact 산술/commit을 유지한다면, leaf에서 exposed DATA row가≤2일 때 DEC가 복원한다. 그 뒤 정상 upper ADD는 exact children을 합친다. 저장된 W를 repair했다는 뜻은 아니다.

다음 수치가 독립 계산에서 일치했다.

| 항목 | 계산 |
|---|---:|
|W stored bits|134,217,728|
|E[F_W]|0.134217728|
|P(F_W≥1)|0.1256003374723|
|P(F_W≥2)|0.00824040128645|
|P(F_W≥3)|0.000364509340716|
|20,000 base draw의 multi-bit 기대 개수|164.808…; 관측 건수 아님|
|L1의 JT4 sufficient-escape union bound|8.5899344503e−18|
|L2의 같은 bound|3.4359737183e−17|

qL=1−(1−r)^(8L), T4=4qL³−3qL⁴, J=1024·4096/L를 사용했다. tiny tail은 log1p/expm1·positive union 형태로 계산했고 직접1에서 빼서0이 된 값을 “불가능”으로 해석하지 않았다. independence가 성립하는 disjoint W-bit blocks와 명시된 containment 안의 bound다. 여기서 serious counterexample은 찾지 못했다.

### 6.2 raw source propagation부터 교차항이 있다

copy가 공통 x를 x0+Δx로 바꾸고 W overlay가 W0+ΔW일 때, 해당 fully shared linear case의 raw error는

\[
e_D=\Delta W x_0+W_0\Delta x+\Delta W\Delta x,\qquad
e_C=KW_0\Delta x.
\]

따라서 \(He=K\Delta W(x_0+\Delta x)\)다. clean-state에서 따로 구한 source별 DATA error를 단순히 더하면 \(\Delta W\Delta x\)를 빠뜨린다. 이는 current dirty source를 읽은 뒤 destination flip을 적용하라는 계획의 필요성을 뒷받침한다. arbitrary carry/scratch fault를 이 선형 x 모델에 넣지는 않는다.

혼합에서는 private independent role-cone라는 더 강한 가정 아래도 W1+transient2의 O(r·p²) 같은 노출 교차항이 생길 수 있다. shared copy 한 event가 이미3roles를 건드리면 numeric triple을 세 독립 copy events로 보고 p_copy³를 쓰는 계산도 맞지 않는다. isolated single-event 조건에서는 initiating exposure가 한 번인 경로다.

어느 쪽도 현재 whole-GEMV failure 확률의 수치 바닥은 아니다. 실제 eligible site, 여러 channel의 위치·masking·상쇄·후속 decoder·노출 수가 필요하다. W_ONLY의 작은 r³ bound를 새 mixed profile의 failure bound로 전용하거나 p를 더해서 기존 MAJ-only 성공률에 붙이지 않는다.

## 7. state persistence·persistent lane·retry·수치 corner 검토

**SOURCE-BACKED + INFERENCE:**

- initial x/R 정상과 runtime copy 정상은 다른 전제다. 이번 경로는 initial x/R이 깨지지 않아도 생긴다.
- AAP는 source를 보존하고 destination에 XOR한다. 일반 read가 dirty destination을 자동 정상화하면 안 된다. README의 “다음 읽기 또는 overwrite까지”가 next consumer 관측을 뜻하는지 multi-read lifetime을 뜻하는지는 SMALL state 검증으로 명확히 해야 한다. 이번 control은 overwrite 전 실제 소비에서 dirty bit를 읽는 조건이다.
- correction은 numeric DATA/CHECK partial을 복원/변경한다. dirty x/R/scratch source까지 자동 고치지 않는다. source가 계속 사용되면 뒤의 다른 node/group에서 다시 영향을 줄 수 있다. 한GEMV에서 영향받은 node 수와 한 checkpoint의 Q를 구분한다.
- 새 config의 permanent_faults는 false다. persistent MAC lane/accumulator 고장을 이40,000평가에 몰래 넣거나 별도 PIM H1 결과로 자격화하지 않았다. 장기 lane 고장이 여러 역할에 걸치는 문제는 conditional containment 질문으로 남는다.
- full shared x라면 \(H(W_0\Delta x;KW_0\Delta x)=0\)이므로 L1을 포함한 검사도 blind할 수 있다는 Explore의 대수는 맞았다. private-after-fanout으로 실제 site가 한 numeric role만 건드리면, 단일-site·다른fault0·clean-entry 조건의 DEC 복원 보장도 유지된다.
- 큰 값·FP/T>0·NaN/Inf·작은/zero gold norm을 반례의 원인으로 쓰지 않았다. 모든 source 값은 INT8 또는 선언된 CHECK 폭 안이다. exact T0, 후보-fit 및 full-tuple feedback 모두 정상이다. norm²91인 예는 final1/2/3% 품질 기준을 넘지만 실제 OPT accuracy/PPL에 대한 결론은 아니다.
- capture/feedback 정상 가정과 raw whole-tuple DUE를 보존했다. DUE를 field별로 섞거나 gold로 대체하지 않았다. 현재 반례는 CORRECTED 후 wrong PASS여서 DUE-triggered retry는 관측 신호가 없다. dirty source를 그대로 재사용하는 재검사가 도움이 된다는 보장도 없으며 새 retry를 채택하지 않는다.

건강한 capture read만 대체하는 최적화와 fault-eligible AAP/MOV write를 제거·합치는 최적화는 구분해야 한다. 후자는 mixed exposure·fault law를 바꾼다. MAJ sites만 같다는 이유로 전체 품질 동일성을 주장하거나 pristine source를 cache에 넣어 이미 dirty한 destination state를 숨기면 안 된다.

## 8. g/L 판단과 남는 최소 작업

| M,N;t,g,L | 논리 검사/GEMV | 이번 stress가 주는 판단 |
|---|---:|---|
|4096²;2,4,1|8,387,584|첫 완성곱 전3-CHECK fanout 오정정을 L1이 차단하지 못할 수 있음. actual site binding 필요 |
|4096²;2,4,2|4,193,280|같은 zero-sibling embedding에서 동일 wrong commit. 검사 수 절반이 mixed quality 보장은 아님 |

기존 g4/L4·8·12 기본 평가군과 이미 완료한 MAJ-only 결과는 보존한다. 새 mixed profile의 exact/SDC/DUE·E2 tail·repair/feedback·finite-Q 비용이 없으므로 새 g/L 승자를 고르지 않는다.

20,000 base draw,40,000 L평가와 policies/paired references를 독립 표본 수로 합치지 않는다. 완료 MAJ-only를 재사용하려면 새 channel0에서 exact common-site assignment·destructive state·후속 소비·decoder/feedback replay가 같아야 한다. 확률값 또는 root 평균이 비슷한 것으로 이 gate를 대신하지 않는다. site semantics가 다르면 계획에 적힌 새 engine의 paired MAJ-only reference를 사용해야 하며, 과거 결과를 다시 이름 붙이지 않는다.

**살아남은 가장 작은 작업 하나 — Explore가 제안한 SMALL occurrence→version→consumer ledger를 유지한다.** 새 실험 ID나 sweep을 추가하지 않는다. 실제 첫 tile의 copy destination이 존재하면, 그 한 bit의 lifetime·overwrite·consumer roles와 첫 checkpoint의 raw error뿐 아니라 **decoder candidate·published DATA error·Hstate·DUE**도 같이 남긴다. 위 CHECK-only control을 실제 site로 bind할 수 없으면 UNBOUND/static control로 보존하고, shared site가 없다는 판단에도 근거를 남긴다.

핵심 보완은 raw column-norm 값을 final P0로 부르지 않는 것이다. expected Q만으로 quality를 산출하거나 DUE0을 정확성으로 바꾸지 않는다. 이번 run은 이 ledger/gate를 실행·queue 등록하지 않았으며 새 모델/feature를 채택하지 않았다.

## 9. 문헌 확인과 읽기·검산 provenance

**REFERENCE:** [Huang–Abraham1984 원문](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2021/algo_hpc/articles-2021/abft.pdf)의 §§II–III는 module-level fault 가정, communication/memory의 별도 보호, 한 module의 영향이 일부 data에 제한되도록 하는 task distribution을 구분한다. 따라서 원 ABFT의 processor 보장을 arbitrary shared-copy 경로의 보장으로 복사할 수 없다. 위 P0 formula 반례는 이 문헌에서 가져온 수치가 아니라 이번 DERIVED다.

[Wei et al., DSN2014 저자 원문](https://blogs.ubc.ca/karthik/files/2014/04/DSN-Jiesheng.pdf)은 high-level과 low-level fault-injection abstraction 사이의 site 대응 문제를 다룬다. 이 연구가 AAP/MOV p=1e−10을 물리적으로 보정했거나 우리의 conditional site를 확인한 것은 아니다. literal state와 actual consumer binding이 필요하다는 참고로만 사용했다.

필수 RESEARCH_CONTEXT·00_core세파일 전부·CURRENT·Explore를 main의 고정 SHA에서 가져왔다. context/core/workflow는 이전 전체 읽기와 SHA 및 bytes가 같았다. CURRENT는 새 앞부분7,655문자를 읽고 나머지48,679문자가 이전 전체 읽기와 정확히 같음을 대조했다. 디렉터리 metadata상00_core에는 아래 세파일만 있었다.

추가 body는 CURRENT가 직접 연결/명명한 아래 문서만 사용했다. 새 혼합 README의 하위 primitive source·input manifest·원본 W/x·CSV·run receipt를 재귀 읽거나 다른 nightly·전체 repository를 검색하지 않았다. 상태는 읽은 게시 시점이며 원격 진행 상황을 새로 확인하지 않았다.

| 입력 | blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|fb3640ef9fc2a37bf407181c529bc883ce2291e6|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|10_workspace/nightly/2026-11-10_01_explore_mixed_copy_fault_containment.md|a683da42cc74221ea9b0fab108a2e9b2595ff98a|
|30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md|2d3021d0cd5f444f4cd361703e16a998c0dba311|
|30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json|aed0e6fedeb5c1b5ce87cc64ac4b92c9ea9522c4|
|10_workspace/active/2026-11-09_piec_discussion_recap.md|3ec8f78deb12420b7b3a3d94b9d3f34ff49da793|
|10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md|eec82d958a24e8657cc14808471ab1b536754822|
|10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md|b31dfa8aa60b68780d844238c91e789adb21aa08|
|30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md|bb980978aa9273a76bd68ab1fae0ac600f588e16|

이번 새 검산은 K/syndrome·70minor·36support exact 검색, 두 입력의 전체256consumer-mask 분류, raw/post-decoding E2, zero-sibling hierarchy embedding, W_INIT multiplicity·W_ONLY bound다. 결정론적 수학 검산이며 새 faultMC 표본이나 native 고장 재현이 아니다. 기존 실험/실패와 별도 PIM을 보존하며 새 제안을 CONFIRMED로 승격하지 않았다.
