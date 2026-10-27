# Explore — does stronger PuM correction remove single-MAJ failure modes?

- Date: **2026-10-28, Asia/Seoul** (trigger: 2026-10-27T15:59:48.261Z).
- Source: **main**, inspected at head `34a0007e5b5a81500d8e73093e8196b4af2a3a04`.
- Pass: Explore; **analytical / PROPOSED**, with bounded arithmetic checks below. No native simulator, server campaign, or physical fault-rate measurement ran.
- Primary question: **Can PuM SEC/DEC/TEC/QEC achieve at least 99% exact whole-GEMV success, or do single-MAJ propagation and incomplete checkpoint repair leave a first-order failure term that extra checks do not remove?**

## 1. Result and current authority

**DEDUCTION:** Increasing the symbol correction limit from one to four does not by itself change the leading order of failure probability from O(p) to O(p^5). That improvement requires the actual primitive-to-state mapping, independent checksum computation, decoder, and checkpoint transition to make every set of at most four primitive faults safe. A single MAJ failure that produces an unsupported error pattern or leaves future-consumed state wrong can keep failure proportional to p.

The most informative immediate measurement is therefore the **complete single-fault outcome map**, followed by selected interacting pairs on tiny traces. Count single sites that produce DUE or wrong acceptance for each code and checkpoint policy. This complements the approved fixed-F sweep; it does not replace its multi-fault strata, full-GEMV trials, or confidence intervals.

**SOURCE-BACKED REPOSITORY STATE:** The top of [RESEARCH_CONTEXT](../../RESEARCH_CONTEXT.md) is now v0.14, October27. [CURRENT](../CURRENT.md), the [October27 meeting](../meetings/2026-10-27_pim_pud_decisions.md), and the later [execution request](../../30_experiments/2026-10-27_pum_throughput_ber_request/README.md) supersede conflicting historical entries:

- PuM uses **INT, no retry**, with SEC/DEC/TEC/QEC, t=1/2/3/4 and minimum r=2/4/6/8 candidates. Exact T=0 is primary; positive integer thresholds are separate.
- PuM performance compares **MIMDRAM+PIEC against C2M ECC protection adapted to the same MIMDRAM arithmetic**. C2M+PIEC and native Johnson-counter system comparisons are excluded. The comparator may have its own charged bounded replay; PIEC does not.
- PIM uses **61 data+3 checks**, user-selected one PU/bank and four lanes/PU, with no added checker MAC lanes. Its present experiment is functional reliability; simulator selection/native timing and erasure are excluded.
- EXP-20261027-02/03/04 are **APPROVED / NOT RUN** in the inspected ledger. This report neither runs them nor changes their statuses.
- Prior r3/erasure and W/R/MAC MODEL evidence remains evidence for its original scope. It is not proof of these new PuM or PIM configurations.

The older “Files for next pass” v0.11 text and lower FP/erasure/r3-PuM sections are historical where they conflict with these explicit top-level updates. This report does not carry them forward as current requirements.

## 2. Why this question comes before interpreting a 99% curve

The approved [BER protocol](../../30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md) already correctly separates F from Q, requires faulty checks, whole-GEMV outcomes, missing-tail bounds, confidence intervals, and direct Monte Carlo for fault-dependent recovery. The remaining design uncertainty is the functional kernel underneath those statistics.

Three separate conditions are needed:

1. **Code condition:** H=[C|-I_r] has the required column independence in the executed arithmetic, and its decoder handles all support≤t errors without an injected-location oracle.
2. **Propagation condition:** primitive faults produce a support within the code's correction envelope at each checked boundary, including checksum symbols.
3. **Continuation condition:** accepted correction leaves the state used by later operations equivalent to a correct checkpoint. Repairing only the reported numeric value can be insufficient.

A binomial calculation proves none of these conditions. Conversely, many primitive faults can affect one symbol, cancel, or be overwritten, so F>t does not prove failure.

**REFERENCE:** MIMDRAM uses vertical bit-serial placement and destructive TRA, with AAP copying. Its mat-range operations and LC/GB movement support reductions that include further moves and additions. These are architectural mechanisms to trace, not a measured IID fault law or a whole-GEMV reliability result. [MIMDRAM, §§2.2,4.1–4.1.1,7, author PDF](https://ghose.cs.illinois.edu/papers/24hpca_mimdram.pdf).

**REFERENCE:** Count2Multiply's protection embeds XOR checks in intermediate AND/OR operations and assumes a safe checkpoint/reset path. Table I reports per-bit probabilities under a particular “unlikely fault” assumption; its application metrics include DNA F1/BERT accuracy. Those metrics and assumptions do not establish exact whole-GEMV success for a correction-only MIMDRAM adaptation. [C2M, §§VII–VIII-C, author PDF](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf).

No physical BER, independence across bitlines, native PuM repair port, or 99% claim is imported from either paper.

## 3. Define the random experiment before counting its faults

For a **fixed input, layout, code, and fixed execution path**, let

$$
\Omega=\{1,\ldots,N\},\qquad
X_a\sim\operatorname{Bernoulli}(p),\qquad
A=\{a:X_a=1\},\quad F=|A|.
$$

The primary PuM unit is the repository's **one MAJ sense-result at one actually active physical bitline**. One command over B active bitlines contributes B opportunities, not one. A TRA failure must be reflected consistently in all participating destination cells overwritten by that one sense result. Copy/NOT/migration have p=0 in the primary MAJ-only panel, while their state effects, latency, bytes, and propagation still count.

For each boundary b and group g, compare against the independent intended computation:

$$
e_{b,g}(A)=(\hat y_{b,g}-y^*_{b,g},\ \hat z_{b,g}-z^*_{b,g}),\quad
Q_{b,g}(A)=\|e_{b,g}(A)\|_0,\quad
s_{b,g}=H e_{b,g}.
$$

Q includes data **and checks**. A zero syndrome is not the definition of Q=0. A wrong nonzero codeword can have s=0. Gold values are for evaluation; the decoder sees its actual observations and metadata only.

Let O(A) be the outcome of the **entire attempted GEMV**, after real correction/state transition:

- E: all intended data exact and accepted;
- D: terminal refusal/DUE;
- S: wrong data accepted, including accepted miscorrection.

Then, with deterministic fault semantics or an explicitly matched fault-value distribution,

$$
S_{\rm exact}(p)=\sum_{f=0}^{N}
 \binom Nf p^f(1-p)^{N-f} a_{f,E},
\qquad
a_{f,E}=\Pr(O=E\mid F=f).
$$

This equation is an exact law-of-total-probability statement under its assumptions. The conditional sampler must choose a **uniform subset without replacement** when all N opportunities share p. It must then inject into actual primitive state and execute the continuation. Sampling final corrupted outputs instead defines another experiment.

An input-dependent trace length must be conditioned on that input/trace; combine results with declared workload weights. Different schemes retain their actual N_i at the same p. Matching N_i p between protection arms would conceal exposure added by protection.

### The missing low-order coefficient

Assume the no-fault path is exact. Let h_t be the number of single fault sites whose **whole-GEMV** outcome under the t-correcting scheme is D or S:

$$
h_t=\#\{a:O(\{a\})\ne E\}.
$$

For a deterministic fixed-trace model,

$$
1-S_{\rm exact}(p)\ \ge\
 h_t\,p(1-p)^{N-1},
\qquad
1-S_{\rm exact}(p)=h_t p+O(p^2).
$$

The inequality uses only disjoint “exactly this one fault, no others” events. It does **not** assume that additional faults cannot mask a bad event. For stochastic fault effects, replace the count by the sum of single-site failure probabilities.

If h_t>0, stronger correction has left a first-order failure mechanism. If h_t=0, that alone proves neither a fifth-order QEC curve nor safety of all pairs. More generally, if k is the smallest cardinality of an unsafe site set and all smaller sets are safe, the leading coefficient is the count/weighted probability of unsafe k-subsets times p^k. Exhaustive one-site replay determines the first coefficient; sampled zero failures does not prove it is zero.

For low p, conditioned on at least one injected fault,

$$
\Pr(O\ne E\mid F\ge1)\ \longrightarrow\ h_t/N.
$$

Thus near-perfect unconditional success at extremely low p can coexist with poor fault-conditional recovery.

**Arithmetic illustration, not measured PuM:** N=100, p=0.001, h_4=12 gives

$$
S_{\rm exact}\le 1-12(0.001)(0.999)^{99}
=0.9891316259.
$$

Yet the event-count reference gives Pr(F≤4)=0.9999999304. Even unlimited sampling of that binomial reference cannot certify 99% exact success for a mapping with those single-site outcomes. The numbers are conditional examples, not estimates of h_4 or p in MIMDRAM.

## 4. What can make F and Q disagree?

### 4.1 Containment can make the binomial reference conservative

If every event affects at most one final codeword coordinate, no hidden state survives correction, and the support of combined events is contained in the union of their individual supports, then Q≤F. Exact t-correction therefore handles F≤t; F>t may still correct.

This requires the actual computation's semantics. Nonlinear primitive execution can make faults interact, so isolated support maps alone do not prove the union property for all sets.

A useful **proxy**, with monotone errors and disjoint coordinate owners j having n_j exposures, is

$$
q_j=1-(1-p)^{n_j},\qquad
\Pr(Q\le t)=\sum_{k=0}^t [u^k]
 \prod_j((1-q_j)+q_j u).
$$

This includes checker coordinates. It is a Poisson-binomial symbol-occupancy calculation, not the physical MAJ interpreter: it excludes cancellation, value-dependent masking and shared support. For two XOR flips on one bit, the parity-error probability is instead 2p(1-p). These differing laws show why a generic output BER q cannot silently replace primitive p.

### 4.2 One event can exceed the envelope

An event in a shared arithmetic intermediate can have several downstream data/check consumers. This is a **mapping hypothesis to test**, not a claim that every MIMDRAM MAJ has such fanout. The approved output-per-column bringup may contain many events to one coordinate; reductions, scratch reuse and cross-column movement require their own trace.

For a conservative structural diagnostic, record each event's reachable coordinate set S_a and future-live state dependencies. The union over a fault set is an upper support bound only when the dependency graph includes all actual consumers, corrupted-control effects within the declared arithmetic model are represented, and the execution stays within its stated graph. Actual values may mask that support. Structural fanout>t marks a risk, not proof of miscorrection; actual replay decides the outcome.

Shared x/reference faults remain a declared boundary, not an added primary fault catalogue. A broken mapping that computes checks from already-corrupted data can produce a wrong codeword; adding r does not independently authenticate the original computation.

### 4.3 Minimum r does not safely reject every unsupported pattern

The protocol's r=2t moment reference, C[j,i]=i^j, has a sharp general counterexample. For data nodes i=1,...,2t+1 define

$$
v_i=(-1)^{i-1}\binom{2t}{i-1}.
$$

Finite differences give

$$
\sum_{i=1}^{2t+1}v_i i^j=0,\qquad j=0,\ldots,2t-1.
$$

Put the first t+1 entries into an actual error e and negate the last t entries to obtain a t-sparse candidate d. Then He=Hd, while e-d=v is a nonzero wrong codeword. A decoder required to correct the legitimate t-sparse error d will apply the same correction to e and accept the wrong result. Rechecking the same equations does not resolve the ambiguity.

| t / r | Nonzero data-codeword vector v | Actual-error support | Competing correction support |
|---|---|---:|---:|
| 1 / 2 | (1,-2,1) | 2 | 1 |
| 2 / 4 | (1,-4,6,-4,1) | 3 | 2 |
| 3 / 6 | (1,-6,15,-20,15,-6,1) | 4 | 3 |
| 4 / 8 | (1,-8,28,-56,70,-56,28,-8,1) | 5 | 4 |

These exact **symbol-algebra** witnesses require enough data coordinates (G≥2t+1). They do not demonstrate that one native MAJ produces those values. If a proposed arithmetic graph maps one primitive error into such a pattern, however, F=1 would suffice for SDC. That physical/dataflow premise must be independently established.

An extra row r=2t+1 with the needed independence can safely reject t+1-symbol errors under the appropriate bounded-distance policy. It still does not prove safety of arbitrary larger fanout, faulty references, or dirty continuation state. This remains an optional comparison already present in the approved request.

## 5. A numeric checkpoint must also close the live state

At a completed K-prefix or completed segment S,

$$
\Delta y=W[:,S]x_S,\qquad
\Delta z=R[:,S]x_S=C\Delta y
$$

is a valid exact-INT invariant. An arbitrary MAJ microstep is not automatically such a boundary.

**PROPOSED contract:** Let sigma be the physical state, pi(sigma) its observed numeric codeword, D the bounded-distance decoder, and K the physical repair/commit transition. Successful output correction must establish that K(sigma,D(pi(sigma))) is **equivalent for all subsequent consumers** to the intended checkpoint. Bit-identical dead scratch is unnecessary. Future-read carry, copied partials, destination words, persistent operands and running sums require explicit treatment.

A useful test is to perform the actual repair, turn off all later faults, continue the real interpreter, and compare future observable results. Inspect the state that remains live, not only the repaired y/z registers. This continuation test supplements the decoder oracle.

### Two correction-only implementations to compare

| Candidate, PROPOSED | State condition | Costs and remaining risk |
|---|---|---|
| Completed-segment commit and reset | Decode an independently computed segment delta, commit it once to an authoritative running sum, then reset/discard all segment carry/scratch before the next segment | Commit accumulator, reset operations, read/write routes and checker state must be modeled. If a reset or accumulation uses faultable MAJs, those opportunities count. |
| Live-state repair | Write corrected numeric data/check results into the retained computation state and repair/reconstruct every future-consumed dependent representation | Requires a proven inverse/state-repair map; changing output bits alone may not update carry/reduction scratch. Include all writeback and validation traffic. |

A reset/discard barrier must also drain in-flight writes from the old segment and invalidate stale aliases. Exactly-once commit uses the existing healthy-control boundary; it does not make arithmetic, storage or movement fault-free. The running sum and final result movement need protection or the explicitly declared p=0/healthy boundary applicable to their execution mechanism.

Neither candidate retries an uncorrectable PIEC segment. Unsupported decode or unsuccessful restoration ends DUE. “Reset scratch before the next segment” means initialize future state after a successful commit, not re-execute failed arithmetic.

The bank verifier/encoder is healthy in the primary protocol, for both protection arms. That assumption can cover explicitly assigned bank operations; it must not silently turn PuM copy/reset/repair commands into healthy operations. Nor does placing correction near OD-ECC prove access to all needed bitline state. Actual routes, ports, finite buffers, width, and writeback remain OPEN.

### A precise live-state witness, not an observed repository defect

Consider an accumulator represented internally by (a,c), with numeric value a+2c. The intended state (0,1) represents 2. One carry-bit error gives (0,0). An observer can correctly decode the reported value back to 2 using healthy checks while leaving the internal pair unchanged. If the next product is 1 and the next accumulation reads that pair, it computes 1 rather than 3. The repaired observation was correct, but the continuation state was not.

This is an analytical counterexample to an **unqualified output-only repair contract**, not evidence of a bug in the current repository, native hardware, or inevitable whole-GEMV SDC. A later independent check might correct the new error. A completed full-word boundary with carry provably dead and corrected ACC cells actually written excludes the example. The required evidence is precisely that boundary and writeback proof.

Similarly, checking only the low sum bit halfway through 1+1 can miss a pending carry fault: low bit 0 remains correct, but the omitted carry determines the later high bit. The approved protocol already forbids treating such arbitrary MAJ microsteps as completed numeric checkpoints.

## 6. Fixed-F evidence stops at the fixed execution boundary

**DEDUCTION:** Sampling a fixed no-fault trace and then treating fault-dependent correction as free cannot produce a valid full-system curve. For example, consider one primary opportunity: if healthy, accept; if faulty, execute one corrective opportunity; succeed unless both fail. With both opportunities having independent p,

$$
S_{\rm true}=1-p^2,\qquad E[N_{\rm executed}]=1+p.
$$

A normal-path N=1 reweighting with ideal correction reports S=1. Substituting the expected opportunity count 1+p into a binomial law is also not the execution distribution.

The approved protocol already chooses the appropriate practical split:

- Fixed-F reweighting is for a genuinely fixed complete opportunity universe with matching conditional sampling.
- Fault-dependent repair/writeback, C2M replay, early termination and source recontamination use p-specific **direct Monte Carlo**.
- First-attempt or fixed-prefix evidence is labeled separately from full restoration and final publication.

A mathematically pre-enumerated bounded decision tree could sample all potential branch opportunities in advance and ignore unvisited nodes, but proving and storing that universe is a different method. This report does not substitute it for the approved direct-MC contract.

A repair-only MAJ node that is reached only after an earlier fault contributes a two-or-more-event failure path if it too fails under the independent per-event law. It is not an extra first-order hazard merely because it exists in a possible branch. Always-executed helper operations and single-event propagation/continuation escapes can contribute at first order. This is another reason to score whole paths rather than summing every potential branch node as if it were always executed.

Repair-induced opportunities should be split by role in the log. A zero-error primary compute followed by a faulty check is different from a primary error followed by a faulty repair. Both can affect whole-GEMV exact success. Keeping bank logic healthy does not eliminate these primitive opportunities when they are executed inside PuM.

## 7. Whole-GEMV 99% imposes a workload-scale risk budget

Let J count the actual group/checkpoint frontiers contributing to one GEMV, and let B_b be an unsafe accepted transition or terminal refusal at frontier b, evaluated from a correct entering state. If accepted transitions preserve the correct state and their conditional failure probabilities are bounded by epsilon_b for every reachable correct state, then

$$
\Pr(\text{whole-GEMV failure})\le\sum_{b=1}^{J}\epsilon_b.
$$

This union-bound form does not require independent groups. A product of local success probabilities needs a justified conditional/independence model; shared operands, physical events or retained state can invalidate an unconditional product.

An equal sufficient allocation for whole success≥0.99 is epsilon_b≤0.01/J. J is not simply the number of sequential MAJs. It depends on ceil(M/G), valid numeric checkpoint spacing, tails, and grouping. A conditional correction rate measured only on reached, prewrong checkpoints is a different denominator.

| J | Equal local failure budget by union bound | Whole success if independent local success is only 99% |
|---:|---:|---:|
| 1 | 0.01 | 0.99 |
| 128 | 7.8125e-5 | 0.2762516677 |
| 1024 | 9.765625e-6 | 3.39187054e-5 |
| 8192 | 1.220703125e-6 | about 1.75e-36 |

These are arithmetic examples, not measured workloads. At J=1024, even 99.99% per frontier yields only about 90.27% under independence. The actual whole-GEMV measurement is therefore the primary certification object.

At low p, if each frontier has h_{t,b} single-event failure coefficient, shortening a window may lower its fanout but increase checker/reset work and the sum of exposure coefficients. More frequent checking is not guaranteed to improve reliability or goodput. Its advantage must survive this extra work and continuation-state test.

### Exact success and conditional correction answer different questions

For fixed-F strata, reweight both numerator and denominator:

$$
P_{\rm corr\mid prewrong}
=\frac{\sum_f w_f P(\text{prewrong data and exact repaired acceptance}\mid f)}
       {\sum_f w_f P(\text{prewrong data}\mid f)}.
$$

Do not average per-stratum ratios, count masking as correction, or use codeword restoration and data-only exactness interchangeably. If the denominator is zero, report NA. A wrong check with healthy data still matters to state restoration and cost.

## 8. What the confidence bound must certify

**REFERENCE:** NIST describes exact binomial intervals obtained by inverting binomial tail probabilities and warns about normal approximations with few failures. [NIST confidence intervals, exact-interval section](https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm). The calculations below are deductions for this experiment, not a physical reliability claim.

For tested strata T, let w_f=Pr(F=f), tau=1-sum_T w_f, and simultaneous one-sided lower bounds L_f on a_{f,E} satisfy joint confidence≥0.95. A conservative full success lower bound is

$$
L_{\rm whole}(p)=\sum_{f\in T}w_f L_f.
$$

Unmeasured tail gets zero success, with no renormalization. Certifying at least 99% requires

$$
\tau+\sum_{f\in T}w_f(1-L_f)\le0.01.
$$

Tail≤1e-4 is useful but is only one part of this budget. A narrow interval around a biased functional model does not cover omitted state/fault paths.

Once simultaneous bounds for the same conditional strata are valid, their positive weighted sums are valid **for all p** using that same fixed N and fault law; no extra penalty merely for plotting more p points is needed. Separate configurations, input families, selected winners and multiple independently sampled models require their own declared coverage policy.

For n independent whole-GEMV trials all succeeding, the one-sided 95% exact lower bound is 0.05^(1/n). At least **299** such successes yield a lower bound≥0.99 for one prespecified model/configuration. This does not transfer to 299 correlated checkpoints, paired policies on the same injected history, or tests sharing a persistent physical device defect.

With 11 sampled strata and equal Bonferroni allocation, all-success per-stratum bounds are (0.05/11)^(1/n). For n=1000 each this is approximately 0.99462089, before missing-tail weighting. These are sample-size calculations, not completed Monte Carlo results.

### Adaptive sampling and selection need a coverage rule

The approved protocol permits adding samples to important strata. A fixed-n exact interval is not automatically valid at a sample count chosen by repeatedly inspecting that interval and stopping when the 99% target passes. Bonferroni across strata alone does not resolve repeated looks.

**PROPOSED implementation choice:** predeclare a finite sequence of sample-count looks and allocate the 0.05 error budget across strata, looks and candidate/workload comparisons; or reserve an independent validation set after pilot selection. An anytime-valid method is another option if implemented and justified. Allocation by observed variance can guide where to sample, but the reported final confidence construction must match that adaptation.

The workload scale also changes sample needs. With J=1024, local risk budget 0.01/J and alpha_f=0.05/11, a zero-failure fixed-n bound needs **552,305** trials per stratum to put a *common* local failure law below that budget. This assumes a genuinely common law covering all frontiers. Heterogeneous windows require their own simultaneous allocation. This is a cautionary sizing calculation, not a proposal to launch that campaign; direct whole-GEMV validation or structural proof may be more informative.

Masking/cancellation also means a_f need not decrease with f, so actual success need not be monotone in p. A set of plotted points alone does not certify every p between them. For a conservative interval claim, one option is the nonincreasing envelope Ltilde_f=min_{k≤f}L_k with untested strata set to zero. Its binomial mixture is nonincreasing in p and never exceeds the original lower curve, so testing that envelope at a chosen maximum p bounds all smaller p for the same fixed law. This is an optional analytical construction, not a change to the approved p-grid.

For zero SDC in n independent direct trials, report the one-sided upper bound 1-0.05^(1/n), not zero risk. In a stratified experiment use simultaneous stratum bounds plus the unmeasured mass. Any physically excluded input/reference/verifier failure remains outside the statistical claim.

## 9. Bounded checks performed in this Explore pass

All checks below ran in memory with JavaScript integer arithmetic, with BigInt cross-checks for the finite-difference identities. They are **analytical checks of declared toy models**, not EXP-20261027-03 execution, actual MAJ traces, native timing, or measured PIEC coverage.

1. Verified four moment-code witnesses, t=1..4: every j=0..2t-1 moment of v is zero; actual and competing sparse correction syndromes agree. All four BigInt checks passed.
2. Enumerated **all 256 fault subsets of each of two eight-opportunity additive proxies**, 512 subsets total, using G4/r2, H data columns (1,i), i1..4, and faultable checksum columns -I2. The exact SEC decoder either finds a one-coordinate integer correction or refuses. Both models include check-output errors.
3. Calculated the single-event failure bound, composition/risk budgets, dynamic-repair probability example, and zero-failure confidence sample counts.

The two proxies deliberately distinguish containment from fanout. They do not claim to be realizable MAJ programs:

- LOCAL sites: data1 twice, data2 twice, data3 once, data4 once, check0 once, check1 once, each with additive +1.
- FANOUT sites: first event produces data error (1,-2,0,0), then one +1 event for each of data1..4, check0 once, and check1 twice.
- Every subset adds its declared vectors; no saturation, modulo, future state, physical fault dynamics or evaluator-provided location is used by decoding.

| Proxy | Exact outcomes among 8 single-site cases | SDC / DUE among 28 two-site cases | Exact success at p=0.01 | Event reference Pr(F≤1) |
|---|---:|---:|---:|---:|
| LOCAL | 8/8 | 17 / 9 | 0.9974982183 | 0.9973099223 |
| FANOUT | 7/8 (one SDC) | 22 / 5 | 0.9880834168 | 0.9973099223 |

LOCAL has two two-site exact recoveries because the faults share one output coordinate. FANOUT's first event has syndrome matching a one-error correction and produces a wrong accepted codeword. The table demonstrates that the event reference can fall on either side of actual success across different propagation models. It is not a comparison of SEC versus QEC or an estimated MIMDRAM error rate. The finite-difference construction separately establishes the analogous algebraic ambiguity at every t up to four.

The probability rows sum the **actual enumerated** per-subset outcomes with p^f(1-p)^(8-f). No unmeasured tail exists for these tiny enumerations. Decoder correctness within one symbol does not prevent the shown out-of-envelope SDC, as expected for r2 SEC.

### Reproducibility of the principal algebra check

The following standalone pseudocode states the exact finite test; it is not a repository simulator interface:

```text
for t in {1,2,3,4}:
    r = 2*t
    v[k] = (-1)^k * choose(r,k), k=0..r
    actual[k] = v[k] if k<=t else 0
    candidate[k] = -v[k] if k>t else 0
    for j in 0..r-1:
        assert sum(v[k]*(k+1)^j for k=0..r) == 0
        assert moment(actual,j) == moment(candidate,j)
    assert support(actual) == t+1
    assert support(candidate) == t
    assert actual-candidate == v != 0
```

## 10. Proposed refinement within the approved execution request

No new EXP ID, queue status or implementation is created here. The existing [VSC task](../../30_experiments/2026-10-27_pum_throughput_ber_request/VSC_TASK.md) already calls for primitive interpretation, code proof, all four strengths and actual state restoration. The following **PROPOSED analysis order** makes its decisive uncertainty visible:

1. On tiny fixed traces, complete p=0 and exact code/width checks, then enumerate all single MAJ-bitline fault sites for t1..4 and each selected valid checkpoint policy. Record whole continuation outcomes, not just the first syndrome.
2. Separate single-site failures into fanout>t, faulty-check propagation, unsupported decoding, non-independent reference, incomplete live-state repair, and arithmetic overflow/model bugs. Do not aggregate overflow into hardware masking.
3. If h_t>0, inspect whether a smaller valid segment, owner/column isolation, actual state canonicalization or optional extra-reject row changes that mechanism. More r may be useful, but measure h_t again rather than assuming it vanishes.
4. If h_t=0, use the support/continuation proof where available; otherwise sample or exhaust bounded pairs and larger fixed-F strata already required in the protocol. Maintain f0..10 initial coverage and the stated tail criterion for all t, including QEC.
5. Use p-specific whole-path MC whenever repair/replay changes opportunities. Evaluate the chosen configurations at common p and report whole exact success, conditional correction, codeword/live-state restoration, DUE, SDC and exact-goodput.
6. Carry actual MAJ/AP/AAP/movement/reset/gather/decoder/writeback counts to the same-MIMDRAM comparison. Code coefficients, limb widths and execution padding affect both N and timing. Do not transfer the toy proxy's N or C2M counter-specific multipliers.

**Decision rule, PROPOSED:** Favor a code/checkpoint design only if it meets a stated workload/p range with a valid whole-GEMV lower bound≥0.99, acceptable wrong-accept upper bounds and measured/model-qualified cost. If the first-order coefficient remains nonzero, report the p range permitted by that mechanism rather than implying QEC gives universal four-primitive-fault protection.

For PIM, the transferable point is only the evaluation discipline: actual one-lane support and its full-GEMV continuation determine SECDED outcomes. A persistent physical lane is not an IID sequence of independent MAJ errors and receives no binomial p in its dedicated panel. This pass does not reopen PIM erasure or native simulator work.

## 11. Assumptions, unresolved risks and claim limits

| Item | Status / implication |
|---|---|
| IID same-p MAJ bitline results | **MODEL ASSUMPTION**, not a measured process law. Common iid and C2M paper-informed panels remain separate. |
| Original W/R/x/reference and bank verification | Healthy or separately protected boundaries as specified. Independence/physical protection implementation remains OPEN; no new selector/control campaign is introduced. |
| Exact arithmetic and H | Required for the conditional correction theorem. Full column minors, faultable checks, coefficient/accumulator/syndrome widths and >64-bit QEC remain actual implementation gates. |
| Scalar primitive→symbol mapping | **OPEN** until the complete arithmetic/movement/state trace is executed. Isolated reachability is a diagnostic, not proof of arbitrary interacting-fault behavior. |
| Future-live repair / physical access | **OPEN**. Numeric syndrome closure does not by itself prove continuation equivalence or available bank routing. |
| Faultable correction/reset | Include actual MAJ opportunities; bank-logic health is explicit. Dynamic path probabilities require direct MC per the current protocol. |
| Finite confidence and adaptive selection | Statistical bounds address only the declared model, sampling design and workload. They do not prove a physical BER or all workloads. |
| T>0 | Separate integer sensitivity. No exact symbol-distance or exact-success inheritance from tolerant acceptance. |
| 99% target and SDC | Both denominator and p/workload range must be named. High exact success alone does not establish an adequately small wrong-accept rate. |
| Throughput / area | No native numbers produced. Added checks, bitplanes, state repair, finite ports and movement must be charged in EXP-20261027-02. |

**Unresolved primary empirical quantity:** h_t and the higher-order unsafe fault-set distribution of the actual PuM primitive graph after real correction and checkpoint transition. Neither this report nor the registered probability helper measures it.

## 12. Source and read ledger

Read order: required context, all three files in the scoped `00_core/` directory, and CURRENT first; then only directly CURRENT-named relevant meeting/active/experiment files and the named operational workflow. No repository-wide tree scan, historical-nightly rescan, third-party checkout, or execution of unlinked code was performed.

| File at main | Blob SHA | Coverage in this pass |
|---|---|---|
| RESEARCH_CONTEXT.md | 95ba9e96be0497913aa3583061bb3bdc61ae257b | Full, including latest precedence and historical sections |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 | Full; empty claims table |
| 00_core/OPEN_QUESTIONS.md | f109dbdf2b27f656da97c3d2f4cde91de9dfd549 | Full |
| 00_core/ROADMAP.md | c52f5cebb6981633a0a09dbf99ca91eb383a91e3 | Full |
| 10_workspace/CURRENT.md | c9888374f6f6d8ba661c93b2118beeee7f977c4d | Full |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f | Full |
| 10_workspace/meetings/2026-10-27_pim_pud_decisions.md | dc71118abdb12798b67f90c7a8da6263097d60f2 | Full |
| 10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md | 712119692ebe7ef5f73de59c30ea0b787c9a2db0 | Full |
| 30_experiments/2026-10-27_pum_throughput_ber_request/README.md | 526fbd8590a9708d77db40bd297b48a8e104b009 | Full |
| .../BER_PROTOCOL.md | 1ae05be659fce0e6152d963f2945f41a3dd45978 | Full |
| .../PUM_THROUGHPUT.md | b2e981d3b685b226e85d39b5c1f13ff4ee4d7eae | Full |
| .../VSC_TASK.md | f712c2c5af6a850476e112d927101f897fe18602 | Full |
| 30_experiments/QUEUE.md | 585048f7c7341ef4aefb2e52e2ac8ffae0415bb3 | Current execution entries and October26 reconciliation only; historical proposal bodies not reviewed |

External primary reading was limited to the relevant MIMDRAM/C2M mechanisms and NIST exact-interval guidance cited above. Source-backed facts, own deductions, toy arithmetic results and proposed design/refinements are marked separately. Source reading does not imply reproduction of the papers' implementations.

Only this Explore report is authorized for this save. Canonical context/core, CURRENT, queue, existing evidence and scheduler remain unchanged.
