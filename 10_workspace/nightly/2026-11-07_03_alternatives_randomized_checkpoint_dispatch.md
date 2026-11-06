# Alternative Search — randomized checkpoint dispatch

- Date: **2026-11-07, Asia/Seoul**; heartbeat 2026-11-06T19:55:54.985Z.
- Read snapshot: main **32d01bdc453910b06a22c4cf8e805cee6b393c55**.
- Status: **ANALYSIS COMPLETE / CONDITIONAL ALTERNATIVE FOUND**. A small whole-GEMV L1/L2 mixture offers a meaningful normal-service trade-off without new checksums. It is not an adopted policy, measured native improvement or unconditional deployment certificate.
- Work: scoped source/publication/literature reading and deterministic summary, hash and probability calculations. No MC, inference, fault replay, native build, synthesis, server/live-run query, sampling extension or scheduler change.
- Saving authority: this heartbeat explicitly requests this report on main. D35 does not authorize unrelated writes.

## 1. What changed after tonight's Stress pass

[Explore](2026-11-07_01_explore_real_input_99pct_claim_scope.md) and [Stress](2026-11-07_02_stress_pooled_99pct_dependence.md) correctly distinguish a ten-fixed-input mean from worst-input, joint-call, endpoint/model and physical reliability. Stress shows that per-fixture IID alone does not justify treating the pool as20,000 independent outcomes.

**Targeted lookup, justified by that new evidence:** read the published per-fixture cuts and narrow seed-construction/source-binding chain linked through CURRENT's final publication README. This resolves actual fixture results and the literal key recipe rather than repeating an “uninspected” uncertainty. No recursive raw-data or live-run inspection followed.

The scientific baseline remains 4096² signed INT8, g4 DEC/t2/r4, exact healthy host R=KW, full products/all tree reduction in PuD, healthy external corrector/feedback, T=0, no retry, whole original raw DATA+CHECK on DUE/fit rejection and atomic commit before a parent consumes the tuple. Keep the user’s basic L4/L8/L12 family and the completed approved L1/L2 comparison.

### Actual fixture results

**PUBLISHED FACT**, P0 whole-vector raw1% cut, 2000 repetitions per fixture/L:

| Fixed fixture | L1 successes | L1 pointwise95% lower | L2 successes |
|---|---:|---:|---:|
|fx00 layer15 q|1976|0.983165|1926|
|fx01 layer15 out|1982|0.986683|1921|
|fx02 layer31 q|1990|0.991534|1937|
|fx03 layer0 q|1993|0.993436|1964|
|fx04 layer31 out|1984|0.987875|1896|
|fx05 layer0 out|1988|0.990297|1943|
|fx06 layer15 q|1984|0.987875|1925|
|fx07 layer15 out|1979|0.984915|1891|
|fx08 layer31 q|1984|0.987875|1942|
|fx09 layer0 q|1996|0.995429|1964|

[Published cuts.csv](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/L1_L2_DONE/report/cuts.csv).

At 1%, L1 has **four pointwise-supported and six unresolved fixtures**, with none pointwise excluded; every L2 fixture is pointwise excluded. Thus failure of the all-pair L1 certification gate does not establish that some true L1 fixture probability is below99%.

Across the three existing cuts:

| L | Total successes at1/2/3%, n=20000 each | Pointwise-supported fixtures at1/2/3% |
|---|---|---|
|1|19856 /19903 /19931|4 /7 /10|
|2|19309 /19526 /19659|0 /0 /0|

For the **fixed L1,3% conjunction**, the minimum fixture lower bound is0.9909126475. Under the individual binomial laws, the intersection–union argument therefore supports all ten probabilities above 99% for that one fixed conjunction; it needs no cross-fixture independence. This does not provide simultaneous vector-interval coverage, a post-selection guarantee over all cuts/L, or permission to replace the1% metric with3%.

The final report also supplies actual exact counts: **19507/20000 at L1**,17681/20000 at L2. Consequently349 L1 outputs pass1% while being nonexact. Those349 are not automatically SDC: classifying wrong acceptance versus raw-DUE needs the corresponding typed outcome. This narrows Stress's count-only non-identifiability without erasing its warning. [Published report](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/L1_L2_DONE/report/report.md).

These remain ten preselected W/x pairs, not all 1000 decode steps, a new-prompt distribution, requantized endpoints or model accuracy. L1/L2 DONE 44000 supersedes the old RUNNING snapshot. Native P0_FULL remains the published in-progress observation, not a newly checked status.

## 2. What the seed audit establishes

**SOURCE FACT.** The hash-bound campaign code constructs

~~~text
text = namespace | fixture_key | decimal_repetition | role
seed = little_endian_uint64(SHA256(text)[0:8])
role = DATA or CHECK
~~~

L is deliberately absent: the two L policies reuse seeds for paired comparison. Fixture identity and repetition are present. The native loop reads the exact per-trial seed table; field engines retain the DATA/CHECK seed and a role/group channel. [campaign.py, lines34–42](../../30_experiments/2026-11-05_dec_g4_L1_L2_random_real/campaign.py), [native loop](../../30_experiments/2026-11-05_dec_g4_L1_L2_random_real/src/kernel.cpp), [field initialization](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp).

**NEW DETERMINISTIC CHECK.** Regenerating the planned 10×2000×2 real DATA/CHECK seed keys found 40,000 distinct 64-bit values, with zero collisions. Current bytes for campaign, native loop, hierarchy, run, wx and core match their six entries in the published source_hashes.json. The saved configuration binds the real namespace, 2000 repetitions and paired L1/L2 design.

This is positive evidence for fixture-separated planned streams; the recipe is not a literal fixture-blind common-seed design. It is **not proof that deterministic pseudorandom streams are mathematically independent**, nor a re-audit of every executed primitive draw. The compressed frozen seed table/raw vectors were not reopened. Published job audits retain their stated scope. Keep the20,000-independent-draw calculation explicitly conditional on the simulator's intended independent-replication law; do not claim a statistical independence test from distinct labels.

**STANDARD FACT.** FIPS 180-4 specifies hash/digest algorithms for message integrity. A matching SHA256 source binding identifies bytes; the standard supplies no certificate of Monte Carlo independence or correct arithmetic. [NIST Secure Hash Standard](https://csrc.nist.gov/pubs/fips/180-4/upd1/final).

## 3. Alternative A: select L once, before the whole GEMV

**PROPOSED.** Independently select L2 with probability a and L1 otherwise before beginning an invocation. Run that selected profile unchanged through its final root and drain. Keep the selector independent of input selection and fault streams. Do not switch L by group/tile or after observing a syndrome; full-GEMV success totals do not establish such a hybrid's law.

For the tested equal-weight ten-fixture target,

~~~
mu_mix(a) = (1-a) mu_L1 + a mu_L2.
plug-in mu_hat_mix(a) = 0.9928 - 0.02735 a.
~~~

This changes the reliability/cost formulation from one uniform checkpoint interval to a randomized execution plan. It adds no retry, repairs no new error patterns and requires no new R rows or decoder.

### Point frontier versus confidence-aware frontier

The point estimate reaches99% at a=0.1023766. At a=.10 the plug-in mean is 99.0065%, only 1.3 successes per 20,000 above the target. That is too little margin to treat the point frontier as certification.

**DERIVED conditional envelope.** Let independent trial indicators in each fixed profile have possibly heterogeneous fixture probabilities. Concavity of the Bernoulli log-MGF yields the Chernoff bound exp[-N D(x||mu)], without requiring a common fixture probability. Invert

~~~
N D(observed_mean || lower) = log(1/delta)
~~~

with N=20000 and delta=.025 for each of the two fixed endpoint policies:

| Endpoint | Observed mean | Lower bound |
|---|---:|---:|
|L1|0.992800|0.99105293235|
|L2|0.965450|0.96182713785|

A union bound gives simultaneous coverage at least95% for these two endpoint means, even though L1/L2 are paired. On that event, **all a in [0,1]** have lower bound (1-a)b1+a b2. Selecting a within this covered mixture family does not require another a-grid penalty. Broader historical endpoint/class/metric selection still needs its own accounted family or independent validation.

The resulting99% cap is **a≤0.03602750**. At a=.03:

- plug-in mean success = **0.9919795**;
- conditional simultaneous-envelope lower = **0.9901761585**;
- expected normal checks = **8,261,754.88** per invocation, versus 8,387,584 for L1;
- expected normal-check saving = **1.500183%**.

Use the original1/2/3% metric definitions and raw-DUE outcomes. The calculation is conditional model inference on the fixed equal-weight input target, not an unconditional deployment or historical-search certificate. Under only the weaker arbitrary cross-fixture dependence class, Explore's L1 lower bound is0.9871445685; that bound certifies no positive mixture fraction.

**PRIOR WORK / METHOD.** Independent bounded-variable concentration is classical; the displayed MGF inversion and mixture envelope are this pass's derivation. Finite-family coverage uses the union bound described by [NIST's Bonferroni guidance](https://www.itl.nist.gov/div898/handbook/prc/section4/prc463.htm). Individual fixture Clopper–Pearson limits use the binomial law, not a common-p relabeling of this heterogeneous pool. [NIST exact-binomial reference](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbino.htm).

### Cost, coverage and implementation

| Required axis | Whole-GEMV mixture versus uniform L1 |
|---|---|
|Fault coverage|Each invocation keeps its selected profile's code, widths and primitive graph; no stronger local correction|
|Miscorrection/SDC|Existing valid-wrong aliases remain. A mean-quality envelope certifies neither all fixtures nor an SDC bound|
|Retry/return|Select before execution; no retry, no censored DUE, original whole raw tuple fallback|
|Precision/threshold|Same exact integer T=0 and raw1/2/3% cuts; preserve endpoint/zero-norm conventions|
|Storage/compute|Same W16 MiB+R21.5 MiB packed source and g4 core; two plan descriptors/selector metadata; expected normal calls above|
|Complexity|Bind L to invocation/epoch, keep all upper checks, finite queue/ownership and final drain; separate dispatch RNG|

For G=1024, the normal calls are 8,387,584 at L1 and4,193,280 at L2. Source products remain 33,554,432 and numeric ADDs 33,546,240; checkpoint dispatch does not remove them. Actual faulted trajectories and alarm work can differ.

For per-invocation expected service cost D1,D2, the linear expectation is

~~~
D_mix = (1-a)D1 + a D2 + D_selector.
~~~

Expected saving requires a(D1-D2)>D_selector. Repair/feedback work belongs in D, and shared-queue makespan/tails need their actual model. The approximately 0.251658ms reduction in normal service work at an assumed500MHz for a=.03 is not an added-latency measurement. Two simultaneous in-flight profiles need capacity accounting; do not claim free buffering or achieved 500MHz.

**Disposition:** conditionally competitive for an explicitly averaged workload with a normal-service bottleneck. The gain is modest and measurable; a new code is unnecessary to define this experiment. No runtime selector is installed or selected as the final design.

## 4. More aggressive class routing: promising point fit, selection cost matters

The detailed cuts allow a concrete screen. The two layer0 q_proj fixtures lose29 and32 successes when moved from L1 to L2. Other fixtures lose42–88, except fx00's50. Allocating L2 preferentially to that observable module class could be more efficient than global randomization.

**POST-HOC POINT FIT / NOT CERTIFIED.** Route only layer0 q_proj jobs to L2 with probability b. On this fixed ten-pair equal-weight dataset,

~~~
observed success = .9928 - (61/20000)b.
~~~

The point99% cap is b=56/61≈.918033, yielding about 9.18145% expected normal-call saving overall: the routed class has fixed-fixture weight2/10, and the call saving is (2/10)b(1-C2/C1). This is a discovered sensitivity frontier, not a validated runtime policy. The class contains only two captured inputs; actual module/deployment weights and unseen-input behavior are not established.

Selecting among all 2^10 fixture route tables with a simple simultaneous KL/Bonferroni envelope would spend delta=.05/1024 per route. Even baseline L1's KL tail at99%,0.0001546213, exceeds that allowance0.0000488281. That particular broad envelope cannot certify even baseline, illustrating the inferential cost of unrestricted routing. It does not prove that every possible route test fails.

| Required axis | Class routing |
|---|---|
|Fault coverage|Original selected L profile; no code improvement|
|SDC/quality|Targets a class-weighted mean; weak fixtures/accepted-wrong states remain; unseen-input risk unresolved|
|Retry|Independent decision before the whole job; no retry|
|Precision|Unchanged T=0/raw cuts; no gold/norm oracle used in dispatch|
|Overhead|Module identity/route lookup and plan ownership; possible larger point saving, actual repair/latency OPEN|
|Complexity|Freeze observable classifier, target weights and policy family; simultaneous envelope or independent policy validation|

Module identity is available to the caller; a test-only fixture hash is not a demonstrated general deployment feature. More elaborate routing is not justified merely because the same finite sample can be fit.

## 5. Alternative problem formulation: change the statistical unit

Two useful evaluation options address Stress's dependence weakness without changing PIEC.

**A conditional existing-record option:** if the actual ten-outcome vectors at repetition s form IID joint blocks, define Y_s as their mean success indicator. Arbitrary within-block fixture coupling is allowed. For H0:E[Y]≤.99,

~~~
E_test = product_s (Y_s + .01)
~~~

has expectation≤1. Markov's inequality gives the fixed gate E_test≥20 at level .05. A predeclared log score avoids numerical underflow. This is a simple specialization of bounded-mean betting methods, not a new statistical invention. [Waudby-Smith–Ramdas, §4/Propositions2–3](https://rss.org.uk/RSS/media/File-library/Events/Discussion%20meetings/Estimating-means-of-bounded-random-variables-by-betting.pdf).

An eleven-bin histogram of failures per ten-fixture block suffices to calculate it:

| Synthetic arrangement with 144 total failures | log E_test | Gate log20≈2.995732 |
|---|---:|---|
|144 blocks have one failure, 1856 none|4.887076|Pass|
|14 blocks have ten failures, one has four, 1985 none|−45.215272|Fail|

These are deterministic toy arrangements, not the actual histogram. Blocks must follow audited latent-draw ownership. Arbitrary outcome-dependent re-pairing can fabricate the favorable score and does not preserve block independence. Per-fixture IID and distinct seed labels alone are insufficient. Freeze score/L/error budget or account selection; this is not a tool for rescuing a chosen headline.

**A prospective alternative:** independently sample a uniform fixture ID and an independent fault draw for every trial. The success indicator is then IID Bernoulli for the equal mixture, allowing a predeclared exact-binomial analysis. The same nominal 20,000 GEMVs have random fixture quotas; they no longer guarantee 2000 observations per fixture, and loading/order costs may change. Independent fixture draws alone cannot cure shared latent faults.

For both options, fault coverage, SDC, retry, T=0 and numerical thresholds are unchanged. Storage/compute changes concern block IDs/histograms or input scheduling; nominal simulation count is not reduced. They certify the stated fixed-support mean, not model accuracy, every fixture or new prompts. No new run or actual block-score certificate is produced here.

## 6. Decision and one next task

Retain L1 as the strong observed ten-pair mean candidate and retain the confirmed evaluation family. Keep the **a=.03 whole-invocation mixture** as a conditional normal-service competitor. Class routing and block-aware inference remain scoped alternatives with explicit validation gates. No code, runtime policy, queue or canonical status is changed.

The smallest next task is **one read-only completed-record cost/claim frontier audit**: bind actual repetition/seed ownership and frozen endpoint family, join existing quality/typed outcome/repair-inclusive cost data, and price uniform L1 versus a small whole-job mixture. If the relevant cost or joint records are unavailable, leave that cell OPEN. Use the audited target and simultaneous envelope; broader policy selection requires accounted coverage or independently frozen validation. Do not launch extra 2000 trials merely to repeat the count calculation.

The targeted checks here complete the fixture-cut and planned-key portions of Explore/Stress's proposed audit. They do not reconstruct missing causal node traces, prove pseudorandom independence, identify multiplier-origin failures or establish native/model quality.

## 7. Reproducibility and read receipt

Required context/core/workflow were freshly fetched and matched prior complete reads. CURRENT's latest completed L1/L2/PIM publications were reconciled; all added text was read. Both tonight's reports were read fully. Direct CURRENT-linked reads: final local publication, L1/L2 README, confirmed baseline and focus/quality plan.

Targeted exceptions: the publication's cuts/report/source-hash/configuration/job-audit/start-verification records, the narrow seed recipe and native seed-passing dependencies. Their reason was the new dependence/fixture ambiguity identified by Stress. Directory metadata was scoped to those two known folders. No raw array/vector, compressed seed manifest, PIM subtree, live process or server was opened.

| Input | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|dd34d4e672158f1bde8d764394dcfd7f98b94ff2|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|Tonight Explore|3d84fcf482fb38c77b8f7f91a5e3622235091d8b|
|Tonight Stress|a34ea02c939d113f7b981487ff28f4f6837d87f9|
|Local publication README|bb980978aa9273a76bd68ab1fae0ac600f588e16|
|L1/L2 README|ada358c74b6199e9d9974ff9aee4cb22ae68c163|
|Confirmed baseline|eec82d958a24e8657cc14808471ab1b536754822|
|Focus handoff|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|Quality plan|b91b4c0e561dcb126a9faf518a4f1608da84d10f|
|Targeted cuts|9a69d7d8e668745223d28f35beee706c20bed68d|
|Targeted report|b30cfaede804091839525687410b204dcb84e786|
|Targeted source hashes|9e255832561df60589ef797dcc1387e585d65a72|
|Targeted config snapshot|678eff2aff41d799effa4f3a4b86191eea650c3d|
|Targeted job audit|7a49541177573b42a67cc4024dff693f9544d1c8|
|Targeted start verification|7a3691b214aa772fb9d98c1453dea8e00af46192|
|campaign.py|08e561342f65756e9d99492cafe5fff0772124d0|
|native kernel.cpp|10d6a72a34ba52581e0a17f3cfb31353bd911907|
|hierarchy.hpp|6407cad1ea9a6c59ffbf26ffb5118a5e0e51e43c|
|run.inc|ec4f2bb8a618b6d04fe9d797625107f942d3482d|
|wx.hpp dependency|32d833a3b8d20e95c9b7df48764118db879e6819|
|core.hpp dependency|c0d1e418d1e37a221490e1f4927277e50bb256ca|

New deterministic calculations extracted all relevant fixture cuts/exact counts, regenerated 40,000 planned role seeds, matched six source SHA256 values, inverted KL envelopes and checked mixture/routing/call/score arithmetic. Hash implementation was checked against the known abc test vector. Independent reviewers checked selection scope, whole-invocation requirements, block assumptions and counterexamples. These are not new statistical samples or a full raw-result re-audit.

Only this dated Alternative Search report is added to main. RESEARCH_CONTEXT, core, CURRENT, scientific sources, completed evidence, running work, queues and scheduler remain unchanged.
