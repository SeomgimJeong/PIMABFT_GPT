# PIEC Nightly Explore — Shared-lane checksum execution and safe recovery

- **Date:** 2026-10-09, Asia/Seoul.
- **Pass:** 01 Explore.
- **Status:** EXPLORATORY. Architecture mechanisms below are PROPOSED; mathematical conclusions are conditional derivations, not user decisions or hardware validation.
- **Source branch:** main, observed head [ad01b139bac6eb660250d038804ea4a7cfbc91a2](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/ad01b139bac6eb660250d038804ea4a7cfbc91a2).
- **Execution scope:** repository reading, primary-literature research and small exact algebra checks. No fault campaign, GPU calibration, simulator build or experiment-queue change was performed.

## 1. The single priority question

**Can a four-lane PIM PU safely handle one persistent lane fault when that same lane pool computes both data and checksum outputs, and what code, schedule and retained retry information are required?**

**Derived answer:** sharing compute lanes does not inherently defeat ABFT. The important condition is the complete error footprint, including checksum outputs and verification. With four data outputs and two checks, a balanced same-pool schedule can detect every nonzero lane-local error in an exact field, but cannot always identify or correct it from one syndrome. Three checks still leave some two-symbol lane hypotheses indistinguishable. Four suitable checks can resolve all such one-lane patterns in one execution.

**New proposal:** retain the complete first augmented output and use a deliberately different second lane assignment. A concrete two-check, two-execution construction below uniquely recovers the exact codeword under one fixed faulty lane, without assuming repeatable error magnitudes or a clean checksum lane. Retaining only syndromes is insufficient. Recomputing each checksum on three distinct lanes is a simpler competing recovery baseline.

These conclusions do not establish FP8 correction safety. The user's single static metadata threshold remains the recovery-start policy; below-threshold acceptance and FP correction uncertainty remain deferred evaluation questions.

### Why this question outranks another threshold sweep

The [latest full campaign](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) has already tested operation-level lane propagation and exact/full-codeword decoding extensively. Its MAC model uses an **ideal independent exact-wide checksum oracle**. It does not execute checksums on the faultable lanes or implement actual replay.

For S4/G8/r3, the report records 381,891 data-affected groups: 34,752 corrected and 347,139 sent to retry, with zero observed wrong acceptance for the specified physical modes. Thus 90.90% requested recovery. The corresponding r2 setting wrongly accepted 78,862 groups. These are reported, correlated software-model observations, not hardware failure probabilities or an independent rerun here.

The remaining mechanism gap is now specific: **replace the clean-checksum oracle with an explicit faultable schedule and define a recovery rule that uses actual new information.** More sampling of the old oracle model will not resolve this gap. FP threshold values, quality, profile sharing and host-baseline calibration remain deferred under [D10–D14](../../RESEARCH_CONTEXT.md) and [EXP-20261008-03](../../30_experiments/QUEUE.md).

## 2. Evidence and literature boundaries

| Label | Meaning in this report |
|---|---|
| Repository fact | A statement explicitly recorded in the main documents read, including their own limitations |
| Literature fact | A claim supported by a named primary paper; its assumptions remain attached |
| Derivation / inference | Reasoning developed here from a stated model |
| PROPOSED | A candidate mechanism or future check, with no adoption or execution approval |

**Repository facts.** The concrete reference context is an LPDDR6-PIM draft with one PU per bank pair and a mobile example with four MAC lanes, as recorded in RESEARCH_CONTEXT. This pass did not reread the unlinked draft PDF or establish a lane-permutation command. OD-ECC is not the intended primary protection mechanism. Its possible redundancy reuse, checksum precision, actual scheduling and retry state remain open. RowHammer remains outside scope.

**Literature facts relevant to the mechanism:**

- **Classical ABFT:** Huang and Abraham's June 1984 paper makes distribution of computations among processors part of fault tolerance. Its Section V discusses cancellation loops in outputs assigned to a failed processor. This supports a mapping-dependent analysis, not a direct numerical lane bound for PIEC. The institutional indexed original-paper text was available; full scan retrieval timed out. [Original paper and DOI](https://doi.org/10.1109/TC.1984.1676475), [institutional scan](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2019/algo_hpc/articles-2019/abft.pdf).
- **Systematic MDS construction:** Blömer et al., *An XOR-Based Erasure-Resilient Coding Scheme*, Theorems 2.2 and 5.2, give the systematic-code criterion and nonsingularity of all square Cauchy submatrices. This supplies an exact-field construction option. It does not show that finite-field checksum operands fit an FP8 PIM datapath. The retrieved manuscript did not expose an unambiguous publication date, so no date is inferred from its URL. [Primary manuscript](https://www.cs.utexas.edu/~diz/pubs/erasure.pdf).
- **Temporal reuse precedent:** TR-ABFT, published 19 June 2026, schedules checksum work on the original NPU PE array. Section 5.3 excludes permanent hardware faults, burst-correlated errors and control-flow/network faults. Its same-array reuse therefore does not prove persistent-lane coverage. Relevant publisher-indexed text and version metadata were retrieved; direct article access returned HTTP 429. [Publisher article](https://www.mdpi.com/2079-9292/15/12/2715), [version record](https://www.mdpi.com/2079-9292/15/12/2715/notes).
- **Fault-specific diagnosis:** FLARE v1, 9 May 2026, treats permanent weight-register defects with deviation \(\Delta=e x_i\). Its Section 4.4 two-round ratio cancels the same nonzero \(e\); MAC and accumulator extensions remain open. A faulty lane executing different operands need not preserve that amplitude. The construction below instead uses retained observations and support restrictions. [FLARE primary paper](https://arxiv.org/html/2605.08594v1).
- **FP scope:** V-ABFT v1, 8 February 2026, derives localization with at most one error per row per detection cycle and distinguishes verification before/after output quantization. It does not validate the multi-symbol lane recovery developed here. [V-ABFT Sections 2.2 and 3.6](https://arxiv.org/html/2602.08043v1). ApproxABFT v5, 21 April 2025, already skips recovery below a predefined checksum-deviation threshold; static tolerance alone is not a novelty claim. [ApproxABFT Section IV-B](https://arxiv.org/html/2302.10469v5).

The work below is an exact correctness model and an architectural hypothesis. Neither temporal checking, MDS coding nor remapped replay is claimed as new. Novelty would require a broader comparison and a demonstrated PIM-specific implementation advantage.

## 3. Exact model and trust assumptions

Let

\[
W\in\mathbb F^{m\times k},\quad x\in\mathbb F^k,\quad
y=Wx,\quad R=CW,\quad z=Rx,\quad
v=\begin{bmatrix}y\\z\end{bmatrix},\quad
H=[\,C\mid-I_r\,].
\]

Then \(Hv=0\). A corrupted observation \(\widehat v=v+e\) gives

\[
s=H\widehat v=Ce_y-e_z.
\]

The main examples use \(m=4\), four physical lanes \(L_0,\ldots,L_3\), and \(r=2,3,4\). Each full dot-product result, including each checksum result, is assigned to one lane. Let \(S_\ell\) be all augmented symbols that lane \(\ell\) computes during this group. The sets partition the codeword.

**Assumptions for the proofs:**

1. At most one physical lane is faulty. Its effect is arbitrary on its assigned result symbols and zero outside them. Error amplitudes need not be independent, random, small or repeatable.
2. W, x, R, scale/configuration and symbol identity are correct and version-consistent. Checksum weights derive from the intended W, not a damaged live copy.
3. The verifier, candidate decoder, output retention and scheduling controller are trusted with respect to this lane fault.
4. A lane-local multiplier/adder/accumulator defect cannot corrupt another lane's operands, output buffer or shared control. All such dependencies must be included in the footprint if they exist.
5. Arithmetic is an exact field, or an exact non-overflowing arithmetic reference for which the stated ranks hold. Small-field recovery means recovery of residues; it does not restore arbitrary original INT32 values.
6. For temporal recovery, both executions have the same fault-free augmented word and the same physical faulty lane. Accumulators are reset/restored, and W/x/R stay unchanged.

These are proposed evaluation assumptions, not CONFIRMED project boundaries. The common-input or shared-skip counterexample remains outside this lane-local model: if \(e_z=Ce_y\), then \(s=0\), regardless of checksum count.

## 4. One-execution requirements include the checksum schedule

### 4.1 Detection and universal correction have different rank tests

Write \(H_{S_\ell}\) for H restricted to a lane's columns. Detection of every nonzero error on that lane is equivalent to

\[
\operatorname{rank}(H_{S_\ell})=|S_\ell|.
\]

Consequently \(r\ge q_{\max}\), where \(q_{\max}=\max_\ell |S_\ell|\), is necessary. If this fails, some arbitrary lane-local error has zero syndrome.

To recover the full codeword for every unknown single-lane error, **every pair of possible lane supports** must satisfy

\[
\operatorname{rank}(H_{S_\ell\cup S_h})
=|S_\ell\cup S_h|.
\tag{1}
\]

Proof: two explanations differ by a vector supported on that union and in \(\ker H\). Full column rank forces that difference to zero. Conversely, a nonzero restricted-kernel vector can be split between the two supports, producing identical syndromes for distinct corrections. This is a uniqueness statement about corrected values; mere uniqueness among singleton decoder candidates is weaker.

For disjoint supports of sizes \(q_\ell,q_h\), Equation (1) requires \(r\ge q_\ell+q_h\). Adding checksum work to the same pool increases the codeword length from m to \(m+r\), so checks themselves consume this fault budget.

### 4.2 Four data outputs on four lanes

Assign \(y_1,y_2,y_3,y_4\) to \(L_0,L_1,L_2,L_3\), then \(z_0,z_1,z_2,z_3\), as applicable, to those lanes in order.

| Checks r | Augmented symbols | Balanced lane footprint sizes | Exact detection | Universal one-execution correction |
|---:|---:|---|---|---|
| 2 | 6 | 2,2,1,1 | Possible with independent column pairs | Impossible: a two-lane union has four columns |
| 3 | 7 | 2,2,2,1 | Possible with the required column ranks | Impossible: two size-two domains exceed three equations |
| 4 | 8 | 2,2,2,2 | Possible | Possible with an appropriate full-codeword matrix |

For four lanes, the two largest footprints have combined size at least \((m+r)/2\). Universal one-execution correction therefore requires \(r\ge m\) in this arbitrary-error, full-word model. Balancing attains the count bound when the relevant columns are independent. This is not a claim about a physically constrained stuck-bit model, a prediagnosed erasure or FP implementation.

For r3 and maximum footprint two, the existing qualified single-symbol correction/two-symbol detection rule can safely correct a truly single-symbol event and reject two-symbol events. It does **not** need an infallible checksum lane for that exact-code guarantee. An r2 scalar decoder cannot safely do the same; it must abstain or use another observation.

### 4.3 Concrete ambiguity with three checks

Use data signatures \(c_j=(1,j,j^2)^T\), j=1..4, and \(H=[C|-I_3]\). For the schedule above:

\[
\begin{array}{ll}
L_0:\quad e_{y_1}=4,\ e_{z_0}=3
&\Rightarrow s=4(1,1,1)-(3,0,0)=(1,4,4),\\
L_1:\quad e_{y_2}=1,\ e_{z_1}=-2
&\Rightarrow s=(1,2,4)-(0,-2,0)=(1,4,4).
\end{array}
\]

Both explanations obey the one-lane model, yet require different data corrections. Scaling both patterns by any nonzero factor preserves the ambiguity. The same-checksum recheck cannot identify the correct lane. A lane-aware decoder must retain both explanations and request recovery.

### 4.4 Constructive exact comparator with four checks

For this small example, \(C_{t,j}=j^t\), t=0..3, j=1..4, over GF(257) gives all four-column subsets of \(H=[C|-I_4]\) full rank. Every two-lane union has four columns, so the balanced schedule can recover any single-lane codeword error.

For larger configurations, do not assume arbitrary moment matrices remain MDS after appending \(-I\). One systematic exact-field option is a Cauchy matrix

\[
C_{t,j}=(a_t-b_j)^{-1}
\]

with all \(a_t,b_j\) distinct. Its square-minor property gives the required systematic MDS rank conditions. This is a correctness comparator, not a selection of four checks or field arithmetic for PIEC.

The r4/m4 checksum-output work ratio is 100%, before encoding, precision, verification and movement costs. No hardware benefit follows from the existence proof.

## 5. Retained observations turn retry into additional coding information

### 5.1 A temporal uniqueness condition

Let each pass t repeat the same underlying augmented word:

\[
\widehat v^{(t)}=v+e^{(t)},\quad Hv=0,\quad
\operatorname{supp}(e^{(t)})\subseteq S_\ell^{(t)}.
\]

The lane \(\ell\) is fixed; the amplitudes may vary arbitrarily between passes. For two possible lane identities \(\ell,h\), define

\[
I_{\ell h}=\bigcap_t\left(S_\ell^{(t)}\cup S_h^{(t)}\right).
\]

**Derived theorem:** universal unique recovery of the complete v from retained observations is equivalent to

\[
\operatorname{rank}(H_{I_{\ell h}})=|I_{\ell h}|
\quad\text{for every }\ell,h,
\tag{2}
\]

including \(\ell=h\).

To prove sufficiency, compare two feasible explanations \((v,\ell)\) and \((v',h)\). Their difference \(d=v'-v\) lies in \(\ker H\) and is supported within both hypotheses' union in every pass, hence within \(I_{\ell h}\). Equation (2) forces \(d=0\). For necessity, any nonzero codeword difference supported there can be split, independently in each pass, between the two hypothesized supports to generate indistinguishable observations. No equality of fault amplitudes across time is required.

This result uses the common **full-word** constraints. It does not follow from repeated syndromes alone.

### 5.2 Concrete two-check, two-pass schedule — PROPOSED

Use \(H=[C|-I_2]\), \(c_j=(1,j)^T\), j=1..4:

| Physical lane | Pass A | Pass B |
|---|---|---|
| \(L_0\) | \(y_1,z_0\) | \(y_4\) |
| \(L_1\) | \(y_2,z_1\) | \(y_1\) |
| \(L_2\) | \(y_3\) | \(y_2,z_0\) |
| \(L_3\) | \(y_4\) | \(y_3,z_1\) |

The six symbols traverse the six different unordered pairs of lanes. For \(\ell\ne h\), \(I_{\ell h}\) is exactly the one symbol that traverses that pair. For \(\ell=h\), the intersection is empty. Every H column is nonzero, so Equation (2) holds.

The first pass has maximum lane footprint two and independent column pairs. Every nonzero exact-field lane error is therefore detected before a gated retry. This property is essential: a recovery theorem is useless for a first-pass error that never triggers recovery.

**Joint decoder:**

1. Preserve the entire first observation with symbol and schedule identity.
2. Restore/reset computation state and execute Pass B with the same W/x/R.
3. For each lane hypothesis, require every observed symbol computed outside that hypothesized lane to agree with one common candidate u, and require \(Hu=0\).
4. Release only when the union of feasible candidates contains exactly one full word. Multiple words mean ambiguity; no feasible word means a model violation. Either outcome goes to another qualified recovery path or reported failure.
5. A nonzero difference between the observations and recovered word identifies the lane in this model. All-zero effects do not diagnose a latent hardware fault.

For this schedule each coordinate has an observation outside every hypothesized bad lane, so candidate construction needs no arbitrary choice of a corrupted value. Consistency checks and the checksum equations eliminate false candidates. The corrected output may be assembled from different runs; it is not necessarily either unmodified run.

### 5.3 Why keeping only syndromes fails

Take \(v=0\) and a fixed faulty \(L_0\):

- Pass A errors \(y_1=3,z_0=2\) yield \(s^A=(1,3)\).
- Pass B error \(y_4=1\) yields \(s^B=(1,4)\).

A false \(L_2\) explanation also fits both syndromes: use Pass A error \(y_3=1\), and Pass B errors \(y_2=2,z_0=1\). Correcting Pass B under that explanation gives the nonzero valid word

\[
u'=e_{y_4}-2e_{y_2}-e_{z_0},\qquad Hu'=0.
\]

The complete Pass A observation rejects \(u'\), because it disagrees at coordinates outside \(L_2\). Its syndrome alone cannot. Compressing retained outputs to a few checks needs another distinguishability proof.

### 5.4 Counting bound and its trigger limitation

With four lanes, each moved symbol occupies one unordered lane pair; each symbol left on its original lane contributes to three pair intersections. For two passes,

\[
\sum_{\ell<h}|I_{\ell h}|=N+2N_{\rm stationary}\le6r,
\qquad N=m+r.
\]

Thus \(m\le5r\) is a necessary count bound for two-pass recovery; every edge's columns must additionally be independent. It is not a promise that every group meeting the count works.

For first-pass detection under arbitrary lane errors, balanced footprints separately require

\[
\left\lceil\frac{m+r}{4}\right\rceil\le r
\quad\Longleftrightarrow\quad m\le3r.
\]

For example, G8/r2 has ten augmented symbols and must put at least three on one lane. It can hide a nonzero lane-local error in the first pass. A two-pass recovery construction cannot repair that detector gap when Pass B runs only after an alarm. Do not reuse the larger temporal capacity as justification for the old G8/r2 correction policy.

### 5.5 Faulty-lane identity must stay fixed

The schedule's exact theorem fails if the faulty lane can change between passes. Let d be the valid word with \(y_2=1,z_0=1,z_1=2\) and other coordinates zero. Identical observations arise from:

| True word | Pass A corruption | Pass B corruption |
|---|---|---|
| 0 | \(z_0=1\) on \(L_0\) | \(y_2=1,z_0=1\) on \(L_2\) |
| d | \(y_2=-1,z_1=-2\) on \(L_1\) | \(z_1=-2\) on \(L_3\) |

Therefore even full observation retention cannot recover uniquely under the expanded fault model. One permanent lane plus an additional transient elsewhere is also outside the one-fixed-lane proof. Actual reliability evaluation must distinguish these event classes rather than combining them into “one error per execution.”

## 6. A simpler checksum-only recovery baseline — PROPOSED

The two-pass construction may require moving every data row to a different lane. If that is costly or impossible, there is an exact competing baseline:

1. Compute four data outputs once, one per lane, and retain them.
2. Compute each direct checksum \(z_t=(C_tW)x\) on **three distinct physical lanes**, including its initial computation.
3. With a trusted exact majority voter, recover each checksum from the two healthy equal copies.
4. Use the resulting clean two-check syndrome to locate and correct the at-most-one erroneous retained data output. If no data error remains, leave the data unchanged.

The copies must use the intended W/R and original x. Recomputing C from the already corrupted retained y would manufacture consistent wrong checksums and defeat the method.

For the detecting m4/r2 initial schedule, there are six primary dot-product outputs. After a recovery trigger, add two more copies of each checksum: four additional outputs, giving **ten total**, compared with twelve for full Pass A plus Pass B. These are result-computation counts; they exclude operand preparation, dispatch, buffering, voting, verifier arithmetic and precision costs.

This baseline does not assume the initial checksum lane is healthy, does not require a repeatable faulty amplitude, and retains checksum-based data correction. It does require distinct physical lane access for R rows and identical healthy checksum arithmetic. It neither repairs stored weights nor removes the bad hardware. After a supported diagnosis, bypass/remap or host fallback remains a separate proposed operational response.

Under the general temporal formulation, keeping all four data symbols stationary in only two full passes gives \(N+2N_{\rm stationary}=14>12\) for r2, so checksum-only permutation cannot provide universal two-pass recovery. Three distinct-lane checksum evaluations supply the additional information. This explains the extra copies rather than treating “retry again” as a recovery proof.

## 7. Architectural contract and cost questions

Both candidates need a schedule descriptor tied to a model/weight version, C/R version, arithmetic configuration, group shape and verification cut. Each observed symbol must retain its physical-lane assignment and execution identity until publication. These are metadata candidates, not existing LPDDR6-PIM commands or registers.

| Component | Required property | Unresolved PIM issue |
|---|---|---|
| Data/checksum dispatch | Traceable final-symbol footprint for each lane | Can bank layout and PU commands route W/R to the required lanes? |
| Checksum operands | R tied to intact original W | Accessible redundancy capacity, storage protection, width and update protocol |
| State restore | Same original x and reset/checkpointed accumulator | Reload/restore scope and costs; no duplicate accumulation |
| Retention | First data/check observations survive retry | Buffer capacity, integrity and visibility to controller/host |
| Verifier or voter | Outside the assumed faulty-lane effect | Placement, arithmetic and its own protection cost |
| Publication | Output remains provisional until recovery decision | Downstream consumers must not use unverified output |
| Repeated failure | Bound recovery and identify unsupported models | Operational remap, quarantine, reload or fallback remain unselected |

**Checksum precision is a real feasibility issue.** For illustration only, with signed weights in [-127,127], four rows and moment coefficients, the maximum absolute checksum-weight values are 508 for sum and 1,270 for position weighting. These need at least 10 and 12 signed bits respectively, already wider than an INT8 operand. Exact INT8 checksum-row execution is therefore not obtained by merely adding two more MAC rows. Splitting operands or a wider engine changes schedule and cost and may enlarge the fault footprint.

Raw storage accounting must distinguish the data row width \(b_W\), checksum row width \(b_R\) and output-buffer widths. Checksum operand fraction is \(r b_R/(m b_W)\) for equally long dense rows; it is not automatically r/m. For temporal recovery, first-pass retention is at least \(m b_y+r b_z\) bits in the direct implementation. Neither quantity is established to fit OD-ECC array redundancy, and packet non-data bits are not that budget.

If recovery triggers with workload-conditioned frequency p, the result-count proxies are \(6+6p\) for two full passes and \(6+4p\) for checksum majority, per four data outputs. No p, latency, energy or area value is known. Persistent defects can keep triggering on every group; independent retry-success probabilities are not assumed.

**Design judgment:** the checksum-majority baseline is the first concrete comparator to assess if checksum rows can move among lanes more readily than data rows. The two-pass joint decoder is a useful formal reference when complete remapping and retention are feasible. Neither should be adopted solely from dot-product counts.

## 8. Preserve one static threshold while exposing the FP limitation

The user's runtime direction remains

\[
\rho(s)\le T\Rightarrow\text{use the result},\qquad
\rho(s)>T\Rightarrow\text{attempt checksum correction; recover/retry if uncertain}.
\]

T is preselected metadata. Neither candidate requires runtime means/variances or range-representative substitution. This report chooses no T value, profile granularity or second numerical/task policy threshold.

For analysis only, consider a fixed scale matrix D and proposed aggregation \(\rho(s)=\|Ds\|_2\). In a real-valued approximation,

\[
Ds=DH_{S_\ell}e_\ell+D\eta.
\]

If a valid numerical-error bound \(\|D\eta\|_2\le\varepsilon\) exists for the observations being evaluated, and

\[
\kappa=\min_\ell \sigma_{\min}(DH_{S_\ell})>0,
\]

then threshold acceptance implies

\[
\|e_y\|_2\le\|e_\ell\|_2\le\frac{T+\varepsilon}{\kappa}.
\tag{3}
\]

**Inference:** even a rank-safe mapping needs a conditioning analysis to interpret a generous residual threshold. A weak \(\kappa\) permits a large output error to lie inside the acceptance region. Equation (3) does not establish task quality or select a profile. If a lane submatrix has a kernel, there is no such finite bound for arbitrary errors.

The offline \(\varepsilon\) is an assumed mathematical bound, **not a second runtime threshold**. It must cover the actual verification arithmetic under the supported observation range; clean-run residual measurements alone do not bound verifier rounding on arbitrarily large corrupted values. Quantization, saturation, overflow, NaNs/Infs and changed reduction order can invalidate the linear model or the bound.

Even with deterministic healthy replicas, direct FP checksums need not satisfy \(z=Cy\) exactly because the paths round differently. Exact majority of checksum replicas only repairs that path's computation; it does not make the whole FP ABFT relation exact.

Similarly, if temporal candidate equations are relaxed to \(\|Hu\|\le T\), the exact uniqueness theorem becomes an uncertainty-region argument. Where two hypotheses differ only at coordinate j, residual consistency permits

\[
|d_j|\,\|h_j\|\le2T,
\]

rather than forcing \(d_j=0\). This illustrates why a residual-sized reconstruction error may remain despite a perfect support schedule. Correction authorization in FP needs a separately justified decoder rule and uncertainty analysis, using the user's single acceptance policy rather than silently introducing a second task/numerical tolerance.

**Deferred obligations:** determine actual precision/cuts, normalization, fault-conditioned rounding ranges, corrected-value uncertainty, held-out weight/activation profile validity and end-to-end quality. Profiles should be tied to changed C, schedule and verification cuts as well as W/scale versions. Host-selected static profiles and host-generated/cached-weight V-ABFT remain fair future comparators. None of EXP-20261008-03 was executed or approved by this pass.

## 9. Small analytical checks actually performed

An in-memory modular Gaussian-elimination check used GF(257), m4, moment signatures \(C_{t,j}=j^t\), and the schedules in Sections 4–5. The following are exact finite checks, not simulated device results.

| r | All size-r column subsets checked | Dependent subsets | Single-lane ranks | Pair-union result |
|---:|---:|---:|---|---|
| 2 | 15 | 0 | 2,2,1,1 | Five of six unions exceed rank; only the singleton/singleton union is injective |
| 3 | 35 | 0 | 2,2,2,1 | Three size-four unions have rank three; other unions are injective |
| 4 | 70 | 0 | 2,2,2,2 | All six size-four unions have rank four |

The r3 collision was also evaluated over ordinary integer arithmetic: both errors produced exactly (1,4,4). For the two-pass r2 schedule, all ten lane-hypothesis pairs including equal pairs were enumerated: four empty same-lane intersections and six singleton different-lane intersections, each with a nonzero H column.

Reproducibility is fully specified by the displayed matrices, assignments and field; a compact check recipe is included below. No FP conditioning value, random sampling result, simulator runtime or physical feasibility was measured.

## 10. Decision-oriented follow-up — PROPOSED, not executed

The next high-information check should replace the clean-checksum oracle with explicit data/checksum ownership and state restoration. This is a proposal inside this report, not an added or approved queue item.

**Decision:** can physically feasible lane dispatch reproduce the rank-certified footprint and recover a triggered persistent-lane error without trusting a checksum lane?

- **Stage A, exact reference:** m4, r2/r3/r4, GF(257) for residue-only correctness and arbitrary-precision integers for raw-value examples. Use the exact schedules above; enumerate single-domain ranks, pair unions and temporal intersections. Include the r2 dirty-check miscorrection, r3 ambiguity, syndrome-only ambiguity and changing-lane counterexample. No random-error frequency assumption is required.
- **Stage B, only after execution review:** use the existing INT8 GEMV W(64×128), x(128), INT32 output reference and documented seeds/input families as a comparator. Add explicit checksum arithmetic/width and operation-level execution on the scheduled lanes. Verify one fixed persistent multiplier-zero/sign-inversion/accumulator-stuck fault across data and checksum phases, with reset/restored state. Keep additional transients, storage and shared-control faults as separately labeled model-violation controls.
- **Compare:** unsafe initial r2 singleton decoder as a negative control; r3 qualified sparse correction plus retry; r4 one-pass domain correction; r2 full retained two-pass recovery; r2 three-distinct-lane checksum voting. Include same-placement replay and coherent \(e_z=Ce_y\) negative controls.
- **Metrics:** initial harmful/wrong acceptance, wrong accepted correction, recovered raw data and checksums, residue-only recovery, candidate multiplicity, actual corrupted-symbol footprint, conditional recovery/refailure, retained bits and movement/compute costs. Count no-effect injections and all denominators. DUE remains “recovery requested” until a recovery path really executes.
- **Logical success:** under each exact one-fixed-lane configuration, every supported error admitted to recovery yields the original full word or explicitly abstains. Any accepted wrong exact recovery falsifies that implementation. The algebraic universal claim is checked through ranks; sampling alone cannot prove it.
- **Architectural rejection criterion:** reject a schedule if one lane or shared dependency changes symbols outside its certified set, or if required W/R dispatch, retention or restore cannot be implemented. A positive oracle result does not waive these tests.
- **Decision impact:** prefer checksum voting only if its distinct-lane checksum dispatch and trusted voter cost are practical; otherwise assess retained full-word replay. If both depend on unavailable lane routing, retain independent detection plus a qualified host/alternate-resource recovery comparator rather than claim lane correction.
- **Resources and artifacts:** runtime/resource estimates remain unknown until implementation scope is reviewed. A future approved run should preserve configuration, main commit, source version, exact commands, ownership/operation traces, complete denominators and analyses under a new experiment campaign. No large execution is implied here.

The later stress pass should first attack footprint violations, changed lane identity, retained-state corruption, first-pass below-threshold acceptance and differences in healthy FP arithmetic. These are the conditions that can invalidate the mechanism even when all exact matrix checks pass.

## 11. Source read ledger and remaining risks

Required first reads were RESEARCH_CONTEXT.md, all three files in 00_core and CURRENT.md. Additional reads were restricted to files named by CURRENT and the experiment analyses it explicitly delegates through the campaign README. AGENT_WORKFLOW.md was read because CURRENT names it as the applicable operating rule. No repository-wide tree scan, historical meeting scan or unlinked design/reference-file read was used.

- [Research context](../../RESEARCH_CONTEXT.md), [roadmap](../../00_core/ROADMAP.md), [open questions](../../00_core/OPEN_QUESTIONS.md), [claims/evidence](../../00_core/CLAIMS_EVIDENCE.md), [current handoff](../CURRENT.md), [workflow](../../AGENT_WORKFLOW.md).
- [October 7 handoff](../active/2026-10-07_nightly_handoff.md), [repository audit](../active/2026-10-08_repository_audit.md), [static-threshold and host/weight follow-up](../active/2026-10-08_static_threshold_rangeguard_review.md), [queue](../../30_experiments/QUEUE.md).
- October 8 [Explore](2026-10-08_01_explore_fault_aligned_mac_lane.md), [Stress](2026-10-08_02_stress_lane_checksum_common_mode.md), [Alternatives](2026-10-08_03_alternatives_lane_fault_reliability.md), [Synthesis including reconciliation](2026-10-08_04_summary_fault_domain_mapping.md).
- Campaign [README](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md), [latest full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md), [historical analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/ANALYSIS.md), [validation report](../../30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md), [MAC full analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md), [decoder full analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/analysis.md).

The October 8 audit and original nightly proposals are historical; their earlier PROPOSED campaign statuses are superseded by the latest queue/full-results evidence. No statement here promotes that software evidence into a confirmed physical architecture.

**Unresolved risks:** real bank/lane routability; checksum operand precision and storage integrity without OD-ECC; shared input/control/checker effects; retained observation protection; correct reset/restore; multiple or moving faults; replica arithmetic determinism; FP decoding and threshold conditioning; quality of intentionally accepted errors; permanent-defect operational recovery; and matched-cost comparisons. Source retrieval limitations for the classic scan and TR-ABFT are recorded in Section 2.

**Carry-forward conclusion:** qualify the complete same-pool schedule before choosing a decoder. A first syndrome can be sufficient for detection and insufficient for correction. Retained, deliberately remapped observations or independently replicated direct checksums can supply the missing information under explicit one-lane assumptions; FP safety and physical cost remain open.

## Appendix — Exact-check reproduction

This Python version reproduces the small algebra checks; the checks in this pass used an equivalent in-memory JavaScript implementation. It launches no simulation.

```python

from itertools import combinations

P = 257
def rank_mod(rows):
    a = [[x % P for x in row] for row in rows]
    k = 0
    for j in range(len(a[0]) if a else 0):
        t = next((i for i in range(k, len(a)) if a[i][j]), None)
        if t is None:
            continue
        a[k], a[t] = a[t], a[k]
        inv = pow(a[k][j], -1, P)
        a[k] = [(x * inv) % P for x in a[k]]
        for i in range(len(a)):
            if i != k:
                f = a[i][j]
                a[i] = [(x - f*y) % P for x, y in zip(a[i], a[k])]
        k += 1
    return k

def matrix(r):
    return [[j**t for j in range(1, 5)]
            + [-int(t == q) for q in range(r)] for t in range(r)]

for r in (2, 3, 4):
    h = matrix(r)
    cols = list(combinations(range(4+r), r))
    bad = sum(rank_mod([[row[j] for j in s] for row in h]) < r
              for s in cols)
    assert bad == 0
    print(r, len(cols), bad)

h = matrix(3)
ea, eb = [4,0,0,0,3,0,0], [0,1,0,0,0,-2,0]
syndrome = lambda e: [sum(x*y for x,y in zip(row,e)) for row in h]
assert syndrome(ea) == syndrome(eb) == [1,4,4]

a = [{0,4}, {1,5}, {2}, {3}]
b = [{3}, {0}, {1,4}, {2,5}]
h = matrix(2)
for l in range(4):
    for q in range(l, 4):
        common = sorted((a[l] | a[q]) & (b[l] | b[q]))
        assert rank_mod([[row[j] for j in common] for row in h]) == len(common)
```
