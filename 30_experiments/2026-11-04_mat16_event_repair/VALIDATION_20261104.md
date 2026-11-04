# 11월4일 event counter 수정 재검증

기존 LC31 실패를 보존하고 64비트 checked counter·종류별 ledger·실제 ACK 시점 DRAIN·refresh deadline/phase를 수정했다. 수정 commit은0123611이다.

실제 gem5 재검증은 PASS다.

| 검증 | 실제 결과 |
|---|---|
|LC/GB 이동|8case,read/write bursts3408/1704,event peak1986|
|정정 checkpoint|256offers×2epochs=512,PASS/정정/DUE/표현불가 각128|
|capture/feedback|132608/81920bursts,event peak87268|
|Q16|관측 peak3,물리 payload capacity16 유지|
|최종 DRAIN ACK|data events/read entries/write entries/internal reads/ledger 불일치 모두0|

통계 reset 전후와 DRAIN 후 CPU/refresh가 계속 실행되므로 ROI created-completed나 dump시점 live gauge가0일 필요는 없다. ACK snapshot과 lifetime ledger conservation을 검증한다. 이 카운터는 simulator 예약 bookkeeping이며 하드웨어 Q16이나 corrector 개수를 늘린 결과가 아니다.

새 run은 `runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/`이다. 현재 작은 native GEMV15case를 진행하며 모두 통과하면4096² L4/L8/L12×4modes와 cancellation/tail 대조6case로 넘어간다. 정확한 현재 상태는 해당 manifest와 native_smoke/native_full receipt가 기준이다. 실패는 보존하고 다음 단계로 넘어가지 않는다.

기존 MASK·직렬 DDR 이동·500MHz 정정 서비스 및 manual-refresh power/energy MODEL 경계는 유지한다. EXP-20261104-01의 별도 L12 faulted-state 계약 연구와 과거 MC/native fault graph 호환성은 이번 정상 계산·protocol 재검증과 구별한다.
