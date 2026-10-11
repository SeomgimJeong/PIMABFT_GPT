# PIEC Alternative Search — Native redundancy and direct checksum recovery

- **Date:** 2026-10-12, Asia/Seoul; pass 03.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** 158c503e7142c458f7a8c1784484071fb4f7c941.
- **Status:** RESEARCH / PROPOSED. No new design is adopted, promoted to CONFIRMED or approved for execution.
- **Evidence:** required main inputs, permitted linked evidence, primary literature and small isolated arithmetic/ownership fixtures. No native FP8 validation, threshold/quality campaign, queued experiment or hardware measurement ran.

## 1. Decision

**Genuinely competitive alternatives were found, conditionally.**

1. **Direct recovery from surviving code coordinates, with exact dyadic verification**, fixes the specific large-return cancellation weakness while retaining checksum correction and the current code.
2. **Row-factored checksum execution** trades extra FP8 weight copies and native row dots for the six-digit wide-R construction. With matching deterministic native arithmetic it can encode the actual rounded data outputs, rather than assume mathematical checks equal a rounded GEMV.
3. **Two remapped native data observations with selective recovery** is a stronger cost comparator when wide checks require many planes. It partitions protection: checksum diagnosis/repair for storage, native comparison/replay for MAC faults. This is a proposed alternative problem formulation requiring later review, not an automatic replacement of the selected checksum-output policy.

Direct recovery and redundancy/voting have substantial prior art. The useful question is which complete execution graph, arithmetic contract and charged cost can work in this PIM setting. Merely renaming the cross-PU ring, adding resets or changing checksum signs would not answer tonight's weaknesses.

## 2. Baseline, scope and the weaknesses to resolve

The full [01 Explore](2026-10-12_01_explore_wide_checksum_lane_containment.md) and [02 Stress](2026-10-12_02_stress_wide_checksum_reconstruction.md) were read from main.

**What survived:** exact recovery requires a certificate on each physical fault domain's complete final-coordinate support. With H=[C|-I2], C=(sum; weighted 1..4), every pair of columns is independent. Singleton supports in each group permit exact unknown-coordinate correction; two same-group coordinates on one lane generally do not. Cross-PU G4 and local G2 remain conditional placement candidates. Their wide operand execution, reconstruction and final writes must all preserve that support.

**Stress supplies three discriminators:**

- A persistent MAC accumulator LSB stuck at zero, reused for y1 and both final check combines, changes intended (1,0,0,0,1,1) to the all-zero word. Zero syndrome means no ordinary retry. The complete certificate rejects this implementation; separated plane labels alone do not.
- Intended y1=2 can return binary32 2^65. Binary64 computes M-(M-2)=0, so subtracting an inferred error does not recover 2. Strict revalidation rejects it; an unscaled T>=2 would conditionally accept the wrong 0. No such T is selected here.
- A binary32 eta=2^-149 error on y1 is lost when binary64 sums it with y2=200704; both projected residuals become zero. This illustrates arithmetic visibility, not measured task harm.

Explore's six E4M3-representable radix-16 planes address coefficient representation, not native instruction availability or arbitrary faulty-return precision. For two illustrative four-lane PUs/eight outputs, its R4 uses 32K products with six planes, versus 12K with hypothetical native wide-R and 16K with the integer two-plane comparator. Local G2 uses 56K with six planes. Chunk invocation/reset/partial-return cost is additional.

**Scope remains unchanged:** raw single W/R cell after correct encoding, or separately evaluated MAC computation faults. Storage persists until repair; fixed cell/polarity recurrence after correct rewrite is distinct from persistent MAC failure. Shared x, metadata, verifier, normal addressing/control and retained-state operations have the stated correct-operation boundary. No selector/control expansion, RowHammer, two-lane guarantee or automatic cell+MAC overlap is added. Broader source/hash guards remain deferred.

Keep the single preselected metadata T and checksum correction in the baseline. No runtime statistical T, second numerical/task tolerance or representative substitution is introduced. Numerical calibration, FP correction validation and task quality remain user-DEFERRED.

## 3. Literature facts and standards, separate from PIEC proposals

- **Direct ABFT already addresses cancellation:** Moldaschl, Prikopa and Gansterer identify loss caused by exponent corruption and recover without the corrupt value: their dABFT sets identified faulty elements to zero and recomputes the required correction from intact information. This is a close antecedent of Alternative A. Their matrix localization, numerical bounds and performance do not establish PIEC's lane coverage or T. [Author preprint, §§3.3–4 / Algorithm 2](https://eprints.cs.univie.ac.at/5346/1/authorpreprint_forarchivingonline.pdf), [2017 DOI](https://doi.org/10.1016/j.jpdc.2017.01.022).
- **Exact floating-value summation is established:** Neal's superaccumulators represent sums in fixed-point integer structures and round afterward. The general technique supports exact controller arithmetic; his binary64 software implementation and desktop timings are not PIM cost estimates. [Neal, 2015, pp. 2–6](https://arxiv.org/pdf/1505.05571).
- **Duplication and replay are prior work:** Otsuka and Ito describe DMR comparison, selective re-execution and retained error-free inputs. Their fault model assumes nonpersistent soft errors; it cannot justify same-owner recovery from PIEC's persistent lane. Alternative C's owner-set reasoning is our schedule deduction. [IEICE 2025, §§2.1–2.4](https://globals.ieice.org/en_transactions/fundamentals/10.1587/transfun.2024VLP0014/_f).
- **Physical assignment is part of ABFT:** Huang and Abraham discuss faulty processor reuse and multiple affected output elements. This supports complete ownership accounting, not a demonstrated PIM ring or factored-check instruction path. [Original paper, 1984, §V](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2021/algo_hpc/articles-2021/abft.pdf).
- **Representation and arithmetic must be distinguished:** the FP8 format paper gives E4M3's range and subnormal grid. Archived PTX distinguishes FP8 multiplicands from FP32 accumulation and leaves relevant accumulation order/rounding/subnormal behavior unspecified. NVIDIA's IEEE-754 discussion shows that different legal dot-product orders can yield different results. Therefore neither FP32 accumulation nor IEEE compliance alone establishes wide-R input support or bit-identical healthy replicas. [FP8 v2, Table 1 / §4](https://arxiv.org/pdf/2209.05433v2), [official PTX ISA 8.0, wgmma precision rules](https://docs.nvidia.com/cuda/archive/12.0.0/parallel-thread-execution/index.html#asynchronous-warpgroup-level-matrix-multiply-accumulate-instructions), [official floating-point documentation](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).

The LPDDR6-PIM lane/bank context remains repository-reported draft content. These public sources do not establish remote dispatch, lane remapping, independent wide combining, selective row replay or usable OD-ECC storage in the supplied PIM. External packet non-data bits are not an assumed redundancy budget.

## 4. Alternative A — Exact syndrome, then replace the suspect coordinate

**PROPOSED application of direct recovery:** retain the current C, W/R storage and complete support certificate. Move syndrome and repair arithmetic into a bounded exact dyadic controller path.

For finite binary32 returns, decode their raw bits into signed integers N in units 2^-149. Compute both residuals with integer shift/add arithmetic. Qualify a unique allowed coordinate under the code and footprint contract. Then exclude its corrupt value:

    bad data coordinate j:
        replacement = z0 - sum(y_i, i != j)
        independently check j*replacement + sum(i*y_i, i != j) = z1

    bad check coordinate t:
        replacement = sum(C_ti*y_i)

This reconstructs from intact coordinates instead of estimating a huge delta and subtracting it from a huge corrupt return. Under exact Hu=0 and singleton ownership, it restores the same intended codeword. It does not supply a physical lane locator independently of those assumptions.

For Stress's M=2^65, healthy z0=2 and other data zero, replacement is exactly 2 without using M. For its tiny error, the exact residual is (1,1) in 2^-149 units, rather than binary64's (0,0).

**Precision and cost — own bounded derivation:** finite binary32 magnitude is below 2^128, so its integer magnitude on this grid is below 2^277. The largest G4 weighted residual is below 11*2^277 <2^281; signed 282 bits suffice. A five-word, 320-bit container costs 40 bytes per accumulator, before status/carry metadata.

If the six-digit path is retained, process original FP32 partials before any lossy FP64 recombination. With 96 partials/check, scales 2^-9*16^q and q=0..5, grid 2^-158, the conservative bound is below 2^146 in value; including the data projection, a signed 306-bit residual container is sufficient. Five 64-bit words again fit. These are specified-format/count bounds, not arbitrary binary64 coverage or hardware area claims. Stream partials if supported; a full partial array is not inherently required.

Integer-decoding an already rounded checksum cannot restore discarded bits. Neither “use FP64” nor compensated summation without a proven bound supplies this exact guarantee.

**Limits and retry:** exact verification does not make native rounded y and independently computed mathematical R*x satisfy Hu=0. The current six-plane proposal still needs matching arithmetic; Alternative B supplies a different way to obtain it. Ambiguous localization under a nonzero T must abstain rather than import the exact singleton proof. Same-placement retry can reproduce a persistent defect; direct supported replacement avoids that replay but heals neither lane nor stored cell.

Use the same declared residual scale and preselected T. Exact eta visibility does not force recovery if eta lies below the generous T. Nonfinite final coordinates can be classified as erasures before numeric arithmetic only if healthy outputs are guaranteed finite and the certificate limits the fault to that coordinate. Multiple invalid coordinates require rejection. Numeric checks do not restore an original signed-zero bit or NaN payload.

**Decision:** A is the smallest competitive change for the large-corruption repair weakness. It cannot rescue Stress's three-coordinate shared-recombiner graph; the certificate must reject that graph first.

## 5. Alternative B — Factor checks into native row evaluations

**PROPOSED formulation:** protect the deterministic native rounded row result, rather than assume distributivity through the rounded kernel.

Retain the primary canonical W8 and R32=CW storage. Add two independent FP8 copies W^(0),W^(1), each equal to pristine W at encoding. For check t, compute four native row dots

    P_ti = native_dot(W_i^(t), x)
    z_t  = exact_sum_i(C_ti * P_ti)

Every replay uses the same operands, scales, operation order and rounding behavior as the corresponding primary row. All four P_ti for one check belong to that check's complete fault domain. Its final combine belongs to independently healthy controller arithmetic, or to a certified domain affecting only that check. Do not reuse primary results to form the independent checks, and do not share P_ti between z0 and z1.

**Own matching-arithmetic argument:** with healthy deterministic execution, P_0i=P_1i=y_i as returned native values. Exact combining therefore gives z=Cy for the actual rounded y. This avoids wide-R multiplicands and the clean numerical mismatch between exact R*x and an unchunked native data dot. It does not establish native bitwise determinism, which needs an instruction/trace contract. Retain the exact check object through verification: reducing it to binary64 and using a binary64 projection recreates Stress's tiny-error absorption. Even exact arithmetic still follows the generous T, so B does not promise detection of every small deviation.

A cross-PU placement can retain R4's singleton support: own lanes compute primary y1–y4, successor L0 computes all four P_0i and successor L1 all four P_1i. One faulty check owner may corrupt several partial row dots, but only one final z coordinate in the protected group. This is aggregate confinement, not four independently healthy partials. A receiving data accumulator reused for both combines remains unsafe exactly as Stress showed.

**Compute/capacity trade-off:** four data dots plus eight replay dots give 12K products/G4, or 24K across eight outputs. Six-digit R4 uses 16K/G4 or 32K across eight: B reduces that logical work by 25%. Hypothetical native-wide R4 uses only 6K/G4, so B doubles its work. B is three row computations aggregated into checks, not cheaper arithmetic than unconditional triplication.

Keeping canonical R and both check copies uses 4+8+8=20 bytes/column versus 12 for W8/R32: +66.7% total payload, with redundancy 400% relative to four data bytes rather than 200%. Check copies may be preplaced or streamed; count 8K copy bytes per G4 encoding, actual repeated operand reads, x delivery and returned P/check objects. There is no assumed free remote route or reuse. Exact check objects need a wide retained representation; two five-word objects are 80 logical bytes/G4 before metadata, versus 16 bytes for two binary64 checks. Intermediate P values can be streamed only through a supported path.

### Storage code and repair implications

The new clean column tuple is (W,R=CW,W^(0)=W,W^(1)=W), 160 raw bits in the illustrative format. It is a different code, so the original 96-bit candidate decoder cannot simply be reused over the copies.

**Own distance result, not a new adopted fault scope:** under the existing finite/canonical E4M3 and exact canonical R32 assumptions, its raw minimum distance is exactly five.

- Let a be the raw Hamming difference of two clean W images. If a>=2, their three W images already differ in at least six bits.
- If a=1, one numerical W symbol changes. Both nonzero C entries change the corresponding exact R values, adding at least two R bits to the three copied W-bit differences.
- The W1=1 versus 0.5 witness changes bit3 in each W copy and bit23 in each R32, achieving distance five.

For the **sole-bit** repair contract, an independent stable audit can bitwise-majority the three W images, encode canonical R from that reconstructed W, and build the expected full tuple. Accept a repair only when the received tuple differs from it in exactly one raw bit; preserve/correct only that bit and verify fresh readback/full tuple. Zero differences authorize no write; more than one abstains. This simple rule repairs every sole bit and rejects every exactly two-bit image under the distance-five contract. It does not implement general two-bit correction.

Regenerating R here is authorized by reconstruction from three independent copies under an explicit bound, not by trusting a damaged primary W. A damaged/nonfinite received copy must remain a raw image during majority; do not clamp it. Canonical zeros and encoding policy remain essential. Extra copy cells and physical write units need a revised injection/access ledger before any coverage campaign.

Canonical R is not consumed by this MAC checksum path, so its sole-cell corruption may be output-latent; the independent storage audit is still necessary. For full pre/post epochs, N=20K bytes/G4 gives approximately 40K/E audit bytes per task, plus compute/buffering. Correct readback does not prevent fixed-cell recurrence before use. No simultaneous cell+MAC guarantee follows.

The numerical checksum contract does not recover an original signed-zero output bit; raw-bit equivalence is a separate obligation.

**Decision:** B is competitive if native wide-R is unavailable, copy capacity is affordable and deterministic replay plus independent exact combining is supported. Its stronger raw tuple and matching rounded-output equations are meaningful changes, but they buy storage and repeated work. Checksum-based output correction remains the mechanism.

## 6. Alternative C — Two native observations, then selective recovery

**PROPOSED heterogeneous comparator:** keep the canonical checksum storage code and independent checksum-based W/R audit/repair. For the MAC-only path, compare native data observations instead of executing R planes. This changes the runtime MAC acceptance/recovery mechanism and therefore needs later user review before adoption; the selected checksum-output baseline and T are not changed by this report.

For each four-row PU, use complete physical domains:

    pass A: row i -> lane i
    pass B: row i -> lane (i+1 mod 4), i=0..3

Compare retained raw result bits with healthy integer comparison. For a disagreement at row i, the bad lane belongs to S_i={i,i+1 mod4}. Intersect the disagreement sets.

**Own proof under one fixed confined lane:**

- No disagreements: every row has at least one healthy owner; matching bits equal its deterministic healthy result.
- Two disagreements: the bad lane can own only its A row and its different B row. Their two adjacent cycle-edge sets intersect in that lane. Select each affected row's observation from the other owner; no third dot is needed.
- One disagreement: two suspects remain. Evaluate only that row on a lane outside S_i. That owner is healthy and supplies the result; require its valid raw pattern to match at least one retained observation, otherwise abstain.
- Unexpected disagreement pattern, empty intersection or failed valid-result contract: abstain. Do not silently generalize to a fault changing lanes between passes.

This chooses an observed healthy native value. It never subtracts M-(M-2) or projects eta into a large sum. Raw comparison distinguishes signed zeros and finite/subnormal patterns; floating equality is unsuitable for NaNs. Healthy results must satisfy an explicit finite/valid contract. An invalid faulty observation may be recovered from qualified healthy evidence, not accepted through a NaN predicate.

All products, partial reductions, conversion and numerical result production for each replica must belong to its stated complete domain. Same-owner replay, cosmetic relabeling or shared data-result arithmetic invalidates the proof. The healthy comparator/selector and retained buffers remain explicit assumptions.

**Tight logical cost:** across eight outputs/two PUs, the two passes use 16K products. One fixed (PU,lane) yields at most two disagreements globally. Two identify the bad owner; one needs only one extra row dot. Thus selective recovery is at most 17K products. If isolated row replay is unavailable, a complete third pass with each coordinate on a third distinct owner gives at most 24K.

Six-plane R4 uses 32K, so C roughly halves normal MAC products before audit/transfer costs. Against hypothetical native-wide R4's 12K, C costs 33.3% more; against the integer two-plane 16K comparator, normal products tie and selective recovery adds at most 6.25%. Different arithmetic paths make these capability scenarios, not interchangeable native timing results.

Retain two m-value data observations, original x and replay state. If native output is binary32, two eight-value observations are 64 logical bytes across two PUs, before checkpoint/control capacity. Charge two W accesses (unless real buffering supports reuse), lane dispatch, conversion/returns and selective operand access. Canonical R32 storage stays 12K bytes/G4 and no R-dot/digit traffic occurs in this MAC comparator.

**Storage is a separate obligation:** one persistent W bit can affect all repeated native evaluations coherently. Equality alone is not source validation or repair. Preserve the independent exact storage guard and proposed pre/post epoch publication discipline with no intervening rewrite. For canonical W8/R32, pre/post audits add approximately 24K/E bytes per G4 task. Those traffic and release-buffer costs belong in C's total.

**Retry and precision:** bounded replay uses a domain outside the suspected pair; it does not assume reset heals a persistent lane or independent retry success. It restores the deterministic native result, not an exact real-number Wx. Comparison is a structural predicate, not a second calibrated numerical threshold. The unchanged single T still governs the baseline checksum branch; C intentionally examines a different MAC policy and does not claim empirical quality equivalence.

**Decision:** C is a genuinely competitive comparator for a many-plane architecture, with simpler recovery arithmetic. It has less reason to win if a direct native-wide checksum path exists. It is not a new DMR/TMR concept or an adopted abandonment of checksum correction.

## 7. Six-axis comparison against tonight's strongest candidate

| Axis | Current R4/G2 wide-check candidate | A: exact/direct recovery | B: row-factored checks | C: adaptive native comparison |
|---|---|---|---|---|
| Fault coverage | Confined lane, complete support certificate; separately audited sole W/R cell. | Same support; exact finite-return envelope or qualified nonfinite erasure. | Singleton final support with all check-row partials contained; matching deterministic native kernel; revised storage tuple. | One fixed lane across two actual remaps; healthy deterministic native outputs; storage guarded separately. |
| Miscorrection/SDC | Shared recombiner escape; binary64 loss; healthy native/code mismatch OPEN. | Removes shown cancellation/absorption in verifier; cannot fix invalid support or mismatched clean arithmetic. | Matching replay gives exact rounded-output code; shared faultable combine still fatal. Copy audit must use new code. | Selects healthy bits without syndrome arithmetic; shared owners, nondeterminism or coherently damaged source defeat the contract. |
| Retry behavior | Supported exact correction or qualified replay; same lane can refail. | Replace from survivors without repeating bad arithmetic; ambiguous/nonfinite cases abstain. | Checksum result correction; separate raw-copy/R repair and bounded storage replay. | Two passes; zero extra work for two disagreements, one outside-owner dot for one; at most one selective recovery. |
| Precision / T | One preselected T; six-digit healthy bounds do not cover all faulty returns; native FP study deferred. | Exact residual compared with same T; small tolerated error stays tolerated; signed-zero bits not recovered numerically. | Encodes rounded native data; exact controller combine and same T; actual deterministic/native/output contract OPEN. | Recovers native bits; proposed structural comparison policy requires review; no new tolerance or calibrated task-quality result. |
| Storage / compute | Canonical 12 bytes/column; eight outputs use 12K hypothetical native-wide, 16K integer planes or 32K six-plane products. | Same model storage/MAC work; five-word controller accumulators and raw partial handling. | 20 bytes/column; 24K native products/eight outputs; wide check buffers and copy/audit movement. | Canonical 12 bytes/column; 16K normally, <=17K selective or <=24K full third; two data observations and charged audits. |
| Implementation | Wide operand support, foreign checks, full DAG and trustworthy repair path. | Bit decoding, multiword shifts/carries, exact recombination, unique localization and final rounding. | Native replay plus two independent copies, exact combine, revised audit/write format and placement. | Actual lane remapping, retained observations, owner-set reasoning and selective/full third execution. |

Product counts do not include storage audit, transfers, resets, native minimum shapes, controller arithmetic or command latency. No area/energy, reuse capacity or measured win follows.

**Not ranked:** signed/bounded coefficient rows can reduce clean magnitudes, but C=(sum; 1,-1,2,-2) still needs six radix-16 digits for this range. Pure +/-1 rows offer only two data slopes and cannot retain G4/r2 singleton identification. A new finite-field checksum would require residue lifting and an actual FP8 execution path; it does not solve large original-word recovery by itself. More checks/reset phases also do not repair a shared recombiner. These fail the meaningful-trade-off gate absent new capability evidence.

## 8. Checks executed and discriminating next work

Only isolated in-memory JavaScript/BigInt arithmetic fixtures ran:

| Check | Receipt |
|---|---|
| Stress large-return arithmetic | Binary64 subtractive result 0; exact survivor replacement 2. |
| Stress tiny-return arithmetic | Binary64 projection 0; exact residual integers (1,1) on 2^-149 grid. |
| Factored R4, K=1 | Two groups (3,-1,0,0),(2,5,-2,1), x=1; eight lanes × product-zero, sign inversion, accumulator-LSB-stuck1; faulty bit applied at reset/update. |
| Factored exact decoder | 24 constructed cases / 48 group decisions; 32 effectful decisions; all 24 reconstructed both intended words. Tiny ownership fixture, not native FP simulation. |
| Composite storage witness | Explicit 160-bit packets for W1=1 and0.5; Hamming distance5. No full codec/candidate campaign. |
| Adaptive remap selection | Four lane locations × four raw-return substitutions (zero, huge, subnormal, sign):16 cases,16 correct native bit vectors, maximum one selective row replay. This tests decision arithmetic, not circuit propagation. |

No FP decoder sweep, clean numerical calibration, quality evaluation, actual storage rewrite, native recovery instruction or queued experiment was executed.

**PROPOSED discriminator:** construct one complete supported instruction/ownership ledger and compare direct wide-R, six-digit R4, factored B and adaptive C. Include every product, accumulator, reduction, combine, conversion and result operation. Retain Stress's shared final-accumulator graph as a mandatory rejected control.

For A, test the exact big-return and tiny-return fixtures, original partials versus prematurely rounded checks, and a healthy native-rounding mismatch control. A must recover supported original values without treating matching-arithmetic violations as covered faults.

For B, require bit-identical healthy P_ti/y_i under the actual kernel; trace all four check-row evaluations to one check coordinate. Reject any reused partial/combiner that leaks into both checks or data. Inspect stable expanded-column sole-bit restoration and two-bit abstention only after a reviewed implementation; the proof here does not approve deferred FP validation.

For C, test zero/one/two disagreements, all-zero shared-arithmetic rejection, huge/tiny/nonfinite returns, inactive faults, same-owner replay and failed remapping. Measure selected native bits, executed products, returned/retained bytes, storage-audit cost, complete recovery and safe exhaustion separately. A source mutation must not be credited as a recovered MAC case.

**Decision change:** retain A as a direct-recovery correction comparator. Prefer B only if native FP8 replay is documented and its capacity/traffic buys a cheaper matching check path. Prefer C as the cost challenger if no efficient wide-R path exists and complete native remapping/replay is supported. If healthy determinism, ownership or independent arithmetic cannot be established, keep recovery OPEN; passing these small fixtures is not adoption evidence.

## 9. Read/write receipt

| Required main input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.6 | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| Tonight's 01 Explore | 85e76a20402bef859ac559365a0fc6e635a32d6d |
| Tonight's 02 Stress | 82208e1c8a70f49e99620ef08e400e4636b89365 |

Additional repository reads stayed within CURRENT's named workflow, cell/static-threshold notes, queue, October 9/10 syntheses and campaign README/expressly linked full synthesis. Unchanged linked blobs were checked against prior complete readings. The new October11 queue proposal bodies were read, including their complete ownership, width, storage-repair/retry and audit rules. Queue blob204c9d68923397e0a63c48390a14e7cef34d9077 keeps EXP-20261011-01/02 PROPOSED; no implementation/execution is inferred from future output paths. No unlinked historical report, source-tree or reference-directory survey was required.

This pass saves only this dated Alternatives report directly to main, with subsequent exact readback and single-file commit verification. No branch/PR, context/core/CURRENT/QUEUE change, proposal promotion, scheduler update or experiment approval is part of the pass.
