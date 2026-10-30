# EXP-20261030-03 — actual DEC/TEC quality-frontier execution

Saved physical attempt records: **51788**; unexecuted/unresolved planned attempts: **0**. These counts span distinct configurations and are never pooled into one success estimate.

The always-output policy includes raw DUE contributions in the final signed GEMV. M0 has no checks/natural widths; M1 retains each protected trace but disables correction. P0 is exact DEC/TEC with raw DUE passthrough; P1 adds only the candidate-range guard. Numeric 1% is a final-vector relative L2 criterion, not a learned-model accuracy tolerance.

## Statistical scope

All reported successes are recomputed using arbitrary-precision integer squared-norm comparisons. A zero reference succeeds only on an exactly zero residual. Each configuration's synthetic joint W/x/fault population or fixed-fixture conditional fault population remains separate. No stratified fixtures or matrix sizes are pooled.

Intervals are exact Clopper–Pearson: two-sided95%, plus a one-sided95% lower bound. Only a complete prespecified held-out confirmation batch may be CONFIRMED90/95/99. Pilot/refinement points are exploratory; 32/32 is not a99% certificate. All intervals are pointwise, with no family-wide confidence claim or outcome-dependent early-stop certification.

## Measured outcomes

| Stage | Architecture | Shape | Population | Code/g/L | Policy | Successes/n | Estimate | Lower95 one-sided | Status99 |
|---|---|---|---|---|---|---:|---:|---:|---|
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/5 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/5 | P0 | 1977/2000 | 0.98850 | 0.98375 | UNRESOLVED |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/5 | P1 | 1977/2000 | 0.98850 | 0.98375 | UNRESOLVED |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/6 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/6 | P0 | 1956/2000 | 0.97800 | 0.97180 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/6 | P1 | 1956/2000 | 0.97800 | 0.97180 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/8 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/8 | P0 | 1920/2000 | 0.96000 | 0.95202 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/8 | P1 | 1920/2000 | 0.96000 | 0.95202 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/1 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/1 | P0 | 2000/2000 | 1.00000 | 0.99850 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/1 | P1 | 2000/2000 | 1.00000 | 0.99850 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/2 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/2 | P0 | 1996/2000 | 0.99800 | 0.99543 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | DEC/1/2 | P1 | 1996/2000 | 0.99800 | 0.99543 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | TEC/1/4 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | TEC/1/4 | P0 | 1996/2000 | 0.99800 | 0.99543 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | TEC/1/4 | P1 | 1996/2000 | 0.99800 | 0.99543 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/1 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/1 | P0 | 1994/2000 | 0.99700 | 0.99409 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/1 | P1 | 1994/2000 | 0.99700 | 0.99409 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/4 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/4 | P0 | 1960/2000 | 0.98000 | 0.97404 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | DEC/1/4 | P1 | 1960/2000 | 0.98000 | 0.97404 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | TEC/1/1 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | TEC/1/1 | P0 | 1468/2000 | 0.73400 | 0.71725 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | TEC/1/1 | P1 | 1468/2000 | 0.73400 | 0.71725 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | DEC/1/1 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | DEC/1/1 | P0 | 103/2000 | 0.05150 | 0.04361 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | DEC/1/1 | P1 | 103/2000 | 0.05150 | 0.04361 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 1024x1024 | synthetic_fullrange | TEC/1/4 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 1024x1024 | synthetic_fullrange | TEC/1/4 | P0 | 1991/2000 | 0.99550 | 0.99216 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 1024x1024 | synthetic_fullrange | TEC/1/4 | P1 | 1991/2000 | 0.99550 | 0.99216 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/1 | M1 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/1 | P0 | 2000/2000 | 1.00000 | 0.99850 | CONFIRMED_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | TEC/1/1 | P1 | 2000/2000 | 1.00000 | 0.99850 | CONFIRMED_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | NONE/None/1 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | NONE/None/5 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | NONE/None/2 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | NONE/None/1 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | NONE/None/8 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 256x256 | synthetic_fullrange | NONE/None/6 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_segment | 1024x1024 | synthetic_fullrange | NONE/None/4 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | bitplane_external_productmerge | 256x256 | synthetic_fullrange | NONE/None/4 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |
| confirmation | full_product_segment | 256x256 | synthetic_fullrange | NONE/None/1 | M0 | 0/2000 | 0.00000 | 0.00000 | FAILED_EVIDENCE_POINTWISE |

## Boundaries and remaining work

- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=1 at target99%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=1 at target99%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target99%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_external_productmerge 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target99%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=4 at target99%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target90%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target95%.
- confirmation bitplane_segment 1024x1024 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=4 at target99%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=2 at target90%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=2 at target95%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P0 g1: largest confirmed **tested** L=2 at target99%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=2 at target90%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=2 at target95%.
- confirmation bitplane_segment 256x256 synthetic_fullrange DEC P1 g1: largest confirmed **tested** L=2 at target99%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=8 at target90%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=8 at target95%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P0 g1: largest confirmed **tested** L=1 at target99%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=8 at target90%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=8 at target95%.
- confirmation bitplane_segment 256x256 synthetic_fullrange TEC P1 g1: largest confirmed **tested** L=1 at target99%.

largest_L_by_g.csv and smallest_g_by_L.csv retain each target, named context and all tested neighbors. Unmeasured cells are NA. No monotonicity in L/g or interpolation to untested points is assumed.

## Cost and hardware scope

costs.csv records available actual/reference producer counts, widths, storage/capture/external work and per-trial counter means for each policy. These are functional bitline/reference quantities, not native SIMD cycles. Missing operation/storage/traffic counters remain missing rather than being silently zero. Native decoder area, clock/service time, physical link alignment, finite queue/buffer feasibility, backpressure and final drain remain OPEN unless a separately named parameter model supplies them. external_service_MODEL.csv supplies uncalibrated, explicitly parameterized 1/4-engine,1/64-tuple-capacity and bandwidth/service sensitivities, with aggregate latency lower bounds and homogeneous-queue diagnostics; it does not supply a native arrival trace or prove finite-buffer timing. Host simulation wall time is not hardware latency. A fresh external merge has no invented PuD state-repair ACK/writeback.

No native gem5 throughput, physical MIMDRAM BER, real-model accuracy/PPL, universal safe tolerance or all-shape reliability guarantee follows from these functional measurements.

## Reproducibility

Stage plan.json files preserve profile lists, sample counts and namespaces; job_completion.csv lists missing/incomplete jobs. Per-job trials.jsonl.gz stores lossless residual/seeds/counters for replay. confidence.json gives each actual denominator and CI. residual_moments.jsonl.gz gives exact mean numerators and covariance diagonal factors; the retained residual rows supply a lossless factorization of the full covariance without allocating a matrix-sized square artifact. output_norm_strata.csv remains descriptive. No former analytical forecast or retained fixed-F run is counted as a new trial.

![Actual quality comparison](figures/context_000_quality.png)

![Actual quality comparison](figures/context_001_quality.png)

![Actual quality comparison](figures/context_002_quality.png)

![Actual quality comparison](figures/context_003_quality.png)

![Actual quality comparison](figures/context_004_quality.png)

![Actual quality comparison](figures/context_005_quality.png)

![Actual quality comparison](figures/context_006_quality.png)

![Actual quality comparison](figures/context_007_quality.png)


## Predeclared shorter-L confirmation supplement

The combined confirmation input is `confirmation_supplement/combined_plan.json`; the original `confirmation/plan.json` remains byte-for-byte immutable. Supplement membership/order and fixed2000 samples were declared before the first heldout sample, and eligibility used discovery runtimes/resource projections only. Previously completed identical M0 companions are shared, not resampled or counted twice. All work shares the original4h confirmation deadline,8h campaign deadline,32worker-hour and resource budgets. A preexisting PARTIAL campaign remains PARTIAL even if the added confirmation batches finish.

The sampling-phase reporter is retained by its original Git blob/hash. The current postprocessor has only the exact recorded postrun duplicate-workload-key guard/pop repair; producer/backend/decoder/seeds and numerical output/CI arithmetic are unchanged. See `postprocessing_repair_receipt.json` and its strict diff/hash proof.

The combined discovery/refinement input is `refinement_extra_points/combined_plan.json`, including the separately predeclared bounded extra discovery points and their M0 companions. The original `refinement/plan.json` remains byte-for-byte immutable. Primary pre-combination report files are retained losslessly under `confirmation_supplement/primary_reports`; actual raw/replay references remain relative to this run root.

## Final execution reconciliation and independent verification

All selected bounded batches are complete: safety1404, pilot3584, combined refinement4800, and heldout42000 unique physical attempts (12 protected producers and9 shared M0 profiles), totaling **51,788 unique GEMVs /114,668 policy outputs**. Four completed deterministic duplicate replays are resource evidence, not extra statistical samples. Controlled incomplete native invocations remain in their original records.

The primary refinement controller reached its original2h cap with incomplete serial prefixes. The separately recorded idle-worker fragments had already completed exactly the original64 trial IDs under that same deadline; after all producers exited, full scientific identities were checked and canonical outputs were reconciled. The original PARTIAL/cap manifests and interrupted outputs are preserved in immutable backups; `completion_reconciliation/receipt.json` records the current75-job/4800-attempt result and external worker ledgers added exactly once. Root DONE_BOUNDED describes the selected bounded functional execution; unselected large-shape heldout/native/model-accuracy cells remain OPEN.

Primary sampling completed before a report-construction exception: duplicate `useful_MN_terms` keyword arguments. The exact later4-line cost-only guard/pop repair is proven against the old Git817793d reporter and the16 initial executable/config hashes in `postprocessing_repair_receipt.json`; sampler, decoder, binary, solver, outputs and CI calculation did not change. Original failure logs and primary FAILED_OR_PARTIAL manifest remain historical evidence. The first report failed before complete report files existed, so `confirmation_supplement/primary_reports` is an empty pre-combination snapshot. Final reports were generated successfully after the recorded repair.

Independent audit **PASS**: [postrun_audit_20261030T221642_012664+0900/audit_receipt.json](postrun_audit_20261030T221642_012664+0900/audit_receipt.json). Every saved final residual, integer1/2/3% decision and denominator was checked, CI endpoints were independently inverted, and10 original inputs were regenerated with matching hashes and independently evaluated using NumPy int64 matrix products. No new fault attempts were sampled.

Read-only combined-report reproduction also passed: `report_reproduction_validation.json` verifies10 table/CI files byte-for-byte, including all4516 policy rows. Reproduction used no fallback/missing jobs and did not modify its input records.

The following heatmaps display only measured L values; whiteNA is unmeasured, and C99/C95/C90 is the highest eligible pointwise target. All23 context panels, editable SVGs and cell data are in `heatmaps/`; `heatmaps/heatmap_receipt.json` records the source CSV hash and resource limits.

![Heldout C256 quality](heatmaps/heatmap_002_confirmation_aabe1aaf39df.png)

![Heldout A256 quality](heatmaps/heatmap_003_confirmation_108f142496a8.png)
