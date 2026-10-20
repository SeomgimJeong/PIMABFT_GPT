# PARTIAL Stress / Falsify — indexed raw-bit repair

- **Date:** 2026-10-20, Asia/Seoul; heartbeat 2026-10-20T02:23:07.849Z.
- **Status: PARTIAL — current-night Explore unavailable.** The main nightly directory contains no matching 2026-10-20_01_explore*.md at the read snapshot. The required attack on tonight's strongest Explore conclusion therefore could not be performed.
- **Initial read snapshot:** main, a783d6ae3b8fe8e3f5d8eb07adb0450a21142715. **Prepublication reconciliation:** 1b3062661467798f3461f5e56e5983e45e5c9f32; the queue's new R0 amendment was read in full and incorporated. Other required source blobs are unchanged.
- **Limited fallback reviewed:** the CURRENT-linked [QUEUE.md](../../30_experiments/QUEUE.md), specifically EXP-20261019-01, “Original-information and raw-bit repair gate.” This is a proposal/context review, not a substitute Explore pass. No unlinked previous-night report body was read.
- **Work:** scoped source review, independent mathematical reviews and isolated byte/index/capacity calculations. No repository experiment, codec, GPU, threshold/quality calibration or server campaign ran.
- **Authorized write:** this report only, directly to main. Canonical state, CURRENT, queue, completed artifacts and schedules remain unchanged.

## 1. Scope and result

The repository workflow says: “Later passes must list any missing predecessor reports and mark their work PARTIAL.” The missing predecessor is the **October20 01 Explore report**. Its absence does not establish why it was not saved, an automation pause, or permission to recreate/reschedule the Explore task. [Workflow](../../AGENT_WORKFLOW.md).

Within the available queue proposal, **no counterexample was found to qualified BE/BL sole-bit localization**. Protected original references plus an independent, full-width original-byte checker distinguish the supplied ambiguous byte histories correctly. The evidence is mathematical and from a few fixed scalar controls; the proposed pilot has not run.

Two concrete implementation boundaries were identified:
- At G256/K32 the index must be 17 bits. A 16-bit implementation aliases label 65537 to 1 and can write a healthy word; a full-width check rejects it (§4).
- A persistent bit0-stuck-low accumulator used for both parity and index-bit counts can fabricate an apparently valid indexed repair grant on pristine storage (§5).

Both violate premises explicitly required by the proposal. Neither is an observed defect in an implementation or a refutation of its complete conditional result. The surviving reliability risk is **unverified native realization of the complete original-byte/reference/index/write-gate path**, together with fresh postwrite operands. Small reference payload does not establish that realization.

## 2. Governing boundaries and available target

Required RESEARCH_CONTEXT, every current 00_core file and CURRENT were read. CURRENT preserves:
- raw single-cell/single-bit W/R corruption after correct encoding, persisting until genuine repair;
- same-cell/fixed-polarity recurrence after correct rewrite, distinct from permanent stuck storage;
- separately evaluated MAC faults, with full-lane protection a goal and physical footprint OPEN;
- correct/protected x, metadata, verifier, ordinary addressing/control and retained-state boundaries;
- initial FP8 direction, checksum correction/retry and one preselected numerical metadata T;
- DEFERRED empirical FP/T/quality work and the large-group guarantee/cost priority.

No selector/control, burst/multiple-cell, RowHammer, permanent stuck storage or simultaneous cell+MAC target was imported. [Context](../../RESEARCH_CONTEXT.md), [CURRENT](../CURRENT.md), [group-priority note](../active/2026-10-13_group_size_guarantees_and_cost.md).

The reviewed queue entry remains **PROPOSED**. Its methods are:
- N: independent raw parity plus a qualified exact integer P/Q locator;
- BE: eager independent parity and XOR of original-bit labels;
- BL: initial parity-only scan, then a fresh full parity-plus-index scan on odd evidence.

Its I layout uses column-major W8/P16/Q16 through G16 and W8/P16/Q24 from G32. Its F gates are supplied opaque byte literals; no general FP decoder or numerical locator is approved or implemented there. The proposals' claimed native raw access, checker independence, protected references and matching fresh repair kernels remain OPEN.

## 3. Sole-bit proof and fixed byte-history stress

**Deduction from the proposed definitions.** Label every protected raw bit j=1..n. Freeze references from correct original bytes:
p₀ = original parity,
σ₀ = XOR of labels whose original bits are1.

For current captures, compare d=parity XOR p₀ and s=index_XOR XOR σ₀. No mutation gives(d,s)=(0,0). A sole bit c changes its contribution exactly once, so:
(d,s)=(1,c).

Distinct nonzero labels provide distinct locations. Flipping only that bit restores the original image under the sole persistent-bit model. This does not depend on whether the word is W, a checksum, signed, subnormal or an opaque format. It does depend on correct original-format bytes, labels, references and implementation.

The extra indexed reference is actual original information; it is not more computation of the same parity-only observation. Regenerating it from a suspect image would make d=s=0 and erase precisely the evidence needed for repair.

**Isolated byte calculations actually performed.** Use the queue's literal A/B histories at G16/32/64, identical received Z and identical p₀, but freeze each original's own σ₀. Compute fingerprints from bytes, obtain the candidate label, reverse that one bit and compare exact bytes afterward.

| G | History | p₀ | σ₀ | Received d / s | Required repair | Exact byte restoration |
|---:|---|---:|---:|---|---|---|
| 16 | A | 0 | 184 | 1 / 1 | W label 1 | Yes |
| 16 | B | 0 | 58 | 1 / 131 | P label 131 | Yes |
| 32 | A | 1 | 5 | 1 / 1 | W label 1 | Yes |
| 32 | B | 1 | 262 | 1 / 258 | P label258 | Yes |
| 64 | A | 1 | 0 | 1 / 1 | W label 1 | Yes |
| 64 | B | 1 | 512 | 1 / 513 | P label513 | Yes |

The G16 same-sector/direction control also restored both supplied histories: σ₀=153 versus145, with candidate labels17 versus25. All eight fixed history calculations returned the expected label and restored the supplied original bytes.

These are **eight fixed scalar checks**, not a native FP codec, proof of the numerical legality of every possible FP codeword, a full implementation validator, sampled faults or an empirical SDC rate. The isolated calculation chose the reversal from received bytes and the supplied protected reference; original bytes were used only to form that stipulated reference and label final restoration. No hidden original-word source was added.

## 4. Full-width boundary: a 16-bit shortcut can choose the wrong word

The proposal correctly specifies m=ceil(log₂(n+1)). At G256,K32 in layout I:
L=(256+5)32=8352 bytes,
n=66816 bits,
m=17, and parity plus σ requires 18 packed reference bits, hence at least 3 allocated bytes.

**Concrete counterexample to a truncated implementation, not to the specified 17-bit checker.**

Start with all-zero valid W/P/Q and correct protected references p₀=σ₀=0. One W cell at label 65537 sets to 1. This is byte offset 8192; with 261 bytes/column it is W[row101,column31] bit0, using zero-based coordinates.

A 16-bit index computation maps65537 to 1. It reports d=1,s=1, which passes the nominal1..n range test. A fresh read of the wrongly selected W[0,0] returns0; flipping its bit0 writes a healthy word to 1 while leaving the original damaged location unchanged.

After that algorithmic wrong write:
- physical raw parity is even;
- full indexed difference is65537 XOR1 =65536;
- truncated16-bit indexed difference is0.

Thus parity plus the same truncated index can appear clean on a two-bit wrong image. The second wrong bit was introduced by the repair algorithm, not a second injected physical fault.

The actual specified full-width checker instead obtains s=65537 initially and repairs the right bit. A genuinely full-width final check rejects the wrong image. Independent exact I-column validation would also reject it: column0 syndrome(1,1), column31 syndrome(1,102). Such checks prevent wrong publication, but a later rejection does not retroactively authorize the wrong write.

This is a useful width/serialization control for implementation review, with no evidence that the proposed runner or native hardware currently truncates. Existing full-width requirements must be preserved; no extra fault family is required.

## 5. Persistent MAC/shared-path boundary

The queue already rejects computing binary authority on an exposed MAC path. A precise indexed false grant makes the reason concrete.

Take pristine G≥4,K1, W₁=P=Q=1 and all other bytes0 in I layout. Its three set-bit labels are1,8G+1 and8G+17, so:
p₀=1,
σ₀=1 XOR(8G+1) XOR(8G+17)=17.

Suppose parity and each index-bit plane are evaluated as bit-at-a-time counts on one accumulator with persistent bit0 stuck0 after reset and every addition. Each count remains0: adding a selected1 gives1, immediately forced back to0. The reported parity and indexed XOR therefore both become0.

Comparing against correct references fabricates d=1,s=17, an in-range candidate. It selects W₃ bit0, a healthy zero, for a wrong write. This is one MAC-only initiating fault; no cell, selector or arbitrary control fault was injected. A true independent original-byte checker observes(0,0) and grants no write.

This analytical operation trace is a **rejected mapping** under the proposal's complete independence requirement, not a failure of BE/BL as qualified. It was not executed in the repository's fault engine. A final independent audit may expose the damage; it does not make same-path repair authority safe. Reset/retry on the unchanged persistent fault cannot establish independence.

Conversely, an independent clean BE/BL record prevents any first storage write on a pristine MAC-only episode. Numerical MAC outputs still need their separate protection: W=x=1 with a product-zero result0 leaves the stored image and all binary references unchanged. Negative raw evidence supplies no arithmetic-health certificate.

## 6. Temporal, checksum and FP/retry attacks

| Stress case | Result under the proposal's full conditions |
|---|---|
| Eager scan overlaps sole-bit onset | With coherent d/s captures, unchanged other bits and no writes, the assembled image is pristine or differs at c. A positive record still identifies c. |
| Lazy odd parity followed by new full d/s scan | Odd proves c already manifested. Persistence and no intervening restoration justify the later complete scan; no free column index is available. |
| Fresh target-word read after location | Safe only because that same dirty bit persists until the qualified write. Charge the read and preserve actual write-unit neighbors. |
| High/sign bit in stored P/Q | Original-byte indexed checking covers it like a W bit. Clean numerical range is not permission to mask a physical bit. |
| Rounded numerical ambiguity | Supplied indexed originals carry different σ₀ and distinguish the literal histories; parity-only numerical decoding is not thereby made unique. |
| Numeric widening before “raw” checking | Ineligible. The queue's literal0x00→0x02 source-bit change becomes six changed FP32 bits in its widened view; value correctness does not preserve original-bit parity/index. |
| Repair followed by same-cell recurrence | Fresh readback/final ordered scan sees it or the spent budget ends DUE; no second write is licensed. |
| Recurrence after final target capture | Current completed output can remain correct while storage is latent-dirty. No hidden gold-assisted runtime repair. |
| Old authorization reused after repair/abort | Ineligible; d/s must be consumed and every new transaction requires fresh evidence. |
| Physical W repaired, old resident operand0 reused | A healthy buffer can preserve the dirty old0. Reset-only patch plus clean storage can still publish wrong0. Fresh actual postwrite operands and all-E invalidation are required. |

Parity after an arbitrary candidate write is not localization evidence: every one-bit flip toggles parity. The full protected indexed record supplies location under the declared singleton model. A label range check does not establish that an arbitrarily faulty checker computed the correct label.

Triple/multiple-bit or metadata-reference faults remain explicit out-of-model/control cases. The queued triple1/2/4 → syndrome7 example must not be treated as an in-scope singleton refutation or silently promoted into primary coverage. Reference protection is assumed and must be costed; it is not established native W/R protection.

No threshold choice repairs a lost raw representation or original-reference error. The numerical metadata T remains separate from exact storage-bit authority. Retrying on dirty W or on an unchanged ambiguous/faulty path need not trigger useful recovery. No threshold sweep, general codec or quality claim was performed.

## 7. Capacity, traffic and evidence audit

The queue's reference and count arithmetic checks out for the specified I layout:

| G | n at K1 | m at K1 | Ref allocation K1 | L at K32, B | m at K32 | Ref allocation K32 |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 64 | 7 | 1B | 256 | 12 | 2B |
| 8 | 96 | 7 | 1B | 384 | 12 | 2B |
| 16 | 160 | 8 | 2B | 640 | 13 | 2B |
| 32 | 296 | 9 | 2B | 1184 | 14 | 2B |
| 64 | 552 | 10 | 2B | 2208 | 15 | 2B |
| 128 | 1064 | 11 | 2B | 4256 | 16 | 3B |
| 256 | 2088 | 12 | 2B | 8352 | 17 | 3B |

The n+1 term matters when n is a power of two; for example n=64 needs 7 index bits, not 6, because label 64 is valid and zero is reserved.

At G256/K32, a late full repair branch uses at least 25056 logical scan bytes for eager BE and 33408 for lazy BL, before target reread, local column/neighbor/readback/write, reference access and actual routing. Clean epochs use two full observations. These are logical internal image bytes, not measured external traffic, latency, energy or an available OD-ECC budget. Wider groups reduce reference fraction but increase scan/index range; no G is selected.

**Planned, not executed:** StageA's seven one-column sizes sum to 4320 bits; five originals and two exposure directions give 43200 source exposures, 21600 active and 21600 inactive, paired into 129600 N/BE/BL records. Optional StageB has 144 source episodes and 864 paired method/cover records. Its recurrence 864 is a pre-N/A ceiling of conditional schedule records. None is a result of this run.

**Concurrent R0 amendment reconciled:** before saving, main advanced by a commit adding an October20 summary and inserting a 7497-character R0 readiness amendment inside EXP-20261019-01. Explore remained absent. The summary body was not read or used as a substitute. The queue insertion proposes G16/G256,K1,D-only static checks: 24 source exposures (12 active/12 inactive), 72 matched N/BE/BL records plus 6 clean controls=78 R0 records, with Stage0 controls separate. The scalar count 2×6×2×3+2×3=78 checks out; no R0 program ran. Its readiness card explicitly distinguishes model assumptions from native OPEN/UNAVAILABLE evidence. R0 success would establish neither K32/full 17-bit index coverage nor recurrence/output safety; those remain the parent stages' separate obligations. It does not change the full StageA/B matrices or provide execution approval.

CURRENT preserves the prior DONE exact-integer cell and Stage0/K32 MAC campaigns at their stated scope. This limited report does not independently rerun those campaigns or inherit their evidence for a new indexed checker. A PROPOSED item, isolated fixed checks or zero failures in them cannot establish native feasibility or physical fault rates.

## 8. Remaining evidence and handoff

The current-night Explore conclusion remains **unreviewed because its report is missing**. Later passes must preserve that PARTIAL status rather than cite this artifact as a completed attack on an unknown proposal.

For the available indexed queue comparator, the unresolved evidence is:
1. Actual original-format PIM-equivalent raw access and complete bit/label coverage, with full-width index serialization.
2. Protected original p₀/σ₀ and an independently implemented capture/check/reference/verdict/effective write-inhibit graph outside each exposed MAC footprint.
3. Correct target reread/write-unit handling, preserved neighbors, fresh readback and consumed transaction records.
4. Real postwrite operand reloads, matching patch/replay kernels and final ordered validation before any epoch release.
5. Total protection, scan/gather, metadata, buffer, numerical recovery and availability cost at the larger G frontier.

No serious internal singleton counterexample was found under those premises. The missing native evidence and missing predecessor should remain explicit rather than being replaced by invented weaknesses or a universal “safe” conclusion. No new queue item, feature, experiment approval or canonical promotion is created.

## 9. Read and execution receipt

Primary report reads were limited to the required context/core/CURRENT, CURRENT-named workflow/priority handoff and the newest relevant queue entry. An independent evidence review also rechecked the CURRENT-linked completed campaign README and two delegated analyses, without reruns. The queue was fetched in full; detailed review was confined to EXP-20261019-01. No link from that entry into an unlinked previous-night report was followed. No unrelated meeting, whole-repository tree/source scan, source shard or external paper was required for these deductions.

Independent reviews covered temporal safety, raw/shared paths and evidence/costs. New executions were the eight fixed literal-history fingerprint/reversal calculations, seven capacity rows and scalar high-index alias arithmetic. No proposed Stage0/A/B program, random fault campaign, FP codec or operation-engine simulation was executed.

The missing Explore was checked by complete nightly-directory metadata at the initial head and again at prepublication head 1b3062661467798f3461f5e56e5983e45e5c9f32. That head is a direct child of the initial snapshot, changing only the queue insertion and adding the October20 summary. No existing required context/core/CURRENT/workflow/priority source changed. The full queue insertion was reconciled before writing. A saved PARTIAL report does not establish scheduler activation or failure cause. After saving, the task verifies the resulting commit, only-added-file scope and exact main readback.

Exact source blobs:

| Input | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `cd959e8e21705939ce36419576a314470636bb13` |
