# PIEC fault scope — single-cell storage errors and MAC faults

- **Date:** 2026-10-10 (Asia/Seoul)
- **Status:** CONFIRMED research scope and initial cell-model direction; implementation, fault rates and protection guarantees remain OPEN.
- **Authorization:** The user accepted the preceding cell-model recommendation and explicitly requested GitHub recording: “좋아 그럼 그렇게 github에 적어줘”.
- **Decision provenance:** This narrows the earlier “RangeGuard/ECC-PIM fault modes plus MAC” discussion. It does not adopt the union of every fault used in those papers.
- **Execution:** Documentation only. No fault campaign, GPU simulation or queued job was executed or approved by this request.

## 1. Decision to carry forward

PIEC initially targets **stored weight/checksum single-cell errors plus MAC computation faults**. The initial storage fault is a raw single-bit error before OD-ECC correction. OD-ECC is not assumed to remain the primary protection mechanism.

Use two temporal cases for the same single-cell spatial model:

| Case | Storage behavior | Retry/reuse behavior |
|---|---|---|
| One-time stored bit corruption | Change one stored bit once. The corrupted value remains until a correct rewrite or repair. | Re-reading does not independently resample the error or flip the bit a second time. Retry with the same corrupted operand can fail again. |
| Recurring weak/retention cell | Keep the physical bit position and retention polarity fixed during the modeled short window. A correct rewrite restores the value; sufficient later retention exposure can corrupt the same vulnerable cell again. | Model recurrence explicitly. Reinjecting before a retry is a simplified recurrence stress case, not a measured VRT transition/time model. |

A one-time fault occurrence does not mean the stored error disappears after one read. A recurring retention fault is not a permanent stuck-at defect: writes can restore the cell before charge loss recurs.

The full-MAC-lane fault remains a protection goal. Its precise multiplier/accumulator injection catalogue, duration, data/checksum execution footprint and recovery policy must still be specified. The existing integer operation-level proxies are evidence for their stated models, not a complete physical MAC-fault specification.

## 2. Prior work and the selection we make

All attached-paper page numbers below are **physical PDF pages, starting at 1**.

| Prior work | Source-backed content | Use in PIEC |
|---|---|---|
| [ECC Enabled Reliable and Performant Processing-in-Memory](../../50_references/PIM-ECC/ECC_Enabled_Reliable_and_Performant_Processing-in-Memory.pdf), §II-A, §V-A/B, Table II; PDF pp. 2, 7–8 | VRT/retention errors; short-window stationary VRT bit positions; uniform independent per-bit retention-failure modeling. The separate long-term model also includes intermittent/permanent operational burst faults and overlap with VRT. | Start with its cell/retention basis and distinguish recurrence from one-time corruption. Do not import its entire DIMM fault taxonomy, rank-level ECC, rates or Codeword Flip recovery. |
| [RangeGuard](../../50_references/PIM-ECC/RangeGuard.pdf), §VI-A/B; PDF pp. 9–10 | Evaluates single-error and wider spatial patterns, including adjacent, 16-bit, 32-bit and full-block patterns. Its inference study corrupts stored weights/activations before use and uses a DDR5 post-on-die-ECC fault mix. | Retain single-bit storage injection as the initial spatial case. Wider regions and the post-ECC mixture are not automatically PIEC targets when primary OD-ECC is removed. Representative-value correction remains excluded. |
| [AVATAR: A Variable-Retention-Time (VRT) Aware Refresh for DRAM Systems](https://istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf), introduction and §II; PDF pp. 1–2 | VRT cells can move between high/low retention states; the active failing-cell pool changes over time. | A short-window fixed weak-cell case is a bounded approximation. Do not redraw a fault location independently for every MAC/read or equate a fixed case with a full long-term VRT simulation. |
| [BEER](https://arxiv.org/pdf/2009.07985), §3.1–3.2 and §5.1.1; PDF pp. 4, 7 | Retention loses physical charge. True/anti-cell encoding determines the corresponding logical direction; observed layouts differ among tested chips. Raw retention faults and post-on-die-ECC errors are distinct. | Use raw cell faults. Evaluate both logical directions when the target's cell polarity/layout is unknown, without claiming a measured LPDDR6 direction ratio. |

**Our selection is a research-scope decision, not a statement that those papers evaluate only single-cell faults.** Their reported reliability, BER/FIT values, measured chip populations and DDR5/LPDDR4 layouts are not measurements of PIEC or the LPDDR6-PIM draft architecture.

## 3. Target operands and reference preparation

The first cell-protection evaluation covers:

- Stored matrix weights **W**.
- Stored checksum coefficients **R = CW**, including their own physical storage bits.
- KV data only when the evaluated operator uses them as the matrix operand corresponding to W. This is not a blanket guarantee for all KV uses or all intermediate tensors.

Generate/encode the intended W and R before fault injection. Retain an independent pristine reference for experiment labeling. **Do not recompute R from corrupted W and treat that as the original reference**: doing so changes the intended computation and can conceal the fault.

For a single W bit, decode the mutated bit pattern in the actual format. In ideal GEMV arithmetic,

\[
\Delta y_i = x_j \Delta w_{ij}.
\]

This motivates an initial one-output-error case, but the effect depends on x and the bit position. If \(x_j=0\), the cell error may have no output effect. FP rounding, overflow/nonfinite behavior and the chosen threshold require separate handling; the equation is not a proof of FP correction safety.

For a bit in R, let the fault propagate through the actual checksum computation. It must not be bypassed by an always-correct checksum oracle in a cell-coverage experiment.

## 4. Injection contract for later implementation

1. **Primary spatial case:** one faulty physical cell/bit in the selected verification interval. Record the protection-group boundary and propagation. A bit fault, an erroneous stored numeric value and an erroneous output symbol are different counts.
2. **Selection:** use uniform selection over the explicitly targeted storage bit positions as the initial controlled model; report W and R separately. This is a modeling choice informed by prior work, not measured LPDDR6 spatial statistics.
3. **Bit positions:** include sign, exponent and mantissa where the chosen format has them; include every bit for integer formats. Stratify results rather than treating all flipped bits as equally harmful.
4. **Retention direction:** charge loss is charged-to-discharged. For true cells this corresponds to 1→0; for anti cells, 0→1. Keep each modeled cell's polarity fixed. With unknown layout, run separate direction cases; do not assume a physically measured 50:50 mix.
5. **Exposure versus manifested error:** a cell holding the discharged state need not produce a retention error. State whether a trial samples an exposed location (possibly no mutation) or is conditioned on an actual charged-state failure. Preserve the denominator.
6. **Time/state:** carry the corrupted storage state across reads and reuse until genuine repair. For recurring cases, record when the correct rewrite occurs and when retention exposure/reinjection occurs. A retry by itself neither rewrites W/R nor proves that a recurring cell has healed.
7. **Independent trials:** begin from the intended stored image for a new independent trial; do not accidentally accumulate unlogged faults. Within a reuse/retry sequence, retain the stated fault location, direction and corrupted state.
8. **Secondary decoder stress:** two independently selected cells in the same verification group may be used later to test miscorrection/abstention. This is a multiple-fault stress extension, not a new adjacent/burst primary mode or an execution approval.
9. **Rates:** density, refresh/temperature exposure, recurrence timing, FIT/BER and correlations remain unspecified. Select/measure them later in the appropriate simulator; do not reinterpret a per-refresh bit probability as a per-MAC probability.

Storage-only and MAC-only campaigns should first be labeled separately. Cell+MAC overlap, permanent stuck cells, full-column/row/pin/chip failures and wider region patterns do not acquire primary-target status from this note.

## 5. Shared input boundary

A single corrupted cell in a shared input x is physically plausible. It can affect both data and checksum computations coherently. With correct stored W and R=CW but corrupted input \(x+\Delta x\),

\[
\Delta y=W\Delta x,\qquad
\Delta z=R\Delta x=C\Delta y.
\]

Thus the ideal ABFT residual can remain zero even though the result differs from the intended \(Wx\). This is a **shared-operand blind case**, not an invented address-decoder fault.

The initial cell-protection claim is therefore limited to W/R. Shared-input storage and delivery must be correct or separately protected for that claim; the mechanism for establishing this boundary is **OPEN**. Do not infer that input ECC or a trusted input path already exists, and do not describe PIEC as protecting every PIM cell.

Metadata/scale/configuration, verifier and shared control/address-selection paths are outside the initial fault-injection target and require explicit correct-operation assumptions. Whether additional protection is needed is a boundary question, not automatic scope expansion.

## 6. Correction, storage repair and retry

Continue the existing checksum correction and retry direction with one generous preselected metadata threshold. Do not add RangeGuard representative replacement or compulsory numerical/task dual runtime thresholds.

Track at least these distinct outcomes:

- Correct intended output, including whether correction was actually applied.
- Wrong output accepted, separating undetected errors from wrong accepted correction.
- Retry requested versus retry actually performed, and repeated failure.
- W/R storage repaired versus still corrupted after successful output correction.
- No manifested bit error or no output effect, with the corresponding denominators.

Correcting y does not repair W or R. A persistent stored error or a recurring weak cell can remain relevant to later inputs. Reload, scrub, remapping, retirement and host fallback are possible recovery mechanisms, but this scope decision **does not select or approve any one of them**. Recovery granularity, bounded retry and terminal failure behavior remain OPEN.

## 7. Scope exclusions and next questions

Do not make DRAM address-decoder/column-selector corruption, arbitrary instruction/control faults, or the entire RangeGuard/ECC-PIM fault union additional primary targets. The October 9–10 source/selector thought experiments remain historical analysis; they do not establish a real LPDDR6 fault path or override this decision. PUM-specific sensing/carry/temporary-row faults remain conditional future questions, not automatically added modes. RowHammer remains excluded.

Next architectural work should determine:

1. How raw W/R single-cell faults propagate through the selected layout and checksum arithmetic.
2. Which MAC faults, including a full lane and checksum work on faultable lanes, are realistically represented.
3. How the decoder separates supported correction from multi-error miscorrection.
4. How storage repair and repeated execution interact without expanding the fault scope.

Threshold values, tensor/value-range calibration, task quality and FP correction validation remain **DEFERRED** to GPU/large-simulator follow-up. Existing queue proposals remain unapproved unless separately authorized; selector-related work is outside the current primary scope. This recording request does not approve a simulator run or modify scheduled tasks.
