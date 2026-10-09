# 2026-10-10 — Alternative Search: verify the consumer path, not just stored weights

**Pass:** 03 Alternative Search, 05:00 Asia/Seoul  
**Repository / branch:** SeomgimJeong/PIMABFT_GPT / main  
**Read baseline:** main at b9867116ab0cfaeeb0101a224a2954a37d1e862b  
**Status:** RESEARCH / PROPOSED. No new CONFIRMED claim, implementation, hardware capability, FP threshold value, or heavy-experiment approval.

## Decision

**A genuinely competitive alternative was found, conditionally:** keep checksum correction, but make the recovery contract certify **the intended computation at the actual consumer boundary**. The leading implementation choices are an independent expected-output projection and final-consumer coordinate/byte binding. A weight-independent selector-signature row is a smaller, narrower third option worth a discriminating test.

These alternatives change coverage or cost rather than merely increasing the number of ordinary checksum rows. They address tonight's exact case in which pristine weights, correct original references, successful physical readback, and a correct publication protocol still feed the wrong columns through a persistent shared selector. Their competitiveness is architectural, not a measured latency/area/energy win. Feasibility in LPDDR6-PIM remains open.

The strongest new low-cost question is whether **one selector signature per actual shared selector domain** can detect coherent delivery faults more cheaply than moving all expected checksum computation outside PIM. For stronger deterministic selector coverage, an independently scheduled identity check at the final operand latch is preferable if that boundary can carry protected identity.

## Inputs and boundaries

Read from main: RESEARCH_CONTEXT.md; all three files in 00_core/ (ROADMAP.md, OPEN_QUESTIONS.md, CLAIMS_EVIDENCE.md); 10_workspace/CURRENT.md; tonight's [01 Explore](2026-10-10_01_explore_persistent_weight_repair.md) and [02 Stress](2026-10-10_02_stress_verified_storage_consumption.md).

CURRENT is last checked October 8; it is a handoff, not evidence that tonight's work is absent. Additional relevant reads were its named AGENT_WORKFLOW.md, static-threshold review, experiment queue, and campaign README with its linked FULL_RESULTS_2026-10-08.md. No unlinked historical report bodies, meeting directories, or broad repository content scan were needed. The queue's October 9 provenance proposal was read as a proposal, not an executed result.

Key input blob SHAs:

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 30fb8d4ea721a3ef8c28a27a2550e7e8bc86d3ee |
| CURRENT.md | c141c47342d016c1b5ce2cf4437c5e670e9410ac |
| Tonight's 01 | d40c9e490b100e35f8c3226eece13640adceb437 |
| Tonight's 02 | d720a5a3338c81926323143777a9224ddc436845 |

Preserve the confirmed direction: checksum correction when sufficiently safe; otherwise retry; one preselected static metadata T, with no runtime input/weight statistics, compulsory second numerical tolerance, or representative-value substitution. FP calibration, task quality and correction validation stay deferred. Exact guards are protocol validity checks, not another numerical tolerance. OD-ECC is not adopted, RowHammer remains excluded, and no LPDDR6-PIM selector-remap command, monitor, spare capacity or independent checksum engine is assumed to exist.

## What the present candidate does and does not certify

Tonight's Explore prefers independent original W/R reload into quiesced staging, truthful cell readback, and atomic verified publication. It distinguishes original model version from publication epoch and correctly refuses to treat a scalar corrected output as persistent weight repair. This survives the Stress pass under its complete storage/publication assumptions.

With W in D^(m×k), C in D^(r×m), R=CW, ordinary checks compare s=C y_hat−z_hat. A shared column selector P can produce

    y_hat = W P x
    z_hat = R P x
    s = C W P x − (C W) P x = 0.

This blindness holds for every C. More ordinary rows, another scan of correct cells, or reloading into the same faulty consumption path cannot break the algebraic identity.

Use Stress's exact fixture throughout:

    W = [[1,0],[0,1],[0,0],[0,0]]
    C = [[1,1,1,1],[1,2,3,4]]
    R = [[1,1],[1,2]]
    x = (1,0); P swaps columns 1 and 2.
    intended y=(1,0,0,0); consumed y_hat=(0,1,0,0).
    ordinary z_hat=(1,2); s=(0,0).

This is a single constructed shared-selector fault, not evidence of its physical incidence. The independent original reference still matters; it simply certifies a different boundary.

The other stress findings constrain the alternatives: a valid repaired codeword can be the wrong model beyond the decoder's fault bound; finite-precision residual absorption can prevent an alarm; and a persistent lane or selector is not healed by resetting an accumulator or writing correct weights again.

## Primary literature and standards facts

The following are established antecedents. The proposals below are adaptations for this repository, not results reported by these sources.

- **Trusted independent linear verification:** Tramèr and Boneh's [Slalom, ICLR 2019, §§3.1–3.2 / Lemma 3.1](https://arxiv.org/pdf/1806.03287) verifies quantized, finite-field linear operations using trusted random projections and precomputation. Its bound requires the stated arithmetic/trust/randomness assumptions. Reusing secret randomness across checks has a cumulative error bound; repeated checks are not automatically fresh independent trials. Its GPU/TEE measurements establish no PIM performance.
- **Content integrity differs from address integrity:** [NVM Express NVM Command Set Specification 1.0d, §5.2.1.1](https://nvmexpress.org/wp-content/uploads/NVM-Express-NVM-Command-Set-Specification-1.0d-2023.12.28-Ratified.pdf) defines a data guard separately from a reference tag associating blocks with addresses against misdirected/out-of-order transfers. §2.1.6 specifies atomic writes of associated metadata and data. This is a historical standards precedent, not PIM support or a claim about the latest revision.
- **Binding to the consumption boundary is implementable elsewhere:** [OpenTitan RRAM controller, Address-XOR and read pipeline](https://opentitan.org/book/hw/ip/rram_ctrl/doc/theory_of_operation.html) documents address-dependent data representation retained through buffers and removed at the final output boundary. [Schilling et al., Pointing in the Right Direction](https://arxiv.org/abs/1809.08811) links protected memory accesses to encoded addresses. Their ECC/security mechanisms and hardware are not imported into PIEC.
- **Repair locality is a real coding trade-off:** [Huang et al., Erasure Coding in Windows Azure Storage, ATC 2012, §2](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/LRC12-cheng-webpage.pdf) uses local parity to reduce fragments read during single-fragment repair. Distributed storage costs do not predict PIM costs.
- **A guard needs a fault contract:** [RFC 3385](https://www.rfc-editor.org/rfc/rfc3385.html) analyzes CRC behavior in relation to polynomial, message length and error distribution. A generic 2^−g miss probability for adversarial/structured selector errors is unjustified.
- **Operand diversity is established, but scoped:** [Kermani et al., Error Detection Schemes Assessed on FPGA for Multipliers in Lattice-Based Key Encapsulation Mechanisms, 2023, §III.B](https://faculty.eng.fau.edu/azarderakhsh/files/2024/03/J61.pdf) studies recomputation with scaled operands, including added width and scaling logic. That is precedent for representation diversity, not a theorem about the diagonal PIM construction below.

## A. Move the expected checksum computation outside the suspect consumer path

**PROPOSED adaptation.** Cache q=CW from the original model in a trusted controller/host domain. With protected original x, that domain computes z_ref=q x and C y_hat. It must not use the suspect selector to read q, choose x, or form the verification projection.

For the shared-selector case:

    s_ind = C W P x − C W x = C W (P−I)x.

For the fixture, z_ref=(1,1), giving s_ind=(0,1), rather than zero. This permits an alarm in the exact T=0 reference. It is no assertion that a chosen FP T would alarm.

Host-generated/cached-weight verification is already named in CURRENT, so placement alone is not new. The useful step tonight is its **consumer-fault contract and counterexample boundary**, compared with storage reload. It could replace ordinary PIM checksum dots while retaining safe checksum correction for the supported confined-output fault model. When the failure could affect multiple outputs or shared input/selection, abstain from naive singleton correction and route to an independent execution path.

**Important loss:** the current deterministic C retains its nullspace even outside PIM. Let e=(1,−2,1,0), so Ce=0. Set W=[0,e], x=(1,0), and swap columns. Correct y=0, faulty y=e, but q=CW=0 and the independent check also returns zero. Relocation therefore does not guarantee every shared-selector error.

Random output projections can reduce fixed-error misses in a faithful exact field, under independent coefficient/error assumptions; they cannot provide a universal guarantee for all inputs after one public static draw. No probability bound is asserted for the current FP8 path. Complete independent Wx avoids projection nullspaces but costs a full second GEMV, so it is the high-cost reference, not the recommended default.

**Cost:** r k trusted coefficient words per group; approximately r(k+m) trusted multiply-accumulates for qx and Cy; possibly k input words and m output words of external traffic. A protected local reduction can reduce movement only if that reduction is actually outside the faulty lane/control domain. Existing output transfer or host-accessible x can amortize costs; PIM-resident activations can make them substantial. Count original-model retention and publication buffers separately. No measured break-even is available.

## B. Bind actual consumed bytes to an independently generated coordinate

**PROPOSED alternative protection boundary.** Carry or recover a protected identity for the actual operand (model version, tile/row/column and publication/input epoch as needed), and compare it with an independently generated expected schedule **after the last suspect selector, at the MAC operand latch**. Verify canonical consumed bytes against the original expected stream/chunk guard.

A tag generated from the requested address while fetching unrelated data is insufficient. The identity must remain inseparable from the selected data until the comparison. Likewise, using the faulty k selector to generate the expected ordinal simply certifies its own mistake. A monitor before the selector cannot cover a later swap.

For tonight's fixture, actual columns 2,1 are compared against expected columns 1,2. Correct data and correct storage guards still lead to a coordinate mismatch. With trusted unambiguous tags and counter, this particular permutation is rejected deterministically; a CRC alone has only its specified content coverage.

Quarantine one active chunk's augmented partial accumulator. Commit that partial to the total only when its consumed-byte/identity checks pass; otherwise discard it and reset before replay. This avoids storing every chunk's output, but changes accumulation grouping. FP rounding/order must be declared and included in the eventual static profile validation. Computation faults after the latch remain the output ABFT problem.

This is more precise than October 9's already-proposed source provenance checks: **the new requirement is the observation point after the actual faulty selector**, including negative controls that demonstrate earlier checks are vacuous. It does not claim generic hashing is new.

**Cost:** if p payload bits receive t identity/guard bits at each word, raw capacity/traffic overhead is t/p, before alignment. Chunk manifests amortize guards, but do not automatically provide per-word coordinate identity. Budget a chunk buffer, one active augmented partial, protected schedule/version state, monitor throughput and critical-path comparison. Checking a full stream can process O(N) bytes each execution; it is competitive only if it overlaps operand movement or buys coverage worth this cost.

**Optional repair-locality extension, not a separate leading architecture:** use independently guarded staging chunks with one exact XOR checksum chunk per q data chunks. An invalid chunk becomes a known erasure; reconstruct only when one chunk is bad and all survivors/parity verify against original expected guards. Recheck the reconstruction against its original guard before publication. Two bad chunks, suspect parity or failed validation cause source reload/fallback/DUE.

For chunk size s, one repair reads (q−1)s surviving data plus s parity, or q s bytes, then writes/verifies the repaired s bytes. q=4 adds 25% parity capacity; the opportunity versus a full N-byte reload is material when N≫4s. This does not remove canonical-source storage or prove a latency win. Local storage repair without the final-consumer check still misses WPx/RPx.

## C. Spend a checksum row on selector identity rather than another CW relation

**New PIEC proposal, with an exact analytical contract.** Store a weight-independent row a^T across the k columns. It must experience the **same actual selector state F** as the data for the covered execution. Independently compute b_ref=a^T x from protected original x; compare with the observed signature b_hat=a^T F x. Preserve output ABFT for computational correction.

    delta_b = a^T (F−I)x.

This row is not derived from W or C. It can expose a selector change even when W's projected columns coincide or the output error lies in ker(C). For the fixture and the independent-C nullspace fixture above, a=(0,1) gives b_ref=0 and b_hat=1.

**Own derivation:** for a fixed fault/input, put u=(F−I)x. If WFx differs from Wx in the same exact domain, u≠0. Choose a independently and uniformly from S^k in a field. Condition on all coefficients except one with u_j≠0. At most one value of a_j solves a^T u=0, so miss probability is at most 1/|S|. h independent rows give at most |S|^−h under the same fixed-error assumptions.

This is not a field-to-raw/FP correction theorem. Fault/input/operator choice dependent on a, a corrupted reference/check lane, residue aliasing, or subsequent consumer changes invalidate the stated bound. Public static signatures have a nontrivial kernel when fewer independent rows than k are used; they do not certify every future input. Fresh signatures require generation, storage/load traffic and matching epochs, which must be counted.

A signature lane on a separate healthy selector path is **useless for certifying a faulty data selector**: it reports a^T x while data uses WFx. This contrasts deliberately with A, whose expected arithmetic must avoid the fault. Here the observed signature must share the selector, while its expected result must avoid it. Time-separated probing is insufficient for a selector that changes between probe and data.

**FP trade-off:** ±1 coefficients fit FP8 without expanding coefficient range, but in exact arithmetic give only a ≤1/2 single-row bound and can cancel; FP accumulation/large static T can hide more. For a two-column swap and x=(1,0), equal signs miss and opposite signs detect. Arbitrary field coefficients need a compatible residue or wide arithmetic path; no native support is established.

**Concrete FP counterexample, derived and checked here:** choose the E5M2 variant, with W=(0,57344,0), x=(57344,2^−16,0), and swap columns 2/3. Those finite values are representable; [Micikevicius et al., FP8 Formats for Deep Learning, Table 1](https://arxiv.org/pdf/2209.05433) specifies the E5M2 maximum and minimum subnormal. Correct output is 0.875; faulty output is zero. Every one of the eight ±1 signature rows rounds both expected and faulty dot products to ±57344 under sequential binary32 accumulation. Its residual is zero. Even a wide expected computation cannot distinguish the healthy/faulty rounded observation with a T that accepts the healthy case. This fixture chooses a variant for analysis; it does not select the project's FP8 format or measure task-quality loss.

For finite, unscaled E5M2 inputs, q_j=2^16 x_j is an integer. With k=512, |sum a_j q_j|≤512·57344·2^16=1,924,145,348,608<2^41 for ±1 signs, so a signed 42-bit accumulator **and export** suffice for an exact reference signature. This own range calculation suggests a cheaper exact-sum engine than a full exact weight-product verifier, but no area/throughput advantage is measured. Subtracting two such sums may need signed 43 bits; exact equality can compare the 42-bit words directly. Casting the result to binary32 reintroduces the escape. External scales, NaNs/infinities, different k and coefficient sets need separate contracts.

There is another boundary: a signature certifies effective input association in a linear arithmetic model, not the prescribed FP reduction order. With W=(57344,2^−16,−57344), x=(1,1,1), sequential binary32 yields zero; swapping columns 2/3 yields 2^−16 while Px=x. An exact input signature is unchanged. B's coordinate check can see that permutation.

Use fixed metadata normalization to combine a numerical signature residual with existing residuals under the same T if an FP implementation is studied. No second numerical tolerance is proposed. The exact-zero bound above is an analytical reference, not a claim for acceptance under a generous positive T. A distinct digital selector-identity encoding might provide a protocol validity check, but interpreting an ordinary numerical signature as an extra mandatory zero-tolerance output test would violate the present threshold direction. This integration question is OPEN; C is not a current FP8 winner.

**Cost and scope:** one signature adds one k-dot in PIM, one trusted k-dot, k coefficient words (or packed signs), reference/result state and routing. It can be shared only across groups proven to use the same x, actual selector and epoch. Independent selectors need independent observations. Healthy ordinary W/R storage, multiplier/accumulator faults confined away from the signature, and faults after its shared observation are not comprehensively covered. This is a selector detector, not an output-error locator or weight-repair decoder.

The meaningful trade-off is small independent checking work O(k) per shared selector domain, versus A's O(rk) per group and B's stream/tag overhead. A measured native routing/width trace is necessary before declaring it cheaper.

## D. A useful negative result: asymmetric encoded checks are not the leading alternative

One can store only checksum weights RD, where D=diag(a_j) is invertible, and supply D^−1x to checks while data uses x. Healthy checks remain Rx. A shared weight-column permutation gives

    s_D = R(P−D P D^−1)x.

For the fixture, D=diag(1,2) makes checks (2,4) and residual (−1,−2), exposing the fault without adding ordinary rows.

However, distinct scales alone are insufficient. Take W=[e1,2e1], R=[[1,2],[1,2]], x=(1,4), the same D and swap. Intended y=(9,0,0,0); faulty data y=(6,0,0,0); encoded checks=(6,6), so s_D=0. Independent original Rx=(9,9) detects this case.

For one substitution j→ell, the residual is (1−a_ell/a_j)R[:,ell]x_j: it needs distinct tags, a nonzero checksum column/activation and numerical margin. If the wrong address also selects its own inverse scale, coherence returns. Unique power-of-two tags across large k require a large exponent span; repeated tags create blind address classes. Data and checks need different activation streams, potentially separate phases on a shared broadcast.

The construction merits a scoped single-address experiment if independent checking is prohibitively expensive. It is not ranked as a competitive replacement for A–C without a stronger fault contract and cost case. Sign-only transformed replay also cannot establish universal coverage: W=[1,2], x=[1,−2], swap gives wrong result zero, and W D P D x remains zero for every diagonal sign D although correct Wx=−3.

## Comparison against tonight's current candidate

| Axis | Original reload + verified storage publication | A: independent expected projection | B: final-consumer binding, optional local repair | C: selector-signature row |
|---|---|---|---|---|
| Fault coverage | Persistent storage repair with trustworthy source, readback and atomic publication; consumption selector/lane remains open. | Covers observed output errors outside projection kernel, including the saved swap; trusted original x/q/verifier required. | Detects wrong coordinate/bytes at monitored consumer boundary; ABFT still needed for later computation. One local erasure per parity group only if extension used. | Covers shared selector's changed effective input probabilistically in the exact fixed-error contract, independent of W/C; narrower than general output verification. |
| Miscorrection / SDC | Original identity prevents wrong-codeword publication; ordinary shared-selector syndrome can still be zero. | Removes automatic WP/RP coherence, not deterministic-C cancellation or FP absorption. Do not decode a possible multi-output error as a singleton. | Original guard + protected expected ordinal prevent self-certified wrong selection under stated trust; digest collisions, mispaired tags and post-tap faults remain. | Detector supplies no safe output location. Correlated check fault, bypass path, static-kernel input and FP absorption can escape. |
| Retry | Reload/stage/readback repairs stored state; same selector can reproduce failure. | On unsupported mismatch, invalidate output and execute through a qualified distinct path or DUE; no automatic weight mutation. | Discard active partial; local repair for known erasure; selector failure changes path once or DUE. | Alarm invalidates affected epoch/groups; independent execution required. Another same-selector signature/reload is not repair. |
| Precision / threshold | One static T; storage-byte identity distinct from output arithmetic. | Keep one static T and fixed scale; external arithmetic order changes residual envelope. Exact-field probabilities do not transfer to FP8. | Digital identity/guards add no numerical T; chunk accumulation order/fallback profile need later validation. | Field equality is a reference contract; FP signs/range/rounding and fixed normalization remain open under one T. |
| Storage / compute | Canonical source + staged N bytes; roughly source read N + write N + physical readback N per reload, excluding diagnostics. Ordinary checks still cost r k MACs/group. | r k trusted coefficient words/group and r(k+m) trusted MACs; x/y traffic may dominate; PIM checks could be relocated. | Identity/manifest, streaming checks, chunk buffer + augmented partial; optional N/q parity and q s repair reads. | h k coefficients, h PIM dots + h trusted dots per proven selector domain; loading fresh rows and extra lane phases count. |
| Complexity | Quiescence, truthful readback, generation/epoch publication and stale-reader exclusion already unresolved. | Source cache/epoch validity, protected input delivery, independent arithmetic and bounded fallback. | Independent final-latch schedule, inseparable data/tag transport, guard engine, quarantine/rollback; most intrusive hardware boundary. | Shared actual selector routing, independently retained expected dot, epoch/range handling; less payload inspection but narrower guarantee. |

All candidates require a protected independent expected reference somewhere. Reusing presumed on-die parity, the LPDDR non-data packet bits, or an unverified spare lane does not supply that reference or capacity budget.

## Small checks actually performed in this pass

A tool-side JavaScript check used exact representable integers for the algebraic fixtures and Math.fround after each product/update for the declared sequential binary32 fixtures. It reproduced:

| Check | Observed result |
|---|---|
| Saved swap fixture | Shared residual (0,0); independent residual (0,1); a=(0,1) signature expected 0 / observed 1. |
| Deterministic-C kernel fixture W=[0,(1,−2,1,0)] | Wrong output (1,−2,1,0); independent residual (0,0); the same selector signature changes 0→1. |
| Diagonal-encoding cancellation fixture | Correct first output 9, faulty 6, encoded checks (6,6), residual (0,0). |
| All a in GF257^2 for u=(−1,1) | 257 misses / 66,049 coefficient pairs = 1/257. This checks the stated fixed-vector example, not hardware incidence or FP behavior. |
| Four ±1 coefficient pairs for the same u | 2 misses / 4. Sign coefficients give weak coverage here. |
| E5M2 / binary32 signature absorption fixture | All eight sign rows had identical expected/faulty signature outputs, residual zero; data changed 0.875→0. |
| Binary32 order fixture with Px=x | Original output 0; permuted output 2^−16. |
| Exact signed E5M2 input-sum range | k=512 bound 1,924,145,348,608 fits signed 42 bits; range calculation only. |

No model-quality, threshold calibration, GPU/server campaign, retry implementation or physical PIM experiment ran. The saved October 8 campaign was read as evidence of its specified integer/field model, not independently reproduced. All experiments below remain PROPOSED.

## Highest-information next experiment

Run a small exact consumption-path model before any FP or large campaign. No queue approval is implied by this report.

1. **Matched controls:** use the saved swap, the deterministic-C kernel fixture, and the diagonal-encoding cancellation fixture. Require ordinary ABFT to reproduce the stated escapes; compare A, B and C against an independent exact Wx oracle.
2. **Observation-point controls:** for B place the tap before/after the selector and derive expected k independently/from the faulty selector. Only the valid post-selector independent configuration should claim coverage. Inject data/tag mispairing and stale publication epoch.
3. **Signature routing controls:** C observes the same faulty selector, a healthy bypass selector, and a selector that changes after the signature phase. Include static-signature kernel inputs and corrupted signature output/reference. These delimit the contract rather than count as supported successes.
4. **Persistent failure / publication:** repeat the selector fault across attempts. Require one eligible distinct-path retry, restoration/reset and verified publication, or bounded DUE. A reload of correct W into the unchanged faulty selector must not be recorded as recovery. For a transient fault that disappears, require actual intended output recovery, not merely an alarm.
5. **Optional local erasure boundary:** one invalid chunk with verified parity/survivors must reconstruct original bytes; two invalid chunks or invalid parity must abstain. Original guards must reject a valid wrong-model reconstruction.
6. **Cost trace:** record actual selector ownership/epoch, expected versus consumed identities, original/faulty outputs, alarms and wrong publication, input/output/tag/coefficient bytes, trusted/PIM MACs, reset/discard/replay work, buffer/parity capacity and monitor critical path. Report software counts separately from unknown hardware latency/energy.

**Decision rules:** any wrong publication inside a claimed supported exact contract rejects that implementation; universal abstention fails the recovery objective. Prefer A if independent q/x computation and movement are affordable. Prefer B for specified deterministic coordinate protection if a final-latch independent schedule is implementable at acceptable ingress overhead. Retain C as the smaller detector only when its actual shared-selector observation, precision/acceptance contract and narrower coverage are demonstrated. If none has an independent expected path or qualified fallback, keep the current storage-repair protocol but label consumer faults uncovered.

The practical outcome is a shift in the proof obligation: correct original bytes, correct publication, and correct intended operand delivery are separate claims. Tonight's alternatives make the last claim testable; none is promoted to CONFIRMED.
