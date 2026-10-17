# PIEC nightly Alternative Search — parity-gated authority and targeted recurrence checks

- **Date:** 2026-10-18, Asia/Seoul; heartbeat 2026-10-17T19:58:38.861Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `b09ce13d87fe0539cb44806eab4eaa6102e8ac3a`.
- **Status:** analytical alternatives; all new mechanisms **PROPOSED**. No implementation, campaign, approval, numerical calibration or canonical promotion.
- **Finding:** **yes, genuinely competitive conditional alternatives were found.** A small independent raw-parity predicate can gate storage-write authority without trusting the exposed wide P/Q evaluator. After an authoritative location/repair, the fixed same-cell recurrence model permits a targeted final raw-word check instead of another full scan. Two complete audit replicas offer a separate no-extra-code-bit alternative at twice the audit work.

These proposals change authority, redundancy use and audit scope. They do not merely rename the existing selective row patch, paired/bulk D2 scheduling or immutable snapshot. They retain checksum correction/retry and the user's single static numerical threshold direction.

## 1. Current candidate and what survived Stress

Tonight's [Explore](2026-10-18_01_explore_ordered_audit_selective_repair.md) proves a conditional historical storage certificate: if every protected operand capture precedes that location's raw audit capture, and a sole bit persists without a restoring write, a clean complete detector excludes corrupted earlier operands. A sequential scan need not be an instantaneous matrix snapshot. A positive authoritative cell witness additionally permits selective dependency replacement in the exclusive cell/MAC model.

The current [queue, EXP-20261017-01](../../30_experiments/QUEUE.md#exp-20261017-01--large-group-remap-and-selective-epoch-repair-gate) remains PROPOSED. Its integer reference has signed W8, per-column P=sum W_i and Q=sum iW_i, P16/Q16 through G16 and P16/Q24 thereafter. It uses full raw pre/post audits, one authorized corrective write/readback, fresh matching row/tile patches and a further full final audit after replacement work. For K32, L=(G+B_R)K logical bytes per scan, B_R=4 through G16 and5 from G32. A late positive repair branch has 3L, plus local verification/write/readback traffic.

Tonight's [Stress](2026-10-18_02_stress_audit_authority_selective_repair.md) found no counterexample satisfying the complete theorem. Two weakened implementations nevertheless fail:

- **False storage warrant from one MAC fault.** Pristine W=(1,0,...), P=Q=1. A persistent audit accumulator bit0 stuck0 makes the exposed P sum0 while healthy Q remains1. Reported syndrome(-1,0) suggests P:1→0; the same faulty validation approves it, faithful readback returns the wrongly requested0, and subsequent same-path scans keep approving invalid storage. This is a MAC-only misrepair, not a second injected cell.
- **Stale patch capture.** After a real W1:1→0 fault, correct repair restores DRAM to1. A patch reusing an old healthy buffer holding0 still computes0. Another clean DRAM scan cannot validate that stale computation. The actual patch operands must be captured after the repair or established equivalent.

The first weakness motivates Alternatives A/C; the cost of the third scan motivates B. **None fixes stale operands by adding another checker.** Every replacement kernel must invalidate derived operand/cache state, use the original x/profile, match the native F_i and complete its relevant captures before validation.

Keep the current scope: sole raw W/R bit, one-time persistence or same-cell/polarity recurrence after correct rewrite; MAC-only slices separate; no automatic joint cell+MAC, arbitrary selector/control, RowHammer, burst or permanent stuck-storage guarantee. Healthy/protected x, metadata, ordinary control, raw capture and retention remain explicit boundaries whose realization is OPEN. FP8 remains the intended direction; empirical FP/T/quality/correction work remains user-DEFERRED. No G or redundancy budget is selected.

## 2. Alternative A — independent raw parity gates a wide audit's authority

### 2.1 Construction and reason for the extra bit

**New proposal, using established parity:** at correct original encoding, store a reference bit

p0 = XOR of every raw bit in the encoded W/R group.

The covered image includes all physical W/P/Q bytes, including high/sign bits; it is not parity of decoded numerical values or only W. On the same trusted captured bytes used for audit decisions, a small independent XOR path computes

d = p0 XOR parity(captured W/R).

Capture and XOR are outside the exposed numerical/audit MAC fault domain. Expected parity belongs to a declared protected metadata boundary, with its real storage/protection cost charged. Do not calculate p0 anew from a possibly dirty source, or update it to make an invalid repaired image look consistent.

The purpose is **an independent permission predicate**, not correction from one parity bit:

- d=0 grants **no W/R write authority**, regardless of a provisional P/Q diagnosis.
- d=1 is positive raw-storage evidence in the declared exclusive fault-family model. A MAC-only fault cannot change correctly captured raw bits or this independent predicate. Thus the wide numerical audit path is healthy in this storage-only branch.
- Only then can the exact, otherwise eligible P/Q locator and legal one-bit reconstruction authorize the one W/R repair. Finish the full scan/global qualification before any write. Odd parity plus zero, ambiguous, multiple or unsupported P/Q evidence ends uncertain/DUE, without writes.

A clean raw parity check is a complete sole-bit detector for its covered captured image. With Explore's same-image, persistence and capture-order conditions, it supplies the **storage** historical certificate. It never certifies MAC correctness; the independent numerical mechanism remains necessary. A nonzero P/Q result with d=0 is an audit inconsistency, not a storage repair request. A conservative implementation may end DUE there; it must not silently turn that inconsistency into a diagnosis or write.

### 2.2 Conditional proof, including the Stress witness

Start from a correctly encoded group and correct p0.

**MAC-only branch:** storage is pristine. Trusted raw parity gives d=0 even if the P/Q evaluator returns arbitrary false records. The write gate stays closed. In Stress's example, the true raw column has three1 bits across W1,P,Q, so p0=1 and observed parity1; the fabricated P:1→0 warrant is denied.

**Cell-only branch:** the captured image is pristine or differs at the sole bit. One manifested raw-bit difference toggles parity, so d=1 whenever the event was captured. Under exclusivity no numerical MAC fault also exists. The correctly implemented exact P/Q evaluator therefore sees the genuine code syndrome and can locate the cell under its existing code/range/raw-bit proof. Its health follows from actual independent evidence and the stated model, not from the injected fault label.

**Late event:** if the sole bit changes after its capture, d may remain0. Provided relevant original operand captures were earlier, this is correct historical certification with potentially latent dirty storage, exactly as in Explore. Subsequent reuse requires fresh validation.

This narrows the trusted arithmetic from the complete widened P/Q path to a raw XOR gate plus the existing capture/comparison/controller boundary. It does **not** remove trust: a common exposed partial, faultable conversion or DMA path feeding both raw parity and P/Q can invalidate the argument. XOR implemented through the same faulty MAC lane is not independent.

### 2.3 Two cost variants; do not combine their savings for free

**Same-capture eager variant:** compute parity and provisional P/Q from each consistently captured column, but withhold all write authority until the complete parity predicate and global code qualification are available. Under cell-only evidence the provisional wide evaluation was healthy; under MAC-only it has no authority. This adds no full W/R read if the column buffer already feeds both operations. It still pays the baseline wide audit arithmetic on clean epochs. Retain the first suspect captured column while scanning the next column, or retain an equivalently checked compact warrant and global status. The simple two-column-buffer form reaches522 payload bytes at G256, versus261 for one column, before protection, indexes and retained task state. A saturated candidate count and any-invalid/unsupported status must cover every column: retaining the first warrant must not hide another failure. Multiple/inconsistent provisional witnesses set a bounded rejection flag rather than cause unbounded retention. An unconditional physical-write interlock remains closed until the full global parity gate and exact candidate qualification complete.

**Lazy localization variant:** perform only the trusted raw-parity scan initially. On odd parity, run a fresh full consistent P/Q localization scan before any restoring write. The observed storage event persists, so this second scan remains in the healthy-compute cell branch. This saves wide P/Q evaluation on parity-clean scans, but adds **one full L-byte locator read per odd branch**, plus the wide work then needed. It is not a free reuse of discarded column data; derive all localization equations and candidate checks from the fresh scan, without mixing first/second-scan observations.

For the reference code, one complete P/Q evaluation has 2GK W contributions before validation/locator overhead; parity costs O(L) byte folds plus a final bit-parity reduction. These are different operations, not comparable cycles. One bytewise XOR can fold each captured byte; an independent final popcount/parity reduction is still required.

Logical additional redundancy is **one bit per group**, not per coefficient/column. A practical isolated allocation of one byte per group has the following W-payload fractions at K32:

| G | W bytes GK | One-byte parity allocation / W |
|---:|---:|---:|
| 4 | 128 | 0.78125% |
| 8 | 256 | 0.390625% |
| 16 | 512 | 0.1953125% |
| 32 | 1,024 | 0.09765625% |
| 64 | 2,048 | 0.048828125% |
| 128 | 4,096 | 0.0244140625% |
| 256 | 8,192 | 0.01220703125% |

Bit packing can reduce payload; alignment, metadata transport, protection and write units may increase it. Existing R remains. This is not evidence of available OD-ECC capacity, nor a proposal to borrow packet metadata/Link ECC.

**Parity metadata faults:** the main proof declares p0 protected. If a separate comparator exposes p0 as the sole additional stored-bit target, a p0-only change gives odd parity with clean P/Q. The conservative branch above ends DUE and performs no W/R write. Do not invent a parity repair from a zero P/Q result unless the full code/representation proof supports distinguishing that case. Physical protection of p0 is not supplied by merely calling it metadata.

### 2.4 Precision and competitiveness limits

Raw parity detects a single physical bit regardless of numerical equality, signed zero, NaN encoding or discarded clean-range significance, provided all stored bits are covered. **That detection fact does not create FP local-repair capacity.** If rounded FP coefficients or numeric equivalence hide the bit from P/Q, odd parity must lead to uncertain/reload/DUE, not a guessed “parity-only” repair.

The concrete corrected branch here remains the declared exact integer code, with sufficient healthy widths and checked decoding. It does not establish native widened PIM audit execution or deferred FP8 validation. T remains a numerical recovery/acceptance policy; d is an exact code predicate and is not another task-tolerance threshold.

**Competitive condition:** choose this for evaluation when a small trustworthy raw XOR path is feasible but protecting the full wide audit arithmetic is expensive. Eager mode preserves read traffic; lazy mode trades fault-case rereads for lower clean audit work. One-bit parity is not novel; its use to gate repair authority under the explicit disjoint fault model is the derived composition.

## 3. Alternative B — after positive repair, watch the known cell rather than rescan everything

**New proposed schedule:** keep the initial unknown-location audits full. After a trustworthy full positive audit identifies the sole physical W/R cell c and a qualified repair/readback completes, replace the final whole-group scan with a fresh raw check of the repaired word or required physical read unit.

The sequence is:

1. Retain c's location and the complete authorized expected raw word, not merely the value last returned by an untrusted numerical evaluator.
2. Preserve/verify physical write-unit neighbors as in the original repair protocol. Spend the same one-write budget; pre-audit repair already consumes it.
3. Invalidate all affected outputs **and old operand captures**. Perform every required matching patch/replay with fresh post-repair operands and original x/profile.
4. After all relevant patch operand captures, read c's physical word through the trusted PIM-equivalent raw path. Require exact equality with the authorized expected word. No restoring write may intervene.
5. Any observed recurrence, mismatch, uncertainty, missing/invalid output or exhausted budget ends DUE; no second repair. All other numerical/publication gates still apply.

Use a fresh target-word check even for an R-only D2 fault in the conservative comparison. Its zero numerical replay follows only because D2 never consumed R; it is not a reason to claim a selective advantage over a baseline that also knows this.

### 3.1 Why the smaller check suffices in this model

After the authoritative positive audit, correct repair and neighbor-preserving write, every d!=c remains pristine throughout the remaining **same-site recurrence episode**. Only c can recur.

Let U_c be the last fresh post-repair operand capture influencing patched outputs and A_c>U_c the target raw check. If recurrence at c affected U_c, persistence makes it visible at A_c. Exact equality therefore excludes such a prior recurrence. An event after A_c can leave latent dirty storage but cannot change the already captured operands.

This is a direct specialization of Explore's causal certificate after the uncertain location becomes known. It is not evidence that the whole memory remains clean at release, that a weak cell heals, or that later epochs may omit their full scans.

It also cannot cure:
- an initially fabricated repair warrant;
- a stale pre-repair dirty operand buffer;
- a corrected/cached view different from PIM's raw source;
- an unverified neighbor modification;
- a watch read issued before the relevant operand capture;
- history erased by another scrub/write.

### 3.2 Exact boundary: same cell, not merely “one new cell at a time”

Take intended W_r=(1,1), x=(1,1). Cell c clears the first coefficient. The full audit locates it, and repair restores it. If a **different** cell d then clears the second coefficient before PATCH, the patch returns1 rather than2 while the c-only check passes. A full final scan would detect d.

That is outside the declared same-cell recurrence model. It demonstrates why this alternative cannot inherit a model allowing a newly selected location after each repair, even if no two cells are dirty simultaneously. General DRAM/VRT evidence is broader than the narrowly stipulated episode.

### 3.3 Seven-G traffic and fair baselines

Use K32 and tonight's packed integer layout. Common local write/readback/column/neighbor verification is excluded from **both** columns below and must still be added. Patch work is unchanged: S1=EK, S4=4EK, F1=EGK; F1 already uses the same exclusive-cell evidence and only one numerical replay.

| G | Full audit L | Current late branch 3L | Targeted W word 2L+1 | Targeted Q word 2L+2/3 | Illustrative16-byte read unit 2L+16 |
|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 768 | 513 | 514 | 528 |
| 8 | 384 | 1,152 | 769 | 770 | 784 |
| 16 | 640 | 1,920 | 1,281 | 1,282 | 1,296 |
| 32 | 1,184 | 3,552 | 2,369 | 2,371 | 2,384 |
| 64 | 2,208 | 6,624 | 4,417 | 4,419 | 4,432 |
| 128 | 4,256 | 12,768 | 8,513 | 8,515 | 8,528 |
| 256 | 8,352 | 25,056 | 16,705 | 16,707 | 16,720 |

All entries are bytes. A P word is2B, giving 2L+2 throughout. The word cases are logical traffic arithmetic;16B is an illustrative access unit, **not** an established LPDDR6 transaction. Real b may be larger, include gathers or depend on raw access support.

The late-branch saving is **L-b**, not a reduction in the two initial full audits or replay products. At G256,b16 it is8,336B, about33.27% of the three-scan term. Retention adds the expected word/address and ordering state. If native access needs a full-group read anyway, the benefit disappears.

**Competitive condition:** exact fixed-site recurrence and a trustworthy fresh small read are supportable. Preserve a full final scan as the broader-model comparator. This schedule is an alternative to the queue's explicitly required full final scan, not a claim that the queued job already implements it.

## 4. Alternative C — two complete audits must agree before any write

**New authority protocol using established duplication:** evaluate each consistently captured column twice with disjoint faultable owner dependencies. Each evaluation is the **complete** audit function: P/Q equations, full signed decoding, locator, legal raw-bit/range candidate checks and candidate validation.

Return a canonical record: CLEAN, UNIQUE(exact physical bit, old/new raw word, syndrome/candidate evidence), or UNSUPPORTED. Compare the full normalized record in the trusted controller.

- Negative historical certification requires both records CLEAN for every column.
- Positive authority requires agreement on the exact witness, completion of all K columns and exactly one global distinct bit witness.
- Disagreement, mixed/multiple witnesses or unsupported evidence grants no write and ends uncertain/DUE.
- Both replicas consume the same captured raw column. Separate array scans can introduce the split-P/Q temporal ambiguity already rejected by Explore.

**Proof:** under a confined sole arithmetic-owner fault, at least one complete evaluator is healthy. Identical records equal that evaluator's correct record. A healthy CLEAN on pristine storage therefore blocks Stress's false P:1→0 candidate; if the bad evaluator masks its fault and agrees, the agreed answer is still correct. Real cell-only cases have healthy arithmetic in both paths and retain the existing code qualification.

This does not mean placing P on one owner and Q on another is sufficient. A shared exposed decoder, partial, recombiner or validator feeding both records defeats the premise. Shared raw buffers, comparison, write inhibition and control retain explicit healthy boundaries; physical placement/protection remains OPEN.

### 4.1 Cost and availability

No extra stored code bits or W copy are required. A column buffer of G+B_R bytes can feed both paths, preserving one logical array fetch. **Internal delivery twice and audit arithmetic twice are charged.** With one P and one Q contribution per W value per replica:

| G | Logical raw scan L at K32 | Single audit contributions | Dual audit contributions |
|---:|---:|---:|---:|
| 4 | 256B | 256 | 512 |
| 8 | 384B | 512 | 1,024 |
| 16 | 640B | 1,024 | 2,048 |
| 32 | 1,184B | 2,048 | 4,096 |
| 64 | 2,208B | 4,096 | 8,192 |
| 128 | 4,256B | 8,192 | 16,384 |
| 256 | 8,352B | 16,384 | 32,768 |

Contributions are audit updates, **not** GEMV products or cycles; candidate/range/bit validation and local repair checks add work. At G256 the clean two-scan path has65,536 dual contributions, and the original three-scan late path98,304. Raw scan traffic remains2L/3L only if capture reuse is actually supported.

This is fail-stop on disagreement. Persistent reevaluation on the same pair need not progress. A third complete evaluator on a certified independent owner could provide a separately costed availability option, but it is not free and is not adopted here. No MAC-only fault is injected at a repair site that a solitary fault cannot cause execution to reach.

Identical healthy evaluators still agree on an inadequate encoding. Duplication does not fix rounded FP R collisions, numeric signed-zero aliases, ignored physical bits or an unsupported native width. T is unchanged; exact structural audit checks remain separate from numerical tolerance.

**Competitive condition:** suitable independent audit execution resources exist, extra array bits are undesirable, and twice the audit work is cheaper than a separately hardened wide auditor. It covers the authority weakness through agreement rather than A's independent storage predicate. It may sacrifice availability on a MAC fault that the main D2 computation could otherwise recover.

## 5. Compare all six requested trade-offs

| Direction | Fault coverage | Miscorrection / SDC | Retry behavior | Precision / T | Storage / compute | Implementation |
|---|---|---|---|---|---|---|
| Current ordered full audit + selective patch | Sole persistent W/R bit; same-cell recurrence; separate MAC contract | Safe with trustworthy complete raw auditor; Stress falsifies same exposed P path as its own warrant | One write/patch round; full final scan; bounded DUE | Exact packed integer reference; native FP/bit code and T adapter OPEN | 2L clean,3L late plus local traffic; row patch retains inputs/raw outputs | Complete trusted audit, same image, capture ordering, fresh matching patch required |
| A: parity-gated P/Q authority | Same exclusive cell/MAC slices; raw bit detection independent of numerical equality | Independent parity prevents MAC-only P/Q false writes; parity is not a locator; unsupported code must abstain | Cell path uses existing repair/patch budget; MAC inconsistency gives no write; lazy mode adds locator scan | Raw structural bit predicate, no new task tolerance; local FP repair still unproved | 1bit logical/group; XOR over captured bytes; eager retains wide work, lazy adds L on odd branch | Smaller independent trusted XOR path and protected expected parity; binding to actual captures essential |
| B: known-cell final watch | Same current-output guarantee only in fixed-site recurrence episode | Exact word equality catches prior same-cell recurrence; initial false warrant/stale operands remain fatal | Same write/patch limit and DUE; later epochs still need full unknown-site validation | Raw expected-word equality; T and native F_i unchanged | Late3L→2L+b; same patch/input/output retention, small expected-word state | Raw small-read support and capture order; different new cell invalidates reduced scope |
| C: dual complete auditors | Sole confined arithmetic fault may affect one evaluator; original storage-code coverage | At least one healthy complete record; exact agreement prevents false authorization | Mismatch/DUE with no writes; same-path reset does not heal; third evaluator extra | Exact code rules retained; matching a bad FP code is still bad | No new code bits; same array capture, twice arithmetic/transport | Two disjoint complete graphs, canonical-record comparison, global witness count/write inhibition |

A and C are alternative ways to establish authority; B presupposes authority and can be evaluated alongside either. Do not silently stack their most favorable ledgers. For example, lazy A plus B on a late odd branch uses **pre parity L +post parity L +locator L +target b =3L+b**, plus parity metadata reads and local verification. It does not also retain eager A's no-extra-locator-read saving.

Known-answer MAC probes were screened but do not establish health when they pass. A new CRC/SECDED code could improve broader raw-code coverage, but its evaluator still needs trustworthy placement; simply renaming a sidecar does not solve Stress's authority witness. Whole-image immutable staging remains a comparator, not a mandatory feature: it needs GK protected W bytes and still needs correct validation of the consumed image. Detector-plus-external-reload trades localization for an authoritative pristine source and bulk writes; that source/transport is not established here, so it is not ranked above the three concrete alternatives.

## 6. Literature facts and standards boundaries

**Prior-art facts:**

- NASA/JPL's Dependable Multiprocessor explanation describes parity as information redundancy and distinguishes two replicas detecting disagreement from three-way correction. This supports the basic mechanisms, not PIEC's parity-gated exclusive-family proof or native cost. [JPL, “An Approach to a Solution,” parity/replication discussion](https://www.jpl.nasa.gov/nmp/st8/tech/eaftc_tech3.html).
- NASA's2024 HPSC whitepaper describes main/shadow dual-core output comparison; mismatches typically prevent memory writes and halt the pair for fault handling. This is direct comparison-before-write precedent. It does not establish two independent PIM audit evaluators or an IEC safety-integrity claim. [Primary whitepaper, p5, “Dual Core Lockstep”](https://www.nasa.gov/wp-content/uploads/2024/07/hpsc-white-paper-tmg-23jul2024.pdf).
- Intel's S7200AP/HNS7200AP technical specification distinguishes demand scrubbing after detected read errors from patrol scrubbing over memory. This is precedent for distinguishing location-directed maintenance from global searching. Its ECC writes are not the proposed read-only final watch, and its DDR4 capabilities are not LPDDR6-PIM capabilities. [Official specification, §4.1.2](https://cdrdv2-public.intel.com/840851/S7200AP_HNS7200AP_TPS.pdf).
- AVATAR documents changing active weak-cell populations and newly vulnerable locations, and combines local row refresh upgrades with scrubbing. It therefore warns against extending B's fixed-site episode to general DRAM behavior. No measured cadence/rate is transferred. [Author paper, §§III.E–H,V](https://memlab.ece.gatech.edu/papers/DSN_2015_1.pdf).
- BEER discusses charged/discharged true/anti-cell behavior and how on-die ECC changes observable errors. Raw capture equivalence remains a prerequisite for every candidate; an ECC-corrected host view is not automatically the PIM raw image. [Primary paper, §§2–3,5.1](https://arxiv.org/pdf/2009.07985).

**Standards discipline:** RFC3385 is explicitly **Informational**, not an Internet standard; its code selection discussion depends on polynomial, block length and error model. It is useful context against importing checksum error probabilities or choosing a CRC for an assumed channel; no network BER or checksum performance is a PIEC result. [RFC3385, status, §§1–3](https://www.rfc-editor.org/rfc/rfc3385.html).

The repository's attached LPDDR6 and LPDDR6-PIM documents remain dated context, including a PIM proposal draft with unresolved fields. Neither packet/Link ECC descriptions nor error-status reporting proves a raw XOR path, complete independent auditor, fresh target read or reusable array budget. No final-standard capability or compliance is asserted.

**Our deductions/proposals:** using a raw parity predicate to gate wide correction authority under the mutually exclusive slices; eager/lazy authority cost variants; specializing the final audit to a positively known recurring cell; and complete-record dual audit qualification. Parity, duplication, directed maintenance and checksum repair are established. No novelty claim is made for them.

## 7. Isolated checks actually performed

No repository experiment, native codec, MAC simulator, server job, FP threshold/quality study or heavy campaign ran.

- **Raw parity predicate:** one-column signed-byte fixtures W_i=((71i+195) mod256)-128 at G4 and G256, with correct P16/Q16-or24. Serialized bytes were W row bytes followed by little-endian P/Q. Each physical bit was toggled once in an independent copy. The64+2,088=**2,152 manifested bit mutations** all toggled the raw parity predicate; zero misses. Clean predicate0 and a parity-reference-only flip giving1 were checked. These are static code identities, not retention exposures or a fault-rate denominator.
- **Stress false-warrant gate:** for raw W=(1,0,0,0),P=Q=1, stored/observed parity is1 and d0. The reported faulty P:1→0 candidate is denied. A dual record pair [CLEAN,UNIQUE(P1→0)] is also denied. This tests the permission decision on Stress's derived records; it is not a new physical accumulator simulation.
- **Known-cell timing:**180 discrete tuples enumerated a fresh post-repair use cut U, a later raw check cut A>U, and a persistent recurrence cut tau. Accept iff recurrence was not yet visible at A. Zero accepted cases had recurrence early enough to affect U. This is a small logical ordering check, not measured timing.
- **Necessary negative controls:** a different post-repair cell in W=(1,1) yields patch1 instead of2 while the original target still reads1; a stale captured0 still yields patch0 despite repaired/raw-read1. Both demonstrate named ineligible contracts, not counterexamples to the qualified alternatives.
- **Seven-G arithmetic:** independently calculated L,3L,2L+b, one-byte parity/W fractions and single/dual contribution counts displayed above.

These receipts check the new equations and gates only. They do not establish raw path availability, capture ordering, protected metadata/buffers, code qualification for FP8, controller implementation, hardware latency/area/energy or complete physical lane coverage.

The earlier DONE cell campaign's244,480 primary policy records, zero wrong publication/misrepair and5,376 recurrence DUEs, and the separate MAC Stage0/K32 totals10,710 physical executions/19,725 paired outcomes, remain their reported exact-integer evidence. No new mechanism inherits those DONE results. EXP-20261017-01's planned denominators remain proposals, not executed evidence.

## 8. Decision-changing review and proposed checks

Evaluate at G={4,8,16,32,64,128,256}; larger affordable groups remain the priority. Do not execute deferred FP work or broaden the target faults.

1. **Authority path gate:** map raw fetch, XOR/reference bit, P/Q computation, candidate validation, write enable and readback. Reuse Stress's accumulator-bit0 warrant. A must produce no W/R write under the MAC-only witness while correcting a supported actual storage bit or safely abstaining. Check odd parity with zero/ambiguous P/Q and a parity metadata fault; never repair healthy W/R to make parity agree.
2. **Authority-versus-availability comparison:** at identical captured columns/code, compare a qualified trusted single auditor, eager/lazy A and complete C. Inject one supported persistent arithmetic-owner mode per reachable evaluation path; include shared-partial negative controls. Record raw reads, metadata/buffer traffic, wide audit work, denied writes, correct repair and DUE separately. A small checker is not automatically physically independent.
3. **Reduced final validation:** compare the original full final scan against B after the same authoritative cell witness, repair, original inputs and matching S1/S4/F1 patches. Place same-cell recurrence before readback, before/during patch and after the target check; permit no second write. Require identical supported current-output/DUE outcomes and separate latent storage. The deliberately different-cell counterexample must reject any broader claim.
4. **Freshness gate shared by all candidates:** force the old dirty operand capture to remain resident after repair. Reset-only patching must be ineligible; require a fresh postwrite capture or a proved equivalent current operand. Count the real native repair/read units and all in-flight work.

Keep the original full-scan baseline, word/16-byte/actual-native read units, and authority costs visible. B wins its scan term only if b<L and the same-site contract is accepted. A is attractive only if independently trusted raw XOR/protected parity is cheaper than trusted wide arithmetic or dual evaluation. C is attractive only if its complete independent paths and extra work are affordable; repeated mismatches cannot be labeled recovery.

These are proposed discriminating checks within this report, not a queue amendment, execution approval or claim of implementation. Only this report is authorized for writing by the pass.

## 9. Read scope and main source ledger

Required RESEARCH_CONTEXT, all three enumerated core files, CURRENT and both complete current-night reports were read from main. The group-size handoff was the first additional research input. Other fresh repository reads were limited to CURRENT-named AGENT_WORKFLOW, QUEUE's complete EXP-20261017-01 contract and the completed campaign README. Prior detailed run artifacts were not rerun or independently rehashed; their summaries retain their stated scope. No unlinked prior-night body, source-tree scan, reference-directory traversal or meeting survey was opened. External lookups were primary papers/official documentation.

Both current-night predecessors were available; no predecessor-missing PARTIAL status applies.

| Input path | Observed blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| 00_core/ROADMAP.md | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| 10_workspace/CURRENT.md | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | `f76965787673eabe286072f415fd53c2c9497490` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 30_experiments/QUEUE.md | `49065a2a9cb93e3b355e48064f390c9760fc1d02` |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| Tonight01 Explore, ordered_audit_selective_repair | `39888e2b47a736ae21105e2a7c4091f59c7503dc` |
| Tonight02 Stress, audit_authority_selective_repair | `62838952a9b0a3ed8639518c389e3bd78c8614cb` |

Only this dated Alternatives report is added. RESEARCH_CONTEXT,00_core,CURRENT,QUEUE,prior reports and completed evidence are unchanged. No proposal is promoted, branch/PR created or scheduler modified. Main head and exact report readback are checked before reporting successful handoff.
