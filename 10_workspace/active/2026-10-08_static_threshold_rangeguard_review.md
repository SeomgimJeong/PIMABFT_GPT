# Static metadata threshold with checksum correction — RangeGuard-informed discussion

- Date / updated: 2026-10-08 (Asia/Seoul).
- Status: **CONFIRMED design direction; numerical calibration, quality and correction validation DEFERRED by the user.**
- Authorization: the user explicitly requested uploading the discussion and deferral decision to GitHub.
- Scope: PIEC FP/PIM reliability. No threshold values, quality guarantees, physical mapping, benchmark, simulator configuration or measured overhead reduction has been established.

## 1. User-confirmed direction

1. **Keep checksum-based correction.** The user does not want RangeGuard-style substitution by a range representative.
2. **Preselect the threshold and store it as metadata.** Do not calculate weight/activation means, variances or similar input statistics on every execution to generate the threshold.
3. **Use a generous acceptance threshold, intended to be well above normal rounding residuals.** The objective is to avoid correction/retry for deviations the model can tolerate. The actual separation from rounding has not yet been measured.
4. **One acceptance threshold is sufficient as the current policy direction.** A separate rounding-error threshold and a model-tolerance threshold are not required at runtime. Multiple checksum scales are an implementation issue, not two different tolerance policies.
5. **Leave validation for later.** Thresholds may depend on tensor, value range, data type, layer/operator and execution conditions. The user intends to obtain the relevant results later using GPU simulation and other large simulators.
6. **Uncorrectable/uncertain cases retain retry.** Retry was understood as computation re-execution; reload, remapping, host fallback and retry limits have not been adopted merely by discussing them.

The previous version treated static profiles and approximate acceptance as an unadopted proposal. Items 1–5 above are now confirmed as the user's intended direction. This confirms a design choice, not its safety or benefit.

## 2. Intended runtime behavior

Let s be the ABFT residual vector and rho(s) its configured residual-size test. The metadata supplies one acceptance threshold T:

\[
\rho(s)\le T \Rightarrow \text{use the result},
\qquad
\rho(s)>T \Rightarrow \text{attempt checksum-based correction}.
\]

If correction cannot be justified under the supported error model, retry the computation. The actual residual aggregation, scale handling, correction authorization and replay state are OPEN.

- T decides whether to start recovery; it is not the correction amount.
- In the ideal clean-checksum, single-output-error case, s0 = delta and s1 = j * delta. The decoder estimates j and delta from the checksums and subtracts delta.
- Do not subtract T, clamp to a layer-average value or substitute an RID representative.
- Do not interpret passing T as proof that no fault occurred.
- A loose acceptance threshold does not make incorrect localization or multi-error miscorrection safe.

## 3. One threshold versus two concepts

Normal numerical residual and application tolerance remain different concepts during future characterization:

- Numerical residual: rounding, reduction order, checksum encoding/storage precision and quantization placement.
- Application tolerance: how actual output deviations affect end-to-end quality.

They need not become two runtime thresholds. The target is one precomputed recovery-start criterion, with normal rounding expected to fit comfortably below it.

If sum and weighted checksums have different magnitudes, fixed preselected scale coefficients or thresholds derived from T may be used. A profile with one decision tolerance can have multiple comparator constants. The exact implementation is not selected; do not silently add data-dependent statistics, a second policy threshold or a compulsory dynamic fallback.

## 4. What RangeGuard supports, and what it does not transfer

RangeGuard is a memory protection mechanism that ECC-encodes per-value range IDs and approximately reconstructs a corrected value from its original range. PIEC borrows the principle of spending protection/recovery on numerically consequential deviations, not its representative-value replacement.

Source-backed observations from the attached PDF:
- III-B, PDF p.4: a single fraction-bit flip in a normalized value can have relative error up to 1/2; lower bits are smaller. Not every mantissa error is negligible.
- III-C, PDF p.5: tested BF16 bit positions show substantially different model effects for exponent versus mantissa/sign faults.
- V-A/V-B, PDF pp.7–8: range-ID protection and representative substitution; ideal mapping is optimized offline.
- V-D, PDF p.9: map selection by numeric format/tensor class.
- VI-E / Fig.10, PDF p.12: a fixed global sigma=4, 4-bit-RID map and tensorwise mapping have similar resilience at BER=1e-5 in that experiment. The separate sigma sensitivity test uses 2-bit RIDs and shows loss from overly narrow or broad mapping. These are different configurations and do not establish universal layer-insensitivity.

Reference: [RangeGuard PDF](../../50_references/PIM-ECC/RangeGuard.pdf), [primary HTML](https://arxiv.org/html/2605.04563v1).

The user's earlier observation of strong layer-to-layer tolerance variation motivates conditional thresholds. Its original data/method have not been independently retrieved, and that observation must not be attributed to RangeGuard Fig.10.

## 5. Relation to V-ABFT

V-ABFT already pre-calibrates an effective precision/platform coefficient e_max. It calculates an absolute row/block threshold from input statistics; its runtime detector is not simply a normalized residual comparison.

- PDF p.2, Eq.5: absolute checksum mismatch > row threshold.
- PDF pp.3–4, Eq.23–24: mean, max/min-derived variance and a statistical formula determine the data-dependent threshold.
- PDF p.4, III.6: accumulator/output/checksum precision and pre/post-quantization verification affect the residual; input dtype alone is insufficient.
- PDF p.6, Algorithm 1: row/block statistics, not threshold generation for every MAC.
- PDF p.7, VI.8: author-reported Ascend 910B threshold calculation adds <2% overhead; total fault-tolerant GEMM averages 11.98%. A static threshold does not eliminate the entire ABFT overhead.

Inference for a fair future comparator: fixed-weight statistics can be cached, leaving activation statistics/formula evaluation. This is not our selected runtime design; it avoids comparing static metadata against an unnecessarily expensive implementation of V-ABFT.

Reference: [V-ABFT PDF](../../50_references/PIM-ECC/v-ABFT.pdf), [primary HTML](https://arxiv.org/html/2602.08043v1).

## 6. Closest related work and novelty boundary

[ApproxABFT, primary paper v5](https://arxiv.org/html/2302.10469v5):
- IV-B uses a predefined total checksum-deviation threshold to skip recovery for small mismatches.
- IV-C adds row/column-deviation filtering and includes zero-reset approximation for ambiguous multiple errors.
- V searches layer thresholds and block sizes subject to accuracy/overhead constraints.

Thus offline tolerance thresholds, layer specialization and skipping unnecessary ABFT recovery are not new by themselves. PIEC maintains checksum correction plus retry rather than adopting representative/zero-reset replacement.

Potential PIM contributions discussed, still PROPOSED: physical lane-to-output grouping, independent checksum execution, FP8/checksum precision co-design, compact metadata implementation, and actual PIM latency/energy benefit at matched quality and harmful-acceptance constraints.

## 7. Open implementation details

- Exact tensor/layer/operator/range keys and whether profiles are shared.
- Threshold values, metadata width/location/versioning and relation to quantization scale.
- Residual aggregation and fixed scale coefficients.
- Input, accumulator, checksum-storage and verifier precision; reduction shape; verification cut.
- Fault domain, correction uniqueness/authorization and retry state/limits.

A two-FP32-comparator profile would use 8 bytes for its values, but this is only an illustrative storage count, not a selected format. Metadata belongs in model/operator configuration unless a later design justifies another placement; no per-packet replication or specific LPDDR6 metadata budget is assumed.

## 8. Caveats retained for later validation

With data errors e_y, checksum errors e_z and numerical residual eta:

\[
s=C e_y-e_z+\eta.
\]

For one wrong output and a clean checksum path, residual size can track the output error. For multiple errors, the projection can cancel: with checksum rows (1,1,1) and (1,2,3), errors (M,-2M,M) yield zero syndrome. Coupled e_z=C e_y can also disappear. These are not solved by choosing static or dynamic thresholds.

A weight perturbation delta_w_ij changes the output by x_j * delta_w_ij; locally small operand errors can be amplified. FP8 low fraction bits can produce appreciable relative changes, and recurrent small lane errors can accumulate. Normalized finite values, subnormals, exceptional values and saturation require distinct handling where applicable.

These are follow-up questions, not requests to execute validation now. Preserve them without redefining the user's scope or claiming a safety guarantee.

## 9. Deferred large-simulator task

**Scheduling: DEFERRED by user on 2026-10-08. No execution approval, simulator build or calibration run is requested now.**

The later GPU/large-simulator campaign should determine:
- condition-specific clean residuals and sufficient threshold margin;
- fault-to-end-to-end quality effects and selected T;
- harmful accepted errors and wrong accepted corrections;
- correction/retry frequency and total cost, including persistent faults;
- profile transfer across held-out tensor/input/value-range/sequence conditions.

Future comparison candidates: dtype/configuration-wide values, operator-class profiles, per-layer/tensor profiles, cached-weight V-ABFT and dynamic V-ABFT. Keep checksum/mapping/fault/recovery fixed when isolating the threshold policy.

Do not record tolerated mismatches as exact CE or no-error results. Keep numerical wrong-result counts and application quality separately. Numerical budgets, trials/seeds, simulator/workloads and success criteria must be specified before execution approval.

Queue: [EXP-20261008-03](../../30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation).

The existing integer/finite-field campaign is separate evidence. It does not calibrate FP thresholds or establish end-to-end tolerance.

## 10. Host delivery and weight-dependent profiles — follow-up at 17:11 KST

### Discussed host/DRAM division

The user proposed host selection of the precomputed T/profile and transmission through the memory controller to DRAM. DRAM stores the configuration and compares residuals with it, retaining checksum correction and retry. T may be reused across compatible tiles until the applicable tensor/operator configuration changes.

This is an implementation candidate. Register/command encoding, transfer/update granularity, application timing, threshold units/scale and state synchronization remain OPEN. No existing LPDDR6-PIM threshold register or command is claimed. Do not silently move V-ABFT runtime mean/variance calculation to host and call that static profile selection.

### Fair comparison with V-ABFT

V-ABFT supplies a statistics-based threshold method, not a requirement for DRAM-local generation. A PIM adaptation may generate T at host, in DRAM or through split execution. These are our implementation inferences, not PIM architectures demonstrated by the V-ABFT paper.

Fixed-weight statistics can be precomputed and cached. Host-generated V-ABFT is a reasonable comparison when activations are already host-accessible. When intermediate activations remain inside PIM memory, data/statistics transfer must be accounted for; local or split generation may instead be preferable.

Thus removing DRAM-local threshold-statistics hardware is not an inherent advantage over every V-ABFT implementation. Future comparisons should separately measure:
- host runtime statistics/formula versus precomputed table selection;
- data/statistics/threshold transfer and configuration reuse;
- local storage/comparison and checksum work;
- correction/retry frequency and total latency/energy;
- end-to-end quality and harmful acceptance at comparable constraints.

Host placement, elimination of runtime threshold computation, and application-tolerant recovery are distinct design changes.

### Weight-dependent effects — analytical implications, not results

- Magnitude, quantization scale and outliers change the numerical delta caused by the same bit-position fault.
- Signed composition/cancellation and row/channel structure can change output/checksum magnitude and normal numerical residual. There is no established monotonic rule that larger weights require a larger T.
- Actual weights and downstream model structure can change task sensitivity to output deviations.
- In GEMV, a weight change delta_w_ij gives delta_y_i = x_j * delta_w_ij. Weight characterization must include representative activation conditions.
- With a fixed absolute single-output delta and a clean checksum path, ideal s=C e depends on error size/location and checksum coefficients, not directly on original W. W matters through fault propagation, numerical residual and task tolerance.
- Fixed model weights can be included in offline calibration; none of these observations require per-execution mean/variance calculation.

### Recorded follow-up questions

1. Can tensors sharing dtype and quantization/value scale share one T, or do outliers, signs/cancellation and channel structure require tensor-specific entries?
2. Which actual-weight and representative/held-out activation conditions cover clean residual and harmful-fault behavior, including recurrent faults?
3. What is the cost of host-generated/cached-weight V-ABFT versus static selection when inputs are host-accessible or PIM-resident?
4. How should profiles be tied to model/weight version, scale, checksum/accumulator precision, group/reduction shape and verification position? Weight/quantization changes may require revalidation.
5. Keep shared profiles if they meet later-defined quality/harmful-acceptance constraints; add tensor-specific entries only where evidence requires them.

The user explicitly requested this follow-up research be recorded. No threshold values, profile count, protocol, performance claim or execution configuration is selected by this request. Extend existing EXP-20261008-03; empirical GPU/large-simulator validation remains DEFERRED and not approved to run.

## Change log

- Earlier 2026-10-08 review: static thresholds were recorded as PROPOSED.
- Current clarification: user confirmed metadata-based generous single acceptance threshold with existing checksum correction, excluded representative replacement, and deferred numerical/quality/correction validation to GPU and larger simulation.
- Uploaded only after the user's explicit saving request. No automation settings changed.
- Follow-up at 17:11 KST: recorded host delivery, fair host-generated V-ABFT comparison, weight/input-dependent profile research and profile validity. Numerical/quality validation remains deferred; no simulation executed.
