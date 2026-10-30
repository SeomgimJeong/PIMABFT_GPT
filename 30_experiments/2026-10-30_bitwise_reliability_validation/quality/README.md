# Partial-bit numerical quality validation

Status: **DONE — synthetic integer numerical tests only.** These files do not
verify a faultable circuit, a physical BER, or LLM accuracy. The accompanying
bit-plane protection experiment must supply the probability that every
accepted protected prefix is exact.

Run:

```sh
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python run_quality.py
```

The default completed run used Python 3.12.14 / NumPy 2.3.5, 37.73 seconds,
5 matrix shapes, 7 input families, and 8 vectors per matrix/family: 280 inputs,
4,760 quality records and 1,960 prefix certificate records. Matrix shapes are
256×256, 1024×1024, 4096×4096, 16384×4096 and 4096×16384. Full matrices are
generated and multiplied; 64-element toy tiles are not substituted for them.
W and x use distinct NumPy PRNG instances and recorded independent seeds for
each shape/family. W/x byte SHA-256 values are in `results/summary.json`.

## Exact arithmetic and evaluator boundary

W and x are signed INT8. Float64 BLAS only evaluates integer dot products with
every partial sum strictly below 2^53, so the sums are exactly representable.
The largest source absolute sum here is at most 16384×128×128 = 268435456.
All results are checked integral, held as int64, and sampled rows are checked
against a separate NumPy int64 dot. The eight explicit input-bit contributions
use weights 1,2,4,8,16,32,64,-128; their sum must match an independent W@x.

Gold is used to score errors and to assert the error bound offline. The
adaptive policy's choices use only the accumulated protected prefix and the
input-derived upper bound. It never selects precision using a golden output.
Certificate comparisons use exact Python-integer squared norms. Reference
zero would require zero absolute error; relative-error ratios have no meaning
when a nonzero error is divided by zero.

## Implemented policies

* `input_floor`: zero the bottom b input bits, b=1,2,3,4, using signed floor.
* `input_nearest_clipped`: round x to the nearest multiple of 2^b (ties even),
  then clip to INT8-representable multiples [-128,128-2^b]. This is an alternate
  approximation; it does not prove physical low-bit faults have this behavior.
* `hypothetical_exact_upper_output_floor`: zero b=1,2,4,6,8,10,12 output bits
  while assuming all upper output bits already exact. This is a numerical
  diagnostic, **not an implemented or proven upper-bit protection mechanism**.
* `adaptive_certified_input_floor`: consume input planes from sign/MSB to LSB,
  then stop early only with the tight observable bound below. This tight bound
  itself requires an absolute-weight GEMV and cannot be charged as free.
* `adaptive_rowabs_certificate`: same progression using offline row absolute
  sums and an O(N+M) online bound; a practical sufficient-condition variant.

For an exact accumulated prefix a, the uncomputed input is
r_j = x_j mod 2^b, with 0<=r_j<2^b. The exact remaining contribution is Wr.
Two valid bounds on its L2 norm are:

```
B_tight = || |W| r ||_2
S_i = sum_j |W_ij|; d = max_j r_j
B_cheap = d ||S||_2
```

Accept early only if `101^2 * B^2 <= ||a||_2^2`. The triangle inequality gives
`||Wx|| >= ||a||-B >= 100B`, hence `||a-Wx||/||Wx|| <= 1%` for nonzero
reference. If the condition fails, calculate the next as-yet-uncomputed plane;
this is forward precision refinement, not retry/recomputation. At b=0 the
output is exact. External state, bound metadata and the certificate arithmetic
must be protected and included in the architecture/cost model.

## Results

The following uses **independent final W/x seeds**, 8 vectors per cell.
It reports observed counts, not a failure probability estimate with high
confidence. A single counterexample already defeats a universal guarantee.

| Shape | Fullrange input floor low1: >1% / 8 | Maximum E2 |
|---|---:|---:|
| 256×256 | 2 | 1.027008% |
| 1024×1024 | 1 | 1.003246% |
| 4096×4096 | 6 | 1.034272% |
| 16384×4096 | 5 | 1.024336% |
| 4096×16384 | 8 | 1.144556% |

Small-scale W/x uniform [-8,8] had low1 floor error about 14% (largest observed
16.152186%). All one-LSB and paired-column cancellation cases had exactly
100% error under low1 floor. Nearest rounding can remove the floor bias in
the large fullrange examples, but it still fails the small-scale, one-LSB and
cancellation cases. It is not a general 1% guarantee.

Both certified policies had **zero certificate violations**. Of the original
five general/stress families (200 inputs), neither certified any bit omission:
all evaluated every input plane, returning exact results. This conservative
certificate provides safety but no precision savings on these signed cases.

Two explicit positive controls show that the early-stop logic works:

* W in [0,127], x in [100,127]: all 40 inputs safely omitted one bit under both
  certificates; largest observed E2 was 0.497613772%. This distribution is a
  positive control and is not representative evidence for general signed LLM W.
* Even INT8 x: all 40 inputs omitted the identically-zero lowest input plane,
  with exactly zero error.

These positive controls avoid claiming a universal fixed protected-bit count.
The 1% numerical certificate is deterministic **conditional on an exact
protected prefix and exact bound computation**. It cannot turn miscorrected
prefixes or unmodeled physical errors into guaranteed outputs.

## Seed audit

An initial 200-input exploratory run reused the starting PRNG seed for the
fullrange W and x streams. Its independence assumption was rejected during
review, and its numerical results are not the final reported experiment.
A second exploratory run separated the seeds and added positive controls.
The final run used distinct PRNG objects and independent recorded seeds for
every shape/family W and x, and added the low-cost row-sum certificate. Only
the final run populates `results/`; early interim counts are superseded.

## Files

* `run_quality.py`: reproducible generation, integer checks and policies.
* `results/trials.csv`: every approximation and adaptive-policy result.
* `results/certificates.csv`: exact squared bounds, observed norms and decisions.
* `results/summary.json`: aggregation, seeds, hashes, environment and limits.
