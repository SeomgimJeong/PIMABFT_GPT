# Claims and Evidence

## 2026-11-15 — 전체 입력 요구와 보장 구분

- **CONFIRMED requirement:** [59 DATA + 5 CHECK의 전체 입력·scale 지원](../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md).
- **SUPPORTED algebraic input packing:** exact sum3 + modular position2는 모든 signed INT8 W와 UINT8 scale의 CHECK operand를 표현한다.
- **Conditional arithmetic statement, not selected input restriction:** 정확한 정상 정수 관계가 성립하면 p배수가 아닌 임의 오류량을 정정한다. 이를 긴-L native 동작 완료로 승격하지 않는다.
- **OPEN:** 모든 입력에서의 긴-L 정상 ACC32 처리, 배수 예외 제거, native semantics/RTL/PPA.
- 사용자가 거부한 입력 제한·scale 구조·certificate 통과 전제의 결과는 현행 설계 근거와 권고에서 제거했다.

## 2026-11-05 수정 PIM 요청의 근거 경계

[새 요청](../30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md)은실제W/X·p_eff1e-12…1e-9·L>32를사용한다. g13/29/61의정적H3/역할소유권과확률가중치만검사했으며새실제input fault결과는없다. 작은g자체가hard정정불가라는주장은하지않는다. q≤1과exact폭/상태가조건이며이전g4gate도통과했다. p0새gate및혼합오류실행으로확인해야하고LP6/HBM native성능은OPEN이다.

## 2026-11-05 오류 확률의 단위와 노출 계산

- **SOURCE-VERIFIED:**ApproxABFT operation-output bit BER1e-10…1e-6,ReaLM완성GEMM선택bit30의p1e-8…1e-2,ECC-PIM bit/refresh lower-bound model1.4e-8은서로다른단위다. [원문·code pin·확인한계](../30_experiments/2026-11-05_pim_error_probability_sweep/SOURCES.md).
- **SUPPORTED analytical MODEL:**g13/B8의CHECK/tail포함ACC bit주입기회98,369,536,b1e-8의기대0.983695flip/GEMV. 이는injection-event이며DUE/SDC발생률이아니다. [계산과검증](../30_experiments/2026-11-05_pim_error_probability_sweep/probability_design.json).
- **SUPPORTED conditional bound:**이미hard1심볼이오염된tuple에다른soft1심볼이남으면SECDED는DUE이며동시정정을보장하지않는다. fixedtotalexposure/alwaysvisiblehard에서는짧은L이wholeGEMVhard+one-soft충돌확률을낮추지않을수있다.
- **OPEN/PROPOSED:**LP6/HBM nominal per-lane physicalp,제안grid의채택,실제mixed-fault품질/yield/nativeperformance. 새faultMC/native/GPU0회이며이미완료한permanent-only결과를혼합결과로승격하지않는다.

## 2026-11-05 PIM SECDED 검토의 조건부 근거

- **SUPPORTED under exact integer and q≤1:** H=[K|-I3] 임의3열 독립인 compact code가 미지1DATA/CHECK심볼 정정·2심볼DUE를 보장한다. [K·구조·검증](../30_experiments/2026-11-04_pim_secded_study/study/coefficients/candidates.json). q는 물리 lane이 같은 그룹에서 오염시키는 역할 수이며 범용 shared-input/control fault 보장이 아니다.
- **PASS deterministic functional MODEL:** synthetic4K²의1920조건(1880실제오염+40padding)최종exact복원, base128raw보존·trusted외부merge·고정lane5fault함수. [case감사](../30_experiments/2026-11-04_pim_secded_study/study/mapping/full_functional/envelope.json). 물리확률·실모델·native성능으로해석하지않는다.
- **MEASURED generic prototype only:**4구성합성/88고정입력fixtureSAT. [합성경계와표](../30_experiments/2026-11-04_pim_secded_study/study/hardware/RTL_SYNTHESIS_KO.md). buffer/queue/patch/fitguard/feedback·PDK/MHz와전수formal은범위밖이다.
- **PROPOSED:**g13/g29주비교,wideL4096및짧은segment,balanced/mixednative실행. g29scalar범위검증을전체4K고장성공으로승격하지않는다. 유일최적g/L은미확정이다.

## 2026-11-01 — CS-1 단일 p 및 DEC 확장 상태

- **사용자 결정:** 신규 주 실험 p1.7e-6, SEC/DEC/TEC의 추가 g,L 평가. [인계/증거 경계](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md).
- **구조 검증:** 선언된15개 SEC/DEC/작은TEC 행렬의 정확 square minors 검사. [preflight](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/preflight.json). 이는 코드 선형독립성만 확인하며 DEC producer/decoder 통합, MC 품질, RTL/native timing 증거가 아니다. 새 MC0회.
- **OPEN:** fresh fixed-n2000에서 per-cell/epsilon 성공확률99%의 단측95% 하한, DEC latency/actual repair/area, 큰TEC 지원 및 물리 오류 분포 이전.

Use this file to connect paper claims to evidence.

| Claim ID | Candidate claim | Status | Required evidence | Current evidence | Gaps |
|---|---|---|---|---|---|
| Q30-01 | DEC/TEC supports small g and larger L with final E2<=1% at99/95/90% success | OPEN empirical frontier; conditional model evidence | Actual A/B/C arithmetic, decoder, input populations, fault sampling and confidence bounds | [EXP30-03 analytical bounds](../30_experiments/2026-10-30_dec_tec_quality_frontier/analysis/README.md) | No new full-WX or large-matrix execution; gamma/width/guard assumptions are not workload measurements |
| Q30-02 | Correction improves final quality over raw output in the retained tiny fixture | SUPPORTED only for the named fixed-F records | Paired raw/TEC final sums and independent reference | [M1 no-correction reanalysis](../30_experiments/2026-10-30_dec_tec_quality_frontier/validation/raw_no_correction.json), M4 N16 g4 L4 | Not M0 cost baseline, DEC result or IID-BER population success; large matrices remain OPEN |
| Q29-01 | Same-output cancellation reduces actual final error; averaging signed errors across outputs/runs can hide large errors | SUPPORTED, mathematical | Final error definition | [§3](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md#3-오차가-상쇄되면-좋은가에-대한-정리) | Hardware/model distributions still unmeasured |
| Q29-02 | GEMV relative L2≤1% generally preserves model accuracy | HYPOTHESIS, not established | Per-op and full-model validation on fixed quantized baseline | Literature uses different noise units/models; [§7–8](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | No universal safe threshold or current PIEC model result |
| Q29-03 | Group error budget can imply global relative L2 bound | SUPPORTED conditionally | Valid B_G and B_G≤ε/(1+ε)·norm(ŷ_G) | Triangle inequality, [§5](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | TEC out-of-radius events do not provide a small deterministic B_G |
| Q29-04 | Small g/bit checkpoints provide lower-cost quality-preserving PuD | HYPOTHESIS | Actual decoder residuals, yield, model quality and complete external-corrector cost | Prior discussion analytical table only, [§10](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | Width/trace reproduction, actual quality, finite resources OPEN |

Status examples: HYPOTHESIS, PARTIAL, SUPPORTED, REJECTED.
