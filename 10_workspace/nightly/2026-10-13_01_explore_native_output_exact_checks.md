# PIEC Explore — exact checks of native FP8 row outputs

- **Date:** 2026-10-13, Asia/Seoul (heartbeat: 2026-10-12T15:55:41.298Z).
- **Pass:** Explore.
- **Source of truth:** `SeomgimJeong/PIMABFT_GPT`, main, observed head `0986bb0082688b6935cf4c05422f888e06e1c635`.
- **Primary question:** Can independently computed row-factored checks exactly verify and directly reconstruct the intended native FP8/FP32 output, and what lossless representation and trust boundary are required?
- **Disposition:** Analytical development of a PROPOSED candidate. No adoption, implementation, execution approval, or promotion to CONFIRMED.

## 1. Finding and priority

**Finding — new conditional derivation.** Row-factored F4 checks can form an exact code over the *rounded outputs of a specified healthy native row kernel*. This requires two independent sets of check-row executions, matching healthy native arithmetic, and an exact outer combination that retains the small terms through verification and repair. Merely computing stored weight checks \(R=CW\) on a native FP accumulator does not generally produce \(C\) times the native data results. Merely returning a rounded checksum scalar does not preserve the information needed for exact reconstruction.

A bounded, finite, unit-scale E4M3/FP32 profile admits clean checks packed into INT64. That clean bound does **not** cover arbitrary faulty FP32 values. For the four-row, two-check candidate, a separately derived signed 320-bit fixed-point object is sufficient for the complete checks and syndromes of **all finite FP32 row returns**, including extreme or off-grid faulty values. Nonfinite returns, native execution matching, signed-zero bit identity, and physical implementation remain OPEN.

**Repository-backed priority.** [CURRENT](../CURRENT.md) asks which group/code/mapping can correct supported W/R single-cell and realistic MAC cases, with unsupported cases sent to retry. Its FP8 format, check precision, group, physical fault footprint, and recovery implementation remain undecided. The October 12 refinement of [EXP-20261011-02](../../30_experiments/QUEUE.md) adds F4 independent row copies and direct survivor reconstruction, but explicitly excludes a native FP8 codec/decoder and deferred empirical FP validation from its proposed integer pilot. Thus its integer success would leave this native arithmetic question unanswered.

**Priority inference.** F4 is attractive as a way to avoid wide checksum multiplicands, but that advantage is irrelevant if its clean native results do not constitute the intended codeword, or if the retained checks lose values during correction. Specifying the checked object and a lossless return contract is the most consequential unresolved question for that current candidate. This is an analytical research selection, not a change to CURRENT's priorities, a queue-status change, or execution approval.

The initial W/R raw-bit scope, healthy/separately protected shared \(x\), initial metadata/scale/verifier boundary, and one generous preselected metadata \(T\) are preserved. Cell repair remains a separate obligation. No selector/address/control fault catalogue is added; RowHammer remains excluded. No threshold selection, quality study, native FP campaign, or new simulator work was run.

Throughout this report:

- **Repository fact** means a statement in an authorized source at the observed main state.
- **Literature fact** means a statement supported by a linked primary source.
- **Derivation / inference** means the analysis here under stated assumptions.
- **PROPOSED** identifies a new or extended design obligation. It is not a confirmed project decision.

## 2. Define the native result before defining its checks

For a four-row group, write the intended healthy result as

\[
f_i=F_{\mathcal P}(W_i,x),\qquad i=1,\ldots,4.
\]

Here \(\mathcal P\) is an execution profile: operand bytes and scales, kernel/call shape, product precision, accumulator precision, order and reduction tree, reset, rounding, final conversion, and epilogue. The target of MAC correction is this healthy native result, not an independently computed exact real dot product.

**Literature fact.** IEEE-compliant dot products can differ when their association or use of FMA differs. FMA rounds once where separate multiplication and addition may round twice. Therefore an identical backend label is insufficient to specify identical numerical behavior. [NVIDIA, *Floating Point and IEEE 754*, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html).

**PROPOSED matching contract.** Every healthy primary and check-copy evaluation of row \(i\) must implement the same \(F_{\mathcal P}\). Freeze the command/kernel shape, padding, tile geometry, partial accumulation and merge tree, accumulator initialization, rounding mode, scales, output conversion, and epilogue. If stochastic rounding is present, its per-row random-state contract must also match. A primary M4 call versus four check M1 calls is not automatically equivalent. Reusing one identical row microkernel at all three sites is a sufficient design condition; whether the PIM interface supports it is OPEN.

### 2.1 Why an exact weight encoding does not settle native checking

The real-number identity is

\[
R=CW,\quad Rx=C(Wx).
\]

It does not imply

\[
F_{\mathcal P}(R_t,x)=\sum_i C_{ti}F_{\mathcal P}(W_i,x).
\]

This gap persists even when every stored \(R\) coefficient is exact and representable. A wide stored coefficient solves coefficient truncation; it does not make floating-point evaluation linear.

**New analytic witness, not a native simulation.** Use \(K=9\), or pad the following with zeros to \(K=64\). Let \(x_k=256\) for \(k=1,\ldots,8\), and \(x_9=2^{-9}\). Let row 1 have weights 256 at the first eight positions and zero at position 9. Let row 2 have only \(W_{2,9}=2^{-9}\); rows 3 and 4 are zero. Under sequential correctly rounded FP32 accumulation:

\[
f_1=8\cdot256^2=2^{19},\quad f_2=2^{-18},\quad f_3=f_4=0.
\]

For \(C_0=(1,1,1,1)\), \(C_1=(1,2,3,4)\), the canonical coefficients at position 9 are \(2^{-9}\) and \(2^{-8}\); all coefficients in this witness fit the finite E4M3 format exactly. Nevertheless the native encoded dots return

\[
\widehat z_0=\operatorname{RN}_{32}(2^{19}+2^{-18})=2^{19},
\quad
\widehat z_1=\operatorname{RN}_{32}(2^{19}+2^{-17})=2^{19},
\]

because FP32 spacing at \(2^{19}\) is \(2^{-4}\). Exact checks of the returned native data instead retain \(2^{-18}\) and \(2^{-17}\). An exact singleton decoder treating \(\widehat z\) as those checks sees \(s=(2^{-18},2^{-17})\), apparently a row-2 error, although the computation is healthy.

This witness is not evidence that the project's generous-\(T\) acceptance policy necessarily alarms: the healthy residual may lie below \(T\). It disproves an unconditional *exact codeword* interpretation of native encoded-dot checks and explains why integer \(T=0\) results cannot be imported into native FP correction.

### 2.2 Independent row-factor checks change the checked object

**Repository fact.** The queue's F4 candidate keeps primary W and canonical R, adds two pristine W copies, and performs four separate copy-row dots per check, with no primary-output or cross-check partial reuse.

**Conditional derivation.** For independent check executions define

\[
a_i^{(0)}=F_{\mathcal P}(W_i^{(0)},x),\qquad
a_i^{(1)}=F_{\mathcal P}(W_i^{(1)},x).
\]

When those executions and copies are healthy, \(a_i^{(0)}=a_i^{(1)}=f_i\). Retain the exact outer sums

\[
Z_0=\sum_i a_i^{(0)},\qquad Z_1=\sum_i i\,a_i^{(1)}.
\]

These checks encode the native rounded outputs themselves. They do not compute a different higher-accuracy primary result. Canonical \(R=CW\) still serves the separate stored-W/R protection question; F4's \(Z=Cf\) and canonical runtime \(Rx\) are different objects.

Two exclusions are necessary:

1. Forming checks from observed primary \(y\) is circular: a faulty data result can be incorporated into both checks and remain a codeword.
2. Computing a row copy once and sharing it across both checks couples their faults. One faulty shared row partial can change both checks in the direction of a data error and induce a wrong repair.

Neither exclusion requires adding arbitrary control faults. Both concern the proposed MAC execution graph.

## 3. A checksum must retain information through recovery

In the witness above, even independently computing the rows is insufficient if their outer sums are rounded to one FP32 value:

\[
\operatorname{RN}_{32}(f_1+f_2)-f_1=0\ne f_2.
\]

Direct reconstruction has avoided the faulty value, yet still loses the healthy small output because the checksum already discarded it. At this magnitude FP64 retains this particular witness, but FP64 cannot represent the exact sum of every pair of finite FP32 values across their full exponent range. For example \(1+2^{-149}\) is rounded to 1 in FP64.

**Literature facts and limits.** Rump–Ogita–Oishi's TwoSum retains a rounded sum and its exact residual, and their lattice-closure result supplies a useful grid argument. The paper's final rounded scalar is not itself a lossless sum. [*Accurate Floating-Point Summation Part I*, §2, Algorithm 2.1, eqs. (2.5), (2.15)](https://ogilab.w.waseda.jp/ogita/math/doc/2008_RuOgOi_01.pdf). Neal's superaccumulators preserve sums using fixed-point chunks and carry propagation before a final floating-point rounding; this supports the representation approach, not the PIM cost or the width derived below. [*Fast Exact Summation Using Small and Large Superaccumulators*, 2015, §§“Methods” and “Small superaccumulators”](https://arxiv.org/pdf/1505.05571).

Reproducibility alone is a weaker requirement. ReproBLAS's bounded bin selection omits lower-exponent slices and comes with error bounds; its small reproducible result is not proof of universal lossless retention. [Ahrens–Nguyen–Demmel, UCB/EECS-2015-229, §1 and §4](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2015/Archive/EECS-2015-229.pdf).

**PROPOSED invariant.** Keep an exact checksum object through combination, storage, syndrome formation, survivor subtraction, and final consistency checking. An expansion may be used only with a capacity proof and no discarded residual. A “five-word” label is insufficient: specify word type, represented quantum, carry rules, maximum intermediate magnitude, and exceptional-value behavior. The five words below are **64-bit integer limbs**, not five FP32 or FP8 scalars.

## 4. Two representation contracts, with different guarantees

### 4.1 Compact clean-profile contract — conditional INT64

**Literature fact.** The finite E4M3 encoding specified by Micikevicius et al. has maximum magnitude 448 and minimum subnormal \(2^{-9}\). The interchange format does not select the arithmetic implementation or rounding mode. [*FP8 Formats for Deep Learning*, 2022, Table 1 and §§2–3](https://arxiv.org/pdf/2209.05433v2).

**PROPOSED analytical profile:** finite operands in that E4M3 format; unit scales; \(\alpha=1,\beta=0\); no bias/nonlinear epilogue; full-precision products into sequential round-to-nearest-even FP32 accumulation; zero reset; final FP32 returns. This is a worked profile, not a selection of the project's eventual FP8 format or kernel.

Every input lies on \(2^{-9}\mathbb Z\). Products have at most eight significand bits, are exact in FP32, and lie on \(2^{-18}\mathbb Z\). Correctly rounded addition preserves this lattice: below the point at which FP32 spacing reaches the lattice quantum, these lattice points are exactly representable; above it, the spacing is an integer multiple of the quantum. This is also a specialization of Rump–Ogita–Oishi eq. (2.15). Hence every clean returned row satisfies

\[
Y_i=2^{18}f_i\in\mathbb Z.
\]

Lattice closure does not imply that the row equals the exact real dot product; FP32 can discard several lattice units at large magnitudes.

For \(u=2^{-24}\), a conservative sequential accumulation bound is

\[
|f_i|\le B_K=\frac{K448^2}{1-Ku},\qquad Ku<1.
\]

Expanding the rounding factors bounds their product by \(1/(1-Ku)\); this accommodates rounding that increases the result's magnitude. Using only \(K448^2\) as an absolute bound would miss that possibility. At \(K=64\):

\[
|Y_i|\le
\left\lceil\frac{64\cdot448^2\cdot2^{18}}{1-64\cdot2^{-24}}\right\rceil
=3{,}367{,}267{,}205{,}170<2^{42}.
\]

For the clean integer checks

\[
S_0=\sum_i Y_i,\qquad S_1=\sum_i iY_i,
\]

\(|S_0|<2^{44}\) and \(|S_1|<2^{45}\); INT64 is ample. Bounded primary/check observations also leave ample INT64 syndrome capacity. At \(K=128\), the corresponding conservative widths increase by one magnitude bit, still fitting INT64.

The integer encoder must preserve the exact FP32 value. Unchecked floating multiplication and a narrowing conversion are not its specification. General scales, wider outputs, a different product path, or a different epilogue require a fresh lattice/range proof. Shared power-of-two scales may permit normalization, subject to underflow/overflow behavior; heterogeneous scales can require a much finer common lattice.

**Critical limitation.** These are bounds on *healthy configured arithmetic*, not on arbitrary faulty returns. A lane fault can produce a finite off-grid value, an enormous value, NaN, or infinity. Never round, clip, center-lift, or truncate those values into this compact representation and then claim arbitrary-error correction.

### 4.2 Universal finite-FP32 contract — signed 320-bit objects

**New derivation.** Every finite FP32 numerical value is an integer multiple of its minimum subnormal:

\[
v=N\,2^{-149},\qquad
|N|\le M=(2^{24}-1)2^{253}<2^{277}.
\]

Represent each finite primary or copy-row return by this exact \(N\). These definitions describe exact decoding of the raw FP32 value, not a floating-point multiplication by \(2^{149}\), which can overflow. Form exact integer checks \(S_0=\sum_i A_i^{(0)}\), \(S_1=\sum_i iA_i^{(1)}\), even when the copy-row returns are faulty. They need not fit FP32.

| Quantity | Maximum absolute magnitude | Sufficient signed width |
|---|---:|---:|
| One finite FP32 return \(N\) | \(M<2^{277}\) | 278 bits |
| Four-row check \(S_0\) | \(4M<2^{279}\) | 280 bits |
| Weighted check \(S_1\) | \(10M<2^{281}\) | 282 bits |
| Sum syndrome | \(8M<2^{280}\) | 281 bits |
| Weighted syndrome | \(20M<2^{282}\) | 283 bits |

The syndrome bounds include faulty data and faulty check-copy terms at the full finite-FP32 limit. They presume that wide checks are formed and retained by the healthy exact assembler. Arbitrary corruption of an already assembled 320-bit word is not covered by this finite-row-return capacity proof; pre-interface wide returns need checked object bounds, checked arithmetic, and an invalid-object path rather than wrap or silent truncation. A candidate direct survivor subtraction has magnitude at most \(7M\) for an unweighted reconstruction, also fitting the same allocation. Products such as \(i\,s_0\), \(i\le4\), used for exact direction testing remain below \(2^{282}\).

Thus a signed **320-bit object, five 64-bit limbs**, suffices for this specific group and coefficient matrix, including exact combine, syndrome, direction tests, and survivor subtraction. It needs 40 payload bytes per check, 80 bytes for two checks per group. Carry propagation and sign handling are part of the trusted arithmetic implementation; no modulo wrap is allowed. A different group, coefficient set, or returned format requires recomputing the capacity bound.

The compact and universal encodings agree by

\[
N=Y\,2^{131}.
\]

**PROPOSED architecture choices.** Always using the universal finite representation has the clearest finite-error contract. A compact fast path may be used only if exact representability and every intermediate bound are checked, with exact normalization to the wide representation when required. Representation dispatch changes storage/arithmetic, not the acceptance tolerance. Its tags and dispatch logic add an implementation obligation; they are not assumed hardware capabilities.

This 320-bit result is a capacity proof, not an implemented codec, decoder, SIMD primitive, or PIM command. Five integer words do not mean that the checksum fits one native FP32 word, nor that a five-term floating expansion is automatically equivalent.

### 4.3 Exceptional words and raw bit identity

Nonfinite FP32 values have no finite integer \(N\). Under the proposed finite clean profile they cannot be healthy output values, but a MAC fault can create them. The conservative path is to mark the affected object invalid and use the existing uncertain/retry disposition; invalid values must not be coerced into zero or a fabricated numerical syndrome. A single invalid copy partial invalidates its owning check coordinate. A one-coordinate erasure recovery extension may be possible under the same ownership certificate, but its publication rules remain a separate PROPOSED obligation, not a guarantee established here.

Both integer encodings map \(+0\) and \(-0\) to zero. Therefore the proof below is **exact numerical-value recovery**, not detection of every raw-bit change. A zero-sign-only primary corruption remains numerically invisible. Retaining a healthy copy's original FP32 word preserves its sign when a row has already been identified for repair; it does not identify a zero-sign-only error.

A canonical \(+0\) output convention or a separate full-word comparison could address this, but neither is adopted. A checksum of raw UINT32 payloads would define a different protocol and would not automatically preserve the meaning of the project's numerical \(T\). NaN payload preservation is also outside this numerical code.

## 5. Complete ownership and exact recovery

### 5.1 Physical ownership is transitive

**Repository fact.** The queue's illustrative F4 schedule uses two four-lane PUs, with each primary group on its own PU. Its four primary rows use distinct lanes; all four check-0 copy rows use successor-PU L0, and all four check-1 copy rows use successor-PU L1. Combination is in healthy exact controller arithmetic.

For each group, the required final support is:

| Faulty physical owner for this group | Potentially affected final coordinate |
|---|---|
| Primary PU Li, \(i=0,\ldots,3\) | \(y_{i+1}\) |
| Successor PU L0 | \(S_0\) |
| Successor PU L1 | \(S_1\) |
| Other successor lanes | None |

A lane may own a primary coordinate in one group and a check in the predecessor group, but it still affects at most one final coordinate **within each group**. All products, accumulator resets/updates, row partials, conversions, returns, and final writes must conform to this support. Persistence across four copy-row dots can cause four internal errors; their exact aggregation remains one check-coordinate error.

The healthy controller boundary must cover input decoding, wide assembly, retained buffers, syndrome, direct reconstruction, and publication. Correct metadata/verifier assumptions do not automatically prove that the actual shared combine hardware is healthy or outside the faulted lane. If an exposed MAC lane is reused for two final combines, the certificate must include those effects.

The queue's shared-recombiner negative control already gives a zero-syndrome escape when one L0 operation path feeds \(y_1\), \(S_0\), and \(S_1\). Its support \(\{y_1,S_0,S_1\}\) violates the singleton contract. A post-repair zero syndrome cannot rescue an invalid ownership graph.

### 5.2 Conditional single-coordinate proof

Let the augmented exact numerical word be

\[
V=(N_1,N_2,N_3,N_4,S_0,S_1)^T,\qquad
H=\begin{bmatrix}
1&1&1&1&-1&0\\
1&2&3&4&0&-1
\end{bmatrix}.
\]

Healthy matching evaluations give \(HV=0\). Its six columns have distinct directions; every pair is linearly independent over the rationals. Two different one-coordinate explanations of an observed word would differ on at most two coordinates, contradicting that independence. Thus a supported single-coordinate numerical error has a unique explanation:

- Primary row \(j\): \(s=(\delta,j\delta)\).
- Check 0: \(s=(-\delta,0)\).
- Check 1: \(s=(0,-\delta)\).

Use exact integer relations such as \(s_1=j\,s_0\), not rounded ratios. The value of \(\delta\) need not be small, provided all returned row words are finite and the complete support certificate holds.

This is an analytical theorem under one confined physical lane and healthy surrounding state. It is not evidence that actual LPDDR6-PIM faults have this footprint. Two faulty lanes, shared faulty \(x\), corrupted copies/storage, or an uncontained combine can make an apparently valid explanation wrong. Whole-code revalidation is necessary, but it cannot by itself prove the assumptions.

A faulty check owner can have internal errors that cancel in its final aggregate. In that case \(s=0\) and the primary outputs are healthy. The guarantee is output safety under the model, not detection of every internal MAC event.

### 5.3 Direct survivor reconstruction

After qualifying a primary error at \(j\), reconstruct

\[
N_j^\star=S_0-\sum_{i\ne j}N_i.
\]

All terms used here are healthy under the one-coordinate model; the corrupted primary value is not subtracted from an estimated huge error. Independently verify

\[
S_1=jN_j^\star+\sum_{i\ne j}iN_i
\]

and the full \(HV^\star=0\) relation. Require exact representability as a configured healthy FP32 result before publication. For a check-only error, leave primary outputs intact and rebuild that check exactly from the data, then verify the full augmented word.

If raw copy-row words are retained, either healthy row copy can supply the original FP32 word after data-row localization; the exact survivor relation independently verifies its numerical value. This can preserve the zero sign of a localized repair, without resolving the invisible zero-sign-only case.

The faulty lane remains faulty through recovery. This algebraic reconstruction uses the declared healthy controller, not an assumption that accumulator reset heals a persistent lane fault. Retry dispatch, bounded repeated failure, and terminal failure are still implementation questions.

### 5.4 Preserve the single-\(T\) policy

**Repository fact.** The runtime direction remains one generous preselected metadata acceptance threshold, checksum correction above it, and retry when correction is uncertain. The queue's \(T=0\) is an integer reference only.

For a concrete unnormalized illustrative norm,

\[
\rho(s)=2^{-149}\max(|s_0|,|s_1|)
\]

in the universal representation. A configured normalization may instead divide by fixed checksum-row scales. Its units must match the selected metadata profile. Conceptually compare exact integer magnitudes against the static \(T\) in the same units, avoiding an overflow or lossy conversion of the syndrome to FP32.

When \(\rho(s)\le T\), the existing acceptance rule can retain a nonzero numerical error. This report does not claim exact original-value restoration for all accepted executions. When \(\rho(s)>T\), the conditional unique-error proof supports direct correction; unsupported or invalid explanations go to uncertain/retry. Exact checks remove one source of clean residual only under matching executions; they do not establish a safe \(T\), downstream task tolerance, profile granularity, or an error budget.

The compact-profile range and finite-word checks are representability obligations, not a proposed second numerical/task threshold. No \(T\) value, mandatory dual threshold, statistical runtime threshold, or representative-value replacement is introduced.

## 6. Charge the native-width benefit and its costs separately

**Repository fact.** The proposed integer pilot counts \(12K\) row products for its native-wide N16 path, \(16K\) for its contained P8 path, \(24K\) for F4, and \(16K\) for D2 before any selective recovery. These are distinct software arithmetic contracts; their counts are not measured native FP8 latency. D2 also proposes a different publication policy and is not an adopted replacement for checksum/\(T\).

**F4 inference.** For eight primary outputs, F4 executes eight primary row dots plus sixteen independent copy-row dots: \(24K\) native-width products. It avoids wide R multiplicands on the check MAC path by spending three row evaluations and three W images. All resets, input delivery, returns, combine, and recovery work remain to be charged.

| Eight-output storage profile | Primary W and canonical R | Two additional W images | Total payload |
|---|---:|---:|---:|
| Queue's W8/R16 integer profile | \(16K\) bytes | \(16K\) bytes | \(32K\) bytes |
| Analytical W8/R32 FP profile | \(24K\) bytes | \(16K\) bytes | \(40K\) bytes |

For one G4 group the FP ledger is 12 bytes per column before the copies, 20 with them. In the finite unit-scale worked profile, canonical R coefficients also fit FP32 exactly: their \(2^{-9}\)-scaled weighted magnitude is at most \(10\cdot448\cdot512<2^{22}\). This proves a coefficient capacity, not native \(R\times x\) support or exact runtime check matching. Removing canonical R would require a separate storage-protection redesign; no such saving is assumed.

The result interface matters as much as the checksum's retained size:

| Assembly location / representation | Check bytes crossing that interface | Primary bytes | Total |
|---|---:|---:|---:|
| Host receives sixteen raw FP32 copy rows, then exact assembly | 64 | 32 | 96 |
| Healthy exact pre-interface assembly, four INT64 checks | 32 | 32 | 64 |
| Healthy exact pre-interface assembly, four 320-bit checks | 160 | 32 | 192 |

These are payload examples per eight-output tile; framing, tags, alignment, and recovery traffic are extra. Host-wide assembly still transfers only the raw 64-byte check rows, then retains 160 bytes of wide check objects. Wide retained checks do not require wide transfer if assembly happens after that interface. Conversely, quoting a 32-byte compact check return does not erase the 64-byte transfer already paid when the host receives raw partials.

If all raw check rows are retained alongside the assembled objects and primary results, payload retention is 128 bytes for compact checks or 256 for universal checks. Retention can be staged or released only with an explicit recovery/provenance contract; the queue's proposed pilot retains partials. An on-PU exact assembler can reduce some transfer only when its arithmetic and placement satisfy the healthy-combine boundary.

No hardware cycle, bandwidth, area, or energy advantage follows from these counts. Copy loading/refresh/audit, input delivery to foreign owners, native dispatch minimum size, matching kernel geometry, multiword carry arithmetic, return serialization, checkpointing, and amortization are OPEN. Published exact-sum CPU timings do not establish any of them.

## 7. Assumptions, risks, and what would change the decision

| Obligation | Current analytical assumption | Unresolved risk / decision consequence |
|---|---|---|
| Native function | Healthy primary and copies use the same frozen \(F_{\mathcal P}\) | Different call shape/reduction/epilogue can create clean residuals. Reject an exact-code claim until matching is demonstrated. |
| Clean FP profile | Finite, unit-scale E4M3 inputs; full products; stated FP32 accumulation | Format, scaling, flush behavior, and real PIM accumulator remain unselected. INT64 packing is conditional. |
| Fault return | Universal theorem covers every finite FP32 returned row | NaN/Inf and output formats other than FP32 need explicit protocols and capacity proofs. |
| Complete lane support | One fixed physical faulty lane affects at most one final coordinate per group | Shared partials/combines and final writes can violate the proof even when logical row labels look independent. |
| Exact controller | Combine, conversions, buffers, verifier, repair, publication healthy | This is a boundary assumption, not measured implementation evidence or an automatic consequence of healthy metadata. |
| Inputs | Shared x is correct/separately protected | Coherent input corruption may preserve both independent row-copy checks. Input protection remains OPEN. |
| Independent copies | Two pristine W images are healthy throughout MAC-only evaluation | Canonical W/R protection does not automatically locate or repair a bit in an extra copy. A storage fault can look like a check error and persist after output recovery. |
| Output identity | Exact finite numerical values | Signed-zero-only errors are invisible. No raw-bit completeness or NaN-payload claim. |
| Runtime \(T\) | One static metadata tolerance with existing acceptance/correction/retry policy | Exact outer checking does not calibrate harmful accepted error, quality, or profile shift. Empirical work remains DEFERRED. |
| Recovery persistence | Fault survives resets/retries; controller reconstruction avoids it | Real retry dispatch and terminal failure remain OPEN. Numeric output repair is not stored-state repair. |
| Cost | Three row evaluations and charged W copies/check objects | F4 may be too costly compared with a contained wide-R implementation or separately reviewed replay policy. |

A single W/R raw-bit model and a single MAC lane model are distinct evaluation slices. This analysis does not prove joint cell+MAC coverage, extra-copy repair, recurrent-cell repair, or unchanged canonical W/R storage correctness after successful native output correction. Extra copies must not be described as independently pristine merely because they were reloaded from the same already-corrupted W.

The exact native-output contract also does not improve the underlying healthy computation's approximation to ideal real arithmetic. Downstream task quality and accepted error remain the deferred numerical questions in [OPEN_QUESTIONS](../../00_core/OPEN_QUESTIONS.md).

### Decision recommendation — PROPOSED, no implementation authorization

Carry F4 forward only as a conditional native-width candidate, with **native-function matching**, **lossless exact check objects**, and **complete ownership** as three inseparable obligations. Use the universal finite-FP32 representation as the analytical safety envelope; treat INT64 packing as a bounded optimization. The integer pilot can still test its declared operation/support/recovery contract, but cannot close these native FP obligations.

The next decision-relevant evidence, after the appropriate separate approval, would be:

1. A documented native arithmetic/dispatch profile showing identical healthy row functions at all three execution sites, including scale and epilogue behavior.
2. A lossless finite-return/check/repair specification with independent capacity validation and explicit nonfinite/zero-sign dispositions.
3. A complete operation-to-owner certificate including final combination, conversion, retention, and publication, plus a measured copy/return/combine cost ledger.

If the native interface cannot implement matching independent row executions, F4 loses its exact-code justification. If exact retained objects or W-copy traffic dominate cost, prefer continued comparison with a contained wide path; do not silently narrow the fault envelope to make a compact check look competitive. If only bounded numerical checking is available, retain the existing tolerance/retry direction and leave its FP guarantees pending deferred validation.

These are research gates, not queued or executed jobs in this pass. No queue, CURRENT, context, core, design, or experiment implementation file was modified.

## 8. Work performed and evidence limits

This pass reviewed the required main context/core/handoff and the authorized linked source set, examined primary numerical literature, and obtained independent mathematical and architecture reviews. It performed only lightweight scalar BigInt arithmetic checks in the orchestration session:

- Verified the rational \(K=64\) clean bound and the magnitude/signed-bit capacities above.
- Checked the witness's exact scaled sum: \(2^{37}+1=137{,}438{,}953{,}473\), while its rounded-check counterpart is \(2^{37}=137{,}438{,}953{,}472\). Exact survivor subtraction yields one \(2^{-18}\) unit; rounded-check subtraction yields zero.
- Checked the universal finite-FP32 magnitude exponents and five-limb capacity.

The witness's FP32 rounding is derived from known representable spacings; no native FP8 codec/decoder, floating-point operation simulator, fault campaign, threshold calibration, correction-quality benchmark, GPU job, or hardware experiment was implemented or run. The figures are mathematical bounds and payload counts, not empirical performance or fault-rate results. Existing completed integer evidence retains its original model-specific status.

The principal result is a narrower conditional guarantee: **independent matching native row copies plus exact outer checks can reconstruct a finite native numerical output after a supported above-\(T\) error; native encoded-dot checks or rounded outer checks alone do not establish that guarantee.**

## 9. Scoped read ledger

All repository retrievals used main. The required context, all three files in the specifically listed 00_core directory, and CURRENT were read first. Subsequent retrieval was restricted to CURRENT's named source set, its workflow/audit references, and the expressly authorized full synthesis linked by the existing experiment README. No relevant meeting was linked.

The two older synthesis reports and audit retain the same blob identities as the prior fully read sources in this conversation. For QUEUE, the previously fully read 96,523-character prefix was verified unchanged by its Git blob identity (`204c9d68923397e0a63c48390a14e7cef34d9077`, 96,636 UTF-8 bytes); the new October 12 refinement was read in full. Its linked October 12 report bodies were not opened. This uses the authorized queue's actual refinement as evidence without a recursive repository rescan.

The observed main head remained `0986bb0082688b6935cf4c05422f888e06e1c635` at the report preflight. The table records the read source blob identities; links point to that source snapshot for review.

| Source file | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/CURRENT.md) | `be901d91d4d5996f99a96d21bcd1f073d000be5b` |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/AGENT_WORKFLOW.md) | `86c5bc87d58db1a2bc6a126fd1e437f909fe1b41` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/30_experiments/QUEUE.md) | `1f212fdee1092188479ce15520b2b235ba94733b` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/0986bb0082688b6935cf4c05422f888e06e1c635/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |

Only this dated Explore report is the authorized write output of the pass. Source classifications and experiment statuses remain unchanged.
