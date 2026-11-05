# Bank-PIM ABFT·영구 MAC lane 고장 — 원문 근거와 적용 경계

조사일: 2026-11-04 KST. 이 보고서는 기술 중립적인 `bank당 MAC/PU 1개 × PU당 output lane 4개` 연구 모델을 지원한다. LPDDR6-PIM 또는 HBM-PIM의 최종 채택을 뜻하지 않는다. 제공된 PDF는 로컬 사본을 읽었고, 문헌은 원문·저자 소속기관·공식 simulator를 우선 확인했다. 새 성능/신뢰성 실험이나 원격 저장소 변경은 하지 않았다.

## 1. 가장 직접적인 근거: ABFT는 부호와 작업 배치를 함께 설계한다

**Huang & Abraham, Algorithm-Based Fault Tolerance for Matrix Operations, IEEE TC 1984, DOI 10.1109/TC.1984.1676475.**

- 원문: <https://graal.ens-lyon.fr/~abenoit/CR02/papers/abft2.pdf>. 최초 검색 캐시에서 원문을 읽었으나 후속 direct open은404였다. 대체 원문 검색 결과는 <https://citeseerx.ist.psu.edu/document?doi=5c0e8af36e20b8ea213561e8c3d706b4e2f2cc8d&repid=rep1&type=pdf> (`turn22search17`). DOI 검색 결과는 IEEE초록을 제공하지만 directopen은bot검증페이지로 돌아왔다.
- 검색/원문 ref: `turn18search0`, `turn19view0`.
- §II는 하나의 고장 연산 모듈이 임의의 잘못된 출력값을 만들 수 있는 module fault model을 다룬다.
- §III는 데이터 부호화, 부호 관계를 유지하는 연산, 연산 유닛에 대한 작업 분배를 함께 설계한다. 검사·정정 자체를 고장 유닛이 수행해 오류를 가리는 문제도 배제해야 한다.
- §V는 한 고장 모듈을 재사용하면 하나의 행렬 연산에서 여러 결과 원소가 손상될 수 있음을 명시한다.
- §IV-A는 체크섬으로 인한 word length 증가를 별도로 다룬다.

**우리에게 적용하는 추론:** 물리 lane 한 개가 고장 났다는 사실만으로 정수 output-symbol 한 개 오류라고 간주할 수 없다. 그룹 안에서 그 lane이 맡는 DATA/CHECK 결과 소유자를 명시하고, 재사용을 포함한 fault fanout을 제한해야 한다. 이는 새로운 예방 조건을 임의로 추가한 것이 아니라 원래 ABFT의 작업 배치 조건을 현재 PIM 구조에 구체화한 것이다. r3 정수 SECDED의 정확한 full-spark 조건과 최적 계수 자체가 이 논문에 나오는 것은 아니다.

## 2. 제공된 LPDDR6-PIM 초안이 의미하는 lane

자료: `project_sources/02-tg426_9-20260317-1899.99-Micron-LPDDR6_PIM_Standard_DRAFT.pdf` (제공된2026-03-17 초안, 문서 내 PROPOSED/TBD 상태).

| 위치 | 원문 확인 사항 | 이번 연구에 적용할 때 |
|---|---|---|
| §4.1/Table1, PDF p9 | Mobile/Compute 0.5 PU/bank, Edge/Server 1.0 PU/bank. Edge datatype·register 등 다수 항목TBD | bank당 PU1개×4lane은 사용자의 연구 모델이다. 초안 Mobile의 확정형을 그대로 재현한다고 주장하지 않음 |
| §5.1–5.2, PDF p10–11 | Mobile의 한 PU가 even/odd bank 한 쌍을 공유. even/odd bank set이 존재 | 실제LP6 mapping 시 bank 수와 독립 물리 PU/lane 수를 구별하고 bank-set command 제약을 적용 |
| §7.5.2, PDF p18 | four-lane 예시는 독립 execution unit4개와 accumulator4개, output dimension4 | 여기서 연구의 lane은 output accumulator를 갖는 execution unit이다. 총 multiplier 개수4와 혼동하지 않음 |
| §7.5.3/Table8, PDF p20 | Mobile N=4, W8A8 예의 block size8, W4A16의16, W2A8의32. 예시 datatype지원은 일부TBD | L은논리 내적항 수로 두고 명령이 처리하는 block size B와 별도로 정의. Native checkpoint는 실행가능한 B 경계에 맞춰야 함 |
| §7.5.4, PDF p21 | 넓은256b 입력을 여러 multiplier와4개 adder tree로 줄여4개의32b output partial reduction 생성. scale을 적용한 뒤 output register에 누산 | lane 내부 multiplier/adder tree 고장도 lane output 한 개에 갇히는지 검사. 공유 입력·scale/control 고장은 별도 fault domain |

**주의할 두 가지:**

1. §7.4의256b datapath를 operand8b로 나눈32 parallel element와 §7.5의output lane4개는 다른 추상화다. 32개의 독립 보호 output lane으로 세지 않는다.
2. §7.5.3–4의 block/output scale `Sc[k]`가 서로 다르면 단순한 정수 `R=KW`가 최종scaled output에 그대로 성립하지 않을 수 있다. 첫 exact INT ABFT reference는 공통 정수 영역에서 검사하거나, scale-aware encoding·정렬·rounding 계약을 별도로 증명해야 한다. 새로운 scaling 방식을 채택했다는 뜻은 아니다.

## 3. Newton: bank-local multiplier와 output lane은 같은 것이 아니다

**He et al., Newton: A DRAM-maker’s Accelerator-in-Memory (AiM) Architecture for Machine Learning, MICRO2020.**

- 공식 원문: <https://microarch.org/micro53/papers/738300a372.pdf>
- 제공 사본: `project_sources/07-Newton_A_DRAM-makers_Accelerator-in-Memory_AiM_Architecture_for_Machine_Learning.pdf`.
- 원문 ref: `turn16view0`, 관련 추출 §III-A/B, PDF p4(논문p375).
- §III-B는 bank column access bandwidth에 맞춘 k개 multiplier(예16개), pipelined adder tree와 output result buffer를 설명한다. §III-A/B는 input vector를 여러 bank에 broadcast하고 matrix chunk를 bank에 배치한다.
- 이 설계의 예는16-bit floating-point/bfloat16 데이터다.16 multiplier가16개의 독립 output accumulator라는 뜻이 아니며, adder-tree 배치에서는 하나의 bank-local 결과로 줄어든다.

**설계 추론:** lane 보호 단위는 multiplier단위·adder-tree단위·output accumulator단위 중 무엇인지 명시해야 한다. 공유 adder/출력 경로 고장은 단일 multiply 고장과 fanout이 다를 수 있다. Newton의 bank-local reduce 구조를 참고할 수 있지만4output-lane INT8 기준의 native 구현·정정 지연은 이 논문에서 전이하지 않는다.

## 4. Samsung HBM-PIM: 기존 실물은 FP16·bank-pair 구조

**Samsung, Aquabolt-XL: Samsung HBM2-PIM with in-memory processing, Hot Chips33,2021.**

- 공식 발표: <https://hc33.hotchips.org/assets/program/conference/day1/20210813_HC33_Aquabolt-XL_PIM_Jin_Kim_slide.pdf>
- 원문 ref: `turn17view0`, 특히 slide7–9(0-basedPDFp7–9).
- 공식 source: <https://github.com/SAITPublic/PIMSimulator/blob/dev/README.md> (`turn17view1`).
- 발표의 PCU는 even/odd bank interface,16lane FP16 multiplier/adder, CRF/GRF/SRF를 갖는다. 공식 simulator는1PIMblock/2banks,16banks/8blocks 및 register ISA를 설명한다. Memory command가 PIM instruction을 trigger한다.

**설계 추론:** register에 부분합을 남기고 host가 결과를 가져오는 방법의 참고가 된다. 그러나 bank당1PU×4lane와 동일한 자원이라고 보거나, FP16 연산으로 넓은 정수 CHECK를 exact하게 실행할 수 있다고 가정할 수 없다. FP16 rounding/overflow를 무시하면 정수 SECDED 증명이 적용되지 않는다. 기술 중립 INT reference를 먼저 만들고 최종 backend에서 datatype/ISA·정밀도·bank-pair 영향을 측정한다.

## 5. ECC-PIM: 저장 데이터 보호와 MAC 산술 보호의 경계

**Jung, Lee & Erez, ECC Enabled Reliable and Performant Processing-in-Memory, ISCA2026.**

- 제공 원문: `project_sources/04-ECC_Enabled_Reliable_and_Performant_Processing-in-Memory.pdf`.
- DOI: <https://doi.org/10.1109/ISCA66397.2026.00025>
- 저자 소속기관 서지/초록: <https://cris.technion.ac.il/en/publications/ecc-enabled-reliable-and-performant-processing-in-memory/> (`turn13search0`). 웹의IEEE PDF route는본문을안정적으로노출하지않았으므로 상세판단은제공PDF로확인.
- §IV-A/B, PDF p4: bank-local CRC로 오류를검출해ALERT_n을보내고, host/controller가관련bank를순차read하여rankECC로correct/writeback한뒤PIMcommand를retry한다. Codeword Flip은VRT weak-cell로인한반복rankcorrection을줄인다.

**적용 경계:** 이 메커니즘의 CRC/ECC는bank에서읽는저장데이터의보호다. 정상operand를읽은뒤MAC arithmetic path에서발생한영구고장을그코드만으로정정한다는근거가없다. 우리 ABFT의physical-MAC-lane 고장 보장이나r3 output-symbol SECDED로 대체해 설명하면 안 된다. 저장오류ECC와산술ABFT는상호보완적이며두보호계층의scope를분리한다. 동일고장lane에서단순재시도해도정상연산으로복구된다는보장은없다.

## 6. STAR-PIM: 영구 arithmetic fault에 대한 직접적인 관련 연구

**Shin et al., STAR-PIM: Self-Test and Repair Structure for Processing-in-Memory With Adder Tree-Based MAC, IEEE TCSI73(3):1990–2003,2026.**

- DOI: <https://doi.org/10.1109/TCSI.2025.3615631>
- 저자기관 공개자료: <https://yonsei.elsevierpure.com/en/publications/star-pim-self-test-and-repair-structure-for-processing-in-memory-/>
- 원문 ref: `turn16view1`. **이번 조사에서는공개초록·서지만확인,유료본문은읽지못함.**
- Arithmetic unit의permanentfault를대상으로scan-path형diagnosis,adderbypass와redundantadder,multiplierweight-swapping을사용한다.

**적용:** ABFT와다른진단·하드웨어수리계열의직접관련baseline후보다. 논문제시coverage/power수치를우리4lane 모델에전이하지않는다. 공정·faultmodel·장치가다른성능값을동일축으로비교하려면본문및hardware조건을추가확인해야한다. checksum계수·L선택이나우리정수SECDED의선택을대신하는근거는아니다.

## 7. 원문으로부터 조직할 최소 실험

아래는문헌에서그대로가져온실험이아니라,확인한구조를우리문제에적용한실험제안이다.

| 실험 | 결정할 질문 | 반드시 남길 증거 |
|---|---|---|
| Logical lane ownership trace | 영구lane한개가그룹DATA/CHECK몇symbol을손상시키는가 | group/role/checkpoint/physicalPU·lane/시간재사용/limb소유자,허용·금지mapping의counterexample |
| Arithmetic type gate | CHECK source/부분합을nativeMAC로정확히표현할수있는가 | INT8입력극값·넓은R·limb곱/합·carry·overflow·sign extension·scale처리독립golden |
| Register/checkpoint gate | L항마다output읽기·상태보존·commit후계속계산가능한가 | B와L분리,ISA실제명령,accumulatorreset/restore,finitebuffer·전송·stall |
| Permanent arithmetic fault controls | multiplier·adder tree·ACC고장이정의한lane에갇히는가 | stuck-at0/1·bitflip-on-every-use·corruptoutput·faultyCHECK,고장lifetime전체동일site |
| Shared-resource exclusion control | inputbroadcast·scale/control·sharedPUfault가다중symbol을만드는가 | in-scope lane fault와outside-envelope공유고장을구분한classification |
| Finite corrector service | g·L별공유정정기가hotspot을감당하는가 | 실제alarm/탐색/feedback·queue·최종drain,permanentfault가매segment재발하는trace |
| Backend adaptation | LP6/HBM선택에따른자원·ISA차이는무엇인가 | PU/bank실제비율,output-lane수,datatype,bankset/lockstep,read/writeback경로와timing |

PuD의MAJ p를PIM MACfault확률로재사용하지않는다. 영구고장목표는우선고정site를faultlifetime전체에유지한deterministic fault-containment·exact-correction 검증으로판정하고,발생률/FIT기반확률평가는해당장치자료가있을때별도구성한다.

## 8. 기존 저장소의 PIM 검증 재사용 경계

추가로 현재main의 `30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md`를 읽었다. 이는 기존실험 기록이며 이번에 실행한 시험이 아니다.

- EXP-20261027-04의 PIM307,460trials가 완료되었고, 이 수는 서로 다른BER·faultpanel의 전체분모다. 영구lane3456건만을 전체307,460건과 혼동하지 않는다.
- 독립검증은 augmentedtriple41,664개, full-GEMV영구lane2304건과반례3건을재구성했고, 사후감사에서primaryidentity 영구lane3456건이정확했다고기록한다.
- 기존조건은 M61/122, K64, 61+3의R폭14/19/25bit, 고정owner의64physical lane과product/ACC stuck-at controls다. time-reused/shared-checker/shared-data-checker 부정대조군도분리되어있다.
- **기존wide CHECK는 `IDEAL_WIDE_CHECK`**다. INT8lane에서의limb/carry배치,64lane동시실행,largeK4096 및nativePIM 성능·정밀도는미검증으로명시되어있다.

따라서 기존61+3의정확부호·single-lane functionalcontrols를단지새문서작성을위해다시실행할필요는없다. source/config/input/result hash와판정범위를검증해재사용한다. 신규g·새K·새ownership·finitewidth/limb·Lcheckpoint·실제명령구조가바뀌는부분만새검증으로조직한다. 기존부분결과를현재native성공으로승격하지않는다.

## Parent가 최종 답변에서 직접 열어 인용하기 좋은 원문

1. Huang/Abraham originalpaper alternative: <https://citeseerx.ist.psu.edu/document?doi=5c0e8af36e20b8ea213561e8c3d706b4e2f2cc8d&repid=rep1&type=pdf>. 최초graalmirror는현재404이므로가용성을확인한다.
2. Newton officialpaper: <https://microarch.org/micro53/papers/738300a372.pdf>.
3. Samsung officialslides: <https://hc33.hotchips.org/assets/program/conference/day1/20210813_HC33_Aquabolt-XL_PIM_Jin_Kim_slide.pdf>.
4. STAR-PIM institutionalabstract: <https://yonsei.elsevierpure.com/en/publications/star-pim-self-test-and-repair-structure-for-processing-in-memory-/>.

Parent가아직열지않은childref를최종인용할때는해당URL을직접open/search+find해근거를확인해야한다.
