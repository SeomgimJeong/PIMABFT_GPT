# PIM H0/H1 conditional-F discovery

Status: DONE. Functional B8/ACC32 MODEL; native LP6/HBM latency OPEN.

Raw integer outputs before bias/scale/requantization. Probability is per active ACC32 bit/update.
H0 is counted once; p and L reuse paired trials. F0 controls and nonzero-F draws are separate.
Conditional weighted probability intervals include simultaneous-F coverage and omitted tail. Means are arithmetic Monte Carlo estimates with a tail-only envelope, not sampling confidence bounds.

|g|L|MAC work/M0|normal checks|worst 1% quality failure at p=1e-9|worst DUE|Pareto|
|---|---|---|---|---|---|---|
|13|64|1.46582|20224|0.016815391|0.023450845|True|
|13|128|1.46582|10112|0.016819717|0.023485103|False|
|13|256|1.46582|5056|0.016227237|0.023485103|True|
|13|512|1.46582|2528|0.01162453|0.02351936|True|
|13|1024|1.46582|1264|0.011625542|0.02351936|True|
|13|2048|1.46582|632|0.014625401|0.023519361|True|
|13|4096|1.46582|316|0.014767092|0.023519361|True|
|29|64|1.28271|9088|0.019815849|0.037593545|False|
|29|128|1.28271|4544|0.018988547|0.037593545|True|
|29|256|1.28271|2272|0.020356963|0.037593545|True|
|29|512|1.28271|1136|0.022399431|0.037593545|True|
|29|1024|1.28271|568|0.025032434|0.037594307|True|
|29|2048|1.28271|284|0.029385896|0.037594307|True|
|29|4096|1.28271|142|0.027716897|0.037594324|True|
|61|64|1.14551|4352|0.038264216|0.072303437|False|
|61|128|1.14551|2176|0.037490989|0.072303437|True|
|61|256|1.14551|1088|0.037904931|0.072303437|True|
|61|512|1.14551|544|0.044109043|0.072303437|True|
|61|1024|1.14551|272|0.046998255|0.072303437|True|
|61|2048|1.14551|136|0.052045696|0.072303437|True|
|61|4096|1.14551|68|0.0577145|0.072303437|True|

See summary.csv, stratum_stats.csv, per_module_F.csv and per_role_F.csv. Missing/NOT_RUN cells remain in the preregistered job plan; PARTIAL reports are not final confirmation.
