# Explore — a final-operand capture certificate

- **Date:** 2026-10-21, Asia/Seoul; heartbeat 2026-10-20T15:58:53.642Z.
- **Pass / status:** 01 Explore. Conditional deductions and **PROPOSED** architecture; no promotion to CONFIRMED.
- **Source:** SeomgimJeong/PIMABFT_GPT / main, read head **96514aad2938880ece9ed9833b320e96f1b27dc1**; exact input blobs below.
- **Performed:** scoped source/literature review, mathematical/architectural analysis and isolated scalar calculations. No repository engine, native FP8 codec, server/GPU campaign, T/quality calibration or benchmark.
- **Write scope:** this report only. Context, core, CURRENT, queue, completed artifacts and schedules are unchanged.

## 1. The single highest-priority question

> Can an independent raw checker reuse the final numerical W operand captures instead of rereading W in a dedicated post-use scan, while preserving the current single-cell and separate-MAC guarantees?

The 24 scoped source blobs match the previously reviewed source state; this run rechecked the required handoff and current queue amendment. The governing user handoff still prioritizes affordable larger G with complete reliability/cost conditions. The queue's newest original-information proposal and R0 readiness amendment remain PROPOSED. R0 is a static raw repair slice; it has no numerical outputs and cannot validate the capture-reuse scheme studied here. [Group priority](../active/2026-10-13_group_size_guarantees_and_cost.md), [queue](../../30_experiments/QUEUE.md).

The indexed checker requires every raw W/R bit to reach an independent checking path. That requirement does not necessarily mean an additional array read of W: numerical work already fetches its operands. The unresolved issue is whether those captures form a valid historical certificate, especially with repeated reads and a later D2 recovery query.

**Main deduction:** a checker may certify the exact raw bytes captured for computation, at the same capture event, if it represents one appropriate captured value per protected location. In a general dataflow, each selected capture must follow every relevant capture for that location. For the **strict complete-batch D2 comparator**, a stronger control-flow argument allows the final B capture alone: a clean B witness prevents a cell-induced disagreement, so the later conditional query is unreachable; in the exclusive MAC branch storage remains pristine.

This can remove the dedicated post-use W reread under explicit conditions. It does not remove W checking work, independent tap delivery, the original full pre-audit, separate numerical validation, or the default full postpatch audit. It does not adopt D2, a native interface, a different T or a broader fault model.

The most important architectural limit is availability of the **actual original-format raw operand stream before conversion and outside the MAC fault graph**. A result-only API does not provide it. If the interface is absent, the proposed saving is unavailable; the queued full raw scan remains the comparator.

## 2. Facts and evidence boundaries

**Repository-backed scope.** One raw W/R cell manifests after correct encoding and persists until genuine repair; recurrence is the same cell/polarity after correct rewrite and renewed exposure. MAC faults are evaluated separately. x, scales/metadata, verifier, retained state and ordinary control/addressing have explicit normal/protected boundaries whose native realization is OPEN. Simultaneous cell+MAC, multiple-cell/burst, RowHammer, selector/control and permanently stuck storage are not added targets. [CURRENT](../CURRENT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

FP8, checksum correction/retry and one generous preselected metadata T remain the direction. Empirical FP/T/quality/correction work remains user-DEFERRED. A raw capture certificate is a storage-channel condition, not another numerical threshold. Available OD-ECC redundancy and actual recovery interfaces remain OPEN. [Threshold note](../active/2026-10-08_static_threshold_rangeguard_review.md).

**Existing DONE evidence remains model-specific.** The October 12 campaign reports 244,480 primary cell policy records, zero wrong publication/misrepair and 5,376 exhausted-recurrence DUE records. Its separate Stage0/K32 MAC pilot reports 10,710 initial executions and 19,725 paired outcomes; six supported candidates have zero wrong publication/DUE/storage writes. These do not validate a raw tap. Manifests retain base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked source hashes; the base alone is not the full executed tree. Paired/gate/control totals are not independent physical rates. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

**Literature-backed precedent.** Caminiti et al. accumulate fingerprints during data accesses, defer checks, and explicitly account for repeated access patterns; avoiding repeated full-vector reads is part of their design. Their randomized fingerprints, replicated storage and reliable private-state model do not establish the deterministic sole-bit theorem or PIM data path proposed here. Reusing reads is not itself a novelty claim. [*Dynamic programming in faulty memory hierarchies (cache-obliviously)*, FSTTCS 2011, §3 p437 and §4 pp439–440](https://drops.dagstuhl.de/storage/00lipics/lipics-vol013-fsttcs2011/LIPIcs.FSTTCS.2011.433/LIPIcs.FSTTCS.2011.433.pdf).

Hamming's position-based parity checks ground the binary location signature and its single-error interpretation. They do not specify native PIM tap hardware or its cost. [Hamming, *Error Detecting and Error Correcting Codes*, BSTJ 1950, §§3–4](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf).

## 3. The certificate object and general theorem

Retain the queue's stable raw layout. For layout I, each column contains G signed-W8 bytes followed by P16 and Q16 through G16, or P16 and Q24 from G32. Let C=G+B_R, L=CK, n=8L, with B_R=4/5. W[i,k] has logical byte offset

$$

b(i,k)=kC+i,\qquad i=0,\ldots,G-1,

$$

and bit t has one-based label j=8b+t+1. This logical label must map bijectively to the actual protected byte. Row-wise numerical read order is generally not column-major label order. A read ordinal is not a valid replacement label.

The protected original fingerprint is

$$

F_0=(p_0,\sigma_0),\qquad
p_0=\bigoplus M_j^0,\quad
\sigma_0=\bigoplus_{j:M_j^0=1}j .

$$

All original references stay fixed. For a selected captured image $\widehat M$, compare

$$

(d,s)=F(\widehat M)\oplus F_0.

$$

A pristine captured image gives (0,0); one changed raw bit c gives (1,j_c). Complete binary reduction, indexing, reference, retention and write gating are independent of the exposed MAC path.

**Deduction T1 — general capture certificate.** For each protected bit c, select a captured value at A_c. For every protected-value capture U_{o,c} that can affect a retained current output/certificate o, require

$$

U_{o,c}\le A_c.

$$

Equality means the *same captured raw bytes* feed the computation and checker. The normal operand buffer subsequently preserves that value; numerical arithmetic may finish later.

With one persistent bit and no restoring write during the relevant interval, the assembled selected image is pristine or differs at that bit. If it is clean, the bit had not manifested by A_c, hence could not have affected any earlier U_{o,c}. A positive syndrome identifies the actual stored bit. Persistence permits a charged fresh target-word reread before the first qualified repair.

The binary argument operates on original-format bits, including FP encodings; layout I below supplies only an exact-integer cost/reference example. It does not validate FP8 numerical correction, T or task quality.

This is a historical storage-use certificate. A bit may change after its selected capture, leaving current completed outputs correct but storage latent-dirty. It does not certify arithmetic, future reuse, or current storage health forever.

**Necessary implementation conditions:** actual raw values before widening/quantization/canonicalization; correct location/length coverage; no hidden correcting read, scrub, R regeneration or restoring write erasing history; normal capture/control/buffers; an independent checker; no release before numerical and storage gates complete. These are conditions to prove and cost, not documented native capabilities.


Under the sole-bit model, only a complete clean result (d,s)=(0,0), or a complete, qualified positive d=1 with 1≤s≤n, has the stated interpretation. Missing coverage, an invalid label or any other inconsistent syndrome cannot authorize a write. Broader corruption can alias these signatures; its safety is not established by this model.

### 3.1 Why XORing all reads is wrong

**In-scope cell witness against a naive tap.** Begin with a valid all-zero W/P/Q image and x=1. After the clean pre-audit, W[0,0] bit0 sets to1 and persists. Healthy A and B both read1 and return1 for that row, while the intended output is0. D2 sees agreement.

If the checker XORs both raw reads using the same label, their parity and indexed contributions cancel:

$$

(1,1)\oplus(1,1)=(0,0).

$$

R remains correctly stored as zero and supplies no contribution. The naive checker therefore matches the all-zero original reference and can falsely release the wrong result. One physical cell event suffices; no query or second fault is needed.

The correct final-B image contains that bit **once** and yields (1,1). Repeated B fetches or incidental overreads can create the same cancellation if blindly folded. The certificate is a selected image, not an unqualified multiset of memory accesses.


## 4. A narrower theorem for strict batch D2

**Repository-backed comparator, not an adopted native kernel.** The queue specifies complete A then complete B, increasing row order and sequential invocation order e. A owns row i on unit i mod4; B uses (i+1) mod4. Raw returned words define disagreement edges. The intersection of their endpoint sets constrains a unit diagnosis; at most one matching, outside-owner row query follows complete B when the disagreement set D is nonempty. No G4 disagreement-count cap is imposed at larger G. R is not a numerical operand of this D2 comparator. [Queue, EXP-20261018-01 and EXP-20261019-01 StageB](../../30_experiments/QUEUE.md).

Let e*=E−1 be the last invocation, and let B* select the final relevant original-format B capture of each W byte in that invocation. The queue has E=1 or4. The comparison here is eligible only when:

1. Every A operand capture precedes the corresponding complete B phase in the **actual capture trace**, and previous invocations, including their queries, complete before e*. A command issue label alone is insufficient.
2. Each returned numerical row depends only on its own W row, the retained healthy x and ordinary healthy state. No hidden R consumption, cross-row normalization or downstream dependency is included.
3. For healthy data and arithmetic, A and B return exactly the same raw word for every row; any query uses that same row function. Different native FP reduction orders are not silently assumed equivalent.
4. There is no W/R write or hidden restoring read during the original numerical interval. The fault is either the one persistent W/R bit or the separately modeled MAC episode, never both.
5. The only post-B numerical raw query is the stated D-triggered query; no unconditional, speculative or diagnostic protected-data read can affect the retained result after B*.

**Deduction T2 — conditional final-B certificate.** Combine F_W(B*) with a fresh read-only R fingerprint after all original numerical work. Under these conditions, a clean combined fingerprint is sufficient to exclude storage corruption from every retained numerical result, even though a permitted D2 query would occur after B*. A positive fingerprint is handled by the existing qualified repair path.

Proof by branch:

- **Cell in W, negative B* witness.** The target bit was pristine at its selected B* capture; persistence then implies that every earlier capture of that bit, including all preceding invocations and the final A, was pristine. Any later manifestation affects only the target row, whose A/B raw operands have already been captured. All other rows are unaffected. Healthy A/B equality gives D=∅. Therefore the final invocation cannot issue the conditional query. There is no dirty later query left outside this certificate.
- **Cell in W, positive B* witness.** The assembled image differs in the sole actual bit. If a later D2 query reads it, it remains dirty; the location witness is not made stale by that read. Outputs remain tentative, and the existing cell repair route replaces all affected E consumers with fresh postwrite computations. A dirty query cannot establish authority to release or deconfigure a healthy unit.
- **Cell in R.** D2 does not consume R, so this fault cannot create a numerical disagreement. The separate fresh R component detects any manifestation by its capture; a later one can leave latent storage damage without corrupting current D2 outputs.
- **MAC episode.** W/R storage remains pristine throughout, including every query. The independent binary stream is clean. Numerical correctness or DUE still requires the separately qualified D2 MAC argument for the actual supported fault/owner graph; the storage certificate supplies none of that arithmetic guarantee.

For the W-cell negative case, the nonempty-D antecedent is impossible. It would be incorrect to refute T2 with “clean B, then cell, then dirty D2 query” without accounting for what triggered that query. With exact healthy A/B matching, that sequence requires another fault or a different query rule. The same one-cell sequence **is** a valid counterexample to a broader implementation that queries unconditionally or because of benign FP disagreement. Such an implementation must use §6 or retain a later full scan.

The proof allows a late cell after B* to leave storage dirty. It certifies the historical operand values of this transaction, not a healthy memory snapshot at release. A future transaction retains its full pre-audit. The report proposes no safe refresh cadence or physical-rate estimate.

**Native FP boundary.** Exact healthy raw matching is a condition of this comparator, not evidence that every FP8 backend satisfies it. If native A/B can differ normally, the implication D=∅ fails and the specialized certificate is ineligible. Keeping the later scan or explicitly maintaining latest contributions resolves the dataflow issue without changing the single preselected numerical T or launching its deferred calibration.

## 5. Proposed architecture, preserving the existing recovery policy

The proposed delta is only the post-use W read source. Keep the queue's full pre-audit and full postpatch validation. It is an analytical comparator to the queue, not permission to substitute its scans or run its planned stages.

| Phase | Required behavior and evidence |
|---|---|
| PRE | Perform the existing complete raw audit before original work. A repair here spends the same one-write/one-patch allowance. Freeze original references; never derive them from received W. |
| RUN | Retain x and tentative A/B alternatives. During the final relevant B phase, fan out each **same captured original-format W byte** to the numerical consumer and an independent checker. Contribute exactly once under its actual physical/logical location. |
| QUERY | Apply only the declared strict D2 query rule. Keep its result tentative. A positive cell witness supersedes cell-induced owner diagnoses. |
| SEAL | After all original numerical operand captures, queries and relevant epilogues drain, obtain fresh raw R bytes and combine with the selected B contribution. Check complete coverage, reference/label range, binary result and numerical eligibility. |
| CLEAN | Release only if both storage and numerical gates allow it. This is a historical-use conclusion; late latent damage is recorded separately from current-output safety. |
| POSITIVE | Apply the existing whole-image qualification and fresh target-word reread before write. A qualified W witness invalidates every E result dependent on that W row, stale resident operands and provisional cell-induced owner diagnoses. A qualified R-only witness has no D2 numerical consumer. |
| REPAIR | Make the one permitted correct word write while preserving neighbors; perform fresh readback and complete target-column/code verification. Reload original x and the repaired physical operands. REPLACE matching affected rows or the declared full group; do not add a correction onto a dirty result. |
| FINAL | After all patch operands drain, retain the existing full fresh read-only postpatch audit and numerical gates. Spent-budget recurrence, missing evidence, failed readback or unmatched replay ends bounded DUE, with no second corrective write. |

If PRE already repaired and a same-cell recurrence occurs in RUN, the tap may detect it but grants no new write budget. The correct result is DUE under the existing policy. This proposal neither turns recurrence into a stuck cell nor uses knowledge of the injected site at runtime.

### 5.1 Interface conditions that decide feasibility

**Original bytes.** Tap the bytes that actually supplied the numerical operand before decoding, widening, sign extension, FP canonicalization or conversion. A widened value or returned dot product need not identify its original storage bits. A normal immutable raw buffer may fan out the same capture to both consumers. An API exposing only results cannot implement the proposed certificate.

**Independent path.** Capture feed, binary folding/index generation, original reference, retained state, comparison and write inhibit must remain outside the exposed MAC graph. Sharing a damaged accumulator is ineligible. Shared physical paths require an explicit owner/exposure account; assigning a “checker” name does not establish independence.

**Coverage rather than read counts.** Use b(i,k)=kC+i, even when the operand traversal is row-major. Select the final relevant capture of each protected W byte; do not XOR all visits. A kernel that rereads some operands needs explicit replacement records, a schedule proving the selected visit is final, or a later full scan. A zero x, skipped product, sparse kernel, early exit or cached value is not proof of a fresh complete raw W capture. Missing physical-byte coverage requires charged reads of the missing bytes or fallback to the full post-use audit. An aborted transaction withholds outputs.

**R remains a separate obligation.** D2's W operand stream does not cover P/Q. Read all physical R bytes, including unused/high bits of each declared word. A PIEC numerical implementation that actually consumes R needs a fresh last-use argument for those reads; the D2 proof does not transfer automatically.

**Timing and physical copies.** The selected capture event, not arithmetic completion, defines the certificate. Every claimed physical copy must be covered if remapping duplicates W storage. Reusing one copy's clean witness to certify an unobserved second copy is invalid. No decoder fault is added to the target model: correct mapping, length and normal control remain explicit assumptions.

The native readiness outcome for each condition is presently **OPEN**, or **UNAVAILABLE** for a result-only interface. It must not be recorded as a measured capability merely because the reference model can supply the bytes.

## 6. Fallback for a broader post-B query schedule

T2 avoids retaining old row fingerprints solely to accommodate the strict D2 query. A broader implementation may instead maintain the latest selected image explicitly.

For an actually reread subset J, linearity gives

$$

F_W^{new}=F_W^{old}\oplus \phi_J^{old}\oplus \phi_J^{new},

$$

where both $\phi_J$ contributions use the **same physical positions and labels**, and the old contribution is the actual value previously included in the aggregate. Replace the stored old record with the new one after every update. Repeated queries remove the latest included value, not the initial B value.

A fresh reread cannot reconstruct a missing old contribution. For example, a clean B bit contributes (0,0); it changes before a permitted unconditional query, which contributes (1,j). If a second fresh dirty read is falsely treated as the old contribution, updating gives

$$

(0,0)\oplus(1,j)\oplus(1,j)=(0,0),

$$

concealing the dirty query. Persistence makes both fresh reads identical; it does not make either the historical B value.

This counterexample uses the in-scope single persistent cell but a **broader dataflow than strict D2**. Correct fallback choices are retained actual old raw bytes/fingerprints, a proved replacement interface, or a complete fresh postquery audit. They are not free reads or a new fault class.

If J is a full row chosen only after all B returns, a straightforward directory retains G row fingerprints: G×2 bytes through G64 and G×3 bytes at G128/256 for K32, before coverage/association metadata. That is 8,16,32,64,128,384,768 bytes across the seven G values. Partial-row queries require matching subset records or a proved whole-row replacement. A carefully specified streaming choice of one query candidate may retain fewer records, plus bounded in-flight association state; it must prove when J is selected and what old contributions remain available. Do not silently grant that optimization to an asynchronous API.

The proposed main comparison uses T2 and charges no such row directory. If its control-flow conditions fail, either charge the necessary records/updates or use the queued later full scan. A numerical result is never used to synthesize the missing raw history.


## 7. Larger-G cost comparison

### 7.1 Dedicated audit reads, with all numerical work held equal

Let $W_b=GK$, $R_b=B_RK$, $L=W_b+R_b$. Consider a clean PRE and either no repair or one qualified late repair followed by the default full final scan. The figures below count **dedicated raw audit-array read bytes only**. They exclude numerical operand traffic, independent fanout transport, target reread, local column verification, neighbor/write/readback units, patch traffic and retained-state access.

For eager BE:

$$

\begin{array}{rll}
\text{clean baseline}&=2L,&
\text{capture}=L+R_b,\\
\text{late-repair baseline}&=3L,&
\text{capture}=2L+R_b.
\end{array}

$$

The only logical read-volume reduction in either branch is $W_b$. The final recovery audit is still full.

| G | L bytes | R bytes | Original reference bytes | Clean: full → capture | Late repair: full → capture |
|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 128 | 2 | 512 → 384 | 768 → 640 |
| 8 | 384 | 128 | 2 | 768 → 512 | 1,152 → 896 |
| 16 | 640 | 128 | 2 | 1,280 → 768 | 1,920 → 1,408 |
| 32 | 1,184 | 160 | 2 | 2,368 → 1,344 | 3,552 → 2,528 |
| 64 | 2,208 | 160 | 2 | 4,416 → 2,368 | 6,624 → 4,576 |
| 128 | 4,256 | 160 | 3 | 8,512 → 4,416 | 12,768 → 8,672 |
| 256 | 8,352 | 160 | 3 | 16,704 → 8,512 | 25,056 → 16,864 |

K=32 throughout. The binary index width m=ceil(log2(8L+1)) is respectively 12,12,13,14,15,16,17; the original (p0,sigma0) allocation is ceil((m+1)/8). Those 2/3 bytes are additional to P/Q, not a replacement for R. A working fold accumulator, coverage/control state, native padding and protection/transport cost are separate. A logical three-byte record need not occupy three physical bytes.

For lazy BL, the post-use tap can supply parity first, but an odd result still triggers its declared complete **fresh indexed locator**, recomputing both d and s. Under the same clean-PRE/late-repair branch, dedicated reads change from 4L to 3L+R_b. A parity-only negative witness is sufficient only under the same sole-bit/coverage/temporal assumptions. It cannot supply an original raw bit or authorize an ambiguous numerical repair.

There are still 2EGK numerical W operand-byte deliveries for ordinary A/B, plus any permitted query and recovery. Actual array fetches may be coalesced, cached or duplicated and require their own accounting. The checker must still process all L logical bytes. It also receives GK original-format W bytes on an independent path; this delivery is not free just because no dedicated W array scan occurs. A result-only backend needing another fetch provides no promised saving.

### 7.2 An aligned-unit example changes the small-G conclusion

**New illustrative calculation, not a native LPDDR6 command model.** Assume a 16-byte-aligned group base, contiguous packed layout I, a 16-byte minimum raw read unit, no padding, and ideal coalescing so every distinct required unit is fetched once. To obtain all R bytes, read the union

$$

\mathcal U_R=\bigcup_{k=0}^{K-1}
 \left\{\left\lfloor {b\over16}\right\rfloor:
 kC+G\le b<kC+C\right\},\quad
R_{16}=16|\mathcal U_R|.

$$

All L values here are multiples of 16, so an aligned full scan reads L bytes. Replace R_b by R16 in the preceding dedicated-read equations.

| G | R-cover bytes at 16 B | Saved per post-use scan | Clean total | Late-repair total |
|---:|---:|---:|---:|---:|
| 4 | 256 | 0 | 512 | 768 |
| 8 | 384 | 0 | 768 | 1,152 |
| 16 | 512 | 128 | 1,152 | 1,792 |
| 32 | 640 | 544 | 1,824 | 3,008 |
| 64 | 640 | 1,568 | 2,848 | 5,056 |
| 128 | 640 | 3,616 | 4,896 | 9,152 |
| 256 | 640 | 7,712 | 8,992 | 17,344 |

At G4 and G8 the R segments touch every unit in the group: the post-use array-read saving is zero under these assumptions. At G16 it is 128 bytes rather than the 512 logical W bytes. For B_R=5, segment starts traverse all offsets modulo 16; eight of 32 segments cross a unit boundary, yielding 40 distinct units or 640 bytes. Thus at G256 the raw R demand is 160 logical bytes but 640 bytes in this model.

Union the per-unit R-byte masks and fold each logical R byte once. Ignore incidental W bytes in these reads for the B-only aggregate. XORing them on top of their B contributions would recreate the multiplicity bug. Using the newer incidental W values requires correct old-value replacement or rebuilding a full post-use view. For small G where the units already cover all bytes, the existing full scan may be the simpler comparator.

Actual native granularity, base alignment, padding, gather support, reuse, repeated P/Q requests and command scheduling remain OPEN. Uncoalesced requests can cost more than this ideal union. The table is read-volume arithmetic, with no latency, energy, area or usable-redundancy claim.

For any chosen cost measure, the capture proposal helps only when the eliminated dedicated read cost exceeds its new costs:

$$

C_{\rm full\ postread}-C_{\rm R\ supplement}
>
C_{\rm independent\ tap}
+C_{\rm selection/coverage}
+C_{\rm synchronization}
+\Delta C_{\rm checker/state}.

$$

The common PRE, default FINAL and unchanged numerical work cancel only if actually identical. A slower critical path or larger protected buffers can defeat a byte saving.

### 7.3 Compare against a numerical checker with the same interface

Do not compare an optimized binary tap only against an artificially unoptimized N. If the same original-format W stream and independent exact arithmetic are available, N can in principle accumulate per column

$$

\widehat P_k=\sum_i W^{capt}_{ik},\qquad
\widehat Q_k=\sum_i(i+1)W^{capt}_{ik}

$$

and compare to the separately read physical P/Q words, while also maintaining the required parity/qualified witness. For the reference layout this can require 2K running wide sums, e.g. 512 bytes for two signed 64-bit arrays at K32, before parity, candidates, target reread and other metadata. This is an example state organization, not a native allocation requirement or proof that its arithmetic is cheap.

One changed W8 raw bit corresponds to its exact signed-word delta; high physical P/Q bits and full word widths remain part of N's validation. The queued N validity, uniqueness and original-bit conditions are retained. Availability of W captures alone does not resolve an ambiguous FP raw repair or prove the independence/width of a native Q reduction.

The binary checker may have much smaller fold state, while N can offer useful numerical-code checks. Neither advantage selects a winner without the actual independent owner graph, full operation cost and source/reference protection. Raw-byte reuse is an interface opportunity shared by eligible methods, not evidence that BE always beats N.

Retained outputs remain substantial at larger G: for four-byte row words, E4/G256 selected outputs alone occupy 4EG=4,096 bytes, retained A/B alternatives 8EG=8,192 bytes, and W8-sized x payload EK=128 bytes. These are illustrative payloads before owner edges, old candidates, original references, protection and alignment. The capture proof does not erase these objects or expand the completed MAC pilot's support to a whole lane.

## 8. Assumptions, unresolved risks and decision

| Item | Status and implication |
|---|---|
| One raw persistent W/R bit, recurrence only after correct rewrite | Repository scope. Necessary for the assembled-image proof. Multiple flips can cancel or alias; no broader guarantee follows. |
| Cell and MAC episodes mutually exclusive during the transaction | Explicit analytical boundary. A MAC-triggered query plus a late cell would invalidate the specialized negative argument. No joint-fault claim. |
| Complete ordered A/B captures, sequential E, row-local W and query only on nonempty D | Conditional reference schedule. Hidden prefetch, different query triggers or a dependency beyond the row require renewed analysis or full-scan fallback. |
| Healthy native A/B/query return the same raw row function | Required by T2; native evidence OPEN. Ordinary FP disagreement must not be silently treated as impossible. |
| Same original raw bytes reach computation and checker before conversion | Required new interface. Native availability OPEN; result-only interfaces are UNAVAILABLE for this optimization. |
| Independent checker, original reference, retained x/state and write gate | Existing normal/protected boundary, with a new raw feed to account for. Physical realization/cost OPEN. |
| Complete byte/label coverage, ordinary mapping and no hidden restoring writes | Explicit implementation obligation within normal control assumptions; no new selector-fault protection target. |
| Actual read/write units, accessible OD-ECC capacity and native replay/readback | OPEN. The 16-byte geometry is illustrative; no physical feasibility claim. |
| Late latent damage after selected capture | Allowed historical-use outcome, distinct from wrong publication. Full next PRE remains; no rate/cadence result. |
| Default full postpatch audit and one-write/one-patch budget | Preserved. Same-cell recurrence can force DUE. No optional WATCH, second write or hidden oracle. |
| Numerical T, FP8 task quality/correction and hardware benefit | Still DEFERRED/OPEN as recorded. No calibration, adoption or benchmark performed. |

**Decision of this Explore pass — conditional proposal only.** The repeated-read cancellation is a real in-scope safety failure of the naive tap. A selected raw image avoids it. Strict D2 has an additional useful property: the query rule itself closes the negative cell case, so retaining G row fingerprints is unnecessary for that narrow schedule. If native raw capture and exact healthy row matching are unavailable, retain the queued post-use scan. If available, compare total independent-path cost at larger G; do not select G or a checker from the logical byte table.

**Next bounded research handoff, not execution approval:** review the capture interface and exact healthy row semantics against the existing R0 readiness card. Record MODEL assumptions separately from native documentation/OPEN/UNAVAILABLE, and mark whether the actual schedule satisfies T2 or needs §6. R0's K1 static repair slice has no A/B numerical work, so passing it would not validate this reuse mechanism. Any later chronology integration must retain the queued Stage0/readiness and approval gates; no new experiment ID, queued matrix, status or autonomous run is added here.

## 9. What was actually checked in this pass

The in-memory scalar calculation used K32 and the seven required G values. It derived C, L, W/R bytes, binary widths/reference allocation and dedicated-read formulas. An independent review checked the same logical totals and the set union of aligned 16-byte R-cover units. No repository implementation, codec, random injection, device or benchmark was run.

A separate symbolic four-case truth table used one W bit, healthy exact row arithmetic, x=1 and the strict conditional query rule:

| Manifestation cut | A raw bit | B raw bit | A/B disagreement/query | Final-B bit syndrome |
|---|---:|---:|---|---|
| Inactive | 0 | 0 | No | (0,0) |
| Before A | 1 | 1 | No | (1,j) |
| Between A and B | 0 | 1 | Yes; query reads1 | (1,j) |
| After B | 0 | 0 | No | (0,0) |

This is a causal sanity check, not an exhaustive FP8/cell/MAC campaign. The mathematical proof supplies the general schedule argument. Zero x or an error with no numerical effect may remove a disagreement but does not remove the raw positive syndrome. The naive two-read cancellation and the incorrect fresh-value subtraction in §6 were also evaluated as literal XOR identities. Their respective strict-D2 and broader-dataflow scopes remain separate.

Source review first used the context, complete three-file core inventory and CURRENT, then CURRENT's priority handoff and explicit source set. The completed READMEs explicitly delegate their linked analysis/provenance, which supplies the six recorded descendants below. No professor meeting input is linked. Exact blobs reconcile unchanged previously read inputs; the queue's current R0 amendment was reread. No unlinked nightly bodies, whole-repository tree, source engine or run directory were scanned. The queue's October 20 PARTIAL inventory is a historical observation at a783d6ae3b8fe8e3f5d8eb07adb0450a21142715, not proof of today's missing reports or scheduler state.

This report adds deductions/proposals and an analytical cost model only. Existing completed counts remain their original evidence, and no claim moves to CONFIRMED.

## 10. Exact source ledger

Paths are relative links to the source repository; all were read on main, with the following Git blob identities. The complete 00_core directory contained only the three entries listed. The read head was 96514aad2938880ece9ed9833b320e96f1b27dc1. Main still matched this head at publication preflight, and the target report path was absent. External primary literature is linked in §2.

| Source | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `cd959e8e21705939ce36419576a314470636bb13` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](../../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](../../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](../../10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](../../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](../../10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [10_workspace/active/2026-10-08_repository_audit.md](../../10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |
