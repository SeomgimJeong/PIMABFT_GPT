# PARTIAL synthesis — missing nightly inputs, preserve the raw-repair gate

- **Date:** 2026-10-20, Asia/Seoul; heartbeat 2026-10-20T02:22:37.272Z (11:22:37 KST).
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `a783d6ae3b8fe8e3f5d8eb07adb0450a21142715`.
- **Coverage:** **PARTIAL — all three current-night predecessors are missing on the read snapshot.**
- **Work:** scoped repository review, experiment-contract reconciliation, a primary coding-paper check and scalar cost/denominator arithmetic. No experiment implementation/campaign, random trials, native codec, server/device job, threshold/quality calibration or hardware benchmark ran.
- **Disposition:** update existing PROPOSED EXP-20261019-01 with a bounded readiness slice; add no new EXP ID and make no new design adoption.

## Missing inputs and the resulting limit

The main nightly-directory listing contains no files matching:

| Required October20 predecessor | Read-snapshot result |
|---|---|
| 2026-10-20_01_explore_*.md | Missing |
| 2026-10-20_02_stress_*.md | Missing |
| 2026-10-20_03_alternatives_*.md | Missing |

The latest dated report names in that listing are October19; the head is the previously published October19 synthesis commit. These are file/head observations, not proof that a scheduled task is paused, failed or active. No scheduler was changed or diagnosed.

Consequently this report **cannot certify what survived a completed October20 Explore/Stress/Alternatives loop**. It records the credible conditional baseline and open proposals already present in CURRENT/QUEUE, with a narrow plan that remains useful despite the missing review. Prior-night report bodies were not substituted for the missing inputs or reopened through queue links. If predecessors arrive later, reconcile them on main before presenting a complete October20 conclusion. Do not silently relabel this report COMPLETE because the queue amendment saved successfully.

[AGENT_WORKFLOW](../../AGENT_WORKFLOW.md) explicitly requires missing predecessors to be listed and the synthesis marked PARTIAL. This affects evidence completeness, not the existing explicit authorization to save this summary/queue update. No user input is required during this run.

## What can still be concluded

**No assumption was newly falsified, and no alternative newly survived a three-pass review today.** The following are carry-forward judgments grounded in the currently read contracts, not fresh campaign results:

| Item | Credible conditional statement / remaining boundary |
|---|---|
| Raw single-bit exact storage reconstruction | The valid integer P/Q instance retains distinct W/P/Q signatures and full-width legal reconstruction conditions. All physical high/sign bits and consistent captures remain necessary. This is no generic whole-lane MAC guarantee. |
| Independent storage-write authority | Original-byte checking and an unavoidable trustworthy inhibit must prevent a MAC-only fabricated repair request from writing healthy W/R. Same-path rechecks/reset cannot establish that independence. Native implementation remains OPEN. |
| Parity versus location | Odd raw parity detects a manifested sole bit but does not identify its original coordinate. The current EXP19 contract carries same-received-image/same-parity opaque-byte histories that require either abstention or extra original information. These are historical fixed controls, not new FP testing today. |
| Indexed raw reference | With protected original parity/index fields and a correct independent checker, a sole bit c gives d1/s=c. This can locate original bits without interpreting their numerical format. It needs more trusted binary work/state than parity alone and no actual native support is established. |
| Qualified numerical locator | Exact INT8/P16/Q16-or24 remains a valid comparison; a hypothetical rounded FP port cannot inherit uniqueness merely from odd parity or a healthier duplicate evaluator. The actual FP representation/decoder proof remains separate/deferred. |
| Output after storage repair | Correct bytes/readback do not certify an old dirty operand capture or old result. All affected values/operand copies require actual postwrite freshness and matching replacement, followed by the applicable final gate. |
| Recurrence and late storage dirt | Same-cell/polarity recurrence, one-write/one-patch budget and validation after relevant operand captures remain conditions. A bit arriving after its final read can leave current outputs correct and storage latent-dirty; do not collapse those outcomes. |
| Original source | An authoritative original raw image can add missing information, but no such source/path is established in the read inputs. A modeled answer is not a real source or measured benefit. |

The negative controls retained by EXP19 are already specified limitations: same-observation parity ambiguity; parity of numerically widened words losing raw-bit information; a persistent audit accumulator fabricating its own warrant; an old dirty operand surviving repair; and triple-bit aliases outside the supported singleton model. This partial pass preserves them and proposes no broader fault target.

Current scope remains stored W/R raw single-cell/single-bit after correct encoding, one-time persistence or renewed same-cell/polarity exposure after genuine repair. MAC-only faults are separate. x, metadata/scales, verifier/control and retained state have explicit healthy/protected boundaries. No joint cell+MAC, selector/control, RowHammer, bursts or permanent stuck-cell guarantee is added. Initial FP8, checksum correction/retry and one generous preselected numerical metadata T remain the direction. GPU/large-simulator FP/T/quality/correction validation is still user-DEFERRED.

## Provisional ranking — at most three inherited directions

This ranks next-review information value; it is not a new night's scientific winner.

1. **Compare an independently protected indexed raw locator with the qualified exact numerical baseline.** Its meaningful extra information is an original bit-location fingerprint, not better recomputation of an ambiguous received value. It is the highest-value existing comparison if full raw access, reference protection and the independent checker/inhibit can be costed. Two-to-three reference bytes at K32 are only payload; they do not prove a cheap total implementation.
2. **Retain the qualified parity-plus-P/Q / trusted-wide or complete-dual baseline.** A properly qualified integer locator may be simpler if trusted wide arithmetic already exists. Eager execution pays wide work on each capture; lazy execution rereads the full image on odd evidence; complete dual auditors pay duplicate work/delivery and can sacrifice availability. No duplicate fixes an inadequate underlying code. Unsupported rounded cases must abstain.
3. **Original raw-word/column comparison, conditional on source availability.** This changes the recovery information source. Wrong local hints can cost bounded queries/DUE rather than misrepair if the source is genuine. Source protection/capacity/version equivalence, minimum transactions and actual latency remain OPEN; without that evidence this direction is unavailable as an implementation.

Sector/direction filters stay controls within these alternatives, not additional ranked universal locators. Known-cell WATCH remains a separately proposed narrower final-validation modifier; EXP19 keeps FULL final scanning. Neither a mandatory new W snapshot nor deferred source-hash/selector machinery is reinstated.

## Group-size and total-cost check

The governing [group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) prioritizes affordable larger G and full guarantee/cost comparisons. G4/r2 remains an exact-model reference whose cheap-design recommendation was withdrawn.

For the current exact reference:
- W/x are signed8; r2 P=sum W_i and Q=sum(i+1)W_i are encoded correctly before exposure.
- P16/Q16 through G16, P16/Q24 from G32. Full physical word widths, not just clean numeric ranges, are observed.
- For K32, L=(G+B_R)K, B_R4/5 respectively; an indexed reference uses m+1 logical bits with m=ceil(log2(8L+1)), separately protected outside the W/R fault target.
- An exposed numerical fault still needs an explicit complete physical footprint and numerical recovery contract. Storage location does not establish MAC-result correction, safe rejection of arbitrary multicoordinate faults or matching native dispatch.

Scalar arithmetic recomputed in this pass:

| G | R bytes/column | Full raw scan L bytes | Protected indexed logical bits / allocated bytes | Eager / lazy late FULL scan bytes |
|---:|---:|---:|---:|---:|
| 4 | 4 | 256 | 13 /2 | 768 /1024 |
| 8 | 4 | 384 | 13 /2 | 1152 /1536 |
| 16 | 4 | 640 | 14 /2 | 1920 /2560 |
| 32 | 5 | 1184 | 15 /2 | 3552 /4736 |
| 64 | 5 | 2208 | 16 /2 | 6624 /8832 |
| 128 | 5 | 4256 | 17 /3 | 12768 /17024 |
| 256 | 5 | 8352 | 18 /3 | 25056 /33408 |

Eager late FULL uses3L; lazy adds an entire positive-branch locator scan,4L. These terms exclude common local write/readback/column/neighbor checks, metadata transport/protection, actual gathers, target rereads, retained inputs/results and numerical replay. They are not measured bus bytes, cycles, area or energy. A streaming index scan that locates its target only at scan end needs a retained target word or a charged fresh target read. No free protected full image is assumed.

The protected-reference construction is a known coding idea, not a new ECC claim. Hamming's original paper describes checking numbers for error position; its coding argument does not establish PIM paths, reference protection or a total-hardware minimum. [Hamming1950, §§3–4](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf). The present protected fields are not a complete SECDED implementation for arbitrary unprotected metadata.

No actual reusable OD-ECC budget is established. External packet metadata/Link ECC must not be summed into array capacity. Larger G lowers coefficient/reference fraction but increases observation/index range, retained state and possible lane span. A storage ratio or zero observed errors cannot choose G.

## Highest-information next action: amend EXP-20261019-01, do not duplicate it

The existing full contract already specifies the future static matrix and chronology, fixed opaque-byte information controls, seeds, metrics, criteria and required run root. All remain **PROPOSED**, not executed or approved. This pass inserts an explicit **R0 readiness slice** before StageA, with the following reviewable scope.

**Decision question:** do the three methods consume the same correctly encoded raw bytes and implement complete-width authority/write/readback correctly, while honestly separating model assumptions from native evidence?

**First artifact:** a readiness card covering original-format raw visibility; complete capture/XOR/index/reference/compare/inhibit owner graph; protected reference/state allocation and transport; write unit/neighbors/readback; relevant capture/freshness order; and actual original-source availability. Each field is a model assumption, documented native evidence, OPEN or UNAVAILABLE. A reference model is allowed to declare assumptions; it cannot label them native support.

**R0 configuration and fault model:**

| Parameter | Exact proposal |
|---|---|
| Groups / K | G16 and256, K1 |
| Original W | D: W[i,0]=((71i) mod256)-128 |
| Canonical R | P16/Q16 at G16; P16/Q24 at G256, correctly encoded before exposure |
| Raw image / arithmetic | Column [W bytes,P little-endian,Q little-endian];20/261 bytes; complete physical decoding; checked64 and independent BigInt |
| Compared methods | N independent raw parity + exact P/Q; BE eager indexed; BL parity-only then full fresh d/s indexed localization on odd evidence |
| Targets per G | W[0,0]bits0/7; P0 bits0/15; Q0 bits0/last physical bit15 or23 |
| Injection / persistence | Each target separately set once to fixed d0 or1 after encoding before initial audit; inactive if already d; no redraw/XOR on reads; persists until one qualified repair |
| Controls / exclusions | Six clean method controls; existing Stage0 MAC-only/shared-path/opaque-byte/stale-operand controls separate; no simultaneous faults or new recurrence/output claim |
| Seeds | None for deterministic R0. Full StageA seeds20261019/20261020 remain unchanged |
| Sequence / budget | Complete qualification; at most one correct actual word write; fresh readback/local column/neighbor verification; fresh final complete runtime audit. BL must compute both d/s before its write |
| Planned counts | 24 source exposures:12 active/12 inactive. Three paired methods72 records plus6 clean=78 R0 records, before separate Stage0 controls |
| Resource target after daytime approval | <=120s execution including validators, <=512MiB aggregate RAM, <=10MiB compact output, one worker; build/setup/runtime unknown and separately reported |

These exposures are a tagged subset of StageA's D fixtures, not additional independent evidence. Full StageA still plans43200 source exposures/129600 method records over all seven G and five originals; StageB remains separately proposed at its existing144 source episodes/864 paired records and at most864 recurrence method records before N/A classification. This amendment starts none of them and silently changes no denominator.

**Required metrics:** active/inactive/clean labels; original/captured/final bytes; d/s and chosen coordinate; every qualification/target reread/write/readback/final scan; neighbor bytes; protected payload/buffer and XOR/index/PQ work; actual CPU/time/RAM/partial matrix. Numerical GEMV output and wrong-publication metrics are N/A for this static slice, not successful zeros.

**Pass/fail and decision changes:** require zero unsupported/unauthorized writes, zero raw misrepair, exact stable active restoration and no clean/inactive writes. A supported failure stops further progression and retains its trace. A model pass only supports reviewing the larger static StageA; it does not select indexed over N, prove native independence or validate FP correction. Native OPEN/UNAVAILABLE fields remain unchanged after a software pass. An unavailable binary raw path favors retaining a qualified numerical baseline or conditional source comparison; it is no excuse to invent support. Missing October20 reports must be reconciled before a complete-night conclusion or design promotion.

**Required output root, unchanged:**
`30_experiments/2026-10-19_raw_repair_information/runs/EXP-20261019-01_indexed_raw_repair/<unique-run-id>/`.

Add R0/readiness_card.md, source_snapshot.json, config.json, raw_cases.json, authority_write_readback_trace.jsonl, results.csv, metrics.json, independent_validator.json and analysis.md beneath that root, plus the parent's approval/actual main source commit/dirty-state/source-binary hashes/commands/environment/resource README. Source snapshot records actual required-input blobs, predecessor presence/missing list and reconciliation status. These are future required files, not results.

## Preserved evidence and publication limits

The completed campaign README was fetched from main unchanged. It reports:
- EXP-20261011-01 exact-integer K64/K128:244480 main primary policy records, zero reported wrong publication/misrepair and5376 terminal recurrence DUEs.
- EXP-20261011-02 Stage0/K32 only:10710 initial physical executions/19725 paired outcomes; six supported candidates report zero wrong publication/DUE/storage writes. Older K64 MAC expansion was not run.

These are model-specific completed observations, not independent physical rates, native FP8 proof or evidence for indexed repair. They are preserved with their existing status; no code, binary or results were reexecuted/rehash-validated here. [Completed README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

EXP-20261017-01/18-01/19-01 remain PROPOSED. Earlier dispositions are unchanged: EXP09-01 retained for revision,09-02 narrowed/deferred,10-01 stopped in current scope,08-03 numerical scheduling user-DEFERRED. No proposal is promoted to CONFIRMED or APPROVED.

Only scalar arithmetic ran today: seven capacity/traffic rows, the R0 24/72/6/78 count and the unchanged full StageA43200 count. No bit-injection experiment, randomized fixture, FP conversion, native codec, implementation benchmark or server run was performed.

**Only if validated**, future paper figures could compare correct raw restoration/DUE/unauthorized write by method, total protected-state/scan/work cost across G and genuine native feasibility versus model-only assumptions. Known parity/indexed checking is not novelty. This partial report supports no new paper result, performance/quality/energy claim, safe cadence or whole-lane guarantee. The missing three-pass review cannot be replaced by a successful documentation commit.

## Source and write ledger

Fresh reads were limited to required context/core/CURRENT/QUEUE, the CURRENT-linked group handoff/workflow/completed README and directory metadata to identify the requested current-night reports. No unlinked previous-night report body, meeting survey or implementation tree was opened. Older queue-prefix status and contracts were reconciled against their known unchanged blob; the complete EXP19 contract and queue handoff rules were reviewed. Only the original coding paper cited above was checked externally.

| Input on main | Blob / observation |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| Group-priority handoff | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| QUEUE.md before amendment | d70a16d53166d72ce7b200b4395e9ac1fc2a8b30 |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |
| October20 01/02/03 predecessor inventory | none at the read head; recheck before publication |

Only this summary and the insertion within EXP-20261019-01 change. RESEARCH_CONTEXT,00_core,CURRENT, prior reports and completed artifacts remain untouched. Use one expected-head/no-force direct-main commit and verify both exact file readbacks and two-file scope; no future commit is fabricated inside this precommit artifact.

**Single next-day review item:** reconcile the three missing October20 predecessor reports on main before treating this partial synthesis or its inherited candidate ranking as a completed nightly conclusion.
