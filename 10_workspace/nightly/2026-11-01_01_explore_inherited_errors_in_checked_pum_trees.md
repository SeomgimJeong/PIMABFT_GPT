# Explore — inherited errors in a fully-PUM checked reduction tree

- Date: 2026-11-01, Asia/Seoul. Trigger: 2026-10-31T15:57:29.384Z.
- Status: EXPLORE / DERIVED ANALYSIS. The diagnostic below is PROPOSED; no proposal is promoted to CONFIRMED.
- Repository/main source head: 1c74046723d7bfbbf5cf6d6656614a1ccb32f42d.
- **Primary question:** Can upper-level checks repair inherited child errors in a fully-PUM reduction tree, and what does that imply for choosing SEC versus TEC under the 99% quality, latency and area objectives?
- Work performed: scoped main reads, primary-literature verification and small deterministic integer checks. No new Monte Carlo, server launch, predecessor change, RTL synthesis, queue edit or scheduler change.

## 1. Result and immediate design implication

**DERIVED:** Rechecking the same linear checksum at every merge provides bounded-radius protection for new arithmetic and can sometimes repair raw-DUE inheritance. It cannot distinguish an inherited wrong valid codeword from the intended value. A healthy ancestor can correctly repair a new fault while preserving the child's wrong data. Conversely, two raw-DUE children can merge into a correctable error, an exactly cancelling error, or an undetectable wrong codeword. Counts of DUE, CORRECTED actions and zero-syndrome PASS therefore do not determine whole-GEMV quality.

This is an algebraic limit of a fixed code, not evidence that a particular MAJ event caused such a state, not a measured explanation of the existing SEC failures, and not an impossibility result for 99% numerical quality. A wrong codeword can have a small tolerated residual or cancel against another subtree. The conditional TEC exact-event bound in the handoff remains compatible with this result.

**PROPOSED decision:** retain the existing fully-PUM SEC-first/TEC-fallback comparison and its matched M0. Evaluate inherited data residual and checksum disagreement separately before interpreting repair counts as reliability benefit. Do not expect more verifier lanes or a stronger solver for the same code to repair information that its syndrome cannot observe. Still deliver the cost comparison now: §6 gives check/depth/service scales for the current candidates without waiting for native completion.

## 2. Authority and the evidence available at this snapshot

The latest [CURRENT](../CURRENT.md) entries supersede older architecture/search preferences:

- The latest proposed vehicle keeps complete signed products **and all reduction** in PUM, with a separate trusted verifier/corrector. The user prioritizes added GEMV latency, actual correction activity and total checking/correcting circuit size over capture-byte minimization.
- SEC is preferred, TEC is a fallback; g and L are search coordinates, not independent optimization scores. The target is P(final relative L2 <=1/2/3%) >=99% at4096².
- T=0, no retry, faultable data/check MAJ execution and **original whole-tuple raw DUE continuation** remain. All upper merges, including the root, are checked. Feedback includes DATA and CHECK state.
- The earlier temporary reopening of external aggregation remains relevant to comparators. External-final-merge evidence is not evidence for an all-PUM reduction. No final architecture/configuration is adopted by this report.

**SOURCE-BACKED status:** [EXP31-03 README](../../30_experiments/2026-10-31_pum_tree_latency_area/README.md), [task](../../30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md) and [config](../../30_experiments/2026-10-31_pum_tree_latency_area/config.json) say PROPOSED/HANDOFF_READY, heavy execution not started. Its preflight is analytical, not new MC, native timing or synthesized area.

The predecessor's [README](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md) publishes a22:07 KST October31 checkpoint: pilot59x32 and refinement12x128 completed; five SEC producers entered fixed2000 confirmation. The directly linked [manifest](../../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/manifest.json) has confirmation status RUNNING and16 completed chunks, while its root status still says PREPARING. This report describes that published checkpoint, not a fresh observation of the server process or eventual completion. No missing confirmation is treated as a failed or completed batch.

| Named evidence | Published result | What it supports |
|---|---|---|
| Full-PUM hierarchy SEC g8/L4, p2.6e-6 | 48/128 at1% in refinement; hierarchy not admitted to heldout on budget grounds | Strongly unfavorable1% evidence for this specific cell; no hierarchy99% certificate |
| Complete-WX tree blocks + healthy external final merge, SEC g8/L4 | 4/4 at1/2/3% at each primary p | Discovery for a different architecture; not99% |
| Full-PUM TEC g4/L2, p2.6e-6 | Conditional IID whole-exact sufficient lower approximately99.62597%, including upper merges, in EXP31-03 preflight | An analytical feasible existence point under its stated model; not measured quality or cheapest hardware |
| Predecessor TEC nominees | Pilot evidence but no128 refinement; both TEC nominees not admitted to heldout | Missing confirmation, not a measured failure |
| Native timing, physical CS calibration, real-model accuracy/PPL, synthesized area | OPEN/UNAVAILABLE in the linked handoffs | No native latency/area or model-quality ranking yet |

**NEW arithmetic check:** exact fixed-binomial one-sided95% limits for48/128 are lower0.3034737442 and upper0.4509482576. They are separate one-sided bounds, not one joint two-sided95% interval. The upper is well below99%; this descriptive refinement inference does not make the cell a completed heldout result or extend to its2/3% cuts. The repeated4/4 discovery does not rebut it because architecture, draws and stage differ. Causes of the difference remain unmeasured here.

The current primary p values1.7e-6 and2.6e-6 are approximate PuDGhost Fig21 geometric-mean graph-to-IID transfer proxies, as documented in the predecessor. They are not calibrated physical MIMDRAM CS-1/CS-2 channels. The old9.2e-5 anchor denotes a different Base random-MAJ condition; no scalar discount or physical screening certificate is inferred.

## 3. A state recurrence that retains the information radius counts lose

Everything in this section is **DERIVED**, for one fixed row group and the same systematic integer code K at its tree nodes. Different groups are embedded into the final M-vector. Let

$$
E_K=\begin{bmatrix}I_g\\K\end{bmatrix},\qquad
H_K=[K\mid-I_r],\qquad H_KE_K=0.
$$

For node v, c_v=E_K y_v* is the intended fault-free subtree tuple and z_v is the **actual committed** tuple used by its parent. Define epsilon_v=z_v-c_v. Capture the original raw tuple before any decoder mutation.

At an internal merge, let eta_v be the difference between the actual raw PuM addition result and the exact sum of the actual committed child tuples. Then

$$
a_v=\epsilon_{v_L}+\epsilon_{v_R}+\eta_v,\qquad
s_v=H_Ka_v.
$$

This definition uses the actual child state, never golden children plus fresh noise. It remains an identity if eta contains an implementation representation effect, but then eta must not be described as only a new IID MAJ fault. Valid growing widths and faithful publication are required for a healthy merge to have eta=0.

If the decoder accepts a candidate correction d_v with support<=t and H_Kd_v=s_v, the output error is a_v-d_v. On DUE it is the entire a_v unchanged:

$$
\epsilon_v=
\begin{cases}
a_v-d_v,&\text{accepted correction or zero-syndrome PASS},\\
a_v,&\text{DUE}.
\end{cases}
$$

For PASS take d_v=0. If a candidate cannot be materialized in the declared format, apply the specified DUE semantics; no tentative partial patch may remain. When the actual published accepted tuple satisfies the exact check,

$$
H_K\epsilon_v=0.
$$

Thus every accepted wrong tuple is a valid wrong codeword of this code.

### 3.1 Separate data error from syndrome

Write the tuple error as epsilon=(u,w), where u is the g-vector data error. Its syndrome is s=Ku-w, so the pair (u,s) determines the full error:

$$
\epsilon=\begin{bmatrix}u\\Ku-s\end{bmatrix}.
$$

The parent recurrence is therefore

$$
u_{\rm raw}=u_L+u_R+\eta_D,\qquad
s_{\rm raw}=s_L+s_R+H_K\eta.
$$

An accepted candidate produces (u_raw-d_D,0); raw DUE produces (u_raw,s_raw).

This pair separates states that a scalar radius/DUE model collapses:

| State | Data error u | Syndrome s | Meaning for final data |
|---|---|---|---|
| Fully correct tuple | 0 | 0 | Exact |
| Valid wrong tuple | nonzero | 0 | Invisible to this check; quality depends on magnitude/cancellation |
| Raw-DUE, data correct | 0 | nonzero | Data can still meet even exact output, but bad checks can influence later decoding |
| Raw-DUE, data wrong | nonzero | nonzero | May be repaired, cancelled, preserved or masked after merging |

For an **accepted** node, exact data implies exact checks because checks equal Ku. A root returned on DUE can instead have exact data with bad checks. The experiment's quality score uses data, not the augmented checksum norm.

### 3.2 Why an inherited valid wrong codeword survives same-code checks

Let b=E_K delta be an inherited nonzero codeword error. Since H_Kb=0,

$$
H_K(a+b)=H_Ka.
$$

For a syndrome-only correction rule with representable candidates and outputs, its ideal transfer obeys

$$
\Psi(a+b)=\Psi(a)+b.
$$

The same syndrome yields the same candidate or DUE decision. Absolute range guards, representation limits or a changed code require a separately qualified statement; the identity is not asserted across an unsupported format boundary.

In particular, suppose one child has error b, siblings are exact, and later merges are healthy and exact. Every ancestor sees a valid wrong codeword and retains b. If a later merge adds a correctable sparse error eta, exact t-correction can remove eta and return b again. A CORRECTED action has then repaired the local arithmetic relative to its inherited baseline while leaving the original GEMV wrong.

This establishes **lack of guaranteed identification/healing**, not unconditional absorption under every future fault. Another child can contribute -b; an out-of-radius event or miscorrection can also change the data, occasionally even cancelling it. Neither is a recovery guarantee.

A stronger root can help if it receives genuinely additional check information that is not determined by the already wrong child tuples. Merely recomputing checks from received wrong data re-encodes that wrong data. Changing SEC to TEC at an otherwise identical root is not a free source of pristine missing checks. Conversely, a complete TEC producer can reduce how often the wrong-codeword state is created in the first place; it must be evaluated as its own code/width/producer profile.

**Literature boundary:** Forney defines linear codes by closure under linear combinations (§3.2,p28), and constructs an outer code over inner-decoder guesses (§1.2,pp3–4; §6.1,p75). This supports distinguishing additional outer redundancy from repeatedly testing one aggregate invariant. The fixed-K integer-tree result above is our proof, not a PuM theorem or a transfer of Forney's channel error exponent. “Additional constraints” means new information relative to the inherited error subspace; it does not require different code names or statistically independent physical faults. [Forney, Technical Report440,1965, primary NASA PDF](https://ntrs.nasa.gov/api/citations/19660011586/downloads/19660011586.pdf?attachment=true).

## 4. Small exact controls: healing, masking and local repair are different

**NEW deterministic algebraic checks, not source-code validation or MAJ sampling.** Use the illustrative valid SEC matrix

$$
K=\begin{bmatrix}1&1\\1&2\end{bmatrix},\qquad
H=\begin{bmatrix}1&1&-1&0\\1&2&0&-1\end{bmatrix}.
$$

The four coordinates are (data1,data2,check0,check1). All six two-column determinants of H are nonzero, giving the required single-symbol uniqueness over exact integers. A tiny BigInt reference chooses an integral one-column syndrome candidate, checks the full syndrome, subtracts it, or returns the untouched raw tuple on DUE. The intended tuple is zero in these examples; all shown values fit ordinary signed formats.

| Control | Raw error(s) | Decoder/parent result |
|---|---|---|
| Two checker errors cause a miscorrection | Child(0,0,1,1), syndrome(-1,-1) | Corrector selects data1 error-1 and publishes(1,0,1,1): wrong but valid |
| Healthy same-code ancestor | Child(1,0,1,1), exact sibling | PASS; wrong tuple persists |
| Correct local repair around wrong baseline | Parent raw(1,2,1,1), syndrome(2,4) | Removes data2 error2 and returns(1,0,1,1), still wrong |
| Raw-DUE inheritance healed | Children(2,0,0,4) and(-1,0,0,-4), each DUE | Sum(1,0,0,0); parent SEC returns zero |
| Raw-DUE syndromes mask | Children(2,0,1,4) and(-1,0,0,-3), each DUE | Sum(1,0,1,1); parent PASS is wrong |
| Exact residual cancellation | Children(2,0,1,4) and(-2,0,-1,-4), each DUE | Sum zero; parent PASS is exact |

The controls distinguish one versus multiple corrupted **symbols**. They do not claim that a single physical fault causes the displayed multi-symbol pattern, prove that each tuple is reachable in the production microprogram, or assign these events probabilities. Supported-radius correctness is intact: the miscorrection witness has two checker-symbol errors, outside SEC.

The numerical criterion also remains separate: data error(1,0) in a large output need not exceed1%. The examples demonstrate information loss and possible state transitions, not six measured quality failures.

## 5. From this recurrence to whole-GEMV reliability

### 5.1 Preserve the valid sufficient-event proof

Define A_v as the event that, **from exact children**, node v has at most t corrupted augmented roles and its correction/publication is exact. Induction from bottom subtrees gives

$$
P(\text{entire tree tuple exact})\ge P\!\left(\bigcap_v A_v\right)
\ge \max\left(0,1-\sum_v P(A_v^c)\right).
$$

To make these events well-defined without assuming that actual ancestors start clean, use the underlying local semantic fault draws and their hypothetical clean-input evaluation, or a deterministic role-exposure event sufficient for correctness for every clean input. An induction event must not quietly count a correctable error relative to an already wrong codeword as correctness relative to gold.

If the sufficient local events are functions of disjoint independent MAJ draws under the fixed graph, their intersection probability factors. For role j with U_vj active opportunities, q_vj=1-(1-p)^U_vj is the probability of at least one primitive fault. Requiring at most t roles with any fault is conservative when all other state/role-isolation assumptions hold. The role count is Poisson-binomial for unequal U; fault exposure is not the actual wrong-symbol probability.

These assumptions explain how a conditional whole-exact TEC lower bound can be valid despite the kernel obstruction. The bound excludes every local out-of-radius case as a sufficient-event failure. A weak SEC exact-event bound, however, is not an observed SEC numeric failure. Likewise the source's approximately99.62597% TEC lower bound is not recomputed from uninspected nested code in this pass.

### 5.2 What an actual distribution model must retain

Conditional on fixed W,x, a probability recurrence requires the joint child states and the fresh arithmetic-error law given their actual operands:

$$
\pi_v(e)=
\sum_{e_L,e_R}\pi_{L,R}(e_L,e_R)
\sum_{\eta}
F_v(\eta\mid c_L+e_L,c_R+e_R)
\,\mathbf1\{\Psi_v(e_L+e_R+\eta)=e\}.
$$

Factor pi_L,R only when disjoint subgraphs and the declared channel justify it. Even with homogeneous IID fault occurrence, the **numeric** eta depends on operand bits and carries. The same site mask applied to M1 and corrected P0 can encounter different values after feedback; M1 is a separate state path. Random W/x can create unconditional dependence through shared inputs even when local faults are independent given them.

This recurrence is a conceptual characterization, not an instruction to enumerate its enormous state space or replace the existing producer. It shows why one per-node DUE rate, Q>t estimate, or per-level alarm probability cannot predict the final quality tail.

Let e be the concatenated root DATA residuals across all groups, E=||e||² and Q=||Wx||². The cuts remain exactly10000E<=Q,2500E<=Q,10000E<=9Q. At Q=0 require E=0. Sum signed contributions within each output before forming the squared vector norm; do not cancel across output coordinates or trials. Neither syndrome-zero probability nor all-accepted probability equals this success event.

### 5.3 A causal attribution that does not require independent residuals

For each node define its local post-correction increment

$$
\xi_v=(\epsilon_v-\epsilon_L-\epsilon_R)_D.
$$

At a bottom checked subtree the child-error term is zero relative to its original clean inputs, and xi is its published data residual. For the full binary checked tree, telescoping gives

$$
e_{\rm group,root}=\sum_{v\text{ in group tree}}\xi_v.
$$

This is an exact identity on the actual execution path, including raw DUE and nonlinear feedback decisions. It is not a sum of independent noise sources. Grouping increments by tree level, with d_ell=sum_{v at ell}xi_v, gives

$$
\|e_{\rm group,root}\|^2=
\sum_\ell\|d_\ell\|^2+
2\sum_{\ell<m}\langle d_\ell,d_m\rangle.
$$

The same idea can separate where residuals were created versus where checks merely passed inherited errors. It requires actual child/published values or faithful replay. Gold is evaluation-only and must not drive scheduling, decoder choices or a runtime threshold.

## 6. Latency and area consequences for the current selection

These are **DERIVED structural counts and MODEL scales**, independently checked against the linked EXP31-03 table. Let G=M/g and J=N/L for divisible power-of-two geometry. Each group has J bottom checked subtrees and J-1 checked upper merges, including the root:

$$
C=G(2J-1),\qquad d=1+\log_2J.
$$

For tails/non-power-of-two geometry, enumerate the actual nodes and readiness edges; do not round the physical graph into this formula.

| Fully-PUM4096² point | Total normal checks C | Checks on one path d | Current quality evidence | Current latency/area conclusion |
|---|---:|---:|---|---|
| SEC g8/L4 | 1,048,064 | 11 | 48/128 at1%, refinement,p2.6e-6; no hierarchy heldout | Unfavorable named1% cell; no general SEC rejection, no native cost |
| TEC g4/L2 | 4,193,280 | 12 | Conditional whole-exact lower~99.62597%,p2.6e-6; no new MC here | Analytical fallback existence point; service/area remains OPEN |
| Other SEC anchors | Profile-specific | Profile-specific | Current running predecessor is not a completed fully-PUM confirmation | Keep supported candidates separate; no interpolation from either row |
| Canonical full-PUM M0 | No ABFT checks | Its PUM dependency tree | Actual no-ECC quality must be measured under its own matched graph | Fixed natural-width/no-check latency denominator; do not force it to fail |

At each higher level the normal check count halves. SEC has524,288 bottom checks and512 root checks; TEC has2,097,152 bottom checks and1,024 root checks. TEC's total is approximately4 times SEC's, although its path is only one check longer. The bottom row counts alone already exceed a million in the TEC case. Every PASS consumes normal verification service; rare repairs do not make this work disappear.

As an illustrative normalization, suppose normal verification has II=1 cycle at an **unvalidated1GHz**, with P identical lanes. The work-equivalent C/(P f), in microseconds, is:

| Verifier lanes P | SEC g8/L4 | TEC g4/L2 |
|---:|---:|---:|
| 1 | 1048.064 | 4193.280 |
| 4 | 262.016 | 1048.320 |
| 16 | 65.504 | 262.080 |
| 64 | 16.376 | 65.520 |

These are normal-service work scales, not added GEMV latency, finite-buffer guarantees or measured timing. Response latency, pipeline startup, arrival/dependency gaps, PUM/checksum production, capture and feedback still matter. The same common synthesis constraints must supply actual II, latency, area and clock feasibility before using this table as hardware performance.

For example, an ideal P-lane pipeline with response latency tau and II, all in cycles, can finish at most

$$
P\left[1+\left\lfloor\frac{Tf-\tau}{II}\right\rfloor\right]
$$

checks by deadline T when Tf>=tau, even if every input is ready at time zero. C cannot exceed that capacity. This is only a necessary optimistic capacity test. Actual tree releases and finite queues can require more lanes or a later deadline.

For each dependency path, add the actual PUM arithmetic, capture, normal response, alarm solve when needed, full feedback/commit and queue waits. At a parent, **both coherent child tuples must be committed** before consumption. Per-group/subtree readiness can overlap independent work; a global barrier can amplify a rare alarm. In an illustrative independent batch of512 checks, a per-tuple alarm probability0.001 gives P(any alarm)=0.400858; at0.01 it gives0.994176. These are model examples, not measured alarm probabilities or a claim that the array issues512 groups together. Under dependence use the joint law, not this product.

### 6.1 Count what the corrector actually does

Keep distinct:
normal calls; nonzero-syndrome alarms; candidate/solver work; CORRECTED actions; changed DATA and CHECK fields; full-tuple commits; gold-confirmed local repairs; restoration relative to the intended subtree; DUE; valid-wrong PASS.

A repair around a wrong baseline is real local work but not gold restoration. A final DUE with correct data can be numerically successful. These distinctions affect both quality and service demand.

SEC g8 and TEC g4 each have ten tuple fields (g+2t), yet their normal equations and alarm solvers differ. An enumerating solver considers at most10 one-symbol supports for SEC versus10+45+120=175 supports up to size3 for TEC. These are **combinatorial candidates**, not cycles or area ratios. Source handoff allows SEC localization by a_i*s1=s2 without a compulsory general divider. Compact integer TEC needs its actual exact/integral/candidate-validation implementation, not a substituted GF decoder.

Replicate and charge normal-check lanes, shared alarm engines, pipeline registers, finite input/response queues, retained tuples, readiness and feedback control. Breadth-wise concurrency retains a frontier of tuples; depth-wise streaming can reduce retention while sacrificing parallelism. Capture bytes are secondary to the latest objective but transport latency/ports cannot be zeroed.

### 6.2 Width is part of correctness and corrector area

The source task explicitly requires arbitrary received-word and solver bounds, not clean-value widths or a fixed32-bit cap. A new illustrative calculation makes the distinction concrete. **Assume**, for this example only, SEC K rows(1,...,1) and(1,2,...,8), signed28-bit received data fields, and signed31/33-bit received check fields. Then

$$
s_0\in[-2147483647,2147483640],
\qquad
s_1\in[-9126805503,9126805468].
$$

The first fits signed32 bits; the second needs signed35 bits, exceeding signed34's maximum8,589,934,591. The linked task's34-bit range illustration is not treated as a universal upper bound. This calculation is **not a finding of a production implementation bug**, and the actual pinned K/formats/solver widths were not inspected through unlinked code.

Separately ensure that both arbitrary committed child fields fit their growing parent addition and that the actual serialized feedback preserves every candidate field. A host-valid codeword truncated during publication need not remain in kerH. In the current fault model healthy COPY/MOV/feedback is an assumption; this is a representation/protocol validation requirement, not a proposal to inject a new class of control faults.

## 7. One smallest next task

**PROPOSED — add an inherited-residual attribution check to the planned EXP31-03 audit**, without changing the running predecessor, its frozen samples or budgets. No extra campaign is proposed.

Use the existing deterministic DAG/seeds plus planned sparse events to reconstruct, for the predeclared diagnostic trace IDs, intended node tuples, actual input/raw/candidate/committed tuples and local arithmetic increments. Run the small controls in §4 as reference invariants. At each level summarize:

- wrong valid-codeword states after acceptance, raw-DUE states with correct/wrong data, and whether a parent repaired, cancelled, masked or simply preserved them;
- local correction relative to actual child sums versus restoration relative to the intended subtree;
- root signed data residual and the exact telescoping/quality reconciliation, together with normal/alarm/full-commit work used by the latency replay.

**Crucial observability condition:** logging only nonzero syndromes misses the wrong valid-codeword state. Follow relevant ancestor paths through zero-syndrome PASS using faithful replay or bounded sparse diagnostic ancestry records. Use scoring-only gold for this offline attribution; never make a gold-dependent runtime branch. Retain full raw/published tuple identities so an apparent repair cannot be caused by substituting golden children or partially mutated DUE values.

Do not materialize billions of ordinary PASS records. Use the implicit DAG, planned diagnostic IDs and lossless replay references; if those records cannot reconstruct the needed states within the declared resource bound, report that exact missing granularity. A deterministic same-seed replay is not a new independent statistical draw.

The decision-changing output is one reconciled per-level table: if early wrong codewords dominate large root errors, more ancestor service alone will not cure them and local code/g/L quality should lead selection. If new upper-merge errors dominate and inherited states are mostly exact, additional upper checks/appropriate service may be effective. If most reported CORRECTED actions restore only an already wrong baseline, repair count should not be sold as quality benefit. These are conditional interpretations to test, not asserted causes of48/128.

## 8. Assumptions, boundaries and remaining risks

| Assumption / risk | Consequence |
|---|---|
| Fixed K within the analyzed group/tree | The kernel-preservation proof applies. Changed grouping, weights, code or additional independent source checks require a new relation; no automatic transfer. |
| Exact integer merge/publication within declared widths | Needed for healthy ancestor eta=0 and same-code translation. Truncation must not be hidden as a primitive IID event. |
| Semantic IID MAJ occurrence, data/check execution faultable | Current transferred p model only; numeric error remains operand/carry-dependent. A multi-symbol tuple witness is not one physical fault. |
| Healthy W/x/control, COPY/MOV/NOT, capture and external corrector/feedback | Explicit current scope, charged for cost. This pass does not expand it to arbitrary selector/control/transport faults. |
| Correct supported-radius decoder and full tuple publication | Needed for the sufficient exact-event induction and accepted-state claims. Corrector action is not gold-certified restoration. |
| Fresh joint fullrange W/x | The actual experiment population; not a real-model accuracy/PPL or near-zero/cancellation population certificate. |
| Numeric tolerance versus exactness | A nonzero root codeword residual may pass1/2/3%; a DUE may have exact data. Use whole-vector integer scoring, not status/radius counts. |
| Conditional analytical TEC bound | A source-model existence point, not physical calibration, measured success or a universal maximum g/L. |
| Evolving predecessor | Only the published README/manifest checkpoint was read. Missing hierarchy/TEC heldout evidence remains missing; no inferred run completion. |
| Latency and area | Normal service, alarm solves and coherent commit lie on a resource-constrained DAG. Count/depth tables are not native ns or synthesized area; no numeric hardware winner yet. |
| Cause of poor SEC refinement quality | Unresolved. Kernel inheritance, local arithmetic tails and input conditioning must be separated by actual attribution; the proof alone establishes none as dominant. |

## 9. Read scope and reproducibility

The mandatory context/core/CURRENT set was retrieved from main first. Context and all three enumerated00_core files are byte-identical blob hashes to the preceding pass; their previously read content was reused rather than rescanning historical dependencies. CURRENT changed and was read in full. AGENT_WORKFLOW is also unchanged and retains direct-main report/readback requirements.

Subsequent repository reads were only CURRENT-named workflow and explicitly linked EXP31-02/03 README, VSC_TASK, config and the actual EXP31-02 manifest. No nested source, nomination file, preflight result, dense vector, old-nightly chain or whole-repository search was opened. Values quoted from those deeper artifacts are attributed to their directly read summary, not claimed as independently reproduced raw evidence.

| Source | Main blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 6a20f9d99020c90f0b6dc20e1a5b236e2b579466 |
| 00_core/CLAIMS_EVIDENCE.md | 8e7841e166f1c8eb6ccb50d26d33965391fa6c58 |
| 00_core/OPEN_QUESTIONS.md | be915a2002ba82cb738599567add21a8671a15ca |
| 00_core/ROADMAP.md | 08d5498d38134badf0c02b96b1e458e5efaec232 |
| 10_workspace/CURRENT.md | 7876992af0be2c69b9b7e1fc273659896ca9485a |
| AGENT_WORKFLOW.md | f75dbcf591c97313d255b6a8dfc23e78375a149f |
| EXP31-03 README | 47077640c524f3221c56acaa831ff8448c5975e5 |
| EXP31-03 VSC_TASK | 48d84c8fa2fdc83812ce60008659345dac68c06d |
| EXP31-03 config | 53c46e827d113afb57656beda042408d9e0bf9bd |
| EXP31-02 README | 60e8c5da94c9f4bb4d1d94f4fb9d6e659e14ef2c |
| EXP31-02 VSC_TASK | 20ee39c50da6f59ddfc79d814222b7107722b4f0 |
| EXP31-02 config | b2852eedf301e7ec8576f3b1c0b7dc0160452d78 |
| EXP31-02 linked run manifest | 6a53ef83e7d3129586097a438d480b2744784324 |

New checks used BigInt exact integer syndromes/candidates for the small SEC controls; exact moment/range and tree count arithmetic; and log-binomial sums/bisection for48/128 limits. The controls validate this report's algebraic examples, not the production executable, site reachability or statistical rates. The literature contribution is explicitly separated from the new integer-tree deductions. The only repository mutation is this dated report on main; canonical context/core, CURRENT and experiment files are preserved.
