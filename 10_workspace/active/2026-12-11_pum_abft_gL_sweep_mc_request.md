# EXP-20261211-01 — PuM INT8 4K GEMV ABFT의 $g\times L$ sweep Monte Carlo

2026-12-11 KST · **USER_REQUESTED_VSC_HANDOFF / DONE** (2026-12-11 서버 실행 완료, 결과는 [§12](#12-실행-결과-2026-12-11)와 [실험 폴더](../../30_experiments/2026-12-11_pum_abft_gL_sweep/README.md))

사용자 요청에 따라 서버(VS Code SSH)에서 실행할 실험을 정리했다. §1–§11은 실행 전에 쓴 요청이며, §9의 수치는 MC 전 해석 모델 예측이다. 근거와 설계 논의는 [구성 연구 노트](2026-12-11_pum_checksum_config_int8_4k.md)에 있다.

## 0. 사용자 지시 (2026-12-11)

1. **MABM 원소 크기(32비트)는 이번 단계에서 고려하지 않는다.** CHECK weight·곱·부분합 폭은 넘치지 않는 최소 폭(exact)을 쓴다.
2. **판정 기준은 PuDGhost 범위 $p_{\mathrm{MAJ}}=10^{-6}\text{–}10^{-4}$에서 Monte Carlo로 구한 출력 오류 확률이다.** 앞선 노트의 "허용 $p$ @ $F=1\%$" 기준은 쓰지 않는다.
3. **$g$와 $L$을 sweep한다.** 코드 강도 $t$(SEC/DEC/TEC, 확장 QEC)도 함께 비교한다.

## 1. 질문

PuM(PipeDRAM µProgram) 4096×4096 INT8 GEMV에서 그룹 ABFT를 쓸 때 다음을 구한다.

- 코드 강도 $t$, 그룹 크기 $g$, 검사 간격 $L$, MAJ 오류 확률 $p$에 따라 **최종 출력 원소가 틀릴 확률 $P_{\mathrm{out}}$**은 얼마인가?
- 같은 $P_{\mathrm{out}}$를 얻을 때 CHECK MAJ 오버헤드와 검사 횟수(부분합 읽기 수)는 어떻게 맞바뀌는가?

무보호 기준은 이미 있다. [2026-12-09 sweep](../../30_experiments/2026-12-09_maj_error_mc/README.md)의 gemv4k functional $P_{\mathrm{out}}$는 $p=10^{-6}$에서 0.656이고, $10^{-5}$ 이상에서는 약 1이다.

## 2. 고정 조건

| 항목 | 설정 |
|---|---|
| 워크로드 | 4096×4096 GEMV. `maj_error_mc`와 같은 UINT8 zero-point 표현: $W'=W+128$, $x'=x+128$, 균등 난수 UINT8. 정답은 정확한 정수 연산으로 구한다. |
| 기준 코드 | 표준 코드 [`source_code/PUM/maj_error_mc`](../../source_code/PUM/maj_error_mc/README.md)의 `bitsim.py`, `pipedram_uprog.py`, 커널 구조를 import해서 쓴다. 표준 코드는 수정하지 않는다. 새 코드는 실험 폴더에 둔다. 사용한 표준 코드 commit을 기록한다. |
| DATA lane | 출력 $i$ 하나 = lane 하나. 곱셈은 아래 §2.1의 x-outer 8×8(232 MAJ). 덧셈은 gemv4k와 같은 인접 pairwise tree이고, 레벨 $l$ 폭은 $16+l$비트, ADD 하나는 $3(16+l)$ MAJ다. |
| CHECK lane | 그룹의 CHECK $j$ = lane 하나. weight는 host가 정상 W에서 미리 만든 $R''_{jk}=\sum_i k_{ji}W'_{ik}+255N^-_j$다($N^-_j$ = 행 $j$ 음수 계수 절댓값 합). 폭 $b$ = 그 행렬의 행별 폭 최대값(`matrices.json`의 `batch_width_bits`). 곱셈은 x-outer $8\times b$(§2.1, $29b$ MAJ)이고, 레벨 $l$ 덧셈 폭은 $b+8+l$비트다. |
| 오류 모델 | `maj_error_mc`와 같다. lane마다 각 MAJ 결과 비트가 독립적으로 확률 $p$로 뒤집힌다. 복사·NOT·상수·저장·데이터 이동, host의 CHECK 생성·검사·정정은 오류가 없다. |
| 정정 정책 | 재시도 0. 정정 가능한 DATA·CHECK 값을 모두 고쳐 쓴 뒤 다음 연산이 그 값을 쓴다. DUE면 그 노드의 $g+r$개 raw 값을 그대로 두고, 그룹 DUE 플래그를 세운 뒤 계속 계산한다. |
| 그룹 배치 | 연속 출력 $g$개가 한 그룹이다. IID 모델에서는 결과에 영향이 없고, 기록용이다. |
| 범위 밖 | 저장 오류, 이동 오류, 칩·mat 상관 고장, 32비트 컨테이너, 실제 OPT W/x, PipeDRAM 타이밍. |

### 2.1 곱셈 µProgram (새로 만들 것)

- `pipedram_uprog.multiplication(n)`을 비대칭으로 일반화한 `multiplication_ab(nA, nB)`을 실험 코드에 만든다. $A$=바깥 루프(SRC1), $B$=안쪽 루프(SRC2)다.
  - 원본에서 안쪽 `range(n)`을 `range(nB)`, 바깥 `range(1, n)`을 `range(1, nA)`로 바꾼다. 초기화는 `DST[nB] ← 0`, carry out은 `DST[j+nB]`다. 나머지 primitive 순서는 원본과 같다.
  - MAJ 수 $= n_B + 4n_B(n_A-1)$, primitive 수 $= 4n_B+1+(n_A-1)(11n_B+2)$다. $n_A=n_B=n$이면 원본의 $4n^2-3n$, $11n^2-5n-1$과 같아야 한다.
- **DATA와 CHECK 모두 $A=x'$(8비트, broadcast), $B$=lane별 weight**로 둔다.
  - DATA: $n_A=n_B=8$ → 232 MAJ. MAJ 수는 기존 gemv4k와 같고, 피연산자 순서만 바뀐다.
  - CHECK: $n_A=8$, $n_B=b$ → $29b$ MAJ.
  - 이렇게 두면 바깥 루프 $j$가 끝날 때마다 DST가 $B\cdot(x' \bmod 2^{j+1})$이 된다. 그래서 곱셈 도중에도 검사식이 성립한다(§3의 $L<1$).

## 3. 검사 시점: $L$의 정의

- **$L\ge1$ ($L=2^m$).** 기존 PuM L1/L2/L4 실험과 같은 정의다.
  - 처음 $L$항의 부분 트리(레벨 $m$)가 끝날 때 검사한다.
  - 그 위로는 **모든 pairwise 병합 직후와 root에서** 검사한다.
  - 그룹당 검사 수는 $2\cdot4096/L-1$이다. $L=4096$이면 root 1회다.
- **$L<1$ ($L=s/8$, $s\in\{1,2,4\}$, 확장 단계).**
  - 곱셈 바깥 루프 $s$회마다 검사한다. 첫 구간은 phase 1과 바깥 루프 $s-1$회다.
  - 곱셈이 끝난 뒤는 $L=1$과 같이 모든 병합에서 검사한다.
  - 그룹당 검사 수는 $4096\cdot8/s+4095$다.
  - 바깥 루프 $j$ 직후의 부분곱은 DST 하위 $n_B+j+1$비트다.
- 검사 구간별 MAJ 수(lane 하나 기준)는 다음과 같다. 실행 카운터와 정확히 일치해야 한다.

| 구간 | DATA | CHECK |
|---|---|---|
| $L\ge1$ 첫 검사 구간 | $232L+\sum_{l=1}^{m}(L/2^l)\cdot3(16+l)$ | $29bL+\sum_{l=1}^{m}(L/2^l)\cdot3(b+8+l)$ |
| 레벨 $l$ 병합 | $3(16+l)$ | $3(b+8+l)$ |
| $L<1$ 첫 구간 / 이후 구간 | $8+32(s-1)$ / $32s$ | $b+4b(s-1)$ / $4bs$ |

## 4. 검사와 정정 (host, 정확한 정수)

- **syndrome.**
  - 정의: $s=K\hat y+o-\hat c$, $H=[K\,|\,-I_r]$. 여기서 $\hat y$는 그 노드의 DATA 부분합 $g$개, $\hat c$는 CHECK 부분합 $r$개다.
  - offset은 $o_j=255N^-_j\cdot X$다. $X$는 노드의 $\sum_k x'_k$이고, $L<1$ 구간에서는 $x'\bmod 2^{j+1}$이다.
- **복호.**
  - $s=0$이면 그대로 수락한다.
  - 아니면 $w=1,\dots,t$ 순서로 크기 $w$인 모든 지지 집합 $S$(DATA·CHECK 위치 $g+r$개 중)에 대해 $H_Se_S=s$를 정확히 푼다(유리수 또는 Python int).
  - 모든 $r$개 식을 만족하고 성분이 모두 0이 아닌 정수인 해가 **정확히 하나**인 최소 $w$를 택한다. 정정값은 $y=\hat y-e_D$, $c=\hat c-e_C$다.
  - 해가 없거나 둘 이상이면 DUE다.
- **범위 검사.** 정정된 값이 다음 범위를 벗어나면 DUE로 처리하고 raw를 유지한다.
  - DATA: $[0,\ 255^2\cdot(\text{노드 항 수})]$. $L<1$이면 $[0,\ 255(2^{j+1}-1)]$.
  - CHECK: $[0,\ 2^{\text{폭}}-1]$.
- MDS 성질 때문에 실제 오염 심벌이 $t$개 이하이면 항상 정확히 정정된다. $t+1$개 이상이면 DUE이거나, 오정정(최종 SDC)이거나, 우연히 맞는 경우가 생긴다.
- **코드 행렬.** [`matrices.json`](2026-12-11_pum_checksum_config/matrices.json)의 $K$를 쓴다. 모든 크기의 정사각 소행렬식이 0이 아님을 확인했다. 서버에서도 G0에서 다시 확인한다.

## 5. Sweep

### 5.1 주 격자 (단계 S2)

| 코드 | $r$ | $g$ (행렬 이름) | CHECK 폭 $b$ | MAJ 오버헤드 |
|---|---|---|---|---|
| SEC | 2 | 4, 8, 16, 32 (`SEC_g4` … `SEC_g32`) | 11, 12, 13, 15 | 67, 36, 20, 11% |
| DEC | 4 | 4, 8, 16, 32 (`DEC_g4` … `DEC_g32`) | 11, 12, 14, 16 | 134, 72, 42, 24% |
| TEC | 6 | 4, 8, 12, 16 (`TEC_g4` … `TEC_g16`) | 11, 13, 14, 15 | 200, 117, 84, 67% |
| QEC (확장) | 8 | 4 (`QEC_g4`), 8 (`QEC_g8`) | 12, 14 | 290, 167% |

- **$L$:** 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096
- **$p$:** $10^{-6}, 2\times10^{-6}, 5\times10^{-6}, 10^{-5}, 2\times10^{-5}, 5\times10^{-5}, 10^{-4}$. `maj_error_mc` 기본 sweep과 같다. PuDGhost Base $9.2\times10^{-5}$와 CS-2-1 환산 약 $1.0\times10^{-6}$을 포함한다.
- TEC g32는 작은 계수의 행렬을 찾지 못해 넣지 않는다([노트 §11](2026-12-11_pum_checksum_config_int8_4k.md)).
- 행렬 14개 × $L$ 13개 × $p$ 7개 = 1,274 포인트다. 포화 포인트는 §6.4 규칙으로 건너뛴다.

### 5.2 $L<1$ 확장 (단계 S3)

- §5.1의 모든 행렬에 대해 $L\in\{1/8,1/4,1/2\}$, 같은 $p$ 7개를 돌린다(294 포인트).
- 해석 예측상 $p\ge5\times10^{-5}$에서 $P_{\mathrm{out}}<1$이 되려면 이 단계가 필요하다.

### 5.3 Ablation (단계 S4)

- **CHECK 곱셈 방식.** `DEC_g8`, `TEC_g12`에서 CHECK 곱셈을 기존 PipeDRAM $b\times b$(x를 $b$비트로 zero-extend, $4b^2-3b$ MAJ)로 바꾼다. $L\in\{1,4,16\}$, $p$ 7개.
- **체크섬 계수 폭(사용자 가설).** DEC g8에서 행렬만 바꾼다. $L\in\{1,4\}$, $p$ 7개.
  - `DEC_g8`: 12비트, 주 행렬
  - `REF_DEC_g8_compact_prior`: 13비트
  - `REF_DEC_g8_positive_moment`: 19비트

## 6. 추정 방법

포인트마다 아래 두 추정기 중 하나를 쓰고, 겹치는 구간에서는 둘 다 돌려 대조한다. 공통 단위는 **그룹 trial**이다. 그룹 하나의 $g+r$ lane이 $K=4096$항 전체를 계산한다. 그룹마다 W 블록과 x를 새로 뽑는다.

### 6.1 E1 — 직접 MC

- 그룹 trial 전체를 bit-plane으로 실행하고, 모든 검사 시점에서 §4를 적용한다. `maj_error_mc`의 gemv functional과 같은 64-lane word 병렬 구조를 쓴다.
- **빠른 경로(허용).** 주입기로 (lane, 검사 구간)별 MAJ 오류 유무를 추적한다. 오류가 난 lane이 $t$개 이하인 검사는 복호 결과가 정확한 정정임이 보장되므로, 정답 부분합으로 바로 복원해도 된다.
  - 단, 그런 검사의 1% 이상을 무작위로 골라 실제 복호기를 돌리고, 결과가 정확한 정정과 100% 같은지 assert한다.
  - 오류 lane이 $t$개를 넘는 검사는 항상 실제 복호기를 돌린다.
- **중단 규칙.** 틀린 DATA 출력이 200개 이상이거나, DATA 출력을 $4.2\times10^6$개(gemv4k functional 1,000회 규모) 실행하면 멈춘다. 0건이면 Wilson 95% 상한을 보고한다.

### 6.2 E2 — 조건부 MC (드문 사건)

**근거.** 오류 lane이 $t$개 이하인 검사는 항상 정확히 정정된다. 따라서 출력 오류는 "한 검사 구간에서 오류 lane이 $t+1$개 이상"인 사건 $A_c$에서만 시작된다. 이 사건의 확률은 정확히 계산할 수 있으므로, 사건이 일어난 경우만 조건부로 시뮬레이션한다.

1. **검사 구간 class를 나눈다.**
   - class 종류: $L\ge1$이면 첫 검사 구간과 병합 레벨 $l$별, $L<1$이면 곱셈 첫 구간·이후 구간과 병합 레벨별이다.
   - class $c$마다 그룹당 개수 $n_c$, lane별 MAJ 수 $N_{D,c}$·$N_{C,c}$(§3 표)를 둔다.
2. **사건 확률을 계산한다.**
   - lane이 오류를 하나 이상 받을 확률: $\pi_D=1-(1-p)^{N_{D,c}}$, $\pi_C=1-(1-p)^{N_{C,c}}$.
   - $P(A_c)$ = 오류 lane이 $t+1$개 이상일 확률이다. $g$개는 $\pi_D$, $r$개는 $\pi_C$인 Poisson-binomial로 정확히 구한다.
   - $\lambda=\sum_c n_cP(A_c)$를 함께 기록한다.
3. **조건부 표본을 뽑는다.**
   - $|F|\ge t+1$ 조건부로 오류 lane 집합 $F$를 정확히 뽑는다(DP).
   - 오류 lane마다 오류 수를 Binomial$(N,p)$ 조건부 $\ge1$에서 뽑고, 위치는 그 구간의 MAJ 결과 비트 중 균등 비복원으로 정한다(`FaultInjector`와 같은 방식).
   - 나머지 lane은 그 구간에서 오류가 없다.
4. **조건부로 시뮬레이션한다.**
   - 그 구간의 입력(자식 부분합 또는 곱셈 이전 상태)은 정답값이다. 다른 구간은 사건이 없으므로 정확히 정정된다.
   - 구간을 bit 단위로 실행하고 §4를 적용한다.
   - 그 뒤 root까지 남은 경로를 새 IID 오류로 실행하면서 매번 검사한다. 남은 경로는 $L<1$이면 남은 곱셈 구간, 그다음은 상위 병합이다. 형제 부분합은 정답값을 쓴다.
   - 최종 출력의 오류 수와 플래그를 기록한다.
5. **추정값을 만든다.**
   - $E[\text{틀린 출력/그룹}]=\sum_c n_cP(A_c)\,E[W\mid A_c]$, 따라서 $P_{\mathrm{out}}=E/g$다.
   - DUE·SDC 그룹 확률도 같은 방식으로 합친다.
   - 사건 둘 이상이 겹치는 항은 무시하므로, **$\lambda\le0.05$에서만 쓴다**. 상대 오차는 대략 $\lambda$ 이하다.
6. **표본 수.**
   - class마다 $2\times10^4$개 이상, 틀린 출력 200개 이상 또는 $2\times10^5$개까지 뽑는다.
   - $\lambda$의 1% 미만인 class는 표본을 생략할 수 있다. 이때 해석 기여분(count model)을 따로 표시한다.

### 6.3 추정기 선택과 대조

- 해석 $\lambda\le0.05$이면 E2, 그 밖은 E1을 쓴다. $\lambda$는 [`analytic_prediction.csv`](2026-12-11_pum_checksum_config/analytic_prediction.csv)에 있다. 서버 코드로 다시 계산한다.
- **대조(G5).**
  - $0.005\le\lambda\le0.05$이고 해석 $P_{\mathrm{out}}\ge3\times10^{-5}$인 포인트(현재 행렬 기준 95개)는 E1과 E2를 모두 돌린다.
  - 두 값의 95% 구간이 겹치는지 보고한다. 겹치지 않는 포인트가 10%를 넘으면 E2만 쓰는 포인트의 결과를 보류하고 원인을 기록한다.
  - 최소한 아래 포인트는 반드시 포함한다.

| 포인트 | 해석 $\lambda$ | 해석 $P_{\mathrm{out}}$ |
|---|---|---|
| SEC_g8, $L=1$, $p=10^{-6}$ | 0.013 | $2.3\times10^{-3}$ |
| DEC_g8, $L=1$, $p=10^{-5}$ | 0.017 | $4.0\times10^{-3}$ |
| DEC_g8, $L=8$, $p=10^{-6}$ | 0.0018 | $4.1\times10^{-4}$ |
| TEC_g12, $L=1$, $p=2\times10^{-5}$ | 0.013 | $2.6\times10^{-3}$ |
| TEC_g4, $L=128$, $p=10^{-6}$ | 0.018 | $6.6\times10^{-3}$ |
| QEC_g4, $L=32$, $p=5\times10^{-6}$ | 0.044 | $1.5\times10^{-2}$ |
| (S3) TEC_g8, $L=1/8$, $p=10^{-4}$ | 0.013 | $3.8\times10^{-3}$ |
| (S3) DEC_g16, $L=1/4$, $p=10^{-5}$ | 0.0068 | $9.6\times10^{-4}$ |

### 6.4 포화 생략

- 같은 행렬·$p$에서 E1의 $P_{\mathrm{out}}$ 95% 하한이 0.99 이상이면, 더 큰 $L$은 실행하지 않는다. 상태는 `SATURATED_SKIPPED`로 기록한다.
- 근거는 $L$이 커질수록 검사 구간이 길어지기만 한다는 점이다. 이것은 실측이 아닌 추론이므로 표에서 구분해 표시한다.
- 해석 예측상 1,568 포인트(S2+S3) 중 657개가 $P_{\mathrm{out}}\ge0.99$다.

### 6.5 난수

`maj_error_mc`처럼 `SeedSequence(seed, crc32(행렬 이름), L 인덱스, p, 추정기, class, chunk)`로 chunk마다 독립 난수열을 만든다. worker 수가 달라도 결과가 같아야 한다.

## 7. 지표와 출력

### 7.1 주 지표

- **$P_{\mathrm{out}}$ = 최종 DATA 출력 중 정답과 다른 것의 비율**(출력 원소 기준). `maj_error_mc`의 `p_out_corrupt`와 같은 정의라 무보호 기준과 바로 비교된다.
- 내역:
  - `p_out_flagged`: 틀렸고 그룹 DUE 플래그가 있음
  - `p_out_silent`: 틀렸고 플래그 없음, 즉 SDC
  - `p_flag_correct`: 맞았지만 플래그가 있음

### 7.2 보조 지표

- **그룹 단위.**
  - CE: 플래그 없음, 출력 모두 정답
  - DUE: 플래그 있음
  - SDC: 플래그 없음, 하나 이상 틀림
- **GEMV 단위(kickoff 기준과 연결).** 그룹 독립을 가정해 $n=4096/g$로 환산한다.
  - $P_{\mathrm{GEMV,CE}}=P_{\mathrm{CE}}^{\,n}$
  - $P_{\mathrm{GEMV,DUE}}=1-(1-P_{\mathrm{DUE}})^n$
  - $P_{\mathrm{GEMV,SDC}}=(1-P_{\mathrm{DUE}})^n-P_{\mathrm{CE}}^{\,n}$
  - $P_{\mathrm{kernel}}$ = 출력이 하나라도 틀릴 확률
  - 같은 x를 공유하므로 근사다. 표시하고, E1 전체 GEMV 직접 실행 2포인트로 확인한다.
  - TEC g12는 $4096=341\times12+4$이므로 마지막 4출력 그룹은 같은 행렬의 앞 4열로 처리한다(부분행렬도 superregular). 환산에는 $n=4096/12$를 쓴다.
- **진단.**
  - 사건당 틀린 출력 수 분포
  - 복호 결과 분포: 정확 정정, 오정정, DUE(해 없음, 모호, 범위)
  - 오류값 분포: 심벌별 $\log_2|e|$·부호, $\pm2^m$ 여부
  - 마스킹 비율
  - DUE 이후 상위 검사에서 다시 정정된 횟수
- **비용(같은 행에 기록).**
  - 출력당 DATA·CHECK MAJ, MAJ 오버헤드
  - 그룹당 검사 수
  - 출력당 부분합 읽기 수 $=(\text{그룹당 검사 수})\cdot(g+r)/g$
  - 실측 복호 호출 수

### 7.3 해석 예측과의 비교

- 같은 행에 count model 값을 둔다: `lambda_group_analytic`, `p_out_count_analytic`.
  - count model은 MAJ 오류가 모두 해당 심벌을 깨뜨린다고 본다. 마스킹과 오정정은 무시한다.
- 해석식과 C# 구현은 [노트 §5](2026-12-11_pum_checksum_config_int8_4k.md)와 [`rel3.cs`](2026-12-11_pum_checksum_config/rel3.cs)에 있다. 서버 코드로 다시 구현해 CSV 값과 맞는지 확인한다.

### 7.4 파일

실험 폴더는 `30_experiments/<실행일>_pum_abft_gL_sweep/`이다([AGENT_WORKFLOW](../../AGENT_WORKFLOW.md) 규칙).

| 파일 | 내용 |
|---|---|
| `README.md` | 이 요청 링크, 실행 명령, 환경, 표준 코드 commit, seed, 단계별 상태(DONE/PARTIAL/FAILED/SATURATED_SKIPPED) |
| `code/` | 새 µProgram, 그룹 ABFT 엔진, 복호기, E1·E2, selftest |
| `results/points.csv` | 포인트당 1행. 열: `config,t,r,g,check_bits,check_mul,L,p_maj,stage,estimator,status,n_data_outputs,n_cond_samples,wrong_outputs,p_out,p_out_lo95,p_out_hi95,p_out_flagged,p_out_silent,p_flag_correct,p_group_ce,p_group_due,p_group_sdc,p_gemv_ce,p_gemv_due,p_gemv_sdc,p_kernel,lambda_group_analytic,p_out_count_analytic,maj_data_per_output,maj_check_per_lane,maj_overhead,checks_per_group,partial_reads_per_output,decode_calls_per_group,masked_frac,mean_wrong_per_event,cpu_s,seed` |
| `results/e2_classes.csv` | E2 class별: `config,L,p_maj,class,n_c,N_D,N_C,P_A,samples,E_wrong_given_A,P_DUE_given_A,P_SDC_given_A,P_CE_given_A` |
| `results/validation.csv` | G0–G5 결과, E1/E2 대조 |
| `results/summary.md` | 아래 표와 그림 |
| `30_experiments/runs/<실행일>_pum_abft_gL_sweep/` | 원시 사건 기록 등 대용량 파일(git 제외) |

### 7.5 요약 보고 (summary.md)

1. $p$마다(7개) 행 = 행렬, 열 = $L$인 $P_{\mathrm{out}}$ 표(95% 구간 포함, 추정기 표시)
2. $p\in\{10^{-6},10^{-5},10^{-4}\}$에서 $P_{\mathrm{out}}$와 MAJ 오버헤드, $P_{\mathrm{out}}$와 출력당 부분합 읽기 수의 산점도. 같은 비용에서 $P_{\mathrm{out}}$가 가장 낮은 구성을 표시한다.
3. 무보호 gemv4k($P_{\mathrm{out}}$: 0.656 @ $10^{-6}$)와 비교
4. 해석 예측 대비 MC 비율(마스킹·오정정 효과)
5. Ablation 두 가지(CHECK 곱셈 방식, 계수 폭)
6. SDC 비율: SEC의 2오류 상쇄가 실제로 얼마나 일어나는지

## 8. 단계와 gate

| 단계 | 내용 | 통과 조건 |
|---|---|---|
| G0 | 행렬 소행렬식 전수 확인. `multiplication_ab` 기능 검사: $n_A\le8, n_B\le10$ 전수, $n_B\le21$ 무작위. MAJ·primitive 수 공식. 부분 µProgram 연결 = 전체 µProgram. 바깥 루프 $j$마다 DST $=B(A \bmod 2^{j+1})$ | 100% |
| G1 | $p=0$: 모든 행렬 × 모든 $L$에서 모든 검사의 syndrome이 0이고 최종 출력이 정답 | 100% |
| G2 | 강제 주입: 무작위 검사 시점에서 DATA·CHECK 심벌 $1..t$개에 임의 정수 오류 → 항상 정확 정정. $t+1$개 → DUE/SDC/우연 비율 기록. 범위 검사 경로 확인 | $\le t$: 100% |
| G3 | 카운터: lane·구간별 MAJ 실행 수가 §3 표와 일치하고, 그룹당 검사 수가 §3과 일치 | 100% |
| G4 | 무보호 회귀: DATA만 실행할 때 $p=10^{-6}, 2\times10^{-6}$의 $P_{\mathrm{out}}$가 2026-12-09 gemv4k functional과 95% 구간에서 일치. 피연산자 순서가 바뀐 영향도 기록 | 일치 |
| G5 | E1/E2 대조(§6.3) | §6.3 기준 |
| S2 | 주 격자 | — |
| S3 | $L<1$ 확장 | — |
| S4 | Ablation | — |

- 단계 순서는 G0→G4, 그다음 S2와 G5(대조 포인트)를 진행하고, 이어서 S3, S4다.
- gate가 실패하면 다음 단계로 넘어가지 않고 기록한다.
- 실행 시간 상한은 두지 않는다(2026-11-02 정책). CPU·메모리·디스크 보호 장치는 유지한다.

## 9. 해석 예측 (count model, MC 전)

- 전체 값: [`analytic_prediction.csv`](2026-12-11_pum_checksum_config/analytic_prediction.csv)(비대칭 곱셈, 16개 $L$ × 7개 $p$), [`analytic_prediction_sym.csv`](2026-12-11_pum_checksum_config/analytic_prediction_sym.csv)(대칭 곱셈 ablation).
- 요약:
  - **$p=10^{-6}$:** DEC g8 $L=1$이 $4\times10^{-6}$, $L=4$가 $1\times10^{-4}$이다. TEC g12 $L=16$은 $1.3\times10^{-4}$, SEC g8 $L=1$은 $2.3\times10^{-3}$이다.
  - **$p=10^{-5}$:** TEC g12 $L=1$이 $1.6\times10^{-4}$, DEC g8 $L=1$이 $4\times10^{-3}$이다. SEC는 $L=1$에서도 0.1을 넘는다.
  - **$p=10^{-4}$:** $L\ge1$에서는 QEC g4 $L=1$(0.027)과 QEC g8 $L=1$(0.11)을 빼면 모두 0.17 이상이다. $L=1/8$에서는 TEC g12가 $9\times10^{-3}$, QEC g8이 $1.1\times10^{-4}$, QEC g4가 $2\times10^{-5}$다.
- 대략 $P_{\mathrm{out}}\propto L^{t}p^{t+1}$이다. 따라서 $L$을 절반으로 줄이면 $2^t$배, $t$를 1 올리면 대략 (구간 오염 확률 × 그룹 조합 수)배 좋아진다.

## 10. 실행·게시 범위

- 사용자가 요청한 실험이다. 위 단계와 범위 안에서 실행한다. 범위를 넘는 추가 표본, 다른 오류 모델, 표준 코드 변경은 사용자와 먼저 합의한다.
- 결과 GitHub 게시는 사용자 승인을 받은 뒤 한다([GitHub 기록 규칙](../../AGENT_WORKFLOW.md)). 승인 전에도 서버에 결과를 보존한다.
- 결과가 나오기 전까지 최종 $g$·$L$·코드 선택은 정하지 않는다.

## 11. 후속 후보 (이번 요청 아님)

- 칩·mat 상관 고장과 $g=4t$ 규칙 확인(노트 §7)
- 저장 오류를 포함한 Fig. 6 대응 sweep, Table 3 대응 강제 패턴
- 검사 일정 변형: $L$항 구간마다만 검사하고 병합마다 검사하지 않는 방식(검사 수 약 절반)
- 실제 OPT W/x, PipeDRAM 타이밍으로 검사 비용 측정

## 12. 실행 결과 (2026-12-11)

**DONE.**
- **실행**: 서버 `ubuntu`(64 workers)에서 19:29–21:03 KST(93분)에 chunk 28,310개를 돌렸다. seed는 `20261211`이다.
- **포인트**: 1,638개 중 1,169개를 MC로 끝냈다. 469개는 SATURATED_SKIPPED다.
- **자료**: 코드, 명령, 주의사항은 [실험 README](../../30_experiments/2026-12-11_pum_abft_gL_sweep/README.md)에 있다. 표와 그림은 [`summary.md`](../../30_experiments/2026-12-11_pum_abft_gL_sweep/results/summary.md)에 있다.

### 12.1 Gate

모두 통과했다.
- **G0–G3**: 104개 항목 모두 PASS.
- **count model 포팅**: `rel3.cs` CSV와 최대 상대오차 4.9e-4로 일치한다.
- **G4**: 무보호 gemv4k가 2026-12-09 functional 결과와 일치한다(0.6557 vs 0.6556 @ $10^{-6}$).
- **G5**: E1과 E2의 95% 구간이 96개 중 7개에서 겹치지 않는다(7.3%, 기준 ≤10%).
  - E2/E1 기하평균은 1.006이다.
- **GEMV**: 그룹 독립 환산과 실제 GEMV 1,000회 비교, 8개 항목 모두 PASS.

### 12.2 §9 예측과 MC 비교

| $p$ | 구성 | 예측(count model) | MC | MC/예측 |
|---|---|---|---|---|
| $10^{-6}$ | DEC g8 $L=1$ | 3.96e-6 | 3.19e-6 | 0.81 |
| $10^{-6}$ | DEC g8 $L=4$ | 9.68e-5 | 7.72e-5 | 0.80 |
| $10^{-6}$ | TEC g12 $L=16$ | 1.27e-4 | 9.28e-5 | 0.73 |
| $10^{-6}$ | SEC g8 $L=1$ | 2.32e-3 | 2.13e-3 | 0.92 |
| $10^{-5}$ | TEC g12 $L=1$ | 1.61e-4 | 1.22e-4 | 0.76 |
| $10^{-5}$ | DEC g8 $L=1$ | 3.98e-3 | 3.22e-3 | 0.81 |
| $10^{-4}$ | QEC g4 $L=1$ | 0.027 | 0.022 | 0.81 |
| $10^{-4}$ | QEC g8 $L=1$ | 0.11 | 0.079 | 0.69 |
| $10^{-4}$ | TEC g12 $L=1/8$ | 9.10e-3 | 6.62e-3 | 0.73 |
| $10^{-4}$ | QEC g8 $L=1/8$ | 1.13e-4 | 7.55e-5 | 0.67 |
| $10^{-4}$ | QEC g4 $L=1/8$ | 2.44e-5 | 1.64e-5 | 0.67 |

count model은 보수적이다. 전체 MC/예측 중앙값은 SEC 0.92, DEC 0.81, TEC 0.75, QEC 0.70이다. 순위와 경향은 예측과 같다.

### 12.3 결론

1. **$L$이 가장 강한 손잡이다.** $p=10^{-6}$에서 $L$을 64 → 8 → 1 → 1/8로 줄이면 $P_{\mathrm{out}}$은 다음과 같이 떨어진다.
   - DEC g8: 2.2e-2 → 3.3e-4 → 3.2e-6 → 9.1e-8
   - TEC g8: 2.4e-3 → 5.2e-6 → 5.4e-9 → 2.4e-11

   $L=4096$은 무보호와 같다(≈0.65).
2. **비용 축이 둘이다.**
   - **MAJ 오버헤드**는 행렬로만 정해지고 $L$과 무관하다(SEC g32 11% – QEC g4 290%).
   - **출력당 partial-sum 읽기**는 $L$에 반비례한다($L=1/8$에서 4만–11만 회).
   - 그래서 MAJ 오버헤드만 보면 항상 $L=1/8$이 최선이다. 최종 $L$은 읽기 비용 모델이 있어야 정할 수 있다.
3. **목표별 최소 MAJ 오버헤드 구성**(95% 상한 기준)

   | $p$ | $P_{\mathrm{out}}\le10^{-6}$ | $P_{\mathrm{out}}\le10^{-9}$ |
   |---|---|---|
   | $10^{-6}$ | DEC g32 $L=1/8$ (24%) | TEC g16 $L=1/4$ (67%) |
   | $10^{-5}$ | TEC g12 $L=1/8$ (84%) | QEC g8 $L=1/8$ (167%) |
   | $10^{-4}$ | 없음(최선 QEC g4 $L=1/8$, 1.6e-5) | 없음 |

4. **CHECK 곱셈은 비대칭 $8\times b$가 낫다.** 기존 $b\times b$는 $P_{\mathrm{out}}$이 DEC g8에서 약 1.5배, TEC g12에서 약 2.3배 나쁘다. MAJ 오버헤드도 72%→106%, 84%→142%로 늘어난다.
5. **체크섬 계수 폭**: DEC g8 기준으로 13비트는 1.08배, 19비트는 1.6배 나쁘다.
6. **SDC**(틀린 출력 중 플래그 없는 비율, 중앙값): SEC 12%, DEC 0.34%, TEC 4.5e-6, QEC 0이다.

§10에 따라 최종 $g$·$L$·코드 선택은 이 결과만으로 정하지 않는다. 읽기 비용과 §11 후속 항목(상관 고장, 저장 오류 등)이 남아 있다.
