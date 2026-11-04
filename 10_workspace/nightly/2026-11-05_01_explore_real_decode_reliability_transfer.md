# Explore — 실제 decode operand로 DEC 신뢰도를 이전할 수 있는가?

- 날짜: **2026-11-05, Asia/Seoul**. Trigger: 2026-11-04T16:04:34.648Z.
- 단계/상태: **Explore / 분석 완료, 실제 operand의 fault 품질은 OPEN**.
- 기준: main에서 읽은 snapshot **4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf**. 아래의 새 평가 계약은 **PROPOSED**이며 사용자 결정으로 승격하지 않는다.
- 실행 범위: 문서·공개 원문 검토와 작은 결정론적 산술 검산. 새 MC, GPU inference, gem5, 합성, 서버 접속/진행 상태 polling은 수행하지 않았다. 기존 진행 중 실행·source/config/표본·scheduler는 변경하지 않는다.

## 1. 단 하나의 우선 질문과 답

> **4096²·DEC g4·L4/8/12의 synthetic full-range INT8 품질 결과를 새로 확보한 실제 W8A8 decode GEMV에 어느 조건에서 이전할 수 있는가?**

**INFERENCE — 현재는 성공확률을 이전할 근거가 없다.** 실제 입력 수집과 clean 정수 gold의 검증은 완료됐지만, 실제 operand에 대한 ABFT 잔류 오류·1/2/3% 성공률은 측정되지 않았다. 또한 raw INT accumulator와 모델이 소비하는 projection 출력은 다른 수치다. q_proj는 INT8 출력으로 재양자화하고, out_proj는 bias를 포함한 FP32 출력을 만든다. 동일한 raw 상대 L2 cut이 두 endpoint에서 동일한 의미를 갖지 않는다.

이 질문을 오늘의 최우선으로 택한 이유는 최신 CURRENT가 **실제 decode operand의 사용 가능성**을 처음 제공했기 때문이다. L4/L8/L12 중 어느 설정이 실제 workload에서 99%를 만족하는지라는 선택에는 세 설정 공통의 operand·metric 계약이 필요하다. L12의 faulted-state 폭/DAG 문제와 native fault graph 호환성은 여전히 별도의 OPEN 조건이다. 이를 해결했다는 뜻도, 실제 입력이 더 나쁜 품질을 낸다는 뜻도 아니다.

**권고 — 평가군 g4/L4·L8·L12는 유지한다.** 기존 raw INT 1/2/3% 결과를 원래 분모로 보존하고, 실제 decode 결과에는 operand-bank 식별자와 endpoint별 지표를 병기한다. 새 metric으로 이전 결과를 재명명하거나, 깨끗한 capture를 6,000회의 fault 성공으로 세지 않는다.

## 2. 현재 저장소가 뒷받침하는 사실

아래는 **SOURCE-BACKED / 저장소에 게시된 실행·결정 기록**이다. 이 pass는 외부 서버의 NPY 전체를 다시 계산한 실행이 아니다.

| 항목 | 확인된 범위 | 아직 주장할 수 없는 것 |
|---|---|---|
| D31 기본 구조 | 4096² signed INT8, DEC g4/L4·8·12, 완성곱·전체 reduction은 PuD, DATA/CHECK MAT 분할, 출력 묶음별 순차 진행 | MAT16 또는 특정 tile/DAG가 유일한 최종 구현, 99% 달성 |
| 복구 | 정상 호스트 R=KW, 별도 건강한 검사/정정기, T=0, no retry, DUE/표현 불가 후보는 **전체 원래 raw DATA+CHECK**, 부모는 atomic feedback commit 후 진행 | 변환한 출력으로 CHECK를 재생성하거나 gold로 복구하는 정책 |
| 실제 capture | OPT-6.7B SmoothQuant, layer0/15/31의 q_proj/out_proj 여섯 W[4096,4096]와 각 X[1000,4096], Y_ref INT64 | 실제 operand의 MAJ/ABFT 확률 또는 모델 accuracy/PPL |
| 표본 구조 | 32 prompts, 31×32+8=1000 greedy decode 단계, 여섯 모듈이 같은 sample ID 공유; 실제 hook [1,1,4096] | 6000개의 독립 prompt 또는 1000개 token을 동시 실행한 GEMM |
| clean 검증 | 게시된 full validator 두 차례 모두 24,576,000 scalar outputs 재계산 PASS; 별도 audit 48 scalar dots 및 18 arrays 확인 | 이 pass의 독립 full 재검증, faulted continuation 검증 |
| 저장 gold | 곱하기 전에 INT64로 확장한 Y_ref=X Wᵀ; bias/scaling/rounding/saturation 전 raw accumulator | 모델 Linear의 최종 tensor와의 직접 일치 |
| native 상태 | Nov4 event repair 재검증 PASS: 512 offers, 네 outcome 각128, Q16 관측 peak3, DRAIN ACK ledger 불일치0; 게시된 launch는 재검증 후 본 실행 진행 상태 | 최종 full 실행 완료, 실제 MAJ 품질 통계, 물리 보정된 오류 채널 |

근거: [D31 baseline](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [decode 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md), [capture 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/DECODE_README.md), [metadata/원본 배열 경계](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/evidence/README.md), [event 재검증](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md), [launch receipt](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json). 실행 상태는 읽은 기록의 시점에 한정한다.

## 3. 같은 INT8이라는 사실로 확률이 이전되지 않는 이유

**SOURCE-BACKED:** 기존 CS-1 config는 매 joint trial마다 W와 x를 [-128,127]의 uniform signed INT8로 새로 생성하고, p=1.7×10⁻⁶의 homogeneous IID **MAJ bit-output flip** proxy를 사용한다. source W/x, MOV/COPY/NOT, control, capture, 외부 corrector와 feedback은 건강한 경계다. p는 실제 MIMDRAM의 측정 보장이 아니다. [고정 config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json). 그 파일의 오래된 시간/자원 제한은 현재 workflow의 무시간상한 정책보다 우선하지 않는다.

**DERIVED:** c를 L, code, 폭, DAG, decoder/feedback, endpoint까지 포함한 설정으로 두고, F를 fault realization, u=(W,x)를 operand라 하자.

$$
p_c^\mu(\epsilon)=
\mathbb E_{u\sim\mu}
\Pr_F\left[
\mathrm{returned}\ \land\
\frac{\|\widehat y_c(u,F)-y(u)\|_2}{\|y(u)\|_2}\le\epsilon
\right].
$$

기존 실험의 μ_uniform과 실제 여섯 고정 W·1000단계 bank의 μ_bank는 다르다. 동일 p·shape·code·명령 수는 **조건부 결과 함수** 또는 이 기대값의 동일성을 보장하지 않는다.

- full-range support는 모든 가능한 입력에 대한 성공 보장이 아니다. uniform에서 드문 입력이 고정 모델 W 아래에서는 일상적인 입력일 수 있다.
- 고정 폭·data-independent µProgram을 유지한다면 같은 연산 수를 쓸 수 있다. 그래도 gate masking, 오류 부호/전파, syndrome, 오정정과 최종 gold norm은 operand에 의존할 수 있다.
- 특히 작아 보이는 실제 W/x 또는 희소성만으로 MAJ bit-output flip 노출이 줄었다고 할 수 없다. 고정 프로그램이 zero에도 MAJ를 실행하면 그 output은 여전히 fault 대상이다.
- 관측 범위가 좁다는 이유로 source/부분합 폭을 축소하면 다른 fault exposure·산술·candidate-fit을 가진 **새 variant**다. 실제 데이터 채택과 폭 최적화를 한 효과로 섞지 않는다.

일반적인 분포 이동 상한은, 같은 조건부 실험에 대해

$$
|p_c^\mu-p_c^\nu|\le d_{\rm TV}(\mu,\nu)
$$

다. 그러나 uniform W와 여섯 고정 W bank는 서로 매우 다르다. 사건 A={W가 bank의 여섯 W 중 하나}만 보아도

$$
d_{\rm TV}(\mu_{\rm bank},\mu_{\rm uniform})
\ge 1-\frac{6}{256^{4096^2}}.
$$

따라서 이 일반 상한은 사실상 무정보다. 설계의 실패를 뜻하는 것이 아니라, 입력에 대한 uniform guarantee 또는 실제 조건부 측정 없이 기존 확률을 복사할 수 없다는 수학적 한계다.

**검산 가능한 scale 예시:** uniform signed INT8의 평균은 −1/2, 두 번째 모멘트는 5461.5다. 독립 W,x라면

$$
\mathbb E\|Wx\|_2^2
=M\left[N(5461.5^2-1/16)+N^2/16\right].
$$

M=N=4096에서 값은 **500,434,794,971,136**, sqrt(E[y_i²])≈**349,537.50**다. 이는 gold energy의 기대값이지 시행별 norm, E[E2], 99% quantile 또는 실제 decode 통계가 아니다. 실제 각 norm이 없으므로 같은 절대 잔류 오차가 몇 %인지는 현재 계산할 수 없다.

## 4. 실제 q_proj와 out_proj의 endpoint를 구분한다

### 4.1 공개 원문이 말하는 구현

**REFERENCE / 공개 소스 사실:** SmoothQuant 논문은 정수 행렬곱 후 scale/rounding을 포함하는 양자화와 activation/weight 간 smoothing 변환을 설명한다. 양자화 모델의 정확도 결과는 MAJ fault 또는 PIEC 복구 보장이 아니다. [SmoothQuant, ICML 2023, §§2–4/Eqs.(1)–(4)](https://proceedings.mlr.press/v202/xiao23c/xiao23c.pdf).

capture가 기록한 두 revision을 확인했다.

| 대상 | 공개 구현의 경로 | 개념적인 raw→출력 관계 |
|---|---|---|
| q_proj | W8A8B8O8Linear; INT8 W와 bias B8, scalar a_q,b_q; INT8 출력 | 실제 F_q=E_q(y;a_q,b_q,B8); 이상적 참조 Q_q(a_q y+b_q B8) |
| out_proj | W8A8BFP32OFP32Linear; INT8 W, FP32 bias B32, scalar a_o; FP32 출력 | 실제 F_o=E_o(y;a_o,B32); 이상적 참조 Q_o(a_o y+B32) |

q는 a_q=s_x s_w/s_q, b_q=s_b/s_q, out은 a_o=s_x s_w와 beta=1을 사용한다. 해당 conversion은 **per-tensor** weight scale이고 forward는 scalar .item() 계수를 넘긴다. 현재 경로를 임의의 per-channel scaling으로 묘사하지 않는다. [pinned SmoothQuant opt.py, L47–79](https://github.com/mit-han-lab/smoothquant/blob/c61476d728e42ae0d8a35e7e78494edcac3237b5/smoothquant/opt.py#L47-L79), [torch-int q 구현](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/nn/linear.py#L16-L57), [out 구현](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/nn/linear.py#L182-L229), [per-tensor quantizer](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/functional/quantization.py#L5-L14).

q conversion은 attention scaling을 q의 weight·bias·output scale에 반영한다. **저장된 W/quant buffer에 attention factor를 다시 곱하지 않는다.** 개별 scale을 checkpoint에 없는데 만들어 넣지도 않는다. 실제 여섯 모듈의 a/b 값·dtype·bias 값은 이번 allowed-document read에서 열람하지 않았으므로 **OPEN**이다. 초기 buffer 선언만으로 로드된 a/b dtype을 단정하지 않는다. [동일 opt.py L63–68](https://github.com/mit-han-lab/smoothquant/blob/c61476d728e42ae0d8a35e7e78494edcac3237b5/smoothquant/opt.py#L63-L68).

실제 E는 실행 binary의 accumulator conversion, floating 연산 순서, rounding/clamp/output conversion을 포함한다. 표의 Q(affine)는 그 식으로 실제 E를 재현한다고 확인했을 때만 실제 endpoint와 동일시한다. 특히 accumulator를 먼저 floating으로 바꾸는 순서를 임의로 exact affine 이후의 한 번 rounding으로 재배치하지 않는다. pinned CUDA는 INT32 누산과 floating epilogue를 사용하고, q의 Sm80 경로는 FastLinearCombinationClamp를 선택한다. [torch-int CUDA out](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/kernels/linear.cu#L245-L337), [q](https://github.com/Guangxuan-Xiao/torch-int/blob/65266db1eadba5ca78941b789803929e6e6c6856/torch_int/kernels/linear.cu#L368-L442).

**OPEN / source-to-binary 주의점:** pinned CUTLASS c975e2ccbb2dbf13024568b37ffa3498ed0b3aed의 fast epilogue는 accumulator를 변환하고 affine 연산·INT8 clamp·출력 변환을 수행한다. 그 header에는 signed-GEMM K≤256 적용 조건/fallback TODO와 converter의 중심 범위 제한도 있다. 실제 arch/compiled dispatch·저장 값의 범위를 확인하기 전에는 모든 N4096 endpoint를 이상적 round 식으로 인증할 수 없다. 이 소스 주석은 capture 결함이나 실제 binary 오류의 증명이 아니다. raw Y_ref의 독립 INT64 검증과도 별개다. [fast epilogue 조건](https://github.com/NVIDIA/cutlass/blob/c975e2ccbb2dbf13024568b37ffa3498ed0b3aed/include/cutlass/epilogue/thread/linear_combination_clamp.h#L485-L502), [실행 순서](https://github.com/NVIDIA/cutlass/blob/c975e2ccbb2dbf13024568b37ffa3498ed0b3aed/include/cutlass/epilogue/thread/linear_combination_clamp.h#L599-L646), [converter 범위](https://github.com/NVIDIA/cutlass/blob/c975e2ccbb2dbf13024568b37ffa3498ed0b3aed/include/cutlass/numeric_conversion.h#L2303-L2339).

### 4.2 정확 복구와 근사 품질의 이전은 다르다

**DERIVED:** 동일 파라미터와 건강한 결정론적 F를 사용하면

$$
\widehat y=y\quad\Longrightarrow\quad F(\widehat y)=F(y).
$$

따라서 **raw exact recovery는 해당 local endpoint의 exact equality에 충분**하다. 이 명제는 clean quantized baseline과 비교하는 것이며 FP 원모델의 정확도나 미래 token trajectory까지 증명하지 않는다.

반면 exact affine 진단 모델 z=Ay+b, e=ŷ−y에 대해서는

$$
E_{\rm aff}
=\frac{\|Ae\|_2}{\|Ay+b\|_2}
\le E_{\rm raw}
\frac{\|A\|_2\|y\|_2}{\|Ay+b\|_2}.
$$

A=aI, a≠0, b=0이면 E_aff=E_raw다. 실제 현재 경로도 scalar a이지만 **bias vector가 있으므로 그 등식은 자동 성립하지 않는다.** bias cancellation으로 분모가 작아지면 증폭이 크다. 가상의 per-row scale 확장에서는 조건수/오류 위치까지 필요하지만 현재 구현의 측정 사실로 전이하지 않는다. FP32 변환까지 포함한 실제 F_o에서는 이 exact-affine 식 외에 구현 rounding도 계산해야 한다.

**검산한 구성 예시 — 실제 capture의 관측값이 아님:**

| 이상적 endpoint | raw gold/error | raw E2 | endpoint gold→fault | endpoint E2 |
|---|---|---:|---|---:|
| scalar affine, a=1,b=−999 | y=1000,e=1 | 0.1% | 1→2 | 100% |
| nearest INT8, a=0.01001,b=0 | y=149,e=1 | 0.671141% | 1.49149→1.5015, quantized 1→2 | 100% |
| nearest+clip[-128,127], a=1,b=0 | y=200,e=100 | 50% | 127→127 | 0% |

rounding 예시는 tie가 없고 saturation 예시는 양의 포화 구간 안에 있다. 따라서 **raw 1% ⇒ 모델 출력 1%**, 또는 역방향 함의는 일반적으로 성립하지 않는다. 출력 차이가 포화로 가려져도 raw wrong accepted/오정정 기록을 지우지 않는다.

### 4.3 quantization margin으로 설명 가능한 것

**DERIVED / 조건부 수학 모델:** 실제 Q가 해당 범위에서 nearest+clamp임을 먼저 자격화했다고 가정한다. q_i=Q(z_i), cell C_i=Q⁻¹(q_i)라 하자. q_i가 내부 INT8 값이면 cell은 q_i±1/2의 구간이고, 포화 끝값은 한쪽 무한 구간이다. 경계 포함 여부는 tie rule을 따른다.

$$
Q(z_i+(Ae)_i)=Q(z_i)
\quad\Longleftrightarrow\quad
z_i+(Ae)_i\in C_i.
$$

모든 e에 대해 ||e||₂≤R라는 **별도 보장**이 있다면, 다음은 endpoint exact equality의 충분조건이다.

$$
R<
\min_{i:\|A_{i,:}\|_2>0}
\frac{\operatorname{dist}(z_i,\partial C_i)}
{\|A_{i,:}\|_2}.
$$

A의 zero row는 오류 영향을 받지 않는다. 방향을 사용하지 않는 이 ball bound는 보수적이며, 경계의 margin0은 실제 오류가 반드시 출력 변경을 만든다는 뜻이 아니다.

또한 ε||q||₂<1이면 정수 출력의 nonzero L2 차이는 최소1이므로, 그 local ε-quality는 **quantized exact equality**를 요구한다. 일반 ε에서는 Σk_i²≤ε²||q||₂인 정수 budget k_i를 정하고 각 q_i±k_i 허용값의 preimage를 검사하는 충분조건을 쓸 수 있다.

이는 **offline metric 설명/검증 도구**다. DEC의 out-of-radius residual에 작은 R이 보장됐다는 뜻도, runtime oracle·새 threshold·LSB 생략·clipping 복구를 채택한다는 뜻도 아니다. 실제 Q가 ideal 식과 다르면 그 실제 map의 preimage/경계로 다시 정의해야 한다.

## 5. ABFT 구조를 raw 정수 경계에 유지한다

**SOURCE-BACKED + DERIVED:** 원래 group의 y=W_g x, check v=R_g x, R_g=K W_g이면 **정상 exact 정수**에서 v=Ky, H=[K|−I4]다. 실제 입력에서도 R은 **저장된 실제 INT8 W**에서 정상 exact 전처리해야 한다. dequantized 원래 weight나 서로 다른 모델 revision으로 R을 만들지 않는다.

정정은 DATA/CHECK가 같은 k 구간·같은 논리 노드인 raw numeric tuple에서 한다. DUE는 전체 raw tuple을 parent에 반환하고, 성공 정정은 full tuple commit 뒤 parent가 사용한다. endpoint F는 최종 DATA의 offline 품질 평가에 적용한다. Check를 faulty DATA로 재생성하지 않는다.

가령 나중에 z=Ay+b 경계로 검사를 옮긴다고 해도, 가역 diagonal A에 대한 식은

$$
v=K A^{-1}(z-b)
$$

이며 원래 K를 무작정 z에 적용하는 식이 아니다. 비영 column scaling은 이론적 rank를 보존할 수 있지만 계수의 정수성·폭·실제 decoder는 달라진다. rounding/clipping은 비가역이고 quantization residual을 추가한다. **현재 정수 T=0 DEC를 이 경계로 옮기는 제안은 하지 않는다.**

실제 모델의 FP32 epilogue를 offline으로 평가하는 것은 PuD 산술에 FP나 T>0를 재도입하는 설계 변경이 아니다. 실제 하드웨어에 그 endpoint를 붙이는 비용·정상성은 별도 범위다.

## 6. g4/L4·8·12 선택표 — 지금 계산할 수 있는 것과 OPEN

기준 M=N=4096,t=2,r=4,g=4이므로 G=1024 groups, CHECK rows=4096다. 현재 compact code의 source 폭은 DATA8, CHECK[10,11,11,11]이고, full product는 DATA16/CHECK18·19다. clean nominal q항 저장 폭은 b_product+ceil(log₂q), root DATA28/CHECK30·31이다. faulted-state 전체 표현 범위·비균형 L12 ADD 폭은 별도 검증 대상이므로 **clean 폭으로 모든 faulted state를 보장한다고 하지 않는다**. [MAT16 VSC 계약](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md).

| M,N;t,g,L | 기존 synthetic pilot의 raw 1/2/3% | 실제 decode raw / endpoint / 모델 품질 | first checked leaves/group → 전체 검사/GEMV | 현재 선택 판단 |
|---|---|---|---:|---|
| 4096,4096;2,4,4 | 16/16,16/16,16/16; max E2 0.147201% | 전부 OPEN | 1024 → **2,096,128** | pilot 품질 reference 유지, 실제 99% 인증 아님 |
| 4096,4096;2,4,8 | 15/16,16/16,16/16; max E2 1.191734% | 전부 OPEN | 512 → **1,047,552** | 1% tail 이미 관측; 더 낮은 검사 수와 실제 tail을 함께 비교 |
| 4096,4096;2,4,12 | 기존 연결 campaign에 결과 없음 | 전부 OPEN | 342 → **699,392** | 별도 DAG/폭 자격화 전 품질·cost 우열 미확정 |

pilot 근거는 [기본 평가군 결정](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md)이다. clean capture의 1000 rows를 위 n에 추가하지 않는다.

**DERIVED / graph 조건:** 첫 검사 leaf가 B개이고 이후 모든 binary merge를 검사하면 group당 2B−1회다. L4/8은 각각 B=N/L. L12 수치는 4096=341×12+4이며 tail도 검사하는 현행 120/MAT·240/tile 제안의 B=342에 대한 것이다. 다른 leaf grouping도 count가 같을 수 있으나 **graph hash가 다르면 같은 fault 실험이 아니다**.

공통 산술은 DATA products **16,777,216** + CHECK products **16,777,216** = **33,554,432**, binary numeric ADD는 (4096+4096)(4096−1)=**33,546,240**개다. 이는 full output 역할 수에 대한 숫자 연산 수이며 MAJ 수가 아니다. MAJ는 실제 폭별 multiply/add µProgram과 DAG에서 계수해야 한다. 같은 numeric count가 fault trace 호환성을 입증하지 않는다.

이상적으로 packed한 원본 W는 **16 MiB**, R은 (10+11+11+11)×1024×4096 bits=**21.5 MiB**, 합계 **37.5 MiB/module**다. padding·transpose·scratch·capture/frontier·Q16·metadata·예약 geometry는 제외한 논리 payload다. 실제 W 고정은 R 전처리 재사용의 기회지만, source residency·staging·공유 MAT 때문에 지연이 1000으로 자동 나뉘지는 않는다.

외부 비용은 최소한 다음으로 분리한다.

$$
T_{\rm total}
=T_{\rm init,amortized}
+T_{\rm PuD+move+capture+normal+alarm+feedback+stall+drain}.
$$

두 번째 항의 합 기호는 개념적 비용 범주이며 overlap을 무시한 단순 service 합산 공식이 아니다. normal 검사는 위 count, alarm/corrected/DUE/오정정 횟수는 **실제 operand의 측정 OPEN**이다. L 증가에 따른 검사 수 감소를 alarm 감소 또는 전체 지연 감소율로 대체하지 않는다.

기존 common 40-bit transport/Q16 DEC g4의 generic primitive count **152,334**는 기존 근거를 재사용할 수 있는 회로 reference다. 실제 decode alarm mix, L12 faulted-width fit, native timing/achieved MHz/물리 면적을 인증하지 않는다. 현재 이 세 설정의 실제 workload 성공률·추가 지연·정정 횟수·면적을 모두 만족하는 winner는 **선정 불가**다. 이것은 세 설정의 기각이 아니라 증거 상태다.

## 7. 성공확률의 분모를 고정한다

**PROPOSED / 평가 계약:** 기존 raw-E2를 그대로 primary로 유지하고, 각 fault attempt에 다음을 병기한다.

1. raw gold/final DATA, ||y||₂, ||e||₂, E_raw, absolute RMS/E∞, exact outcome, 실제 corrected/valid-wrong-PASS/오정정/DUE 카운터.
2. 동일 captured 파라미터와 qualified F로 만든 clean F(y), faulty F(ŷ), endpoint norm/error, changed quantized coordinates, saturation·margin 통계.
3. returned, quality_pass_raw[1,2,3%], quality_pass_endpoint[1,2,3%], provenance 및 metric 이름. endpoint cut은 **보조 진단**이며 사용자 승인 raw cut을 대체하거나 모델 accuracy 목표가 되지 않는다.

norm0에는 상대 metric을 숨겨 넣지 않는다. ||y||=0인 row/vector의 빈도와 absolute error를 별도 기록하고, primary 상대값은 undefined로 표시한다. 해당 case의 성공 분류 규칙은 실행 전에 고정해야 한다. 임의 denominator floor로 바꾸고 동일한 상대 E2라고 부르지 않는다. **PROPOSED 보수적 rule:** zero gold에서는 exact equality만 relative-quality 성공으로 인정하고, 그 별도 stratum도 보고한다. 기존 frozen 실험의 규칙은 소급 변경하지 않는다.

raw DUE는 numeric result를 반환할 수 있으므로 모든 DUE를 quality failure로 만들지도, quality 성공을 exact repair로 만들지도 않는다. invalid output/partial execution/overflow/materialization failure를 sample에서 삭제하면 안 된다. 실행 실패와 algorithmic outcome을 구분해 기록하고, 반환·품질 결합 확률의 분모에는 사전에 정한 전체 요청을 사용한다. P(quality|return)만으로 99%라고 주장하지 않는다.

### 7.1 fixed bank와 모델 일반화

**DERIVED:** 모듈 m의 1000개 고정 입력에 대한

$$
\bar p_{m,L}=\frac1{1000}\sum_{s=1}^{1000}
\Pr_F[\mathrm{return}\land\mathrm{quality}\mid W_m,x_{m,s},c_L]
$$

는 의미 있는 **clean-capture-bank 조건부** 목표다. 독립적으로 sample ID를 균등 재추출하고 매번 fresh fault를 부여하면, 이 고정 mixture에 대한 IID Bernoulli trial을 설계할 수 있다. 단, 아직 수행한 결과나 이번 pass가 승인한 새 MC가 아니다. 각 sample의 반복 측정, fixed round-robin 또는 stratified allocation에는 그 설계에 맞는 CI/집계를 써야 한다. 성공률이 다른 고정 strata를 단순 pooled IID로 간주하지 않는다.

다음은 서로 다른 estimand다.

| 대상 | 독립성/분모 해석 |
|---|---|
| 고정 bank의 fresh fault 성공률 | 같은 W 재사용 가능. fault와 sample-ID 추출 설계에 조건부 |
| 새 prompt의 일반화 | 32 prompt cluster·sequential decode 상관·capture 선택을 고려; 6000 module rows를 독립 prompt로 세지 않음 |
| 한 단계의 여섯 모듈 공동 성공 | 같은 sample ID를 묶어 joint event를 직접 정의. module marginal 평균과 다름 |
| faulted autoregressive 모델 | 이전 오류가 attention/activation/KV 및 다음 token을 바꾸는 분포. clean W/X replay는 이 분포가 아님 |
| accuracy/PPL | model/task와 paired clean quantized baseline을 둔 별도 지표; local 1%를 안전선으로 해석하지 않음 |

bank의 step 균등 평균과 prompt 균등 평균도 다르다. 31 prompts는32단계, 마지막 prompt는8단계이므로 weighting을 사전에 명시한다. Shared sample ID 자체는 joint fault trial의 정의가 아니다. 같은 ID s에서 module별 성공확률이 p_m(s)이고 그 ID에 조건부 독립 fault를 가정해도 joint 성공은

$$
\frac1{1000}\sum_s\prod_m p_m(s)
$$

이지 module marginal 평균들의 곱이 아니다. 실제 causal decode에서는 앞 모듈 오류가 뒤 모듈 입력도 바꾸므로, 이 clean-input joint조차 full-model event와 구분한다.

여섯 모듈 각각 p≥0.99라고 해도 union bound로 보장되는 공동 성공은 일반적으로 **≥0.94**뿐이다. 독립성 가정 없이 공동≥0.99를 충분히 보장하려면 각각 failure≤0.01/6 같은 budget이 필요하거나 joint event를 직접 측정해야 한다. 이 예시는 여섯 수집 모듈에 한정하며 전체 OPT를 구성하는 모든 layer/op을 포함하지 않는다.

### 7.2 작은 n과 pointwise 인증

one-sided 95% exact binomial lower bound에서 n/n 성공이면 LCB=0.05^(1/n)이다. 직접 검산했다.

| n, all pass | 95% lower bound |
|---:|---:|
| 16 | 82.9250% |
| 128 | 97.6868% |
| 299 | 99.0031% |
| 1000 | 99.7009% |
| 2000 | 99.8503% |

299는 **미리 정한 하나의 IID Bernoulli endpoint에서 무실패일 때** 필요한 수학적 최소치다. 새 실행 계획/기존 fixed2000의 축소가 아니다. 16/16 pilot은 99%의 증명이 아니고, capture 1000개의 clean 검증에는 fault Bernoulli 결과가 없으므로 이 표를 적용하지 않는다.

L3개×모듈6개의 pointwise 95% bound를 모두 충족했다고 해서 동시 95% 가족 보장이 자동 생기지 않는다. 그런 주장을 원하면 사전 multiplicity 계약이 필요하다. 같은 결과 벡터에서 1%/2%/3% 사건은 nested이므로 1% 성공이 나머지를 함의한다는 구조는 사용할 수 있다. 후보를 보고 고른 뒤 같은 exploratory 표본으로 confirmation하지 않는다. 이번 pass는 새 확인 표본을 생성하지 않았다.

## 8. 가정과 미해결 위험

| 가정/위험 | 상태와 해석 |
|---|---|
| 실제 W/x의 정확한 bytes·방향·공통 sample ID | 게시된 capture 검증 근거 있음; 이 pass는 원본 NPY 미열람 |
| saved a/b/bias와 runtime scalar 변환 | OPEN. generic O3/per-channel scale 설명으로 실제 값을 채우지 않음 |
| actual epilogue binary/dispatch/range | OPEN. pinned source만으로 모든 N4096 변환의 정확성 확정 불가 |
| healthy source/MOV/capture/control/external corrector/endpoint | 현재 모델의 명시적 가정; 현실의 shared activation fault를 새로 보장하지 않음 |
| p1.7e-6 homogeneous IID proxy | 사용자 고정 주 모델 유지; 실제 모델 operand 확보가 물리 p를 보정하지 않음 |
| L12 raw-DUE/returned-state 폭 및 graph | OPEN을 유지. clean p0 pass나 좁은 실제 값으로 폐쇄성 보장 안 됨 |
| old MC ↔ native graph/outcome | 실제 input/DAG/width/MAJ lowering/decoder/feedback 호환성 증거 필요; alarm 수나 p0 동일성으로 대체 불가 |
| finite normal/alarm/Q16/feedback | actual alarm·service·backpressure에 따라 selection 변동; host workers 수와 corrector cores 수를 혼동하지 않음 |
| clean trajectory와 faulted model trajectory | 서로 다름. local replay가 누적 autoregressive 품질을 보장하지 않음 |
| 32 prompt·짧은 decode 범위 | 해당 bank의 범위. 다른 corpus/긴 context/다른 model에 대한 일반화 OPEN |
| zero norm, saturation와 valid wrong PASS | 사전 규칙·별도 카운터 필요. endpoint exact가 raw exact라는 역함의 없음 |

## 9. 가장 작은 다음 작업 하나

**PROPOSED — 기존 decode capture에 대한 offline capture-to-endpoint 계약 감사 하나.**

새 MAJ sampling/모델 재실행/native build 없이, 저장된 18개 배열·quant metadata/buffers·실행 provenance를 read-only로 사용해 모듈별 **한 개의 metric-contract table**을 만든다.

- W/X/Y와 sample ordering hash, raw INT64 식·layout, 실제 a/b/bias·dtype·scalar float 변환·q attention scaling의 반영 위치를 묶는다.
- actual binary/arch/CUTLASS 연결과 raw accumulator·epilogue 범위를 기록하고, CPU endpoint reference로 clean F(y)의 norm/zero/saturation/quantization-margin 분포를 산출한다. full native endpoint가 저장되지 않았거나 exact 변환 semantics를 확인할 수 없으면 **runtime endpoint agreement=OPEN**으로 남긴다.
- 각 모듈의 raw/affine/실제 output metric 이름과 denominator policy를 고정하고, L4/8/12에 동일한 계약을 붙인다. **fault success·alarm tail·accuracy 값은 생성하지 않고 OPEN으로 둔다.**

이 감사는 이미 수집한 실제 입력을 어느 metric으로 재생해야 하는지 결정한다. 결과에 따라 “raw cut으로 그대로 해석 가능”, “bias 때문에 보조 affine metric 필요”, “requantization/실제 epilogue 자격화 필요”를 분리할 수 있다. 공개 문서만으로 private buffer 값을 추측하는 것보다 작고 직접적인 선택 전 단계다. 이번 nightly에서는 수행/등록하지 않았고, 기존 승인 실험을 변경하지 않는다.

## 10. 읽기 경계·재현 기록

먼저 RESEARCH_CONTEXT, 00_core의 **세 파일 전부**, CURRENT를 main에서 가져왔다. 이전 pass에서 읽은 unchanged 본문은 SHA 일치로 재사용했고, context v0.20/D31 및 CURRENT의 Nov4 추가 내용을 비교해 읽었다. workflow도 main에서 재확인했다. 이후에는 **CURRENT가 직접 연결한** 다음 관련 파일만 선택했다. 그 문서의 하위 링크를 따라 저장소/실험 tree를 재귀 탐색하지 않았다. 공개 논문/상기 pinned 외부 구현은 문헌 연구이며 별도 reference다.

| main source | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/RESEARCH_CONTEXT.md) | 8ddff2e050ef24f88ac2b4c35090c423cf7d9224 |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/00_core/CLAIMS_EVIDENCE.md) | 7e21611998268f87f776967d4499ccd4382982f9 |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/00_core/OPEN_QUESTIONS.md) | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/00_core/ROADMAP.md) | 95518e3e5d5120aec59609d386d262341814c44a |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/10_workspace/CURRENT.md) | 8666e0878d902e6bd16e4b4f0248f814a98df5f1 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/AGENT_WORKFLOW.md) | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [30_experiments/real_int8_wx_capture/DECODE_README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/DECODE_README.md) | a20c2f9e02085ef81c8ea0af8eb2aced4a7fee10 |
| [30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/RESULTS_DECODE_20261104.md) | 7a34d3ca10384c7784cf60bdb9019b385d128fef |
| [30_experiments/real_int8_wx_capture/evidence/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/real_int8_wx_capture/evidence/README.md) | 8e04a3712ecc20ec10f6a05d86f91f5c785c3757 |
| [30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-04_mat16_event_repair/VALIDATION_20261104.md) | e1ef8c088417b7e7479363829cb0f814b7431e34 |
| [30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-04_mat16_event_repair/LAUNCH_20261104.json) | 07da496be4fae637fa28486fd0c817a46f7da166 |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) | c97c5525cba7ecfb14f3cf76deb81b91798866dd |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
| [10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4f291ff4ae9c8d3ee62d0eaaaee88a9d8eef08cf/10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | b91b4c0e561dcb126a9faf518a4f1608da84d10f |

원본 데이터 run: **capture_decode_full_20261104T105323_489142Z**. capture immutable manifest SHA256: **6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae**. 공개 기록의 source pins: SmoothQuant **c61476d728e42ae0d8a35e7e78494edcac3237b5**, torch-int **65266db1eadba5ca78941b789803929e6e6c6856**.

검산 범위: uniform integer moment/energy, g4 logical storage·numeric operation·checkpoint counts, 세 endpoint 반례, all-pass binomial bound. 이는 예시와 식의 결정론적 검산이며 실제 faulted capture·새 MC·native latency·회로 합성 결과가 아니다. 어떤 새 제안도 CONFIRMED로 승격하지 않았다.
