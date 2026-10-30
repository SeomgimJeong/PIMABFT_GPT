# EXP-20261030-01 — retained TEC residual and service accounting

**Executed:** 1,001 distinct retained attempts, signed M4/N16/g4/t3/r6/L4; same frozen kernel, input, seeds and sites. Four fresh-reset segments run in every attempt, including after DUE; publication is withheld if any segment is DUE. No native build, new random sampling or source modification. Independent verification is recorded separately.

| f | Attempts | Exact returned | DUE | Wrong returned |
|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 | 0 |
| 1 | 100 | 100 | 0 | 0 |
| 2 | 100 | 100 | 0 | 0 |
| 3 | 100 | 100 | 0 | 0 |
| 4 | 100 | 98 | 2 | 0 |
| 5 | 100 | 97 | 3 | 0 |
| 6 | 100 | 89 | 11 | 0 |
| 7 | 100 | 82 | 18 | 0 |
| 8 | 100 | 76 | 24 | 0 |
| 9 | 100 | 64 | 36 | 0 |
| 10 | 100 | 55 | 45 | 0 |

The table describes the fixed retained subsets, not an IID campaign or unconditional BER curve. Do not pool f strata. See summary.json for returned and predecode residual distributions and P(return), P(quality|return), P(return AND quality) with actual denominators. DUE has no final published vector: partial host sums are diagnostic only. Numeric budgets are proposed offline cuts, not validated model tolerances.

## Reached service and selection impact

Every attempt reaches 4 host decoder calls, 96 normal Cy coefficient terms and 160 per-field-rounded capture bytes (1,160 logical bits, excluding headers/alignment). Alarm counts, repaired fields, postrepair checks and host merge work vary by trial; callback_service_and_bytes.csv and cost_selection_parametric.csv retain them. These are scoped host/reference counts and hypothetical payloads, not measured hardware packets or native service time. Python decoder timing is host software time only.

Native c0/c1, ACK, queues, PuD committed repair/writeback and finite-service throughput remain OPEN. This one signed, fresh-reset case cannot select g,L for the UINT8 live-prefix matrix table. It measures whether actual accepted residuals are small/large in the retained slice and exposes normal/error cost coefficients; it cannot certify model accuracy/PPL, 99% reliability, physical BER, or general restoration.

## Historical consistency and limitations

Original raw file hashes match the published archive index. Original_outcome_consistency.json distinguishes exact saved-witness matches, full-job count/joint-histogram matches and partial-subset containment checks. Most original per-trial vectors were not archived, so a historical per-trial comparison is unavailable for those rows. The original decoder has no explicit repaired signed29 range guard; the unchanged acceptance and posthoc range flag are both preserved. Exact independent arithmetic/state checks and negative controls are in independent_validation.json after ./run.sh validate.

## Interpretation of the measured retained subset

Returned residuals were exactly zero for every returned attempt in each stratum; no wrong accepted result was observed. At f1/2/3 all100 attempts returned; f4..10 returned98/97/89/82/76/64/55 of100. Consequently all proposed numeric cuts0.1/0.5/1/2/5% give P(quality|return)=1 in this subset, but P(return AND quality) equals the declining return fraction. Relaxing an offline quality cut does not recover DUE attempts.

Before decoding, error magnitudes were often large: f1 p95 E2=1798.139 (ratio), max7192.556; f10 max8990.706. These are diagnostic raw errors, not residual errors in accepted outputs. The observations do not support assuming that unsupported corruption is automatically a small numeric perturbation.

Across the retained rows, the4004 checkpoints contain2704 CORRECTED,1157 PASS and143 DUE outcomes. Every3861 observed checkpoint with Qdata+Qcheck<=3 restored its entire codeword; no repaired value exceeded signed29. A separate deterministic checker-only overload control DOES miscorrect healthy data into a different valid codeword. Thus zero observed wrong acceptance in this subset is not an out-of-radius safety guarantee or a zero-SDC bound.

Original historical consistency:2 saved individual witnesses match exactly,14 fully selected jobs (696 attempts) match all counts and joint histograms, and11 partially selected jobs satisfy the original aggregate/histogram containment checks. Independent Fraction/RREF decoding matched all4004 checkpoints;525 supported amplitude/support controls and3 existing-trial literal row-state replays passed.

The reference normal service is constant at4 calls/96 Cy terms/160 capture bytes per attempt. Alarm calls rise from0.98/attempt at f1 to3.78 at f10, and changed fields rise from0.98 to6.72. Those branch counts help parameterize error service. Native dispatch/ACK/commit/queue costs remain OPEN; they cannot justify a native throughput ranking or transferring this fresh-reset M4 result to larger live-prefix g,L choices.

Bit-position contract: raw_metrics.highest_changed_return_bit is the low29 return-field diagnostic. The sum of four raw signed29 words needs signed31; residual_distributions.json separately reports its complete raw_host_merge_signed31 highest changed bit. Absolute numeric error-bit positions are retained independently.

![Retained outcomes and residuals](outcomes_and_residuals.svg)
