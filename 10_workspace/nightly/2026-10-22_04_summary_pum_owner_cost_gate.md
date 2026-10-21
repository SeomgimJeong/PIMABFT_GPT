# 2026-10-22 — PuM complete-owner and cost gate

**04 Synthesis / Experiment Planner · COMPLETE predecessor coverage · proposals only.**

Main read head: 9ad8344f17b0eeb9f0f3e04f58bf6184d191d991. The October22 Explore, Stress and Alternatives reports are all present and read in full. This synthesis follows the October21 daytime PuM-operation/erasure handoff, preserving the larger-G guarantee/cost priority. It does not select a PuM architecture, extend confirmed faults, validate FP8, or authorize execution.

**Decision:** first construct and audit one destructive G4/K2 operation schedule, complete owner graph and cost ledger for three candidates. Prefer compact W8 plus protected sidecar checks as the leading cost hypothesis, keep singleton-column PuM as the transparent containment reference, and test pair-vector/four-check ownership when owner count is the binding constraint. The decisive uncertainty is whether copies, check delivery, retained outputs and recovery preserve the promised whole-lifetime fault footprint at affordable physical allocation and protection cost. Another abstract decoder sweep cannot answer this.

## What survived the night

| Assumption or claim | Synthesis disposition |
|---|---|
| Two scalar checks correct one arbitrary erroneous augmented coordinate, including a check output, under exact arithmetic | Credible conditional algebra. H=[(1;i)\|-I2] has nonzero, pairwise independent columns. It needs ONE complete physical-model owner to affect at most ONE augmented coordinate over the entire codeword lifetime. |
| A vertical compute column can process its coordinate's K products serially without horizontal reduction | A concrete proposed mapping, with COPY/MAJ/NOT and signed-x arithmetic spelled out in Explore. The graph implication survives; row allocation, destructive preservation, readout independence and electrical containment remain OPEN. |
| “One bad compute resource” automatically means one bad final coordinate | Falsified for the resource-reuse proxy: the same resource may touch P/Q or data+checks at different times. Reset does not heal a persistent compute defect. |
| Zero residual after correction proves that the result is right | Falsified by an actual accumulator-update proxy. A wrong valid codeword can be produced. Rechecking is useful only inside the supported error family and freshness contract. |
| Remembered physical owner plus trustworthy current mapping enables known-erasure recovery | Credible conditional rank statement. It needs an independent first diagnosis/validity argument. A cached old coordinate mask is unsafe under ordinary remapping; remembered location contains no missing values and creates no automatic checksum-storage saving. |
| A uniform wide PuM source image is cheap because r/G is small | Unsupported. Widening every W to the check width can dominate the source image, before scratch/protection/full-row allocation. This is a construction cost, not an architecture lower bound. |
| Protected sidecar checks or pair-vector owners are real alternatives | Yes, conditionally. A changes trust/transport and avoids widening W; V changes the allowed error family and owner demand at four-check/two-phase cost. Neither follows merely from changing coefficient values. |
| Complemented execution protects arbitrary primitive faults | Rejected as a general claim. It detects some constant-return modes, but a consistently inverted primitive output can still pass complementarity. Keep as a narrow detector/control. |

Confirmed scope is unchanged: post-encode raw W/R sole-cell corruption, one-shot persistence until genuine repair versus same-cell/fixed-polarity recurrence after correct rewrite; separate MAC-only analysis. New PuM accumulator/primitive proxies, widened images and their mapping assumptions are explicitly PROPOSED extensions, not adopted native coverage. Shared x, ordinary mapping/control, references/checker, retained buffers and release logic are healthy/protected boundaries with implementation/cost OPEN. No selector/address, joint cell+compute, multi-cell/burst, permanently stuck storage or RowHammer guarantee is added.

## The two decisive counterexamples

### Shared check computation defeats unqualified scalar SEC

Use G4,K2, W1=(1,0), all other W=0, x=(1,0). Correct v=(1,0,0,0;1,1). A sole reused accumulator resource forces bit0 low after reset and EVERY signed-x-bit term update. If it computes P then Q, received v=(1,0,0,0;0,0), s=(1,1). An unqualified T=0 scalar decoder interprets this as y1 error and deletes the healthy data value, yielding a wrong valid all-zero codeword.

If the SAME faulty resource computes y1,P,Q, all six returned coordinates are zero before decoding: wrong output, zero residual, no trigger for any nonnegative T. This is one physical-model compute fault with a larger temporal footprint, not three injected symbol faults. Sources remain pristine; a numerical alarm grants no storage-write authority.

The first P/Q-only case initially has correct data. A threshold >=1 can accept that correct data with damaged checks; it is not a proof of current data SDC for every T. The all-shared witness is the stronger threshold-blind boundary. Both attack reuse mappings, not the proven singleton-support theorem, and neither establishes an LPDDR6/PuM device failure rate.

### Remembered location needs the CURRENT support

The same persistent compute resource, under old map {y1,y3} and W1=W3=(1,0),x=(1,1), yields y0,P2,Q4,s=(-2,-4). After a legitimate remap to {y2}, W2=(1,1),x=(1,1) gives the SAME observation. Using stale {1,3} repairs to (1,0,1,0;2,4), which is valid but wrong. Current {2} restores (0,2,0,0;2,4).

No address fault or second bad owner is needed. Protected physical-owner identity, mapping version/current dependency graph and diagnosis validity are necessary. A rank-invertible known mask does not establish that the mask is true. With three known scalar coordinates, two scalar checks cannot generally reconstruct all values.

## Ranked directions — at most three

| Rank | Direction | What it buys | Price, boundary and decision-changing observation |
|---|---|---|---|
| 1 | **A: compact W8 PuM + protected independent sidecar P/Q** | Keeps data PuM B8/A13 at K2; avoids wide W planes. Canonical R*x checks come from a separate protected route. | Adds trust, 2K wide MAC updates, R/x delivery, conversion, synchronization and retention/protection. R storage remains exposed. Advance only if a concrete independent route and full allocation/transport ledger retain the width benefit. If P/Q share the exposed defect, the witness returns and A loses its broad interpretation. |
| 2 | **S: all-PuM singleton augmented owners** | Direct r2 exact correction, simple complete-footprint statement, no extra sidecar compute trust for checks. | G+2 distinct complete owners; W/P/Q common width16/24, copies/scratch/readout protection. This is the reference when sidecar independence is unavailable. Any real shared return/copy dependency must appear in F_d and may invalidate SEC. |
| 3 | **V: two-component owners + four scalar checks** | N+2 owners with N=G/2, corrects one arbitrary designated pair-vector owner; can reduce owner demand and sometimes width. | Four checks, two phases, two source banks, phase-one retention, deeper row allocation. Not arbitrary two-symbol correction. Advance only when actual pair footprints and packing/owner savings pay for those costs. A resource straddling blocks is outside the guarantee. |

This order prioritizes an informative cost comparison; it is not a selected architecture or a finding that more trust is free. If sidecar protection/independence cannot be justified, S becomes the working reference. V is competitive when owner availability/packing is the constraint; owner count alone is insufficient to rank it.

V uses u_g=(y2g-1,y2g), P=sum_g u_g,Q=sum_g g*u_g, with H blocks [I2;gI2],[-I2;0],[0;-I2]. Each owner block has rank2 and every two-owner union rank4 over exact rationals, permitting one unknown block error. The scalar coordinate count is G+4. A P-owner fault corrupting P0/P1 is correctable; a sole resource straddling P0/Q0 can alias a data block. First diagnosis and two known erased blocks are different information conditions.

Complemented/stage-checked execution is a restricted comparator rather than a fourth ranked direction. Correct primitive duality requires complementing ALL primitive inputs, constants, masks and initialization/carry state, not evaluating ordinary GEMV(~W,~x). An alarm needs a verified checkpoint/healthy route or DUE; doubling logic alone does not identify the correct rail.

## Operation map and precision/cost obligations

The proposed tile follows source storage -> COPY/staging -> mask/constant/carry initialization -> signed bit-serial MAJ/NOT arithmetic -> partial accumulation -> retained data/check returns -> diagnosis/repair/replay. K is accumulated within each owner's column, not via an assumed free cross-bitline reduction.

| Stage | Fault/propagation question | Required response/evidence and cost |
|---|---|---|
| Original W/R storage | A post-encode raw bit can affect later operands; high/sign/extension bits differ by resident representation | Independent original raw information, full coverage and genuine write/readback. Output correction is not source repair. Charge references/checker/full scans/physical writes. |
| COPY/staging and constant/carry rows | Does one affected resource feed several final data/check coordinates or overwrite still-live inputs? | Explicit destructive row program, liveness/copy/restore counts and complete descendant union F_d. Row-wide x/control remains protected. |
| MAJ/NOT/shift/accumulate | Can a transient primitive or persistent accumulator fault stay inside one allowed owner? | Inject at actual operation updates, not final syndrome; distinguish model classes/persistence. Reset does not heal persistent compute faults. |
| Return/retention/sidecar | Do saved results, check delivery or reuse enlarge the owner footprint? | Versioned protected retention and actual return graph; sidecar independence explicit. No native electrical containment inferred from logical columns. |
| Correction/erasure/replay | Which support/owner is independently known, and do repaired operands replace all dependent results? | Fresh current diagnosis/map, exact rank, bounded replay on healthy route or DUE. Numerical owner evidence never authorizes W/R writes. |

Exact future reference only, T=0: original W8,x signed4, ordered x-bit terms (1,2,4,-8), K2. S uniform B16 through G16 and B24 from G32; V B16 through G32 and B24 thereafter. Full physical-source ranges require A=B+4+ceil(log2 K), hence A21/29; A's W8 path uses A13. These are not FP8 checksum precision choices. A protected checked64/BigInt checker validates exact arithmetic; all original physical source bits remain represented. Initial FP8 direction and one generous preselected metadata T are preserved, with empirical FP/T/quality DEFERRED.

The following are **constructed useful source bytes / owner count / symbolic row envelope**, K2. They exclude scratch q, additional allocator banks, physical full-row width/idle columns, packing, retention/protection and native command overhead:

| G | S uniform source bytes / owners / rows before q | A compact total source bytes / PuM owners / PuM rows before q | V uniform source bytes / owners / rows before q |
|---|---|---|---|
| 4 | 24 / 6 /117 |16 /4 /69 |32 /4 /149 |
| 8 |40 /10 /117 |24 /8 /69 |48 /6 /149 |
|16 |72 /18 /117 |40 /16 /69 |80 /10 /149 |
|32 |204 /34 /165 |74 /32 /69 |144 /18 /149 |
|64 |396 /66 /165 |138 /64 /69 |408 /34 /213 |
|128 |780 /130 /165 |266 /128 /69 |792 /66 /213 |
|256 |1548 /258 /165 |522 /256 /69 |1560 /130 /213 |

S rows=KB+B+3A+6; V rows=2KB+B+3A+6, with protected host phase-one retention or an extra A array rows. The +6 accounts for four x masks and two constants, not all destructive scratch. A additionally performs four wide MAC updates at K2 and stores/carries exposed canonical R. At G256 W8 alone is512B: S's1548B is3.0234375 times that payload, before full allocation. It is not a lower bound for every PuM implementation. V halves neither bytes nor row depth merely by reducing owners; its G32 width break deserves a separate ledger.

Literal scalar Boolean counts are632 MAJ+378 NOT at B16/A21 and888+522 at B24/A29; A376+234; V two phases double the scalar counts. COPY/init/restore/retention/transport are extra. No conversion of those counts into AP/AAP timing, energy, area or LPDDR6 performance is justified without a documented mapping. Empty unused bit planes do not automatically release full physical rows. OD-ECC redundancy reuse remains unimplemented; LinkECC/packet metadata is not free array capacity.

## Highest-information experiment handoff

**New EXP-20261022-01, HIGH, PROPOSED**, is appended to [QUEUE](../../30_experiments/QUEUE.md). Its exact configurations, deterministic fixtures, injections, capture cuts, trial counts, decision criteria and required artifacts are the execution contract. Daytime approval of Stage0 does not authorize later stages or older queued jobs.

1. **Stage0 construction/readiness gate:** generate G4/K2 row allocations and destructive COPY/MAJ/NOT traces for S/A/V; preserve every live operand, measure q, and derive complete-lifetime owner footprints and exact ranks from the actual graph. Compare healthy arithmetic/partial ranges to BigInt. Native command/row/sidecar assumptions stay OPEN when unsupported. Analytical full-cost ledger retains all seven G values. Target <=120s CPU execution, one worker,512MiB,10MiB; implementation time unknown.
2. **Stage1, separately approved:** mandatory shared P/Q, all-shared, stale-map, V block/cross-block witnesses; persistent bit0-low accumulator after reset/every term update on every supported owner,112 planned owner/fixture cases at G4; bounded one-operation MAJ/NOT/COPY controls, at most432 candidate/fixture/class/position/direction slots. Never edit final y/z/s as fault injection. A separately protected whole-tuple replay supplies a deliberately strong, fully costed first-diagnosis comparator; hidden injection IDs/gold cannot diagnose. Without that healthy route native first diagnosis remains OPEN.
3. **Stage2, separately approved:** exact raw-cell matrix on eight deterministic fixtures, both fixed polarities and four capture-relative cuts. S192,A128,V256 physical source-image bits at G4/K2 give36,864 planned initiating source slots before inactive/N/A/stop;24 clean episodes separate. Same-site recurrence is at most112 conditional slots after an ACTUAL correct rewrite. Full PRE/POST raw audits and full FINAL after repair; one qualified raw write/one fresh patch round maximum. RAW references, not numerical syndrome, authorize the restoring word write. R repair invalidates consumed check results as well. Candidate representations and computation hypotheses have separate denominators.

Stage1/2 combined proposed cap <=600s CPU, one worker,1GiB,50MiB, not a runtime estimate. Caps/failures preserve exact partial/missing counts; no automatic expansion. No stage ran tonight. No heavy Monte Carlo, long simulation, native hardware, server-specific benchmark or deferred FP work was attempted.

Required run root:
30_experiments/2026-10-22_pum_owner_cost/runs/EXP-20261022-01_destructive_schedule/<unique-run-id>/

Success requires exact healthy program equivalence, correct supported one-owner correction, ZERO supported wrong publication/misrepair/unauthorized or compute-only storage writes, current qualified diagnosis and full freshness/coverage/budget. Mandatory rejected mappings must reproduce their unsafe aliases. The cost winner remains undecided if geometry/protection/sidecar availability is unknown. Observed zero failure is not an iid fault-rate estimate or a proof of hardware support.

Existing EXP13/14/17/18/19/21 remain PROPOSED with their original statuses and constraints; this new PuM construction gate reflects the updated daytime priority without rewriting or executing those proposals. No newly proposed item is APPROVED. The original queue prefix is preserved byte-for-byte.

## Evidence limits and possible paper material

The completed integer campaigns remain their stated software evidence: primary cell244,480 records,5,376 recurrence DUE; MAC10,710 initial trials/19,725 paired outcomes, six supported candidates with zero wrong publication/DUE/storage writes. The linked completed README and current handoff were checked; individual campaign artifacts were not newly audited or rerun. These observations do not establish new PuM footprint, physical fault rates, native FP8 correctness or full cost.

Tonight's reports contain conditional algebra and small checks, not a new campaign: Explore's teaching operation/cost model, Stress's3132 singleton-delta and44,457 pair checks plus toy witnesses, Alternatives'11,310 block-union determinants/1072 abstract block decodes and primitive truth tables. Their denominators are different and are not pooled. This synthesis independently recalculated seven source/owner/row envelopes and eight full-adder truth cases, plus the four-coordinate/P/Q syndrome identities for clean, shared-check, all-shared and stale/current valid tuples. It did NOT execute the destructive program, native commands or proposed jobs; no new empirical performance/coverage result is claimed.

Potential paper claims/figures **only after validation**:
- A complete operation-to-coordinate footprint figure, including destructive copies, check delivery and recovery, paired with a precise conditional one-owner theorem. Abstract SEC/erasure algebra is not new by itself.
- An operation-level shared-check/stale-map witness showing why final syndrome recheck and unversioned erasure memory fail, clearly scoped to the implemented computational model.
- An all-G Pareto figure of full physical/protected allocation, copied/retained bytes, owner demand and actual clean/recovery work for S/A/V. Useful bytes/Boolean counts alone cannot support “low cost,” speedup or native-area claims.
- A fully specified independent-diagnosis versus remembered-erasure observation/cost plot. Any claim of fewer stored checks requires missing-value/recovery information and full budget evidence, not just a remembered location.

## Sources and read ledger

Primary-source check: [SIMDRAM full paper, §§2–5](https://arxiv.org/html/2105.12839v1) describes MAJ/NOT, destructive operand allocation and integer/fixed-point support; §5.6 identifies cross-bitline shuffle/reduction and floating-point limitations. Thus copying, retention and FP8 are explicit implementation obligations here. This supports the analysis boundary, not a PIEC native mapping. [Ambit engine](https://arxiv.org/html/1905.09822v3) was consulted as background; no new measured Ambit result or transferred reliability claim is used. A targeted PuDGhost PDF lookup was inconclusive for the searched term; it supplies no new factual premise here. The original reports' sources remain attributed there. Sidecar/vector proposals and the ranking are this synthesis's conditional design inferences.

All repository reads used main. Required context, all core files, CURRENT, queue handoff rules/latest entries, all three October22 reports, and the three CURRENT-linked active handoffs were read. AGENT_WORKFLOW was read as the context-referenced workflow; the CURRENT-linked completed README was checked for evidence limits. No unrelated repository or historical nightly-body scan. October20's previously recorded PARTIAL chronology is not retroactively changed by today's COMPLETE coverage.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.7 |8a632cb1e0a6921050299ad665699e5ffae17458|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|0e94f5ab19be3d149d4cd7f380efd204da671a17|
|00_core/ROADMAP.md|34365362179ec65cabece75a0d42387817a2ed9f|
|10_workspace/CURRENT.md|58dfb2e7f64de27f35c5fce926c7e128a758bac5|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md|0242cab5d7eefde128060961e0256f57f00d626b|
|10_workspace/active/2026-10-21_nightly_progress_review.md|90bd9d1919bb54cd0a72b7c84328ca050d5b85f9|
|10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md|f76965787673eabe286072f415fd53c2c9497490|
|30_experiments/QUEUE.md pre-update|525793830b11cb39ce3547c1c865a09a78821915|
|30_experiments/2026-10-11_single_cell_mac_recovery/README.md|ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|
|2026-10-22_01_explore_pum_column_fault_footprint.md|7aa28218185f3254680f704fdbe2a95dcfbc5464|
|2026-10-22_02_stress_shared_check_owner_erasure.md|1b1e208132e35c3b444fc751b03e6132269ebe99|
|2026-10-22_03_alternatives_sidecar_checks_and_vector_owners.md|546c212aa770162ef2767f29c3733ca0bffcc5f8|

Only this summary and the append-only queue addition are authorized outputs. Publication uses a single expected-head, no-force main commit, followed by exact two-file readback/diff verification; the task records the resulting commit. Context/core/CURRENT, old reports/results, experiment statuses, scheduler and branches/PRs are unchanged.

**Single next-day review item:** review EXP-20261022-01 Stage0's concrete destructive-row/complete-owner construction, especially whether the sidecar trust boundary and copy/retention allocation are implementable; approve/revise that gate before any injection pilot.
