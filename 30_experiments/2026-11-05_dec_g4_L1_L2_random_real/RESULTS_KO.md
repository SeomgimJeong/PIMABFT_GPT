# DEC g4 L1/2 실제·난수 완료 결과 — 2026-11-06

**DONE 44,000/44,000회,5,500/5,500job, 오류 기록0.** 11월6일08:16:17KST에 종료했다. [최종 결과 게시·입력/분모·검증](../publication/2026-11-06_local_L1_L2_and_gem5/README.md), [모든 평균L2/NMSE·quantile](../publication/2026-11-06_local_L1_L2_and_gem5/L1_L2_DONE/report/quality.csv), [1/2/3%와 CI](../publication/2026-11-06_local_L1_L2_and_gem5/L1_L2_DONE/report/cuts.csv), [최종 보고서](../publication/2026-11-06_local_L1_L2_and_gem5/L1_L2_DONE/report/report.md).

이전 실제 L4/8/12와 동일한 고정10쌍을 각L·각pair2,000회씩40,000회 실행했고, fresh uniform signed INT8 W/x를 각L2,000회씩4,000회 추가했다. 두 모집단은 합치지 않는다. 실제 DATA/CHECK seed는 이전L4/8과도 일치함을20,000pair/rep기록에서 확인했다. 새 난수는 기존 Nov2 난수와 같은 분포이지만 seed namespace가 달라 paired가 아니다.

P0의 vector 상대L2≤1/2/3% 관측 비율은 실제10pair 혼합에서 L1=99.280/99.515/99.655%,L2=96.545/97.630/98.295%다. 난수는 L1/L2 모두 세cut에서2,000/2,000이다. 실제 혼합은 기술 통계이며 pair별 CI는CSV를 따른다. 100% 관측을 실제 실패확률0으로 해석하지 않는다. 평균 상대L2와 mean(E/Q)의NMSE, pooled energy는 별도 열이다.

M0/M1/P0의 최종 vector132,000개(정수 좌표540,672,000개)를 독립 감사한 뒤 각job을DONE으로 처리했다. 게시 때 모든5,500 audit/execution/config SHA와raw 크기/mtime/inode가 최종 보고서의 증거와 일치함을 확인했다. 원시chunk·fullvector·random input bindings는원래run에 보존했고, Git에는 모든시행 metrics와raw SHA inventory·seed/job 계획·보고서·검증을 저장했다. 내부 전체node 상태를 사후 전수 재구성한 결과 또는 native AP/AAP/PPL 결과는 아니다.
