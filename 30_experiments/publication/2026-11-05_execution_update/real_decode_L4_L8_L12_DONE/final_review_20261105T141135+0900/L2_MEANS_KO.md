# 평균 L2

최종 완료 결과의 시행별 오차로 산술평균을 재계산했다. 큰 오차를 제거하거나 clipping/trim하지 않았다.

상대 평균: mean_i(sqrt(E_i/Q_i)); 절대 평균: mean_i(sqrt(E_i)). E_i=sum_j(output_ij-gold_ij)^2, Q_i=sum_j(gold_ij^2). sqrt(mean(E_i/Q_i))나 pooled norm ratio와 다르다.

실제 입력은 L마다 10개 고정 W/x쌍 × 2,000회 = 20,000회, 이전 난수 확인 실험은 각 L 2,000회다. 실제 입력의 혼합 평균은 기술 통계다. 기존 난수 L12 비교 결과는 없다.

| 입력 | L | 정책 | n | 평균 상대 L2 (%) | 평균 절대 L2 |
|---|---:|---|---:|---:|---:|
| random_fresh_Wx_each_trial | 4 | M0 | 2000 | 93.29164734 | 20853126.13574572 |
| random_fresh_Wx_each_trial | 4 | M1 | 2000 | 93.29164734 | 20853126.13574572 |
| random_fresh_Wx_each_trial | 4 | P0 | 2000 | 0.02156690 | 4824.21078071 |
| random_fresh_Wx_each_trial | 8 | M0 | 2000 | 93.29164734 | 20853126.13574572 |
| random_fresh_Wx_each_trial | 8 | M1 | 2000 | 93.29164734 | 20853126.13574572 |
| random_fresh_Wx_each_trial | 8 | P0 | 2000 | 0.09610154 | 21663.09590284 |
| real_decode_fixed_10_pairs | 4 | M0 | 20000 | 11635.70397735 | 21570733.65744369 |
| real_decode_fixed_10_pairs | 4 | M1 | 20000 | 11635.70397735 | 21570733.65744369 |
| real_decode_fixed_10_pairs | 4 | P0 | 20000 | 9.38869992 | 13751.16414963 |
| real_decode_fixed_10_pairs | 8 | M0 | 20000 | 11635.70397735 | 21570733.65744369 |
| real_decode_fixed_10_pairs | 8 | M1 | 20000 | 11635.70397735 | 21570733.65744369 |
| real_decode_fixed_10_pairs | 8 | P0 | 20000 | 25.94089318 | 47126.01753716 |
| real_decode_fixed_10_pairs | 12 | M0 | 20000 | 14058.48247474 | 26271127.70495357 |
| real_decode_fixed_10_pairs | 12 | M1 | 20000 | 14058.48247474 | 26271127.70495357 |
| real_decode_fixed_10_pairs | 12 | P0 | 20000 | 63.49049153 | 116023.40188908 |

평균은 큰 오차의 영향을 받는다. 실제 L4/P0는 완전 일치가 절반을 넘어 median이 0이지만 큰 잔류 오차가 존재해 평균 상대 L2는 약 9.39%다. M0/M1 DATA 결과가 같아 두 평균도 같다.

소스·실험 조건을 바꾸거나 새 시뮬레이션을 실행하지 않았으며 commit/push도 하지 않았다.
