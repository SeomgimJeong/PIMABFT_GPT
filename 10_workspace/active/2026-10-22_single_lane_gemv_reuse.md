# 전체 PU 중 단일 MAC lane 영구 고장 — GEMV 크기·재사용·checksum 분석

- 날짜: 2026-10-22, Asia/Seoul.
- 기준: SeomgimJeong/PIMABFT_GPT / main, 읽기 head 8e6b04c6310f38bd14c63bc3a570ea9472017c8c.
- 사용자 저장 요청: “PU 전체 고장 말고 일단 lane 하나 고장으로 보고, 데이터 크기가 커서 Wx 연산에 각 MAC lane이 재활용되는 것도 모두 반영해. 이거 github에 올려줘. 그리고 W, x 크기에 따라서 어떻게 달라질 지 분석해서 알려줘.”
- **CONFIRMED — 이번 분석 범위:** 전체 PU 집합에서 물리 MAC lane 딱 하나의 영구 고장. 전체 GEMV 동안 위치를 고정하고 데이터·checksum·누산·재사용·복구의 해당 lane 방문을 모두 포함한다. PU 전체 고장을 이번 primary 분석에 추가하지 않는다.
- **조건부 수학 분석 / PROPOSED 구성:** 아래 최소 checksum 수는 명시한 배치와 임의 within-lane 값 오류 envelope, exact 산술 및 필요한 rank 조건에 대한 것이다. 특정 gate fault catalogue, native 실행, FP8/T/품질·성능 보장 또는 최종 채택 code가 아니다.
- 기존 W/R raw single-cell·weak-cell 재발 모델은 별도로 보존한다. simultaneous cell+MAC, 주소/selector/control, RowHammer를 추가하지 않는다. Shared x, metadata, 정상 제어 및 verifier 경계도 보존한다.

## 1. 표기와 용어

\[
W\in\mathcal D^{M\times K},\quad x\in\mathcal D^K,\quad y=Wx\in\mathcal D^M.
\]

- M: 최종 데이터 출력 개수, 즉 W의 행 수.
- K: 출력 하나의 내적 길이, 즉 W의 열 수이자 x의 길이.
- N: 이번 보호 범위에 실제로 포함한 bank 수. 서로 다른 제품의 chip 전체 bank 수가 같다는 가정이 아니다.
- P=N/2: PU 수.
- A: PU당 MAC lane 수. 첨부 LP6 Mobile 예시는4, Samsung HBM-PIM 예시는16.
- L=A P: 물리 lane 총수. LP6는2N, HBM은8N.
- G: 한 독립 checksum 그룹의 데이터 출력 수. M 전체와 구분한다.
- r: 한 그룹의 독립적인 스칼라 checksum 결과/추가 coefficient 행 수.
- r_total: GEMV 전체 그룹의 checksum 행 수 합. 물리 checksum lane 개수가 아니다.
- D: 현재 관찰 경계에서 서로 분리되는 출력 집합 수. 출력별 lane 분리가 성립하면D=L. 아래 HBM 내적 reference 매핑에서는D=P일 수 있다.

MAC unit은 여기서는 PU를 뜻한다. LP6의 MAC lane은 여러 곱을 합치는 내적·누산 경로이고, HBM SIMD lane은 스칼라 FP16 곱셈·덧셈 경로다. LP6 초안 §7.4의256/b 입력 “lane”과 §7.5의4개 MAC lane을 혼동하지 않는다. Table8의4×B 곱셈 항 수를 물리 곱셈기 수나 cycle당 처리량으로 단정하지 않는다.

## 2. 자료에서 확인한 구조와 분석용 매핑

### 자료에서 확인한 사실

- 첨부 LPDDR6-PIM 2026-03-17 제안 초안 §6.1, PDF p.13: 두 bank당 PU 하나.
- 같은 문서 §7.5, PDF pp.18–20: Mobile 예시는 PU당 독립 MAC lane·accumulator4개. W8A8 B8, W4A16 B16, W2A8 B32는 블록 연산 예시다. 최종 표준·물리 곱셈기 개수 확정 자료로 취급하지 않는다.
- Samsung 2023 tutorial pp.16–17: HBM PU당16-lane FP16 SIMD, multipliers16개와 adders16개.
- Samsung PIMSimulator의 아래 고정 revision에서 preloadGemv/computeGemv는 한 출력의 내적 성분을 SIMD vector로 처리한다. KernelTestCases.h의 expectAccuracy는 각 출력의 result_[i].fp16ReduceSum()을 사용한다. 물리 lane16개가 최종 출력16개라는 뜻이 아니다.
- AME-PIM은 conventional inner-product와 달리 scalar broadcast를 이용하는 outer-product 배치를 연구했다. 출력별 SIMD lane 분리 후보의 참고이며 PIEC의 선택·검증 결과는 아니다.

### LP6 분석 후보: 출력별 lane을 고정

0-based 출력 i를 \(\ell(i)=i\bmod L\)에 배정하고, 그 출력의 K 전체를 같은 lane에서 누산한다. 여러 bank/PU를 걸친 coefficient 배치, input/scale 정합과 commands는 native 확인이 남아 있다.

고장 lane \(\ell_f\)의 데이터 영향 집합은

\[
F_{\ell_f}^{data}=\{i: \ell(i)=\ell_f\}.
\]

한 번 발생한 동일 lane 결함은 이 집합의 모든 출력 계산에 계속 적용된다. 출력마다 독립 fault를 다시 추첨하지 않는다. 값과 fault mode에 따라 실제로는 일부가 mask될 수 있으나, 보장 분석은 집합 전체를 허용한다.

## 3. 두 종류의 재사용을 구분한다

### K 방향: 같은 출력의 누산을 반복

\[
y_i=\sum_{k=0}^{K-1}W_{ik}x_k.
\]

K가 커져 한 출력에 수천 번의 곱셈·누산이 필요해도, 완성된 동일 y_i를 한 번 검사한다면 최종 오류 좌표는 여전히1개다. 오류 크기·발생 기회·누산 오차는 커질 수 있으나 K를 최종 오류 symbol 수에 곱하지 않는다.

LP6 W8A8 B8을 예시로 쓰면 출력당 논리 블록 방문 수는 ceil(K/8)다. 이는 실제 command 수나 cycle latency를 측정한 값이 아니다.

### M 방향: 서로 다른 출력에 lane을 반복 사용

M개 데이터 출력을 L개 lane에 균등 배정하면 각 lane의 데이터 담당 수는

\[
n_\ell^{data}=\left\lfloor M/L\right\rfloor+
{\bf1}\{\ell<M\bmod L\},\quad
q_{data,max}=\lceil M/L\rceil.
\]

예: bank16개인 LP6는P8, L32다. M4096이면 데이터 출력만 기준으로 lane당128개다. K4096, B8이면 해당 lane은128개 출력 각각에서512개의 논리 내적 블록을 방문한다. 영구 결함은128개 출력 전체에 영향을 줄 수 있지만 최종 오류 좌표를128×512개라고 세지 않는다.

체크섬도 같은 lane에서 실행한다면 이 데이터 수에 실제 checksum 결과의 담당 수를 추가해야 한다.

## 4. 한 번에 M개 전체를 검사하는 경우: rank와 최소 개수

\[
R=CW,\quad z=Rx,\quad s=C\hat y-\hat z,\quad H=[C\mid-I].
\]

R은 정상 원본에서 사전 생성한다. 손상된 중간 데이터로 trusted reference를 다시 만들지 않는다.

F_l은 데이터와 checksum을 모두 포함해 lane l이 손상시킬 수 있는 결과 좌표 집합이다.

- **검출 전용:** 각 H_{F_l}이 full column rank여야 임의의 nonzero 해당-lane 오류를 놓치지 않는다.
- **알려진 erasure:** 동일 rank 조건으로 해당 위치의 오류값들을 푼다. 최초 진단·물리 ID·현재 mapping·validity/state 보호가 필요하다.
- **위치 미상 정정:** 서로 다른 두 가능한 lane 설명을 구분하기 위해 각 H_{F_l union F_j}가 full column rank여야 한다. 실제로 lane 두 개가 동시에 고장 났다는 가정이 아니다.

필요한 모든 열 집합이 독립인 exact code를 사용할 수 있으면 아래 count bounds가 달성 가능하다. 독립 checksum 행이 r개라는 사실만으로 이 조건이 성립하지는 않는다. 제한된 물리 오류 패턴은 이 envelope보다 싸게 구분될 수 있으나 별도 증명이 필요하다.

### A. 정상인 별도 checksum 경로라는 비교 조건

D개 데이터 owner에 M개 출력을 균등 배정하고 checks를 정상으로 가정하면:

\[
r_{detect}=r_{known}=\lceil M/D\rceil,
\]
\[
r_{unknown}=2\lfloor M/D\rfloor+\min(2,M\bmod D).
\]

두 번째 식은 가장 큰 두 데이터 집합 크기의 합이다. 특히 M이D의 배수이면2M/D다. 이는 checksum lane도 고장 후보인 전체-domain 구성의 결론이 아니며 정상 check 경로의 비용을 별도 지불해야 한다.

### B. 데이터와 checks가 같은 D개 owner를 재사용

실제 후보에서는 총 M+r개 결과를 같은 D개 owner에 균등하게 배치한다. 1개 owner의 부하와 가장 큰2개 owner의 합은 각각

\[
c_1=\lceil(M+r)/D\rceil,
\]
\[
c_1+c_2=
2\lfloor(M+r)/D\rfloor+\min(2,(M+r)\bmod D).
\]

D>=3에서 이를 만족시키는 최소 checksum 수는

\[
\boxed{r_{detect}=r_{known}=\left\lceil\frac{M}{D-1}\right\rceil},
\]
\[
\boxed{r_{unknown}=2\left\lceil\frac{M}{D-2}\right\rceil}.
\]

두 식은 서로 다른 운영 목표/구성의 최소치다. 검출 전용 코드를 켜고 정정도 보장한다고 해석하지 않는다.

간단한 하한 설명: erasure용 r개 식으로 owner별 결과가 최대r개이면 M+r<=Dr, 따라서 M<=(D-1)r다. 미상 정정에서 r=2h이면 모든 owner가 h개씩 맡을 수 있어 M<=(D-2)h다. r=2h+1인 경우도 가장 큰 두 owner 합을 제한하면 전체 결과는 Dh+1개 이하이므로 M<=(D-2)h이며, 바로 앞의2h개 식보다 이득이 없다. 균등 배치와 필요한 rank를 만족하는 코드는 이 하한에 맞출 수 있다.

이는 논리 checksum-only scalar count다. 전체-M에 아주 많은 식을 둔 실제 C의 계수 범위·정밀도·수치 conditioning·native decoding을 해결한 결과가 아니다.

## 5. 작은 그룹을 반복하는 구성은 lane 재사용을 없애는 것이 아니다

단일 lane 정정 후보에서 각 그룹을 데이터D-2개+checks2개로 구성하고, D개 결과를 서로 다른 owner에서 계산한다.

\[
J_{correct}=\left\lceil\frac{M}{D-2}\right\rceil,\quad
r_{per-group}=2,\quad
r_{total}=2J_{correct}.
\]

한 물리 lane은 J개 그룹 동안 계속 재사용되고, 영구 고장은 모든 그룹에 계속 주입된다. 다만 각 독립 그룹 안에서는 최대1개 결과만 손상시키므로 exact 단일-symbol 정정 조건을 유지한다. Check 두 개를 동일 물리 lane에서 순서대로 계산하면 이 조건을 깨뜨릴 수 있다. widened check의 limb/reconstruction까지 완전한 owner를 추적해야 한다.

검출 전용 또는 trusted known-lane erasure 후보는 데이터D-1개+check1개로 구성해 총 ceil(M/(D-1))개 check 행을 둔다. erasure에 필요한 최초 진단은 이 저장량에 포함되지 않은 별도 비용이다.

작은 그룹 방식과 전체-M 고차 코드는 위 조건에서 총 scalar check 행 수가 같을 수 있어도, decoder 복잡도·수치 안정성·검증 시점·buffer·tail/padding·명령 비용이 다르다. 작은 그룹의 두 식이 전체 tensor에 단 두 행만 저장된다는 뜻은 아니다.

### N16 비교 — checks도 고장 가능한 같은 자원에서 실행

아래는 이 문서의 count/rank 가정에 대한 산술이다. K는 이 표의 개수를 바꾸지 않는다.

| M | LP6 D32 검출 전용/known erasure 총수 | LP6 D32 unknown 정정 총수 | HBM 출력별 lane 분리 D128 검출/known 총수 | HBM D128 unknown 정정 총수 |
|---:|---:|---:|---:|---:|
| 64 | 3 | 6 | 1 | 2 |
| 256 | 9 | 18 | 3 | 6 |
| 1024 | 34 | 70 | 9 | 18 |
| 4096 | 133 | 274 | 33 | 66 |
| 16384 | 529 | 1094 | 130 | 262 |

M4096인 LP6에서는 데이터30개 그룹137개에 checks274개를 둔다. 마지막 그룹은 데이터16개이며 나머지 자리는 padding 또는 비활성화가 필요하다. 총 check-inclusive 행 수4370개, 물리32칸×137개 그룹의 슬롯4384개다. 체크섬을 넣기 전32개 lane에 데이터를 모두 나눈 배치의128회와 보호 배치의 방문 수를 구분한다. 특히 check lane2개를 고정 예약한30-data-lane 구성에서는 바쁜 data lane도 최대137개 데이터 출력을 계산하고, 각 check lane은137개 check 결과를 계산한다. 재사용은 전부 남아 있으며 그룹마다 최대1개 손상이라는 점으로 복구한다.

N을 늘리더라도 실제 하나의 codeword로 연결할 수 있는 bank/PU 집합과 공통 input/progress·관찰 경계가 필요하다. chip의 모든 lane 수를 비용 없이 분모에 넣지 않는다.

## 6. 두 checksum만 전체 GEMV에 두면 가능한 실패 예

분류: 현재 MAC 연구 범위의 **단일 영구 zero-output lane proxy**를 사용하는 exact 산술 반례다. gate 수준 결함 빈도나 완전한 injection catalogue를 확정한 결과가 아니다.

L32인 cyclic 출력 배치에서 1-based row1,33,65는 같은 물리 lane을 사용한다. K>=1, x_0=1이고 다른 x는0이며, 해당 W 첫 열의 세 값을1,-2,1로 두고 나머지 W를0으로 둔다.

정상 출력의 세 값은1,-2,1이다. 이 lane이 영구적으로0을 출력하면 세 값 모두0이 된다. 그러나 전체 M에 둔 합·위치 가중합은

\[
1-2+1=0,\quad 1-2(33)+65=0
\]

이므로 둘 다 변하지 않는다. checksum 자체는 정상이어도, 또는 zero인 check를 고장 lane이 계산해도 syndrome이0이다.

따라서 M이 커도 global checksum 두 개면 충분하다는 주장은 성립하지 않는다. 30개씩 나눈 그룹에서는 이 세 row가 같은 그룹의 동일 결함 영향으로 함께 모이지 않도록 실제 배치한다. 단순히 기존 행 순서에 체크섬만 추가한 뒤 같은 lane mapping이 유지된다고 가정해서는 안 된다.

## 7. W와 x 크기가 바꾸는 것

| 변화 | 오류 출력 footprint | checksum 행 수 | 저장/계산/수치 조건 |
|---|---|---|---|
| M 증가, K 고정 | 고장 lane이 맡는 서로 다른 출력 증가 | r_total 증가 | W와 R payload 증가 |
| K 증가, M 고정, 같은 출력 owner 유지 | 최종 좌표 수는 동일 | 위 count 동일 | 내적 방문·W/R 저장·전송·누산 범위 증가 |
| K를 여러 lane/PU로 나눠 reduction | 한 lane이 참여하는 출력 집합 재산정 | 단순 D=L 식 사용 불가할 수 있음 | partial/merge/check 경로 전체 필요 |
| x 값·sparsity·scale 변화 | 특정 결함이 mask되거나 오차량 변화 | worst-case rank count를 자동 감소시키지 않음 | threshold/품질·수치 conditioning 후속 과제 |
| x를 여러 vector로 확장 | GEMV 대신 여러 RHS/GEMM | vector마다 기대 z가 달라짐 | 시간적/공간적 code 선택 별도, 이 표 밖 |

M4096, N16인 LP6 출력별-lane 후보의 크기 예:

| W 크기 | x 길이 | 원래 데이터 lane 최대 출력 수 | 정정용 r_total | R coefficient 개수 |
|---|---:|---:|---:|---:|
| 4096×1024 | 1024 | 128 | 274 | 280576 |
| 4096×4096 | 4096 | 128 | 274 | 1122304 |
| 4096×16384 | 16384 | 128 | 274 | 4489216 |
| 16384×4096 | 4096 | 512 | 1094 | 4481024 |

R 행 하나는 K개의 coefficient로 이루어진다. 같은 group 크기·C이면 R=CW의 coefficient 범위는 M이 아니라 해당 G와 C 및 W 범위에 의존하며, K 증가 자체로 한 coefficient의 합 항 수가 늘지는 않는다. 반면 z=Rx와 y=Wx의 누산 범위와 rounding은 K에 의존한다.

### 저장 비용

\[
S_W=M K b_W,\quad
S_R=K\sum_{\text{모든 check 행 }j}b_{R,j},\quad
S_x=K b_x.
\]

공통 b_R를 가정한 payload 비율은 r_total b_R/(M b_W)다. 고정 G/정밀도에서 K는 분자·분모에 함께 들어가 비율은 상쇄되지만 절대 bytes와 work는 증가한다. M이 충분히 크면 단일 정정 그룹의 비율은 약2b_R/((D-2)b_W), 검출/erasure는 약b_R/((D-1)b_W)로 수렴한다. M을 키우며 체크섬 두 개만 고정해서 비율을0으로 보내면 보장이 깨진다.

**비트폭 예시는 exact integer 참고이며 초기 FP8 방향을 바꾸지 않는다.** signed W8, G30, 계수1 및1..30이면 sum R은13bits, weighted R은17bits가 worst-case에 필요하다. G126이면 각각15bits와21bits다. 작은 그룹의 R32 두 행은 이 두 coefficient의 정수 범위를 담는 용량 예시일 뿐 native wider multiply·FP 정정 보장은 아니다.

예를 들어 M=K=4096, W8/R32라는 **저장량 산술 가정**에서 LP6 D32 후보는 W16MiB와 R4.28125MiB(26.7578125%)다. HBM 출력별-lane D128 후보는 R1.03125MiB(6.4453125%)다. 이 예의 R32 범위 설명은 작은 G의 두 식에 대한 것이며, 전체-M 고차 MDS code의 모든 coefficient가32bits에 담긴다는 뜻이 아니다.

추가 copies, metadata/진단 상태 보호, padding/packet 정렬, checksum widening/limb·reconstruction, command/이동/검증/recovery 비용은 별도다. R을 여러 물리 lane에서 계산하면 각 group의 one-owner/one-value 조건부터 다시 확인한다.

### K 방향 중간 검증과 이전 아이디어의 연결

K를 여러 tile로 나눠 매 tile 또는 partial boundary에서 검사할 수 있다면 동일한 사전 R[:,S]와 해당 x_S로 기대 checksum을 만든다. 저장된 R 전체를 매 boundary마다 새로 복제할 필요는 없지만, runtime expected partial·비교·상태 비용은 늘어난다.

동일 출력 owner를 유지하면 K tile 수만큼 최종-output code의 r을 곱하지 않는다. 최종 checksum z를 중간 단계에 그대로 재사용하지도 않는다. [앞선 중간 검증 handoff](2026-10-22_multistage_abft_checksum_reuse.md)의 progress/scale/공통 경로 조건을 따른다.

## 8. HBM-PIM: 물리 lane 수와 최종 출력 영향 집합이 다를 수 있다

### 후보 A — 서로 다른 출력이 SIMD lane별로 분리

각 출력의 K 전체를 한 SIMD lane에 맡기는 outer-product형 배치에서는 D=L=16P로 계산할 수 있다. N16이면D128이고 M4096의 미상 정정 check 총수는66이다. Scalar broadcast, bank layout, check 정밀도/limb 및 command 비용을 실제로 지불해야 한다. AME-PIM의 존재가 PIEC의 mapping/보장 검증을 대신하지 않는다.

### Reference B — 한 출력의 내적을16 lane 부분합으로 계산

고정한 Samsung simulator reference layout에서는 같은 PU의16 lane이 그 PU에 배정된 출력 각각의 부분합에 참여한다. 한 lane만 영구 고장 나도 그 PU가 맡은 여러 최종 출력에 영향을 줄 수 있다.

균등하게 서로 다른 출력 행을 P개 PU에 나누고 각 행의 K 전체를 그 PU에서 처리하는 분석용 모델이라면, 한 lane의 최종 데이터 영향은 최대ceil(M/P)개다. 같은 PU 내16개 lane의 잠재 최종 출력 집합이 겹치므로 final-output code의 disjoint 집합 수는D=P다. **이것은 PU 전체 고장을 새로 추가한 것이 아니다. 단일 lane 고장의 결과 전파가 크다는 뜻이다.**

N16, P8, M4096에서는:

| 관찰/매핑 | 물리 lane 수 | 최종 출력의 disjoint 집합 D | 데이터만의 최대 영향 출력 | 검출 전용/known-erasure check 총수 | unknown 정정 check 총수 |
|---|---:|---:|---:|---:|---:|
| LP6 출력별 MAC lane | 32 | 32 | 128 | 133 | 274 |
| HBM 출력별 SIMD lane 후보 | 128 | 128 | 32 | 33 | 66 |
| HBM PU별 내적 reference 배치 | 128 | 8 | 512 | 586 | 1366 |

마지막 행도 앞선 exact arbitrary-within-support envelope를 사용한 보수적 count다. 실제 단일 multiplier/adder/accumulator defect의 제한된 출력 패턴에 대한 최소 code라는 주장이 아니다. 실제 simulator의 tile/PU 행 순서가 단순 round-robin과 같다고 주장하지 않으며 이 표는 footprint가 보존되는 균등 배치 모델이다.

동일 고장 경로에서 data와 check를 계산하면 coherent 오류가 검사를 통과할 수 있다. 다른 PU/owner의 식을 포함해 실제 full H의 restricted rank를 확인한다. 한 PU 안에 모든 data/check를 두고 input 차원 일부가 공통으로 사라지는 반례를 전체 여러 PU의 단일-lane fault와 혼동하지 않는다.

Reduction 전에 partial들을 별도로 보호하는 대안은 가능성을 검토하되, trusted expected 값 생성/저장·capture·reduction 보호가 필요하다. partial 관찰이 가능하다는 이유만으로 final-output의 저비용 R 두 행이 공짜로 제공된다고 가정하지 않는다.

## 9. Nightly에 넘길 현재 우선순위

이번 사용자 요청의 우선순위는 **전역 단일 영구 MAC lane + 전체 GEMV 재사용 + W/x dimension**이다. PU 전체 고장 표를 새 primary 목표로 확대하지 않는다. 기존 PuM operation 분석과 중간 검증 질문은 아래 dataflow를 구체화하는 참고로 보존한다.

1. N/P/A, M/K, 실제 bank·output·partial·check ownership과 전체 방문 trace를 명시한다. 단일 lane 위치를 전체 W·R 실행과 retry 동안 고정한다.
2. 전체-M code와 small-group 반복의 r_per-group/r_total/실제 저장 bits를 구분하고 데이터·check 재사용을 함께 계산한다. D32/D128은 native 근거 없는 자동값이 아니다.
3. LP6 후보에서 cross-PU 배치/scale/wide-check 명령과 group 경계, HBM reference와 outer-product 후보의 차이를 확인한다.
4. r2 global 취약 사례, 각 group의1-value-per-owner 조건, widened limb/merge에 의한 추가 footprint와 진단 validity를 stress한다.
5. 동일 fault scope에서 grouping·erasure/진단·다른 healthy lane recovery를 비교하고 full costs와 가장 정보가 큰 다음 검증을 제안한다. 구체적 injection catalogue 및 empirically safe FP/T/quality는 OPEN/DEFERRED다.

기존 four-pass workflow가 이 note를 읽도록 CURRENT에 연결한다. **새 automation, scheduler 변경, server/GPU/native 대형 campaign 실행 또는 queue APPROVED 승격을 하지 않는다.**

## 10. 실제 수행한 가벼운 확인과 재현

[계산기](2026-10-22_single_lane_gemv_reuse/calculate_bounds.py)는 count/rank 지원 크기를 계산한다. [N16 CSV](2026-10-22_single_lane_gemv_reuse/bounds_N16.csv)는3개 매핑, M={64,256,1024,4096,16384}, K={1024,4096,16384}의45개 산술 행이다.

실행:

    python 10_workspace/active/2026-10-22_single_lane_gemv_reuse/calculate_bounds.py --verify > /tmp/piec_lane_bounds.csv

D={3,4,5,8,16,32,64,128}, M=1..256의2048개 균등 support 배치를 직접 세어 closed-form count를 확인했고, §6의 단일-lane 상쇄 예를 확인했다. 이는 code coefficient rank 자체, full decoder, 물리 fault injection, native PIM/PuM, FP8/T/품질 또는 성능 실험이 아니다. 기존 DONE campaign이나 queue 상태를 변경하지 않는다.

## 11. 출처·열람 범위

- 첨부 LPDDR6-PIM draft, Item1899.99, 2026-03-17, §6.1/§7.5 및 Table8, PDF pp.13,18–20. 이 저장소 R02와 같은 자료. 최종 표준이 아님.
- [Samsung Electronics, Exploring Processing-in-Memory, ISCA2023 tutorial](https://prism.sejong.ac.kr/dossa-5/dossa_paper/invite2_ISCA2023_tutorial_DOSSA-5_Samsung_PIM_release.pdf), PDF pp.16–17: SIMD hardware 구성.
- [SAITPublic/PIMSimulator PIMKernel.cpp, fixed commit3703d1f19c8f027360cc33a3243eb271e3bb6898](https://github.com/SAITPublic/PIMSimulator/blob/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/PIMKernel.cpp), preloadGemv 및 computeGemv.
- [같은 revision KernelTestCases.h](https://github.com/SAITPublic/PIMSimulator/blob/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/KernelTestCases.h), expectAccuracy의 fp16ReduceSum. 해당 함수들을 읽었으며 simulator 전체 fault campaign을 실행하지 않았다.
- [Venieri et al., AME-PIM, arXiv:2604.27808v1](https://arxiv.org/html/2604.27808v1), §§2.1,2.3,3.2.5,5:16-lane 구조·outer-product 배치·기존 inner-product reduction 비교. 구현 방식의 참고이며 PIEC 정정의 실험 증거가 아님.
- [Tonchev, An Introduction to Coding Theory](https://pages.mtu.edu/~tonchev/Coding-Theory-Tohoku-June-09), Theorem2.12/2.16: parity-check 열 독립성과 distance 상한. 위의 D/M 공식과 표는 이 rank 조건을 명시한 이번 분석의 도출 결과다.

## 2026-10-23 근거 보완 — 기존 실행 스케줄을 기준선으로 사용

사용자가 단계별 설명과 후속 문헌·스펙 확인을 PDF로 만들고 GitHub에 기록하도록 요청했다. [설명·출처 통합본](2026-10-23_lane_reuse_explained_and_sources.md)과 그 PDF를 함께 읽는다.

- LP6 첨부 초안 §7.5.4 / Figure6, PDF p.21은 서로 다른 행4개의 부분 내적을 명시한다. §7.5.5 / Figures7–9, pp.23–25는 IR·OR reuse와 auto-increment 스케줄을 제시한다. 기존 노트의 pp.18–20 확인 범위보다 더 직접적인 재사용 근거다. Figure8과 본문에는 OR 설정 표현 차이가 있어 예시를 유일한 의무 스케줄로 승격하지 않는다.
- HBM fixed-code의8 output contexts×128 input chunk와16-way partial reduction은 FACIL §II-C / Figure4 / 각주1에서도 확인된다. PU8개·M4096의 균등 타일 배치에서는 물리 lane 하나가8 contexts×64 output tiles=512개 출력에 참여할 수 있다. 이는 해당 실행 배치에서 도출한 footprint다.
- FACIL §IV-C는 매우 큰 행을 여러 PU/채널로 나누고 SoC에서 partial들을 합치는 경우를 설명한다. K만 증가할 때 footprint가 같다는 설명은 output owner가 유지되는 경우의 조건부 결론이다.
- 실제 스케줄의 data/check/partial/OR 방문을 먼저 추적한다. 30+2는 이 기준선과 변경·비트폭·명령·전송·복구 비용을 비교할 우리의 후보이며, 기존 표준이나 공개 코드가 채택한 ABFT 배치가 아니다.

기존 수학적 count·fault scope·완료 증거를 새 native/FP 검증으로 승격하지 않는다. 이번 저장은 queue 실행이나 scheduler 변경 승인이 아니다.
