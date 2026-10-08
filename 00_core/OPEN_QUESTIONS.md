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
