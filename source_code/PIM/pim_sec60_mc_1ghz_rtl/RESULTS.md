# 결과 — 1GHz SEC60 MC decoder

선택 구성 `native-flat`: **정상1cycle/1ns, DATA 정정5cycle/5ns, 정상 II2cycle/2ns**.
UMC28 SSGWC0.9V/125°C, 최적화0.9ns→실제1ns STA에서 **66,688 NAND2 환산**,
setup WNS **+0.100ns**, TNS0이다. 기존500MHz 권장 매핑 대비 면적47.509% 증가다.

carry-select·prefix·추가 산술 파이프라인과 산술식 표현을 비교했다. 최종1GHz에서는
추가 파이프라인 없이 합성기의 산술 추론을 사용한다. 기존500MHz RTL도1ns 재합성으로
통과했으므로, 1GHz가 새 알고리즘만의 효과라고 주장하지 않는다.

최종12개 구성 VCS 전체 회귀, 선택안 Icarus/VCS 대조, 실제 UMC netlist 전체 검증
모두 PASS다. 물리 signoff·SDF·실제 MC SRAM latency는 포함하지 않는다.

[전체 결과](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md) ·
[비교 CSV](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/comparison.csv) ·
[검증 요약](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/evidence/final_validation_summary.json) ·
[선택 STA](../../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/evidence/synthesis/selected/metrics.json)
