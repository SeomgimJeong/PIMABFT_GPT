# PIEC nightly Alternative Search — native output words with P/Q parity

- **Night:** 2026-10-13, Asia/Seoul (05:00 pass).
- **Status:** research proposal; no architecture adoption, canonical promotion or experiment approval.
- **Repository/source:** SeomgimJeong/PIMABFT_GPT, main; observed input head 838a38600756b19740536597252e0f6066d04139.
- **Predecessors:** [Explore](2026-10-13_01_explore_native_output_exact_checks.md) and [Stress](2026-10-13_02_stress_native_output_repair_boundaries.md).

## 1. Result and why this alternative merits comparison

**A genuinely competitive conditional alternative was found:** encode the *raw native FP32 output words* using established bytewise P/Q parity, rather than treating them as numerical values on a universal \(2^{-149}\) lattice. Keep tonight's independent native row executions and complete ownership assumptions, but replace the two signed 320-bit check objects by two opaque 32-bit parity words.

For G4, retained check payload becomes **8 bytes instead of 80** for the universal finite-FP32 representation, or 8 instead of 16 for Explore's conditional INT64 representation. An arbitrary single returned word can be reconstructed algebraically, including an observed NaN/Inf or changed zero sign. There is no wide numerical sum, clipping, centered lift or finite-value checksum capacity problem.

This is competitive for **outer representation and recovery**, not a reduction in F4's three evaluations per row, copies or storage audits. It does not resolve Stress's wrong native target under mismatched kernels, or F4's complete blindness to canonical R storage. Under the existing numerical acceptance policy, a decoded below-T error can still be retained; raw reconstruction capability is not an unconditional publication guarantee.

The P/Q code and its single-corruption decoder are prior art. The new proposal here is their placement *after independent matching native row computations* in this PIEC comparator, with an explicit numerical-T translation. It is not a claim to have invented Reed–Solomon, RAID parity or bitwise correction.

## 2. Current candidate and boundaries carried forward

**Repository facts.** Tonight's strongest conditional candidate is F4: four primary native row dots, four independent copy-row dots for each of two checks, and healthy exact outer assembly. For a group, all copy-0 dots have one foreign check owner; all copy-1 dots have another. A complete graph must confine one physical MAC lane to at most one final augmented coordinate within each group. Persistence through several dots can corrupt several internal partials while still affecting only one assembled check.

The current native result is \(f_i=F_{\mathcal P}(W_i,x)\), where the frozen profile includes dispatch/call shape, reduction order, reset, product/accumulator precision, rounding, scales, conversion and epilogue. Numerical equality between healthy primary and copies is essential to tonight's numerical theorem. The proposed word code requires **bit-identical healthy returned words**, including signed-zero behavior and the capture interface. Matching dtypes, vendor labels or IEEE compliance alone is insufficient.

Explore derives two exact numerical check encodings: a compact INT64 object for a bounded finite unit-scale profile, and 320-bit objects covering arbitrary finite FP32 row returns and intermediates. Stress confirms that conditional theorem and exposes these boundaries:

- A healthy copy kernel with a different reduction tree can encode a different row target. Exact localization and a zero post-repair residual can approve the wrong native value.
- Canonical R is not consumed by F4; a single R bit can remain damaged for every x while outputs and checks stay healthy.
- Nonfinite returns need classification before numerical threshold comparisons. Signed-zero-only changes disappear in numerical integer encoding.
- Below-T accepted output error and latent stored W/copy corruption remain possible. Output repair does not locate, rewrite or heal a cell.
- A shared faultable row partial or combine can damage multiple final coordinates despite logically distinct check labels.

The scope remains raw single-cell/single-bit W/R cases and separately evaluated MAC faults. One-time stored corruption persists until correct repair; recurrence follows a correct rewrite and renewed exposure. Shared x, metadata and verifier retain their stated healthy/separately protected boundaries. No selector/control fault expansion, joint cell+MAC guarantee, adopted OD-ECC mechanism or deferred FP calibration is added.

## 3. Prior work and standards, separated from the proposal

**Literature fact — P/Q parity and unknown corruption.** H. Peter Anvin's *The mathematics of RAID-6* (first version 2004; inspected revision dated 20 December 2011), §§1–4, describes XOR P, GF(256)-weighted Q, efficient multiplication by the generator, and recovery of one unknown corrupt coordinate. It distinguishes this from recovery of known erased drives, treats bytewise locations, and warns that two corrupt coordinates can cause additional wrong correction. These are established coding mechanisms; its storage discussion supplies no PIM timing or healthy-copy guarantee. [Author's paper on kernel.org](https://www.kernel.org/pub/linux/kernel/people/hpa/raid6.pdf).

**Standards fact — field and byte interleaving.** IETF RFC 5510, §§8.1 and 8.4, specifies a GF(256) primitive polynomial \(1+x^2+x^3+x^4+x^8\), conventionally 0x11d, and coding corresponding field elements of larger symbols. Its normative channel is packet erasure, and its systematic generator is specified separately. This proposal is not an RFC-conformant packet protocol; the unknown-error proof below is for the explicit P/Q matrix. [RFC 5510](https://www.rfc-editor.org/rfc/rfc5510.html#section-8.1).

**Literature fact — arithmetic target still matters.** Different compliant dot-product organizations can return different rounded results. A representation code cannot establish equality of their healthy row functions. [NVIDIA, *Floating Point and IEEE 754*, §§2.2–3](https://docs.nvidia.com/cuda/floating-point/index.html).

**Literature fact — exact numerical sums remain a valid comparator.** Superaccumulator methods retain exact sums before final rounding. They support numerical exactness, with a different retained object and arithmetic workload; published CPU timings do not establish PIM costs. [Neal, *Fast Exact Summation Using Small and Large Superaccumulators*, 2015](https://arxiv.org/pdf/1505.05571).

**PROPOSED PIEC integration.** Generate each parity from its own independent, pristine W copy and matching native row dots. A parity computed from the observed primary outputs would protect their later transport/retention, but would not detect a MAC error already present in them. Likewise, coding stored FP8 bytes and then performing ordinary FP dots does not commute with GF parity; no native \(F(CW,x)=C F(W,x)\) relation is assumed.

## 4. Explicit native-word construction

Let \(B_i\) be the raw UINT32 bit pattern of primary row i. Let \(A_i^{(0)}\) and \(A_i^{(1)}\) be independent copy-row returns, captured as raw words before any FP conversion or NaN canonicalization. Each word has four byte slices, with a fixed documented byte order.

For each byte b, work in GF(256) with polynomial 0x11d and \(\alpha=(1,2,4,8)\):

\[
P_b=\bigoplus_{i=1}^{4} A_{i,b}^{(0)},\qquad
Q_b=\bigoplus_{i=1}^{4} \alpha_i A_{i,b}^{(1)}.
\]

Pack the four P bytes into one UINT32 and the four Q bytes into another. These parity words are **opaque data**: a bit pattern resembling NaN is valid parity and must never pass through an FP validity test.

The complete final codeword is \((B_1,B_2,B_3,B_4,P,Q)\). In a healthy matching execution, each byte satisfies

\[
H_{\rm PQ}V_b=0,\qquad
H_{\rm PQ}=
\begin{bmatrix}
1&1&1&1&1&0\\
1&2&4&8&0&1
\end{bmatrix}_{\rm GF(256)}.
\]

Characteristic two makes parity signs plus. The coefficients are field elements, not ordinary real weights. The matrix differs from tonight's numerical C with location weights 1,2,3,4.

For each byte, form syndromes \(u_b=\bigoplus_i B_{i,b}\oplus P_b\) and \(v_b=\bigoplus_i\alpha_i B_{i,b}\oplus Q_b\):

| Informative byte syndrome | One-coordinate explanation |
|---|---|
| \(u\ne0,\ v=\alpha_j u\) for one j | Primary row j |
| \(u\ne0,\ v=0\) | P |
| \(u=0,\ v\ne0\) | Q |
| \(u=v=0\) | No information from this byte |
| Any other pattern | Unsupported explanation |

Every informative byte must select **the same final word coordinate**. A zero syndrome byte does not select an owner. Reject inconsistent byte locations; do not independently repair several data words by treating each slice as a separate initiating fault.

For a qualified primary error j, recover the complete word using survivors:

\[
B_j^\star=P\oplus\bigoplus_{i\ne j}B_i.
\]

Then re-evaluate Q and the full four-byte codeword. For a P-only or Q-only explanation, leave primary data untouched, recompute that parity from the data, and recheck both. A trial of the four data directions avoids field division or logarithm tables. Multiplication by 2,4,8 can use one, two or three bytewise shift/XOR reductions; no large GF(2^32) table is needed. This is a representation specification, not a claim that such a controller primitive exists.

### Conditional proof and what it does not establish

Every pair of the six H columns is independent: two data columns have determinant \(\alpha_i\oplus\alpha_j\ne0\), a data/P pair has determinant \(\alpha_i\ne0\), and the remaining data/Q or P/Q pairs have determinant 1. Thus each byte code has minimum distance three.

Two different one-word explanations would differ on at most two word coordinates. Applying the pair-independence result to every byte shows that their difference is zero. Conversely, a nonzero codeword confined to three coordinates exists, so the grouped four-byte code also has word distance **exactly three**. It corrects one arbitrary erroneous final word, not one erroneous bit only.

The theorem is conditional on bit-matching pristine references, one supported final coordinate and healthy bit capture/controller/buffers. A faulty check owner may corrupt all four of its copy dots, producing any P or Q discrepancy; this remains one final word. Cancelled internal check errors may be invisible while primary outputs remain correct. No general physical full-lane theorem follows without the complete operation-to-owner certificate.

The same F4 illustrative mapping can be retained: PU q Li owns primary row i+1, successor PU L0 owns all copy-0 rows, and successor L1 all copy-1 rows. Exact parity assembly, final writes, verification and publication belong to the healthy controller boundary. Copies must not share a faultable partial between P and Q. The controller placement assumption is an implementation obligation, not a free extra fault-free lane.

## 5. Preserve one numerical T without pretending XOR has units

**A GF syndrome has no numerical magnitude.** Its bit pattern, integer value, Hamming weight or logarithm is not an FP residual. Directly comparing it with the existing metadata T would silently change the acceptance meaning.

**PROPOSED translation for later review:** uniquely decode and recheck a *tentative* raw-word candidate before deciding whether to publish a data correction. For finite observed and recovered row j, evaluate the numerical difference \(\delta=\hat y_j-y_j^\star\), then use the one existing static profile's fixed scaling. Under Explore's illustrative unnormalized numerical norm with real C rows (1;i),

\[
\rho_{\rm proposal}=j|\delta|
=\max(|\delta|,|j\delta|).
\]

For one finite primary error this equals the current exact numerical residual norm, even though the locating code uses different field coefficients. General fixed normalization would use \(\max(|\delta|/d_0,\ |j\delta|/d_1)\) with the same preselected profile constants. No runtime statistics, second task threshold, range representative or newly selected T is introduced.

The finite difference/threshold comparison still needs sufficient precision. Retaining compact GF checks does **not** prove that arbitrary FP32 subtraction in FP32 is safe: a tiny term can disappear or an opposite-sign extreme difference can overflow. Exact dyadic comparison, or a separately proved bounded comparison routine, remains a controller obligation. Wide numerical work can be restricted to qualified discrepancies; the 80-to-8-byte retained-check saving does not automatically remove every wide comparison operation.

- If \(\rho\le T\), the policy may use the original observed data. Record tolerated discrepancy separately; it is not original-word restoration. A retained nonzero discrepancy must not be relabeled as a restored full codeword.
- If \(\rho>T\), publish the supported reconstructed data only after code revalidation and the declared healthy-output validity checks.
- For a check-only error, primary data need no correction. Structural repair of the opaque parity is representation maintenance; its XOR discrepancy has no invented numerical-T equivalent.
- Nonfinite primary words are classified **before** numerical arithmetic or ordered comparisons. Conservative integration retains invalid→uncertain/retry. An extension can instead use supported raw reconstruction and require a finite valid recovered primary; that is an explicit PROPOSED recovery rule, not an adopted guarantee.
- A zero-sign-only error is algebraically detected and reconstructible, but its numerical \(\delta=0\). With the current numerical acceptance semantics it may still be retained. Guaranteed published signed-zero restoration would require a separately reviewed semantic rule.

This is a proposed decoder-policy translation, not proof of unchanged implementation or calibrated quality. It respects the single static tolerance direction but must be reviewed before adoption. The empirical threshold, correction-quality and task-impact study remains user-DEFERRED.

### 5.1 A compact exact gate for the illustrative profile

**Literature fact.** Knuth's TwoSum is an error-free transformation: under its strict floating-operation assumptions, it returns a rounded sum and an exact residual. Rump–Ogita–Oishi describe it in Algorithm2.1 and warn about compiler optimizations that can invalidate such transforms. [*Accurate Floating-Point Summation Part I*, 2008](https://ogilab.w.waseda.jp/ogita/math/doc/2008_RuOgOi_01.pdf).

**New derivation / PROPOSED bridge.** For finite FP32 observations a,b and integer row gain \(j\le4\), both ja and jb are exactly representable in binary64. Their largest magnitude is below \(2^{130}\); their smallest nonzero quantum is at least \(2^{-149}\). Strict round-to-nearest binary64 TwoSum on \((ja,-jb)\) therefore needs no overflow or underflow accommodation for this profile and gives \(h+l=j(a-b)\) exactly.

Normalize the pair's sign to represent the absolute difference. For a nonnegative finite T stored exactly as binary64, compare h with T; if h=T, use l>0 to decide above-T. Because h is the nearest representable value to the exact difference and T is representable, the residual cannot cross a distinct neighboring T. Thus equality of the high component is the only case requiring its low component.

For example a=1, b=\(-2^{-149}\), j=1, T=1 gives h=1 and l=\(2^{-149}\): it is correctly above T although an ordinary rounded binary64 difference equals T. This is still one acceptance threshold.

This bridge can avoid wide integer comparison for the specified norm. It requires a healthy strict binary64 implementation, preserved operation order and an exactly represented static T; availability/cost in the intended controller is OPEN. Arbitrary non-dyadic normalization, other output formats or other T encodings need a separate proof or the exact dyadic fallback. It is not a lossless two-word representation of all four-row numerical checks.

## 6. Six-axis comparison against tonight's F4

| Axis | F4 exact numerical checks | Proposed raw native-word P/Q | Decision implication |
|---|---|---|---|
| Fault coverage | Arbitrary finite FP32 error in one final coordinate under matching numerical kernels; nonfinite invalid path and zero-sign blindness | One arbitrary raw32 final-coordinate error, including NaN/Inf patterns and zero sign, under bit-identical healthy kernels; publication is qualified by §5 | Broader representation envelope; same physical ownership obligation and no automatic stored-R coverage |
| Miscorrection / SDC | Unique singleton finite repair; multiple-coordinate/shared-path/mismatched-target escapes survive recheck; below-T errors allowed | Unique singleton word repair; distance three has the same multiword miscorrection limit; raw-location consistency rejects some unsupported patterns | Exact parity is not an independent proof of assumptions; no general two-error safety or SDC-rate claim |
| Retry behavior | Supported finite survivor recovery avoids re-executing faulty lane; nonfinite or uncertain cases request retry | Supported raw repair also avoids that lane; explicit extension can repair a faulty nonfinite return without a MAC replay | Potentially fewer invalid-return retries, only with reviewed publication rules; same-lane repetition never heals persistence |
| Precision / threshold | INT64 requires clean lattice/range proof; 320-bit checks cover finite values; exact numerical norm has stated units | Fixed GF byte arithmetic has no rounding/range error and retains all raw patterns; numerical-T comparison still needs exact/bounded arithmetic | Removes wide outer sums and finite codec limits, while strengthening bit-matching and changing where T is applied |
| Storage / compute | G4: 12K row products; W8/R32 plus two W copies =20 bytes/column; two checks80B universal or16B compact | Same12K products and20 bytes/column; two checks8B; byte shift/XOR combine and repair | Real payload saving in check objects; no copy-capacity or native-MAC saving, no measured latency/energy gain |
| Implementation complexity | Wide signed decode, multiword sum/carry, direction products, survivor subtraction; exceptional handling | Raw capture/endian contract, byte GF operations, shared-location test and XOR repair; exact finite-T comparison remains | Simpler retained representation is plausible; opaque parity framing, bit-matching and policy integration are new obligations |

Canonical W/R and all copy-loading/refresh/audit costs are charged in both columns. Neither comparator repairs an R bit through its output check. For one W bit, matching pristine references can restore an above-T affected output if propagation stays in one row; neither detects every masked/below-T stored change or locates the changed W cell. Storage and MAC slices remain separate.

### Payload accounting without interface double counting

These figures are payload only; framing, alignment, checkpoints, recovery and hardware availability are OPEN.

| Per eight-output tile, two G4 groups | F4 universal | F4 bounded INT64 | P/Q raw words |
|---|---:|---:|---:|
| Retained assembled checks | 160B | 32B | 16B |
| Primary + all sixteen raw copy rows transferred to host, host assembles | 96B | 96B | 96B |
| Primary + assembled checks crossing interface, if healthy assembly occurs before it | 192B | 64B | 48B |
| Retained primary + sixteen raw copy rows + assembled checks | 256B | 128B | 112B |

The 90% saving applies to universal retained check payload, not total storage or host raw-row traffic. With host assembly, both paths already transfer the same sixteen copy returns. A pre-interface payload benefit requires a documented healthy GF assembler at that location; it cannot be presumed from the size of the resulting codeword. Native term counts are not cycles: a contained wide-R path may still cost fewer dots, and the queue's prior D2 replay comparator remains a separate publication-policy proposal.

## 7. Negative controls and unchanged weaknesses

### 7.1 Native mismatch remains an accepted wrong repair

**Unqualified implementation control; not a counterexample to matching-kernel theorem.** Reuse Stress's row2 products \((65536,2^{-9},-65536)\). Sequential FP32 gives intended primary0; cancellation-first pristine copies give \(t=2^{-9}\), raw0x3b000000. A persistent bit30 fault on the primary accumulator can produce observed2, raw0x40000000.

With other rows zero, P=0x3b000000 and Q=bytewise2·P=0x76000000. The raw syndromes are u=0x7b000000, v=0xf6000000=2·u. They uniquely select row2; survivor XOR returns t and the full raw recheck passes. That is still wrong relative to the intended healthy primary0. Bit encoding did not make the reference target correct.

Native function matching must be established independently; repeated zero parity or decoding success is not its evidence. If the actual native interface cannot offer matching independent row functions, reject both exact F4 variants.

### 7.2 Two-word miscorrection survives all parity rechecks

**Secondary out-of-model stress: two erroneous primary words, not one supported physical owner.** Start with all-zero raw codeword and observe \((2,3,0,0,0,0)\), where numbers are UINT32 words, not ordinary FP values. Only byte0 is informative:

\[
u=2\oplus3=1,\qquad
v=1\cdot2\oplus2\cdot3=2\oplus6=4.
\]

The decoder selects row3 and reconstructs raw1. The resulting \((2,3,1,0,0,0)\) has zero P and Q and is a wrong codeword. All three nonzero data words also encode finite FP32 subnormals, so a finite-value test does not rescue this case.

The code can detect some inconsistent multibyte locations, but cannot reject every two-word error while correcting all singleton errors. The known P/Q distance-three limitation remains. Adding another independently generated parity would change distance and would also require extra independent work/copy budget; it is not a free guard and is not proposed as tonight's winner.

### 7.3 Storage R stays unobserved

**In-scope sole R cell fault, separate from the clean-storage MAC theorem.** Stress's R0 sign-bit corruption +1→−1 still leaves primary and both P/Q copy computations unchanged for every x. Keeping R in the storage ledger does not protect it. Existing storage-audit/rewrite questions remain necessary for the W/R target, with no new audit protocol adopted by this pass.

Regenerating both copies from a damaged W can similarly create coherent wrong data and parities. Independent pristine preparation is mandatory; broad version/hash/address-guard work is not revived.

### 7.4 Representation recovery versus publication

A qNaN observation raw0x7fc00000 can be reconstructed to healthy −0.5, raw0xbf000000, without evaluating the NaN numerically. This demonstrates algebraic capacity only; hardware exception behavior, capture, invalid dispatch and safe publication remain open.

Likewise, raw +0→−0 is visible to P/Q but may pass a numerical T policy. A sole stored low-bit change giving output difference \(2^{-18}\) can remain accepted if its fixed profile's T allows it, and its stored bit remains dirty. Report these outcomes distinctly rather than claiming raw completeness from a decoder that did not publish its tentative repair.

## 8. Other searches screened out

| Direction considered | Why not ranked as a second competitive alternative |
|---|---|
| CRC or one XOR check plus repeated execution | A check generated from primary outputs protects later representation, not their computation. One independent parity detects a sole nonzero word error but does not locate arbitrary data versus parity corruption; same-owner replay offers no persistent-fault healing. No new advantage over the already proposed remap/replay comparator is established. |
| GF(2^32) word code | Algebraically viable with a proved field and distinct coefficients; small power-of-two coefficients can also use shift/XOR and need no generic division. Bytewise GF256 supplies directly inspected prior art/standard representation, so a custom larger field has no demonstrated extra benefit for G4. |
| Rounded/reproducible scalar check or small unproved FP expansion | A deterministic scalar is not lossless over arbitrary finite FP32 returns. A proved exact expansion could compete, but would need its own capacity/exception/repair proof and cost evidence; simply labeling five FP words does not replace tonight's five integer limbs. |
| Dropping canonical R because F4 no longer reads it | Saves capacity by changing the required stored-state protection formulation. Tonight has no replacement W/R storage contract, so this is not a legitimate uncharged saving. |

This pass ranks one concrete alternative. Existing F4, direct survivor repair, copy audits and D2 remap proposals are not renamed as new findings.

## 9. Discriminating experiment — proposal only

Compare the same matched native-row trace under three *outer* codecs: 320-bit dyadic checks, bounded INT64 where its contract holds, and bytewise P/Q. Keep primary/copy owners, operands, dispatch and native arithmetic fixed. Do not execute a new native FP campaign or alter the approved/deferred queue status in this pass.

The decision gates would be:

1. **Actual row-function/capture contract:** document identical primary/copy arithmetic and raw bits, including zero sign, shape, scale and epilogue. Run Stress's K3 and K63 reduction-order controls as deliberate mismatches. Both exact candidates must lose eligibility when matching cannot be established; a lucky zero check is insufficient.
2. **Codec gate:** verify field constants and all15 column pairs; require one common word location across byte syndromes. Exercise every byte error/location, mixed-byte raw words, NaN/Inf observed data, signed zeros, extreme finite words and deliberately NaN-looking parity. Inspect nonfinite primary words categorically and parity only as opaque bytes.
3. **Supported physical trace:** after separate execution approval, feed codecs identical operation-level persistent/transient results from a complete singleton-support trace. A raw final-word mutation is useful only for a codec gate, not a substitute for faultable native MAC execution. Shared partial/combine controls must remain structurally rejected.
4. **Publication policy:** record located discrepancy, tentative raw repair, finite difference/fixed-profile T decision, published output and retained parity independently. Include the exact a=1,b=−minimum-subnormal,T=1 boundary and fixed test T cases solely to test decision mechanics; do not run calibration, quality or T sweeps. Retain conservative invalid→retry unless an explicit extension is separately reviewed.
5. **Costs:** measure or document actual raw-capture, combine, retained bytes, return interface, owner transfers, W-copy traffic, exact-T comparison and bounded recovery. Count complete successful recovery versus retry request and terminal DUE separately.

A competitive result requires correct original-word reconstruction for supported singleton codec cases and safe publication under the expressly chosen policy, with unchanged native matching/support evidence. Favor P/Q if the measured/implemented outer representation or return saving survives framing and controller costs. Retain numerical F4 if raw capture or the proposed T translation is infeasible. Reject both exact native-output candidates for an unmatched native interface; compare the existing contained numerical path without inventing a healthy-copy oracle.

## 10. Work receipt and read ledger

Only lightweight deterministic JavaScript field/word checks ran in the orchestration session:

- All15 column-pair determinants were nonzero.
- On raw data \((0x3f800000,0x80000000,0x00000001,0x7f7fffff)\) and its computed P/Q, **6,120** cases (six final word coordinates ×four byte slices ×255 nonzero byte masks) localized the true word and reconstructed the original full codeword.
- **30** additional mixed-word cases (six locations ×masks 0xffffffff,0x7fc00000,0x80000000,0x12345678,0x00010001) also reconstructed it.
- The two-primary \((2,3,0,0,0,0)\) control produced the explicit wrong row3 repair above. The conflicting-slice control \((1,256,0,0,0,0)\) abstained.
- The mismatched row2 control reconstructed t with zero parity; the qNaN observation reconstructed raw −0.5. These expose boundaries and capacity, not physical success rates.
- A supporting binary64 TwoSum gate check covered **484** finite FP32 pairs/row-gains and **1,936** fixed-T comparisons against an independent BigInt \(2^{-149}\)-grid oracle. Fixtures were +0,−0, +/−minimum subnormal, minimum normal, +/−1, the predecessor of1, .5 and +/−maximum finite (11 raw words); gains1–4 and fixed T in \(\{0,2^{-149},1,2^{128}\}\). Every exact pair sum and comparison agreed. The a=1,b=−minimum-subnormal,T=1 boundary retained its positive low component and classified above-T. This tests scalar comparison mechanics, not empirical threshold selection.
- Three independent research reviews agreed on the conditional singleton proof, P/Q prior art, byte-location consistency, stronger raw matching, threshold translation and unchanged R blindness.

Reproduction kernel: byte multiplication by2 is \(((b\ll1)\oplus(0x11d\text{ if }b\&128\text{ else }0))\&255\). Multiplication by4 and8 repeats this operation; apply to all four unsigned byte slices. Generate parity using §4, choose only one of its six word directions, reconstruct from P/survivors or recompute the bad parity, and compare both full parity words. The specified fixtures and counts are exhaustive for that one-byte error matrix, **not** all \(2^{32}-1\) word-error magnitudes; the pair-independence proof covers the general singleton word case.

No native FP8 codec/MAC simulator, operation-level fault campaign, GPU/large job, empirical threshold calibration, task-quality benchmark, area/energy measurement or new retry implementation ran. No LPDDR6 fault rate or full-lane coverage is inferred.

All required inputs were retrieved from main and read in full: RESEARCH_CONTEXT, all three enumerated core files, CURRENT, tonight's Explore and Stress. Additional reads were confined to CURRENT's workflow and active cell/threshold notes, plus its named QUEUE's October12 native-contract refinement. Unchanged active-note blob identities were reconciled with their previously read contents. No unlinked historical nightly report body, meeting or repository-wide scan was opened for this pass.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| Tonight's 01_explore_native_output_exact_checks.md | 209dfa9f4d4e2224f4f61e4f89ea7a92db9e8ffd |
| Tonight's 02_stress_native_output_repair_boundaries.md | c0e6a8cae665a2d966a804f2f8e1c912894a5ea3 |
| AGENT_WORKFLOW.md | 86c5bc87d58db1a2bc6a126fd1e437f909fe1b41 |
| 10_workspace/active/2026-10-10_fault_model_cell_scope.md | e13238bfd0ad9bdee66ab3dc9f2171ca882583cb |
| 10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md | 5a20848ea3391d35ee2a68120b32428d60564f4c |
| 30_experiments/QUEUE.md | 1f212fdee1092188479ce15520b2b235ba94733b |

Authorized output is only this dated Alternatives report, committed directly to main with subsequent content/commit verification. RESEARCH_CONTEXT, core, CURRENT, QUEUE, experiment classifications and scheduler settings are unchanged.
