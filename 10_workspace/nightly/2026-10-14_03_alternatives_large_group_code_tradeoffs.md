# PIEC Alternative Search — large-group code trade-offs

- **Night:** 2026-10-14, Asia/Seoul; scheduled Alternative-Search pass.
- **Source:** SeomgimJeong/PIMABFT_GPT, main; observed input head 9a6d682ec2d9f20e115713e2d7d0c4b8f42d8899.
- **Priority:** [CURRENT](../CURRENT.md) and the [October13 group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md).
- **Predecessors:** [Explore](2026-10-14_01_explore_large_group_guarantee_cost_frontier.md) and [Stress](2026-10-14_02_stress_large_group_code_collisions.md).
- **Status:** analytical alternatives; all integrations remain PROPOSED. No selected G/r/precision, canonical promotion or execution approval.

## 1. Result

**Genuinely competitive conditional alternatives were found, with different guarantees.**

1. **Sparse stripe checks plus one bounded lane-tag check** attain the existing deterministic singleton-correction/safe-rejection frontier with small coefficients and a sparse decoder. This replaces expensive dense high-degree moments, not the required number of observations. At G256 with four reused primary lanes it still needs65 checks and about51% additional packed integer coefficients.
2. **Independent random signed guards** offer a substantially cheaper large-G detection/retry comparator. They guard both zero-syndrome escapes and tentative wrong repairs, with an explicit probability over independent verification signs. They sacrifice universal lane recovery and can be permanently blind when a cached sign pattern is reused.
3. **A raw binary storage-code sidecar** decouples sole-bit W/R restoration from numerical coefficient checks. It resolves the rounded-code storage collision at very small parity capacity, while paying full audits/writeback and providing no MAC coverage.

These are changes to code structure, reliability contract, and protection formulation. None is an established low-cost end-to-end PIEC implementation. Do not use the small storage sidecar or probabilistic guard payload to claim deterministic protection of every reused-lane fault. The r2 exact distinct-owner construction remains the deterministic low-coefficient comparator when enough actual domains are available.

The withdrawn practical G4 recommendation remains withdrawn. G4 appears below only as a reference point; making a large batch out of small stripes does not make its coefficient overhead disappear.

## 2. What tonight established and what this pass preserves

**Repository facts / predecessor findings.** For G={4,8,16,32,64,128,256}, four reused primary lanes own q=G/4 data coordinates each. With separately contained helpers and an unrestricted within-owner amplitude envelope:

- Detection or reliably known-lane recovery needs at least q checks.
- Correcting singletons while safely rejecting multi-coordinate one-lane errors needs at least q+1 checks.
- Universal correction of one unknown owner needs at least2q checks.
- Two checks can instead correct a confined arbitrary lane when every one of the G+2 final coordinates has a distinct owner.

The actual H, complete supports, checks, planes, combines and final writes matter. More checksum rows, an apparent singleton location or a post-repair zero residual is not a proof of these conditions. All-local four-domain counts are worse.

Stress found that the nominal finite E4M3 W8/two-rounded-FP32-R layout has a single-bit A/B codeword collision at G128/G256. It also has an in-scope row multiplier-zero case with zero runtime residual. At G16/32/64, the demonstrated rounded storage words have competing single-bit histories. Exact downstream verification cannot restore information discarded during encoding.

**Current evidence supersedes old status snapshots.** The linked completed campaign records EXP-20261011-01 as DONE for the declared exact-integer K64/K128 cell policies:244,480 primary records and5,376 bounded-recurrence DUE outcomes. EXP-20261011-02 is DONE for Stage0/K32:10,710 physical executions and19,725 paired main outcomes, with zero reported wrong publication for the six supported candidates. Its older K64 expansion did not run. These are model-specific software records, not native FP8 results or independent physical-rate samples. The inspected manifests identify a base commit plus dirty/untracked execution state and hashes; this pass neither reran nor independently rehashed that source tree.

The scope stays sole raw W/R cell faults and separately evaluated MAC faults. A persistent lane survives reset/retry; a cell stays damaged until a correct rewrite, with recurrence after renewed exposure. Shared x, metadata, scales, verifier and ordinary addressing/control retain their declared healthy boundaries. No selector/control, RowHammer, burst or joint cell+MAC expansion is added. Keep initial FP8, checksum correction/retry and one static metadata T; empirical FP/T/task-quality work remains user-DEFERRED.

## 3. Alternative A — sparse locality checks and one global lane tag

### 3.1 Prior work versus the proposed integration

**Literature fact.** Pyramid codes split global parity into local checks while retaining global protection, trading redundancy and access cost. Partial-MDS/maximally recoverable codes formalize combinations of local erasures and additional global erasures; one-global-parity constructions are established. Those source guarantees concern known erasures in storage, not an unknown PIM lane fault. [Huang–Chen–Li, *Pyramid Codes*, §II](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-2007-25.pdf), [Horlemann-Trautmann–Neri, *A Complete Classification of Partial-MDS Codes with One Global Parity*, §§2–5](https://arxiv.org/pdf/1707.00847).

**PROPOSED integration / derivation.** Use the physical owner topology to choose which submatrices need independence, rather than demanding full spark for every arbitrary coordinate set. Four primary owners, one foreign owner for local checks, and a different foreign owner for the global check give six complete owner domains. Availability and confinement of those domains remain OPEN.

Arrange q stripes, with one row from each primary lane in each stripe. Let j index the stripe and l the primary owner. Choose distinct nonzero bounded integer tags

\[
a=(-2,-1,1,2).
\]

The q local checks and one global check are

\[
P_j=\sum_{l=1}^{4} y_{lj},\qquad
Q=\sum_{j=1}^{q}\sum_{l=1}^{4}a_l y_{lj}.
\]

Store the corresponding coefficients generated from pristine W. Each local coefficient combines four W values. Q combines all G values with the same four small owner tags; it does not use powers of row index.

All q P executions may share one foreign helper because this *structured code* is certified for its entire q-coordinate support. Q needs a different owner. Trusted assembly and publication must be outside those exposed paths, or included in a certificate that retains the stated supports.

### 3.2 Exact guarantee and minimum counterexamples

In H=[C|−I], data columns are \((e_j,a_l)\), local-check columns \((-e_j,0)\), and Q's column \((0,-1)\), where e_j is a q-dimensional basis vector.

**Derivation.** A primary owner's q columns are independent from their upper identity block. Adding a singleton at a different owner in the same stripe adds a different tag; adding a local-check singleton adds tag0; adding Q adds the final axis. These each increase the rank by one. The local-check helper has the identity block with zero final component, so adding any data or Q singleton also increases rank. Q-only support is trivially independent with every other singleton.

Therefore H restricted to every complete owner support F and every union F∪{one coordinate} is injective. Under the exact code/support assumptions:

- Every nonzero one-owner error produces a nonzero syndrome.
- An actual singleton has a unique correction.
- A multi-coordinate error confined to one owner cannot imitate a wrong singleton; a singleton decoder safely rejects it.

This attains the q+1 count for the **specified SEC-safe objective**, without dense full-spark moments. It is not an MDS code over all coordinates and does not provide generic multi-error correction.

The limit is explicit. A primary-owner error vector v has syndrome \((v,a_l\sum_j v_j)\). For q≥2 and v=(1,−1,0,...), every primary owner gives the same nonzero syndrome \((v,0)\). The error is detected, but the owner/original output is ambiguous. Universal unknown-lane correction still needs more information. Optional recovery when \(\sum v\ne0\) could identify a unique tag and reconstruct that owner, but it does not remove the cancellation case and is not adopted.

**In-scope operational discriminator.** Apply Stress's one persistent multiplier-zero fixture, rows1/5/9=(1,−2,1) on one reused primary lane, x=1. Original global sum/weighted checks are both zero. Here the three stripe residuals are (−1,2,−1), while the global tag residual is0. This is visible and cannot be mistaken for one bad coordinate. Above the configured T it rejects and requests actual recovery; below-T tolerance acceptance remains possible. No physical native dispatch is inferred.

**Ownership negative control.** If one faulty helper computes both every P and Q, set one primary row to1 and all others0. Zeroing that helper's products gives a syndrome matching the healthy row's column; naive SEC erases that row and rechecks zero. The helper owns q+1 coordinates, violating the two-helper certificate. More local checks do not cure this shared-helper escape.

**Secondary out-of-model control.** Two primary owners corrupted at the same stripe with errors −2 and3 for tags−2 and−1 give syndrome \((e_j,1)\), aliasing a singleton at tag1. A decoder can introduce a third error and reach a wrong valid codeword. This does not expand the primary target; it states the correction boundary.

### 3.3 Precision and charged group-size costs

For full INT8 W, each local stored coefficient lies in [−512,508] and needs signed10 bits. Balanced Q lies in [−765q,765q], needing \(11+\log_2q\) signed bits for the requested power-of-two q.

For the conditional unit-scale finite E4M3 profile, local coefficients need signed21 fixed-point bits on the \(2^{-9}\) grid; global Q needs signed \(22+\log_2q\) bits. The following exact byte packing is capacity arithmetic, not a supported native datatype.

| G | q | r=q+1 | INT8-derived Q bits | Packed integer R bytes/column | Integer extra/W8 | Packed E4M3 fixed-point R bytes/column |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 2 | 11 | 4 | 100% | 6 |
| 8 | 2 | 3 | 12 | 6 | 75% | 9 |
| 16 | 4 | 5 | 13 | 10 | 62.5% | 15 |
| 32 | 8 | 9 | 14 | 18 | 56.25% | 28 |
| 64 | 16 | 17 | 15 | 34 | 53.125% | 52 |
| 128 | 32 | 33 | 16 | 66 | 51.5625% | 100 |
| 256 | 64 | 65 | 17 | 131 | 51.171875% | 196 |

The coefficient matrix has only2G nonzeros rather than G(q+1) for dense moments. Ideal native-wide work is \((G+q+1)K\), including q local check dots and one global dot, plus sparse verification. The native-width lowering may require more streams, returns and exact recombination. At G256 the ideal count is321K, not a measured timing.

Each E4M3 local coefficient fits FP32 exactly in the stated profile; the global sufficient significand requirement is \(21+\log_2q\), exceeding FP32 from G64. An exact standard-format example is q FP32 local rows plus FP32 Q through G32, or FP64 Q thereafter. G256 then stores264 coefficient bytes/column,103.125% of W8. Packed196 bytes are76.5625%; neither is a small redundancy budget.

This is competitive with dense high-degree moments as an implementation of the same SEC-safe goal. It is **not** competitive with a feasible many-domain r2 construction on coefficient capacity, nor a renewed claim that G4 stripes provide a cheap universal large-group lane code. It still pays about50% in the exact integer packed reference.

Clean width is not a bound on every corrupted stored word. All raw R bits, full products/returns and the complete wide-plane graph need checked decoding/arithmetic. Exact stored coefficients also do not prove that native FP8 encoded dots satisfy the linear relation.

## 4. Alternative B — independently signed guards and bounded recovery

### 4.1 Established principle and changed guarantee

**Literature fact.** Freivalds-style matrix verification uses independent random projections; in the exact model a fixed incorrect product passes one test with probability at most1/2, with independent repetitions reducing the bound to \(2^{-h}\). Gaussian verification literature separately analyzes finite-precision effects; its ideal measure-zero result is not a universal finite-format guarantee. [Ji–Mascagni–Li, *Gaussian Variant of Freivalds' Algorithm*, §§3–4](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918706).

**PROPOSED integration.** Retain exact r2 checks for tentative checksum correction, and add h independently encoded signed guards

\[
R_t=\theta_t^T W,\qquad \theta_{ti}\in\{-1,+1\}.
\]

Verify **every proposed publication**, including an original r2 zero-syndrome acceptance and a tentative repaired word, against the guard results. An alarm-triggered guard alone cannot address the invisible lane errors. Generate all guard references from pristine W; do not derive them from the observed outputs.

At large G with reused lanes, an r2 singleton explanation is only a hypothesis. Guarding it probabilistically does not retroactively provide deterministic support certification. A guard rejection must go to a separately certified alternative-owner recovery path or bounded terminal DUE. Never rebuild disagreeing guards from the proposed data and call that successful repair; a primary error in the original r2 kernel can imitate guard-only corruption.

A simple placement uses four primary owners, two foreign owners for the original checks, and a third foreign owner for all guards: seven domains. For a primary fault, all guards are healthy. A sole guard-helper fault leaves original primary/check data healthy and can cause false rejection/DUE, but the restricted protocol does not edit data to accommodate the guard. A sole original-check fault remains check-only under the exact base contract. This is an asymmetric protocol, not unrestricted SEC over the enlarged augmented code; shared/helper footprints still require complete traces.

### 4.2 Precise probability and T qualifications

**New derivation for signed guards.** Fix a nonzero candidate error e before sampling independent signs. Condition on all signs except one with \(e_j\ne0\). The two possible exact projections are A+e_j and A−e_j; at most one equals0. Hence

\[
\Pr_\theta[\theta^T e=0]\le1/2,\qquad
\Pr[\text{all h independent guards miss}]\le2^{-h}.
\]

This probability is over verification randomness, **not** a measured physical fault rate, workload SDC or retry success rate. The candidate and error must be independent of those signs. A fault/adversary or tentative decoder allowed to adapt to the guard coefficients does not meet this condition.

Under the worked unnormalized one-T policy, if some \(|e_j|>T\), the two projections differ by more than2T; at most one is inside [−T,T]. The same bound holds for acceptance by that guard, and for independent guards. If all components are at or below T, no such bound follows. With fixed per-guard normalization d_t, the condition must be expressed in those profile units, for example \(|e_j|>T\max_t d_t\); no unselected normalization or T value is assumed.

The bound requires exact projections of the intended output. Rounded R, overflowing returns, or native \((\theta^T W)x\ne\theta^Tf\) can destroy it. Neither Gaussian randomness nor more signs rescues a mismatched check kernel. The native FP8 counterpart remains an eligibility question, with empirical T/quality still DEFERRED.

**Freshness is a cost, not a label.** A randomly prepared cached sign bank gives only the bound for errors independent of that bank at selection. Reusing it on a persistent error is not another independent trial. Fresh per-invocation guard encoding costs hGK host preparation plus transfers unless an actually supported precomputed bank/selection contract changes that cost. A bank of L distinct h-guard profiles stores Lh coefficient rows plus sign/profile metadata; it must be charged. No runtime means/variances or statistical threshold generation is proposed.

### 4.3 Storage/work frontier and minimal escape

A signed E4M3 guard has the unweighted-sum magnitude/lattice bound, with sufficient signed widths21,22,23,24,25,26,27 bits across the seven G values. Byte packing is3 bytes through G32, then4. It avoids row-index weight growth, but not exact coefficient/native arithmetic obligations.

The table uses Stress's exact finite-E4M3 packed r2 capacity reference, not its invalid rounded-R32 layout.

| G | Exact packed base r2 bytes/column | One signed guard bytes | Base + h=4 guard bytes | Extra/W8 for h=4 |
|---:|---:|---:|---:|---:|
| 4 | 6 | 3 | 18 | 450% |
| 8 | 6 | 3 | 18 | 225% |
| 16 | 7 | 3 | 19 | 118.75% |
| 32 | 7 | 3 | 19 | 59.375% |
| 64 | 8 | 4 | 24 | 37.5% |
| 128 | 8 | 4 | 24 | 18.75% |
| 256 | 9 | 4 | 25 | 9.765625% |

At G256, h=1,4,8 cost13,25,41 packed bytes/column:5.078125%,9.765625%,16.015625% of W payload. These buy ideal fixed-error miss bounds1/2,1/16,1/256 under the declared conditions. They do not buy universal correction of64 arbitrary outputs or a measured reliability target. An exact standard-format example at large G instead uses FP64 coefficients for each guard; h=4 plus two FP64 base rows costs48 bytes/column,18.75% at G256.

Ideal native-wide work is \((G+2+h)K\), not counting guard preparation, widened streams, resets, partials, verification, profile transfer or fallback. There are no mandatory additional full W images in this numerical-reference comparator. Return traffic is \(4G+\sum b_{\rm returned\ check}/8\) only with eligible pre-interface assembly; raw partial delivery and retained observations must be counted where actually used.

**In-scope cached-pattern counterexample.** At G16, put (1,−1,−1,1) on reused-lane rows(1,5,9,13), x=1. Both original sum/weighted coefficients are0. A cached guard with signs(+,+,−,−) on these rows also sums to0. One persistent multiplier-zero lane changes four outputs while all three residuals stay0. Same-bank retry repeats the escape. This is legal INT8/E4M3 arithmetic; it refutes universal protection by that fixed guard.

For the fixed (1,−2,1) cancellation fixture, exhaustive independent signs miss2/8 times at T=0. The four-term fixture misses6/16 times. These are small exact sign enumerations, not stochastic fault sampling or native results. At T=2 the three-term fixture passes6/8 despite its nonzero error: the strict component-above-T hypothesis fails. No calibrated T is selected.

Random guards are competitive only if the project is willing to review a quantified probabilistic detect/retry contract. They must not displace the deterministic code/owner frontier by implication.

## 5. Alternative C — separate raw storage code and numerical computation code

### 5.1 Prior work and proposed use

**Literature fact.** Hamming's original parity constructions include single-error correction and extension by an overall bit for single correction/double detection, including check-bit errors. [Hamming, *Error Detecting and Error Correcting Codes*, §§3–4, 1950](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf).

**PROPOSED integration.** A controller-managed shortened extended-Hamming sidecar protects the raw stored bytes of both W and R, including sign/exponent/fraction and its own parity. It is independent of activations and numerical T. This is a comparison using a binary checksum code; it does not adopt primary OD-ECC hardware or assert that reusable array redundancy is available. The user's intended redundancy reuse and actual access/budget remain OPEN.

This changes the protection formulation: numerical coefficient rows need not be asked to provide an all-raw-bit storage code in addition to their computation-check role. It does **not** authorize rounded R for an exact MAC code, remove R, replace checksum correction, or supply the computational lane guarantee.

For m payload bits, choose the least p with

\[
2^p\ge m+p+1,
\]

and store p Hamming bits plus one overall parity bit. Shortening preserves the required distance at least4. If parity occupies byte-aligned storage, assign the spare zero positions as protected fixed data positions and recheck that the same p covers them; all table entries remain sufficient. No hidden unprotected target padding is used.

The basic parity-check columns are \(({\rm label},1)\), with distinct nonzero p-bit labels for ordinary positions and label0 for the overall bit. A single flip has odd overall parity and a unique label; two different flips have even overall parity and nonzero label XOR, so the SECDED decoder rejects. Three flips can still miscorrect: labels1,2,4 give odd parity and syndrome7; flipping7 reaches a wrong valid word. This is a secondary boundary, not added primary coverage.

### 5.2 Capacity versus audit/recovery scope

The following example deliberately **retains two R32 coefficient rows** to compare raw storage capacity. It does not assert that their rounded numerical encoding is MAC-eligible.

| G | W8 + two R32 column bits | SECDED parity bits/column | Sidecar bytes/column | K64 whole-tile parity bits | Sidecar bytes/tile |
|---:|---:|---:|---:|---:|---:|
| 4 | 96 | 8 | 1 | 14 | 2 |
| 8 | 128 | 9 | 2 | 15 | 2 |
| 16 | 192 | 9 | 2 | 15 | 2 |
| 32 | 320 | 10 | 2 | 16 | 2 |
| 64 | 576 | 11 | 2 | 17 | 3 |
| 128 | 1088 | 12 | 2 | 18 | 3 |
| 256 | 2112 | 13 | 2 | 19 | 3 |

At G256/K64 the tile payload is16,896 bytes, including512 bytes of R; three sidecar bytes are0.0183105% of W payload. At G128/K64 the payload is8,704 bytes and three sidecar bytes are0.0366211% of W. These very small ratios are **only added raw-code capacity**, not total protection overhead. A whole-tile code has single-error capacity per whole tile and requires the corresponding complete observation/recheck scope. No physical multi-error incidence rate is assumed.

Per-column sidecars use more parity—128 extra bytes over K64 at G256—but can limit a located correction's revalidation scope to a266-byte column including its sidecar. A whole-tile sidecar needs an audit/readback scope of roughly16,899 bytes. Finding a damaged column may still require scanning the full matrix; an error locator is not free.

For one full scan, per-column coding reads about \(K(G+B_R+P_{\rm col})\) bytes; whole-tile coding reads \(K(G+B_R)+P_{\rm tile}\). Two full audits per epoch of E invocations add at least2A/E transferred bytes/invocation, plus decoding, write/readback and rechecks. Increasing E amortizes traffic but does not establish a safe exposure interval.

A detected sole bit can be rewritten from its qualified raw correction without an extra pristine full W image. Require stable/consistent audit observations, trusted repair/write/readback and full code revalidation. A pre-audit followed by possible corruption before a later MAC read is not a safe release guarantee by itself. A proposed pre/post protocol must retain outputs, observe stable corruption, repair, and replay affected work when required; all buffering/traffic is charged. Periodic background scrubbing alone does not make already published outputs safe.

Same-cell recurrence after correct rewrite requires renewed exposure and consumes a bounded recovery budget. Rereads neither redraw nor heal it. Exhaustion must end DUE. The completed integer recurrence study supplies a reference policy, not a physical safe cadence or validation of this different raw code.

### 5.3 Direct stress discriminators

**In-scope storage slice.** Assign Stress's changed W1 raw bit a non-parity label3. The formerly rounded-identical coefficient images A/B now differ in that W bit, Hamming parity positions1 and2, and overall parity: at least four raw bits. Clearing the sole W bit gives syndrome3 and odd parity, restoring the original bit. The same raw code observes R corruption even if x=0 or the computation path does not read R.

**In-scope MAC slice, negative control.** Leave storage and sidecar healthy in Stress's G128/G256 fixture, then zero row1's multiplier. The invalid rounded numerical R layout still has zero runtime residual. The storage code sees healthy bytes and cannot trigger or repair the computational fault. Thus “two R32 rows plus two raw parity bytes protect large-group PIM” is not established.

A CRC32C-plus-pristine-reload comparator is simpler but requires a correct source and block reload. **Standards fact:** RFC7143 §13.1 specifies a32-bit CRC32C digest and expressly treats it as detection-only. The standard does not supply memory correction or a trusted reload image. [RFC7143](https://www.rfc-editor.org/rfc/rfc7143.html#section-13.1). At the illustrated K64 sizes, SECDED's3-byte sidecar offers local raw-bit reconstruction while a4-byte CRC needs a separate recovery source; no implementation speed comparison is inferred.

## 6. Compare all promising alternatives on the six requested axes

| Axis | Tonight's exact large-group references | A: stripe + global tag | B: signed guards | C: raw storage sidecar |
|---|---|---|---|---|
| Fault coverage | r2 distinct-owner singleton correction; reused-lane bounds q/q+1/2q with actual ranks | Deterministic detection of arbitrary one-owner error, SEC and safe multi-coordinate one-owner rejection with six domains | Conditional probabilistic guard against a fixed harmful multi-output candidate; retains tentative base correction, needs explicit changed contract | Any one raw W/R/parity bit per audited block; no MAC coverage |
| Miscorrection / SDC | Rounded-coefficient and reused-lane escapes in Stress; exact certified code survives | Defeats single-lane moment cancellation above T; owner cancellation detected but not universally corrected; multiple owners remain a limit | Independent guards bound misses, not eliminate them; cached/adaptive signs and FP mismatch can be blind | Distance4 corrects1/rejects2 raw bits; three-bit miscorrection possible; healthy-storage MAC error unaffected |
| Retry behavior | Zero residual gives no trigger; persistent owner survives reset; completed recovery requires certified path | Visible ambiguous multi-coordinate errors go to actual remap/fallback or bounded DUE | Guard rejection must trigger real alternative-owner recovery/DUE; same bank or same owner gives no new success assumption | Actual raw rewrite/readback can heal storage; renewed same-cell failure can exhaust budget; replay after a late audit costs work |
| Precision / one T | Exact code/range and native matching required; T may tolerate nonzero error | Bounded coefficient growth, but native FP linearity/return width still OPEN; one static T on fixed residual profile | Exact signed projections required; one static T has only the explicit component-above-T bound; no runtime statistical T | Raw-bit repair independent of numeric representation/T; computational T remains one unchanged tolerance direction |
| Storage / compute | Domain interleaving can keep r low; dense large-r moments or copies can dominate | r=q+1, approximately50% integer coefficients, sparse2G nonzeros; no mandatory full W copies | Few guards and falling h/G ratio, no mandatory W copies; freshness/bank preparation, wide streams and fallback may dominate | Very small parity capacity, full read/XOR audits/writeback/retention; canonical computation coefficients and MAC cost still charged |
| Implementation complexity | Complete physical certificate, wide/digit arithmetic, native relation, reliable recovery | Topology-specific sparse decoder and two separate helpers; generic full spark unnecessary for stated goal | Randomness independence/provenance, guarded publication and restricted fallback; probability contract to review | Raw layout/SECDED decoder plus trusted observation/writeback/epoch protocol; no fault-free MAC claim |

The guarantees in this table are analytical capabilities under exact/stated assumptions. With the user's positive numerical tolerance, visibility and supported repair do not imply that every accepted output is restored. Invalid FP returns must be classified before threshold comparisons. No new T value, mandatory dual numerical/task threshold, range representative or runtime mean/variance rule is introduced.

## 7. What was screened out

- **Alarm-only checksum tree/group testing:** Stress's (1,−2,1) error has no initial r2 alarm, so no tree runs. Ordinary subset sums can cancel and are not monotone Boolean group tests. Always-running additional tests change the observation/work budget; alarm-driven subdivision alone is not a competitive cure.
- **Renaming retained P/Q or F4:** Their outer payload saving is real for the earlier contract, but two W copies/3GK work and field/native matching remain. G256 also needs a field/direction review; GF256 r2 has only257 projective directions for258 columns. This pass does not re-rank them from eight check bytes.
- **A full unknown-lane stripe code:** Two checks per stripe with distinct owner tags attains the2q frontier and avoids high-degree moments, but it effectively retains q small protected stripes and high coefficient overhead. It is a useful cost baseline, not a low-r large-G breakthrough.
- **Free redundancy from restricted weight distributions:** Techniques that train/restrict INT8 weights or embed parity in redundant sign-extension positions do not supply spare bits in unrestricted raw E4M3 W/R. No retraining or deferred task-quality job is proposed.
- **Rounded R plus an exact verifier or unlimited same-owner retry:** These do not recover discarded coefficient information, trigger an invisible error, or heal persistence.

## 8. Decision-relevant experiments — proposed, not executed campaigns

The next comparison should record **G, r, actual coefficient/return width, complete domains, publication guarantee and total cost together**. It should not choose a winner from r/G or zero sampled SDC.

For A, the high-information gate is G16 plus G128/G256 analytical/trace review with six complete owners. Keep the moment-zero fixture, helper-concentration control, v=(1,−1) ambiguity and a supported singleton. Verify every support-plus-singleton rank, required native coefficient/partial paths, and exact output/check recovery versus rejection. A generic two-owner correction claim must fail when2q>q+1. Favor A over dense moments only if its requested deterministic SEC-safe goal and sparse cost fit the actual budget; at a low-single-digit redundancy budget it remains disqualified.

For B, enumerate independent signs for the fixed cancellation/alias fixtures before a larger campaign. Separate healthy/zero-syndrome original words, tentative repairs, fixed T decisions and actual fallback. Include the cached escape and deliberately adaptive-error control. Charge fresh preparation and L-bank capacity, not just h final check words. If signs cannot be independent of the candidate error or native guard matching cannot be established, no stated probability applies. Review whether the changed probabilistic contract is acceptable before any empirical job; this pass selects no reliability target.

For C, compare per-column versus whole-tile raw coding on Stress's exact A/B byte fixtures. Require restoration of every single raw bit including R/check/padding positions, rejection of two-bit controls and preservation of the three-bit boundary. Run the healthy-storage multiplier-zero fixture as an expected unresolved MAC escape. Measure/audit actual buffer release, write/readback, recurrence and full scan scope rather than assuming a period is safe. Favor C for storage only if audit/access costs and independent computation protection can be supported.

A code-only bit mutation is suitable for these algebra/codec gates; it cannot stand in for the operation-level persistent lane campaign. No existing campaign rerun, native FP8 simulation, GPU/large job, T calibration or task-quality study is authorized by this proposal. The only write of this pass is the dated report; queue/run statuses are unchanged.

## 9. Lightweight work receipt and source ledger

Actual checks performed in the orchestration session:

- Constructed A's exact small matrices and checked **474** owner-support-plus-singleton cases overGF101 at q=1,2,4,8:36,66,126,246 cases respectively; all injective. This independently checks the small examples; the stated all-G guarantee uses the symbolic rank derivation, not extrapolation from samples.
- Computed the complete seven-G integer coefficient and SECDED parity tables.
- Exhaustively enumerated8 sign vectors for (1,−2,1) and16 for (1,−1,−1,1), including fixed T mechanics. Miss counts at T=0 were2 and6. The three-term fixture missed2/8 at T=1 and6/8 at T=2. These are exact finite enumerations, not measured fault probabilities.
- Checked raw parity controls: label3 single flip corrects; labels1/2 reject; labels1/2/4 alias label7 and exhibit the three-bit boundary.
- Independent reviews examined the locality proof/precision, raw-code capacity/audit trade-off, and random-guard probability/freshness/ownership limits.

No native decoder, ECC implementation, hardware simulator, random fault campaign or performance measurement ran. Scalar rank/count/parity work supplies neither physical confinement nor native matching.

Required inputs were freshly retrieved from main: RESEARCH_CONTEXT, all three enumerated core files, CURRENT and both complete tonight reports. Unchanged context/core blobs were reconciled with their complete prior readings. The changed CURRENT, priority handoff, workflow and predecessors were read. Additional reads were limited to CURRENT's named queue/campaign README and its expressly authorized linked analyses/manifests; queue review targeted current DONE/PROPOSED contracts. No whole-repository scan, source/shard survey, unlinked historical report body, meeting or proposed future artifact was opened.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| October13 group-size handoff | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| Tonight's 01_explore_large_group_guarantee_cost_frontier.md | 9d2e99e09c441b737770792ce848274b8ea75520 |
| Tonight's 02_stress_large_group_code_collisions.md | d68dbf1e016fdd94b0e8ebe2282ea8d07abfef5a |
| 30_experiments/QUEUE.md | 84d709546e0fcd0481705ee967265e7135a4f21e |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |
| Linked completed MAC analysis / manifest | 8cbf8d33b43d33c3ea0c798cdf2917383ad34f53 / aeadf09b4aded570060bda2acedb8dff8fd380a7 |
| Linked completed cell analysis / manifest | a09abbc294d055c666f7d73d563c737dca8633d1 / a7fbe9a1855960927f612244ffa10ad85ab8d79e |

Save only this report directly to main, followed by content readback and commit-file verification. RESEARCH_CONTEXT, core, CURRENT, QUEUE, completed artifacts, classifications and scheduler settings are unchanged.
