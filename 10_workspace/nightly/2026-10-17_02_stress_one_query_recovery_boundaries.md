# PIEC Stress / Falsify — One-query recovery boundaries

- **Date:** 2026-10-17, Asia/Seoul; heartbeat 2026-10-16T18:01:40.480Z.
- **Repository snapshot:** SeomgimJeong/PIMABFT_GPT, main at fd0cda6ff0e7cdc5a1ec0e52adc5df4766f7abf1.
- **Target:** [tonight's Explore](2026-10-17_01_explore_large_group_remap_one_query.md), especially the large-G D2 whole-group one-query theorem, streaming refinement and numerical-T adapter.
- **Disposition:** Analytical stress result. No group/policy is adopted or promoted; no campaign, queue update or scheduler change.

## 1. Verdict

**No serious counterexample was found inside the complete one-query theorem.** With one fixed confined numerical owner, matching healthy native words, stable pristine operands, distinct complete owners per row pair and trustworthy retained evidence, two passes plus at most one outside-owner row query recover the entire group. Masking, varying error amplitudes and an ended transient do not invalidate that information argument.

The strongest new implementation control is a **single transient product-sign fault that a naive FP32 T comparator accepts despite an exact difference above T**. This violates Explore's explicit exact/bounded-comparison obligation, not its recovery theorem. A separate FP8 cell chronology confirms that a healthy third execution can support the wrong intended result if W changes between passes. Repairing W afterward does not repair already selected output words.

The retained-alternative requirement is also substantive: positive-T suppression can turn one diagnostic query into as many as q additional row evaluations. None of these cases justifies claiming that the qualified theorem failed; they reject weaker policy, storage or capture implementations.

D2 remains a comparison against checksum paths, not an adopted replacement for the user's checksum correction and single-T direction. Native remap/query dispatch, storage-to-use stability, complete ownership and total cost remain unvalidated.

## 2. Scope and evidence

[CURRENT](../CURRENT.md) and the [group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) prioritize G={4,8,16,32,64,128,256}, larger affordable groups first. G4 is a reference, not a selected low-cost design.

Faults remain one raw W/R cell **or** a MAC fault, evaluated separately. Shared x, scales, metadata, verifier, retained controller state and ordinary addressing/control are healthy boundaries. No selector/control, RowHammer, burst, permanent stuck storage or simultaneous cell+MAC mode is introduced. One logical-direction cell case is not a measured polarity mixture.

**Repository facts.** The current [queue](../../30_experiments/QUEUE.md) still defines the completed D2 comparator at G4: zero disagreements accept; two require a singleton owner intersection; one invokes an outside-owner row; more than two rejects. The larger-G and streaming rules are analytical extensions, not an implemented rerun of that contract.

Fresh review of the named [completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md), analyses and provenance confirms:

| Evidence | Correct interpretation |
|---|---|
| D2 analysis: 1,995 supported policy rows, 596 completed-recovery rows, zero wrong publication/storage rewrites | Aggregate analysis including gate records; not 1,995 independent main K32 physical trials |
| Full MAC main campaign: 10,710 physical executions, 19,725 paired main outcomes | Six supported candidates, zero reported wrong publication/DUE/storage writes; Stage0/K32 only |
| Cell main campaign: 244,480 primary policy records | Zero reported wrong publication/misrepair; 5,376 recurrence records safely ended DUE |
| Older K64 MAC expansion | Not executed |

EXP-20261011-01/02 retain DONE status for these models. EXP-20261013-01, EXP-20261014-01 and the adaptive-S amendment remain PROPOSED. New large-G/streaming D2 has no completed campaign evidence. Base commit0986bb0082688b6935cf4c05422f888e06e1c635 plus a dirty/untracked execution tree and hashes identify provenance; this pass did not rerun or independently rehash those jobs.

Evidence labels below distinguish repository facts, primary-source format facts, and our mathematical/conditional implementation controls.

## 3. Attempt to break the complete fixed-owner proof

For row i, A uses a_i=i mod4 and B uses b_i=(i+1) mod4. Every healthy owner returns the same complete word F_i. If the raw words differ, the fixed faulty owner f belongs to their pair e_i={a_i,b_i}. Therefore the intersection C of all disagreement pairs contains f.

- **No disagreements:** each equal pair includes a healthy execution, hence both words equal F_i. No claim of hardware health follows.
- **One candidate:** C={f}. Selecting an off-f retained observation for every row returns the complete healthy vector.
- **Two candidates:** every disagreement has that same owner pair. One fresh query of a disputed row on an owner outside C is healthy, matches exactly one endpoint, and identifies the bad endpoint for all retained rows.

This survives arbitrary returned words from f, including values that differ across calls or sometimes match healthy output. It does not require a stuck output value or successful reset. The query owner cannot also be the sole initiating faulty owner: a preceding disagreement already places f inside C. Without an earlier fault, there is no disagreement to reach that recovery operation. Injecting a separate query-only fault to activate that case would change the fault model.

An empty intersection, no comparable result, missing return or query matching neither endpoint is not a valid explanation. Those outcomes require the declared uncertain/liveness handling, not a guessed owner.

### Logical transcript checks

We checked the selection equations over a finite word alphabet{0,1,2}, permitting every bad-owner return independently:

| G | Healthy target vectors | Transcripts checked | Query episodes | Wrong reconstruction / >1 queries |
|---:|---:|---:|---:|---:|
|4|81,all vectors over the alphabet|2,916|1,296|0|
|8|One fixed pattern i mod3|324|64|0|

These 3,240 cases model raw observations, not physical MAC events or reliability rates. The query return is supplied by the modeled healthy outside owner under the theorem's premise; the reference target classifies the answer and does not choose the suspect or query location. These checks do not validate an actual remap, native query, storage path or return buffer.

Actual multiplier-zero fixtures also survive:

| G | Healthy row values | Disagreements | Owner intersection | Extra queries | Result |
|---:|---|---:|---|---:|---|
|16|All1|8|{0}|0|Original vector restored|
|16|Only A-owner0 rows1,others0|4|{0,1}|1|Original vector restored|
|256|All1|128|{0}|0|Original vector restored|
|256|Only A-owner0 rows1,others0|64|{0,1}|1|Original vector restored|

Here K1,x1 and one persistent multiplier-zero owner0 initiates each fixture. Repeated identical edges do not become independent diagnoses. The old G4 count limit would reject valid larger-G cases; this does not invalidate the old decoder within its stated scope.

## 4. New actual-mode FP control: lossy subtraction suppresses a required alarm

**Classification:** One ended transient sign inversion of an actual product on owner0; no storage fault. Healthy row functions, operands, ownership and retention match. The weakened assumption is the numerical adapter's comparison arithmetic.

Use one row with finite unit-scale E4M3FN operands. This worked profile is not a project datatype selection:

W=(-64,64,-2^-9), raw(0xe8,0x68,0x81)
x=(1,1,2^-9),    raw(0x38,0x38,0x01).

Let t=2^-18. Full products into sequential round-to-nearest-even FP32 give healthy accumulation

0 -> -64 -> +0 -> -t,

so F=B=-t, raw0xb6800000. In A only, invert the sign of the first product. Its accumulation is

0 -> +64 ->128 ->128.

The final exact128-t lies halfway between128 and its FP32 predecessor128-2^-17; ties-to-even returns128, raw0x43000000. This is one transient product-sign event, not an arbitrary final-output mutation.

For the proposed pair adapter with fixed d=1 and illustrative static T=128:

exact |A-B| =128+2^-18 =128.00000381469727 >T,
RN32(|A-B|)=128 <=T.

At128 the next-higher spacing is2^-16, so t is only a quarter ulp of the pair subtraction. A naive FP32 difference/comparison accepts the wrong A and never enters diagnosis, despite a raw disagreement and an exact above-T error.

Raw D2 would issue one outside-owner query, receive -t and select B. An exact or adequately justified bounded numerical comparison likewise retains the alarm. Merely having raw words available does not make a lossy policy bridge safe.

**Primary-source facts.** The E4M3FN values and byte interpretation follow [ONNX's format definition](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2). FP operation order and round-to-nearest-ties-to-even semantics are documented in [NVIDIA's numerical guide](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). The particular transient trace, binade arithmetic and decision failure are our derivation, checked with isolated scalar FP32 operations. They are not a native PIM run.

This T is a boundary witness, not a selected or calibrated profile. No task harm or fault probability is asserted. The case confirms Explore's comparison obligation and falsifies a naive FP32 implementation of the bridge; it does not refute the complete theorem or justify a second policy threshold.

### Reusing checksum-T numbers is a separate failure

At G256,K1,x1, set W=1 on the64 rows whose A owner is0,others0. Owner0 multiplier-zero produces all-zero A and correct B. With unit row scales,rho_pair=1. Reusing illustrative T1 accepts A.

The exact unnormalized C=(1;i) residual for A against healthy numerical checks is(-64,-8128). Thus identical metadata numbers can give different decisions under the two metrics. Explore explicitly leaves the policy/profile transition unadopted; the example makes that restriction quantitative. It is not evidence that either metric alone establishes task quality.

## 5. Positive-T forgetting breaks the small replay bound

**Classification:** One fixed persistent multiplier-zero owner0, stable pristine operands; an implementation discards early unequal alternatives after below-T acceptance. The violated condition is retained recovery information, not physical confinement.

Use G256,K1,x1,T1 in pair-difference units. Set all A-owner0 rows to1, the last row i255 (A-owner3/B-owner0) to2, and other rows0.

There are64 early pairs A=0,B=1. If their B words are discarded and only above-T disputes are retained, the last pair A=2,B=0 supplies the first alarm and edge{3,0}. A query on owner1 returns2, identifying0. The64 earlier retained A values are still wrong and their healthy alternatives are gone.

This implementation can require **one diagnostic query plus64 additional row evaluations or equivalent trustworthy reconstruction**. If every raw edge intersection was retained, the two edge types can identify0 without that diagnostic query, but edge metadata cannot reconstruct the discarded64 values.

The qualified batch theorem retains those alternatives, and exact first-dispute streaming diagnoses before discarding them. Both survive. Intentionally retaining accepted below-T approximations is another declared policy outcome; it cannot be counted as exact whole-group restoration.

## 6. Cell-only temporal attack: a correct query can select a wrong intended result

**Classification:** One stored W sign-cell event after correct encoding; all numerical owners healthy. This is inside the initial cell target, outside the MAC theorem's stable-pristine-operand premise.

Use K1,x1, intended E4M3FN W1=+1, raw0x38; other rows0; independent canonical R=(1,1).

| Step | Stored W1 | Numerical result / retained evidence |
|---|---:|---|
|Clean pre-audit|+1|Pristine column passes|
|A on owner0|+1|A1=+1|
|One sign-cell0->1 event|−1,raw0xb8|No MAC fault|
|B on owner1|−1|B1=−1|
|Outside query on owner2|−1|Z1=−1|
|MAC-only diagnosis|−1|Blames healthy owner0 and selects−1|

The raw encoding follows the same primary ONNX definition; the chronology is an analytic control. A healthy query confirms the operand it actually reads, not the original operand before the fault. Same-source replay before repair returns−1 again.

A trustworthy independent column audit sees(-2,-2) and can restore W1=+1. But publishing the already selected−1 after that successful repair/readback is still wrong. Correct end-state storage does not retroactively validate old computed words.

The current queue's **M3 pre/post epoch audit explicitly discards the tentative epoch even if repair succeeds, then resets/replays**. Preserve that rule and its completed software evidence. This control rejects a weaker composition that repairs storage yet publishes stale output; it is not a new failure of completed M3 or of the stable-source theorem. No broad source/selector guard or new storage protocol is adopted.

For recurring retention, correct rewrite followed by renewed exposure at the same cell/polarity is a distinct event chronology. It can exhaust the bounded recovery budget. A mutation after a word's final post-audit read cannot change MACs already completed before that audit, though it can leave dirty storage for reuse. Do not label every after-audit mutation as current-output SDC.

### R and shared-path cases

D2 arithmetic does not consume canonical R. A sole R-cell corruption can remain invisible for every x while A/B outputs are correct. This is latent R damage, not output SDC or repaired storage; independent observation remains charged.

A label-only remap that reuses one faulty product/partial in both passes can instead agree on the wrong output, trigger no query and defeat the guarantee. That is a single MAC fault in an uncertified graph. Complete ownership rejects it; separate final lane names/buffers do not establish independent computation.

## 7. Guarantees versus total recovery cost

| G | Qualified clean row dots | Qualified worst row dots | Worst four-byte raw return payload |
|---:|---:|---:|---:|
|4|8|9|36 B|
|8|16|17|68 B|
|16|32|33|132 B|
|32|64|65|260 B|
|64|128|129|516 B|
|128|256|257|1028 B|
|256|512|513|2052 B|

Row-product work multiplies by K. These counts survive as arithmetic/payload bounds for the qualified episode. They exclude storage audits/repair, discarded epochs, renewed recurrence, additional source delivery, conversions, checkpoints and any larger native replay granularity.

At G256, discarding early alternatives can add65 rows in the control above. A full third pass costs768 row dots, not513. If native selective dispatch has minimum h rows, the charged bound is2G+h, with a matching target and certified placement; no h is measured here. Returning A/B through a host interface still transfers8G bytes before a query even if retention is compressed afterward.

The completed small D2 records do not establish large-G remapping, zero-copy W delivery, constant-cost selective queries, native raw capture or hardware advantage. Canonical W/R storage is not deleted by saying D2 has no extra runtime MAC-check coefficients. The user's initial FP8 and checksum/T policy remain in force; adopting a different comparator policy requires separate review.

## 8. What remains unproved

The following attacks found no breach within the complete MAC contract: multiple disagreements from one lane, repeated identical edges, arbitrary per-call corruption, masked faults, ended transients and zero disagreements. The proof itself is short and robust.

Required evidence remains:
1. Actual fresh matching A/B/query execution, including native kernel geometry, reset, reduction, scale, conversion, raw serialization and supported dispatch.
2. Complete physical-owner and retained-buffer paths, including shared products/partials/returns.
3. Storage eligibility throughout the episode, repair authority and invalidation/replay of affected tentative outputs.
4. Exact/bounded T comparison and a reviewed metric/profile transition. Ordinary FP32 subtraction fails the explicit control above; no universal FP64 guarantee is inferred from fixing that case.
5. An invalid/missing-return disposition and bounded liveness. Raw reconstruction capacity alone does not authorize NaN/Inf publication, signed-zero policy or recovery from a hang.
6. Total storage/traffic/recovery and hardware costs at the requested group sizes.

No new feature is selected to fill these gaps. FP/T/task-quality calibration remains user-DEFERRED. The next pass should compare only contracts whose eligibility and costs are explicit, not reinterpret surviving mathematical capacity as an implemented end-to-end guarantee.

## 9. Work and scoped read receipt

Executed only lightweight deterministic checks in the orchestration session:3,240 finite-alphabet transcripts, four G16/G256 multiplier-zero set/selection controls, the three-product FP32 trace/difference, the delayed-retention and metric identities, and the single-cell chronology arithmetic. These are logical/scalar checks, not a native codec, physical operation engine, fault sampling campaign, GPU/server job or rerun of completed experiments. Synthetic transcript counts are not reliability rates. Independent reviewers checked the proof, FP trace and evidence/status boundaries.

The required context, all three enumerated 00_core files, CURRENT and the complete current-night Explore were read. The priority handoff was read before developing the candidate review. Additional reads were limited to CURRENT's workflow/queue and named campaign README plus expressly linked analyses/provenance. No unlinked October14–16 report body, source/shard tree or future run artifact was opened.

| Input | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|7df777ec77efa1fc7e958581a52be5166415d90b|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b|
|00_core/ROADMAP.md|38e71e43d300cfcecfe26ac8ba9c88423c1691ac|
|10_workspace/CURRENT.md|3efcf8300a89d410739c09082fb22be1c4c83d49|
|October13 group-size handoff|f76965787673eabe286072f415fd53c2c9497490|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|Tonight's 01_explore_large_group_remap_one_query.md|b74b3449ec99ac2eac6fc0b28e33106a54a3a681|
|30_experiments/QUEUE.md|84002b2cea480682540d8443a05ca1f574c2056e|
|Completed campaign README|ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|
|Completed MAC analysis|8cbf8d33b43d33c3ea0c798cdf2917383ad34f53|
|Completed MAC manifest|aeadf09b4aded570060bda2acedb8dff8fd380a7|
|Completed cell analysis|a09abbc294d055c666f7d73d563c737dca8633d1|
|Completed cell manifest|a7fbe9a1855960927f612244ffa10ad85ab8d79e|

Analyses/manifests use the exact pilot paths linked by the completed README. QUEUE was fetched completely; detailed review covered current statuses, D2, the relevant audit/replay provisions and adaptive-S amendment. Links inside it did not trigger a recursive report survey.

Only this dated stress report is saved directly to main, with content readback and a commit-file check. Context/core/CURRENT, queue, completed evidence, proposal statuses and scheduler settings are unchanged.
