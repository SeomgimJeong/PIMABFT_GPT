# Explore — exact byte-stream implementation of the raw-bit locator

- **Date:** 2026-10-20, Asia/Seoul; heartbeat 2026-10-20T02:23:07.854Z.
- **Pass / status:** 01 Explore; deductions and **PROPOSED** implementation conditions. No proposal promoted to CONFIRMED.
- **Source:** SeomgimJeong/PIMABFT_GPT, main, initial read head **a783d6ae3b8fe8e3f5d8eb07adb0450a21142715**; reconciled before publication at **edc2da9d359f96e64b3fa9acf824838d9377b42d**, including the new R0 queue amendment. Publication base **041e6f767721ee46f568a2864c94be36c8afb069** adds only another nightly report and leaves every scoped input unchanged. Exact source blobs are recorded below.
- **Work:** scoped source review, primary literature, mathematical/architectural derivation and isolated byte-algebra checks. No repository experiment, native FP8 codec, calibration, quality/GPU/server campaign or benchmark was executed.
- **Write scope:** this report only; context, core, CURRENT, queue, completed evidence and schedules are unchanged.

## 1. The single highest-priority question

> Can the indexed raw-bit repair proposal be implemented as an exact streaming byte checker, with an honest total-cost comparison to P/Q at larger G, rather than being justified by its small reference alone?

The governing user handoff prioritizes affordable larger G and requires storage, compute, transfer and recovery costs alongside correction/detection guarantees. The newest CURRENT-linked queue proposal, **EXP-20261019-01**, introduces protected raw parity plus an indexed XOR reference because a healthy numerical locator can still lack enough original-bit information. It compares exact-integer parity/P/Q (N), eager binary (BE) and parity-first lazy binary (BL), all still PROPOSED. Its byte-literal F witnesses do not select or implement a native FP8 code. The October18 entry now explicitly requires representation/uniqueness qualification before a rounded port. [Group priority](../active/2026-10-13_group_size_guarantees_and_cost.md), [queue](../../30_experiments/QUEUE.md).

**Main deductions:** the specified one-based bit checksum admits an exact byte fold with four small parity reductions and at most two conditional high-index contributions per byte. Per-set-bit enumeration of full labels is unnecessary. A carry at the byte's top bit is essential; omitting it can identify the wrong storage bit. The scan still accesses every protected raw byte, requires independent trusted state/control, and needs a charged target reread or actual retained target data.

A second architectural consequence is that a global binary reference does not automatically furnish a local-column certificate. This report separates the queued exact P/Q local check from a new, conditional binary restoration receipt that could avoid wide local arithmetic at the price of more raw-column traffic. Neither is a free phase.

**Concurrent-source reconciliation:** the queue's new October20 amendment proposes a smaller Stage0/R0 readiness slice before any full StageA/B run. Its 24 exposures and 78 method records remain proposed, not executed here. The source records a PARTIAL earlier-night inventory at its own read head; this later Explore report does not retroactively establish that earlier passes reviewed it. The amendment leaves the byte-label/code definition and FULL final-scan contract unchanged.

These results make the comparator more concrete. They do not establish native support or superiority, remove numerical checksums, select a group size, or establish an FP8 correction/quality policy.

## 2. Facts and boundaries carried from the sources

**Repository-backed decisions.** Initial storage faults affect one raw W/R cell after correct encoding; the changed bit persists until genuine repair. Same-cell/polarity recurrence follows a correct rewrite and renewed exposure. MAC faults are evaluated separately; full-lane protection remains a goal with an OPEN physical catalogue/footprint. x, scale/metadata, verifier, retained buffers and ordinary control/addressing have explicit normal/protected boundaries whose implementation must be costed. No simultaneous cell+MAC, multiple-cell/burst, selector/control, RowHammer or permanent stuck-storage target is added. [CURRENT](../CURRENT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

FP8, checksum correction/retry and one generous preselected metadata T remain the direction. Empirical FP/T/quality/correction studies remain user-DEFERRED. Binary storage checking is not another numerical acceptance threshold and does not replace the existing numerical direction. Available OD-ECC redundancy is OPEN; external packet metadata cannot be counted as available array space. [Threshold note](../active/2026-10-08_static_threshold_rangeguard_review.md), [group handoff](../active/2026-10-13_group_size_guarantees_and_cost.md).

**Existing DONE evidence is preserved.** The October12 campaign reports 244,480 primary cell policy records, zero wrong publication/misrepair and 5,376 exhausted-recurrence DUE records. Its separate Stage0/K32 MAC pilot has 10,710 initial executions and 19,725 paired outcomes; six supported candidates show zero wrong publication/DUE/storage writes. These exact-integer software results do not validate BE/BL. Manifests identify base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution-source hashes; the base alone is not the complete executed tree. Paired/control/gate aggregates are not independent physical-rate samples. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md); analyses/provenance are in the ledger.

**Literature-backed facts.** Hamming's original construction assigns parity-check participation from binary position labels, so the checking number identifies a single erroneous position; an added overall parity separates single and double errors. Its implementation circuits are outside the paper's scope. These ideas ground the indexed-code interpretation, not a PIM implementation or novelty claim. [Hamming, *Error Detecting and Error Correcting Codes*, BSTJ1950, §§3–4 pp150–154; implementation boundary p149](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf).

Hsiao studies odd-weight-column SEC-DED codes and the effect of matrix weight/row balancing on XOR networks. Its specific parallel check-network comparisons are not measurements of this sequential PIM checker or P/Q. This supports counting actual check structure, rather than inferring cost solely from redundant bits. [Hsiao, *A Class of Optimal Minimum Odd-weight-column SEC-DED Codes*, IBM JRD1970, pp395–398](https://people.eecs.berkeley.edu/~kubitron/cs252/handouts/papers/hsiao70.pdf). The PDF is image-only to extraction; the cited original passages were checked through indexed text.

## 3. Exact object being computed

Retain the queue's raw layout and labels without silently substituting another code. For L logical bytes, let M_{b,t} be bit t of unsigned raw byte b, b∈[0,L−1], t∈[0,7]. Its label is

\[
j(b,t)=8b+t+1,\qquad n=8L.
\]

Freeze from correct original encoding:

\[
p_0=\bigoplus_{b,t} M^0_{b,t},\qquad
\sigma_0=\bigoplus_{b,t:M^0_{b,t}=1}j(b,t).
\]

The protected original reference has

\[
m=\lceil\log_2(n+1)\rceil,\quad
r=m+1,\quad
B_{\rm ref}=\lceil r/8\rceil
\]

logical/allocated widths as specified in the queue. Reference protection, packing padding, transport and alignment are extra costs, not included for free.

For one complete captured image compute p and σ, then

\[
d=p\oplus p_0,\qquad s=\sigma\oplus\sigma_0.
\]

Within the stipulated sole-bit model:
- (0,0): captured image unchanged.
- (1,j), 1≤j≤n: exactly the supported bit location.
- Other records: unsupported/inconsistent; DUE/no write.

If changed-bit set E is fixed in that captured image,

\[
d=|E|\bmod2,\qquad s=\bigoplus_{j\in E}j.
\]

This is a binary identity, independent of the numeric interpretation of W/R. A sole high/sign bit is as visible as any other raw bit. It does not imply that widened numerical words preserve raw bit identity. Raw-byte fetch/conversion must deliver the actual PIM operand image.

**Representation and authority assumptions:** p₀/σ₀ and the complete capture/index/XOR/retention/compare/write-inhibit path are normal/protected and outside the exposed MAC graph. Reference faults are not included in the primary W/R target. A numerical MAC fault with pristine storage must not change this raw record or cause a W/R write. Calling a routine “XOR” does not establish that separation. The actual mechanism remains OPEN.

## 4. Deduction: an exact byte fold for the queued one-based labels

For unsigned byte v at offset b, define

\[
a(v)=\operatorname{par}(v\mathbin{\&}0x7f),\qquad
h(v)=(v\gg7)\mathbin{\&}1,
\]

and three low-label bits

\[
\ell_0=\operatorname{par}(v\mathbin{\&}0x55),\quad
\ell_1=\operatorname{par}(v\mathbin{\&}0x66),\quad
\ell_2=\operatorname{par}(v\mathbin{\&}0x78),
\]
\[
\ell=\ell_0+2\ell_1+4\ell_2.
\]

Then the byte's exact contribution is

\[
\boxed{\sigma_b=
\left((a?b:0)\oplus(h?b+1:0)\right)\ll3
\ \oplus\ \ell},
\qquad
p_b=a\oplus h.
\]

**Proof.** For lower bits t=0,…,6, label8b+t+1 has high field b and low field t+1, with no carry. XORing their high fields leaves b iff an odd number of those bits are set: a=1. Their low fields give the three masks above. Bit7 instead has label8b+8=8(b+1), whose low three bits are zero. That is the h term. XOR these disjoint fields and obtain the formula.

Across all bytes,

\[
p=\bigoplus_b p_b,\qquad
\sigma=\bigoplus_b\sigma_b.
\]

A direct streaming implementation therefore needs four small masked parity reductions per byte: one for a and three for ℓ. p_b reuses a/h, so no fifth reduction is needed. Two conditional high-index contributions, fixed-width XOR accumulation, counter/length control and final reference comparison remain charged.

A fixed low-seven-bit lookup can return the four-bit tuple(a,ℓ): 128 entries,64 bytes if tightly packed or128 allocated byte entries, plus lookup/addressing. A mask/XOR network is another realization. Neither is a free native instruction. A lookup table's storage/access/protection and any physical combinational logic belong in the implementation ledger.

### 4.1 Carry and inverse-mapping witnesses

For b=0,v=0x80, the contribution must be label8; for b=7,v=0x80, it must be64. A zero-based formula, or a wrapped b+1, changes the code.

For example, the naive high field b instead of b+1 maps byte1's top bit to label8 rather than16. Flipping label8 then corrupts another bit. One initiating cell error plus an incorrect algorithm suffices; a later DUE does not make the wrong write correct. This is an implementation-qualification counterexample, not a second physical fault.

Use

\[
q=\lceil\log_2(L+1)\rceil=m-3
\]

bits for the high field, including b+1=L at the last byte, and widen before shifting. At L=8 the last-byte top bit contributes64; a three-bit counter increment wrapping8→0 loses it. Healthy indexing/bounds are normal-operation obligations, not new address-fault coverage.

Invert a supported syndrome with

\[
b=(s-1)\gg3,\qquad t=(s-1)\mathbin{\&}7.
\]

Thus label8 means byte0 bit7. Treat stored bytes as unsigned before masks/shifts. No FP8 decoder, floating calculation or numerical tolerance is used.

### 4.2 Streaming and merging

Chunks can independently XOR contributions using their **global** byte offsets and then XOR their p/σ partials. This algebraic merge needs exact once-only coverage and correct global labels. Resetting b to zero in each chunk silently changes σ; numerical addition of an offset to an already XOR-reduced syndrome is not a general correction for those labels.

Different capture times do not require an instantaneous full snapshot under the one persistent-bit/no-write model: every other bit is stable, so the assembled image is pristine or differs at that sole bit. Actual parallel capability, protected partials, delivery and owner independence remain OPEN. This is not permission to share an exposed MAC partial across apparently independent checker paths.

## 5. From final syndrome to an actual repair

The global syndrome is normally known only when the full scan ends. A small running σ does not retain the target's raw word.

**Existing queued path:** after a supported (1,s), perform a charged fresh read of the actual raw target word/write unit, unless its captured bytes are demonstrably still retained. Readback, neighbors and local/full validation are separate phases.

**Deduction — target reread is safe before the first qualified write.** The positive scan observed the manifested bit. It persists at that cell, and no rewrite intervenes. A fresh target read therefore still contains that one dirty bit. The expected word is the fresh raw word with only the identified bit reversed. Under the sole-bit premise it equals the original word; all other bits are unchanged. This uses the protected original signature, not the injector label or a numerical guess.

Require a complete/fresh record, 1≤s≤n, correct inverse/physical mapping, supported code state, normal write behavior and remaining budget before write enable. Consume the authorization on repair/abort. Preserve the actual physical-unit neighbors and verify the written expected bytes with fresh readback. A synthetic original-word source is not established or needed by this binary proof.

No metadata “refresh” is allowed to accept the dirty image. Keep p₀/σ₀ fixed. Rewriting R=CW from suspect W, or recomputing original references from the received image, would erase the distinction the code supplies.

### 5.1 A global fingerprint is not a free local-column service

The queue's layout-I local-column verification can use its qualified exact integer P/Q checker. That wide work and raw traffic remain charged even when the **locator** is binary. Global p₀/σ₀ alone cannot be compared with one column without additional information.

For opaque/rounded bytes, a numerical column check does not acquire uniqueness merely because binary localization succeeded. Do not claim representation-independent local verification while quietly assuming a new exact FP numerical code.

**New proposal — derived binary restoration receipt, for comparison only.** After a positive complete global warrant (1,j), reread the complete target column before writing. Let its raw binary fingerprint, using global labels, be (p_c,σ_c). Under the supported sole persistent bit/no-intervening-write premise,

\[
(p_c^*,\sigma_c^*)=(p_c\oplus1,\ \sigma_c\oplus j)
\]

is exactly the original target-column fingerprint. Retain this protected expected receipt; perform the qualified repair/readback; then reread the column and compare to the receipt.

This is a deduction from an independently established original-bit warrant. It is not blind regeneration of R or acceptance of a damaged reference. The global original reference stays unchanged. It can provide a local consistency/recurrence check without wide P/Q arithmetic, but it does not independently repair a wrong initial syndrome, cover arbitrary write corruption, or prove freshness of later MAC operands.

Its cost is explicit: one prewrite full-column read C=G+B_R, one postwrite full-column read C, local binary computation and retained receipt. A precolumn read replaces the target-word reread only if it supplies the **entire actual write unit**, including neighbors. Otherwise also fetch the missing unit bytes. The default final full postpatch scan remains required. This optional receipt is not substituted into the queued experiment or adopted by this report.

### 5.2 Output and recurrence composition

Storage restoration does not validate outputs computed with the dirty value. Invalidate all E affected raw row values and dependent decisions, reload actual postwrite operands, execute a matching replacement function and replace the old values. A reset can leave an old resident operand0 even after physical W has been restored to1.

A negative raw scan is storage-only evidence. Numerical product-zero can return0 for W=x=1 while the stored image/check references remain pristine. Retain separate numerical MAC validation. Binary localization is not a MAC-result code, and no new joint-fault output guarantee is inferred.

For the historical storage certificate, every relevant operand capture U_c must precede its validating raw capture A_c, without a restoring write erasing history in between. If the bit changed before U_c, persistence makes it visible at A_c. Therefore a clean full scan excludes that history under the sole-bit model. A conservative implementation drains all original/patch operand work before its scan; command issue or nominal reset is not enough.

An event after the target's audit capture can leave current completed outputs correct and storage latent-dirty. Record those outcomes separately. A gold end-state may classify the trial, never trigger a hidden runtime repair.

After correct repair, renewed same-cell/polarity exposure before readback/use or during patch must be detected by the applicable final check or end bounded DUE. Keep the queue's one corrective write/one patch round; a pre-audit repair spends the same allowance. No second write may erase recurrence evidence before final release. The default remains a full read-only postpatch scan. Different-site recurrence, simultaneous MAC+cell and permanent stuck storage are outside this guarantee.

## 6. Precise code limits and metadata claims

**Full same-image BE:** any two distinct changed labels i,j give

\[
d=0,\quad s=i\oplus j\ne0,
\]

so they are detected and not corrected as a singleton. A triple can alias a singleton: {1,2,4} gives(1,7). Correcting7 leaves {1,2,4,7}, whose d/s are both zero. In the first byte this is0x0B→0x4B relative to an all-zero original. These are secondary code-boundary facts, not new primary faults or evidence of their physical rates.

**BL does not inherit that double-error detection guarantee.** Its parity-first even branch can skip the index scan when two bits changed. Under the current persistent **sole-bit** model it is still sound: odd first parity establishes that the bit has already manifested; with no intervening write, the fresh complete indexed scan observes the same dirty cell. Do not label BL “SECDED” without this schedule distinction.

The protected references here are outside the target payload. This is not a complete in-array Hamming implementation that already protects its own check-bit storage or checker. No native circuit-level fault security is established.

**Information bound nuance.** Distinguishing no error plus n single-bit locations requires at least n+1 distinguishable total outcomes. The queue reserves index0 and chooses m=ceil(log₂(n+1)), correctly supporting labels1,…,n. With parity already separate, another convention could use labels0,…,n−1 and ceil(log₂ n) index bits, because(1,0) differs from no error(0,0). It saves one index bit exactly when n is a power of two.

That alternative also has a simpler byte high field, but it changes the original reference, decode rule and compatibility. It is **not** silently substituted here. At the current seven layout-I/K32 points the allocated reference stays2 or3 bytes; the one-bit saving at G4 does not change its byte allocation. Reserving0 also rejects a p₀-only upset producing(1,0); zero-based decoding would instead point at the first data bit. Reference faults remain outside the protected-reference premise; this observation does not approve an expanded campaign.

The meaningful claim is exact raw singleton location with costed original references. A universal minimum-hardware claim, or a claim that a numerical code's information collision disappears after healthier recomputation, would be unjustified.

## 7. Cost frontier at all seven group sizes

Use the queued packed exact-integer layout I and K32. Let B_R=4 bytes/column through G16 and5 thereafter; C=G+B_R and L=CK. **R remains stored** for the numerical/checksum design in all these comparisons. The binary original reference is additional metadata, not permission to remove R or the numerical MAC protocol.

| G | P/Q bits | Full raw L, bytes | Index m bits | Allocated reference bytes | (R+reference)/W payload | Late BE / BL full-scan bytes |
|---:|---|---:|---:|---:|---:|---:|
| 4 | 16 / 16 | 256 | 12 | 2 | 101.5625% | 768 / 1,024 |
| 8 | 16 / 16 | 384 | 12 | 2 | 50.7813% | 1,152 / 1,536 |
| 16 | 16 / 16 | 640 | 13 | 2 | 25.3906% | 1,920 / 2,560 |
| 32 | 16 / 24 | 1,184 | 14 | 2 | 15.8203% | 3,552 / 4,736 |
| 64 | 16 / 24 | 2,208 | 15 | 2 | 7.9102% | 6,624 / 8,832 |
| 128 | 16 / 24 | 4,256 | 16 | 3 | 3.9795% | 12,768 / 17,024 |
| 256 | 16 / 24 | 8,352 | 17 | 3 | 1.9897% | 25,056 / 33,408 |

These are logical capacity/traffic counts, not physical OD-ECC availability, performance, area or energy. Padding, metadata protection/alignment, burst/gather, write units, buffers and transport can change them. Layout F with two R32 words has a different L=(G+8)K; its literal/static and capacity-ledger role must not be confused with a validated FP code.

Clean eager BE and parity-first BL both read2L pre/post raw bytes. After a **late positive post-audit**, BE uses3L including its default full final audit; BL uses4L including its fresh complete indexed locator. Add target reread, repair/readback/local verification, metadata and neighbors. Pre-audit repair need not incur the late branch's third original scan, but still spends the same write budget.

At G256,K32:
- Full raw scan L=8,352 bytes; BE/BL late full scans25,056/33,408 bytes.
- Reference m+1=18 logical bits occupies at least3 bytes, plus actual protection/alignment.
- The direct byte fold has33,408 small parity reductions and at most16,704 conditional high-index contributions per full scan, plus extraction, state updates and final comparison.
- N's exact P/Q pass has2GK=16,384 wide contributions before candidate validation. Wide contributions, small parity reductions, indexed XORs and raw reads have different units. Counting fewer “operations” in one column proves no speed ordering.

A stream can retain p/σ/counter in O(log L) bits plus current bytes, metadata and controller state. It cannot reconstruct the target raw word from the syndrome alone. N can retain its per-column suspect/candidate; a BE/BL implementation with no target retention incurs its fresh target read. The new local receipt incurs C=261 precolumn and261 postcolumn bytes at G256, plus write-unit gaps and retained receipt; exact P/Q local verification is the separate baseline.

For E4,G256, selected INT32 raw outputs alone cost4EG=4,096 bytes; original INT8 x adds EK=128 bytes. Retaining both A/B alternatives is8EG=8,192 output bytes, with queries/protection/records additional. The small binary reference does not eliminate this held state or matching-kernel requirement.

### 7.1 Eager/lazy crossover in consistent units

Define costs R_c for a full read/capture/delivery, B_c for a full binary reduction/record, P_c for parity-only reduction/record, and F_c for BL's fresh complete indexed reduction. Let N_s be actual full validation scans and H the permitted fresh locator scans entered; these are trace counts, not assumed physical fault probabilities.

\[
C_{\rm BE}=N_s(R_c+B_c),
\]
\[
C_{\rm BL}=N_s(R_c+P_c)+H(R_c+F_c).
\]

BL is cheaper only when

\[
N_s(B_c-P_c)>H(R_c+F_c),
\]

before differences in target retention, local validation and dispatch. BL's queued fresh locator recomputes **both** d and s. If it uses the same binary kernel, F_c=B_c; do not omit that extra parity work.

For one late successful repair with N_s=3,H=1:
\[
C_{\rm BE}=3R_c+3B_c,\qquad
C_{\rm BL}=4R_c+3P_c+B_c.
\]
Hence BL wins in this simplified identical-local-cost comparison only if
\[
2B_c>R_c+3P_c.
\]
The clean H=0 branch saves N_s(B_c−P_c). Actual access/kernel costs determine whether this matters. An odd verdict after the budget is spent can end DUE without initiating another locator.

For parity/P/Q N with exposed-wide work A_c, the comparable same-capture baseline is N_s(R_c+P_c+A_c). Binary eager removes wide work only at the cost of B_c instead of P_c, its larger reference, possible target reread and any different local check. N's trusted independent path may only fold parity, whereas BE's protected binary service must also maintain the indexed signature. Binary does not automatically have a smaller trusted circuit than N.

Do not convert the inequality into an average latency or energy result by inventing a cell/MAC rate. E1/E4 share weight-audit bytes when they share W; replay/retention work scales with E. G can reduce the metadata fraction while increasing raw-scan delay, index width and retained work. None of these dimensions establishes a safe recurrence interval.

## 8. Architectural conditions and risks

**PROPOSED service boundary.** A supported implementation needs actual raw PIM-equivalent fetch, unsigned byte capture, complete label/length coverage, independent parity/index reductions, protected original references and verdict, normal coordinate/write mapping, unavoidable fresh write enable, neighbor preservation and fresh readback. The numerical locator's unhealthy-owner issue is not fixed by computing binary reductions on the same exposed arithmetic path.

Possible realization is an independent controller/host byte scan, with all data traffic and state costed; or documented local binary logic, with protection and command support demonstrated. Existing numerical dtype support, four owner labels or removed OD-ECC do not prove either service exists. A table lookup must include the table and its access path; a Boolean network must include real gates/routing. No new address/selector-fault guard is prescribed.

| Risk / assumption | Consequence | Current disposition |
|---|---|---|
| Raw byte stream differs from PIM operands | Correct checker can certify the wrong image | Actual data path/coherence/raw-access support OPEN. |
| One-based carry/inverse/width mishandled | Wrong location or missed last bit from one cell | Exact formulas and byte-boundary controls before any write. |
| Reference/checker/gate shares exposed MAC effects | MAC-only episode may fabricate a repair | Complete operation graph; all protected write paths gated. |
| Original reference stale or regenerated | Intended raw identity is lost | Correct encoding/frozen reference/normal configuration premise; no new full identity-guard scheme adopted. |
| Global signature mistaken for local check | Hidden wide work or unjustified column receipt | Charge queued exact service, or explicitly evaluate the proposed derived receipt. |
| Target unit not retained | Free-reread/copy assumption | Fresh physical reread with actual alignment/neighbors. |
| Old operand remains resident after repair | Clean DRAM with wrong replacement output | Postwrite reload and all-E dependency replacement. |
| Local receipt treated as arbitrary-corruption proof | Multi-bit/write-path aliases overclaimed | Conditional singleton restoration check only; global final audit unchanged. |
| BL called double-error detecting | Even initial parity can skip its index | Preserve sole-bit guarantee and label secondary limits separately. |
| Output release uses raw check alone | Numerical MAC errors pass | Separate compute validity and matching kernel remain required. |
| Metadata and state called free | Capacity conclusion invalid | Cost protection/packing/transfer plus held x/output alternatives. |
| Integer/static bytes generalized to FP8/T/quality | Unsupported numerical claim | Empirical codec/calibration/quality remains deferred. |

## 9. Narrow next-pass handoff

The most consequential remaining uncertainty is whether a real independent byte-processing path can implement the exact checker/repair service at lower **total** cost than the qualified numerical service. This report advances its algorithmic specification, not its native feasibility.

**PROPOSED analytical qualification, not launch permission:** use EXP-20261019-01's Stage0/R0 readiness slice first, and add no campaign/queue update here. Keep its MODEL assumptions separate from native evidence/OPEN/UNAVAILABLE fields; do not launch the full StageA/B matrix. A subsequent stress pass should prioritize:

1. Byte-MSB labels8/16 and the last image bit n; reject carry truncation, zero-based substitution and wrong inverse mapping before a physical write.
2. Independent scalar enumeration versus the byte fold at counter boundaries and all raw byte values, including unsigned0x80/0xff; exact label coverage in chunk/gather paths.
3. Target data unavailable at scan end: require real retained bytes or a charged fresh read; no hidden pristine copy/source.
4. The local-check choice: exact-I P/Q service versus a separately qualified binary receipt, with pre/post column and actual write-unit traffic.
5. Temporal composition: no stale grant, no stale resident operand, all-E replacement, one write budget and final full postpatch scan.
6. BE versus BL and N with actual primitive costs/availability; keep double/triple controls outside the primary single-cell denominators.

The outcome that would change direction is concrete: if raw independent indexing or write/read units are unavailable or its full scan/retention cost dominates, retain N or another supported comparator. If the byte service is feasible, exact raw location remains meaningful even when a numerical code cannot identify the original bytes. Neither outcome selects FP8 precision, a numerical T, G, a physical rate or a final PIEC architecture.

## 10. What was actually checked and read

An isolated JavaScript calculation compared the derived fold against direct set-bit label enumeration for **all 256 byte values at 11 offsets**:
0,1,7,8,15,16,31,32,255,256,8351.
All **2,816 algebraic comparisons matched**. Additional scalar calculations checked the seven-group table and the stated carry/triple witnesses. These are byte-identity checks, not executions of the repository's engine, a general FP codec, static singleton campaign, fault-rate sample or native performance test. No proposed StageA/B counts are reported as completed.

Independent mathematical/architecture reviews checked the fold, width/inverse, code/schedule limits, target-reread proof, local-receipt conditions and cost units. Hamming's primary full text was read; Hsiao's indexed original passages supplied the limited check-network context stated above.

The required context, every 00_core/ file and CURRENT were read first. The linked group-priority note was the first subsequent handoff. Repository reads then stayed within CURRENT's named files and expressly delegated completed analyses/provenance. Unchanged previously reviewed sources were reconciled by exact blob identity; no unrelated meeting or unlinked historical/design/reference traversal occurred.

QUEUE.md has a 536-character October19 qualification insertion and a 23,790-character appended portion. Removing that insertion and hashing the previously reviewed 213,496-character prefix reproduces Git blob 02bdb7f6e773670aef2d9ff5d9d5db9022b2ca8d exactly; the initial queue hash was d70a16d53166d72ce7b200b4395e9ac1fc2a8b30. Both initial new portions were read fully. Before publication, all 24 scoped blobs and the 00_core/ inventory were rechecked; only the queue changed, adding a 7,497-character R0 amendment. That amendment was read fully and is included in the reconciled queue blob cd959e8e21705939ce36419576a314470636bb13. Its proposed R0 exposure/policy counts are distinct from this report's byte-algebra comparisons and were not executed. Links from the new queue entry to October19 nightly report bodies were not followed. No repository-wide tree/history rescan was performed.

The following ledger pins the actual main inputs. Main is rechecked before publication; the task verifies the resulting single-file commit and exact report readback afterward, rather than inventing a future commit inside this precommit artifact.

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
| R10 | [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `cd959e8e21705939ce36419576a314470636bb13` |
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
