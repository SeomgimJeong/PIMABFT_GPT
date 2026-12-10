# 과거 범용 입력 경계: p251/L8 최종 출력 정리

현재 목표는 [전체 입력·scale의 59+5 임의 INT32 정정](../../../../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md)이다. 아래 짧은 L/N-bit 결과는 과거 일반 정리와 반례이며 채택 권고가 아니다.


2026-11-15 KST. **조건부 수학적 증명 / 재현 산술 검증 DONE. 실제 W/S trace·RTL·PPA·물리 오류율 NOT_STARTED.**

모든 W/S를 3+1 CHECK limbs에 넣는 기존 generic 경로의 일반 경계만 유지했다.
입력 제한을 요구하는 DATA-byte 인증과 trace 선택 도구는 사용자 요청으로 삭제했다.

## 결과

**L8에서는 p251도 모든 physical 출력 위치의 최대 2-bit 반전을 정정하여 정상 DATA를 반환한다.**
이 결과에는 기존의 sound physical-range pruning이 필요하다. p251의 2-bit
syndrome 예외가 L8 정상 범위 안에 머물 수 없기 때문이다. 따라서 “p251은
2-bit 보장을 잃는다”는 기존 표현은 **syndrome만 사용하는 경우**로 한정해야 한다.

| 기준선 | p239 | p251 |
|---|---:|---:|
| CHECK physical lanes | 3 exact + 1 modular | 3 exact + 1 modular |
| L8 최종 physical 출력의 임의 2-bit 오류 | 보장 | **범위 검사로 보장** |
| L16 이상에서 같은 2-bit 보장을 일반화 | p 배수 예외 자체가 없음 | 일반화 불가; 아래 B8 반례 |
| L8 uniform wrong-DATA-word 정정 하한 | 99.9935133383% | 99.9938234454% |

마지막 행은 고정된 정상 DATA를 다른 INT32 word로 균등 교체하는 **별도 분포**의
하한이다. 실제 bit fault/weight fault 발생률이나 실측 정정률이 아니다. p251의 이점도
무조건적인 전체 설계 우위가 아니다. Scale251이 있으면 structured 오류가 남으며,
L8의 잦은 capture/reset/검사/외부 누산 비용은 여전히 필요하다.

## 가정과 complete physical hypothesis

60 DATA+4 CHECK, signed W8A8, 정확한 UINT8 정수 scale, zero-initialized L-term
부분합을 쓴다. CHECK는 scale을 folded weight에 포함하고 native scale1로 계산한다.
정상 overflow·rounding·saturation이 없고 metadata/decoder는 신뢰한다. 최대 하나의
physical 출력이 손상된다. 이번 bit 정리는 **최종 출력 word 또는 마지막 덧셈 이후의
ACC**에 대한 bit flip이다. Shared activation/control fault와 임의 시점의 중간 ACC
fault는 이 정리에서 자동으로 보호되지 않는다.

Physical CHECK를 `z0,z1,z2,z3`, radix를 256으로 두면

\[
s_E=\sum_i\widehat y_i-(z_0+256z_1+65536z_2),\qquad
s_P=(\sum_i(i+1)\widehat y_i-z_3)\bmod p.
\]

- DATA i 오류 e: `(s_E,s_P)=(e,(i+1)e mod p)`.
- Exact CHECK limb r 오류 δ: `(-256^r δ,0)`.
- Modular CHECK 오류: `s_E=0`; DATA는 그대로 정상이다.

DATA 후보뿐 아니라 세 exact CHECK 가설을 모두 검사한다. 각 후보가 요구하는
physical 값이 정상 범위/gcd 격자에 들어가야 하며, 나머지 physical 값도 모두
조건을 만족해야 한다. **모든 남은 가설의 DATA 결과가 같을 때만 반환한다.**
참값에 해당하는 가설은 단일 physical fault 가정에서 반드시 남으므로 오정정하지
않는다. `s_E=0` 조기 DATA 반환도 그 가정에서 안전하다. 이는 모든 CHECK 오류의
검출/복원 보장이 아니다.

정상 범위는

\[
I_L=[-4145280L,4177920L],\qquad
J_L=[-16256L,16384L]
\]

이며 후자는 각각의 physical CHECK에 적용한다. 유일한 범위 밖 physical 출력이
있으면 실제 고장 위치를 안다. DATA면 exact syndrome으로 복구하고 CHECK면
DATA를 보존한다. 이 순서를 생략하고 `s_P=0`을 CHECK-only로 분류하면 안 된다.

## p251 + L8 증명

`ord_251(2)=50`이고 bit 간격 `1≤d≤31`에서 `2^d=±1 mod251`의 유일한 해는
`d=25`, 부호는 −1이다. 따라서 p251의 배수가 되는 2-bit physical 차이는

\[
\delta=\pm2^k(2^{25}+1),\qquad k=0,\ldots,6
\]

뿐이다. 한 bit의 비영 차이는 p251의 배수가 아니다.

L8의 정상 DATA는 `[-33162240,33423360]`이다.

1. `k≤5`이면 두 bit 위치가 31보다 작아 signed32 부호가 바뀌지 않는다. 정상
   값 두 개가 같은 부호일 때 차이는 최대 33423360이다. 그러나 위 오류의 크기는
   최소 `33554433=2^25+1`이므로, 손상 word가 정상 범위에 있을 수 없다.
2. `k=6`이면 sign bit31이 포함된다. 오류 크기 `2^31+64`는 전체 범위 폭
   66585600보다 크므로 역시 범위를 벗어난다.

Exact CHECK에서는 p251과 256이 서로소이므로 `s_E`가 p 배수인지 여부는
physical δ가 p 배수인지와 같다. `J_8=[-130048,131072]`은 더 작아 같은 증명이
적용된다. 실제로 CHECK 범위에 대한 이 조건은 L512까지도 성립한다. Modular
CHECK fault는 exact syndrome이 0이어서 DATA를 바꾸지 않는다. 따라서 네 CHECK
위치까지 포함한 최종 출력 2-bit 보장이 성립한다.

이 증명은 모든 W/S와 x에 대한 universal interval만 사용한다. 실제 weight별
좁은 범위/gcd metadata는 추가 복원을 줄 수 있지만 이 보장에 필요하지 않다.

## 보존한 경계와 반례

모든 final-output 반례는 기존 decoder에 실제 INT8-encodable W/S를 넣어 DUE를
관찰했다. 임의의 가짜 metadata만 넣은 반례가 아니다.

| 대상 | 합법적인 fixture와 오류 | 결과 |
|---|---|---|
| p251, L8, 3 output bits | 모든 행 U=[5,1,0,…], S1, x=[1,0,…]; DATA5→256, bits0/2/8 | 60 DATA 가설; DUE |
| p251, L16, 2 output bits | 모든 행 U=[32385]×8+[32131]×7+[253], x0; DATA0→33554433, bits0/25 | 60 DATA 가설; DUE |
| p239, L8, one stored W bit | 모든 W1/S239, x=[1,0,…]; W1→3, e478 | DUE |
| p251, scale-induced ambiguity | 한 열 U=(251,−251,0,…), x0 또는 x1; received DATA=(251,0,…), CHECK 모두0 | 서로 다른 정상 입력의 단일 오류 설명이 겹침 |

L16 fixture는 첫 B8 block이 W127/S255, 둘째가 일곱 W127와 한 W1/S253이다.
따라서 block 안에서 scale이 일정하다는 조건도 만족한다. 마지막 행의 구분 불가는
decoder가 W/S metadata와 출력을 쓰고 실제 x를 추가 검산하지 않는 경우에 한정한다.

**중간 ACC timing은 별도다.** 독립 리뷰는 L8/S251에서 초기 0 accumulator의
bits0/25를 바꾼 뒤 나머지 scalar 덧셈을 진행하면 정상 −3212800이 30341633이 되고
DUE가 되는 예도 보존했다. 최종 두 word는 8 bits가 다르다. 이 경우 최종 부호가
달라져 위 증명의 부호 보존 전제를 적용할 수 없다. L8은 한 LdMAC이므로 실제 장치에
그런 내부 fault site가 있는지는 확인되지 않았다. 이 반례를 native LP 동작 증거로
해석하지 않는다. p239의 syndrome-only 2-bit 오류량 보장은 이 추가 range 전제에
의존하지 않는다.

## One-limb family의 제한적 전수 비교

독립 구현은 unweighted exact sum + `p≤256`인 한 modular CHECK, 60 DATA라는
**syndrome-only family**도 감사했다. 고정 오류 e에서 서로 다른 `c_i e mod p`의
최대 수는 `q_e=p/gcd(p,e)`다. 모든 p=2..256마다 최대 3-bit 오류 중 `q_e<60`인
witness를 찾고 실제 signed32 word pair로 검증했다. 따라서 이 family의 어떤
coefficient 배치도 **두 syndrome만으로** 임의 3-bit 위치를 전부 구분할 수 없다.
Range/실제 input 정보/다른 exact 계수/packing 인증을 쓰는 전체 설계의 불가능성은 아니다.

계수1..60에서 syndrome-only 2-bit를 보장하는 modulus는 36개이며, 가장 큰 것은
composite249이다. 하지만 249=3·83에서 e83은 세 syndrome 위치값만 남기므로
arbitrary-word alias 주기는 249가 아닌 83이다. 단순히 큰 modulus라는 이유로
p239보다 좋다고 할 수 없다. 최대 eligible prime은 p239이며, p251은 이번 L8
range 증명으로 보완한다. 전역 최적 설계를 주장하지 않는다.

## 재현 근거와 현재 상태

기존 계산은 정리 이전 commit 65c5cb37cc03f0415fca35d7b1670bcada804659에서 실행·기록된 산술 근거다.
입력 선별 기능이 섞여 있던 인증기와 관련 결과 묶음은 이번 요청으로 제거했다.
일반 exact3+modulo 참조 구현은 [현재 유지한 코드](../../../../10_workspace/active/checksum_lane_research/scripts/heterogeneous_scale_hybrid.py)에 있다.
실제 하드웨어/RTL/PPA 및 전체 입력의 긴-L arbitrary-word 정정은 아직 완료되지 않았다.
