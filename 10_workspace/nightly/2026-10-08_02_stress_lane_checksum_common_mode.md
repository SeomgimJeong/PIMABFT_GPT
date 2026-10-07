# Nightly Stress / Falsify — Lane and Checksum Correlation

**Date:** 2026-10-08

The expected 01_explore report was not present when this pass started, so this report stress-tests the strongest candidate visible in the canonical state rather than inventing conclusions for the missing report.

## Verdict

The ABFT+retry direction remains plausible, but three assumptions are unsafe.

1. **Shared compute is not independent verification.** With y=Wx and z=(CW)x, if the same compute/control defect omits contribution t in both data and checksum work, then y' = y-W[:,t]x[t] and z' = z-(CW)[:,t]x[t] = C y'. The syndrome C y' - z' is exactly zero although y' is wrong. Therefore a full-lane claim needs explicit separation or diversity between data and checksum paths.

2. **One physical lane defect need not be one ABFT-symbol error.** A persistent lane reused across multiple outputs may corrupt many symbols in one protection group. The project must first measure physical-location+persistence+schedule -> affected-symbol pattern, then choose the checksum count.

3. **Same-placement retry does not recover a persistent lane defect.** Retry is a valid fallback for transient errors, but persistent compute faults require remap, bypass, a spare lane/PU, or fallback.

## Checksum-path corruption

For syndrome s = C e_y - e_z, a candidate with signatures c_j=(1,j,j^2) must be checked as the full code H=[C|-I] if checksum symbols can fail. Example: if both a and -a are valid signatures, a data error delta at a plus second-checksum error 2a*delta yields s=delta*(1,-a,a^2), exactly matching a single data error at -a. Thus "three checksums" alone is not a proof of safe correction.

## FP stress

V-ABFT (https://arxiv.org/abs/2602.08043) shows why floating-point verification needs calibrated thresholds. Recent internal-compute fault studies (https://arxiv.org/abs/2609.19758 and https://arxiv.org/abs/2605.04213) further caution that final-output perturbations can miss structured or small internal errors. These GPU results are methodological evidence, not LPDDR6-PIM fault-rate data.

## Highest-value next checks

- Map multiplier, accumulator, lane-local state, lane control, and shared-input failures to the number/pattern of data and checksum symbols affected.
- For every candidate C, enumerate the claimed low-weight patterns over H=[C|-I] and classify unique correction, ambiguity, zero syndrome, and syndrome collision.
- Compare same-lane replay against remap/fallback for persistent failures.
- In BF16/FP8, measure clean and faulty syndrome distributions at multiplier/accumulator/pre-quantization/final-output cuts.

## Most important surviving risk

**Fault-domain correlation.** The same physical defect can affect multiple data symbols and the checksum path, while repeated execution on the same resource can reproduce the same failure. Physical mapping and propagation should therefore be fixed before checksum count.
