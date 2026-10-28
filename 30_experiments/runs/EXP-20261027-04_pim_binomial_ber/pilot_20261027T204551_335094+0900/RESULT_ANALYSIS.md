# EXP-20261027-04 execution

Status: DONE_PILOT. Updated 2026-10-27T20:54:46.162172+09:00. Completed 8932/8932 planned jobs; 307,460 actual functional trials.

[Summary](summary.csv) · [Strata](strata.csv) · [Reweighted curves](reweighted.csv) · [Direct MC](direct_mc.csv) · [Confidence bounds](confidence_intervals.csv) · [Crosschecks](fixed_vs_direct_crosscheck.csv)

Reweighted points with missing mass <=1e-4: 288/384. Other points remain unresolved by stratification; use direct MC where available. Missing tail is never assigned success. Analytical P(F<=t) counts primitive events and is not measured decoder coverage. Conditional metrics retain their own numerators/denominators; exact accepted includes masking.

CP intervals are exact binomial intervals with Bonferroni across measured strata/metrics. While predetermined profile samples are incomplete, displayed fixed-n bands are exploratory and are not certified under wall-clock censoring;99% flags remain disabled. Multiple checkpoints in one GEMV use bounded-cluster Hoeffding intervals rather than treating correlated checkpoints as independent. Permanent lane rows enumerate locations, not independent physical devices; no binomial device confidence interval is assigned.

No native PIM throughput, FP, PIM simulator selection, PIEC retry or C2M+PIEC experiment is performed. PuM timing is labeled PuD_PROXY wherever native MAT support/measurement is absent. C2M conservative parity re-encode cost is not claimed optimal. See [LIMITATIONS](LIMITATIONS.md) and [manifest](manifest.json).
