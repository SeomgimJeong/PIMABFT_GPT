# Actual CS-1 SEC/DEC/TEC fully-PuM frontier

Campaign status recorded by controller: **DONE_QUALITY_AND_MODEL**.

Saved-run independent audit status: **PASS**. [Audit receipt, when completed](postrun_audit_receipt.json).

Read 2,001 unique joint simulated producer attempts and 6,003 paired policy outputs; excluded 0 duplicate replays from sample counts.

Primary population is the named 4096×4096 synthetic signed-INT8 population. Any 1024² diagnostic is reported separately and cannot prune a 4K candidate. Rates are conditional on the explicitly declared graph-IID channel and healthy boundaries. Only CS-1 p1.7e-6 is newly sampled here, as a graph-derived transfer proxy, not physical calibration or correlated-chip error models. MAJ3-only lowering is distinct from MVDRAM's native MAJ3/MAJ5 implementation.

Each final quality decision recomputes E=Σ(yhat−y)² and Q=Σy² in exact integers. The three thresholds are 10000E≤Q, 2500E≤Q, and 10000E≤9Q; Q=0 requires E=0. Gold is evaluation-only. DUE, exact restoration, wrong acceptance and numerical quality have separate denominators and counters.

[residual_tail.csv](residual_tail.csv) records final-output coordinate counts, sign disagreements excluding zero-valued pairs, maximum absolute error, counts of |e|≥2^8/2^16/2^24, and the MSB histogram of nonzero absolute residuals. These are OUTPUT residual tails, not physical fault-plane attribution. They come from the same final-error loop and CRC/EOF-checked source streams, without another raw pass.

One-sided lower and upper confidence bounds each use exact 95% Clopper–Pearson coverage. A separate central 95% interval is also supplied. Only complete, valid, independently frozen confirmation cells at n=2000 receive pointwise support/exclusion labels. Pilot16 and refinement128 remain exploratory. A 1% supported cell also supports its 2% and 3% cuts for that same frozen cell; independently selected cells remain separate comparisons. No simultaneous multi-cell guarantee is claimed. An unresolved cell is not evidence that it fails the target.

## Heldout supported operating points

| Producer | Architecture / schedule | Code | g | B | L | p | ε | Successes/n | One-sided lower95 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| confirmation_000_620f972fda41 | wx_pud_hierarchical_checked_tree / balanced_tree_growing_level_width | DEC | 2 | 0 | 2 | 1.7e-06 | 1% | 2000/2000 | 0.99850326 |
| confirmation_000_620f972fda41 | wx_pud_hierarchical_checked_tree / balanced_tree_growing_level_width | DEC | 2 | 0 | 2 | 1.7e-06 | 2% | 2000/2000 | 0.99850326 |
| confirmation_000_620f972fda41 | wx_pud_hierarchical_checked_tree / balanced_tree_growing_level_width | DEC | 2 | 0 | 2 | 1.7e-06 | 3% | 2000/2000 | 0.99850326 |

## Coverage and exclusions

[coverage_status.csv](coverage_status.csv) retains all planned complete, partial, not-started and declared unavailable/not-admitted candidates. [frontier.csv](frontier.csv) preserves every measured M0/M1/P0 row and all three epsilon cuts, including negative outcomes. [no_correction_comparison.csv](no_correction_comparison.csv) compares paired attempts without requiring M0 failure. M0 has no intrinsic ECC grouping; producer_g is retained solely to identify its companion. M1 and P0 feedback paths can diverge and are separate counterfactual states.

For prefix-feedback and checked-hierarchical producers, P0 returns the entire original raw tuple when a candidate patch cannot be materialized in the declared signed physical words, as well as on decoder DUE. Decoder CORRECTED status and feedback_unmaterializable are separate raw counters; a mathematically corrected but unmaterializable patch is not silently clamped or partially written. Fresh external-merge and MVDRAM reconstructed/plane correction instead use the declared checked-integer128 external correction path without that physical feedback constraint. These policies are frozen in each profile and are not treated as an identical unconstrained P0 across architectures.

[frontier_summary.csv](frontier_summary.csv) reports the largest confirmed *tested* L per g and smallest confirmed *tested* g per L, within each exact context. It does not interpolate, assume monotonicity, declare an untested maximum, or compare different populations/channels/shapes. SEC, DEC and TEC have no built-in strength preference; compare target-supported measured latency, actual repair and circuit costs. No universal preferred architecture is selected.

[supported_choices.csv](supported_choices.csv) gives cost-only nondominance after target support, with strength-neutral code/variant labels. It also retains supported M0/M1 choices. Its cross-architecture comparison holds the input/channel/epsilon fixed and labels architecture/schedule changes as design alternatives; the paired table is required to isolate an ECC benefit. No configuration is selected merely to force M0 failure.

## Measured costs and unresolved mapping

[costs.csv](costs.csv) uses saved per-policy counters, including observed zeros. Missing counters are NA and listed explicitly; they are never free work. Normal syndrome work, alarm solving/rechecks, source/check storage and generation, capture, intermediate reads, full-state feedback, external weighted/chunk merges, scratch and logical versus allocated footprints remain distinct. B is physical chunk size; L>B can reduce decisions without reducing B-chunk capture. Serial fixed-final width, serial growing-prefix width and balanced-tree growing-level width remain separate schedule identifiers. A topology/width effect is not native log-depth latency.

[pareto.csv](pareto.csv) lists nondominated candidates only on its explicitly named measured cost axes and the pointwise lower-quality bound. Missing movement/queue/allocation fields prevent an all-in cost claim. These structural tables alone supply no implicit scalar hardware price, native throughput or PDK area. See candidate_selection.csv, timing/ and rtl/ receipts for independently measured MODEL latency and actual generic circuit evidence; missing entries remain UNAVAILABLE. [service_model.csv](service_model.csv) shows an explicitly hypothetical normal-term/bandwidth capacity grid at named offered GEMV rates. It reports required bandwidth and normal/solve-support demand, a normal-service lower bound and a throughput upper bound from named resources only. Spare normal capacity is not a queue-stability guarantee; full alarm service, queue delay and peak buffers remain OPEN without a calibrated solver and arrival/service trace. These MODEL sensitivities are not native observations.

## Reproduction and integrity

Use the campaign launcher and immutable stage plans for identical-seed replay. [report_input_index.json](report_input_index.json) records raw paths, hashes, gzip-EOF/CRC status and exact completed IDs. [confidence.json](confidence.json) records statistical rules. [reporting_receipt.json](reporting_receipt.json) identifies this reporter and generated files. The reporter does not simulate, resample, change saved raw records or fill missing outcomes. A completed bounded functional campaign does not complete the physical-CS/native/real-model research frontier.

Decoder miscorrected/wrong_accepted counters score candidates before physical-fit fallback; actual published_wrong_tuples and committed innovations are separate. P0-M1 in the finite MODEL is a net overlapped critical-path increment, not an isolated sum of alarm-service durations.
