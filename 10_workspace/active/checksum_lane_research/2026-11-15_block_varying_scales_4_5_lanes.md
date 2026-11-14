# 한 Y 안에서 UINT8 scale이 달라지는 경우의 4·5 CHECK lane 연구

2026-11-15 Asia/Seoul. **PROPOSED / 조건부 수학적 증명과 산술 검증 DONE / RTL·PPA·실제 모델 trace NOT_STARTED.**

사용자의 수정 조건을 적용한다. Scale은 출력 Y마다 하나인 상수가 아니라, 한 Y를 구성하는 weight block별 부분합마다 다를 수 있다.

\[
u_{i,b}=\sum_{j\in b}W_{ij}x_j,\qquad
Y_i=\sum_b S_{i,b}u_{i,b},\quad S_{i,b}\in\{0,\ldots,255\}.
\]

W와 x는 signed INT8, scale은 정확한 UINT8 정수 곱이다. 가장 강한 산술 모델로 S가 매 weight마다 바뀌는 경우도 시험한다. 실제 장치가 그 scale granularity를 지원한다는 뜻은 아니다. 64개 총 physical lanes를 유지하면 4 CHECK는 60 DATA, 5 CHECK는 59 DATA이다.

이번 기록은 앞선 [modulo·scale 연구](2026-11-15_modulo_uint8_scale_4_5_lanes.md)의 후속이다. 기존의 “구간 안에서 행별 상수 scale” 정리는 유지되지만, 여러 scale이 섞인 최종 Y에 단일 역원을 적용하는 방식으로 확대하지 않는다.

## 1. 현재 결론과 구성 선택

| 구성 | CHECK lanes | 한 Y 내 scale 변화 | 보장과 조건 |
|---|---:|---|---|
| Scale 경계 checkpoint + 행별 정규화 + exact2+2 | 4 | 구간 밖에서 허용 | 구간 내 scale 상수, 단일 DATA 출력 전체 정정 |
| g_i H_b T_i,b 인수분해 + exact2+2 | 4 | 구간 안에서 허용 | residual CHECK 입력과 ACC 범위를 인증하면 전체 정정 |
| 실제 scaled weight의 부호 최적화 + exact2+mod63157(2) | 4 | 임의 변화 허용 | 실제 R가 2 limbs에 들어가는 certificate 필요. 63157 배수 이외 오류 정정, 임의 5bit flip 보장 |
| 정확한 scaled 합3 + mod239/251(1) | 4 | 임의 변화 허용 | 모든 W/S에서 입력 packing 가능. modulus 배수는 후보 검사로 일부 정정 |
| 실제 scaled weight의 부호 최적화 + exact3+exact2 | 5 | 임의 변화 허용 | 두 R의 3+2-limb certificate가 있으면 단일 출력 전체 정정 |
| 정확한 scaled 합3 + mod63157(2) | 5 | 임의 변화 허용 | 모든 W/S에서 packing 가능. 63157 배수 이외 오류 정정, 임의 5bit flip 보장 |
| residual 합 예산 ≤257인 exact3+exact2 | 5 | 임의 residual 변화 허용 | 인수분해 이후의 잔여 scale 합 조건이면 모든 INT8 W에서 전체 정정 |
| CHECK limb별 native scale을 이용한 exact2+2 | 4 | 임의 변화 허용 | 블록 전체의 정수 표현 certificate 필요. 일반 성공률 미검증 |

주 경로는 추가 PIM MAC pass, replay 또는 retry를 사용하지 않는다. 사전 CHECK 생성·계수 검색, decoder 계산, 짧은 checkpoint의 전송·reset·외부 누산 비용은 따로 존재한다.

공통 가정은 정상 overflow·rounding·saturation이 없는 정수 연산, 신뢰할 수 있는 사전 CHECK와 metadata/decoder, checkpoint에서 최대 하나의 physical 출력 손상이다. 하나의 shared activation·제어 오류가 여러 DATA를 동시에 바꾸는 경우는 이 SEC 보장 밖이다. CHECK만 손상되면 DATA 보존을 보장하며 모든 CHECK limb의 원래 값까지 복원하거나 모든 CHECK 오류를 검출한다는 주장은 하지 않는다.

## 2. 핵심 대안 A — 부호를 최적화한 4-lane exact2 + mod63157(2)

유효 weight를 U_ij=S_i,b(j)W_ij로 놓는다. 각 DATA 행에 epsilon_i∈{−1,+1}를 배정하고 **checkpoint 전체에서 고정**한다. 위치 계수 t_i는 ±1,…,±30의 60개 서로 다른 값이다.

\[
R_{E,j}=\sum_i\epsilon_i U_{ij},\qquad
R_{P,j}=\operatorname{bal}_{63157}\left(\sum_i t_i\epsilon_i U_{ij}\right).
\]

모든 j에 대해 R_E,j가 [-32896,32639]에 들어가도록 epsilon을 offline 탐색한다. 성공하면 정확한 합에 2개 signed INT8 limbs가 필요하다. R_P의 centered 범위 [-31578,31578]도 2개에 들어간다. 총 4 CHECK lanes이다. CHECK는 scale=1로 계산한다.

\[
s_E=\sum_i\epsilon_i\widehat Y_i-Z_E,\qquad
s_P=\left(\sum_i t_i\epsilon_i\widehat Y_i-Z_P\right)\bmod63157.
\]

i의 오류가 e라면

\[
s_E=\epsilon_i e,\qquad s_P=t_i s_E\bmod63157.
\]

각 t_i와 두 t의 차이는 137과 461 모두의 배수가 아니므로 63157=137·461에서 unit이다. 따라서 s_E가 modulus의 배수가 아니기만 하면 유일한 t_i를 찾을 수 있다. s_E 자체의 modular inverse가 존재할 필요는 없다. 위치를 찾은 후 e=epsilon_i s_E로 정확한 정수 오류량을 복원한다.

**Scale이 여러 개 섞인 Y를 나눌 필요가 없다.** Scale은 이미 U에 포함되며, decoder는 부호가 붙은 합과 작은 위치 계수만 사용한다. 실제 weight와 scale이 바뀌면 certificate를 다시 계산해야 한다.

이 구성은 모든 가능한 W/S에 무조건 성립하는 4-lane 부호표가 아니다. 실제 저장할 CHECK 값을 확인하여 범위 내에 들어가는 구간만 채택한다. 인증에 실패하면 L을 줄이거나 4-lane exact3+mod1을 선택한다. Heuristic 검색 실패는 수학적 불가능성 증명이 아니다.

63157의 비영 32-bit 차이 배수 중 최소 signed-binary weight가 6이라는 앞선 전수 산술 확인을 재사용한다. 따라서 인증된 구간에서는 한 DATA 출력의 임의 5개 bit flip까지 정정한다. 예외 오류량의 한 예는 189471=3·63157=2^18−2^16−2^13+2^10+2^5−1이다.

독립 구현에서 매-weight scale과 B8 scale 각각 L8 및 L16은 4/4 fixture가 인증됐고, L32 및 L64는 각각 0/4였다. 검색은 fixture당 8 restarts×1600 proposals이며 실패는 불가능성 증명이 아니다. 16개 성공 certificate에서 80,832개의 physical 출력 손상과 선택된 weight 좌표의 INT8 전체 256값 치환 245,760건을 검증했다. 출력 손상 중 65,472건은 1~5bit 반전이다. 의도적으로 주입한 DATA의 modulus 배수 1,920건과 CHECK 모호성 64건은 DUE로 처리했다. 63157 양수 배수 68,004개의 NAF 최소 weight=6도 이 구현에서 독립 확인했다.

## 3. 핵심 대안 B — 부호 최적화로 5-lane 완전 정수 SEC

59 DATA에 t_i=+1,−1,…,+29,−29,+30을 쓰고

\[
R_{N,j}=\sum_i\epsilon_iU_{ij},\qquad
R_{W,j}=\sum_i t_i\epsilon_iU_{ij}
\]

를 둘 다 정확하게 저장한다.

\[
R_N\in[-32896,32639],\qquad R_W\in[-8421504,8355711]
\]

를 모든 열에서 인증하면 각각 2개와 3개의 signed INT8 조각으로 계산한다. Scale의 행별·블록별 분리 가능성과 무관하게 성립한다.

단일 DATA 손상의 syndrome은 (s_W,s_N)=(t_i epsilon_i e,epsilon_i e)이다. t_i가 서로 다르고 0이 아니므로 CHECK 축 오류와 구별된다. s_W=t_i s_N을 만족하는 위치를 찾고 e=epsilon_i s_N을 뺀다. **Modulo 배수 예외가 없으며, 인증된 구간에서는 임의 INT32 출력 교체 전체를 정정한다.**

부호만 바꾸므로 추가 DATA dot product나 PIM pass는 없다. Metadata는 구간당 59개의 부호와 구간 경계이며, t_i 순서는 고정할 수 있다. 실제 decoding 폭, metadata 보호, CHECK scale=1 설정과 전송 스케줄은 구현 과제다.

합성 실험에서 signed INT8 W와 UINT8 S를 독립 균등 생성했다. 각 L·scale granularity마다 8개 fixture를 사용했다.

| Scale granularity | L8 | L16 | L32 | L64 |
|---|---:|---:|---:|---:|
| 매 weight마다 독립 | 8/8 인증 | 8/8 인증 | 0/8 | 0/8 |
| 8항 block마다 독립 | 8/8 인증 | 8/8 인증 | 0/8 | 0/8 |

epsilon=+1 고정 baseline은 모든 칸에서 0/8이었다. 초기 검색은 16 restarts×2500 proposals다. 매-weight scale L32에 96×10000 추가 탐색도 수행했으나 8개 모두 인증하지 못했다. 이 숫자는 실제 모델에서의 성공률이 아니며, L32의 불가능성을 뜻하지 않는다.

32개 성공 certificate에서 실제 5개의 INT8 CHECK MAC 출력을 만들고, 59 DATA+5 CHECK 전 위치의 32 bit flip·INT32 양끝·0·임의 교체를 시험했다. 총 **73,726개** 주입에서 DATA를 정확히 반환했다. 모든 가능한 signed INT8 activation에 대한 DATA/CHECK 정상 출력 min/max도 계산해 ACC32 범위를 확인했다.

## 4. 추가 소스의 인수분해 대안 통합과 계수 개선

신규 소스의 일반형은

\[
S_{i,b}=g_i H_b T_{i,b}.
\]

g_i는 해당 검사 구간에서 행별 상수, H_b는 block 공통 scale, T는 나머지 정수 scale이다.

\[
Y_i=g_iV_i,\quad
V_i=\sum_bH_b\sum_{j\in b}T_{i,b}W_{ij}x_j,\quad
R_{k,j}=\sum_i c_{k,i}T_{i,b(j)}W_{ij}.
\]

DATA를 g_i로 정규화하고, CHECK의 native scale을 H_b로 두면 Z_k=Σ_i c_ki V_i가 된다. **H_b가 변하는 CHECK 합을 하나의 H로 나누지 않는다.**

T=1인 분리형 S_i,b=g_iH_b에서는 여러 block을 합쳐도 기존 4 CHECK lanes의 입력 폭이 유지된다. 실제 코드에서 S_i,b=(i+1)·[1,2,3,2,…]_b, block당 64항인 예제는 모든 60행의 scale이 다르고 각 Y 안에서도 scale이 변하면서, 정상 ACC32 최악값 기준으로 17개 block, **L1088**까지 인증됐다. 이는 scale이 작은 특정 trace의 결과다. 모든 S≤255에 대한 보수적인 L512 조건을 일반적으로 늘린 주장이 아니다.

기존 소스의 “18개 행 residual이 1→2” 예제를 재현했다. paired coefficient 합 208/206 구성으로 바꾸고 작은 계수를 변화행에 배치하면 **22개 행**까지 늘릴 수 있다.

\[
R_0\in[-32768,32512],\quad R_1\in[-32385,32385].
\]

60개의 서로 다른 nonzero primitive 방향, 두 정수 CHECK, 모든 signed INT8 W를 보장하는 해당 residual 1/2 설계군에서는 23개 변화행의 최소 좌표 비용이 412+103=515다. 두 2-limb CHECK의 폭 예산은 2 floor(65535/255)=514이므로 22가 한계다. 실제 W의 상쇄를 이용하는 값별 인증에는 이 상한을 적용하지 않는다.

5 CHECK를 허용하면 더 간단한 모든-W 충분조건도 있다. c_N,i=1, c_W,i=i+1로 두고 매 block에서

\[
\sum_i T_{i,b}\le257
\]

이면 좁은 CHECK가 정확히 2 limbs에 들어간다. DATA 60개까지 잡아도 넓은 CHECK는 [-1973760,1958340]로 3 limbs에 들어간다. 실제 59 DATA+5 CHECK에도 성립한다. 특히 각 residual이 독립적으로 0..4라면 충분하다. 단일 출력 전체 정정이며 modulo 예외가 없다.

Row gcd 다음 block gcd를 추출하는 현재 구현은 유효한 certificate를 만들지만 전역 최적 factorization은 아니다. source의 [[1,128],[8,8]] 예처럼 H 선택을 공동 최적화할 여지가 있다. 인수분해 후에는 H·T가 남은 normalized 범위로 accumulator/decoder 폭을 다시 계산해야 한다. 상수 scale 구간의 19/22/25-bit 표를 그대로 재사용하지 않는다.

## 5. CHECK 자체의 scale을 표현 공간으로 사용하는 대안

각 논리 CHECK를

\[
R_j=a_b\ell_j+256b_bh_j,\quad \ell_j,h_j\in[-128,127],\quad a_b,b_b\in[1,255]
\]

로 표현할 수 있으면 두 physical CHECK의 native scales를 각각 a_b,b_b로 설정한다. CHECK 출력 Z_lo+256Z_hi는 정확히 Σ_j R_j x_j다. DATA 출력의 quotient 정규화도 필요하지 않다.

구현한 certifier는 gcd와 정수 구간 교집합으로 각 R_j의 해를 구하고, block 전체를 만족하는 65,025개 scale 쌍을 탐색한다. 10,000개 생성 해와 3,200개 독립 membership 사례를 통과했다.

표현의 최대 크기는 약 840만으로 커지지만, 고정 scale 쌍당 가능한 정수는 최대 65,536개다. 같은 block의 모든 R_j를 같은 scale 쌍으로 표현해야 한다. 따라서 진폭 범위 안이라는 이유만으로 성공이라고 할 수 없다. 현재 실제 trace에서 성공률을 평가하지 않았으며 일반 구조를 모두 담는 대안으로 확정하지 않는다.

## 6. 모든 W/S에 입력 packing을 보장하는 modulo 기준선

인증이 필요 없는 기준선은 정확한 scaled 합을 3 limbs에 두는 방식이다.

\[
R_{0,j}=\sum_iU_{ij},\quad
R_{1,j}=\operatorname{rep}_p\left(\sum_i(i+1)U_{ij}\right).
\]

4 CHECK에서는 p239 또는 p251을 한 limb에, 5 CHECK에서는 p63157을 두 limbs에 넣는다. s0=e, s1=(i+1)e mod p이며 e의 크기 자체는 exact syndrome에 남는다. 작은 p는 오류 크기의 상한이 아니라 **오류 위치를 구분할 때 생기는 별칭 주기**다.

p63157은 어떤 UINT8 scale에도 단일 weight byte 손상을 안전하게 처리한다. 오류가 한 weight에만 생기면 e=ΔW·x·S이고 |ΔW|≤255, |x|≤128, S≤255이다. 63157의 소인수 461은 비영인 각 인수 어느 것도 나누지 못하므로 63157은 e를 나누지 못한다. 이 증명은 scale이 다른 block에 얼마든지 섞여 있어도 유지된다. 단일 product bit flip 뒤 scale 곱도 같은 이유로 보호된다. 정수 산술과 한 DATA 출력으로의 오류 격리가 조건이다.

반면 scale byte 자체가 바뀌면 e=ΔS·u_block이다. u_block=63157인 4개 INT8 곱의 실제 예가 있어 배수 예외가 남는다. 임의 product word 교체도 전부 보호한다고 주장하지 않는다.

p239에서는 S=239인 block의 비영 내부 오류 e=Sδ가 전부 위치 체크섬에서 사라질 수 있다. p251/S251도 같다. 따라서 1/p를 모든 물리 오류의 정정 실패 확률로 사용하면 안 된다.

사전 scale 목록에서 나타나지 않는 128<p≤251 소수를 선택하면 단일 weight/product bit 오류 e=±2^k x S를 보호할 수 있다. 후보 소수는 23개다. 전체 checkpoint의 scale 목록에 모두 나타날 수 있으므로 항상 선택할 수 있는 것은 아니다. 임의 weight byte의 ΔW=p에는 이 보장이 없다. 기본 ACC two-bit 보장을 유지하려면 239처럼 2^d≠±1 mod p(1≤d≤31)도 확인한다.

p65521은 2 limbs에 들어가는 대안이다. 다만 centered residue의 양 끝은 signed two-limb 상한을 넘으므로 rep(R)=−32896+((R+32896) mod65521)를 써야 한다. 모든 weight byte 오류 보장은 같지만 임의 ACC bit flip 보장은 2개로 낮아진다. 16→65537은 3bit 반전이며 오류량이 65521이다. 일반 ACC bit 보호에는 63157을 우선한다.

## 7. L 분할과 안전한 후보 제거

L은 scalar inner-product term 수다. 기존 소스의 8 products/LdMAC 모델에서 L8은 한 LdMAC, L16은 두 번이다. Scale block이 B8이며 행마다 다른 S라도 각 block 직후 정규화하면 exact4 전체 정정이 가능하다. Scale 경계가 다른 행에서는 경계의 합집합을 사용한다. L1은 추상 산술 모델의 선택이며, 현재 8항 instruction 내부를 비용 없이 자를 수 있다는 뜻은 아니다.

**L을 줄이는 것 자체는 R_j=Σ_i c_i S_i,b(j)W_ij의 순간 폭을 줄이지 않는다.** 다음 세 가지를 개선한다.

- Scale 경계를 넘지 않아 정규화가 가능해진다.
- 하나의 부호·계수표가 만족시켜야 할 j의 개수가 줄어, offline packing certificate를 찾기 쉬워진다.
- 정상 DATA 출력 범위가 좁아져 modulo 배수 오류의 후보를 더 제거할 수 있다.

L항의 모든-W/S 정상 범위는 [-4145280L,4177920L]이고 폭은 8323200L이다. 실제 U를 알면 각 행별로 더 좁은 min/max와 gcd 격자를 사전 계산할 수 있다. 단일 DATA 후보에서는 나머지 DATA가 모두 이 조건에 맞고, 해당 후보를 복구한 값도 맞아야 한다.

Exact CHECK 오류 가설 역시 남겨야 한다. 3-limb CHECK의 r번째 limb가 잘못됐다면 true Z_r=observed Z_r+s0/256^r이며, 정수 나눗셈·ACC32·해당 physical CHECK의 정상 범위/gcd 조건을 만족해야 한다. **남은 모든 가설이 같은 DATA 결과를 내는 경우에만 반환한다.** DATA 후보 하나만 세고 CHECK 후보를 무시하면 오정정할 수 있다.

새 참조 구현은 physical CHECK 범위까지 검사한다. 32개의 variable-scale GEMV fixture에서 75,776개의 단일 physical 출력 교체를 검증했고, 반환한 DATA의 오정정은 없었다. 고의로 modulus 배수 오류를 포함했으므로 DUE 건수를 물리적 실패율로 해석하지 않는다. 일부 CHECK 가설이 제거되어 기존 보수적인 pruning보다 추가 복원되는 사례도 보존했다.

Uniform wrong-INT32 replacement라는 **별도 분포**에서만 아래의 기존 하한을 사용할 수 있다.

\[
P(\text{정상 DATA 반환})\ge1-\frac{\lfloor8323200L/p\rfloor}{2^{32}-1}.
\]

| L | 4 lanes, p239 | 4 lanes, p251 | 5 lanes, p63157 |
|---:|---:|---:|---:|
| 8 | 99.9935133% | 99.9938234% | 99.9999755% |
| 16 | 99.9870267% | 99.9876469% | 99.9999509% |
| 64 | 99.9481066% | 99.9505875% | 99.9998036% |
| 512 | 99.5848524% | 99.6047001% | 99.9984290% |

이 표는 fixed positive exact-sum 구성의 DATA word 교체 하한이며, bit-flip/저장 weight/scale 오류의 발생 확률 또는 모든 CHECK 오류 검출률이 아니다. 부호가 섞인 exact2 hybrid에 같은 식을 별도 증명 없이 옮기지 않는다.

K4096, 매 검사 64개 32-bit 출력을 반환한다면 L512는 8회·2KiB, L64는 64회·16KiB, L16은 256회·64KiB, L8은 512회·128KiB다. 동일한 총 MAC 연산량이어도 전송·capture/reset·외부 누산·decoder 호출은 크게 늘 수 있다. 실제 timing/PPA는 미측정이다. 교정된 부분합은 충분히 넓고 신뢰할 수 있는 외부 accumulator에 더한다.

## 8. 한계와 채택하지 않은 일반화

여러 scale을 합친 Y에서 단일 역원으로 unscaled 합을 얻는 함수는 일반적으로 없다. Scales (2,3), partials (0,2)와 (3,0)은 모두 Y6을 만들지만 unscaled 합은 2와 3이다. 행 공약수 또는 block 분리가 없다면 앞선 정규화 정리를 사용할 수 없다.

모든 CHECK를 modulo로만 만드는 2+2 또는 2+2+1도 full ACC32 정정의 일반 해법이 아니다. 가능한 syndrome 그룹 크기가 M이고 두 DATA 열을 c_i,c_j라 할 때, (B+1)^2>M이면 a c_i+b c_j(0≤a,b≤B)에 충돌이 생긴다. 차이는 |u|,|v|≤B인 kernel이며 한 위치 오류를 숨기거나 두 위치의 단일 오류를 동일하게 만든다. 따라서 **syndrome만 사용하는 decoder**의 연속 전오류 보장에는 대략 B<sqrt(M)가 필요하다. 4-byte 저장 모듈러스에서는 약 2^16, 5-byte에서는 약 2^20이다. 출력 정상 범위·격자 등 side information을 사용하는 decoder 전체의 상한은 아니다. 정확한 checksum 출력은 operand 저장 폭보다 훨씬 넓어 이 modular-only 제한과 다르다.

임의 S를 접은 기존 max8 exact CHECK 두 개는 각각 3 limbs가 필요하다. 6 streams를 4/5 physical lanes에서 시간분할하면 계산 점유 하한은 1.5/1.2배이며, 고정 row/lane pass에서는 두 번 실행해야 한다. Scale 8 bitplanes는 최대 32 CHECK streams로 더 비싸다. 이는 추가 MAC 계산이므로 이번 no-replay 우선 경로로 채택하지 않는다.

## 9. 구현 후보의 우선순위

4-lane 고정 설계에서는 실제 block trace를 읽어 다음을 offline으로 선택하는 방안이 유력하다.

1. Scale 경계 또는 g/H/T 분리, 실제 R·ACC certificate로 exact4가 되는 구간을 찾는다.
2. 정규화 비용을 피하거나 공약수가 없는 구간에는 sign-balanced exact2+mod63157(2)를 시도한다.
3. L을 줄여도 certificate를 찾지 못하면 exact3+mod239/251(1)을 사용한다. Scale을 고려해 modulus를 선택하고 sound DATA/CHECK 후보 검사를 적용한다.

5-lane에서는 sign-balanced exact3+exact2 또는 residual 합 조건을 만족하면 full SEC를 쓰고, 실패한 구간에는 exact3+mod63157(2)를 선택한다.

부호표·modulus·mode를 checkpoint별로 바꿀 수 있는 decoder와 metadata 보호가 필요하다. 모드 결정은 사전 처리에서 끝내며 실패 후 재실행을 가정하지 않는다. 아직 실제 모델에서 선택 비율·최적 L·추가 저장량·decoder area·end-to-end latency는 정해지지 않았다. 다음 실측 입력은 실제 W 및 각 weight block의 정확한 UINT8 S 배열과 block 경계다.

## 10. 출처와 검증 범위

직접 확인한 새 GitHub 자료는 commit **695e86f8e2c8d0225e3d1f151bd06bba64d4d605**의 [scale 연구 인계 폴더](https://github.com/SeomgimJeong/PIMABFT_GPT/tree/695e86f8e2c8d0225e3d1f151bd06bba64d4d605/source_code/pim_sec60_scale_research)다. README/README_KO와 다음 7문서를 읽고 통합했다.

- exact/gcd_normalization_proof.md
- modular/README.md
- pruning/divider_free_normalization.md
- pruning/normalized_scale_exact.md
- pruning/range_pruning_bounds.md
- frontier/README.md
- scale/scale_normalized_exact_proof.md

원본 비공개 LPDDR6-PIM 초안은 이 작업 공간에서 직접 열지 못했다. 위 source가 확인한 draft 설명을 최종 hardware specification으로 인용하지 않는다. 사용자가 추가한 ChatGPT 프로젝트 원본 파일 전체의 최신 목록은 확인하지 못했으므로 “모든 새 프로젝트 첨부파일을 읽었다”고 주장하지 않는다. GitHub 자료에 없는 추가 대안은 파일명 확인 후 통합할 대상이다.

문헌상 checksum linearity와 residue arithmetic의 출발점은 [Huang–Abraham, Algorithm-Based Fault Tolerance for Matrix Operations](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2019/algo_hpc/articles-2019/abft.pdf)다. 최신 [SProbe preprint](https://arxiv.org/abs/2609.19743)는 큰 prime fields와 추가 verification kernel로 여러 오류를 진단하므로, 그 방식을 4/5 INT8 PIM CHECK lanes에 그대로 넣는 근거로 사용하지 않았다. 이 기록의 구체적 coefficient/scale certificate와 synthetic 결과는 자체 유도·실행 결과다.

이번 코드와 결과는 scripts/ 및 results/의 heterogeneous_scale_* 파일로 보존한다. Manifest에는 정확한 소스 hash, 결과 파일 및 게시 전 certificate 재검증을 기록한다. 유한 fault injection은 일반 증명의 보조 검증이며 32-bit 전체 공간 전수검사가 아니다.

