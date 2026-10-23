# PIM MAC lane 재사용과 ABFT

- 날짜: 2026-10-23, Asia/Seoul.
- 사용자 요청: 직전 단계별 설명과 LP6/HBM 기존 문서·코드 확인을 PDF로 만들고 GitHub에 기록.
- PDF: [PIM_MAC_Lane_Reuse_ABFT_20261023.pdf](2026-10-23_lane_reuse_explained_and_sources/PIM_MAC_Lane_Reuse_ABFT_20261023.pdf)
- 상태: 기존 scope 유지. 출처 사실 / 조건부 분석 / 제안·미검증을 구분한다.
- **후속 업데이트:** 문서 끝에 30+2, 물리 lane 추가 32+2/32+8 및 진단 후 두-check erasure 검사 비교를 덧붙였다. 위 PDF는 이전 시점의 10쪽 설명이며 후속 비교는 포함하지 않는다.

## PIM MAC lane 재사용과 ABFT

단일 lane 영구 고장, GEMV 크기, LPDDR6-PIM 초안과 HBM-PIM 공개 구현

2026-10-23 | PIEC 연구 설명·근거 통합본 | SeomgimJeong/PIMABFT_GPT

> 이번 범위: 전체 PU 중 물리 MAC lane 딱 하나의 영구 고장. 동일 결함 위치를 GEMV 전체와 data/checksum 실행에 계속 적용한다.

이 문서는 “이거 이해를 못하겠어 자세히 설명해줘. 하나하나”에 대한 단계별 설명과, 이어진 “기존 연구/스펙/문서 등에서는 Lane을 어떻게 재사용하는지에 대한 내용은 없어?”의 확인 내용을 함께 정리한다.

### 먼저 네 가지 수를 구분한다

| 용어 | 뜻 |
| --- | --- |
| 물리 lane 수 | 동일 하드웨어를 반복 사용하는 계산 경로의 수 |
| 출력 개수 M | 만들어야 할 서로 다른 y 값의 수 |
| 그룹당 checksum 수 | 한 독립 보호 그룹을 검사하는 식의 수 |
| 전체 checksum 행 수 | GEMV의 모든 그룹에 필요한 추가 coefficient 행의 합 |

\[
W\in\mathbb{R}^{M\times K},\quad x\in\mathbb{R}^{K},\quad y=Wx\in\mathbb{R}^{M}
\]

W는 M×K, x는 길이 K, y는 길이 M이다.

M은 출력 수이고, K는 출력 하나의 내적 길이다. 물리 고장이 하나여도 한 lane을 여러 출력에 재사용하면 여러 출력값이 틀릴 수 있다.

### 근거 수준

| 구분 | 문서에서의 의미 |
| --- | --- |
| 자료에서 확인 | 첨부 초안의 구조·스케줄, 고정 revision의 공개 GEMV 코드 |
| 조건부 분석 | 배치·산술·rank 조건을 명시하고 도출한 고장 영향과 checksum 수 |
| 제안 / 미검증 | 30+2 보호 배치, native 명령·정밀도, FP/threshold·품질·성능 |

정확한 산술 예시는 개념 설명용이다. 초기 FP8 방향과 사전 metadata의 단일 threshold 정책, 후속 FP/T/품질 검증 유예를 유지한다. PU 전체 고장은 이번 primary 분석에 추가하지 않는다.

## 1. lane 하나가 여러 출력에 영향을 주는 이유

### LP6의 물리 구성

| 항목 | bank 16개 예시 |
| --- | --- |
| 두 bank가 공유하는 PU | 1개 |
| 전체 PU | 8개 |
| PU당 MAC lane | 4개 |
| 전체 물리 MAC lane | 32개 |

체크섬 추가 전 데이터 출력 4,096개를 32개 lane에 균등 배정하면 lane 하나가 서로 다른 출력 128개를 차례로 계산한다. 영구 고장은 해당 lane이 방문하는 출력 전체에 반복해서 적용된다.

\[
4096/32=128
\]

4,096개 출력 ÷ 32개 lane = lane당 128개 데이터 출력

### 재사용은 두 방향으로 일어난다

| 방향 | 반복하는 일 | 최종 오류 좌표 |
| --- | --- | --- |
| K 방향 | 같은 y_i의 내적을 계속 누산 | 여러 내부 오류가 y_i 하나에 모일 수 있음 |
| M 방향 | 다음 y_j 계산에 같은 lane을 재사용 | 서로 다른 출력 여러 개가 손상될 수 있음 |

예를 들어 K=4,096이고 8개 곱씩 처리하는 논리 블록을 생각하면, 출력 하나에 512개 블록이 필요하다. 같은 y_i에 누산되는 한 512번을 최종 오류 출력 512개로 세지는 않는다. 실제 명령 수·cycle 수와는 구분해야 한다.

### 작은 예: 물리 lane 4개로 데이터 6개 계산

| 묶음 | lane A | lane B | lane C | lane D |
| --- | --- | --- | --- | --- |
| 첫 번째 | y1=8 | y2=18 | y3=28 | y4=38 |
| 두 번째 | y5=48 | y6=58 | 미사용 | 미사용 |

> lane A가 항상 0을 출력하면 y1과 y5가 함께 손상된다. 물리 결함은 하나지만 출력 오류는 두 개다.

자료 기반: LP6 draft §6.1 및 §7.5. 위 6개 출력 배정은 개념 설명용이며 스펙이 강제하는 행 순서가 아니다.

## 2. 재사용을 유지하면서 그룹마다 정정하기

같은 4개 lane에서 A와 B는 데이터, C와 D는 합·가중합 checksum을 계산하도록 배치해 보자. 그룹 하나는 데이터 2개와 checks 2개로 구성된다.

| 그룹 | lane A | lane B | 합 z0 | 가중합 z1 |
| --- | --- | --- | --- | --- |
| 1 | 8 | 18 | 26 | 44 |
| 2 | 28 | 38 | 66 | 104 |
| 3 | 48 | 58 | 106 | 164 |

가중합은 그룹 안의 위치 1, 2를 사용한다. 예를 들어 그룹1은 z0=8+18=26, z1=8+2×18=44다. 같은 lane은 세 그룹에 계속 재사용된다.

> 영구 고장이 모든 그룹에 남아 있어도, 각 그룹 안에서 손상되는 결과가 최대 하나라면 그룹별 단일 값 정정을 적용할 수 있다.

### 그룹1에서 lane A가 0을 냈다면

\[
s_0=(0+18)-26=-8,\qquad s_1=(0+2\cdot18)-44=-8
\]

관측 데이터 (0,18), 기대 checks (26,44): s0=-8, s1=-8

\[
j=s_1/s_0=1,\qquad \delta=s_0=-8,\qquad 0-\delta=8
\]

오류 위치 j=1, 오류량 -8, 복구값 8

다음 그룹도 같은 방식으로 28을 복구하고, 세 번째 그룹은 48을 복구한다. 출력은 고쳐지지만 물리 회로의 결함은 그대로 남으므로 각 그룹에서 계속 검사·정정해야 한다.

### 기대 checksum은 어떻게 얻나

\[
R=CW,\qquad z=Rx,\qquad s=C\hat y-\hat z
\]

정상 원본에서 R=CW를 사전 생성하고 runtime에 z=Rx를 계산한다.

잘못된 출력들을 합쳐 trusted checksum을 새로 만드는 방식은 아니다. 정확한 코드·decoder라면 체크섬 좌표 하나의 오류도 처리할 수 있다. 두 checks를 같은 물리 lane에서 계산하거나 limb/merge 경로를 공유해 한 결함이 여러 좌표를 바꾸면 이 단일 값 조건을 다시 확인해야 한다.

## 3. 실제 LP6의 32개 lane: 30+2와 274행

bank16개, PU8개, MAC lane32개 예시에서 lane30개는 데이터, 서로 다른 lane2개는 checks를 담당하는 후보를 생각하자. 한 그룹은 총32개 결과를 가진다.

\[
G=32-2=30,\qquad 4096=30\cdot136+16
\]

그룹당 데이터30개. 136개 완전 그룹과 데이터16개인 마지막 그룹이 필요하다.

\[
J=\left\lceil4096/30\right\rceil=137,\qquad r_{\rm total}=2J=274
\]

총137개 그룹 × 그룹당2checks = 전체274개 checksum 행

| 구분 | 이번 예시 |
| --- | --- |
| 물리 checksum lane | 2개 회로를 반복 사용 |
| 그룹당 checksum | 독립적인 식·결과2개 |
| 전체 checksum 행 | 137개 그룹에 총274행 |
| 고장 lane의 재사용 | 모든 그룹 동안 동일한 결함 위치를 유지 |

고정 예약한30개 data lane 중 바쁜 lane은 최대137개 데이터 출력을 계산한다. 각 check lane도137개 check 결과를 계산한다. 체크섬 추가 전32개 data lane에 나눈128개와 보호 배치의137개 방문을 구분해야 한다. 마지막 그룹의 빈 자리는 padding 또는 비활성화가 필요하다.

### 출력 수가 커지면 그룹 수가 늘어난다

| 출력 M | 그룹 수 ceil(M/30) | 정정용 전체 check 행 |
| --- | --- | --- |
| 1,024 | 35 | 70 |
| 4,096 | 137 | 274 |
| 16,384 | 547 | 1,094 |

> “그룹당2개”는 전체 GEMV에 checksum 두 행만 저장한다는 뜻이 아니다.

30+2는 우리의 조건부 보호 배치 후보다. 기존 LP6 초안이 채택한 ABFT 스케줄이라는 뜻은 아니다. 데이터·checks가 각 그룹에서 서로 다른 완전한 fault owner를 가져야 한다.

## 4. W·x의 크기, 저장량, 정정 조건

출력별 담당 lane을 유지하면 K만 증가해도 그룹 수는 같다. 대신 checksum 행 하나의 길이가 K이므로 R 저장량과 내적 계산량은 증가한다.

| W 크기 | x 길이 | 전체 check 행 | R coefficient 수 |
| --- | --- | --- | --- |
| 1,024×4,096 | 4,096 | 70 | 286,720 |
| 4,096×1,024 | 1,024 | 274 | 280,576 |
| 4,096×4,096 | 4,096 | 274 | 1,122,304 |
| 4,096×16,384 | 16,384 | 274 | 4,489,216 |
| 16,384×4,096 | 4,096 | 1,094 | 4,481,024 |

### W8 / R32를 가정한 저장량 산술

\[
S_W=4096\cdot4096\cdot1{\rm B}=16{\rm MiB}
\]

W는 4,096×4,096개 값, 값당1byte: 16MiB

\[
S_R=274\cdot4096\cdot4{\rm B}=4.28125{\rm MiB}
\]

R은 274×4,096개 값, 값당4byte: 4.28125MiB

추가 저장 비율은 약26.76%다. 같은 비트폭일 때의 행 개수 비율6.69%에 checksum coefficient의4배 비트폭이 반영된 결과다. R32는 이 비용 예시의 가정이며 최종 선택이나 native wider-MAC 지원을 뜻하지 않는다.

### 같은 lane들을 이용하는 그룹 구성의 조건부 총수

| 목표 | 물리 출력 경로 L개일 때 |
| --- | --- |
| 검출 전용 | ceil(M / (L-1)) |
| 위치 미상 단일 lane 정정 | 2 × ceil(M / (L-2)) |
| trusted known-lane erasure 복구 | ceil(M / (L-1)) |

검출/erasure 후보는 그룹당 데이터 L-1개와 check1개, 정정 후보는 데이터 L-2개와 checks2개를 사용한다. Erasure는 최초 진단·물리 ID·현재 mapping·validity 상태의 별도 비용이 필요하다.

정확한 산술과 필요한 H=[C|-I] 부분행렬 rank, healthy input/verifier 경계가 전제다. 임의 within-lane 값 오류 envelope의 논리 count이며 제한된 실제 gate fault의 최소치·FP/threshold 안전성을 확정한 값이 아니다.

## 5. LP6 초안의 근거: 행 4개의 부분 내적

첨부 제안 초안 §7.5.4, PDF p.21, Figure6은 INT4 weight·INT8 activation에서 읽은 weight64개를 네 행의16개씩으로 나눈다. 같은 activation16개를 네 행에 적용하고, 네 부분합을 scale 처리한 뒤 출력 누산 영역에 더한다.

*첨부 LPDDR6-PIM draft, PDF p.21, Figure6 발췌. 문서의 예시 ALU이며 최종 표준으로 취급하지 않는다. [1]*

### W가 8×32일 때의 설명용 실행 순서

| 순서 | lane0 | lane1 | lane2 | lane3 |
| --- | --- | --- | --- | --- |
| 1 | 행1 / 열1-16 | 행2 / 열1-16 | 행3 / 열1-16 | 행4 / 열1-16 |
| 2 | 행1 / 열17-32 | 행2 / 열17-32 | 행3 / 열17-32 | 행4 / 열17-32 |
| 3 | 행5 / 열1-16 | 행6 / 열1-16 | 행7 / 열1-16 | 행8 / 열1-16 |
| 4 | 행5 / 열17-32 | 행6 / 열17-32 | 행7 / 열17-32 | 행8 / 열17-32 |

순서1→2는 같은 출력의 K 방향 누산이다. 순서2→3은 다음 출력 계산에 lane을 재사용하는 것이다. 이 예에서 lane0의 영구 고장은 y1과 y5 모두에 영향을 줄 수 있다.

> 위 표는 Figure6의4-row 배치에 맞춘 설명용 인스턴스다. 전체 W의 행을 각 PU에 배정하는 유일한 주소 순서를 스펙이 강제한다는 뜻은 아니다.

## 6. LP6 초안의 근거: 레지스터 재사용 스케줄

§7.5.5, PDF pp.23-25, Figures7-9는 IR·OR 인덱스를 변경하면서 GEMV를 실행하는 예시와 register auto-increment 설정을 설명한다.

| 항목 | 역할 |
| --- | --- |
| IR / OR | 입력 vector / 누산 결과를 보관하는 레지스터 영역 |
| WR-R | 입력 등을 register에 적재 |
| LdMAC | bank weight와 IR 입력으로 계산하고 OR에 누산 |
| StOREG | OR 결과를 bank 쪽으로 저장 |

*첨부 LPDDR6-PIM draft, PDF p.24, Figure8 발췌. 그림의 설정 기준으로 두 스케줄을 구분한다. [1]*

| 그림의 예시 | 설정과 재사용 의미 |
| --- | --- |
| Schedule1 | IR 증가 / OR 고정: 입력 위치를 바꾸며 같은 출력 누산 영역을 갱신 |
| Schedule2 | IR·OR 증가 사용: 적재한 입력을 여러 출력 누산 영역 계산에 재사용 |

본문도 여러 weight 행에 걸친 input-vector register 재사용을 명시한다. 여러 OR에 계산 상태를 보관하고 같은 물리 MAC 경로를 그 상태들에 사용하는 것으로 해석할 수 있다. 물리 lane 수와 저장된 누산 상태 수는 다르다.

주의: p.24 본문과 Figure8의 OR auto-increment 설명에는 차이가 남아 있다. 그림 기반 요약을 유일한 의무 스케줄로 승격하지 않는다. §7.5.5.4는 start/end의 inclusive 범위·wrap-around·입력 우선 increment를 설명하며, native trace는 설정과 명령열을 함께 대조해야 한다.

## 7. HBM-PIM: 공개 GEMV 코드의 재사용

Samsung PIMSimulator의 고정 revision은 한 출력의 내적을16개 SIMD 부분합으로 처리한다. GRF_A·GRF_B를 각각8개 사용하며, 기본 계산 chunk는 출력8행×입력128성분이다. [2-4]

| 자원 | 한 PU에서의 의미 |
| --- | --- |
| GRF_A 8개 | 각각FP16 입력16개, 총128개 입력 |
| GRF_B 8개 | 각각 출력 하나에 대한16개 부분합 |
| 물리 SIMD lane16개 | 각 출력의 서로 다른 내적 성분을 계산 |

### 공개 구현에서 확인한 순서

1) 입력 128개를 GRF_A에 적재한다. 2) 같은 입력으로 weight 행 8개의 부분 내적을 계산한다. 3) 다음 입력 타일로 같은 출력들의 누산을 이어간다. 4) 내적이 끝나면 부분합을 저장하고 각 출력의 부분합 16개를 합친다. 5) 다음 출력 행 묶음에 같은 하드웨어를 다시 사용한다.

PIMKernel.cpp의 preloadGemv와 executeGemv/computeGemv에 input/output tile 반복이 있으며, KernelTestCases.h는 result_[i].fp16ReduceSum()으로 최종 출력값을 확인한다. 코드 전체를 새 fault campaign으로 실행한 결과가 아니라 해당 함수를 읽어 확인한 내용이다.

### PU8개, W가 4,096×4,096인 경우의 도출

| 계산 항목 | 값 |
| --- | --- |
| 전체 PU가 한 출력 타일에서 담당하는 행 | 8PU × 8행 = 64행 |
| 출력 타일 수 | 4,096 / 64 = 64개 |
| K 방향 입력 타일 수 | 4,096 / 128 = 32개 |
| 한 물리 lane이 참여할 수 있는 최종 출력 | PU당8행 × 64타일 = 512개 |

> 16개 SIMD lane을 최종 출력16개의 독립 경로로 세면 이 구현의 재사용을 놓친다. 같은 PU의 한 lane이 출력 context8개와 여러 output tile에 모두 참여한다.

FACIL §II-C, Figure4와 각주1도 HBM chunk를 (8,128)로 설명하며, 각 output register가 한 출력의16개 부분합을 보관함을 명시한다. [4] 512는 해당 타일 구조·균등 행 배정으로 계산한 footprint이며 모든 HBM 구현의 고정 수치가 아니다.

## 8. HBM 두 매핑과 기존 근거·제안의 구분

출력별 SIMD lane 분리 후보와 기존 inner-product 실행은 서로 다른 보호 집합을 만든다. 같은 N16, M4096에서 조건을 명시한 count를 비교하면 아래와 같다.

| 매핑 | 그룹 데이터+checks | 그룹 수 | 총 check 행 |
| --- | --- | --- | --- |
| LP6 출력별 MAC lane 후보 | 30+2 | 137 | 274 |
| HBM 출력별 SIMD lane 후보 | 126+2 | 33 | 66 |
| HBM PU별 내적 reference | 6+2 | 683 | 1,366 |

HBM reference에서는 PU 하나의16 lane이 매 출력에 함께 참여한다. 물리 lane 하나만 고장 나도 그 PU가 계산하는 출력들이 반복 손상될 수 있어, final-output 관찰 경계에서 독립 집합은8개 PU 기준으로 잡는 보수적 모델이다. PU 전체 고장을 추가한 것은 아니다.

출력별 SIMD lane 분리에는 다른 dataflow가 필요하다. AME-PIM은 scalar broadcast 기반 outer-product 방식을 연구했다. 이는 후보의 문헌 근거이며 PIEC의 배치·정정 검증을 대신하지 않는다. [5]

### 문헌에서 확인한 내용과 우리가 제안한 내용을 구분

| 내용 | 현재 근거 |
| --- | --- |
| LP6의4-row 부분 내적 | 초안 Figure6 |
| LP6의 IR·OR 재사용 | 초안 Figures7-9의 예시 스케줄 |
| HBM의8×128 chunk / 부분합 | 고정 revision 코드와 FACIL |
| 전체 lane에 단순 순환 행 배정 | 분석용 가정; 기존 스케줄과 대조 필요 |
| LP6 데이터30+checks2 배치 | 우리의 조건부 보호 후보; native 미검증 |

K 증가가 항상 footprint를 유지하는 것도 아니다. FACIL §IV-C는 행이 너무 커 한 PU에 배치할 수 없으면 여러 PU/채널로 나누고 SoC에서 부분합을 합치는 경우를 설명한다. 이런 경우에는 K 크기에 따라 최종 출력의 담당 경로를 다시 추적해야 한다. [4]

> 다음 분석의 기준은 기존 스케줄의 actual data/check/partial 방문 trace다. 30+2는 그 기준선과 변경·저장·전송·정정 비용을 비교할 후보로 둔다.

## 참고자료 · 기록과 검증 범위

[1] Micron LPDDR6-PIM Standard DRAFT, Item1899.99, 2026-03-17. 사용자 첨부본. §6.1 PDF p.13; §7.5.4 / Figure6 p.21; Table9 p.22; §7.5.5 / Figures7-9 pp.23-25. PDF 쪽수는 파일의 물리 페이지 번호다.

[2] Samsung Electronics, Exploring Processing-in-Memory for memory-bound applications in computing systems, ISCA2023 tutorial, PDF pp.16-17. 16-lane FP16 datapath 참고.

[Samsung ISCA2023 tutorial](https://prism.sejong.ac.kr/dossa-5/dossa_paper/invite2_ISCA2023_tutorial_DOSSA-5_Samsung_PIM_release.pdf)

[3] SAITPublic/PIMSimulator, commit3703d1f19c8f027360cc33a3243eb271e3bb6898. src/tests/PIMKernel.h: GRF 개수. PIMKernel.cpp: preloadGemv, executeGemv, computeGemv. KernelTestCases.h: expectAccuracy / fp16ReduceSum.

[고정 revision의 PIMKernel.cpp](https://github.com/SAITPublic/PIMSimulator/blob/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/PIMKernel.cpp)

[4] Seo et al., FACIL: Flexible DRAM Address Mapping for SoC-PIM Cooperative On-device LLM Inference, HPCA2025. §II-C / Figure4 / 각주1, PDF pp.3-4: HBM chunk·부분합. §IV-C, PDF p.7: 큰 행의 PU 간 분할과 SoC reduction.

[FACIL 저자 공개 원문](https://seonghoonseo.github.io/files/pdf/research/2025-hpca-facil.pdf)

[5] Venieri et al., AME-PIM: Can Memory be Your Next Tensor Accelerator?, arXiv:2604.27808v1, 2026. §§2.1,2.3,3.2.5,5. HBM 구조·outer-product 후보·기존 inner-product reduction 비교.

[AME-PIM 원문](https://arxiv.org/html/2604.27808v1)

[6] Tonchev, An Introduction to Coding Theory, Theorems2.12/2.16. Parity-check 열 독립성과 distance bound 참고. Count 공식의 실제 적용에는 H 부분행렬 rank와 수치 조건이 필요하다.

[Coding theory notes](https://pages.mtu.edu/~tonchev/Coding-Theory-Tohoku-June-09)

### 이번 문서의 상태

대화 두 건을 통합한 설명·근거 기록이다. 출처 사실과 조건부 계산을 구분했으며, gate 수준 fault catalogue·최종 code 채택·native PIM/PuM 구현·FP8/threshold 품질·성능의 새 검증 결과는 아니다. 이전 support-size 산술 계산은 native fault campaign으로 승격하지 않는다.

GitHub 읽기 기준: main 889dabb6ecf4a1f99635a3b65dad55283dfc93e7. 이번 요청은 PDF/문서 저장 승인이다. Queue 실행 상태·scheduler를 변경하지 않으며, 밤연구 진행 현황 전체를 새로 검토했다는 뜻도 아니다.

## 2026-10-23 후속 비교: 기존 lane 전용 30+2와 물리 lane 추가 32+2

**상태:** 사용자는 두 구성을 모두 비교하고, 물리 MAC lane 2개 추가를 허용 가능한 설계 후보로 취급하라고 요청했다. **두 후보 모두 PROPOSED**이며 채택·native 구현·정정 성공률·성능을 확인한 것은 아니다. 위에 링크한 10쪽 PDF는 이 후속 비교 전의 설명을 보존한 시점별 산출물이므로 아래 내용은 PDF에 포함되지 않는다.

### 같은 단일 결함 범위에서 무엇이 다른가

LP6 mobile-profile 예시 N=16 banks, P=8 PU, PU당4 MAC lane이므로 **기본 물리 MAC lane 수 L0=32**이다. 이번 두 안 모두 정상 실행의 출력 M개, 입력 길이 K, 전체 PU 중 **물리 MAC lane 단 하나의 영구 결함**, 그룹당 data/check를 각각 서로 다른 완전한 fault owner가 맡는다는 *조건부* 분석이다. 그룹의 각 data owner는 final output 하나에만 기여해야 한다. 동일 lane을 다음 그룹에 계속 재사용하는 것은 허용한다.

| 비교 항목 | 30+2: 기존 lane을 체크섬에 전용 | 32+2: MAC lane 2개를 물리적으로 추가 |
| --- | ---: | ---: |
| 기본/추가/총 물리 MAC lane | 32 / 0 / 32 | 32 / 2 / 34 |
| 그룹당 데이터/체크섬 값 | 30 / 2 | 32 / 2 |
| 데이터 계산에 계속 쓸 수 있는 기존 lane | 30 | 32 |
| 그룹 수 J | ceil(M/30) | ceil(M/32) |
| 그룹당 독립 checksum 값 | 2 | 2 |
| GEMV 전체 checksum coefficient 행 수 r_total | 2ceil(M/30) | 2ceil(M/32) |
| 같은 비트폭일 때 W 대비 추가 R 계수 수 | 2ceil(M/30)/M | 2ceil(M/32)/M |
| 물리 계산 경로의 추가 | 없음; 기존 데이터 lane 2개 예약 | 기본32개 대비2개, MAC lane 수 +6.25% |
| 첫 고장 위치 미상인 단일 값 오류 정정 | 필요한 H rank·정밀도·owner 분리 시 조건부 가능 | 같은 조건에서 조건부 가능 |

일반식은 기존 데이터 lane L0, 추가 lane a=0 또는2, checksum lane c=2에 대해 G=L0+a-c, J=ceil(M/G), r_total=2J이다. *Checksum lane 두 개*는 두 물리 회로를 여러 그룹에 재사용한다는 뜻이고 *전체 checksum 행*은 모든 그룹의 R=CW coefficient 행 합계다. 따라서 32+2는 기존 bank/PU 수와 PU당4 MAC 경로를 그대로 가진 초안의 native 구성이라고 볼 수 없다. 추가 경로를 PU 내부에 넣을지, 다른 PIM/주변 계산 엔진에 둘지, bank·activation·R 저장 및 명령을 어떻게 공급할지는 OPEN이다. 물리 lane +6.25%는 die area +6.25%를 뜻하지 않는다.

### 동일 W/x 크기의 비교 예시

| W의 출력 M | x의 길이 K | 30+2: 그룹 / R행 | 32+2: 그룹 / R행 |
| ---: | ---: | ---: | ---: |
| 1,024 | 임의 K | 35 / 70 | 32 / 64 |
| 4,096 | 임의 K | 137 / 274 | 128 / 256 |
| 16,384 | 임의 K | 547 / 1,094 | 512 / 1,024 |

M=K=4096, W coefficient를8bit, R coefficient를32bit로 *예시 가정*하면 원래 W=16 MiB이고, 30+2의 R=274×4096×4 B=4.28125 MiB(26.7578125% of W), 32+2의 R=256×4096×4 B=4 MiB(25% of W)다. 32+2가 이 경우 checksum 행18개와 0.28125 MiB를 덜 쓰지만, 물리 MAC lane 2개와 그 공급·출력 경로가 필요하다. 이는 어떤 실제 FP8 checksum 저장 형식도 선택하지 않는다. K가 달라져도 동일 출력 owner를 유지한다면 그룹/R 행 수는 M으로 정해지고 R 계수 총수는 r_total×K다. 큰 K에서 output을 여러 owner에 공간 분할하면 다시 trace해야 한다.

### 보장과 비용을 같은 기준으로 평가

정확한 산술에서 각 그룹의 H=[C|-I] 필요한 열들이 독립이고 데이터/두 checks가 서로 다른 fault owner라면, 두 안 모두 **그룹당 값 하나 오류의 위치 미상 정정**이 가능하다. 단일 영구 lane이 여러 그룹에서 여러 번 오류를 낼 수 있어도 그룹별 영향이 각각 한 값이면 반복 정정한다. 고장이 체크섬 전용 lane에서 발생해도 한 그룹의 checksum 값 하나만 손상되는지 확인해야 한다. 두 checks만으로는 **임의의 그룹당 두 값 오류를 안전 거부하는 SECDED**가 보장되지 않는다. 비영 신드롬의 두 오류를 단일 오류로 오정정할 수 있으며 같은 두 식 재검사는 이를 증명하지 못한다. Checksum 계산 lane과 *비교/판정/verifier* 회로는 다른 자원이다. Verifier를 별도로 둔다고 독립 검사식 하나가 자동으로 생기지는 않는다.

Erasure는 별도의 선택 축이다. 물리 lane의 고장 ID와 현재 mapping을 **신뢰할 수 있게 독립 진단**했다면, 두-check 구성을 유지한 채 known-location 복호를 쓸 수 있다. 이때 R행/저장량은 바뀌지 않는다. 추가로 그룹당 체크섬을 하나로 낮추려면 재인코딩/재배치 또는 초기부터 다른 설계가 필요하다. 같은 총 물리 lane을 유지한 **31 data+1 check**는 J=133, R행133; 추가 lane을1개만 채택한 **32 data+1 check**는 J=128, R행128이라는 별도 조건부 erasure 후보이다. 전자의 기본 대비 lane추가0, 후자의 추가1이며, **32+2를 사용하면서 check 하나만 계산하지 않으면** 물리 lane은 여전히2개 추가된 상태다. 진단 비용·validity·checker lane 결함과 미지의 후속 오류 안전성은 별도로 계산한다. 1-check 구성 자체가 최초의 미지 lane을 진단한다는 주장은 하지 않는다.

비교 시 보고할 비용: (1) lane 위치와 추가 multiplier/accumulator/OR·배선 면적, 전력; (2) R의 실제 dtype/precision·limbs와 저장 bits, 추가 W/R fetch·input 전달; (3) bank/PU 경계를 넘는 30 또는32개 output의 집계 및 checksum 비교·데이터 반환; (4) per-group cycle·command·대역폭·energy와 기본 GEMV 처리량; (5) fault가 data, checksum, verifier, partial/merge에 미치는 *완전한* footprint; (6) 최초 진단·ID 유지·retry/복구 비용과 잔류 오정정. 30+2의 data lane 2개 예약이 언제 병목인지와 32+2의 추가 계산 경로가 메모리/command 병목 때문에 실제 처리량을 유지하는지도 측정할 항목이다.

**인계:** 같은 W,x, native 가능한 schedule와 동일 단일 lane fault/catalogue에서 두 후보를 병렬로 trace·비교한다. LP6 Figure6·§7.5.5의 4-row 부분 내적과 IR/OR 재사용은 기존 참고 스케줄이지 이 보호 배치 자체를 검증한 것은 아니다. FP8의 host 사전 metadata 단일 threshold, 추후 대형 GPU/native 검증 유예, W/R cell 모델, PU 전체 고장 제외, queue/scheduler 현 상태를 유지한다.

## 2026-10-23 추가 검토: 32+8은 체크섬 lane의 *물리적 배치*와 *그룹의 검사식 수*를 분리해야 한다

**사용자 요청:** 앞의 30+2/32+2 비교에, 매 MAC unit(PU)에 checker MAC lane 하나씩 추가하는 **32 data+8 added checker MAC lanes**도 포함한다. 기존 초안의16 bank→8 PU×4 data MAC lane=32를 예시로 사용하므로, 32+8은 *총40개 물리 MAC lane*, 각 PU에서4 data+1 checker인 제안이다. "MAC마다"를 기존 MAC *lane* 32개 각각으로 읽은32+32가 아니다. LP6 초안 §6.1(PDF p.13), §7.5.2(p.19)은 PU 수·4-lane 예시를 뒷받침하지만, 5-lane PU·ABFT 확장을 채택한 문서는 아니다.

**핵심 구분:** 체크섬 *물리 lane 8개*가 있다고 해서 *한 그룹당 독립 체크섬 값 8개*를 계산한다는 뜻은 아니다. 같은 8개 물리 lane을 어떤 범위의 data output과 엮고, 몇 개의 검사식으로, 동시/순차로 사용하는지에 따라 보장과 전체 R 행 수가 달라진다.

| 조건부 배치 (M=4096) | 그룹당 data/check | 동시 그룹 수의 이상적 상한 | 전체 보호 그룹 J | 전체 R coefficient 행 | exact-model 단일 미지 값 정정 |
| --- | ---: | ---: | ---: | ---: | --- |
| 기존32 lane 중2개 전용: 30+2 | 30/2 | 1 | 137 | 274 | 조건부 가능 |
| 기본32 data + 추가2: 32+2 | 32/2 | 1 | 128 | 256 | 조건부 가능 |
| 추가8 중2개만 전역 사용: 32+8 pool | 32/2 | 1 | 128 | 256 | 조건부 가능, 남는6개는 해당 라운드 유휴 |
| 8PU 각자 4 data+1 local check | PU당4/1, 8PU 각각 독립 | 8 | 1,024 | 1,024 | **불가:** local 한 검사식으로 4개 중 오류 위치를 임의 값에서 구별할 수 없음 |
| 2PU씩 pair, 각4 data+1 check: 8+2 ×4 pairs | pair당8/2 | 4 | 512 | 1,024 | pair마다 조건부 가능 |
| 8PU 전역, 8개 check 모두 사용: 32+8 global | 전체32/8 | 1 | 128 | 1,024 | 적절한8검사식/code rank를 만들면 가능, 단일 결함에는 과잉 가능 |

"동시 그룹 수"는 단순 자원 배정의 상한이며 cycle/성능 측정값이 아니다. Local 방식은 각 PU가 4096/8=512개의 data output을 맡고, 4개씩128 local group을 반복하므로 PU8개 전체에1024개 그룹이 있다. Pair 방식은 4쌍이 각각128 group을 반복하므로 전체512개다. Global 방식은 한 번에32개 data output을 처리해128 group이다. 모든 경우 마지막 그룹 처리, input/R 공급, register·명령과 verifier의 실제 제약을 다시 모델링한다.

**물리 배치를 살리면서 단일 미지 lane을 정정하는 의미 있는 32+8 후보는 pair 8+2다.** 인접한 두 PU가 각자 4 data lane을 쓰고 각자의 checker lane이 서로 다른 검사식 하나를 계산한다. Group당 8 data output·2 checks의 서로 다른10개 fault owner, 정확한 H rank, faultable checksum/partial/merge의 단일-symbol footprint가 확인되어야 한다. Checksum (R=CW)는 정상 W를 기준으로 host에서 사전 생성해 checker PU에 놓을 수 있으므로 상대 PU의 원본 W를 매번 읽는다고 *단정하지 않는다*. 하지만 각 검사식의 계수 저장 위치, activation 접근, 두 PU의 data/check output 집계와 비교 통신은 필수로 평가한다. Local 4+1은 **trusted erasure라면 1개 복구**가 가능하지만, 고장 ID 미상의 단일 값 정정은 보장하지 못한다.

**32+8의 비용 예시:** 추가 물리 MAC lane8개는 기본32개 대비 lane *개수* +25%이며 전체 die면적 +25%를 뜻하지 않는다. Global8·pair8+2·local4+1 모두 예시에서는 r_total=1024라서 W=4096×4096의8bit coefficient가16 MiB, R을32bit coefficient로 *가정*하면 R=1024×4096×4 B=16 MiB, W 대비 **100% 저장**이다. 같은 물리32+8이라도 전역2검사식만 쓰는 pool은 R행256개, W 대비25%이나 checker6개가 해당 라운드 유휴다. 이 수치는 check dtype/precision의 채택이 아니고, command/energy·대역폭·area·정밀도·수용량 제약이 없는 실제 효율을 뜻하지 않는다. Single permanent lane correction 목표와 비용 기준에서 pair/global8/local1 중 어느 배치가 가치 있는지 native trace로 대조한다.

### 기존 두 검사를 유지한 진단 후 erasure: 한 검사식의 여유를 추가 오류 검출에 쓸 수 있는가?

**그렇다 — exact-model 조건부로 가능하다.** 그룹에서 합과 가중합을 \(z_0=\sum_j y_j\), \(z_1=\sum_j j y_j\), 관측 잔차를 \(s_0=\sum_j\hat y_j-\hat z_0\), \(s_1=\sum_j j\hat y_j-\hat z_1\)라 하자. 진단이 독립적으로 확정한 고장 data lane의 그룹 내 위치가 \(f\)라면, \(f\)만 틀린 모든 크기 \(\delta\)에 대해 \(s_0=\delta,\;s_1=f\delta\)다. 따라서

\[
q_f=s_1-f s_0.
\]

- \(q_f=0\): **가정한 고장 집합 안에서** \(f\)만 잘못된 것으로 간주하고 \(y_f=\hat y_f-s_0\)로 복구한다. 정상·비발현 결함(\(s_0=0\))도 포함한다.
- \(q_f\ne0\): 진단된 erasure 하나만으로 설명되지 않으므로 정정을 승인하지 않고 alarm/retry/상위 복구로 넘긴다.
- 추가로 하나의 미지 data 위치 \(j\ne f\)에서 오류 크기 \(\epsilon\ne0\)가 나면 \(q_f=(j-f)\epsilon\ne0\)다. 두 checker 중 하나가 추가로 틀려도 \(H=[C\mid-I]\)의 해당 checker 열이 \(f\)열과 비례하지 않으면 \(q_f\ne0\)다. 알려진 결함이 checker lane인 경우도 그 checker 열을 소거하는 선형식으로 같은 원리를 적용한다.

이것은 **한 erasure의 정정 + 같은 그룹에서 별도로 발생한 미지의 오류 값1개의 검출·정정 거부**이지 두 값의 동시 정정은 아니다. 두 번째 오류의 위치를 특정할 필요도 없고, 동시2개 이상 추가 오류나 공유 입력·공통 경로 오류까지 보장하지 않는다. 그 미지 오류가 알려진 erasure와 같은 결과 좌표에서 합쳐지면 여전히 한 erasure로 본다. 최초의 lane ID를 두 검사식의 불완전한 단일 오류 추측만으로 영구 확정해서는 안 된다. 진단 재검증과 매핑·ID 상태 보호가 필요하다. 두 식을 그대로 유지하므로 **30+2는274 R행, 32+2는256 R행이 그대로**이며 post-diagnosis 검사능력이 생겼다고 추가 lane/행이 생긴 것도 아니다. 32+8 *pair* 역시 같은 두식이면 알려진 한 erasure 복구+한 추가 미지 값 검출 후보이며, local 한식은 같은 local group 내에서 이 잔여 검사를 만들 수 없다.

위 \(q_f\) 등식과 검출 조건은 각 그룹의 완전한 결과 좌표, 서로 독립적인 \(H\)의 두 열, 오차 없는 선형 산술에서 도출했다. [Buffalo coding theory notes, §1.4](https://cse.buffalo.edu/faculty/atri/courses/coding-theory/book/chapters/chap1.pdf)는 minimum distance3의 오류1개 정정·2개 검출·2개 erasure 복구와 혼합 error/erasure 복호의 조건을 설명한다. 여기의 *진단 후 추가 오류 검출*은 그 일반 성질을 위 syndrome 제거식으로 적용한 **이번 분석의 도출**이지 LP6/PIEC 실측 결과가 아니다. 실제 FP8·단일 static metadata threshold가 \(q_f\)의 작은 비영 residual을 숨기거나 정확한 복구를 막는지는 후속 검증으로 둔다.

**다음 비교:** 30+2, 32+2, 32+8의 local4+1 / pair8+2 / global8 및 pool을 같은 물리 한 lane 영구 고장에 대해 data/check/partial/merge 방문 trace, 원본 W/R 저장·width·전송, verifier/metadata 보호, latency/energy/area로 나눠 계산한다. 그룹당 독립 체크식 수와 물리 추가 lane 수를 별도 축으로 표시한다. 단일 영구 lane 외 **추가 독립 오류**는 정정 거부 여유를 분석하는 별도 stress 범위이고 현재 primary 주입 범위를 자동 확대하지 않는다. Queue/스케줄·무거운 native/GPU 실험은 이 기록만으로 실행하지 않는다.
