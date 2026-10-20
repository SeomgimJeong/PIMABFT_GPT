# PARTIAL Alternative Search — post-use audits and local raw codes

- **Date:** 2026-10-20, Asia/Seoul; trigger 2026-10-20T02:23:07.845Z.
- **Status:** PARTIAL. The current-night 01 Explore report is missing. The current-night [02 Stress report](2026-10-20_02_stress_partial_indexed_raw_repair.md) arrived during this pass and was read in full. It is itself PARTIAL because Explore was unavailable.
- **Verdict:** **Yes, conditionally competitive alternatives were found:** decouple raw-code chunks from numerical group size to shorten a lazy locator reread; and move the initial storage audit after computation to remove one clean-path scan. Neither is selected, implemented, measured on hardware, or promoted to CONFIRMED.
- **Source snapshots:** initial main a783d6ae3b8fe8e3f5d8eb07adb0450a21142715; reconciliation main edc2da9d359f96e64b3fa9acf824838d9377b42d. Required context/core/CURRENT/priority blobs were unchanged. The new Stress report and complete October20 R0 queue amendment were incorporated.
- **Work performed:** scoped repository reads, primary literature/standards review, independent analytical reviews, and scalar capacity/coordinate checks. No repository campaign, native FP8 codec, numerical threshold/quality study, GPU/server benchmark or hardware experiment ran.
- **Write scope:** this dated report only, directly to main. No branch, PR, canonical edit, queue edit or schedule change.

## 1. Input limitation and decision being tested

Missing predecessor: **10_workspace/nightly/2026-10-20_01_explore_*.md**. No previous-night report is substituted for it. Consequently this pass cannot claim to compare against tonight's unknown Explore candidate or complete the nightly self-review loop. The workflow requires PARTIAL status when a predecessor is missing. [Workflow](../../AGENT_WORKFLOW.md).

The available candidate is the CURRENT-linked [QUEUE, EXP-20261019-01](../../30_experiments/QUEUE.md#exp-20261019-01--original-information-and-raw-bit-repair-gate), including its October20 R0 amendment. It is PROPOSED, with execution approval and native eligibility still absent. The new amendment narrows a readiness slice to G16/G256,K1 and 78 modeled method records; it does not run or replace the parent StageA/B plans. R0 has no numerical outputs and cannot validate chronology or recurrence.

Today's Stress found no singleton counterexample under the complete BE/BL assumptions. It identified concrete failures of shortcuts: a 16-bit global index aliases label65537 to1 at G256/K32, and an exposed stuck accumulator can fabricate both parity and index evidence on pristine data. These are implementation-boundary controls, not observed failures of an implemented BE/BL system. The alternatives below address **scan, original-information and recovery costs**, while preserving those obligations. They do not claim to cure shared-path faults by changing a code.

The governing scope remains a sole raw W/R bit after correct encoding, persistent until genuine repair, with separately evaluated same-cell/fixed-polarity recurrence and MAC-only cases. Healthy/separately protected x, original references, capture/control/verifier and retained state remain explicit assumptions to realize and cost. Joint cell+MAC, arbitrary selector/control, bursts/multiple cells, permanent stuck storage and RowHammer are not added. FP8, checksum correction/retry and one preselected numerical metadata T remain the direction; empirical FP/T/quality work stays DEFERRED. [Context](../../RESEARCH_CONTEXT.md), [CURRENT](../CURRENT.md), [group-size priority](../active/2026-10-13_group_size_guarantees_and_cost.md).

## 2. Baseline and literature facts

### Available baseline

For exact layout I, W8 with per-column P=sum W and Q=sum(i+1)W uses P16/Q16 through G16 and P16/Q24 from G32. At K32, L=(G+B_R)32 raw bytes, B_R=4 or5. The image is column-major [G W bytes, P bytes, Q bytes], with all physical sign/high bits included. The hypothetical W8/two-R32 layout has L=(G+8)32; it is a **capacity ledger**, not an approved general FP codec.

The current binary reference is protected original parity p0 plus sigma0, the XOR of one-based raw-bit labels j=1..8L whose original bits are1. At runtime d=parity XOR p0 and s=index_XOR XOR sigma0. Eager BE computes both over a complete scan; lazy BL starts with parity and, only after odd evidence, rereads the whole image to compute both d/s freshly. A sole changed bit c gives (d,s)=(1,c). N instead uses independent parity plus the qualified exact integer numerical locator. No general rounded FP numerical locator is thereby authorized.

The existing dynamic schedule is PRE audit → original numerical work → POST audit, keeping the epoch tentative. A qualified positive branch performs at most one real storage write and one bounded patch round, obtains fresh readback and all affected postwrite operands, and finishes a full ordered validation. Let E be retained inputs. At least the retained result payload is 4EG bytes when modeled outputs are INT32, plus any native alternatives, inputs and controller records.

### Literature and standards facts — not PIEC results

| Source actually consulted | Supported fact | Limit on transfer to this proposal |
|---|---|---|
| [Hamming, 1950, §§3–4](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf) | Positional parity checks produce a checking number for a single-bit location; an additional overall check distinguishes the double-error case in the described extended construction. | Neither binary location nor partitioned parity is new coding theory. Our references are separately protected, not a demonstrated self-protecting on-die code. |
| [Linux NAND ECC documentation, “The problem” and optimization sections](https://www.kernel.org/doc/html/v6.2/driver-api/mtd/nand_ecc.html) | Describes practical 256-byte Hamming sectors, three ECC bytes, and byte/word aggregation of parity work. | Different medium and code. It supports a concrete granularity/implementation comparator, not PIM raw access, our two-byte reference allocation, or a native speedup. |
| [Chung et al., Containment Domains, §III](https://www.mbsullivan.info/attachments/papers/chung2012cds.pdf) | Executes a domain body before detection, with detection before advertising outputs; permits specialized preservation and recovery. | Detector support is assumed there. It supplies a scheduling precedent, not the persistent-cell proof derived below. |
| [Intel S7200AP TPS, §4.1.2, PDF p.42](https://cdrdv2-public.intel.com/840851/S7200AP_HNS7200AP_TPS.pdf) | Distinguishes demand scrubbing after a correctable read from patrol scrubbing that searches proactively. | A hardware example, not a PIM standard or evidence of available PIEC correction commands. Proactive cleansing and delayed validation have different availability costs. |
| [BEER, introduction](https://arxiv.org/pdf/2009.07985) | On-die correction can obscure raw-error locations and change the observable post-correction pattern. | An ordinary corrected or numerically widened read cannot be assumed to be the required raw-bit view. No BEER rate is adopted. |
| [IEEE 754-2019, official scope](https://standards.ieee.org/ieee/754/6210/) and [ONNX float8 specification](https://onnx.ai/onnx/technical/float8.html) | IEEE specifies arithmetic formats, operation-dependent results and exception handling. ONNX distinguishes FP8 encodings with different NaN, infinity and signed-zero behavior. | IEEE's general scope does not select a PIEC FP8 encoding or replay kernel. Original bytes and the actual exception policy must be explicit; numerical equality is insufficient for raw repair. |
| [RFC3385, §§1–2,6](https://www.rfc-editor.org/rfc/rfc3385.html) | CRC behavior depends on polynomial, message length and error model; linearity supports incremental reasoning. | This RFC is **Informational**, not a PIM reliability standard. Its channel distributions are not DRAM rates; a digest alone is not a licensed storage-repair decoder. |

The repository's LPDDR6 packet/link/array distinctions and the March2026 PIM draft remain as recorded in context. This pass did not reopen those PDFs or establish a newer native interface. No packet metadata, Link ECC field, OD-ECC space, raw-read command or isolated binary checker is treated as freely reusable. Standards consideration narrows the implementation claims rather than supplying missing facilities.

## 3. Alternative A — separate numerical G from raw-code chunk B

**New PIEC proposal using established binary checks.** Keep the numerical checksum group, coefficients, kernel, T, epoch and output-release contract unchanged. Partition its serialized raw W/R image into B-byte chunks, independently of G. Use B=256 as an illustrative point, not a chosen architecture.

For chunk a starting at byte aB with length ell_a=min(B,L-aB), freeze from its correctly encoded original bytes:

p_a = original parity of the chunk,

sigma_a = XOR of local labels u=1..8ell_a whose original bit is1.

Allocate ceil((ceil(log2(8ell_a+1))+1)/8) reference bytes per chunk, with explicit physical protection. For the K32 layouts below every full or partial chunk needs two allocated bytes. A full 256-byte chunk has **12 index bits plus one parity bit**: label2048 is valid, so an 11-bit implementation is incorrect.

### Parity first, local indexed reread

1. Complete an independent parity scan of **every chunk**, recording which chunks are odd and all invalid/incomplete evidence. Do not write at the first odd chunk.
2. No odd chunk gives the existing singleton historical storage certificate. Exactly one odd chunk identifies a supported locator region. Multiple odd chunks, invalid evidence or an incomplete global pass gives DUE.
3. With no intervening restoring write, freshly reread that entire identified chunk and compute BOTH local d and s. Require d=1 and 1≤s≤8ell_a. Its global bit label is 8aB+s.
4. Obtain or explicitly retain the actual target raw word; reverse only the identified bit. Preserve write-unit neighbors, including bytes across a chunk boundary. Perform one qualified write and fresh expected-word readback/local verification.
5. For dynamic use, invalidate the affected original outputs and old resident operands for ALL E inputs, clear cell-induced numerical diagnoses, perform the matching fresh patch, and keep the existing final **full-image** ordered audit. A spent budget or failed qualification ends DUE.

**Deduction.** A sole changed bit makes exactly its chunk odd. Once observed odd, persistence keeps that same bit changed until the later local locator scan; local syndrome is its unique label. Protected references carry the original subblock information that licenses the shortened reread. A per-chunk parity table plus only one shared global index reference cannot generally reconstruct the missing index contributions of the other chunks for free.

Under pristine MAC-only storage, a truly independent binary path sees no odd chunk and grants no write. Numerical MAC protection is still required. No healthy-accumulator label, software dtype or reset makes an exposed shared path independent.

### Meaningful cost change

For the existing PRE/RUN/POST schedule, excluding target/local phases and metadata:

| Method | Clean full raw scans | Late positive branch with default FULL final audit |
|---|---:|---:|
| Global eager BE | 2L | 3L |
| Global lazy BL | 2L | 4L |
| Chunk-local lazy | 2L | 3L+ell_a, ell_a≤B |
| Chunk-local eager, optional comparator | 2L | 3L |

Thus local lazy saves L−ell_a locator bytes against BL. It does **not** beat BE's array traffic. Its possible advantage over BE is doing index computation only after an alarm and over at most B bytes, paid for by more references, per-chunk comparisons and controller work. BE must be implemented with reasonable byte/word aggregation; a bit-at-a-time straw baseline would be misleading.

At K32, B256, exact-I:

| G | Raw L bytes | Chunks | Local refs, B | Global refs, B | Added refs, B | Minimum locator bytes saved vs BL |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 256 | 1 | 2 | 2 | 0 | 0 |
| 8 | 384 | 2 | 4 | 2 | 2 | 128 |
| 16 | 640 | 3 | 6 | 2 | 4 | 384 |
| 32 | 1184 | 5 | 10 | 2 | 8 | 928 |
| 64 | 2208 | 9 | 18 | 2 | 16 | 1952 |
| 128 | 4256 | 17 | 34 | 3 | 31 | 4000 |
| 256 | 8352 | 33 | 66 | 3 | 63 | 8096 |

At G256/K32, local late FULL is at most25312 versus33408 BL logical raw bytes, before the other costs. FP-capacity L8448 likewise has33 chunks/66 reference bytes; its minimum saved reread is8192 bytes. At G4 the exact-I image is already one chunk, so there is no locator saving and no recommendation to return to G4.

Reference overhead is real. Exact-I G256 has8192 W bytes and160 R bytes: R+local refs=226B, or2.758789% of W; R+global refs=163B, or1.989746%. The hypothetical two-R32 layout has R+local refs322B, or3.930664% of W, before reference protection/alignment. No usable OD-ECC budget is demonstrated by these fractions.

**Illustrative metadata-access model, not measured hardware traffic:** suppose each full scan fetches every packed reference record, and a local locator fetches its one two-byte record. At exact-I G256:
- clean: global2(L+3)=16710B; local2(L+66)=16836B;
- late FULL: BL4(L+3)=33420B; local3(L+66)+256+2=25512B.

Over N0 clean and N1 such late episodes, local-minus-BL bytes are126N0−7908N1 under this specific access model. This exposes a crossover using episode counts; it is not a proposed physical fault-rate mixture or a performance prediction. Reference caching, protection, routing and access units can reverse the accounting. Loading66B once merely moves cost into protected retention.

### Six-axis comparison and stress reconciliation

| Axis | Compared with current BE/BL/N |
|---|---|
| Fault coverage | Same conditional exact raw singleton coverage across W and R. No extra MAC or joint-fault coverage; N stays eligible where its exact numerical code is unique. |
| Miscorrection/SDC | Singleton location is exact under the protected-path assumptions. **Parity-first local lazy is not DED:** two errors in one chunk can pass its first parity scan. Global BL shares that limitation; eager BE's full d/s rejects every distinct two-bit pair. These pairs remain out-of-scope controls. |
| Retry | Same one-write/one-patch allowance and FULL final validation. Shortens only the positive locator reread. Same-cell recurrence consumes no fresh budget and cannot authorize another write. |
| Precision/threshold | Exact original-byte gate; no rounding tolerance or new runtime T. It does not make rounded numerical P/Q unique, calibrate FP8, or change checksum arithmetic. |
| Storage/compute | More protected references, metadata reads and chunk state; at mostB indexed reread bytes after an alarm. Full unknown-site parity coverage still costsL. No area/energy/latency win is established. |
| Implementation | Chunk bounds, partial-tail handling, protected chunk ID, local-to-global mapping and cross-chunk write units add work. A 12-bit local index does not eliminate the full global address width. |

Today's label65537 control must still map exactly to its physical target through chunk ID and local label; storing a truncated global result remains unsafe. The same-path stuck-accumulator control still invalidates local parity/index authority. Chunking resolves neither trust boundary.

**Separately charged retention variant:** keep a rolling protected chunk buffer≤B bytes during the parity scan. On the first odd chunk, freeze its actual capture and finish all remaining global checks without writes; exactly one odd permits recomputing both d/s from those same retained bytes. This can eliminate the locator DRAM reread, but costs clean-stream buffer writes up toL per parity scan, protectedB-byte capacity, lifetime/freshness tracking, and neighbor access outside the chunk. It is an optional experiment, not a benefit included in the primary3L+ell_a count.

Neither variant licenses early row publication. In the present column-major image, a256-byte chunk can span all256 W rows of one column, while each output row depends on many chunks. A partial-row commit API, row-local native traces and changed layout would be a separate application-level proposal. Whole-epoch atomic release still retains4EG result bytes and required alternatives.

## 4. Alternative B — validate the persistent source only after use

**New PIEC scheduling proposal, not a new checksum.** For an eligible non-destructive GEMV epoch, omit its initial PRE storage audit. Keep all original numerical observations and results tentative, complete and drain every operand capture, then run the existing full independent raw audit. The numerical checksum/D2/T branch remains separately responsible for MAC errors.

### Historical certificate without a pre-audit

Let U_c be the last actual capture of stored cell c that can influence a retained original result, including resident operands. Require U_c<A_c, where A_c is the trusted raw capture of that cell in the post-audit. Correct original encoding and references must precede the exposure. Between RUN and this audit there may be no logical healing rewrite, version change, copy restoration, scrub correction or destructive PUM operation that erases the manifested evidence.

If a sole persistent bit affected computation, it was changed by U_c and remains changed at A_c. The later exact singleton detector must observe it. Conversely, a bit first changed after A_c cannot affect the already completed original captures. Therefore a negative audit certifies this completed history against the declared sole storage fault, even without PRE.

This is a **deduction from persistence and ordering**, not a measured PIEC guarantee or a theorem supplied by Containment Domains. It does not certify that storage remains clean at publication: a cell may become dirty immediately after its audit capture. The existing distinction between correct current outputs and latent storage damage remains necessary.

A raw-clean result is not a MAC-health certificate. For MAC-only episodes apply the existing qualified numerical protection, with complete native observations and the current fixed T/profile. Cell+MAC overlap remains outside this composed claim.

### Positive branch and availability cost

On a qualified positive W witness, invalidate every dependent output for allE and every stale resident operand/derived correction; clear cell-induced MAC diagnoses. Repair through the existing unique authority, acquire fresh readback/operands, replace affected results using the matching healthy native patch, then perform the default full ordered final audit. R-only replay may be skipped only where dependency analysis proves no output used R. Budget remains one actual corrective write/one patch round; recurrence detected before a required capture ends DUE when spent.

Do not let an early numerical “accept” publish before the raw post-gate. Missing raw alternatives, nonfinite/invalid execution, a trap or an incomplete native run must remain quarantined and reach conservative DUE unless a separately specified handler can recover them within the same budget. A pre-audit could have repaired a stored NaN-producing bit before execution; post-only can therefore lose availability or spend extra computation even when it remains safe. An unbounded/hung execution requires an actual bounded execution/failure mechanism; the proof does not provide one.

### Traffic comparison that includes lazy localization

Let A+ be complete positive-audit array traffic, excluding target reread, local checks/write/readback: approximatelyL for eager BE/qualified N,2L for global BL, orL+ell_a for AlternativeA. Let negative full audit costL.

| Episode, with stable repair where needed | Current PRE→RUN→POST | Post-use-only |
|---|---:|---:|
| Clean storage, including MAC-only slice | 2L | L |
| Cell already dirty before original RUN | A+ + L | A+ + L, plus dirty-work patch where needed |
| Cell activated after current schedule's clean PRE | A+ + 2L | A+ + L |

The formulas describe matched causal episodes, not independently redrawn policy-relative events. The no-fault exact-I G256/K32 reduction is8352 logical raw bytes per epoch. With BE a late cell branch changes3L→2L; with BL it changes4L→3L. For a pre-existing cell the array traffic is equal, while post-only may execute dirty work plus a replacement patch that PRE would have avoided. Numerical replay, metadata, physical units, power and tail latency must be charged separately. No assumed cell probability is used to declare dominance.

| Axis | Compared with current schedule |
|---|---|
| Fault coverage | Same conditional sole persistent-cell containment if all capture/no-healing requirements hold. Destructive PUM and transient read-path corruption are not automatically eligible. Existing MAC coverage remains separate. |
| Miscorrection/SDC | No new repair authority. Same original references, uniqueness/range checks, all-output quarantine and final gates; lost evidence or early publication invalidates the proof. |
| Retry | Delays detection. Pre-existing corruption can require extra patch work or end DUE on invalid execution. One global repair/patch budget and same-cell recurrence policy are preserved. |
| Precision/threshold | Same numerical kernel/order/profile and one preselectedT. No new empirical FP/T validation. Matching native replay and exception behavior remain prerequisites. |
| Storage/compute | One clean audit instead of two, same atomic output/input/native-record retention. Does not earn tiling's unimplemented memory saving. Dirty-before-use compute can increase. |
| Implementation | Fewer clean scans, but stronger drain/version/no-healing contract and explicit terminal-invalid handling. Delayed validation is useful only if this containment is implementable. |

AlternativeB is orthogonal to A. For an eligible combined schedule, clean traffic isL and a late positive branch is2L+ell_a, excluding other costs. This is algebra, not approval of a combined runner or evidence that combining them is best.

## 5. Other approaches screened without inventing winners

- **Byte-parallel raw locator:** freeze X0=XOR of raw bytes and J0=XOR of one-based byte indices whose byte parity is odd. A single-bit event yields a one-hot X difference and exact byte-index difference; reverse that mask only after complete qualification. References need8+ceil(log2(L+1)) bits, three allocated bytes at all seven K32 sizes. That matches BE's allocation only at G128/256 and costs one extra byte throughG64. It could simplify an available byte-XOR engine, but must beat byte-optimized BE including parity/index/reference costs. It reduces neither unknown-site observation nor demonstrated hardware cost. Retain as an implementation comparator, **not another established competitive result**.
- **CRC engine instead of indexed XOR:** worth revisiting only if an independent native engine exists. To repair, its chosen polynomial/length/bit-order syndrome map must uniquely identify every supported single-bit location, and its decoder/reference protection must be costed. Detection statistics or an available link CRC do not establish this. No current evidence makes it better than BE.
- **XOR parity plus known erasure, mirror, or authoritative source:** location/equivalent original version must come from real charged information. Existing queue source comparison is modeled and not a proven native backing facility; parity alone cannot choose between identical received histories. Full duplication also adds storage and version/transfer complexity. No newly established source justifies another source-based proposal tonight.
- **Random projections/retry-only:** do not replace exact unknown raw-bit identity or persistent-source repair. Repeating the unchanged dirty source or same persistent MAC path does not create original information. No stochastic SDC/rate advantage is claimed.
- **Interleaving for bursts, larger multi-error codes or remapping permanent weak regions:** outside the current initial target unless separately selected by the user. Their extra coverage is not used to declare them preferable under a singleton comparison.

## 6. Discriminating experiments — proposals only

The unresolved native raw/reference/authority graph identified by Stress is the first gate. Neither alternative should be implemented merely because the scalar counts look favorable. The existing R0 readiness review remains applicable, and it still needs explicit daytime execution approval. This report creates no new EXP ID or queue update.

### A. Local-reference cost and location check

After review of the readiness card, propose a separate bounded exact-byte comparison of global BE, global BL and chunk-local lazy. Use the parent I serialization, G={16,64,256},K32, deterministic W[i,k]=((71i+13k) mod256)-128 and correct P/Q/references; B={64,256,1024}, including short last chunks. Keep the same physical source images, one-write bound and access units.

Start with clean controls and a compact declared target list: W bits on both sides of a chunk edge, a P/Q physical high bit, a Q24 word crossing an edge, the last real byte, and global label65537 where present. Use both fixed directions in independent fresh-original episodes, retaining inactive cases. Where a target category is absent or duplicates another, mark N/A/deduplicate before stating a denominator. Do not silently turn categories into an exhaustive campaign.

For every positive case require complete global qualification, exact local/global mapping, zero wrong or unauthorized writes, exact stable restoration, preserved neighbors and fresh readback. Include same-chunk two-bit/three-bit alias controls explicitly outside the target to document lazy limitations. References may not be regenerated from suspect data.

Measure actual full/local raw reads, metadata access/protection, gathers/units, target/local verification, buffer occupancy/writes, parity and indexed work. Compare an optimized eager implementation. Use the B-buffer variant only as an additional separately costed method. Keep gold for independent final classification.

**Decision-changing result:** retain local lazy only where the extra protected metadata/controller/buffer cost is feasible and measured modeled resource counts improve the relevant clean/recovery workload frontier. If metadata transport dominates or eager byte-indexing is cheap, prefer global BE/BL. There is no universal B or G winner.

### B. Ordering and recovery trace

Independently of A, compare PRE/RUN/POST with post-only using the SAME selected audit primitive. Use a small exact-I G16/G256,K32 trace with E={1,4}; retain parent inputs/native observations and all affected results. Place one declared W or R bit at: before RUN, between original observations, after the final operand capture, after its own post-audit capture, and after repair before/during the fresh patch. Renew only the SAME cell/polarity after a genuine correct write.

Require identical correct published results or explicitly classified conservative DUE, zero stale publication, no MAC-only storage write, consumed grants, all-E invalidation and the same one-write/one-patch cap. Log every operand/audit/repair capture and the absence of intervening logical healing. Add a supplied invalid-execution controller fixture to prove quarantine/DUE handling; it is not a newly implemented FP codec or numerical-quality test.

**Decision-changing result:** a supported wrong publication rejects post-only. More DUE or extra patch work for pre-existing corruption is an availability trade-off to report, not hide. If the drain/no-healing/native-record contract cannot be implemented, retain PRE. If it holds and the removed scan matters, post-only is a simpler clean path worth further review.

Both are future bounded CPU-model proposals with runtime/build cost presently unknown, not instructions to access a server or run automatically. Suggested review ceiling per separately approved slice: one worker,≤120s execution/validators,≤512MiB RAM,≤10MiB compact artifacts; stop on safety failure or limits and preserve partials. They do not trigger deferred FP/T/GPU work or replace parent approval gates.

## 7. Evidence, read receipt and disposition

**Actually executed here:** deterministic scalar formulas for seven K32 sizes in each of the I and hypothetical F-capacity layouts, and282624 global↔chunk/local bit-coordinate round trips across those fourteen images; all matched their input coordinates. This is a coordinate/ledger check, not a code-implementation test, injected-cell trial, storage-repair campaign or SDC measurement. The singleton and temporal claims above are conditional derivations. Independent reviews checked those proofs, the costs and failure boundaries.

The CURRENT-linked completed [campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) still reports244480 primary exact-integer cell-policy records with zero wrong publications/misrepairs and5376 bounded recurrence DUEs; its Stage0/K32 MAC pilot has10710 executions/19725 paired outcomes. Those are prior modeled results at their stated scopes. They were not rerun, independently rehashed, or inherited as evidence for either new alternative.

Repository reading was confined to required context/core/CURRENT, CURRENT-named workflow/priority/queue/campaign README, and the current-night Stress predecessor. The newest queue entry and its new R0 insertion were read; linked historical nightly bodies were not opened. The concurrently present04 summary was identified by directory metadata, not used as an alternative predecessor or read as a source. Its earlier missing-report receipt is not retroactively changed by this report.

| Input read on main | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | f76965787673eabe286072f415fd53c2c9497490 |
| 30_experiments/QUEUE.md, reconciled R0 amendment | cd959e8e21705939ce36419576a314470636bb13 |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |
| 2026-10-20_02_stress_partial_indexed_raw_repair.md | 30f3081fa2018a231b2ecb0104adc7057020f52b |
| 2026-10-20_01_explore_*.md | MISSING; conclusion unavailable |

**Disposition:** A is conditionally competitive against global lazy BL on alarm-time rereads at larger G, with a quantifiable metadata penalty; it is not an array-traffic improvement over eager BE. B is conditionally competitive on clean scan cost under a stronger execution-containment contract, with possible initial-fault availability/replay penalties. Neither establishes a physical cost win or native feasibility. Both remain PROPOSED; the absent Explore prevents a complete current-night ranking or canonical adoption.
