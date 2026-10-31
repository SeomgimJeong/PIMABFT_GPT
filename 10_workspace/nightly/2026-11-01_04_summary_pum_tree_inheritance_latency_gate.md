# 2026-11-01 synthesis — inherited state, latency and the checked-PUM decision

Night:2026-11-01 Asia/Seoul; trigger2026-10-31T21:26:35.361Z. Repository SeomgimJeong/PIMABFT_GPT, **main**; initial head `b400f3ba66bdadbf1071b929f489660dad08f779`. COMPLETE coverage of today's [Explore](2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md), [Stress](2026-11-01_02_stress_check_only_inheritance.md) and [Alternatives](2026-11-01_03_alternatives_due_provenance_and_trusted_tree_cuts.md). New work here is deterministic integer checking and synthesis only: no MC, production replay, server launch, native timing, RTL synthesis or model run.

## Decision

Retain the **fully-PUM SEC-first / compact-TEC fallback** comparison as the primary proposed vehicle, but measure inherited state before interpreting correction calls as quality benefit. A healthy parent can convert inherited CHECK-only errors into wrong DATA; repeated same-code checks cannot identify an inherited wrong valid codeword. This is an algebraic limit, not a measured explanation of the48/128 hierarchy refinement or a proof that SEC cannot reach99% numerical quality.

Keep **checked subtrees plus trusted DATA-only top reduction** on the architecture frontier: its low-p external endpoint has actual4K² numerical evidence. Intermediate cuts remain unmeasured. DUE-history gating is a conditional policy screen that can prevent harmful correction and also prevent healing; it is not adopted.

**Update [PROPOSED EXP-20261031-03](../../30_experiments/QUEUE.md)** with ONE bounded inherited-state/provenance audit slice. No new EXP ID or campaign is added, no old approval/status is changed, and no heavy execution starts. The decisive next-day review is this Stage0 slice before committing resources to the existing proposed quality/latency/area campaign.

## 1. Current authority and evidence freshness

Latest CURRENT prioritizes **added end-to-end GEMV latency, actual correction activity and complete verifier/corrector/queue/control area**, rather than capture-byte minimization or maximum g,L alone. Products and all reduction in PUM are the proposed primary; earlier reopening of external aggregation remains an explicit comparator. No final architecture has been adopted.

Keep signed INT8, exact T0, no retry, faultable data/check MAJs, healthy W/x/control/COPY/MOV/NOT/capture/external verifier/corrector/feedback. On DUE, preserve the **entire original raw tuple**, including checks, for subsequent computation. Parents consume actual committed DATA AND CHECK states. Target: P(final relativeL2<=1/2/3%)>=.99 for4096².

EXP31-02 is now **DONE_BOUNDED**, final reporting and independent audit PASS. Explore's older RUNNING checkpoint and frozen handoff/config descriptions remain historical, superseded by current completion. There were13,503 joint producer attempts and40,509 paired M0/M1/P0 outputs:
72+7 benchmarks,59×32 pilot,12×128 SEC refinement and5×2000 heldout;918 chunks, no partials/replays/infrastructure failures,42 frozen source files unchanged. Runtime4h40m26s/16 workers stayed within the original6h/20GiB caps. This is functional/model evidence, not device reliability.

EXP31-03 remains **PROPOSED/HANDOFF_READY/EXECUTION_NOT_STARTED**. Its preflight is analytical; native latency, physical CS calibration, synthesized area and real-model accuracy/PPL are OPEN. Its older source snapshot does not imply that the predecessor is still running.

The current primary p values1.7e-6/2.6e-6 are previously documented approximate Fig21 GEMV geometric-mean graph-to-IID proxies. They are not calibrated physical MIMDRAM CS channels.9.2e-5 is a distinct Base random-MAJ reference, not CS-1. No screening discount, correlated event model or MAJ5 rate is invented.

## 2. What the measured selection table supports now

All heldout rows below fix4096² signed synthetic_fullrange, exact T0 and raw whole-tuple DUE. Counts belong to each configuration/epsilon, not a pooled success rate. Pointwise confidence is one-sided exact95%; separate lower and upper endpoints are not a joint two-sided95% interval.

| Architecture / code / g,L | IID p |1/2/3% successes, each /2000| Current conclusion |
|---|---:|---|---|
|Complete-Wx PUM blocks, trusted external final merge; SEC g8/L2|1.7e-6|1994/1998/2000|99% numerical target supported at all3cuts;1% lower.994087448|
|Same family; SEC g16/L4|2.6e-6|315/1983/1996|1% excluded (upper.171518898);2% unresolved (lower.987277490,upper.994576911);3% supported (lower.995429135)|
|Integer-MV reconstruction then decode; SEC g32/B128/L512|1.7e-6|0/0/0|Named cuts excluded; not a verdict on all MVDRAM mappings|
|Same integer-MV profile|2.6e-6|0/0/0|Same scoped negative evidence|
|PUM prefix feedback; SEC g16/L16|2.6e-6|0/0/0|Named cuts excluded; not all prefix designs|

All heldout P0 exact-match counts are0/2000: these are numerical-quality successes, not exact restoration. Low-p Wx M0/M1 pass3% in1592/2000, although1/2% counts are0. Do not force the no-check baseline to fail at every epsilon. Paired M0/M1/P0 outputs are not three independent attempts; heterogeneous configurations/stages remain separate. Pointwise results are not a simultaneous family guarantee.

| Still relevant but different evidence | Status and implication |
|---|---|
|Fully-PUM hierarchy SEC g8/L4,p2.6e-6|48/128 at1% in refinement; separate95% limits.303473744/.450948258. Strongly unfavorable named cell, not heldout and not all SEC/2/3% cases|
|High-p external Wx SEC g8/L2|128/128 refinement; lower.976867595, not99% confirmation|
|TEC in EXP31-02|n32 pilot only; neither128 refinement nor2000 heldout; nominees not admitted on runtime, not measured universal failure|
|Fully-PUM hierarchy heldout|Absent under predecessor's frozen budget; no certificate|
|Full-PUM compact TEC g4/L2,p2.6e-6|Attributed analytical whole-exact sufficient lower≈.9962597 including upper merges; model existence point, not measured latency/area or cheapest configuration|
|TEC g16/32/64|UNAVAILABLE; no silent moment/GF substitution|

The older4/4 g8/L4 discovery used healthy external final accumulation and different draws/stage. It does not rebut48/128 for a different full-PUM graph. Cause attribution remains OPEN.

The audit reports8 NumPy-gold checks but only2 distinct W/x hash pairs (7 share one fullrange pair), and separately2165 campaign fixtures. This is coverage scope, not evidence that all per-cell trials were duplicates or independent RNG was newly verified here.

## 3. Surviving model and the information it preserves

For a fixed code K, E_K=[I;K], H=[K|-I]. At node v define intended tuple c_v=E_K*y_v*, actual committed tuple z_v and epsilon_v=z_v-c_v. Define fresh arithmetic/representation increment relative to **actual** children:

`eta_v=raw_v-(z_left+z_right)`.

Then a_v=epsilon_left+epsilon_right+eta_v. Accepted correction d_v gives epsilon_v=a_v-d_v; PASS has d_v0; DUE keeps epsilon_v=a_v. Exact accepted publication satisfies H*epsilon_v=0. Gold is offline scoring only.

Writing data error u and syndrome s gives epsilon=(u,Ku-s). Thus DATA-exact/CHECK-bad DUE, DATA-wrong DUE, fully exact and valid-wrong zero-syndrome states are distinct. DUE need not mean wrong DATA; PASS need not mean correct DATA.

For an inherited codeword b=E_K*delta, H(a+b)=Ha. A syndrome-only decoder with representable states/candidates has Psi(a+b)=Psi(a)+b. Healthy same-code ancestors preserve b, and a new supported local fault can be repaired around b without removing it. This is lack of guaranteed identification; it does not say b survives every future fault or cannot cancel with a sibling. Absolute guards, changed K and format boundaries need their own relation.

**The conservative exact-event induction survives.** If every node from exact children meets a sufficient local supported-role event and publication is faithful, the full tree is exact. A union bound needs no independence; a product needs qualified disjoint draws. Treating every fault-exposed role as wrong can be a conservative event, not a measured wrong-symbol probability. The TEC sufficient bound can therefore coexist with the kernel obstruction. Weak exact-event bounds are not measured numerical failure.

The actual numeric increment depends on operand bits/carries even under IID occurrence masks. M1/P0 require separate state paths after feedback. Substituting golden children or copying baseline additive errors onto a changed policy erases the inheritance being studied.

For attribution use xi_v=(epsilon_v-epsilon_left-epsilon_right)_DATA; telescoping gives root DATA residual=sum_v xi_v. Per-level energy includes cross terms and does not imply independent noise. Final exact cuts are10000E<=Q,2500E<=Q,10000E<=9Q with E=||root data residual||²,Q=||Wx||²; Q0 needs E0.

## 4. What was falsified, and a pinned-code refinement

Unrestricted “healthy ancestor checks only heal/preserve DATA quality” is false. Counts of CORRECTED, DUE or PASS do not identify restoration relative to intended Wx. Rechecking the same H, adding verifier lanes or strengthening a solver without new information cannot observe an inherited old-codeword direction.

A targeted lookup resolved the code/width ambiguity before planning the audit. The main-branch analytical `design.py` blob exactly matches the EXP31-03 pinned source `08ad98c76b95bd4074ac4a0c59956fe71024a81d`. Its **SEC g8** K is[ones8; -4,-3,-2,-1,1,2,3,4], not the reports' illustrative positive1..8 locator matrix. The actual executor must still match its production K/hash before reuse.

New small BigInt reference checks on this pinned K reproduce:
- CHECK-only child errors(1,16) and(16,1), all DATA0: both DUE. Healthy raw parent has CHECK(17,17); SEC subtracts the valid data-error candidate-17 at locator+1, producing DATA error+17 at the fifth field and a zero syndrome.
- DATA-only child errors(1,1,0,..) and(3,-1,0,..), checks0: both DUE; sum(4,0,..) is exactly corrected by the parent. Suppressing ancestor correction loses this healing.
- Inherited DATA error1 at locator+1 with CHECK(1,1) survives PASS. Three prescribed new data errors2 at locator-4 are each locally corrected while inherited error1 remains.

These are **tuple algebra**, not production MAJ-site reachability or failure frequencies. Both child checks already exceed SEC's supported local event. They do not explain48/128 or disprove99% population quality. Nonzero intended tuples can make the denominator nonzero without changing the transitions.

**Precision clarification:** conditional on signed28-bit DATA and31/33-bit CHECK returns, this pinned SEC K gives direct syndrome ranges
[-2147483647,2147483640] and[-6979321845,6979321846], requiring32/34 signed bits. The reports'35-bit calculation is valid for their explicitly different positive-locator example; it is not the bound for this K or a production defect. Neither32/34 nor35 is a universal locator/TEC/commit bound. Derive all arbitrary received-word/intermediate and growing-child additions, not just clean ranges.

Pinned source role widths derive as SEC DATA8/check11,13; compact TEC g4 DATA8/check10,11,11,11,11,11. For a b-bit signed source, the stated structural growing-tree reference uses full b+8 products and adds the level growth. These are analytical format facts, not a completed native/RTL interface audit; padded execution requires matching bounds.

## 5. Three ranked directions and their trade-offs

### 1 — Current fully-PUM SEC/TEC, with inherited-state quality and finite-service cost

This is first by the user's current vehicle priority, **not a claim that quality or cost has won**. Keep SEC anchors and compact TEC fallback in the existing proposed dedicated hierarchy campaign; preserve reserved confirmation capacity rather than repeating the predecessor's allocation to other architectures.

For divisible geometry G=M/g,J=N/L, total normal checks C=G(2J-1), checked depth d=1+log2J. All roots and upper merges count:

| Full-PUM4096² reference | Normal checks | Checked depth | Direct Cy terms, illustrative |
|---|---:|---:|---:|
|SEC g8/L4|1,048,064|11|16,769,024|
|TEC g4/L2|4,193,280|12|100,638,720|

Both have10 tuple fields, but TEC has≈4× normal requests and6× these direct coefficient terms, not merely one more check on a path. SEC10 versus TEC175 candidate supports are combinatorial work, not cycles or area ratios. Normal PASS service is charged at every tuple.

Use the canonical natural-width full-PUM M0 with stable graph/mapping/fault identities, and separate M1/P0 feedback paths. Measure protected added latency/P50/P95/P99, actual alarm/solve/repair/commit activity and complete normal-check/alarm/queue/readiness/feedback area. Initiation interval AND response latency, finite buffers/backpressure, parent readiness and final drain matter. C*II/(P*f) is a work-capacity scale, not added GEMV time. Common library/PVT/constraints are needed for area comparisons; absent PDK/native fields remain generic MODEL or UNAVAILABLE.

Prefer local code/g/L quality changes if early invisible errors dominate; consider upper protection/service if actual fresh upper errors dominate with exact inherited state. No measured cause or silicon winner is asserted yet.

### 2 — Trusted DATA-only top reduction at an explicit tree cut

This is a genuine comparator because the external endpoint already has scoped low-p99% evidence. Check all nodes within an S-term subtree, export its published DATA and finish in healthy exact external arithmetic. Do **not** feed inherited CHECK fields through another ordinary decoder above the cut: healthy tuple addition plus that decoder still permits the poisoning control.

For SEC g8/L4,4096²:

| Cut S | Normal checks | Checked path depth | Removed upper checks | External DATA additions |
|---:|---:|---:|---:|---:|
|4096, full-PUM endpoint|1,048,064|11|0|0|
|64|1,015,808|5|32,256|258,048|
|16|917,504|3|130,560|1,044,480|
|4, external block endpoint|524,288|1|523,776|4,190,208|

S64 removes6 checked levels but only≈3.08% of calls; dependency-latency gains need not mean throughput/area gains. CutL removes nearly half the checks but exports many partials. The measured low-p g8/L2 endpoint has S=L2 and1,048,576 calls; it is not the S4 row.

Charge external adder widths/lanes/area, collection/ports/queues and final readiness, with its same-cut M0 and a separately labeled comparison to canonical all-PUM M0. A changed boundary/fault graph is an architecture change, not isolated ECC benefit. Wrong cut DATA survives and beneficial above-cut healing is lost. IntermediateS16/64 quality and latency remain unmeasured; no monotone improvement is inferred.

### 3 — Sticky DUE-provenance correction bypass, conditional policy screen

Carry a healthy history flag. If either child is flagged, publish the parent's whole raw tuple and retain the flag, bypassing active correction; otherwise run the original decoder and set history on DUE. Do not clear history merely on a zero syndrome. This is an optional policy, not the baseline or a certified erasure location.

It blocks the pinned CHECK-only poisoning, but loses the pinned DATA healing and cannot detect an unflagged wrong codeword. On the all-in-radius sufficient event it behaves like baseline; outside it has no quality dominance. It can reduce normal/alarm service above flagged ancestry while retaining all PUM arithmetic, raw commit and coherent state. Flag routing/gating/ordering/queues consume area; one logical bit is not one transistor.

Only pursue it if actual harmful post-DUE service is material relative to lost healing and unflagged kernel escapes. Baseline attribution is not its counterfactual success rate: once feedback changes, evaluate its own operands under matching semantic fault draws.

A fresh detect-only root witness does not change numerical output under raw return; feeding fresh rows into an ordinary decoder can simply repair the new checks to authenticate old wrong DATA. No extra-code campaign is ranked or queued tonight.

## 6. Highest-information next task: refine existing PROPOSED EXP31-03 Stage0

The queue now adds **one inherited-state/provenance diagnostic slice to EXP-20261031-03**, retaining its unique ID, PROPOSED status and original quality/latency/RTL stages. It is not a second campaign or execution approval.

**Exact scope:** existing hierarchy SEC M=N4096,g8,t1,r2,L4,p2.6e-6, signed joint fullrange, balanced growing-width complete-Wx products/tree, all parents/root checked, original full raw DUE, complete DATA/CHECK feedback. Match pinned K and actual source/build/graph/format hashes. Compact TEC g4/t3/r6/L2 is the existing separate fallback; its matrix, arithmetic and independently fresh confirmation remain distinct.

**Fault model and persistence:** one active-bitline MAJ sense-result flip consistently restored into all3 TRA operand cells once, state lasting until overwrite. All data/check product/add/upper-merge MAJs are faultable. W/x/control,COPY/MOV/NOT,capture,external checker/corrector/feedback are healthy but charged. No storage, selector/control or permanent-lane panel. Fixed tuple controls are reference inputs, not claimed physical site realizations.

**Trial/seed contract:** run the tiny pinned-K controls, then freeze the first16 existing logical IDs of the named hierarchy128-trial refinement profile in saved order before outcome inspection. Reuse exact original W/x/fault namespaces/seeds/sites/offsets; keep integers lossless. Use existing lossless state where possible; an approved deterministic replay of the same IDs is not a new independent draw. Missing ancestry produces a precise gap result, not new random samples or substituted clean children. No broad-grid or large-g TEC expansion.

For each diagnostic path score actual child/raw/candidate/committed full tuples, epsilon, eta, (DATA error,syndrome), status, local xi, changed fields and commit/readiness. Follow necessary zero-syndrome ancestors using implicit DAG/sparse ancestry or faithful replay—alarm-only logs miss wrong valid-codeword PASS. Reconcile per-level creation/repair/cancellation/preservation and telescoping root residual with exact1/2/3% quality cuts. Gold is offline scoring, never runtime scheduling/decoder input.

Link the SAME trace to all normal calls, alarms, solver work,CORRECTED actions, gold-confirmed repairs, full commits,potentially bypassed ancestors and finite-service dependencies. Do not use16 diagnostics as99% quality or stable P99 latency evidence. Do not infer a guarded/cut-policy rate from baseline increments.

**Resources:** after daytime approval only, inside the existing6h/20GiB budget; no extra launch or predecessor change. Tiny gate<=60s,availability/hash<=120s, up to16 diagnostic attribution/replays<=900s,one worker/thread,2GiB aggregate RAM,128MiB new compact output. Runtime/record volume UNKNOWN; stop at caps with exact missing IDs/fields. Verified functional cache only; native/gem5/RTL/GPU execution is outside this small slice. Existing planned heavy stages remain unstarted until explicitly launched.

Required future path:
`30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/<unique-run-id>/audit/inherited_state_v1/`.
The queue specifies pinned config/seed identities, reference controls, missing-ancestry receipt, per-level inheritance/local-repair tables, exact telescoping/root quality, normal/alarm/commit service, policy screen and resource/reproduction receipts. No billions of dense PASS rows.

**Decision criteria:** exact raw-DUE and publication semantics, reference invariants, source/profile/count consistency and recurrence/telescoping/root norm equality must pass; otherwise report FAIL/PARTIAL honestly. If many CORRECTED actions only repair around inherited wrong codewords, repair count is not a quality benefit. If inherited CHECK-only DUE leads to DATA harm, compare it against healing before any history policy. If fresh upper errors dominate, upper code/service may matter. Insufficient observability is a valuable result and leaves the existing primary/comparator choices open.

Original EXP31-03 statistical contract is preserved: pilot16 up to32 producers, refinement64 up to8, at most4 independently frozen heldout producers withn2000 and reserved SEC/TEC/channel nomination coverage after runtime admission. No result from this Stage0 slice is inserted as fresh heldout. Lower>=.99 supports, upper<.99 excludes, otherwise unresolved; simultaneous claims need a frozen family. Existing verifier/repair lanes, queue and common RTL constraint scenarios remain proposals with MODEL/UNAVAILABLE fields where appropriate.

## 7. What could become a paper claim or figure

Only after actual attribution validates it, an inherited-state figure could show where DATA error is created versus where same-code checks merely pass or locally repair it, including CHECK-only DUE poisoning and root energy/cross terms. A latency/area Pareto figure needs the same quality-qualified profile and matched M0, finite-service traces plus validated normal/alarm/queue/control implementation. A trusted-cut figure needs measured quality and charged external work at each boundary. The algebraic fixed-code blindness can be stated with its exact assumptions; it is not a device failure-rate or all-PUM impossibility claim.

Existing external-endpoint pointwise measurements have source audit evidence, but do not certify the proposed hierarchy, history policy, physical CS channels, native latency/silicon area or model accuracy/PPL. No proposal is promoted to CONFIRMED.

## 8. Verification and scoped provenance

Context/core/workflow were freshly fetched on main and exactly matched the preceding complete reads. CURRENT changed and was read fully. All3 current-night reports and directly CURRENT-selected EXP31-02/03 README/task/config and completed Korean analysis were read fully. The directly linked audit JSON was parsed for counts/chunks/status/provenance/gold-export scope; its underlying saved vectors were not re-audited here.

One targeted extra read was necessary: the pinned analytical design.py to resolve actual K and the illustrative35-bit range conflict. Its blob matches the planned source pin. No unlinked production backend, manifest, nomination, preflight result, dense records or unrelated historical archive was opened.

New bounded checks independently reproduced the pinned SEC poisoning/healing/kernel controls, three local repairs around wrong inheritance, exact32/34-bit direct syndrome ranges for the stated interface, compact TEC source widths, full-tree check/depth/direct-work counts and four trusted-cut rows. These are mathematical/reference checks, not actual decoder implementation/MAJ-site reachability tests or new samples. The source preflight's hierarchical TEC bound remains attributed rather than independently rerun. The predecessors' literature claims are not expanded into new hardware facts here.

| Input on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `6a20f9d99020c90f0b6dc20e1a5b236e2b579466` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `8e7841e166f1c8eb6ccb50d26d33965391fa6c58` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `be915a2002ba82cb738599567add21a8671a15ca` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `08d5498d38134badf0c02b96b1e458e5efaec232` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `ea0e365c0649c689b772d0a73c2134167c551ea6` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `dc7e5005581d5c8b33f6eb5f9ce68f9f429f03a4` |
| [10_workspace/nightly/2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md](../../10_workspace/nightly/2026-11-01_01_explore_inherited_errors_in_checked_pum_trees.md) | `84b325bd37a442b5e57b4ad7e931732f203f447f` |
| [10_workspace/nightly/2026-11-01_02_stress_check_only_inheritance.md](../../10_workspace/nightly/2026-11-01_02_stress_check_only_inheritance.md) | `21b34a13bbc67e1b9a248588831e2f8dc6b55281` |
| [10_workspace/nightly/2026-11-01_03_alternatives_due_provenance_and_trusted_tree_cuts.md](../../10_workspace/nightly/2026-11-01_03_alternatives_due_provenance_and_trusted_tree_cuts.md) | `62d0753f1a153418fd92c5cbb1c4d2f23f5ff685` |
| [30_experiments/2026-10-31_pum_tree_latency_area/README.md](../../30_experiments/2026-10-31_pum_tree_latency_area/README.md) | `47077640c524f3221c56acaa831ff8448c5975e5` |
| [30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md](../../30_experiments/2026-10-31_pum_tree_latency_area/VSC_TASK.md) | `48d84c8fa2fdc83812ce60008659345dac68c06d` |
| [30_experiments/2026-10-31_pum_tree_latency_area/config.json](../../30_experiments/2026-10-31_pum_tree_latency_area/config.json) | `53c46e827d113afb57656beda042408d9e0bf9bd` |
| [30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/README.md) | `906761a0849178d50f40a28bbf041af1b56f14f0` |
| [30_experiments/2026-10-31_architecture_sec_tec_frontier/VSC_TASK.md](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/VSC_TASK.md) | `20ee39c50da6f59ddfc79d814222b7107722b4f0` |
| [30_experiments/2026-10-31_architecture_sec_tec_frontier/config.json](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/config.json) | `b2852eedf301e7ec8576f3b1c0b7dc0160452d78` |
| [30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md](../../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/ANALYSIS_KO.md) | `f63118d086e4f924c1eaa1e7661580831f4d2d0f` |
| [30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json](../../30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/postrun_audit_receipt.json) | `bc48e669f19cde0d5cd85afb52aa31f0a0eb364d` |
| [30_experiments/2026-10-31_architecture_sec_tec_frontier/design.py](../../30_experiments/2026-10-31_architecture_sec_tec_frontier/design.py) | `08ad98c76b95bd4074ac4a0c59956fe71024a81d` |

Writes are limited to this dated synthesis and an additive clarification inside PROPOSED EXP31-03. Removing that inserted clarification restores the original queue exactly. RESEARCH_CONTEXT,00_core,CURRENT, original experiment state/data/budgets, earlier proposals and scheduler remain unchanged.

**Single next-day review:** approve the bounded inherited-state/provenance Stage0 slice within EXP31-03, before its broader hierarchy quality/latency/area launch.
