# 2026-12-11 PuM INT8 4K GEMV 그룹 ABFT $g\times L$ sweep MC (EXP-20261211-01)

**상태: DONE.** 요청 문서 [EXP-20261211-01](../../10_workspace/active/2026-12-11_pum_abft_gL_sweep_mc_request.md)의 모든 단계(G0–G5, S2, S3, S4, GEMV)를 실행했다.
- 포인트 1,638개 중 1,169개를 MC로 끝냈다.
- 나머지 469개는 SATURATED_SKIPPED다. 같은 행렬·$p$에서 더 작은 $L$의 E1 하한이 0.99 이상이라 실행하지 않았다.
- 게이트는 모두 통과했다.

요약 표와 그림은 [`results/summary.md`](results/summary.md)에 있다.

## 구성

- **문제**: 4096×4096 INT8 GEMV를 UINT8 zero-point로 계산한다. 그룹 크기 $g$, 체크 간격 $L$, 코드 강도 $t$(SEC/DEC/TEC/QEC)를 sweep한다.
  - **행렬**: 14개다(SEC g4–32, DEC g4–32, TEC g4–16, QEC g4·g8).
  - **$L$**: 1/8, 1/4, 1/2, 1, 2, …, 4096이다.
  - **$p_{\mathrm{MAJ}}$**: 1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4이다.
- **연산 모델**: pipeDRAM µProgram을 비트 단위로 실행한다.
  - **DATA**: x-outer `multiplication_ab(8,8)`(232 MAJ)를 쓴다.
  - **CHECK**: `multiplication_ab(8,b)`(29b MAJ)를 쓰고, CHECK weight는 $R''=KW'+255N^-$다.
  - **오류**: 모든 MAJ 출력이 확률 $p$로 독립적으로 뒤집힌다.
- **체크 위치**
  - $L\ge1$이면 곱 $L$개가 합쳐진 트리 단계에서 첫 체크를 하고, 이후 merge마다 체크한다.
  - $L<1$이면 곱셈의 outer loop $8L$개마다 체크한다. 이 시점의 DST는 $W\cdot(x \bmod 2^{j+1})$이다. 곱셈이 끝난 뒤에는 merge마다 체크한다.
  - 호스트 디코더는 $H=[K\,|\,-I]$에 대해 정확한 정수 연산으로 최소 가중치 해를 찾는다. 해가 유일할 때만 정정하고, 범위 검사도 한다.
- **추정기**: 해석 $\lambda\le0.05$인 포인트는 E2(조건부 MC)를, 그 밖은 E1(직접 MC)을 쓴다. 96개 포인트는 둘 다 돌려서 교차 검증(G5)했다.
  - **E1**: 틀린 출력 200개 또는 출력 4.2e6개에서 멈춘다.
  - **E2**: class당 표본 2e4개 이상을 모은 뒤, 틀린 출력 200개 또는 표본 2e5개에서 멈춘다. $\lambda$의 1% 미만인 class는 생략하고 해석값을 더한다.
  - 멈춤은 chunk prefix 기준이라 worker 수와 무관하게 결과가 같다.
- **코드**: [`code/`](code/)에 이 실험 전용 코드가 있다.
  - 표준 코드 `source_code/PUM/maj_error_mc`(마지막 변경 `878efc9`)의 `bitsim`과 `pipedram_uprog`를 `sys.path`로 import만 했고, 표준 코드는 수정하지 않았다.
  - `matrices.json`은 [`10_workspace/active/2026-12-11_pum_checksum_config/matrices.json`](../../10_workspace/active/2026-12-11_pum_checksum_config/matrices.json)과 같은 파일이다(sha256 `ef885365…5b7513b3`).

| 파일 | 역할 |
|---|---|
| `uprog_ab.py` | `multiplication_ab(nA,nB)` µProgram과 outer-loop segment 분할 |
| `analytic.py` | count model. `rel3.cs`의 Python 포팅이며 CSV와 4.9e-4 이내로 일치한다. |
| `decoder.py` | $H=[K\,|\,-I]$ 정수 디코더 |
| `engine.py` | bit-plane 시뮬레이터. 64 그룹을 한 배치로 돌리고 E1·E2를 모두 처리한다. |
| `selftest.py` | 게이트 G0–G3 |
| `sweep.py` | 계획, 병렬 실행, 멈춤 규칙, resume, G4·G5·GEMV 검증 |
| `report.py` | `validation.csv`, `diagnostics.csv`, `summary.md`, 그림 생성 |
| `plot_ber.py` | $P_{\mathrm{out}}$ 대 MAJ BER 그림(`results/fig_pout_vs_ber.png`) |
| `run.sh` | G0–G3 → sweep → report 순서로 실행 |

## 실행

```bash
cd 30_experiments/2026-12-11_pum_abft_gL_sweep/code
./run.sh                 # 전체 실행 (THREADS=64 기본)
./run.sh --resume        # 중단 후 이어서 (캐시된 chunk 재사용, 새 chunk만 계산)
```

- **seed**: `20261211`. chunk마다 (stream, chunk 번호)로 키를 만든다.
- **실행 시간**
  - 2026-12-11 19:26 KST 시작. 자체 검증 G0–G3에 156초가 걸렸다.
  - sweep은 19:29:29–21:02:47(93.3분), chunk 28,310개였다.
- **환경**: 서버 `ubuntu`(AMD EPYC 9124, 64 workers), Python 3.10.12, NumPy 1.26.4, Matplotlib 3.9.1. 저장소 HEAD는 `3180e45`다.
- **원시 출력**: `30_experiments/runs/2026-12-11_pum_abft_gL_sweep/`(서버 로컬, git 제외).
  - `chunks.jsonl`, `point_stats.jsonl`, 로그, `run_meta.json`이 있다.
- **실행 후 재생성**: 21:04에 `sweep.py --resume`으로 출력을 다시 만들었다. 새 chunk는 0개였다.
  - **이유**: Wilson 구간의 하한이 $k=0$에서 정확히 0이 되도록 고쳤다. 원래는 GEMV SDC 0/1000 행이 기대값 0에 대해 하한 2e-19로 DIFF가 됐다.
  - **결과 영향**: 추정값과 CI 열은 바뀌지 않았다. `chunks_discarded` 열은 resume 경로에서 다르게 세져서 원 실행 값으로 되돌렸다.
  - **메타데이터**: 재생성이 `run_meta.json`을 덮어써서, 원 실행 값을 로그로 복원했다(`note` 필드). 재생성 기록은 `run_meta_regen.json`에 있다.
- **그림 수정**: `report.py`에서 그림의 $P_{\mathrm{out}}$ 하한 clamp를 1e-12에서 1e-18로 내렸다.
  - 1e-12 아래 QEC 점들이 한 높이에 겹쳐 보였고, $p=10^{-6}$ MAJ 오버헤드 Pareto 표의 마지막 항목이 잘못 뽑혔다.
  - MC 결과 자체와는 무관하다.

## 검증

전체 표는 [`results/validation.csv`](results/validation.csv)에 214행으로 있다.

| 게이트 | 내용 | 결과 |
|---|---|---|
| G0 | 행렬 superregular(모든 minor ≠ 0), `multiplication_ab` 전수·무작위 검사, MAJ 공식, `run_prog` = `bitsim.execute` | 24/24 PASS |
| G1 | $p=0$에서 234개 (코드, $L$) 조합의 체크 7,974만 개 모두 신드롬 0, 출력 정확 | PASS |
| G2 | 강제 오류 주입. $\le t$개는 항상 정정, $t+1$개 결과 기록, 범위 검사 경로 | 77/77 PASS |
| G3 | 시뮬레이터 MAJ 수 = 해석 class별 MAJ 수 | 2/2 PASS |
| ANALYTIC | Python count model과 `rel3.cs` CSV 비교(1,750행) | PASS (최대 상대오차 4.9e-4) |
| G4 | 무보호 gemv4k를 2026-12-09 functional 결과와 비교($p$=1e-6: 0.6557 vs 0.6556; 2e-6: 0.8762 vs 0.8762). W-outer 순서도 일치한다. | 4/4 PASS |
| G5 | E1과 E2의 95% 구간 겹침(96 포인트) | PASS (7/96 불일치 = 7.3%, 기준 ≤10%) |
| GEMV | 그룹 독립 가정으로 환산한 GEMV 전체 CE/DUE/SDC/P_kernel과, x를 공유하는 실제 GEMV 1,000회 비교(DEC_g8 L=8 1e-6, TEC_g16 L=8 2e-6) | 8/8 PASS |

**G5 세부.**
- 96개 포인트 전체에서 E2/E1의 기하평균은 1.006이다. 코드 종류별로는 DEC 0.99, SEC 1.02, TEC 1.01, QEC 1.01이다.
- $z=\ln(E2/E1)/\mathrm{SE}_{E1}$은 평균 0.08, 표준편차 1.12다. 체계적 편향은 보이지 않는다.
- 유일하게 $|z|>3$인 점은 SEC_g4 $L=1$ $p=2\times10^{-6}$($z=3.8$)이다.
  - 이웃 SEC_g4 포인트에서 E2/count model은 0.91–0.92로 일정하다.
  - 이 점의 E1만 0.67로, 이웃 E1의 0.80–0.98보다 낮다. 그래서 E1 쪽의 통계적 요동으로 본다.
  - 이 점은 $\lambda\le0.05$라 결과표에는 E2 값이 들어간다.
- 표준편차가 1.12라서, E1의 cluster-Wilson 구간은 실제보다 10% 정도 좁을 수 있다.

## 주요 결과

$P_{\mathrm{out}}$은 출력 원소 하나가 틀릴 확률이다. 플래그 여부와 상관없이 값이 다르면 틀린 것으로 센다. 무보호 기준값은 $p=10^{-6}$에서 0.656, $10^{-5}$ 이상에서 약 1이다.

1. **$L$이 가장 강한 손잡이다.** $L$을 줄이면 체크 구간 안에 쌓이는 오류가 줄어 $P_{\mathrm{out}}$이 급격히 떨어진다. 예를 들어 $p=10^{-6}$에서 다음과 같다.

   | 행렬 | $L=64$ | $L=8$ | $L=1$ | $L=1/8$ |
   |---|---|---|---|---|
   | DEC_g8 | 2.2e-2 | 3.3e-4 | 3.2e-6 | 9.1e-8 |
   | TEC_g8 | 2.4e-3 | 5.2e-6 | 5.4e-9 | 2.4e-11 |

   - $L=4096$(마지막에 한 번만 체크)은 모든 행렬에서 무보호와 같다(≈0.65).
2. **비용 축이 둘이다.**
   - **MAJ 오버헤드**(CHECK MAJ / DATA MAJ)는 행렬만으로 정해지고 $L$과 무관하다. SEC_g32 11%에서 QEC_g4 290%까지 분포한다.
   - **출력당 partial-sum 읽기**는 $L$에 반비례한다. $L=1/8$이면 4만–11만 회다.
   - 그래서 MAJ 오버헤드 축의 Pareto front는 사실상 모두 $L=1/8$ 점이다. 읽기 축에서는 같은 읽기 수에서 QEC가 가장 낮다.
3. **목표별 최소 MAJ 오버헤드 구성.** 95% 상한이 목표 이하인 구성 중에서 고른 결과다(S2·S3).

   | $p$ | $P_{\mathrm{out}}\le10^{-6}$ | $P_{\mathrm{out}}\le10^{-9}$ |
   |---|---|---|
   | 1e-6 | DEC_g32 $L$=1/8 (24%, 8.9e-7) | TEC_g16 $L$=1/4 (67%, 4.6e-10) |
   | 1e-5 | TEC_g12 $L$=1/8 (84%, 5.6e-7) | QEC_g8 $L$=1/8 (167%, 6.8e-10) |
   | 1e-4 | 없음. 최선은 QEC_g4 $L$=1/8의 1.6e-5 | 없음 |

   - GEMV 전체 기준 $P_{\mathrm{kernel}}$(출력 4096개 중 하나라도 틀림)은 대략 $4096\times P_{\mathrm{out}}$ ÷ (사건당 틀린 출력 수)다. 예: DEC_g32 $L$=1/8 $p$=1e-6에서 $P_{\mathrm{out}}$ 8.9e-7, $P_{\mathrm{kernel}}$ 1.4e-3.
4. **count model은 보수적이다.** MC/count model 중앙값은 SEC 0.92, DEC 0.81, TEC 0.75, QEC 0.70이다. 마스킹과 오류 상쇄 때문에 실제가 더 낫다.
5. **CHECK 곱셈은 asym($8\times b$)이 낫다.** 기존 $b\times b$ 방식(sym)과 비교한 결과다.
   - sym은 $P_{\mathrm{out}}$이 DEC_g8에서 약 1.4–1.5배, TEC_g12에서 약 2.0–2.3배 나쁘다.
   - MAJ 오버헤드도 72%→106%, 84%→142%로 늘어난다.
6. **체크섬 계수 폭.** DEC_g8에서 13비트(compact_prior)는 12비트 대비 약 1.08배, 19비트(positive_moment)는 약 1.6배 나쁘다.
7. **SDC**(틀린 출력 중 플래그 없는 비율, 중앙값)는 SEC 12%, DEC 0.34%, TEC 4.5e-6, QEC 0이다.

## 주의사항

- **E2 근사**: 서로 다른 class의 사건이 한 그룹에서 동시에 일어나는 항을 무시한다. 상대 오차는 약 $\lambda$(≤0.05)다.
- **E2 구간**: class별 정규 SE에, 틀린 출력이 0개인 class마다 $3/n$ 상한을 더한다. 생략한 class(λ의 1% 미만)의 해석값은 점추정과 상한에 더하고 하한에서는 뺀다. 그래서 구간이 비대칭이다.
- **E1 구간**: 그룹을 cluster로 보는 Wilson 구간(유효 표본 수 사용)이다. G5를 보면 실제보다 약 10% 좁을 수 있다.
- **SATURATED_SKIPPED**: 실행하지 않고 추론한 값(≥0.99)이다. 표에서 `≥0.99*`로 표시했다.
- **G5 대상**: 요청의 G5 범위($\lambda\in[0.005,0.05]$, 해석 $P_{\mathrm{out}}\ge3\times10^{-5}$)에 필수 8개 점을 더했다. DEC_g8 $L$=8 $p$=1e-6은 $\lambda<0.005$지만 필수 점이라 넣었다.
- **sym ablation**: x를 $b$비트로 zero-extend한 기존 `multiplication(b)`(MAJ $4b^2-3b$)를 쓴다. 곱 $2b$비트 중 덧셈 트리에는 하위 $b+8$비트만 들어간다.
- **범위 밖**: MABM 원소 폭(32비트), 저장 오류, 데이터 이동 오류, 호스트 디코더 오류는 포함하지 않았다.

## 결과 파일

| 파일 | 내용 |
|---|---|
| [`results/summary.md`](results/summary.md) | 게이트 표, $p$별 $P_{\mathrm{out}}$ 표(행렬 × $L$), Pareto 표, MC/count model 비율, ablation, SDC |
| [`results/points.csv`](results/points.csv) | 포인트 × 추정기 1행(1,734행). 요청 §7.4 열에 진단 열을 더했다. |
| [`results/e2_classes.csv`](results/e2_classes.csv) | E2 class별 조건부 결과 |
| [`results/validation.csv`](results/validation.csv) | G0–G5, ANALYTIC, GEMV 검증 |
| [`results/diagnostics.csv`](results/diagnostics.csv) | 사건당 틀린 출력 분포, 복호 상태, 오류값 분포 |
| [`results/fig_pout_vs_ber.png`](results/fig_pout_vs_ber.png) | $P_{\mathrm{out}}$ 대 MAJ BER($p_{\mathrm{MAJ}}$). 행 = $L$(1/8, 1, 8, 64), 열 = SEC/DEC/TEC/QEC, 선 = $g$. `code/plot_ber.py`로 만든다(`--L`로 행 변경). SATURATED_SKIPPED 점은 그리지 않았다. |
| [`results/fig_pout_vs_overhead.png`](results/fig_pout_vs_overhead.png), [`results/fig_pout_vs_reads.png`](results/fig_pout_vs_reads.png) | $P_{\mathrm{out}}$ 대 비용(MAJ 오버헤드, 출력당 읽기)과 Pareto front |
