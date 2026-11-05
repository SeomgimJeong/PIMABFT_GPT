# Fixed real-decode W/x fault experiment

Status: **DONE**. Completed distinct fixture/L/fault repetitions: **60,000/60,000**.

The ten W/x input pairs are fixed, heterogeneous fixtures. Each fixture/L cohort estimates sensitivity to independently sampled DATA/CHECK faults at p=1.7e-6. These are raw integer GEMV outputs before bias, dequantization, scaling, activation, or model integration; the result is not language-model accuracy or a sampled model-input distribution.

For each saved output, Python integers compute E=Σ(y−gold)² and Q=Σgold² exactly. Relative L2=√(E/Q) is reported only when Q>0. Cut c% is decided by the exact integer inequality 10000E≤c²Q. Q=0 observations are explicitly undefined for relative error and excluded from its cut denominator; exact outputs remain counted separately. `trial_metrics.csv.gz` retains exact E and Q.

Each bound in cuts.csv is a pointwise one-sided 95% Clopper–Pearson bound conditional on that fixed fixture/L and policy. The two displayed bounds are not a two-sided 95% interval, are not adjusted for the many comparisons, and do not certify the model population. Quantiles use empirical type-7 interpolation on individual relative-L2 values. Cross-fixture totals/rates and min/max fixture rates are descriptive only; no pooled-binomial confidence certificate is calculated. L cohorts are kept separate, including M0; no cross-L independence or extra input-pair count is claimed.

M0 is unprotected DATA arithmetic; M1 retains checking without correction; P0 uses DEC correction, atomic whole-tuple feedback, and whole received-tuple fallback on DUE or unmaterializable feedback. Decoder CORRECTED, miscorrected, and wrong_accepted are decision/candidate counters and must not be read as successful physical repairs. The distinct feedback, published-wrong, and inherited-wrap counters are listed in counters.csv and counter_definitions.json.

## Per-fixture P0 results

| Fixed fixture | L | completed / expected | exact | median relative L2 | P99 | max | ≤1% | ≤2% | ≤3% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 4 | 2000/2000 | 1162 | 0 | 0.174979 | 695.186 | 1641/2000 | 1736/2000 | 1821/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 8 | 2000/2000 | 179 | 0.0113007 | 0.699792 | 695.186 | 857/2000 | 1087/2000 | 1307/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 12 | 2000/2000 | 4 | 0.0486131 | 1.38526 | 695.186 | 292/2000 | 486/2000 | 715/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | 2000/2000 | 1160 | 0 | 0.279656 | 0.99974 | 1650/2000 | 1739/2000 | 1746/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 8 | 2000/2000 | 180 | 0.0172791 | 0.999876 | 63.857 | 835/2000 | 1053/2000 | 1083/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 12 | 2000/2000 | 7 | 0.0709501 | 3.99105 | 127.715 | 260/2000 | 457/2000 | 505/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | 2000/2000 | 1167 | 0 | 0.0982823 | 0.392759 | 1730/2000 | 1824/2000 | 1894/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 8 | 2000/2000 | 211 | 0.00665636 | 0.38178 | 0.791273 | 1088/2000 | 1333/2000 | 1558/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 12 | 2000/2000 | 10 | 0.0273298 | 1.52418 | 97.5442 | 467/2000 | 747/2000 | 1047/2000 |
| fx03_layer0_q_proj_57dc977d23 | 4 | 2000/2000 | 1156 | 0 | 0.122375 | 7.83196 | 1812/2000 | 1880/2000 | 1882/2000 |
| fx03_layer0_q_proj_57dc977d23 | 8 | 2000/2000 | 190 | 0.0038549 | 0.245256 | 250.631 | 1321/2000 | 1537/2000 | 1560/2000 |
| fx03_layer0_q_proj_57dc977d23 | 12 | 2000/2000 | 7 | 0.0173233 | 0.978998 | 250.631 | 711/2000 | 1065/2000 | 1129/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | 2000/2000 | 1149 | 0 | 0.715892 | 1.47585 | 1563/2000 | 1668/2000 | 1755/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 8 | 2000/2000 | 189 | 0.0231131 | 1.61364 | 366.537 | 699/2000 | 893/2000 | 1064/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 12 | 2000/2000 | 12 | 0.103005 | 5.77174 | 733.073 | 185/2000 | 311/2000 | 436/2000 |
| fx05_layer0_out_proj_d2898525e7 | 4 | 2000/2000 | 1134 | 0 | 0.1304 | 0.470161 | 1730/2000 | 1797/2000 | 1870/2000 |
| fx05_layer0_out_proj_d2898525e7 | 8 | 2000/2000 | 168 | 0.00761376 | 0.467525 | 119.432 | 1066/2000 | 1308/2000 | 1462/2000 |
| fx05_layer0_out_proj_d2898525e7 | 12 | 2000/2000 | 9 | 0.0328576 | 1.86613 | 59.7159 | 477/2000 | 722/2000 | 892/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | 2000/2000 | 1140 | 0 | 0.167474 | 20.6029 | 1672/2000 | 1762/2000 | 1835/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 8 | 2000/2000 | 188 | 0.0101632 | 0.649328 | 329.651 | 911/2000 | 1131/2000 | 1365/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 12 | 2000/2000 | 8 | 0.045271 | 2.57615 | 329.646 | 297/2000 | 514/2000 | 767/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | 2000/2000 | 1115 | 0 | 0.388111 | 770.442 | 1535/2000 | 1638/2000 | 1734/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 8 | 2000/2000 | 190 | 0.0255456 | 1.51971 | 770.442 | 661/2000 | 841/2000 | 1047/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 12 | 2000/2000 | 9 | 0.107907 | 6.01983 | 770.442 | 162/2000 | 291/2000 | 433/2000 |
| fx08_layer31_q_proj_2e220d547c | 4 | 2000/2000 | 1162 | 0 | 0.104869 | 26.8431 | 1748/2000 | 1842/2000 | 1911/2000 |
| fx08_layer31_q_proj_2e220d547c | 8 | 2000/2000 | 195 | 0.00677559 | 0.474164 | 26.8431 | 1104/2000 | 1346/2000 | 1544/2000 |
| fx08_layer31_q_proj_2e220d547c | 12 | 2000/2000 | 10 | 0.0297289 | 1.67776 | 429.486 | 459/2000 | 733/2000 | 1005/2000 |
| fx09_layer0_q_proj_99351346dd | 4 | 2000/2000 | 1154 | 0 | 0.0601279 | 0.960174 | 1846/2000 | 1911/2000 | 1912/2000 |
| fx09_layer0_q_proj_99351346dd | 8 | 2000/2000 | 197 | 0.00378644 | 0.241966 | 3.8421 | 1328/2000 | 1560/2000 | 1579/2000 |
| fx09_layer0_q_proj_99351346dd | 12 | 2000/2000 | 10 | 0.016915 | 0.494952 | 30.7255 | 741/2000 | 1062/2000 | 1131/2000 |

## Matched M0 versus P0

Each pair below uses the same fixture/L and repetition, never independent policy samples. Better/worse compares exact squared errors; equal error need not mean identical output vectors.

| Fixed fixture | L | n | P0 lower E | equal E | P0 higher E |
|---|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 4 | 2000 | 2000 | 0 | 0 |
| fx00_layer15_q_proj_27eaaaab4a | 8 | 2000 | 1999 | 0 | 1 |
| fx00_layer15_q_proj_27eaaaab4a | 12 | 2000 | 1999 | 0 | 1 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | 2000 | 2000 | 0 | 0 |
| fx01_layer15_out_proj_cc5b10f3cf | 8 | 2000 | 2000 | 0 | 0 |
| fx01_layer15_out_proj_cc5b10f3cf | 12 | 2000 | 2000 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | 2000 | 2000 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 8 | 2000 | 2000 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 12 | 2000 | 2000 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 4 | 2000 | 2000 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 8 | 2000 | 2000 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 12 | 2000 | 2000 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | 2000 | 2000 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 8 | 2000 | 2000 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 12 | 2000 | 1999 | 0 | 1 |
| fx05_layer0_out_proj_d2898525e7 | 4 | 2000 | 2000 | 0 | 0 |
| fx05_layer0_out_proj_d2898525e7 | 8 | 2000 | 2000 | 0 | 0 |
| fx05_layer0_out_proj_d2898525e7 | 12 | 2000 | 2000 | 0 | 0 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | 2000 | 2000 | 0 | 0 |
| fx06_layer15_q_proj_38f9fbf3f2 | 8 | 2000 | 1999 | 0 | 1 |
| fx06_layer15_q_proj_38f9fbf3f2 | 12 | 2000 | 2000 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | 2000 | 2000 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 8 | 2000 | 2000 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 12 | 2000 | 2000 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 4 | 2000 | 2000 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 8 | 2000 | 2000 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 12 | 2000 | 1999 | 0 | 1 |
| fx09_layer0_q_proj_99351346dd | 4 | 2000 | 2000 | 0 | 0 |
| fx09_layer0_q_proj_99351346dd | 8 | 2000 | 2000 | 0 | 0 |
| fx09_layer0_q_proj_99351346dd | 12 | 2000 | 2000 | 0 | 0 |

## P0 tuple and feedback diagnostics

These are event/tuple totals over the completed repetitions. Candidate decisions precede the physical feedback gate; inherited wraps occur before fresh MAJ faults. These columns are not independent trial outcomes or successful-repair counts.

| Fixed fixture | L | CORRECTED | DUE | candidate miscorrected | candidate wrong accepted | unmaterializable feedback | committed wrong tuples | inherited DATA wraps | inherited CHECK wraps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 4 | 38510006 | 13211 | 3 | 33 | 0 | 13244 | 0 | 0 |
| fx00_layer15_q_proj_27eaaaab4a | 8 | 38152434 | 52709 | 14 | 140 | 0 | 52849 | 0 | 0 |
| fx00_layer15_q_proj_27eaaaab4a | 12 | 37826267 | 125217 | 33 | 349 | 0 | 125566 | 0 | 0 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | 38506012 | 13530 | 4 | 44 | 0 | 13574 | 0 | 0 |
| fx01_layer15_out_proj_cc5b10f3cf | 8 | 38149190 | 52664 | 13 | 130 | 0 | 52794 | 0 | 0 |
| fx01_layer15_out_proj_cc5b10f3cf | 12 | 37821380 | 124874 | 28 | 284 | 0 | 125158 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | 38472910 | 13420 | 3 | 33 | 0 | 13453 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 8 | 38116521 | 51449 | 16 | 160 | 0 | 51609 | 0 | 0 |
| fx02_layer31_q_proj_8ecd8d1380 | 12 | 37791001 | 122523 | 35 | 371 | 0 | 122894 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 4 | 38383028 | 13558 | 3 | 33 | 0 | 13591 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 8 | 38028733 | 52111 | 17 | 170 | 0 | 52281 | 0 | 0 |
| fx03_layer0_q_proj_57dc977d23 | 12 | 37701559 | 121843 | 39 | 403 | 0 | 122246 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | 38579454 | 13816 | 3 | 33 | 0 | 13849 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 8 | 38222270 | 52219 | 9 | 90 | 0 | 52309 | 0 | 0 |
| fx04_layer31_out_proj_f7edb3fae0 | 12 | 37891686 | 125170 | 30 | 314 | 0 | 125484 | 0 | 0 |
| fx05_layer0_out_proj_d2898525e7 | 4 | 38712838 | 13805 | 3 | 33 | 0 | 13838 | 0 | 0 |
| fx05_layer0_out_proj_d2898525e7 | 8 | 38352435 | 53632 | 12 | 120 | 0 | 53752 | 0 | 0 |
| fx05_layer0_out_proj_d2898525e7 | 12 | 38023259 | 126177 | 38 | 380 | 0 | 126557 | 0 | 0 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | 38505032 | 13497 | 1 | 11 | 0 | 13508 | 0 | 0 |
| fx06_layer15_q_proj_38f9fbf3f2 | 8 | 38148559 | 51897 | 15 | 150 | 0 | 52047 | 0 | 0 |
| fx06_layer15_q_proj_38f9fbf3f2 | 12 | 37817579 | 125355 | 35 | 338 | 0 | 125693 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | 38547490 | 13979 | 4 | 44 | 0 | 14023 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 8 | 38189940 | 52136 | 17 | 170 | 0 | 52306 | 0 | 0 |
| fx07_layer15_out_proj_8c9f7aa43e | 12 | 37859712 | 124124 | 37 | 379 | 0 | 124503 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 4 | 38478718 | 12914 | 5 | 55 | 0 | 12969 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 8 | 38122768 | 52369 | 16 | 160 | 0 | 52529 | 0 | 0 |
| fx08_layer31_q_proj_2e220d547c | 12 | 37798730 | 123886 | 38 | 380 | 0 | 124266 | 0 | 0 |
| fx09_layer0_q_proj_99351346dd | 4 | 38379484 | 13167 | 3 | 33 | 0 | 13200 | 0 | 0 |
| fx09_layer0_q_proj_99351346dd | 8 | 38024907 | 52321 | 20 | 200 | 0 | 52521 | 0 | 0 |
| fx09_layer0_q_proj_99351346dd | 12 | 37698587 | 123651 | 44 | 451 | 0 | 124102 | 0 | 0 |

## Coverage and provenance

Jobs: 7500/7500 successfully read; pending/non-DONE jobs: 0; rejected jobs/cohorts: 0.

Only DONE/returncode=0 jobs with their exact declared trial-ID set enter a report. A partial or missing job is never labelled DONE. Duplicate trial IDs, repeated DATA or CHECK seeds within a fixed fixture/L, fixture/gold mismatch, malformed integers, truncated gzip streams, or changed completed files are rejected. A saved job config also binds each trial to its predetermined seed table. The raw trial files and execution records are never modified. summary.json records source/input/config/result SHA-256 bindings, cache verification, cohort coverage, and exclusions. These report checks establish result self-consistency; the separate original-fixture, backend, and saved-state validation receipts establish their own audit scope.

Files: quality.csv; cuts.csv; counters.csv; P0_key_counters.csv; policy_costs.csv; paired.csv; overall_descriptive.csv; trial_metrics.csv.gz; counter_definitions.json; summary.json. Static plots, when available, are derived from these CSVs.
