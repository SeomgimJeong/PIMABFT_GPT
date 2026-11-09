# PIM 최대 1회·2회 재시도: 최종 결과

**DONE · 전체 결과 검증 PASS.** 2026-11-09 14:18:00–14:57:52 KST, 총 39분 52초, 39 workers로 수행했다. 실제 OPT decode의 4096×4096 INT8 W/x와 동결된 최초 오류 draw 48,000개를 재사용했다. 보호는 SECDED DATA g+CHECK3, B8/ACC32 모델이다. g=13/29/61 × 7개 L × 고장 6종 × 정책 3개 × 오류율 4점의 총 1,512행이다. 내부 재시도 반복과 paired 정책을 독립 GEMV 표본으로 더하지 않는다.

최대 2회 재시도는 1차 뒤에도 DUE인 구간만 다시 계산한다. 같은 영구 고장과 lane을 유지하고 일시 오류 위치만 새로 뽑는다. 1회 정책은 기존 1,008행과 결과가 일치하는지 확인했다. 원래 C++ 산술과 정정기를 그대로 사용했다.

## DUE와 작업량

아래는 p_eff=10^-9에서 고장 종류별 최악값이다. 각 metric은 자체 최악 모드를 취한다. 실제 고장 발생 비중을 혼합한 시스템 확률과 구분한다. MAC 비율은 원래 DATA+CHECK 보호 연산 대비 재시도 추가분이다.

|g/L|정책|최악 DUE (%)|DUE 최악 모드|최악 추가 wave MAC (%)|
|---|---|---:|---|---:|
|61/4096|SECDED_NO_RETRY|7.263523|ACC_bit0_stuck1|0|
|61/4096|SECDED_RETRY_ONCE|0.008392382|ACC_bit0_stuck1|0.1108729|
|61/4096|SECDED_RETRY_TWICE|9.32636e-06|ACC_bit0_stuck1|0.1109963|
|29/512|SECDED_NO_RETRY|4.13138|ACC_bit0_stuck1|0|
|29/512|SECDED_RETRY_ONCE|0.0003096265|ACC_bit0_stuck1|0.007425426|
|29/512|SECDED_RETRY_TWICE|2.269492e-08|ACC_bit0_stuck1|0.007425971|
|13/64|SECDED_NO_RETRY|2.266387|ACC_bit0_stuck1|0|
|13/64|SECDED_RETRY_ONCE|1.042864e-05|ACC_bit0_stuck1|0.0004537355|
|13/64|SECDED_RETRY_TWICE|4.763571e-11|ACC_bit0_stuck1|0.0004537376|

g61/L4096에서 1회→2회 최악 DUE는 약 900분의 1로 줄었다. 두 번째 재시도의 추가 작업량도 작았다. 전체 PIM latency는 아직 측정하지 않았다. 작은 g/L의 더 낮은 DUE는 평상시 CHECK 연산과 더 많은 검사 횟수까지 함께 평가해야 한다. 최종 g/L 최적점과 품질 목표는 미확정이다.

## L2와 NMSE

relative L2=||y_hat-y||₂/||y||₂, absolute L2=||y_hat-y||₂, NMSE=relative L2²다. 평균 NMSE는 평균 relative L2의 제곱과 다르다. 아래 mean은 비율이며 1=100%다.

|g/L|정책|최악 전체 mean relative L2|최악 반환조건부 mean relative L2|
|---|---|---:|---:|
|61/4096|SECDED_NO_RETRY|425.134|0|
|61/4096|SECDED_RETRY_ONCE|0.4786677|4.008988e-11|
|61/4096|SECDED_RETRY_TWICE|0.0005329065|4.012167e-11|
|29/512|SECDED_NO_RETRY|232.1226|0|
|29/512|SECDED_RETRY_ONCE|0.01713348|0|
|29/512|SECDED_RETRY_TWICE|1.258007e-06|8.035118e-21|
|13/64|SECDED_NO_RETRY|111.1086|0|
|13/64|SECDED_RETRY_ONCE|0.0005219534|2.509926e-16|
|13/64|SECDED_RETRY_TWICE|2.386212e-09|2.510494e-16|

**전체 완료 평균은 거부된 DUE의 진단용 raw 벡터까지 포함한다.** 반환 평균은 accepted 결과만의 조건부 평균이며 분모가 다르다. 작은 반환 평균과 큰 전체 평균은 DUE에서 드문 큰 오차가 남았음을 보여준다. 이번에는 각 leaf의 exact SSE/Q/sparse DATA delta를 저장해 모든 오차를 다시 집계할 수 있다.

**2회 재시도 후에도 SDC가 남을 수 있다.** 이미 잘못 통과한 결과는 재시도하지 않으며, 새 재시도에서 작은 SDC 추정치가 추가될 수 있다. 예를 들어 g61/L4096/ACC_sign_stuck1의 SDC는 1회 5.5940e-15, 2회 5.5972e-15의 GEMV당 covered 추정치다.

## 전체 표와 그림

- [전체 원본 summary1512행](results/campaign_20261109T141800_607816+0900/summary.csv)
- [오류 확률](results/campaign_20261109T141800_607816+0900/error_rates.csv) / [L2·SSE·NMSE](results/campaign_20261109T141800_607816+0900/l2_errors.csv) / [비용](results/campaign_20261109T141800_607816+0900/retry_costs.csv)
- [동일조건 정책별 비교504행](analysis/paired_comparison.csv) / [최악모드 envelope252행](analysis/worst_mode_envelopes.csv)
- [Excel 전체 결과](analysis/PIM_retry_L2_results.xlsx), [그림 PDF](analysis/DUE_and_L2_vs_L.pdf)

![DUE and mean L2 versus L](analysis/DUE_and_L2_vs_L.png)

## 검증과 해석 범위

6,000/6,000 raw chunk 검증, exact sparse delta→SSE/Q 수치 재계산, 독립 Decimal의 다단계 이항 가중 및 1,512행 재구성과 기존 1,008행 parity가 PASS했다. 결과 검증은 149,081,244개의 수치 leaf 검사를 수행했다. 이를 독립 GEMV 표본 수로 세지 않는다. Decoder 재실행 검증과 보고서 검증은 범위를 구분한다.

**확률과 평균에는 finite Monte Carlo 표본오차가 남는다.** sampling CI는 계산하지 않았고 tail-only upper는 생략된 이항 tail만 더한 값이다. 극소 수치를 그 수준의 통계 보증으로 사용하면 안 된다. 기능 B8/ACC32 모델이며 물리 BER, native timing, PDK 면적, 모델 PPL의 측정 결과와 구분한다.

재현과 원격 raw 경로는 [README](README.md), 검증은 [독립 결과 검증](results/campaign_20261109T141800_607816+0900/independent_audit.json)과 [게시 검증](analysis/PUBLICATION_VERIFICATION.json)을 따른다. 대형 raw/chunk stats·R_cache·모델·ELF는 원격에 보존하고 소형 보고서·검증·해시와 실행 코드를 게시한다. 이번 게시에서 생략한 raw를 다시 전수 읽거나 새 MC를 실행하지 않았다.
