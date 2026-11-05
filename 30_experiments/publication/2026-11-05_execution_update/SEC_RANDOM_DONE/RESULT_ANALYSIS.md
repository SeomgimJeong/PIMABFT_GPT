# SEC small-group confirmation

Status: DONE. Overall wall time and RAM allocation caps: none.

Fresh signed INT8 4096² W/x, p1.7e-6 graph-IID proxy; T=0, no retry, entire raw DATA+CHECK tuple on DUE/unmaterializable patch.
Pointwise one-sided 95% exact Clopper-Pearson intervals. Benchmarks and confirmations remain separate.
M0 is natural unprotected computation; M1 is correction-disabled protected computation; P0 is actual SEC.
The code is sec_signed_slopes_v1; matrix SHA binds each g independently.

| g | L | epsilon | P0 successes/n | 95% lower | 95% upper | evidence for 99% |
|---|---|---|---|---|---|---|
| 2 | 1 | 1% | 1964/2000 | 0.976298 | 0.986607 | EXCLUDED |
| 2 | 1 | 2% | 1974/2000 | 0.982007 | 0.990875 | UNRESOLVED |
| 2 | 1 | 3% | 1981/2000 | 0.986091 | 0.993770 | UNRESOLVED |
| 2 | 2 | 1% | 1947/2000 | 0.966800 | 0.979135 | EXCLUDED |
| 2 | 2 | 2% | 1958/2000 | 0.972922 | 0.983995 | EXCLUDED |
| 2 | 2 | 3% | 1971/2000 | 0.980282 | 0.989608 | EXCLUDED |
| 4 | 1 | 1% | 1924/2000 | 0.954195 | 0.968774 | EXCLUDED |
| 4 | 1 | 2% | 1953/2000 | 0.970130 | 0.981796 | EXCLUDED |
| 4 | 1 | 3% | 1971/2000 | 0.980282 | 0.989608 | EXCLUDED |
| 4 | 2 | 1% | 1893/2000 | 0.937474 | 0.954536 | EXCLUDED |
| 4 | 2 | 2% | 1928/2000 | 0.956372 | 0.970591 | EXCLUDED |
| 4 | 2 | 3% | 1948/2000 | 0.967353 | 0.979580 | EXCLUDED |

See grid_cost_quality.csv for actual software work/counters, matching MODEL latency and exact generic-area bindings.
miscorrected/wrong_accepted counters score decoder candidates before physical-fit fallback; published_wrong_tuples and committed innovations identify actual written harm.
P0−M1 is a net overlapped critical-path difference. Generic cells are unweighted counts, not PDK area.
500 MHz is a model parameter, not achieved frequency. R=KW setup and fixed-W amortization are separate cost proxies.
No native MIMDRAM timing, physical BER calibration, model accuracy, pooled SEC/DEC sample, or across-grid simultaneous 99% guarantee is claimed.
Full node reconstruction covers predeclared benchmark trial0 per cell; other trials receive vector and event-envelope audits.
