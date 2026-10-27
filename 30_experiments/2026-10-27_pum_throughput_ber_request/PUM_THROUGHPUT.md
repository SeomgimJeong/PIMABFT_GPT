# EXP-20261027-02: common MIMDRAM throughput

상태: **APPROVED / NOT RUN**. 사용자 지정 비교: MIMDRAM+PIEC 대 MIMDRAM+C2M. 구현자는 이번 비교에서 native C2M 계산기로 전환하지 않는다.

## 1. 비교군과 통제 조건

- `M0`: 무보호 MIMDRAM. 정상 GEMV 및 명령수의 기준.
- `MP_t`: 동일 MIMDRAM+PIEC; t=1,2,3,4와 r=2,4,6,8 후보. no retry.
- `MC_h`: 동일 MIMDRAM+C2M의 ECC 검사/복구 이식. `C2M_ECC_adapted`라고 기록. FR 반복 h=1,2,3 후보, default1. 검출 후 bounded replay; default max_retries=3 (초기 시도 포함 총4회), sensitivity0/1/7. 이는 실행 가능한 실험 설정이며 원문이 retry 상한3을 정했다는 뜻은 아님.

동일한 W[M,K]·x[K], signed INT8 데이터, 같은 M/K·dataflow·MAT/bank/채널 geometry·command timing·port·bus와 total physical resource를 사용한다. 보호 연산·metadata·scratch·buffer 때문에 사용 가능한 데이터 자원이 줄어드는 효과도 반영한다. PIEC checksum column/MAT을 공짜로 추가하거나 MC의 parity/copy를 무료로 두지 않는다.

주결과는 같은 유효 데이터 workload와 같은 총자원 비교다. 별도 표에 실제 redundancy bits/cells, 추가 연산, decoder/encoder/buffer를 기록한다. 코드 강도별 redundancy가 다르므로 무조건 equal-area라고 부르지 않는다. 면적 합성이 없으면 resource/cost sensitivity로 표시한다.

## 2. MIMDRAM/GEMV 기반

MIMDRAM 원문 Table3에는 GEMM/2mm/3mm와 multiplication/reduction이 있다. GEMV가 불가능한 구조는 아니지만 공개 GEMV 완제품이 있다고 가정하지 않는다. 신규 W[M,K] GEMV kernel을 만든다.

bringup은 output-column mapping: column 하나가 output 하나를 보유하고 K loop를 따라 곱셈/누산한다. W/R/x 배치·broadcast·scratch·K tiling을 실제로 센다. 큰 K의 W가 단일 MAT에 모두 들어간다고 가정하지 않는다. 후속으로 K-column-parallel multiply+LC/GB-MOV reduction을 비교하고 baseline/두 보호군에 같은 dataflow를 적용한다.

새 backend 후보는 `tud-ccc/gem5-CIMD @754789f1062b4d1c4d7c51da14a06c8f6175cb0a`다. AP/AAP timing과 실제 C++ 결과가 분리돼 있으므로 `ambit_microprograms/verify.py` 기반 shadow interpreter로 기능을 연결한다. `perform_rowop` n-bit multiply truncation과 microprogram 2n-bit output을 통일한다. source의 MAT-MIMD/LC/GB 이동 지원을 audit하고 필요한 부분을 원래 MIMDRAM 참조로 구현한다.

필요 MAT 기능이 없는 단계의 결과는 `PuD_PROXY`로 명시한다. generic trace/cycle 모델을 우선 구현해도 되지만 native MIMDRAM 숫자라고 부르지 않는다. gem5 빌드가 막혔다면 기능/명령 모델은 진행하고 native timing subgate만 BLOCKED로 둔다.

## 3. PIEC 실행 흐름

정상 W로 R=CW를 사전 계산해 저장한다. runtime에 y=Wx와 z=Rx를 별도 경로에서 실행한다. m개 K 항의 numeric partial이 같은 경계에 완성되면 모아서 s=C*yhat-zhat를 계산한다. t개 이하 후보를 decode하고 정상 부분합을 bank running output으로 commit한다. scratch/carry 초기화 또는 실제 MAT repair 후 다음 구간으로 진행한다. 정정 불가는 DUE, retry0이다.

가중 checksum의 넓은 R·product·accumulator를 실제 bitplane/limb로 실행한다. 같은 MAT SIMD는 같은 microprogram을 따라야 하므로 data만 8bit·check만 50bit를 동일 시간으로 처리하지 않는다. 별도 MAT 병렬화는 실제 MAT resource와 독립 명령 발행이 있을 때만 겹친다.

추가 비용 항목: R 배치/compute, x 복제, state 보존, gather/layout 전환, C*y reduction, syndrome, decoder, writeback, commit, reset. bank decoder는 기존 OD-ECC와 같은 연산기가 아니며 별도 지연·면적 후보다. 입력·bank verifier 정상 가정은 primary 모델에 명시한다. verifier의 gold data 사용은 금지한다.

## 4. MIMDRAM+C2M의 구현

### 4.1 원문과 이식의 경계

C2M §VII의 핵심은 AND/OR intermediate를 complementary 연산과 결합해 XOR 결과 FR을 만들고 선형 row ECC로 검사하는 것이다. §VIII-C Fig17 RCA+ECC는 이 보호가 RCA에도 적용됨을 뒷받침한다. 따라서 **원문 RCA+ECC 경로를 우선 재현하여 MIMDRAM의 add/multiply에 적용**한다. Johnson counter, mask-bit-sliced C2M GEMV, IARM 성능 이점은 이 비교에 가져오지 않는다.

각 이식 macro에 input payload/parity, destructive scratch copy, retained reference, FR expected parity, output parity, next consumer를 명세한다. 일반 MAJ/AND/OR output을 그대로 기존 ECC로 검사하거나 '어떤 오류도 잡는 detector'를 두지 않는다. Hamming/extended Hamming/BCH 중 실제 코드와 codeword granularity를 선택하고 실제 parity·syndrome·미검출을 계산한다. bringup toy parity와 최종 비교를 구분한다. 기본 비교 코드 후보는 extended Hamming, data128bits per codeword; tail padding과 실제 parity bits를 자동 계산한다. 다른 코드 선택은 manifest·원문 대응을 기록한다.

### 4.2 parity lifecycle 관문

비선형 연산에 입력 parity를 같은 AND/OR로 적용한 값은 일반적으로 output payload의 올바른 parity가 아니다. 다음 macro의 input encoding이 유효한지 확인해야 한다. source RCA+ECC의 invariant로 이를 해결하면 해당 근거와 테스트를 남긴다.

그 invariant를 그대로 이식하기 어려우면 다음 **보수적 reference adapter**를 구현할 수 있다. 정상 relation과 fault propagation 검증 후 사용하고, 원문 최적 이식과 같은 비용이라고 주장하지 않는다.

입력 a,b가 유효한 systematic encoded row일 때:

1. 실제 AP/AAP로 u=a AND b, v=a OR b를 만든다.
2. FR=v AND NOT(u)를 실제 실행한다. 정상 payload는 a XOR b.
3. expected parity=P(a) XOR P(b)와 FR payload의 codeword consistency를 검사한다. full encoded rows에서 같은 Boolean composite를 실행하는 동치 구현도 가능하나 전 비트의 physical route를 명시한다.
4. FR 반복 h는 retained u/v에서 FR을 h번 새로 계산하여 검사한다. source TableI의 per-counter 숫자를 그대로 붙이지 않는다.
5. fail하면 safe encoded inputs·scratch/live state를 복원한 뒤 macro/checkpoint를 재실행한다. 이전 누산 기여를 중복 추가하지 않는다.
6. pass 후 필요한 nonlinear output만 **실제로 관측한 payload**에서 bank encoder로 parity를 생성해 commit한다. golden 정답을 인코딩하지 않는다. 미검출된 wrong payload도 valid codeword로 재인코딩될 수 있으므로 SDC는 실제로 계수한다.

일반 MAJ는 `MAJ(a,b,c)=(a AND b) OR (c AND (a OR b))`이므로 세 paired macro로 lowering 가능하다: A(a,b)→u,v; B(c,v)→w=c AND v; C(u,w)→m=u OR w. A의 u/v, B의 w, C의 m의 parity lifecycle을 각각 보장한다. constant-input MAJ는 AND/OR 한 macro로 단순화할 수 있다. 이 방식은 구현 가능성을 위한 reference이며 명령수 고정배수를 측정값으로 대신하지 않는다.

각 encoded output re-encode에 gather/encode/parity-write, port, bytes와 지연을 부과한다. re-encoding-free 최적화는 증명·기능 검증 후 별도 arm으로 추가한다. **보수적 adapter만 완성됐을 경우 '일반 이식 상한 비용'으로 보고하고 최적 C2M 보호보다 PIEC가 우월하다고 단정하지 않는다.** 최적 경로를 찾지 못했다는 사실과 측정 결과를 함께 남긴다.

NOT metadata는 P(NOT a)=P(a) XOR P(all-ones payload) 관계를 사용한다. encoded row 전체를 무조건 반전하면 올바른 코드word라는 가정은 금지한다. 이동은 유효 코드word 복사와 실제 destination state를 추적한다.

### 4.3 재현 관문

- 모든 8개 Boolean 입력과 작은 encoded payload에서 MAJ equivalence, FR clean syndrome, output encoding을 검증한다.
- IR1/IR2/FR/parity-bit에 fault를 넣어 실제 target 결과·FR syndrome을 truth table로 만든다. escape pattern을 삭제하지 않는다.
- carry add/multiply에서 clean result와 exactly-once replay를 검증한다.
- bank ECC codec와 PIEC bank verifier의 primary 정상 가정을 나란히 둔다. primitive/checker FR 계산은 faultable이다.
- primary는 모든 active MAJ sense-result bit에 동일 p인 common IID 모델. 별도 paper-informed 모델에서 000/111·NOT/copy unlikely 조건을 반영한다. 두 결과를 섞지 않는다.

## 5. 시간·자원 모델

event 필드: event_id, dependency_ids, bank/subarray/MAT, source/destination rows, active columns, bitwidth, group/K range, resource, bytes, begin/end cycle, operation role(data/check/protect/verify/repair/replay).

필수 counts: logical MAJ/NOT, AP, AAP, ACT/PRE, LC/GB-MOV, read/write bytes, ECC check/encode, gather, checkpoint save/restore, retry count, checksum work, correction. 논리 MAJ와 AP/AAP를 중복 더하지 않는다. AAP 내부 TRA를 빠뜨리지 않는다.

finite resource: verifier/ECC port1개를 시작점으로 buffer2/8groups, 실제 gather bus width·주파수·command timing을 명시한다. known physical 값은 source에서 가져오고 미확인 decoder/encoder 비용은 sensitivity로 둔다. sweep은 서비스 시간/한 data segment compute 시간={0,0.01,0.05,0.1,0.5,1}, 0은 ideal latency 하한/throughput 상한이다. 실제 synthesis값처럼 표시하지 않는다. 가능한 경우 동일 공정의 작은 RTL 측정은 후속 선택이며 이번 필수 의존성은 아니다.

1bank bringup→4/16banks로 확장한다. MIMDRAM 원문의 base geometry를 한 profile로 고정하고 실제 supported concurrency만 사용한다. refresh, bank/CA/data-bus contention, tRRD/tFAW, finite MAT capacity, decoder busy/backpressure를 반영한다. 충분한 독립 그룹이 없는 경우 stage max로 throughput을 계산하지 않는다.

## 6. workload 및 sweep 순서

1. tiny correctness: M4/8, K16/64, m4/16/final, 모든 t와 두 보호군.
2. timing pilot: M256,K256, G16, m16/64/final, bank1, full-r codes. p=0. 필요한 경우 QEC 작은G8부터.
3. main feasible set: M=1024/4096, K=256/4096, G=16/32/64, m16/64/256/final, banks1/4/16. **전 Cartesian product를 무작정 실행하지 않는다.** pilot에서 병목을 식별해 각 축을 한 번씩 변화시키고 Pareto 후보에만 조합 확장한다.
4. input families: dense signed random, sparse x(90% zeros), alternating sign/high magnitude, one-hot correctness control. 상수영점 간소화는 모든 arm에 같은 규칙을 적용한다.
5. M이 G 배수가 아니면 마지막 그룹 padding/실제 payload를 기록한다. 유효 workload 분자에는 padding/checksum을 넣지 않는다.
6. warm-up, steady-state, drain을 포함하고 data/check preparation을 포함한 cold-run과 resident-weight runtime을 별도 보고한다. host의 R 사전생성은 one-time setup 비용으로 별도 기록한다.

## 7. throughput과 결과

유효 data work는 2MK operations/MAC2 convention. Attempt rate=attempted data GEMVs / total simulated seconds. Exact-goodput=정확한 데이터가 정상 승인된 GEMVs / total simulated seconds. attempted GOPS는 조기 abort일 때 완료 계산량과 다른 attempt-normalized rate임을 표시한다. completed useful ops rate도 같이 보고한다. checksum·재실행 중복 연산은 유효 분자에 더하지 않는다.

p=0 overhead와 이후 BER-dependent goodput을 모두 제시한다. normalized latency/throughput, 평균·p95·p99, raw operation/byte breakdown, buffer occupancy/verifier utilization, restore/replay 시간, 실제 redundancy bits와 parallel resource 사용량을 보고한다. 고정 footprint에서는 증설 대신 serialization/tiling 비용을 센다.

출력: baseline_reproduction/, adapter_proof/, nofault_throughput.csv, error_dependent_throughput.csv, operation_breakdown.csv, resource_contract.json, timeline.jsonl(작은 trace), plots/, RESULT_ANALYSIS.md. missing native features·conservative adapter·assumed latency는 LIMITATIONS.md에 남긴다.
