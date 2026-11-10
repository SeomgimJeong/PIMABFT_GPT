# PuM DEC g8 L1/L2/L4: fixed actual OPT inputs

Status: **DONE**; 60,000/60,000 completed trials.

Ten fixed actual OPT decode pairs each receive 2,000 fault repetitions at L1/L2/L4, for60,000 condition trials and180,000 policy outputs. No random-W/x campaign is added. M0/M1/P0 and L comparisons are paired by their frozen seeds; condition/output counts are not independent-population counts. DATA seeds match g4; CHECK has a separate g8 namespace.

All raw integer outputs are before bias/scales/requantization/model integration. The fault model is logical MAJ3 IID p=1.7e-6, not calibrated native MIMDRAM/AP/AAP faults. T=0, no retry, whole raw DATA+CHECK fallback on DUE/unmaterializable correction.

For each trial: E=sum(output-gold)^2; Q=sum(gold^2); relative L2=sqrt(E/Q); energy NMSE=E/Q. Reported means are arithmetic means of per-trial values, not sqrt(mean NMSE) or the pooled ratio sum(E)/sum(Q). The latter is labelled separately. Q=0 is undefined for relative cuts; exactness is separately counted.

Each confidence bound is separately pointwise one-sided95% Clopper-Pearson, conditional on one fixed real input. Cross-real-input aggregates are descriptive. A statement about every input simultaneously needs separate multiplicity treatment.

## Per-cohort quality

| Input cohort | L | Policy | n | Exact | mean relative L2 | mean NMSE | P99 relative L2 | <=1% | <=2% | <=3% |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fx00_layer15_q_proj_27eaaaab4a | 1 | M0 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | M1 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 1 | P0 | 2000 | 1903 | 0.0005593668 | 2.542908e-05 | 0.01227504 | 1964/2000 | 1981/2000 | 1988/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M0 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | M1 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 2 | P0 | 2000 | 1530 | 0.02816036 | 0.9483744 | 0.1697232 | 1817/2000 | 1872/2000 | 1923/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 4 | M0 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 4 | M1 | 2000 | 0 | 109.2552 | 26232.91 | 696.6344 | 0/2000 | 0/2000 | 0/2000 |
| fx00_layer15_q_proj_27eaaaab4a | 4 | P0 | 2000 | 563 | 0.0806391 | 1.915537 | 0.6788929 | 1197/2000 | 1388/2000 | 1568/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M0 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | M1 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 1 | P0 | 2000 | 1897 | 0.001230956 | 0.0001282039 | 0.03118121 | 1955/2000 | 1975/2000 | 1975/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M0 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | M1 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 2 | P0 | 2000 | 1507 | 0.02099253 | 0.161099 | 0.2494413 | 1791/2000 | 1850/2000 | 1853/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | M0 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | M1 | 2000 | 0 | 173.1518 | 68183.03 | 1031.173 | 0/2000 | 0/2000 | 0/2000 |
| fx01_layer15_out_proj_cc5b10f3cf | 4 | P0 | 2000 | 563 | 0.574236 | 522.1548 | 0.5030168 | 1188/2000 | 1372/2000 | 1392/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M0 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | M1 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 1 | P0 | 2000 | 1914 | 0.0007769381 | 0.0003048517 | 0.01227377 | 1976/2000 | 1981/2000 | 1993/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M0 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | M1 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 2 | P0 | 2000 | 1531 | 0.05244455 | 4.757962 | 0.09525876 | 1860/2000 | 1897/2000 | 1942/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | M0 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | M1 | 2000 | 0 | 61.37918 | 8375.37 | 392.2105 | 0/2000 | 0/2000 | 0/2000 |
| fx02_layer31_q_proj_8ecd8d1380 | 4 | P0 | 2000 | 579 | 0.1173814 | 9.523117 | 0.2022743 | 1405/2000 | 1563/2000 | 1727/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M0 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | M1 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 1 | P0 | 2000 | 1902 | 0.004182726 | 0.03067558 | 0.007891364 | 1981/2000 | 1994/2000 | 1994/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M0 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | M1 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 2 | P0 | 2000 | 1514 | 0.008158134 | 0.03842346 | 0.06119471 | 1886/2000 | 1946/2000 | 1947/2000 |
| fx03_layer0_q_proj_57dc977d23 | 4 | M0 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 4 | M1 | 2000 | 0 | 39.29792 | 3351.371 | 251.4248 | 0/2000 | 0/2000 | 0/2000 |
| fx03_layer0_q_proj_57dc977d23 | 4 | P0 | 2000 | 578 | 0.08969924 | 4.09019 | 0.1731233 | 1522/2000 | 1708/2000 | 1716/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M0 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | M1 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 1 | P0 | 2000 | 1902 | 0.00153646 | 0.0001949163 | 0.04474868 | 1949/2000 | 1962/2000 | 1974/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M0 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | M1 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 2 | P0 | 2000 | 1519 | 0.01779911 | 0.0219046 | 0.3581314 | 1732/2000 | 1784/2000 | 1847/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | M0 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | M1 | 2000 | 0 | 237.6381 | 122747.9 | 1470.466 | 0/2000 | 0/2000 | 0/2000 |
| fx04_layer31_out_proj_f7edb3fae0 | 4 | P0 | 2000 | 552 | 0.9665082 | 1096.167 | 1.431797 | 1002/2000 | 1172/2000 | 1371/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M0 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | M1 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 1 | P0 | 2000 | 1905 | 0.0006148008 | 3.552318e-05 | 0.01469255 | 1971/2000 | 1985/2000 | 1990/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M0 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | M1 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 2 | P0 | 2000 | 1506 | 0.004134808 | 0.0007999851 | 0.1166327 | 1864/2000 | 1923/2000 | 1951/2000 |
| fx05_layer0_out_proj_d2898525e7 | 4 | M0 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 4 | M1 | 2000 | 0 | 73.12173 | 11488.98 | 479.4291 | 0/2000 | 0/2000 | 0/2000 |
| fx05_layer0_out_proj_d2898525e7 | 4 | P0 | 2000 | 552 | 0.2196059 | 36.13778 | 0.2612753 | 1385/2000 | 1560/2000 | 1677/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M0 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | M1 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 1 | P0 | 2000 | 1892 | 0.001867722 | 0.0009463567 | 0.02857184 | 1945/2000 | 1966/2000 | 1980/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M0 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | M1 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 2 | P0 | 2000 | 1496 | 0.007487213 | 0.001871055 | 0.1622127 | 1783/2000 | 1842/2000 | 1898/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | M0 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | M1 | 2000 | 0 | 105.1589 | 24412.36 | 662.43 | 0/2000 | 0/2000 | 0/2000 |
| fx06_layer15_q_proj_38f9fbf3f2 | 4 | P0 | 2000 | 560 | 0.08479518 | 3.522713 | 0.3716252 | 1227/2000 | 1403/2000 | 1587/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M0 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | M1 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 1 | P0 | 2000 | 1883 | 0.002872542 | 0.001516377 | 0.04740638 | 1945/2000 | 1957/2000 | 1965/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M0 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | M1 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 2 | P0 | 2000 | 1517 | 0.0123037 | 0.004134894 | 0.2103699 | 1743/2000 | 1795/2000 | 1851/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | M0 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | M1 | 2000 | 0 | 256.4384 | 148925.9 | 1553.387 | 0/2000 | 0/2000 | 0/2000 |
| fx07_layer15_out_proj_8c9f7aa43e | 4 | P0 | 2000 | 574 | 0.1308232 | 2.648882 | 1.504767 | 1058/2000 | 1220/2000 | 1370/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | M0 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | M1 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 1 | P0 | 2000 | 1892 | 0.0005165846 | 2.029601e-05 | 0.01320895 | 1972/2000 | 1985/2000 | 1991/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | M0 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | M1 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 2 | P0 | 2000 | 1515 | 0.08898125 | 4.351687 | 0.104856 | 1865/2000 | 1902/2000 | 1942/2000 |
| fx08_layer31_q_proj_2e220d547c | 4 | M0 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 4 | M1 | 2000 | 0 | 65.84792 | 9626.057 | 430.7899 | 0/2000 | 0/2000 | 0/2000 |
| fx08_layer31_q_proj_2e220d547c | 4 | P0 | 2000 | 589 | 0.1121204 | 4.4449 | 0.2345225 | 1429/2000 | 1580/2000 | 1710/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | M0 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | M1 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 1 | P0 | 2000 | 1884 | 0.0004331717 | 4.439176e-05 | 0.007618798 | 1981/2000 | 1993/2000 | 1993/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | M0 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | M1 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 2 | P0 | 2000 | 1504 | 0.006391243 | 0.02967806 | 0.06001079 | 1884/2000 | 1939/2000 | 1941/2000 |
| fx09_layer0_q_proj_99351346dd | 4 | M0 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 4 | M1 | 2000 | 0 | 42.28112 | 3920.915 | 248.4338 | 0/2000 | 0/2000 | 0/2000 |
| fx09_layer0_q_proj_99351346dd | 4 | P0 | 2000 | 587 | 0.1383933 | 15.13593 | 0.2400431 | 1537/2000 | 1732/2000 | 1743/2000 |

Only audited DONE/returncode0 jobs with the exact planned IDs/seeds enter a report. All final vectors are retained gzip; original fixed operands are shared. Node events are saved only for small qualification controls. Decoder/CORRECTED/DUE/miscorrection counters are tuple/node events. The final DUE_and_SDC_rates.csv distinguishes whole-GEMV diagnostic flag rates; outputs are returned even after raw fallback. Final comparison_g4_g8.csv gives paired quality differences and discordances, with full same-ID M0 parity.

Completed jobs: 7500/7500; pending 0; errors 0.
Tables: quality.csv, cuts.csv, counters.csv, policy_costs.csv, paired.csv, overall_descriptive.csv, coverage.csv, trial_metrics.csv.gz. Input/source/raw SHA and audit receipts are retained.
