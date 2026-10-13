# PIEC Stress / Falsify — Large-group rounded-code collisions

- **Date:** 2026-10-14, Asia/Seoul; heartbeat 2026-10-13T17:57:35.137Z.
- **Pass:** Stress / Falsify.
- **Source snapshot:** SeomgimJeong/PIMABFT_GPT, main at 373020139ea655eaebb84a657e48d454883776b2.
- **Target:** [tonight's Explore](2026-10-14_01_explore_large_group_guarantee_cost_frontier.md), prioritizing the larger-group guarantee/cost frontier requested in [CURRENT](../CURRENT.md) and the [October13 handoff](../active/2026-10-13_group_size_guarantees_and_cost.md).
- **Disposition:** Analytical findings, no selected G/r/format, canonical promotion, campaign execution or queue change.

## 1. Verdict

**The exact rank frontier and r2 distinct-owner construction survived this pass.** No serious counterexample was found with the complete exact code, full data/check ownership, correctly encoded storage, and trustworthy arithmetic/recovery assumptions.

The strongest new counterexample is to using the nominal **E4M3 W8 / two FP32 coefficient rows** as that exact large-group code. At **G128 and G256**, one actual W storage bit changes one correctly generated *rounded* encoding into another correctly generated rounded encoding. A full audit of that rounded code cannot detect or restore the original. Separately, one confined multiplier-zero fault at the same row produces a **zero runtime residual**, even with distinct physical owners and an exact wide verifier. At G16/32/64, the same family gives two rounded codewords only two raw bits apart, defeating unconditional sole-bit correction.

This does not contradict Explore: it explicitly rejects a uniform exact R32 interpretation at these sizes. The stress result strengthens its coefficient-loss argument into an information-loss and operational-fault counterexample. A nominal storage percentage must not be paired with a guarantee that requires different coefficient precision or representation.

Additional in-scope controls demonstrate helper-concentration miscorrection, field mixed-column failure, corrupted-word overflow, and retry/storage gaps. None refutes an appropriately certified exact implementation. No PIEC hardware defect, residual SDC frequency, task-quality loss or physical error rate is measured.

## 2. Scope and current evidence

**Repository facts.** Initial faults remain one raw stored W/R bit **or** a MAC computation fault, evaluated separately. Shared x, metadata, scales, verifier and ordinary addressing/control are healthy boundaries. No selector/control, RowHammer, burst or simultaneous cell+MAC mode is added. Persistent multiplier-zero is an analytical operation-level proxy; real LPDDR6 confinement and command support remain OPEN.

The updated [campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md), analyses, manifests and [QUEUE](../../30_experiments/QUEUE.md) supersede earlier PROPOSED snapshots:

| Completed software slice | Main denominator | Reported result |
|---|---:|---|
| EXP-20261011-01, K64 plus K128 follow-up | 244,480 primary policy records | Zero wrong publication/misrepair; 5,376 recurrence records exhausted recovery and ended DUE |
| EXP-20261011-02, Stage0/K32 only | 10,710 physical executions; 19,725 paired main outcomes | Six supported candidates: zero wrong publication/DUE/storage writes |
| Older K64 MAC expansion | Not executed | No enlarged-group or native evidence from this expansion |

Gate/control-inclusive analysis totals are different denominators. The MAC main executions are 90 clean + 5,760 persistent + 4,860 transient; paired outcomes and matched cell policies are not independent physical-rate samples. The manifests record base commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus a dirty/untracked execution tree and source/binary hashes. This pass read provenance; it neither rehashed the full tree nor reran the jobs.

These DONE results establish their declared integer T=0 software contracts. They do not select G4 as low-cost, validate G128/G256 dispatch, or establish native FP8/T/quality, actual redundancy, hardware cost or physical retention cadence. EXP-20261013-01 remains PROPOSED and does not inherit first priority over the group-size handoff. Its stale inline reference to an earlier experiment remaining proposed does not override current DONE entries.

## 3. Main counterexample: the rounded storage code loses single-bit distance

**Classification:** Sole raw W bit after correct generation by the stipulated rounded encoder; no MAC fault. This is a counterexample to that rounded layout's guarantee, not to the exact integer storage theorem.

Use K=1 and unit-scale finite E4M3. Define t=2^-9 and

A: W1=t (raw0x01), W2...WG=448 (raw0x7e)
B: W1=+0 (raw0x00), W2...WG=448.

Both are finite, numerically different matrices. With C0=(1,...,1), C1=(1,2,...,G), let S=G(G+1)/2. Their exact coefficients are

R0(A)=448(G-1)+t,   R1(A)=448(S-1)+t,
R0(B)=448(G-1),     R1(B)=448(S-1).

Suppose the stored canonical coefficients are RN32 of those exact values, independently prepared before fault injection. This assumption defines the candidate rounded encoder; it is not exact R=CW. No reference is regenerated after corruption.

**Literature facts.** The specified E4M3 format includes 448 and minimum subnormal 2^-9. The format does not select its arithmetic implementation. [Micikevicius et al., Table 1 and §4](https://arxiv.org/pdf/2209.05433v2). IEEE single precision uses finite significand fields and round-to-nearest-ties-to-even in the profile tested here. [NVIDIA, Floating-Point Format](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html). The following codeword-distance result is our derivation, not a claim from either source.

### 3.1 Checked raw encodings across every requested G

Hex pairs show R(A)/R(B). The final column counts the differing W bit plus differing stored coefficient bits; unchanged448 rows are omitted.

| G | FP32 R0(A) / R0(B) | FP32 R1(A) / R1(B) | This A/B pair's raw bit distance |
|---:|---|---|---:|
| 4 | 44a80010 / 44a80000 | 457c0008 / 457c0000 | 3 |
| 8 | 45440008 / 45440000 | 46750002 / 46750000 | 3 |
| 16 | 45d20004 / 45d20000 | 476c4000 / same | 2 |
| 32 | 46590002 / 46590000 | 48669000 / same | 2 |
| 64 | 46dc8001 / 46dc8000 | 49636400 / same | 2 |
| 128 | 475e4000 / same | 4a61b900 / same | 1 |
| 256 | 47df2000 / same | 4b60de40 / same | 1 |

At G128, R0(A)=56896+t. FP32 spacing is2^-8, t is half an ulp, and the base has an even significand, so it rounds to56896. R1(A)=3698240+t has spacing .25 and also loses t.

At G256, R0(A)=114240+t has spacing2^-7, so t is a quarter of an ulp; R1(A)=14736960+t has spacing1. Both round to the corresponding B coefficients. These are significand-loss examples, with no overflow or nonfinite values.

This table is a pairwise witness, not a global raw-code distance proof at G4/G8. Signed-zero and nonfinite boundaries can impose other limitations even when this particular pair is three bits apart.

### 3.2 G128/G256: an actual sole-bit corruption becomes another codeword

Clear W1 bit0, 0x01->0x00, in A. This is one 1->0 logical raw-cell case with fixed appropriate polarity. All stored R bits stay unchanged. The resulting complete stored image is exactly B, including its correctly rounded coefficients.

Consequently:
- Recomputing all rounded column checks sees a valid B encoding.
- Scanning every W/R bit does not provide a syndrome or an original-value locator.
- Retrying with the same stored image computes B again.
- A decoder observing only current W and these two stored checks cannot distinguish healthy B from damaged A.

The numerical matrix changed, not just a zero sign. With x=1 the intended row1 output t becomes0. No workload-quality effect is asserted, but this is numerical wrong acceptance with no code-based indication.

An independent pristine image or additional retained evidence can change this information boundary; its availability and cost cannot be assumed from the two-check coefficient ratio. If an audit instead insists on exact R=CW, original A already fails its exact-code eligibility test. That correctly rejects this layout; it does not supply a protection theorem for its rounded encoding.

### 3.3 G16/G32/G64: competing one-bit explanations

Here R1(A)=R1(B), and R0 differs by one bit: bit2, bit1 or bit0, respectively. Receive W1=0 with R0(A) still stored.

This image is one bit from A, by restoring W1 bit0, and one bit from B, by clearing the differing R0 bit. Equivalently, it can arise from A by one W 1->0 fault or from B by one R0 0->1 fault. These are separate sole-bit histories, not two simultaneous faults. Both logical direction cases are allowed when physical polarity/layout is unspecified; a separately known restrictive physical model would have to be analyzed explicitly.

Thus no decoder using only this rounded image can guarantee original-word restoration for every sole-bit history. It may detect inconsistency and safely abstain; it cannot claim universal correction. Repeating the same audit does not choose between the histories.

These collisions extend the larger-G precision gate from “an exact coefficient cannot fit” to “the rounded storage code lacks the necessary information.” The completed exact W8/R16 G4 campaign is unaffected.

## 4. The same precision loss hides a single confined MAC fault

**Classification:** One persistent row1 multiplier-zero fault; all stored bytes, x and verifier healthy. There are no cell faults. Assume the G+2 complete distinct owners are available so that ownership itself is valid.

Use A above and x=1. Every primary row contains one product. The intended native finite FP32 outputs are (t,448,...,448). Check dots with the rounded stored FP32 coefficients and x=1 return those coefficients exactly; K1 avoids reduction-order ambiguity.

The row1 fault returns0. An exact wide controller now computes the following syndrome in numerical units:

| G | Healthy residual against rounded checks | Residual after row1 multiplier-zero | Possible decision |
|---:|---|---|---|
| 4,8 | (0,0) | (-t,-t) | Correct row1 above T under the exact eligible contract |
| 16,32,64 | (0,t) | (-t,0) | Looks like check0 corruption |
| 128,256 | (t,t) | (0,0) | Accepts wrong row1 without any residual-triggered recovery |

For G16/32/64, a checksum-capable singleton decoder above T can rebuild check0 from the wrong observed data, leave row1=0, and recheck zero. Below T it can simply accept row1=0. That behavior assumes the decoder actually permits check-only repair; it is not attributed to an implemented native decoder.

For G128/G256, no nonnegative T helps trigger recovery because the syndrome is exactly zero. Even detecting-only verification is blind. The native row values match their specified healthy K1 computations; the failure is the encoded-check relationship. Exact 320-bit arithmetic cannot recover information already discarded in the coefficient storage.

This falsifies attaching the exact distinct-owner theorem to nominal rounded FP32 coefficients. It does **not** falsify Explore's wider exact coefficient examples or claim that every small numerical deviation harms a task. Final FP8 conversion preserving the specified subnormal can also retain the distinction between t and0; actual conversion policy remains OPEN.

## 5. Rank and ownership conditions that survived

For the compressed augmented word, retain H=[C|-I]. With unrestricted error amplitudes inside each complete lane support F_l, the necessary comparison is:

- Detection or recovery after independently knowing the lane: H restricted to F_l is injective.
- Correction of an unknown lane: H restricted to every F_l union F_k is injective.
- Singleton correction with safe rejection of lane errors: H restricted to every F_l union {j} is injective.

A syndrome-derived singleton index does not independently identify the physical lane. Checksum coordinates, planes, resets, merges, conversion and final writes belong in the supports.

For the four reused primary lanes, q=G/4, separately contained helpers and full-spark H, the independently reviewed minima remain:

| G | q | Detect / known-lane r | SEC-safe r | Unknown-lane-correcting r |
|---:|---:|---:|---:|---:|
| 4 | 1 | 1 | 2 | 2 |
| 8 | 2 | 2 | 3 | 4 |
| 16 | 4 | 4 | 5 | 8 |
| 32 | 8 | 8 | 9 | 16 |
| 64 | 16 | 16 | 17 | 32 |
| 128 | 32 | 32 | 33 | 64 |
| 256 | 64 | 64 | 65 | 128 |

The separately stated local-four-domain minima also survive: ceil(G/3) for detection, ceil((G+4)/3) for SEC-safe rejection, and G for unknown-lane correction. These are envelope/code requirements, not observed rates or native mode coverage.

For r2 distinct-owner placement, every H column pair is independent over exact rational arithmetic for all seven G values. The required participating domains remain 6,10,18,34,66,130,258; four-lane PU packing lower bounds are2,3,5,9,17,33,65. Logical labels or available PU counts do not prove the physical execution contract.

### 5.1 Operational lane-reuse controls

We independently checked Explore's one-multiplier-zero examples. Rows1,5,9,... share a reused lane; x=1, K1. No post-output fault vector is substituted for the initiating fault.

| r / affected rows | Nonzero W values | Result |
|---|---|---|
| r2, rows1,5 | (1,1) | s=(-2,-6); SEC wrongly writes healthy row3=2 and rechecks zero |
| r2, rows1,5,9 | (1,-2,1) | Both moments zero; no alarm |
| r3, rows1,5,9 | (-3,-6,1) | s=8h3; SEC wrongly writes row3=-8 |
| r3, rows1,5,9,13 | (1,-3,3,-1) | All three moments zero |
| r4, rows1,5,9,13 | (-5,-15,5,-1) | s=16h3; SEC wrongly writes row3=-16 |
| r4, rows1,5,9,13,17 | (1,-4,6,-4,1) | All four moments zero |

These legal INT8/E4M3 fixtures confirm the difference between detection and correction-enabled safe rejection. They do not refute the qualified distinct-owner construction. Invisible cases trigger no retry regardless of T>=0; naive SEC can consume a visible alarm without requesting retry.

A separate helper-concentration control works at any G and r: W1=1, others0, x=1, so every moment check is1. Let one faulty multiplier-zero helper compute **all checks**. Primary data remain healthy, checks become0, s=h1, and naive SEC erases healthy row1, then rechecks zero. Increasing r does not fix this. The helper owns r coordinates, violating the required complete support condition. No rounding or invented shared-control fault explains the escape.

## 6. Field and full-word arithmetic controls

### 6.1 More moment rows and p>G do not certify mixed columns

**Classification:** Exact integer/field comparison, one reused-lane multiplier-zero fault, healthy storage and checks. This is an uncertified code control, not an adopted field/native protocol.

At G256, r4, p=263 and C rows1,i,i^2,i^3, put W=(19,-11,-8) at rows(1,9,253), all on reused lane0, with x=1. Their clean integer moments are

(0,-2104,-512944,-129562216),

or (0,0,169,0) modulo263. The fault zeros those data outputs, producing s=(0,0,94,0). A check-capable SEC decoder interprets it as check2 corruption, rebuilds that healthy check to0, and accepts wrong all-zero data.

The mixed minor containing h1,h9,h253 and the degree2 checksum column vanishes: after that check column is removed, its data determinant for exponent rows(0,1,3) contains the factor1+9+253=263. Thus even these three actual data errors can alias a singleton despite having four checks and p>G. The operands are legal INT8; no claim that19 is E4M3-representable or that this field multiplication exists natively is made.

This operationalizes Explore's mixed-minor warning. Its full-spark assumption survives. GF256's257 projective directions also remain insufficient for258 pairwise independent r2 columns at G256.

A distinct residue control shows why field recovery is not integer recovery: row1 W=(96,96,64,1), x=(1,1,1,1), gives integer output257. With r2 checks over GF257, its stored/runtime field contribution is0; a confined row1 multiplier-zero fault returning integer0 is also residue0. The field word is unchanged while the intended INT32 result differs. This only rejects an unsupported residue-to-integer lift; a raw-word codec or separately proved reconstruction has a different contract and cost.

### 6.2 Clean coefficient width does not cover a raw sign bit through multiplication

**Classification:** One R cell fault; no MAC defect. Assume healthy arithmetic implements specified INT32 wrap.

Use an integer G256/r2 candidate with R1 stored as INT32, K1, all W/R initially0 and x=-128. Flip R1 sign cell0->1: stored R1 becomes -2^31. The exact check product is +2^38=274,877,906,944, but a wrapping INT32 return is0. All returned data/checks remain0, syndrome is0, and no runtime repair is triggered.

This is latent R corruption, not immediate wrong data. A trusted full-word column audit detects it; sufficiently wide checked product/return arithmetic preserves it. The example refutes applying a clean range bound to every physically stored R bit. The completed R16 integer policies do not validate this wider corrupted-word path automatically. An exact controller cannot reconstruct bits already lost before the interface.

## 7. Cost implications without selecting a replacement

The nominal two-FP32 coefficient ratios are 200%,100%,50%,25%,12.5%,6.25%,3.125% for the seven G values. The collision examples reject coupling the last several entries to an exact-code claim; they do not prove that large groups are intrinsically unaffordable.

Explore's sufficient exact standard-format examples cost8,8,12,12,12,16,16 bytes/column: at G128/G256,12.5%/6.25%. These are examples, not lower bounds or evidence of native FP64 multiplication.

The same finite unit-scale lattice permits capacity accounting in signed fixed-point units of2^-9. Sufficient signed widths for (R0,R1) are:

| G | Signed fixed-point bits | Separately byte-packed coefficient bytes |
|---:|---|---:|
| 4 | (21,23) | 6 |
| 8 | (22,24) | 6 |
| 16 | (23,26) | 7 |
| 32 | (24,28) | 7 |
| 64 | (25,30) | 8 |
| 128 | (26,32) | 8 |
| 256 | (27,34) | 9 |

This is an analytical capacity ledger, not a new implementation or proposed feature. At G128, exact fixed-point capacity can equal the nominal eight bytes while representing different information from two FP32 words. At G256, nine byte-packed bytes are3.515625% of W payload. Sign/carry decoding, all corrupted stored patterns, product/return width, native streams, alignment and placement remain obligations; capacity does not establish executable low-cost protection.

Independent domain availability, copies, row work, partial/result transfer, retained objects, audits and actual recovery must be charged with the precision. The r2 universal finite-FP32 outer representation through G256 also survives: signed286 for sum,294 for weighted object,295 for weighted syndrome and296 for the conservative direction-difference intermediate. Five 64-bit limbs suffice for this specific exact outer path. They do not restore a rounded canonical coefficient or raise code distance.

## 8. Retry, storage, FP and shared-path limits

The now completed software audit/repair/readback evidence must be preserved. The following boundaries remain distinct:

- A corrected output or returned checksum does not itself rewrite W/R. With W=(1,0,...),R=(1,1),x=1, one INT16 R0 sign fault0x0001->0x8001 changes it to-32767. Canonical runtime can repair the returned check and publish correct data while M0 storage remains dirty. Reset/reread repeats the state.
- F4/PQ checks do not consume canonical R, so that R mutation is invisible to those checks for every x. With x=0, canonical runtime also masks a coefficient fault. A declared full audit adds actual observation, traffic and storage repair; it is not obtained from output success.
- Same-cell recurrence after correct rewrite is renewed retention exposure, not a fresh random fault on every read or a permanent stuck cell. Exhausting a bounded budget and reporting DUE is a supported safe outcome;5,376 main software records already exhibit it. No physical safe exposure interval follows from those records.
- A persistent MAC fault survives accumulator reset and same-owner replay. Zero-syndrome cases request no retry; miscorrected codewords can absorb an alarm. Visible rejection needs an independently justified recovery path or terminal outcome.
- Shared faultable partials or a recombiner can give one owner several final coordinates even when dot labels differ. The complete support certificate must include those operations. Correct controller/verifier assumptions are not an automatic certificate for reused MAC work.
- FP native matching and nonlinearity remain separate from coefficient exactness: exact R alone does not prove native Rx=Cf. Signed-zero-only changes are numerically invisible; NaN/Inf require the invalid disposition before comparisons. Ordered NaN comparisons are false, so a numerical threshold shortcut is insufficient. [NVIDIA, Special Values](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html).
- One generous preselected metadata T remains the policy. No T choice, mandatory dual tolerance, statistical runtime threshold, representative replacement or deferred GPU quality study is introduced. Below-T numerical deviations may remain accepted; zero residual from a code collision provides no recovery signal at any T.

## 9. Handoff: what is falsified and what survives

Reject these enlarged interpretations:
1. A nominal R32 percentage preserves an exact all-bit storage or confined-lane theorem as G grows.
2. Counting r checks proves safe singleton correction/rejection without mixed-column rank and complete fault footprints.
3. Remote checks can all share one helper and remain independent.
4. Exact post-interface verification, unchanged retry, or a zero recheck restores discarded information and persistent storage/hardware state.

Keep the conditional larger-group direction. The next review must pair **actual encoded precision/raw-word semantics** with **complete domains and decoder guarantee**, then charge storage/work/transfer/audit/recovery. The larger-G scalar collisions are decisive negative controls for that review; they do not authorize a new campaign or select fixed-point, FP64, a field, replication or a final group.

What is still missing: a physically supported G+2-owner placement for low-r groups; documented native check arithmetic/returns and matching function; a full corrupted-word bound; actual accessible array redundancy; native storage observation/recovery; and measured hardware cost/quality. Existing zero observed SDC and analytical coefficient ratios cannot supply those facts.

## 10. Work performed and read receipt

Only lightweight deterministic algebra/scalar checks ran:
- Seven G cases: exact dyadic coefficients, RN32 words, XOR/popcount distances and the cell/MAC residuals.
- Six supplied lane-zero moment fixtures and the GF263 mixed-check alias.
- The INT32 corrupted-R product/wrap, GF257 residue example, and G256 finite-return capacities.
- Independent reviews of rank minima, complete ownership, current DONE evidence and storage/retry boundaries.

Math.fround/DataView examined the stipulated FP32 format; it did not implement an FP8 codec or simulate a device. BigInt arithmetic supplied exact identities. There was no fault sampling, native decoder, existing campaign rerun, GPU/server job, threshold sweep, simulator or hardware experiment. The two external code-paper URLs referenced by Explore timed out during retrieval; no new source-backed claim is drawn from those failed fetches. The coding conditions here are independently stated algebraic derivations.

Required context/core were freshly retrieved at the snapshot and their unchanged blobs reconciled with complete prior readings. All three files in the enumerated 00_core directory are unchanged. CURRENT, the new priority handoff, changed workflow and tonight's Explore were read. Additional root/agent reads were limited to the named queue/campaign README and its expressly authorized linked analyses/provenance. No unlinked historical report body, source/shard scan or proposed future artifact was opened.

| Source | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| October13 group-size handoff | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| Tonight's 01_explore_large_group_guarantee_cost_frontier.md | 9d2e99e09c441b737770792ce848274b8ea75520 |
| 30_experiments/QUEUE.md | 84d709546e0fcd0481705ee967265e7135a4f21e |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |
| Completed MAC analysis | 8cbf8d33b43d33c3ea0c798cdf2917383ad34f53 |
| Completed MAC manifest | aeadf09b4aded570060bda2acedb8dff8fd380a7 |
| Completed cell analysis | a09abbc294d055c666f7d73d563c737dca8633d1 |
| Completed cell manifest | a7fbe9a1855960927f612244ffa10ad85ab8d79e |

The run analyses/manifests are the exact pilot paths linked by the completed README. The entire queue was fetched; detailed review covered relevant statuses/contracts and retained-field provisions, not a recursive survey of its links.

This pass writes only this dated report to main, with exact readback and commit-file verification. RESEARCH_CONTEXT, 00_core, CURRENT, QUEUE, run artifacts, proposal statuses and scheduler settings are unchanged.
