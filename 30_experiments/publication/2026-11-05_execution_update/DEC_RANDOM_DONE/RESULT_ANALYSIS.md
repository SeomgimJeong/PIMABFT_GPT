# DEC small-group confirmation

Status: DONE. Overall wall time cap: none.

Fresh signed INT8 4096² W/x, p1.7e-6 graph-IID proxy; T=0, no retry, raw DUE fallback.
Pointwise one-sided 95% exact Clopper-Pearson intervals. Benchmarks and confirmations remain separate.
M0 is natural unprotected computation; M1 is correction-disabled protected computation; P0 is actual DEC.
The small-g compact-prefix matrix differs from the g64 positive-moment matrix.

| g | L | epsilon | P0 successes/n | 95% lower | 95% upper | evidence for 99% |
|---|---|---|---|---|---|---|
| 2 | 1 | 1% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 1 | 2% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 1 | 3% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 2 | 1% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 2 | 2% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 2 | 3% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 4 | 1% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 4 | 2% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 4 | 3% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 2 | 8 | 1% | 1996/2000 | 0.995429 | 0.999317 | SUPPORTED |
| 2 | 8 | 2% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 2 | 8 | 3% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 4 | 1 | 1% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 4 | 1 | 2% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 4 | 1 | 3% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 4 | 2 | 1% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 4 | 2 | 2% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 4 | 2 | 3% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 4 | 4 | 1% | 1998/2000 | 0.996855 | 0.999822 | SUPPORTED |
| 4 | 4 | 2% | 1998/2000 | 0.996855 | 0.999822 | SUPPORTED |
| 4 | 4 | 3% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 4 | 8 | 1% | 1989/2000 | 0.990913 | 0.996913 | SUPPORTED |
| 4 | 8 | 2% | 1997/2000 | 0.996128 | 0.999591 | SUPPORTED |
| 4 | 8 | 3% | 1998/2000 | 0.996855 | 0.999822 | SUPPORTED |
| 8 | 1 | 1% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 8 | 1 | 2% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 8 | 1 | 3% | 2000/2000 | 0.998503 | 1.000000 | SUPPORTED |
| 8 | 2 | 1% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 8 | 2 | 2% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 8 | 2 | 3% | 1999/2000 | 0.997630 | 0.999974 | SUPPORTED |
| 8 | 4 | 1% | 1995/2000 | 0.994751 | 0.999014 | SUPPORTED |
| 8 | 4 | 2% | 1995/2000 | 0.994751 | 0.999014 | SUPPORTED |
| 8 | 4 | 3% | 1996/2000 | 0.995429 | 0.999317 | SUPPORTED |
| 8 | 8 | 1% | 1959/2000 | 0.973483 | 0.984432 | EXCLUDED |
| 8 | 8 | 2% | 1982/2000 | 0.986683 | 0.994175 | UNRESOLVED |
| 8 | 8 | 3% | 1986/2000 | 0.989078 | 0.995763 | UNRESOLVED |

See grid_cost_quality.csv for matching MODEL latency, repair counters and exact generic area bindings.
P0−M1 is a net overlapped critical-path difference. Generic cells are unweighted counts, not PDK area.
500 MHz is a model parameter, not achieved frequency. R=KW setup and fixed-W amortization are separate cost proxies.
No native MIMDRAM timing, physical BER calibration, model accuracy, or across-grid simultaneous 99% guarantee is claimed.
Full node reconstruction covers predeclared benchmark trial0 per cell; other trials receive vector and event-envelope audits.
