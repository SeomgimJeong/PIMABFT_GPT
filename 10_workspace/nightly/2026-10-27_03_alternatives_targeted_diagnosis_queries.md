# PIEC Alternative Search — targeted queries for first physical-lane diagnosis

- **Date:** 2026-10-27, Asia/Seoul.
- **Pass/status:** 03 Alternative Search — **PARTIAL: October27 Explore is missing**. October27 Stress arrived during drafting and was read in full; it is itself PARTIAL.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main only.
- **Initial read head:** 40ffc62668d4530cd6de4ccc4f906c601768c388. **Reconciled head:** 8da0d629218bd90fb7916cd183006ddbbb1da83a; the intervening commit added only tonight's Stress report.
- **Disposition:** conditional deductions and PROPOSED alternatives. No proposal is promoted to CONFIRMED; this report is the sole write.

## 1. Finding and source coverage

**Two genuinely competitive alternatives were found, conditionally.** Both target the cost and availability of first diagnosis rather than change checksum coefficients:

1. **Sequential coordinate queries:** preserve the original raw group, query one suggested coordinate on a different compatible owner, and use a third owner only after disagreement. This removes the need for a feasible second complete group map and can avoid a full replay on a useful hint.
2. **A trusted exact-reference query:** let a qualified host/sidecar reproduce one native coordinate. A positive mismatch can identify its complete physical producer without another compatible wide PIM engine. This trades replay hardware/steering for a much stronger reference-semantics and trust obligation.

The first is a scheduling/retention refinement of established comparison diagnosis. The second changes the authority supplying the independent observation. Neither is claimed novel or native-validated.

At the initial snapshot no October27 reports existed, so a targeted lookup of October26 Explore/Stress and synthesis supplied the latest available candidate and its review history. October26 Explore is now present; its first-diagnosis proposal was read in full. The older Stress/synthesis retain their original PARTIAL coverage labels. They did not consume a predecessor that was absent at their snapshots. Tonight's newly arrived Stress was then incorporated; the absent October27 Explore is not treated as reviewed.

### A material update beyond the unchanged canonical summaries

The directly CURRENT-linked [QUEUE execution reconciliation](../../30_experiments/QUEUE.md#2026-10-26-daytime-execution-reconciliation), blob5628ec66bd49612bf0b3c5eaca2bec1052cc7ea9, reports selected latest-r3/common software stages **DONE**. Relevant slices include:

| Slice | Current execution-ledger claim | Remaining boundary |
|---|---|---|
| EXP-20261024-01 r3 Stage0/1 MODEL | 19,899 logical checks;5,778 MAC-fault records plus27 controls | Native containment, limbs, verifier support and cost OPEN |
| EXP-20261026-01 postdiagnosis MODEL | 1,282,419 pure-erasure checks;25,272 faulty policy records plus45 controls | Physical diagnosis GIVEN; native routing OPEN |
| EXP-20261024-02 migration MODEL | 13,936 logical plus2,112 transfer records;46 boundaries | Native acceptance/encode/commit/source retention OPEN |
| EXP-20261026-02 complete-slot MODEL | 6,174 windows plus12 adverse controls |72 outside-envelope CONTIG wrong accepts retained; actual footprints/cost OPEN |

The ledger also records other completed selected software subgates, with partial/native/unexecuted portions explicitly retained. These are **recorded results**, not independent validation performed here. No engine, result tree, manifest or nested queue-linked run was opened or rerun. Earlier nightly PROPOSED wording does not override these DONE slices. Conversely, their completion does not prove first diagnosis, native independence, universal zero-SDC, or FP/T/quality safety.

[October27 Stress](2026-10-27_02_stress_missing_explore_diagnosis_gap.md) makes the decision-relevant gap explicit: a persistent W-cell change and a permanent product-zero MAC can produce identical numerical observations. Repeated SEC location is therefore not an independent permanent-lane certificate while both causes remain admissible. Raw source qualification remains necessary in both alternatives below.

## 2. Comparison baseline and preserved objectives

Actual RESEARCH_CONTEXT v0.12/D20–D24 and CURRENT's opening objectives govern over its stale v0.11 file-list label:

- Three logical checksum rows per group; stored R widths13–17 and wider remain a study axis.
- PIM prediagnosis output-symbol SECDED, then independently known e1 erasure correction with rejection of up to two additional unknown symbols. Do not replace the latter by projected SEC.
- One permanently faulty physical MAC lane across all PUs and the full GEMV, including checks, resets, limbs, reconstruction, returns and retries.
- Raw W/R sole-cell persistence/recurrence remains a separate branch. No compound cell+MAC, whole-PU, arbitrary selector/control or RowHammer target is added.
- Shared x, original references, retained state, verifier, ordinary control and metadata retain declared healthy/protected boundaries.
- Initial FP8, checksum correction/retry and **one preselected metadata T** remain. No runtime statistics, representative substitution or compulsory second numerical tolerance is introduced. Empirical FP/T/quality calibration stays DEFERRED.

The latest available [October26 Explore](2026-10-26_01_explore_first_lane_diagnosis.md) proposes retaining two unmodified raw executions A/B under distinct compatible injective complete-owner maps, followed if necessary by one outside-owner disputed-coordinate query. Under its source/path/semantics assumptions it selects the correct native vector and conditionally attributes a manifested fault.

Let n=g+3 for the actual group's active data count g. Each F_j is the specified healthy native word for coordinate j, including its reset/prefix, source values, arithmetic order/format and capture semantics. A valid raw comparison need not satisfy exact H F=0; native rounding can prevent that linear identity. Diagnosis and numerical r3 publication are separate gates.

The candidate's important bottleneck is **global compatibility**: individual owner counts do not ensure a second diverse complete group map. A widest check executable on only one engine is a further bottleneck. Its logical incremental cost after an already eligible original A is up to(n+1)K terms, assuming each coordinate/query is one K-term dot. Real width, dispatch and source costs can differ substantially.

**Literature fact:** Bower–Sorin–Ozev discuss resource-diverse replay, three-resource resolution when there is no known-good checker, and the steering required by directed replay. They also identify indistinguishability of always-co-used resources and possible wrong-counter saturation. Their microprocessor mechanisms are prior art, not PIM feasibility or this report's proof. [Bower et al., *Online Diagnosis of Hard Faults in Microprocessors*, §§4.1.1–4.2](https://people.ee.duke.edu/~sorin/papers/taco07_diagnosis.pdf).

## 3. Alternative A — query coordinates sequentially instead of remapping the whole group

### 3.1 The positive-witness branch

**PROPOSED:** retain the unpatched production vector A and its injective complete-owner map p(j). A numerical alarm, SEC hint or heuristic may choose j; that suggestion is not diagnosis authority.

1. Reproduce F_j on a compatible complete owner q≠p(j), yielding Q.
2. If Q=A_j, the common value is F_j: at least one of the two owners is healthy. Certify this coordinate's value only; infer no lane health.
3. If Q≠A_j, the single faulty owner f lies in{p(j),q}. Query F_j on compatible t outside that pair. It is healthy by exclusion.
4. If T=A_j, identify q; if T=Q, identify p(j). Matching neither rejects the certificate. An unavailable compatible query also leaves diagnosis unresolved.

This uses the predecessor's pristine consumed-source, identical-function, protected-capture and complete-owner premises. A changed reduction tree, exposed shared limb/merge, dirty source, overwritten evidence or different prefix invalidates the inference. Multiple faultable producers for one coordinate yield a suspect set, not a singleton lane ID.

**Deduction:** a positive hint needs at most two additional coordinate executions for physical attribution. No second full injective group map is required: each query is a separate captured/reset execution epoch. The existing production map must still be valid.

### 3.2 A concrete availability advantage

Use four abstract coordinates with compatible owner sets

    O0=O1=O2={0,1,2},   O3={0,1,3},
    production p=(0,1,2,3).

There are six feasible complete maps, and all force coordinate3 onto owner3. A pointwise-diverse full second map is impossible. Yet after capturing A, coordinate3 can run sequentially on owner0, and, after disagreement, on owner1. It can be diagnosed without the missing global map.

This is a compatibility example, not a demonstrated four-row PIM command schedule or a new checksum code. Queries must actually reproduce the same F_j; minimum native dispatch can include extra neighboring work.

### 3.3 Diagnosis is not always complete recovery

If the suspect alternate owner q is diagnosed, it may have produced a different original coordinate k. Correcting only the hinted j can leave A_k wrong. Either:

- apply a separately valid numerical pure-erasure policy to the actual current coordinate k; or
- reproduce F_k on a now-known-healthy compatible owner.

Thus a positive hint costs at most two queries for diagnosis, but may require a third for full raw-vector repair. If q was an unused spare, it produced no original coordinate to repair. If p(j) is diagnosed, the healthy third observation already supplies F_j.

Do not publish the whole original vector after one matching query: other coordinates remain unexamined and the fault may be elsewhere.

### 3.4 Bounded scan and its worst-case bound

When a hint matches, try each remaining coordinate once on an alternate compatible owner, retaining earlier equality certificates. Stop at the first disagreement and resolve it with the outside-pair query.

If A contains any wrong coordinate j*, its owner is f=p(j*), so its alternate is healthy and must disagree. If every query matches, every A_j=F_j, but no positive lane diagnosis follows.

With n queryable coordinates and a third path for every possible disputed pair, **diagnosis needs at most n+1 additional coordinate executions**. Complete raw repair also fits n+1:

- A diagnosed production owner is repaired directly by the healthy disputed-coordinate result.
- If a diagnosed alternate owner produced k, an earlier equality certificate already establishes A_k when k was scanned.
- Otherwise one repair query is needed, but an unscanned k means the scan stopped by coordinate n−1, leaving room within n+1.

This worst-case logical count matches the full-B-plus-query bound while removing its global matching requirement. Serial launches may still lose latency to a batched B pass.

| Actual group | Full D2 incremental bound | Positive targeted diagnosis | Positive targeted raw repair | Complete scan/raw-repair bound |
|---|---:|---:|---:|---:|
| g29,n32 |33K|2K|3K|33K|
| g32,n35 |36K|2K|3K|36K|
| tail g7,n10 |11K|2K|3K|11K|
| tail g1,n4 |5K|2K|3K|5K|

These are unit-cost dot-term bounds after an eligible A, not native cycles, expected performance or a requirement to diagnose every group. A useful first witness can identify the global physical f for later groups under the continuing fixed-owner model.

### 3.5 Six-axis comparison with full-group D2

| Axis | Sequential coordinate queries |
|---|---|
| Fault coverage | Same conditional single-fixed-owner coverage; can work when a second diverse complete map is impossible. Still needs individually feasible alternate/third paths and the initial trigger. A unique wide owner is unresolved without another route. |
| Miscorrection / SDC | Wrong hints do not create positive false attribution under the premises. Equality is value evidence, not health evidence. Forgetting the diagnosed alternate owner's production coordinate is an unsafe repair shortcut. |
| Retry | Positive branch avoids a complete B pass. Full scan bounds logical work; restore matching accumulator/prefix state. No progress guarantee from repeating the same bad path. |
| Precision / T | Same stored C/R and single T. Exact raw word comparison is diagnostic evidence, not a second numerical tolerance or proof of FP erasure+DED2. |
| Storage / compute | Retains A, a value-certificate bitmap and a few query words instead of full A+B. Canonical R is unchanged. Native query tile size, wide limbs, source reads and per-launch latency can erase savings. |
| Complexity | Weaker global map requirement, stronger adaptive dispatch/retention bookkeeping. Complete query ownership, source qualification, bounded fallback and current owner-to-erasure translation remain OPEN natively. |

## 4. Alternative B — use a trusted exact-reference query for a difficult coordinate

**PROPOSED:** retain A_j, and obtain F_j from a genuinely qualified healthy host/sidecar implementation. If A_j≠F_j and the coordinate has one complete faultable producer p(j), that producer supplied an erroneous result. Under the single-fixed-owner model, this is positive observed-owner evidence independent of the hint's correctness.

A matching reference confirms only that value. With multiple faultable producers, a mismatch identifies only their set. Finite observations do not experimentally prove physical permanence; later erasure eligibility still relies on the continuing model, current mapping and numerical acceptance contract.

**Literature fact:** the original trusted DIVA checker comparison described by Bower et al. attributes an execution mismatch to the core because the checker is assumed resilient. This is the relevant authority trade-off; that paper does not establish a trusted PIEC host or singleton MAC ownership. [Bower et al., §3](https://people.ee.duke.edu/~sorin/papers/taco07_diagnosis.pdf).

This route can bypass a missing second/third wide PIM owner. It cannot bypass missing source or function qualification. In particular, a pristine host copy alone does not prove the PIM execution consumed pristine W/R: a sole dirty PIM cell can make a healthy MAC disagree with that reference and be falsely accused.

### Native function equality is the hard gate

An ordinary host dot, greater precision, a differently fused kernel or exact summation followed by final rounding is not automatically F_j. A small semantic control makes this concrete:

    products: (2^24, 1, −2^24)
    sequential FP32 accumulation: 0
    exact accumulation followed by FP32 rounding: 1.

Both are healthy evaluations of different arithmetic functions. Comparing them as if identical would create false diagnosis. The in-memory check used explicit Math.fround after each sequential addition; it is a deterministic encoding/arithmetic countermodel, not FP8 calibration or a native PIM measurement.

The reference must specify formats, rounding/fusion at every step, reduction tree, scale, saturation, subnormal behavior, reset/prefix and special-value/capture rules. Raw nondeterministic NaN payload or signed-zero behavior can make a claimed bit-equality profile ineligible. Do not silently replace equality with another uncalibrated tolerance.

**Standards/tool fact:** SoftFloat Release3e documents IEEE binary16/32/64/80/128 operations, selectable rounding and one-rounding fused multiply-add. Its interface is useful precedent for explicit software semantics, but supplies neither an FP8 kernel nor equivalence to a particular PIM execution. No library was installed or executed here. [Hauser, *Berkeley SoftFloat Release3e*, §§1,6,8.5](https://www.jhauser.us/arithmetic/SoftFloat-3/doc/SoftFloat.html).

### Cost and six-axis comparison

Let Q_H(j) include trusted source access, transport/roundtrip, exact emulation, capture and qualification. A useful positive query costs Q_H(j), compared with the full D2 incremental Σ_i c_i+Q_PIM. One K-term host query is **not** equal-time work to one K-term PIM query.

For K4096, one W8 row plus X8 represents8KiB of ideal source bytes; a21-bit R row plus X8 represents14.5KiB before packing, audits and metadata. Cached qualified sources may reduce transfer, but their protected storage is still charged. A larger minimum equivalent host kernel must be charged in full.

| Axis | Trusted exact-reference query |
|---|---|
| Fault coverage | Can diagnose a sole specialized wide engine without another compatible PIM engine. Alarm-only use adds no coverage when the production policy never triggers. |
| Miscorrection / SDC | Positive attribution is conditional on identical F_j, pristine actual PIM consumption, protected A and a singleton complete producer. An unqualified reference can falsely accuse a healthy lane. |
| Retry | One useful positive query supplies observed physical ID. A matching hint gives no diagnosis and adds cost before fallback. A full trusted scan is a separate, potentially expensive fallback. |
| Precision / T | R storage and single static T stay unchanged. Raw-reference correctness does not establish numerical r3 or FP erasure rejection. Native emulation qualification remains OPEN. |
| Storage / compute | Avoids a full B vector/replay on success, but adds trusted source/reference state and host/sidecar work and movement. No PIM throughput or energy benefit is measured. |
| Complexity | Trades PIM engine replication/steering for a specified trusted implementation, source/capture coverage and exact function delivery. Trust is an explicit architectural choice, not a free oracle. |

If one unhelpful query is followed by D2, its cost can exceed direct D2. If D2 is unavailable, calling it a fallback does not solve availability. A bounded trusted scan can find an A≠F when one exists, but costs up to n coordinate evaluations and requires a qualified whole-group publication route.

## 5. Screening alternatives that do not remove the gate

**Resource counters or binary group testing:** counters can order queries, but alarm frequency is not this exact certificate. Bower et al. explicitly permit wrong-counter saturation and describe always-co-used resources as indistinguishable. A negative known-answer probe also cannot exclude an arbitrary input-dependent permanent function: it may match all tested states and differ on an untested state. The noiseless positive-if-defective pool oracle needed for unqualified halving is absent. No new counter-threshold policy is adopted.

**Same-owner operand recoding:** a permanent product-zero implementation returns0 before and after homogeneous shifts/negations/permutations. For R=(3,5),x=(2,1), the healthy dot is11, while both faulty observations can remain0 after reconstruction. Recoding may be useful for a specified circuit catalogue, but is not an independent complete owner for the present envelope.

**Exact integer limb replay:** decomposing a22-bit coefficient into base128 signed-INT8-compatible digits can expand compatible owners, provided every limb stays on the alternate owner and exact assembly is protected. It is a precision adapter for either replay schedule, not a third diagnosis theorem. It adds limb dots, source staging, resets and reconstruction. General native FP decomposition can change F_j, and an FP8 lane is not automatically a signed-INT8 lane. A generous T does not establish bit identity. Retain this only if an actual width/access trace makes it worthwhile.

Yesterday's cost-directed erasure placement and migration interleaving are not new alternatives here. Their selected model slices are now DONE as recorded in QUEUE; they still do not supply independent first diagnosis or native routing/locality.

## 6. Checks performed and the discriminating next experiment

Only small in-memory abstract arithmetic/control checks ran:

| Model profile | Cases | Positive physical IDs | Full raw value proof without positive ID | Unavailable | Wrong ID/vector or query-bound violations |
|---|---:|---:|---:|---:|---:|
| Four-coordinate compatibility bottleneck |1,296|1,040|256|0|0|
| Seven homogeneous owners |294|175|119|0|0|
| Four-data/three-check compatible pools |294|189|105|0|0|
| Seven owners, last coordinate has only its production owner |294|132|0|162|0|

Total2,178 scan records. The last profile retains unsupported outcomes rather than silently supplying an extra wide owner. Maximum incremental queries including raw repair were5 at n4,8 for the two fully queryable n7 profiles, and7 in the incomplete profile. The displayed positive-hint branch was separately checked in4,075 records:960 positive IDs,2,940 matching/no-ID observations and175 unavailable cases. Supported positive branches needed at most two diagnosis queries and up to three raw-repair queries; a matching hint did not establish the whole vector.

For reproducibility, intended words were100+j, not a GEMV codeword. Production p(j)=j. The n4 case used the owner sets in §3.2 and all81 vectors of fault effects in{−1,0,1}^4, every fixed faulty owner and first hint. The n7 cases used six fixed functions: no error,+1 everywhere, zero return,+1 on even coordinates,+1 on odd coordinates,and+1 only on the last. Split compatibility used owners0…3 for data and4…6 for checks; the unavailable profile restricted the last coordinate to owner6. Query functions on each faulty owner used the same specified per-coordinate effect throughout the scan, including masking.

A separate815 unique host-hint records produced100 correct positive IDs and715 matching/no-ID observations, with zero false IDs; a matching record did not assert whole-vector correctness. These counts are finite abstract comparison receipts, not physical probabilities, a gate-fault catalogue, native diagnosis or a new completed repository campaign. The scalar FP32 order control and simple source/recoding boundaries are semantic illustrations only. No native kernel, emulator, server/GPU job or FP/T/quality study ran.

**PROPOSED next experiment, not executed or added to QUEUE by this pass:**

1. Pick one actual W coordinate and the widest R coordinate in a current native profile. Exhibit production and individual alternate/third query paths, source access, reset/prefix, every limb/merge/return owner and minimum equivalent dispatch. Also identify an eligible trusted-reference implementation or mark it unavailable.
2. Compare existing full D2, sequential positive-hint/full-scan and trusted-reference query under the same consumed-source/retention boundary. Include the compatibility bottleneck, wrong/matching hints, masked faults, faulty query owner with collateral original-coordinate damage, unique wide owner, dirty source and changed arithmetic function.
3. Record wrong physical attribution separately from wrong output publication, no diagnosis and unavailable/DUE. Require zero wrong supported attribution/publication while preserving matching/no-ID behavior; do not satisfy the goal by discarding every supported case.
4. Charge actual source bytes, native passes/tile padding, serial launches, host emulation, protected buffers and source qualification. Advance sequential queries only when real dispatch retains an advantage over batched B. Advance a trusted query only when its function/trust receipt is valid and total cost is competitive.
5. Keep numerical r3 erasure+DED2, current e1 mapping, one static T and stored-state repair as separate gates. For PuM, a transient corrected operation does not justify remembering a permanent physical lane; source-preserving replay and complete event recovery remain requirements.

## 7. Provenance and publication scope

Required context, all three00_core files and CURRENT were freshly fetched on main. Their blob identities match the previously fully read versions; unchanged bodies/priorities were reconciled through those retained reads. CURRENT was reviewed in full again. Workflow's unchanged operational rules were reconciled. This is explicit reuse of unchanged required inputs, not a claim that an unseen changed document was read.

October27 01/02 were initially absent. The newest available October26 Explore/Stress/synthesis were targeted for the missing candidate/history; their old coverage labels remain. When October27 Stress appeared, its body was read in full and canonical identities were fetched again unchanged. QUEUE is directly CURRENT-linked: its rules and new execution reconciliation were reviewed to avoid stale status claims. The whole queue was fetched, but no nested result links, engine code or run collection was inspected. No whole-tree, meeting, design or historical nightly sweep occurred.

| Input | Git blob SHA |
|---|---|
| 10_workspace/nightly/2026-10-27_01_explore_*.md | Missing at initial, mid-run and prewrite directory reads |
| RESEARCH_CONTEXT.md | dee7cf52550e2028729cf93469b6861b49f1b264 |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30 |
| 00_core/ROADMAP.md | ced269605c77d3ae6440e3e07d46d7b69d7970dc |
| 10_workspace/CURRENT.md | 9080731550111d87fb7f92009bb9552b2acb64b4 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 30_experiments/QUEUE.md | 5628ec66bd49612bf0b3c5eaca2bec1052cc7ea9 |
| 10_workspace/nightly/2026-10-26_01_explore_first_lane_diagnosis.md | e95fcfbfbbc7769ee68ed443a4e3973b15a82fcf |
| 10_workspace/nightly/2026-10-26_02_stress_missing_explore_checker_boundary.md | a0d1f35163c14277f45d97bc281fb6816d8c71e0 |
| 10_workspace/nightly/2026-10-26_04_summary_missing_predecessors_r3_gate.md | f70582a17cb7737cd029a1bc727c68448083f5b9 |
| 10_workspace/nightly/2026-10-27_02_stress_missing_explore_diagnosis_gap.md | a84246b7f9751442e20cf15f172d0b30352e27d0 |

Only this report is authorized for this pass's write. Its resulting commit, one-file diff and exact main readback are verified after saving. Completion of the report does not complete missing upstream review, establish scheduler activation, approve an experiment or alter the recorded DONE boundaries.
