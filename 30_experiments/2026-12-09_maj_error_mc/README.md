# 2026-12-09 PuM MAJ 오류 corruption sweep

**상태: DONE.** 무보호 PuM 커널에서 MAJ 결과 비트 오류 확률 $p$에 따른 출력 corruption 확률을 구했다. 기본 세팅 18개 × 모델 2개 × $p$ 7개 = 252개 포인트를 모두 완료했다.

## 구성

- **코드**: 표준 코드 [`source_code/PUM/maj_error_mc`](../../source_code/PUM/maj_error_mc/README.md)의 기본 설정(`run_mc.py`)을 그대로 사용했다.
  - 오류 모델, MAJ 계수 방식, GEMV 매핑 가정은 그 README에 정리되어 있다.
  - 실행 당시 코드는 커밋 전 상태(HEAD `95ee89e` + 미커밋 변경)였다. 같은 코드는 이후 `308edf0`에 커밋됐고, 그 뒤로 바뀌지 않았다.
- **명령**: `./run.sh`
  - 64 workers, seed `20261209`
  - $p$ = 1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4
  - 모델: `count`(MAJ 개수 기반, 상한)와 `functional`(pipeDRAM µProgram을 비트 단위로 실행)
- **trial 수**:
  - count 모델은 포인트당 $10^7$
  - functional 모델의 기본값은 $10^7$이고, 큰 커널은 줄였다: row_add8 $10^5$, row_mul8 $2\times10^4$, dot64 $2\times10^6$, dot4k $2\times10^5$, gemv256 $2\times10^4$, gemv1k 2,000, gemv4k 1,000, gemv4k_acc32 500, gemv4k_p32 50
- **실행**: 2026-12-09 20:31:41–20:36:15 KST, 274초, chunk 14,826개, 서버 `ubuntu`(EPYC 9124, 64 threads)
- MAJ 개수는 pipeDRAM commit `3844b6b`의 µProgram에서 셌다.

## 결과 파일

| 파일 | 내용 |
|---|---|
| [`results/2026-12-09.csv`](results/2026-12-09.csv) | 포인트별 결과(252행). 열 설명은 표준 코드 README의 "출력" 절에 있다. |
| [`results/2026-12-09_maj.csv`](results/2026-12-09_maj.csv) | 세팅별 MAJ 개수 내역 |
| [`results/2026-12-09.json`](results/2026-12-09.json) | 실행 메타데이터(설정, seed, 시간, 상태) |

## 주요 결과

`P_kernel`은 커널 1회의 출력 중 1비트라도 틀린 trial의 비율이고, `P_out`은 출력 원소 하나가 틀린 비율이다.

| setting | $p$ | count P_kernel | functional P_kernel | count P_out | functional P_out |
|---|---:|---:|---:|---:|---:|
| add8 | 1e-6 / 1e-5 / 1e-4 | 2.16e-5 / 2.46e-4 / 2.42e-3 | 2.15e-5 / 2.11e-4 / 2.17e-3 | = P_kernel | = P_kernel |
| mul8 | 1e-6 / 1e-5 / 1e-4 | 2.26e-4 / 2.31e-3 / 2.30e-2 | 2.20e-4 / 2.19e-3 / 2.14e-2 | = P_kernel | = P_kernel |
| div8 | 1e-6 / 1e-5 / 1e-4 | 2.09e-4 / 2.07e-3 / 2.06e-2 | 6.78e-5 / 6.22e-4 / 6.29e-3 | = P_kernel | = P_kernel |
| row_add8 (65,536 원소) | 1e-6 | 0.793 | 0.760 | 2.40e-5 | 2.19e-5 |
| dot4k | 1e-6 / 1e-5 | 0.690 / 1 | 0.657 / 0.9997 | = P_kernel | = P_kernel |
| **gemv4k** | 1e-6 / 1e-5 / 1e-4 | 1 / 1 / 1 | 1 / 1 / 1 | 0.690 / 1 / 1 | 0.656 / 0.9996 / 1 |
| gemv4k_acc32 | 1e-6 | 1 | 1 | 0.739 | 0.711 |
| gemv4k_p32 | 1e-6 | 1 | 1 | 1 | 0.9997 |

- **4K×4K GEMV**: MAJ가 $4.80\times10^9$개다. 그래서 sweep 전 구간에서 GEMV 결과가 100% 깨진다. 출력 하나 기준으로도 $p=10^{-6}$에서 약 66%(functional)가 틀린다.
- **논리 마스킹**: count와 functional의 차이가 곧 마스킹 효과다.
  - add8 약 10%, mul8 약 5%로 작다.
  - div8은 약 70%로 크다.
  - gemv4k_p32는 곱의 상위 32비트를 만드는 MAJ가 출력에 닿지 않아, 출력당 기대 MAJ 오류가 16.8개($p=10^{-6}$)인데도 출력 corruption이 0.9997에 그친다.
- **범위 밖**: 이 결과는 무보호 기준이다. 저장 오류, 데이터 이동 오류, ABFT 검사·정정은 포함하지 않았다.
- **후속 sweep 제안**: GEMV 단위로 corruption이 0과 1 사이로 바뀌는 구간은 $p\sim10^{-10}$ 근방으로 추정되며, 이번 sweep 범위 밖이다. 확인하려면 더 낮은 $p$로 별도 sweep이 필요하다.
