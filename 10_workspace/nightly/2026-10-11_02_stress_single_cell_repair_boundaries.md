# PIEC Nightly Stress / Falsify — Single-cell repair and the runtime recovery boundary

- **Date:** 2026-10-11, Asia/Seoul; pass 02 Stress / Falsify.
- **Status:** EXPLORATORY. No proposal is promoted to CONFIRMED.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read snapshot:** [4ef741254b3a9e99f4d4795b8a79829fef42ae3f](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/4ef741254b3a9e99f4d4795b8a79829fef42ae3f).
- **Target:** [tonight's two-checksum single-cell Explore report](2026-10-11_01_explore_single_cell_checksum_repair.md), blob 6c9d2b77a772d695ef8e9e39535ccbaf84c622b9.
- **Execution:** scoped reads, primary-source verification, mathematical review and isolated deterministic arithmetic/raw-pattern checks. No repair implementation, queued simulator campaign, FP decoder sweep, threshold calibration, task-quality evaluation or hardware measurement.

## 1. Verdict and current scope

**No serious counterexample was found within the complete stable-single-bit, exact-encoding, trusted-audit storage-repair contract.** The integer column decoder and optional odd-input locator survive. The restricted canonical finite E4M3/R32 raw codebook also survives: its radius-one neighborhoods are disjoint.

The most consequential surviving risk is **reusing that single-cell result as a guarantee for faultable MAC execution**. One persistent multiplier-zero lane can corrupt a data result and a direct checksum, fabricate a unique-looking one-output syndrome, and make a wrong correction pass the same two checks. A clean storage audit prevents damage to W/R; it does not itself recover the output or heal the lane.

For the FP8 target, exact at-rest encoding also does not guarantee entry into repair. A finite one-bit W upset can have zero computed FP32 runtime residual. A different one-bit upset creates NaN and bypasses a literal “recover if residual > T, otherwise publish” implementation. The actual acceptance predicate and precision are OPEN; these are conditional controls, not observed PIEC bugs.

**Scope gate:** CURRENT's October 10 daytime disposition governs this pass. Primary initiating cases below are one raw W/R storage bit or a separate MAC-only fault. The two-cell case is expressly secondary. Shared x, metadata, verifier and normal addressing/control remain healthy. Selector/consumer-binding work stays STOP IN CURRENT SCOPE, broad identity/hash guards stay NARROW AND DEFER, and permanent DRAM stuck cells are not substituted for weak-cell recurrence. No cell+MAC overlap is needed.

The counterexamples reject broader operational inferences that Explore already declines to prove. They do not establish failure rates, measured LPDDR6 fault sites or a need to expand the user's fault model.

## 2. Evidence being attacked

Explore's strongest recommendation is **exact local single-cell storage reconstruction**, with independent original reload as a comparator where needed. Its promising FP8 bridge uses four canonical finite E4M3 weights per column, C=(1,i), exact binary32 checksum coefficients, scale 1 and a trusted stable 96-bit snapshot. It tests the unchanged image plus each one-bit neighbor against a deterministic clean encoding. Format, zero policy and R32 are PROPOSED, not adopted.

The independent audit is essential. Integer runtime amplitudes may suggest a damaged column, but a MAC error can produce the same amplitude. Before any W/R write, the candidate column must independently satisfy the storage-fault diagnosis; a clean storage audit authorizes no write.

The completed [October 8 full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) remains valid integer/field evidence for its stated models. Its lane propagation campaign uses ideal independent exact-wide checks, and DUE means requested retry. It demonstrates neither this raw-cell repair transaction nor completed retry, recurrence, faultable checksum execution or FP safety.

[QUEUE.md](../../30_experiments/QUEUE.md) still supplies proposed future work, not implementation evidence for tonight's candidate. CURRENT supersedes historical priorities: EXP-20261009-01 is retained for revision, 09-02 narrowed/deferred, and selector-related 10-01 stopped in current scope. Deferred threshold/quality work is not executed or made an immediate prerequisite here.

**Evidence labels:** mathematical result is a proof under specified assumptions; checked witness is an isolated reproducible construction; primary-source fact has an external citation; OPEN means the reviewed inputs do not establish the implementation. None is a project adoption decision.

## 3. What survived falsification

### 3.1 Integer column repair and the odd locator

For H=[C|-I2], the six directions (1,1), (1,2), (1,3), (1,4), (-1,0), (0,-1) are pairwise nonproportional. I checked all **15 pairs**, with zero zero determinants. A sole damaged augmented symbol therefore has a unique row and exact numeric delta.

With a raw two's-complement bit, delta is ±2^b, including the reversed numeric sign of the sign bit. A positive odd diagnostic activation leaves b in the power-of-two factor and the column code in the odd factor. Base-64 digit probes remain unique when the same damaged bit persists through them. Pairwise coprimality of all odd labels is unnecessary for this stronger power-of-two prior.

FLARE's primary preprint separately supplies the integer diagnostic precedent: its single-bit remark uses odd-prime divisibility; its permanent PE model and bounds do not establish PIEC retention repair or FP8 diagnosis. [FLARE v1, Sections 3–4](https://arxiv.org/pdf/2605.08594v1). The factor-stripping adaptation here is mathematical inference, not a novelty claim.

Under exact widths, correct initial encoding, one stable bit and truthful independent audit, subtraction plus raw-XOR consistency restores the original W8/R16 word. A MAC-only fabricated locator encounters clean storage and cannot justify a storage write. No counterexample to those complete assumptions was found.

Explore's 4,096 raw-bit fixture audit is evidence for one deterministic integer fixture. It was not rerun or broadened into a repair campaign here.

### 3.2 Restricted FP8 clean-codebook proof

For finite E4M3 values, the dyadic lattice is 2^-9. The four-weight C=(1,i) group has clean |R1|<=4480 and scaled integer magnitude <=2,293,760, below binary32's 24-bit significand capacity. This supports exact clean per-column generation under the specified scale, reduction and no-flushing/no-requantization rules. [Original FP8 format paper, Section 3/Table 1](https://arxiv.org/pdf/2209.05433v2).

Canonical +0 makes finite W encodings injective; deterministic canonical R bits bind each clean image to its numerical codeword. If two clean images differed by at most two raw bits, their numerical difference would occupy at most two symbols and satisfy Hd=0, contradicting pair independence. Hence minimum raw Hamming distance is at least three and one-bit decoding is unique.

The observed damaged image may be nonfinite or -0. It must remain available for raw candidate search; only a hypothesized original must satisfy the clean codebook. Rejecting the received image immediately because it is NaN would incorrectly reject a supported one-bit case.

This is a conditional mathematical storage result. It does not select canonicalization, prove runtime GEMV arithmetic exact, locate a column from a normal activation, or supply a trusted snapshot/write path. If legitimate original signed zeros are freely allowed, +0 and -0 can differ by one raw bit without different numerical checks; raw-byte recovery then loses this proof. Explore explicitly excludes that case rather than solving it.

## 4. Primary MAC-only counterexamples — healthy storage does not imply safe output correction

Use exact widened arithmetic, k=1, x=1, C=(1,i), and four lanes; T=0 is the exact-reference comparator here, not a selected FP threshold. The illustrative balanced first-pass schedule assigns L0:y1,z0; L1:y2,z1; L2:y3; L3:y4, matching the dense A assignment in CURRENT's linked [October 9 synthesis](2026-10-09_04_summary_trigger_recovery_provenance.md).

These are operation-level multiplier/accumulator proxies within the MAC research target. Actual LPDDR6 routing and the final injection catalogue remain OPEN. Each case has one persistent physical compute fault, clean W/R and healthy x/verifier; there is no extra stored-cell initiation.

### 4.1 Multiplier-zero can cause wrong data correction

Let intended W=(3,-1,0,0), R=CW=(2,1). A persistent multiplier-zero L0 affects all products scheduled there:
\[
\widehat y=(0,-1,0,0),\quad \widehat z=(0,1),\quad
s=C\widehat y-\widehat z=(-1,-3).
\]
A naive singleton output decoder sees s1/s0=3 and delta=-1. It changes y3 from 0 to 1:
\[
y_{\rm wrong}=(0,-1,1,0),\quad Cy_{\rm wrong}=(0,1)=\widehat z.
\]
The wrong correction passes both exact checks. “Unique candidate plus same-check revalidation” does not detect it. A recovery policy that retries only when that correction is uncertain never retries this case.

The independent column audit returns zero because W/R are pristine. It correctly forbids W/R writes. It does not validate y_wrong; reset/replay on the same persistent lane reproduces the bad observation.

**Falsified inference:** one physical lane fault can be treated as one augmented-symbol fault, or a safe stored-cell decoder can be reused as an unconditional output decoder. Here the lane damages y1 and z0. Explore's qualified compute-recovery policy is still OPEN, so this does not refute its storage theorem or a separately certified temporal recovery schedule.

### 4.2 Accumulator fault can disguise wrong data as checksum-only damage

With the same schedule, W=R=0, suppose L0's integer accumulator LSB is persistently stuck at 1, including after reset and update. Then:
\[
\widehat y=(1,0,0,0),\quad\widehat z=(1,0),\quad s=(0,1).
\]
An augmented singleton decoder treats this as checksum z1 error -1, changes z1 to 1 and accepts the wrong data:
\[
C\widehat y=(1,1)=z_{\rm wrong}.
\]
This is a MAC accumulator defect, not the excluded permanent DRAM stuck-cell model. Clean storage auditing again prevents storage writes but does not certify the data. A data-only decoder could abstain; this control specifically attacks reusing the six-direction augmented decoder on runtime results.

### 4.3 A checksum footprint can prevent the initial alarm entirely

For a separately stated schedule where L0 executes y1,z0,z1, let W=(1,0,0,0), R=(1,1). The same multiplier-zero fault gives every observed result zero. The wrong y1 passes with s=0 for every T>=0. Repeating on that same footprint gives the same result, and normal residual-driven repair never starts.

This schedule is not claimed to be selected or physically implemented. It is a concrete rejection control for any MAC guarantee lacking a complete faultable-checksum footprint. It needs no faulty input or arbitrary shared control. Adding ideal checks in a classification oracle must not manufacture a runtime alarm.

## 5. Primary one-bit FP storage controls — repairability is not trigger coverage

### 5.1 Finite zero-residual witness with active input

Use E4M3FN operands, scale 1, binary32 products/accumulators and binary32 C y projection, round-to-nearest ties-to-even, verification before final output quantization. No flushing or narrow FP8 product storage is used. This illustrative arithmetic contract is not selected PIEC precision.

Take two columns:
\[
W_{:,0}=(448,0,0,0),\quad W_{:,1}=(0,0,0,0),\quad
x=(448,2^{-9}).
\]
Clean R32 columns are (448,448) and (0,0), generated exactly. A sole raw bit0 upset in W row2,column1 changes 0x00 to 0x01, numerical 0 to 2^-9. The activation at that column is nonzero.

The damaged pre-quantization output and direct checks are:
\[
\widehat y=(200704,2^{-18},0,0),\quad z=(200704,200704).
\]
The exact numerical syndrome is (2^-18,2^-17). Binary32 spacing at 200704 is 2^-6, so both C y sums round back to 200704:
\[
s_{\rm computed}=(0,0).
\]
An isolated explicit Math.fround check reproduced that result. Any nonnegative T leaves recovery untriggered.

The trusted per-column storage syndrome instead is (2^-9,2^-8), so an invoked exact audit/raw decoder can find and repair the bit. Exact clean R and minimum storage distance therefore do not establish runtime alarm coverage.

The changed output is small; its task significance is unmeasured. Final FP8 output quantization may erase it, and a binary64 verifier resolves this particular witness. It is a pre-quantization FP32 control, not proof of task-quality harm or failure of every precision choice. Threshold/quality calibration remains deferred.

### 5.2 NaN from one W bit, including zero activation

Official E4M3FN encodings give 448 as 0x7e and NaN as 0x7f. A bit0 0→1 event changes the former to the latter. For intended W=(448,0,0,0), healthy R32=(448,448) and x=1, the data result and both residual components become NaN. [ONNX format table and value definition](https://onnx.ai/onnx/technical/float8.html).

For a NaN-propagating norm, such as rho=sqrt(s0^2+s1^2), and a literal predicate:
~~~text
if rho > T: recover
else: publish
~~~
NaN > T is false. An alternative acceptance predicate and explicit nonfinite validity handling can abstain safely; the actual PIEC predicate is OPEN. No new numerical threshold is required to state this control.

NaN arithmetic propagates, and ordered comparisons with NaN are false. [NVIDIA floating-point special-value documentation](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).

The raw candidate decoder can recover 0x7e once invoked. The failure is conditional runtime entry/acceptance, not overlap of one-bit storage-code neighborhoods. Retrying unchanged storage also repeats NaN.

With x=0, NaN×0 still yields NaN in the stated semantics. The exact integer fact “x_j=0 masks this cell's output effect” cannot be transferred to a nonfinite FP8 upset. This does not contradict Explore's explicitly exact-integer propagation derivation.

### 5.3 R storage must follow the real arithmetic path

A separate R-only raw bit case starts with W=(1,0,0,0), R=(1,1). Flipping binary32 R0 bit30, 0x3f800000→0x7f800000, creates +Inf. At activation zero, the data output is correct zero, but +Inf×0 makes the checksum NaN. The same documented special-value rules apply.

This is a manifested checksum-storage fault with correct data, not a second W fault or permission to correct healthy data from an invalid syndrome. The raw storage decoder remains able to recover the original coefficient. No always-correct checksum oracle may bypass its actual execution in a coverage test.

## 6. Secondary two-cell FP8 witness — minimum raw distance is exactly three

**Two independent stored cells, outside the primary at-most-one-bit guarantee.** This is a concrete FP8 counterpart to Explore's integer secondary witness, not an expansion of the required success denominator.

All other W rows are canonical +0. Consider two valid clean column images:

| Image | W1 E4M3 raw / value | R0 binary32 raw / value | R1 binary32 raw / value |
|---|---|---|---|
| A, intended | 0x38 / 1 | 0x3f800000 / 1 | 0x3f800000 / 1 |
| B, different valid image | 0x30 / 0.5 | 0x3f000000 / 0.5 | 0x3f000000 / 0.5 |

A and B differ in W1 bit3 and R0/R1 bit23: exactly three raw bits. Together with Section 3's lower bound this proves **d_min=3**, not merely >=3.

Flip intended W1 bit3 and R0 bit23, both 1→0. The received image is W=(0.5,0,0,0), R=(0.5,1), with numerical syndrome (0,-0.5). It is distance two from A and distance one from B. Radius-one decoding uniquely flips R1 bit23 and returns B. For activation 1 it produces data 0.5 rather than intended 1, with both checks valid.

Raw bit plausibility, singleton candidate count and exact post-repair checks all pass. They supply no generic two-bit rejection guarantee for this decoder. This result requires no calibration, rounding absorption or mixed MAC fault; it follows from the two explicit valid images and their bit distances. The raw-pattern distances were checked without implementing or enumerating the 97-candidate FP decoder.

A single recurring cell does not become this two-cell case merely because it fails again after a rewrite. Its location and polarity remain the same. No third checksum, full-model hash or revised fault scope is selected by this boundary observation.

## 7. Recurrence, rewrite and retry: safety survived; progress is conditional

Explore correctly distinguishes fixed-polarity exposure from XOR-on-read. A read preserves corruption. A correct rewrite restores the bit; new charge-loss exposure may restore the same corrupted destination later. AVATAR's primary study documents changing retention states/active weak-cell pools, not a guaranteed post-write safe interval for PIEC. [AVATAR, DSN 2015](https://istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf).

The following logical controls survived review:

| Event ordering | Consequence under truthful verification and bounded recovery |
|---|---|
| Stable sole-bit fault, independent exact snapshot, correct rewrite, no renewed exposure before use | Original stored word can be restored; reset/retry is meaningful |
| Same weak cell recurs before readback or revalidation | Verification can reject; record failed restoration/repeated failure |
| Same cell recurs after verified readback but before retry | Renewed corruption; earlier snapshot proof remains valid, later use may fail |
| Recurrence after a successful task | Current success does not certify later storage health |
| Exposed cell already at its logical retention destination | No manifested mutation; keep its denominator |
| Persistent MAC defect with correctly restored storage and accumulators | Reset does not heal the defect; same-resource retry may repeat failure |

These are event-order deductions, not a measured recurrence distribution or completed repair trace. Stable capture and trusted reads/writes are explicit current assumptions. I found no single-bit misrepair inside them. No unconditional retry-success probability, cell-healing claim or automatic permanent-cell retirement requirement follows.

## 8. Handoff and missing evidence

The narrow local-storage candidate remains credible. The next conclusion should be limited to **supported at-rest restoration**, with runtime detection, output recovery and recurrent reuse reported separately.

The most discriminating analytical controls for the already proposed work are the balanced multiplier-zero/accumulator examples, the finite and NaN FP gate examples, and the explicitly secondary distance-three raw-code witness. They expose wrong acceptance and absence of recovery, rather than merely verifying algebra on an ideal checksum oracle. This report supplies controls; it does not add a queue entry, approve execution or launch the deferred FP study.

Evidence still missing:

- A selected FP8 encoding/scale/zero policy and exact clean R recipe, with permitted representation/ranges and realistic storage cost.
- An implemented trusted snapshot/audit/rewrite/readback path at its actual physical granularity.
- A complete data/checksum MAC footprint, explicit validity/acceptance predicate and qualified output-recovery policy.
- Actual bounded retry traces, all affected accumulator resets, storage-repair versus output-correction outcomes and named recurrence exposures.
- Hardware feasibility, fault rates and task-quality consequences. Current analytical controls provide possibility, not likelihood or measured harm.

For the illustrative FP8 group, R32 alone adds eight checksum bytes beside four weight bytes: 200% payload overhead before metadata/alignment. The code proof supplies no usable OD-ECC space, supported wide checksum execution or low-cost implementation. These feasibility limits remain OPEN.

## Appendix — Execution receipt and read scope

**Actually checked in this pass:** all 15 exact H-column pairs; the explicit multiplier/accumulator syndrome and post-miscorrection equations; the finite FP32 residual using per-operation Math.fround; stated binary32 bit casts/NaN comparison semantics; the two explicit clean FP8 image distances (3), received-to-original distance (2) and received-to-wrong-image distance (1). The zero-alarm shared-lane and recurrence controls are direct algebra/event-order derivations. No sampled SDC percentage is computed.

Finite-witness reproduction:
~~~javascript
const f=Math.fround;
const y=[200704,2**-18,0,0], z=[200704,200704];
const C=[[1,1,1,1],[1,2,3,4]];
const dot=(a,b)=>a.reduce((q,v,i)=>f(q+f(v*b[i])),0);
const s=C.map((c,i)=>f(dot(c,y)-z[i])); // [0,0]
~~~
The operands and fault are specified in Section 5. This tests an isolated arithmetic equation, not FP8 decoder safety, workload quality or hardware behavior.

Required files were read at the pinned main snapshot: RESEARCH_CONTEXT.md v0.6, all three current 00_core files (CLAIMS_EVIDENCE, OPEN_QUESTIONS, ROADMAP), CURRENT.md and tonight's complete Explore report.

Additional evidence was restricted to CURRENT's named workflow, cell-scope and static-threshold notes, queue, October 8 audit, October 9/10 synthesis reports and the campaign README's explicitly delegated full synthesis/validation. No unlinked predecessor body, source-code directory, repository-wide content survey or professor-meeting file was read. Historical selector priorities were interpreted under CURRENT's later STOP disposition. Primary web sources were read separately.

**Write scope:** only this dated Stress/Falsify report, directly on main with exact readback and a single-file commit check. RESEARCH_CONTEXT.md, 00_core/, CURRENT.md, QUEUE.md, existing reports and scheduler settings are unchanged. Nothing is marked APPROVED or CONFIRMED by this pass.
