# PIEC synthesis — native checksum execution and direct recovery

- **Date:** 2026-10-12, Asia/Seoul; scheduled 06:30 synthesis.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** e9241ef240a3fa57e07f21ad600c3fa0298afa3f.
- **Status:** complete synthesis of all three current-night reports; new mechanisms remain PROPOSED. Only isolated arithmetic/owner-set checks ran; no queued campaign or native FP experiment ran.
- **Handoff:** refine the existing PROPOSED EXP-20261011-02 rather than add another overlapping job.

## What survived and what matters now

**Complete fault-domain certification survives, but neither separate checksum plane owners nor an FP64 verifier completes the implementation contract.** Final reconstruction can reuse a faulty data accumulator and erase the alarm. Even with singleton ownership, subtracting a huge corrupt FP value can lose the intended value, and small errors can disappear in finite projection arithmetic.

The decisive next question is **which supported native operation sequence can produce the checks and recover the intended output while preserving complete ownership through reconstruction?** A wide accumulator is not evidence that the multiplier accepts wide R. A correct mathematical code is not evidence that independently computed checks match rounded native data.

Three obligations must remain separate: complete physical support, compatible healthy arithmetic, and stable implemented recovery. Stored W/R repair and recurring-cell progress remain separate again. No one of these substitutes for another.

## Read scope and carry-forward state

Required context, all files in 00_core/, CURRENT, queue rules/statuses and the complete current-night reports were read on main:

| Report | Blob |
|---|---|
| [01 Explore: wide checksum containment](2026-10-12_01_explore_wide_checksum_lane_containment.md) | 85e76a20402bef859ac559365a0fc6e635a32d6d |
| [02 Stress: reconstruction](2026-10-12_02_stress_wide_checksum_reconstruction.md) | 82208e1c8a70f49e99620ef08e400e4636b89365 |
| [03 Alternatives: native redundancy/direct recovery](2026-10-12_03_alternatives_native_redundancy_exact_recovery.md) | 73150983542133494c1b15d2e6d142a6221eef7b |

Other repository reads stayed within CURRENT's workflow, cell-scope/static-threshold notes, October 9/10 synthesis links, campaign README and its expressly linked full-results synthesis. Unchanged blobs were reconciled with their complete prior readings. No unlinked October 11 report body, source-tree scan or reference-directory survey was required. Queue blob before this update:204c9d68923397e0a63c48390a14e7cef34d9077.

Context v0.6 and CURRENT remain dated October10. The confirmed initial model is raw sole-bit W/R storage corruption or separately evaluated MAC faults. Fixed-cell/polarity weak-cell recurrence follows correct rewrite and renewed exposure; read does not redraw/XOR. Shared x, metadata, ordinary addressing and verifier have the stated healthy boundary with implementation OPEN.

Selector/consumer-binding EXP-20261010-01 remains STOP IN CURRENT SCOPE; broad integrity EXP-20261009-02 remains narrowed/deferred. MAC EXP-20261009-01 remains retained for revision. EXP-20261011-01/02 remain PROPOSED, without implementation evidence in the permitted inputs. Completed EXP-20261008-01/02 retain their DONE integer/field evidence, ideal-checksum and requested-retry limits.

Preserve FP8, checksum correction and the user's one generous preselected metadata T. No representative replacement, runtime statistical T, compulsory second tolerance, new selector/control target, permanent DRAM stuck-cell substitution, RowHammer or unannounced cell+MAC campaign is introduced. EXP-20261008-03's empirical FP threshold/quality/correction work stays user-DEFERRED. Integer T=0 below is a comparison reference; exact visibility of a small deviation does not override later intentional tolerance.

## Surviving assumptions and falsified extrapolations

| Statement | Verdict | Consequence |
|---|---|---|
| Complete-support pair-union rank certifies exact unique word recovery | Survives under the declared error envelope | Include every multiplier, partial, accumulator, conversion, reconstruction and result operation |
| Within-lane full rank proves unknown-lane correction | False | It proves detection; competing lane explanations require pair-union rank |
| Scheduling six G4/r2 coordinates on four local persistent domains gives universal one-pass correction | False for unrestricted amplitudes | Need foreign domains, smaller groups, extra observations or separately reviewed redundancy |
| Separated plane/dot owners remain separated after final combining | False when a faulty data accumulator is reused | Reject the complete shared-recombiner graph even if its plane labels look safe |
| Healthy digit/chunk bounds certify arbitrary faulty FP32 returns | False | Bound faulty values independently or use exact/delimited arithmetic and abstention |
| FP64 syndrome subtraction followed by subtractive correction always recovers a finite original | False | Recover from intact code coordinates; finite precision and healthy-code compatibility still matter |
| Lossless wide-R representation makes native rounded outputs satisfy Hu=0 | Unsupported | Need a matching arithmetic contract, not just representable coefficients |
| Native row replication can form checks of the actual rounded data | Credible conditional alternative | Requires bit-identical healthy replay, independent copies, exact retained combines and complete check-domain confinement |
| Two actual remaps can recover a deterministic native word with one fixed confined lane | Credible conditional comparator | Requires complete independent owners/retention and a changed MAC acceptance policy; no adoption is implied |

For unrestricted error amplitudes on support F_l, exact correction requires rank(H restricted to F_l union F_h)=size of that union for every lane pair. Detection checks each F_l separately. The result certifies the word, not necessarily a unique physical lane.

For G4/r2 with C=(sum; weighted1..4), every two H columns are independent. Under that envelope all final-coordinate supports must be singleton; six coordinates require six distinct domains. Four local lanes with r3 still cannot provide the same universal correction objective; r4 is a possible exact comparator, not an adopted checksum count. Restricted physical modes, known erasures or temporal observations can change the bound and need their own proof.

The queue's all-planes-on-one-owner rule is a convenient sufficient construction. A split check is not inherently invalid if every participating domain still affects only that check in the group. Conversely, a recombiner that spreads one domain to data and checks invalidates the certificate.

## Decisive checks and limits

This synthesis independently rechecked small equations/owner sets, not an operation engine or FP decoder campaign:

- Shared accumulator witness: intended u=(1,0,0,0,1,1), one MAC LSB-stuck0 used for y1 and both check combines, gives observed all-zero u and H e=0. Resets do not heal it. This is a proposed MAC arithmetic reuse path, not an unrelated controller/address fault. An actually independent healthy combiner excludes this initiation; its hardware provenance must be stated.
- Large-return witness: binary64 M-(M-2)=0 for M=2^65. Replacement from intact z0=2 and other data0 returns2. Strict T=0 revalidation rejects the subtractive wrong0; a tolerant post-test can behave differently, with no T selected here.
- Tiny-return witness: eta=2^-149 added to y1 beside y2=200704 is invisible to binary64 C*y. Exact integer residuals on the2^-149 grid are(1,1). This establishes arithmetic visibility, not measured task harm or mandatory recovery below T.
- Cycle remap owner sets: for each of four bad lanes, the two affected row sets intersect in that lane; with one disagreement a lane outside its two suspects is healthy. This checked selection logic only, not native dispatch or physical propagation.

Stress's checksum-only huge-partial witness, raw R=-1 sign-cell mutation to32767, and native-capability findings remain report-qualified evidence. Two signed-byte planes cover clean integer R but not every corrupted R16 pattern; materialized FP digits/copies create different storage codewords and must not inherit the old raw-bit repair theorem without revision.

Direct reconstruction is established ABFT practice rather than novelty: the author preprint's dABFT excludes identified corrupt values when recomputing correction, addressing cancellation from exponent damage. [Moldaschl, Prikopa and Gansterer, §§3.3–4/Algorithm2](https://eprints.cs.univie.ac.at/5346/1/authorpreprint_forarchivingonline.pdf). That source does not validate PIEC ownership, a native path, threshold or PIM cost.

Alternatives' exact dyadic containers are bounded proposals: finite binary32 returns permit a signed282-bit G4 residual envelope on2^-149 units; the specified scaled-partial path uses a signed306-bit envelope on2^-158 units. Five64-bit words fit either. These are derived format/count bounds, not measured area or a general guarantee for arbitrary formats. Exact decoding of a rounded check cannot recover information already discarded before the decoder.

## Ranked candidate directions — at most three

| Rank | Direction | Why competitive | Trade-off and decision-changing outcome |
|---|---|---|---|
| 1 | **Certified checksum path with direct recovery from intact coordinates** | Smallest change preserving checksum correction; avoids using a huge corrupt return in replacement. Exact/delimited verifier arithmetic addresses the shown absorption/cancellation | Still requires compatible healthy y/z, complete support and charged wide controller operations. Reject shared-recombiner graphs or clean arithmetic mismatch; FP validation remains deferred |
| 2 | **Row-factored native checksum execution** | Avoids wide-R multiplicands and can encode deterministic rounded native row outputs using independent replay copies | G4 needs4 primary+8 check-row dots; two extra W copies, exact check objects and revised storage audit. Favor only when real native replay/copy capacity is cheaper than wide/digit checks |
| 3 | **Two remapped native observations with selective recovery** | Avoids syndrome subtraction and wide-R runtime dots; under one fixed domain, zero/two disagreements need no third dot and one disagreement needs one outside-owner replay | Changes the MAC acceptance/recovery policy; comparison only, requiring explicit later review. Real remapping, bit-identical healthy results, retention and separately audited W/R are essential |

Spatial G4 ring/local G2 remains the placement substrate for rank1/2; neither is declared realizable. The stopped selector proposal is not a candidate. Cell repair EXP-20261011-01 remains complementary, with its fixed-cell recurrence and bounded retry, rather than becoming a fourth ranked direction.

For eight outputs/two four-lane PUs, capability-dependent product counts are:
- hypothetical native wide-R R4:12K;
- integer two-plane R4:16K;
- six-digit E4M3 representation-only R4:32K;
- row-factored checks:24K;
- two native data passes:16K, at most17K with one selective row, or24K with an entire third pass.

These count products, not cycles, bandwidth, native minimum shapes, storage audits, combining or energy. The six-digit healthy chunk reference adds hundreds of chunk resets/returns; it is not a preferred implementation.

Illustrative canonical FP storage is12 bytes/column/G4 for W8/R32. Factored copies expand it to20 (+66.7% total payload); separate exact check objects and epoch audits cost more. The restricted expanded clean tuple's distance-five proof is analytical, with a different sole-bit audit mechanism; no expanded FP codec campaign is queued. Native comparison retains two binary32 observations (64 bytes/eight outputs) plus replay/checkpoint data. Repeated compute equality alone cannot validate corrupted stored W.

## Highest-information experiment and queue change

Update **EXP-20261011-02**, still PROPOSED, with a dated Stage0/candidate addendum. No new EXP ID is needed: the existing job already targets the complete spatial/width execution graph.

The next slice is a bounded exact CPU structural/operation comparison:
1. Build final-coordinate supports including reconstruction; reject the shared MAC accumulator witness before granting any certificate.
2. Compare existing N16/P8 paths with row-factored independent copies and the cycle-remap/selective comparator under the same INT8 exact kernel and physical product/accumulator proxies.
3. For checksum candidates compare subtractive versus direct-from-survivors reconstruction, requiring exact original-word publication and no W/R edits.
4. Count copy, partial, check-object, dispatch, replay and audit obligations; keep native capability and hardware feasibility explicitly OPEN.

The addendum specifies K, groups/precisions, exact fault sites/persistence, seeds/trials, gates, recovery budgets, metrics, costs and output subdirectory. It uses integer operation traces; it does not implement a native FP8 decoder, sweep T, test task quality or restart user-deferred FP correction validation. Six-digit/native scenarios enter the capability ledger as analytical alternatives only.

The golden classifier labels outcomes and never manufactures an alarm, selection, repair or recovery trigger. For the cycle comparator the online owner-set logic, not gold, chooses the recovered observation. For factored checks every check-row operation is faultable and assigned; copying the primary y into checks would fabricate independence.

Decision-changing results:
- A supposedly valid support certificate accepting the shared-recombiner graph rejects the ledger/certificate implementation.
- Certified exact checksum or remap cases with wrong publication reject that comparator; universal abstention fails the supported recovery objective.
- Matching healthy factored dots but unacceptable copy/traffic cost keeps the wide path or selective comparator competitive; counted products alone do not select a design.
- Absent documented wide-R/native replay/remap/combiner capability, leave the implementation dependency OPEN. Passing a hypothetical CPU graph is not hardware evidence.
- Native healthy rounding mismatch or finite-return instability remains a future FP obligation; exact integer success cannot upgrade it to validated FP correction.

## Possible paper evidence, only after validation

A figure could pair the complete lane/plane/recombiner graph with certified supports and publication outcomes. A second could compare counted products, moved bytes, copy/retention capacity and completed recovery under the same declared fault contract, clearly separating hypothetical capability cases.

Potential claims are limited to validated specified software contracts: complete support certification rejects the coherent shared-recombiner escape; direct survivor reconstruction avoids the constructed cancellation; or selective remapping returns the deterministic healthy native word under its certified fixed-domain contract. Native FP arithmetic/threshold safety, task-quality harm, physical full-lane coverage, usable redundancy, latency/area/energy and novelty remain unproved.

## Single next-day review item

Review **the documented native checksum/replay path and the physical owner of final reconstruction** in the revised EXP-20261011-02. Approve or revise that complete execution contract before choosing wide checks, factored checks or selective remapping.
