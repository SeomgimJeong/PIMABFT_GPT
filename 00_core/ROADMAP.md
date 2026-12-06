# Research Roadmap

## 2026-12-06 — 새 PuM ABFT 연구

PIMtegrity와 병행하는 PuM 연구의 [평가 출발점](../10_workspace/active/2026-12-06_pum_abft_research_kickoff.md)이다. 이전 PuM 캠페인은 이 연구의 설계·검증 참고 자료다.

1. 4K INT8 PuM GEMV의 DATA/CHECK 배치와 저장·MAJ 오류 주입 단위를 정하고, 무오류 및 강제 오류에서 출력과 syndrome을 확인한다.
2. $L=4096$에서 최종 그룹 검사 1회, 재시도 0회로 PIMtegrity 기준의 CE/DUE/SDC를 측정한다. 저장×연산 오류율 sweep과 S/C/SS/SC/CC의 조건부 비율을 보고한다.
3. 오류가 같은 그룹의 여러 심벌에 전파되는 빈도와 CHECK 저장·연산·이동·검사 비용을 보고 PuM의 $g$, $L$과 정정 강도 후보를 정한다.

## 2026-11-15 최신 사용자 요구 — 59+5 전체 입력·scale 지원

**CONFIRMED:** 모든 signed INT8 입력과 UINT8 scale 값/허용된 block 조합에서 동작해야 한다.
한 INT32의 임의 손상 정정이 목표다. 불가피한 modulo 배수 예외는 명시적으로 남길 수 있으나 N-bit 보장으로 목표를 대체하지 않는다.
입력 크기·특정 scale·공약수/분리 구조·trace별 packing 성공에 의존하는 연구를 삭제하고 재도입하지 않는다.
L을 잘게 나누는 것을 주해법으로 삼지 않는다. 긴 L의 정상 산술도 모든 입력에서 처리해야 하며 아직 OPEN이다.

[59+5 요구사항](../20_design/PIM_59PLUS5_ALL_INPUTS_REQUIREMENT.md). 다음 연구는 전체 입력 범위의 arbitrary-INT32 보장과 긴-L 정상 산술에 집중한다.

## 2026-11-05 최신 PIM 범위 축소 요청

[EXP-20261105-02](../30_experiments/2026-11-05_pim_h0_h1_peff_request/README.md): 기존실제OPT decode W/X로H0/H1×g13/29/61×L64…4096×p_eff1e-12…1e-9를평가한다. q≤1/rank/폭·상태gate→조건부F탐색→후보동결→heldout확인을인계했으며현재실행은0회다. native플랫폼은OPEN이고아래g29mixed최적화는이번주그리드밖이다. D35에따라이후게시전사전승인을받는다. PuD우선순위·진행중실험·scheduler는변경하지않는다.

## 2026-11-05 낮 PIM 검토 인계

[PIM SECDED 자료](../30_experiments/2026-11-04_pim_secded_study/README.md)의계수·폭·소유권/4K기능MODEL/genericRTL근거를재사용한다. 다음제안은g29balanced/mixed전체faultgate→기존실제OPT operand/scale→LP6/HBM명령기능표→finitequeue/corrector전체비용비교다. g13/g29는PROPOSED이며최종g/L·플랫폼은OPEN이다. 아래PuD진행중작업·야간focus·기존실험승인/scheduler는변경하지않는다.

최신D35가이전D33의자동게시를철회했다. 이후GitHub기록은사전승인을받고,이미명시된task별게시승인만그범위에서사용한다.

## 최신 우선순위 — CS-1 SEC/DEC/TEC g,L, 2026-11-01

사용자 확정: 신규 MAJ3 p=1.7e-6(CS-1 graph-IID proxy). [EXP-20261101-01](../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md)의 완전 PUM SEC/DEC/TEC와 g2..64/L1..4096을 우선한다. DEC 통합 검증→n16 탐색→독립n128→독립fixedn2000 및 latency/repair/area frontier 순서다. 비트별 검증 없음, T0/no retry/raw DUE, 기존 결과 보존. 서버 실행 전이며 자동 실행/scheduler 변경 없음. 아래 이전 주 실험 지시는 이 절과 양립하는 범위에서 유지한다.

## Current approved campaign — small g, larger L, DEC/TEC, 2026-10-30

[EXP-20261030-03](../30_experiments/2026-10-30_dec_tec_quality_frontier/README.md) supersedes conflicting priorities or PROPOSED-only language below for this scoped campaign. Implement and run the bounded VSC plan to find final relative-L2<=1% success frontiers at99/95/90%, with raw output on DUE and both true unprotected M0 and matched-trace correction-off M1. Prioritize full-product checkpoints; identify external product-merge and bitplane checkpoint comparisons explicitly. Prefer g1/2/4 and test longer L without assuming monotone quality. Include2%/3% secondary thresholds, signed cancellation and complete compute/data/decoder cost.

The package contains conditional analytical bounds and a tiny retained-record reanalysis; the new full-product/large-matrix campaign is NOT STARTED. Existing approvals/results are preserved. Scheduler and unrelated work are unchanged.

## Earlier primary focus — user instruction, 2026-10-29

**Exact T=0 PuD with a separate corrector: select g and L for W[M,N].** [Focused handoff](../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) is the current deliverable contract; it overrides conflicting priorities below.

1. Fix the existing coefficient/arithmetic/mapping baseline; M=output count, N=dot length, g=data/group, L=completed terms/checkpoint. Keep INT/no-PIEC-retry and SEC–QEC, with faultable data/check values and real widths.
2. Derive per-M,N,t,g,L width/storage/MAJ/movement/check counts and a clearly labelled whole-GEMV reliability model. Preserve finite-tail and supported-correction limits; do not equate radius coverage with actual exact acceptance.
3. Add separate-corrector capture, normal checks, correction/writeback and finite service/queue costs. Unknown hardware parameters get sensitivity ranges rather than free service or mandatory immediate RTL.
4. Deliver the feasible g,L table and selection rule; if the target is not met under the model, identify the binding assumption. Propose at most one smallest follow-up that changes that choice.

PuD correction offload is a later/occasional fallback. T>0 is deferred. BIT/Pascal/CRT/cones are secondary, not primary campaigns or prerequisites. PIM/C2M existing work and approvals are preserved separately. Completed pilot state is in EXECUTION/QUEUE, not the old NOT RUN snapshots below. This is research-priority recording, not a new run or schedule approval.

## Output-quality extension — recorded 2026-10-29, implementation PROPOSED

[Detailed plan](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) preserves the D27 baseline. First add actual decoder residual-error and yield accounting to compatible existing results; then measure operation-specific model tolerance and connect it to the g,L cost/quality table. Valid bit-checkpoints and input-LSB/MSB alternatives are conditional follow-ups. Exact success remains reported alongside numeric/model quality. The candidate 1% E2 and 0.5%p accuracy-loss targets are not validated limits. New model/native campaigns remain unrun and are not authorized by publication alone.

## Historical roadmap entries — apply only when consistent with the current focus

## Latest follow-up — approved VSC experiments (2026-10-27)

[Execution entry](../30_experiments/2026-10-27_pum_throughput_ber_request/README.md) and [QUEUE](../30_experiments/QUEUE.md) are current. The user selected **MIMDRAM+PIEC vs MIMDRAM+C2M ECC protection on the same MIMDRAM arithmetic**, excluding C2M+PIEC/native counting comparison. PuM probability must cover **SEC/DEC/TEC/QEC** (t1/2/3/4; minimum r2/4/6/8 candidates, proof required). Implement p0 throughput then primitive probability/goodput. PIM simulator selection and native timing are deferred; first implement simulator-independent PIM61+3 binomial/BER and persistent-lane propagation. EXP-20261027-02/03/04 are **APPROVED / NOT RUN**. No schedule change. Older priorities below are historical where conflicting.

## Current priorities — 2026-10-27 meeting (supersedes conflicting October23 objectives)

[Meeting decisions](../10_workspace/meetings/2026-10-27_pim_pud_decisions.md) · [Detailed research plan and simulator shortlist](../10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md). The older sections below are retained for historical rationale. They do **not** authorize current FP validation, PIM postdiagnosis erasure experiments, PuD retry, or the same r=3 baseline for PuD.

1. **PIM architecture gate:** one PU/MAC unit per bank **and four MAC lanes per PU, both user-confirmed**, with 61 data+3 checks within 64 physical lanes per subchannel. Edge four-lane PU is a research design choice rather than a finalized Edge-profile detail in the LP6 draft. Check LP6 Edge profile commands, 8-even/8-odd set restrictions, simultaneous lane count, W/R placements, multi-command schedule and group-local hard-lane output support `q_g≤1` across the complete GEMV. A physical MAC lane is not identical to one corrupted output symbol. No added dedicated checksum MAC lane. Erasure only a paper comment, no new erasure validation.
2. **PIM code and correction gate:** exact INT, H=[C|-I3] three-column rank including checker faults; prove SECDED and sweep coefficient/accumulator/syndrome widths and physical storage. Place correction where complete data+checker results can be seen before commit; compare PU-local/shared bank logic, OD-ECC-adjacent path and controller/host under cross-bank access and area constraints.
3. **PIM performance:** first inspect lightweight existing GEMV PIM simulators, then build minimal LPDDR6 timing + PIM GEMV trace if feasible. Measure cycles/output, sustained GEMV throughput, pipeline overlap, storage/commands, correction latency and area cost. A non-LP6 simulator is a labeled proxy and cannot establish native LP6 throughput.
4. **PuD reliability:** define one abstract per-MAJ fault p and `F~Binomial(m,p)` as a starting model; independently measure fault propagation to data/check output-symbol support. Search checkpoint interval m and r≥4 (DEC), r≥6 (TEC), stronger r if desired safe rejection; only evaluate checkpoints with valid numeric partial-state syndrome and recoverable inputs.
5. **PuD hardware/performance:** no retry. Explore bank OD-ECC-adjacent correction implementation with access/writeback proof and logic/route/buffer area. Count extra MAJs, row commands, transfers, verifier latency, and end-to-end throughput in MAJ trace + PuD simulator. Report exact success, conditional correction, DUE, wrong accept separately and set the 99% metric's denominator.
6. **Common INT sweep:** compare T=0 exact checks with T>0; quantify overflow, threshold missed faults and loss of formal SECDED/DEC/TEC guarantees. Sweep declared high-level p without first assigning physical cell/MAC/operation source shares, while always specifying the per-exposure unit. Keep previous 2026-10-26 MODEL results as historical evidence, not validation of this new design.

**Current status:** record/plan only; simulator selection, physical timing/area and new correctness experiment remain OPEN. GitHub recording does not modify nightly schedule or approve heavy runs.

Use this file for the current ordered research priorities.

## User-defined protection objectives — PIM versus PuM, 2026-10-23

Use the already selected **r=3 independent logical checksum rows per protected group** for both study paths; the objectives differ. For **PIM permanent hard MAC-lane failure**, pursue **symbol-level SECDED before independently trustworthy lane diagnosis**, followed by **one known-symbol erasure correction plus detection/rejection of up to two additional unknown-symbol errors (erasure + DED)** after diagnosis. This exact-code envelope requires H=[C|-I_3] full-spark and at most one corrupted symbol from the diagnosed lane per group, including faultable check outputs. Before diagnosis, q_g=2 can only be rejected, q_g=3 may miscorrect under the one-error decoder. The postdiagnosis e=1+t=1 correction policy is a different policy with no guaranteed additional rejection; a simultaneous extra reject would need r>=4.

For **PuM operation and migration error research**, maximize **correctable fault events** by grouping and checkpointing so that each checked group receives at most one unknown corrupted data/check symbol where possible. Multiple separately affected groups can then each use the same three-equation *per-group code*; this does not raise per-group correction beyond one unknown. Define actual operation/migration error sites and persistence before injection, trace copy/move/bit-serial/reduction/reference/checker propagation and rollback, and compare group size against total R rows/bits, PuM bit-plane work, data movement and recovery costs. Migration errors are a newly stated *study objective*, not a blanket adoption of arbitrary address/control faults or a verified PuM guarantee.

Carry forward the 13–17 bit and wider R precision sweep, static metadata threshold and deferred numerical calibration. No simulation or scheduler/queue change is authorized by this recording. [Detailed October23 objectives](../10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#7-사용자-확정-연구-목표-pim-hard-error와-pum-연산migration-오류의-분리).

## Confirmed study baseline — three checksum rows per group, 2026-10-23

The user selected **r=3 independent logical checksum weight rows per protected group** as the working research baseline for PIM and applicable linear PuM checks. Three physical MAC lanes are not implied. Keep the earlier r=2 30+2/32+2 and the physical32+8 mappings as historical comparisons; derive actual r=3 placement, faultable-check ownership and capacity anew. Under an exact H=[C|-I_3] with every three columns independent, detect-only covers up to three corrupt output/check symbols; a one-unknown-symbol corrector safely rejects two, while three may miscorrect. With one independently diagnosed erasure: correct it plus one unknown, or correct it and reject up to two additional unknown errors, as different decoder policies. Real threshold/FP/quantization behavior remains open.

Compare stored checksum coefficient widths **13,14,15,16,17 and above** in both PIM and PuM, including per-row mixed widths where useful. Distinguish R coefficient, MAC accumulation, syndrome arithmetic, FP format/scale and physical storage; the third coefficient row may need more than 17 bits for exact arithmetic. Evaluate reliability (wrong acceptance/miscorrection/retry) and complete storage/physical and execution costs for each width and grouping. This records a research direction, not a particular precision, native implementation or campaign authorization. [Detailed October23 note](../10_workspace/active/2026-10-23_checksum_precision_partial_verification.md#6-사용자-결정-그룹당-checksum-row-3개와-bit-폭-탐색).

## Confirmed initial fault scope — 2026-10-10

Begin with raw single-cell/single-bit errors in stored W and checksum coefficients R, plus MAC computation faults. Distinguish one-time stored corruption from recurring weak/retention-cell failures after correct rewrite. A full MAC lane remains a goal; its precise injection catalogue and guarantee remain open.

Do not import the full RangeGuard/ECC-PIM fault union or make address-decoder/column-selector and arbitrary control faults additional primary targets. Shared x must be correct or separately protected for the initial W/R claim; the mechanism is undecided. Output correction and stored-state repair are separate.

See [the confirmed scope and literature basis](../10_workspace/active/2026-10-10_fault_model_cell_scope.md). Physical rates/density/time, repair policy and simulator execution remain undecided. This is a scope decision, not approval to run experiments.

## Latest narrow analysis — one persistent physical MAC lane over the full GEMV, 2026-10-22

The user explicitly requested one permanently faulty MAC lane among ALL P=N/2 participating PUs, including every reuse for different outputs, inner-product accumulation and faultable checksum execution. Do not make whole-PU failure the current primary target. Define W as M×K and x length K; derive the actual complete support from the schedule instead of counting a physical fault as one output error.

Read [the dimension/reuse analysis and linked arithmetic calculator/CSV](../10_workspace/active/2026-10-22_single_lane_gemv_reuse.md) first. Compare whole-M checks with repeated independent groups, r_per-group with r_total, and LP6 cross-PU ownership with HBM inner-product versus output-per-SIMD-lane mapping. The exact rank/count results are conditional envelopes, not selected native/FP codes. Charge check precision/limbs, retained state, metadata/first diagnosis, commands, movement and recovery. K alone does not multiply final error coordinates if the output owner is unchanged, but increases storage/work/range and may alter footprint when spatially partitioned.

This is an authorized analysis/handoff, not approval for a server/GPU/native campaign or scheduler change. Preserve the separate W/R cell scope, one static T and deferred FP/T/quality work. The continuing operation-level PuM and intermediate-stage questions refine the same dataflow/protection obligations.

## User-requested operation-level PuM analysis — 2026-10-21

Analyze each operation in a concrete PuM tile: storage, copy/staging, constants/carry initialization, MAJ/NOT, bit-serial arithmetic, partial reduction, result movement and check/repair. For every site, connect source-backed mechanism and persistence to the complete data/checksum footprint, observation/diagnosis evidence, supported action and total cost.

This adds an explicit analysis objective, not automatic adoption of all primitive/control faults or a final architecture. Initial FP8, one static host-prepared metadata tolerance, checksum correction and deferred FP/T/quality validation remain. Diagnose-and-remember erasures, low-r independent-column mapping and extra observations are candidates, not established native capabilities.

See [daytime PuM/erasure handoff](../10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [October21 nightly review](../10_workspace/active/2026-10-21_nightly_progress_review.md). Carry forward the larger-G guarantee/cost priority; retain audit/authority/capture deductions as components rather than substituting them for the operation map. No job or schedule is approved by this recording.

## Current high-level sequence — PROPOSED

This is suggested research sequencing, not a user-confirmed datatype or architecture choice. Preserve the initial FP8 direction in `RESEARCH_CONTEXT.md`; BF16/integer models remain comparison or correctness candidates.

1. Map the confirmed raw W/R single-cell and realistically specified MAC/lane faults to affected ABFT symbols; keep data and checksum execution faults visible.
2. Use the confirmed r=3 study baseline to compare group sizes, full-rank coefficient constructions and 13–17+ bit stored R widths; keep physical checker mapping and actual supported fault footprint open.
3. Validate correction vs. miscorrection and define retry conditions.
4. Extend the verification model to BF16/FP/mixed precision. The user confirmed static metadata acceptance thresholds with existing checksum correction; condition-specific calibration and quality/correction validation are deferred to later GPU/large-simulator work.
5. Implement fault injection and retry.
6. Evaluate reliability, performance, storage, area, and energy overheads.
7. Convert validated results into paper claims, figures, and tables.

Keep detailed exploratory work in `../10_workspace/`.

## User-confirmed threshold direction and deferred follow-up — 2026-10-08

Keep checksum-based correction and retry for uncertain/uncorrectable cases. Use a preselected generous metadata threshold instead of per-execution mean/variance-based threshold calculation. Separate numerical and task tolerances during future evaluation if useful, but do not require two runtime policy thresholds or replace outputs by range representatives.

Tensor/value-range/dtype/layer calibration, quality and correction validation are a later GPU/large-simulator task. Do not make these an immediate prerequisite for continuing high-level architecture work or treat this recording request as approval to execute a simulation.

See [the active discussion](../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) and [queue EXP-20261008-03](../30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation). Concrete numeric settings, resource estimates and run approval remain pending.

### Recorded follow-up extension — weight composition and host baseline

The later threshold study should evaluate actual weight tensors with representative activation conditions to choose shared versus tensor/operator-specific profiles. Include model/weight/quantization/configuration validity.

The user discussed host-selected static T delivery. Compare fairly with host-generated/cached-weight V-ABFT where input availability permits it; separate host computation, transfer, DRAM verification and recovery. Protocol and measured benefit remain open. This extends deferred EXP-20261008-03 and does not approve a simulator run.
