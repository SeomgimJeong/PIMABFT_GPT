# Open Questions

## 2026-11-15 — 모든 입력·scale에서 59+5

[확정 요구사항](../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md).
모든 INT8 W/x·UINT8 scale에서 긴 L의 정상 overflow/wrap을 처리하면서 arbitrary INT32 SEC가 가능한가?
완전 정정이 불가능하면 정확히 어떤 modulus 배수 예외가 남으며 오정정을 어떻게 막는가?
작은 입력·특정 scale·공약수·trace별 인증 성공으로 이 질문을 대체하지 않는다.
추가 PIM pass 없이 가능한 범위와 decoder 비용은 OPEN이다.

## 2026-11-05 최신 PIM 평가 질문

[EXP-20261105-02](../30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md)의g13/29/61·L64…4096·p_eff1e-12…1e-9범위에서실제OPT decode값의masking·상쇄와hard+soft 충돌을반영하면정확복구/품질/yield·전체비용이어떻게달라지는가? 작은g비교와원인별cell분해는이번주그리드에서제외한다. 새input/injector/tailgate는미실행이며그룹별q≤1조건을먼저확인한다. 아래이전확률/작은g제안은역사적검토로보존한다.

## 2026-11-05 PIM MAC와 작은 soft/cell 오류 확률

[단위·문헌·sweep제안](../30_experiments/2026-11-05_pim_error_probability_sweep/README.md). LP6/HBM의측정per-lane rate는미확보이며현재grid는sensitivity다. 향후실제전압/공정/clock/온도/refresh조건에서측정·보정한rate와spatial/temporal상관을어떻게적용할것인가?

H1에작은ACC/cell오류를더하면어떤역할·그룹에겹치며DUE/yield와최종L2가어떻게변하는가? g13/g29와작은g4/g5의추가CHECK노출·normal서비스·repair/queue/full-drain을포함하면선택이바뀌는가? 짧은L의wholeGEMV충돌감소를가정하지않고실제상태와support로확인한다. 기존PuD참고p와가정한낮은p_MAJ를구분한다. 새campaign실행은미승인/미실행이다.

## 2026-11-05 PIM SECDED 후속 판단

[현재 자료와 VSC 지시](../30_experiments/2026-11-04_pim_secded_study/README.md). 사용자 요구는 한 영구 lane의 그룹 SECDED이며 LP6/HBM은 미정이다. g13/g29를 제안 주 비교군으로 두되 실제 ISA·finite service를 보고 고른다.

1. g29 balanced/mixed2/2/2lowering이전체4K영구lane·실제OPT operand·scale계약에서도exact한가? scalar와기존base128결과만으로전이하지않는다.
2. bank당PU/output ACC수와bankset·lockstep·mask/reset/readout/hold가무엇인가? g13role-bank배치와g29혼합bank의CHECK추가phase를어떻게실행하는가?
3. full-Nwidecollector와짧은resetsegment/trustedmerge에서g/L별normal·alarm·queue·patch·최종drain비용은얼마인가? 기존genericcore합성에없는비용을포함한다.
4. 최종corrector위치·공유수·clock/PDK제약과전체area/timing은무엇인가? corecell수만으로정하지않는다.

새실험실행이나scheduler변경은이번게시로승인되지않는다. 기존PuD주질문·완료결과·승인상태를보존한다.

## 최신 판단 질문 — CS-1 DEC 포함, 2026-11-01

p1.7e-6에서 완전 PUM SEC/DEC/TEC 중 어떤 g,L이1/2/3% 최종 상대L2에99% 성공확률을 만족하면서 추가 지연·정정 횟수·회로 크기를 줄이는가? [신규 인계](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md). DEC의2심볼 정정·산술 폭·피드백 통합은 미검증, 큰TEC는 미지원이며 사전 minor 검사와 MC 결과를 구분한다. g/L 최대값 자체는 최적화 결론이 아니다. 물리 CS calibration/native timing/PDK area는 계속 OPEN이다.

## Current experiment boundary — user instruction, 2026-10-30

[Approved bounded VSC task](../30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md): which largest tested L and smallest g achieve whole-GEMV final relative L2<=1% at99/95/90% success with DEC/TEC and raw DUE passthrough? Compare full-product checkpoints with separately named bitplane alternatives; show true unprotected M0 and matched-trace M1 alongside both codes. How much do same-output cancellation, width, input norms/populations, p and miscorrection change the boundary? Which candidate is Pareto-efficient in total arithmetic, storage, traffic and finite shared-corrector resources?

Actual large-matrix full-WX rates remain OPEN. Conditional bitplane sufficient bounds do not prove failure outside their certified cells. The earlier proposed1% numeric target is now the selected experimental criterion, not a model-accuracy guarantee. Execution of EXP-20261030-03 is authorized within its stated limits; old no-new-run language below does not block it.

## Immediate decision — T=0 external-corrector grouping/checkpoints, 2026-10-29

**CONFIRMED research focus; numerical selection OPEN.** [Full instruction](../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md).

| Question | Required output |
|---|---|
| Which g,L for each M,N and t? | Same-baseline selection table with whole-GEMV target, feasible/infeasible region and reason; no fixed g=8 or percentage-of-N assumption |
| How do wide checksum operations affect the choice? | Per-check weight/ACC/syndrome width, actual or labelled-model MAJ/movement/storage and fault exposure |
| What separate-corrector resources are needed? | Normal capture/check cost, error-dependent correction/writeback, transfer bandwidth, finite service/queue/buffer sensitivity |
| Which claims are already supported? | Separate ideal radius probability from actual exact/DUE/SDC; reuse relevant receipts and name only decisive missing evidence |

Keep exact INT T=0 and PuD no retry, SEC/DEC/TEC/QEC, faultable data/checks. External corrector is the baseline; executing correction inside PuD is a later/occasional fallback. T>0 is deferred. Broader codes, bit-frontier/CRT/cone alternatives and old PIM/FP/erasure questions below are not new prerequisites. Resolve the table first and identify at most one smallest next task; no new run/scheduler approval.

## Quality and implementation questions — 2026-10-29 follow-up

[Plan and metric definitions](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md). First resolve the smallest unknown: actual post-decoder residual size and return rate in the existing baseline. Then ask which per-operation distributions meet a measured model-quality budget; whether h=1/2/4 preserves a valid prefix/restoration at acceptable cost; and whether input-LSB/MSB protection is needed. E2=1% and accuracy loss 0.5%p are proposed search points. Runtime B_G certificates require an actual valid error bound; radius probabilities cannot supply one for arbitrary miscorrection. Report unconditional quality success and yield, not only accuracy on accepted cases.

## Historical and parallel questions — not the current nightly agenda

## Latest execution questions — 2026-10-27 follow-up

[Approved VSC request](../30_experiments/2026-10-27_pum_throughput_ber_request/README.md) supersedes conflicting simulator-selection/native-C2M/DEC-TEC-only entries below. Questions now are: (1) how to port C2M RCA+ECC parity lifecycle and replay to the same MIMDRAM without uncounted encoding/copy costs; (2) actual PIEC SEC/DEC/TEC/QEC code widths/decoder/correctable event rates and checkpoint tradeoff; (3) same-base p0 and BER-dependent throughput/goodput; (4) PIM61+3 functional F→Q and hard-lane support, **without choosing a PIM simulator yet**. All are implementation/measurement questions, not proven capabilities. EXP-20261027-02/03/04 APPROVED, NOT RUN. PIEC PuM no retry/INT and PIM no erasure remain.

Track unresolved design and evaluation questions here.

Each entry should include:
- Question
- Why it matters
- Current hypotheses/options
- Evidence needed
- Status
- Related files

## 2026-10-27 currently open: PIM 61+3, PuD DEC/TEC and checkpoint correction

[Meeting](../10_workspace/meetings/2026-10-27_pim_pud_decisions.md) · [Worked analysis](../10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md). Older sections preserve prior r3/erasure/FP discussion; conflicting prior objectives are superseded.

| Question / status | Why and decisive evidence |
|---|---|
| User-confirmed PIM 1PU/bank × 4 lanes, 61+3: single instruction or two bank sets? **EXECUTION OPEN; lane count CONFIRMED** | Edge 4-lane PU is the chosen design, not a finalized Edge spec. Mobile LdMAC is an even/odd 8-bank set with four-lane PU. Need command/register/activation schedule, group placement, actual concurrent lanes and pipeline timing. |
| Can one hard physical lane affect ≤1 (data or checker) output symbol per group over full GEMV? **OPEN** | Trace lane owners, W/R loads and K reuse; SECDED r3 only protects unknown *single-symbol* error, not arbitrary lane fanout. Check q_g=2 rejection and q_g≥3 miscorrection witnesses. |
| Where does PIM correction happen? **OPEN** | Complete group 61+3 and checker result access before commit; PU/bank shared output-register stage vs OD-ECC-adjacent vs controller/host; wiring, read/writeback, data bandwidth, throughput and decoder area. OD-ECC correction circuitry is not automatically an ABFT decoder. |
| How many bits and how much storage? **OPEN** | For signed INT8 and C_i=(1,i,i²), i1..61, R needs minimum signed 14/19/25 bits; then calculate INT4/8 W, x INT8/16, accumulator and H arithmetic, packing and alternatives with proven rank. Compare ideal 3/61 coefficient count, actual bit and allocation overhead. |
| What is PuD's 99% metric? **OPEN** | Define p per MAJ, workload n, tested p range; report unconditional exact success vs conditional correction given ≥1 injected error, DUE and wrong acceptance. A single MAJ event can damage >1 symbol. |
| Where can PuD checkpoint a valid syndrome? **OPEN** | Completed numeric partials with aligned W/x prefix and R=CW, live y/z visibility, trusted reference and recoverable state. For a raw MAJ microstep, derive a separate invariant or use a later numeric boundary. Measure extra checker MAJs and errors in checks. |
| PuD r,m/DEC/TEC tradeoff and correction hardware? **OPEN** | r4 DEC and r6 TEC require rank; r5 DEC+extra1 reject/r7 TEC+extra1 reject are stronger alternatives. Model binomial primitive errors then trace symbol support, checkpoint window length, no-retry DUE, bank-level OD-ECC-adjacent access/writeback/area. |
| INT T=0 or T>0? **OPEN** | Correct equation with width/overflow/scale model and exact decoder first. Test threshold acceptance, false negatives, algebraic reassociation/quantization, different row coefficients. T>0 loses exact zero-syndrome guarantee unless a separate proof is given. |
| Which simulators? **OPEN** | Inspect Ramulator2.1 LPDDR6 base + minimal GEMV PIM extension, existing PIMsimulator GEMV or HBM3-PIM as labeled proxies, and MAJ trace + MIMDRAM PuD timing. No native LP6-PIM GEMV or PuD area/throughput number established. |

**Scope exclusions:** no FP validation, erasure campaign, checksum-only extra physical MAC lanes, or PuD retry in the current study. Previous completed MODEL and proposals remain historical; no new scheduler change or run authorization from this text.

## PIM hard-lane SECDED / erasure+DED and PuM correction objective — 2026-10-23

- **Confirmed study goals:** PIM uses group-local symbol SECDED before trustworthy permanent MAC-lane diagnosis, then e=1 erasure correction plus up to two additional unknown-symbol error detections/rejections. PuM targets higher corrected-event coverage for defined operation/migration errors using smaller logical groups and appropriate intermediate checks. Both study paths retain r=3 logical checksum rows per group and the 13–17+ bit precision search.
- **PIM gate:** Does full GEMV data/checker lane reuse produce q_g≤1 per group even before first diagnosis? Who independently confirms and protects physical lane identity, current mapping and e=1 support? What fallback handles persistent faults outside the supported group pattern? r=3 erasure+DED does not also correct an additional unknown error.
- **PuM gate:** Specify physical operation/migration fault sites and persistence before injecting; trace group-local data+check support q_g and detect any common-source/reference moves that keep syndrome zero. Which group boundaries and intermediate observation/checkpoints maximize safely corrected *events*, including all affected groups, under a realistic storage/bit-serial/data-movement/recovery budget?
- **Evidence needed:** exact H column ranks incl. corrupted checks; before/after-diagnosis and PuM stage fault campaigns with group-level and trial-level corrected/rejected/wrong-accepted/miscorrected outcomes; measured or modeled b_R=13–17+ storage/packing, MAC/PuM bit-plane, transport, rollback and retry cost. FP threshold/quality calibration remains deferred.
- **Status:** user-selected objectives and GitHub recording, **not verified capabilities, a complete PuM fault catalogue, or permission to execute heavy runs**.
- **Related:** [new objective discussion](../10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#7-사용자-확정-연구-목표-pim-hard-error와-pum-연산migration-오류의-분리), [research context D24](../RESEARCH_CONTEXT.md), [handoff](../10_workspace/CURRENT.md).

## Three checksum rows per group and 13–17+ bit precision — 2026-10-23

- **Confirmed study baseline:** r=3 independent logical checksum rows per group for PIM and applicable linear PuM ABFT checks; compare R widths 13,14,15,16,17 and above. This selects neither a physical checksum-lane count nor a final bit width.
- **Questions:** Which C and group mapping yield the required full-rank H=[C|-I_3] including faultable checksum results under a reused physical lane? For each chosen group and numerical format, which common or per-row widths store R=CW with acceptable range/error, and what accumulator/syndrome widths and scale are needed? What is the real stored and executed cost in PIM versus PuM?
- **Conditional bounds:** exact full-spark r=3 can detect up to3 symbols in detect-only mode, or correct1 and safely reject2. Diagnosed e=1 allows either e1+t1 correction (no guaranteed extra rejection) or e1 correction plus two additional unknown-error rejections. A lane affecting multiple symbols/group must be counted at its full support.
- **Evidence needed:** coefficient rank/representability checks; width sweep 13–17 and >=18 where needed (including mixed per-row widths); normal/fault residual, false alarms, accepted wrong results/miscorrection, retry; storage packing, PIM MAC/data movement and PuM bit-serial/bit-plane cost. For C=(1,i,i²), G30, signed INT8 W, the three exact coefficient widths are 13/17/22 bits, so 13–17 alone cannot represent all three rows exactly.
- **Status:** study direction CONFIRMED by user; coefficient design, map, numerical threshold calibration, native/FP/PuM validation and server/GPU runs OPEN. Existing FP threshold/quality calibration remains DEFERRED, with no new experiment approved.
- **Related:** [decision D23](../RESEARCH_CONTEXT.md), [dated discussion and width formula](../10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#6-사용자-결정-그룹당-checksum-row-3개와-bit-폭-탐색), [current handoff](../10_workspace/CURRENT.md).

## Static metadata threshold — deferred numerical and end-to-end validation

- **Question:** What preselected acceptance threshold and metadata granularity work across tensor, value-range, dtype, layer/operator and execution conditions while preserving the required quality and checksum-correction behavior?
- **Why it matters:** A generous T can reduce unnecessary recovery, but harmful accepted errors, correction uncertainty and profile shift must be measured.
- **Confirmed direction:** existing checksum correction; metadata-based acceptance threshold well above normal rounding; no runtime statistical threshold generation; one acceptance criterion, without mandatory numerical/task dual thresholds; no representative-value replacement.
- **Open details:** T values, quality/failure budget, precision, group/scale handling, profile layout, simulator/workload and validation protocol.
- **Evidence needed:** later GPU/large-simulator characterization of clean residuals, fault-to-quality propagation, wrong accepted correction and recovery/total cost.
- **Status:** **DEFERRED by user, 2026-10-08.** Not an immediate experiment or execution approval. This is a pending evidence task, not an unconfirmed design direction.
- **Related files:** [confirmed direction and detailed discussion](../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md), [queue EXP-20261008-03](../30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation), [decisions D10–D13](../RESEARCH_CONTEXT.md).

## Weight-dependent profiles and host threshold delivery — follow-up

- **Questions:** Can actual weight tensors with the same dtype/scale share T? Which outlier, signed/cancellation, channel and input conditions need separate profiles? How do host-selected static profiles compare with host-generated/cached-weight V-ABFT, including PIM-resident activation transfer?
- **Why it matters:** W affects fault-to-output propagation, clean numerical residual and task tolerance. Host generation is possible for both methods, so placement alone does not establish a hardware advantage.
- **Current candidate:** offline actual-weight/input characterization; host profile selection/delivery; DRAM storage/comparison with existing checksum correction/retry. Protocol and profile allocation remain OPEN.
- **Evidence needed:** condition-stratified residual/quality/recovery data, profile transfer/validity and host/transfer/DRAM cost at comparable quality constraints.
- **Status:** User requested follow-up research be recorded on 2026-10-08. Empirical GPU/large-simulator work remains **DEFERRED**, with no execution approval.
- **Related files:** [discussion section 10](../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md#10-host-delivery-and-weight-dependent-profiles--follow-up-at-1711-kst), [EXP-20261008-03](../30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation), [context D14](../RESEARCH_CONTEXT.md).

## Cell model — storage repair, recurrence and input boundary

- **Confirmed scope, 2026-10-10:** raw single-cell/single-bit faults in stored W/R; one-time stored corruption and same-cell weak/retention recurrence; MAC faults are a separate included target. No automatic union of all RangeGuard/ECC-PIM faults.
- **Question:** How will actual layout, bit polarity and recurrence exposure be represented, and how can W/R be repaired when output correction succeeds but storage remains corrupted?
- **Why it matters:** Re-reading a corrupted cell does not repair it; recurring charge loss after a correct write differs from a permanent stuck-at defect. Shared x corruption can leave the ideal checksum residual zero.
- **Boundary:** The initial cell-protection claim is W/R. Shared input x must be correct or separately protected; the implementation is OPEN. Metadata/scale/verifier correctness assumptions also need an explicit boundary.
- **Open choices:** recovery granularity and trustworthy source, rewrite/reload versus other repair, bounded retry and terminal failure, recurrence timing and physical polarity/layout. Broader burst or mixed cell+MAC coverage needs a separate scope decision.
- **Evidence needed:** raw-cell propagation through actual data/checksum execution; separate intended-output, wrong-accept, storage-repair and repeated-failure outcomes. Later simulator calibration for density/rates/time, without borrowing a per-refresh probability as per-MAC BER.
- **Status:** Scope and initial cell-model direction **CONFIRMED**; numerical/physical details and recovery **OPEN**. No experiment approved or run by this recording request.
- **Related files:** [cell scope and prior-work basis](../10_workspace/active/2026-10-10_fault_model_cell_scope.md), [context D15–D17 and §6](../RESEARCH_CONTEXT.md).

## Single permanent MAC lane — whole GEMV dimensions and reuse, 2026-10-22

- **User-defined immediate scope:** ONE physical lane among all P=N/2 PUs, fixed over complete Wx execution including checks; whole-PU failure is not the current primary target. Earlier W/R cell scope stays separate.
- **Question:** For W=M×K and x length K, what is the actual final data/check support of that lane, and how many group-local versus total checksum rows/bits are needed for detect-only, unknown correction and trusted known-owner erasure recovery?
- **Why it matters:** K accumulation into one output differs from temporal reuse across many outputs. Checks and widened limbs can also be corrupted. Total hardware lane count is not automatically the number of disjoint final-output owners.
- **Conditional reference:** with balanced data+check placement over D disjoint supports and all required exact H ranks, r_detect/known=ceil(M/(D-1)) and r_unknown=2*ceil(M/(D-2)); repeated independent groups give the same total count. The two-check-per-group candidate does not mean two checks for the entire GEMV.
- **Open/native evidence:** cross-PU LP6 row/scale/command layout; HBM inner-product reduction versus output-per-SIMD-lane candidate; complete check/partial/merge owners; fixed defect catalogue; coefficient/output precision; protected diagnosis validity; full storage/compute/transport/recovery cost. Restricted physical modes may differ from the arbitrary-within-support envelope.
- **Status:** analysis scope requested and saved by explicit user instruction; mapping/code/count interpretations remain conditional/PROPOSED. The lightweight calculator is not a native/FP fault campaign. Deferred FP/T/quality and queue execution status are unchanged.
- **Related:** [October22 analysis, tables, cancellation example and reproducible arithmetic](../10_workspace/active/2026-10-22_single_lane_gemv_reuse.md), [context D20](../RESEARCH_CONTEXT.md).

## LP6 two-check hardware candidates — 2026-10-23 user-requested comparison

- **Confirmed evaluation scope, not a selected design:** compare 30 data+2 check by reserving two of the existing32 physical MAC lanes against 32 data+2 check by adding **two new physical MAC lanes** to the 32-lane baseline. Hardware addition is permitted as a candidate.
- **Common conditions:** one permanent physical MAC lane among all N/2 PUs; fixed data/check ownership across all M outputs and K accumulation, <=1 affected complete data/check symbol per independent group; exact H rank and healthy or protected x/verifier as stated in current scope. Two checks support one unknown-symbol correction under these assumptions, but not arbitrary two-error safe rejection.
- **Count reference:** N16 -> 8 PU x4 baseline =32 physical lanes; M4096: 30+2 has ceil(4096/30)=137 groups and274 stored R rows; added 32+2 has ceil(4096/32)=128 groups and256 R rows. If W8/R32 and K4096, R is 26.7578125% vs25% of W. Check2 extra physical MAC lane count =6.25% of 32 baseline lanes; this is not total chip area, nor native-throughput evidence.
- **Critical questions:** Where can two extra check MAC lanes and their data/activation/R paths physically attach? Can all32 data output owners and two checker owners be observed without new common-mode faults? What are extra accumulator/reg/register width, commands, bandwidth, cross-PU movement, area/power, precise FP residuals and latency? How does a fixed data/checker lane fault traverse the schedule and multiple groups? Does either option change end-to-end GEMV throughput under contention?
- **Erasure separate:** If an independently trusted diagnosis identifies a lane, known-location decoding can reuse the two checks without removing stored R. A one-check steady state requires a different initial encoding/mapping or re-encoding and has its own diagnosis/validity/first-failure costs. Do not treat check-only arithmetic as both first diagnosis and guaranteed safe correction.
- **Status:** both hardware mappings PROPOSED; no user choice of final architecture, no native/FP8 verification, no new scheduler/queue execution. [Comparison appendix](../10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md).

## Per-PU added checksum lane (32+8) and diagnosed two-check erasure — 2026-10-23

- **Confirmed request to compare, not a hardware adoption:** for N16/P8, add exactly one physical checker MAC lane to each PU's four baseline data MAC lanes, yielding 32+8 physical data/check lanes (40 total). Distinguish physical lanes from logical independent checksum results per group. The existing 30+2 and added-lane32+2 remain live candidate baselines.
- **Candidate mappings:** local PU group4 data+1 check has1 equation/group and cannot locate arbitrary unknown data-lane errors; paired adjacent PUs group8+2 with independent checker owners can conditionally correct1 unknown symbol; global32+8 independent check equations may provide much stronger exact-code capacity but high coefficient/transport cost; global32+2 uses only2 of8 added checker lanes for that round. For M4096, local/paired/global8 each has1024 total R rows; pool2 has256. W8/R32 assumed coefficient storage ratios100%/25%, respectively, not measured hardware budgets. Physical extra lane count+8/32=25% is not die-area gain/loss.
- **Key 32+8 questions:** placement inside5-lane PU versus separate check engine; x/R locality and native bank commands; checker pair output aggregation; checksum lane itself failing; fault effects on widened partials/merges; two independent check equations per pair; area/power/bandwidth/storage/latency of all active checker lanes; any locality versus global8-code advantage. Match original physical single-lane fault and group footprint, do not assume r=8 from eight physical lanes.
- **Two retained checks after trusted diagnosis:** if the owner f of one complete group symbol is independently known and H=[C|-I] columns pairwise nonproportional, project syndrome orthogonal to H_f. Zero projected residual permits erasure repair under one-fault condition; one other unknown erroneous symbol causes nonzero projection, so flag/refuse correction. It does not also *correct* the unknown symbol. Same two-check R rows remain; do not upgrade a speculative two-check location guess into trusted diagnosis. Extra independent faults are a separately labelled stress question, not a newly adopted primary injection scope.
- **Status:** exact-symbol and row-count derivation only. Native five-lane PU, LP6 cross-PU pair schedule, FP8/T behavior, trust in first diagnosis and erasure validity remain OPEN. [Active comparison](../10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md).

## MAC fault catalogue and correction boundary

- **Question:** Which realistic multiplier/accumulator/lane faults will be injected, for how long, and on which data/checksum operations?
- **Why it matters:** A single physical lane fault can produce several output-symbol errors; ideal checksum-oracle tests do not establish protection when checks execute on faultable lanes.
- **Confirmed goal:** MAC computation faults, including a full lane, remain in scope. The latest immediate analysis targets one persistent physical lane across all PUs and full GEMV reuse; whole-PU failure is not the primary target. This is not an unconditional correction guarantee.
- **Current options:** Existing operation-level stuck/sign/accumulator-bit proxies and later faultable-checksum schedules, each with an explicit physical footprint. A final catalogue has not been chosen.
- **Evidence needed:** actual operation-level propagation, supported-correction/miscorrection criteria and completed recovery traces under the selected mapping.
- **Status:** **OPEN** implementation and guarantee; existing queue proposals stay **PROPOSED**.
- **Scope constraint:** Do not add arbitrary address/selector/control modes to make a MAC recovery mechanism universal.
- **Related files:** [current handoff](../10_workspace/CURRENT.md), [initial fault scope](../10_workspace/active/2026-10-10_fault_model_cell_scope.md), [experiment queue](../30_experiments/QUEUE.md).

## PuM operations, propagation and protection — user-requested analysis

- **Question:** At which storage/copy/initialization/MAJ-NOT/carry/arithmetic/reduction/write-read/check step can an error arise, how many final data/checksum coordinates can it affect, and which action can be justified?
- **Why it matters:** Many wrong internal bits can remain one final value, while one shared resource can corrupt several data and check values. A nonzero syndrome alone does not authorize correction or identify the initiating primitive.
- **Candidates:** kernel-level GEMV checksum with selected internal checks/checkpoints; distinct complete column paths; operation-specific ECC/parity wrappers and independent recovery. Column separation alone is not a proof of independence.
- **Evidence needed:** concrete tile/bit-plane/command mapping, full owner/capture/reduction graph, source-backed fault mechanisms, input/reference/verifier boundaries, minimal detection/miscorrection examples and charged copies/restore/transport/precision costs.
- **Status:** research objective requested October21; architecture, primitive catalogue, fault-set adoption and guarantees **OPEN/PROPOSED**. No campaign or deferred FP/T/quality run is approved.
- **Related:** [discussion and literature roles](../10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md), [current status](../10_workspace/active/2026-10-21_nightly_progress_review.md).

## First diagnosis versus remembered erasure recovery

- **Question:** Which additional reliable observation initially identifies a persistent physical owner, how is it remembered/protected and associated with the current mapping, and when is that diagnosis eligible for reuse?
- **Why it matters:** Erasure recovery saves location uncertainty, not the missing values. Keeping a larger code unchanged does not save its stored payload. An incorrect first single-error guess can cause repeated miscorrection.
- **Conditional reference:** with healthy separate checks and four reused data owners, unrestricted exact checksum-only unknown-owner correction needs r≥G/2, known-owner recovery r≥G/4. Data/checks sharing four balanced owners gives r≥G versus r≥ceil(G/3), with the required ranks. These are not native-PuM or restricted-mode minima.
- **Candidates:** keep one H and change the decoder's known support; or use a smaller steady code plus a separately costed hardware test/additional check/re-execution for initial diagnosis. No specific path is selected.
- **Evidence needed:** actual trigger coverage, diagnosis authority and fault-mode coverage, complete recovery graph, metadata/state protection and validity, extra first-observation versus steady-state cost. No diagnosis is provided by a gold fault classifier.
- **Status:** explanation and candidate design **PROPOSED/OPEN**; not a selected protocol or guaranteed full-lane implementation.
- **Related:** [detailed conditions and examples](../10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md).
