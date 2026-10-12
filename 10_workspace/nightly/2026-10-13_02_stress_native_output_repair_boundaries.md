# PIEC Nightly Stress / Falsify — Native-output repair boundaries

- **Date:** 2026-10-13, Asia/Seoul; scheduled heartbeat 2026-10-12T17:59:43.121Z.
- **Pass:** Stress / Falsify.
- **Repository snapshot:** SeomgimJeong/PIMABFT_GPT, main at c5d660412182121f1ffbf6df26d2af46fdb75a33.
- **Target:** [tonight's Explore](2026-10-13_01_explore_native_output_exact_checks.md), especially F4 independent native row executions, lossless outer checks, and direct survivor reconstruction.
- **Status:** Analytical stress result. Candidate remains PROPOSED. No implementation, campaign, execution approval, canonical promotion, or threshold calibration.

## 1. Verdict

**No serious counterexample was found inside the complete finite numerical-value theorem.** With matching healthy native row functions, pristine independent copies, complete singleton final-coordinate ownership, finite FP32 row returns, and healthy exact controller arithmetic, F4 uniquely reconstructs a supported above-T data error. The signed 320-bit capacity and direct reconstruction withstand the finite extreme-value checks below.

The most consequential surviving risk is **native-function matching**. A concrete one-accumulator-bit example shows that mismatched healthy reduction orders can make exact checks direct a wrong correction and then certify it with zero residual. This violates Explore's explicit matching assumption; it falsifies the weaker interpretation that identical operand bytes and FP8/FP32 labels establish that assumption. It is an implementation-eligibility counterexample, not a refutation of the qualified theorem or an observed LPDDR6 defect.

A separate in-scope storage blind path remains: F4 numerical checks do not consume canonical R. One raw R bit can remain corrupted with zero F4 residual for every input. Correct numerical output in this case is not repaired storage. Explore acknowledges a separate storage-protection obligation; the permitted evidence does not supply its completed implementation.

Exact representation also does not remove intentionally accepted below-T errors, signed-zero blindness, or the need to handle nonfinite returns before numerical comparison. These are admitted boundaries, not invented failures of the finite theorem.

## 2. Evidence and scope

**Repository evidence.** [CURRENT](../CURRENT.md) and [the confirmed cell scope](../active/2026-10-10_fault_model_cell_scope.md) target raw W/R single-cell errors and MAC computation faults. Cell-only and MAC-only slices are distinct. Shared x is correct or separately protected; metadata, scales, verifier and ordinary control/addressing are healthy assumptions. One physical fault must not be relabeled as several independent faults merely because it affects several operations.

The [queue](../../30_experiments/QUEUE.md), blob 1f212fdee1092188479ce15520b2b235ba94733b, contains the October 12 refinement of EXP-20261011-02. It is **PROPOSED** and grants no execution approval. Its next reviewable Stage0/K32 pilot is integer-only, excludes native FP8 codec/decoder and empirical FP correction/threshold/quality work, and excludes storage and joint cell+MAC faults. Future artifact paths are not completed results. Existing EXP-20261008-01/02 retain their DONE status for their specified operation-level integer and exact-decoder campaigns; they do not validate native F4 matching, its finite-return codec, copy storage repair, or completed native retry.

**Analytical target.** For a G4 group, healthy primary outputs are f_i=F_P(W_i,x). Each of two independent W-copy sets is evaluated with that same F_P. Healthy exact assembly produces Z0=sum f_i and Z1=sum i*f_i. The illustrative mapping assigns four primary rows to distinct local lanes and each entire check to a different successor-PU lane. One persistent lane may damage four internal row partials of one check, but must affect at most one final coordinate within this group.

**Fault classification.** The persistent bit witnesses below concern a faultable FP32 MAC accumulator, not a permanent DRAM stuck cell. They are operation-level analytical proxies; the physical LPDDR6 MAC catalogue remains OPEN. The storage examples mutate one W or R bit after correct encoding, retain that state across reads, and assume no simultaneous MAC fault. Kernel mismatch is a deterministic implementation choice being stress-tested, not an injected selector/control fault. Shared-input or multiple-lane faults are not added to the primary model. No GPU, calibration, heavy simulation or queue execution occurred.

Literature supports only the numerical format and operation semantics cited below. All candidate-specific propagation, widths, counterexamples and outcome classifications are derivations here.

## 3. What survived falsification

Encode every finite FP32 return exactly as v=N*2^-149. With

M=(2^24-1)*2^253 < 2^277,

the augmented integer word is V=(N1,N2,N3,N4,S0,S1), with

H = [[1,1,1,1,-1,0],
     [1,2,3,4, 0,-1]].

Matching healthy evaluations give HV=0. We independently checked all 15 pairs of H columns: every determinant is nonzero. Two distinct singleton explanations would differ on at most two coordinates and therefore cannot have the same syndrome. This argument concerns numerical values, not raw zero-sign or NaN-payload identity.

If data coordinate j is bad, exact survivor reconstruction is

N_j* = S0 - sum_{i != j} N_i.

Its operands are healthy under the certified one-coordinate model. Verification against S1 and the full H relation then returns the intended native value. The damaged data magnitude is irrelevant; the algorithm does not subtract two nearly equal huge floating-point numbers. If only one check is damaged, the data remain healthy and rebuilding that check from the data is safe.

Stress cases that do **not** break this proof:

- A persistent faulty check owner damages multiple copy-row partials; their errors aggregate into one check coordinate.
- Internal check errors cancel and leave its final sum unchanged. That need not reveal every MAC event, but primary output safety is preserved.
- A physical lane owns a primary coordinate in one group and a check in its predecessor group. Persistence across groups remains compatible with per-group singleton ownership.
- Very large or very small finite faulty FP32 returns are encoded without clipping, rounding or modular wrap.
- Reset fails to heal the defective lane. Direct reconstruction in the declared healthy controller does not require it to heal.

A bounded safe rejection or terminal DUE is not demonstrated completed recovery. Unsupported ownership graphs cannot gain a guarantee from a post-repair zero residual.

### 3.1 Independent capacity audit

| Object | Maximum magnitude used | Magnitude bits at that bound | Sufficient signed bits |
|---|---:|---:|---:|
| One finite FP32 value | M | 277 | 278 |
| Sum check | 4M | 279 | 280 |
| Weighted check | 10M | 281 | 282 |
| Sum syndrome | 8M | 280 | 281 |
| Weighted syndrome | 20M | 282 | 283 |
| Direction product j*s0, j<=4 | 32M | 282 | 283 |
| Direct unweighted survivor expression | 7M | 280 | 281 |

If an implementation forms the direction-test difference s1-j*s0 rather than comparing exact products, a conservative bound is 52M<2^283, requiring signed 284-bit. This still fits signed 320-bit; it is not a width failure. Capacity alone does not verify limb carries, sign extension, encoding, buffering or publication.

The clean unit-scale E4M3 K64 bound also checks:

ceil(64*448^2*2^18 / (1-64*2^-24))
= 3,367,267,205,170 < 2^42.

Its INT64 optimization remains conditional on the stated finite operands, products, accumulation, scales and epilogue. It is not an arbitrary-fault bound. The FP8 paper specifies E4M3's maximum 448 and minimum subnormal 2^-9 while leaving arithmetic implementation separate. [Micikevicius et al., Table 1 and §4](https://arxiv.org/pdf/2209.05433v2).

As a direct-repair extreme check, choose healthy row2 t=2^-9, other rows zero, and replace its observed return by the maximum finite FP32 value. In integer units the intended value is 2^140; exact survivor subtraction returns 2^140, and both rechecks are zero. No large-minus-small cancellation survives the lossless contract.

## 4. Main boundary counterexample: profile mismatch causes accepted wrong repair

**Classification:** One persistent primary accumulator-bit proxy plus a deterministic mismatch between healthy primary and copy reduction orders. All stored W/images, x, metadata and controller are healthy. The singleton physical ownership condition still holds within this group. The violated assumption is matching F_P.

Use K=3, optionally pad to K64 with zero products. Only row2 is nonzero:

W2 = (256, 2^-5, -256)
x  = (256, 2^-4, 256).

All values are finite E4M3. Its exact products are (65536, t, -65536), t=2^-9.

A sequential round-to-nearest-even FP32 primary gives

RN32(RN32(65536+t)-65536) = 0,

because spacing at65536 is2^-7 and t is one quarter of an ulp. Healthy copy kernels that cancel the two large products first return

RN32(RN32(65536-65536)+t) = t.

Thus the primary's intended native result is f=(0,0,0,0), while the two independently computed exact checks are (t,2t). The copies are independent and pristine, but they encode a different healthy row function.

Now force raw FP32 accumulator bit 30 to one after every reset and update on the primary row2 lane. Reset zero becomes2. The exact scalar trace is

2 -> 65538 -> 65538 -> 2.

No second MAC fault is needed; the foreign check lanes remain healthy. The observed primary y2=2 and checks(t,2t) produce

s=(2-t, 4-2t)=(1.998046875, 3.99609375).

This is exactly the row2 direction. Direct survivor reconstruction returns y2*=t, and the complete recheck returns s*=(0,0). The restored value differs from the intended healthy sequential result0. It lies on the clean lattice and in the permitted range, so those tests do not disambiguate it. If final E4M3 conversion preserves subnormals, t is raw 0x01 and remains distinct from zero; no downstream task-harm magnitude is asserted.

Under Explore's illustrative unnormalized rho=max|s|:
- If the configured T is below3.99609375, correction can publish the wrong native value t.
- If T is at least3.99609375, the numerical policy accepts the observed2. That is also different from the native target0, although tolerated task impact is unmeasured.

These conditions do not select or calibrate T. The key failure is that two check functions agree with each other while disagreeing with the intended primary function. Once their clean mismatch has a row signature, exact localization and revalidation can consistently choose the wrong target.

**No-fault control.** The same K3 mismatch gives s=(-t,-2t) even without a MAC defect. If above T, it can wrongly change a healthy primary0 to t. A second independent cancellation fixture uses 31 products +448^2, then .25, then31 products -448^2, K63 padded64. Sequential FP32 reaches6,221,824 with spacing .5; ties-to-even loses .25, and the primary returns0. Cancellation-first copies return .25. Their exact row1 syndrome(-.25,-.25) passes after changing0 to .25 when T<.25. Unlike a zero-sign-only change, .25 is also an ordinary representable E4M3 value.

**Evidence versus inference.** IEEE-compliant association and dot-product organization can change a result; identical backend labels do not fix the reduction tree. [NVIDIA, Floating Point and IEEE754, §§2.2 and 3](https://docs.nvidia.com/cuda/floating-point/index.html). The two specific traces above are derived and checked with scalar FP32 rounding. They do not establish that an actual PIM command chooses either tree. Explore explicitly requires matching shapes, order, rounding and epilogues; the example rejects a weaker implementation contract, not that full requirement. Repeating mismatched kernels or resetting the same defective lane does not establish matching or heal the fault.

## 5. Shared MAC work still defeats apparent copy independence

**Classification:** Deliberately uncertified MAC graph; one physical fault, healthy stored copies and exact healthy controller. This is excluded by the candidate's complete ownership contract.

Let W=(1,0,0,0), x=1, with healthy primary y=(1,0,0,0). If an implementation computes one copy row partial for row1 and reuses it in both checks, a persistent multiplier-zero fault at its owner can produce that partial0. Both checks become0, despite healthy primary1. The syndrome is(1,1); a singleton decoder changes y1 to0 and rechecks zero. This is a wrong accepted correction. The actual fault support is {S0,S1}, whose two-error vector aliases a data-row error.

If the same faulty partial also supplies primary y1, observed data and checks are all zero and no recovery is triggered at any T>=0. The support becomes {y1,S0,S1}. The complete support certificate rejects both graphs. The queue already includes deliberate partial/recombiner-reuse controls; this is no new experiment request.

Two W images, distinct logical check labels or exact320 arithmetic cannot make shared faultable MAC work independent. Conversely, independent executions with the specified foreign owners and healthy final assembly survive this attack. No arbitrary controller/control fault is required or added.

## 6. W/R cell cases and storage repair

### 6.1 Canonical R is numerically unobserved by F4

**Classification:** In-scope one raw R bit, no MAC fault. Use Explore's illustrative W8/R32 storage profile, not an adopted project datatype.

Correctly prepare W=(1,0,0,0), two healthy W copies, x=1 and canonical R=(1,1). Mutate one sign cell of R0:

FP32 0x3f800000 (+1) -> 0xbf800000 (-1).

This is one 0->1 logical direction case for an appropriate fixed cell polarity; no measured LPDDR6 polarity mixture is assumed. Stored R is now(-1,1). F4 still returns y=(1,0,0,0), Z=(1,1) and s=(0,0), because none of its numerical-check executions reads R.

More strongly, the F4 result is unchanged by this R mutation for every x: it is an unobserved object, not merely a coefficient temporarily masked by a zero activation. No numerical retry is requested, and redoing F4 does not read or repair that bit. A separately implemented storage audit could observe it; the analysis does not assume such an audit has run.

This is **latent stored corruption with healthy output**, not numerical output SDC and not a failure of the clean-storage MAC theorem. It defeats claiming that the native F4 check by itself covers the confirmed W/R storage target. Retaining canonical R in a capacity ledger does not give it a numerical observation or a repair schedule.

### 6.2 Output restoration does not locate or heal a cell

If one primary W bit changes only that row's finite native result while both independent copies remain pristine and matching, its one-coordinate numerical propagation can be corrected by F4. The corrected y does not identify the physical W cell or rewrite it. The same corrupted value remains on reread; recurrence after a correct rewrite is a separate exposure case, not permanent stuck-cell behavior.

A bit in one extra W image can damage only its check coordinate under the separated copy layout. Numerical check repair can leave primary outputs correct while the extra image remains dirty. A stored-copy coverage claim must specify which images are targets and how restoration is observed; the MAC-only pilot's clean-storage assumption establishes neither.

A one-time W mutation followed by refreshing both copies from that already-damaged W is another integration boundary. For W1 +1->-1, all three images then compute -1, both F4 checks encode it, and residual is zero against the original target+1. The initiating event is one W cell followed by ordinary copying, not three independent cell faults. This violates Explore's explicitly pristine-copy preparation assumption. It is not grounds to restart broad identity/selector hardware work.

### 6.3 Exact checks do not override the accepted-error policy

A precise in-scope below-T example uses W1,1=2^-9, raw E4M3 0x01, x1=2^-9, other rows zero, and healthy independent references. Correct output and checks are t=2^-18. Clear the single stored W bit0 to0x00. The primary becomes0; exact checks remain(t,t), and universal integer syndrome is(-2^131,-2^131).

If the selected unnormalized T>=t, output0 is accepted, no output repair/retry occurs, and W remains damaged. This is permitted by Explore's single-T policy. It refutes an enlarged claim that exact representation makes all accepted executions restored; it does not refute supported correction above T or supply a task-quality threshold. Numerical wrong-result and stored-state outcomes must remain separate from a later tolerance evaluation.

## 7. Nonfinite values, signed zero and retry

**Nonfinite analytical control.** In a primary row with W=-.5 and x=1, healthy reset0 gives finite output-.5. With accumulator bit 30 stuck1 after reset and each update, reset becomes2, the first arithmetic result is1.5 (0x3fc00000), and forcing bit 30 produces qNaN (0x7fc00000). One persistent MAC bit creates an invalid return even with finite healthy operands.

The exact integer codec cannot represent this return. Explore's invalid->uncertain/retry disposition safely avoids numerical publication if it precedes threshold logic. A shortcut of the form “if rho>T recover; else publish” can accept NaN when no validity classification precedes it, because ordered NaN comparisons are false. This is a negative control for the implementation, not an observed code defect. Coercing the return to0 or casting it into the integer checksum is not exact recovery.

NVIDIA documents nonfinite encodings, false ordered NaN comparisons and invalid floating-to-integer conversions. [CUDA Programming Guide, §§5.5.1.3 and 5.5.3](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). Those semantics do not prove any PIM validity protocol. Repeating the same reset/row on the same persistent lane recreates the invalid result. Successful erasure recovery, alternate execution or bounded terminal failure is not demonstrated here; an invalid-path retry request is not completed recovery.

**Signed zero.** Both +0 and -0 encode as N=0, so a zero-sign-only MAC return change is invisible even at T=0. Explore explicitly excludes raw-bit completeness. Equal numerical zeros need not be interchangeable in a sign-sensitive downstream operation: 1/+0 and 1/-0 have opposite infinities. [Goldberg, Signed Zero](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html). This is a boundary of the numerical object, not a measured inference workload defect. No canonical-zero convention, raw-word checksum, or additional runtime threshold is adopted.

## 8. Consequences for the next handoff

Carry the exact F4 theorem forward with its complete assumptions. Do not weaken matching F_P to matching dtypes, widen a MAC-only result into W/R storage repair, or report zero residual as evidence that assumptions held.

The decisive missing evidence is:

1. An actual native command/arithmetic profile that makes primary and both independent check executions implement the same healthy function, including reduction, reset, rounding, scale, conversion and epilogue.
2. A complete operation-to-physical-owner ledger through row returns, final combination, retention and publication; the distinct-copy and shared-work negative controls must remain distinguishable.
3. A lossless finite-return codec/arithmetic implementation and fail-closed invalid disposition, plus actual bounded recovery traces rather than a retry flag.
4. An explicit separate W/R/copy observation and storage-restoration contract and its cost. F4 product counts alone cannot close it.

These are evidence gaps for the current candidate, not adopted feature additions, new queue jobs or immediate FP calibration prerequisites. The user-DEFERRED empirical T/quality/correction study remains deferred. No native timing, physical full-lane coverage, fault rate, quality benefit, or exact bit identity is inferred from the scalar checks.

## 9. Execution receipt and scoped read ledger

Only lightweight deterministic analytical checks ran in the orchestration session:

- All15 H column-pair determinants were nonzero.
- BigInt reproduced the clean K64 ceiling and finite-FP32 widths, including the optional direction-difference bound.
- Scalar Math.fround/DataView operations verified the K3 healthy/faulty trace, wrong survivor repair and zero recheck, plus the persistent bit 30 qNaN trace.
- A63-term scalar tie/cancellation fixture returned0 sequentially versus .25 cancellation-first.
- Exact BigInt survivor reconstruction preserved2^-9 after replacing its observed primary value with maximum finite FP32.

These checks are not a native FP8 codec, operation-level fault campaign, Monte Carlo denominator, threshold sweep, GPU result or physical simulator. No SDC frequency or quality effect is measured. Independent reviews agreed on the finite theorem, capacity, profile mismatch and storage blindness.

All repository reads used main or its pinned snapshot. Required inputs were read in full: RESEARCH_CONTEXT, the three enumerated files in 00_core, CURRENT and tonight's Explore. Additional root reads were restricted to CURRENT's workflow reference, the cell-scope note, static-threshold note and named QUEUE; the independent evidence reviewer also read the named existing campaign README and its expressly linked full synthesis. Unlinked historical nightly report bodies and proposed future run artifacts were not opened.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| Tonight's 01_explore_native_output_exact_checks.md | 209dfa9f4d4e2224f4f61e4f89ea7a92db9e8ffd |
| AGENT_WORKFLOW.md | 86c5bc87d58db1a2bc6a126fd1e437f909fe1b41 |
| 2026-10-10_fault_model_cell_scope.md | e13238bfd0ad9bdee66ab3dc9f2171ca882583cb |
| 2026-10-08_static_threshold_rangeguard_review.md | 5a20848ea3391d35ee2a68120b32428d60564f4c |
| 30_experiments/QUEUE.md | 1f212fdee1092188479ce15520b2b235ba94733b |
| Existing campaign README.md | 992d021ea4ba65873099c846c7b4903810307e68 |
| Existing FULL_RESULTS_2026-10-08.md | ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94 |

This pass writes only this dated stress report to main, followed by content readback and a commit-file check. RESEARCH_CONTEXT, 00_core, CURRENT, QUEUE,experiment statuses and scheduler settings are unchanged.
