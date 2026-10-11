# PIEC Nightly Stress / Falsify — Wide checksum reconstruction and lane containment

- **Date:** 2026-10-12, Asia/Seoul; pass 02 Stress / Falsify.
- **Status:** EXPLORATORY. No new mechanism or proposal is promoted to CONFIRMED.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read snapshot:** [5e4626251c6783e2c64e9f21aaea56e78ad41375](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/5e4626251c6783e2c64e9f21aaea56e78ad41375).
- **Target:** [tonight's Explore report](2026-10-12_01_explore_wide_checksum_lane_containment.md), blob 85e76a20402bef859ac559365a0fc6e635a32d6d.
- **Execution:** permitted repository reads, primary-source verification, independent algebra review and isolated deterministic arithmetic checks. No queued campaign, native fault simulation, FP decoder sweep, threshold calibration, quality experiment or hardware measurement.

## 1. Verdict

**The complete exact recovery certificate survives.** I found no serious counterexample when the entire numerical dependency graph is correctly included, the fault stays in one declared domain, the intended augmented word satisfies Hu=0, and syndrome/repair arithmetic is exact.

The strongest surviving implementation risk is **wide-checksum reconstruction reusing a faulty data accumulator**. Separate checksum dot and plane owners do not establish separate final fault domains. One persistent MAC accumulator bit can then change a data output and both checks coherently, producing a wrong all-zero word with zero syndrome and no retry trigger. The complete certificate rejects that graph; a ledger stopping at the plane dots would falsely certify it.

A second limitation is numerical: **binary64 is not automatically exact for arbitrary faulty FP32 returns**. A huge finite result can lose its small intended value during syndrome subtraction, while a tiny finite fault can disappear in a binary64 projection. Explore's healthy digit/chunk bounds remain correct, but cannot establish recovery or detection for those faulty values.

These are conditional implementation controls, not demonstrated LPDDR6 defects or failures of an existing PIEC implementation. Explore explicitly lists both complete ownership and faulty-value bounds as unresolved. This pass supplies concrete ways to test those requirements instead of declaring its qualified theorem false.

**Current scope:** one raw stored W/R cell or a separate MAC-only fault. Shared x, metadata, verifier and normal addressing/control remain healthy. No selector, arbitrary controller failure, shared-input mutation, two-lane initiation or cell+MAC overlap is used. The shared-reconstruction witness applies only when reconstruction actually reuses the faultable MAC arithmetic; an independently healthy controller recombiner excludes it. Stopped selector work and deferred broad integrity mechanisms stay stopped/deferred.

## 2. Candidate and evidence limits

Explore recommends a certificate on the **final augmented-coordinate support** of each physical fault domain. For G4/r2, six final coordinates must have at most singleton support per lane per group. Proposed cross-PU R4 and local G2 mappings can meet that structure. Every plane, partial accumulator, reconstruction and final numerical result must preserve it.

Its FP8 comparator represents N=512R in six radix-16 digits, performs FP8-representable digit products, and optionally uses four-term FP32 chunks followed by FP64 reduction/reconstruction. This is a representation and healthy-arithmetic construction, not a selected native instruction path or proved FP output correction.

[QUEUE.md](../../30_experiments/QUEUE.md), blob 204c9d68923397e0a63c48390a14e7cef34d9077, marks EXP-20261011-01 and -02 **PROPOSED, not approved, implemented or executed**. The -02 specification keeps combine/verifier arithmetic independently healthy and explicitly leaves remote dispatch, wide operand capability and physical commands OPEN. Its future output paths are not completed evidence.

The [completed October 8 full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) remains valid within its integer/field models. Its independent exact-wide checksum oracle and requested retries do not demonstrate faultable checksum reconstruction, actual recovery or native FP8 safety. No old campaign was rerun.

The unchanged October 10 CURRENT disposition overrides old priorities: MAC work is retained for revision; broad source guards are narrowed/deferred; selector/consumer-binding EXP-20261010-01 is stopped in current scope. No queue status or canonical file is changed here.

## 3. Proofs and representation results that survived

### Exact support certificate

For unrestricted coordinate errors on supports F_l and F_h, E_l-E_h is precisely the vector subspace on their union. Therefore
\[
\ker H\cap(E_l-E_h)=\{0\}
\]
is equivalent to full column rank of H restricted to F_l union F_h. It guarantees recovery of the **word**; lane identity need not be unique. Within-lane full rank alone gives detection, not unknown-lane correction.

For the stated G4/r2 H, every two columns are independent. Any lane covering two coordinates either admits an undetectable error or competes ambiguously with another nonempty support. With all six coordinates computed by faultable lanes, universal arbitrary-amplitude one-pass recovery requires singleton supports.

For m+r coordinates partitioned across four local lanes, the two largest supports contain at least half the coordinates. The pair-union certificate implies r >= (m+r)/2, hence r>=m. This lower bound survives **for that problem**. It does not govern known erasures, restricted correlated modes, extra trusted expected results or temporal observations.

The optional r4 moment H was independently checked in this pass: all **70** four-column minors were nonzero, with absolute values 1–144. Its exact comparator survives. None of this selects four checks or establishes FP conditioning/hardware cost.

Cross-group reuse also survives mathematically: one persistent lane can affect y1 in one group and z0 in another when each group's complete support is singleton. Correlation of amplitudes across groups does not invalidate separate exact recovery.

### Six-digit representation and healthy arithmetic

Equation (4)'s lower digits 0..15 and signed top digit -8..7 are E4M3-representable. The six-nibble reconstruction was checked at N=-2,293,760, -1, 0, 1 and +2,293,760; all reconstructed exactly. No complete FP8 codec test was run.

The optional four-term chunk bound is correct:
\[
4\cdot15\cdot448\cdot512=13,762,560<2^{24}.
\]
Under full FP32 products/sums, preserved subnormals and **finite unit-scale E4M3 x as well as W**, the clean digit partials are exact. The K=64 healthy weighted grid bound
\[
64(2^{24}-1)(448\cdot512)=246,290,589,941,760<2^{48}
\]
supports the stated FP64 healthy reconstruction. Other input formats/scales need another bound; correct input alone does not establish this particular range.

The format paper supplies E4M3's field/range facts, not this PIEC decomposition or native arithmetic guarantee. [FP8 Formats for Deep Learning, v2, Section 3/Table 1](https://arxiv.org/pdf/2209.05433v2).

## 4. New exact counterexample: separated planes, shared final accumulator

**Initiation:** one persistent integer MAC accumulator LSB stuck at zero. W/R storage, x, control and independent verifier are correct. This is a computation defect, not the excluded permanent DRAM stuck-cell model.

Use G4, k=1, x=1, W=(1,0,0,0), R=(1,1), C=(sum; weighted 1..4). Intended augmented word:
\[
u=(1,0,0,0,1,1).
\]

Give the two checks separate foreign plane owners as in R4. Their correct low-plane results are 1 and their high-plane results 0. Now suppose the receiving PU reuses its local L0 arithmetic accumulator for:

1. its own y1;
2. z0=l0+256h0 reconstruction;
3. z1=l1+256h1 reconstruction.

Correct resets to zero do not remove the persistent LSB forcing. Each affected healthy result 1 becomes 0, so:
\[
\widehat u=(0,0,0,0,0,0),\quad
e=(-1,0,0,0,-1,-1),\quad He=(0,0).
\]

The wrong data passes every nonnegative threshold. No correction, retry or residual-triggered storage audit begins. Reloading the pristine operands or resetting/replaying through this same accumulator reproduces it. The analogous G2 word (1,0,1,1) is also changed to zero.

**Falsified shortcut:** different checksum dot/plane owners suffice even when final arithmetic is shared with data. The true support is {y1,z0,z1}; its H restriction is rank-deficient. The complete Explore certificate rejects it before a campaign.

**Boundary:** this is a hypothetical arithmetic reuse implementation, not an observed LPDDR6 route. If the recombiner is actually independent and healthy under the stated controller assumption, the witness is excluded. It does not require injecting an unrelated verifier/controller fault or adopting new addressing guards. The missing evidence is the real owner and fault reach of the final arithmetic.

The original ABFT paper likewise treats processor assignment/reuse as part of coverage; its matrix constructions do not supply PIEC's support proof. [Huang and Abraham, 1984, Section V](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2021/algo_hpc/articles-2021/abft.pdf). The specific three-coordinate witness above is our derivation.

## 5. Numerical counterexamples despite singleton ownership

These use isolated proposed FP32 computation-bit proxies, not a selected LPDDR6 circuit catalogue. All faultable data/check outputs still have singleton ownership, and the independent binary64 verifier operates correctly. The relaxed assumption is **exact syndrome/repair arithmetic**, not fault confinement.

### Huge finite data return: subtractive repair loses the intended value

Use E4M3-representable W=(2,0,0,0), x=1, intended y1=z0=z1=2. A persistent bit29 stuck at 1 in the FP32 product result on y1's lane changes:
\[
\texttt{0x40000000}\ (2)
\longrightarrow
\texttt{0x60000000}\ (2^{65}).
\]
For k=1 this is the erroneous returned y1. The multiplier/product-result site is an explicit proxy; native availability remains OPEN.

In binary64 round-to-nearest arithmetic, with M=2^65:
\[
s_0=\mathrm{fl}_{64}(M-2)=M,\qquad s_1=M.
\]
The singleton syndrome direction identifies row1, but a subtractive repair returns:
\[
\mathrm{fl}_{64}(M-s_0)=0,
\]
rather than intended 2. An isolated raw-bit cast and binary64 calculation reproduced this loss. Post-repair residual is (-2,-2).

A strict exact-reference T=0 rejects the repair safely, so this does **not** falsely pass exact revalidation. It does show failure of guaranteed completed recovery for this finite-arithmetic implementation. If a single unscaled infinity-norm T>=2 accepts the post-repair residual, it accepts wrong output 0; that threshold is a conditional control, not a proposed/calibrated PIEC setting. Both 2 and 0 remain different after E4M3 output quantization. Task-level harm is still unmeasured.

A persistent same-lane retry recreates M. Recovering the identified coordinate directly from intact code coordinates can avoid this particular cancellation; exact rank never required the unstable subtractive implementation. No new decoder or precision is adopted here.

### Huge faulty checksum digit return: healthy FP64 proof does not cover it

A separate checksum-only instance uses W1=x1=2^-9, intended t=y1=z0=z1=2^-18. R0=2^-9 has N=1 and only d0=1. A persistent low-plane FP32 multiplier-result bit30 stuck at 1 changes its healthy product:
\[
\texttt{0x3b000000}\ (2^{-9})
\longrightarrow
\texttt{0x7b000000}\ (2^{119}).
\]
Scaling by 2^-9 yields a check value dominated by 2^110. Other bias terms from the same faulty lane can be too small to survive the stated reduction. Binary64 subtraction then loses t; subtractive checksum correction can return 0. Strict revalidation sees t and abstains; a tolerant acceptance can retain a wrong checksum word even when data are correct.

This is a separate MAC-only control on one check coordinate. It is not a stored R fault, cell+MAC overlap or data-SDC claim. It attacks transfer of the healthy reconstruction bound to arbitrary faulty returns, precisely the caveat Explore leaves open.

### Tiny finite return: even binary64 detection can round away the error

Use healthy W2=448, x=448, other W rows zero, so y=(0,200704,0,0) and z=(200704,401408). A persistent FP32 accumulator bit0 stuck at 1 on the otherwise-zero y1 accumulator returns eta=2^-149. Other coordinates remain healthy.

The exact syndrome is (eta,eta), but binary64 C*y projection absorbs eta into the large totals and computes (0,0). Even T=0 supplies no alarm in that implementation.

This absolute deviation is tiny and could disappear in final FP8 quantization; no application harm is claimed. The point is narrower: finite “wide” verification is not the exact detector for the arbitrary-amplitude envelope. The user's policy can intentionally tolerate small deviations, but its task-quality/correction validation remains deferred.

### Faulty-value range is a different proof obligation

The healthy reconstruction uses a 2^-18 grid and <2^48 grid units. Arbitrary finite FP32 chunk returns instead can lie on a 2^-149 grid. After weights 2^-9*16^q, a common grid is 2^-158 and each term can have magnitude <2^139. With 96 contributions per K=64 check, a conservative absolute-sum envelope is <2^146, potentially <2^304 integer grid units.

That is not a minimal required verifier width or hardware recommendation. It demonstrates why the healthy 53-bit argument does not certify all faulty-return patterns. Restricted physical modes or explicit abstention can change the contract. Nonfinite returns require a separate validity policy.

Floating-point field/rounding and NaN ordered-comparison semantics are documented; the witnesses and bounds above are independent deductions. [NVIDIA floating-point computation documentation](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). No numerical T, extra threshold, runtime statistics or RangeGuard replacement is introduced.

## 6. Raw checksum storage and retry controls retained within scope

Explore correctly limits its two signed-byte planes to clean R in the MAC-only comparator. The incompatible R=32767 is reachable by **one in-scope stored bit**: intended signed R=-1 has raw0xffff; a sign-cell 1→0 event gives raw0x7fff. Then h=floor((32767+128)/256)=128, outside signed8.

This does not refute clean MAC-only decomposition. It prevents using the same representation as an all-pattern cell-fault execution path without a separate defined behavior. Clamping, wrapping or regenerating reference R from the damaged coefficient cannot inherit the storage guarantee.

The six-digit FP representation likewise covers bounded clean coefficients. Materialized digits alter raw storage locations and the clean codebook; the prior numerical R storage-repair theorem is not automatically an expanded-digit code. Nonfinite/corrupted canonical R needs an explicit processing/audit rule, not an assumed clean encode operation.

Recurring weak-cell exposure remains distinct from MAC persistence. Correct rewrite/readback establishes current restoration, not a fault-free later interval. Output/check-buffer correction does not rewrite W/R. Correct accumulator reset does not heal a persistent arithmetic bit defect. Bounded retry can end in safe uncertainty, but requested retry, completed retry and supported correction remain separate outcomes.

## 7. Native capability, surviving recommendation and missing evidence

The archived PTX specification explicitly distinguishes FP8 A/B multiplicands from destination precision and leaves relevant accumulation/rounding/subnormal handling unspecified. It provides an example of why FP32 accumulation is not a wide-R input capability. It does not describe LPDDR6-PIM. [Official PTX ISA 8.0, wgmma.mma_async precision/type rules](https://docs.nvidia.com/cuda/archive/12.0.0/parallel-thread-execution/index.html#asynchronous-warpgroup-level-matrix-multiply-accumulate-instructions).

**Surviving recommendation:** retain the complete support certificate as a static gate for the exact candidate. Do not downgrade it to dot labels, or upgrade healthy digit arithmetic into FP fault-recovery evidence.

The most informative next review artifact remains Explore's complete instruction/ownership ledger, including the actual recombiner and faulty-value semantics. This report supplies rejection controls for that review; it does not add a job, approve a campaign or launch deferred FP calibration.

Still missing:

- Supported wide-R or digit/chunk commands, correct x format/scale and actual native arithmetic semantics.
- Physical isolation through every plane, reset, partial, reconstruction and result operation; an independently healthy combiner/verifier if relied upon.
- Implemented exact/reference decoding, specified finite/nonfinite acceptance and faulty-value bounds.
- Actual bounded recovery traces and separate original-data, complete-check-word and storage-restoration outcomes.
- Measured cost, usable redundancy space, routing, fault incidence and task-quality consequences.

No serious counterexample was found within the complete mathematical contract. The implementation evidence needed to apply it remains absent from the permitted inputs.

## Appendix — Execution receipt and read boundary

Checks performed: independent exact theorem review; 70 r4 minor checks (zero failures, absolute1–144); five explicit signed24 digit reconstructions; scalar healthy-grid bounds; shared-recombiner word/error syndromes; binary32 raw casts and binary64 huge-value subtractive repair; binary64 tiny-value projection. These were isolated arithmetic checks, not a simulator campaign or probability estimate. No complete native DAG, FP decoder or repair transaction was implemented.

Reproduce the data cancellation:
~~~javascript
const M=2**65, intended=2;
const s=M-intended;   // binary64: M
const repaired=M-s;   // 0
const postResidual=repaired-intended; // -2
~~~
Reproduce the tiny projection:
~~~javascript
const eta=2**-149;
const y=[eta,200704,0,0], z=[200704,401408];
const C=[[1,1,1,1],[1,2,3,4]];
C.map((c,i)=>c.reduce((a,v,j)=>a+v*y[j],0)-z[i]); // [0,0]
~~~
Physical raw-bit sites, retention timing, threshold/quality effects and native commands remain proposed or OPEN.

All reads were pinned to the main snapshot above. Required inputs were freshly fetched: context v0.6, all three current 00_core files, CURRENT and tonight's full Explore. Unchanged context/core/linked evidence was reconciled with previously read complete contents. New queue sections for October 11's two proposals were read; no unlinked October 11 report body was fetched through their links.

Extra repository evidence stayed within CURRENT's workflow, cell/static-threshold notes, queue, October 8 audit, October 9/10 synthesis reports, campaign README and its explicitly delegated full synthesis. No source-code/PDF directory survey, unrelated history or meeting scan was performed. Primary web sources were read separately.

**Write scope:** this dated Stress/Falsify report only, directly on main with exact readback and a single-file commit check. RESEARCH_CONTEXT.md, 00_core/, CURRENT.md, QUEUE.md, existing reports and scheduler configuration are unchanged. Nothing is promoted to APPROVED or CONFIRMED.
