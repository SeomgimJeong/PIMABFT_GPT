# PIEC Nightly Alternative Search — Partitioned checks and operand provenance

- **Date:** 2026-10-09, Asia/Seoul.
- **Pass:** 03 Alternative Search.
- **Status:** EXPLORATORY. All mechanisms below remain PROPOSED. Conditional algebra, literature facts and recorded software evidence are distinguished; no proposal is promoted to CONFIRMED.
- **Read/write branch:** main only. Source head: [a4390f566a28c57f243b4611556f52e1f9764bca](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/a4390f566a28c57f243b4611556f52e1f9764bca).
- **Predecessors:** tonight's [01 Explore](2026-10-09_01_explore_shared_lane_checksum_recovery.md), blob 1d9b817b6e9479d2d95dbdcd024c9fa6181c8620, and [02 Stress](2026-10-09_02_stress_recovery_trigger_shared_state.md), blob d0467ba07b20061827cbb6f1afa40c80e3f64cd8, were available and read in full from main.
- **Work performed:** scoped repository reads, primary-source search, independent algebra review and small deterministic in-memory checks. No Monte Carlo campaign, simulator build, GPU calibration or server execution. Only this report is written; canonical files, CURRENT and the experiment queue are unchanged.

## 1. Decision

**A genuinely competitive alternative was found at the conditional-design level: replace dense sum/position checks by two disjoint pair checks, with a different certified lane schedule.** It preserves exact recovery of a triggered arbitrary fixed-lane fault using two retained passes, while reducing checksum-weight growth and removing the particular cross-pair floating-point absorption found by Stress. It trades away single-pass location information and some coverage outside the one-lane model. It is a candidate for comparison, not a demonstrated hardware winner.

A second useful change is architectural: independently bind original operands, checksum sources and retained records to the intended operation. This addresses Stress's shared-input and dirty-checksum-source failures, which any code over the same suspect operands can preserve. It complements lane recovery; it does not replace it.

The strongest next comparison is therefore **dense temporal recovery versus partitioned temporal recovery, with the same explicit operand/record trust boundary**. More checks, random signs or another same-state retry are not sufficient answers to the two stress weaknesses.

Confirmed boundaries are retained: checksum-based correction; OD-ECC is not reinstated; uncertain cases retry; one preselected generous metadata threshold, no runtime mean/variance calculation; no representative-value substitution. FP calibration and end-to-end quality/correction validation remain user-DEFERRED under EXP-20261008-03. No T value or new execution approval is selected.

## 2. Baseline and evidence to beat

Tonight's Explore uses four data outputs and two checks:
\[
C_d=\begin{bmatrix}1&1&1&1\\1&2&3&4\end{bmatrix},\quad
v=(y_1,y_2,y_3,y_4,z_0,z_1),\quad
H_d=[C_d\mid-I_2],\quad s=H_d\widehat v.
\]

A complete augmented observation is retained, computation is restored and repeated on a deliberately different physical ownership schedule, and a joint decoder accepts only one feasible full word. Its exact-field theorem covers one fixed confined lane with arbitrary changing error amplitudes, including checksum errors. It assumes correct common W/x/R, configuration, controller/verifier and retained evidence. It does not prove raw integer lifting, finite-FP safety or real lane routing.

Stress independently preserved that theorem but exposed:

1. **Recovery may never start.** With FP8 E5M2 operands, binary32 checksum encoding/accumulation/verification and \(y=(0,2^{25},1,0)\), a persistent multiplier-zero L2 fault loses \(y_3\). Both computed dense residuals remain zero because the large sums absorb the small contribution.
2. **Recovery may repair the wrong computation.** Shared corruption changes intended \(x_1=1\) to 11. A lane fault causes alarms, yet the joint decoder uniquely recovers the valid word for the corrupted input and correctly identifies the bad lane.
3. **Agreeing checksum replicas need correct sources.** Three different lanes using the same dirty R can unanimously agree on wrong checks and authorize a wrong data correction.

The [saved full campaign](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) used ideal independent exact-wide checksum oracles in its MAC model and did not execute these recovery paths or FP arithmetic. Its S4/G8/r3 DUE fraction is not the alarm rate of tonight's m4/r2 schedule, nor evidence that actual retry succeeds. Recorded campaign results are not rerun here.

## 3. Prior work and standards: facts, not PIEC adoption

- **Partitioning is established prior work.** Rexford and Jha's June 1994 paper, *Partitioned Encoding Schemes for Algorithm-Based Fault Tolerance in Massively Parallel Systems*, reports partitioned linear encodings with improved numerical properties and scalability. The institutional original abstract and bibliographic record were retrieved; the complete paper was not examined. This supports the motivation, not the exact code or lane certificate below. [Primary institutional record / DOI 10.1109/71.285610](https://collaborate.princeton.edu/en/publications/partitioned-encoding-schemes-for-algorithm-based-fault-tolerance-/).
- **Randomized verification needs its arithmetic assumptions.** Ji, Mascagni and Li's Gaussian Freivalds manuscript distinguishes exact-arithmetic detection from finite-FP misses related to numeric uncertainty and the projected error. That does not supply a universal floating-point or faultable-checker bound for PIEC. [Primary NIST-hosted manuscript](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=918706).
- **Exact and reproducible accumulation are different contracts.** Neal's superaccumulator paper computes exact sums before a final rounding. ReproBLAS uses binned accumulators with specified accuracy and reproducibility properties; reproducibility alone is not exact ABFT. Neither source validates a PIM lane/checksum implementation. [Neal, exact summation](https://www.cs.toronto.edu/~radford/ftp/xsum.pdf), [ReproBLAS project documentation](https://bebop.cs.berkeley.edu/reproblas/index.php).
- **End-to-end integrity has a standard precedent.** NVM Express NVM Command Set Specification revision 1.0d, §2.1.6 and §5.2.1.1, associates atomic data/metadata writes with guard and reference fields; the reference tag addresses misdirected or out-of-order transfers. This is a storage standard, not a PIM command specification. Reference: © 2008–2023 NVM Express, Inc. [Ratified specification](https://nvmexpress.org/wp-content/uploads/NVM-Express-NVM-Command-Set-Specification-1.0d-2023.12.28-Ratified.pdf).
- **Integrity checks have real costs and boundaries.** Linux documents separately attached protection metadata and verification along an I/O path, and warns that guard generation can materially affect performance. Attaching a checksum does not make its generation or reference independent. [Linux data-integrity documentation](https://docs.kernel.org/block/data-integrity.html).

The LPDDR6-PIM bank-pair PU/four-lane context comes from the version-qualified draft summarized in RESEARCH_CONTEXT, not a newly verified final PIM standard. No lane-permutation command, checksum register, access to OD-ECC storage or metadata capacity is assumed. External packet non-data bits are not an internal checksum-storage budget. No unlinked repository PDF was read.

## 4. Alternative A — Disjoint pair checks with temporal recovery

**NEW PROPOSAL.** Change the code and ownership together:
\[
C_p=\begin{bmatrix}1&1&0&0\\0&0&1&1\end{bmatrix},\quad
R_p=C_pW,\quad z_0=y_1+y_2,\quad z_1=y_3+y_4,
\quad H_p=[C_p\mid-I_2].
\]

Direct checks are still computed from intended R and x, not rebuilt from suspect outputs. Use this schedule:

| Physical lane | Pass A | Pass B |
|---|---|---|
| L0 | y1 | y2, y3 |
| L1 | y2, z1 | y4 |
| L2 | y3 | z0, z1 |
| L3 | y4, z0 | y1 |

The cross-pair placement matters. Assigning y1 and its own z0 to one lane gives parallel H columns and permits exact cancellation. A sparse C alone is not protection.

### 4.1 Conditional exact guarantee

All H columns are signed unit axes. Pass-A ranks are (1,2,1,2), and Pass-B ranks are (2,1,2,1): each equals its lane footprint size. Thus every nonzero confined lane error is detected in exact arithmetic.

Each symbol traverses a different unordered lane pair:
\[
y_1:03,\quad y_2:01,\quad y_3:02,\quad
y_4:13,\quad z_0:23,\quad z_1:12.
\]
These are all six edges of the four-lane graph. For competing lane hypotheses l and h:
\[
I_{lh}=(S_l^A\cup S_h^A)\cap(S_l^B\cup S_h^B)
\]
is empty when l=h and a singleton otherwise. Every singleton H column is nonzero. The difference between two feasible full words must lie in \(\ker H_p\) and be supported on that intersection, so it must be zero. This reuses Explore's temporal uniqueness argument with a different code; it is not a new theorem or an MDS claim.

The decoder keeps all six coordinates and their pass/lane identity, constructs a candidate for each lane hypothesis using observations outside that lane, requires common-word consistency and \(H_pu=0\), and releases only one feasible full word. No candidates or multiple distinct candidates mean abstention/recovery. It must not run the old singleton-ratio decoder.

**Deterministic check performed:** all ten lane-hypothesis intersections and eight lane ranks were checked in memory. For the valid word
\[
v=(10,20,30,40,30,70)
\]
a persistent multiplier-zero L2 produces the reference observations
\[
A=(10,20,0,40,30,70),\quad s_A=(0,-30),
\]
\[
B=(10,20,30,40,0,0),\quad s_B=(30,70).
\]
The joint candidate enumeration returned only the original v under L2. This is a small exact output-word control, not an operation-level hardware campaign.

Required assumptions remain the baseline's: one fixed confined lane, identical underlying computation in both passes, exact supported arithmetic, intact intended operands and records, actual physical routing, and a trusted decoder. Small-field recovery still means residues unless integer reconstruction is independently justified.

### 4.2 The stress witness becomes visible

Reused configuration: k=512, x entries 256; W row 2 is all 256; row 3 is 1/256 at the first entry and zero elsewhere; rows 1/4 are zero. Products, sums and stored R use binary32 ties-to-even; verification precedes output quantization. The FP8 representability premise follows the [ONNX E5M2 format definition](https://onnx.ai/onnx/technical/float8.html).

| Computed quantity | Dense checks | Pair checks |
|---|---|---|
| First R entries | (256.00390625, 512.01171875) | (256, 0.00390625) |
| Direct z | (33554432, 67108864) | (33554432, 1) |
| Clean residual | (0,0) | (0,0) |
| Residual after y3 goes from 1 to 0 | (0,0) | (0,-1) |

These values were checked with explicit binary32 rounding after each multiplication/addition. In the new Pass A, L2 owns only y3, so the same persistent multiplier-zero defect changes no checksum output in that pass. This is a matched fault comparison, not an assumption that checksum work on a faulty lane remains clean.

**What improves:** cross-pair aggregation no longer destroys this information. **What is not established:** with D=I and a residual norm giving size 1, an alarm occurs only if the selected static T is below 1. A generous T may intentionally accept the result. No T is chosen, no quality claim follows, and this is not a calibration sweep.

Pairing is a static model/group choice; it does not calculate execution-time input statistics. Group/profile validity must be reconsidered after this code change in the deferred study.

### 4.3 Costs and numerical trade-off

For the illustrative signed INT8 range [-127,127], each pair checksum operand lies in [-254,254] and needs 9 signed bits. Dense sum operands need 10 bits for [-508,508]; position-weight operands need 12 bits for [-1270,1270]. With equal k and packed minimal widths, R uses 18k versus 22k bits, approximately 18.2% fewer checksum-weight bits. Relative to four INT8 data rows, these are 56.25% and 68.75% overhead respectively.

These are raw integer operand counts, not selected FP encodings, accumulator widths, area or capacity measurements. If both implementations store R in the same aligned FP32 format, this bit saving disappears. Pairing may still reduce magnitude growth and simplify checksum encoding and verifier reductions.

Both temporal candidates compute six primary dot products and six on an alarm: result-count proxy \(6+6p\). Their alarm fractions p need not be equal. Both retain at least \(4b_y+2b_z\) first-pass bits before metadata/integrity overhead; both need restore/remap and a joint decoder. No throughput advantage follows from row counts.

With the unscaled mathematical D=I convention, the minimum lane-submatrix singular value is 1 for pair checks, compared with \(\sqrt{3-2\sqrt2}\approx0.4142\) for the baseline Pass A. This improves that particular projected-error conditioning bound. Fixed scale choices can change the comparison; the same numeric T is not automatically a matched tolerance.

### 4.4 Material losses and countercontrols

- Parallel data columns mean y1 and y2 cannot be located separately from one syndrome; likewise y3/y4. Even a simple transient may need temporal recovery. Dense checks retain stronger single-symbol location information under trusted-check assumptions.
- The full pair code has distance 2. Cross-lane errors \((M,-M,0,0)\), with correct checks, pass silently. Dense moments give \((0,-M)\) for this pattern. The pair schedule's one-fixed-lane guarantee does not cover those two-lane errors.
- Same-pair dynamic range still absorbs information: \(y=(2^{25},1,0,0)\), loss of y2, can give zero pair residual in binary32. No universal FP detector is obtained.
- A high-index isolated error loses the dense weighted check's j-fold amplification. Reusing an old absolute profile could lower alarm sensitivity.
- Shared wrong x/W/R, moving faults, retained-record damage and untrusted control remain unsolved. Logical lane tables do not establish operand movement or intermediate confinement.

**Competitive condition:** prefer this candidate if supported physical footprints really match the fixed-lane model, checksum operand width/range is a major cost, and the loss of first-pass location information and multi-lane coverage is acceptable under the eventual reliability contract. Reject it if required routing is infeasible or deferred matched-quality evaluation shows a worse useful trade-off.

## 5. Alternative B — Independently bind the intended computation

**NEW ARCHITECTURAL PROPOSAL; complementary to either code.** Move part of the protection boundary to original operands and execution identity.

Retain an expected descriptor outside the shared operand fault domain. Bind model/weight version, W/R tile identity and generation, input/operation epoch, coefficient profile, dtype/scale/rounding configuration, threshold profile, pass and mapping identity to canonical payload guards. Generate expected guards from trusted producers before exposure; check payload and identity as close to consumption as feasible. Publish retained records with their identity and guard together.

The exact fields, guard polynomial/width, storage location and trusted component are OPEN. This does not import NVMe commands into LPDDR6-PIM. Redundancy storage is a possible budget use only if actually accessible; it is not assumed free and OD-ECC is not adopted.

For immutable W and R, expected guard generation can be amortized per version. x requires a guard per submitted input. A guard over an already corrupted live payload cannot certify the intended value. Likewise, a correct guard over a stale bundle needs an independently expected epoch/tile reference to expose staleness.

### Why it addresses Stress

With W=I4 and intended x=(1,2,3,4), the corrupted shared input (11,2,3,4) encodes a perfectly valid wrong word. A protected expected guard from the original input can reject the changed payload before both passes consume it. Three replicas of dirty R do not override a failed original-source guard. Changed retained records or wrong pass identities should invalidate the recovery evidence.

This prevents those examples only if the expected reference/checker survives independently and the changed payload is distinguishable by the chosen guard. It does not catch producer semantic mistakes, arbitrary guard collisions, coherent corruption of payload and expected reference, or faults after the last check. No unconditional \(2^{-g}\) miss probability is asserted for arbitrary hardware faults.

On mismatch, invalidate dependent observations, reload an intact source/configuration and restore computation before retry. Repeating the same dirty state or merely changing lanes supplies no provenance evidence. Without a trusted source, fail rather than manufacture a new expected guard.

### Cost and threshold implications

For N protected tiles/records with g guard bits and i identity bits, one stored set costs \(N(g+i)\) bits, plus independent expected-reference storage. Verification processes the consumed bytes; streaming checks during existing transfer may avoid a second payload read, but such hardware support is unknown. A serial W scan per invocation could outweigh all checksum-row savings.

Exact bit/identity integrity is a proposed protocol validity condition, separate from numerical residual tolerance. It keeps the existing single static numerical T and checksum correction; it adds no input-statistics threshold or model-quality tolerance. It cannot remove the zero-FP-residual witness.

**Competitive condition:** useful when shared operand/metadata/retention faults are in scope and independent guard verification can be placed cheaply at an existing transfer/consumption boundary. It is a coverage improvement, not a cheaper replacement for lane recovery. If such faults are explicitly excluded in a future evaluation, retain those exclusions in the claim rather than charge this mechanism invisibly to the baseline.

## 6. Matched six-axis comparison

| Axis | Dense retained two-pass baseline | A: pair checks plus retained two-pass | B: independent provenance plus either code |
|---|---|---|---|
| Fault coverage | Arbitrary one fixed confined lane in exact supported arithmetic; includes assigned dirty checks | Same conditional lane guarantee with certified schedule; lower general code distance | Adds changed/stale/misdirected operand, metadata and record coverage where expected reference survives |
| Miscorrection / SDC | Unique exact recovery under contract; FP zero-alarm and common-state SDC remain | No supported exact wrong recovery; loses single-pass location and can miss cross-lane pair cancellation; same-pair FP loss remains | Blocks specific shared-state paths before correction; guard/reference failures and post-check faults remain |
| Retry behavior | Alarm gates full remapped pass; same original state and complete retention required | Same full pass after alarm; more dependence on joint decoding even for simple errors | Source mismatch requires invalidation/reload/restore; remap alone insufficient; ordinary compute recovery retained |
| Precision / threshold | Dense R growth, numeric absorption and FP candidate ambiguity; one static T | Smaller sums and no position coefficients; witness visible, but unchanged T is not comparable and FP recovery still unvalidated | Canonical-bit checks do not depend on benign FP rounding; numerical T remains unchanged and deferred |
| Storage / compute | Six primary/six alarm dot products; complete retention; raw INT8 example R=22k bits | Same result-count work and retention; raw example R=18k bits; actual layout/width savings OPEN | Guards, identities and independent references; byte-processing/transfer cost; immutable generation can be amortized |
| Implementation complexity | Physical full remap, restore, full-word candidate logic and trusted verifier | Same major machinery, simpler C/verifier, stricter code/schedule coupling; old scalar locator unusable | Trusted producer/reference path, canonical serialization, version lifecycle, atomic evidence publication and close-to-use checks |

All costs are symbolic or illustrative; no hardware latency, energy, FIT or quality budget was measured. Baselines must share explicit fault scope and operand/record assumptions.

## 7. Other routes searched and why they do not displace A tonight

**Random field checks / Gaussian or sign sketches.** They can trade deterministic worst-case guarantees for probabilistic detection with a trusted verifier. Exact uniform-field \(1/p\) arguments do not transfer to finite FP, an adaptive/reused probe, common dirty operands or co-lane checker errors. Dense signed unit projections still combine the \(2^{25}\) and 1 contributions in the stress witness and can absorb the latter. Offline stored projections also have R storage/width costs. They remain useful detector comparators, not a solution to the demonstrated FP loss.

**Exact/wider witness arithmetic.** This is a meaningful alternate cost point, not a complete new recovery design. For the witness, retaining adequate precision in R encoding, products, direct z, Cy and subtraction exposes dense residual (-1,-3). Upgrading only Cy after z was rounded produces clean residual (-1,-3) and faulty residual (0,0), so it can make the wrong case look better. Even exact accumulation followed by early FP32 export can lose the evidence. A sufficiently wide or exact residual contract therefore needs end-to-end accounting through comparison. Mixed-precision data-path rounding still requires the existing static T. Larger accumulators, checker cost and possible host/PIM transfer make this an important reference point for the later approved precision study; no accumulator is selected here.

**Known erasures / diagnosis then quarantine.** Knowing the failed lane reduces unknown-error ambiguity and may amortize persistent-fault recovery. But a syndrome hypothesis, repeated alarms or correct lane diagnosis in Stress does not certify original operands or exclude another fault. Wrong erasure identity can create a valid wrong word. Keep as a future policy only with an independently justified diagnosis/health contract; no extra parity is removed tonight.

**Unconditional duplicated data execution.** Exact same-operation output comparison on different lanes, followed by a third distinct-lane evaluation for disagreement, avoids aggregation loss and bypasses an alarm gate. Under one fixed confined lane and identical healthy arithmetic, at most two coordinates disagree: four rows twice cost eight data dots, with up to two targeted extra dots. This is a classical repetition comparator, not novelty; majority-based fault tolerance already has formal antecedents under a working-majority assumption. [NASA-TM-102716](https://ntrs.nasa.gov/citations/19900020649). Shared wrong operands remain invisible; near-equality under T is not exact agreement. A pure repetition replacement would also leave the confirmed checksum-correction direction, so it is an exact-model benchmark rather than a selected PIEC architecture. Real target-row replay and healthy FP determinism remain OPEN. No measured comparison with six augmented baseline dots is claimed.

Four suitable exact checks, checksum-majority recovery, and the prior night's generic remap/storage-integrity options already appear in the linked reports. Repeating them is not a new Alternative-Search finding.

## 8. Discriminating follow-up for Synthesis — PROPOSED, not executed

**Decision question:** does pair coding retain useful fault coverage while removing enough checksum width/numerical cost to beat dense coding under the same supported fault and quality contract?

1. **Exact implementation comparison:** m4/r2, the two explicit schedules, all lane/support rank and temporal intersection certificates, complete candidate sets and raw-word recovery. Use arbitrary-precision integers and GF(257) labeled residue-only. Include multiplier-zero dirty checks, changing-lane controls, cross-lane pair cancellation, multiple/no candidates and damaged records. Any wrong accepted exact word inside the stated one-fixed-lane contract rejects the implementation.
2. **Actual ownership/cost trace:** account for original and checksum operand dispatch, wider-operand splitting, intermediate accumulation/movement, resets, retained bytes and verifier isolation. Reject a proposed schedule if the actual fault footprint exceeds it. Compare packed/aligned R widths and actual command/resource occupancy; dot-product counts alone are insufficient.
3. **Provenance controls:** intended x versus x1=11; common dirty R replicas; a stale but internally consistent W/x/R bundle; a wrong pass/mapping record. Independent expected guards/identities must reject before output publication. Co-corrupt expected references and inject faults after the last check as explicitly uncovered controls.
4. **Later deferred precision/quality comparison:** dense, pair and adequately wide residual paths; include both cross-pair and same-pair absorption, finite/nonfinite arithmetic, changed C/profile validity and fault-conditioned rounding. Hold the single static acceptance policy and agreed quality/failure criteria fixed. This belongs to the user-DEFERRED GPU/large-simulator task; it is not started, approved or scheduled by this report.

Measure wrong raw acceptance, wrong accepted correction, intended-word versus corrupted-input-word recovery, safe abstention, actual recovery/refailure, checksum operand/record bits, bytes moved, healthy/alarm/reload latency and retained uncertainty. Report alarm fractions separately for each code and distinguish DUE requests from completed retry.

Prefer A only if matched evaluation shows meaningful feasible width/range or total-cost improvement without violating the chosen reliability/quality budget. Retain dense coding if lost first-pass localization or expanded multi-lane risk dominates. Include B in both if operand/record integrity is in scope, so the code comparison does not silently favor an unprotected trust assumption.

## 9. Read scope, provenance and limits

Required reads were RESEARCH_CONTEXT.md; all current 00_core files (ROADMAP.md, OPEN_QUESTIONS.md, CLAIMS_EVIDENCE.md); CURRENT.md; and both current-night predecessors. Additional content reads were limited to CURRENT's named workflow, static-threshold/host review, queue, October 8 Alternatives and Synthesis, and campaign README with its expressly delegated latest full analysis:

- [Context](../../RESEARCH_CONTEXT.md), [CURRENT](../CURRENT.md), [workflow](../../AGENT_WORKFLOW.md).
- [Roadmap](../../00_core/ROADMAP.md), [open questions](../../00_core/OPEN_QUESTIONS.md), [claims/evidence](../../00_core/CLAIMS_EVIDENCE.md).
- [Static-threshold and host/weight review](../active/2026-10-08_static_threshold_rangeguard_review.md), [queue](../../30_experiments/QUEUE.md).
- October 8 [Alternatives](2026-10-08_03_alternatives_lane_fault_reliability.md), [Synthesis including reconciliation](2026-10-08_04_summary_fault_domain_mapping.md). Their historical campaign statuses do not override the latest queue/full results.
- [Campaign README](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md), [latest full analysis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md), blob ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94.

Only scoped 00_core/nightly directory metadata and main-branch metadata were enumerated. No repository-wide content scan, historical meeting scan, unlinked design/code/PDF read or branch/PR creation was used. External facts rely on the linked primary sources and stated version/access limits. New pair-code and provenance mechanisms are proposals; partitioning, temporal recovery, checksums and repetition are not claimed novel.

**Carry-forward result:** pair checks are a real conditional competitor at the same two-check/two-pass result count; independent provenance addresses a different stress weakness. Neither establishes a final PIEC implementation or an FP safety/performance result.
