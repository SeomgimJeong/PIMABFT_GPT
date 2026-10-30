# Explore — selecting a raw-fallback DEC/TEC quality frontier

- Date: 2026-10-31, Asia/Seoul; trigger: 2026-10-30T15:59:33.174Z.
- Status: EXPLORE / DERIVED_ANALYSIS / PROPOSED_NEXT_ANALYSIS. No proposal is promoted to CONFIRMED.
- Repository: SeomgimJeong/PIMABFT_GPT, main; source head read: d8a8c3752c8fc3f65832aeb2909f87f3a6220f59.
- Primary question: **What determines a defensible small-g, long-L operating point for 99% whole-GEMV error <=1% when DEC/TEC returns raw data on DUE, and which measured points can actually support that choice?**
- Execution: scoped repository/literature reading and deterministic arithmetic only. No new fault samples, heavy campaign, native build, queue change, scheduler change, branch or PR.

## 1. Decision from the current evidence

**SOURCE-BACKED:** The latest CURRENT/D29 direction and EXP-20261030-03 replace the older refusal-on-DUE and cumulative-prefix assumptions for this campaign. A/B/C use fresh segments; an uncorrectable segment contributes its original received data. The primary criterion is the entire final signed output's relative L2 error <=1%, with success probabilities 99%, 95% and 90%. INT, exact syndrome T=0, a separate healthy corrector, faultable data/check MAJ execution and no retry remain. g=1 is explicitly allowed. A is the primary full-WX architecture; B and C change the computation/healthy-external boundary and must retain their own names. [CURRENT](../CURRENT.md), [execution contract](../../30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md).

**DERIVED recommendation:** retain the measured feasible points below as an eligible set pending the complete cost ledger. For 256² at the current synthetic fullrange/IID anchor, B/TEC/g1/L4 and C/DEC/g1/L2 both have pointwise 99% evidence. C/DEC/g1/L1, C/TEC/g1/L1 and B/DEC/g1/L1 also do. The cost model in §5 exposes tradeoffs without proving native dominance. A/DEC and A/TEC at L1 do not meet even 90%; this is a measured failure of those named points, not a hardware impossibility theorem. A cannot borrow B/C's success. At 1024², C/TEC/g1/L4 clears 99% pointwise, with less margin after selection across twelve configurations.

**Unresolved:** there is no universal maximum L, proven cheapest architecture, confirmed g2/g4 quality frontier, or real-model accuracy result. In particular, C/256²/TEC/L5 is statistically unresolved against 99%, and TEC L2/L3 did not receive held-out allocation. A larger confirmed tested L for DEC than TEC in one table is an allocation result, not evidence that DEC intrinsically corrects better.

The highest-priority uncertainty is now the **distribution and cost of the final residual after actual decoder decisions**, especially the tail near C/TEC/L5. Correction-radius probabilities and the number of DUE events cannot replace it.

## 2. What was measured, and what each denominator means

**SOURCE-BACKED:** EXP30-03 is DONE_BOUNDED. Its independent audit receipt reports PASS, 51,788 unique physical attempts, 114,668 policy outputs, four duplicate replays and zero newly sampled attempts during audit. The selected held-out stage contains twelve protected producer configurations plus nine deduplicated M0 companions, each with a fixed 2,000 physical attempts: 42,000 attempts altogether. Pilot/refinement evidence and the larger shapes' 64-attempt exploratory results are separate. The completed bounded status supersedes historical not-started/PARTIAL descriptions retained in the original request; those historical failures are not erased. Only a recorded postrun cost-reporter guard/pop repair followed sampling; the analysis states that decoder, seeds, numerical output and CI arithmetic were unchanged. [Saved analysis](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md), [audit receipt](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json).

The following are **published measurements**, not new trials. Every row fixes signed INT8 synthetic_fullrange inputs, uniform-width execution, g1, MAJ p=9.2e-5, a fresh-segment architecture and n=2,000. Lower bounds are the published pointwise one-sided exact 95% limits, shown to six decimals. “Eligible targets” means which of the existing numerical probability targets the lower bound reaches; it does not promote a research proposal.

| Arm / shape | Code | L | P0 successes / 2000 | Lower95 | Eligible pointwise targets |
|---|---|---:|---:|---:|---|
| A / 256² | DEC | 1 | 103 | 0.043614 | none |
| A / 256² | TEC | 1 | 1468 | 0.717250 | none |
| B / 256² | DEC | 1 | 1994 | 0.994087 | 99 / 95 / 90% |
| B / 256² | DEC | 4 | 1960 | 0.974044 | 95 / 90% |
| B / 256² | TEC | 4 | 1996 | 0.995429 | 99 / 95 / 90% |
| C / 256² | DEC | 1 | 2000 | 0.998503 | 99 / 95 / 90% |
| C / 256² | DEC | 2 | 1996 | 0.995429 | 99 / 95 / 90% |
| C / 256² | TEC | 1 | 2000 | 0.998503 | 99 / 95 / 90% |
| C / 256² | TEC | 5 | 1977 | 0.983746 | 95 / 90%; 99% unresolved |
| C / 256² | TEC | 6 | 1956 | 0.971803 | 95 / 90% |
| C / 256² | TEC | 8 | 1920 | 0.952023 | 95 / 90% |
| C / 1024² | TEC | 4 | 1991 | 0.992161 | 99 / 95 / 90% |

P1 has the same success count as P0 in these held-out rows. This does not prove identical outputs, zero guard activity, or a universal policy equivalence. M1 and every named held-out M0 companion each have 0/2,000 quality successes. These are observed zero counts, not true zero probabilities; the one-sided 95% upper limit for 0/2,000 is about 0.001497.

- M0 has no checks/decoder and its own natural widths. It is the total-overhead comparator.
- M1 keeps the protected producer trace and returns raw data everywhere. It isolates the decoder's effect.
- M1/P0/P1 share physical attempts. Their three policy outputs do not make 6,000 independent attempts; shared M0 profiles also count once.
- In the current completed always-output software policy, DUE is a decoder status rather than output rejection. Infrastructure failure remains distinct. The original analysis reports all selected bounded attempts reconciled, not missing tuples filled with clean values.
- The published C/256²/TEC/L1 example has 2,000 quality successes but 1,999 exact outputs and one DUE checkpoint. Thus numeric quality, exact restoration and decoder status are empirically distinct. [Campaign README](../../30_experiments/2026-10-30_dec_tec_quality_frontier/README.md).

No p95/p99/max E2 values or detailed MAJ counts are reconstructed from these binary success counts. The campaign retains those deeper artifacts; they were not opened through a recursive link traversal in this pass.

## 3. Residual mathematics: the missing link from radius to quality

All identities in this section are **DERIVED**, conditional on the current exact-integer arithmetic and healthy external boundary.

The raw-return value must be snapshotted before decoder mutation: A uses the received PuD segment, B uses the received contributions after required healthy product/segment assembly, and C uses the received same-plane segment before its signed weighting. A DUE must not return a partly patched candidate, zero, or a previous clean segment.

Let y*=Wx. Embed each group's data into the corresponding M-vector. For A/B, let c_s be a clean complete-product segment, u_s its received raw data and v_s its proposed decoded data. With P0:

$$
\hat c_s =
\begin{cases}
v_s,&\text{decoder accepts},\\
u_s,&\text{DUE},
\end{cases}
\qquad
d_s=u_s-c_s,\quad m_s=v_s-c_s,\quad
r_s=\mathbf1_{\mathrm{accept}}m_s+\mathbf1_{\mathrm{DUE}}d_s.
$$

Accepted exact corrections have m_s=0. An accepted result can also be a miscorrection or undetected error. A DUE can have d_s=0 when only checks are wrong. Consequently neither “DUE” nor “outside t” determines a nonzero data residual, its magnitude, or its sign. P1 adds a candidate-range rejection event to the raw-return branch; it does not clip u_s.

For A/B the final error is e=sum_s r_s. For C, the decoder acts separately on same-input-bitplane segments:

$$
x_j=\sum_{h=0}^{7}\lambda_h b_{jh},\quad
\lambda=(1,2,4,8,16,32,64,-128),\quad
e=\sum_{s,h}\lambda_h r_{s,h}.
$$

Write a_s for each final, already weighted residual contribution. Then

$$
\|e\|_2^2=\sum_s\|a_s\|_2^2+
2\sum_{s<t}\langle a_s,a_t\rangle.
$$

The inner products only combine contributions to the same output coordinates; squaring and summing across outputs follows afterward. A cross-output signed mean can be zero while E2 is large. A high input plane's residual carries squared weight 16,384; counting low- and high-plane faults equally discards this distinction. The negative sign-bit weight also changes cross terms.

For a fixed nonzero reference, primary success can be checked exactly as

$$
10000\|e\|_2^2\le \|y^*\|_2^2.
$$

At y*=0 the contract requires e=0, rather than replacing the denominator. Arbitrary-precision squared accumulation is needed independently of sufficient producer/decoder widths.

### 3.1 Bias and dependence do not disappear at a fresh reset

Condition on a fixed W,x. Let mu_s=E[a_s|W,x] and Sigma_st=Cov(a_s,a_t|W,x). Then

$$
E[\|e\|_2^2\mid W,x]
=\left\|\sum_s\mu_s\right\|_2^2
+\sum_s\operatorname{tr}\Sigma_{ss}
+2\sum_{s<t}\operatorname{tr}\Sigma_{st}.
$$

If disjoint fault streams and isolated reset state justify conditional independence, the cross-covariances vanish. For K identically distributed independent contributions this reduces to K tr(Sigma)+K²||mu||². This is a conditional model, not a measured law: boundaries, last segments and input planes need not be identical, and a nonlinear decoder can introduce bias. Signed uniform INT8 itself has mean -0.5; no zero-mean signal/error assumption follows from calling inputs “signed.”

Fresh resets prevent one raw segment's erroneous accumulator from becoming the next segment's initial state. They do not force zero bias or make residual energy add without cross terms. Random W/x shared by all segments can also create unconditional dependence even if faults are independent given W/x.

For fixed y*, Markov's inequality provides the conservative sufficient condition

$$
E\|e\|_2^2\le 10^{-6}\|y^*\|_2^2
\quad\Longrightarrow\quad
P(E_2>0.01)\le0.01.
$$

This is a new analytical bound, not an empirical certificate; it is usually loose. For random W/x, use the expectation of the per-attempt ratio E[E2²], handling zero references separately. A ratio of average error energy to average reference energy is not that expectation and cannot certify the 99th-percentile event. Means and covariance alone generally leave rare tails undetermined.

### 3.2 Why larger M,N and longer L do not have a universal answer

Increasing N changes the number of residual contributions, producer widths and propagation. With an illustrative zero-bias independent-contribution model and clean signal energy proportional to MN, both signal energy and error variance can scale with N, giving roughly stable mean relative energy. A coherent bias instead contributes a squared sum and can worsen with N. These are alternative conditional scaling deductions, not evidence that either describes EXP30-03.

Increasing M changes the empirical vector norm, output population and tail aggregation. It need not impose the same all-checkpoints-exact probability penalty as exact restoration, nor guarantee improved concentration. The 1024²/L4 result cannot fill the untested 256²/TEC/L4 cell. Near-cancelling reference outputs are a separate difficult population.

Higham's summation analysis relates relative sensitivity to sum|terms|/|sum terms|; the relevant lesson is input-dependent conditioning. His paper studies floating-point rounding, so its rounding bounds are not imported into our exact INT fault law. Our integer residual identities above supply the actual connection. [Higham 1993, §2 p.785](https://nhigham.com/wp-content/uploads/2023/10/high93s.pdf).

Changing L changes the tuple seen by a nonlinear decoder, possible masking, carry width, raw fallback and signed residual cancellation. Therefore neither quality nor cost is guaranteed monotone. In particular,

$$
\mathcal D\!\left(\sum_h\lambda_h u_h\right)
\ne \sum_h\lambda_h\mathcal D(u_h)
$$

in general. This is the structural reason B's external product merge and C's per-plane decode cannot be relabeled as the same L experiment. It is not a demonstrated causal explanation of any particular observed failure.

### 3.3 g1 is a useful repetition code with substantial cost

For the current positive-moment coefficients C[a,i]=(i+1)^a, a=0,...,2t-1, g1 gives C[a,0]=1. Its clean tuple consists of 2t+1 equal integer values: five for DEC, seven for TEC. Distinct codewords differ in every coordinate. A correct bounded-distance decoder therefore recovers any <=t corrupted fields by **whole-integer value majority**, not separate bit majorities. This is our derivation for the present code, consistent with the classical distance/correction principle. [Hamming 1950, §5/Table V](https://doi.org/10.1002/j.1538-7305.1950.tb00463.x).

Algebraic DEC tuple examples with true value 0 clarify the boundary:

- (0,0,1,1,1) is within radius2 of the wrong codeword1: a possible miscorrection outside the true radius.
- (0,0,1,2,3) has no three-value majority: DUE can return the already correct original data field0.

These are integer tuple examples, not newly executed primitive-fault counterexamples or a claim that one physical fault causes three independent symbol corruptions. They show why radius, DUE and quality labels cannot be identified. A range guard also cannot reject every wrong in-range majority.

If every replica's post-propagation corruption indicator were IID with probability q, the within-radius probability would be sum_{j=0}^t binom(2t+1,j)q^j(1-q)^(2t+1-j). This is a conditional lower bound on exact recovery for a correct decoder, not a measured quality curve. q is not the primitive MAJ p; computing it requires the actual trace, masking and propagation. No such shortcut replaces §2's measurements.

## 4. Pointwise evidence and choosing among measured candidates

**SOURCE-BACKED method:** the campaign uses exact Clopper–Pearson limits for its prespecified fixed-n Bernoulli batches and explicitly limits claims to each named population/configuration. [Saved analysis](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md). Exact binomial lower/upper and one-/two-sided limits are distinct. [NIST exact-binomial definitions](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm); [Clopper–Pearson 1934 publisher record](https://academic.oup.com/biomet/article-abstract/26/4/404/291538).

**NEW deterministic reanalysis:** binomial-tail inversion of the published counts reproduces the lower bounds. For 0<k<=n, the lower endpoint solves P[Bin(n,ell)>=k]=alpha (ell=0 at k=0); for k<n, the upper endpoint solves P[Bin(n,u)<=k]=alpha (u=1 at k=n). For k=1977,n=2000, the one-sided 95% lower bound is 0.9837463931 and the separately computed one-sided 95% upper bound is 0.9921278596. They straddle 0.99. They are not a joint two-sided 95% interval. Thus C/TEC/L5 lacks positive 99% certification, but the data do not establish success probability below99% at the upper-tail confidence level either. Its point estimate 98.85% is not itself a rejection test.

For a selector allowed to choose among the twelve held-out **P0** configurations, a conservative simultaneous lower-bound sensitivity uses alpha=0.05/12 in each tail inversion. The union bound gives coverage at least95% for all twelve lower bounds together, without independence between configurations. No original result is rewritten.

| Named P0 point | k/2000 | Pointwise lower95 | Simultaneous lower, family12 | Consequence of this optional stronger requirement |
|---|---:|---:|---:|---|
| B256 DEC L1 | 1994 | .9940874480 | .9920498415 | retains99% |
| B256 TEC L4; C256 DEC L2 | 1996 each | .9954291346 | .9935894246 | each retains99% |
| C256 DEC L1; C256 TEC L1 | 2000 each | .9985032551 | .9972634318 | each retains99% |
| C1024 TEC L4 | 1991 | .9921605538 | .9898736553 | pointwise99%; family lower falls below99% |
| C256 TEC L5 | 1977 | .9837463931 | .9806259685 | retains95/90%; still lacks99% |
| C256 TEC L8 | 1920 | .9520232811 | .9469943978 | pointwise95%; family lower reaches90% only |

This is a fixed family of twelve lower bounds on the probability of E2<=1% under P0. The 90/95/99% cuts of the same probability bound need no additional tests. Selecting P0 versus P1 would require a family covering both policies; equal observed counts do not prove identical success parameters. Simultaneously selecting affirmative and exclusion claims from both bound directions also requires accounting for both tails. The table makes no joint family claim about upper bounds, M0, M1, other epsilon values, pilot/refinement cells or actual models.

Held-out sampling protects against discovery-based candidate fitting, but does not make twelve separate 95% statements one family-wide95% guarantee. Conversely, a pointwise result remains valid in its declared scope; the stronger family requirement is a selection sensitivity, not a retrospective claim that the campaign's pointwise labels were erroneous.

## 5. Architecture and width costs that the quality comparison must carry

The formulas and numerical traffic below are **MODEL / DERIVED**, not newly extracted campaign counters or calibrated native costs. Detailed nested CSV/code/records were not opened because they are not direct CURRENT-selected files. Actual executed uniform widths, MAJ/COPY/MOV/NOT totals and native resources remain the campaign's own recorded quantities; absence from this report is OPEN, not zero.

For group j of actual size g_j, define S_a(g_j)=sum_{i=1}^{g_j} i^a. For signed INT8 weights and the present positive moments, sufficient exact role bounds are

$$
R_a\in[-128S_a,127S_a],\qquad
b_{R,a}=8+\lceil\log_2 S_a\rceil.
$$

For a segment of actual length ell, complete products have clean range [-16256 S_a ell,16384 S_a ell], while a same-bitplane segment has range [-128 S_a ell,127 S_a ell]. Hence sufficient signed widths are

$$
b_{A/B,a}(\ell)=1+\lceil\log_2(16384S_a\ell+1)\rceil,\qquad
b_{C,a}(\ell)=8+\lceil\log_2(S_a\ell)\rceil.
$$

Use S=1 for one data row. B captures each bit contribution at its own role width b_R, then needs the full-product width in healthy external merging. These define a hypothetical minimal legal clean format; they do not authorize narrowing or repacking the campaign's actual wider received fields. They are clean numeric storage/accumulation bounds, **not** sufficient bounds for arbitrary received values, decoder intermediate values or squared-error arithmetic. Uniform physical execution may pad further.

Packed checker coefficient storage relative to original 8-bit W is sum_a b_R,a/(8g), ignoring final ragged groups for this small table:

| g | DEC checker role widths | TEC additional role widths | Extra R/W, DEC | Extra R/W, TEC |
|---:|---|---|---:|---:|
| 1 | 8,8,8,8 | 8,8 | 400% | 600% |
| 2 | 9,10,11,12 | 13,14 | 262.5% | 431.25% |
| 4 | 10,12,13,15 | 17,19 | 156.25% | 268.75% |
| 8 | 11,14,16,19 | 22,24 | 93.75% | 165.625% |

These are packed **additional** checker bits only. Add W itself, uniform/byte allocation padding, scratch, buffers and metadata separately. g1 does not solve overhead by having narrow checks. For256², g1 R alone is262,144 bytes DEC or393,216 bytes TEC in this minimum-width storage model. R generation is amortized over an explicitly stated number of GEMVs per W version.

Let G=ceil(M/g) and K=ceil(N/L), with actual tails. For a dense schedule that materializes all eight input planes:

| Arm | Normal decode calls | Array-to-corrector payload basis | Healthy external work that must be charged |
|---|---|---|---|
| A | GK | data/check completed-product segments | returned-data final segment merge |
| B | GK | **8GN tuples, each with g_j+r fields**, independent of decoder L at a fixed contribution schedule | signed8-plane product assembly for data AND checks; segment assembly, decode, final merge |
| C | 8GK | data/check same-plane segment tuples | signed weighted merge of returned data across planes/segments |

B can lower decoder frequency without reducing its contribution capture traffic. C's L>1 lowers capture frequency but introduces PuD additions/carry propagation and larger tuples. Zero-plane pruning or alternate physical schedules require their own proof/counts; the formulas assume none.

A concrete comparison at M=N=256,g1 follows. Bytes are **ideal bit-packed, minimum sufficient role widths**, summed using each actual tail length; headers, alignment, link transfer units, final-output bytes and scratch are excluded. They are a transparent traffic model, not measured uniform-layout bytes.

| Point | Segment capture / external product width | Decode calls | Ideal capture bytes | Quality evidence from §2 |
|---|---|---:|---:|---|
| A DEC L1 | 16 /16 | 65,536 | 655,360 | fails90% target |
| A TEC L1 | 16 /16 | 65,536 | 917,504 | fails90% target |
| B DEC L1 | 8 /16 | 65,536 | 2,621,440 | pointwise99% |
| B TEC L4 | 8 /18 | 16,384 | 3,670,016 | pointwise99% |
| C DEC L1 | 8 /weighted final merge | 524,288 | 2,621,440 | pointwise99% |
| C DEC L2 | 9 /weighted final merge | 262,144 | 1,474,560 | pointwise99% |
| C TEC L1 | 8 /weighted final merge | 524,288 | 3,670,016 | pointwise99% |
| C TEC L5 | 11, tail8 /weighted final merge | 106,496 | 1,019,648 | 99% unresolved |
| C TEC L8 | 11 /weighted final merge | 65,536 | 630,784 | pointwise95/90% |

C/TEC/L5 has51 full segments and one length1 tail per row/plane; using nominal11-bit padding for every capture instead gives1,025,024 bytes. This illustrates why physical allocation and minimal payload must remain separate. C/1024²/TEC/L4 analogously has2,097,152 normal calls and18,350,080 ideal capture bytes, with pointwise99% evidence. The decoder's internal word width and final signed accumulator width must be sufficient independently.

At256², B/TEC/L4 uses16 times fewer decoder calls than C/DEC/L2 in this model, but about2.49 times its capture bits and seven rather than five replicas per g1 tuple. Thus neither measured feasible point dominates all resources. C/TEC/L1 uses more capture bits, decoder calls and checker-storage bits than C/DEC/L2 in this model, but L2 introduces PuD additions. This does not prove total-work or native dominance. Likewise C/DEC/L1 and B/DEC/L1 remain eligible: one avoids same-plane accumulation, the other exchanges capture volume for fewer decode calls. Even byte alignment can change a payload ranking: an8-bit field atL1 and a9-bit field atL2 each require one versus two bytes when separately rounded, potentially cancelling the nominal halving of C's capture frequency.

For external service, let B_cap be the physically allocated captured bits, beta usable link bandwidth, D_j total normal+alarm decoder work and kappa its service rate. A basic throughput lower bound is

$$
T_{\rm elapsed}\ge
\max(T_{\rm PuD},B_{\rm cap}/\beta,\sum_j D_j/\kappa).
$$

It is not a finite-buffer feasibility certificate or an additive latency prediction. Arrival bursts, independent ports, shared-link output/control traffic, packing, decoder engines and final drain can force stalls. Any timeline must include normal validation on every tuple; an alarm-only service estimate undercounts demand. Simulator wall time is not native hardware latency.

Here the captured tuple is consumed into a healthy final accumulator and the PuD scratch is reset. There is no continuing corrupted live prefix to restore and no invented per-segment PuD state-repair ACK/writeback. Charge actual transfers, final output and buffer ownership; if later hardware resumes live PuD state, that is a separately checked execution contract.

## 6. Selection rule and the one next task

**PROPOSED selection rule, not a confirmed design:**

1. Freeze architecture A/B/C, arithmetic/width layout, W/x population, p and fault boundary, policy, epsilon, target probability and pointwise versus family confidence. Keep L's architecture-specific unit in the key.
2. Mark measured eligible candidates by the corresponding lower bound. Keep unresolved cells and untested g/L values distinct from failed evidence. No monotone interpolation, dimension transfer or radius-to-quality substitution.
3. Within that eligible set, minimize a cost vector: MAJ work, movement/source/reset work, W+R+scratch storage, physically rounded traffic, normal+alarm external service and latency/stalls/drain. Use a Pareto set until bandwidth/service/area weights are specified.
4. Preserve exact-outcome, DUE, miscorrection and numeric-quality labels separately. Native timing and model accuracy/PPL stay OPEN. A policy that always returns data does not automatically provide useful quality goodput.

This gives a usable conditional choice now: for the current256² synthetic population and99% pointwise objective, prioritize the C/DEC/g1/L2 versus B/TEC/g1/L4 capture/service tradeoff while retaining B/DEC/L1 and C/DEC/L1 (and TEC/L1) until actual work/rounding costs establish dominance. A's tested L1 variants remain negative controls. If95% suffices pointwise, C/TEC/g1/L8 is a longer-L candidate, with its family-confidence sensitivity stated explicitly. There is no source-backed scalar latency winner.

**One smallest next task — PROPOSED, not run:** perform a read-only residual-tail audit of the **existing2,000 C/256²/TEC/g1/L5 P0 attempts**, retaining the matched M1/P1 and M0 identities. No new fault sampling or broad grid. Use the published lossless record/replay references to determine what is actually retained; do not infer per-checkpoint data from final counts. For the23 quality failures and the remaining attempts:

- Recompute final e and exact squared-norm decisions; report the denominator norm, absolute residual energy, per-output concentration, and exact/DUE/miscorrection labels actually available.
- Where lossless per-segment records permit, separate DUE/raw and accepted-wrong residual contributions by signed plane; calculate pre-sum energy A=sum_s||a_s||² and cross term C=||e||²-A. For A>0, coherence rho=||e||²/A lies in[0,B], where B is the number of embedded weighted contributions. At A=0, e=0 and rho is undefined; label it NA. Final residuals alone cannot reconstruct this decomposition.
- Tabulate top-plane/bias/cancellation versus small-reference-norm explanations descriptively. Classifying the already observed failures is not an independent new statistical confirmation.

Success of this task means an exact reconciliation plus either an observed tail mechanism or a precise “record granularity insufficient” result. A tail dominated by coherent high-plane raw/miscorrected residuals argues against extrapolating L upward; a denominator-driven tail argues for separating input populations before transferring this frontier. Neither outcome certifies an untested L. The unallocated same-shape TEC L2/L3/L4 cells remain OPEN; this report does not enqueue or authorize another confirmation campaign.

## 7. Assumptions and unresolved risks

| Item | Status and implication |
|---|---|
| Fault unit | SOURCE contract: one event flips one active-bitline MAJ sense result with consistent destructive restore to its operand cells; data/check arithmetic faultable, scratch persists until overwrite. A multi-symbol example is not automatically one physical fault. |
| IID p=9.2e-5 | Transferred sensitivity anchor, not physical MIMDRAM calibration. Correlation, actual device BER and alternative p populations can change all measured rankings. |
| Healthy boundary | MOV/COPY/NOT, sources, x/control, capture, external arithmetic/decoder/accumulator/final write healthy in this campaign; their costs still count. Their failure modes are outside the current numerical claim. |
| Input distribution | Synthetic fullrange signed INT8, not evidence of representative LLM activations or weights. Narrow, near-zero, cancellation and actual model populations can change relative-error tails. |
| Decoder correctness | Exact code/support/width validation is required. Supported-radius restoration does not bound outside-radius residual magnitude or SDC probability. |
| Dimensions and g | Only the named held-out shapes/g1 cells have these confidence statements; g2/g4 and large-shape exploratory outcomes are not filled by extrapolation. |
| Confidence | Fixed complete physical attempts are the trial unit. Twelve P0 lower bounds and paired policy outputs require the family scope in §4; no outcome-dependent stopping or pooling. |
| Costs | Minimal widths/payloads are derived models. Actual uniform allocation, MAJ/movement counters, topology, buffering, service, native cycles/area remain separate; neither tuple count nor support enumeration is chip area. |
| Residual granularity | Published summaries establish success counts; the proposed segment decomposition depends on available lossless detail and cannot be fabricated from final residual moments alone. |
| Numeric vs model quality | E2<=1% is the selected experiment criterion, not a verified universal accuracy/PPL tolerance. No training, GPU or model-quality result was produced here. |

## 8. Source scope and reproducibility of this pass

Required reads were RESEARCH_CONTEXT.md, all three files enumerated in00_core/, and CURRENT.md. Subsequent selected reads were only CURRENT-linked/named workflow, the two focused active notes, the EXP30-03 README/VSC request, its saved analysis and directly linked audit receipt. No repository-wide scan or recursive artifact/code traversal was performed.

| Read source on main | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 6a20f9d99020c90f0b6dc20e1a5b236e2b579466 |
| 00_core/CLAIMS_EVIDENCE.md | 8e7841e166f1c8eb6ccb50d26d33965391fa6c58 |
| 00_core/OPEN_QUESTIONS.md | be915a2002ba82cb738599567add21a8671a15ca |
| 00_core/ROADMAP.md | 08d5498d38134badf0c02b96b1e458e5efaec232 |
| 10_workspace/CURRENT.md | 1a45d413cc55f54195ca3b6370ebb7ec73c14979 |
| AGENT_WORKFLOW.md | f75dbcf591c97313d255b6a8dfc23e78375a149f |
| focused g,L handoff | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| quality-aware active plan | b91b4c0e561dcb126a9faf518a4f1608da84d10f |
| EXP30-03 README | 74e61a8713edc10e780d5c5271eb379f38009eb7 |
| EXP30-03 VSC_TASK | 7f318af4eeb8134be55a9870b97ea1b35e6f2a04 |
| EXP30-03 RESULT_ANALYSIS | 26251845bafefefc1b4ca28af05d86e6cd7c6aef |
| EXP30-03 audit receipt | 617ba8caf99a30d95573e44c6f7942f48da47336 |

The audit receipt's published frontier SHA256 is ebcd7327a215a4aa27fe1974c6aee563032d08bcd62fe944668a46361786768d and confidence SHA256 is 13276852df48e475a6f073b160f11774ae874e25bf667c4ae34584319a6c4509. This pass read the receipt, not those nested files; it does not claim a second full raw-record audit.

New checks were deterministic in-memory arithmetic: binomial-tail inversion using log-binomial sums and bisection, integer moment-sum/width calculations, and dense-schedule payload/call counts including the L5 tail. The original physical counts and inputs were not regenerated. Literature was consulted for bounded-distance correction, summation conditioning and exact-binomial inference, with its transfer limits stated in the relevant sections.

Only this dated Explore report is written. Canonical context/core, CURRENT, experiment artifacts and existing evidence statuses are unchanged.
