# Layer/dtype-specific static ABFT thresholds — RangeGuard-informed review

- Date: 2026-10-08 (Asia/Seoul)
- Status: PROPOSED / design review. The user asked to evaluate this idea; no threshold, quality budget, checksum organization or approximate-acceptance policy has been adopted.
- Scope: PIEC inference-oriented FP verification candidate. Do not treat this as proof for training, every model/input, persistent lane failures, or integer software results.
- Context: User proposes preselecting thresholds by data type and layer, storing them as metadata, and tolerating deviations that do not materially harm model output instead of recalculating a tight V-ABFT threshold on every verification.

## Assessment

A static profile selected once per layer/operator is a credible low-cost candidate. Its objective is model-quality-constrained error handling, which differs from tightly distinguishing faults from arithmetic rounding. RangeGuard supports spending protection on significant numeric deviations and shows that a coarse mapping can suffice under a measured setting. It does not establish that every small ABFT syndrome implies a benign output error.

The likely benefit is both avoiding dynamic statistics/bound evaluation and avoiding unnecessary correction/replay of tolerable deviations. The checksum computation, storage and independent verification requirements remain. No PIEC overhead reduction has been measured.

## Source-backed observations

Physical PDF page numbers below are 1-based. Attached PDFs were read locally, including visual inspection of RangeGuard Fig. 10 and V-ABFT Algorithm 1.

1. **RangeGuard** (`50_references/PIM-ECC/RangeGuard.pdf`)
   - III-B, PDF p.4: normalized FP mantissa flips have relative error bounded by 1/2 for one bit; low bits have much smaller effect. Highest mantissa bits are not automatically negligible.
   - III-C, PDF p.5: BF16 bit-position injections show substantially different model effects for mantissa/sign versus exponent faults, within that evaluation.
   - V-A/V-B, PDF pp.7–8: protect per-value range identifiers; repair by restoring an RID and substituting a range representative. Ideal map parameters can be optimized offline.
   - V-D, PDF p.9: multiple maps for numeric formats and tensor classes; a Map Tag selects the mapping.
   - VI-E/Fig.10, PDF p.12: fixed global map (sigma=4, 4-bit RID) and tensorwise mapping show similar resilience at BER=1e-5 in the plotted setting; excessively small or large sigma in the separate 2-bit-RID sensitivity test reduces quality. This supports simplicity after calibration, not arbitrary coarse settings or universal layer-insensitivity.
   - Primary web version: https://arxiv.org/html/2605.04563v1

2. **V-ABFT** (`50_references/PIM-ECC/v-ABFT.pdf`)
   - II/III, PDF pp.2–4: thresholds address normal verification differences caused by FP rounding/non-associativity. max/min/mean statistics and the variance formula are data-dependent.
   - III.6, PDF pp.4–5: e_max is empirically calibrated and can be reused for compatible accumulation/output strategies; verification before versus after output quantization changes the rounding floor. Input format alone is not the threshold key.
   - Algorithm 1 / V.2, PDF p.6: calculate thresholds per row/block, not per individual MAC. Static-weight statistics can conceptually be cached in inference, though changing activations still matter.
   - VI.8, PDF p.7: Ascend 910B implementation reports <2% additional threshold-computation overhead and 11.98% average total fault-tolerant GEMM overhead. Those are author-reported platform results; removing the threshold computation does not remove the entire 11.98% and does not establish PIM savings.
   - VII, PDF p.7: empirical ABFT threshold calibration predates V-ABFT. Offline storage of thresholds alone is not established novelty.
   - Primary web version: https://arxiv.org/html/2602.08043v1

The user's earlier observation of large layer-to-layer tolerance variation is motivation supplied in this discussion. Its original experimental dataset/method/values have not been independently retrieved here, and it must not be attributed to RangeGuard's Fig.10.

## Two distinct tolerances

- **Numerical tolerance:** a bound or high quantile of clean checksum residuals for the actual accumulator, output/checksum precision, reduction order, group size, coefficient scales and verification cut.
- **Task tolerance:** quality loss caused by output deviations, including their location, direction, sparsity, recurrence and propagation through subsequent layers.

They are related through the fault and execution model, not interchangeable scalar quantities. Do not automatically set a syndrome threshold to a task-error bound or claim that max(numerical tolerance, task tolerance) guarantees benign acceptance.

For a compatible configuration and targeted fault distribution, calibration needs separation between clean residuals and residuals from harmful faults. A larger threshold trades fewer alarms/retries for more accepted faulty outputs. If distributions overlap too much, a static comparator alone cannot deliver the requested quality/safety.

## Why a small residual is not a bound on every output

With data/checksum errors e_y/e_z and normal rounding residual eta:

s = C e_y - e_z + eta.

For an isolated erroneous output j and clean checksum path, s_k is approximately c_kj * delta; a residual threshold can then be related to the output deviation.

For several errors this implication fails. With checksum rows (1,1,1) and (1,2,3), errors (M,-2M,M) have zero syndrome for arbitrarily large M in exact arithmetic. Correlated checksum faults e_z=C e_y also disappear. Increasing a tolerance or adding a coarse profile does not repair these blind spots; they remain part of the existing physical-fault-domain problem.

RangeGuard recovers independently encoded metadata about each value's original range within its code's coverage. A broad ABFT pass threshold supplies no equivalent per-value recovery guarantee. Quantizing values/RIDs also breaks the linear relation in general: Q(Cy) != C Q(y). A threshold-only candidate must preserve the arithmetic checksum relation rather than silently replace it with RID operations.

## Proposed implementation shape

1. Offline calibration of clean residuals plus fault-to-task-quality behavior on representative inputs, with a separate held-out evaluation.
2. Begin with a few shared profile classes by data/accumulator/checksum format, operator/layer class and compatible group/reduction configuration. Let individual layers select the profile via a small ID. Create exceptional per-layer entries only if they improve the cost-quality frontier.
3. Store a small per-check threshold vector or a profile ID in layer/operator configuration; load when configuration changes. Do not replicate it as mandatory metadata on every 32-byte packet.
4. Compare residuals with the selected thresholds at runtime. Use calibrated static scale/range classes where necessary; if runtime scale selection is later proposed, account for its monitoring cost and independence.
5. Non-finite outputs/residuals and invalid metadata must take the explicit failure path, not pass a floating comparison with NaN. Decide conservative handling outside the calibration envelope.
6. Keep correction authorization separate. A broad acceptable-deviation threshold is not evidence that a candidate correction is unique or exact. Preserve independent verification and checkpoint/retry/remap requirements.
7. Protect/profile-version the threshold ID/table itself and tie it to model/config versions. Threshold metadata is control state, not ABFT redundancy.

Potential profile dependencies: model/layer/operator, operand format and quantization scale, accumulator/checksum precision, verification before/after quantization, reduction length/group size/coefficient normalization, and workload regimes that materially change activation scale. Freeze cheap dependencies in the executable profile; do not rebuild an expensive per-tile estimator accidentally.

FP8 deserves specific calibration: even its lower fraction bits can represent appreciable relative changes. INT8 and FP formats also need different interpretation; neither dtype alone nor an unconditional mantissa-ignore rule defines the application tolerance.

## Required quality accounting

Preserve ordinary bit/numeric SDC and wrong-correction counts. Additionally separate:
- fault-free accepted output;
- accepted numeric deviation with acceptable task outcome under the stated quality criterion;
- accepted deviation with harmful task outcome;
- correction/retry and resulting quality/cost;
- non-finite/catastrophic failures.

A tolerated numerical mismatch is not an exact CE and must not be hidden by renaming it no-error. Aggregate accuracy/perplexity alone may conceal rare catastrophic cases. Multi-layer simultaneous faults, recurring faults, autoregressive accumulation and held-out workload changes need evaluation. An application-quality criterion, fault frequency/persistence model and allowed failure probability are OPEN.

## Proposed discriminating comparison (not approved or executed)

Keep checksums, mapping, arithmetic, fault model and recovery fixed; vary only the threshold policy:
1. Coarse fixed profile per compatible dtype/configuration.
2. Shared layer/operator-class profiles.
3. Dedicated per-layer profiles.
4. V-ABFT-style dynamic numerical threshold (including cached static-weight statistics where applicable).

Measure: clean false alarms; benign and harmful accepted deviations; model accuracy/perplexity and catastrophic failure frequency; retry frequency; normal-path compute/data reads/storage/area/latency/energy; total latency/energy including recovery. Match end-to-end quality constraints when comparing overhead.

Decision outcomes:
- If a coarse static profile meets quality/failure criteria with the same or lower total cost, keep it.
- If only selected layers require strict thresholds, use sparse per-layer overrides rather than a large unique-map implementation.
- If changing activation scales erase the static separation margin, evaluate a small regime table or justified dynamic fallback.
- If persistent/multiple-output/checksum-correlated faults create harmful zero residuals, resolve fault mapping/checker independence; no threshold tuning can fix that.

## Next design questions

- Is bounded application-quality acceptance authorized as a PIEC goal alongside safe exact/qualified correction, or only a comparison candidate?
- What task-quality/failure budget and actual fault persistence/frequency should calibration use?
- Which profile keys are required after fixing the PIM arithmetic and verification cut?
- Does the coarse profile materially outperform cached V-ABFT on the actual PIM datapath?
- Can accepted harmless deviations be distinguished from harmful checksum cancellations in the intended physical fault model?

No canonical decision was promoted. The newly available integer/finite-field experiment campaign is separate evidence and does not calibrate FP thresholds or demonstrate end-to-end tolerance.
