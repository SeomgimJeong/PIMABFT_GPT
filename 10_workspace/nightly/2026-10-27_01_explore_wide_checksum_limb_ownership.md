# PIEC Explore — wide checksum execution and complete limb ownership

- Date: **2026-10-27, Asia/Seoul**; trigger: 2026-10-27 02:56:06 UTC.
- Repository: **SeomgimJeong/PIMABFT_GPT / main**. Read head: `40ffc62668d4530cd6de4ccc4f906c601768c388`.
- Status: **EXPLORE / conditional mathematics and PROPOSED architecture comparisons**. No proposal becomes CONFIRMED.
- Single primary question: **Can wide r=3 checksum coefficients execute on narrow MAC lanes without turning one permanent physical lane fault into multiple augmented-symbol errors?**

## 1. Finding and priority

This is a direct implementation gate for CURRENT's first priority: group-local SECDED before diagnosis and one-erasure correction plus two additional error rejections afterward. The code counts **three checksum result symbols**; the actual execution can require more narrow dot products, wider reconstruction and additional faultable visits.

For an exact signed-integer comparison, a radix128 representation uses signed8-compatible lower digits0…127 and a signed8 top digit. Positive moment coefficients for G29/G32 require **2/3/3 narrow dot products**, eight total, to construct three check results. Those eight constituents do not create eight independent ABFT equations.

**Conditional result:** both serial per-check execution and parallel2/3/3 owner sets can preserve one-symbol-per-physical-fault support, provided the *complete physical owner sets of different final data/check symbols are disjoint*. Singleton ownership is sufficient, but not necessary. Every partial, carry, reconstruction, retained-state update and return must be included.

The decisive failure is a shared faultable reconstruction MAC. One permanent error there can corrupt all three checks after all limb dots completed correctly, and a radius-one r3 decoder can then corrupt healthy data while passing all equations.

This pass derives an exact decomposition, range and cost ledgers, two proposed containment schedules and minimal failure examples. It does not select an integer replacement for the initial FP8 direction, establish native LP6 wide reconstruction, or run deferred FP/T/quality work.

## 2. Source-backed baseline

- [RESEARCH_CONTEXT v0.12](../../RESEARCH_CONTEXT.md), D20–D24, and [CURRENT](../CURRENT.md): exactly one permanent physical MAC lane among all participating PUs, fixed across full GEMV data/check reuse; whole-PU failure is not the immediate primary target. W/R raw single-cell cases remain a separate branch.
- [October23 precision/objective note, §§3–8](../active/2026-10-23_checksum_precision_partial_verification.md): r=3 logical checksum rows per group; stored R widths13–17 and wider, including mixed rows; coefficient, accumulator and syndrome widths are distinct. Exact G30 signed-W8 positive checks need13/17/22-bit coefficients. Physical r3 layouts29+3,32+3,time sharing and pooled32+8 are comparison candidates.
- [Dimension/reuse note, §§1–3,7–8](../active/2026-10-22_single_lane_gemv_reuse.md): LP6 draft examples include four output MAC lanes per PU and a W8A8 B8 block. K updates into the same output do not multiply its final symbol count; K partitioning/reconstruction can change ownership. The report does not prove a signed-INT8 native mode, arbitrary row dispatch, wide accumulator, or cross-PU checker path.
- [Lane-reuse source explanation, §§5–7](../active/2026-10-23_lane_reuse_explained_and_sources.md) records LP6 four-row partial dots and IR/OR reuse, and HBM sixteen partial sums per output. These are existing execution references, not adoption of this limb schedule.
- [Group-size handoff, §§2–4](../active/2026-10-13_group_size_guarantees_and_cost.md) requires whole storage/compute/movement/recovery cost and complete widened-limb/reconstruction footprints. Historical r2 storage tables are not r3 measurements.
- [Intermediate-check note, §§1–3](../active/2026-10-22_multistage_abft_checksum_reuse.md) and [PuM operation map, §§6–7](../active/2026-10-21_pum_operations_erasure_abft_handoff.md) require matched progress, source/reference integrity, full carry/copy/reduction paths and actual restoration.

Shared x, metadata, ordinary control and verifier retain declared healthy/separately protected boundaries. The initial FP8 direction, checksum correction/retry and **one preselected static metadata T** remain. No runtime statistics, representative-value correction, extra compulsory tolerance, fault-scope expansion or empirical FP/T/quality calibration is introduced.

### Relevant primary literature

BISMO expresses signed integer matrix multiplication as weighted binary products, including negative sign-bit weights (§II/Algorithm1). Its execution unit explicitly shifts/optionally negates partial products and accumulates them at a separately configured width (§III-A2/Fig.4). Computation, result buffering and transfer are distinct stages. These support explicit precision-work accounting, not native PIM containment or byte-MAC throughput. [Umuroglu et al., *BISMO*, arXiv v1 June22,2018, PDF pp.2–4](https://arxiv.org/pdf/1806.08862).

SIMDRAM repeats a one-bit microprogram for a multi-bit operation and maintains intermediate/carry state (§4.2.3); its evaluated design limits floating point and cross-bitline movement (§5.6). This supports charging precision-dependent work and state, not the byte-digit implementation below or universal column independence. [Hajinazar et al., *SIMDRAM*, extended-paper v1 May26,2021](https://arxiv.org/html/2105.12839v1).

The following decomposition, containment proofs, counts and proposals are this pass's analysis. No novelty claim is made.

## 3. Exact reference: three logical checks, several narrow dots

Use signed integer W,x∈[-128,127] as a correctness reference, **not a datatype adoption**:

$$
y=Wx,\qquad C_{:,i}=(1,i,i^2)^T,\quad i=1,\ldots,G,
\qquad R=CW,\quad z=Rx.
$$

This positive moment code is full-spark over characteristic zero when checks are included in H=[C|-I3]. Its entries are nonzero; two-data minors are v-u, (v-u)(u+v), uv(v-u); three-data determinants are Vandermonde products. Thus the ordinary exact distance-four claims apply only after the execution/representation contracts also hold.

For one stored coefficient R_k, choose L narrow digits:

$$
R_k=\sum_{h=0}^{L-2}128^h u_{h,k}
     +128^{L-1}v_k,\qquad
u_{h,k}\in[0,127],\quad v_k\in[-128,127].
$$

Every digit is exactly representable by a signed8 operand. Repeated **Euclidean remainder and floor division** gives the lower nonnegative digits and final signed top; truncating division/remainder for negative values is not interchangeable.

L digits cover the contiguous interval[-2^(7L),2^(7L)-1], equivalent to signed width7L+1. A full signed-b_R domain is covered by

$$
L=\max\left(1,\ 1+\left\lceil\frac{b_R-8}{7}\right\rceil\right).
$$

| Full signed coefficient width | L narrow dots | Top-digit range |
| ---: | ---: | --- |
| 13 | 2 | -32…31 |
| 17 | 3 | -4…3 |
| 18 | 3 | -8…7 |
| 21 | 3 | -64…63 |
| 22 | 3 | -128…127 |

For row a, let D_a,h be its pre-encoded digit row, and compute

$$
P_{a,h}=\sum_{k=0}^{K-1}D_{a,h,k}x_k,\qquad
z_a=\sum_{h=0}^{L_a-1}128^h P_{a,h}.
$$

Exact distributivity proves z_a=R_a x. All limb-dot accumulations and the shifted sum must be exact at their declared range. R is generated from the pristine W before fault injection; the digit rows are another representation of that reference, not checks generated from observed faulty y.

For the positive code, let A_a=Σ_i C_a,i. Coefficient extrema are[-128A_a,127A_a]:

| G | A0/A1/A2 | Exact R bits | L0/L1/L2 |
| ---: | --- | --- | --- |
| 24 | 24/300/4900 | 13/17/21 | 2/3/3 |
| 29 | 29/435/8555 | 13/17/22 | 2/3/3 |
| 32 | 32/528/11440 | 13/18/22 | 2/3/3 |

The G24 row supports a reserve-eight-lane comparison below. None is a final code/precision choice.

### Why “ceil(bits/8) signed limbs” is unsafe without a range proof

Two radix256 digits both constrained to signed8 span[-32896,32639], not the usual complete signed16 interval. +32767 is not representable by those two digits; one balanced representation needs(-1,-128,1), since -1-128×256+256²=32767.

Standard low unsigned-byte digits would solve a different operand-sign problem. A native unsigned×signed mode, offset correction or range-restricted balanced representation may be useful alternatives, but none is supplied by the width label alone. Radix128 is an auditable comparison, not a global minimum-pass encoding.

The13–17 sweep is consequently not a smooth execution-cost curve: with this full-domain representation13–15 bits use two digits, while16–17 use three. Reducing18 to17 bits may save packed storage without removing a dot product. Actual tensor ranges and another valid native representation can change these boundaries.

### Why eight limb rows are not eight independent equations

Digit extraction is not a fixed linear function of W across all values. Even for an ordinary sum, low7(127+1)=0, whereas low7(127)+low7(1)=128; carry matters. Therefore each D_a,h generally is not C'_a,h W for a fixed output-coefficient row C'_a,h.

The limb dots become the three intended checks only after their weighted reconstruction. Individual limbs cannot be declared extra independent output checks without an additional invariant/reference proof. The augmented final code still has G data symbols and **three** checksum symbols.


## 4. Whole-codeword ownership, including reconstruction

For final augmented coordinate j, let S_g,j contain **every faultable physical MAC owner** contributing anywhere in group g: source staging under that fault domain, all products, K tiles, limb accumulations, carry/reconstruction, retained-state updates and result return. Trusted host/verifier functions are excluded only as an explicit boundary, not because they are called a checker.

For a permanent faulty lane f, define

$$
F_{g,f}=\{j:f\in S_{g,j}\},\qquad q_{g,f}=|F_{g,f}|.
$$

A sufficient arbitrary-within-owner containment condition is

$$
S_{g,j}\cap S_{g,k}=\varnothing\quad(j\ne k),
\qquad\text{hence }q_{g,f}\le1.
$$

A final symbol may have several physical owners. The sets must be disjoint **between** symbols; they need not be singletons. One faulty lane can corrupt several products/limbs of one check and still cause only one final-symbol error, although its magnitude may be much larger.

The rule includes data. A y output assembled across SIMD lanes has a multi-owner S_y;32 output register slots do not prove32 disjoint data paths. In the source HBM inner-product reference, final-output owner sets can overlap within a PU even though only one physical lane is faulty. The direct data-owner layouts below are conditional alternatives, not native HBM claims.

Reuse across different independent groups is permitted: the same f stays defective across all M/K/check visits, but each group's support is evaluated separately. Reassigning one lane to two symbols *within the same group lifetime* breaks containment even when the visits occur at different times.

### 4.1 PROPOSED serial schedule: three exclusive check owners

Use G distinct complete data paths and checker lanes c0,c1,c2. Checker c_a computes all L_a digit dots for check a and uses a private qualified wide reconstruction path. Data and all partials remain uncommitted until final checks are ready.

| Logical service phase | Data paths | c0, check0 | c1, check1 | c2, check2 |
| --- | --- | --- | --- | --- |
| 0 | Compute/retain y | P0,0 | P1,0 | P2,0 |
| 1 | Retain | P0,1 | P1,1 | P2,1 |
| 2 | Retain | No third dot | P1,2 | P2,2 |
| Reconstruction/verification | Qualified Cy gather | Private z0 | Private z1 | Private z2 |

A phase denotes one K-term dot service in an idealized resource ledger, not a native instruction or latency. Reset a limb accumulator before reuse; preserve the separate wide z_a state and valid partials. Do not accidentally add old limb contributions twice or treat the idle c0 slot as a third independent check.

G29+3 fits32 exclusive complete paths in count; G32+3 needs35. Private reconstruction may require additional wide state/adder/carry support. An8-bit operand MAC does not provide that support automatically.

### 4.2 PROPOSED parallel schedule: eight checker owners, still r=3

For32 complete data paths d0…d31, use eight added checker lanes:

| Final symbol | Limb-owner allocation | Complete set obligation |
| --- | --- | --- |
| z0 | c0,c1 | Both limbs plus its merge/return stay within S_z0 |
| z1 | c2,c3,c4 | Three limbs plus its merge/return stay within S_z1 |
| z2 | c5,c6,c7 | Three limbs plus its merge/return stay within S_z2 |

All S_z sets must remain disjoint from each other and every S_y. Reconstruction can be private to each set, or performed by an explicitly trusted host/verifier with separately charged traffic. A shared *faultable* merger belongs to every affected S_z and is not allowed by this sufficient contract.

This gives a new r3 use of the allowed32+8 physical candidate: eight constituent dots can run concurrently when coefficient/input delivery permits. It does not turn eight physical lanes into eight equations, inherit a historical r2 local/pair/global result, or prove a native five-lane PU. With one added checker per each of eight PUs, limb rows would need bank placement, common x delivery and cross-PU collection compatible with their assigned check row.

The resource-only service lower bound is one dot window for all eight limbs versus three windows on three serial check owners. Memory ports, bank conflicts, commands, merge, Cy gather and raw returns can erase that advantage; no performance gain is measured here.

### 4.3 Minimal in-scope shared-merge failure

Consider a comparison layout with G28 data owners, three healthy limb-MAC owners and one reserved physical MAC lane f used only for final reconstruction adds:32 lanes total. Every true data/check result and limb partial is zero. Let f have a permanent final-add +1 proxy (for example, a faulty carry-in in this reconstruction use). Pad with add-zero where needed so every check's final reconstruction uses f once.

Then the observed checks are z_hat=(1,1,1), while y_hat=0. For C's data locator i=1,

$$
s=C\widehat y-\widehat z=(-1,-1,-1)^T=-h_1.
$$

A one-symbol decoder subtracts δ=-1 from healthy y1, making it1. The wrong vector now has y1=1 and checks(1,1,1), so **all three equations pass**.

**Classification:** one fixed physical MAC/reconstruction-path fault reused for three check coordinates; a current-scope arithmetic proxy, not a measured gate fault or new whole-PU/control target. It violates q≤1 and therefore does not contradict exact SECDED's two-symbol rejection theorem. It shows why checking the limb dots before a shared final merge is insufficient. Actual fault-catalogue reachability remains OPEN.

In the disjoint serial/parallel proposals, the corresponding private reconstruction fault reaches only one check coordinate. That preserves the symbol-count premise if its returned value also stays in the declared arithmetic envelope.

## 5. Widths: normal limb dots, normal checks and faulty words differ

### 5.1 Normal limb accumulation

For signed x8, lower digits0…127 give

$$
P_{\rm low}\in[-16256K,16129K].
$$

Allowing the full signed8 top digit gives

$$
P_{\rm top}\in[-16256K,16384K].
$$

At K4096 these are[-66584576,66064384] and[-66584576,67108864]. Signed28 is sufficient for this conservative healthy envelope; the actual top digit may be narrower in a given row profile.

A hypothetical signed32 limb accumulator covers unrestricted signed8 products through K131071. At K131072, -128×-128 repeated can reach positive2^31. This is a universal bound, not a claim that every checksum digit of these profiles attains it, or that the native device exposes signed32 accumulation.

### 5.2 Normal full checks need more than the limb accumulators

For the positive code at K4096,

$$
z_a\in[-66584576A_a,\ 67108864A_a].
$$

| G | Maximum positive z0/z1/z2 | Minimum signed widths |
| ---: | --- | --- |
| 29 | 1946157056 /29192355840 /574116331520 | 32/36/41 |
| 32 | 2147483648 /35433480192 /767725404160 | 33/37/41 |

At G32, even the first healthy check can exceed signed32. Splitting coefficients makes each narrow multiply feasible in the reference; it does not remove the wide reconstruction requirement.

### 5.3 Faulted limb words require an explicit return envelope

Suppose the narrow MAC returns a signed32 word and a faulty owner may corrupt every limb word it owns. With **trusted exact reconstruction**, define

$$
U_2=1+128=129,\qquad U_3=1+128+16384=16513.
$$

The conservative magnitude bound for a reconstructed check is U_L×2^31. Two limbs require signed40, three require signed47. Thus healthy widths32…41 are not sufficient bounds for the faulted reconstruction envelope.

For G32, conservatively bounding each received data result by the signed32 word range gives the following inequalities. Bounding all word ranges is not adoption of simultaneous multi-lane faults:

$
|s_0|\le2^{31}(32+129),\quad
|s_1|\le2^{31}(528+16513),\quad
|s_2|\le2^{31}(11440+16513).
$$

Signed widths40/47/47 suffice for those conservative syndrome bounds. For a data locator i≤32, the linear checks

$$
s_1-i s_0,\qquad s_2-i^2s_0
$$

need at most47/50 signed bits under the same envelope. Signed64 can implement these particular linear tests and limb shifts **after widening operands before shifting**. Quadratic syndrome tests such as s1²=s0s2 can exceed64 and are unnecessary here.

If a private faulty reconstructor may instead return any signed40/47-bit word, use that larger declared format envelope: syndrome bounds need41/48/48 bits and the linear tests at most48/51. An unrestricted faulty64-bit check return is a different contract; the preceding64-bit safety statement does not cover it. Native format limiting, sign extension and verifier protection remain OPEN.

### 5.4 Wrapping checks into32 bits changes the code

Rational full-spark is not a proof over the ring modulo2^32. For δ=2^31,

$$
\delta(1,1,1)^T\equiv\delta(1,3,9)^T\pmod{2^{32}}.
$$

Single errors at the two odd data locators1 and3 have identical wrapped syndromes. A native accumulator bit31 flip at pristine zero produces δ=-2^31, with that same residue. In a comparison implementation that selects locator1 for this syndrome, a true error at locator3 can be miscorrected into two erroneous data words, with all wrapped checks passing.

**Classification:** single accumulator-bit/lane proxy in either of two alternative one-fault executions. This is a **syndrome-only location alias**, not an impossibility result for a decoder supplied with additional trusted output-range/value information. Such information could reject these extreme words. It establishes that retaining low32 bits and reusing the rational decoder is not automatically safe. A larger T cannot restore discarded location information.

Compute the intended wide Cy-z, declare all wrap/saturation behavior, and verify the actual code/arithmetic contract. Do not quietly turn the integer reference into a modulo implementation.


## 6. Storage, work and physical-resource comparisons

For M4096 and the same fixed2/3/3 digit allocation in every group, including the tail:

- J=ceil(M/G).
- Logical checksum rows=3J.
- Materialized signed8 digit rows=8J.
- Useful narrow numerical work=(M+8J)K scalar MAC terms.
- Ideal logical R payload=KJΣ_a b_R,a bits.
- Materialized digit payload=64KJ bits.

Choose whether packed R is unpacked during execution or digit rows are materialized as the canonical execution representation. Keeping both requires both storage and version/provenance costs. “R8 digit rows” does not mean truncating three wide coefficients to8 bits.

| Integer reference candidate | Total physical lanes /checker lanes | J | Logical check rows | Physical R8 digit rows | Ideal packed R/W8 | Materialized digit R/W8 | Useful narrow work |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Reserve serial29+3 | 32 /3 | 142 | 426 | 1136 | 22.5342% | 27.7344% | 5232K |
| Add3, serial32+3 | 35 /3 | 128 | 384 | 1024 | 20.7031% | 25.0000% | 5120K |
| Add8, parallel32+8 | 40 /8 | 128 | 384 | 1024 | 20.7031% | 25.0000% | 5120K |
| Reserve8, parallel24+8 | 32 /8 | 171 | 513 | 1368 | 26.6144% | 33.3984% | 5464K |

For M=K=4096, W8 is16MiB. Materialized digits occupy4.4375MiB for serialG29,4MiB for either G32 candidate, and5.34375MiB for reserveG24. Padding, metadata, protection, replicas, retained outputs, source copies and scratch are additional.

The G29 tail has7 data outputs. A separate minimal tail profile can use seven digit rows instead of eight, giving1135 total rather than1136. That optimization, its metadata and dispatch rules are not assumed in the fixed-profile table. G24's tail16 still uses eight digits in this representation.

The1024 physical R8 rows in the new G32 r3 candidate are not the historical1024 logical R32 rows in a local/pair/global32+8 comparison. Policy, encoding and coefficient width differ; the numerical coincidence in row counts is not a reused measurement.

### What these counts leave open

1. **Same work, different parallelism.** Serial and parallel G32 both execute eight checksum dots. Fixed-map group service requires at least the longest three-dot checker chain in the serial reference and one dot window for fully parallel limbs, before merge/transport. This is a per-group resource comparison, not a native throughput law. Pipeline scheduling, owner reassignment between different groups and buffers can change utilization; banks and command bandwidth can dominate.
2. **Three returns need private merging.** Serial execution can return only three completed check words if a qualified private wide merger exists. Trusted-host reconstruction instead exports eight limb partial words; the parallel candidate commonly does so too. Count format width, readout/gather and barriers. Three equations are not necessarily three transferred words.
3. **Added lanes are not added die-area percentages.** Adding3 or8 to a32-lane reference gives lane-count ratios9.375% or25%. Wide private state/adder, coefficient delivery and routing also matter; neither ratio is a die-area result.
4. **K grows costs and range.** It multiplies W/R reads, digit work and returned/checkpoint traffic, and grows accumulation range. It does not create extra final symbols if complete output ownership remains fixed.
5. **Native access remains a gate.** The LP6 draft's W8A8 B8 example does not supply arbitrary digit-row bank placement, simultaneous checker reads, operand-sign semantics, private wide carry or cross-PU gathering. Reconcile proposed addresses, IR/OR state, commands and actual formats before ranking the candidates.

## 7. Relation to SECDED, diagnosis and intermediate checking

### Final-symbol decoding

After exact reconstruction, s=C y_hat-z_hat and H=[C|-I3] are unchanged. Under the disjoint-set condition, one fixed physical lane may produce many bad native products/partials but affects at most one augmented coordinate in each group. Exact full-spark then supports one-symbol correction and rejection of two symbol errors.

The result is conditional on complete ownership and the declared arithmetic envelope. It is not validated by small coefficient payload, a final zero residual alone, or a final-output-flip test that omits reconstruction.

### Physical diagnosis is a separate obligation

A checksum syndrome identifying z_a does not identify which owner inside S_z_a failed. A final error128 can come from limb0 error128 or limb1 error1. In the parallel candidate, the physical ID therefore cannot be inferred from the final checksum coordinate alone.

The source handoff still requires **independent trustworthy physical ID, current mapping and validity**. With such an ID f, translate it through all current limb/merge/return visits. If it reaches only z_a, e=1 is that check; if it reaches a data coordinate, erase that one; if no coordinate visits f, erase nothing. If several coordinates visit f, do not label them one erasure.

For the requested e=1,t=0,u=2 policy, choose L_f with kernel span(h_f). Fill only the known erased coordinate when L_f s=0; reject otherwise. Any one/two additional unknown coordinates outside it cannot have zero projection because that would make at most three augmented columns dependent. Correcting an additional unknown after projection changes the policy and loses the DED2 promise.

Native physical diagnosis and validity remain OPEN. The proposed parallel sets enlarge possible physical causes of a check error; they do not grant a gold fault classifier.

### K-prefix checks versus digit phases

For a matched completed input prefix S, the same digit rows can form

$$
P_{a,h,S}=\sum_{k\in S}D_{a,h,k}x_k,\qquad
z_{a,S}=\sum_h128^hP_{a,h,S},\qquad
C a_S=z_S.
$$

But finishing low digit h=0 for the whole K does not complete an input prefix of R x. Its missing high-digit terms are not rounding noise or a zero contribution. In the serial schedule, all three full checks are not available in phase0/1; do not invoke r3 SECDED there.

Selected earlier detection or additional limb invariants may be studied, but require their own expectations, capture, precision and recovery contract. They do not arise merely because canonical R was encoded once. A last faulty merge or result movement after a partial check still needs a final observation.

## 8. PuM, stored cells and FP boundaries

BISMO's binary-plane operations and the byte-MAC digit counts above are different cost units. A PuM implementation must count actual MAJ/NOT/copy/bit-plane operations, carry state, reduction/migration and scratch restoration. SIMDRAM's integer/fixed-point and movement limitations are not evidence that this byte-MAC schedule runs natively in the array.

For the user's PuM corrected-event objective, trace each proposed operation/migration fault through all digit planes to final data/check symbols. Several bad internal bits may remain one final z_a, while shared scratch, carry or movement can fan into several symbols. A column name alone does not prove disjoint S sets. Report success only when every affected group in an event is safely recovered; do not equate one repaired limb with one corrected event.

A raw stored-bit fault in a materialized D_a,h,k changes the encoded R value and then the relevant check result by its signed weighted contribution times x_k. Its physical byte/bit position and representation must be recorded under the existing W/R single-cell branch. Output/check correction does not repair those stored digit bytes; the fault persists until genuine repair, and same-cell recurrence after rewrite remains separate. Do not regenerate trusted R/digits from corrupted W or observed y.

**The integer proof does not implement FP8.** Integer digit values and signed8 encodings are not automatically native FP8 operands; splitting raw exponent/mantissa bits does not prove numeric equality. A valid fixed-point scaling could preserve the algebra only with an explicit representable range, scale and rounding model. Reordering weighted limb accumulation in FP generally changes where rounding occurs.

Preserve the initial FP8 direction and one static metadata T. No threshold value, extra runtime statistical threshold, compulsory two-tolerance policy, task-quality claim or FP correction result is selected. Empirical numerical/quality work remains user-DEFERRED. A wider coefficient representation does not by itself prove safe FP reconstruction, diagnosis or correction.

## 9. Assumptions, unresolved risks and next decisive work

| Gate | Current status / required evidence |
| --- | --- |
| Exact integer reference | Algebra and bounded arithmetic checked here; not a datatype adoption |
| Signed narrow-MAC kernel | Assumed for comparison; actual native signedness, accumulation, rounding and saturation must be specified |
| R/digit provenance | Generated from pristine W/version; actual stored representation, bit packing and repair authority remain OPEN |
| Complete disjoint owner sets | Conditional serial/parallel constructions; native task/limb/merge/return graph unverified |
| Wide reconstruction/verifier | Exact declared envelopes required; private hardware or trusted-host assembly and costs OPEN |
| Physical first diagnosis | Final syndrome gives a symbol, not necessarily a physical limb owner; independent qualification OPEN |
| Checkpoints/retry | Matching source/prefix, accumulator reset, retained partials and no double accumulation; persistent bad lane needs qualified fallback |
| Healthy x/verifier/metadata/control | Declared boundaries, not implementations proved by ABFT |
| Native PuM operation/migration support | Concrete catalogue, bit-plane/state/return trace needed; no universal coverage claim |
| FP8/T/quality | Initial direction preserved; native semantics and empirical calibration remain DEFERRED |

**PROPOSED next gates, unexecuted:**

1. Choose one actual narrow-MAC arithmetic/profile and trace a full G29 serial and G32 parallel2/3/3 group, including every reset, carry, coefficient fetch, return and final merge. Reject the profile if any physical MAC owner appears in two final-symbol sets. Record native feasibility and real source/return traffic before latency ranking.
2. Qualify the declared word envelope with operation-level lane faults across K tiles, digit phases and private/shared reconstruction. Track wrong publication, miscorrection, detected rejection, physical-ID ambiguity and recovery completion separately. The shared-merge and wrapped-syndrome witnesses are mandatory negative comparisons, not new primary control faults.
3. Reconcile a selected fixed-point/FP numerical design with the existing one-T direction. Keep empirical FP/T/quality calibration deferred; exact integer decomposition is a reference proof, not that evidence.

No new EXP ID, queue status, canonical decision, schedule or heavy job is changed. A useful result of the next native trace could be that trusted-host assembly is required, that the parallel pool's traffic negates its resource advantage, or that a different arithmetic representation is preferable. None is selected here.


## 10. What was checked in this Explore pass

Only lightweight in-memory arithmetic and set checks were executed:

- **6692864 coefficient decompositions**, exhausting the full signed domains for b_R={13,17,18,21,22}. Every lower digit was0…127, the top digit was signed8, and weighted reconstruction equaled the original coefficient.
- **108 deterministic GEMV fixtures /324 check-row identities**, G={24,29,32}, K={1,8,32,4096}, three fixed W patterns and three fixed x patterns. Direct R x, weighted digit-dot reconstruction and C y agreed exactly. Patterns included signed endpoints and deterministic strides; no random/physical rate was inferred.
- Four proposed disjoint ownership graphs, totaling139 possible physical owner IDs, had q≤1 by explicit final-symbol membership. The shared-merge G28 graph had q=3 for its reserved merger. These are graph audits, not injected hardware faults.
- The shared-merge wrong-codeword witness and wrapped odd-locator alias/incorrect correction were checked. Exact coefficient, healthy/faulted range and cost arithmetic were checked independently.

The decomposition and fixture arithmetic remained below JavaScript's exact-integer limit; modular witnesses and large bound computations used BigInt. Widened shifts were represented by arithmetic multiplication, not truncating32-bit JavaScript shift operators. No performance timing claim follows from this tooling.

Compact reproduction of the coefficient encoding:

```javascript
function digits(R, bits) {
  const L = Math.max(1, 1 + Math.ceil((bits - 8) / 7));
  const out = [];
  let t = R;
  for (let h = 0; h < L - 1; ++h) {
    const d = ((t % 128) + 128) % 128; // Euclidean remainder
    out.push(d);
    t = (t - d) / 128;
  }
  out.push(t); // require -128 <= t <= 127
  return out;
}
// Check sum_h digits(R,b)[h] * 128**h === R.
// For each row, compute each digit dot independently, then reconstruct.
// Use sufficient integer width before multiply/shift/add.
```

These checks establish the stated bounded arithmetic and conditional graph facts. They are **not** a native LPDDR6/PuM fault campaign, a realistic permanent-gate catalogue, FP8 simulation, threshold calibration, quality study or measured area/throughput/energy result.

Existing completed software evidence remains as recorded in context/CURRENT; no campaign README, run artifact or validator was reread or rerun. No conclusion is drawn about unlinked intervening nightly files, experiment changes or scheduler activation.

## 11. Scoped main-source ledger

The required context, all three files in the00_core listing, and CURRENT were read first. Then only the CURRENT-named research sections below and the operational AGENT_WORKFLOW named by context/CURRENT were read. No professor meeting is currently linked as relevant. No whole-repository, historical nightly, queue-body, meeting, design or reference-directory scan was performed.

The context/core/CURRENT blob identities match the previous day as recorded in this thread; that is an input-identity observation, not an intervening-history review. Links below are pinned to the main read head. Required bodies and workflow were read in full; linked section scopes are explicit. The claims/evidence core file remains a stub.

| Source | Reading scope | Git blob SHA |
| --- | --- | --- |
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/RESEARCH_CONTEXT.md) | Full required input | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/00_core/CLAIMS_EVIDENCE.md) | Full required input | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/00_core/OPEN_QUESTIONS.md) | Full required input | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/00_core/ROADMAP.md) | Full required input | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/CURRENT.md) | Full required input | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/AGENT_WORKFLOW.md) | Full operational workflow | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-23_checksum_precision_partial_verification.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-23_checksum_precision_partial_verification.md) | §§3–8 | `318347cb790f743335648d810088f3efedc1b269` |
| [10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md) | §§5–7 | `05e8e5e03f96612c19ab3a92fabfae8ca047f336` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-22_single_lane_gemv_reuse.md) | §§1–3,7–8 | `73014537aa3810fa233d674dea896055c5752b8c` |
| [10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md) | §§1–3 | `01e7b48026b26195fd7e475be78742367e6220a6` |
| [10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md) | §§6–7 | `0242cab5d7eefde128060961e0256f57f00d626b` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40ffc62668d4530cd6de4ccc4f906c601768c388/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | §§2–4 | `f76965787673eabe286072f415fd53c2c9497490` |

Main advanced during drafting from 40ffc62668d4530cd6de4ccc4f906c601768c388 to 80fa9945ee5b2e71b35f56f5284ed2d9f2003872. All12 scoped source blobs were fetched again on main and matched this ledger; concurrent unlinked contents were preserved without rescanning them.

Only this new dated report is published. Context, core, CURRENT, queue, older reports, artifacts and schedules are unchanged by this pass. No branch or pull request is created; successful publication requires a direct-main commit and exact readback.
