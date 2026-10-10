# PIEC synthesis — single-cell repair and the physical MAC footprint

- **Date:** 2026-10-11, Asia/Seoul; scheduled 06:30 synthesis.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** b14152de9d3bea7a604115fb787f9bfd13868600.
- **Status:** complete synthesis of all three available current-night reports. New mechanisms and two queued jobs remain PROPOSED; no server campaign ran.
- **Scope:** raw single-bit W/R storage faults and separate MAC faults, following the October 10 daytime decision.

## What survived

**Trusted column reconstruction remains a credible narrow storage-repair baseline. The unresolved design question is whether actual data and widened checksum execution can keep one faulty MAC lane inside one augmented symbol per group.** The two questions need separate measurements. Correcting an output does not repair a stored cell; a clean storage audit does not certify a faulty computation.

Explore's exact integer reconstruction survived Stress under correct original encoding, one stable manifested bit, truthful independent audit, supported arithmetic and correct write/readback. Its optional odd diagnostic locates columns only in the exact integer comparison model and must still be independently audited before any W/R edit.

The restricted canonical finite E4M3/R32 storage code also survives as a mathematical candidate. Stress sharpens its raw minimum distance to exactly three; Alternatives' one-bit raw parity extension raises it to exactly four. These are at-rest coding statements, not validated FP output correction, selected canonicalization or a low-cost PIM implementation.

The most useful architectural alternative is spatial ownership: a G4 cross-PU ring or G2 local placement can give each codeword at most one erroneous augmented coordinate under one confined lane fault. The proof depends on **every product plane, accumulator, partial and result write**, not just output labels. That dependency should decide the next-day mapping review.

## Scope reconciliation and evidence

Read RESEARCH_CONTEXT v0.6, all three 00_core files, CURRENT, QUEUE handoff rules/current statuses, and all current-night reports on main:

| Report | Blob |
|---|---|
| [01 Explore: single-cell repair](2026-10-11_01_explore_single_cell_checksum_repair.md) | 6c9d2b77a772d695ef8e9e39535ccbaf84c622b9 |
| [02 Stress: repair boundaries](2026-10-11_02_stress_single_cell_repair_boundaries.md) | acea6981ffa4bbe1735bf4c1a37546cba4f04a54 |
| [03 Alternatives: hybrid checks and mapping](2026-10-11_03_alternatives_hybrid_checksums_lane_mapping.md) | c01cb944cc42bbf1f02802ce41275faf656cc8d7 |

Additional repository reads were restricted to CURRENT-linked workflow, cell-scope/static-threshold notes, October 8 audit, October 9/10 syntheses, campaign README and its explicitly named full-results synthesis. No unrelated source tree, meeting folder or historical report survey was needed. Current canonical blobs: context 7df777ec77efa1fc7e958581a52be5166415d90b; CURRENT be901d91d4d5996f99a96d21bcd1f073d000be5b; queue before this write 3df8903eb1edc6c028517b0a1aded9b19a53c391.

CURRENT explicitly supersedes the historical priorities:
- EXP-20261009-01: retained for revision of realistic MAC footprint/recovery.
- EXP-20261009-02: narrow the correct-input/pristine-reference boundary and defer its full integrity mechanism.
- EXP-20261010-01: STOP IN CURRENT SCOPE; preserve historical selector analysis without ranking or executing it.
- EXP-20261008-01/02: preserve DONE software results and their limits.
- EXP-20261008-03: PROPOSED, user-DEFERRED; no FP calibration/quality/correction campaign is launched or approved.

The queue update records this disposition and appends two in-scope PROPOSED jobs. Formal old statuses and original proposal bodies are preserved. Context, core and CURRENT are not changed.

No address/column-selector, arbitrary control, permanent DRAM stuck-cell, RowHammer, burst/row or unannounced cell+MAC initiation is added. Shared x and metadata/verifier/ordinary addressing are healthy under the initial boundary; their implementation is OPEN. Retention recurrence uses one fixed cell/polarity after correct rewrite and renewed exposure, not a repeated XOR on read.

FP8 remains the target. Keep the user's one generous preselected metadata T, checksum correction and retry. No runtime input statistics, representative replacement or mandatory numerical/task dual threshold is introduced. Exact T=0 and widened integer audits below are reference configurations only.

## Assumptions that survived and shortcuts that failed

| Assumption/inference | Verdict | Practical implication |
|---|---|---|
| A stable raw W/R bit can be reconstructed from an independently audited exact column | Survives conditionally | Restore the decoded raw word, read it back and verify the column; ranges and sign-bit interpretation matter |
| Odd diagnostic inputs preserve column/bit information | Survives for exact integer power-of-two deltas | Compare total probe work/movement against full scan; do not transfer the locator to FP8 or use it as write authority |
| Output correction repairs W/R | False | Track output correctness and actual raw storage restoration separately |
| Healthy storage or one physical lane means one erroneous runtime symbol | False | A lane may own data and checks together; clean storage must lead to compute recovery rather than W/R edits |
| Unique singleton syndrome plus same-check revalidation safely handles any lane | False | Balanced multiplier-zero and accumulator faults cause accepted wrong corrections |
| Exact clean FP encoding guarantees a runtime alarm | False | FP32 residual absorption and nonfinite comparison paths can prevent entry; repairability and trigger coverage are distinct |
| A successful rewrite heals a recurring weak cell | False | Renewed exposure can recreate corruption; bounded safe termination is required when progress fails |
| Radius-one storage decoding rejects all two-bit faults | False for baseline distance three | Secondary witnesses remain outside the primary bound; parity extension can change this trade-off |
| Complete epoch audits can detect a persistent sole stored bit independent of activation | Credible conditional publication contract | Hold outputs until post-audit; no intervening rewrite may erase evidence; clean-storage MAC errors still need separate protection |

Exact storage model: C has rows (1,1,1,1) and (1,2,3,4), H=[C|-I2]. Its six column directions are pairwise nonproportional. For a sole damaged symbol at row t/column j, S=h_t delta e_jᵀ and ordinary residual is h_t delta x_j when compute is healthy. A trusted column audit recovers t and delta. Validate that subtracting delta equals reversing the identified raw bit in the received word; do not clamp a mutated INT8 value of -128.

For G4 full signed W8, R0 lies in [-512,508] and R1 in [-1280,1270]. R16 covers clean values, but a corrupted R16 sign bit needs full raw decoding/widened verification. Two R16 words add four bytes beside four W bytes per column (100% checksum payload overhead). The proposed E4M3/R32 column adds eight bytes beside four (200%), before alignment/metadata. Accessible OD-ECC capacity and supported wide MAC execution are not established.

## Most decisive constructions

The synthesis independently checked these small equations/raw distances in memory; no queued job, decoder sweep or simulation was executed.

1. All 15 H-column pair determinants are nonzero.
2. Balanced G4 multiplier-zero L0 owning y1,z0, with W=(3,-1,0,0), x=1, R=(2,1), produces y_hat=(0,-1,0,0), z_hat=(0,1), residual (-1,-3). Naive correction changes y3 to 1 and yields zero residual with wrong data. This is one MAC-only physical fault, not two independent stored cells.
3. **Additional width-footprint control:** even a nominal cross-PU ring loses its guarantee if one physical lane computes the low planes of both remote checks. Let its own group's W be zero and the predecessor have W=(1,0,0,0), x=1, R=(1,1). Multiplier-zero on that lane makes both predecessor checks zero while predecessor y remains (1,0,0,0). Residual (1,1) looks like W row1 error; subtracting 1 yields wrong all-zero data that passes. This algebraic control uses one MAC fault plus an explicitly invalid plane assignment. It rejects that assignment, not the properly contained ring.
4. Stress's valid raw images W1=1/R0=R1=1 and W1=0.5/R0=R1=0.5 have raw distance three and parity 1/0. Its two-bit received payload is at distances two/one from them. Adding original raw parity makes distances two/two and the valid-image distance four. Candidate code enumeration was not run.
5. With y=(200704,2^-18,0,0), z=(200704,200704), binary32 product/update rounding produces computed residual (0,0). This rechecks Stress's finite arithmetic witness, not task harm.
6. The retention state sequence 10 -> 11 -> read 11 -> rewrite 10 -> read 10 -> renewed exposure 11 preserves location and polarity and distinguishes writes from exposure.

Stress's other MAC accumulator/zero-alarm footprint cases, FP NaN/Inf storage controls and two-cell examples are retained as report-qualified findings. They do not refute a complete stable-single-bit storage theorem. The initiating two-cell cases are secondary stress, and the arbitrary selector cases of previous nights remain outside current scope.

For clarity, E4M3FN has signed zero and NaN patterns and a minimum subnormal 2^-9; its maximum finite pattern is 0x7e, while 0x7f is NaN. These format facts were checked against [official ONNX float8 documentation](https://onnx.ai/onnx/technical/float8.html). The project's FP format, scale, canonical-zero policy and checksum precision remain unselected. A Boolean nonfinite validity gate can preserve the same numerical T; no second numerical tolerance is needed. Its actual policy and application consequences remain OPEN/deferred.

## Ranked directions — at most three

This ranks research directions, not a compulsory combined architecture or adopted design.

| Rank | Direction | Competitive advantage | Trade-off / result that changes the decision |
|---|---|---|---|
| 1 | **Independent local storage reconstruction, with explicit repair and audit cadence** | Matches the narrowed single W/R bit model; checks contain restoration information without a full-model hash or immutable reload source as a mandatory runtime mechanism | Full scan costs 8K bytes/G4 in the integer reference; odd locator costs full diagnostic dots plus a column audit. Epoch checks add clean-path reads/buffering. Prefer probes only if total constrained-path traffic/work beats scanning; reject any supported misrepair or MAC-only storage write |
| 2 | **Spatial MAC containment: G4 cross-PU ring, or G2 local fallback** | Makes one confined lane affect at most one augmented symbol/group, so exact two-check correction can finish in one observation | Ring needs realizable remote R/x/z movement and full ownership certification; G2 increases R count/work. Wide decomposition may destroy containment or change operation ratios. Reject any physical-site support that spans multiple same-group symbols or any covered wrong publication |
| 3 | **One-bit raw parity extension of the restricted FP8 storage code** | Raises raw distance three to four, adding secondary two-bit rejection without another numerical R row | Depends on finite/canonical clean codebook and exact R generation; does not solve MAC output safety or trigger coverage. One packed bit/column is small logically but physical packing/access may dominate. Keep as an analytical future option; do not launch deferred FP validation |

Audit cadence is a cross-cutting policy within direction 1. Residual-only recovery leaves masked or absorbed storage corruption latent; pre/post epochs can prevent releasing outputs affected by a persistent sole storage bit under the stated contract. Compare E={1,4} in the exact scaffold and count 2N/E additional bytes/task, retained inputs/outputs and release delay. Do not assume a measured safe retention interval.

Spatial ring ownership sends group q's four data outputs to its own PU's four lanes and its two checks to PU q+1's L0/L1, which also own their own group's y1/y2. No lane owns data and checks of the same group. G2 assigns y1,y2,z0,z1 to distinct local lanes. Exact one-symbol recovery remains conditional on correct x, verifier and complete fault confinement.

The existing retained two-pass proposal remains a possible revision if spatial routing proves infeasible; it is not re-approved or treated as a fourth ranked direction. Numerical extra rows, representation inversion, refresh/remap and product-parity codes are not selected just because they are possible.

## Highest-information next experiments

Append two bounded CPU jobs to [QUEUE](../../30_experiments/QUEUE.md), both PROPOSED for daytime approval:

- **EXP-20261011-01 — Single-cell local repair, recurrence and audit cadence.** G4/r2 W8/R16 exact reference; full raw bits, separate fixed retention directions, persisted storage state, output-only versus full audit versus odd locator versus pre/post epochs. Independent audit must authorize writes; classification gold cannot trigger recovery. Include explicit rewrite/readback/reset/retry budgets, masked-cell outcomes and separate MAC-only false-diagnosis controls.
- **EXP-20261011-02 — Spatial MAC containment including widened checksum planes.** Match balanced G4, cross-PU G4 and local G2 with actual faultable check execution. Compare hypothetical native R16 multiplication with signed-byte decomposition; inject persistent/transient product faults and accumulator stuck-bit proxies at actual operations. A deliberately invalid plane schedule must reproduce the width-footprint escape above. Trace support through reset, product, accumulation, combination and result write before asserting single-symbol coverage.

The queue defines exact configurations, seeds, trial matrices, gates, metrics, runtime budgets and reproducible output paths. These are correctness/comparison jobs, not FP calibration, hardware measurement or an instruction to run them overnight. Stage gates stop broadening on implementation failures; partial runs retain denominators.

Most important uncertainty: **can a realizable checksum execution layout retain the spatial certificate after precision widening?** A one-pass algebraic advantage is irrelevant if physical splitting/shared accumulation reintroduces two bad symbols. The second job is designed to distinguish that from a merely cosmetic remap. The first supplies the narrow repair/retry reference and avoids importing broad integrity hardware.

## Claims and figures only if validated

A useful future figure would have three distinct outcome panels: intended-output correctness, raw W/R restoration and repeated-failure/terminal outcome under the same cell episode. A mapping figure could show physical lane/plane ownership against measured augmented-symbol support, paired with counted dot/byte/movement cost.

Potential validated claims are restricted to the specified exact software models: local repair restores every supported stably audited raw bit; or certified spatial mapping permits complete augmented-word correction for one confined lane including checksum computation. A hybrid-code figure could illustrate the explicit distance-three/four two-cell boundary after later approved codec validation.

None currently establishes FP threshold/task safety, native latency/area/energy, measured LPDDR6 fault rates, every PIM cell, unconditional full-lane recovery or novelty of ABFT/parity. These need independent implementation validation, complete traces and later appropriate simulation/hardware evidence.

## Single next-day review item

Review whether **G4 remote or G2 local checksum execution, including every widened operand plane and accumulator, can actually satisfy the one-symbol-per-group lane certificate in EXP-20261011-02**. Approve or revise that physical footprint before treating the exact correction proof as an implementable MAC protection design.
