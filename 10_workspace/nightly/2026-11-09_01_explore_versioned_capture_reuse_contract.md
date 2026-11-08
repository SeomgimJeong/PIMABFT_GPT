# Explore — capture burst를 재사용하면서 DEC의 raw snapshot을 보존할 수 있는가?

- 날짜: **2026-11-09, Asia/Seoul**. Trigger: 2026-11-08T15:59:34.841Z.
- main 기준: **189cd82158abd0e4b638e21bad573a882ddc7ba8**.
- 상태: **저장 감사 결과 검토·수학적 계약/반례·traffic 검산 완료**. cache 구현·physical mapping·속도/면적 결과는 OPEN이다.
- SOURCE-BACKED / DERIVED / INFERENCE / PROPOSED를 구분한다. 새 제안은 CONFIRMED가 아니다.
- 본 heartbeat의 report 작성·main 직접 commit은 이 파일의 task-scoped 게시 승인이다. D35 정책은 유지한다. 새 native/MC/build/producer replay·live polling·source/config/표본·scheduler 변경은0이다.

## 1. 단 하나의 우선 질문과 답

> **새 L4 감사에서 드러난 반복 capture read를 줄일 때, 어떤 snapshot/version 계약이 있어야 원래 DEC 신뢰성을 보존하는가?**

**INFERENCE — 같은 symbolic 주소를 다시 읽는다는 사실만으로 재사용이 안전하지 않다.** cache hit가 기준 실행과 같은 raw bits를 제공하고, feedback의 이웃 DATA/CHECK를 보존하며, 부모가 실제 full-tuple commit을 기다릴 때 숫자 결과를 보존할 수 있다. 주소·tuple epoch·write version을 분리하지 않으면 **MAJ 오류가 없어도** stale tuple이 PASS하거나 wrong correction을 만들 수 있다.

오늘 이 질문을 택한 이유는 비용 감사가 실제로 완료되어, 첫 두 tuple의 **202개 별도64B read/119개 unique symbolic burst**라는 구체적 기회를 제시했기 때문이다. 반면 실제 주소·동적 version·단계 timing은 UNIDENTIFIABLE로 남았다. 따라서 다음 불확실성은 “41.1% 빨라질 것인가”가 아니라 **어떤83개가 동일 snapshot의 재사용 가능한 read인가**다.

현재 기본 g4/L4·8·12, exact T0, 정상 별도 corrector, no retry, 전체 raw DATA+CHECK DUE·atomic feedback을 유지한다. 별도 PIM의1회 retry 실험을 PuD 정책에 도입하지 않는다. invalid cache 후보를 사용하지 않고 정상 capture를 얻는 bookkeeping도 GEMV 재계산이나 DUE retry의 채택이 아니다.

## 2. 새로 확보된 사실과 남은 범위

**SOURCE-BACKED:** EXP-20261108-01은 **PASS_SCOPED_PROJECTION**이다. actual stage timing·physical mapping·측정 speedup/구현 가격은 PARTIAL·UNIDENTIFIABLE이다.

| 감사 항목 | 게시된 결과 |
|---|---|
| 대상 | 완료 L4 M0/M1/CHECK의 저장 증거·동결 source |
| 정적 prefix | 첫16출력×첫256항 tile,787명령·14 ordered AP/AAP template·508checkpoint·7wave |
| 일관성 |779 pinned output-write 검사 충돌0, 전체 native AP/AAP count와 tree 수식 일치 |
| 결정론적 controls |90 interleaving×64 semantic flip mask=5760 raw-state 동일; fault-law/service/Q/ACK·17/Q16 순환대기·stale epoch/child 반례 PASS |
| capture 기회 | 첫2tuple의202개64B read,119 unique symbolic relative burst,83회 반복 |
| 자원 |두 tuple은 Q16 중2credit·payload **총80B**; full-union cache라면 별도7616B+tags/ports/packing |
| 아직 없음 |실제 physical 주소·동적 version·명령/자원/의존 시간 구간·stage wait/feedback 비용·실제 OPT 품질과의 joint 연결 |
| 실행 범위 |새 native/MC/producer replay0;20출력 SHA·독립 artifact 검증 PASS |

[CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/10_workspace/CURRENT.md), [감사 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md), [실행·게시 요약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/publication/2026-11-08_execution_update/README.md).

508이라는 수는 g4·16출력의4그룹에서 N256/L4의64leaf와63upper merge, 즉4×127로도 확인된다. 그러나 **202/119는 그508개 전체가 아니라 첫 두 tuple의 window**다. 그 비율을 whole tile이나 whole GEMV에 곱하지 않는다.

검증된 static prefix와 semantic-mask 조건을 whole physical cache의 coherence·점유·timing·deadlock 증명으로 확대하지 않는다. 승인된 로그 정리로 삭제된 상세 주소/시간 로그는 head/tail SHA나 파일 크기로 복원되지 않는다. 이번 pass도 잃은 trace를 재구성하거나 다른 archive를 전역 검색하지 않았다.

## 3. 41.1%의 정확한 단위: local modeled read work

**DERIVED:** 감사의64B transfer 단위를 그대로 사용하면

$$
B_{\rm original}=202\cdot64=12,928\ \mathrm B,
$$

$$
B_{\rm static\ union}=119\cdot64=7,616\ \mathrm B,
$$

$$
B_{\rm potential\ saved}=83\cdot64=5,312\ \mathrm B,
\qquad
83/202=41.0891\%.
$$

두 tuple의 transport payload는 각각8field×40bit=40B, **합계80B**다. 그러므로 이 window의 read amplification은161.6배에서 이상적인95.2배로 줄어드는 기회다. payload가160B라고 나누지 않는다. source의 실제 유효 bit 폭과40bit transport padding/sign extension도 구분한다.

이것은 **local symbolic request traffic** 계산이다. physical alias, transaction splitting/합치기, warm cache, eviction, timing overlap과 miss/writeback을 측정한 값은 아니다.

### 3.1 version으로 나누면 unique 수가 달라진다

각 request r의 symbolic burst를 a_r, 필요한 source-bit mask를 M_r, intended generation/version을 V_r라 하자. 우선 symbolic ID가 서로 다른 실제 burst를 구별하고, 하나의 mapping/lifetime window 안에 있다고 **가정**한다.

full-burst version 기준으로 request를 (a_r,V_r)로 분할한 수를 U_v라 하면, version refinement만 있는 조건에서

$$
119\le U_v\le202.
$$

cold·no-eviction·read-once 이상형의 traffic은64U_v, 줄일 수 있는 read work는64(202−U_v)다. actual finite-cache miss count가 정의상 U_v인 것은 아니다. eviction은 다시 읽게 만들고 warm state는 이 window 밖의 read를 이미 제공할 수 있다.

실제 mapping이 injective가 아니면119라는 하한도 바로 쓰지 못한다. 다른 relative label이 동일 physical burst로 합쳐지거나, 재매핑/할당 재사용으로 같은 label의 뜻이 바뀔 수 있다. **현재119는 physical tag inventory가 아니다.**

한 burst 안에서도 사용하지 않는 bit만 바뀌었다면 전체 line을 invalidation하는 것은 안전하지만 보수적이다. 더 세밀한 masked reuse는 M_r가 필요로 하는 bit들이 변하지 않았다는 별도 version/쓰기 증거가 있어야 한다.

## 4. 보존해야 할 것은 raw snapshot과 이웃 상태다

### 4.1 source identity와 consumer identity를 분리한다

**PROPOSED / 충분조건을 위한 계약:** checkpoint descriptor c는 적어도 다음을 고정한다.

- graph node·group·global term interval·computation epoch/generation.
- DATA/CHECK role·유효 폭·sign extension/packing map·필요 source mask.
- producer-complete 상태와 intended committed source versions.
- tuple credit의 allocation generation 및 outstanding read 응답 identity.

cache line의 identity는 **실제 burst/object를 식별하는 주소·mapping/allocation incarnation·write version**에 연결한다. 서로 다른 tuple이 같은 burst의 다른 mask를 사용할 수 있으므로, consumer node ID를 무조건 line key로 삼아 공유를 없앨 필요는 없다. 대신 **각 consumer의 intended snapshot에 hit가 맞는지**를 검사한다.

잘못된 예는 “relative 주소가 같고 cache valid이므로40B를 채운다”다. 필요한 예는 “이 descriptor가 요구하는 동일 source generation의 M_r bits가, 유효한 mapping과 write-version 아래에서 이미 확보됐다”다.

### 4.2 hit의 충분조건

**DERIVED:** baseline의 request r가 요구하는 intended snapshot의 bits를 X_r|M_r라 하자. cache entry e가 다음을 만족하면

$$
\mathrm{valid}(e,r)
\Longrightarrow
e|M_r=X_r|M_r
$$

를 보장할 수 있다.

1. 같은 live source object와 burst다. allocation/mapping incarnation이 맞고 사용 중 lifetime이 끝나지 않았다.
2. entry가 담는 bit 범위가 M_r를 덮는다. stale/빈 field를 coverage로 세지 않는다.
3. fill 이후 M_r에 대한 모든 write가 version/invalidation/update protocol에 포함된다.
4. payload fill의 완료와 validity 공개 순서가 정의돼 있다. metadata만 먼저 valid가 되지 않는다.
5. version 비교와 bit copy 사이를 pin/immutability 또는 올바른 validation으로 보호해 TOCTOU를 막는다.
6. read 응답은 원래 descriptor/credit generation에 귀속한다. 늦은 응답을 재사용된 slot의 새 tuple에 합치지 않는다.

각 line의 read가 자체적으로 일관돼도, DATA는 epoch e·CHECK는 e+1이면 tuple은 여전히 틀릴 수 있다. 따라서 **tuple의 공통 논리 epoch/intended versions**가 필요하다. 단지 각 line에서 시작/끝 version이 같다는 검사만으로 DATA/CHECK snapshot의 대응을 증명하지 않는다.

READY는 required source masks가 동일 descriptor의 snapshot으로 모두 채워지고, 올바른 확장/packing으로8×40bit transport fields가 유효할 때다. padding320bit를 전부 DRAM에서 읽어야 한다는 뜻은 아니다. producer commit이 완료되지 않은 tuple을 decoder에 주지 않는다.

### 4.3 feedback의 ACK는 coherence까지 포함해야 한다

현재 기준대로 가능한 정정은 DATA+CHECK 전체를 원자적으로 반영한다. DUE/표현 불가 후보는 원래 raw tuple 전체를 유지한다. 부모는 **실제 소비 상태의 commit** 뒤에 진행한다. cache를 추가한다면 그 ACK 전에 해당 write를 cache가 반영/무효화했어야 한다.

destructive AP/AAP·MUL/ADD 결과·staging/row reuse·정정 feedback·다른 group의 RMW가 relevant source bits에 쓰면, 그 write도 같은 version protocol에 참여해야 한다. epoch equality는 참여하지 않은 write를 검출하는 오류부호가 아니다.

capture-only cache를 최신 RMW의 base로 자동 재사용하지 않는다. tuple의 raw snapshot을 정확하게 읽었더라도, 이후 다른 group이 수정한 이웃 bit를 stale full-burst writeback으로 덮어쓸 수 있다. 안전한 선택은 fresh/current-version masked RMW 또는 동등한 atomic masked write·serialization 계약이다.

### 4.4 ordering 문헌은 계약의 참고이며 현재 구현 증거가 아니다

**REFERENCE:** Linux sequence-counter 문서는 data copy를 read section 안에서 수행하고 시작/끝의 같은 even count를 확인하는 일관성 조건, writer serialization, pointer lifetime의 한계를 명시한다. 이 문서가 현재 PIEC에 seqlock이 구현됐음을 뜻하지는 않는다. [공식 sequence-counter 문서](https://docs.kernel.org/locking/seqlock.html).

**REFERENCE:** Linux DMA guide는 coherent memory에서도 descriptor stores의 순서를 위해 barrier가 필요할 수 있으며 CPU virtual/physical/device bus address를 구분한다. metadata의 원자적 store가 실제 device payload 완료를 자동 보장하지 않는다는 참고다. [공식 DMA guide, address/ordering 절](https://docs.kernel.org/core-api/dma-api-howto.html).

이 CPU/DMA API를 MAT controller에 그대로 채택하거나 Linux barrier 하나로 DRAM ACK·physical mapping이 증명된다고 하지 않는다. 실제 PIEC protocol의 request/response·write completion 순서를 정해야 한다.

**DERIVED:** finite w-bit sequence를 update마다2씩 올리면2^(w−1) update 뒤 같은 값이 다시 나타날 수 있다. counter wrap/reset·할당 재사용 동안 오래된 entry가 살지 못하게 하거나 incarnation을 포함하는 규칙이 필요하다. 큰 counter를 택했다는 것만으로 무한 lifetime을 보장하지 않는다.

invalid cache 후보의 폐기는 숫자 결과를 decoder에 publish하기 전의 read bookkeeping이다. intended node가 살아 있고 stable source를 확보할 수 있을 때만 fresh capture로 대체한다. source generation 자체가 사라졌다면 “최신 다른 값”으로 조용히 대체하지 않고 계약 위반을 드러내야 한다. 이 조건은 PuD no-retry 정책을 바꾸지 않는다.

## 5. 작은 정확 반례: checksum PASS는 cache freshness가 아니다

**DERIVED / 구현 계약 반례. 현재 코드의 관측 bug나 MAJ 주입 결과가 아님.**

현재 compact DEC g4는 H=[K|−I4]이며 K의 첫 DATA 열은 (1,1,3,2)다. 따라서 다음 tuple은 valid codeword다.

$$
z=(1,0,0,0,\ 1,1,3,2),
\qquad Hz=0.
$$

tuple 순서는 DATA4/CHECK4다. 값은 모두 작아 overflow나 candidate-fit 문제가 아니다. source identity가 다른 두 computation generation을 같은 주소에서 재사용한다고 가정한다.

### 5.1 whole stale tuple은 그대로 PASS한다

old generation이0, current intended raw tuple이z인데 cache가 old0을 반환하면 syndrome0으로 PASS한다. DATA gold는(1,0,0,0), 반환은0이므로 relative L2는 **100%**다. 같은 구간에 W의 첫 DATA 값1·x=1, 나머지0인 정상 integer 예로 gold를 구성할 수 있다.

기존 raw-capture baseline의 오류가 아니라, generation을 검사하지 않은 cache 제안이 만든 오류다. 신드롬 검사는 현재 computation의 최신성을 증명하지 않는다.

### 5.2 mixed versions는 정상 CHECK를 고치는 wrong correction을 만들 수 있다

old tuple이z, current intended tuple이2z라고 하자. old DATA1/CHECK1/CHECK2를 재사용하고 나머지는 current 값을 읽으면

$$
u=(1,0,0,0,\ 1,1,6,4),
\qquad Hu=(0,0,-3,-2).
$$

반경2 integer candidate는 CHECK3/4의(3,2)다. DEC가 이를 빼면 **old z**로 돌아간다. current DATA gold2 대신1을 반환하므로 relative L2는 **50%**다.

target2z와 raw u 사이에는 이미3개의 stale symbol이 있다. DEC의 Q≤2 정정 보장을 반박하는 사례가 아니다. cache가 정정기 입력의 source 계약을 깨뜨린 것이다. 모든1/2-support를 열거해 full4식·정수 divisibility와 반환값을 검산했다. 실제 µProgram/site의 fault reachability나 이 사건 확률은 주장하지 않는다.

### 5.3 이웃 RMW는 내 tuple이 맞아도 다른 group을 훼손한다

한 byte의 low nibble이 group A, high nibble이 group B라고 추상화한다. cache에는0x00이 남아 있고 B의 정상 update로 실제 byte가0x10이 됐다고 하자. A가 low nibble2를 쓰면서 stale0x00을 RMW base로 사용하면0x02를 쓴다. 올바른 결과는 **0x12**다.

A 자체의 raw/수정값이 맞아도 B의 최신 값이 소실된다. nibble 예시는 실제 bitplane packing의 재현이 아니라 **이웃 보존 의무**를 보이는 최소한의 byte 모델이다. capture tuple equality만으로 full-state noninterference가 보장되지 않는다.

## 6. 숫자 품질 보존의 조건부 증명

**DERIVED:** 같은 semantic MAJ/AP graph·입력·폭/정수 해석·decoder/fit/DUE 정책을 고정하고, 각 semantic fault-ID에 같은 mask ξ를 결합한다. capture/MOV/storage/control/feedback은 현재 모델처럼 건강하다고 가정한다.

1. 각 capture request가 §4의 validity 조건을 만족하면 assembly된 raw DATA+CHECK tuple은 baseline과 bitwise 동일하다.
2. 같은 tuple·profile에 대한 deterministic exact decoder와 표현 가능성 검사는 같은 status·후보·raw fallback을 낸다.
3. full-tuple writeback와 이웃 보존·coherence ACK가 맞으면 parent가 소비하는 값도 동일하다.
4. 이를 DAG 순서로 반복하면 전체 committed state와 root DATA가 동일하다.

따라서 모든 허용 ξ에 대해

$$
Y_{\rm reuse}(u,\xi)=Y_{\rm baseline}(u,\xi)
$$

이며, 같은 fault law로 적분하면 exact/quality/DUE/오정정 비율도 동일하다. 현재 no-retry·raw whole-tuple DUE 정책을 그대로 포함한다.

이것은 **충분조건에 대한 proof**이지 cache prototype의 검증 결과가 아니다. 같은 MAJ count만으로 같은 operands·site semantics를 보장하지 않는다. width-context interleaving은 data/control/width resource의 독립성이나 명시적 의존을 별도로 확인해야 한다.

현재 감사는 even/odd MAT의 global term interval과 semantic fault-ID 좌표를 포함한 조건부 controls를 검증했다. 이것은 proof를 적용할 토대지만 full mapping·dynamic version·native state까지 자격화한 것은 아니다.

FIFO 난수 소비 순서가 달라지면 같은 seed에서 pathwise 동일한 fault를 받는다는 주장도 달라진다. IID distributional equivalence가 가능하더라도 별도로 증명/명명한다. 시간당 오류·읽기 transaction 오류·cache bit 오류를 추가하는 future model에는 현재의 건강한 MOV/cache 가정을 자동 적용하지 않는다.

## 7. 자원 설계의 두 조건부 방향

**PROPOSED:** 다음은 구현 선택지가 아니라 동일 snapshot 계약을 만족시킬 수 있는 두 모델이다.

| 방향 | 데이터 유지 방식 | 필요한 계약·비용 경계 |
|---|---|---|
| retained versioned cache | burst를 보관해 다른 tuple/request에 hit 제공 | physical/mapping tag,write version·invalidation,eviction,ports·coverage,feedback coherence 필요 |
| 작은 pinned-batch fanout | 함께 ready인 두 tuple의 stable masks를 묶고 unique burst를 한번 읽어 각40B payload로 바로 분배 | 두 snapshot의 lifetime·source pin,2tuple credits,burst scratch/packing metadata·반환 경로 필요 |

full119-line union을 모두 보관하는 경우 **7616B data**가 필요하다. tags/version/coverage·ports·packing 비용은 별도다. 이 값은 가능한 충분 data footprint이지 최소 cache 용량이 아니다. version splitting이 일어나면119 single-version 가정도 달라진다.

순서가 주어지면 key의 first-use부터 last-use까지의 live interval을 구해 peak working set을 계산할 수 있다. 두 tuple snapshot을 먼저 안정화하고 burst마다 두 payload에 즉시 fanout한다면, full union 대신 한 burst scratch+payload+metadata로 진행할 가능성도 있다. actual order·동시 소비·packing·version proof 없이 그 작은 용량을 확정하지 않는다.

Q16의 payload만은16×40=640B다.7616B는 그 **11.9배**이며 별도cache data다. 두 tuple80B·2credit을 사용한다는 사실이7616B를 기존 Q 안의 공짜 공간으로 만들지는 않는다. 기존 generic decoder/Q16 primitive 수에 새 cache/ports/version control의 area를 숨기지 않는다.

### 7.1 credit·pin·ACK의 진행 계약

tuple credit와 필요한 return/buffer 용량을 확보한 뒤 capture-only snapshot pin을 잡는 방향으로 의존을 정한다. 작은 batch는 함께 확보하거나 single-capture fallback을 허용해, 한 credit를 잡은 채 두 번째 credit가 나올 때까지 head progress를 막지 않게 한다.

immutable40B raw payload를 완성하면 capture-only read pin은 해제할 수 있다. 하지만 source row가 다른 generation에 덮이지 않도록 하는 기존 **node lifetime/ownership lease**는 필요한 commit/소비 시점까지 유지한다. feedback writer가 snapshot read lock의 해제를 기다리는데 reader는 자기 feedback ACK를 기다리는 순환을 만들지 않는다.

feedback에는 새로운 capture가 Q16을 다 잡아도 진행할 수 있는 반환/drain 경로가 있어야 한다.17번째 tuple을 기다리는 모델 반례가 PASS했다는 사실은 유용한 정적 guardrail이지만, cache가 추가된 native deadlock-freedom 증명은 아니다.

기존 L1/2 launcher의 guest descriptor batch 최대256과 **실제 Q16 capture credit16**도 구분한다. 첫 wave1024/512 descriptor를4/2batch로 나누고 모든 batch ACK 뒤 부모를 진행한다. 이 batching은 Q buffer를 늘리지 않았으며, cache의 snapshot/ownership 조건을 생략할 이유가 아니다. [직접 연결된 L1/2 실행 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md).

## 8. 현재 g/L 비용 판단에 붙이는 범위

**SOURCE-BACKED:** 새 게시에는 healthy native15개가 완료되어 L1/2 M0/M1과 L12 CHECK까지 추가됐다. CHECK/P0 L1/2는 디스크 guard 중단 결과를 보존한 뒤 별도 승인된 quiet run에서 재실행 중이며, 원래 L12P0도 미완료다. 이번 pass는 프로세스를 조회하거나 재시작하지 않았다. [최신 완료15구성](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/publication/2026-11-08_gem5_completed_update/README.md).

| M,N;t,g,L | 논리 검사/GEMV | healthy M1 / CHECK, simulated s | 이 report의 capture-reuse 판단 |
|---|---:|---:|---|
|4096,4096;2,4,1|8,387,584|640.615 /미완료|현재 두-tuple L4 기회를 전이하지 않음 |
|동일;L2|4,193,280|633.954 /미완료|descriptor batch·snapshot lifetime을 보존해야 함 |
|동일;L4|2,096,128|627.538 /694.017|첫2tuple202→119는 conditional local 기회. 전체 speedup 아님 |
|동일;L8|1,047,552|622.021 /656.034|동일 비율의 hit를 가정하지 않음 |
|동일;L12|699,392|622.981 /646.444|별도120/240매핑·DAG·폭/feedback 계약 유지 |

baseline source DATA8/CHECK10·11·11·11, full product16/18·19, clean root28/30·31과 packed 원본 W16MiB+R21.5MiB를 유지한다. numeric products33,554,432·ADD33,546,240은 공통 기준이다. 새로운 cache가 이 arithmetic·부호·faulted-state fit을 축소하는 권한이 아니다. [기본 구조](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [폭/feedback 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

교체하려는 capture path의 실제 critical-path 시간이 T_cap이고, 그중 재사용 가능한 부분과 schedule 이득이 알려져야 전체 ΔT를 말할 수 있다. 현재 두-tuple5312B 감소를 whole ROI나66.48초 CHECK−M1에 그대로 곱할 수 없다. hits의 lookup/version/packing·추가 pinning stall·port 경합·cache fill/eviction은 이득을 줄이거나 스케줄을 바꿀 수 있다.

정상15개는 오류 삽입0이다. 실제 OPT 품질과의 연결, loaded alarm/feedback 효과, physical calibration·cache area·달성MHz는 OPEN이다. core/Q16의 기존generic152,334 primitive를 새cache 포함 area로 재사용하지 않는다. [기본 평가군/회로 reference](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

**PROPOSED 선택 원칙:** 현재99% raw-quality 계약을 보존하는 후보 안에서 added GEMV latency·실제 repair·전체 비용을 비교한다. captured bytes 감소는 보조 비용 지표다. snapshot 보존 proof 없이 재사용을 채택하거나, 구현되지 않은 cache의 read 감소를 측정 speedup으로 발표하지 않는다. 기본 g4/L4·8·12나 다른 승인 실험의 설정을 변경하지 않는다.

## 9. 가정·미해결 위험과 다음 작업 하나

| 항목 | 상태·해석 |
|---|---|
|119 symbolic bursts|정적 prefix의 namespace. physical identity/lifetime/alias OPEN |
|202→119 read work|64B·cold·single-version·no-eviction 조건의local상한. actual transaction/miss/time 아님 |
|write coverage|AP/ADD/destructive scratch·feedback·row reuse·neighbor RMW의 conservative may-write 필요 |
|tuple consistency|개별 line-valid와 공통 node/epoch snapshot은 다름 |
|inflight 응답|credit generation·request id·expected version에 bind. stale completion 차단 필요 |
|raw-DUE·candidate fit|원래 whole raw tuple/표현 조건 유지. cache가 field별 “복구”를 합성하지 않음 |
|이웃 상태|capture equality 외에maskedwrite/RMW noninterference 필요 |
|진행|credit-before-pin·capturepin 해제·ownership lease·feedback escape path 검토 |
|fault semantics|건강한capture/MOV와semanticMAJ IDs 조건. 새cachefault/time-basedmodel로 확대 안 함 |
|증거 수준|5760controls는 scoped MODEL. 최적화prototype/native/speedup/가격은 없음 |
|로그·주소|삭제 상세로그를 hash로 복원하지 않음. workspace virtual주소를 physical로 바꾸어 부르지 않음 |
|PIM retry|별도 사용자 승인 실험 상태를 유지. PuD no-retry로의 변경 없음 |

**PROPOSED — 기존 EXP-20261108-01의 같은787-command prefix에 symbolic write-version ledger를 붙이는 작업 하나.** 새 experiment ID·MC/native 실행·cache 구현을 추가하지 않는다.

그 감사의 관련 source/명령 ledger가 CURRENT의 직접 읽기 범위에 놓이면, 기존 capture request마다 (symbolic burst,consumer node/epoch,required mask,write-version class)를 붙인다. AP template·ADD·feedback/row-reuse의 conservative may-write sets로 invalidation을 넣고,83개 unversioned 반복 중 같은 intended version으로 남는 수와 peak live-key footprint를 계산한다. unknown alias·completion-order·feedback 범위는 UNKNOWN으로 보존한다.

이것은 이미 끝난 감사의 **범위를 확장하기 전에 재사용 조건을 명시하는 작은 보완**이다. full physical trace를 새로 만들어내거나, source가 없는 field를 추측하지 않는다. 결과에 따라 retained cache 또는 pinned fanout의 조건부 traffic/resource 표를 좁힐 수 있다. 오늘은 하위 artifact를 재귀 읽거나 이 작업을 queue/scheduler에 등록하지 않았다.

## 10. 읽기·검산 provenance

RESEARCH_CONTEXT·00_core세파일 전부·CURRENT를 먼저 main에서 가져왔다. context v0.23/core/workflow는 이전 읽기와 SHA가 같음을 확인했고 CURRENT의 Nov8 감사·완료15구성·실행/로그 상태를 읽었다. 이후 CURRENT가 직접 연결한 아래 관련 문서만 선택했다. 감사 run의 하위 JSON/command ledger·publication CSV·전체 repository를 재귀 탐색하지 않았다.

| main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/10_workspace/CURRENT.md) | 7cbadd6493fbf79fa988b45d05f681b077307eaf |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/publication/2026-11-08_execution_update/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/publication/2026-11-08_execution_update/README.md) | 7a81c1be37bc8e6fe7a6e55dd68a3d930cbc627d |
| [30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md) | 8ae3a5a0c0c119e246cc6f2770512c2640ac2457 |
| [30_experiments/publication/2026-11-08_gem5_completed_update/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/publication/2026-11-08_gem5_completed_update/README.md) | e3f5e69f5ab76ab93c69defaa798b05f0e5b146c |
| [30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md) | 7e7e3e74a75fb6f4b674674f027130286006e1e0 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/189cd82158abd0e4b638e21bad573a882ddc7ba8/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |

검산:202/119/83의64B traffic·총80B payload amplification·Q16 payload 대비 footprint,4×127 prefix checkpoint 수, compact H의 stale/mixed tuple syndrome와1/2-support decoder 후보, neighbor nibble RMW. 계산은 결정론적이며 새 fault-MC 표본이 아니다.

문헌이 말하는 것은 sequence-counter 일관성 조건·lifetime 한계, DMA address/ordering 구분이다. 현재 snapshot 계약·pathwise preservation·coalesced fanout·version ledger는 보고서의 DERIVED/PROPOSED이며 Linux 기법이 PIEC에 구현됐다는 주장이 아니다. 새 제안을 CONFIRMED로 승격하지 않았다.
