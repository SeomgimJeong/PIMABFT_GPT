# DEC g4 L1/L2: fixed actual decode and fresh-random inputs

Status: **DONE**; 44,000/44,000 completed trials.

Ten identical actual decode pairs each receive 2,000 fault repetitions per L. The random cohort receives 2,000 fresh uniform signed INT8 W/x pairs per L. These populations are never pooled. M0/M1/P0 and L comparisons are paired by their frozen seeds; 44,000 condition trials are not 44,000 independent error draws. Original L4/8/12 results remain separate.

All raw integer outputs are before bias/scales/requantization/model integration. The fault model is logical MAJ3 IID p=1.7e-6, not calibrated native MIMDRAM/AP/AAP faults. T=0, no retry, whole raw DATA+CHECK fallback on DUE/unmaterializable correction.

For each trial: E=sum(output-gold)^2; Q=sum(gold^2); relative L2=sqrt(E/Q); energy NMSE=E/Q. Reported means are arithmetic means of per-trial values, not sqrt(mean NMSE) or the pooled ratio sum(E)/sum(Q). The latter is labelled separately. Q=0 is undefined for relative cuts; exactness is separately counted.

Each confidence bound is separately pointwise one-sided95% Clopper-Pearson, conditional on one fixed real input or on the fresh-random joint population. Cross-real-input aggregates are descriptive. A statement about every input simultaneously needs separate multiplicity treatment.

## Per-cohort quality

| Input cohort | L | Policy | n | Exact | mean relative L2 | mean NMSE | P99 relative L2 | <=1% | <=2% | <=3% |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 1 | M0 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | M1 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | P0 | 2000 | 1953 | 0.0005705023 | 5.826243e-05 | 0.0106077 | 1976/2000 | 1985/2000 | 1991/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M0 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M1 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | P0 | 2000 | 1793 | 0.003421398 | 0.003975933 | 0.04781331 | 1926/2000 | 1943/2000 | 1963/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M0 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M1 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | P0 | 2000 | 1950 | 0.0005009911 | 5.472721e-05 | 0.007810234 | 1982/2000 | 1990/2000 | 1990/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M0 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M1 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | P0 | 2000 | 1771 | 0.002740963 | 0.0004185569 | 0.06239064 | 1921/2000 | 1950/2000 | 1951/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M0 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M1 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | P0 | 2000 | 1961 | 0.0002356132 | 1.35728e-05 | 0.000838608 | 1990/2000 | 1992/2000 | 1995/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M0 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M1 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | P0 | 2000 | 1780 | 0.001493675 | 0.0001132607 | 0.047629 | 1937/2000 | 1956/2000 | 1973/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M0 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M1 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | P0 | 2000 | 1944 | 0.0001738528 | 7.188864e-06 | 0.00135766 | 1993/2000 | 1995/2000 | 1995/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M0 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M1 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | P0 | 2000 | 1753 | 0.0008234254 | 4.744965e-05 | 0.01532665 | 1964/2000 | 1985/2000 | 1985/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M0 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M1 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | P0 | 2000 | 1949 | 0.0006643427 | 0.0001148558 | 0.005592903 | 1984/2000 | 1988/2000 | 1992/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M0 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M1 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | P0 | 2000 | 1770 | 0.004514003 | 0.001182696 | 0.1008387 | 1896/2000 | 1927/2000 | 1946/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M0 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M1 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | P0 | 2000 | 1951 | 0.0002453001 | 1.399148e-05 | 0.002053562 | 1988/2000 | 1994/2000 | 1997/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M0 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M1 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | P0 | 2000 | 1768 | 0.001783651 | 0.0001814055 | 0.05831679 | 1943/2000 | 1963/2000 | 1975/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M0 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M1 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | P0 | 2000 | 1940 | 0.0003650761 | 3.198306e-05 | 0.002516228 | 1984/2000 | 1987/2000 | 1992/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M0 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M1 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | P0 | 2000 | 1764 | 0.001613543 | 0.0001389889 | 0.04024009 | 1925/2000 | 1951/2000 | 1973/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M0 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M1 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | P0 | 2000 | 1948 | 0.0007451349 | 0.0001207385 | 0.01175599 | 1979/2000 | 1986/2000 | 1989/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M0 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M1 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | P0 | 2000 | 1749 | 0.05310166 | 4.63899 | 0.105428 | 1891/2000 | 1911/2000 | 1936/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | M0 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | M1 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | P0 | 2000 | 1952 | 0.000361101 | 1.992229e-05 | 0.006553442 | 1984/2000 | 1989/2000 | 1993/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | M0 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | M1 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | P0 | 2000 | 1759 | 0.001430993 | 0.000106493 | 0.05242753 | 1942/2000 | 1961/2000 | 1977/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | M0 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | M1 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | P0 | 2000 | 1959 | 8.015721e-05 | 1.587098e-06 | 0.0009376756 | 1996/2000 | 1997/2000 | 1997/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | M0 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | M1 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | P0 | 2000 | 1774 | 0.001463767 | 0.0006116321 | 0.02130489 | 1964/2000 | 1979/2000 | 1980/2000 |
| random_fullrange | 1 | M0 | 2000 | 0 | 0.9118802 | 1.839071 | 6.034432 | 0/2000 | 0/2000 | 0/2000 |
| random_fullrange | 1 | M1 | 2000 | 0 | 0.9118802 | 1.839071 | 6.034432 | 0/2000 | 0/2000 | 0/2000 |
| random_fullrange | 1 | P0 | 2000 | 1960 | 3.054003e-06 | 2.67161e-09 | 1.152185e-05 | 2000/2000 | 2000/2000 | 2000/2000 |
| random_fullrange | 2 | M0 | 2000 | 0 | 0.9118802 | 1.839071 | 6.034432 | 0/2000 | 0/2000 | 0/2000 |
| random_fullrange | 2 | M1 | 2000 | 0 | 0.9118802 | 1.839071 | 6.034432 | 0/2000 | 0/2000 | 0/2000 |
| random_fullrange | 2 | P0 | 2000 | 1784 | 1.911904e-05 | 3.554464e-08 | 0.000374469 | 2000/2000 | 2000/2000 | 2000/2000 |

Only audited DONE/returncode0 jobs with the exact planned IDs/seeds enter a report. All final vectors are retained gzip; original operands are shared or regenerated from recorded random seeds. Native node events are saved only for small qualification controls. Decoder/CORRECTED/DUE/miscorrection counters are tuple/node events, not full-GEMV probabilities.

Completed jobs: 5500/5500; pending 0; errors 0.
Tables: quality.csv, cuts.csv, counters.csv, policy_costs.csv, paired.csv, overall_descriptive.csv, coverage.csv, trial_metrics.csv.gz. Input/source/raw SHA and audit receipts are retained.
