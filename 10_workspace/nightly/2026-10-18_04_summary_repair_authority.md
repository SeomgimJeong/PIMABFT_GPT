# Synthesis — repair authority before audit-cost reduction

- **Date:** 2026-10-18, Asia/Seoul; synthesis heartbeat 2026-10-17T21:34:40.704Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; read head `a2aff0b19c09327077ccde1b4ddf9862ca152a9c`.
- **Coverage:** COMPLETE three-pass input set for this night. [Explore](2026-10-18_01_explore_ordered_audit_selective_repair.md), [Stress](2026-10-18_02_stress_audit_authority_selective_repair.md), [Alternatives](2026-10-18_03_alternatives_parity_authority_and_targeted_recheck.md) were read in full.
- **Status:** conditional analytical synthesis and PROPOSED experiment handoff. No design adoption, CONFIRMED promotion, new campaign result or execution approval.

## Decision

**Establish who can authorize a storage write before optimizing selective replay or removing a scan.** Tonight preserves the ordered historical-audit argument and row-selective recovery under their complete assumptions. It falsifies plausible shortcuts that would implement those assumptions incorrectly. The most useful next experiment is a bounded authority/freshness comparison, followed by a separately gated known-cell final-check comparison. It should precede a broader new large-G recovery campaign.

The most consequential uncertainty is whether an independently trustworthy raw capture/check/write-inhibit path can observe the actual PIM operand image, and enforce fresh postwrite patch operands, at acceptable cost. An independent XOR predicate could make this boundary smaller than a fully trusted wide P/Q auditor. Two disjoint complete auditors offer a comparator without extra stored code bits. Neither physical implementation is established.

[EXP-20261018-01](../../30_experiments/QUEUE.md#exp-20261018-01--repair-authority-freshness-and-known-cell-recheck) is newly **PROPOSED HIGH**. EXP-20261017-01 remains PROPOSED; its existing full final scan is retained. A cross-reference adds the new authority/freshness qualification before evaluating its cell-selective branch. The new targeted-check alternative is not silently substituted into that older contract. No experiment was launched.

## What survived and what failed

| Assumption / proposition | Synthesis verdict | Evidence and limit |
|---|---|---|
| A sequential raw scan can validate earlier operand captures without a whole pristine W snapshot | **Credible conditional deduction.** For each protected location c, relevant use U_c must precede audit capture A_c; a manifested bit persists without an intervening restoring write. CLEAN then excludes a mutation that affected U_c. | Explore T1; Stress found no counterexample satisfying the premises. This certifies historical storage operands, not arithmetic or clean storage at scan return. |
| A real uniquely located sole cell permits selective replacement | **Credible conditional deduction.** The mutually exclusive cell/MAC model supplies healthy arithmetic after independent positive cell evidence. All E dependencies, including operand copies, must be invalidated; fresh matching recomputation replaces them. | Explore T2; not validated on native PIM. Cross-row corrected/normalized values need a larger closure. |
| Consistent raw bytes, legal one-bit candidate, same-path validation and readback make any P/Q warrant trustworthy | **Falsified for an exposed audit implementation.** One persistent audit accumulator bit can fabricate and perpetuate a false warrant. | Stress §3, in-scope MAC initiating fault. It violates the theorem's trusted-auditor premise; it does not refute the qualified theorem or DONE campaigns. |
| Reset plus repaired DRAM suffices to make a patch fresh | **Falsified.** A healthy resident operand buffer may still contain the old dirty word. | Stress §4. A clean DRAM scan after the patch cannot validate that stale capture. No second fault is needed. |
| Separate P and Q reread passes are adequate for repair localization | **Falsified without a coherent-view argument.** One event between passes can fabricate a plausible R diagnosis. | Explore split-capture witness: W initially0, P/Q0; W1 sets after P pass; mixed syndrome(0,1) falsely suggests Q:0→1. |
| Every physical bit can be checked after discarding bits outside the clean numeric range | **Falsified.** G32 Q24 bit18 is visible raw0x040000 but vanishes if truncated to18 bits. | Stress §6. Decode the entire physical word before widening, including sign/high bits. |
| A negative storage scan proves healthy MACs | **False.** Product-zero on pristine W=x=1 leaves a clean raw image and wrong arithmetic. | Independent numerical protection remains mandatory; negative parity is also storage-only. |
| Recurrence can be checked only at the now-known cell | **Competitive conditional deduction.** After genuine qualified repair and neighbor preservation, only that same cell may recur in the episode. A fresh target read after patch capture then suffices. | Alternatives B. A newly selected second location after repair defeats it; that is outside fixed-site recurrence, not a newly covered fault. |
| Raw parity can authorize repair alone | **False.** It detects an odd bit change but does not locate or reconstruct. | Parity must gate an independently eligible exact P/Q locator. Odd parity with unsupported/zero/ambiguous code evidence ends DUE without writes. |

The safety implication is causal: if corruption affected U_c, persistence keeps it visible at A_c. An event after A_c may leave latent storage while current completed outputs remain correct. Record these outcomes separately. Corrective scrubbing, regenerated R, a different corrected host view or old captured operands can break the implication. An API return or a healthy dtype label does not prove the required ordering/view.

The cell witness cannot come from the injected family label. Runtime must earn it from raw evidence. Likewise an ordinary cell change between D2 passes must not permanently condemn a healthy MAC owner; affected diagnoses and dependent values lose authority after that discovery.

## Three ranked directions and their trade-offs

Ranking is information value for the next review, not a chosen architecture.

1. **Ordered audit plus authoritative selective repair; compare parity-gated authority with complete dual-auditor authority.** This keeps large-G storage payload low and directly addresses the strongest in-scope failure. Eager parity adds one logical protected bit/group and independent raw XOR; it shares captured bytes with provisional P/Q and withholds all writes until global qualification. Lazy parity avoids wide clean-scan work but pays another full localization scan on an odd branch. Complete dual auditors need no new code bit but double equation work/internal delivery and may end DUE on an audit MAC mismatch. A qualified trusted-wide auditor is the baseline. Independence must cover complete equations, decoding/locator/candidate checks, comparison and write inhibition as applicable; merely splitting P and Q is insufficient.
2. **Known-cell final watch as an optional modifier after authority and freshness pass.** Replace only the extra post-patch full scan with a fresh expected-raw-word comparison. Keep the original unknown-site pre/post scans, one-write budget, all E patches, output retention and future-epoch validation. It saves L-b late-branch read bytes if actual read unit b<L. It cannot rescue a false warrant, stale operand, hidden restoring write or different post-repair failing cell. Its scope is narrower than a detector accepting arbitrary newly selected sites after each rewrite.
3. **Keep full-scan/full-dependency replay and the checksum mapping frontier as conservative comparators.** Full replay avoids a row-local patch eligibility claim; a full scan avoids the known-site reduction. Both still require authoritative checking and fresh operands. For MAC protection, distributed low-r checks may beat D2's two full numerical passes if the required independent domains exist; sparse stripe checks reduce domain demand but add substantial redundancy/work. No new native evidence this night changes those trade-offs. Their existing proposals remain unapproved.

Parity/duplication are established mechanisms. NASA's HPSC whitepaper describes main/shadow comparison with write inhibition on mismatch; this is precedent, not PIM support or novelty evidence. [NASA, “Dual Core Lockstep,” physical PDF p5](https://www.nasa.gov/wp-content/uploads/2024/07/hpsc-white-paper-tmg-23jul2024.pdf). Our conditional authority composition and known-cell causal specialization require separate validation and prior-art assessment.

## Group-size guarantees and cost remain the governing priority

The exact storage comparator uses W8 and per-column P=sum W_i, Q=sum(i W_i), i=1..G; r=2. P/Q are separately signed16 through G16; from G32 P16/Q24. This is a sufficient exact integer representation, not an adopted FP8 encoding. A sole bit changes a represented integer by a nonzero signed power of two:
W_i gives syndrome(delta,i delta), P gives(-delta,0), Q gives(0,-delta). Exact ratio/axis localization plus legal range, one-bit reversal and full captured-column validation are required.

These are stored-bit properties; arbitrary one-lane correction does not follow. For a complete physical footprint F in an exact checksum code H=[C|-I], known-support recovery requires rank(H_F)=|F|, and unknown competing supports require rank on their union. r2 can correct a qualified one-symbol event, not safely reject every two-symbol event with correction enabled. Four reused primary lanes can corrupt q=G/4 data coordinates. Under the prior ideal full-spark/separately-contained-helper comparison, q checks detect, q+1 permit SEC-safe rejection, and2q support generic unknown-owner correction. Those are conditional bounds, not actual array resources.

Generalized D2 is a separate temporal observation comparator: four complete owner paths, row i assigned i mod4 then(i+1) mod4, same healthy native row function and stable operands. Disputed-edge intersection can identify a fixed bad owner, or one outside-owner query resolves two endpoints for the whole group. Its clean cost is2GK products, conditional unit-query worst(2G+1)K, with retained raw alternatives and transfers/copies charged. The new audit proposals do not validate that native mapping.

At K32,E4, let B_R be packed checksum bytes/column and L=(G+B_R)K. These scalar costs were independently recomputed this synthesis:

| G | B_R / R-to-W payload | Full scan L bytes | Late full3L bytes | Eager/qualified targeted2L+16 bytes | F1 / S1 / S4 recovery products |
|---:|---:|---:|---:|---:|---:|
| 4 | 4 /100% | 256 | 768 | 528 | 512 /128 /512 |
| 8 | 4 /50% | 384 | 1152 | 784 | 1024 /128 /512 |
| 16 | 4 /25% | 640 | 1920 | 1296 | 2048 /128 /512 |
| 32 | 5 /15.625% | 1184 | 3552 | 2384 | 4096 /128 /512 |
| 64 | 5 /7.8125% | 2208 | 6624 | 4432 | 8192 /128 /512 |
| 128 | 5 /3.90625% | 4256 | 12768 | 8528 | 16384 /128 /512 |
| 256 | 5 /1.953125% | 8352 | 25056 | 16720 | 32768 /128 /512 |

F1 is one healthy full replay after the SAME positive exclusive-cell evidence, EGK products; S1/S4 use EK/4EK. Duplicated F2 is a separate2EGK comparator. For R-only damage not consumed by D2, a dependency-aware F1 also needs no data replay; this is no selective-speedup claim.

The table excludes local repair/readback/column/neighbor traffic from BOTH scan columns and still requires those costs. Sixteen-byte access is illustrative, not an established LPDDR6 unit. At G256 the targeted saving is8336B of the three-scan term, not a measured speedup. Lazy parity plus a target watch costs3L+16=25072B on a late odd branch: it pays the extra locator scan and cannot also claim eager mode's16720B. Its potential benefit is less wide work on clean scans.

One-byte parity allocation adds0.01220703125% of G256/K32 W payload, before protection/alignment/metadata transport. One captured column is261B there; eager global qualification can require a second retained suspect column,522B plus state. Selected raw E4 outputs alone need4096B, inputs128B; retained alternatives, provenance and protection add more. Dual audit adds internal delivery and twice2GK equation contributions per scan, not twice a latency measured here.

No usable OD-ECC capacity is established. Packet metadata/Link ECC are not array budget. G4's withdrawn cheap-design recommendation stays withdrawn. Larger G lowers this storage fraction but increases scans, retention and shared-lane footprints; payload or zero sampled SDC alone cannot select G.

## Highest-information next experiment

**EXP-20261018-01 — PROPOSED, no execution.** The queue contains the reproducible contract; this is its decision outline.

- First implement/validate deterministic authority and stale-capture witnesses. Then compare trusted-wide, unsafe same-path negative control, eager parity, lazy parity and complete dual auditors on identical captured integer images. Inject actual audit multiplier/reset/update faults on reachable physical paths; do not replace the fault by a preselected false syndrome.
- Analytical G={4,8,16,32,64,128,256}; pilot G={16,64,256},K32. Full signed W/x8, canonical P16/Q16-or24, exact checked INT64/BigInt audit and explicit signed32 numerical updates. Seeds{20261018,20261019}; deterministic witness/edge fixtures plus fixed generated arrays, no Monte Carlo.
- Cell-only exposures set one raw W/R bit to a fixed direction after correct encoding and leave it until a genuine repair. MAC-only fault episodes are separate; metadata/XOR/controller are explicit healthy boundaries. No cell+MAC overlap is synthesized to force a path.
- Test coherent capture, all physical bits, global qualification before write, fresh postwrite operands, complete all-E dependency replacement, one-write/one-patch budget and no hidden gold decisions. Full final scan remains the StageB baseline.
- Only after those gates, compare full final scan, target word and illustrative16B final check after the SAME qualified repair, with S1/S4/F1 and E={1,4}. Inject fixed-site recurrence before readback, before/during patch and after the validating target read. Different-site recurrence is an explicit unsupported boundary control.
- Require zero supported wrong writes/misrepair/wrong output publication, no MAC-only W/R writes and bounded DUE on failed evidence/budget. Observe all bytes/products/updates/buffers/traffic and actual partial counts. One reproduced supported failure stops the pilot. Time target<=600s, RAM<2GiB, compact output<100MiB, at most4 workers after daytime approval; implementation/runtime presently unknown.

Decision-changing outcomes: keep the full trusted-auditor boundary if parity independence cannot be supported; retain dual audit only if complete disjoint graphs and its availability/work are acceptable. Reject the targeted reduction if a same-site supported recurrence escapes or the actual read unit is effectively L. Keep full replay if dependency/freshness/matching kernel evidence fails. A correct software model advances only that model; native feasibility and physical performance remain OPEN.

## Evidence limits and potential paper outputs

The completed [campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) was reread: EXP-20261011-01 has244480 primary exact-integer policy records, zero reported wrong publication/misrepair and5376 recurrence DUEs; EXP-20261011-02 is DONE for Stage0/K32 only,10710 initial executions/19725 paired outcomes, six supported candidates with zero reported wrong publication/DUE/storage writes. Prior reviewed provenance includes dirty/untracked sources and hashes; no rerun or independent rehash occurred now. Those results do not validate tonight's mechanisms or new large-G pilot.

This synthesis ran only isolated scalar checks: G4/G256 stuck-bit false-warrant arithmetic; seven cost rows;120 small ordering tuples with no accepted earlier-dirty case under U<A; stale-capture0 versus fresh1; and two FP32 reduction expressions. The G4/G256 exercise reproduced reported(-1,0), false P=0, same-path zero validation and independent candidate syndrome(1,0). Parity's closed gate/dual-record disagreement were logical decisions on those records, not new physical simulations. Counts differ from predecessors' separate receipts and are not pooled.

For W=(-448,448,2^-9), x=(1,1,2^-9), scalar sequential FP32 returns2^-18 while reassociation returns0. This checks matching-kernel necessity only. NVIDIA documents reduction/FMA/order effects; no native PIM behavior is inferred. [NVIDIA guide, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html). No native codec, FP8 correction, profile/T calibration or task-quality study was run. One generous preselected metadata T and deferred empirical work remain unchanged; raw structural predicates are not a second numerical tolerance.

**Only if validated:** a paper could state a model-qualified no-unauthorized-write result for parity-gated or dual authority, a causal historical-storage lemma, and a fixed-site recurrence optimization. Candidate figures are (a) authority failure/write/DUE table including the unsafe control, (b) audit reads versus G with eager/lazy/full/target distinctions, and(c) actual F1/S1/S4 replay-plus-audit cost versus repair granularity. Physical speed/energy/area, FP8 quality, full-lane universality, safe cadence and novelty require additional evidence; none is a current claim.

## Read and publication ledger

Required context/core/CURRENT were fetched on main. The priority note was the first linked research handoff read. All three October18 reports were read completely; only CURRENT-linked workflow/queue/completed README were additionally opened. Previously reviewed unchanged historical input bodies were reconciled by blob identity; no old unlinked nightly body, source sweep or meeting scan was opened. Queue rules and full current EXP-20261017-01 contract were reconciled against the prior exact read; its queue blob is unchanged. External checks used only the two official primary documents cited above.

| Input | Main blob |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| Priority note | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| QUEUE.md, before amendment | 49065a2a9cb93e3b355e48064f390c9760fc1d02 |
| October18 Explore | 39888e2b47a736ae21105e2a7c4091f59c7503dc |
| October18 Stress | 62838952a9b0a3ed8639518c389e3bd78c8614cb |
| October18 Alternatives | 4e3b81b2a35ffe1ed5d718bf96fc526537fcb214 |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |

Only this summary and QUEUE.md are to change, in one expected-head/no-force direct-main commit. The task receipt verifies the resulting commit and exact main readback; no future commit ID is fabricated here. RESEARCH_CONTEXT,00_core,CURRENT and completed results remain untouched.

**Single next-day review item:** determine whether the actual raw audit/write-inhibit and postwrite operand path can satisfy the independent authority plus freshness contract; review EXP-20261018-01's Stage0/A before any broader selective-repair run.
