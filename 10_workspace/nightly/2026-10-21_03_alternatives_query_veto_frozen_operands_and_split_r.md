# Alternative Search — separate query certificates, frozen operands and split checksum storage

- **Date:** 2026-10-21, Asia/Seoul; heartbeat2026-10-20T20:02:28.100Z.
- **Status:** complete Alternative-Search source review; conditional deductions and PROPOSED comparators only. Both current-night predecessors were present and read in full.
- **Main read head:** 561632cd6d143e48a3cb8803e24454558c5d0672.
- **Verdict:** **genuinely competitive alternatives found, conditionally.** A parity-only query veto trades much smaller retained history for alarm-time localization; immutable operand replay changes the source of later queries; disjoint checksum storage removes a concrete overfetch/multiplicity cost in the illustrative access model. None establishes native feasibility or a hardware winner.
- **Execution:** primary-source review, independent analytical reviews and isolated Boolean/coordinate/capacity calculations. No repository campaign, native FP8 codec, GPU/server job, T/quality calibration or benchmark.
- **Authorized write:** this report only, directly to main. No branch/PR, queue change, canonical promotion or schedule change.

## 1. What the alternatives must improve

[Tonight's Explore](2026-10-21_01_explore_final_operand_capture_certificate.md) proposes an independent fingerprint of selected final B operand captures, combined with fresh raw R. It keeps PRE and the default full postpatch FINAL audit. Its general T1 requires the selected capture of each location to follow all earlier actual captures still influencing retained outputs. Strict-batch T2 avoids retaining per-row histories because, with identical healthy A/B/query functions, a clean B witness makes the later disagreement-triggered cell query unreachable.

[Tonight's Stress](2026-10-21_02_stress_final_capture_query_closure.md) found no counterexample under those premises. Its useful boundaries are:

1. Ordinary FP reduction mismatch can create a legitimate query after clean B; a later sole W bit can then change that query and cause wrong exact selection. This defeats a mismatched-native extension, not strict T2.
2. Folding incidental W bytes from aligned R reads can count the same dirty W bit twice, canceling both parity and location.
3. PRE repair must invalidate actual prefetch/resident captures, not merely precede the arithmetic command.

The broader-query fallback in Explore §6 replaces old row fingerprint contributions with new ones, or retains a later full scan. The central alternative question is whether **separate acceptance certificates** can avoid maintaining one ever-latest indexed image, and whether changing operand lifetime or layout makes that easier.

The governing user priority is affordable larger G={4,8,16,32,64,128,256}, with all storage, numerical work, protected state, transfers and recovery counted. Small reference payload or zero modeled failures does not choose G. [Priority handoff](../active/2026-10-13_group_size_guarantees_and_cost.md), [CURRENT](../CURRENT.md).

The scope remains one raw stored W/R bit after correct encoding, persistent until genuine repair, with same-cell/fixed-polarity recurrence after rewrite. MAC episodes are evaluated separately. Healthy/protected x, original references, capture/control/verifier, retained buffers and ordinary mapping remain explicit implementation boundaries. No joint cell+MAC, selector/control, burst/multiple-cell, permanent stuck storage or RowHammer target is added. Keep FP8, checksum correction/retry and one preselected numerical metadata T; empirical FP/T/quality work remains DEFERRED. [Context](../../RESEARCH_CONTEXT.md).

## 2. Established facts versus new proposals

| Primary source consulted | Literature/standards fact | What it does not establish here |
|---|---|---|
| [Hamming1950, §§2–4](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf) | Subset parity detects a single bit; positional checking numbers provide single-error location. | The query-composition proof, protected state implementation and PIM commands below are our obligations. Parity is not a new code or a general locator. |
| [Reinhardt and Mukherjee, ISCA2000, §3.3.1.2](https://people.eecs.berkeley.edu/~kubitron/courses/cs252-S09/handouts/papers/p25-reinhardt.pdf) | A Load Value Queue forwards the leading execution's load address/value to trailing execution; that queue is separately ECC-protected. | Consistent input replay is established prior work. Its CPU architecture, ECC choice, transient-fault guarantees and performance do not transfer to PIEC. |
| [Caminiti et al., FSTTCS2011, §§3–4](https://drops.dagstuhl.de/storage/00lipics/lipics-vol013-fsttcs2011/LIPIcs.FSTTCS.2011.433/LIPIcs.FSTTCS.2011.433.pdf) | Accumulates access fingerprints with explicit repeated-access treatment under a different faulty-memory hierarchy model. | Their randomized/replicated-memory guarantees are not the deterministic singleton certificate used here. |
| [Towards ABFT for BLIS GEMM, PDF p.8](https://www.cs.utexas.edu/~flame/pubs/FLAWN76.pdf) | Discusses packing/checksum integration and warns that deriving checks from already corrupted packed input can give false negatives. | A staged copy is not a pristine reference. We still compare captured data against the correctly prepared original fingerprint. No BLIS performance is imported. |
| [NVIDIA CUDA Best Practices, §§10.2.1,10.2.3.2](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html) | Access coalescing and reuse affect actual transfers; shared tiles can avoid redundant source loads. | GPU access units are not PIM commands. The16B unit calculations below are explicitly hypothetical. |
| [IEEE754-2019 official scope](https://standards.ieee.org/ieee/754/6210/), [NVIDIA FP guide, §2.2](https://docs.nvidia.com/cuda/floating-point/index.html) | Arithmetic results depend on formats, operation sequence and rounding; compliant FP reassociations can differ. | Identical bytes or dtypes do not prove A/B/query function matching. None of these alternatives selects T or validates native FP correction. |

The new material is the **PIEC composition and cost comparison**, not novelty in parity, replay queues or split arrays. Repository LPDDR6 packet/link/array distinctions remain in force: no external metadata, Link ECC bits or on-die redundancy are assumed to be freely available protected storage. The context's PIM draft is not treated as a final standard or proof of a raw tap. Native access, buffers, independent paths and placement are OPEN.

## 3. Alternative A — separate query vetoes instead of replacing indexed history

### Mechanism: retain only B-row parity

Keep Explore's complete selected-B-plus-R global binary certificate unchanged. From exactly those selected B bytes, also retain

b_i = parity(selected B raw W row i), for i=0..G−1.

These are **actual captured-history bits in protected runtime state**, not new immutable original metadata. Do not change the original global p0/sigma0 reference.

For each later full-row query t of row i, compute q_t from the same original-format raw values that actually supply that query. The row must be a once-per-location selected capture covering every relevant operand use; a small immutable query buffer is one eligible implementation. Retain a sticky veto:

V = OR over queries t of (q_t XOR b_row(t)).

Do not update b_i after a query. Do not XOR query contributions into the global fingerprint or XOR their mismatch flags together. Collect numerical observations tentatively; no query-dependent release, irreversible diagnosis or storage write is allowed before the base certificate and query gates qualify.

Release requires complete global CLEAN, V=0, complete coverage/association and the separate numerical acceptance gate. A global positive follows its existing qualified repair route. A query mismatch with a clean base can instead end bounded DUE, or invoke a fresh full authoritative indexed locator before any repair.

### Conditional proof

Under the sole-bit/no-restoration assumptions:

1. Global selected-B-plus-R CLEAN implies its selected raw image is pristine. By the existing capture ordering, every earlier relevant original capture was pristine. Thus the retained b_i equals the original row parity even though it was collected at runtime.
2. A later queried row that contains a manifested changed bit differs from its selected B row by exactly that bit. Its parity comparison fails. A query not consuming that changed bit has clean operands.
3. Independent query verdicts are conjoined through V. Two repeated dirty queries both fail; they cannot cancel.
4. A later manifestation after the actual final relevant query capture can be latent storage damage without corrupting the retained numerical history.

This is our deduction. It requires the B-row parity and the global fingerprint to use **the identical selected values/visits**, with correct row association and independence from the exposed MAC path. An arbitrary old buffer or a read ordinal is not a certified B image.

If B was already dirty, equal dirty B/query parities do not help: global positive blocks release. Missing/inconsistent base evidence also blocks release. In the separate MAC-only branch storage is pristine; the raw gates do not authorize a W/R write and do not establish numerical correctness.

### Relationship to the Stress witnesses

Stress's late0x00→0x01 W-query event flips the queried row's parity, so this gate blocks that dirty query even though the old B image is clean. It removes the **storage-use dependence** on strict T2's query-unreachability argument. It does **not** make benign A/B/query reduction mismatches numerically eligible or identify which FP result is intended. Numerical matching, tolerance policy and actual ownership still need their own proof; an unmatched native implementation may remain DUE.

The aligned R supplement must still mask incidental W consistently. This alternative does not repair an already canceled/invalid base certificate. PRE/late repair must discard these records and invalidate all affected prefetched/resident operands. They cannot be reused as a clean anchor for postrepair patches, whose full FINAL audit remains mandatory.

### The changed trade-off

This is a detection-only protocol for later consumers. It retains no old indexed contribution, performs no old/new aggregate replacement, and cannot locate a newly dirty query bit by itself.

At K32:

| G | Added B-row parity payload | Explore's straightforward row-index directory | Same directory tightly bit-packed |
|---:|---:|---:|---:|
| 4 | 1B | 8B | 7B |
| 8 | 1B | 16B | 13B |
| 16 | 2B | 32B | 28B |
| 32 | 4B | 64B | 60B |
| 64 | 8B | 128B | 128B |
| 128 | 16B | 384B | 272B |
| 256 | 32B | 768B | 576B |

The second column is ceil(G/8); the others store each row's actual global-label parity/index contribution, using the report's m={12,12,13,14,15,16,17}. Byte-aligned records occupy G×ceil((m+1)/8), and tightly packed fields ceil(G(m+1)/8). These are illustrative implementations, not information lower bounds. A proven one-candidate streaming schedule may retain fewer records. Strict T2 itself needs **zero** query directory and remains cheaper where all its premises hold.

The32B at G256 is working state, not32B of newly free redundancy. Byte-per-row storage would cost256B. Association, coverage, protection, reads/writes and the global accumulator are additional. Each row parity can be formed alongside the selected B fold, but requires protected state updates. Each query requires K raw-byte delivery/parity work; it adds no source-array reread only if its actual complete raw capture is already exposed. Sparse/zero-x kernels that skip coefficients must supply the missing bytes or be ineligible.

For a newly dirty query after clean B, successful repair adds a full fresh indexed locator L, then the same full final audit L, plus actual word/local operations. Relative to a correctly maintained latest-indexed-image locator, the saved history is paid for by **one extra L-byte locator scan on that alarm branch**. At G256/K32 that premium is8352 logical bytes. DUE-only veto avoids that scan but sacrifices recovery availability. Retrying the unchanged dirty source cannot heal it.

| Comparison axis | Result against the current candidate/fallback |
|---|---|
| Fault coverage | Extends the historical storage certificate to covered later full-row queries under the same sole-bit scope. Keeps the original earlier-capture and R obligations. |
| Miscorrection/SDC | No parity-based guessed write. Mismatch blocks selection; only a separate qualified locator may repair. Two later changes in the same row could evade parity outside scope; it does not inherit eager indexed DED there. |
| Retry | Bounded DUE or a charged full locator, one genuine repair/patch budget, fresh all-E replacement and full FINAL. PRE repair spends the same allowance. |
| Precision/T | Exact raw check; no new numerical threshold or FP calibration. Does not fix normal numerical profile mismatch. |
| Storage/compute | G protected bits instead of G full indexed histories, at the cost of per-query parity and an alarm-time reread. Strict T2 has no such added state. |
| Complexity | Sticky per-query verdicts and row association replace indexed old-value bookkeeping; every later consumer still needs coverage and a final release gate. |

An immutable original row-parity sidecar is another valid implementation, but requires generating/protecting extra original metadata. It is unnecessary when the complete base CLEAN certificate can qualify the actual retained B-row parities. Neither version is a new general ECC.

## 4. Alternative B — freeze operands and replay queries from that same image

This changes the dataflow rather than maintaining more observation history. **Propose a row/tile-interleaved numerical comparator:**

1. After PRE completes, capture h W rows into a healthy protected immutable raw buffer. Use the same staged values for complete independent A and B computations of those rows. Fold each selected row image once in the final invocation, with its actual global labels.
2. Retain raw A/B returns and update the ordinary disagreement-edge intersection S. Save the **first disputed row's staged input** as an immutable query anchor.
3. After the invocation, use that anchor for the one allowed outside-owner query if needed; do not fetch live W again for the query.
4. Keep every output tentative through the complete selected-image/R and numerical gates. A positive cell witness still invokes real physical repair, all-E invalidation/fresh patch and full FINAL.

This is not the unchanged complete-A-then-complete-B schedule. It needs a proved matching row/tile kernel and complete physical owner graph. With the literal original complete-batch order, retaining all queryable W snapshots instead costs GK bytes (8192B at G256/K32); a tiny row buffer cannot provide that order and arbitrary late queries for free.

### Why one first-dispute anchor can suffice

For the supported single faulty numerical owner f and identical healthy row functions, each actual disagreement edge E_i={a_i,b_i} contains f. Therefore S=intersection E_i is nonempty and S is a subset of the first edge.

If S has one element, the ordinary owner-based selection can use the healthy endpoint. If S has two, they are the first edge's endpoints; query the retained first disputed row on an owner outside that edge. That owner is healthy and matches the healthy endpoint, identifying the other. Missing, invalid, inconsistent or nonmatching evidence gives DUE. This is a conditional mathematical argument, not a new full-lane guarantee.

In a cell-only episode A/B/query use identical immutable raw row inputs and healthy arithmetic. A damaged staged W bit may make all three agree wrongly, so **numerical agreement alone is insufficient**. The global original fingerprint detects that captured bit. If damage occurs only after the row snapshot, the completed row's consumers keep the pristine captured value; storage may become latent-dirty.

Keeping e as the outer loop preserves the earlier-invocation ordering. With no logical restoring write, the final invocation's staged capture dominates earlier actual source captures of that location. Copies made before a PRE repair are ineligible. Patch buffers after repair must be freshly reloaded, and old anchors are discarded.

### Costs and limits

For ideal h=1,K32, the working row plus first-dispute anchor is32+32=64 raw bytes, plus protected association/lifetime state. If the native query function requires an h-row tile, charge hK working and hK anchor, not a fictitious single row.

A/B still perform2EG row computations; at mostE anchored row queries remain, rather than a query for each disagreement. The naive immediate-query-for-every-row design can reach EG/2 queries for the fixed four-owner adjacent mapping, versus≤E for batch diagnosis, and is therefore not the preferred staging comparator.

Source fills carry EGK useful W bytes instead of two separate logical source-capture streams2EGK. **Numerical delivery remains2EGK**, now from the buffer, plus query reads; staging writes EGK bytes, anchor copies, checker fanout and dispatch/synchronization are charged. If the baseline already reuses cached operands, a source-fetch saving may already exist.

At E4/G256/K32, these useful-fill counts are32768 versus65536 bytes; they are not actual PIM transaction counts. In the packed column-major layout, one row's32 coefficient bytes are separated by261 bytes. Under a16B unit model without cross-row reuse, gathering that single row fetches32 units=512B. Coalescing/reusing those units needs additional buffer/state. This can erase the logical saving and is an essential experiment discriminator.

| Comparison axis | Result against selected-B capture |
|---|---|
| Fault coverage | Later queries consume the same captured row, eliminating that live-source gap. Global raw validation and separate numerical-owner guarantees remain necessary. |
| Miscorrection/SDC | Dirty common input can make A/B/query agree; original fingerprint is mandatory. Buffer/fanout/reference correctness is a separately protected boundary, not supplied by duplication. |
| Retry | Same physical repair and fresh all-E patch/FINAL. Anchors are invalidated after repair; replaying an old dirty snapshot is forbidden. |
| Precision/T | Same nominal native row function/order/profile required. Immutable inputs do not make differently reassociated FP kernels equivalent or change T. |
| Storage/compute | hK working plus a charged query anchor and buffer traffic; possible reduced source fills, same redundant arithmetic. Small buffers trade against gather locality and scheduling flexibility. |
| Complexity | Stronger operand-lifetime control, a changed A/B schedule and complete owner/intersection handling. Native call-shape equivalence remains OPEN. |

The Load Value Queue literature supplies the consistent-input idea; this report's staged-row/anchor composition is a PIEC proposal. It does not reintroduce OD-ECC as primary W/R protection or claim that the shared buffer is automatically reliable.

## 5. Alternative C — move canonical R into its own aligned plane

The current packed audit image places [G W bytes, P, Q] in each column. Stress's16B example fetches incidental W when reading R. Instead, keep W column-major in one region and place canonical P/Q bytes contiguously after it:

W_offset(i,k)=kG+i,

R_offset(k,d)=GK+kB_R+d, for d=0..B_R−1.

At K32, GK and B_RK are multiples of16 for all seven G values. In the same aligned16B/ideal-coalescing model, the R-only supplement now touches only R units. Total W/R coefficient payload, checksum values, L, global index width and original-reference allocation do not change. This is a layout proposal at correct encoding, not a runtime migration or duplicated R copy.

All fingerprints, labels and inverse mapping must be prepared consistently for the new layout. A bit in W[0,1] changes from label2089 to2049 at G256. The global index still needs17 bits; layout does not license truncation. Physical addressing and logical labels must describe the same bijection.

| G | L, B | Current packed R-cover | Separate R-cover | Saved per supplement | New clean capture reads | New late-repair reads |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 256 | 128 | 128 | 384 | 640 |
| 8 | 384 | 384 | 128 | 256 | 512 | 896 |
| 16 | 640 | 512 | 128 | 384 | 768 | 1408 |
| 32 | 1184 | 640 | 160 | 480 | 1344 | 2528 |
| 64 | 2208 | 640 | 160 | 480 | 2368 | 4576 |
| 128 | 4256 | 640 | 160 | 480 | 4416 | 8672 |
| 256 | 8352 | 640 | 160 | 480 | 8512 | 16864 |

All traffic columns are bytes. Clean=L+R_cover; late=2L+R_cover, retaining PRE, capture checking and the full postpatch FINAL. These are dedicated audit-read counts with numerical work held fixed, excluding local target/write/readback, metadata, commands, transport and routing.

At G256 the R supplement falls640→160B, saving480B per affected branch, with zero coefficient-payload padding at K32. The particular double-counting escape from R units disappears because these units contain no W. Multiple R visits must still be masked/coalesced/folded once; arbitrary repeated folds remain unsafe.

This does not dominate a layout that native hardware requires. N's same-column capture and postrepair column validation now gather W and R from separate regions. Command count, bank/row locality, R24 neighbor accesses and row-buffer behavior can offset the supplement saving. At other K, alignments or unit sizes, explicitly charge inter-region/tail padding and ignore only declared healthy padding outside W/R coverage. Do not extrapolate the no-padding result.

| Comparison axis | Result against packed current layout |
|---|---|
| Fault coverage | Same W/R singleton target and checksum code, with a new correct mapping. No new MAC protection. |
| Miscorrection/SDC | Removes one incidental-W multiplicity opportunity geometrically; still requires once-per-location folding, protected full-width labels and references. |
| Retry | Same repair/readback, neighbor preservation, all-E fresh patch and FULL final validation. Column-local recovery can require more separated gathers. |
| Precision/T | Same coefficient values, physical widths and numerical policy. No FP/T change or quality claim. |
| Storage/compute | No added coefficient bytes/padding at the stated K32 geometry; smaller R-cover transfers. Actual command and gather costs remain OPEN. |
| Complexity | Simpler R-only observation masks, two-region mapping and potentially harder numerical column access. Native placement feasibility is unproved. |

This is a conventional split-array access choice with a specific discriminating cost here, not a new checksum construction. It is complementary to A or B, but savings from combining them are not automatically additive.

## 6. What was rejected or left as a control

- Strict T2 remains the least-state choice when its exact matching, trigger and capture conditions are proved. Adding query bits merely to reproduce an unreachable query is not an improvement.
- A full fresh postquery audit is the simple comparator when raw query capture, matching subset coverage or protected directory state is unavailable.
- Full original duplication/source reload is not a new winner without a real authoritative source/version and charged capacity/access. Neither a modeled oracle nor retry supplies those.
- CRC, randomized projection and stronger multi-error codes do not resolve an uncertified later consumer by themselves. No newly documented independent CRC engine or fault model justifies choosing them tonight.
- Row-at-a-time early publication is not granted by staging or split R. The complete epoch remains tentative; global storage qualification and all-E recovery remain.
- Adding two-bit/burst or buffer faults as primary targets to rank these options would exceed the current scope. Their boundary controls are labeled separately.

## 7. Discriminating handoff — proposed, not executed

The existing [QUEUE](../../30_experiments/QUEUE.md) EXP-20261019-01/R0 is PROPOSED. Its static K1 raw-repair readiness slice cannot validate query closure or a changed numerical schedule. This report creates no EXP ID, queue update, execution approval or automatic combined run.

**First comparison: independent query veto.** After daytime review, use a small exact-byte/INT model, G={16,256},K32,E={1,4}, parent deterministic W and correct P/Q/references. Compare strict T2 where eligible, full postquery scan, correctly maintained indexed row history, and retained-B parity veto. Include one or two explicitly declared later full-row queries; these are broader-query controls, not fabricated strict-D2 reachability.

Place the sole fixed-direction bit before A, between A/B, after B before a reachable query, between two queries and after the last capture. Track inactive exposures and do not pool controls as rates. Require zero dirty-operand acceptance, wrong/unauthorized writes or stale publication; compare exact all-E outcome or bounded DUE. A parity alarm must never directly select a bit write. Test both DUE-only and fresh-locator policies separately.

Required controls are repeated dirty query verdicts, partial/skipped row coverage, mismatched row IDs, R overread masks, an already dirty B base, PRE-repair stale prefetch and spent-budget same-cell recurrence. Reuse Stress's fixed FP mismatch chronology as a supplied scalar/controller fixture only; it does not authorize a general FP8 codec or empirical T/quality study. Demonstrate that veto blocks the dirty query while numerical profile eligibility remains independently unresolved.

Record actual retained fields, packing/protection/access costs, source versus buffer deliveries, parity/index operations, locator traffic, target/readback/neighbor operations, queries, DUE and publication. A smaller working directory with an explicit alarm premium supports A; excessive query-read cost or an already adequate T2/single-candidate baseline rejects its use there.

**Second comparison: frozen query anchor.** Independently compare original batch and row/tile-interleaved schedules with identical nominal row functions and complete owner traces. Start h=1 in the model, add only a declared native-sized tile comparator after review. Require one frozen first-dispute anchor, correct intersection/query selection, no live W query reread, and unchanged numerical/query bounds. Include common dirty staged input, a cell after staging, stale PRE data and failed anchor association. An invalid native call shape, different arithmetic result or unsupported owner graph makes the optimization ineligible.

**Third comparison: split R geometry.** For both layouts enumerate actual R-only access units at16B and one explicitly different unit/alignment. Verify all W/R positions bijectively, high/sign-bit coverage, the mapped Stress target and once-only folds. Include numerical N-column gather and full repair/write-unit neighbor costs. Prefer split R only if the smaller supplement survives actual placement/command/validation costs.

Suggested bounded future review slice: CPU-only, one worker,≤120s execution/validators,≤512MiB RAM and≤10MiB compact traces per separately approved comparison; build/runtime presently unknown. Stop on a supported safety failure or resource bound and preserve partials. No server/device access, heavy Monte Carlo, native FP8/T/GPU/quality campaign or automatic scaling is authorized. Future artifacts should include exact main/blob identities, model-versus-native readiness, capture/association traces, method counts, cost ledger and independent outcome validation.

## 8. Actual evidence, source receipt and disposition

**Checks actually performed here:** sixteen Boolean histories from two initial bit values, two fixed exposure directions and four onset cuts around B/query1/query2. The global-base gate conjoined with sticky query parity accepted no history with a damaged captured operand; ten were accepted, four had query vetoes and two had dirty base captures. These are scalar truth-table entries, not physical trials or rates. The repeated-dirty-query identity XOR(1,1)=0 versus OR(1,1)=1 was checked explicitly.

Seven K32 size/access/state rows were calculated. The split layout mapped17280 logical byte positions across those sizes bijectively with complete coverage, and the Stress target labels2089/2049 were checked. These are coordinate/capacity checks, not a decoder, injected-cell repair implementation, device transaction model or benchmark. The safety statements above are conditional derivations.

Independent reviews checked query composition, old-versus-original parity, repeated reads, frozen-anchor diagnosis and cost accounting. No external source claims the PIEC composition or hardware benefit.

The CURRENT-linked completed campaign README still reports244480 primary exact-integer cell policy records, zero wrong publication/misrepair and5376 recurrence DUE records; its separate Stage0/K32 MAC pilot reports10710 initial executions/19725 paired outcomes. Those prior model-specific results were read, not rerun or independently rehashed. They do not validate these new interfaces, schedules or physical layouts.

Source reading was restricted to the required context, every file in the complete three-file core inventory, CURRENT, current-night Explore/Stress, and CURRENT-named workflow/priority/queue/campaign README. Queue review was targeted to the current repair, strict-D2 and R0 contracts. No unlinked historical nightly body, unrelated meeting, whole-repository source scan or run shard was opened. October20's missing-input note in the queue is historical; **today's two predecessors are present**.

| Input read from main | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | f76965787673eabe286072f415fd53c2c9497490 |
| 30_experiments/QUEUE.md | cd959e8e21705939ce36419576a314470636bb13 |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |
| 2026-10-21_01_explore_final_operand_capture_certificate.md | 6b753c0f96f489f8a9002c988f4648dba3b35506 |
| 2026-10-21_02_stress_final_capture_query_closure.md | 7a7c95c066ca54b4c4e8bc95b1d674af05f8e9b9 |

**Disposition:** prioritize A as a low-state comparator when later queries really require coverage; retain strict T2 when its stronger premises hold. Review C against the actual layout interface because its read-volume benefit and masking simplification are concrete but geometry-dependent. B is a more substantial scheduling alternative with a useful frozen-input proof and a potentially large locality cost. All remain PROPOSED. Native feasibility, total protected-path cost, FP matching/quality, accessible redundancy and final G/code selection remain OPEN or user-DEFERRED as applicable.
