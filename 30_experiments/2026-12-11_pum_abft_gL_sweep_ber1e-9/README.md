# 2026-12-11 PuM ABFT $g\times L$ sweep — $p_{\mathrm{MAJ}}=10^{-9}$–$10^{-4}$ + 무보호

**상태: DONE.**

**근거**
- 사용자 지시(2026-12-11): "했던 실험에, MAJ BER은 $10^{-9}$–$10^{-4}$까지 sweep하고, no protection도 포함해서 또 돌려줘."
- 기반 실험은 [EXP-20261211-01](../2026-12-11_pum_abft_gL_sweep/README.md)이다(요청 문서 [EXP-20261211-01](../../10_workspace/active/2026-12-11_pum_abft_gL_sweep_mc_request.md)).

**포인트**
- 3,760개 중 3,291개를 MC로 끝냈고, 469개는 SATURATED_SKIPPED다.
- 3,760개의 구성은 S2 2,912개, S3 672개, S4 160개, S0(무보호) 16개다.

**게이트**: 모두 통과했다. GEMV 직접 대조 8개 중 2개(같은 점의 CE와 DUE)는 약 2σ 차이로 DIFF다. 아래 "검증"에 설명했다.

요약 표와 그림은 [`results/summary.md`](results/summary.md)에 있다.

## EXP-20261211-01과 다른 점

| 항목 | EXP-20261211-01 | 이 실험 |
|---|---|---|
| $p_{\mathrm{MAJ}}$ | 7개($10^{-6}$–$10^{-4}$) | 16개($10^{-9}$–$10^{-4}$, decade당 1·2·5) |
| 무보호 | 해석식, G4 두 점($10^{-6}$, $2\times10^{-6}$)만 MC | **S0 단계**: $p$ 16개 모두 직접 MC |
| GEMV 직접 대조 점 | DEC_g8 $L$=8 $10^{-6}$, TEC_g16 $L$=8 $2\times10^{-6}$ | DEC_g8 $L$=8 $10^{-6}$, TEC_g16 $L$=512 $10^{-7}$ |
| G5(E1/E2 교차) | 96점 | 228점(같은 규칙이 새 $p$에도 적용됨) |

**S0(무보호)의 계산 방식**
- ABFT 없이 DATA lane만 계산한다. 곱셈은 같은 x-outer `multiplication_ab(8,8)`이고, 덧셈 트리도 같다.
- 멈춤 규칙은 E1과 같다(틀린 출력 200개 또는 출력 4.2e6개).

**그 밖의 설정**
- 그 밖의 것은 EXP-20261211-01과 같다: 오류 모델, 체크 위치, 디코더, E1/E2 규칙, 행렬, seed `20261211`.

**코드**
- [`code/`](code/)는 EXP-20261211-01의 코드를 복사해 고친 것이다.
- **바꾼 파일**: `analytic.py`(P_LIST), `sweep.py`(S0 단계, `--seed-cache`, `--verify-reuse`, 개발용 `--p`), `report.py`(무보호 표, 6개 $p$ 패널, REUSE gate), `plot_ber.py`(x축 $10^{-9}$부터, 무보호 MC 선, $L$마다 그림 한 장), `run.sh`.
- **바꾸지 않은 파일**: 엔진(`engine.py`), 디코더, µProgram, `selftest.py`는 그대로다.
- **표준 코드**: `source_code/PUM/maj_error_mc`(마지막 변경 `878efc9`)는 import만 했다.

## 실행

```bash
cd 30_experiments/2026-12-11_pum_abft_gL_sweep_ber1e-9/code
./run.sh                 # G0-G3 -> sweep -> report -> plot_ber (THREADS=64 기본)
./run.sh --resume        # 중단 후 이어서
SEED_CACHE= ./run.sh     # EXP-20261211-01 chunk 재사용 없이 전부 계산
```

**실행 시간과 환경**
- 2026-12-11 21:59 KST에 시작했다. G0–G3에 154초가 걸렸다.
- sweep은 22:01:52–2026-12-12 00:11:41(130분)이다. 새로 계산한 chunk는 81,650개다.
- 서버 `ubuntu`(AMD EPYC 9124, 64 workers), Python 3.10.12, NumPy 1.26.4, Matplotlib 3.9.1. 저장소 HEAD는 `24c03bc`다.

**EXP-20261211-01 chunk 재사용**
- seed는 (행렬, $L$, $p$ 비트, 추정기, class, chunk 번호)로 정해진다. 그래서 두 실험에 모두 있는 stream은 다시 계산해도 같은 결과가 나온다.
- `--seed-cache`로 그 chunk 26,513개를 가져와 썼다. 쓴 chunk는 이 실험의 `chunks.jsonl`에도 `"src": "seed"` 표시로 복사했다.
- **검증**: 실행 전에 무작위로 고른 45개(E1, E2, G4xo, G4wo, GEMV 각 9개)를 다시 계산해 비교했다. cpu 시간을 뺀 모든 통계가 같아야 통과하는 조건이고, 45/45 같았다(REUSE gate).
- **결과**: $p\ge10^{-6}$ 포인트의 결과는 EXP-20261211-01과 같다.

**원시 출력**
- `30_experiments/runs/2026-12-11_pum_abft_gL_sweep_ber1e-9/`(189 MB, 서버 로컬, git 제외).
- 들어 있는 것: `chunks.jsonl`, `point_stats.jsonl`, `reuse_verified.json`, 로그, `run_meta.json`.

**실행 후 수정**: 그림 코드의 하한 clamp(1e-18)를 없애고 그림과 summary를 다시 만들었다. MC 결과와는 무관하다.
- 이 clamp 때문에 $10^{-18}$ 아래 값이 $10^{-18}$에 붙어 그려졌다.
- 그 바람에 $p\le10^{-8}$ Pareto 표의 끝 항목도 잘못 나왔다.

## 검증

전체는 [`results/validation.csv`](results/validation.csv)에 있다.

| 게이트 | 결과 |
|---|---|
| G0–G3 | 104/104 PASS (EXP-20261211-01과 같은 검사) |
| ANALYTIC (count model 포팅 vs `rel3.cs`) | PASS, 최대 상대오차 4.9e-4 |
| REUSE | 45/45 같음, PASS |
| G4 (무보호 vs 2026-12-09 functional) | 4/4 PASS |
| G5 (E1/E2 95% 구간 겹침) | 13/228 불일치(5.7%, 기준 ≤10%), PASS. E2/E1 기하평균 1.009, $z$ 표준편차 1.05 |
| GEMV 직접 대조 | DEC_g8 4/4 PASS. TEC_g16 $L$=512 $10^{-7}$은 P_kernel·SDC PASS, CE·DUE DIFF |

**GEMV DIFF 설명 (TEC_g16 $L$=512 $p=10^{-7}$)**
- **관측**: x를 공유하는 실제 GEMV 1,000회에서 DUE 비율은 0.530 [0.499, 0.561]이다. 그룹 독립 환산값은 0.562로 구간을 살짝 벗어났다. P_kernel(0.528 vs 0.558)은 구간 안이다.
- **분해**: GEMV당 DUE 그룹 수의 분산/평균은 1.00이다(Poisson). P(틀린 그룹 없음)도 0.472로, Poisson 예측 0.467과 같다. 그래서 그룹 독립 가정 자체는 성립한다.
- **차이의 원인**: 평균 DUE 그룹 수(0.767±0.028 vs E2 0.824, 약 2σ)에 있다. G5 전체에서 E2에 편향이 없으므로 통계적 요동으로 본다.

## 주요 결과

$P_{\mathrm{out}}$은 출력 원소 하나가 틀릴 확률이다.

**1. 무보호(S0, 직접 MC).** 4K GEMV 출력 하나에 DATA MAJ가 1,171,366개 있다. 그래서 $p=10^{-9}$에서도 출력의 약 0.1%가 틀린다.

| $p$ | $10^{-9}$ | $10^{-8}$ | $10^{-7}$ | $10^{-6}$ | $10^{-5}$ 이상 |
|---|---|---|---|---|---|
| $P_{\mathrm{out}}$ | 9.8e-4 | 1.13e-2 | 0.101 | 0.655 | ≈1 |

MC/count model은 0.84–0.97이다. 마스킹으로 5–15% 줄어든다.

**2. 낮은 BER에서 $P_{\mathrm{out}}\propto p^{t+1}$.** $10^{-9}$와 $10^{-7}$ 사이의 기울기(log-log)는 g8 행렬에서 SEC 2.00, DEC 3.00, TEC 4.00, QEC 5.00이다($L$=1/8, 1, 64 모두). $p$를 10배 낮추면 SEC는 100배, QEC는 10만 배 좋아진다. [`fig_pout_vs_ber_by_L/`](results/fig_pout_vs_ber_by_L/)의 그림들이 이것을 보여 준다(예: [$L$=1](results/fig_pout_vs_ber_by_L/fig_pout_vs_ber_L1.png)).

**3. 목표별 최소 MAJ 오버헤드 구성.** S2·S3에서 95% 상한이 목표 이하인 구성 중 오버헤드가 가장 작은 것이다. 괄호는 (오버헤드, $P_{\mathrm{out}}$)이다.

| $p$ | $\le10^{-6}$ | $\le10^{-9}$ | $\le10^{-12}$ | $\le10^{-15}$ |
|---|---|---|---|---|
| $10^{-9}$ | SEC_g32 $L$=64 (11%, 6.7e-7) | SEC_g16 $L$=1/8 (19%, 6.9e-10) | DEC_g32 $L$=4 (24%, 7.6e-13) | DEC_g32 $L$=1/8 (24%, 8.9e-16) |
| $10^{-8}$ | SEC_g32 $L$=1 (11%, 7.6e-7) | DEC_g32 $L$=4 (24%, 7.6e-10) | DEC_g32 $L$=1/8 (24%, 8.9e-13) | TEC_g16 $L$=1 (67%, 2.3e-16) |
| $10^{-7}$ | DEC_g32 $L$=4 (24%, 7.6e-7) | DEC_g32 $L$=1/8 (24%, 8.9e-10) | TEC_g16 $L$=1/2 (67%, 3.1e-13) | QEC_g8 $L$=1 (167%, 9.8e-17) |
| $10^{-6}$ | DEC_g32 $L$=1/8 (24%, 8.9e-7) | TEC_g16 $L$=1/4 (67%, 4.6e-10) | QEC_g8 $L$=1/2 (167%, 6.8e-13) | 없음 |
| $10^{-5}$ | TEC_g12 $L$=1/8 (84%, 5.6e-7) | QEC_g8 $L$=1/8 (167%, 6.8e-10) | 없음 | 없음 |
| $10^{-4}$ | 없음 | 없음 | 없음 | 없음 |

**4. 낮은 BER에서는 체크를 드물게 해도 된다.** 목표를 만족하는 가장 큰 $L$(괄호는 출력당 partial-sum 읽기)을 g8 행렬로 보면 다음과 같다.

| $p$ | 목표 | SEC_g8 | DEC_g8 | TEC_g8 | QEC_g8 |
|---|---|---|---|---|---|
| $10^{-9}$ | $\le10^{-6}$ | 256 (39) | 4096 (2) | 4096 (2) | 4096 (2) |
| $10^{-9}$ | $\le10^{-9}$ | 1/4 (25,599) | 256 (46) | 4096 (2) | 4096 (2) |
| $10^{-8}$ | $\le10^{-6}$ | 2 (5,119) | 256 (46) | 2048 (5) | 4096 (2) |
| $10^{-8}$ | $\le10^{-9}$ | 없음 | 8 (1,534) | 128 (110) | 512 (30) |
| $10^{-7}$ | $\le10^{-6}$ | 없음 | 8 (1,534) | 64 (222) | 256 (62) |
| $10^{-7}$ | $\le10^{-9}$ | 없음 | 1/2 (18,430) | 8 (1,790) | 32 (510) |

$L$=4096은 출력이 완성된 뒤 한 번만 체크한다는 뜻이다. $p=10^{-9}$이면 DEC 이상은 그것만으로도 $P_{\mathrm{out}}\le10^{-6}$이다.

**5. MC/count model 비율은 $p$와 무관하다.** 중앙값은 SEC 0.92, DEC 0.80, TEC 0.74, QEC 0.69다. $p\le10^{-7}$에서도 $p\ge2\times10^{-7}$에서도 같다(SEC 0.916 vs 0.921, QEC 0.693 vs 0.698). count model에 코드별 상수를 곱하면 넓은 범위에서 MC를 예측할 수 있다.

**6. ablation과 SDC.** 경향은 EXP-20261211-01과 같다. 새 $p$의 값은 [`summary.md`](results/summary.md) §6–7에 있다.

## 주의사항

**E2 추정의 성격 (낮은 $p$)**
- 낮은 $p$의 결과는 대부분 E2(조건부 MC)다. E2에서 "체크 구간에 $t+1$개 이상 lane이 오염될 확률"은 MAJ 수로 정확히 계산한다.
- MC로 구하는 것은 "그 사건이 생겼을 때 출력이 틀릴 비율"이고, $p$가 작으면 이 비율은 $p$에 거의 의존하지 않는다.
- 그래서 결과 2의 기울기 $t+1$은 MC가 독립적으로 확인한 것이라기보다, 이 분해에서 나오는 성질이다.
- 직접 MC(E1)와의 교차 검증(G5)은 $\lambda\in[0.005,0.05]$인 점에서 했다. 낮은 $p$에서는 주로 큰 $L$의 점들이다.
- E2는 한 그룹에 사건이 두 번 겹치는 항을 무시한다. 그 상대 오차는 $\lambda$ 정도이고, 낮은 $p$에서는 더 작아진다.

**E2 class 생략**: $\lambda$의 1% 미만인 class는 생략하고 count model 기여를 더했다. 예를 들어 DEC_g8 $L$=1에서 생략분은 $P_{\mathrm{out}}$의 1.3%이고, $p$와 무관하다.

**표현 범위**: $10^{-30}$ 근처 값(QEC $p=10^{-9}$)은 그 자체로 의미가 있다기보다, 이 모델에서 MAJ 오류가 사실상 문제가 되지 않는다는 뜻으로 읽어야 한다. 모델 밖의 오류원이 지배하게 된다.
- 모델 밖의 오류원: 저장 오류, 데이터 이동, 호스트 읽기, 상관 고장.

**그 밖의 주의사항**은 EXP-20261211-01 README와 같다.
- E1 구간은 약 10% 좁을 수 있다.
- SATURATED_SKIPPED는 실행하지 않고 추론한 값이다.
- sym ablation의 의미도 그 README에 적혀 있다.

## 결과 파일

| 파일 | 내용 |
|---|---|
| [`results/summary.md`](results/summary.md) | gate 표, 무보호 표, $p$ 16개 각각의 $P_{\mathrm{out}}$ 표(행렬 × $L$), Pareto 표, MC/count 비율, ablation, SDC |
| [`results/points.csv`](results/points.csv) | 포인트 × 추정기 1행(3,988행). 무보호는 `config=UNPROTECTED`, `stage=S0`이다. |
| [`results/e2_classes.csv`](results/e2_classes.csv) | E2 class별 조건부 결과 |
| [`results/validation.csv`](results/validation.csv) | G0–G5, ANALYTIC, REUSE, G4, GEMV |
| [`results/diagnostics.csv`](results/diagnostics.csv) | 사건당 틀린 출력 분포, 복호 상태, 오류값 분포 |
| [`results/fig_pout_vs_ber_by_L/`](results/fig_pout_vs_ber_by_L/) | $P_{\mathrm{out}}$ 대 MAJ BER, $L$마다 한 장(16장, `fig_pout_vs_ber_L<L>.png`, 1/8은 `L1-8`). 2×2 패널 = SEC/DEC/TEC/QEC, 선 = $g$, 회색 파선 = 무보호 MC, 점선 = $10^{-6}$. y축은 모든 그림에서 $[10^{-12}, 1]$로 같다. $10^{-12}$ 아래 점은 축 밖이며, 패널마다 그 개수를 적었다. `code/plot_ber.py`로 만들고, `--L`, `--ymin`으로 바꿀 수 있다. |
| [`results/fig_pout_vs_overhead.png`](results/fig_pout_vs_overhead.png), [`results/fig_pout_vs_reads.png`](results/fig_pout_vs_reads.png) | $p$ = $10^{-9}$, $10^{-8}$, $10^{-7}$, $10^{-6}$, $10^{-5}$, $10^{-4}$에서 $P_{\mathrm{out}}$ 대 비용과 Pareto front |
