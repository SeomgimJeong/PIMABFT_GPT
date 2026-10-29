# 2026-10-29 — PuD의 출력 품질을 고려한 실험·구현 방향

**상태: DISCUSSION_RECORDED / IMPLEMENTATION_PROPOSED / NEW_CAMPAIGN_NOT_RUN**  
**저장 근거:** 사용자의 “지금까지의 내용 github에 올려줘. 우리 실험/구현 방향을 어떻게 해야할지” 요청. 기존 [D27 집중 지시](2026-10-29_pud_external_corrector_group_checkpoint_focus.md)를 이어, 최근 출력 오차·오류 상쇄·모델 tolerance 논의를 기록한다. 원 대화의 일부는 제공되지 않았으므로 확인 가능한 논의와 기존 저장소 상태를 기준으로 정리했다.

## 1. 먼저 할 일과 유지할 기준

**추천하는 첫 구현은 기존 T=0 외부 정정기에 실제 잔류 오류·결과 반환율 계측을 붙이는 것이다.** 모델에서 허용할 수 있는 오류를 실험으로 확인한 뒤, 같은 M,N별 g,L 선택표에 수치 품질과 비용을 추가한다. 최종 상위 비트 보호 회로나 새로운 부호부터 만들 필요는 없다.

| 구분 | 내용 | 현재 상태 |
|---|---|---|
| 기존 기준 | INT, 정확한 그룹 syndrome 검사 T=0, 별도 정정기, PuD PIEC no-retry | CONFIRMED 유지 |
| 정정 강도 | SEC/DEC/TEC/QEC, t=1/2/3/4, r=2t를 최소 후보로 비교 | 기존 범위 유지; 실제 code/decoder 보장 검증 필요 |
| 평가 방향 | 완전 정답률을 계속 기록하면서 최종 수치 오차와 모델 품질도 평가 | 이번 논의의 연구 방향; 아래 구현 순서는 PROPOSED |
| 상쇄 | 한 출력 내부에서 실제로 상쇄된 오류는 작은 최종 오류로 평가 | 수학적으로 타당; 아래 §3 |
| 수치 목표 | GEMV 상대 L2 0.1/0.5/1/2/5%, 후보 중심값 1% | 탐색 범위 제안; 안전선·사용자 확정값 아님 |
| 모델 목표 | accuracy 감소 0.5%p 중심, 1.0%p 추가 비교; PPL은 별도 절대 증가량 | 탐색 목표 제안; 같은 양자화 모델의 무오류 실행이 기준 |
| 결과 반환 | DUE 때문에 결과를 내지 못한 비율도 함께 평가 | 반환된 결과의 정확도만으로 성능을 주장하지 않음 |
| 후속 아이디어 | 입력 LSB 생략, 최종 MSB 보호, 상·하위 기여분 분리, 검출된 기여분 생략 | 미채택 후보; 무료 확장이나 보장으로 취급하지 않음 |

T=0은 **그룹 검사의 산술 기준**, ε는 **최종 출력에 허용할 수치 오차**, Δaccuracy/ΔPPL은 **모델 품질 손실**이다. 서로 다른 변수이며 출력 품질 평가를 한다고 T>0를 도입하는 것은 아니다. PuD 내부 정정, FP, PIM erasure, RangeGuard의 대표값 대체를 이 작업에 자동으로 추가하지 않는다.

## 2. 표기와 비교 대상을 고정한다

W∈Z^(M×N), x∈Z^N, y*=Wx. M은 data output 수, N은 내적 길이다. 그룹당 data output 수는 g, checksum 수는 r, 정정 반경은 t, 그룹 수는 G=ceil(M/g)다. 끝 그룹은 실제 크기를 쓴다.

- **L:** 완성된 내적 항 단위 checkpoint 간격. 기존 기준안의 주 변수다.
- **h:** 입력의 bit contribution 기준 checkpoint당 비트 수. h∈{8,4,2,1}은 별도 후보 축이다. L과 바꿔 쓰지 않는다.
- **b:** 근사 경로에서 생략하거나 보호를 완화하는 하위 비트 수. h와 다르다.
- **C, R=CW:** 실제 선택한 계수와 checksum weight. H=[C|-I_r]의 필요한 열 독립성 및 실제 decoder 보장을 확인한다. r개 식이 있다는 사실만으로 임의 checksum 오류까지 t개 정정을 보장하지 않는다.
- **b_W, b_R,j, b_acc,data, b_acc,check,j, b_s:** 데이터·각 checker·syndrome의 실제 폭을 각각 기록한다. g가 작아도 넓은 check가 비용과 오류 노출을 지배할 수 있다.

8bit unsigned의 bit 분해를 signed INT8에 그대로 적용하지 않는다. Signed x에서는 부호 비트의 음의 가중치를 반영하거나 별도로 증명한 분해를 사용한다. Zero point, scale, bias, saturation/wrap, requantization 위치를 manifest에 고정한다. 출력 오차는 INT accumulator와 모델이 실제 소비하는 dequantized/requantized tensor 양쪽에서 기록한다.

## 3. “오차가 상쇄되면 좋은가?”에 대한 정리

**한 출력 안의 상쇄는 허용한다.** 내적의 항별 오류가 e_j라면 최종 오차는 |Σ_j e_j|이다. Σ_j|e_j|는 보수적인 상한이지 실제 오차가 아니다. +100과 −99가 상쇄되면 실제 오류는 1이다.

반면 서로 다른 출력의 +100,−100을 평균 내거나 서로 다른 실행의 오류를 평균 내서 0이라고 해도 각각의 결과는 크게 틀릴 수 있다. 따라서 signed 평균은 bias 진단용으로만 쓰고 다음을 기본 지표로 둔다.

$$E_2=\frac{\|\hat y-y^*\|_2}{\|y^*\|_2},\qquad E_\infty=\max_i|\hat y_i-y_i^*|.$$

정답 norm이 0 또는 사전에 정한 작은 값 이하이면 절대 L2/RMS 기준을 사용하고 그 비율을 별도로 보고한다. 작은 분모를 임의로 큰 값으로 바꾸고 동일한 상대오차라고 부르지 않는다. 평균 E2뿐 아니라 median/p95/p99/max, 초과율을 기록한다.

| 지표 | 분모/정의 | 필요한 이유 |
|---|---|---|
| exact accepted | 전체 시도 중 정확한 결과를 반환 | 기존 bit-exact 결과 보존 |
| DUE/거부 | 전체 시도 중 구현된 정책이 검출 후 반환 거부 | Q>t와 동일시 금지 |
| wrong accepted | 전체 시도 중 실제 틀린 결과를 정상 승인 | 미검출과 오정정을 구별 |
| yield | P(return) | 쉬운 입력만 반환해서 품질을 부풀리지 않음 |
| conditional quality | P(E2≤ε \| return) | 반환된 결과의 수치 품질 |
| unconditional quality | P(return ∧ E2≤ε) | 모든 시도를 기준으로 실용적인 성공률 |
| quality goodput | Σ[반환하고 품질 기준을 만족한 useful work]/Σ elapsed time | 중단·검사·전송·정정 비용 포함 |

Wrong accepted이 수치적으로 허용 범위 안에 있어도 **exact 기준 SDC/wrong accepted 기록은 지우지 않는다.** `exact_outcome`과 `quality_outcome`을 별도 열로 둔다. 실제 정답을 사용하는 이 분류는 **오프라인 평가용**이며 런타임 decoder가 정답·주입 위치·Q를 받는다는 뜻이 아니다.

## 4. 확률 모델이 설명하는 것과 설명하지 못하는 것

한 그룹이 계산 도중 한 번이라도 정정 보장 반경을 벗어나는 확률을 f라 두자. 동일 크기의 독립 그룹 모델에서는 다음이 성립한다.

$$P_{\rm all-radius}=(1-f)^G,\qquad E[K/G]=f,\qquad K\sim\mathrm{Binomial}(G,f).$$

독립성은 all-radius 및 binomial 식에 필요하다. 기대 그룹 비율은 각 그룹의 주변 확률이 f이면 독립성 없이도 f다. 마지막 그룹의 크기나 노출이 다르면 그룹별 f_g를 사용하고, all-radius는 독립 모델에서 Π_g(1−f_g)다.

M 증가만으로 그룹당 f가 같을 때, 모든 그룹이 반경 안인 실행은 드물어져도 영향 그룹의 평균 비율 자체는 증가하지 않는다. N 증가는 그룹 안에서 누적되는 노출을 늘려 f 자체를 증가시킬 수 있다. 물리 배치·동시성·상관이 바뀌면 이 단순 해석도 다시 확인한다.

Primitive 노출 u_i에 q_i=1−(1−p)^u_i를 쓰는 것은 하나 이상 fault가 발생할 확률이다. 이를 corrupted-symbol 확률로 쓰려면 전파·masking 가정을 추가해야 한다. Data와 넓은 checksum의 u_i를 나누고, 동일 q의 binomial 대신 필요시 Poisson-binomial을 쓴다. 실제 trace의 공통 원인이나 fanout 때문에 심볼들이 독립이 아닐 수 있다.

**f는 실제 오답률·DUE율·SDC율이 아니다.** Q>t가 모두 검출된다고 가정하지 않는다. 올바른 decoder가 t 이내를 정정해도 그 밖에서는 검출, 오정정, 미검출을 실험으로 나눠야 한다. 모든 구간에서 Q≤t라는 보장은 정상 시작 상태와 올바른 상태 복원 조건을 포함한다.

## 5. 허용 오류 크기를 제한할 수 있다면 얻는 조건부 보장

R_y=||y*||2/√M을 정상 출력 RMS라 하자. 실제 영향을 받은 출력 비율이 f_out이고 각 출력의 |e_i|≤aR_y이면 E2≤a√f_out이다. f_out=1%에서 a가 100/10/1%이면 E2 상한은 각각 10/1/0.1%다. **반경 초과 그룹 비율 f를 실제 f_out으로 무조건 치환하지 않는다.**

부호를 포함한 최종 상위 비트가 실제로 정확하고 하위 b비트만 달라질 수 있다면 |e_i|≤2^b−1, 따라서 E2≤(2^b−1)/R_y다. R_y=1000일 때 b=1/2/3/4의 상한은 0.1/0.3/0.7/1.5%다. 이는 검사를 통과했다는 사실만으로 성립하지 않으며 이후 저장·결합·carry에서 상위 비트가 다시 손상되지 않아야 한다.

그룹의 **유효한 결정론적** 상한 B_G≥||ŷ_G−y*_G||2를 알고 있으면,

$$B_G\le\frac{\epsilon}{1+\epsilon}\|\hat y_G\|_2$$

는 비영 정답 norm에 대해 그룹 상대 L2≤ε의 충분조건이다. 모든 그룹에 성립하면 전체에도 성립한다. ε=1%이면 B_G≤||ŷ_G||2/101이다. 0 출력은 절대오차 규칙으로 처리한다. 이 상한 검사는 상쇄를 반영하지 못해 보수적일 수 있으며, 불합격을 실제 오답으로 취급하지 않는다.

상한을 구할 수 있는 예: 정확한 최종 상위 비트+불확실 하위 비트, 정확한 저정밀 계산의 양자화 오차, **확실히 검출하고 생략한** 기여분. 현재 TEC 반경 모델만으로 full-width 미검출·오정정의 작은 B_G를 얻을 수는 없다. 예측 norm이나 미래 실행의 정답 RMS를 런타임에서 공짜로 안다고 가정하지 않는다.

## 6. 구현 후보와 우선순위

| 순서 | 후보 | 먼저 확인할 것 |
|---|---|---|
| 1 | 전체 정밀도 + T=0 외부 SEC–QEC + 기존 항 단위 checkpoint | 실제 decoder 잔류 오류·거부율·비용. TEC를 첫 깊이 분석 대상으로 삼되 다른 강도 삭제 금지 |
| 2 | 동일 산술에서 h=8/4/2/1 bit checkpoint 비교 | 각 경계의 선형 불변식, 숫자 복원과 다음 연산 상태. 작은 h의 높은 검사·전송 비용 |
| 3 | 입력 LSB 1개 생략 + 남은 정확한 저정밀 GEMV 보호 | 무오류 근사 오차부터 측정, signed 처리 및 모델 품질 |
| 4 | 최종 상위 비트 보호 또는 상·하위 기여분 분리 | carry를 포함한 새로운 검사 관계, 하위 경로의 최대 오류, 안전 결합 |
| 조건부 | 검출한 실패 기여분만 생략 | 마지막 승인 상태+작업 버퍼, 확실한 검출, 생략 오차 예산·반환 정책 |

1–2는 제안된 실행 순서다. 기존 D27의 항 단위 기준 비교를 먼저 유지하며 h 전면 구현을 분석표의 선행 조건으로 만들지 않는다. 3–4는 1–2에서 부족한 품질/비용 문제가 확인될 때만 이어간다.

### 6.1 기존 checksum을 shift하는 것만으로 MSB 검사는 안 된다

y=2^b u+ℓ이면, 정수 C에 대해

$$\lfloor Cy/2^b\rfloor=Cu+\lfloor C\ell/2^b\rfloor.$$

하위 부분에서 올라오는 carry 항 때문에 일반적으로 floor(Cy/2^b)≠C floor(y/2^b)다. 예: y=(3,3), 합 checksum=6, b=2이면 각 y의 상위 부분은 (0,0)이지만 checksum의 상위 부분은 1이다. 무오류에서도 어긋난다.

### 6.2 입력 LSB 생략은 선형성을 유지하지만 출력 LSB 생략과 다르다

x=2^b x_H+x_L, 0≤x_L<2^b로 분해하고 y_q=2^bWx_H를 계산하면 Wx_H에는 기존 선형 checksum을 적용할 수 있다. 오차는 Wx_L이며

$$|y_i^*-y_{q,i}|\le(2^b-1)\sum_j|W_{ij}|.$$

INT8에서 W_ij=127, N=4096이면 LSB 한 개의 기여만으로도 최대 520,192다. W=(1,−1), x=(8,7), b=3이면 정답 1, 근사값 8이어서 상대오차 700%다. 입력의 낮은 비트라고 출력의 낮은 비트에만 영향을 주지 않는다.

평가 참조는 3개로 분리한다: (i) full INT의 무오류 y*, (ii) 선택한 근사 산술의 무오류 y_q*, (iii) 근사+fault 결과 ŷ_q. 양자화 오차, 추가 하드웨어 오류, 합쳐진 오차를 각각 보고한다. 반올림·floor·signed 끝값 포화 규칙을 바꾸면 별도 arm이다.

### 6.3 하위 입력을 계산하되 검사를 생략하려면

y*=2^bWx_H+Wx_L의 두 작업 상태를 분리하고, 낮은 경로가 반환하는 오류 크기를 제한한 뒤 보호된 경로에서 결합해야 한다. Full-width 누산기를 그대로 공유하면 낮은 경로의 fault가 상위 부분을 깨뜨릴 수 있다. 작은 입력 기여라는 이유로 작은 오류 상한을 주지 않는다.

### 6.4 검출 실패 처리와 마지막 검사

기본 정책은 정정 성공 후 continuation, 검출 정정 불가면 no-retry DUE/반환 거부다. **정정 불가를 임의 값으로 반환하거나 gold를 보고 복구하지 않는다.** 기여분 생략은 별도 후보다. 마지막 승인 부분합과 신규 작업을 분리하고, 확실히 실패한 (j,k) 기여만 생략할 때 e_skip=−Σ 2^k W[:,j]x_jk로 예산을 만든다. Signed 비트의 실제 가중치를 반영한다. 미검출/오정정에는 이 예산을 적용할 수 없다.

평가에서 “모든 그룹 성공”을 계산하는 것은 런타임 전역 검사를 추가한다는 뜻이 아니다. 모든 그룹의 **마지막 업데이트 검사**와 이후 이동/저장/결합 보호 경계는 남긴다. 같은 checksum을 마지막에 다시 계산해도 다른 유효 codeword로의 오정정을 반드시 검출하지는 않는다.

## 7. 문헌이 주는 수치와 적용 한계

**공통적인 ‘GEMV 출력 상대 L2 몇 %까지 안전’ 기준은 확인되지 않았다.** 아래는 오류 단위와 보정 조건이 서로 다른 사례다. 문헌의 수치를 우리 설계의 허용치로 직접 복사하지 않는다. 이번 저장 시 원문/출판사 자료의 확인 범위를 함께 기록했다.

| 자료 | 수치와 정의 | 우리에게 주는 근거/한계 |
|---|---|---|
| [ReaLM, arXiv:2503.24053v1](https://arxiv.org/html/2503.24053v1), §VI-A, §IV-A, §VI-D | OPT-1.3B/WikiText-2 PPL 증가 0.3, LLaMA-3-8B/HellaSwag accuracy 감소 0.5%를 허용 기준으로 사용(accuracy 단위는 원문 표기). Accumulator bit flip을 주입 | 오류 크기·빈도·연산 위치를 함께 평가. O 및 FC2/Down의 민감성. 재계산 복구를 쓰므로 우리 no-retry 방식의 증거는 아님. §IV의 LLaMA-2-7B와 §VI의 LLaMA-3-8B 모델명을 구분 |
| [Kim, ETRI Journal 2021](https://doi.org/10.4218/etrij.2020-0370), §4.1–4.2/Table 3 | proposed(4)의 곱셈 최대 상대오차 2.25%, 결과는 FP32 누산 | 아래처럼 같은 근사도 모델별 accuracy 영향이 다름. GEMV 상대 L2=2.25%라는 뜻 아님 |
| [The Effects of Approximate Multiplication on Convolutional Neural Networks](https://arxiv.org/abs/2007.10500), §2/Abstract | Mitch-w6 곱 크기의 평균 상대오차 −5.9%; ResNet/Inception-v4 Top-5 차이 0.2%p 이내 사례 | BatchNorm 보정, 정확한 덧셈 조건. PuD 누산 전체를 무보호로 둘 근거 아님. [저자 원고](https://escholarship.org/content/qt30g8q297/qt30g8q297_noSplash_ddf7eaf0672d168160996a02504c2416.pdf) 확인 |
| [PCM, Nature Communications 2020](https://doi.org/10.1038/s41467-020-16108-9) | 가중치 noise를 고려한 학습·보정으로 정확도 유지 | noise-aware training 조건은 확인. 이전 대화의 5%/1.2% 세부 곡선 수치는 이번 본문 접근 제한으로 재확인하지 못했으므로 아래 보류 기록으로 분리 |
| [OEN transformer, APL Machine Learning 2026](https://doi.org/10.1063/5.0313015), Fig.7 관련 본문 | INT8 PTQ에서 σ=10%: ViT-base 81.7→80.2%, ViT-tiny 71→63%; INT8 QAT 후 ViT-tiny 87→86.5% | 출판사 검색 본문의 수치 확인. mini-ImageNet1K/ViT 결과로 LLM accuracy 실험이 아님. σ는 hardware noise 파라미터이며 GEMV E2가 아님. 곱셈형 Gaussian의 세부 주입식은 구현에 사용하기 전 원문 식 재확인 |

ETRI Table 3, FP32 대비 proposed(4)의 Top-1 비교:

| 모델 | FP32 | proposed(4) | 감소 (%p) |
|---|---:|---:|---:|
| VGG16 | 68.35% | 68.33% | 0.02 |
| ResNet-50 | 72.92% | 72.89% | 0.03 |
| Inception-v4 | 78.13% | 78.08% | 0.05 |
| DenseNet-121 | 74.74% | 74.46% | 0.28 |
| MobileNetV1 | 70.72% | 68.01% | 2.71 |
| MobileNetV2 | 71.86% | 69.04% | 2.82 |

**대화의 보류 기록:** PCM에서 ResNet-32/CIFAR-10의 레이어 최대 weight 기준 noise σ=5%에 accuracy 손실 0.5%p 이내, ResNet-34/ImageNet은 약 1.2%에서 0.5%p 초과라는 사례가 앞서 소개되었다. 현재는 `PRIOR_DISCUSSION / FIGURE_RECHECK_PENDING`; 설계 수치의 근거로 쓰기 전 원문 그림·training 조건을 확인한다.

RangeGuard는 수치 범위를 이용한 bounded approximate correction의 참고다. 대표값 대체는 현 baseline에 채택하지 않는다. ApproxABFT는 tolerance와 block/threshold를 조정하는 비교 후보로 남기며 현 T=0 정책과 동일시하지 않는다.

우리 실험의 0.5%p는 자체 제안한 **절대 accuracy 감소량**이다. 예를 들어 80→79.5%이며 상대 0.5%와 다르다. ReaLM 원문에 쓰인 0.5%를 임의로 이 단위와 동일하다고 단정하지 않는다. PPL 0.3도 특정 논문의 기준이지 모든 모델의 공통 한도가 아니다.

## 8. 실행 단계 — 하나의 최소 계측 작업에서 시작

아래 단계는 구현 인계용 **PROPOSED**다. 이번에는 문서·계획을 저장하며 GPU/native 캠페인을 실행하지 않았다. 기존 EXP27의 승인된 범위·완료/부분완료 결과는 그대로 둔다. 새 noise/근사/모델 품질 실험이 기존 승인에서 자동 상속되지는 않는다.

### 단계 A. 기존 decoder 출력의 잔류 오류 계측 — 바로 다음 최소 작업

기존 EXP27-03의 실제 코드와 immutable run/config를 먼저 확인한다. 기존 결과에 gold/최종 출력이 있으면 재분석하고, summary만 있으면 복원 가능한 작은 기능 실행으로 계측해야 한다고 명시한다. 결과 개수만으로 numeric error 분포를 재구성하지 않는다.

**첫 범위 제안:** 기존 p=0 정상 및 작은 M=8,N=16/64 기능 사례, g=4/8, 기존 계수·폭·항 단위 L=1/4/16와 final(중복 제거). TEC를 자세히 보고 기존 SEC/DEC/QEC receipts와 결과는 유지한다. 호환되는 기존 설정은 재사용하고 지원되지 않는 폭/decoder를 조용히 바꾸지 않는다.

각 checkpoint와 최종 결과에 다음을 기록한다.

- injected primitive fault 수 F; 실제 corrupted data/check symbol 수 Q_data,Q_check는 오프라인으로 측정.
- decoder의 실제 관측 syndrome/반환 status, 수정한 위치·값, miscorrection 여부, 검사 후 codeword와 future-consumed state의 정확성.
- 최종 e 벡터 또는 lossless 참조, E2/absolute RMS/E∞, 정상 norm, sign flip, 최상위 변경 비트, 오류 출력 수, 오류 집중도.
- DUE 시점, 반환 여부, 정상 검사·정정·writeback·전송·대기 비용, faultless와 faulted 경로의 실제 operation 수.

**결정 질문:** 오정정·미검출 후 남은 오류는 대부분 작은가, 드물지만 큰가? 오류가 너무 크면 g/h 조정 또는 오류 크기 제한 후보가 필요하고, 이미 작으면 별도 MSB 회로 없이 모델 민감도 평가로 진행할 수 있다.

### 단계 B. 모델의 허용 영역 측정

현재 프로젝트의 INT8 모델·weight·quantization 설정을 재사용한다. 사용할 체크포인트가 확정되지 않았으면 manifest에 OPEN으로 남긴다. 기존 논의의 OPT-6.7B INT8은 후보이며, ReaLM의 OPT-1.3B는 작은 점검용 후보일 뿐 이 저장으로 새 최종 모델을 확정하지 않는다. 보호 연구 대상 GEMV는 INT로 유지하고 host 모델의 나머지 연산 dtype은 있는 그대로 기록한다.

1. **Sensitivity arm:** 동일 E2를 맞춘 dense noise, sparse 큰 오류, LSB 오류, 부호/상위 비트 오류를 별도 평가한다. E2=0/0.1/0.5/1/2/5%와 오류 빈도를 독립적으로 기록한다. 이는 허용 영역 탐색이며 PuD fault 분포가 아니다.
2. **Trace-derived arm:** A에서 얻은 decoder 후 실제 잔류 오류를 layer/op/scale/range/g/checkpoint 조건에 맞춰 주입한다. Error vector의 공간 상관·부호 bias·크기 tail을 보존한다. 데이터 의존 분포를 다른 layer에 무조건 재사용하지 않는다.
3. O, FC2/Down을 우선 민감 후보로 분리하고 Q/K/V/FC1 등 다른 GEMV와 비교한다. 우선 한 연산·한 layer, 다음 여러 layer의 동시 누적 영향을 평가한다. 단일-layer tolerance를 전체 모델에 복사하지 않는다.
4. calibration 입력과 최종 evaluation을 분리한다. 같은 prompt/tokenization/sequence length/seed와 무오류 INT8 baseline을 사용한다. 재학습 없는 조건을 기본으로 두고 QAT/noise-aware training은 별도 후보로 유지한다.
5. Accuracy는 Δ%p, PPL은 절대·상대 증가 둘 다 보고한다. Paired bootstrap 등 입력 단위 불확실성과 fault seed 변동을 기록한다. DUE 때문에 빠진 샘플은 yield와 전체 요청 기준 성공률에 포함하고 성공한 입력만으로 비교하지 않는다.

임의 full-output noise만으로 primitive→출력 전파 검증을 대체하지 않는다. Layer별 평균/분산으로 런타임 threshold를 새로 만드는 기능도 자동 채택하지 않는다. 여기서 찾는 ε profile은 오프라인 설계 선택용이고 syndrome T는 계속 0이다.

### 단계 C. g,L,h 및 보호 비트 선택

- 항 단위 baseline부터 비교하고, 유효 bit-frontier가 준비된 범위에서 h=8/4/2/1을 붙인다.
- 분석·품질 예시 M∈{256,4096}, N∈{64,4096}; 실제 모델에서는 관측한 GEMV shape를 사용한다. 전체 조합을 즉시 실행하지 않는다.
- g∈{2,4,8,16}: 짧은 N은 g4/8부터, 긴 N은 g2도 비교한다. TEC g2는 checksum 개수만 data 대비 300%이며 넓은 폭까지 포함해야 한다.
- t=1/2/3/4, r=2t를 각각 검증된 계수/폭 조건에서 유지한다. 정확한 코드 proof가 없는 칸은 MODEL/OPEN이지 구현 성공이 아니다.
- p∈{0,1e−6,1e−5,9.2e−5,1e−4}를 초기 참고 격자로 두되 이미 완료된 동일 조건을 재사용하고 필요 지점만 확장한다. p는 MAJ sensing의 **활성 bitline 결과 한 번당** 오류 확률이다. MOV/저장/상관 fault는 별도 모델이며 p를 자동 전용하지 않는다.
- 고정 trial/seed 계획과 CI를 미리 정한다. 99% 목표 주장은 실제 전체 시도 기준 success의 신뢰 하한을 함께 제시한다. 1,000회 무실패는 극희귀 SDC 보장이 아니고, 후보 선택 후 별도 validation이 필요하다.

### 단계 D. 비용 모델과 구현 위치

PuD는 y와 z를 계산하고 외부 정정기가 capture→syndrome→decode→repair/writeback을 수행한다. 정정 후 data/check 부분합과 future-consumed carry/scratch가 정상 상태임을 보장하거나 새로 초기화한다. 상태 경계가 검증되지 않은 h는 UNSUPPORTED로 둔다.

기존 항 단위 검사 횟수는 ceil(M/g)ceil(N/L)이며 끝 구간을 포함한다. Bit checkpoint의 횟수는 실제 스케줄로 세고 무조건 8/h 배라고 단정하지 않는다. 정상 검사 비용, 오류 경로, transfer, 유한 정정 엔진·port·buffer·동시 요청의 queue delay를 나눈다. p=0 overhead와 p>0 quality goodput을 함께 본다.

Checksum 생성/저장 폭, bit-serial MAJ/rowops, 수집 bit 수, metadata, 승인 상태 버퍼, 결합/flush 비용을 모두 포함한다. 전역 검사 제거만으로 공짜 속도 향상을 주장하지 않는다. 기능 계측과 parametric 비용 표는 native simulator/RTL 완성을 기다리지 않고 작성할 수 있고, 최종 하드웨어 수치는 별도 실측으로 둔다.

## 9. 산출물 계약과 통과 조건

새 결과가 생길 때 `30_experiments/runs/<승인된-실험-ID>/<unique-run-id>/` 아래 다음을 보관한다. 기존 experiment에 새 범위를 섞거나 이전 결과를 덮어쓰지 않는다. 현재 이 경로의 새 결과는 아직 생성되지 않았다.

| 산출물 | 필수 내용 |
|---|---|
| manifest.json | commit, arithmetic/C/width hash, M/N/g/t/r/L/h/b, fault unit/p, input/model hash, seed/trials, 정책, 상태 |
| checkpoint_outcomes.csv | F,Qdata,Qcheck, decoder_status, miscorrection, restoration, 비용 |
| gemv_quality.csv | run/trial, returned, exact_outcome, norm, E2/absolute RMS/E∞, affected fraction, quality_pass |
| residual_errors.* | 실제 error vector 또는 lossless 재생 정보, 주입 위치/op/layer/scale 조건 |
| model_quality.csv | 모델·task·layer·op·오류 arm, accuracy/PPL baseline/변화, CI, yield, 범위 |
| cost_selection.csv | 폭/저장/MAJ/이동/검사/외부 service/queue, exact·quality 지표, feasible/OPEN 이유 |
| RESULT_ANALYSIS.md | 어떤 후보를 왜 유지/제외하는지, 완료/미완료, 이론/모델/실측 구별 |

통과 조건:

1. p=0에서 해당 산술 참조와 일치하고 각 checkpoint에서 z=C y가 성립한다. 근사 arm은 full-precision 오차가 0일 필요는 없지만 자기 clean 참조와 일치해야 한다.
2. 지원 반경 내 data/check 오류는 실제 decoder로 정정한다. Q>t는 실제 outcome을 기록한다. Golden 값을 repair에 사용하지 않는다.
3. 작은 h도 정상 prefix와 continuation이 성립한다. 정상 상태에서 생긴 overflow/부호/packing 오류를 fault 효과로 숨기지 않는다.
4. 같은 numeric E2에서도 오류 모양·위치에 따른 모델 품질 차이를 보고하고, 전체 모델에서 최종 후보를 검증한다.
5. 최종 선택표는 `min cost(g,L,h,t,b)` subject to `모델 품질 제한, P(return∧quality_pass), yield`로 구성한다. 제한값이 아직 정해지지 않았으면 여러 목표의 Pareto 표를 먼저 제시한다.

첫 보고서의 표는 M,N / 산술·모델 / t,r / g,L,h,b / 실제 폭·overhead / exact accepted·DUE·wrong accepted / E2 tail·yield / Δaccuracy·ΔPPL / 비용 / evidence status로 한다. 현재 미측정인 값은 OPEN으로 남긴다.

## 10. 이전 대화 수치의 보존 — 재현 전 참고값

아래는 **이번에 새로 실행한 결과가 아니라 제공된 이전 대화의 분석값을 옮긴 것**이다. `DISCUSSION_ANALYTICAL / ORIGINAL_WIDTH_TRACE_REPRODUCTION_PENDING`으로 보존한다. p=9.2e−5, TEC r6/t3, 독립 primitive, 정상 외부 검사/복원, data/check 폭 차이 반영, 추가 이동·보조 fault 제외를 가정했다. 당시의 완전한 폭·MAJ 수·bit-frontier 계산 코드가 이 메시지에 없어 native 또는 재현 완료 증거로 쓰지 않는다.

한 그룹이 한 번 이상 반경을 벗어날 확률 f (%):

| N | h | g2 | g4 | g8 | g16 |
|---:|---:|---:|---:|---:|---:|
| 64 | 8 | 0.549 | 2.133 | 9.359 | 38.542 |
| 64 | 4 | 0.114 | 0.448 | 2.128 | 11.191 |
| 64 | 2 | 0.0308 | 0.1178 | 0.5746 | 3.3596 |
| 64 | 1 | 0.0124 | 0.0451 | 0.2206 | 1.3747 |
| 4096 | 8 | 34.583 | 80.520 | 99.938 | ≈100 |
| 4096 | 4 | 9.620 | 32.186 | 84.179 | 99.996 |
| 4096 | 2 | 3.295 | 11.653 | 45.030 | 97.175 |
| 4096 | 1 | 1.7027 | 5.8293 | 25.1730 | 83.9620 |

| M×N, h=1 | g | 全그룹 반경 내 확률 | 반경 초과 그룹≤1% 확률 |
|---|---:|---:|---:|
| 4096×64 | 4 | 62.99% | 거의 100% |
| 4096×64 | 8 | 32.29% | 99.8916% |
| 4096×4096 | 2 | 5.31×10^−14% | 0.4297% |

영향 그룹당 오차 에너지≤g(aR_y)^2라는 **추가 보장**을 가정했을 때 실행의 99%에서 E2≤1%를 위한 대화상 충분조건: 4096×64,g8은 a≤11.31%, 4096×4096,g2는 a≤6.46%, 같은 긴 내적 g8은 a≤1.84%. TEC가 이미 제공하는 보장이 아니며 Q>t 사건을 작게 제한하는 구조가 별도로 필요하다.

입력 LSB floor 생략의 분포 예시(하드웨어 fault 제외): ρ=√(E||y_q−y*||² / E||y*||²). 개별 실행의 E2 보장이나 99% 분위수가 아니다.

| 생략 b | 남는 입력 bit 단계 비율 | 독립 균등 UINT8, N64 | N4096 |
|---:|---:|---:|---:|
| 1 | 87.5% | 0.395% | 0.392% |
| 2 | 75.0% | 1.179% | 1.177% |
| 3 | 62.5% | 2.748% | 2.745% |
| 4 | 50.0% | 5.885% | 5.882% |

같은 대화에서 양 피연산자 LSB1 생략 UINT8은 약 0.783%, 독립 균등 signed INT8 N64의 입력 LSB1/2 생략은 약 0.958%/2.534%로 계산했다. 실제 학습 weight/activation 분포·상쇄·scale에 적용한 실험은 아니다. 단계 비율은 처리량 향상률이 아니며 checksum·누산·검사·이동 비용을 다시 계산해야 한다.

## 11. 이번 저장으로 확정하지 않은 것

GEMV E2=1%의 안전성, accuracy 손실 0.5%p의 최종 채택, g/h/b의 최종값, MSB 보호 구조, 실패 기여분 생략 정책, 실제 모델 tolerance, 새로운 GPU/native 실행은 아직 확정하지 않았다. 대화의 범위 초과 확률표와 문헌의 noise %를 실제 우리 residual/accuracy 결과로 승격하지 않는다.

**후속 최소 작업 하나:** 기존 실제 decoder 결과에 §8-A의 잔류 오류·반환율 계측을 붙여, 현재 g,L에서 “작은 오차가 남는지 / 큰 오류 tail이 지배하는지”부터 확인한다. 이 결과와 병행 가능한 분석표로 다음 g,L/h 및 모델 평가 범위를 좁힌다.
