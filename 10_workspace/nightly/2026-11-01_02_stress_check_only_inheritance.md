# Stress / Falsify — a healthy ancestor can turn inherited check errors into wrong data

- Night: **2026-11-01, Asia/Seoul**; heartbeat `2026-10-31T17:58:01.488Z` (02:58:01 KST).
- Read/write branch: **main**; read snapshot `96b1a2ccac9bffa5137ac935010a6cdc7b12bdd4`.
- Predecessor: [tonight's Explore](2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md), blob `84b325bd37a442b5e57b4ad7e931732f203f447f`.
- Coverage: **COMPLETE scoped analytical Stress pass**; no missing predecessor. New work is deterministic integer/statistical checking, not a fault campaign, timing replay or RTL synthesis.

## 1. Verdict

**Explore's qualified fixed-code inheritance argument survives.** The node recurrence, kernel translation, raw-DUE examples, sufficient-event induction and structural counts reproduce. No serious contradiction was found inside their explicit exact-publication, fixed-code and supported-radius premises.

A sharper in-scope reliability counterexample was found: **both raw-DUE children can have exact DATA and only erroneous CHECKS, yet a healthy parent merge followed by SEC creates wrong DATA and a zero-syndrome codeword.** No new parent fault, bad corrector, overflow or control fault is needed. Thus ancestor checking is not monotonically beneficial after raw-DUE inheritance, and a CORRECTED action is not necessarily restoration relative to original Wx.

This does not disprove SEC's one-symbol guarantee: each child already exceeds it. It also does not prove this mechanism caused the observed48/128 hierarchy result or establish its frequency in the production MAJ graph. The conditional TEC whole-exact sufficient bound remains compatible.

**Evidence update:** at this Stress snapshot EXP31-02 has finished DONE_BOUNDED. Explore's RUNNING description was accurate for its older source checkpoint and is now superseded. The new held-out results are for external-final-merge/prefix/MV comparators; fully-PUM hierarchy and TEC still lack held-out confirmation. EXP31-03 remains PROPOSED/HANDOFF_READY, heavy execution not started.

## 2. Current scope and completed evidence

Latest CURRENT prioritizes added GEMV latency, actual repair activity and total corrector/queue/control circuit size. The proposed primary vehicle keeps products and reduction in PUM, with a separate trusted checker/corrector. No final architecture is adopted.

The current policy is INT/T=0, no retry, faulty data/check MAJ results, healthy sources/COPY/MOV/NOT/capture/external correction/feedback. DUE preserves the **entire original raw tuple** for later merges. A parent consumes committed DATA and CHECK state. PIM permanent-lane and earlier external-final-merge studies remain separate.

The directly CURRENT-linked completed EXP31-02 analysis/audit now reports:

```text
72+7 benchmarks +59×32 pilot +12×128 SEC refinement +5×2000 SEC heldout
=13,503 joint attempts /40,509 paired M0/M1/P0 outputs.

918 completed chunks; zero partials/replays;42 frozen source files.
```

These are functional/model records, not independent physical-device measurements.

| Current named evidence | Result / independent numerical check | Consequence |
|---|---|---|
| External-final-merge Wx SEC g8/L2, p1.7e-6 | 1994/1998/2000 of2000 at1/2/3%; lower95=.994087448/.996855482/.998503255 | Supports99% pointwise for those numerical cuts |
| External-final-merge Wx SEC g16/L4, p2.6e-6 | 315/2000 at1%, upper95=.171518898;1983 at2%, lower=.987277490 and upper=.994576911;1996 at3%, lower=.995429135 | 1% excluded;2% unresolved;3% supports99% pointwise |
| Fully-PUM hierarchy SEC g8/L4, p2.6e-6 | 48/128 refinement; separate one-sided95% limits .303473744/.450948258 | Unfavorable named1% cell; no hierarchy heldout |
| High-p Wx SEC g8/L2 exploration | 128/128 lower95=.976867595 | Not a99% confirmation |
| TEC / fully-PUM hierarchy confirmation | Not admitted under predecessor runtime budget; TEC has n32 pilot only | Missing evidence, not measured universal failure |
| EXP31-03 TEC g4/L2 | Source analytical whole-exact sufficient lower~99.62597% under stated IID/role model | Conditional fallback existence point, not new MC or physical validation |

All held-out P0 exact counts are zero. Numerical success is therefore not exact restoration. Low-p Wx M0/M1 has1592/2000 successes at3%; baseline failure must remain epsilon-specific. None of these observations attributes hierarchy failure to inherited codewords.

The audit's eight NumPy-gold checks cover **two distinct W/x hash pairs**, with seven exports sharing one fullrange pair across architecture/outcome selections. They are eight checks, not eight independent input fixtures or independent RNG validation. The receipt separately reports2165 campaign fixtures. This is an audit-coverage distinction, not evidence that the declared per-cell attempts were duplicated.

## 3. New counterexample: data-correct DUE children, data-wrong healthy parent

### 3.1 Exact small code

Use Explore's illustrative SEC code:

```text
K = [[1,1],[1,2]]
H = [[1,1,-1,0],[1,2,0,-1]]
tuple order = (data1,data2,check0,check1).
```

All two-column determinants of H are nonzero. A supported SEC decoder finds an integral one-column syndrome candidate, verifies it exactly, or returns the untouched raw tuple on DUE.

Let errors relative to intended child tuples be

```text
child A: (0,0,1,3), syndrome (-1,-3) → DUE
child B: (0,0,3,1), syndrome (-3,-1) → DUE.
```

Both children have **zero DATA error**. Neither syndrome is an integral multiple of an allowed one-symbol column. Their bad checks remain because the specified fallback returns the whole raw tuple.

The parent addition is healthy: eta=0. It receives

```text
raw parent error =(0,0,4,4)
syndrome =(-4,-4).
```

That syndrome is the legitimate signature of data1 error−4. Required single-error decoding subtracts that candidate:

```text
published parent error =(4,0,4,4)
published syndrome =(0,0).
```

Unchecked healthy DATA addition would still have error(0,0). The checker/corrector has created DATA error4 from inherited CHECK-only errors. The result is a wrong valid codeword, invisible to further healthy checks of the same K.

This need not rely on zero-reference scoring. Translate by a valid intended root tuple with data(1,0): the published data becomes(5,0), error(4,0), relative L2=4. Every number is small and representable; there is no saturation or candidate-width excuse.

### 3.2 G8 moment reference, with the right child signatures

For an illustrative positive-moment SEC matrix with data columns(1,i), i=1..8, use check-only child errors

```text
A: (checks1,16), DATA exact
B: (checks16,1), DATA exact.
```

Their syndrome slopes16 and1/16 are outside this code's data signatures, so both children are DUE. Their healthy sum has check errors(17,17). The parent then miscorrects data1 by+17 and publishes the valid error codeword with data1=17 and both checks=17.

**BOUNDED RESULT:** both child DUE decisions, parent candidate and zero final syndrome were checked with exact BigInt arithmetic. The earlier(1,3)/(3,1) example must not be transplanted to g8 containing locator3; its first child would then have a candidate. This larger control uses a stated moment reference, not an uninspected production compact-K table.

For the actual pinned code/formats, regenerate the control from its own columns. No particular MAJ sites or probability are asserted by either tuple construction. The examples lie inside the campaign's allowed data/check corruption universe but outside SEC's supported local envelope.

### 3.3 What is falsified, and what remains true

The control falsifies an unrestricted claim that “a healthy ancestor's check can only heal or preserve the children's data quality.” It does **not** contradict Explore, which explicitly leaves raw-DUE transitions unconstrained.

It does not invalidate the sufficient-event proof: at least one child's augmented error already has two corrupted roles, violating SEC's local event. The whole-exact bound excludes this history. More compute/verifier lanes improve service capacity; they do not change this ambiguity for a fixed H.

Re-encoding checks from received data would be a different operation, not an independent authentication of intended Wx. It would remove these particular bad checks when data happens to be right, but could equally authenticate already wrong data. No such policy or new redundancy is adopted here.

## 4. Attacks on the inherited-error proof

### Kernel invariance survives

For fixed K, E=[I;K] and H=[K|-I], an inherited codeword error b=Eδ has Hb=0. Therefore H(a+b)=Ha. With a syndrome-only decoder and representable states/candidates, the same correction or DUE decision gives

```text
Psi(a+b) =Psi(a)+b.
```

Coordinator replay checked625 integer error vectors shifted by b=(1,0,1,1), with identical decisions and exactly translated outputs. Independent review also reproduced the claim on a separate finite grid. This is a finite consistency check accompanying the algebra, not proof of native execution.

A ten-level prescribed control added a new correctable data2 error2 at each ancestor. Every ancestor reported CORRECTED and removed that local error, while the original data1 residual1 persisted unchanged. Ten local repairs therefore did not mean ten restorations relative to the original GEMV.

With no new arithmetic error, every healthy ancestor simply PASSes the inherited valid wrong tuple. A repeated same-H root recheck has no rejection trigger. PIEC retry is not the current policy; even hypothetically recomputing from those same wrong children need not restore the missing original information.

### Do not overextend translation to a random fault trajectory

The identity is about the fixed decoder/merge relation. Identical IID occurrence masks can yield different numeric eta on different operand bits/carries. Absolute guards, changed K, truncation or unmaterializable candidates can also change the decision; the source properly qualifies them.

Thus this pass does not claim that b survives every future fault or that wrong-codeword states are unconditionally absorbing. A sibling may contribute−b; another error or miscorrection may cancel it. No such cancellation is a guaranteed healing mechanism.

### Raw-DUE inheritance has several outcomes

All six original controls reproduce: child check-only miscorrection; healthy ancestor preservation; local repair around a wrong baseline; raw-DUE healing; raw-DUE syndrome masking; and exact cancellation.

In particular, raw DUE does not imply wrong DATA, and a zero-syndrome parent does not imply exact DATA. The new control adds a further distinction: a parent with **eta=0** can have a nonzero post-decoder data increment because the solver interprets inherited check errors as a data fault.

The same root residual1 can meet the1% cut when the clean data norm is100, and fail it when the clean norm is1. Status counts and kernel membership alone cannot determine numerical quality.

## 5. The induction bound survives, but repair statistics are insufficient

Let the local sufficient event require, from exact committed children, at most t affected roles plus exact supported decoding/publication. Their intersection implies an exact tree by induction. A union bound needs no independence; a product requires disjoint independent fault draws or a qualified conditional model.

The child-DUE counterexample falls outside that intersection. Nothing here refutes the source's conditional TEC exact-event lower bound. This report did not inspect unlinked preflight code/results or independently certify that model's physical role isolation; its~99.62597% remains attributed analytical evidence.

Actual hierarchy quality needs the operand-conditioned state recurrence. Preserve the distinction:

```text
eta = raw merge result − exact sum of ACTUAL committed children
```

rather than injecting fresh noise around gold children. Gold substitution would erase the very inheritance being studied. M1 and P0 can encounter different operands after feedback even under matched semantic fault-site draws.

Explore's telescoping increment

```text
xi_v =(epsilon_v−epsilon_left−epsilon_right)_DATA
root DATA residual =sum_v xi_v
```

survives nonlinear decisions and DUE. In the new control, both child DATA residuals are zero, but the healthy parent's solver creates xi_DATA=(4,0). Later healthy PASS ancestors contribute zero xi while still carrying that residual. This attribution distinguishes origin, local action and inheritance without pretending the increments are independent noise.

## 6. Latency/area stress relevant to the user's objective

The source's structural counts reproduce for divisible4096²:

| Profile | Checks C | Checked path depth | Direct Cy coefficient terms, illustrative engine |
|---|---:|---:|---:|
| SEC g8/L4 | 1,048,064 | 11 | 16,769,024 |
| TEC g4/L2 | 4,193,280 | 12 | 100,638,720 |

The coefficient-term column uses C·g·r for a direct normal-check engine. It is **one model**, not a native instruction count, lower bound or area ratio; compact coefficients, zero/shift shortcuts and parallel hardware can change service. It shows why similar tuple field count or one extra tree level does not imply similar normal verification work.

Similarly, SEC's10 one-coordinate supports and TEC's175 supports up to size3 are search candidates, not cycle or transistor ratios. Replicated checker lanes, shared alarm engines, queue/readiness state and coherent full-tuple feedback must be charged under common constraints.

An II-based C/(P f) number is normal work capacity, not added GEMV latency. Response latency and committed-child readiness remain on every dependency path. A latency replay may reconstruct ordinary PASS requests from the DAG without logging every tuple; quality attribution additionally needs faithful state/fault replay. Neither requires a gold-dependent runtime branch.

**Width check:** for the source's illustrative positive-moment g8 format with signed28-bit DATA and signed31/33-bit checks, exact extrema reproduce:

```text
s0: [-2147483647, 2147483640]
s1: [-9126805503, 9126805468].
```

s1 needs35 signed bits. A34-bit universal port/solver assumption would fail this stated interface; the task's range example is not a complete production bound. Actual K, growing fields and locator/elimination intermediates require their own bounds. No existing RTL bug is claimed—synthesis has not started.

Capture/feedback is healthy in this scope but not free in latency or area. Native physical CS calibration, real-model quality and a calibrated hardware winner remain OPEN. The newly measured external-final-merge point cannot validate full-PUM parent scheduling or inherited-state healing.

## 7. Evidence and observability limits

- All new controls are exact integer tuple/reference-decoder checks, not MAJ-site reachability tests or measured frequencies.
- The source's preflight passed analytical code/count/width checks; it is not new hierarchy MC, latency or area.
- Newly completed EXP31-02 numerical evidence is retained. Every held-out P0 exact count being zero does not prove that inherited kernel errors dominate: raw DUE and local arithmetic residuals can also make outputs inexact.
- The48/128 hierarchy refinement is not explained merely by exhibiting a possible kernel history. Its2/3% cuts and other SEC cells cannot be inferred from the1% count.
- Nonzero-syndrome logs alone can miss inherited valid-wrong PASS states. A replay that substitutes clean children or only reconstructs alarm counts cannot supply residual attribution.
- Conversely, absence of dense PASS logs is not a latency bug when the deterministic DAG reconstructs all normal requests and their readiness correctly. The planned audit explicitly demands regeneration; no missing implementation is alleged here.
- The current IID bitline-MAJ model is not a permanent MAC-lane or common-command-wide fault model. Those faults, FP/T>0, selector/control failures and new recovery policies were not added.

The surviving gap is **measured inherited-state attribution for the actual fully-PUM producer, linked to latency and area**, not a failure of the fixed-code proof or a reason to repeat the predecessor's broad search.

## 8. Verification and scoped provenance

New deterministic checks:

- Six original SEC transition controls and the new DATA-exact child-DUE / DATA-wrong parent control.
- G8 moment-reference variant with child check pairs(1,16)/(16,1).
-625 fixed-code translation cases and ten levels of prescribed local repair around an inherited codeword.
- Tree/check/service counts and the35-bit received-word syndrome example.
- Exact-binomial inversions for48/128,128/128 and the newly completed held-out counts.
- Direct audit JSON reconciliation:918 DONE chunks,13,503 records,40,509 paired outputs, zero partials/replays,42 source files; gold-export hash-pair coverage.

These used in-memory JavaScript and BigInt, with stable probability sums. Independent reviewers reproduced the principal algebra and intervals. There were **zero new fault samples**, no production code audit and no second raw-vector replay.

Required context/core bodies were freshly fetched and matched the preceding complete read exactly. CURRENT and tonight's Explore were read fully. Additional reading used only directly CURRENT-linked EXP31-02/03 README/task/config and the new analysis/audit, plus the named workflow. No unlinked manifest, nomination record, source code, preflight result or nested raw file was opened. External literature was not needed for these exact deductions; literature claims in Explore were not silently expanded.

| Source | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `6a20f9d99020c90f0b6dc20e1a5b236e2b579466` | Fresh identical blob reconciled with preceding complete read |
| 00_core/CLAIMS_EVIDENCE.md | `8e7841e166f1c8eb6ccb50d26d33965391fa6c58` | Fresh identical blob reconciled with preceding complete read |
| 00_core/OPEN_QUESTIONS.md | `be915a2002ba82cb738599567add21a8671a15ca` | Fresh identical blob reconciled with preceding complete read |
| 00_core/ROADMAP.md | `08d5498d38134badf0c02b96b1e458e5efaec232` | Fresh identical blob reconciled with preceding complete read |
| 10_workspace/CURRENT.md | `ea0e365c0649c689b772d0a73c2134167c551ea6` | Full relevant body / team coverage |
| AGENT_WORKFLOW.md | `f75dbcf591c97313d255b6a8dfc23e78375a149f` | Fresh identical blob reconciled with preceding complete read |
| 10_workspace/nightly/2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md | `84b325bd37a442b5e57b4ad7e931732f203f447f` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_pum_tree_latency_area/README.md | `47077640c524f3221c56acaa831ff8448c5975e5` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md | `48d84c8fa2fdc83812ce60008659345dac68c06d` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_pum_tree_latency_area/config.json | `53c46e827d113afb57656beda042408d9e0bf9bd` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md | `906761a0849178d50f40a28bbf041af1b56f14f0` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_architecture_sec_tec_frontier/VSC_TASK.md | `20ee39c50da6f59ddfc79d814222b7107722b4f0` | Full relevant body / team coverage |
| 30_experiments/2026-10-31_architecture_sec_tec_frontier/config.json | `b2852eedf301e7ec8576f3b1c0b7dc0160452d78` | Full relevant body / team coverage |
| 30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md | `f63118d086e4f924c1eaa1e7661580831f4d2d0f` | Full relevant body / team coverage |
| 30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json | `bc48e669f19cde0d5cd85afb52aa31f0a0eb364d` | Directly linked JSON parsed: counts/chunks/provenance/gold-export scope; underlying records not re-audited |

Only this dated Stress report is saved on **main**. Canonical context/core, CURRENT, predecessor reports, experiment status/data, schedules and CONFIRMED decisions remain unchanged.

## 9. One smallest next task

**Retain Explore's inherited-residual attribution check within the planned EXP31-03 audit.** Add the new check-only-DUE parent control to its small reference invariants, then use the predeclared diagnostic DAG/seeds and faithful sparse ancestry replay to reconcile local increments, inherited valid codewords, root residual and actual repair/service work. Follow necessary zero-syndrome ancestors without materializing dense PASS logs; if the retained state cannot support this, report the precise granularity limit. This is one planned audit refinement, not a new campaign, hidden sample or instruction to restart the completed predecessor.
