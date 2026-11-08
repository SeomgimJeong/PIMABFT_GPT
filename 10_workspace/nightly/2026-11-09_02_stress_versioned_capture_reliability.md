# Stress / Falsify — versioned capture의 안전성·진행성과 CHECK-only 오정정

- 날짜: **2026-11-09, Asia/Seoul**. Heartbeat: 2026-11-08T18:05:07.065Z.
- 읽기 기준 main: **22cca47d9dba22bf0faa88b88b2714627f1bedd5**. Explore: **2026-11-09_01_explore_versioned_capture_reuse_contract.md**.
- 결과: **조건부 snapshot-preservation 정리는 유지된다. 물리 cache의 coherence·진행성·성능은 미검증이다.**
- 아래 SOURCE-BACKED는 게시된 문서의 주장, DERIVED는 이번의 정확 계산/작은 protocol 모델, INFERENCE는 적용 판단이다. MODEL 반례를 현재 native 구현에서 관측한 결함으로 부르지 않는다.
- 본 heartbeat는 이 보고서 하나를 main에 게시하도록 명시적으로 승인한다. D35·기본 g4/L4·8·12·T0·별도 정상 corrector·whole-raw DUE·no retry는 유지한다. canonical/core·source/config·queue·scheduler 수정, 새 native/MC/build/producer replay·서버/live 조회는 0이다.

## 1. 가장 강한 결론을 공격한 결과

[Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/10_workspace/nightly/2026-11-09_01_explore_versioned_capture_reuse_contract.md)의 가장 강한 결론은 “같은 주소이면 재사용 가능”이 아니다. **같은 semantic arithmetic/fault graph에서 모든 capture가 intended snapshot과 bitwise 같고, packing·full-tuple feedback·이웃 상태·source lifetime이 보존되면 최종 출력도 기준 실행과 같다**는 조건부 결론이다.

**DERIVED — 이 완전한 전제 안의 숫자 반례는 찾지 못했다.** 같은 raw tuple을 같은 exact decoder/fit/DUE 정책에 주면 같은 결과가 나오며, 부모가 동일하게 commit된 상태를 소비한다는 DAG 귀납은 성립한다. checksum 손상·Q>2 오정정·whole-raw DUE도 양쪽에서 동일하게 보존된다. 따라서 재사용은 baseline의 신뢰성을 보존할 수 있지만, baseline의 잔류 SDC를 제거한다는 결론은 아니다.

이번에 구체화한 두 경계는 다음과 같다.

1. **신선한 cache라도 세 CHECK의 raw bit 손상으로 DATA가 0% 오차에서 200% 오차로 오정정될 수 있다.** 이후 checksum은 0이고 DUE가 없다. 이는 t=2 밖의 baseline decoder 경계이며 cache 정리의 반박이 아니다.
2. **credit-before-pin과 비어 있는 feedback 반환 경로만으로 deadlock-freedom은 성립하지 않는다.** 서로 다른 두 burst를 역순으로 pin/RMW lock하면, Q16의 두 credit만 사용해도 순환 대기가 가능하다. Explore가 OPEN으로 남긴 진행성의 구체적 negative control이다.

가장 중요한 미해결 위험은 **모든 실제 writer·alias·동적 version·completion·lease를 연결한 근거가 없어, 83개 symbolic 반복 중 특정 read 하나도 안전한 hit로 인증되지 않았다는 것**이다. “안전한 반복이 실제로 0개”라는 뜻은 아니다.

## 2. 근거가 확인한 범위

**SOURCE-BACKED:** [현재 인계](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/10_workspace/CURRENT.md), [L4 감사 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md), [실행·게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/30_experiments/publication/2026-11-08_execution_update/README.md)는 다음을 보고한다.

| 근거 | 확인되는 것 | 확인되지 않는 것 |
|---|---|---|
| 첫16출력×256항 prefix | 787명령·14 ordered AP/AAP template·508 checkpoint·7 wave | 전체 물리 cache의 동적 실행 |
| 정적 controls | 779 pinned output-write 충돌0, 90 interleaving×64 semantic flip mask=5,760 raw-state 동일 | 모든 fault mask·동시성·주소·writer의 전수 검증 |
| capture 첫 두 tuple | 202개의64B read·119 unique symbolic burst·83반복, payload 합계80B | physical hit·동일 version·실제 miss/eviction 수 |
| full-union 후보 | 별도 data 7,616B와 tags/ports/packing 필요 | 최소 용량·기존 Q16 내 무료 공간·달성 성능 |
| 완료 native15구성 | synthetic INT8·오류 삽입0·gold/ROI/DRAIN 검증, alarm/CORRECTED/DUE0 | cache prototype, faulted loaded feedback 또는 실제 OPT 품질과의 joint 결과 |

전체 stage timing·물리 mapping·동적 version은 PARTIAL/UNIDENTIFIABLE이다. 삭제된 상세 주소/시간 로그를 hash·크기·head/tail로 복원할 수 없다. 하위 command ledger/validation/CSV/source를 재귀 읽지 않았으므로 이번 문서의 SOURCE-BACKED는 **공개 요약의 근거 범위**다. 기존 5,760 controls를 이번에 재실행하거나 독립 raw artifact 감사한 것으로 표시하지 않는다.

[최신 native 게시](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/30_experiments/publication/2026-11-08_gem5_completed_update/README.md)의 L1/2 CHECK/P0와 L12 P0는 해당 게시 시점에 미완료다. 현재 서버 상태를 새로 확인하지 않았고, 별도 PIM 재시도 실험의 raw chunk 완료를 최종 감사 완료로 바꾸지 않는다.

## 3. 세 CHECK raw-bit 손상: 깨끗한 DATA를 잘못 고치는 경로

### 3.1 initiating fault와 적용 범위

**DERIVED / typed checkpoint-boundary control.** DATA/CHECK 산술 오류를 포함하는 현재 분석과 관련된 반례지만, 아래 세 raw bit를 만드는 **native MAJ site·명령·입력별 reachability나 발생률은 입증하지 않았다**. 세 bit/세 CHECK symbol을 세 MAJ fault 또는 한 영구 lane이라고 세지 않는다. cache·이동·저장·corrector는 정상이며 stale version은 없다.

실제 compact g4 계수는 [직접 연결된 Nov7 게시](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/30_experiments/publication/2026-11-07_gem5_completed_cases/README.md)에 literal로 제시되어 있고, [VSC 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/22cca47d9dba22bf0faa88b88b2714627f1bedd5/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md)은 같은 matrix SHA를 고정한다.

\[
K=\begin{pmatrix}
1&-1&-1&-1\\
1&2&-2&1\\
3&-2&1&2\\
2&2&-3&-1
\end{pmatrix},\quad H=[K|-I_4].
\]

matrix SHA256: 72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083.
이번 정확 계산에서 H의 70개 four-column minor는 모두 nonzero이며 절댓값은 1…26이다.

### 3.2 exact control

tuple 순서는 DATA0…3; CHECK0…3이다. 정상 tuple을

\[
z=(1,0,0,0;\ 1,1,3,2)
\]

로 둔다. DATA는 그대로 두고 CHECK0/1/3에 각각 XOR2/XOR2/XOR4의 한 bit를 뒤집으면

\[
r=(1,0,0,0;\ 3,3,3,6),\qquad
Hr=(-2,-2,0,-4).
\]

여기서 raw DATA는 정답과 같아 상대 L2 오차가 **0%**다. 하지만 다음 두-symbol error 설명이 정확하게 성립한다.

\[
e_{\mathrm{DATA0}}=-2,\qquad e_{\mathrm{CHECK2}}=-6,\qquad He=Hr.
\]

decoder가 r−e를 commit하면

\[
z'=(3,0,0,0;\ 3,3,9,6),\qquad Hz'=0.
\]

DATA 상대 L2는 \(|3-1|/|1|=\mathbf{200\%}\)가 된다. 모든 값은 signed5bit에 들어가며 현재 DATA/CHECK·40bit transport 범위보다 작다. overflow·FP·threshold·candidate-fit reject가 이 경로를 차단하지 않는다.

이번 검산은 8single+28double의 모든 support를 열거하고 정수 divisibility와 네 식 전체를 확인했다. 유일한 반경2 후보는 위 DATA0/CHECK2다. 별도 exact-integer 검산과 70minor 검사가 일치한다. 이는 실제 고장 3CHECK를 올바르게 알아내는 oracle이 없을 때의 **오정정**이다.

### 3.3 전파·재검사·retry

동일 gold를 가진 단순한 합법 INT8 예는 W의 (0,0)만1, x의0번만1, 나머지는0인 4096² GEMV다. 해당 그룹의 첫 검사 경계에 이 typed raw 변형을 놓고 이후 fault를0으로 두면, 정상 zero sibling을 더하는 모든 상위 노드가 z'를 유지한다. **CORRECTED 후의 부모/root는 syndrome0 PASS**하고 최종 전체 DATA 상대 L2도200%다. 이는 준비된 실제 fixture나 native fault run의 재현이 아니라, 정수 checkpoint 상태의 정확한 embedding이다.

첫 alarm은 CORRECTED로 끝나며 DUE가 아니다. 따라서 DUE에만 반응하는 가상의 retry가 있어도 발동하지 않는다. 현 PuD는 애초에 no retry다. 같은 잘못된 codeword를 다시 checksum 검사하는 것만으로는 gold를 식별하지 못한다.

**판정:** Q=3은 t=2 보장 밖이다. “CHECK만 손상되면 DATA는 안전하다”, “정정 뒤 checksum0이면 exact다”, “잔류 큰 오차는 모두 DUE로 드러난다”는 해석은 이 작은 control로 반박된다. Explore는 그런 보장을 하지 않는다. 올바른 cache는 이 경로까지 baseline과 똑같이 보존한다. p=1.7e−6에서의 SDC율·99% 통과 여부·L별 우열로 이 존재 예를 확대하지 않는다.

## 4. freshness·shared path의 negative controls

아래는 Explore의 계약에서 **빠뜨리면 안 되는 전제**를 재확인한 것이며, 현재 구현의 발견된 결함 목록이 아니다.

| control | 정확한 실패 | 계약의 어느 부분이 배제하는가 |
|---|---|---|
| whole stale codeword | intended z, cache0이면 H0 PASS·DATA100% 오차 | object/incarnation·intended snapshot·version·lifetime |
| mixed generation | old z/current2z에서 DATA와 일부 CHECK를 섞으면 반경2 후보가 old z를 commit·50% 오차 | tuple 공통 논리 epoch와 per-request source version |
| version ABA | 2bit even sequence: 0→2→0의 두 update 뒤 old payload0/현재2가 같은 tag0 | wrap/reset·allocation reuse 중 old entry/응답 생존 금지 또는 incarnation |
| stale neighbor RMW | cache0x00, 이웃 최신0x10에서 low nibble2를 stale base로 쓰면0x02; 올바른 값0x12 | fresh/current-version masked RMW와 full-state noninterference |
| 늦은 응답·commit | 이전 credit/node의 응답을 새 slot에 합치거나 ACK만 먼저 공개 | request/credit generation binding·실제 payload/feedback 완료 순서 |
| tag bit upset | lazy old version0 entry가 남아 있을 때 tag만0→1로 손상되면 intended1과 false hit·stale codeword PASS 가능 | 현재 healthy cache/control 가정. 물리 metadata fault 보장은 별도 |
| 공통 x 경로 | x'=x+Δx이면 DATA Wx', CHECK KWx'는 항상 H0 | 현재 source W/x·공통 입력 정상 가정 |

마지막 두 행은 **현재 PuD MAJ-only 모델 밖의 확장 경계**다. 특히 tag-bit 예는 stale payload를 version mismatch 때문에 보관해도 안전한 lazy design을 가정한 control이며 실제 cache tag가 존재한다는 뜻이 아니다. version은 coherence 정보이지 그 자체가 fault-detecting checksum은 아니다.

공통 x 예에서 W[:,0]=(1,0,0,0), x0=1을 shared path가 지속적으로0으로 바꾸면 DATA/CHECK 모두0이어서 검사에 걸리지 않는다. 같은 path로 재계산하면 같은 오답이다. 이는 최초 source assumption이 깨진 경우의 대수적 blind spot이며 초기 x 정상/별도 보호 전제를 반박하지 않는다.

## 5. 새 진행성 반례: 두 credit가 있어도 cross-line lock이 순환할 수 있다

### 5.1 최소 protocol 모델

**DERIVED / future reuse protocol boundary.** 실제 physical packing·lock 구현이 없는 현재 결과에 이 교착이 존재한다고 주장하지 않는다. 두 burst A/B에 capture C와 feedback W가 사용하는 **서로 겹치지 않는 logical masks**가 있다고 가정한다. 따라서 node ownership lease는 둘 다 올바르게 유지할 수 있다. 단, 구현이 보수적으로 full-burst lock을 잡는 후보를 생각한다.

- C와 W는 이미 각1credit를 확보했다. Q16 중2개만 사용하고 payload·feedback-return 용량도 예약돼 있다.
- C는 R(A)→R(B) 순서로 read pin을 잡고 immutable payload가 완성되면 둘 다 해제한다.
- W는 X(B)→X(A) 순서로 RMW exclusive lock을 잡고 full-tuple atomic commit 뒤 해제한다.
- lock은 완료까지 유지하며 별도 abort/release 경로는 없다.

다음 두 action만으로 멈춘다.

~~~text
C: acquire R(A)
W: acquire X(B)
C: wait R(B), held by W
W: wait X(A), held by C
~~~

이 hold-until-complete 방식은 위 toy policy의 가정이다. atomic tuple visibility 자체가 두 RMW lock을 동시에 보유하도록 요구하는 것은 아니다. physical burst 전체에 exclusive ownership lease를 주는 다른 계약이라면 위 두 logical lease의 공존 전제부터 달라진다.

wait graph는 C→W(B)→C(A)다. C는 payload를 완성하지 못해 A를 놓지 못하고 W는 full commit을 못해 B를 놓지 못한다. metadata/version은 올바르고 아직 잘못된 tuple이 publish되지 않았다. **안전성은 유지되지만 반환은 완료되지 않는다.** 기존 정상 또는 correctable-MAJ feedback이 이 writer를 필요로 할 수 있으며 새 물리 fault class를 가정할 필요가 없다.

### 5.2 작은 전수검산과 해석

C/W를 각각 [시작, 첫lock보유, 두lock보유, 완료]의 네 단계로 놓고 가능한 action을 모두 열거했다.

| 결과 | 정확한 유한 control 수 |
|---|---:|
| reachable states | 13 |
| enabled transition 합계 | 14 |
| maximal action traces | 4 |
| 직렬 순서로 둘 다 완료하는 traces | 2 |
| 같은 순환대기 상태에 이르는 traces | 2 |

두 deadlock trace는 첫 lock을 누가 먼저 잡느냐만 다르다. **2/4를 교착 확률50%로 해석하지 않는다.** scheduler 분포를 정하지 않았다. 이는 외부 활동 때문에 언젠가 풀릴 starvation이 아니라, 이 hold-until-complete 모델 안에서 enabled action이 없는 상태다.

**판정:** “credit-before-pin + feedback escape capacity ⇒ 전체 progress”라는 약한 충분조건은 성립하지 않는다. burst 간 pin/RMW acquisition·release 의존도 포함해야 한다. Explore는 native deadlock-freedom을 이미 OPEN으로 명시했으므로 그 완전한 안전성 정리의 반박은 아니다. source mask가 다르다는 사실만으로 physical lock 충돌이 사라지지도 않는다.

bounded raw-state equivalence가 완료된 실행들에서 맞더라도, 완료되지 않는 실행의 yield/시간을 인증하지 못한다. 이 반례의 새로운 latency 수치를 계산하거나 현재 whole-wave controller에 임의의 lock 동작을 덧붙이지 않는다. 추가 구현 선택을 채택하는 대신, 실제 후보의 wait-for graph가 이런 cycle을 배제하는지에 대한 근거가 필요하다.

## 6. persistent lane·accumulator·FP/threshold를 검사한 범위

**INFERENCE — 한 physical fault와 Q를 동일시하지 않는다.** persistent MAC lane/accumulator가 서로 다른 DATA/CHECK 역할에 재사용되면 한 고장이 여러 symbol을 오염시킬 수 있다. 반대로 매 checkpoint에서 새 오염이 실제로≤2symbol이고 정상 외부 feedback이 future-consumed carry/scratch까지 복원한다면, 같은 lane이 다시 고장 나더라도 매번 정정 가능할 수 있다. 영구적이라는 이유만으로 무조건 성공/실패 어느 쪽도 결론내지 못한다.

이번 cache control이나 세 CHECK bit 예로 한 lane의 실제 영향 support를 확정하지 않았다. 그 판단에는 실제 lane/bitplane/command·CHECK 실행·carry/scratch ownership 연결이 필요하다. 현재 PuD의 homogeneous IID MAJ proxy를 영구 lane 또는 시간당 오류율로 바꾸지 않았고, 별도 PIM H0/H1·1회 retry 결과를 PuD에 전용하지 않았다. 동일 물리 고장과 같은 deterministic 재계산을 유지하면 오류가 반복될 수 있으나, 현 PuD에 retry를 제안하거나 그 효과를 측정한 것은 아니다.

현재 보호 산술은 signed INT와 exact T0다. 세 CHECK control은 작은 비영 norm·정수만 써서 NaN/Inf·작은 분모·반올림·임계값 경계에 기대지 않는다. FP/T>0를 새 축으로 열지 않았다. bitwise root 동일성과 동일한 deterministic 후속 모델을 전제하면 같은 후속 결과를 얻지만, INT 상대 L2≤1% 자체를 OPT accuracy/PPL 안전성으로 바꾸지는 않는다.

부호 확장·폭·packing·candidate-fit·raw-DUE 보존을 바꾸는 cache 구현은 Explore의 동일 tuple 전제 밖이다. 수정된 DATA/CHECK만 맞고 이후 소비할 carry/임시 상태가 다르면 full-state 전제도 성립하지 않는다. 이 항목들에서 실제 새로운 결함을 확인할 source/native 근거는 이번 직접 읽기 범위에 없다.

## 7. traffic·g/L 판단: 살아남은 계산과 아직 결정 못 하는 것

**DERIVED:** 202×64=12,928B, 119×64=7,616B, 차이83×64=5,312B다. 이는 local symbolic read work의 **41.0891089%**이며, 총80B payload 기준 amplification은161.6→95.2다. Q16 payload는640B이므로 full-union data7,616B는 그11.9배다. 508=4×127, 5,760=90×64도 맞았다.

fixed injective identity/lifetime과 cold/no-eviction/read-once를 가정하고 write-version으로 분할한 Uv라면

\[
119\le U_v\le202,\qquad
B_{\rm ideal}=64U_v,\qquad
B_{\rm saved}=64(202-U_v).
\]

dynamic version이 없어서 특정 Uv를 결정하지 못한다. eviction·warm state·alias·physical remapping은 이 식의 적용 조건을 바꾸며 실제 miss/transaction/time과 같지 않다. small pinned fanout도 두 snapshot의 안정성·반환/packing·credit·진행성을 전제로 한 가능성이지 검증된 작은 cache 구현은 아니다.

| M,N; t,g,L | 논리 검사/GEMV | 이 pass의 reliability/cost 판단 |
|---|---:|---|
|4096²;2,4,1|8,387,584|기존 추가 평가. L4 두-tuple reuse 비율을 전이하지 않음 |
|4096²;2,4,2|4,193,280|batch256과 Q16을 구분. wave 전체 ACK·row lifetime 보존 필요 |
|4096²;2,4,4|2,096,128|local symbolic 기회 유지. 버전별 safe-hit 수·물리 진행·비용 OPEN |
|4096²;2,4,8|1,047,552|같은 t2 밖의 checksum 오정정 경계. 같은 hit율/시간 절감은 미입증 |
|4096²;2,4,12|699,392|120/240 mapping·독자 DAG·폭/fit 계약 유지. L4 증거로 cache를 자격화하지 않음 |

quality 제약을 만족하는 후보 안에서 added GEMV latency·실제 repair·전체 회로 비용을 비교하는 선택 원칙은 유지한다. 이 pass는 g/L 새 승자를 고르지 못했고 선택할 근거를 만들어내지 않았다. CHECK−M1=66.47852473325초에41.0891%를 곱해 cache speedup을 내거나, 기존 generic152,334 primitive를 cache 포함 area로 쓰지 않는다.

## 8. 살아남은 결론과 남은 가장 작은 확인

**survives:** source identity·intended per-bit snapshot·tuple epoch·packing·full-state commit/noninterference·semantic fault mapping이 실제로 만족되고 실행이 완료된다면, reuse와 baseline의 node별 decoder outcome/root DATA는 동일하다. 같은 입력·fault law 아래 quality/DUE/miscorrection의 분포도 동일하다. 실제 native cache가 이 전제를 만족한다는 인증이나 숫자 자체의 exact-success 보장은 아니다.

**not established:** 동적 writer/version coverage, 실제 source generation 유지, 지연 응답·coherence ACK의 물리 완료 순서, cross-line progress, version별 hit와 peak working set, loaded faulted 경로 비용·cache 면적/clock. 현재 15 healthy native 결과와 5,760 scoped controls가 이 빈칸을 채우지 않는다.

**PROPOSED — 기존 Explore의 단 하나의 version-ledger 보완을 그대로 좁힌다.** 같은787-command prefix 자료가 CURRENT의 직접 읽기 범위에 제공되면, intended read-mask와 모든 관련 may-write·feedback/row-reuse의 version·completion을 연결한다. 각 symbolic 반복을 SAFE/INVALID/UNKNOWN으로 구분하고, pin/RMW/ACK wait edges도 같은 근거에 표시한다. UNKNOWN을 hit로 세지 않는다. 이 작업은 승인·queue 등록·새 실험 ID·cache 채택이 아니며 이번에는 수행하지 않았다. 전체 source/native 구현이나 새로운 대형 fault 캠페인을 g/L 분석의 보편적 선행 조건으로 요구하지 않는다.

## 9. 문헌과 provenance

**REFERENCE:** [Linux sequence-counter 공식 문서](https://docs.kernel.org/locking/seqlock.html)는 copy 구간을 포함한 일관성 검사, writer serialization과 lifetime 한계를 설명한다. [공식 DMA guide](https://docs.kernel.org/core-api/dma-api-howto.html#types-of-dma-mappings)는 coherent memory에서도 valid 공개 전 store ordering이 필요하며, 다른 절에서는 공유 cache line의 overwrite 위험과 virtual/physical/device 주소 차이를 구분한다. 이들은 계약을 검토하는 참고다. Linux primitive가 PIEC에 구현됐거나 barrier 하나로 MAT ACK/lock 진행성이 증명된다는 뜻은 아니다. counter ABA·세 CHECK·AB/BA 모델의 계산은 본 보고서의 DERIVED다.

필수 context·00_core의 세 파일 전부·CURRENT·Explore를 고정 main에서 가져왔다. context/core/workflow는 이전 전체 읽기와 SHA 및 bytes가 같음을 확인했다. CURRENT는 새 앞부분을 읽고 나머지43,201문자가 이전 전체 읽기와 정확하게 같음을 대조했다. 00_core 디렉터리에는 아래 세 파일만 있었다. 추가 repository body는 CURRENT가 직접 연결한 아래 문서만 읽거나 이전 전체 읽기와 같은 bytes임을 확인했다. 기존 기술문서는 관련 절을 확인했다. 중첩 CSV/raw/receipt/source·다른 nightly·전체 tree 검색은 하지 않았다.

| 입력 | blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|7cbadd6493fbf79fa988b45d05f681b077307eaf|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|10_workspace/nightly/2026-11-09_01_explore_versioned_capture_reuse_contract.md|98b5d215bbd3c96961bdfe6e73f91a8a5b670ac2|
|30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md|8ae3a5a0c0c119e246cc6f2770512c2640ac2457|
|30_experiments/publication/2026-11-08_execution_update/README.md|7a81c1be37bc8e6fe7a6e55dd68a3d930cbc627d|
|30_experiments/publication/2026-11-08_gem5_completed_update/README.md|e3f5e69f5ab76ab93c69defaa798b05f0e5b146c|
|30_experiments/publication/2026-11-07_gem5_completed_cases/README.md|2f168c949b46b396c03614f4faae6733c2b75676|
|30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md|7e7e3e74a75fb6f4b674674f027130286006e1e0|
|30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md|b31dfa8aa60b68780d844238c91e789adb21aa08|
|10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md|eec82d958a24e8657cc14808471ab1b536754822|
|기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md|4829964c0b3c06c19db11bcb7226a0d353f3d510|
|10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md|b91b4c0e561dcb126a9faf518a4f1608da84d10f|
|30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json|c97c5525cba7ecfb14f3cf76deb81b91798866dd|
|기타/PIEC_Design_Verification_20261102.md|021173537560aa2dbc5b811a8bb1a808a4ffd289|

새 검산은 traffic 산술, 70정수 minor·36 support 검색, 세 CHECK control과 zero-sibling 전파, ABA/RMW 예 및13state lock 모델이다. 새 MC draw나 native fault 재현이 아니다. 이전 결과/실패와 별도 PIM 실행을 보존하며 새 제안을 CONFIRMED로 승격하지 않았다.
