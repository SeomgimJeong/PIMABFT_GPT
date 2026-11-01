# Explore — does DEC fill the reliability/cost gap between SEC and TEC?

- Date: 2026-11-02, Asia/Seoul. Trigger: 2026-11-01T15:56:52.981Z.
- Status: EXPLORE / DERIVED ANALYSIS. No proposal is promoted to CONFIRMED.
- Source: SeomgimJeong/PIMABFT_GPT, main at a97e9e44fa2e78bebff97d10ed42ad1cc5d4ace6.
- **Primary question:** At fixed p=1.7e-6, can fully-PUM DEC satisfy 99% final1/2/3%-quality at lower latency and circuit cost than TEC, after accounting for its extra checker exposure, arithmetic widths and stateful feedback?
- This pass performs scoped reads and deterministic mathematics only. It does not alter, poll, restart or extend the running campaign, generate new fault samples, synthesize a new circuit or change scheduling.

## 1. Finding and current decision

**DERIVED:** DEC is a credible candidate, but its place between SEC and TEC is a hypothesis rather than an interpolation. Its extra correction radius is mathematically meaningful when both data and check symbols are faulty. Its added check computation also changes fault exposure, storage, word widths and solve work. A higher correction strength therefore does not by itself order whole-GEMV numerical quality, latency or area.

The declared small-g DEC matrices provide a concrete intermediate storage/tuple size. For g8, the catalogue has root tuples of288bits SEC,356bits DEC and422bits TEC. Yet DEC's four source-check words are each13bits, compared with SEC's11/13bits; “two extra checks” understates the change from SEC. DEC and TEC at compact g8 share the same maximum13-bit source/33-bit root check width; DEC's potential advantage is fewer fields and simpler solving, rather than a smaller maximum word. At large g, the positive-moment DEC source/check/solver widths grow substantially.

**New arithmetic result:** for the declared positive-moment DEC variants at g16/32/64, a conservative arbitrary-received-word reference analysis needs up to70/80/90 signed bits for a divided-candidate full-syndrome recheck. These bounds fit signed128; they do not fit signed64. This is a reference-algorithm bound, not verification of the production implementation.

**PROPOSED decision rule:** keep the already requested g4/L2 and g8/L1,L2 comparisons. Admit a DEC operating point only from its own qualified matrix/producer and fresh fixed-n quality evidence, then compare its actual resource-matched latency and circuit implementation. Do not infer DEC cost from the midpoint of SEC/TEC cells or import the old external-segment DEC result. No change to the frozen running plan follows from this report.

## 2. Current scope and execution boundary

**SOURCE-BACKED:** [RESEARCH_CONTEXT v0.19](../../RESEARCH_CONTEXT.md), the three core files and [CURRENT](../CURRENT.md) now record D30:

- Only p=1.7e-6 is used for the new primary experiment. It is a homogeneous IID MAJ3 bit-output proxy derived from the approximate CS-1 GEMV graph geometric mean, not measured or guaranteed physical MIMDRAM reliability.
- M=N=4096, fresh joint uniform signed INT8 W/x; completed products and the entire balanced growing-width reduction remain in PUM. First check after L terms; every upper merge and root is also checked. No bitplane verification.
- SEC/DEC/TEC; g2 is a reference, g4/8/16/32/64 are primary candidates, g1 excluded. L spans powers of two1..4096. Large-g TEC remains unavailable without a qualified decoder.
- T=0, healthy separate verifier/corrector and feedback transport, no retry/clipping/gold replacement. DUE or an unmaterializable patch retains the **entire original raw DATA+CHECK tuple**. Accepted feedback is an atomic complete tuple.
- Quality means P(final relative L2 <=1/2/3%) >=99%; cost priorities are added GEMV latency, actual correction/feedback work and circuit size.

The [new README](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md) and CURRENT say that EXP-20261101-01 started one frozen6h launch at2026-11-01 23:51:04KST, source b5868c0, deadline2026-11-02 05:51:04KST, at most16 single-thread workers. The README reports initial DEC precision/small-input/control/collection validation passed and the official4K gate being executed. This pass reads that published status, not the process.

Canonical context, [VSC_TASK](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md), [config](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) and the planning catalogue retain historical prelaunch/pending/NOT_RUN labels. Their planning state does not overturn the latest execution notice; conversely the notice does not prove completed noisy quality, all remaining gates, RTL or heldout batches. No fresh DEC quality result is claimed here.

The directly linked [catalogue](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/search_catalogue.csv) contains234 declared cells:78 SEC,78 DEC and78 TEC;39 large-g TEC cells are conditional unavailable. It has93 coarse requests,102 adaptive-pool cells and39 conditional cells, all with historical NOT_RUN sampling labels. These are requests, not234 measurements. The frozen run may retain a different user-added DEC variant; verify actual code/matrix hashes before binding its measurements to this catalogue.

## 3. What the completed partial evidence says at the selected p

**SOURCE-BACKED:** EXP31-03 is PARTIAL_WITH_PRESERVED_RESULTS, with independent saved-evidence audit PASS:1,325 physical attempts/3,975 paired outputs, zero heldout attempts, Stage0 replay3/16. A timing-screen MemoryError ended its original controller. Later bounded raw-only processing produced5,300 MODEL timing records and six generic RTL variants without new MC or extending the original deadline. Audit coverage is preserved, not upgraded into a completed quality campaign. [Analysis](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md), [machine summary](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json).

Only p1.7e-6 refinement rows are used in this comparison; historical other-p records are preserved separately:

| Full-PUM g8 point, n64 | P0 success at1/2/3% | Mean MODEL ms | P0−M0 ms, derived | Mean CORRECTED | Mean DUE |
|---|---|---:|---:|---:|---:|
| SEC L1 | 63 /63 /64 | 113.079547 | 35.981509 | 11,306.266 | 216.969 |
| SEC L2 | 60 /61 /62 | 112.817363 | 35.719325 | 11,255.234 | 466.031 |
| TEC L1 | 64 /64 /64 | 190.325989 | 113.227951 | 17,906.000 | 0.000 |
| DEC | Not measured in this predecessor | OPEN | OPEN | OPEN | OPEN |

M0's common MODEL mean is77.098038ms at nominal500MHz; M0/M1 in each displayed refinement configuration have0/64 at all three quality cuts. Times are functional finite-resource MODEL results, not measured native MIMDRAM timing or an achieved500MHz circuit. Differences above use the machine summary's unrounded means.

One-sided95% quality lower bounds are0.9280102451 for63/64,0.8626601192 for60/64 and0.9542702977 even for64/64. Thus none establishes99%. SEC L1 remains unresolved against99% at1% by its upper bound0.9991988634; SEC L2's1% upper0.9783717686 is below99% at that pointwise exploratory analysis. Neither fact proves a universal SEC limitation or DEC superiority.

L1→L2 halves normal check count approximately, but changes the MODEL mean by only0.262184ms, about0.232% of SEC L1's mean. Mean CORRECTED changes by only51.031, about0.451%, while mean DUE more than doubles. Fewer checks are not proportional latency or repair savings.

The predecessor's actual **generic** pipelined-normal/shared-alarm synthesis counts are:

| g | SEC generic1-bit cells | TEC generic1-bit cells | DEC |
|---:|---:|---:|---|
| 4 | 64,082 | 242,656 | unmeasured |
| 8 | 96,962 | 358,513 | unmeasured |

These include queues/readiness/normal/alarm/commit control in the reported variants. They exclude a PDK-area claim, native interface/array area and frequency closure. A DEC cell count must be synthesized under the matching widths/resources; it is not the arithmetic average of these columns. The historical [continuation proposal](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md) is unlaunched and does not override D30's new single-p/frozen-run contract.

## 4. What DEC actually guarantees

### 4.1 Mixed data/check errors require the complete H matrix

**DERIVED:** Let K be4×g and H=[K|-I4]. If every set of at most four columns of H is independent over exact rationals, no two distinct integer errors of weight<=2 can share a syndrome. Their difference would be a nonzero kernel vector supported on at most four coordinates. This covers data-only, check-only and mixed errors; four checksum equations alone are not the proof.

For systematic H, this is equivalent to all square minors of K of sizes1..min(4,g) being nonzero. Identity columns reduce the relevant augmented determinant to the remaining K minor. The source's exact minor preflight concerns this structural property; actual integer division, candidate selection, recheck and complete feedback remain separate gates.

Classical bounded-distance decoding uniquely recovers within 2t<d; outside the guaranteed radius, failure and incorrect decoding remain possible. Its weight applies to the complete codeword, including checks. Our H-column argument transfers that uniqueness condition to the stated exact integer code; it does not transfer a physical channel model. [Forney1965, §2.1 equation11 and §3.2, primary PDF](https://ntrs.nasa.gov/api/citations/19660011586/downloads/19660011586.pdf?attachment=true).

### 4.2 Why the declared large-g moment DEC is structurally valid

For g16/32/64 the declared variant uses K[a,i]=i^a for a=0,1,2,3 and positive distinct nodes i=1..g. For nodes a<b<c<d:

- Every1×1 entry is positive.
- A2×2 minor with exponents p<q is a^p b^p(b^(q-p)−a^(q-p))>0.
- Each3×3 minor is the positive Vandermonde product times one of1, a+b+c, ab+ac+bc, abc, according to its selected exponent rows.
- The4×4 minor is the positive Vandermonde product.

Thus every required minor is nonzero for every declared positive g, not merely tested random supports. This proves the declared mathematical DEC property; it does not certify the executable or its arithmetic bounds.

Small g2/4/8 instead uses the declared compact TEC matrix's first four rows. If the verified parent has all required square minors nonzero, any such row subset inherits them. It must still match the actual frozen matrix hash. “DEC” is not a sufficient identity for pooling variants.

A two-support solver must find a nonsingular pivot minor, require an integral candidate, recheck **all four** syndrome equations and validate the returned format. Repeated supports containing a zero component can encode the same one-error candidate; deduplicate correction vectors rather than count them as competing solutions. Above two wrong symbols, DUE, miscorrection and zero-syndrome wrong acceptance are all possible; do not label every radius excess DUE.

## 5. New reference bounds for the large-g DEC integer path

The catalogue declares DATA root words28bits and the following CHECK root words for positive-moment DEC. These are format data, not actual faulty-word histograms.

For arbitrary signed received words, put B=g³, and let b_a be checker width. A conservative syndrome magnitude guard is

$$
S_a=2^{27}\sum_{i=1}^{g}i^a+2^{b_a-1},\qquad S=\max_aS_a.
$$

Every H entry has magnitude<=B, including the identity columns. For a two-error support using a nonsingular2×2 pivot:

$$
|\Delta|\le2B^2,\quad |N_j|\le2BS,\quad
|\hat e_j|\le2BS
$$

when Delta is a nonzero integer and exact divisibility is enforced. With R_max the largest received-word magnitude guard, a patch needs magnitude<=R_max+2BS. A recheck after division needs

$$
|s_a-\sum_jH_{aj}\hat e_j|\le S+2B(2BS).
$$

These are deliberately loose universal guards for this particular reference sequence, not tight output ranges.

| g | Root check widths | Max syndrome signed bits | Pivot determinant bits | Numerator bits | Patch bits | Divided-candidate recheck bits |
|---:|---|---:|---:|---:|---:|---:|
| 16 | 32,36,39,43 | 44 | 27 | 57 | 57 | 70 |
| 32 | 33,38,42,47 | 48 | 33 | 64 | 64 | 80 |
| 64 | 34,40,45,51 | 52 | 39 | 71 | 71 | 90 |

The maximum S values are6,880,537,608,192;107,786,499,260,416;1,706,579,485,261,824 respectively. BigInt calculations produced the table; signed-bit guards include the sign.

**Implication:** “root fits64bits” does not justify computing the solver in64bits. Even the loose recheck bound at g16 exceeds it. Signed128 covers these reference intermediates, but casts/operations must use the wider type **before** multiplication. A fraction-free recheck based on Delta*s has a different bound: a loose6B²S residual guard needs71/81/91bits for the same three g values, still within128. Other algorithms, normal equations or code variants require their own analysis.

This pass did not open unlinked production code or receipts, so it neither certifies a signed128 implementation nor reports an overflow bug. The README's published validation notice and the independent mathematical guard are different evidence. An unmaterializable candidate must return the original raw tuple; that policy does not make overflowing tentative arithmetic safe.

## 6. Added correction radius versus added fault exposure

**DERIVED sensitivity model, not a numerical success forecast:** suppose independent role j has q_j probability of at least one local fault opportunity firing, and pessimistically count every exposed role as corrupted. For a fresh clean-input tuple,

$$
P(Q>t)=e_{t+1}(q_1,\ldots,q_{g+2t})+
O(\|q\|^{t+2}),
$$

where e_k is the elementary symmetric polynomial of degree k. If q_j=U_j p+O(p²), the leading term is e_{t+1}(U)p^(t+1): degree2 for SEC,3 for DEC and4 for TEC.

DEC therefore removes the leading two-role excess class in this conditional model. But U_j and the number of roles change with code, coefficient widths, g,L and the microprogram. SEC→DEC is not merely replacing t in the same probability distribution. Actual propagation/masking can differ from the pessimistic exposure law, and correlated roles invalidate the independent-role expansion.

For the small declared DEC/TEC prefix variants, common source roles may initially be coupled only after their actual code/fault-site identities match. SEC generally has a different matrix; the g8 catalogue widths already show that difference. Once P0 policies make different correction decisions, upper nodes consume different data/check operands. One cannot replay the rest of a TEC state path as a genuine DEC producer by merely ignoring two checks.

All upper checks/root stay present as L grows. L=4096 is the extreme first-check-at-root comparison, not an assumed good point. Correctable fresh merge errors can be removed around an already wrong valid child baseline; no strength's same-code check authenticates the intended W*x outside its guaranteed-radius induction. Raw-DUE inheritance can cancel or be masked. Consequently the expansion above is not a whole-tree E2 curve and supplies no monotonic quality rule in t,g or L.

The target still uses the actual final DATA vector e:10000||e||²<=||Wx||² at1%,2500||e||²<=||Wx||² at2%, and10000||e||²<=9||Wx||² at3%. At zero reference require zero residual. Correction counts, Q>t and signed means across outputs cannot replace these tests.

## 7. A concrete structural comparison from the linked catalogue

The following are **SOURCE DECLARATIONS plus DERIVED sums**, not runtime measurements or a claim that the live run uses every catalogue variant. Original8-bit W storage is excluded from “extra R”; the percentage is packed additional checksum source bits divided by8g. Root tuple bits include DATA and checks. Physical rounding, scratch, queues and solver state are additional.

| Code / g | Source checker widths | Extra R versus W | Root tuple bits | Candidate supports up to t |
|---|---|---:|---:|---:|
| SEC /4 | 10,11 | 65.625% | 173 | 6 |
| DEC /4 | 10,11,11,11 | 134.375% | 235 | 36 |
| TEC /4 | 10,11,11,11,11,11 | 203.125% | 297 | 175 |
| SEC /8 | 11,13 | 37.5% | 288 | 10 |
| DEC /8 | 13,13,13,13 | 81.25% | 356 | 78 |
| TEC /8 | 13,13,13,13,13,13 | 121.875% | 422 | 469 |
| DEC /16 | 12,16,19,23 | 54.6875% | 598 | 210 |
| DEC /32 | 13,18,22,27 | 31.25% | 1056 | 666 |
| DEC /64 | 14,20,25,31 | 17.578125% | 1962 | 2346 |

Supports are sum_{k=1}^t binom(g+2t,k), not solve cycles or silicon area. Each support may require pivot selection, exact arithmetic, validation and publication. Large-g TEC is UNAVAILABLE, not zero storage, zero latency or measured failure. g2 remains the declared reference rather than the main optimization target.

For divisible power-of-two geometry, normal checks and path stages are

$$
C=\frac{M}{g}\left(\frac{2N}{L}-1\right),\qquad
d=1+\log_2(N/L).
$$

At4096²,L2, all three strengths at a given g have the same structural check count; their word widths and service demand differ:

| g | C at L2 | Path stages |
|---:|---:|---:|
| 4 | 4,193,280 | 12 |
| 8 | 2,096,640 | 12 |
| 16 | 1,048,320 | 12 |
| 32 | 524,160 | 12 |
| 64 | 262,080 | 12 |

At g8,L1 there are4,193,792 checks and13 path stages; at L4096 there are512 checks and one stage. The common full tree still performs its declared reduction; moving the first check changes when errors are corrected. Lower C does not mean lower MAJ work, fewer repairs or a proportional makespan reduction.

For g8, source-role bits total88/116/142 for SEC/DEC/TEC. DEC adds about31.8% over SEC and TEC adds about22.4% over DEC in that source-bit measure. These are concrete intermediate sizes; they are not intermediate area/latency guarantees. g increases can reduce checker storage percentage while increasing absolute tuple size, solve work and fault exposure.

### 7.1 Compare actual makespans and common circuitry

For matched resources, report T_M0, T_M1 and T_P0 separately. M0 is the unchanged canonical DATA tree, M1 is the declared diagnostic correction-bypass state path with protected computation, and P0 includes actual correction/feedback. Algebraically,

$$
T_{P0}-T_{M0}=(T_{M1}-T_{M0})+(T_{P0}-T_{M1}),
$$

but these are differences of overlapped makespans, not isolated serial stage times that can be added to M0. P0−M1 is unavailable from the displayed predecessor summary and is not inferred from CORRECTED counts. Changed DATA/CHECK fields, full commits, alarm solve work, level widths, finite queues and feedback readiness determine service.

Compare DEC with the same transport/queue/guard/resource accounting as SEC/TEC. Source preparation R=KW is separate: include generation, packing and placement once for a cold W, or explicitly amortize over the chosen number of GEMVs reusing the same W/code-matrix/grouping/format hash lineage. A changed matrix variant requires its own reference/checksum preparation. Keep generic cells, PDK area, clock closure and native PUM timing separate. Hardware parameters remain MODEL/UNAVAILABLE where not measured.

## 8. Paired whole-producer evidence needed for a DEC benefit claim

For each frozen matrix/graph/policy/epsilon, let A_t be its final quality indicator on one jointly paired W/x/fault-seed unit. Then

$$
P(A_{\rm DEC}=1)-P(A_{\rm SEC}=1)
=P(A_{\rm DEC}=1,A_{\rm SEC}=0)
-P(A_{\rm DEC}=0,A_{\rm SEC}=1).
$$

Both benefit and regression cells matter. Coupling reduces comparison noise when semantic site identities match; it does not make counterfactual producers one state trajectory, prove identical data faults after feedback, or turn three policy outputs into independent draws.

The existing SEC L1/L2 marginals provide a useful caution, without reading unlinked raw rows. At1%,63/64 versus60/64 on the same64 reported seeds permit exactly two paired tables:

| Both pass | L1 only pass | L2 only pass | Neither pass | Exact two-sided paired p-value |
|---:|---:|---:|---:|---:|
| 60 | 3 | 0 | 1 | .25 |
| 59 | 4 | 1 | 0 | .375 |

The net sample difference is3/64, but the summary does not identify which table occurred. Neither possible table supplies a95% paired superiority result. This does not show equality, reverse the observed counts or explain a physical cause; it shows why marginal pass counts cannot reconstruct the paired evidence.

The exact conditional McNemar implementation uses the two discordant counts b,c and a Bin(b+c,1/2) tail; concordant pairs do not enter that conditional test. [Official statsmodels documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html), [primary implementation](https://www.statsmodels.org/stable/_modules/statsmodels/stats/contingency_tables.html#mcnemar). These p-values are an algebraic illustration from possible joint tables, not a new MC comparison. They do not replace the user's absolute99% success criterion.

For fresh fixed n2000, exact one-sided95% inversion gives lower0.9902968055 at1988 successes/12 failures, but0.9896855319 at1987/13. This reproduces the task's pointwise<=12-failure threshold. It is not an early-stop rule. Keep n16, new n128 and heldout n2000 namespaces separate; never pool successful exploration into confirmation. A lower bound for one frozen cell/epsilon is not a global cheapest-cell or maximum-g/L guarantee over234 candidates. A1% certificate includes the looser cuts for that same cell; separately selected cells/epsilon claims need their declared family scope.

DEC can qualify as a useful option by meeting the absolute target with lower measured cost than another qualified option. A significant paired probability difference is needed only for a claimed difference of success probabilities, not as an extra universal admission requirement.

## 9. One smallest next task

**PROPOSED, after existing frozen outputs are completed and published:** construct one matrix-hash-matched **g8/L1 SEC–DEC–TEC comparison ledger** from those already generated anchor attempts. Do not change the running producer, seeds, admission, sample sizes or deadline, and do not launch another batch.

For each stage separately, verify actual matrix/graph/policy/input/trial identities; retain each producer's full stateful output rather than virtual DEC on a TEC trace. Report root1/2/3% paired benefit/regression counts, exact/DUE/miscorrection/valid-wrong outcomes, actual correction/changed-field work, matched M0/M1/P0 MODEL makespans, and only the compatible synthesized circuit variants. Use the source/width/solver guards above as a review checklist, not a replacement for actual receipts.

The task's decision is whether a qualified DEC anchor occupies a measured cost/quality region between the two strengths. If the required anchor was not admitted, remains partial, uses a different matrix variant or lacks compatible timing/RTL, record that exact gap. Do not fill it with an interpolated DEC value or extend the launch. g4/L2 and g8/L2 remain already requested comparisons; this proposal adds no new sampling requirement.

## 10. Assumptions and unresolved risks

| Item | Boundary |
|---|---|
| Mathematical code versus executable | Nonzero minors establish uniqueness; actual integer candidate, range, support deduplication and atomic feedback need production validation. |
| Matrix identity | Compact-prefix and positive-moment DEC, or later VSC variants, are distinct hashes. Code labels alone do not authorize pooling. |
| Width guards | Derived for catalogue root formats and the stated reference Cramer/recheck sequence. Actual producer/solver alternatives need their own proof; healthy-value bounds do not cover arbitrary received intermediates. |
| Fault law | Fixed p1.7e-6 semantic IID transfer proxy only. Numerical propagation is operand-dependent; independent-role exposure is a separately labeled sensitivity model. |
| Healthy boundary | W/x/control, MOV/COPY/NOT, capture, trusted corrector and feedback are healthy assumptions, charged for cost. No new arbitrary control/transport fault scope is added. |
| Stateful inheritance | Upper nodes consume actual committed children. Same-code checks cannot generally restore inherited wrong codewords; supported local repair is distinct from subtree restoration. |
| Population/metric | Fresh fullrange INT8 and whole-vector relative L2, not real-model accuracy/PPL or a universal tolerance. Zero-reference and signed residual rules remain explicit. |
| Evidence amount | Predecessor n64 is exploratory; new run status is published RUNNING, not a completed result. Missing allocation/support/confirmation is not failure. |
| Timing/area | Existing values are named MODEL/generic synthesis results. DEC is unmeasured in that predecessor; no middle latency/area is inferred. |
| Active execution | Its frozen source/config/seed/plan and6h cap remain unchanged. This pass makes no manual progress query, resume, extension or scheduler action. |

## 11. Read scope and reproducibility

Mandatory context, all three enumerated core files and CURRENT were fetched from main first. Context/core changed to v0.19/top-priority D30; all changed lines were read and unchanged historical content reused from the preceding full reads. CURRENT was read in full. The unchanged AGENT_WORKFLOW retains direct-main authorized reporting/readback rules.

Subsequent selected reads were only CURRENT-named workflow, the four directly linked new package files (README,VSC_TASK,config,catalogue), and the three directly linked EXP31-03 analysis/summary/continuation files. No unlinked implementation, receipts, live run manifest, process, nested raw vectors or whole-repository scan was opened. Historical other-p data in the summary was read as history; no new other-p analysis campaign was launched.

| Source | Main blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | ac12aecd270f38373841820ec2c9383532b87212 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| 10_workspace/CURRENT.md | 81d5750759620adbe97e6641fa367dbb477d2714 |
| AGENT_WORKFLOW.md | f75dbcf591c97313d255b6a8dfc23e78375a149f |
| New README | ef9ccbb3a8f018de8aa66a4ac56b77f8db6370e8 |
| New VSC_TASK | 99ac3b96ea0bda37a5ec66c6ca4ee2735e71c6fd |
| New config | c97c5525cba7ecfb14f3cf76deb81b91798866dd |
| New search catalogue | 38f20c1608abca5107e31f96de5a9747dfc411a7 |
| EXP31-03 RUN_ANALYSIS_KO | 5cac688a65de2dbea4904f994988ec883e525af5 |
| EXP31-03 EXPERIMENT_SUMMARY | 671d4578a8c6adaa37e9d7babd736d2b43c75928 |
| EXP31-03 CONTINUATION_PROPOSAL | 123a47e8665e506a45ecf7f9804b59ba96505df0 |

New computations were CSV parsing and structural sums; exact BigInt moment/solver guards; elementary paired-table enumeration; and log-binomial/bisection confirmation-bound inversion. The large-g minor argument is algebraic, not a repeated enumeration of production matrices. Literature supports bounded-distance and paired-inference definitions with transfer limits stated above. Only this dated Explore report is written; RESEARCH_CONTEXT, core, CURRENT, running experiment and saved evidence remain unchanged.
