# Stress / Falsify — extra product checks can fail with zero DUE

- Date: 2026-11-06, Asia/Seoul; heartbeat2026-11-05T17:58:31.610Z.
- Status: STRESS / CONDITIONAL BOUND SURVIVES / CHECKPOINT MONOTONICITY FAILS AT TUPLE LEVEL.
- Read branch: main at `ed211f2b5684abf56f5d83e7848d44fcba2b4cef`.
- Target: [tonight’s Explore](2026-11-06_01_explore_completed_product_checkpoint_limit.md), particularly the first-wrong-publication bound and the interpretation of L1/L2.
- Work: scoped published-source reading and small deterministic integer/probability controls. No new fault MC, server/native/GPU execution, live progress query, source modification or scheduler action.
- Publication authority: this heartbeat explicitly requests this dated report on main. D35’s general approval policy is not extended to other files or tasks.

## 1. Verdict

**No counterexample was found inside Explore’s stated independent-role, fixed-graph, exact-publication premises.** Its first-wrong-commit sufficient bound and exposure-score arithmetic survive. The proof does not require independent checkpoints.

The strongest new stress result is a simpler failure control than Explore’s DUE continuation: **extra child checks can make a healthy parent publish a wrong valid codeword even when every decoder response is CORRECTED or PASS and DUE count is zero.** A legal nonzero INT8 fixture gives exact output20 with the coarse check and21 with the finer checks, hence5% error and failure of all1/2/3% cuts.

This refutes a universal tuple-level rule that more checkpoints improve quality, or that zero DUE plus successful correction actions establishes exactness. It does not establish a native MAJ realization, occurrence probability, statistical L1/L2 ranking or a failure inside DEC’s two-symbol radius. Explore already rejects universal monotonicity; this stronger control supports its qualified conclusion.

The decisive surviving evidence gap is the connection between **actual per-role fault opportunities, symbol propagation, committed state and final quality**. A positive product exposure is not a numerical failure floor. A conservative score above budget is not proof of failure. Root error/decoder totals cannot assign a multiplier-origin cause.

## 2. Latest state and scope

[CURRENT](../CURRENT.md), context v0.23 and the [publication README](../../30_experiments/publication/2026-11-05_execution_update/README.md) supersede older NOT_STARTED/RUNNING text:

| Published snapshot, Nov5 19:24 KST | Meaning |
|---|---|
| Real OPT DEC g4/L4,L8,L12 DONE60000 | Ten preselected fixed W/x pairs×3L×2000 fresh-fault repetitions |
| Random DEC DONE24000 | Twelve cells×fresh2000;12 benchmarks separate |
| Random SEC DONE8000 | Four cells×fresh2000;four benchmarks separate |
| New real/random g4/L1,L2 RUNNING11312/44000 | Intermediate published snapshot, not a final result |
| gem5 controls/smoke complete; native_full RUNNING | MC completion and native completion remain separate |

Detailed completed cut tables and comparisons are published beneath that README. They are not directly linked as individual bodies from CURRENT and were not opened recursively under this task’s read restriction. **Results exist; their cut counts were not independently read here.** Therefore this pass supplies no new measured winner, rejection or99% certification from the completion labels.

The [L1/L2 contract](../../30_experiments/2026-11-05_dec_g4_L1_L2_random_real/README.md) specifies40000 real attempts on the same ten pairs plus4000 fresh-random attempts. Its internal eleven cohorts mean ten fixed pairs plus one random population, not eleven fixed real matrices. M0/M1/P0 and different L values are paired outputs, not extra independent trials.

The current PuD scientific boundary remains4096² signed INT8, DEC g4/t2/r4, healthy exact host R=KW, full products/all reduction in PuD, first-L and every upper/root check, exact T=0, healthy external correction/feedback, no retry and whole original raw DATA+CHECK on DUE/fit rejection. Primary p1.7e-6 is an IID logical MAJ-output proxy. Physical transport/service remains costed even when healthy.

The new PIM H0/H1, persistent-lane and soft/cell requests retain their own units and proposed scope. Current context explicitly preserves the PuD nightly focus. This report does not import that mixed-fault target into the following certificate or change either running campaign.

## 3. The strongest sufficient bound survives

Let A_vi indicate at least one fresh fault in role i at node v, with fixed faultable count U_vi. Define

~~~text
B_v = {at least three of the eight fresh roles are exposed}.
~~~

If every B_v is false, topological induction makes every publication exact: sources/exact children enter a node; at most two role coordinates can become wrong; the qualified exact DEC decoder repairs them; full coherent publication supplies exact inputs to the next node. Thus pointwise,

~~~text
{root wrong} subset {some wrong publication} subset union_v B_v.
~~~

This proof avoids a conditioning trap. Earlier correction success can correlate events at different checkpoints, but **the union bound needs no checkpoint independence**. It is enough to bound each unconditional B_v under the fixed graph. Cross-node independence is not a new prerequisite.

Within a node, disjoint independent role exposures give

~~~text
q_vi = 1-(1-p)^U_vi
T3_v = P(PoissonBin(q_v1,...,q_v8) >= 3)

P(root wrong) <= sum_v T3_v
             <= sum_v e3(q_v)
             <= p^3 sum_v e3(U_v).
~~~

Role exposure is an upper surrogate for numeric corruption; masking/cancellation can make the true support smaller. The conditional proof requires correct clean arithmetic/fit, role confinement, exact decoder arithmetic, coherent feedback, no alias/drop and completion/drain. It does not certify finite-resource liveness or latency by itself.

For counts(A,A,A,A,B,C,C,C), independent expansion reproduces

~~~text
e3(U) = 4A^3 + 6A^2B + 18A^2C + 12ABC
        + 12AC^2 + 3BC^2 + C^3.
~~~

At p1.7e-6, the budget0.01/p³≈2.0354162426e15 reproduces. Independent capped-DP and256-pattern enumeration agree; for eight q=.001, T3=5.579033572012e-8. The zero panel, deterministic three-exposure panel and a heterogeneous eight-q panel also agree. These are arithmetic controls, not measured role probabilities.

If all premises and return/completion hold, a score meeting budget certifies at least99% **exact** success and therefore the numeric target under the declared zero-reference rule. A larger score merely fails to certify. It is not a lower bound on failure, a DUE estimate or a ranking of actual success probabilities.

A useful positive boundary follows: if the same fixed U/graph/widths and correctness premises hold uniformly for every legal W/x, the resulting bound is pointwise operand-uniform. Such a certificate could cover actual operands too. Copying an empirical uniform-input success rate is a different argument; no measured U table/budget certificate was established by the permitted readings here.

## 4. Stronger counterexample: extra checks, no DUE, wrong root

### 4.1 Matrix and received tuples

Use the actual compact-g4 matrix in the [VSC contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md):

~~~text
K = [ 1 -1 -1 -1
      1  2 -2  1
      3 -2  1  2
      2  2 -3 -1 ],    H=[K|-I4].
~~~

The code has every four H columns independent; the70 determinant checks reproduce nonzero values with absolute range1..26.

Write E(d)=(d,Kd), with scalar d occupying DATA0 and the other three DATA coordinates zero. Take two complete-product gold tuples E(0) and E(20). Supply the following received tuples, in(DATA0..3;CHECK0..3) order:

~~~text
raw A = (1,0,0,0; 0,0,3,2)
gold A = E(0)
A has three erroneous symbols

raw B = (20,0,0,0; 20,20,60,38)
gold B = E(20) = (20,0,0,0; 20,20,60,40)
B has one erroneous CHECK symbol.
~~~

All values fit even the first-product formats DATA16×4,CHECK18/19/19/19. No overflow, clipping, partial commit, threshold tolerance or control fault is used.

A legal4096² INT8 fixture is x0=x1=1, all other x=0; W at(output0,k1)=20 and every other W entry zero. The intended final vector has one coordinate20 and norm20. The displayed raw tuples are specified corruption states of its first two products. Other products and upper arithmetic are healthy.

### 4.2 Coarse first check after the sum

Skip the two child checks and perform the healthy ADD:

~~~text
raw A + raw B
  = (21,0,0,0; 20,20,63,40)

syndrome = (1,1,0,2).
~~~

The unique at-most-two-symbol error estimate is

~~~text
DATA0 error = +1
CHECK2 error = +3.
~~~

Subtracting it gives E(20), the exact intended result. The opposite CHECK3 residuals canceled before the check; the remaining two wrong coordinates are inside DEC radius.

### 4.3 Finer child checks first

At A:

~~~text
syndrome A = (1,1,0,0)
estimated errors: CHECK0=-1, CHECK1=-1

published A = (1,0,0,0; 1,1,3,2) = E(1).
~~~

The decoder CORRECTED A into a wrong valid codeword. This is outside-radius ambiguity: its actual initial support was three, not two.

At B:

~~~text
syndrome B = (0,0,0,2)
estimated error: CHECK3=-2

published B = E(20), exact.
~~~

The healthy parent now adds E(1)+E(20)=E(21), obtains zero syndrome and PASSes. Every later healthy addition of a zero sibling preserves this wrong valid codeword.

| Policy on the same received child states | Child responses | Parent response | Final DATA0 | DUE |
|---|---|---|---:|---:|
| Coarse first check | No child checks | CORRECTED |20, exact |0 |
| Extra child checks | CORRECTED,CORRECTED |PASS |21, wrong |0 |

The fine result’s relative L2 is1/20=5%. Exact comparisons10000>j²×400 for j1,2,3 confirm failure at all three cuts. The coarse result has zero error.

This control also shows why “CORRECTED count,” “DUE count” and “true restoration” must remain different metrics. More successful-looking actions and no DUE do not establish exactness.

### 4.4 Classification and limit

Root and independent exact single/pair support solvers verified all four syndromes/candidates; tiny fields make fit guards irrelevant. The construction extends Explore’s nonmonotonic witness by removing DUE from the continuation and using nonzero gold.

It is a **logical received-state coupling**. No actual µProgram/site/bit sequence was constructed, no minimum MAJ-fault count was proved, and no probability was assigned. It therefore does not establish an IID failure floor or actual L1/L2 ordering. The finer policy’s first bad child has three corrupted roles, so it is already outside the sufficient event in §3 and does not refute that bound.

The coarse leaf also has three exposed roles before cancellation, although its final raw support is two. The exposure bound can decline to certify that event while actual correction succeeds. That is exactly the conservatism Explore warns about.

## 5. Attempts to break the assumptions

### 5.1 Shared fanout: marginal p is not role independence

As a boundary control, let one shared Bernoulli trigger Z with probability p create raw A’s three-role error. Each of DATA0,CHECK2,CHECK3 then has exposure probability p, but all are driven by the same trigger. The actual three-role exposure probability is p, whereas treating those events as independent gives p³.

At p1.7e-6, those are1.7e-6 versus4.913e-18. The ratio is about3.46e11. The correct triple union term is the **joint** probability, not the product of marginals.

This deliberately violates the disjoint independent-cone premise. It is not evidence of such a shared fault in the current producer and does not calibrate a physical rate. Healthy shared x alone does not create this correlation. A real shared faultable scratch/operation or persistent owner needs its own footprint and joint model; a scalar p cannot supply that proof.

### 5.2 Fault-selected observed U is not a fixed opportunity count

A separate control tests plugging a post-fault operation count into q(U). Suppose a role stops after its first operation if that operation flips, otherwise executes a second independent opportunity.

~~~text
U_observed=1 iff the first opportunity flips
U_observed=2 otherwise

P(any flip) = 2p-p²
E[1-(1-p)^U_observed] = 2p-2p²+p³.
~~~

The plug-in expression is smaller by p²(1-p). At illustrative p=.1 it gives .181 instead of .19.

This does not describe the current fixed graph. It shows why a future shortcut using fault-selected counts would be invalid. Predetermined counts conditional on healthy input/width can be analyzed in that condition and then averaged appropriately. Counts selected by the same fresh fault draws require a valid conditional/stopping argument or a safe bound.

### 5.3 Materialization and finite resources

The certificate is about the published physical tuple, not an unmaterialized host candidate. It requires the true clean result to fit and the implemented role/extension/projection/decoder/publication contract to match. A one-role fault must not fan out into several output coordinates through a shared path.

It does not require proving that every arbitrary raw-DUE state is a strict-integer codeword: under the sufficient event, previous children are exact and <=2 erroneous role coordinates are repaired. Pure per-field projection preserving fitting clean coordinates cannot enlarge that support. The separate L12 beyond-radius width issue remains important for actual quality outside the certificate.

Likewise, correct arithmetic on a root that never returns is not unconditional return-and-quality success. Explore explicitly assumes capacity/progress/full drain; its probability calculation does not replace a finite Q16/lifetime/ACK audit. No present liveness defect was inferred from the allowed summaries.

These boundary controls identify what must be true to use the theorem. None is an inside-premise counterexample or a new adopted fault target.

## 6. L1 leaves exposure; it does not prove a failure floor

The first-check/ADD counts reproduce:

| L | First leaves/group | Internal inter-product ADDs/role | Checked upper ADDs/role | Checks/GEMV |
|---:|---:|---:|---:|---:|
|1|4096|0|4095|8387584|
|2|2048|2048|2047|4193280|
|4|1024|3072|1023|2096128|
|8|512|3584|511|1047552|
|12|342|3754|341|699392|

All total N−1 numeric ADDs/role remain. L1 removes inter-product ADDs before the first check; it leaves the internal complete-product cone and checked upper ADDs. It does not move their computation outside PuD.

The simplified homogeneous-role score ratios reproduce:

| L | Eta0 | Eta1/4 |
|---:|---:|---:|
|1|1|1|
|2|4|5.61540195|
|4|16|26.38471073|
|8|64|114.07734780|
|12|143.875|263.07730648|

These are ratios of a sufficient exposure score, not measured failure or speed ratios. Actual signed8/10/11×8 product counts, wider CHECK paths and level-specific ADD counts were not read from a frozen producer here. Unsigned mul8 coefficients cannot fill those fields.

To turn residual product exposure into a positive final failure bound requires a reachable injected event, its probability under the declared model, actual decoder/fit publication, subsequent continuation and a final quality violation. This pass’s tuple controls do not provide the MAJ reachability/probability link. Nor can a final L1 failure be labeled multiplier-origin solely because the first check follows a product: fresh upper ADD, inherited state and miscorrection remain possible origins.

An upper bound decreasing with L does not order the true failure probabilities. A bound above .01 does not refute99%; a positive q or triple-exposure probability does not establish a numeric failure floor. Explore’s distinction survives.

## 7. Evidence and comparison traps

The permitted publications support completion and comparison contracts, not the unread cut counts. Preserve these distinctions:

- The60000 real attempts are conditional repetitions of ten preselected pairs. They are not the full six-weight/1000-step bank or60000 independent prompts.
- A mixture can conceal a weak fixture: nine fixtures at100% and one at95% have99.5% mean success. That does not certify every fixture at99%. This is an illustration, not observed data.
- New real L1/L2 reuse the prior actual-pair fault-seed namespace. New random L1/L2 are paired with each other but unpaired with the earlier random L4/L8 cohort.
- Same seed permits an intended statistical pairing across runs; it does not by itself prove identical common-site flips after RNG consumption, graph or feedback changes.
- M0/M1/P0 are one attempt’s outputs. Reproducing the same namespace creates no independent new sample.
- Mean relative L2, mean NMSE, sum(E)/sum(Q), exact rate and per-cut tail success are different statistics. Small means cannot certify99% tail quality.
- Endpoint/model quality, native timing, physical BER and generic RTL remain separate from raw integer MC.

For audited identical baseline e0 and innovations d1,d2, the identity

~~~text
||e0+d1||²-||e0+d2||²
 = ||d1||²-||d2||² + 2<e0,d1-d2>
~~~

is exact and can quantify the final paired energy difference. It does not locate a first bad product or establish that a particular physical phase caused it. The L1/L2 README distinguishes literal full-node small controls from the main run’s root/counter audits; final vectors cannot supply missing causal events.

## 8. Decision consequence and one smallest next task

Keep the user’s g4/L4,L8,L12 family and the already authorized separate L1/L2 comparison. This pass neither launches nor waits on that execution, and it does not select a winner from RUNNING counts or unread published tables.

Retain Explore’s one next task: **after the L1/L2 completion material is published, make a read-only saved-root paired decision table**. For each of the ten real fixtures and the separate fresh-random cohort, bind source/input/seed/receipt identity, absolute per-cut n/pass/one-sided confidence bounds, L1-only/L2-only discordants, baseline equality and innovation/cross terms. Keep unpaired historical random comparisons labeled.

If the already preserved full-node controls contain a matching received-state path, use them to distinguish actual restoration from wrong CORRECTED/PASS and to test the zero-DUE control in §4. Otherwise first-escape/multiplier-origin frequency stays UNIDENTIFIABLE; do not invent a causal trace from final norms.

Use actual quality support before comparing added GEMV makespan, repair/feedback work and compatible circuit cost. Passing the conservative exposure certificate is optional evidence, not a new prerequisite for valid MC reporting. No new experiment, extra sample, code feature, canonical promotion, queue entry or scheduler change is introduced.

## 9. Read receipt and reproducibility

Required context/core/CURRENT/workflow were freshly fetched on pinned main. All changed sections were reconciled against the preceding complete reads; unchanged historical content was retained. Latest context v0.23/D32–D36 preserves PuD focus. D35 permits the current explicit report-upload request without a redundant question.

Additional reads were only directly CURRENT-linked publication README, L1/L2 README, completed DEC/SEC READMEs, baseline, original CS-1 config, native VSC task and family decision. The last four are unchanged from their previously read pinned blobs. Publication’s nested reports/CSVs/raw/receipts, live manifests/processes, unlinked source, external operand arrays and PIM subtrees were not opened. Measured results were not silently reclassified as absent merely because their tables lie outside this read scope.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | db7e261514084eb0d89a3dbc297590865038eb3a |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| Tonight’s Explore | a9618422acf99421ea5ad87d512f34ff30810ae0 |
| Publication README | 42e787151ceb6da5990a34020f19c4ef3a2a0561 |
| L1/L2 README | 1e74473ac38f79993005b1ffdb2101eb10a287bb |
| Completed DEC README | a1f37b0107809bc938a9916bdf784a3a098e6a98 |
| Completed SEC README | d2875cbda3b67a95b22fb032173739007027575a |
| Confirmed baseline | eec82d958a24e8657cc14808471ab1b536754822 |
| Original CS-1 config | c97c5525cba7ecfb14f3cf76deb81b91798866dd |
| Native VSC task | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| Family decision | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |

New deterministic calculations independently checked the exact decoder candidates and all declared field fits, nonzero5% quality violation, original Explore witness, DP/enumeration panels, score coefficients/budget/ratios and denominator examples. Independent reviewers agree on the proof and stronger zero-DUE control. These calculations are not statistical fault samples, native/source tests or a re-audit of exported raw arrays. The mathematical counterexample and probability audit required no new external literature claim.

Only this dated report is added to main. Context/core, CURRENT, scientific sources, completed evidence, running experiments, queues and canonical statuses remain unchanged.
