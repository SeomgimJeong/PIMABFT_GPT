# DEC g4 L1/L2: fixed actual decode and fresh-random inputs

Status: **PARTIAL**; 11,280/44,000 completed trials.

Ten identical actual decode pairs each receive 2,000 fault repetitions per L. The random cohort receives 2,000 fresh uniform signed INT8 W/x pairs per L. These populations are never pooled. M0/M1/P0 and L comparisons are paired by their frozen seeds; 44,000 condition trials are not 44,000 independent error draws. Original L4/8/12 results remain separate.

All raw integer outputs are before bias/scales/requantization/model integration. The fault model is logical MAJ3 IID p=1.7e-6, not calibrated native MIMDRAM/AP/AAP faults. T=0, no retry, whole raw DATA+CHECK fallback on DUE/unmaterializable correction.

For each trial: E=sum(output-gold)^2; Q=sum(gold^2); relative L2=sqrt(E/Q); energy NMSE=E/Q. Reported means are arithmetic means of per-trial values, not sqrt(mean NMSE) or the pooled ratio sum(E)/sum(Q). The latter is labelled separately. Q=0 is undefined for relative cuts; exactness is separately counted.

Each confidence bound is separately pointwise one-sided95% Clopper-Pearson, conditional on one fixed real input or on the fresh-random joint population. Cross-real-input aggregates are descriptive. A statement about every input simultaneously needs separate multiplicity treatment.

## Per-cohort quality

| Input cohort | L | Policy | n | Exact | mean relative L2 | mean NMSE | P99 relative L2 | <=1% | <=2% | <=3% |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 1 | M0 | 512 | 0 | 113.8067 | 28714.13 | 696.5758 | 0/512 | 0/512 | 0/512 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | M1 | 512 | 0 | 113.8067 | 28714.13 | 696.5758 | 0/512 | 0/512 | 0/512 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | P0 | 512 | 503 | 0.0002042541 | 5.735766e-06 | 0.001678039 | 508/512 | 509/512 | 511/512 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M0 | 520 | 0 | 112.7693 | 28307.61 | 696.536 | 0/520 | 0/520 | 0/520 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M1 | 520 | 0 | 112.7693 | 28307.61 | 696.536 | 0/520 | 0/520 | 0/520 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | P0 | 520 | 470 | 0.001730007 | 0.0001291824 | 0.04243113 | 503/520 | 505/520 | 509/520 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M0 | 512 | 0 | 186.4702 | 83427.55 | 1032.299 | 0/512 | 0/512 | 0/512 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M1 | 512 | 0 | 186.4702 | 83427.55 | 1032.299 | 0/512 | 0/512 | 0/512 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | P0 | 512 | 499 | 0.000876411 | 0.0001564737 | 0.007369846 | 508/512 | 509/512 | 509/512 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M0 | 520 | 0 | 186.7336 | 83397.66 | 1032.077 | 0/520 | 0/520 | 0/520 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M1 | 520 | 0 | 186.7336 | 83397.66 | 1032.077 | 0/520 | 0/520 | 0/520 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | P0 | 520 | 450 | 0.003494546 | 0.0004862962 | 0.06246608 | 495/520 | 505/520 | 505/520 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M0 | 512 | 0 | 58.98508 | 7331.004 | 392.0889 | 0/512 | 0/512 | 0/512 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M1 | 512 | 0 | 58.98508 | 7331.004 | 392.0889 | 0/512 | 0/512 | 0/512 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | P0 | 512 | 499 | 0.0004679229 | 2.809152e-05 | 0.005629401 | 507/512 | 508/512 | 509/512 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M0 | 520 | 0 | 59.03056 | 7291.73 | 392.001 | 0/520 | 0/520 | 0/520 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M1 | 520 | 0 | 59.03056 | 7291.73 | 392.001 | 0/520 | 0/520 | 0/520 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | P0 | 520 | 455 | 0.002063783 | 0.0001578116 | 0.04793484 | 498/520 | 504/520 | 510/520 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M0 | 512 | 0 | 37.82599 | 3160.444 | 251.4656 | 0/512 | 0/512 | 0/512 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M1 | 512 | 0 | 37.82599 | 3160.444 | 251.4656 | 0/512 | 0/512 | 0/512 |
| fx03_layer0_q_proj_57dc977d23 | 1 | P0 | 512 | 489 | 0.0002090288 | 8.453968e-06 | 0.003613973 | 510/512 | 511/512 | 511/512 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M0 | 520 | 0 | 37.62381 | 3125.824 | 251.4604 | 0/520 | 0/520 | 0/520 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M1 | 520 | 0 | 37.62381 | 3125.824 | 251.4604 | 0/520 | 0/520 | 0/520 |
| fx03_layer0_q_proj_57dc977d23 | 2 | P0 | 520 | 449 | 0.0005773749 | 1.499895e-05 | 0.01539465 | 510/520 | 517/520 | 517/520 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M0 | 512 | 0 | 225.2157 | 109650.3 | 1470.348 | 0/512 | 0/512 | 0/512 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M1 | 512 | 0 | 225.2157 | 109650.3 | 1470.348 | 0/512 | 0/512 | 0/512 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | P0 | 512 | 503 | 0.0009322308 | 0.000257517 | 0.005592903 | 507/512 | 508/512 | 510/512 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M0 | 520 | 0 | 224.5564 | 109221.1 | 1470.276 | 0/520 | 0/520 | 0/520 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M1 | 520 | 0 | 224.5564 | 109221.1 | 1470.276 | 0/520 | 0/520 | 0/520 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | P0 | 520 | 449 | 0.005682974 | 0.001756621 | 0.1631339 | 486/520 | 494/520 | 504/520 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M0 | 512 | 0 | 75.96941 | 12107.88 | 479.1069 | 0/512 | 0/512 | 0/512 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M1 | 512 | 0 | 75.96941 | 12107.88 | 479.1069 | 0/512 | 0/512 | 0/512 |
| fx05_layer0_out_proj_d2898525e7 | 1 | P0 | 512 | 502 | 0.0005186508 | 4.277493e-05 | 0.01319951 | 506/512 | 509/512 | 510/512 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M0 | 520 | 0 | 76.06317 | 12110.88 | 479.0623 | 0/520 | 0/520 | 0/520 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M1 | 520 | 0 | 76.06317 | 12110.88 | 479.0623 | 0/520 | 0/520 | 0/520 |
| fx05_layer0_out_proj_d2898525e7 | 2 | P0 | 520 | 471 | 0.001681413 | 0.0001822546 | 0.02916109 | 503/520 | 511/520 | 516/520 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M0 | 504 | 0 | 104.871 | 24435.12 | 661.6889 | 0/504 | 0/504 | 0/504 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M1 | 504 | 0 | 104.871 | 24435.12 | 661.6889 | 0/504 | 0/504 | 0/504 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | P0 | 504 | 491 | 0.000314171 | 9.079e-06 | 0.009839002 | 498/504 | 499/504 | 502/504 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M0 | 520 | 0 | 104.6451 | 24229.77 | 661.5747 | 0/520 | 0/520 | 0/520 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M1 | 520 | 0 | 104.6451 | 24229.77 | 661.5747 | 0/520 | 0/520 | 0/520 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | P0 | 520 | 460 | 0.002039002 | 0.000216715 | 0.04030361 | 496/520 | 506/520 | 513/520 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M0 | 504 | 0 | 268.0986 | 158904.3 | 1553.773 | 0/504 | 0/504 | 0/504 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M1 | 504 | 0 | 268.0986 | 158904.3 | 1553.773 | 0/504 | 0/504 | 0/504 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | P0 | 504 | 495 | 0.000740654 | 0.0001068533 | 0.00580094 | 500/504 | 501/504 | 502/504 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M0 | 512 | 0 | 266.693 | 157148.6 | 1553.415 | 0/512 | 0/512 | 0/512 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M1 | 512 | 0 | 266.693 | 157148.6 | 1553.415 | 0/512 | 0/512 | 0/512 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | P0 | 512 | 461 | 0.004158166 | 0.0007093796 | 0.1820358 | 487/512 | 490/512 | 499/512 |
| fx08_layer31_q_proj_2e220d547c | 1 | M0 | 504 | 0 | 60.26655 | 8318.53 | 432.8995 | 0/504 | 0/504 | 0/504 |
| fx08_layer31_q_proj_2e220d547c | 1 | M1 | 504 | 0 | 60.26655 | 8318.53 | 432.8995 | 0/504 | 0/504 | 0/504 |
| fx08_layer31_q_proj_2e220d547c | 1 | P0 | 504 | 492 | 0.0002837721 | 9.114629e-06 | 0.003233856 | 499/504 | 501/504 | 503/504 |
| fx08_layer31_q_proj_2e220d547c | 2 | M0 | 512 | 0 | 60.00536 | 8222.78 | 432.7066 | 0/512 | 0/512 | 0/512 |
| fx08_layer31_q_proj_2e220d547c | 2 | M1 | 512 | 0 | 60.00536 | 8222.78 | 432.7066 | 0/512 | 0/512 | 0/512 |
| fx08_layer31_q_proj_2e220d547c | 2 | P0 | 512 | 452 | 0.001314966 | 6.314452e-05 | 0.05242753 | 495/512 | 501/512 | 505/512 |
| fx09_layer0_q_proj_99351346dd | 1 | M0 | 504 | 0 | 42.51783 | 4003.578 | 248.1134 | 0/504 | 0/504 | 0/504 |
| fx09_layer0_q_proj_99351346dd | 1 | M1 | 504 | 0 | 42.51783 | 4003.578 | 248.1134 | 0/504 | 0/504 | 0/504 |
| fx09_layer0_q_proj_99351346dd | 1 | P0 | 504 | 495 | 7.18801e-05 | 1.831869e-06 | 0.0002291427 | 503/504 | 503/504 | 503/504 |
| fx09_layer0_q_proj_99351346dd | 2 | M0 | 512 | 0 | 42.78346 | 4081.118 | 248.6482 | 0/512 | 0/512 | 0/512 |
| fx09_layer0_q_proj_99351346dd | 2 | M1 | 512 | 0 | 42.78346 | 4081.118 | 248.6482 | 0/512 | 0/512 | 0/512 |
| fx09_layer0_q_proj_99351346dd | 2 | P0 | 512 | 451 | 0.0007157433 | 4.094651e-05 | 0.01428146 | 506/512 | 507/512 | 508/512 |
| random_fullrange | 1 | M0 | 504 | 0 | 0.9451491 | 2.028078 | 6.075929 | 0/504 | 0/504 | 0/504 |
| random_fullrange | 1 | M1 | 504 | 0 | 0.9451491 | 2.028078 | 6.075929 | 0/504 | 0/504 | 0/504 |
| random_fullrange | 1 | P0 | 504 | 498 | 9.086949e-08 | 1.398212e-12 | 1.382122e-06 | 504/504 | 504/504 | 504/504 |
| random_fullrange | 2 | M0 | 512 | 0 | 0.9428261 | 2.017381 | 6.071234 | 0/512 | 0/512 | 0/512 |
| random_fullrange | 2 | M1 | 512 | 0 | 0.9428261 | 2.017381 | 6.071234 | 0/512 | 0/512 | 0/512 |
| random_fullrange | 2 | P0 | 512 | 467 | 1.584558e-05 | 2.411964e-08 | 0.0001854085 | 512/512 | 512/512 | 512/512 |

Only audited DONE/returncode0 jobs with the exact planned IDs/seeds enter a report. All final vectors are retained gzip; original operands are shared or regenerated from recorded random seeds. Native node events are saved only for small qualification controls. Decoder/CORRECTED/DUE/miscorrection counters are tuple/node events, not full-GEMV probabilities.

Completed jobs: 1410/5500; pending 4090; errors 0.
Tables: quality.csv, cuts.csv, counters.csv, policy_costs.csv, paired.csv, overall_descriptive.csv, coverage.csv, trial_metrics.csv.gz. Input/source/raw SHA and audit receipts are retained.
