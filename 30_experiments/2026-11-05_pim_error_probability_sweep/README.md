# PIM lane와 storage cell 및 PuD 오류 확률 sweep 검토

2026-11-05 KST. **상태: 문헌 검토와 결정적 노출 계산 완료, sweep 설정은 PROPOSED, 새 fault MC/native 실행 0회.** 사용자 D34는 기존 MAC lane 영구 고장 목표와 함께 향후 작은 storage cell 및 PuD soft 오류도 평가하고 싶다는 요구다. 아래 확률은 LP6/HBM의 측정된 nominal lane 확률을 확정한 값이 아니다.

## 권고

현재 PIM의 주 보장 실험은 **영구 lane 정확히 하나를 고정한 조건부 평가**로 유지하고, 작은 일시적 ACC 오류와 저장 W/R 오류를 별도 확률 축으로 더한다. 기존 저장소가 정한 accumulator-IID 단위인 `one_accumulator_result_bit_after_one_physical_lane_MAC_update`를 유지한다. 모든 종류를 동일한 BER 하나로 부르지 않는다.

| 축 | 확률의 분모와 수명 | 첫 sweep 제안 | 근거와 해석 |
|---|---|---|---|
| H0/H1 영구 lane | 정상 또는 이미 고장 난 lane 하나, whole GEMV 동안 같은 site/type 유지 | H0와 H1, 모든64 lane 위치와 정의한 고장 함수 | hard fault 발생률을 임의로 정하지 않고 조건부 기능·품질·서비스를 평가 |
| `b_ACC` 일시적 누산 오류 | 활성 lane의 ACC32 갱신 직후 각 bit, update마다 독립 flip | 0, 1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6 | ApproxABFT의 연산 출력 BER 1e-10…1e-6을 작은 확률 민감도 선례로 활용; 더 낮은 두 decade도 가정한 sensitivity |
| `rho_cell` 저장 오류 | 정상 인코딩 후 W/R의 실제 저장 bit snapshot에 생긴 손상, rewrite/repair 전까지 유지 | 0, 1e-12, 1e-11, 1e-10, 1e-9, 1e-8, reference 1.4e-8 | ECC-PIM의 VRT 모델값을 단위·기간과 함께 참고; snapshot과 per-refresh 의미를 분리 |
| `p_MAJ` PuD | 실행한 MAJ3 한 bit 결과당 오류 확률 | 0, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6 | 가정한 저오류 PuD sensitivity. 기존1.7e-6 graph-IID proxy·2.6e-6 민감도와 Base9.2e-5 문헌 reference는 별도 유지 |

ACC의1e-5/1e-4와 cell의1e-7/1e-6/1e-5는 별도 stress 영역으로 표시한다. 먼저 빠르게 볼 ACC 핵심점은 **0, 1e-9, 1e-8, 1e-7**이다. 작은 p 영역에서 오류가 거의 없는 전체 성공률만으로 정정기의 coverage를 평가하지 않는다. 실제 전압·온도·공정·clock·refresh 조건에서 보정한 값이 확보되면 그 측정 모델을 추가한다.

여기서1e-12가 실제 정상 동작의 radiation SER만큼 작다는 뜻은 아니다. per-bit/per-update는 시간당 확률과 다르다. 더 낮은 확률이 필요하면 조건부 결과를1e-14,1e-16 등으로도 재가중할 수 있으며, 숫자의 크기만으로 현실적인 물리값이라고 부르지 않는다. FIT가 주어져도 대상 lane/site·활성/유휴·clock·architectural masking을 확인한 뒤 관찰 시간과 update 노출에 맞게 연결한다.

## 문헌은 서로 다른 확률을 사용한다

| 연구 | 원문 또는 공개 코드에서 확인한 것 | 그대로 옮길 수 없는 것 |
|---|---|---|
| Zhang et al VTS2018 | 256×256 MAC의 gate-level 내부 stuck-at 고정 주입, 위치를 바꾸어10회 반복; faulty MAC 비율을 최대50%까지 비교 | 공간적인 결함 밀도는 per-MAC 실행 오류 확률이 아님 |
| STAR-PIM 2026 | 공개 기관 초록은 arithmetic unit 영구 고장의 진단·bypass·weight swapping을 설명 | 본문 미확보. 초록의1%/3% fault rates의 정확한 분모나 sweep을 추정하지 않음 |
| ApproxABFT v5 | §VI-A에서 bit-flip/total-bit BER1e-10…1e-6, multiplication/addition 출력의 operation-wise PyTorch 주입 | 특정 PIM chip에서 측정한 per-lane SER가 아님 |
| ReaLM DAC2025 | 공개 script는 p=0,1e-8…1e-2. 완성 GEMM의 INT32 출력 원소에 Bernoulli mask를 적용하고 선택 bit30을 flip | 내부의 각 MAC update 또는32bit 각각에 같은 p를 적용한 실험과 다름 |
| V-ABFT | 선택한 BF16 bit의 조건부 single flip로 검출·오탐 평가 | e_max의1e-6/1e-3은 검증 정밀도/rounding bound이지 오류 확률이 아님 |
| ECC-PIM ISCA2026 | 제공 원문§V-B의 X≈1.4e-8/bit/refresh window; Fig9/10은1e-8,1e-7,1e-6,1e-5 | ODECC 개선비의 독립 binomial 역산 lower bound이며 raw 실측 MAC 확률이 아님 |
| PuDGhost ISCA2026 | screening 통과 column에서 Stage2 MAJ3 오류 비율, Base 평균9.2e-5; 공간·pattern·온도에 의존 | 보편적 radiation soft SER나 모든 primitive의 IID 확률로 전용하지 않음 |

각 근거의 원문 URL·페이지·버전과 확인 한계는 [SOURCES.md](SOURCES.md)에 정리했다. ReaLM의 전압–BER 관계도14nm SA 합성/PrimeTime/HSPICE 분석이며 LP6/HBM nominal lane 측정치는 아니다.

## 한 lane의 error probability는 무엇인가

다음 세 값이 다르다.

1. `q_hard`: lane이 이미 영구 고장인 공간적 확률, 또는 장치 수명 동안 새 고장이 생기는 시간 hazard.
2. `a(site,W,x,schedule)`: 그 고장 site가 활성화되어 MAC 직후 또는 checkpoint 결과가 실제 gold와 달라지는 조건부 비율. stuck0 bit가 원래0이면 오류가 가려지는 등 데이터 의존성이 있다.
3. `b_ACC` 또는 `p_update`: 별도의 일시적 주입 확률. hard site를 매 연산마다 독립 Bernoulli로 다시 뽑는 것이 아니다.

향후 한 lane의 수치를 직접 구한다면, 같은 들어오는 ACC 상태와 operand에 대해 정상 연산과 고장 연산을 비교한 **local activation 비율**, fault-free 누적 prefix와 다른 **관측 update 오염 비율**, 최종 **checkpoint 오염 비율**을 따로 기록한다. 이전 fault가 남아 있는 누적 상태의 차이를 매번 새 fault 활성화로 세지 않는다.

64개 lane 중1개의 고장은 공간 비율1/64=1.5625%이지만, 매 update가1.5625% 확률로 실패한다는 뜻이 아니다. 단일 영구 lane 목표는 `P(exact outcome | H=1, fixed site/type)`를 먼저 보고한다. 제조·field hazard가 없으면 population 평균을 물리값처럼 만들지 않는다.

기존1920개 결과를 새 sampling 없이 재집계한 예도 이 차이를 보여 준다. synthetic full-L4096 DATA에서 sign-bit stuck1의 관측 오염은2038/4096이었고 다른 주입 함수들은4096/4096이었다. 이는 그 operand·관측 경계를 조건으로 한 활성화 비율이며 실제 장치 발생률이나 per-update soft BER가 아니다.

## bit 확률과 update 확률 및 전체 GEMV 노출

ACC32의 각 bit를 독립 b로 flip하면 한 update에서 적어도 한 flip이 생기는 확률은 `p_update_any = 1-(1-b)^32`, 저율에서는 약32b다. 같은 p_update로 정확히 한 bit만 선택하는 대안 모델은 multi-bit mask 분포가 다르다. 이 환산은 event 수에 관한 것이며 최종 수치 오류·DUE 확률은 실제 경로로 계산해야 한다.

B8 모델은8개의 스칼라 곱을 한 output ACC에 반영하는 것이 한 update다. B1 scalar update나 완성된 dot output은 다른 분모다. 논문의 p를 B8에 맞춘다며 임의로8배/8분의1로 바꾸지 않는다. idle/hold lane은 active update로 세지 않는다.

4K² DATA에는16,777,216개 스칼라 곱이 있고, B8의 valid DATA update는2,097,152회다. CHECK limb와 full-g tail을 실제 issue하는 모델의 노출은 다음과 같다.

| 구성 | 전체 active ACC update | 선택 ACC bit 주입 기회 |
|---|---:|---:|
| g4 base128 | 5,242,880 | 167,772,160 |
| g13 base128 | 3,074,048 | 98,369,536 |
| g29 balanced/mixed | 2,544,640 | 81,428,480 |
| g61 base128 | 2,402,304 | 76,873,728 |

이는 native timing 결과가 아니다. 실제 backend에서는 mask·tail·limb·reset·readout 계약에 맞춰 count를 갱신한다. reset/이동/공유 입력을 추가 fault domain으로 삼으면 별도 노출을 더해야 한다.

독립 주입 기회 E에 대해 기대 flip 수는 E*b, 최소1회 확률은1-(1-b)^E다. g13의 계산 예는 다음과 같다.

| b_ACC | 기대 bit flip/GEMV | 최소1회 주입 확률 |
|---:|---:|---:|
| 1e-12 | 0.00009837 | 0.009836% |
| 1e-10 | 0.009837 | 0.9789% |
| 1e-9 | 0.098370 | 9.3686% |
| 1e-8 | 0.983695 | 62.6073% |
| 1e-7 | 9.836954 | 99.9947% |
| 1e-6 | 98.369536 | 약100% |

이 표는 주입 event의 확률이며 최종 output 오염·DUE·SDC·L2 실패 확률이 아니다. 같은 물리 주입 확률은 설계 간 동일하게 유지하고, 추가 CHECK와 연산 때문에 달라지는 E를 비용과 함께 보고한다. 설계마다 λ를 같게 만들려고 p를 낮춘 결과는 별도의 normalized-exposure 분석으로만 표시한다.

## 작은 cell 오류와 PuD soft 오류

저장 축은 W/R이 정상적으로 인코딩된 뒤 주입한다. 잘못된 W로 R까지 다시 생성하여 오류를 숨기지 않는다. 선택한 cell 위치는 read마다 새로 뽑지 않고 overwrite/repair까지 유지한다. raw XOR snapshot은 간단한 주입 모델이며 VRT의1→0 비대칭·retention age·온도·상태 변동을 검증한 native 모델은 아니다. x broadcast 오류는 DATA/CHECK에 함께 전파되어 syndrome0을 만들 수 있으므로 기존 정상/별도 보호 경계에 둔다.

W16MiB+preencoded R을 snapshot으로 세면 g13은196,345,856bit, g29는162,136,064bit다. rho=1.4e-8에서는 평균 약2.75/2.27개 bit가 손상된다. 작은 cell 확률도 큰 행렬 전체의 무오류를 뜻하지 않는다. full-g W padding을 실제 저장하는 별도 layout의 숫자도 JSON에 구분했다.

ECC-PIM의1.4e-8은 refresh window의 VRT 확률이다. 이를 실행시간/refresh시간으로 단순 비례 축소하려면 별도 memoryless hazard 가정이 필요하다. 장기간 관측한 FIT, 초기 저장 손상 snapshot, 매 read 주입 확률도 서로 같지 않다.

raw cell 오류와 ODECC 이후의 잔류 오류도 구분한다. 기존 ODECC 대체 연구 가정에서는 raw W/R 손상부터 주입하며, ODECC 개선비를 다시 곱해 이미 보호된 확률로 낮추지 않는다. ODECC를 유지하는 별도 비교군이라면 해당 경로와 잔류 오류 분포를 명시한다.

PuD에서는 낮은 p_MAJ sweep을 **오류가 더 적은 PuD를 가정한 sensitivity**로 추가할 수 있다. 기존 CS-1 graph-IID proxy1.7e-6와2.6e-6 sensitivity, 문헌 Base9.2e-5는 남겨 비교한다. 기존 데이터 의존 interference를 근거 없이 작은 radiation soft 확률로 교체했다고 설명하지 않는다. 원래 interference를 유지하며 별도 soft 원인을 추가하는 실험과 총 MAJ 오류율을 낮춘 가정 실험을 분리한다. 여러 flip 원인을 합칠 때 event union과 같은 bit의 XOR cancellation도 구별한다.

PuD의 실제 DAG에서 실행한 MAJ 기회 E_MAJ를 세어 λ_MAJ=E_MAJ*p_MAJ를 함께 보고한다. PIM의 ACC32 bit나 스칼라 MAC에 같은 숫자를 대입해 장치가 동등하게 신뢰롭다고 비교하지 않는다.

## 영구 고장과 작은 오류를 함께 넣을 때의 핵심

현재 tuple에 영구 lane으로 인한1심볼과 다른 역할의 추가 오류1심볼이 실제로 남으면 q=2다. **SECDED는 DUE를 보장하지만 둘 다 정정하지는 못한다.** 같은 역할이면 q1이고, 서로 다른 그룹이면 각각 단일 정정할 수 있다. 다른 역할2개가 추가되어 q3이면 오정정도 가능하다. 영구 고장 비율과 soft p를 단순히 더해 coverage를 계산하지 않는다.

짧은 L은 한 window의 다중 soft 중첩과 수치 영향을 줄일 수 있다. 그러나 hard가 매 window에서 계속1심볼을 소비한다면, 같은 총 작업량에서 hard+one-soft가 전체 GEMV 중 한 번이라도 겹칠 기회는 L을 줄여도 줄지 않을 수 있다. 구간당 노출은 L에 비례하고 구간 수는1/L에 비례하기 때문이다. 실제 activation·masking·정정 후 상태·추가 명령을 포함해 판단한다.

따라서 혼합 오류에서는 이전 g13/g29 제안뿐 아니라 작은 g4/g5도 유지한다. g가 작아지면 다른 soft 오류가 hard와 같은 그룹에 들어갈 수 있는 범위를 줄이지만 CHECK 비용과 전체 fault 노출은 늘 수 있다. 이 변화 자체가 후속 g/L 선택의 질문이다.

## 실행을 조직할 최소 순서

1. **H1 only**: 기존 동결 결과를 재사용하고 고장 위치·함수·활성화 분모를 구분한다.
2. **H0+ACC soft / H0+cell**: 원인별 작은 sweep과 비트 위치를 평가한다. 정상 입력과 실제 OPT decode W/x를 함께 쓴다.
3. **H1+ACC soft / H1+cell**: 같은 역할/같은 그룹의 다른 역할/다른 그룹을 분리해 q·DUE·오정정을 기록한다. 처음부터 모든 확률의 거대한 Cartesian product를 실행하지 않는다.
4. 선택한 일부 점에서 **H1+cell+ACC soft**를 확인하고, PuD는 기존 reference와 낮은 총 p_MAJ sensitivity를 따로 비교한다.

작은 확률은 작은 수치 편차를 뜻하지 않는다. uniform32-bit soft profile과 높은 bit의 timing stress를 구분하고, bit0…7/8…15/16…30/sign31의 영향을 따로 보고한다. ReaLM bit30의 INT32 차이는2^30이므로 정상 output norm이 작은 실제 W/x에서는 큰 상대오차가 가능하다. 좋은 결과를 만들려고 높은 bit를 제외하거나 확률을 낮추지 않는다.

필수 지표는 whole-GEMV exact accepted/DUE/wrong accepted, 실제 raw 수치 오염을 조건으로 한 정정률, raw·정정 후 상대L2(1/2/3%), acceptance/yield, 정상 검사·alarm·patch·queue stall·최종drain 비용이다. DUE raw 보존과 downstream 처리 정책을 명시하고 실패/DUE 시도를 분모에서 빼지 않는다. p=0에서도 정상 검사 비용은 그대로 발생한다.

희소 영역에서는 F=0,1,2…를 조건으로 bit/site를 표본화하고 해당 주입 공간의 Binomial(E,p) weight로 재가중할 수 있다. omitted tail을 상한으로 남기고, 오류가 나올 때까지 재추출한 조건부 결과를 무조건부 확률로 부르지 않는다. 2000회 무실패의 단측95% 실패확률 상한은 약0.1497%이며10^-9 시스템 실패율의 입증이 아니다.

이 재가중은 정의한 고정 주입 공간과 trace를 전제로 한다. 조기 DUE 중단·오류에 따른 retry·실행 경로 변경으로 E 자체가 변하면 원래 E에 단순 binomial을 대입하지 않고, 실제 순차 경로를 주입하거나 그 경로의 정확한 likelihood를 사용한다. 현재 제안은 우선 first-attempt의 고정 연산 경로를 평가한다.

## 재현과 보존

[probability_design.py](probability_design.py)는 정확한 차원·기회 수와 안정적인 binomial 최소1회 확률을 계산한다. [노트](probability_design_notes.md), JSON/CSV 및 [검증 기록](probability_design_validation.json)을 함께 보존한다. 실제 archive를 사용한 기존 case 재집계와 optional archive가 없는 경로를 확인했으며,48개 bit/word event 동치 계산·6개 dimension controls를 검증했다. 새 MC/native/GPU 실행은0회다.

저장소 내 기본 실행은 `python3 probability_design.py`이고 이전 study는 sibling `../2026-11-04_pim_secded_study/study`에서 찾는다. 다른 위치는 `--study-dir PATH`를 쓴다. 없는 archive는 산술 계산을 막지 않고 감사만SKIPPED로 기록한다. 이번 게시가 새 fault campaign 실행·기존 PuD 설정 변경·scheduler 변경 승인을 뜻하지 않는다.
