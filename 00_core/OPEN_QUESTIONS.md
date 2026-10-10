# Open Questions

Track unresolved design and evaluation questions here.

Each entry should include:
- Question
- Why it matters
- Current hypotheses/options
- Evidence needed
- Status
- Related files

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

## MAC fault catalogue and correction boundary

- **Question:** Which realistic multiplier/accumulator/lane faults will be injected, for how long, and on which data/checksum operations?
- **Why it matters:** A single physical lane fault can produce several output-symbol errors; ideal checksum-oracle tests do not establish protection when checks execute on faultable lanes.
- **Confirmed goal:** MAC computation faults, including a full lane, remain in scope. This is not an unconditional correction guarantee.
- **Current options:** Existing operation-level stuck/sign/accumulator-bit proxies and later faultable-checksum schedules, each with an explicit physical footprint. A final catalogue has not been chosen.
- **Evidence needed:** actual operation-level propagation, supported-correction/miscorrection criteria and completed recovery traces under the selected mapping.
- **Status:** **OPEN** implementation and guarantee; existing queue proposals stay **PROPOSED**.
- **Scope constraint:** Do not add arbitrary address/selector/control modes to make a MAC recovery mechanism universal.
- **Related files:** [current handoff](../10_workspace/CURRENT.md), [initial fault scope](../10_workspace/active/2026-10-10_fault_model_cell_scope.md), [experiment queue](../30_experiments/QUEUE.md).
