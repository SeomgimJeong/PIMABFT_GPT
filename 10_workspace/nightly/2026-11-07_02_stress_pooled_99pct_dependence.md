# Stress / Falsify — pooled99.280% needs a sampling contract

- Date: 2026-11-07, Asia/Seoul; heartbeat2026-11-06T18:01:53.986Z.
- Status: STRESS / CONDITIONAL RESULTS SURVIVE / UNCONDITIONAL POOL CERTIFICATION FAILS.
- Read branch: main at `3ca1e15053507ef7e7f5d9feb95974eb28bf853d`.
- Target: [tonight’s Explore](2026-11-07_01_explore_real_input_99pct_claim_scope.md), particularly its99% mean claim, dependence bounds, fixed-L conjunction and paired-improvement limits.
- Work: scoped published-document reading, primary exact-binomial reference and deterministic finite-distribution checks. No new fault MC, server/native/GPU execution, live query, source change or scheduler action.
- This heartbeat explicitly authorizes this one dated report on main; D35 supplies no additional publication scope.

## 1. Verdict

**No serious mathematical or factual counterexample was found inside Explore’s qualified claims.** Its reconstructed counts, independent-draw KL bound, balanced-block Hölder bound, fixed-L intersection–union argument and aggregate constraints reproduce.

A new dependence countermodel makes the surviving risk concrete. Every fixture can have2000 genuinely IID trials and true success **98.99%**, yet cross-fixture coupling can produce **exactly144 pooled failures**, the reported99.280% success, with probability at least **6%**. A simpler common-stream construction gives a statistic at least that favorable with probability **7.1934%**. Treating those outcomes as20000 independent observations would therefore give an invalid95% certificate.

These are countermodels to an **unconditional count-only interpretation**, not evidence that the actual implementation reused streams or that Explore’s independent-draw theorem is false. If the intended20000 independent-draw law is realized, its stronger99% mean certificate survives. The missing key/stream binding determines which inference applies.

The same pooled cuts also do not establish all-pair reliability, zero SDC, deployment-weight reliability, or a full-model/physical guarantee. The correct present scope remains the named ten fixed W/x pairs, stated weighting, raw integer metric and declared MAJ proxy.

## 2. Published completion and observed counts

[CURRENT](../CURRENT.md), the directly linked [publication README](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) and [L1/L2 contract](../../30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md) establish DONE44000/44000 attempts and5500jobs, with132000 M0/M1/P0 final vectors audited. The earlier11312-attempt RUNNING snapshot is historical.

Real input means ten preselected fixed W/x pairs, each repeated2000times per L. Random input means2000 fresh W/x+fault trials per L. Different policies/L values are paired outputs, not additional independent samples.

The percentages in the README resolve uniquely into integer counts: at n20000 one success changes the percentage by .005, larger than its .001-percentage-point display resolution.

| Input/L | n | ≤1% success/failure | ≤2% success/failure | ≤3% success/failure |
|---|---:|---:|---:|---:|
| Real ten pairs/L1 |20000|19856/144|19903/97|19931/69|
| Real ten pairs/L2 |20000|19309/691|19526/474|19659/341|
| Fresh random/L1 |2000|2000/0|2000/0|2000/0|
| Fresh random/L2 |2000|2000/0|2000/0|2000/0|

Publication integrity audits support the reported completed data and provenance. They do not, by their name alone, establish the joint sampling independence of different fixture streams.

Detailed cuts, trial metrics, individual seed manifests and actual L1/L2 joint tables are published under that README but were not recursively opened: the user limited other repository bodies to CURRENT’s direct links. They are **published but uninspected here**, not absent.

Native smoke and the three full-size L4 M0/M1/CHECK_ONLY_HEALTHY cases reportedly passed; L4 P0_FULL remained in progress at the published observation. No new process/completion observation was made. The separate PIM H0/H1 completion is not pooled with PuD MAJ results.

The [confirmed PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) remains4096² signed INT8, DEC g4/L4,L8,L12 as the basic evaluation family, complete products/all tree reduction in PuD, healthy R=KW preprocessing, healthy separate correction, exact T=0, no retry, whole raw DATA+CHECK DUE and atomic feedback. L1/L2 are the already approved additional comparison. p1.7e-6 is a logical IID MAJ-output proxy, not a physical calibration.

## 3. The two mean bounds survive, with different premises

Let p_i be the raw-quality success probability for fixed pair i and mu=(1/10)sum_i p_i. Equal quotas make the observed pool an equal-weight estimate. Equal expectation does not imply the same confidence calculation under every joint law.

### 3.1 All20000 draws independent

For independent possibly heterogeneous Bernoulli variables, factor the exponential MGF and use concavity of log(1-p+p*exp(lambda)). Optimizing the resulting bound gives

~~~text
P(mu_hat >= x) <= exp[-N*D(x||mu)],   x>mu.
~~~

At x=.9928,N20000, the inverted pointwise95% lower bound is .9912367364. This supports mean99% for the specified ten-pair equal-weight target **under that sampling premise**, without pretending all fixtures share one p.

### 3.2 Only each fixture’s2000 trials are IID

Let S_i~Bin(2000,p_i), with arbitrary dependence between fixtures. Hölder gives

~~~text
E exp(lambda*2000*mu_hat)
 = E product_i exp(lambda*S_i/10)
 <= product_i [E exp(lambda*S_i)]^(1/10)
 <= (1-mu+mu*exp(lambda))^2000.
~~~

The final inequality is again log-concavity. This derivation uses each marginal binomial law and equal quotas; it does not assume independent repetition-index blocks or substitute a generic effective sample size.

Inverting the bound at x=.9928 gives .9871445685, below99%. That result is valid and conservative. Section4 shows that the lack of a count-only1% certificate under this weaker class is not merely a numerical inconvenience.

The remaining Explore numbers independently reproduce:

| L1 cut | Observed mean |95% lower: all20000 independent |95% lower: only within-pair IID |
|---|---:|---:|---:|
|1%|.992800|.9912367364|.9871445685|
|2%|.995150|.9938467936|.9903044121|
|3%|.996550|.9954337161|.9922845572|

L2’s upper95% bounds under the weaker class are .9745325205/.9836974356/.9891013169 for1/2/3%. Thus the weaker premise still supports different conclusions for2/3% and for L2; it does not make every result unknowable.

Fresh random2000/2000 gives pointwise exact lower .9985032551 under its own fresh W/x+fault IID law. It does not fill missing real-pair entries.

## 4. Countermodel A: the reported count can occur too often below99%

This is a **hypothetical statistical coupling**. It changes no physical fault type and does not assert any defect in the actual RNG.

Set every fixture’s true success to p=.9899, failure q=.0101. Let b_f be the Bin(2000,q) mass. Exact recurrence gives

~~~text
b_14 = .036230620756820...
b_15 = .048943363269876...
~~~

Construct the joint fixture counts as follows.

1. With probability gamma=.06, uniformly choose four of the ten fixtures to have15 failures, and the other six to have14. Total failure is exactly4*15+6*14=144.
2. With probability .94, give each fixture the residual marginal distribution

~~~text
R(f) = [b_f - .036*1(f=14) - .024*1(f=15)]/.94.
~~~

Any coupling of these residual marginals is sufficient.

R is nonnegative because b_14>.036 and b_15>.024, and it sums to1. In the first branch each fixture is in the14-failure group with probability .6 and the15-failure group with probability .4. Consequently its unconditional failure-count marginal is exactly b_f.

For each fixture, conditional on its count f, choose a uniform f-subset of the2000 failure locations. The probability of any particular within-fixture binary sequence with f failures is

~~~text
b_f / C(2000,f) = q^f * (1-q)^(2000-f).
~~~

Thus **every fixture’s2000 trials are fully IID Bernoulli(.9899)**. This is stronger than merely matching its mean/count variance. Only cross-fixture independence is absent.

Yet

~~~text
P(total failure = 144) >= .06
true equal-weight mean success = .9899 < .99.
~~~

Any nonrandomized level5% test based solely on this1% pooled count cannot reject the entire weaker null class at144: this null distribution alone gives that exact count with probability at least6%. A lower-bound procedure that certified99% from that count without additional assumptions would fail its claimed uniform coverage.

This does not refute Explore’s stronger20000-independent result; the construction violates that premise. It confirms why the weaker bound and actual seed-binding question matter. It also does not preclude valid inference using additional pair/joint information.

## 5. Countermodel B: simple common random numbers suffice

A less adversarial construction preserves independence between repetition blocks.

For each r1..2000, draw two independent Bernoulli(.9899) successes Y_r and Z_r, with repetitions independent. Fixtures1..9 all use Y_r at that repetition; fixture10 uses Z_r.

Each fixture still has2000 IID trials, but total failures are

~~~text
F = 9K + L
K,L independently distributed Bin(2000,.0101).
~~~

Finite binomial summation gives

~~~text
P(F <= 144)
 = sum_(k=0..16) b_k * P(L <= 144-9k)
 = .071933848555969...

P(F = 144) = .003812338049582...
~~~

Therefore at least7.193% of repetitions of this hypothetical study give a pooled statistic as favorable as the observed99.280% while all true fixture probabilities are98.99%. Misapplying the20000-independent lower bound on that event would exclude the true mean.

This is a countermodel to assuming independence from quotas, audit completion or a seed namespace label. It is not evidence of actual shared seeds. Fixture-inclusive stream keys/initialization may rule it out in the real implementation; those details were not read. Statistical common random numbers across separate simulated trials are also distinct from a physical shared-path failure inside one GEMV.

## 6. The all-pair conclusion and fixed-L IUT survive

The one-sided exact-binomial procedure requires its binomial sampling model; [NIST’s exact-binomial documentation](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm) describes lower/upper one-sided inversion. Direct binomial recurrence at n2000,p_success=.99 gives

~~~text
P(failures <= 12) = .0383076776115
P(failures <= 13) = .0651777236687

LCB(f=12) = .9902968054704
LCB(f=13) = .9896855318784.
~~~

Hence the stated per-fixture99% gate permits at most12 failures. Since144>10*12, all ten L1 fixtures cannot pass it at1%. This proves a certification limit, not that a true fixture probability must be below99%.

The possible certification-count ranges0–9/3–10/5–10 for the1/2/3% cuts reproduce. The empirical worst-fixture range .928–.9925 at1% also reproduces. They are count constraints, not simultaneous probability coverage.

For a **fixed L and one conjunction** “every p_i>.99,” the intersection–union test requires every valid marginal test to reject. Under the null, one true-null index i0 exists, so

~~~text
P(all marginal tests reject) <= P(test_i0 rejects) <= .05.
~~~

No Bonferroni correction or cross-fixture independence is needed for that one conjunction. Similarly min_i LCB_i is a valid one-sided lower bound on min_i p_i, by selecting the fixed true worst index in the coverage proof.

There is therefore no multiplicity flaw to invent here. Simultaneous vector-interval coverage, choosing L after examining results, or the probability of ten future joint successes are different questions. Nor is an all-pair criterion imposed as a new mandatory goal when the intended workload goal is a mean.

## 7. Aggregate cuts do not identify exact recovery or accepted-wrong roots

A separate **typed-root non-identifiability control** links the statistical headline to SDC.

Write E_K(d)=(d,Kd), so H*E_K(d)=0. Let a legal gold vector have one unaffected output100 and zero in an affected g4 group. In the affected group, publish the wrong valid codeword E_K(delta*e0). Its syndrome is zero; let the unaffected gold output and all other groups remain correct. The whole-vector raw relative error is delta/100.

Assign the following final values:

| Trial count | delta | Raw error | Quality cuts passed |
|---:|---:|---:|---|
|19856|1|1%|1/2/3%|
|47|2|2%|2/3%|
|28|3|3%|3%|
|69|5|5%|None|

This reproduces exactly19856/19903/19931 successes and has **zero exact recoveries**. All root tuples are valid wrong codewords in the affected group; fields are small and gold norm100 is nonzero. Such a gold is realizable with one legal INT8 product100*1 in an output outside that group.

This construction concerns the cut totals alone. It is not a production trace, MAJ reachability/frequency model, or a claim that the unread exact/counter columns have those values. Those additional columns may settle the actual outcome.

With nonzero reference norms, these cuts alone permit exact counts from0 through19856. No “no SDC” or “all accepted outputs exact” statement follows. The raw approximate-quality target intentionally differs from exact recovery and should keep its original name.

A valid wrong root can supply no syndrome-based retry trigger. Current policy has no retry; rechecking that same codeword with H cannot recover the intended value. This boundary is preserved even when the raw1% success probability is validly certified.

## 8. Paired gain, weighting and physical interpretations

The reported1% marginal counts fix a net L1 gain of547/20000=2.735 percentage points. If j is the unknown number failing both L values,

~~~text
0 <= j <= 144
L1-only success = 691-j
L2-only success = 144-j.
~~~

Thus up to144 regressions remain possible. The actual exact McNemar statistic/CI is not identifiable without the joint table and applicable paired-unit/null law. This does not mean every possible improvement test is impossible; it means the marginals do not reveal pathwise dominance or the actual overlap. Improvement and L1’s absolute99% qualification remain separate claims.

Operational weighting is another target change. With only total144 failures, putting weight .2 on a possibly weak fixture permits empirical success98.56%; the equal-weight pool remains99.28%. That arithmetic is not a prediction of deployed quality. Exact fixture results permit better reweighting; a ten-pair support still cannot establish new-prompt or whole-bank performance.

Maintain the remaining reliability boundaries:

- Same seed labels across L are not proof that every common MAJ site receives the same flip after graph/feedback changes.
- Raw relative L2 does not certify q_proj/out_proj epilogue, model token trajectory, accuracy or PPL.
- The p1.7e-6 homogeneous-IID channel is a model. The dependence countermodels concern statistical replication, not newly injected physical faults.
- Persistent MAC/accumulator, cell/shared-input, control or feedback faults are not added to this selected PuD claim. Separate PIM results have their own role/conditional-F/p_eff model.
- Exact integer cuts preserve existing zero-norm/invalid-result rules. The examples here use nonzero norms; no FP/T>0 loophole was introduced.
- Pooled tails/root vectors cannot locate a multiplier-origin event or quantify checker-only miscorrection frequency.
- A normal-service count at assumed500MHz and generic RTL152334 are reference/model work, not measured added native GEMV latency or physical area.

The primary risk is not evidence of a new runtime bug. It is attaching a stronger reliability meaning than the completed experiment’s actual target and sampling law support.

## 9. Decision consequence and one smallest next task

Retain L1 as the strong observed ten-pair mean candidate relative to L2. Retain the user’s basic g4/L4,L8,L12 evaluation family and compare compatible cost evidence before selecting a final configuration.

If the20000 independent-draw contract is confirmed, the L1/1% mean lower bound .9912367364 is valid support for the equal-weight target. Under only within-pair IID laws, that1% count alone cannot certify99%; Sections4–5 make this limitation constructive. The2/3% means and L2 exclusions retain their own bounds and assumptions.

Keep Explore’s one proposed next task: **a read-only claim audit of the already completed cuts and RNG bindings once CURRENT directly scopes those artifacts**. Bind fixture hash, L, repetition, DATA/CHECK stream identity and pass cut; extract pair counts and the L1/L2 joint table. Distinguish intended IID modeling from actual fixture/role/repetition key construction.

Return one claim-labelled table with equal-weight/operational-weight mean, fixed-L min/IUT and paired-comparison scope. If stream construction remains unresolved, retain both conditional mean bounds. No new MC or native rerun is needed merely to inspect existing binding evidence. Do not fabricate causal fault traces from the root data.

No fresh feature, runtime guard, extra sample, queue entry, process intervention or scheduler change is introduced by this report.

## 10. Reproducibility and read receipt

Mandatory files were freshly fetched at the pinned main head. Context/core/workflow are byte-identical to the preceding complete reads. CURRENT was reconciled in full against its prior version: all26 added lines were read and unchanged history retained, with latest completion/publication notices taking precedence.

Other repository bodies read were only directly CURRENT-linked new local publication README, L1/L2 README and confirmed baseline. No nested cuts/trial metrics/seed manifest, PIM subtree, raw array, code implementation, server/process/live state or older nightly body was opened. The actual implementation’s sampling coupling therefore remains unverified here.

NIST’s exact-binomial reference was read as the external primary statistical reference. The MGF/Hölder arguments and countermodels are explicitly mathematical derivations and checks; no new literature claim is used to assert actual PIEC behavior.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | dd34d4e672158f1bde8d764394dcfd7f98b94ff2 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| Tonight’s Explore | 3d84fcf482fb38c77b8f7f91a5e3622235091d8b |
| New local publication README | bb980978aa9273a76bd68ab1fae0ac600f588e16 |
| L1/L2 README | ada358c74b6199e9d9974ff9aee4cb22ae68c163 |
| Confirmed baseline | eec82d958a24e8657cc14808471ab1b536754822 |

Deterministic calculations reproduced count reconstruction, binomial cutoff/limits, KL inversions and both dependence regimes. New checks verified the residual distribution’s nonnegativity/normalization, its exact within-fixture IID law, the9K+L finite binomial sum, paired/weight limits and the typed zero-exact completion. Root and independent reviewers agree. Probability values were evaluated by binomial recurrences/finite sums, not by sampled Monte Carlo.

Only this dated Stress report is added to main. RESEARCH_CONTEXT, core, CURRENT, source/configuration, completed results, running experiments, queues and canonical statuses remain unchanged.
