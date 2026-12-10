# SEC60 MC low-latency RTL — 2026-11-11

사용자가 `SEC60_MC_500MHz_VSC_Handoff.md`를 참고해 계수·설계를 재검토하고,
사이클을 줄인 새 RTL, 날짜·시간 STEP2 사본과 GitHub 게시를 명시적으로 요청했다.
기존 설계와 다른 실험의 로컬 변경은 보존한다.

선택안은 **short38**이다. max-8 논리 계수는 기준310d1fd와 같으며 SHA256은
`0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`다.
max-7 CHECK/R은 직접 재사용할 수 없다. DATA60/CHECK4 signed32, `C=lo+256hi`,
MC 원본 보존과 패치 반환이라는 동일 경계에서 DATA 복사 버퍼를 추가하지 않았다.

- 정상1cycle/2ns, 정정 가능한 단일 DATA5cycle/10ns, 정상 II2cycle/4ns.
- 1.8ns 최적화→실제2ns STA·DDC:45.210kGE, setup WNS+0.200006ns, TNS0.
  기존2ns 기준41.623kGE 대비8.617% 증가다. 동일2ns 최적화11개 비교는 별도로 보존했다.
- 독립 정수/Fraction 모델·11개 RTL 구성·실제 UMC mapped3개 graph와 기존 graph,
  input poison/backpressure/MC 지연/mixed turnover/reset 검증 PASS.
- 새 STEP2 독립 사본에서 기본 verify와 native 합성을 재실행해 동일 결과를 확인했다.

[소스/실행](../../source_code/PIM/pim_sec60_mc_fast_rtl/README.md) ·
[설계 검토](../../source_code/PIM/pim_sec60_mc_fast_rtl/DESIGN_REVIEW.md) ·
[전체 결과](../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md) ·
[비교 CSV](../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/comparison.csv).

서버 사본:
`/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/2026-11-11_210851_SEC60_MC_FAST_500MHz`.
`SYN/run.synthesis --period 2 --optimize-period 1.8`로 권장 매핑을 재현한다.

정수 SEC 기능과 표준셀 코어의 배치배선 전 nominal setup 결과다. MC buffer/port,
실제 SRAM 반환·patch 적용·payload 이동, 추출 기생·전체 PVT·물리 signoff,
실제 DRAM 공정 주파수 보장, 기존 실제 W/X의 max-8 신뢰성 재평가는 포함하지 않는다.
다중 오류 alias와 CHECK_CANDIDATE 의미는 기존 SEC와 같다. 새 scheduler나 다른
Monte Carlo/gem5 실행을 시작하지 않았다.
