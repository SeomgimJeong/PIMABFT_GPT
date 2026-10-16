# PIEC Stress / Falsify — PARTIAL: sparse checksum boundaries

- **Date:** 2026-10-16, Asia/Seoul; heartbeat 2026-10-16T04:27:24.709Z (13:27:24 KST).
- **Branch/snapshot:** SeomgimJeong/PIMABFT_GPT, main at dddeb5d726757220c14cefd60cca6f8ec6b76223.
- **Status:** **PARTIAL — required same-night 01_explore report absent.**
- **Write scope:** This dated report only; no canonical, CURRENT, queue, experiment-status or scheduler changes.

## 1. Missing predecessor and scope of this result

The nightly directory contained no file with prefix 2026-10-16 at initial inspection and at the repeated inspection before drafting. Therefore the required 2026-10-16_01_explore report could not be read, and this pass cannot identify or claim to have attacked its strongest candidate.

[AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) requires: “Later passes must list any missing predecessor reports and mark their work PARTIAL.” The October15 Explore name was visible in directory metadata, but its body is neither tonight's report nor a report linked by CURRENT; it was not substituted or opened. No conclusion about scheduler activation, failure or pause follows from the missing repository artifact.

Useful work continued within the authorized read boundary: the required context/core/CURRENT, CURRENT's priority handoff, workflow, inline queue proposals, the linked October13 synthesis, and the named completed campaign evidence. The supplementary target is **Candidate S as defined inline in EXP-20261014-01**. That is an explicit context-audit choice, not a reconstruction of the unavailable Explore pass.

**Finding:** the queued exact-integer sparse SEC-safe theorem survives this audit. A hypothetical FP8/FP32-checksum port has a concrete raw-bit ambiguity and wrong-repair path at G64/G128/G256. This falsifies importing the theorem by merely changing stored check formats. It does not refute the exact candidate or establish a new defect in an implemented PIEC system.

## 2. Evidence and preserved boundaries

**Repository facts.** [CURRENT](../CURRENT.md) and the [group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) prioritize guarantees and total costs for G={4,8,16,32,64,128,256}; G4 is not an adopted low-cost design. [QUEUE](../../30_experiments/QUEUE.md), blob 5fc71f5aac77053709fae75d476e2d575e21b7e8, keeps EXP-20261013-01 and EXP-20261014-01 PROPOSED. Their trial counts and required output paths are plans, not executed results.

Fresh review of the named [completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) and linked analyses confirms:

| Evidence | Completed scope and main denominator | Reported outcome |
|---|---|---|
| EXP-20261011-01 | K64/K128, 244,480 primary policy records | Zero wrong publication/misrepair; 5,376 recurrence records ended DUE after bounded recovery |
| EXP-20261011-02 | Stage0/K32, 10,710 physical executions and 19,725 paired main outcomes | Six supported candidates: zero wrong publication/DUE/storage writes |
| Older K64 MAC expansion | Not executed | No larger-G execution evidence from that expansion |

These are exact-integer software contracts, not physical error-rate samples, native FP8 validation or hardware cost measurements. Earlier PROPOSED statements inside the October13 synthesis do not override current DONE entries. The completed repair/readback evidence is preserved.

Fault slices remain one raw W/R cell **or** one MAC fault, separately. Shared x, metadata, scales, verifier and ordinary control/addressing are healthy boundaries. No selector, arbitrary control, burst, RowHammer, permanent stuck storage or simultaneous cell+MAC mode is added. A persistent MAC proxy is distinct from recurring retention after correct rewrite. FP8 direction and one preselected generous metadata T are preserved; no T sweep, runtime statistics, second compulsory tolerance, representative replacement or deferred GPU/quality study was run.

## 3. Sparse exact code: what survived

Candidate S has q=G/4 stripes, four primary owners, a separate owner for all local checks P_j, and another separate owner for Q. Its tags are a=(-2,-1,1,2). Over exact integers/rationals, parity-check columns are

data(j,l): (e_j,a_l),
local check P_j: (-e_j,0),
global check Q: (0,-1).

There are q+1 check equations. The integer controls use the queue's T=0 reference; this does not select the project's FP acceptance threshold. One primary owner affects one data coordinate in every stripe; the P helper affects q local check coordinates; the Q helper affects one coordinate. Complete supports must include products, reset/update, partials, conversion, returns and publication.

**Derivation.** Every primary-owner support has independent stripe components. Adding one outside singleton contributes a nonzero new tag difference, because all four tags are distinct and nonzero and local checks have tag0. The P-helper support spans the stripe components but not the bottom tag component; any outside data/Q singleton adds it. The Q-helper support and any other singleton are also independent.

Thus H restricted to every owner support plus a competing singleton is injective. This is code visibility and exact-decoder safety; positive-T acceptance can still retain small nonzero deviations. The exact six-domain code detects one-owner numerical errors and allows safe singleton correction/rejection. No serious counterexample was found within these stated conditions. It does not imply unique recovery of an arbitrary multi-output faulty lane.

### Persistent rejection is safe failure, not successful retry

Use G16, K1,x=1,W1=-1,W5=1, other weights0. Both nonzero rows use primary owner0. Healthy local checks are P=(-1,1,0,0), Q=0. One persistent multiplier-zero fault at owner0 returns all-zero data and

s=(1,-1,0,0,0).

No singleton column has two stripe components, so rejection is appropriate. Reset/retry on the same owner repeats the observation; bounded DUE is the correct outcome. The fixture pads to larger G. It does not refute Candidate S, whose queue contract explicitly permits this exhaustion. It falsifies the stronger assumption that any visible persistent error is eventually healed by reset and unchanged replay.

### Sharing a primary owner with Q defeats the certificate

Deliberately assign Q to primary owner0 instead of its distinct helper. With W1=1,others0,K1,x=1, a multiplier-zero fault now zeros y1 and Q while P0=1 remains healthy. Syndrome is(-e0,0), exactly the direction of a sole P0 error. A naive singleton decoder rebuilds P0=0 from the wrong data and accepts the wrong all-zero word after rechecking.

This is one in-scope MAC initiation, with all operands small and exact. It violates the explicit six-domain mapping; it is not a counterexample to the certified graph. Saving that helper requires a different proof and cost contract, not merely relabeling the shared operations.

## 4. New precision boundary for a hypothetical FP8/R32 port

**Classification:** One raw W-cell fault after correct generation by a stipulated rounded encoder, no MAC fault. This section changes the representation for analysis; Candidate S's specified INT8/whole-byte pilot is not claimed to use it.

Assume unit-scale finite E4M3FN W and both local P coefficients and global Q stored as round-to-nearest-even FP32. Let t=2^-9. For G=64,128,256, use

first stripe: W=(0,0,t,448),
every other stripe: W=(-448,-448,448,448).

The local checks are P0=448+t and all other P_j=0. The exact global check is

Q=B+t,  B=896+2688(q-1).

**Primary-source facts:** E4M3FN represents raw 0x01 as 2^-9 and raw 0x7e as 448; its variant and bias matter. [ONNX float8 specification, E4M3FN values](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2). The rounding profile here is nearest, ties to even, with finite significand precision. [NVIDIA floating-point documentation](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). Neither source validates a PIM implementation or the code below; the following distances and decisions are derived here.

| G | q | B | FP32 spacing at B | Stored Q raw | t retained in Q? |
|---:|---:|---:|---:|---|---|
|64|16|41216|2^-8|0x47210000|No; half-ulp tie to even base|
|128|32|84224|2^-7|0x47a48000|No|
|256|64|170240|2^-6|0x48264000|No|

P0 retains t exactly: FP32 raw0x43e00040. Replacing W3=t by W3=0 gives P0=448, raw0x43e00000, and exactly the same stored Q. Every other W/P byte is identical.

Consequently the two correctly generated rounded codewords differ by **exactly two raw bits**: W3 bit0 and stored P0 bit6. This is a pairwise witness, not a global distance claim.

Receive W3=0 with P0=448+t still stored. There are two allowed sole-bit histories:
1. Original first image: W3 bit0 cleared 1->0.
2. Original second image: P0 bit6 set 0->1.

These are separate one-cell cases, not two simultaneous faults. With unspecified physical polarity/layout, both logical direction cases remain possible; a narrower known physical model would need its own proof. Current stored W and these checks cannot unconditionally determine the original image. Independent pristine evidence would change that information boundary and must be specified and charged.

### Runtime and storage miscorrection path

For the first history, use K1,x=1 and healthy exact verification. Intended data y3=t becomes0. The numerical syndrome has

s_P0=-t, all other s_P=0, s_Q=0.

This mimics a sole local-check error. A checksum-capable singleton decoder can rebuild P0 as448, leave wrong data0, and pass every same-code recheck. A storage decoder insisting on a one-bit reversal can also choose the wrong P0 bit reversal: both explanations satisfy that test under this rounded code.

If the configured unnormalized T<t and this check-repair rule is enabled, wrong repair can occur. If T>=t, the policy can accept the wrong data without starting repair. No T is selected, and task harm is not measured. The counterexample concerns loss of a distinguishing tag, not task tolerance.

An exact audit requiring Q=CW would reject the original rounded image as ineligible. That preserves the exact theorem; it does not establish a correction guarantee for a rounded replacement. Adequate exact coefficient representation is not refuted, and no particular replacement is adopted. More local check rows alone do not restore the global information discarded in Q.

## 5. Remaining reliability boundaries and evidence gaps

The context audit also retains the following distinctions:

- F4/raw P/Q output checks do not consume canonical R. A sole R cell can remain corrupted with unchanged output checks; this is latent storage damage, not output SDC or proof of storage repair.
- Output/check reconstruction does not rewrite W/R. Actual software write/readback/recurrence evidence now exists for its declared integer policy; physical PIM access and safe cadence remain OPEN.
- One faultable partial or final accumulator shared between data and checks can create a zero residual or wrong accepted repair. The complete physical support is decisive.
- Native rounded Rx=Cf is not implied merely by exact stored R. Matching reduction/rounding/epilogue and lossless retained check objects remain separate obligations.
- Signed-zero numerical equivalence and nonfinite validity handling remain publication boundaries. Invalid values must not acquire acceptance merely through an ordered comparison; no nonfinite-correction extension is adopted.
- Single-T acceptance can retain nonzero numerical deviations. A numerical correction proof above T is not an all-published-results exactness guarantee.

No supported exact-code failure was found in the permitted candidates' stated models. The strongest supplementary falsification is the naive FP32 global-tag port above. The missing same-night Explore prevents checking whether today's actual candidate already rules it out, uses a different code, or has different assumptions.

## 6. Work, read receipt and required continuation

Executed only three deterministic FP32 scalar/bit checks, exact dyadic identities and the two sparse syndrome controls. Math.fround/DataView verified the Q words, P0 XOR0x40, pair distances2 and wrong-repair zero rechecks. Independent mathematical reviews checked the support argument and scope classification. No FP8 codec, MAC simulator, fault sampling, calibration, GPU/server job, existing campaign rerun or hardware experiment was implemented or executed. These are not SDC rates.

Required context, all three enumerated 00_core files and CURRENT were read in full. Additional reads were restricted to CURRENT's named workflow, priority handoff, queue, linked October13 synthesis, and completed campaign README/expressly linked analyses. QUEUE was fetched completely; relevant statuses, native-word provisions and the complete inline EXP-20261014-01 section were inspected. Queue links did not authorize a recursive nightly/source scan.

| Source | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md |7df777ec77efa1fc7e958581a52be5166415d90b|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b|
|00_core/ROADMAP.md|38e71e43d300cfcecfe26ac8ba9c88423c1691ac|
|10_workspace/CURRENT.md|3efcf8300a89d410739c09082fb22be1c4c83d49|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|October13 group-size handoff|f76965787673eabe286072f415fd53c2c9497490|
|30_experiments/QUEUE.md|5fc71f5aac77053709fae75d476e2d575e21b7e8|
|Linked October13 synthesis|dd9d5b444d3ac791e88bb95f03658dc78c5f308d|
|Completed campaign README|ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|
|Completed MAC analysis|8cbf8d33b43d33c3ea0c798cdf2917383ad34f53|
|Completed cell analysis|a09abbc294d055c666f7d73d563c737dca8633d1|

The analyses are the exact pilot paths linked from the completed README. No unlinked October14/15 nightly body, run manifest, source tree, shard or future result artifact was opened this turn.

**Outstanding:** obtain the missing October16 Explore, identify its strongest candidate and reconcile its actual assumptions against these supplementary cases. Until then this is a PARTIAL Stress pass, not certification or falsification of the missing report. Only this dated file is saved directly to main, followed by content readback and a commit-file check.
