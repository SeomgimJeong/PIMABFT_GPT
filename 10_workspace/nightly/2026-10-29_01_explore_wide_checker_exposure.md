# Explore — wide faultable checks and PuM checkpoint reliability

- Date: **2026-10-29 (Asia/Seoul)**; trigger 2026-10-28T16:04:18.698Z.
- Source of truth: **main**, read at `3f3bb4564eebfff11e64d21cf669d27e84a943c4`.
- Status: **ANALYTICAL / PROPOSED**. Bounded integer/range/probability checks were performed in memory; no native/server campaign ran.
- Primary question: **Does correction after every complete input term provide useful whole-GEMV SEC–QEC reliability once checksum precision and its faultable execution are charged, rather than assuming checks have the exposure of an 8-bit data output?**

## 1. Answer and why this is the immediate question

**DEDUCTION:** The latest equal-exposure forecasts are highly sensitive to the unimplemented checker representation. For the current G8, unsigned W8/x8, K64 moment-code reference, exact checksum weights require **11/14/16/19/22/24/27/30 bits**. Literal reuse of the published square multiplier makes high-order checks much more expensive and exposed than the data outputs.

Under the same independent, “any event leaves its symbol wrong” abstraction used for the October28 forecasts, but using those explicit wider schedules, M256 whole-GEMV in-radius probability at p=9.2e-5 changes from **0.417336 to 1.71e-8 for TEC**, and from **0.905090 to 1.29e-7 for QEC**. These are conditional proxy calculations, **not measured physical failures, actual decoder outcomes, or a proof that PuM cannot meet the target**. Zero-padded work can mask faults; different codes or multiplier schedules can change the costs.

A bounded **PROPOSED integer Pascal-code comparison** below reduces the maximum QEC coefficient width from30 to21 bits, with all12,869 nonempty G8 square minors checked exactly. It substantially improves the same padded proxy, but still misses the target at the anchor p and does not solve capacity or state restoration.

A second architectural issue matters: putting cheap data columns and wide checks in the **same mat** does not establish that they run independently at different widths. A common widest microprogram can make the data outputs more exposed too. Separating precision classes into mats is a candidate with real allocation, transport and synchronization costs.

The next useful artifact is therefore a **checksum-width/representation-specific primitive trace and measured data/check error distribution**, rather than another equal-q curve. This is a refinement of the current follow-up, not a new adopted code or campaign.

## 2. Current repository authority and evidence

**SOURCE-BACKED REPOSITORY STATE:** [RESEARCH_CONTEXT v0.15](../../RESEARCH_CONTEXT.md), [CURRENT](../CURRENT.md), and the [October28 discussion](../active/2026-10-28_pudghost_mimdram_c2m_ber.md) govern this pass.

- Correction symbol is **one numeric partial-output value**, not a primitive fault or bit.
- PuM PIEC remains INT, **no retry**, with SEC/DEC/TEC/QEC and faultable data/check outputs. T=0 exact arithmetic is primary; T>0 is separate.
- The latest requested analysis considers **native C2M RAW first and XOR-ECC separately**. The previous same-MIMDRAM C2M ECC adaptation remains a different comparator. C2M+PIEC execution is still excluded.
- PIM61+3, no added checker MAC lanes, no erasure study and deferred PIM simulator/native timing remain.
- [EXECUTION](../../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md) now records the published bounded pilot: **17,234 jobs / 763,932 heterogeneous trials**, no job failures, whole request PARTIAL. Native builds reached their caps. These records are not independent physical fault samples or native validation.
- The [October28 analytical package](../../30_experiments/2026-10-28_pudghost_ber_analysis/README.md) is complete for its specified arithmetic/probability models, with native functional work unexecuted there. Its equal-check-exposure assumption is explicit.
- No existing results, queue status, canonical claims or schedules are changed by this report.

The lower historical “NOT RUN,” FP/erasure and common-r3-PuM language is superseded where it conflicts with these dated updates. In particular, this report does not describe the completed pilot as unexecuted.

## 3. Literature and source facts used

**REFERENCE — MIMDRAM:** The paper describes bit-serial elements and SIMD within a row segment. Its independent operations target different mat ranges; reductions include LC/GB movement and addition. It does not establish per-column independent-width programs inside one mat. [MIMDRAM, §§2.2,4.1–4.2, author PDF](https://ghose.web.illinois.edu/papers/24hpca_mimdram.pdf).

The upstream unsigned multiplication source uses one width b for both inputs and allocates 2b result planes. The addition source retains the selected output width. The header exposes common row-operation sequences, not a verified per-column early-exit mechanism:

- [multu, pinned commit](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/11_multu-plus.c#L27), blob 484bc0f2dab3666b594c1df34df4c2bbe66def3d.
- [addition, same commit](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/00_addition-plus.c#L40), blob 4ea68ac37fa5ef4dc2aca77fb925e0d3507530cb.
- [row-operation definitions](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/mimdram.h#L16), blob c58391115ae8f31f0e04556d312f2c3b4c07a4d1.

**SOURCE-BASED COUNT / OWN DERIVATION:** Counting b initial MAJs and four per b(b−1) inner iterations gives

$$
m(b)=4b^2-3b,\qquad c_{\rm mult}(b)=11b^2-5b-1.
$$

For an a-bit addition,

$$
m_{\rm add}(a)=3a,\qquad c_{\rm add}(a)=8a+1.
$$

Here m counts **MAJ sense results per participating bitline**, and c counts AP/AAP row operations. A MAJ-bearing AAP is included; AP count alone misses it. Neither count is latency or a scalar MN cycle count.

**REFERENCE — PuDGhost:** §10.1/Fig20 reports Base post-screen MAJ3 BER9.2e-5 and 2.1% column break rate under its specific screening/execution setup. The screening has8192 random samples, followed by128 further execution samples; eight-row SiMRA duplicates operands and excludes Frac. Best CS-2-1 reports91× BER improvement. §8.3.3 explicitly warns that concurrently computing columns are not independent. [PuDGhost, original paper](https://arxiv.org/pdf/2606.19119).

Accordingly, p=9.2e-5 is a **declared scalar sensitivity anchor**, not a universal MAJ/AP/AAP/copy BER for modified-decoder MIMDRAM. A fixed IID p and its transfer across operand widths, row patterns and column packing are additional assumptions. Filling checker columns can itself change physical interference; this report does not estimate that effect.

## 4. Exact arithmetic reference and width derivation

Use the explicitly limited reference configuration:

$$
W\in\{0,\ldots,255\}^{M\times K},\quad
x\in\{0,\ldots,255\}^{K},\quad
M=256,\ K=64,\ G=8.
$$

For t=1/2/3/4 use r=2t moment checks,

$$
C_{j,i}=i^j,\quad i=1,\ldots,8,\quad j=0,\ldots,r-1,
\qquad R=CW,\quad z=Rx.
$$

This is the current analytical moment reference, **not a final coefficient adoption** or the different scalable integer-RS pilot arm. The requisite augmented H=[C|-I_r] column independence and actual decoder remain distinct implementation gates; full rank of C alone is insufficient. Positive distinct nodes permit a generalized-Vandermonde minor argument in exact characteristic-zero arithmetic, as the existing protocol states. Re-encoding, modular arithmetic, rounding, or coefficient reduction must re-establish the relevant guarantee.

Let

$$
S_j=\sum_{i=1}^{8}i^j,\quad
R_{j,\max}=255 S_j,\quad
z_{j,\max}=64\cdot255^2 S_j.
$$

These nonnegative maxima are attained by all-max inputs. Define bitlength(n)=ceil(log2(n+1)) for n>0. Then exact coefficient and healthy full-prefix widths are

$$
b_j=\operatorname{bitlength}(255 S_j),\qquad
d_j=\operatorname{bitlength}(64\cdot255^2 S_j).
$$

To reuse the unmodified **square-width multiplier**, zero-extend x8 to b_j. Its product allocation is 2b_j. For this explicit padding proxy choose

$$
a_j=\max(2b_j,d_j)
$$

for the accumulation path. This is a deliberately specified implementation comparison: mathematical b_j×8 needs fewer significant product bits than b_j×b_j. Pruning, unequal-width multiplication or carry shortcuts require a different validated microprogram. A signed implementation needs its own bounds and correction; no unsigned-to-signed cost equivalence is asserted.

Data uses b=8 and a=22, since 64×255²=4,161,600 fits22 unsigned bits.

| j | S_j | Max R coefficient | R bits b_j | Healthy z bits d_j | Padded product / accumulator bits |
|---:|---:|---:|---:|---:|---:|
| 0 | 8 | 2,040 | 11 | 25 | 22 / 25 |
| 1 | 36 | 9,180 | 14 | 28 | 28 / 28 |
| 2 | 204 | 52,020 | 16 | 30 | 32 / 32 |
| 3 | 1,296 | 330,480 | 19 | 33 | 38 / 38 |
| 4 | 8,772 | 2,236,860 | 22 | 36 | 44 / 44 |
| 5 | 61,776 | 15,752,880 | 24 | 38 | 48 / 48 |
| 6 | 446,964 | 113,975,820 | 27 | 41 | 54 / 54 |
| 7 | 3,297,456 | 840,851,280 | 30 | 44 | 60 / 60 |

These are **stored coefficient / healthy numeric / chosen execution widths**, respectively. They are not interchangeable. Syndrome and decoder arithmetic must also handle full faulty return words, with widening before arithmetic. For example, if data returns any unsigned22-bit word and checks any unsigned a_j-bit word, then

$$
-(2^{a_j}-1)\le s_j\le (2^{22}-1)S_j.
$$

The corresponding signed syndrome widths for the eight rows are26/29/33/39/45/49/55/61 bits. This bound does not certify every later decoder multiplication or elimination intermediate as64-bit safe. Exact or proven multiprecision verification remains necessary.

## 5. From precision to a specific faultable workload

We examine the most frequent **complete-term** prefix checks, L=1. No arbitrary MAJ microstep is treated as a valid numeric partial.

At k=1 a value is initialized from its product. At subsequent k it multiplies and adds to a corrected previous prefix. With the full-K widths held fixed:

$$
u_{d,0}=232,\quad u_{d,1}=232+3(22)=298,
$$

$$
u_{j,0}=m(b_j),\qquad u_{j,1}=m(b_j)+3a_j.
$$

The first prefix differs from the other63. A general L groups the actual term opportunities; tails and initialization must use their true lengths.

| Symbol | First-prefix MAJs | Ordinary-prefix MAJs | Full-K64 arithmetic MAJs |
|---|---:|---:|---:|
| One data output | 232 | 298 | 19,006 |
| Check j0 | 451 | 526 | 33,589 |
| Check j1 | 742 | 826 | 52,780 |
| Check j2 | 976 | 1,072 | 68,512 |
| Check j3 | 1,387 | 1,501 | 95,950 |
| Check j4 | 1,870 | 2,002 | 127,996 |
| Check j5 | 2,232 | 2,376 | 151,920 |
| Check j6 | 2,835 | 2,997 | 191,646 |
| Check j7 | 3,510 | 3,690 | 235,980 |

The final check has roughly12.4 times the data output's arithmetic exposures over K64. This follows from this **padded schedule**, not an information-theoretic lower bound on all checksum implementations.

| Arm | r | Arithmetic MAJs per G8/K64 group | Counterfactual equal-data-cost total |
|---|---:|---:|---:|
| SEC | 2 | 238,417 | 190,060 |
| DEC | 4 | 402,879 | 228,072 |
| TEC | 6 | 682,795 | 266,084 |
| QEC | 8 | 1,110,421 | 304,096 |

For M256, the QEC arithmetic count is35,533,472 rather than9,731,072. Checks account for86.31% of the former count.

**Omitted costs:** R generation/setup, x placement/replication, source tiling, initialization beyond the template, Cy reduction, syndrome, decoder, gather, repair/writeback, resetting live state and final transport. Their actual latency, bytes and any faultable MAJs must be added. The table is not a complete timing model or actual physical active-mask count. MAJ-only makes copy errors zero by assumption; it does not make copies free in performance.

## 6. Three execution interpretations that must not be conflated

| Interpretation | Arithmetic schedule | What is assumed or missing |
|---|---|---|
| **EQUAL8**, earlier ideal reference | Every data/check value receives the W8/x8 data schedule | Reproduces the published analytical forecast; generally cannot directly represent the exact wide R coefficients. |
| **MIXED-WIDTH PAD**, new conditional proxy | Data stays8/22; each checker gets its own b_j/a_j square-padded schedule | Requires separated mat/program contexts or another validated selective schedule. We charge its different per-symbol work, while leaving resource placement and omitted helpers OPEN. |
| **COMMON-WIDTH PAD**, new conditional proxy | All G+r columns execute the largest selected b and a | Compatible with the idea of one shared width program, but exact row layout/tiling is unimplemented. It increases data exposure as well as check exposure. |

For r8, the common program is b30/a60, so every column has3,510/3,690 MAJ opportunities at first/ordinary prefixes. Equal data/check exposure is possible in that sense, but it is **not equal to the cheap232/298 schedule**.

MIMDRAM's SIMD granularity is a mat, and independent programs operate over mat ranges. A proposal to execute eight independent precision-specific schedules inside one mat needs an actual mechanism. A proposal to use separate mats must account for allocated capacity, available program engines, synchronization and movement.

A zero-extended x operand makes many upper input bits deterministic. Those operations still exist in the unchanged schedule, but their physical fault propagation can be heavily masked. The next section's absorbing-error proxy deliberately does not resolve that masking. Its unfavorable results must not be reported as measured errors from this source code.

## 7. Unequal probabilities and the conditional radius forecast

**ASSUMPTIONS OF THIS CALCULATION:**

1. Each participating MAJ bitline result independently fails with fixed probability p.
2. Any such event in a symbol's arithmetic cone leaves that numeric symbol wrong until its next successful correction; no masking/cancellation/overwrite.
3. Symbol cones are disjoint in the fault model. Shared-input/reference and cross-symbol propagation are not silently assigned independence.
4. Healthy exact code/decoder corrects when total wrong data+check symbols≤t. The statistic below is probability of staying inside that guaranteed radius.
5. Every successful checkpoint restores the future-consumed data/check state perfectly. Verification, repair and added movement are omitted from the opportunity counts here.
6. Distinct group/window outcomes compose independently. No PIEC retry.

These are close to the existing forecast assumptions, with **different checker exposures**. They do not describe the full native interpreter.

For role i with u_i opportunities,

$$
q_i(p)=1-(1-p)^{u_i}.
$$

q_i is an exposure probability; using it as output corruption implements assumption2. It is not a measured q_i. The required Poisson-binomial polynomial is

$$
P(z)=\prod_{i=1}^{G+r}[(1-q_i)+q_i z],\qquad
B_t=\sum_{\ell=0}^{t}[z^\ell]P(z).
$$

It must include faultable checks. Replacing the unequal q_i by an average does not generally give an exact distribution or a one-sided bound.

With32 groups, K64 and L1,

$$
P_{\rm radius,whole}
=\left(B_{t,\rm first}\ B_{t,\rm ordinary}^{63}\right)^{32}.
$$

This is **not an actual DUE/SDC partition**. Out-of-radius mass needs actual decoding and gold scoring, not automatic labeling as silent corruption. A decoder that changes at most t coordinates cannot restore a codeword at distance>t, but broader recovery mechanisms, different metrics, and real error masking require separate treatment.

At p=9.2e-5:

| Arm | EQUAL8 whole radius forecast | MIXED-WIDTH PAD whole radius forecast | MIXED ordinary-prefix B_t |
|---|---:|---:|---:|
| SEC | 2.7722e-26 | 9.8227e-39 | 0.957963 |
| DEC | 6.2729e-4 | 7.1107e-14 | 0.985244 |
| TEC | 0.417336 | 1.7110e-8 | 0.991256 |
| QEC | 0.905090 | 1.2854e-7 | 0.992238 |

Recomputing EQUAL8 reproduces the latest source TEC/QEC values. This establishes which analytical baseline changed; no previous stored result is overwritten or relabeled invalid.

The componentwise larger checker u_i makes EQUAL8 an optimistic **in-radius** curve relative to MIXED-WIDTH PAD inside these shared assumptions. This ordering is not a universal physical hardware reliability bound.

For COMMON-WIDTH PAD, log10 of whole forecast is approximately -157.884 / -191.895 / -303.118 / **-628.107** for SEC/DEC/TEC/QEC. The last is nonzero mathematically and underflows ordinary floating-point exponentiation; it must not be printed as a measured zero-success outcome. These extreme proxy numbers are a warning about the schedule assumption, not credible physical failure forecasts.

### A useful checker-only diagnostic

In MIXED-WIDTH PAD, at an ordinary prefix,

$$
\Pr(Q_{\rm check}>3)=0.00191394\quad\text{for TEC},
$$

$$
\Pr(Q_{\rm check}>4)=0.00237174\quad\text{for QEC}.
$$

Even if the data indicators were always healthy, the probability that every window remains inside the check-only capacity gives whole envelopes0.0201032 and0.00789038 respectively. The actual full-radius forecasts above are smaller because data errors consume capacity too.

This is a diagnostic of **capacity consumed by checks in this proxy**. It is not a universal lower bound on physical data failure, and it does not mean that a system with healthy data should repair or publish it based on an oracle.

## 8. Which p range would change the conclusion?

The same analytic model can solve for the largest p whose whole-radius forecast reaches0.99. These are **model thresholds**, with no confidence interval needed for deterministic arithmetic; the physical p and functional q law are unmeasured.

| Arm | MIXED-WIDTH PAD p at whole0.99 | COMMON-WIDTH PAD p at whole0.99 |
|---|---:|---:|
| SEC | 8.97e-7 | 4.01e-7 |
| DEC | 5.67e-6 | 1.89e-6 |
| TEC | 1.23e-5 | 3.60e-6 |
| QEC | 1.79e-5 | 4.58e-6 |

For QEC, the required p improvement relative to9.2e-5 is about5.14× in the mixed-width proxy and20.1× in the common-width proxy, before omitted helper costs.

At p=1e-5, mixed-width TEC/QEC whole forecasts are0.995603/0.999399; common-width counterparts are0.597976/0.671780. Thus grouping precision classes and mapping work differently can move a candidate across a whole-job target even with the same code.

Using9.2e-5/91≈1.01e-6 as an explicitly transferred sensitivity yields mixed-width TEC/QEC forecasts above0.999999 and common-width above0.99993. The paper's reported91× improvement does **not** establish those values for MIMDRAM, its padded operands or the complete GEMV. It identifies a potentially decision-relevant rate range to test, not a promised mitigation for this design.

L1 is the shortest **complete-term** checkpoint interval in this reference. Its failure to meet a target at the anchor p does not exclude a proven smaller partial-contribution invariant, lower-exposure multiplication, changed coefficients/groups, or real masking. None of those is assumed free or adopted here.

## 9. Storage and architectural consequences

### Spare columns are only one dimension

For G8 and byte-valued data weights, data coefficient payload is64 bits per K position. Exact checker payloads are:

| Arm | Sum of R row widths per K | Ideal packed overhead over W | Byte-rounded R bytes/K | Byte-rounded overhead |
|---|---:|---:|---:|---:|
| TEC r6 | 106 bits | 165.625% | 15 | 187.5% |
| QEC r8 | 163 bits | 254.6875% | 23 | 287.5% |

These are additional checksum source bits, excluding scratch/metadata. For M256/K64, QEC checks alone are40.75KiB ideally packed or46KiB byte-rounded, versus16KiB data weights. Logical r/G=100% does not equal their physical bit overhead.

In output-per-column placement retaining all K coefficients per column, b_j K source planes are704/896/1024/1216/1408/1536/1728/1920. The third check already fills a1024-row mat before x/product/ACC/scratch; later checks exceed it. A uniform b30 placement also pads data source planes. Therefore “512 columns are enough for M256+checks” is not a complete capacity proof.

Bit packing, source tiling and inter-mat movement can solve capacity problems, but they change the program and possibly the causal fault support. Their cost must precede native timing/reliability claims.

### Candidate actions, all PROPOSED

1. **Keep the exact code; implement true unequal-width arithmetic or validated pruning.** Count actual full-product/carry operations, signedness and high planes. This can remove padding work, but its correctness and count need a new interpreter trace. The square-padding forecast is not a lower bound on every possible arithmetic design.
2. **Separate roles/precision classes into mat ranges.** Preserve cheaper data arithmetic while scheduling wide checks elsewhere; charge allocated mats, source placement, input replication, movement and the wait for all checks before decode/commit. Available columns cannot alone establish parallelism or free cycles.
3. **Change the exact coefficient/representation design if the verified cost is too high.** Compare required H minors and actual decoder, coefficient storage and primitive work jointly. The different integer-RS pilot arm is not automatically this moment code or a drop-in low-width proof. Finite-field/CRT alternatives need injectivity/error-lift/range and conversion proofs before claiming exact integer output correction.

Splitting R into narrow limbs is another implementation of the **same logical check** when recombined. It does not add independent equations. All limbs, reconstructions, carries, movement and retained partials belong to that symbol's error cone. Correcting a final z while leaving its future-consumed limb accumulators wrong does not restore the next checkpoint. At a complete numeric boundary, repair/canonicalize all live representations or stop DUE; do not retry PIEC or invent perfect reconstruction.

### A bounded integer-code alternative: Pascal coefficients

**NEW PROPOSAL, not adoption:** at the same G8 and r≤8, compare

$$
C^{P}_{j,i}=\binom{i+j-1}{j},\qquad i=1,\ldots,8,\quad j=0,\ldots,r-1.
$$

For this finite configuration,

$$
S^{P}_j=\sum_{i=1}^{8}C^{P}_{j,i}
=\binom{8+j}{j+1}
=(8,36,120,330,792,1716,3432,6435).
$$

The coefficient widths are11/14/15/17/18/19/20/21 bits. Healthy K64 check widths are25/28/29/31/32/33/34/35, and the square-padding accumulator choices are25/28/30/34/36/38/40/42.

**Finite exact code check performed:** all12,869 nonempty square minors of the full8×8 C^P were evaluated by BigInt fraction-free elimination. Every determinant was positive, minimum1. Any selection of8 columns of H=[C^P|-I8] reduces, after expanding selected identity columns, to one of those C^P minors or the empty determinant1. Thus every8 columns are independent over the rationals; the needed lower-r prefix minor conditions are included too. This proves the stated finite exact rank condition. It is not a proof for arbitrary G, a chosen finite field, threshold arithmetic, or an implemented decoder.

| Comparison | TEC moment → Pascal | QEC moment → Pascal |
|---|---:|---:|
| Max R width | 24 → 19 bits | 30 → 21 bits |
| Total R bits per K | 106 → 94 | 163 → 135 |
| UINT8 base-256 digit count, before merges | 15 → 15 | 23 → 21 |
| Check arithmetic MAJs per G8/K64 | 530,747 → 406,147 | 958,373 → 629,069 |
| Mixed padded whole-radius proxy, p9.2e-5 | 1.7110e-8 → 3.4391e-5 | 1.2854e-7 → 0.00714540 |

This changes a meaningful tradeoff: coefficients and square-multiplier work shrink without introducing modular runtime arithmetic. But neither arm reaches0.99 here, and source-only maximum row requirements remain1216/1344 for TEC/QEC. The digit counts refer to unsigned0..255 byte digits and an unsigned8 multiply backend; merges and reconstruction are additional work. TEC's digit count does not improve at all, illustrating why fewer logical bits do not automatically reduce work for every backend.

Generating a different check basis means storing/computing the new R and auditing the actual locator/decoder and verification widths. A moment-specific decoder is not automatically compatible. A data-basis row transformation also transforms faultable check coordinates if applied to the whole old H; it is not a free implementation of the new systematic [C^P|-I]. The candidate must be encoded and checked as its own code.

This comparison remains one bounded refinement of the precision question. It does not replace the registered moment/integer-RS arms or authorize a new execution campaign.

## 10. How to validate the design without confusing models

The [existing follow-up contract](../../30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md) already asks for widths, actual error histograms, repair and packing costs. The following **PROPOSED refinement** makes the next comparison concrete; no new heavy experiment or queue entry is created by this pass.

- Freeze one tiny unsigned configuration, coefficient table and exact decoder. Verify the no-fault identity with independent R execution and explicit product/ACC/syndrome widths.
- Emit the primitive trace for each selected representation. Identify MAJ-bearing AAP by its actual row addresses; count MAJ bitline results, AP/AAP, movement and active columns. Keep common-MAJ-only and all-rowops sensitivities separate.
- Record per-check j width, operations, source planes, destination words and complete producer graph. Test at least the highest-order check rather than extrapolating W8 cost.
- Run bounded single-site/selected multi-site propagation on data **and every check role**. Measure masking and Q_data/Q_check jointly; a padded high-bit event may disappear or create a large numeric error. Gold remains scoring-only.
- Verify correction followed by actual continuation, including live limb/carry/scratch, later source tiles and final movement. Bank logic health must be explicit, with no free PuM repair operations.
- Only after functional trace gates, estimate actual whole-GEMV exact accepted/DUE/SDC and cost at a common p grid. Fixed-F reweighting requires a fixed complete opportunity universe; adaptive restoration uses the current direct-MC contract.
- Compare the results with EQUAL8, MIXED-WIDTH PAD and COMMON-WIDTH PAD as **separately labeled analytical references**. If padding strongly masks, replace the absorbing q law with measured conditional outcomes; do not silently keep its bad-symbol assumption.
- Inspect r/G together with checker cost and capacity. Increasing t also adds higher-order checks in the moment family; universal monotonic improvement from increasing r is not a theorem for exposure-dependent schemes.

**Decision criterion, PROPOSED:** retain a code/schedule only when its actual coefficient precision, primitive work and restored-state behavior support the stated whole-GEMV target over a named workload/p range, at acceptable physical resource cost. If the model misses the target, report “outside target in this model/configuration,” not physical infeasibility.

The native C2M RAW→XOR-ECC work remains separate. This report does not apply PIEC to native C2M, reuse J1001 as an expanded-check schedule, or replace the existing same-MIMDRAM protection comparison. PIM native timing, FP and erasure remain outside this pass.

## 11. Bounded calculations actually checked

All new computations used in-memory JavaScript, BigInt for coefficient/range bitlengths, and floating point only for explicit probability polynomials. No report-only number is presented as a simulator result.

- Derived8 G8 coefficient maxima, healthy bounds, execution widths and source-plane counts with integer arithmetic.
- Reproduced equal-exposure SEC–QEC whole forecasts and independently reproduced the source TEC/QEC values to displayed precision.
- Evaluated all four correction strengths with the two declared padding policies; solved monotone p99 thresholds for those fixed proxy laws.
- Cross-checked the Poisson-binomial dynamic-program recurrence against **24 explicit enumerations, 522,240 Bernoulli subsets total**, over p={1e-6,1e-5,9.2e-5}, first/ordinary prefixes and t1..4. Maximum absolute discrepancy was8.55e-15.
- Evaluated all12,869 nonempty square minors of the proposed G8 Pascal matrix with exact BigInt Bareiss elimination; zero singular and zero negative minors. Calculated its two explicitly labeled TEC/QEC precision/cost forecasts.
- A separate mathematical review independently recovered the width/count tables and mixed-width TEC/QEC forecasts. These are cross-checks of this arithmetic, not independent physical samples.
- Evaluated a small additional G4/8/16/32 algebraic sensitivity grid only to inspect grouping effects; it is not a native experiment or an approved expanded campaign. The report's primary quantitative comparison remains G8.

The probability implementation is reproducible from this recurrence:

```text
pmf = [1]
for each data or checker probability q:
    next = zeros(len(pmf)+1)
    for k in 0..len(pmf)-1:
        next[k]   += pmf[k]*(1-q)
        next[k+1] += pmf[k]*q
    pmf = next
B = sum(pmf[0..t])
log_whole = (M/G)*(log(B_first)+(K-1)*log(B_ordinary))
```

Widths use exact S_j sums; q uses -expm1(u*log1p(-p)) for small-p stability. Whole probabilities use log space. No empirical CI is attached to deterministic proxy arithmetic. Any future measured success/SDC curve needs the sampling/confidence, tail and workload accounting required by the execution protocol.

## 12. Assumptions and unresolved risks

| Assumption / risk | Consequence |
|---|---|
| PuDGhost scalar p transferred to MIMDRAM | An explicit sensitivity, not calibration. Operand/adjacent/concurrent data and screening can change error law. |
| IID symbol cones | Required for the Poisson-binomial/product forecast. PuDGhost warns about physical dependence; actual joint distributions remain OPEN. |
| Every event leaves a symbol wrong | A strong absorbing abstraction. Zero padding, carry propagation, overwrite and cancellation may invalidate it in either direction relative to a more complex actual mapping. |
| Positive unsigned moment coefficients | Exact widths here are reference-specific. Signed, alternative integer-RS, modular or quantized arms require their own proof and workload. |
| Perfect checkpoint state restoration | Unimplemented assumption in these forecasts. Actual writes/repair/limbs/carry and continued execution must be tested. |
| Healthy verifier with sufficiently wide exact arithmetic | A declared model boundary, not already-built hardware. Cy and decoder work, ports and buffers have real costs. |
| SAME MAT different program widths | Not established by the cited SIMD structure. Mat-separated or selective layouts are PROPOSED. |
| Source-only storage estimates | Do not include x/ACC/product/scratch or physical row reservations; fitting columns does not prove fitting rows. |
| Padded template counts | Specific adaptation/proxy; not native execution, optimal work, a general lower bound, or measured latency. |
| Actual whole-GEMV quality | Radius mass is not SDC. Complete attempted-GEMV exact accepted and DUE/wrong accepted must be scored from the real decoder. |

**The unresolved reliability quantity is the measured, representation-dependent joint error law of the wide checks and data at a fully restored numeric checkpoint.** Arithmetic shows that ignoring it can materially alter the forecast; physical or native validation has not yet supplied it.

## 13. Scoped read and provenance ledger

Required context/core/CURRENT were read first. The only source-truth repository directory enumerated was `00_core/`, which contained the three files below. Subsequent repository reading was limited to CURRENT-linked relevant files and its named workflow. No whole-tree/history/nightly rescan or unlinked experiment-artifact read was performed.

| Repository path | Blob SHA at main | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | d21e918f259eda3972a4fff941762069f896ea80 | Full; v0.15 takes precedence |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 | Full |
| 00_core/OPEN_QUESTIONS.md | f109dbdf2b27f656da97c3d2f4cde91de9dfd549 | Full; dated priorities reconciled with latest context |
| 00_core/ROADMAP.md | c52f5cebb6981633a0a09dbf99ca91eb383a91e3 | Full |
| 10_workspace/CURRENT.md | 97d481c175d4323ca4ae5538b61cba569710df46 | Full |
| AGENT_WORKFLOW.md | 7290dd0bab9b0edbde459af6418d3e24306e0aed | Full; includes standing experiment-publication instruction |
| 10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md | b36b5c44f1109ee51d902f76b1f172e8c6dcf49c | Full |
| 30_experiments/2026-10-28_pudghost_ber_analysis/README.md | 6b6c29b75202fa5ecd81b3caecb9fb544ea20bda | Full |
| .../VSC_TASK.md | dc0019f1b2d84510f1da911add60ca62af82235f | Full |
| 30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md | e187d1780bde61d06816957a2b3d4bc7e8078184 | Full; preserves completed-pilot and PARTIAL-native distinction |

Literature and upstream code were checked only for the mechanisms and source-count derivations cited in §3. A failed arXiv HTML lookup was replaced by the original PDF. No unavailable full text is claimed as read.

This save adds only the dated Explore report on main. No proposal is promoted to CONFIRMED, and context/core, CURRENT, experiment outputs/statuses and schedules are unchanged.
