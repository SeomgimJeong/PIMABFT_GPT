# 2026-10-28 — PuDGhost BER, MIMDRAM/native C2M, 부분합 output 정정

**사용자 요청으로 main에 저장하는 대화 정리와 분석.** 상태: 분석 계산 완료, 실제 native fault simulation 미실행. 프로젝트의 다른 대화 ‘Ambit 논문 설명’ 원문은 Personal Context unavailable로 조회하지 못했다. 아래 PuDGhost 수치는 논문 원문에서 독립 확인했다.

## 1. 이번에 명확해진 요구와 기존 작업의 위치

- GEMV는 W[M,N]×x[N]→y[M]로 통일한다. correction 단위는 output 값 하나다. 한 값의 여러 비트가 틀려도 symbol 오류 하나로 센다.
- g개 output을 묶고 L개 입력 항마다 현재 부분합을 검증·정정한다. 예: 데이터8개 중3개가 틀리고 checks가 정상이면 TEC 정정 대상이다.
- SEC/DEC/TEC/QEC를 모두 비교한다. checksum 계산 자체의 오류도 포함한다. 목표 %는 checkpoint·조건부 정정·전체 GEMV별로 정의한다.
- **이번 요청의 C2M 첫 단계는 XOR-ECC를 완전히 뺀 native Johnson/high-radix counting 연산이다. 이후 XOR-ECC 적용을 별도 분석한다.** 기존의 same-MIMDRAM C2M 보호법 adapter는 다른 비교다.
- 기존 MIMDRAM+PIEC vs MIMDRAM+C2M_ECC_adapted throughput 계획과 결과는 보존한다. native C2M의 적은 명령 수를 보호법 이식의 명령 수로 가져오지 않는다. C2M+PIEC 실행 제외 결정을 변경한 것으로 간주하지 않는다. 아래 C2M의 이상적 symbol-code 수치는 분석용 forecast다.
- 최신 repository의 PuD PIEC는 no-retry/correction-only, INT 범위를 유지한다. C2M XOR-ECC가 사용하는 내부 재계산은 그 baseline의 별도 recovery 비용이다. PIM61+3와 deferred PIM simulator는 변경하지 않는다.
- 기존 EXP27-02/03/04는 17,234-job bounded pilot이 게시됐지만 native/large/precision은 PARTIAL이다. EXECUTION.md를 현재 결과로 읽고 초기 ‘NOT RUN’ 문구는 역사적 등록 상태로 읽는다. 이번 작은 계산은 그 pilot을 재실행한 것이 아니다.

## 2. PuDGhost 9.2e-5의 정확한 의미

출처: [PuDGhost arXiv2606.19119](https://arxiv.org/pdf/2606.19119), §10.1/Fig20, §8.3.3. 8192 random MAJ3 screening에서 오류0인 columns만 남기고 실행 단계에서128개 추가 입력을 검사한다. Base는 screening 때와 달리 실행 때 adjacent-row pattern을 바꾼다. Base의 post-screen BER가 논문 평균9.2e-5, Column Break Rate가2.1%다. 최선 CS-2-1은 BER91배 개선을 보고하므로 약1.01e-6은 비율로 환산한 sensitivity 값이다.

논리 MAJ3는 operand를2행씩 복제하고 상수0/1을 더한8-row SiMRA, Frac 제외, case study3모듈이다. modified-decoder Ambit/MIMDRAM의 보편적 측정 BER가 아니며 복사/AAP BER를 측정한 값도 아니다. Fig20의 요약 통계를 전체 시행의 단순 산술 평균 BER로 재해석하지 않는다.

**따라서 p=9.2e-5는 논문 근거가 있는 scalar sensitivity 기준점으로 사용한다.** PuDGhost는 concurrent-column 데이터가 결과에 영향을 준다고 밝히므로 독립 Bernoulli는 추가 모델 가정이다. checksum columns를 채우면 물리 입력 패턴이 바뀌어 p 자체도 변할 수 있다. fixed-p 결과를 물리 검증으로 발표하지 않는다.

## 3. 이전 설명에서 바로잡은 동작 계수

공식 [MIMDRAM multu](https://github.com/CMU-SAFARI/MIMDRAM/blob/main/microworkloads/11_multu-plus.c), [addition](https://github.com/CMU-SAFARI/MIMDRAM/blob/main/microworkloads/00_addition-plus.c), [주소 정의](https://github.com/CMU-SAFARI/MIMDRAM/blob/main/microworkloads/mimdram.h)를 확인했다.

| 연산 | AAP/AP 합계 | 실제 MAJ sensing/bitline |
|---|---:|---:|
| b×b unsigned full2b product |11b²−5b−1|4b²−3b|
| b8 곱셈 |663|232|
| a-bit 덧셈 |8a+1|3a|

8bit 곱셈은168 explicit AP 외에64 MAJ-bearing AAP가 있다. **663을663 MAJ로 읽거나 AP만 fault site로 세지 않는다.** AAP(dst,src)에서 triple source sensing은 MAJ, 단일 source를 여러 destination에 복제하는 것은 별도 MAJ로 세지 않는다. code의 2b 출력 할당과 마지막 carry 기록으로 full8×8→16을 확인했다.

출력별 bitline에 하나의 dot product를 두고 k를 순차 처리하는 제안 매핑에서,

    U_MAJ = 232N + 3a(N−1)
    U_rowops = 663N + (8a+1)(N−1)

이다. M256/N64/UINT8/a22이면 각각19006/53583이다. 첫 곱 copy·zero extension·layout·verification·migration 등은 별도다. N과 weight/check 폭이 커지면 MAT row 용량으로 tiling이 필요하다. 논문이 이 standalone GEMV 매핑을 평가했다고 주장하지 않는다.

MIMDRAM의 다른 매핑은 N방향 product SIMD와 LC/GB-MOV reduction을 사용한다. 이 경우 경로별 event count와 output fanout을 다시 추적해야 한다. 663은 SIMD 명령열 길이여서 MN을 곱한 scalar MAC 수와 지연을 같게 놓지 않는다. reduction 중에는 아직 완전한 output 부분합이 없어 arbitrary 명령10% 지점의 검증을 보장할 수 없다.

## 4. native C2M 무보호 산술의 계수

출처: [Count2Multiply HPCA2026 저자 PDF](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf), Fig6, Algorithm2, §V/VI. h-bit Johnson digit의 radix는2h이며 입력 digit0을 생략하고 carry를 지연/전파한다. count J는 입력값·순서·bit-slice 수에 의존하여 M,N만으로 정해지지 않는다.

기본 digit-update+overflow program에서7h+7 rowops는3h+2 MAJ와4h+5 copy-like로 해석된다. h5/radix10이면42명령=17 MAJ+25 copy-like. 보호/최적화/물리 lowering에서는 trace를 다시 세어야 한다.

W256×64의 모든 값255, x64의 모든 값1, unsigned8, 입력 항→bit-slice0..7→decimal LSD 순서를 쓴 **host virtual IARM**를 독립 재현했다. `c2m_virtual_count.py`는832 direct+169 propagated=J1001, digit별[512,368,113,8,0,0,0]를 얻으며 모든 bit-slice prefix에서 deferred carry 포함 decode가 정확한 합과 일치한다. generic budget은17017 MAJ /42042 rowops다.

이것은 실제 physical µprogram·carry mask·flush를 포함한 완결 native trace가 아니다. 최종 digits[0,2,2,6,0,0,0]와 pending[0,1,0,1,0,0,0]를 함께 읽으면16320이지만 digits만 읽으면6220이다. 따라서 counter digit만 고치고 pending overflow를 남기는 정정은 올바르지 않다. 중간 normalization이 virtual state를 reset하면 후속 J도 달라질 수 있다. C2M checkpoint 표는 **uninterrupted virtual schedule의 관찰 window**로 제한한다.

## 5. 동작 확률에서 output-symbol 확률로

종류a의 확률p_a, output i의 causal cone에서 구간별 event 수u_i,a에 대해

    q_exposure,i = 1 − ∏_a (1−p_a)^(u_i,a)

는 독립 fixed-schedule 가정에서 한 번 이상 fault 발생 확률이다. 정상 출발이고 모든 원인이 cone에 포함됐다면 output 손상 확률의 상한이다. 표에서는 모든 fault가 손상으로 남는다고 가정해 q로 사용한다. masking/overwrite/cancellation, 한 fault→여러 output, persistent/correlated faults는 별도 functional trace가 필요하다. code 자체가 상한 계산이라고 해서 전체 독립 성공률까지 모든 실제 하드웨어의 하한이 되는 것은 아니다.

사용자가 요청한 uniform-all-operation sensitivity는 **AAP/AP 명령 한 번의 bitline별 결과**에 p를 준다. ACT/PRE 각각에p를 곱하거나 MAJ-bearing AAP를 이중 계수하지 않는다. MAJ-only는 sensing만 같은p, 그 외 무오류로 둔다. 이는 서로 다른 모델이다.

M256/N64/p9.2e-5, output당 no-ECC 노출 결과:

| 엔진 | MAJ-only U | q_MAJ | all-rowops U | q_all-rowops |
|---|---:|---:|---:|---:|
| MIMDRAM arithmetic template |19006|82.5988%|53583|99.2773%|
| native C2M virtualJ1001+generic lowering |17017|79.1045%|42042|97.9101%|

MIM 예시에서 expected affected outputs는MAJ211.45/all254.15, C2M202.51/250.65개다. 독립256outputs 중 적어도 하나 노출될 확률은 두 모델 모두 사실상100%다. **이것은 실제 출력 오류율·SDC 측정이 아니다.** 높은 수치는 누적 연산 수가 크기 때문이며, 실제 약한 column의 편중·오류 masking에 따라 결과가 달라진다.

## 6. 부분합·checksum을 함께 정정하는 모델

그룹g에 독립 checksum r을 추가하고 정상 원본에서 R=CW를 미리 계산한다. 같은 prefix k에서 y^(k)=ΣW[:,j]x_j, z^(k)=ΣR[:,j]x_j이므로 정확 산술에서 z^(k)=C y^(k). 관측 syndrome은s=C e_data−e_check, H=[C|−I]다.

적절한 체/정확 산술과 거리d≥2t+1인 코드이면 임의t symbol 오류를 정정한다. MDS일 때 최소r2t. SEC/DEC/TEC/QEC는r2/4/6/8이다. 데이터8개 TEC는 전체14개 중3개, QEC는전체16개 중4개를 정정한다. 데이터3+check1은TEC 밖/QEC 안이다. 같은 checksum을 복제하는 것은 independent equation rank를 늘리지 않는다.

모든 data/check symbol이 독립이고 동일q면 S=P[Binomial(g+r,q)≤t]. q_d≠q_c이면 두 binomial의 convolution, q_i별이면 Poisson-binomial, 상관이면 실제 joint histogram을 사용한다. F primitive faults≤t를 output 정정률로 대체하지 않는다. r2t만으로 반경 밖 오류가 모두 검출된다는 보장도 없다. 실제 decoder·gold 채점으로 DUE와SDC/오정정을 나눈다.

조건부 정정률은P(1≤E≤t)/P(E≥1), 위S는무오류까지 포함한 정상/정정 성공률이다. 전체M과K체크포인트에서는 독립·정상복원 가정하에P_whole=∏groups,frontiers S다. PIEC no-retry whole exact 성공과 C2M ECC retry 후 성공을 pooling하지 않는다.

g8, p9.2e-5, checkpoint당99.9% 목표에 허용되는 output당 event 수는 SEC52, DEC188, TEC374, QEC577이다. 이것은 물리 명령 수 선택 이후의 budget이며 fault propagation을 측정하면 달라진다.

## 7. 남는 columns와 checksum 비용에 관한 대화 정리

output-column 매핑, 같은 폭/같은 스케줄이면 M256/g8 TEC는256+32×6=448columns, QEC는512columns로512-column MAT에 들어갈 수 있다. 그러나 dense512 outputs나 한 output에u product columns를 쓰는 reduction 매핑에서는 자원을 경쟁한다. 후자는대략(g+r)u columns가 필요하다. MIMDRAM은 원래 유휴MAT를 다른 작업에 활용하므로 항상 free capacity라고 가정하지 않는다.

checksum도 GEMV를 수행하지만 R=CW 폭이 더 넓다. g8 UINT8 합 checksum만11bit. 단순 i^j 계수의6checks는최대24bit weight,8checks는30bit weight가 된다. N64에서24×64=1536 weight row planes라1024-row MAT를 초과한다. 이는 naive moment 예의 비용이지 최적 코드의 하한이 아니다. 넓은 integer, modular/CRT, 별도MAT, tiling을 실제 cost와 비교한다. 작은 modulus residue가 원래 INT word 복원을 자동 보장하지 않는다.

실제 비교에는 checker readout·cross-column reduction·syndrome/decode·writeback·state regeneration, row capacity·추가 명령·기회비용이 필요하다. spare columns가 풍부하면 같은 폭의 replication도 비교할 가치가 있다. 7/9 replicas/output은각각3/4개 replica 오류를 견디지만 g8에서56/72columns로 MDS14/16보다 크다. common input/control은 별도 보호 경계로 유지한다.

## 8. C2M XOR 보호 분석 — 무보호와 별도

원문 §VII는 기존 ECC의 XOR 선형 관계를 이용한다. IR_OR=a∨b, IR_AND=a∧b를 만들고 FR=IR_OR∧NOT(IR_AND)=a XOR b를 검사한다. protection 내부 fault와 재계산을 고려한다. TableI는 bit당 검출/미검출 확률이며 전체 GEMV 실패율이 아니다. 일반 update 명령은7h+7→13h+16, 그 뒤 실제 재계산 비용이 추가된다.

**Uniform p를 모든 MAJ 입력 패턴에 적용하면 1차 미검출 오류가 남는다.** AND 입력00에서IR_AND만0→1로 뒤집혀도IR_OR=0이라FR은정상0이다. FR을 반복해도 이 오류는 검출되지 않는다. OR 입력11에도 대칭 사례가 있다. 논문은 MAJ000/111이 read급 rare fault라는 가정을 사용하므로 이런 경우를 낮은p_rare로 분리한다.

`xor_gate_analysis.py`는 모든 gate 오류 조합을 열거한다. p9.2e-5, 이상적NOT/복사/bit별 검사기, 매retry 정상입력으로 복원한 조건에서:

| FR 반복/wrapper | AND00의 retry후 오류율 | mixed01/10의 retry후 오류율 | 균등4입력 평균 AND 오류율 |
|---:|---:|---:|---:|
|1|9.2008463e-5|8.4663364e-9|2.3010581e-5|
|2|9.2008464e-5|7.7897462e-13|2.3004233e-5|
|3|9.2008464e-5|7.1672259e-17|2.3004232e-5|

이것은 작은 보호 wrapper의 scalar 확률이다. native operand 분포가 균등하다는 뜻이 아니며 actual rowECC/복사/parity/최종output을 검증한 결과도 아니다. 실제 all-rowops noisy model은 추가 취약 경로가 있으므로 이 toy 수치를 그대로 사용할 수 없다.

`paper_pattern_xor_analysis.py`는MAJ000/111에p_rare1e-20을 두고 나머지만p를 적용한다. FR2회, 균등4입력에서 any-IR accepted-bad joint는1.1679604e-12, retry후 평균은1.1683544e-12, 검출확률3.2196191e-4다. 독립512bit row 검출 proxy는15.1997%다. leading term1.5p³/3.5p는논문TableI와 일치한다. p_rare1e-20은PuDGhost측정값이 아니다.

따라서 동일uniform조건에서는논문1e-12수치를재사용하지 않는다. 별도paper-pattern sensitivity로만 제시한다. 두 toy 확률 어느 쪽도 native GEMV의 residual failure로 MAJ총수에 단순 곱하지 않는다. 실제 ECC codeword/parity 손상·row-level alias·retry상한·rollback·counting값 전파가 남아 있다.

## 8A. p9.2e-5에서 중간 정정 예상치

다음은 g8, 이상적 r2t 코드, data/check 동일 노출, 독립 symbol, 정상 상태 복원 가정이다. S는 무오류를 포함한다. 정정 반경 밖 확률은 실제 SDC와 다르다. C2M은 uninterrupted virtual-window forecast여서 reset/flush 비용을 포함하지 않는다.

| 엔진/모델 | L | 구간 output q(최대) | TEC: 그룹·checkpoint S(최소) | QEC: 그룹·checkpoint S(최소) | TEC: 전체M256 S | QEC: 전체M256 S |
|---|---:|---:|---:|---:|---:|---:|
| MIM/MAJ | 1 | 2.70448% | 99.9569% | 99.9951% | 41.7336% | 90.509% |
| MIM/MAJ | 6 | 15.1685% | 84.8978% | 91.7795% | 5.74712e-22% | 8.76694e-11% |
| MIM/all rowops | 1 | 7.43726% | 98.3287% | 99.5048% | 1.37231e-13% | 0.00424679% |
| MIM/all rowops | 6 | 37.1049% | 17.533% | 23.2437% | 1.03497e-249% | 9.74572e-208% |
| C2M virtual/MAJ | 1 | 2.62388% | 99.9616% | 99.9957% | 55.81% | 94.1487% |
| C2M virtual/MAJ | 6 | 13.8075% | 88.3604% | 94.121% | 7.73293e-16% | 5.70307e-07% |
| C2M virtual/all rowops | 1 | 6.35798% | 99.0241% | 99.7494% | 2.31785e-05% | 2.57734% |
| C2M virtual/all rowops | 6 | 30.7257% | 33.3356% | 42.475% | 1.24671e-153% | 3.36467e-118% |

특히 MIM MAJ-only는 L1에서 TEC41.7336%/QEC90.5090%, all-rowops는 TEC1.37e-15/QEC4.24679e-5의 전체 성공 **확률**이다. 마지막 값은0.00424679%다. per-checkpoint99.9%와 whole-GEMV99.9%를 구분한다. g4/g8 TEC/QEC 모두 이번 complete-term L1..64 grid에서 whole99.9% 목표를 충족하지 못했다. 이는 해당 가정·grid의 결과다.

더 낮은p sensitivity는 raw_exposure.csv, 모든g/t/L과 조건부 성공률은 checkpoint_predictions.csv에 저장했다. 실제 checksum폭 증가, verifier/writeback 오류가 추가되면 이 equal-exposure forecast와 달라진다. masking과 상관관계도 functional 측정해야 한다.

## 9. 검증·출처·남은 작업

이번 계산은 analytic CDF/tail과 독립 SciPy 224개 점, zero-error/단조성/known example, XOR truth-table와closed form/DeMorgan symmetry, uniform/pattern equal-rate 일치, C2M 모든prefix 정수decode를 검증했다. PASS는 이 범위에만 적용한다. native simulator/physical BER transfer/실제 decoder PASS는 없다.

원문 및 code:

- PuDGhost: https://arxiv.org/pdf/2606.19119 (§10.1 Fig20, §8.3.3).
- C2M: https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf (Fig6, Algorithm2, §VII/TableI).
- MIMDRAM: https://ghose.web.illinois.edu/papers/24hpca_mimdram.pdf (§4, Table2, utilization).
- MIMDRAM multu/addition/header: 위§3공식repository링크. 조회한multu SHA484bc0f2dab3666b594c1df34df4c2bbe66def3d, addition4ea68ac37fa5ef4dc2aca77fb925e0d3507530cb, headerc58391115ae8f31f0e04556d312f2c3b4c07a4d1.
- 기존pilot 실제상태: [EXECUTION](../../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md).
- [재현코드·결과](../../30_experiments/2026-10-28_pudghost_ber_analysis/README.md) · [후속VSC명세](../../30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md).

다음 단계는 actual fault propagation을 통해 q와 E_data/E_check joint histogram을 얻는 것이다. 현재 high-p exposure 계산에서 complete-term checkpoint만으로 TEC/QEC가목표를못맞춘다고해서실제hardware가불가능하다는뜻은아니다. output corruption masking, 더낮은screening BER, group/code선택, 더작은검증가능기여단위, 비용을동시에검토한다. 기존singleton continuation/closure gate가 실제checkpoint복원의전제다.
