# Stress / Falsify — final capture, query closure and read multiplicity

- **Date:** 2026-10-21, Asia/Seoul; heartbeat 2026-10-20T17:55:25.645Z.
- **Target:** [tonight's Explore — a final-operand capture certificate](2026-10-21_01_explore_final_operand_capture_certificate.md), blob 6b753c0f96f489f8a9002c988f4648dba3b35506, especially T1/T2 and elimination of the dedicated post-use W scan.
- **Read snapshot:** main, 8ef28ef7a4acb719ecf3a6a36d9d018627c6eec8.
- **Status:** analytical Stress/Falsify. No promotion to CONFIRMED. Tonight's Explore is present and was read in full; October20's missing-input notice is a historical snapshot, not today's status.
- **Performed:** scoped repository reads, independent mathematical/architecture review, primary format/rounding verification and isolated scalar calculations. No repository engine, native FP8 codec, GPU/server campaign, threshold/quality calibration or benchmark.
- **Write:** this report only, directly to main. Context, core, CURRENT, queue, completed artifacts and schedules are unchanged.

## 1. Verdict

**No counterexample was found to T1 or strict-batch T2 with all their stated conditions.** A clean selected capture after every relevant use certifies those historical operands under a sole persistent bit/no-restoration model. Under exact healthy A/B matching, the strict D2 query cannot be triggered by a W fault occurring only after its final B capture.

The strongest concrete boundary is a **causally reached FP query**: ordinary A/B reduction-order differences create the disagreement; one later W-bit change makes the query match the wrong earlier endpoint. The selected B image and fresh R remain clean, while the weakened protocol selects a wrong exact result (§3). No second hardware fault is used. This defeats a mismatched-native extension, not T2's explicit matching-function premise.

Two further in-scope implementation controls matter:
- At G256/K32, folding whole aligned R read units on top of the selected W image can count a dirty W bit twice and cancel both parity and location, accepting wrong integer output (§4).
- Capture chronology must include prefetch/cache-fill events before PRE repair; executing A after PRE does not make an old captured operand fresh (§5).

The surviving risk is **native eligibility of the complete selected raw-capture path and exact A/B/query semantics**. A result-only interface, a list of memory visits, or nominally equal dtypes does not establish the proposed certificate. Existing DONE results and R0 do not supply that evidence.

## 2. What survived and why

The current scope is raw single-cell/single-bit W/R corruption after correct encoding, persisting until genuine repair; recurrence remains at the same cell/polarity after correct rewrite. MAC faults are evaluated separately. Shared x, metadata/scales, ordinary control/addressing, verifier and retained state require the existing healthy/protected boundaries. No selector/control, burst/multiple-cell, RowHammer, permanent stuck storage or simultaneous cell+MAC target is added. [CURRENT](../CURRENT.md), [context](../../RESEARCH_CONTEXT.md).

**T1, general selected image.** For each protected location c, the chosen raw capture A_c follows every actual relevant operand capture U_c, allowing equality only when the same immutable captured bytes feed both consumers. If a sole persistent change affected an earlier U_c, it is still present at A_c. A complete independent clean fingerprint therefore excludes that history. A late change after A_c may leave latent dirty storage without corrupting already captured operands.

**T2, strict complete-batch D2.** The final invocation's B* captures dominate earlier A/B/queries. For a negative W witness, the target was pristine at B*, so every earlier capture of it was pristine. Later onset cannot alter that row's already captured A/B operands. With healthy matching raw functions, all A/B rows agree and D is empty: there is no final conditional query. R-cell faults cannot create D because this comparator never numerically consumes R. In the separate MAC branch, storage remains pristine, including during any query; numerical correctness still needs its own complete ownership guarantee.

This closes the tempting but invalid purported refutation “clean B, then a cell fault, then a dirty strict-D2 query.” A trigger must be supplied. Section3 supplies a legitimate trigger in a broader FP implementation, and explicitly identifies the premise it drops.

A positive selected raw witness identifies the actual bit under the singleton/index assumptions. Persistence permits the charged fresh target-word reread before the first authorized write. Correct repair, all-E dependency replacement, fresh operands and the default full postpatch audit remain required. None is removed by the capture optimization.

## 3. New concrete FP boundary: a normal disagreement reaches an uncertified dirty query

### 3.1 Values, native profiles and initiating event

Use G4, or embed the target as row0 in any larger handoff G with all other rows zero. Let K4 and unit scales. Write q=2^-9 and t=q²=2^-18:

W_target=(64,q,−64,0),
x=(1,q,1,q).

These are finite E4M3FN operand values. The fourth W byte initially 0x00 changes once to0x01, representing q. The change occurs **after complete B and its selected raw tap, before the one query**. It persists. x and R remain correct. With only row0 nonzero, canonical sum/weighted R coefficients can be encoded exactly before exposure; their stored bytes do not change.

The hypothetical healthy kernel profiles differ:
- A and query owner2 accumulate in k order(0,1,2,3).
- B owner1 uses cancellation-first order(0,2,1,3).
- All accumulations round to FP32 nearest-even; the products in this construction are exact powers of two.

This is ordinary arithmetic-profile variation, not an injected MAC fault. The sole physical initiating fault is the fourth stored W bit0 setting 0→1. The profile mismatch makes the port **ineligible for T2**, whose equality premise is stronger than matching input dtype.

ONNX supplies the E4M3FN encodings/minimum positive 2^-9. NVIDIA documents that valid FP operation orders can produce different results. The following values and chronology are our derivation, not results claimed by those documents. [ONNX format](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2), [NVIDIA FP guide, §2.2](https://docs.nvidia.com/cuda/floating-point/index.html).

### 3.2 Complete scalar trace

| Computation | Ordered products | FP32 accumulator trace after reset | Return |
|---|---|---|---|
| Original A | 64,t,−64,0 | 0→64→64→0→0 | 0, raw 0x00000000 |
| Original B | 64,−64,t,0 | 0→64→0→t→t | t, raw 0x36800000 |
| Query without cell event | 64,t,−64,0 | 0→64→64→0→0 | 0, matches A |
| Query after W4 bit0 sets | 64,t,−64,t | 0→64→64→0→t | t, matches B |

At 64, adding t is a halfway FP32 case that rounds back to the even64 word. The fourth product is originally zero; after the cell event it becomes q×q=t and survives after cancellation.

The source values, all four scalar traces and serialized FP32 words were evaluated with Math.fround/Float32Array. No FP codec or hardware backend was executed.

### 3.3 Why this reaches a wrong selection

Only the target row disagrees. D2 sees endpoint edge{owner0,owner1}, then queries outside owner2. The event is injected at an actual reachable cut: D is already nonempty from the benign reduction mismatch.

Without the cell event, the query uses A's nominal sequential function, returns 0, matches A and selects the intended sequential target 0. With the one cell event, the query returns t, matches B, falsely blames healthy A and selects t.

The selected B bytes were captured before the event, and fresh R bytes still equal their original values. The combined B*-plus-R fingerprint is therefore legitimately clean for that selected image. It simply does not cover the now reachable dirty query.

Thus the event changes current selected output from 0 to t while the optimized storage gate supplies no alarm. This is an exact wrong-selection witness for this specified mismatched-profile port; no application-quality harm, rate or calibrated tolerance is inferred. The difference is not being declared harmful under the user's unknown T.

**What is falsified:** “final-B capture is sufficient whenever A/B are healthy FP kernels of the same dtype.” Raw matching semantics and query closure matter. A quiet B image cannot certify a later consumer merely because its existence was assumed impossible.

**What survives:** T2 explicitly excludes benign healthy A/B mismatches. Its strict exact-integer/reference schedule remains sound. A full later W observation or the already described correct latest-capture bookkeeping would observe the relevant bit; this report does not adopt either implementation or add a new threshold.

## 4. Exact-integer multiplicity escape, including aligned R overreads

### 4.1 Naively folding all visits

Preserve Explore's minimal in-scope witness: initially zero W/P/Q, x=1, sole W bit sets before A and persists. Healthy A and B both return1. D is empty.

If both dirty captures contribute under the same label j, (1,j) XOR(1,j)=(0,0), matching the zero reference. The wrong integer result can be released without retry. Correct B-only selection includes the bit once and reports(1,j). Likewise an even number of repeated B visits is not a selected image.

This is a real failure of the naive multiset checker, already identified by Explore, not a flaw in its explicit once-per-location selection rule.

### 4.2 New concrete geometry control at G256/K32

Use Explore's packed I layout and illustrative aligned16B raw read units:
C=261 bytes/column,
L=8352 bytes,
W bytes 8192, R bytes 160.

For correct all-zero encoding, set W[row0,column1] bit0 before A. It is byte offset 261, label 2089. Use x one-hot at column1 with value1, so matching healthy A/B both return1 for row0 rather than intended0, and no numerical query is triggered.

The R segment in column0 occupies bytes256..260. Reading its aligned16-byte unit also fetches bytes261..271, including the dirty W byte. Across all columns the ideal coalesced R-cover union is 40 units=640 bytes, containing 160 logical R bytes and 480 incidental W bytes.

An isolated byte/label calculation produced:

| Fold rule | Final (d,s) |
|---|---|
| Selected B W image alone | (1,2089) |
| B W plus **all bytes** of the R-cover units | **(0,0)** |
| B W plus only actual R-byte masks | (1,2089) |

The naive whole-unit fold counts the same dirty W bit twice. It can falsely pass a wrong integer result even though the checker arithmetic, data values and A/B kernels are healthy. No MAC fault or second cell is needed.

The eligible proposal explicitly masks incidental W, or otherwise requires correct old-value replacement. The witness defeats a convenient whole-unit implementation shortcut. It does not establish that any native PIM interface uses these 16B units, and it does not refute the masked design.

### 4.3 Location association is also part of authority

For G4,K2 in layout I, C=8. W[0,1] bit0 is byte8, label65. Row-major numerical delivery sees it as the second W byte; labeling by stream ordinal instead gives 9. Interpreting that syndrome under the declared column-major inverse mapping targets W[1,0] bit0, a healthy location.

This is one raw-cell initiating fault plus an ordinary implementation mapping error, not an added selector-fault model. A consistently changed reference and inverse map would define a different valid bijection; mixing traversal labels with physical labels is the error. The proposal correctly requires actual location labels and a full-width index, not a read counter.

## 5. Freshness starts at prefetch, including PRE repair

A second temporal boundary uses only one cell and its allowed recurrence:

1. Intended W=1,x=1. The weak cell clears W to0; a healthy resident A operand buffer captures0 before PRE completes.
2. PRE authoritatively repairs physical W to 1 and consumes the one-write budget.
3. An incomplete implementation executes A using the old buffer 0, while B freshly captures 1. The selected B witness is clean.
4. The same cell/polarity recurs after B. A legitimate query now reads 0, matches A, and can select0 instead of intended 1.
5. Fresh R is unchanged; a B-only W certificate does not observe the recurrence.

There is no MAC fault, second cell or faulty buffer. The buffer faithfully holds an old value. The problem is a restoring write between an actual retained operand capture and its validating selected image.

This is excluded when the carried repair policy actually invalidates/reloads every relevant pre-repair operand. The “original numerical interval” must start at the earliest physical capture still influencing A, including cache fills and prefetch, rather than a command RUN label. Simply ordering A's arithmetic after PRE is insufficient.

Likewise, after a late qualified repair, resetting an accumulator cannot validate a patch using a stale captured operand. Replace all affected E values, invalidate derived operand state, consume old authority and preserve the full postpatch audit. A pre-audit repair spends the same budget; undetected or observed recurrence is not an excuse to reset it.

A late event after the *actual final relevant* capture, with no later consumer, can still be classified as latent storage damage without current-output error. The dirty-query and stale-buffer examples explain why identifying that final consumer is essential.

## 6. MAC, checksum, threshold and retry limits

**Storage taps do not certify MAC arithmetic.** With pristine W=x=1, a product-zero MAC can return0 while all raw fingerprints remain clean. A supported D2 owner graph may recover that fault; a shared faulty product or partial reused across A/B can make both return0 and agree. That mapping violates the required independent complete numerical paths. No storage witness or repeated reset makes it covered.

Similarly, capture delivery, binary folding, index generation, reference, retained verdict and effective write-inhibit must lie outside the exposed MAC graph. The CURRENT-linked queue already has the persistent bit0-stuck-low audit-accumulator false-warrant control and rejects same-owner bit-count parity/indexing. Adding a fanout named “tap” supplies no independence proof. MAC-only storage writes remain forbidden.

**Canonical R remains separately covered.** D2 consumes W, not R. A raw stored Q high-bit fault can be numerically invisible for every x even if the W stream is perfectly captured. The fresh full-width R supplement is therefore necessary for the W/R storage claim. Masking sign/high bits because the clean range is narrower would remove that coverage. An R-consuming numerical design needs its own last-use argument.

**Numerical acceptance is separate.** The new FP witness uses raw disagreement/query mechanics and no selected numerical T. An implementation using tolerant comparisons or additional numerical triggers has another control flow to prove; a generous T does not automatically imply exact healthy raw matching or forbid later consumers. The existing fixed subtraction comparison control in the queue also remains: A128,B=−2^-18,T128 can have exact difference>T but RN32 difference=T. No calibration or task-quality conclusion follows here.

Retry is not healing. A persistent stored error remains across reads; a persistent MAC can repeat after reset; and a clean but wrongly selected historical image may not trigger retry at all. Bounded uncertain/DUE behavior, fresh actual repair and complete numerical gates remain necessary.

No broader fault family, second runtime threshold, representative substitution, dynamic threshold statistics or empirical FP/T/quality run is introduced.

## 7. Cost stress and evidence limits

The dedicated-read arithmetic survived independent recalculation. With numerical work held identical, eager clean reads change 2L→L+R, and late-repair reads 3L→2L+R. Exactly GK dedicated W bytes are removed, not checker work or numerical operand deliveries. Default full postpatch FINAL remains.

The illustrative aligned16B union also checks out:

| G | L bytes | R-cover bytes | Saved post-use bytes | Clean capture total | Late capture total |
|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 256 | 0 | 512 | 768 |
| 8 | 384 | 384 | 0 | 768 | 1152 |
| 16 | 640 | 512 | 128 | 1152 | 1792 |
| 32 | 1184 | 640 | 544 | 1824 | 3008 |
| 64 | 2208 | 640 | 1568 | 2848 | 5056 |
| 128 | 4256 | 640 | 3616 | 4896 | 9152 |
| 256 | 8352 | 640 | 7712 | 8992 | 17344 |

K32, aligned base, ideal coalesced unit union; no native command or timing model is inferred. At G4/G8 the R supplement already touches every unit, so this model gives zero dedicated-read saving. There is no cost evidence supporting a renewed G4 recommendation.

At G256/K32 the unrounded logical-byte figures are:
- eager clean 16,704→8,512 bytes; late 25,056→16,864;
- lazy late 33,408→25,216 bytes, including its extra full indexed locator;
- E4 A/B still require 65,536 numerical W-byte deliveries, plus query/recovery;
- the independent tap still receives 8,192 W bytes and checks 8,352 total logical W/R bytes.

All actual routing, gathers, target reread, readback/neighbor/write units, coverage state and synchronization remain charged. A result-only backend needing another fetch has not obtained the proposed saving.

For a broader query schedule, the straightforward row-fingerprint directory is 8,16,32,64,128,384,768 bytes across G4..256 at K32, before association/coverage state. Replacing an old contribution requires the actual value previously included; two fresh dirty reads cannot reconstruct it. The raw XOR identity old0 XORdirty XORdirty=0 hides a dirty later use if wrongly applied. These are the already stated broader-dataflow costs/conditions, not uncharged extensions to T2.

The N comparator receives the same interface opportunity; its example 2K INT64 sums cost 512 bytes at K32. This avoids attributing every capture-interface saving to a binary code. Neither a tiny fold record nor the selected byte table establishes a performance winner, available OD-ECC space, area, energy or latency.

**Completed evidence, freshly rechecked.** The campaign README reports 244,480 main cell policy records with zero wrong publication/misrepair and 5,376 recurrence DUEs. Its separate Stage0/K32 MAC pilot reports 10,710 physical initial executions/19,725 paired outcomes; six supported candidates have zero wrong publication/DUE/storage writes. D2's 1,995 aggregate supported rows and 596 completed-recovery rows are not substitutes for those main denominators. The analysis tables include gates/paired methods/controls.

Both manifests retain base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution state, source/binary hashes and commands. They were read, not independently rehashed or rerun. These exact-integer model results do not validate native matching or a new capture feed. [Campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

R0 remains PROPOSED: 24 source exposures, 12 active/12 inactive, 78 method/control records, with numerical outputs N/A. A successful static byte-repair slice could not establish post-B query closure, final-capture selection or native arithmetic equivalence. No queue stage was executed by this pass.

## 8. Missing evidence and decision-relevant disposition

The conditional selected-image certificate remains viable. The serious escapes above arise when its explicit eligibility conditions are dropped; they should not be presented as failures of the complete exact theorem.

Before removing a native post-use W audit, the missing evidence is:
1. An actual original-format raw feed from the same numerical capture, before widening/canonicalization and outside each relevant MAC fault graph.
2. A complete per-location selection/coverage/label account, including repeated fetches, R-unit incidental W, caches, copies, skips and actual prefetch timing.
3. Exact native A/B/query function matching and a trace proving the strict query rule, or the already charged later-consumer bookkeeping/full-scan route.
4. Correct PRE/late repair invalidation, fresh all-E operands and matching replacement, one consumed write budget, preserved neighbors and default final ordered audit.
5. Total independent-path work, protected state, real access granularity and critical-path cost at larger G.

The FP example is especially discriminating: ordinary backend arithmetic variation can make a post-B dirty query reachable even when no MAC is faulty. More pristine-byte checking of the *old* B image cannot repair that causal gap. The multiplicity example separately shows that “more checked read bytes” can be less safe when the object is a selected image.

No native capability, empirical rate or unconditional zero-SDC guarantee is claimed. If exact matching/raw capture cannot be established, the optimization is ineligible rather than “probably safe.” This report adopts no replacement design, adds no campaign and leaves all user-deferred numerical work deferred.

## 9. Reproducibility and source discipline

New computations were isolated:
- four FP32 four-product traces and their raw return words;
- the G256/K32 R-unit union, explicit W label 2089 and masked-versus-whole-unit XOR folds;
- seven logical/aligned cost rows.
The prefetch/recurrence, shared-path and location-label controls are explicit mathematical chronologies/identities, not executions of the repository operation engine. No random experiment, native codec, server job or sampled SDC denominator was produced.

The FP trace can be reproduced by evaluating each listed product order with accumulator=Math.fround(accumulator+Math.fround(product)), starting at0. All listed products are exactly representable before their additions. Primary references supply only the finite encoding and FP rules; the failure chronology and derived outputs are this report's deductions. Three independent reviews checked proof closure, FP/shared paths and costs/evidence.

Required context, complete three-file core inventory, CURRENT and tonight's Explore were read. The group-priority note was first among linked research handoffs. Additional reads were confined to CURRENT-named workflow/queue/completed campaign and its expressly delegated analyses/provenance. Queue review covered the strict D2/cell contracts and current R0 amendment. No unlinked prior-night report body, unrelated meeting, repository-wide tree/source scan or run shard was read.

Main is rechecked before publication; the resulting commit, exact main readback and only-added-file scope are verified by the task receipt. This precommit artifact does not invent that future commit.

Exact input blobs:

| Input | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `cd959e8e21705939ce36419576a314470636bb13` |
| [10_workspace/nightly/2026-10-21_01_explore_final_operand_capture_certificate.md](../../10_workspace/nightly/2026-10-21_01_explore_final_operand_capture_certificate.md) | `6b753c0f96f489f8a9002c988f4648dba3b35506` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
