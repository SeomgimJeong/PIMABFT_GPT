# PIEC Nightly Stress / Falsify — Verified storage versus actual consumption

- **Date:** 2026-10-10, Asia/Seoul.
- **Pass:** 02 Stress / Falsify.
- **Status:** EXPLORATORY. No design proposal is promoted to CONFIRMED.
- **Read branch:** main, pinned source snapshot [cc6b58853d17a92a62010707f027d10b4e42ab58](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/cc6b58853d17a92a62010707f027d10b4e42ab58).
- **Target:** [tonight's persistent-weight-repair Explore report](2026-10-10_01_explore_persistent_weight_repair.md), blob d40c9e490b100e35f8c3226eece13640adceb437.
- **Execution scope:** permitted repository reads, primary literature/documentation, independent mathematical review and small deterministic in-memory arithmetic checks. No implementation of the repair transaction, server campaign, GPU/FP calibration, queue update or canonical-state modification.

## 1. Verdict

**No serious counterexample was found inside Explore's complete conditional reload/readback/publication contract.** A correct independent original source, truthful complete validation, an inaccessible staged image, trusted publication, drained old work and consumption of that same verified image are sufficient for its stated storage postcondition. Its bounded exact-code reconstruction and intended-value lifting arguments also survive their declared assumptions.

The most important surviving risk is **the binding between verified storage and actual PIM operands**. A persistent shared column-address fault can leave every stored byte correct, pass an honest original-byte readback, and produce wrong data with an exactly matching checksum. Reloading the original image or relocating storage through the same faulty consumption path does not fix it. This fails an operational interpretation of “readback passed, therefore execution is repaired”; it does not refute the qualified storage theorem.

Two additional explicit controls sharpen the boundary:

- A three-augmented-row data/checksum error defeats an r3 one-row decoder and produces a wrong stored model passing all three checks. Independent original-byte validation rejects it.
- One persistent FP8 weight-bit fault can change an output from 1 to 0 while a specified FP32 runtime checker computes residual zero. A repair path entered only after a numerical alarm is never reached. The full original-byte guard would detect it if it actually covers that use.

These counterexamples are analytical constructions, not LPDDR6-PIM observations or fault-frequency estimates. Explore already lists shared paths, physical support, check-to-use intervals and detector limitations as OPEN. This pass makes those assumptions testable without inventing a weakness in the model that excludes them.

## 2. Candidate and evidence being attacked

Explore recommends **independent original-weight reload plus verified publication** as the correctness baseline. It separates output correction from stored-weight restoration and proposes:

ACTIVE -> SUSPECT -> QUIESCED -> CLASSIFIED -> STAGED -> READBACK_VERIFIED -> ACTIVE at a new placement.

The intended generation binds W, R or its fixed recipe, C, representation/scales/profile, mapping and version. A placement repair retains the intended model version and changes the publication epoch. A local exact storage code is a comparator, not a selected architecture.

**Fresh repository evidence.** [QUEUE.md](../../30_experiments/QUEUE.md), blob 15432b8be7f93c63c2ec80b2d9a5cf43b30e63d2, marks EXP-20261009-01 and EXP-20261009-02 **PROPOSED, not approved, implemented or executed by the nightly pass**. Their future output paths, source guards and reload rules are specifications. The wording “Full approved target” inside 01 describes the target after approval; it does not supersede the current PROPOSED status.

The completed October 8 [full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) and [validation report](../../30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md) remain integer/exact-field evidence. MAC propagation uses ideal independent exact-wide checksums; DUE is a retry request. No completed stored-weight reload, staged physical readback, publication transaction or consumer-path verification is demonstrated. Those software campaigns were not rerun here.

**Labels below:** checked derivation means exact model plus deterministic calculations; primary-source fact means a cited paper/documented arithmetic rule; conditional counterexample states the assumption it relaxes; OPEN denotes missing implementation or physical evidence. None of these labels is a project decision.

## 3. What survived the attempt to falsify it

### 3.1 Conditional publication safety

Let B_v be the intended complete byte/metadata image. If the independent reference equals B_v, validation truthfully compares the complete staged image with B_v, the staged destination cannot change between validation and the promised use, and publication routes readers to that image, an accepted publication cannot contain different bytes. This is a conditional postcondition, not a demonstrated fault-tolerant implementation.

Tests of partial W/R staging, stale retained observations, mixed placement generations and old-reader reuse did not produce a counterexample to the complete specification: it explicitly requires exclusion, invalidation, a complete descriptor switch and draining old work. Removing one requirement would create an implementation-negative control, but would not refute the stated contract.

A permanent bad cell that corrupts every write also does not make truthful readback falsely pass. It causes safe rejection. **Safety survives; progress is not established.**

### 3.2 Exact local-code bounds

For stored augmented columns A=[W;R], H=[C|-I] and S=H A, two candidate one-row repairs differ on at most two augmented rows. Independence of the relevant H columns excludes such a nonzero codeword difference. For an actual two-row error to masquerade as a one-row repair, the union has at most three rows; r3 with every triple independent excludes that case.

For C columns (1,j,j²), j=1..4, all **35** three-column subsets of the seven-column H were independently checked over GF(257); **zero** were dependent. The conditional one-row correction/two-row rejection guarantee survives, including checksum rows. This proof does not bound a physical DRAM event's support or a faulty scan path.

The original Cauchy manuscript's Theorem 5.2 establishes nonsingular square submatrices, supporting the systematic MDS comparator. It does not establish a PIEC layout or byte/FP representation. [Blömer et al., primary manuscript](https://www.cs.utexas.edu/~diz/pubs/erasure.pdf).

### 3.3 Intended-value lifting remains sound

Explore's lift acts on the reconstructed intended residue, not the centered error. I extended its small pair check to permit the corrupted signed byte -128:

| Exact supplied-error-residue check | Result |
|---|---:|
| Original values | -127..127 |
| Corrupted signed-byte values | -128..127 |
| Pairs checked | 65,280 |
| Incorrect intended-residue lifts into -127..127 | 0 |
| Incorrect centered-error integer subtractions | 16,129 |

This extends the arithmetic check, not the decoder's physical fault coverage. It assumes the correct intended residue is obtained. Raw R ranges, noncanonical field encodings and FP8 byte identity still require their separate representation contract. No new code or precision is adopted.

## 4. Counterexample A — perfect byte readback, wrong PIM operand selection

**Checked exact construction; persistent shared read-control fault, no storage corruption required.**

Use:
\[
W=\begin{bmatrix}1&0\\0&1\\0&0\\0&0\end{bmatrix},\quad
C=\begin{bmatrix}1&1&1&1\\1&2&3&4\end{bmatrix},\quad
R=CW=\begin{bmatrix}1&1\\1&2\end{bmatrix},\quad x=(1,0).
\]
The intended output is (1,0,0,0). The original source, live W/R bytes, staged bytes and controller readback can all be exactly correct.

Suppose one persistent PIM k-address selector fault exchanges the two weight columns during both data and checksum execution. With
\[
P=\begin{bmatrix}0&1\\1&0\end{bmatrix},
\]
PIM consumes W P and R P while the validating controller reads the original stored order. It returns:
\[
\widehat y=(0,1,0,0),\quad\widehat z=(1,2),\quad
C\widehat y-\widehat z=(0,0).
\]

All values are small and exactly representable; no FP threshold, hash collision, cache echo, reference corruption or post-readback mutation is needed. A single shared selector fault affects several augmented logical symbols. Its physical presence in a particular LPDDR6-PIM implementation is **not established**.

For any common permutation P and any checksum matrix C:
\[
C(WP)x=(CW)Px.
\]
Therefore adding checksum rows or spanning workload probes does not break this coherent relationship. Reloading W/R or moving them to another storage address that still uses this selector reproduces it. The output gate does not trigger for any T>=0.

**Falsified inference:** independent original-byte validation of DRAM contents is sufficient to establish intended PIM operand delivery. It certifies bytes through the validating path. It does not certify a different internal path's ordering, address resolution or consumption.

**Assumption violated:** subsequent computation uses the verified image with its verified mapping. Explore names this dependency; it remains unimplemented and unmeasured.

### A stronger storage-repair trace: the two paths select different blocks

To include genuinely damaged stored state, take intended W first column (10,20,30,40), second column zero, intended R first column (100,300). Suspect block D still holds the coherent wrong pair W' first column (11,20,30,40), R' first column (101,301).

A faulty controller translation maps the logical staging destination D to physical D'. Correct original bytes are written to D', and fresh actual-cell readback from D' matches the independent original reference. Publication names logical D. PIM's internal translation instead selects physical D, so with x=(1,0) it returns:
\[
\widehat y=(11,20,30,40),\quad\widehat z=(101,301),\quad s=0.
\]

This trace needs both the preexisting coherent stored corruption and the controller/PIM mapping disagreement. It is not a single-cell claim. Readback is honest about the cells it inspected. The missing evidence is that they are the cells the consumer uses.

Do not label this as a wrong-byte publication inside the full trusted-mapping model. It is **wrong execution after validation of a different physical image**, outside that model.

## 5. Counterexample B — three checks can publish a wrong local repair outside the support bound

**Checked exact and GF(257) arithmetic; three damaged augmented rows.**

For one stored column, use C rows 1,j,j², j=1..4, intended W=0,R=0. Corrupt:
\[
\widetilde W=(1,-2,0,0),\quad\widetilde R=(0,0,2).
\]
The full storage syndrome is:
\[
S=C\widetilde W-\widetilde R=(-1,-3,-9)=-c_3.
\]
A bounded single-row decoder sees a unique row-3 error of -1 and writes W3=+1. Its candidate becomes:
\[
W_{\rm candidate}=(1,-2,1,0),\quad R_{\rm candidate}=(0,0,2).
\]
All three checks pass exactly:
\[
CW_{\rm candidate}=R_{\rm candidate}.
\]
All data weights fit INT8, and all later input projections preserve the wrong code-valid model. Same-check revalidation and retry from unchanged candidate storage cannot reveal the original zero generation.

An independent full original-byte comparison rejects it. Accordingly, this is a counterexample to **treating r3 as protection against an unbounded physical storage event**, not against its stated one-row correction/two-row rejection theorem or the guarded reload baseline.

The fault occupies two data rows and one checksum row; no observed DRAM topology or event rate is asserted. A real placement proof must exclude or separately handle this support. Increasing sampling of a narrower one/two-row campaign cannot establish that exclusion.

This also shows why checksum corruption cannot be replaced by an assumption that only W fails. Conversely, a genuine single augmented checksum-row error remains correctable under the proved exact code; do not invent an unconditional checksum-only misrepair.

## 6. Counterexample C — a persistent FP8 storage bit fault can bypass the repair entry gate

**Single deterministic finite-arithmetic witness; no calibration or workload-quality experiment.**

Choose k=512 and x_t=256. W row 2 is 256 throughout, W row 3 has only its first value 1/256, and other entries are zero. Use the two-row C from Section 4. Operands use **E4M3FN**, while products, accumulators, R encoding/storage and the comparator use **binary32**, round-to-nearest ties-to-even, sequential reduction, verification before output quantization.

The E4M3FN encoding of 1/256 is 0x02: clearing bit 1 gives 0x00. The 256 operands are representable in that format. These facts follow from the published exponent/subnormal definition. [ONNX float8 definitions](https://onnx.ai/onnx/technical/float8.html).

Generate R from the intended W before corruption. Its first entries are (256.00390625,512.01171875); later entries are (256,512). Explicit per-operation binary32 evaluation gives:
\[
y=(0,33554432,1,0),\quad z=(33554432,67108864).
\]
The healthy computed residual is zero.

Now a persistent bit-1 stuck-at-zero cell corrupts only the first byte of W row 3. MAC and checksum-compute paths are otherwise healthy. The runtime output becomes:
\[
\widehat y=(0,33554432,0,0).
\]
The exact projected output change is (-1,-3), but both computed FP32 checks still compare equal:
\[
s_{\rm computed}=(0,0).
\]
At the large totals, the small contributions are absorbed by rounding. Any proper residual norm is zero, so no nonnegative T initiates correction, retry or SUSPECT.

This is a 100% relative change in one output coordinate; task-level harm remains unknown. The architecture's actual precision, subnormal behavior, scaling and supported ranges are unselected. The witness requires wide products/accumulation: 256×256=65536 is not an FP8-stored product. It is an illustrative FP8-input/FP32-compute/check model, not evidence that the current PIEC hardware has this failure.

An exact original-byte guard detects 0x02 versus 0x00 if it covers the relevant consumption. A sufficiently precise full-column storage scan also detects the changed weight. Thus this does **not** defeat reload plus truthful readback when that protocol is invoked. It defeats an unconditional assumption that runtime numerical ABFT always invokes it.

The control starts with corruption of an active image. If the same stuck cell is encountered during a subsequently guarded staging write, physical readback rejects it safely. Guard cadence and exposure between validation and use determine which path applies; they are OPEN.

The user's single generous preselected T is unchanged. Making T smaller does not recover information already rounded away. No second numerical threshold, runtime statistics, representative replacement or deferred GPU study is proposed.

### Exceptional-value control

If a persistent accumulator fault produces NaN, the conditional implementation “recover when rho>T, otherwise publish” can fail open: ordered comparisons involving NaN are false. Inf-Inf can also generate NaN. These are documented arithmetic semantics. [NVIDIA floating-point special values](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).

No such PIEC implementation exists in the reviewed evidence. This is a predicate-validity control, not an observed bug. Complete validity handling can preserve the same single T.

## 7. Persistent hardware: successful writeback is not recovery progress

The distinction between altered bytes and defective hardware matters even when all validation is truthful.

| Fault / model | Checked or derived outcome | What can safely be claimed |
|---|---|---|
| One-time stored-byte corruption, original source deliverable, complete readback and consumption binding intact | Reload can restore intended image | Conditional storage repair |
| Cell forces intended 1 to 0 after every write | Fresh physical readback rejects each attempt | Safe failure; overwrite alone does not heal the cell |
| Persistent L0 multiplier-zero owns y1,z0 for W first column (10,20,30,40), R=(100,300), x=(1,0) | Each run gives y=(0,20,30,40), z=(0,300), s=(90,-10); memory readback can pass | Weight bytes are correct; resetting/reloading does not heal this lane |
| Relocation to another bank that still uses the defective PU/path | May reproduce the same execution fault | New address alone is not evidence of a new fault domain |
| Shared sign/scale path negates all data/check results after operand validation | y=(-10,-20,-30,-40), z=(-100,-300), s=0 | Correct byte storage can coexist with silent wrong computation |
| Protected quiescence, descriptor switch and record invalidation actually enforced | Obvious mixed/stale-generation traces are excluded | Conditional publication safety survives |

The sign/scale trace is an expanded shared-compute model; no actual fault site or incidence is asserted. Explore already sends recurring delivery/compute failures to exclusion, fallback or explicit failure. Availability of a genuinely different path is unresolved. Do not count “reload succeeded,” “readback passed,” “retry requested” and “intended output recovered” as the same metric.

## 8. Literature check and remaining evidence

**Fresh primary-source verification.** NOVA-Fortis Section 4.1 assumes memory ECC and controller handling of faults; Section 4.3 describes parity recovery and copy-on-write publication via atomic log append. Its restoration machinery relies on stated memory and publication semantics. [Original SOSP 2017 paper](https://cseweb.ucsd.edu/~swanson/papers/SOSP2017-NOVAFortis.pdf).

**Inference for this study:** the precedent supports separating reconstruction, validation and publication. It does not supply PIEC's missing controller/PIM consumption binding, clean alternate resource, atomic descriptor implementation or accessible OD-ECC redundancy. Its ECC assumptions are not adopted into PIEC, and its measured overhead is not transferred.

The existing reports provide no hardware fault distributions for the constructed mixed-row, shared-selector or mapping disagreement controls. The numerical witnesses establish possibility under stated models; they do not establish likelihood. No simulator implementation of tonight's transaction or matching performance/storage/energy measurement was found in the permitted evidence.

### Decision-oriented handoff, PROPOSED and not executed as a campaign

The later synthesis should prioritize **verification-to-consumption identity**, rather than another campaign proving that reread bytes match bytes written through the same path. The minimal discriminating controls are:

1. Truthful staged readback plus the shared-column swap in Section 4. Record controller-read bytes/addresses and actual PIM operand sequence separately. An implementation can reject/abstain or explicitly exclude the fault from its claim; a zero-syndrome wrong execution must not be called repaired computation.
2. The different-block D/D' trace. Track which physical image was validated and which was consumed; no cached-readback shortcut is needed.
3. Genuine one/two augmented-row controls versus Section 5's three-row misrepair. Preserve original-byte equality as the oracle and label the actual physical-support assumption.
4. Stuck destination and persistent multiplier-zero. With the bounded attempts proposed by Explore, require explicit nonpublication/failure or a demonstrated different resource; do not substitute indefinite retry for progress.
5. Section 6's persistent storage-bit witness as a future selected-arithmetic control. Byte detection, runtime alarm and end-to-end tolerance are separate observations.

This is a report handoff, not a new queue item, server execution approval or launch of the deferred FP study. Numerical T values and quality calibration remain under EXP-20261008-03, scheduling DEFERRED.

**Surviving conclusion:** independent original reload is the clearest storage-restoration baseline. Its reliability claim must stop at the validated boundary until the actual consumer path, physical fault isolation and trigger coverage are demonstrated.

## Appendix — Checks actually performed and reproducibility

- GF(257) modular Gaussian elimination: all 35 H triples for C=(1,j,j²), j=1..4; zero dependent triples.
- Supplied-error-residue lifting enumeration: 65,280 original/corrupted signed-byte pairs; zero incorrect intended lifts, 16,129 incorrect centered-error subtractions.
- Exact matrix arithmetic: shared-column swap, different validated/consumed image, r3 mixed-row misrepair, repeated multiplier-zero and zero-syndrome consistency.
- One finite FP witness: explicit Math.fround multiplication/addition, R encoding and residual computation. No sweep, calibration or campaign.
- Publication assumptions were reasoned about, not tested against an implemented state machine.

The finite FP witness is reproduced by:
~~~javascript
const f=Math.fround, k=512, x=Array(k).fill(256);
const W=[Array(k).fill(0),Array(k).fill(256),
         Array(k).fill(0),Array(k).fill(0)];
W[2][0]=1/256;
const C=[[1,1,1,1],[1,2,3,4]];
function dot(a,b) {
  let q=0;
  for(let i=0;i<a.length;i++) q=f(q+f(a[i]*b[i]));
  return q;
}
const R=C.map(c=>Array.from({length:k},
  (_,j)=>dot(c,W.map(w=>w[j]))));
const y=W.map(w=>dot(w,x)), z=R.map(r=>dot(r,x));
const damaged=W.map(w=>w.slice()); damaged[2][0]=0;
const bad=damaged.map(w=>dot(w,x));
const residual=yy=>C.map((c,i)=>f(dot(c,yy)-z[i]));
// y=[0,33554432,1,0], bad=[0,33554432,0,0]
// z=[33554432,67108864]; residual(y)=residual(bad)=[0,0]
~~~
The byte interpretation is specified separately by E4M3FN. Different product quantization, checksum precision, subnormal treatment or reduction order is a different contract.

For the lifting audit, use p=257; enumerate original=-127..127 and stored=-128..127; delta=(stored-original) mod p; intended=(stored-delta) mod p. Lift residues 0..127 directly, 130..256 by subtracting 257, and reject 128/129. Centering delta at 128 before ordinary subtraction produces the reported failure count. This tests reconstruction arithmetic with a supplied correct residue, not decoder identification.

## Input ledger and mutation scope

Required files were freshly fetched at the pinned main snapshot: RESEARCH_CONTEXT.md (30fb8d4ea721a3ef8c28a27a2550e7e8bc86d3ee), CURRENT.md (c141c47342d016c1b5ce2cf4437c5e670e9410ac), and all current 00_core files: CLAIMS_EVIDENCE.md (b19eecb5094ecde773ca1714c61a894a0f512d76), OPEN_QUESTIONS.md (ccda68d0de36a44c244148921e7bf498c6f814c4), ROADMAP.md (01c7d924ad70c1fdd2c2ea6923fd7943baac94a0). Tonight's Explore was present and read completely.

Relevant additional evidence was restricted to CURRENT's named files and the campaign analyses it explicitly delegates:

- [Workflow](../../AGENT_WORKFLOW.md), blob 3560ba55ff6a570bb7002cfc25f0f4d81151443e.
- [Queue](../../30_experiments/QUEUE.md), blob 15432b8be7f93c63c2ec80b2d9a5cf43b30e63d2.
- [Static-threshold and host review](../active/2026-10-08_static_threshold_rangeguard_review.md), blob 5a20848ea3391d35ee2a68120b32428d60564f4c.
- Campaign [README](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md), blob 992d021ea4ba65873099c846c7b4903810307e68; [full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md), blob ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94; [validation](../../30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md), blob e8e701b16c8f2a7dc17ab4479376b9047ef28a11.

CURRENT remains the October 8 handoff; the queue supplies the newer October 9 proposal status. No unlinked October 9 report body, repository-wide tree/content scan, historical meeting or simulator source was read in this pass. External primary sources were browsed separately.

**Write scope:** this dated Stress/Falsify report only, directly on main with readback verification. RESEARCH_CONTEXT.md, 00_core/, CURRENT.md and QUEUE.md remain unchanged. No proposal is marked APPROVED or CONFIRMED.
