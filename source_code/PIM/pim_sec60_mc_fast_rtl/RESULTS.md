# 결과 — SEC60 MC fast

선택 구성은 **short38**이다. 500MHz에서 정상1cycle=**2ns**, 정정 가능한 단일 DATA는
5cycle=**10ns**, 정상 II2cycle=**4ns**다. 기존 정상3·정정9~17·II4에서 줄었다.

권장1.8ns 최적화→실제2ns STA 매핑은 **45,209.666 NAND2 환산(45.210kGE)**,
setup WNS **+0.200006ns**, TNS0이다. 기존2ns 매핑41,623 대비 면적8.617% 증가다.
동일2ns 최적화 비교안 자체는44.830kGE이며, 별도 headroom 프로파일과 구분한다.

전체11개 구성 RTL·산술 검증과 합성을 완료했다. 기존 매핑과 새3개 실제 UMC
mapped graph의 전체 기능·프로토콜·사이클 검증도 모두 PASS다. 배치배선·SDF·물리 signoff는 포함하지 않는다. MC payload 버퍼는 코어 밖이다.

[전체 결과·검증 범위](../../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md) ·
[비교 CSV](../../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/comparison.csv) ·
[선택 매핑 metrics](../../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/evidence/selected_500mhz/metrics.json)

STEP2 사본에서도 `SYN/run.synthesis --period 2 --optimize-period 1.8`로 재현한다.
사본은 같은 소스의 독립 설치이며 원본 SEC60/SEC60_MC_BUFFER를 변경하지 않는다.
