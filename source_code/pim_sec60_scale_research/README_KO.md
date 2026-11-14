# 4-lane SEC와 부분합 검사 L: UINT8 scale 처리 연구

## 결론

검사 구간마다 각 행의 scale을 정확히 분리할 수 있으면, **기존의 60 DATA + 4 CHECK physical MAC lanes로 임의의 단일 INT32 출력 오류를 정정할 수 있다.** 추가 PIM MAC, checksum 재계산, retry가 필요하지 않으며 modulo 배수 예외도 없다.

가장 단순한 조건은 **각 행의 scale이 해당 검사 구간에서 일정한 것**이다. 서로 다른 행의 scale 값은 달라도 된다. 받은 출력을 각자의 scale로 정규화한 뒤 기존 unscaled exact SEC를 수행한다. 정상 곱셈/누산에 rounding, saturation, overflow가 없어야 하고, 정상 scale metadata와 decoder는 신뢰해야 한다.

여기서 추가 연산 없음은 추가 PIM dot product나 replay가 없다는 뜻이다. Decoder의 정규화, 더 빈번한 출력 읽기와 accumulator reset, 정정된 부분합의 외부 누산 비용은 존재한다. 이 비용을 무시한 성능 주장은 하지 않는다.

## L의 단위와 의미

현재 저장소의 기존 reliability baseline은 L을 scalar multiplication term 수로 사용한다.

```cpp
int segments=f.N/L, B=L/8;
```

즉 L=64는 8번의 LdMAC, L=8은 1번의 LdMAC이다. 이 baseline은 segment마다 accumulator를 0에서 시작하고, 정정된 segment 결과를 외부에서 합한다. 최신 SEC60 RTL에 새 normalization 또는 L scheduling이 이미 구현되었다는 뜻은 아니다.

원문: https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/source_code/pim_reliability/baseline/src/kernel.cpp

누적 ACC를 계속 유지한 채 중간에 읽기만 하는 방식과, 이 자료의 독립적인 부분합 검사는 구분해야 한다. 본 증명은 각 구간에서 초기값 0 또는 정확히 제거한 알려진 초기값을 전제로 한다.

## 4개 lane에 들어가는 이유

한 검사 구간 J에서

\[
t_i=\sum_{j\in J}W_{i,j}x_j,\qquad y_i=S_i t_i
\]

로 쓸 수 있다고 하자. 첫 설명에서는 S_i>0으로 둔다.

체크섬 입력에는 scale을 곱하지 않고 기존처럼

\[
R_{k,j}=\sum_i C_{k,i}W_{i,j}
\]

를 사용한다. 기존 계수표의 절댓값 합은 214와 220이다. 따라서 기존 bounds

\[
|R_{0,j}|\le27392,\qquad |R_{1,j}|\le28160
\]

가 유지된다. 각 R은 signed INT8 2개에 정확히 들어가므로 두 논리 체크섬에 필요한 physical MAC lanes는 여전히 4개이다.

Native data lanes는 원래대로 S_i를 적용한다. 단순 구현에서 checksum scale은 1이다. Checksum lanes도 알려진 다른 nonzero scale을 사용한다면, 각 physical checksum 출력을 해당 scale로 정규화하면 된다.

## Decoder와 전체 오류량 보장

받은 각 data output을 정수 나눗셈으로

\[
\hat y_i=S_i\hat t_i+r_i
\]

로 분해한다. Floor division 또는 일관된 truncation-to-zero 모두 가능하다. 정상 출력은 S_i의 정확한 배수이므로 quotient는 t_i이고 remainder는 0이다.

**하나의 physical output이 임의의 INT32 값으로 바뀌어도, 이 정규화는 최대 하나의 normalized output만 바꾼다.** 따라서 기존 exact SEC의 single-output 보장이 그대로 적용된다.

- Quotient가 바뀌면 기존 syndrome으로 위치와 quotient 오류량을 정확히 정정한다.
- Quotient는 같고 remainder만 달라졌으면, quotient는 이미 정상이다. 받은 값에서 remainder를 제거해 정상 scaled output을 복구한다.
- Checksum output만 바뀌면 정상 data는 그대로 유지한다.

예를 들어 S=12, 정상 t=100, 정상 y=1200이라고 하자.

| 받은 값 | Quotient / remainder | 처리 |
|---:|---|---|
| 1507 | 125 / 7 | Exact SEC가 125를 100으로 정정하고 1200을 복구 |
| 1207 | 100 / 7 | Syndrome은 0이지만 remainder를 제거해 1200을 복구 |

따라서 zero syndrome에서 원래 받은 scaled word를 무조건 그대로 반환하면 안 된다. Remainder-only 오류도 처리해야 한다. 정상 경로에서는 remainder가 모두 0임을 확인한 뒤 raw data를 그대로 전달할 수 있다. 일반적으로 scale을 다시 곱해야 하는 data row는 실제로 정정된 하나뿐이다.

이 보장은 bit flip 수나 오류량 e의 크기에 제한을 두지 않는다. 전체 64 physical outputs 중 하나가 임의로 손상되는 fault model에서 정확한 60개 data 결과를 보장한다. Checksum의 어느 limb가 틀렸는지까지 복구하는 보장은 아니다.

## 일반 divider 없이 구현하는 정확한 역변환

Scale을 S=2^v*u, u는 홀수로 분해한다. Odd u의 modulo 2^w 역수를 미리 저장해 두면

\[
\hat t=\operatorname{signed}_w\left[
((\hat y\mathbin{\mathrm{ashr}}v)\,u^{-1})\bmod2^w
\right]
\]

으로 정규화할 수 있다. 올바른 unscaled output t가 signed w 안에 들어가면 정상값은 정확히 t로 복구된다. 정상 scaling 자체가 overflow하지 않는 기본 조건은 유지한다.

이 modulo는 finite-field checksum으로 오류량을 잘라내는 용도가 아니다. 정상 scaled word에 대한 정확한 역변환이다. 임의 corrupted word가 같은 normalized t로 매핑되어도, 마지막에 S*t를 재구성하면 원래 scaled word를 복원한다. 한 word의 오류가 여러 normalized words로 퍼지지 않는다는 SEC 증명이 그대로 적용된다.

기본 constant-scale checkpoint에서 모든 physical lane의 정상 unscaled output은 [-16256L,16384L] 안에 있다. 다음 폭이면 충분하다.

| L | 정규화 폭 w | 충분한 signed syndrome 폭 w+9 |
|---:|---:|---:|
| 8 | 19 | 28 |
| 16 | 20 | 29 |
| 32 | 21 | 30 |
| 64 | 22 | 31 |
| 128 | 23 | 32 |
| 256 | 24 | 33 |
| 512 | 25 | 34 |

Syndrome 폭은 (220+257)*2^(w-1) bound로 계산했다. 위치 비교용 cross product 등 모든 intermediate의 폭이 이와 같다는 뜻은 아니다. 합성 또는 PPA 이득은 아직 검증하지 않았다. GCD 확장으로 normalized weight 범위가 커진 경우에는 별도의 정상 범위로 w를 다시 정해야 한다.

좁은 w를 쓰면 정상 경로에서도 data를 S*t로 재구성하거나 원본과 비교해야 한다. w=32-v의 full-width variant는 quotient가 같은 오류가 low v bits에만 생기므로, 그 bits를 지운 후 정상 raw data를 전달하고 SEC가 고친 한 행만 재곱셈할 수 있다. 두 방식의 면적/처리량 우열은 아직 측정하지 않았다.

## Scale 0 처리

S_i=0이면 정상 scaled output은 항상 0이다. 이 행은 해당 구간의 checksum 전처리에서도 W_i를 0으로 취급하고 normalized data value도 0으로 고정한다. 단순히 decoder에서만 0을 넣고 checksum에는 원래 W_i를 남겨 두면 관계가 깨진다.

Checksum scale 자체는 정보가 사라지지 않도록 nonzero로 설정해야 한다. Zero-scale data output에서 관측값이 0이 아니면 오류 표시를 남기고 정상값 0을 반환한다.

## L을 얼마나 길게 할 수 있는가

기본형은 각 행의 scale이 유지되는 block 경계에 맞춰 검사한다. Scale 값은 행마다 달라도 되며, 여러 행의 scale-change 경계를 함께 고려해야 한다.

| 검사 길이 L, scalar terms | LdMAC 수 | K=4096의 구간 수 |
|---:|---:|---:|
| 8 | 1 | 512 |
| 16 | 2 | 256 |
| 32 | 4 | 128 |
| 64 | 8 | 64 |
| 128 | 16 | 32 |
| 256 | 32 | 16 |
| 512 | 64 | 8 |

표의 각 L은 scale가 그 구간에서 일정하거나, 다음 공약수 확장 조건을 만족해야 사용할 수 있다. Scale가 매 8항마다 독립적으로 바뀐다면 기본형에서는 L=8이 필요하다.

Signed W8A8와 raw UINT8 scale의 전체 범위에서는

\[
512\cdot128^2\cdot255=2139095040<2^{31}
\]

이므로 L<=512이면 zero-initialized 정상 physical accumulators가 overflow하지 않는다. 실제 입력 범위가 더 좁으면 더 긴 구간도 별도 증명할 수 있다. 총 GEMV 결과를 외부에서 합칠 때는 충분한 폭과 신뢰성을 갖춰야 한다.

## 계수 최적화로 L을 더 늘리는 확장

Scale이 구간 안에서 바뀌어도

\[
S_{i,b}=g_i H_b v_{i,b}
\]

로 정확하게 분해할 수 있다. g_i는 row별 고정 인수, H_b는 같은 block에서 모든 행이 공유하는 인수, v는 남은 정수 비율이다.

- Data output을 g_i로 정규화한다.
- Checksum 입력은 R=C(vW)로 만든다.
- Checksum MAC은 native scale H_b를 적용한다.
- 모든 실제 R 원소가 [-32896,32639]에 들어가는지 전처리에서 정확히 검사한다.

성공하면 같은 4개 lanes와 exact SEC 보장을 유지하며 여러 scale blocks를 한 L 구간으로 묶을 수 있다. 입력을 손실 양자화해서 억지로 맞추면 안 된다.

구체적으로 18개 행의 두 연속 scale이 (30,60), 나머지 42개 행의 scale이 일정한 경우를 검증했다. 앞의 18개 행은 g=30, 남은 비율 v=(1,2)이다. 이 18개 행에 다음 9개 anchor의 양/음 계수쌍을 배치한다.

```text
(1,1), (1,2), (1,3), (2,1), (2,3),
(3,1), (3,2), (4,1), (4,3)
```

그러면 worst-case weighted coefficient sums가 256과 254가 되어, 모든 INT8 W에 대해 R0는 [-32768,32512], R1은 [-32385,32385]에 들어간다. Scale-change boundary를 넘는 구간도 4-lane exact 표현이 가능하다.

모든 행의 scale profile이 S_i,b=g_i H_b처럼 공통 비율을 가지면 v=1이므로 기존 계수표를 그대로 사용할 수 있다. 일반 경우에는 공약수 선택과 coefficient-to-row assignment를 최적화하고 실제 R packing을 인증한다. Row-first GCD가 전역 최적이라는 주장은 하지 않는다. 예제, 정리와 검증은 exact/gcd_normalization_proof.md에 있다.

## 비용과 적용 범위

- PIM MAC 횟수와 checksum physical lanes는 증가하지 않는다. 새 checksum replay도 없다.
- 출력 capture, reset, 검증, 외부 누산 빈도는 증가한다. K=4096,L=8이면 60개 data 행마다 512번 검사한다.
- Decoder에는 알려진 scale에 대한 정확한 정규화가 추가된다. Scale=1은 배선, 2의 거듭제곱은 shift로 처리할 수 있다. 일반 scale은 ROM의 inverse와 low-word multiply로 처리할 수 있으며 비용을 평가해야 한다.
- 정규화한 corrupted quotient도 signed INT32이므로 기존 계수표 기준 signed41 syndrome 폭을 유지할 수 있다. 이전 folded-scale exact3+mod1 제안의 signed49 요구와 구성이 다르다.
- 정상 scale 연산이 반올림, saturation, 정보 손실을 포함하면 이 정리는 그대로 성립하지 않는다.
- 정상 scale metadata, encoder/decoder는 신뢰한다. 하나의 shared fault가 여러 출력을 바꾸면 single-output model 밖이다.
- 현재 계산은 수학 및 기능 검증이다. RTL/PPA, command-level timing, 실제 모델의 scale trace 실험은 아직 수행하지 않았다.

## Modulo와 범위 검사를 유지하는 대안

정규화를 사용하지 않는 구성도 분석했다. Exact checksum 3 lanes + mod239 checksum 1 lane에 L별 정상 출력 범위 검사를 결합한다.

정상 범위는 [-4145280L,4177920L]이다. 범위 밖으로 튄 출력이 하나이면 위치가 이미 정해지므로, 239의 배수 오류도 exact syndrome으로 정정할 수 있다. 모호한 경우는 오류값이 정상 범위 안에 남으면서 e가 239의 배수인 경우로 줄어든다.

잘못된 값이 다른 INT32 값들에서 균등하게 선택된다는 모델에서, 정정률 하한은

\[
1-\frac{\lfloor8323200L/239\rfloor}{2^{32}-1}
\]

이다. L=8이면 99.9935133%, L=64이면 99.9481066%이다. 실제 물리적 bit fault 정정률이 아니다. 특히 scale=239에서 생기는 weight/product bit 오류는 구조적으로 239의 배수가 될 수 있다. 따라서 이 확률을 기존 storage/MAC 오류 모델에 그대로 적용하면 안 된다.

이 대안은 정확한 scale 정규화가 가능한 경우보다 보장이 약하다. 전체 physical 후보 제거 시 checksum-limb fault 가설도 함께 검토해야 한다.

## 검증 결과와 재현

현재 계수표와 signed INT8 packing, 실제 정수 MAC, scale, normalization 및 SEC 복구를 연결한 기능 검증을 수행했다. 이 검증의 입력은 산술 경계 검사용 합성 데이터이며 실제 모델의 reliability Monte Carlo가 아니다.

- 주 검증: 49개 fixture, L=8..512, 총 2,078,758개 단일 physical-output 손상 사례에서 integer division, full-width inverse, narrow inverse 세 decoder가 모두 통과했다. 총 6,236,274 decoder evaluations이다.
- 모든 physical 위치, INT32 최소/최대, 임의 word 교체, one/two-bit flip, remainder-only 오류, zero-scale 행 및 checksum scale 변화 포함.
- 독립 구현: 47,360개 사례 통과.
- 공약수/계수 배치 확장: 21,221개 사례 통과.
- Full-width inverse의 독립 검증은 모든 255개 nonzero UINT8 scales에서 34,935개 정상 역변환, 1,045,755개 arbitrary-word identity, 140,288개 quotient-preserving repair를 통과했다.
- 전체 arbitrary32 보장은 함수 합성 및 exact SEC 증명에서 나오며, 이 테스트 수를 전체 32-bit 전수검사로 해석하지 않는다.

```text
node scale/verify_scale_normalized_exact.mjs
node modular/verify_normalization.mjs
node exact/verify_gcd_normalization.js
```

제공된 2026-03-17 LPDDR6-PIM 제안 초안의 p17 Table7, p20 Table8, p21, p37-38에서 block scale, W8A8의 B=8 예시, scale 적용 후 누산 및 output-register reset 경로를 확인했다. 이 문서는 PROPOSED/TBD 부분이 있으므로 최종 장치 동작을 확정하는 근거로 쓰지 않는다. 원본 문서는 재배포하지 않고 관련 설명만 scale/scale_normalized_exact_proof.md에 기록했다.
