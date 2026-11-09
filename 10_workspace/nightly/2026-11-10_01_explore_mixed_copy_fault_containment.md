# Explore — AAP/MOV 혼합 오류에서 한 copy fault는 몇 개의 DEC 심볼이 되는가?

- 날짜: **2026-11-10, Asia/Seoul**. Trigger:2026-11-09T15:56:58.681Z.
- 기준 main: **5d058a865ef3b75c9d21aabf329884557166f785**.
- 상태: **새 혼합 오류 계약의 수학·구조 분석 및 결정론적 검산 완료**. 실험은 읽은 계획상 NOT_STARTED이며 actual consumer-site mapping·혼합 성공률은 OPEN이다.
- SOURCE-BACKED / DERIVED / INFERENCE / PROPOSED를 구분한다. 새 제안을 CONFIRMED로 승격하지 않는다.
- 본 heartbeat의 report 작성·main 직접 commit은 이 파일의 task-scoped 게시 승인이다. D35 정책을 변경하지 않는다. 새 MC·gate 실행·native/build·live polling·source/config/표본·scheduler 변경은0이다.

## 1. 단 하나의 우선 질문과 답

> **새 AAP/LC-MOV/GB-MOV destination-bit 오류에서도 “한 fault는 DEC의 한 심볼 오류”라는 containment를 사용할 수 있는가?**

**INFERENCE — 실제 destination→consumer graph를 보지 않고는 사용할 수 없다.** private copy가 한 numeric role에만 영향을 주면 DEC의 반경 안에 남을 수 있다. 반대로 **모든 DATA/CHECK가 공유하는 x copy**가 한 번 손상되면, clean R을 유지해도 계산 결과가 checksum-valid wrong codeword가 될 수 있다. completed-product L1도 그 공통 입력 불일치를 드러내지 않는다.

이것은 현재 native에 그런 shared-copy site가 실제 존재한다는 결론이 아니다. 새 계약이 runtime x/R/상수/scratch의 AAP·MOV를 faultable로 포함했기 때문에, **해당 구현에 공유 site가 있는지**가40,000개 혼합 평가를 해석하기 전에 가장 중요한 범위 질문이 됐다. 구체적인 private-after-fanout 매핑이 그 가능성을 배제하면 그 사실을 기록하면 된다.

오늘의 핵심은 p를 더하는 계산보다 **fault occurrence·state persistence·fanout·numeric Q·syndrome/최종 품질을 분리**하는 것이다. 기존 g4/L1·2 비교와 원래 g4/L4·8·12 기준군, exact T0·정상 외부 corrector·raw whole-tuple DUE·no retry를 유지한다. 별도 PIM retry 정책을 PuM에 도입하지 않는다.

## 2. 최신 계약 — 초기의 건강한 x와 runtime copy는 다르다

**SOURCE-BACKED:** EXP-20261110-01은 USER_REQUESTED_VSC_HANDOFF / **NOT_STARTED**다. 최신 CURRENT의 이 실험별 계약이 이전 MAJ-only profile과 다른 주입 범위를 명시한다. 이전 완료 결과를 소급 변경하는 규칙은 아니다.

| 항목 | 고정한 범위 |
|---|---|
| 입력·부호 | 실제 OPT decode의 기존10개 W/x,4096² signed INT8, compact DEC g4/t2/r4 |
| 검사 |L1=완성곱 직후,L2=인접2곱 합 뒤; 모든 상위 merge/root도 검사 |
| 기준·gold |clean W0/x0의 exact gold. **R0=KW0를 먼저 계산**하고 W 저장 overlay 적용 |
| W_INIT |1e−9/저장bit,134,217,728bits. 시행 시작 한 번 XOR, 그 시행의 모든 읽기에 지속 |
| MAJ3 |1.7e−6/논리 result bit. 같은 result를 받는 destructive 갱신 행에 일관되게 반영 |
| AAP |1e−10/effective copy destination bit. current source를 복사한 후 destination flip |
| LC-MOV/GB-MOV |각1e−10/moved destination bit. 완료 destination에 상태 오류를 반영 |
| 건강한 경계 |initial x/R, 별도 corrector와 capture/atomic feedback. 독립 INIT/NOT 추가 오류 없음 |
| 복구 |정확 T0,no retry; DUE/표현 불가 후보는 원래 raw DATA+CHECK 전체 |
| 표본 |10pair×2L×2000=**40,000 평가**. 실제 base fixture/rep draw는20,000개; L·policy가 공유 |

[최신 CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/10_workspace/CURRENT.md), [실험 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [고정 config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json).

초기 x/R이 정상이어도 **그 값을 실행 중 복사·이동하는 destination**에는 새 오류가 적용된다. AAP로 실행한 상수/scratch 준비도 실제 write 범위에 들어간다. 한편 독립 NOT/INIT opcode마다 새 channel을 덧붙이거나, capture/feedback를 별도 LC/GB라는 이유로 무조건 faultable로 바꾸면 계약을 위반한다.

현재 확률은 기능 MC의 입력값이다. 실제 MIMDRAM의 물리 BER이나 AAP/MOV calibration으로 주장하지 않는다. 복사 후 현재 destination state를 바꾸고 다음 읽기/overwrite까지 유지해야 하며, numeric output에만 별도의 random error를 더하는 것으로 전파 모델을 대체하지 않는다.

## 3. clean-R chronology가 W 저장 오류의 의미를 결정한다

**DERIVED:** 한 group에서 W'=W0+ΔW, R0=KW0이고 x0가 정상이라 하자. 산술·copy 오류를 모두 끄면 raw tuple의 gold 대비 오차는

$$
e=
\begin{bmatrix}
\Delta W x_0\\0
\end{bmatrix},
\qquad
He=K\Delta W x_0,\qquad H=[K\mid-I_4].
$$

W의 한 저장 bit가 한 행/열에서 바뀌면 DATA의 한 numeric 좌표만 달라진다. x_k=0 등이면 그마저 masked될 수 있다. **그 외 모든 fault가0이고 exact 산술·publication 조건이 맞으면 DEC가 출력 부분합을 복원한다.** 저장된 W 자체가 고쳐지는 것은 아니다.

만약 overlay 뒤의 dirty W로 R을 재생성하면 오차가 (ΔW x0,KΔW x0)가 되어 H e=0이다. 따라서 그 순서를 바꾸면 같은 저장 flip이라도 다른 실험이 된다. offline gold도 runtime dirty W/x로 다시 계산하지 않는다.

### 3.1 W에12.56%로 fault가 있다는 것과12.56%로 실패한다는 것은 다르다

저장bits NW=4096²×8=134,217,728,r=1e−9이므로

$$
\mathbb E F_W=0.134217728,
\qquad
\Pr(F_W\ge1)=1-(1-r)^{N_W}
=0.1256003375.
$$

P(F_W≥2)=**0.0082404013**, P(F_W≥3)=**0.0003645093**다. 기대값0.134를 “최대 한 bit”로 구현하면 안 된다. 실제20,000 base draw에서 두 bit 이상이 있는 draw의 기대 개수도 약164.8개다. 이들은 아직 관측 건수가 아니라 선언된 이항 모델의 계산이다.

### 3.2 W_ONLY에서의 강한 충분조건 — 혼합 결과로 전용하지 않는다

**DERIVED / W_INIT만 켠 조건부 bound.** CHECK 초기값·모든 MAJ/AAP/MOV·control/feedback은 정상이고, 각 Wbit가 하나의 첫 leaf에 속하며 같은 DATA row만 오염시키는 경우다.

길이 L의 한 first leaf에서 한 DATA row의8L stored bits 중 적어도 하나가 flip될 확률은

$$
q_L=1-(1-r)^{8L}.
$$

4DATA row 중3개 이상이 노출되는 확률은

$$
T_4=4q_L^3-3q_L^4.
$$

노출된 row가2개 이하면 실제 wrong 좌표도2개 이하이므로 DEC가 exact 복원한다. G=1024,B=4096/L,J=GB개의 disjoint first leaves에서 이 충분조건이 전부 성립하면, 이후 정상 upper ADD는 exact children을 합치므로 root도 exact다. 따라서

$$
\Pr(\text{whole output inexact})
\le1-(1-T_4)^J
\le JT_4
\le8.589934592\times10^{-18}L^2.
$$

마지막 간단한 상계는 q_L≤8Lr,T4≤4q_L³를 사용했다.

| L | q_L | JT4: 충분조건 이탈의 상한 |
|---:|---:|---:|
|1|7.9999999720e−9|8.5899344503e−18|
|2|1.5999999880e−8|3.4359737183e−17|

이것은 **W_ONLY under exact role containment**의 보수적 bound다. 실제 inexactness의 점추정이나 mixed profile의 성능이 아니다. tiny tail을 부동소수점에서1−(1−T)^J로 직접 빼면0으로 반올림될 수 있어 log1p/expm1과 union 형식으로 검산했다. “실패확률0”이라고 쓰지 않는다.

혼합에서는 W로 노출된 한 row에 다른 transient role 두 개가 겹쳐 DEC 반경을 벗어날 수 있다. private independent role-cone 모델에서도 exposed-triple score에는 **O(r·t²)** 교차항이 생긴다. pure-W의 O(r³)만으로 추가 storage channel이 혼합에서 무시 가능하다고 하지 않는다. shared-copy fanout이 있다면 그 독립 role 모델 자체도 다시 확인해야 한다.

## 4. shared runtime x-copy의 checksum-blind 방향

### 4.1 algebraic mechanism

**DERIVED:** 정상 W0,R0=KW0인데 모든 DATA/CHECK role이 같은 runtime copy x'=x0+δ e_k를 사용한다고 하자. 첫 완성곱의 정상 column tuple을

$$
a_k=
\begin{bmatrix}
W_{0,g}[:,k]\\R_{0,g}[:,k]
\end{bmatrix}
$$

라 하면, 그 copy 오류가 만드는 tuple error는 δa_k이고

$$
H(\delta a_k)
=\delta(KW_{0,g}[:,k]-R_{0,g}[:,k])=0.
$$

따라서 wrong tuple도 codeword다. L1에서 각 완성곱을 즉시 검사해도 이미 이 관계를 만족한다. L2에서 다른 정상 곱을 합치거나 더 높은 정상 merge/root를 검사해도 공통 오차가 그대로 남을 수 있다.

signed INT8의 bit b XOR는 현재 bit가 s_b일 때

$$
\delta=(1-2s_b)\beta_b,\qquad
\beta_b=
\begin{cases}
2^b,&b<7,\\-128,&b=7.
\end{cases}
$$

다. 이 식은 실제 x numeric field를 바꾸는 copy에 적용된다. carry·상수·sign-extension scratch의 arbitrary bit fault를 전부 INT8 x 변화로 환산하지 않는다.

### 4.2 작고 정확한 예시

config의 K에 대해 w=(1,2,3,4)^T라 두면

$$
Kw=(-8,3,10,-7)^T,
\qquad
a=(1,2,3,4,\ -8,3,10,-7),
\qquad Ha=0.
$$

gold x_k=1의 **shared copy bit0가1→0**이 되어 모든8role에 전파된다고 가정한다. 그 항의 raw tuple은0이 되고 syndrome도0으로 PASS한다. 다른 항/오류가0이면 DATA error는−w, 상대 L2는 **100%**다. 값은 INT8 및 선언된 CHECK source 폭 안에 있다. K·syndrome·정수곱을 직접 검산했다.

**fault 분류와 한계:** initiating fault는 새 계약의 AAP/LC/GB **eligible copy destination bit**이고, 오류는 overwrite까지 지속한다. 다만 그 destination이 모든 role로 갈라지기 전의 shared x라는 조건은 아직 실제 site로 연결하지 않았다. 그런 eligible shared site가 없다면 이 예시는 해당 구현의 실제 단일-fault 경로가 아니며, 그 구현을 반박하는 결과로 쓰지 않는다. control/address fault나 initial_x fault를 몰래 추가한 사례가 아니다.

지금 얻은 것은 conditional mechanism이지 발생률·native trace 또는 mixed40,000회의 품질 결과가 아니다. 다른 MAJ/AAP/MOV 오류의 masking·상쇄·재오정정도 있으므로 위 예시만으로 실험 실패확률의 수치 바닥을 만들지 않는다.

### 4.3 private copy와 partial fanout은 다르다

해당 numeric input copy를 소비하는 role mask를 m∈{0,1}⁸이라 하면, 같은 단일-column 모델에서

$$
e=\delta\,\operatorname{diag}(m)a_k,
\qquad
s=\delta H\operatorname{diag}(m)a_k.
$$

| 실제 nonzero wrong 좌표 수 | exact compact DEC에서 말할 수 있는 것 |
|---:|---|
|0|masked/no output corruption|
|1–2|clean-entry·정상 corrector·정의된 폭/feedback 조건에서 복구 보장|
|3–4|config H의 임의4열70개 determinant가 nonzero인 조건에서 syndrome은nonzero. 그러나 DUE·오정정 중 무엇인지는 실제 decoder를 실행해 분류|
|5–8|visible일 수도, kernel 안의 blind pattern일 수도 있음|

DATA/CHECK MAT가 분리돼 있고 x가 정상 원본에서 각 private destination으로 별도 복사된다면, 한 destination flip이 한 role만 영향을 줄 수 있다. 반대로 공유 intermediate·상수·scratch가 여러 role의 계산으로 이어질 수도 있다. **즉시 destination의 role label만으로 transitive consumer 수를 대신하지 않는다.**

한bit의 단일x-copy·다른fault0 조건에서 실제 E2 크기는 영향을 받는 DATA 집합 G_s에 대해

$$
E_{2,s}
=\frac{|\delta|\,\|W_{0,G_s}[:,k]\|_2}{\|W_0x_0\|_2}
$$

로 계산할 수 있다. 이는 실제 column norm·사용 범위·gold norm이 필요한 조건부 값이다. 이번 pass는 원본 W/x 배열을 새로 읽지 않았고 그 값이나1% 초과율을 추측하지 않는다.

## 5. primitive occurrence에서 numeric Q까지의 상태 graph

**PROPOSED / 구현 계약의 표현:** 각 injection site s를 다음으로 bind한다.

~~~text
event_id, channel, phase/purpose, source_version,
destination(MAT,row,column,bit_plane,write_generation),
immediate destructive fanout,
live consumer uses until overwrite,
checkpoint(node,group,term_interval,DATA/CHECK role)
~~~

node를 bitcell의 **값 version**으로 두고 operation이 실제 읽은 source version에서 새 destination version으로 edge를 잇는다. overwrite는 이전 destination의 미래 사용을 끊는다. 현재 source가 이미 dirty면 그 dirty 값을 읽은 뒤 새 destination flip을 적용한다. gold로 복사 source를 대체하지 않는다.

C_s(v)를 site s에서 checkpoint v까지의 structural may-depend role set으로 두면, |C_s(v)|≤2는 single-site/clean-entry containment의 유용한 충분조건이다. |C_s(v)|>2는 실제 Q>2나 실패의 증명이 아니다. input-dependent masking을 구분해야 한다.

bit-serial MAJ·carry·상수/scratch 오류는 일반적으로 하나의 선형 x perturbation이 아니다. 그런 site의 e_v는 literal state/reference 비교로 얻고, H e_v와 Q_DATA/Q_CHECK를 기록한다. copied x 사례의 선형 식을 모든 destination에 강제하지 않는다.

source operand가 계속 dirty면 숫자 partial을 정정해도 그 source가 자동 복구되지는 않는다. 이후 overwrite 전 다른 node/group에서 다시 오류를 만들 수 있다. 한GEMV 전체의 영향 개수와 **동일 checkpoint/group의 Q**를 구분한다.

초기 ABFT 원문도 encoded operands와 encoding-preserving computation, 고장 영향을 제한하는 배치를 함께 다룬다. 입력이 일관되게 잘못된 상태를 “출력 checksum 식을 만족한다”는 사실만으로 원래 입력의 정답이라 할 수는 없다. [Huang–Abraham1984, §§II–IV/Theorem4.1](https://doi.org/10.1109/TC.1984.1676475), [확인한 원문](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2021/algo_hpc/articles-2021/abft.pdf).

fault-injection 문헌도 dynamic instruction·operand site 및 propagation에 따라 outcome이 달라지고, high-level/assembly site가 일대일 대응하지 않음을 보여준다. 이것은 본 AAP/MOV의 물리 확률을 보정한 결과가 아니다. [Wei et al., DSN2014, §§II-B/III/V](https://doi.org/10.1109/DSN.2014.2), [저자 원문](https://blogs.ubc.ca/karthik/files/2014/04/DSN-Jiesheng.pdf).

## 6. 확률을 넣기 전에 지켜야 할 event counting과 baseline bridge

### 6.1 하나의 실행 occurrence를 두 번 세지 않는다

**SOURCE-BACKED + INFERENCE:**

- MAJ result bit는 **한 번** flip하고 그 sense result를 받는 destructive destinations에 같은 값을 쓴다. destination 행마다 독립 MAJ 오류를 다시 뽑지 않는다.
- 그 뒤 실제 AAP copy가 있으면 current result를 실제 destination에 복사한 **그 write**의 추가 destination flip을 센다. 복사 자체가 없는 소비에 가상의 AAP를 만들지 않는다.
- 동일 MOV의 ACT/RD/WR/PRE 단계마다 AAP/MOV를 중복 주입하지 않는다. 실제 multihop destination writes는 서로 다른 occurrences일 수 있다.
- AAP로 lower된 상수 초기화는 AAP occurrence다. 동시에 독립 INIT fault를 더하지 않는다. NOT/INIT도 dirty operand의 영향은 물려받는다.
- 초기 x/R이 정상이라는 계약과 그 이후 copies의 eligible 여부를 분리한다.
- capture/feedback가 LC/GB와 opcode를 공유할 수 있으므로 **phase/purpose**가 필요하다. 계약상 건강한 capture/feedback에 blanket MOV 오류를 넣지 않는다.
- masked inactive column은 노출에서 빼고, 실제로 실행된 padding/scratch/CHECK는 write/consume 관계로 설명한다.

각 fresh flip을 뽑기 전에 해당 write의 eligible 여부가 정해지는 독립 channel 모델에서 기대 추가 flip 수는

$$
\mathbb E F_{\rm extra}
=rN_W+
10^{-10}\mathbb E[U_{\rm AAP}+U_{\rm LC}+U_{\rm GB}]
$$

처럼 계산할 수 있다. U는 전체 phase tags를 반영한 **eligible destination bit writes**다. U가 고정이면 그 기대값은 해당 count다. 작은 p 자체는 작거나 독립적인 output error를 뜻하지 않는다. 실제 execution의 U를 기록하고, sparse Binomial+uniform-site 표본법을 쓰려면 적법한 site universe와 fault-dependent control 흐름을 검증한다. count를 평균값 하나나 임의 상한으로 자르지 않는다.

### 6.2 MAJ-only reference의 재사용 조건

새 channel을0으로 만들었을 때 기존과 같은 MAJ sites·mask·destructive state update·후속 소비·decoder/feedback가 재현되면 이전 reference를 사용할 수 있다는 것이 계획의 조건이다. p=1.7e−6 또는 root 평균이 비슷하다는 사실은 그 증명이 아니다.

새 channel RNG 소비가 MAJ stream의 assignment를 밀어내면 안 된다. 대응을 검증한 common operation sites만 L/policy 간에 pair한다. source·type·role·node·MAT/row/column/bit-plane과 deterministic state gates를 연결한다.

만약 기존 logical MC와 새 AP/AAP 상태 모델의 MAJ semantics가 다르면, 계약을 왜곡해 parity를 강제하지 않는다. 완료된 과거 결과는 보존하고, 새 동일 engine·입력·common MAJ draw의 **별도 MAJ-only reference**를 사용한다. 필요한40,000 reference evaluations는 같은20,000 base draw의 paired 참조이며 독립 표본 수에 더하지 않는다.

## 7. g/L 선택표에 미치는 영향

| M,N;t,g,L | 검사/GEMV | W_ONLY bound 조건 | 새로운 mixed profile에서 확인할 점 |
|---|---:|---|---|
|4096,4096;2,4,1|**8,387,584**|초기 W role exposure sufficient escape≤8.590e−18,모든 다른fault0|완성곱 이전 shared copy는 L1도 보지 못할 수 있음; private/multi-role site map 필요|
|동일;L2|**4,193,280**|같은 제한조건에서≤3.436e−17|두 곱 내부의 상태 전파·copy lifetime과 첫 leaf Q를 확인; 검사 수 절반을 품질 우위로 대체 안 함|

W_ONLY 열은 **mixed 성능 예측이 아니다.** 새로운40,000개의 성공률·exact/SDC/DUE·alarm/feedback·노출 수는 아직 없다. 기존 MAJ-only 실제10pair에서 관측된 L1/L2 1% 성공99.280%/96.545%는 해당 profile의 결과로 보존한다. 이 비율을 새fault profile의 예상치나 전pair99% 보장으로 옮기지 않는다. [기존 완료 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md).

기본 source DATA8/CHECK10·11·11·11, full product16/18·19, clean root28/30·31을 유지한다. packed W16MiB+R21.5MiB, numeric products33,554,432·ADD33,546,240이라는 기준은 actual copy 노출 카운터와 다르다. 실제 AAP·이동·padding·scratch·추가 CHECK의 bit 수를 별도로 센다. [산술/매핑 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

별도 corrector 비용에는 normal calls·실제 alarms/repair·full-tuple feedback·finite Q16/배치/parent-ready·drain을 포함한다. mixed p가 이 빈도를 바꿀 수 있으므로 healthy native latency만으로 추가 지연을 정하지 않는다. 이 pass는 기본 g4/L4·8·12나 다른 승인 run을 변경하지 않는다.

### 새 fault law는 movement 최적화의 보존 조건도 바꾼다

explicitly healthy capture reads만 대체하는 cache는 snapshot/coherence 계약을 충족하면 같은 raw 상태를 제공할 수 있다. 그러나 **fault-eligible AAP/LC/GB destination writes**를 제거·합치면 mixed fault sites와 노출이 달라진다. “MAJ는 안 바꿨으니 품질이 동일”이라는 이전 건강한-MOV 조건의 추론을 그대로 사용할 수 없다.

coherence version은 실제 **post-copy-fault destination value**를 따라야 한다. pristine source alias나 gold를 cache에 넣으면 혼합 전파를 숨긴다. 새로운 copy model이나 최적화를 검증하기 위해 초기 x 보호·복제 checksum·다른 부호를 오늘 채택하는 것은 아니다.

## 8. 가정과 unresolved risks

| 항목 | 상태·해석 |
|---|---|
|R0 생성 순서|cleanW→R0→W overlay가 명시됨. dirty 재인코딩 금지|
|shared runtime x site|계약상 runtimecopy는 eligible이지만 실제 shared consumer graph는 UNBOUND|
|MAT 분할|DATA/CHECK가 분리된다는 사실과 upstream private copies는 다른 주장|
|single event support|bit/row fanout과 numeric DATA/CHECK Q는 다름. 실제 provenance 필요|
|fault persistence|AAP/MOV destination은 overwrite까지 유지. checkpoint마다 자동 reset하지 않음|
|syndrome0|codeword 일관성이지 clean-input 정답 보장 아님|
|멀티 오류|W_ONLY r³ bound를 W1+transient2 또는 shared-copy correlated 오류에 전이하지 않음|
|counter/표본|64bit 이상 exposure count,20k base draws·40k L평가·policies/refs 분모 분리|
|runtime oracle|평가는cleanW/x·독립gold. decoder는gold/fault위치를 받지 않음|
|상태·폭|actual signed bit/scratch·wideCHECK·candidatefit·atomicrawDUE를 보존|
|physical scope|p는functionalMC parameter; 실제AAP/MOV BER/native성능/PPL 미측정|
|현재 상태|새 실험NOT_STARTED. 다른g8/PIM/gem5 run을 조회·수정·재시작하지 않음|

## 9. 가장 작은 다음 작업 하나

**PROPOSED — 기존 계획의 SMALL validation에 occurrence→version→consumer-role ledger 하나를 붙인다.** 새 experiment ID·확률 sweep·본MC를 추가하는 작업이 아니다.

첫 고정 tile에서 MAJ/AAP/LC/GB의 mutually exclusive channel·phase tags, destination write generation, 실제 overwrite와 이후 consumer roles를 묶는다. 초기 W/private copy/shared-candidate x/R/partial-sum/상수 scratch를 구분한다. 계획에 이미 포함된 deterministic destination flip이 있는 경우에만 **정확히 그 한 bit**를 bind하고 다른 mask0에서 첫 checkpoint의 raw error·Q_DATA/Q_CHECK·Herror·published state를 기록한다. 실행 증거가 없으면 static classification만 남기고 reachability를 UNBOUND로 표시한다.

결과 분류는 null/masked,≤2심볼 정정범위,multi-symbol visible,kernel candidate다. shared site가 없으면 그 배제 근거도 결과다. 이 gate는 모델의 support를 판별하며 오류율·whole-MC 품질·native hardware를 측정하지 않는다.

이번 pass는 위 gate를 실행하지 않았다. CURRENT가 직접 연결한 README/config/관련 문서만 읽었고, 하위 primitive source·새구현 tree를 재귀 탐색하거나 원본 실제 배열을 새로 읽지 않았다. 계획의 validation을 구체화한 report만 저장하며 queue/scheduler나 진행 중인 실험에 지시를 추가하지 않는다.

## 10. 읽기·계산 provenance

RESEARCH_CONTEXT·00_core세파일 전부·CURRENT를 먼저 main에서 가져왔다. context v0.23/core/workflow는 이전 읽기와 SHA가 같음을 확인했고, CURRENT의 최신 혼합 PuM 요청과 관련 Nov9 recap을 읽었다. 새실험의 더 구체적인 fault scope는 해당 config/README에 한정하며 오래된MAJ-only 가정을 소급 수정하지 않았다.

| main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/10_workspace/CURRENT.md) | fb3640ef9fc2a37bf407181c529bc883ce2291e6 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) | 2d3021d0cd5f444f4cd361703e16a998c0dba311 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) | aed0e6fedeb5c1b5ce87cc64ac4b92c9ea9522c4 |
| [10_workspace/active/2026-11-09_piec_discussion_recap.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/10_workspace/active/2026-11-09_piec_discussion_recap.md) | 3ec8f78deb12420b7b3a3d94b9d3f34ff49da793 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/5d058a865ef3b75c9d21aabf329884557166f785/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) | bb980978aa9273a76bd68ab1fae0ac600f588e16 |

검산:W bit공간·이항 multiplicity·qL/T4/J 및stable smalltail 상계, configK×(1,2,3,4)의정수곱·Hkernel·임의4열70minor, signedx LSB1→0의100%relativeerror, L1/L2검사수. 결정론적 수학 검산이며 faultMC 표본을 만든 결과가 아니다.

문헌 사실은 encoding-preserving ABFT·모듈 배치의 조건과 high/low-level fault-site abstraction의 차이다. shared-copy blind error·W_ONLY 충분조건·site ledger와 gate는 이 report의 조건부 DERIVED/PROPOSED다. 실제 site가 그 조건을 만족하는지나 mixed99%를 확정하지 않았다.
