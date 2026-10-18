# Explore — independent parity as storage-write authority

- **Date:** 2026-10-19, Asia/Seoul; heartbeat 2026-10-18T15:59:00.765Z.
- **Pass / status:** 01 Explore. Mathematical deductions and **PROPOSED** implementation conditions; no proposal promoted to CONFIRMED.
- **Source of truth:** SeomgimJeong/PIMABFT_GPT, main, read head **06f6440558210f137b6ea9f70a08489c1eade314**; input blob ledger below.
- **Performed:** scoped repository review, primary literature research, independent mathematical/architecture review and isolated scalar arithmetic.
- **Not performed:** implementation, campaign execution, native FP8 codec, T/quality calibration, GPU/server job, RTL or hardware benchmark.
- **Authorized write:** this report only. Context, core, CURRENT, queue, completed artifacts and schedules are unchanged.

## 1. The single highest-priority question

> Can one independent raw-parity witness safely authorize storage repair by a P/Q locator running on potentially faulty MAC hardware, and what trust and total-cost conditions make that guarantee valid?

The governing handoff prioritizes affordable larger groups G={4,8,16,32,64,128,256}, with correction/detection guarantees and full storage/compute/transfer/recovery costs. The newest CURRENT-linked queue entry, **EXP-20261018-01**, prioritizes repair authority and fresh recovery operands before broader selective-epoch evaluation. It proposes trusted-wide (TW), deliberately unsafe exposed-wide (U), parity-eager (PE), parity-lazy (PL) and two-complete-audit (DA) comparisons. All remain PROPOSED and unapproved for execution by this pass. The October17 entry now explicitly requires those authority/freshness gates before its cell-selective branch. [Group handoff](../active/2026-10-13_group_size_guarantees_and_cost.md), [queue](../../30_experiments/QUEUE.md).

This question comes before optimizing a one-row patch: an inexpensive replay is unsafe if the initiating storage rewrite can be fabricated by the same faulty arithmetic that validates it. The previous ordered-audit argument assumed a trusted auditor. Today's analysis makes that boundary explicit and investigates the proposed cheaper authority path, rather than silently treating an exposed P/Q evaluator as trusted.

**Main deduction:** independent exact raw parity can separate *permission to consider a repair* from *localizing that repair*. Under global mutual exclusion of a sole storage-bit episode and a MAC-fault episode, odd parity establishes the storage branch, in which the locator is healthy. In a MAC-only episode, even parity blocks every storage write regardless of the locator's fabricated evidence. This reduces the trusted numerical function to a raw parity path and an unavoidable write gate; it does not eliminate trusted state, full raw reads, unique localization, correct writeback or output verification.

This is a conditional architecture result, not a new empirical finding, a universal minimum-hardware theorem, a selected code, or a claim that the implementation is totally self-checking.

## 2. Source-backed state and evidence limits

**Repository-backed decisions:** the initial storage target is raw single-cell/single-bit W/R corruption after correct encoding, persisting until genuine repair, with same-cell/polarity recurrence after rewrite and renewed exposure. MAC computation faults are a separate target. x, scale/metadata, verifier/control and retained-state correctness are explicit healthy/protected boundaries with native realization OPEN. Simultaneous cell+MAC, multiple-cell/burst, selector/control, RowHammer and permanently stuck storage are not added targets. [CURRENT](../CURRENT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

FP8, checksum correction/retry and one generous preselected metadata threshold remain the direction. Tensor/value-range/dtype/layer calibration, FP correction and task quality remain user-DEFERRED. Exact raw checking here does not replace that numerical policy or supply its calibration. OD-ECC redundancy reuse is still an investigation; neither a parity bit nor a small payload percentage proves available physical capacity. [Threshold note](../active/2026-10-08_static_threshold_rangeguard_review.md), [group handoff](../active/2026-10-13_group_size_guarantees_and_cost.md).

**Completed software evidence is preserved:** the October12 campaign reports 244,480 primary cell policy records, zero wrong publication/misrepair, and 5,376 bounded-recurrence DUE records. Its separate Stage0/K32 MAC pilot has 10,710 initial executions and 19,725 paired outcomes; six supported candidates have zero wrong publication/DUE/storage writes. These do not establish the new parity-authority implementation or large-G policy. The manifests contain base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution-source hashes; the base commit alone is not the complete executed tree. Gate/control/paired aggregates are not independent physical-rate samples. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md); analysis/provenance blobs are recorded below.

**Literature-backed distinctions.** Smith and Lam distinguish fault-secure behavior from self-testing and require the error indication to propagate to the observation boundary. A checker name, successful test or independent block does not by itself establish both properties. This motivates an explicit trust/propagation argument; their paper does not prove this PIEC gate. [*A Theory of Totally Self-Checking System Design*, IEEE TC32(9), 1983, §II.A p832 and §IV.B pp839–840](https://minds.wisconsin.edu/bitstream/1793/9586/1/file_1.pdf).

Nicolaidis, Manich and Figueras explain that parity prediction does not automatically make arithmetic fault-secure: one arithmetic fault can change an even number of result bits. Their structural conditions concern arithmetic circuits. Here parity detects a **single raw stored-bit change**, rather than protecting arbitrary MAC outputs by their result parity. [*Achieving Fault Secureness in Parity Prediction Arithmetic Operators*, ED&TC1996, §II, especially Lemma1](https://cecs.uci.edu/~papers/compendium94-03/papers/1996/edt96/pdffiles/04c_3.pdf). The original indexed text was checked; direct PDF retrieval was unavailable.

BEER explains how on-die ECC changes externally visible errors. Thus a corrected host/cache view cannot automatically stand in for the raw W/R image consumed by PIM. The needed raw-equivalence path remains a native feasibility question. [Patel et al., *BEER*, introduction and §3](https://arxiv.org/pdf/2009.07985).

## 3. Mathematical objects and explicit assumptions

For one group, let M⁰∈{0,1}ⁿ be the complete correctly encoded raw image, including W and canonical stored R. Freeze one whole-group reference

\[
p_0=\bigoplus_{j=1}^{n} M_j^0.
\]

p₀ is one logical bit **per whole group**, not per column. The queue charges at least one allocated byte, plus actual protection/access/transport. It is formed during correct original encoding, stays protected, and is not regenerated to match a suspect image. Repair restores the same original image, so p₀ remains unchanged.

An audit captures raw bytes into normal retained state. For its captured logical image \(\widehat M\),

\[
d=\left(\bigoplus_j\widehat M_j\right)\oplus p_0.
\]

The locator produces a normalized record q: CLEAN, UNIQUE(coordinate, captured raw word, expected raw word, amplitude, validation evidence), or UNSUPPORTED. UNIQUE must apply globally across the complete scan, not just within one convenient column.

**Assumptions for the deduction:**

1. **Global exclusive episode:** throughout capture, localization, writeback, readback and recovery, either a single W/R cell manifests, or one allowed MAC episode occurs, or neither. Recurrence stays at the same cell/polarity after correct rewrite. A later independent MAC fault is not silently allowed inside a cell transaction.
2. **Nominal locator correctness:** with healthy arithmetic, its complete raw code/decoder uniquely identifies every supported manifested bit and validates the exact original reconstruction. This is a separate mathematical requirement.
3. **Independent raw witness:** raw capture, XOR/fold, p₀, comparison, retained d and the effective write-inhibit are outside the effects of every exposed MAC fault under consideration. The locator can be exposed. A common raw conversion/partial must not corrupt both views.
4. **Same physical image and complete coverage:** every authorized W/R raw bit reaches that witness path; it is the image feeding the PIM work, not a pristine mirror or another version. All physical sign/high bits are included. No hidden corrective read/scrub or reference regeneration erases evidence.
5. **Trusted normal write/control behavior:** healthy mapping, one qualified write, preserved neighbors, fresh readback and column validation. Every protected W/R write must pass the gate; the locator has no bypass. This states a normal-operation boundary, not a new control-fault target.
6. **Fresh transaction evidence and budget:** use a complete current capture/locator record; consume/invalidate the odd authorization at repair or abort. A newly reset budget cannot reuse an old odd grant.
7. **Output composition remains separate:** retained x/raw rows, actual postwrite operand reloads, dependency invalidation, matching recomputation and final validation must meet their own conditions. Negative parity cannot waive the numerical MAC protocol.

The implementation and costs of these boundaries remain OPEN. A function called XOR, an auditor owner ID, or a software assertion of independence is not native evidence.

## 4. Why same-path validation can authorize the wrong write

**Repository-proposed in-scope witness, derived explicitly here.** Take G≥4, K1, W=(1,0,…), P=Q=1, with one-based Q weights. Storage is pristine. Let the P-sum audit owner have accumulator bit0 stuck0 after reset and every addition; the Q owner is healthy.

The P contribution 1 produces accumulator value1, immediately forced to0; subsequent zero contributions leave0. Thus

\[
(s_P,s_Q)=(0-1,\ 1-1)=(-1,0).
\]

The locator interprets this as P corrupted by+1 and proposes P:1→0. That is a legal single-bit-looking replacement. Re-evaluating with the same faulty P-sum gives0, matching the proposed P=0; Q still matches1. Repeating this same path after resets cannot establish health while the fault persists.

This is one actual accumulator-update fault, not a mutation of the final syndrome and not a simultaneous cell fault. A write would corrupt previously healthy storage. Independent truth gives syndrome(1,0) after that wrong write.

For this pristine image, raw W, P and Q contain three1 bits, so p₀=1 and an independent raw parity calculation also gives1: d=0. The parity gate denies the proposed write before damage occurs.

**New eligibility witness — parity computed on the same bad accumulator.** Suppose instead that raw parity is implemented by summing the individual raw bit values on that same owner and reducing modulo2. Every partial sum is forced even; in the explicit bit-at-a-time trace it remains0. The reported parity is0, so a false d=1 accompanies the fabricated P repair. One MAC fault now corrupts both the authority and the locator. Same-path code revalidation still accepts P:1→0.

This refutes that ownership mapping, not independent XOR parity. No extra selector/control fault was introduced. A later failure indication would not undo the unauthorized storage write. Therefore the independent witness must be independent in its **complete operation graph**, including raw conversion and result handling.

## 5. Independent-witness theorem

**Deduction A — write safety, conditional on §3.**

Use an unavoidable gate of the form

\[
\mathrm{WEN}=
d\ \land\mathrm{completeCapture}
\land\mathrm{freshEvidence}
\land\mathrm{globalUnique}(q)
\land\mathrm{supportedCandidate}(q)
\land\mathrm{remainingBudget}.
\]

The physical operation applies the candidate's one-bit-qualified replacement only when WEN is true.

**MAC-only case.** W/R remain M⁰. Independent correct raw observation gives d=0, even if the exposed locator generates an arbitrary false UNIQUE record or repeats it indefinitely. WEN=0. No first erroneous storage write occurs; by induction, locator-induced damage cannot create the very storage evidence later used to justify more writes. Unsafe control U must therefore run on an isolated copy, never upstream of a supported method.

**Cell-only case.** If the capture observes the manifested bit c, \(\widehat M=M^0\oplus e_c\), so d=1. Under global exclusion, the locator's arithmetic is healthy for this transaction. Nominally correct unique decoding supplies exactly c and its original value. If capture misses a late event it gives d=0 and grants no repair; that temporal outcome is handled by the historical-output rule, not a hidden gold-assisted write.

**No mutation / inactive exposure.** d=0; no write. Every clean or unsupported outcome is handled without inventing a repair.

Therefore a supported repair is never caused solely by a faulty locator in the MAC branch, and an accepted candidate in the observed cell branch is the actual bit reconstruction. The proof uses runtime d and q, not the experiment's injected-fault label.

This is a **storage-write safety** result. It does not prove every episode completes, every MAC fault is exposed, or every current output is correct. A masked audit-MAC fault can leave no indication; PL may never execute that locator on a parity-clean episode. These are not successful physical injections into unreachable operations and do not establish self-testing.

### 5.1 Eager and lazy captures both admit a proof

**PE / eager:** compute independent parity and provisional P/Q from the same protected captured bytes. No instantaneous atomic whole-matrix snapshot is required. With one persistent bit and no writes, all other bytes remain pristine; the mixed-time capture is pristine or differs at that bit. Finish all columns and global qualification before any write.

**PL / lazy:** scan raw parity first. Only d=1 enters a fresh complete localization scan, begun after that parity scan finishes. The observed bit has already changed, persists, and no write intervenes. Therefore every later locator capture sees that same sole-bit-dirty state, and the locator is healthy by the positive independent evidence. Same-capture identity is sufficient for PE but is **not necessary** for this ordered PL positive branch.

No parity plus incomplete/ambiguous/CLEAN code record permits a guessed repair. Odd parity provides no column index: the one whole-group p₀ in this proposal requires PL's full localization reread. Per-column parity would be a different metadata/capture/cost design, not an uncharged shortcut.

After repair/abort, invalidate d and q. A remembered cell address or odd result is not a standing write authorization. Across successive individually single-fault episodes, reusing a prior cell episode's odd grant could let a later MAC episode fabricate a new write. This is an inter-transaction protocol boundary, not a simultaneous two-fault primary trial or an address-binding hardware proposal.

### 5.2 Parity permission is not repair validation

For any chosen candidate bit j,

\[
\pi(\widehat M\oplus e_j)=\pi(\widehat M)\oplus1.
\]

If the image is odd, *every* one-bit proposal makes parity even. Flipping a wrong j≠c leaves two wrong bits relative to M⁰ yet passes parity. Thus parity after write cannot prove which bit was corrected. Safety relies on nominal unique localization becoming healthy under the independently established cell branch, plus correct writeback. This algebraic warning is not a claim that the eligible cell-only healthy locator actually makes that mistake.

A p₀-only corruption is outside the protected-reference assumption. It can create d=1 with pristine W/R. The healthy code locator then returns CLEAN, so d1+CLEAN must end DUE/no W/R write. Never repair p₀ or a W/R word merely to silence the odd signal. Covering simultaneous metadata and MAC faults would require another scope decision; no such coverage is claimed.

### 5.3 Exact P/Q localization remains a separate obligation

For the queue's packed signed-integer reference,

\[
P_k=\sum_{i=1}^{G}W_{ik},\quad
Q_k=\sum_{i=1}^{G}iW_{ik},\quad
s=(\sum_i\widehat W_i-\widehat P,\ 
   \sum_i i\widehat W_i-\widehat Q).
\]

A sole W change Δ at i gives(Δ,iΔ); sole P/Q changes give(-Δ,0)/(0,-Δ). Exact ratio, legal coordinate/range, one raw-bit reversal and full captured-column validation identify the candidate. Accumulate global candidate count and invalid flags across **all** columns before authorizing anything.

P16 is sufficient through G256; Q16 through G16, Q24 from G32. At G256 the clean ranges are P∈[-32768,32512], Q∈[-4210688,4177792]. Decode every physical16/24 bit before widening; G32 Q bit18 must not be masked away merely because the clean numeric range needs fewer bits.

Use the same captured column for its equations and candidate checks. Separate P and Q rereads can straddle a sole W-bit event and produce a false location; parity is not permission to skip coherent localization. No R regeneration, modular lift, rounded ratio, tolerant equality or gold oracle enters the authority path.

These exact-code facts do not establish a native FP8 coefficient encoding or numerical correction policy. Raw parity detects a declared single physical bit independently of its numeric interpretation, but an FP locator still needs its own representation/decoder proof. No deferred codec or T study was restarted.

## 6. What is actually minimal, and what remains expensive

**Restricted deduction B — a one-bit linear raw check.** Consider a linear binary fingerprint \(hM\) with one output bit. Its response to a bit flip c is \(he_c=h_c\). Detecting every possible sole raw-bit change requires

\[
h_c=1\quad\forall c,
\]

so h is the all-ones vector: whole-image parity. It is the unique such one-bit linear fingerprint and the smallest nonempty binary check in that restricted class.

This is not a universal lower bound on trustworthy architectures or stored metadata. A trusted code-validity computation can use existing redundancy; trusted-wide TW does not require a new p₀. Independence might be realized by other mechanisms. The useful result is sufficiency of a very small independent witness, with a precisely bounded claim.

**Read-coverage deduction.** A raw location never observed by the witness can change without changing that witness's observations. Thus unknown-location coverage of every allowed physical bit still requires all those bits to reach the check path. One parity bit reduces returned/retained check information; it does not make full raw observation O(1).

For the explicit streaming implementation, logical raw traffic per full scan is

\[
L=(G+B_R)K,\qquad B_R=4\ (G\le16),\quad5\ (G\ge32).
\]

This is logical array-byte coverage, not a lower bound of L external bus bytes. A native in-array check might reduce exported data while still accessing the cells internally; no such command is established. Actual routing, burst/gather, alignment and transfer must be charged at the implemented boundary.

**Why repeats alone do not supply an independent witness.** If an allowed persistent MAC episode can reproduce a repair transcript on pristine storage that a healthy locator would produce on a dirty image, checks confined to that same affected graph cannot distinguish those executions. §4 gives a concrete admissible accumulator example. Repetition on a proven disjoint healthy resource is a different architecture; resetting and repeating the same resource does not establish that distinction.

## 7. Architecture and comparison of authority mechanisms

| Method | Source of write authority | Essential condition | Principal cost / availability limit |
|---|---|---|---|
| TW | One complete trusted-wide raw code audit | Entire capture/locator/validation path is trusted for the declared episode | Wide trusted arithmetic; no additional p₀ required. |
| U | Exposed P/Q plus its own rechecks | No independent protection | Rejected eligibility control: §4 produces a wrong write. |
| PE | Independent odd parity AND one complete qualified provisional locator | Same captured bytes; independent XOR/reference/gate; global qualification | Wide work on every scan; odd plus invalid code is DUE. Even plus inconsistent q conservatively DUE under the queued policy. |
| PL | Independent odd parity, then a new full qualified locator | Persistence/no intervening write; locator scan after parity completes | Removes clean wide work but adds one full raw reread on the allowed localization branch. |
| DA | Exact agreement of two complete normalized audit records | Disjoint complete exposed graphs; at most one faulty; shared capture/compare trusted | Twice full equation/validation/internal delivery; disagreement aborts rather than diagnoses. |

**DA deduction.** At least one complete audit graph is healthy. If records agree exactly, the agreed record equals the healthy one; if not, deny writes. Sharing only trusted captures is compatible with this proof. Sharing an exposed raw conversion, decoder, candidate validator, reconstruction or result path is not. Duplicating syndrome sums alone does not duplicate the complete authority. DA's owner0/1 and owner2/3 labels are local audit-engine assignments; they are not proof of independent physical hardware or the same as numerical D2 owners.

**Proposed trust cut for PE/PL.** Exposed locator operations may request a write, but every physical W/R write must pass the independent odd/qualification/budget gate. The effective inhibit, p₀ and current capture state cannot be changed by the sole MAC episode. The candidate's ordinary address/write primitive must behave correctly when invoked. This is normal implementation reasoning within the existing healthy-control boundary, not a proposal to add arbitrary selector/control faults.

Possible placements need different cost evidence:

- A controller/host raw-audit path can supply independent XOR and gating if it sees the actual PIM-equivalent raw image. Moving the captured data to an exposed locator and back is additional delivery, not free reuse.
- A memory-local independent XOR path could reduce exported data, but its supported raw access, protection and physical area are OPEN. Removed OD-ECC does not automatically provide that circuit or a usable command.
- If a trusted controller already performs cheap complete wide auditing, TW may be simpler than adding parity state/routing. Reducing trusted arithmetic does not imply reducing total hardware.
- DA requires documented complete-domain separation and charged internal delivery. Scheduling two invocations is insufficient when they reuse one persistent faulty owner.

An eager implementation can stream a column into a working buffer and hold the suspect column until the whole group qualifies. A straightforward two-buffer implementation uses up to 2(G+B_R) protected bytes: 522 at G256, plus records/accumulators/metadata. PL's clean parity-only scan can stream much smaller raw chunks, but its positive locator still needs captured-column/candidate retention. These are software/layout feasibility counts, not measured native capacity.

## 8. Total-cost frontier across the seven G values

The following is the queue's exact packed integer comparison at K32. R costs128 bytes/group through G16, 160 thereafter; p₀ adds at least one allocated byte. The percentages exclude protection/padding, buffers, copies, control and transport. They do not establish a usable OD-ECC budget or an FP8 layout.

| G | P/Q physical bits | R + allocated p₀ bytes/group | R+p₀ / W payload | Full scan L bytes | PE late FULL 3L | PL late FULL 4L |
|---:|---|---:|---:|---:|---:|---:|
| 4 | 16 / 16 | 129 | 100.7813% | 256 | 768 | 1,024 |
| 8 | 16 / 16 | 129 | 50.3906% | 384 | 1,152 | 1,536 |
| 16 | 16 / 16 | 129 | 25.1953% | 640 | 1,920 | 2,560 |
| 32 | 16 / 24 | 161 | 15.7227% | 1,184 | 3,552 | 4,736 |
| 64 | 16 / 24 | 161 | 7.8613% | 2,208 | 6,624 | 8,832 |
| 128 | 16 / 24 | 161 | 3.9307% | 4,256 | 12,768 | 17,024 |
| 256 | 16 / 24 | 161 | 1.9653% | 8,352 | 25,056 | 33,408 |

The conditional storage-write guarantee in §5 and the exact one-bit locator in §5.3 apply at every listed G under their assumptions. No additional MAC-result correction guarantee follows from increasing G or adding p₀; numerical MAC recovery still needs its own supported ownership/arithmetic mechanism.

Clean epochs use2L logical pre/post raw bytes for both PE and PL. A **late positive post-audit** followed by one repair and the default full final scan uses3L for same-capture PE and4L for PL, whose fresh locator reread adds L. Add actual local write/readback/column/neighbor traffic and metadata access. A positive pre-audit repair occurs before original computation and does not automatically require the late branch's extra final scan.

One reference P/Q pass contributes2GK wide terms before candidate validation and result handling:16,384 at G256,K32. These are mathematical contribution counts, not a count of native instructions, byte planes or cycles. Independent raw parity can fold L captured bytes plus a final horizontal parity reduction. A carry-based bit count on an exposed MAC is precisely the ineligible mapping in §4.

### 8.1 A crossover without inventing a fault probability

Let:

- R_c = cost of a full logical-image read/capture/delivery;
- X_c = independent parity work for that capture;
- A_c = complete exposed-wide P/Q evaluation/normalization work;
- N = actual full authority-check scans;
- H = actual additional fresh locator scans entered under PL within the budget.

For a homogeneous illustrative cost model, with common local repair/replay and candidate-specific extras separated,

\[
C_{\rm PE}=N(R_c+X_c+A_c),
\]
\[
C_{\rm PL}=N(R_c+X_c)+H(R_c+A_c).
\]

Therefore

\[
C_{\rm PL}-C_{\rm PE}
=H R_c-(N-H)A_c,
\]

before differences in buffering/dispatch and detailed branch validation. PL is cheaper only if saved wide work exceeds its extra reads and those extra costs. N and H are trace counts, not assumed iid rates. An odd verdict after exhausting the one-write budget may terminate directly; it does not require another locator.

In the late-repair FULL illustration, N=3,H=1: PE has3R_c+3X_c+3A_c; PL has4R_c+3X_c+A_c. PL wins in this simplified model only if2A_c>R_c. If reading/gathering raw bytes is expensive, omitting clean wide work may not compensate for the locator reread.

TW has N(R_c+A_T), where A_T is trusted-wide work. With identical capture/validation assumptions, PE only has a direct execution-cost advantage over TW when A_T−A_c>X_c, before metadata/routing extras. If the trusted controller already computes wide checks cheaply, parity's smaller trusted numerical function does not establish a speed or area win. DA must charge two complete wide graphs, not just two sums; shared trusted capture can avoid a second array read but not duplicate internal delivery and arithmetic.

The queue's optional known-cell final WATCH comparison would reduce the last full scan to a fresh target read b: eager2L+b and lazy3L+b, plus local phases. It remains separately PROPOSED; it does not replace the FULL default or today's authority proof. Its narrower fixed-site assumption and postwrite operand freshness need their own eligibility. No scan cadence or device rate is inferred.

### 8.2 Retention and replay costs remain separate

At G256,E4, one retained INT32 raw row value per invocation costs4EG=4,096 bytes; the original INT8 inputs cost EK=128 more. Holding both A/B alternatives costs8EG=8,192 output bytes, plus queries, records and protection. Those values can exceed the522-byte two-column audit buffer; p₀ being small does not make total protected state small.

After the same positive cell witness, fair full healthy replay F1 costs EG row dots; S1 costs E matching row dots; S4 costs4E and SG matches F1. At K32,G256,E4 these are32,768,128 and512 products for F1/S1/S4. F2 duplicated replay is a separately charged65,536-product comparator. Both authority methods must be compared at identical numerical validity, repair budget and final-observation conditions.

Unknown or global dependencies can force full replay. R-only D2 data rows have no numerical dependency only because that declared comparator never consumes R; a dependency-aware baseline can also skip their replay. No selective-speedup claim follows merely from R-only cases.

## 9. Authority is not the output certificate

A clean parity scan can retrospectively certify the storage operands only when each relevant physical operand capture U_c precedes its validating raw capture A_c, with no restoring write between them. If the sole bit c had changed before U_c, persistence would make it visible at A_c and parity would be odd. Thus even parity excludes that causal history. A sequential scan suffices under the sole-bit model.

It can miss an event arriving after A_c. Current already-finished outputs may remain storage-correct while storage at scan return is latent-dirty. Later reuse needs its own validation. Negative parity also leaves the MAC-only branch possible: W=x=1 with a product-zero MAC result0 and pristine W/R is an immediate witness. Retain the independent numerical gate.

A repair write erases evidence of old dirty operand consumption. Restoring W:0→1 while retaining an old captured0 and merely resetting an accumulator can still produce a wrong patch0, despite clean raw storage. Require actual postwrite reload/invalidation of resident operands, replace all E affected raw rows, rebuild dependent decisions and complete a matching native function. API return/reset alone is not proof of freshness.

All original work, queries and protected-data-dependent epilogues must satisfy the actual capture order. Hold outputs tentative through the final postpatch validation. One qualified write and one bounded patch/replay round remain the limit; pre-audit repair consumes the same write allowance. Renewed same-cell exposure before/during recovery must be observed by the final ordered check or lead to bounded DUE, with no second evidence-erasing write. An event after the final target read can leave correct current output and latent storage damage; the outcome oracle may classify it, but runtime may not use hidden gold to trigger repair.

These requirements are not consequences of parity alone. They are composition obligations already exposed by the queue, and their native realization remains OPEN.

## 10. Assumptions, risks and discriminating handoff

| Unresolved item | Failure if omitted | Required evidence / disposition |
|---|---|---|
| Global exclusive cell-or-MAC transaction | Odd storage evidence no longer establishes healthy locator | State whole-transaction scope; no joint-fault guarantee or scope expansion. |
| Independent capture/XOR/retention/gate | §4 shared-accumulator witness forges d and q together | Complete operation graph and actual data/control paths, not names or repeated calls. |
| Raw PIM-equivalent visibility | Clean mirror can miss a corrupted operand image | Document raw access/coherence/version boundary; native OPEN. |
| Full coverage and immutable p₀ | Some bits invisible or dirty state adopted as reference | Full physical width/byte contract; create p₀ with correct encoding, never repair it from suspect data. |
| Nominal unique locator | Odd parity cannot choose among wrong/ambiguous candidates | Exact whole-universe decoder proof, coherent captures and no early write. |
| Unavoidable fresh write gate | Old grant or bypass permits a false write | Complete current record, consume authorization, same one-write budget. |
| Matching fresh patch operands | Clean storage plus stale cached0 can publish wrong0 | Actual postwrite operand-capture trace for all invalidated invocations. |
| Protected metadata/buffers/control | Trusted-cut premises are unimplemented | Costed healthy-boundary realization; no implied existing protection. |
| DA complete disjointness | One owner affects both apparent replicas | Cover conversion through final authority records and shared paths; native OPEN. |
| Real cost / capacity | Small metadata masks L-scale reads or large output retention | Actual internal/external traffic, kernels, buffers, time and hardware evidence before a benefit claim. |
| FP/T/quality | Exact reference generalized to intended FP8 policy | Preserve deferred empirical work; do not claim calibrated correction or acceptance. |

**Primary next analytical target — PROPOSED, no execution approval:** test whether the full independent witness-to-write path can be described without an exposed shared operation. This is the decision-changing uncertainty. If independence requires a new unavailable raw-fetch/XOR/gate facility, retain TW/DA as comparators rather than treating parity's logical smallness as hardware feasibility.

Keep EXP-20261018-01's staged boundary; no additional queue item or combined launch is created here. The highest-information checks for the next pass are:

1. The exact pristine W₁=P=Q=1 persistent-update false warrant: independent parity must block every write; same-owner bit-count parity must fail eligibility.
2. The PE/PL distinction: same-capture eager authority versus a later complete lazy locator with proven persistence/no rewrite. No fault-label routing or impossible forced locator invocation.
3. Whole-group qualification: odd parity plus CLEAN/ambiguous/incomplete code means DUE/no write; no first-candidate early write and no p₀ repair.
4. Stale grant and stale operand boundaries: reset authorization for each transaction; after repair reload operands and replace every affected E result before final validation.
5. Compare TW/PE/PL/DA with actual read, wide/XOR, duplicated delivery, buffer and DUE costs. Masked or unreachable audit faults do not count as exposed successful trials.

**Potential design change:** use parity-lazy authority only if the independent raw path is available and saved clean wide work exceeds the added positive-branch read/retention/dispatch cost. Otherwise parity may still be a useful proof comparator, while a trusted-wide or complete-dual arrangement is more implementable. No candidate is selected by this report.

## 11. Reproducibility and source scope

Only isolated JavaScript scalar arithmetic was evaluated: seven-group capacity/traffic/contribution counts and the explicit raw-parity/accumulator witness. The bit-at-a-time stuck-low trace is a small constructed calculation, not a run of the repository's operation engine or a native injection receipt. No random fixtures, new denominator, sampled rate or empirical zero-SDC result was produced. Independent reviews checked the gate theorem, PL temporal condition, restricted linear claim and cost crossover.

Required inputs were read first: RESEARCH_CONTEXT.md, every current 00_core/ file, and CURRENT.md. The named group-priority handoff was read first among subsequent handoffs. Other reads were confined to CURRENT's named files and its expressly delegated completed analysis/provenance. Unchanged prior inputs were reconciled by exact blob identity.

QUEUE.md changed by a 534-character qualification insertion into EXP-20261017-01 and a 25,236-character appended EXP-20261018-01. The remainder of its previously reviewed text was verified unchanged. Both new portions were read in full. Links from that new entry to October18 nightly reports were not followed; their content is not treated as independently reread source evidence. No repository-wide rescan or unrelated meeting/design/reference traversal occurred.

The exact main blobs underlying the review follow. Main is rechecked before writing; the task verifies the resulting commit, exact main readback and single added report afterward. That future write receipt is not invented inside this precommit artifact.

| Input | Path on main | Blob SHA |
|---|---|---|
| R01 | [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| R02 | [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| R03 | [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| R04 | [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| R05 | [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| R06 | [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| R07 | [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| R08 | [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| R09 | [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| R10 | [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `02bdb7f6e773670aef2d9ff5d9d5db9022b2ca8d` |
| R11 | [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| R12 | [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](../../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| R13 | [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](../../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| R14 | [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](../../10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| R15 | [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| R16 | [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](../../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| R17 | [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](../../10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| R18 | [10_workspace/active/2026-10-08_repository_audit.md](../../10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| R19 | [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| R20 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| R21 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| R22 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| R23 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| R24 | [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |
