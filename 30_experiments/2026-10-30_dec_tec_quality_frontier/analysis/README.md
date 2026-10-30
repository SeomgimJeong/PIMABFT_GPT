# Conditional DEC/TEC quality calculations

Status: **ANALYTICAL_ONLY**, not the requested completed fault-injection campaign.
Baseline repository commit: `3520439129675109fccca59079aca2682ee09d10`.

This is a secondary **input-bit-plane fresh-reset** calculation. Here L counts
input terms within the same input bit plane. It does not count completed INT8 WX
products. The VSC experiment must preserve that distinction and prioritize the
full-product arm requested in the surrounding discussion. No actual full-WX
success probability is supplied by this calculation.

## Reproduce

Python standard library only:

```sh
python analysis/frontier.py --output analysis/results
```

The saved results contain 3,600 uniform configurations, 896 nonuniform
configurations, 6,000 qualified uniform-frontier rows and 125 no-correction
moment scenarios. Parameters cover DEC/TEC, g1/2/4/8, L1/2/4/8/16/32/64/128/256,
five shapes, two width layouts and five p values. Nonuniform schedules are
secondary low-plane-long/high-plane-L1 comparisons. The manifest records source
hash and validation. Output files are small derived tables, not original raw
fault records. Regeneration deterministically replaces these derived tables.

## Preconditions and policy labels

- Signed INT8 W/x; positive moment coefficients `C[a,i]=(i+1)^a`, r=2t.
- Healthy original W/R/x, constants, COPY/NOT, capture, external decoder and
  external signed accumulation. Data/check MAJ gates are faultable.
- Each bit-plane segment starts fresh; disjoint role/segment/plane gate faults
  are independent Bernoulli p. Shared corrupted state or correlated physical
  faults would require another model.
- A qualified exact decoder restores every received codeword with at most t
  damaged values, including checks. Numerical code/decoder validation remains
  an executor gate; this script does not validate all decoder implementations.
- **RAW-PASS**: decoder accepted result is used; DUE passes unchanged raw data.
  This arm has the all-radius bounds only in these tables.
- **GUARDED-RAW-PASS**: additionally, if any decoded data candidate lies outside
  the declared signed accumulator range, reject the candidate and pass raw
  data. This is the arm for the magnitude/Markov bounds. It does not clip raw
  values, retry, substitute gold, or raise correction strength.
- Role-width accounting requires those actual arithmetic widths/cones. Uniform
  accounting executes and observes every role at the group's maximum width;
  no padding projection is credited. L1 can separately use proven padding
  projection, but that optimization is not silently applied to L>1.
- `gamma = ||y*||2 / sqrt(M N)` is a hypothetical fixed-input qualification
  value. It is not a random-input distribution, model-layer measurement or
  runtime gold input. Small/zero output norms need explicit evaluation.

The final E2 metric sums signed errors within each final output first, then
forms the norm. Its definition permits actual same-output cancellation. The
analytical magnitude bound below is conservative and can discard that benefit.

## Bound and costs

For role width w and segment length ell, accumulator width is
`a=w+ceil(log2 ell)` and the logical gate count is
`U=ell*w+3*(ell-1)*a`. Its error-exposure probability is
`q=1-(1-p)^U`. Poisson-binomial convolution gives pi, the probability that more
than t roles have an exposed MAJ fault. Exposure is not identical to actual
corruption: masking is allowed. However, at most t exposed roles implies at
most t damaged roles and hence exact correction under the decoder precondition.

All-radius probability is calculated both by a union bound and by the product
of independent checkpoint events. The latter is valid only under the stated
independence. Neither is a measurement of DUE/SDC or quality after overload.

For GUARDED-RAW-PASS, each returned data value and its clean reference lie in
the same signed a-bit range. Hence its absolute residual is at most
`D=2^a-1`. Define b for one segment/plane as `D*abs(bit_weight)` and I as its
overload-exposure indicator. For each output,

`abs(final error) <= sum_j b_j I_j`.

With independent segment/plane events,

`E[error^2] <= sum_j b_j^2 pi_j + 2 sum_(j<k) b_j b_k pi_j pi_k`.

This nonnegative-coefficient expansion justifies using exposure upper bounds;
the code uses its equivalent variance-plus-squared-mean form. Independence
between different outputs is not needed here. Sum this expression across
outputs, obtaining A. Markov gives

`P(E2 > epsilon) <= A / (epsilon^2 ||y*||2^2)`.

The table combines the better of this bound and the all-radius lower bound.
If all-radius already meets a target, its gamma requirement is recorded as 0
to mean that it has no output-norm precondition. This does not license dividing
by a zero norm; zero-reference cases use exact-zero error for the primary
relative criterion and also report absolute error.

Costs include logical MAJ, scratch COPY, full-adder NOT, packed and field-byte-
rounded capture, direct verification coefficient terms, external shifted adds,
and checksum/total source storage. They do not represent native cycles or
complete system energy. Source loads, packets, buffering, service queues and
layout allocation require separate accounting. COPY/NOT being fault-free
does not make them free.

## Useful anchor numbers

All numbers below are conditional lower bounds at p9.2e-5, role-width,
M=N4096 and **gamma=5500**, with the GUARDED-RAW-PASS policy. A small-g preference
does not necessarily minimize total work.

| Code | g | Uniform L | P(E2<=1%) lower | Packed capture | MAJ |
|---|---:|---:|---:|---:|---:|
| DEC | 1 | 1 | 99.8132% | 640 MiB | 5,368,709,120 |
| DEC | 2 | 1 | 99.3507% | 464 MiB | 3,892,314,112 |
| DEC | 4 | 1 | 97.8630% | 328 MiB | 2,751,463,424 |
| TEC | 1 | 2 | 99.2055% | 504 MiB | 20,199,768,064 |
| TEC | 2 | 2 | 95.5679% | 372 MiB | 15,065,939,968 |
| TEC | 4 | 1 | 99.9874% | 472 MiB | 3,959,422,976 |

At N16384, TEC g1/L2 and g2/L2 become 99.2054% and 95.5641% respectively
under the same gamma condition; costs are four times the 4096-square figures.
DEC L2 is not certified even at90% for gamma5500 by this conservative bound.
That is **not a prediction that its observed quality fails**.

At lower p1e-5 and gamma5500, the largest power-of-two L in the tested grid
certified at99% is DEC g1/2/4:L2; TEC g1:L8 and g2/4:L4. At p1e-6 these become
DEC g1/2/4:L8; TEC g1:L64 and g2/4:L32. BER cannot be lowered by changing a
simulation parameter and then claiming the original hardware meets it.

g1 makes the moment code a 5-value (DEC) or7-value (TEC) repetition code, which
can simplify the decoder. Repeated/check source/storage and arithmetic costs
still count. It is not a general g2+ moment decoder area measurement.

## No-correction reference: what is and is not known

`no_correction_bitplane_l1_moments.csv` is the true no-checksum/no-correction
8-bit data-only **L1 bit-plane** model. There are64MN independent AND-result
bits. Let p be their error probability and S=21845, the sum of squared signed
INT8 bit weights. For fixed W,x, linear reconstruction gives exactly

`E[e_i] = p (N - 2 y_i)`

`Var(e_i) = N p(1-p) S^2`.

No zero-mean cancellation assumption is used. The norm-only expectation bound
uses `||N*1-2y|| <= sqrt(MN)*(sqrt(N)+2gamma)`. At gamma5500, p9.2e-5 and
4096-square, the square root of the expected squared relative error is bounded
above by3.8095%. This is **not** a measured RMS, percentile, or success rate.
The Markov lower bound on1% success is0 and cannot be read as predicted0%.

A separate Cantelli upper bound is also supplied. Put Q=sum_i e_i^2 and
V=Np(1-p)S^2. Independent output-row errors imply

`Var(Q) <= M[2V^2 + K4 + 4 T3 B + 4 V B^2]`,

where `B=p(N+2sqrt(N)*gamma)`,
`T3=Np(1-p)|1-2p| (sum_a 2^(3a))^2`, and
`K4=Np(1-p)|1-6p(1-p)| (sum_a 2^(4a))^2`.
This follows from `Var(e_i^2)=2V^2+kappa4_i+4mu_i*mu3_i+4mu_i^2 V` and
norm bounds on the means. If `d=MN[p(1-p)S^2-epsilon^2 gamma^2]>0`, then

`P(E2<=epsilon) <= VarBound(Q)/(VarBound(Q)+d^2)`.

At **exact gamma5500**, p9.2e-5, these conditional upper bounds on1% success
are0.08364% for4096-square,0.02092% for16384x4096 and0.06326% for4096x16384.
They are mathematical upper bounds under this raw model, not observed rates.
Do not apply this upper bound to every input with gamma>=5500: larger gamma
can make raw relative quality better. The DEC/TEC lower-bound qualification
and this raw upper-bound qualification have different directions.

The no-correction cost at4096-square is1,073,741,824 MAJ,
3,221,225,472 scratch COPY,128 MiB packed capture and134,217,728 external
shifted adds, with no checksum storage or syndrome work. A same-trace
decoder-disabled ablation retains the checksum/capture/check overhead and is
therefore a separate comparison. Wider uniform data outputs also have a
different raw error law unless an explicit justified projection is applied.

No numerical success rate is fabricated for unprotected full-WX or L>1
bit-plane arithmetic. They require the requested actual fault-injection
baseline and final-output measurements.

## Validation and interpretation

The script checks heterogeneous tails against exhaustive Bernoulli sums,
bounded squared residual against exhaustive indicator combinations, signed
widths, ragged groups/windows, p0, and raw mean/variance and squared-error
variance bounds against all16 signed2-bit input pairs and all16 error masks.
It does not test native timing or a new decoder.

An uncertified point is not an infeasible point. The empirical experiment
should explore longer L even when these lower bounds are weak, keep all actual
same-output cancellation, and refine observed frontiers without assuming
strict monotonicity. No scalar gamma scenario replaces measured workload
inputs or permits selecting only successful inputs from the denominator.
