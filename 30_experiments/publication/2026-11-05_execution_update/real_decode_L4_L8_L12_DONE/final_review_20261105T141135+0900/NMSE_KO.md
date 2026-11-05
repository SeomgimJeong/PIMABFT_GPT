# NMSE 분석: 정답 출력 에너지 정규화

각 시행의 NMSE_i = E_i/Q_i = ||yhat_i-y_i||_2^2 / ||y_i||_2^2. 본문의 평균 NMSE = (1/n) sum_i NMSE_i. E는 최종 4096개 출력 전체의 SSE, Q는 오류 없는 원래 정수 W@x의 squared norm이다. Q=0인 표본은 없다.

이는 mean(relative L2)의 제곱과 다르며, sum(E)/sum(Q)라는 별도 pooled energy ratio와도 다르다. NMSE.csv에는 후자도 이름을 구분해 보존했다. 실제 10개 fixture는 동일 2,000회씩 반복해 이번 평균은 fixture별 평균의 균등 평균과 같다. 결과는 10개 고정 입력의 기술 통계다.

| 입력 | L | 정책 | n | 평균 NMSE | 10log10(평균 NMSE) [dB] |
|---|---:|---|---:|---:|---:|
| actual_decode | 4 | M0 | 20000 | 42726.47934 | 46.306971 |
| actual_decode | 4 | M1 | 20000 | 42726.47934 | 46.306971 |
| actual_decode | 4 | P0 | 20000 | 54.37370524 | 17.353889 |
| actual_decode | 8 | M0 | 20000 | 42726.47934 | 46.306971 |
| actual_decode | 8 | M1 | 20000 | 42726.47934 | 46.306971 |
| actual_decode | 8 | P0 | 20000 | 77.96907292 | 18.919224 |
| actual_decode | 12 | M0 | 20000 | 61412.37503 | 47.882559 |
| actual_decode | 12 | M1 | 20000 | 61412.37503 | 47.882559 |
| actual_decode | 12 | P0 | 20000 | 194.5332302 | 22.889938 |
| previous_random | 4 | M0 | 2000 | 1.969299321 | 2.943117 |
| previous_random | 4 | M1 | 2000 | 1.969299321 | 2.943117 |
| previous_random | 4 | P0 | 2000 | 1.806375248e-05 | -47.431920 |
| previous_random | 8 | M0 | 2000 | 1.969299321 | 2.943117 |
| previous_random | 8 | M1 | 2000 | 1.969299321 | 2.943117 |
| previous_random | 8 | P0 | 2000 | 0.0002895565136 | -35.382667 |

실제 L4/P0의 상위 2개 시행이 전체 20,000회 NMSE 합의 99.024462%를 차지한다. 두 시행의 저장된 전체 출력 4096좌표와 gold에서 E/Q를 직접 재계산하고 raw SHA를 검증해 일치했다. 큰 오차를 제외하거나 clipping하지 않았다. NMSE는 정규화한 squared error 비율이므로 1을 초과할 수 있다.

선행 PuDGhost와 수치를 직접 비교하려면 정규화 분모, matrix/workload/fault model 및 중앙값/기하평균/산술평균의 집계 방법을 먼저 일치시켜야 한다. 본 결과를 해당 논문의 동일 정의·동일 조건 NMSE라고 주장하지 않는다.

이전 난수는 L4/8의 fresh-random 확인 실험 각 2,000회만 사용하고 benchmark는 제외했다. 실제 입력은 L마다 20,000회이다. 새 시뮬레이션, source 수정, commit/push는 수행하지 않았다.
