# PIM H0/H1 conditional-F confirmation

Status: DONE. Functional B8/ACC32 MODEL; native LP6/HBM latency OPEN.

Raw integer outputs before bias/scale/requantization. Probability is per active ACC32 bit/update.
H0 is counted once; p and L reuse paired trials. F0 controls and nonzero-F draws are separate.
Conditional weighted probability intervals include simultaneous-F coverage and omitted tail. Means are arithmetic Monte Carlo estimates with a tail-only envelope, not sampling confidence bounds.

|g|L|MAC work/M0|normal checks|worst 1% quality failure at p=1e-9|worst DUE|Pareto|
|---|---|---|---|---|---|---|
|13|512|1.46582|2528|0.012325103|0.022663866|True|
|29|512|1.28271|1136|0.025069402|0.0413138|True|
|61|4096|1.14551|68|0.058759766|0.072635227|True|

See summary.csv, stratum_stats.csv, per_module_F.csv and per_role_F.csv. Missing/NOT_RUN cells remain in the preregistered job plan; PARTIAL reports are not final confirmation.
