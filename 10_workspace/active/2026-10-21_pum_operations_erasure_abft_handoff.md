# Daytime handoff — erasure diagnosis, checksum limits and operation-level PuM protection

- Date: 2026-10-21, Asia/Seoul.
- Discussion covered: October16–17 coding/diagnosis discussion and October21 PuM discussion.
- Authorization: the user explicitly requested “github에 우리 논의 사항을 업데이트하고, 현재까지 밤연구 현황 알려줘”.
- Status: the operation-level research objective is user-requested. Architectures, codes, diagnosis, checkpoint and recovery mechanisms below remain PROPOSED/OPEN unless already confirmed in RESEARCH_CONTEXT.
- Read snapshot: main ada0149ac346caa61d0fe33d098f9755e9c74827. No experiment, simulator campaign or schedule change is authorized by this documentation request.

## 1. User objective and preserved decisions

The user wants to identify risks at each PuM operation and investigate how to cover them. Analyze operation → physical fault location/persistence → affected data/checksum coordinates → detection/correction/erasure/replay eligibility → complete cost. Studying every operation does not automatically adopt every possible decoder/control/burst fault or promise universal correction.

Preserve checksum-based correction rather than RangeGuard representative replacement; tolerate numerically acceptable perturbations using one generous preselected metadata T; host preparation/delivery is the candidate placement. No per-execution mean/variance threshold generation or compulsory second runtime tolerance. FP8 remains the initial direction. Empirical T/quality/FP-correction calibration remains user-DEFERRED to GPU/large simulators.

The primary confirmed model remains post-encoding raw sole-cell/sole-bit W/R damage, persistence until genuine repair, same-cell/polarity recurrence after correct rewrite, and separately evaluated MAC faults. Shared x, scales, metadata, verifier and ordinary addressing/control retain explicit healthy/separately protected boundaries. PuM primitive risks are now an explicit analysis task; a native PuM catalogue, rates and expanded protection claim have not been selected.

PinMAT is reference material, not PIEC's adopted architecture or experiment result.

## 2. OD-ECC discussion — comparison, not a new adoption

The existing research direction studies replacing OD-ECC protection in the relevant PIM W/R region and reusing redundancy for checksums. Coexistence of OD-ECC and ABFT is a useful comparison. Disabling an ECC decoder does not itself expose its array bits for user checksum reads/writes.

The attached LPDDR6-PIM draft routes bank-to-PU loads through OD-ECC. Replacing/bypassing it is a hardware change, not a demonstrated software setting. OD-ECC can remove supported raw single-bit storage errors before compute, but does not establish general MAC correctness. Region selection, host reads, metadata protection, raw visibility and actual reusable capacity remain OPEN.

A generous T may reduce recovery attempts. It does not by itself reduce checksum count, coefficient width or clean-path computation. Link parity is not an additional stored array budget. No final coexistence/replacement configuration or measured benefit was selected in this discussion.

## 3. Detection, correction and distance

For an exact systematic numerical code V=(y,z), z=Cy, H=[C|-I], syndrome is s=H e. An error coordinate is a data/checksum value, not a physical fault or necessarily one raw bit.

- Detection: a supported nonzero error must not give zero syndrome.
- Correction: distinct supported error explanations must not give the same syndrome.
- Erasure: unreliable coordinate locations are independently known; only their values remain unknown.
- Hamming distance counts differing coordinates, not numerical error magnitude. Changing 10→11 or 10→10^9 both changes one coordinate.

With a properly constructed exact code of r independent checks attaining d_min=r+1, reject-only detection covers up to r erroneous coordinates; correction of t and safe rejection up to s≥t require t+s≤r. Row count alone does not prove the needed minors/ranks. Finite-field choices and rounded FP encodings need their own proof.

| r | Reject-only detection | Correction-enabled guarantee |
|---:|---|---|
| 2 | Up to 2 coordinates | Correct 1; 2 can miscorrect |
| 3 | Up to 3 coordinates | Correct 1 and reject 2 |
| 4 | Up to 4 coordinates | Correct 2, or correct 1 and reject up to 3 |

Keep the concrete ambiguity: y=(10,20,30), checks60/140. Errors (0,2,0) and (1,0,1) both give (2,4). A single-error decoder changes received (11,20,31) to wrong (11,18,31), which passes both checks. A third square-weighted check distinguishes this pair: residual10 versus8. Nonzero syndrome and zero post-repair syndrome do not establish correct repair.

### Coefficient choice

Prime coefficients or fractional coefficients can break particular cancellations or improve separation for a restricted, explicitly stated fault set. They do not lift the general linear-code d_min≤r+1 bound.

For sum and weights(2,3,5), error(1,-2,1) becomes visible in the weighted check, but error(2,-3,1), and every scalar multiple, still has both checks zero. Actual physical reachability must be checked before using a mathematical pattern as an in-scope failure.

The relevant coefficient-design objective is separation from the clean acceptance region AND from competing correction explanations under fixed precision/range/cost. Merely scaling every coefficient increases signal and numerical range without adding information. Large primes can widen R; non-binary fractional coefficients introduce representation/rounding costs. No coefficient set or empirical T was selected.

## 4. Four-lane LPDDR6 model — conditional bounds

G excludes checks; four data owners each execute q=G/4 complete output rows. Assume no additional diagnostic observations/re-execution, exact arithmetic and arbitrary within-owner value errors. These are worst-case linear bounds, not measured LPDDR6 failure rates or minima for every restricted product/stuck-bit model.

| G | q | Unknown bad data lane; checks healthy separately | Known bad data lane; checks healthy separately | Unknown owner; all data/checks share four balanced owners | Known owner; all data/checks share four balanced owners |
|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 2 | 1 | 4 | 2 |
| 8 | 2 | 4 | 2 | 8 | 3 |
| 16 | 4 | 8 | 4 | 16 | 6 |
| 32 | 8 | 16 | 8 | 32 | 11 |
| 64 | 16 | 32 | 16 | 64 | 22 |
| 128 | 32 | 64 | 32 | 128 | 43 |
| 256 | 64 | 128 | 64 | 256 | 86 |

Separate healthy checks: unknown owner requires H on every pairwise owner-support union to be injective, hence r≥2q=G/2; known support needs r≥q=G/4. We compare two alternative histories, not two simultaneous physical faults. For four shared balanced owners, include faulty checks themselves: unknown r≥G; known r≥ceil(G/3). Appropriate exact code/rank/packing conditions are essential.

These counts are not selected designs. The coefficient storage ratio remains r*b_R/(G*b_W), with actual precision, padding, scratch, copies, commands, transport and recovery charged separately. Fixed four-owner worst-case coverage can remain expensive as G grows.

## 5. First diagnosis and remembered erasures

An accurately established persistent physical lane ID, plus the CURRENT mapping, can mark affected outputs as erasures. A remembered logical output number is insufficient if mapping changes. Location memory does not restore the missing values or repair hardware.

For G32 with healthy separately computed checks:
- Keeping16 checks allows initial unknown-lane correction and later known-lane recovery using the SAME H. Remembering the lane does not automatically reduce the stored16-check payload.
- Keeping8 checks can detect all supported one-owner errors and recover8 known erasures with the required ranks. It cannot universally diagnose the unknown owner from those same observations. First diagnosis needs extra reliable information: additional check computations, a qualified targeted hardware test or comparison/re-execution on a suitable independent path.
- Keeping only2 checks cannot be credited even with universal initial one-lane detection at G32 under the arbitrary-value envelope.

A first diagnosis must not be an unqualified r2 single-error guess. Correctness, dormant/data-dependent faults, diagnostic coverage, persistence/validity lifetime, state protection, mapping and cost are OPEN. Code layout need not change between phases; available observations and decoder side information may change.

## 6. PuM operation map — analysis target, not a blanket fault guarantee

Here PuM means memory-array computation using cells/bitlines/sense amplifiers, with Ambit/SIMDRAM as reference examples. It is not another name for the draft's four dedicated output MAC lanes.

| Operation boundary | Risk to analyze | Propagation/observation question | Candidate protection/recovery; status |
|---|---|---|---|
| W/R storage/retention | Raw bit persists or recurs after repair | Used output versus latent damage, W versus R | Numerical ABFT plus independently qualified raw audit/repair; actual native path OPEN |
| Operand/row copy and staging | Copy result or captured operand is wrong/stale | Which copies feed data and checks; source preservation | Copy-boundary qualification or final kernel check, fresh reload/replay; PROPOSED |
| Constant/scratch/carry/accumulator initialization | Bad 0/1 or uncleared state | One column versus shared fanout; reuse duration | Initialization/reference checks and final arithmetic check; PROPOSED |
| TRA/MAJ and derived AND/OR | Wrong charge-sharing/sensing result | Local bit, persistent column, or correlated multi-column result | Final-kernel ABFT if footprint fits; selected primitive checks/replay; OPEN |
| NOT/shift/bit-serial add/multiply/carry | Wrong intermediate bit propagates numerically | Many bits in one word versus multiple words/partials | Complete arithmetic graph and final-coordinate mapping; PROPOSED |
| Partial-sum reduction/combine | Shared contributor/recombiner corrupts several values | Full data/checksum ownership, reduction order/precision | Matching independent verification/checkpoint; OPEN |
| Destination write, result copy and readout | Correct computation is damaged before publication | Fault after last observation; ECC code can be valid for already-wrong arithmetic | Place final verification after the protected transfer, or protect later transfer separately; PROPOSED |
| Check, retained state and repair | Checks share the fault; wrong diagnosis/write; stale patch | Complete verifier/reference/write-authority and freshness path | Independent authority and revalidation; current boundaries/native implementation OPEN |

A fault's internal bit count is not its ABFT symbol count. A column fault corrupting many bit-serial steps may remain one final-word error ONLY if the complete tile/partial/reduction mapping proves containment. Shared initialization, fanout or cross-column effects need separate classification.

PuDGhost documents data-dependent interference from non-activated rows and concurrently computing columns in real DDR4. Therefore different columns do not automatically establish independent fault domains; do not import measured DDR4 incidence into LPDDR6. Whether these effects become primary protection targets or explicit boundaries is a subsequent scope decision.

## 7. Proposed PuM ABFT shape

Host prepares R=CW from the healthy original, and the proposed host threshold/profile. PuM computes y~=Wx and z~=Rx; a qualified verifier checks C*y~-z~ using the configured representation and one metadata T.

The first useful protection unit is a completed GEMV tile. A small set of internal checkpoints/primitive checks may bound propagation or localize/replay a failed stage. Final syndrome alone generally cannot identify whether copy, initialization, MAJ or carry initiated the error.

Candidate mapping: each tile output, and each check output, has a distinct complete column execution path. Under a proved confined single-owner footprint, two proper exact checks may correct one augmented coordinate even when many internal bits are damaged. This is a conditional mapping idea, not a demonstrated SIMDRAM GEMV schedule. R may need extra columns/bit planes; longer K requires partial reductions and operand movement. No free two-column or r/G storage/performance claim is made.

AND/OR/MAJ do not generally preserve ordinary linear parity/checksum relations. GEMV's arithmetic identity is a kernel-level relation, not a proof that the same checksum runs through every Boolean primitive. Count2Multiply's XOR-embedded primitive checking and checkpoint recovery are relevant prior art/comparators, not the user's adopted replacement.

Shared dirty x can make both numerical paths consistent and leave s=0. Correctly ECC-encoding an already-wrong arithmetic result does not establish computational correctness. Output repair is separate from W/R restoration and retry requires actual preserved/fresh state.

## 8. Literature and evidence roles

- [SIMDRAM extended abstract, vertical layout and MAJ/NOT](https://arxiv.org/html/2012.11890v1), §§2–3: each column is a bit-serial SIMD lane. Placement/whole-kernel containment proposals above are our inferences, not a theorem credited to SIMDRAM.
- [Ambit / In-DRAM Bulk Bitwise Execution Engine](https://arxiv.org/html/1905.09822v3), §§3,5.5: destructive TRA, scratch/control rows, sensing/variation and ordinary ECC compatibility. Does not prove a modern ABFT codec.
- [Count2Multiply author paper](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf), §VII: row-wise ECC, XOR-embedded checking under a stated fault model and checkpoint restart. Do not extrapolate to all correlated PuM faults.
- [PuDGhost official ISCA2026 talk](https://people.inf.ethz.ch/omutlu/pub/PuDGhost-isca26-talk.pdf), plus [paper identifier](https://arxiv.org/abs/2606.19119): non-operand row/column interference. Official talk/abstract were available; full paper retrieval was unavailable in the preceding web review. Do not claim exhaustive paper review.
- [Coding theory lecture notes, Theorems2.12/2.16](https://pages.mtu.edu/~tonchev/Coding-Theory-Tohoku-June-09): parity-check independence and Singleton bound.
- Attached LPDDR6-PIM draft §§7.5,10.3,13: four output lanes and OD-ECC path are draft reference facts, not PIEC hardware changes.
- [October14 synthesis](../nightly/2026-10-14_04_summary_large_group_frontier.md): exact owner bounds versus rounded coefficient collisions.
- [October17 synthesis](../nightly/2026-10-17_04_summary_remap_epoch_repair.md): two complete remapped computations plus conditional query add observations and therefore do not violate checksum-only bounds.

## 9. Next research handoff

Start from a small PuM GEMV tile and document:
1. Exact operation/command and data/bit-plane mapping, including copies, constants, MAJ/NOT, carry, partial reductions, check execution, result movement and retained repair state.
2. A fault inventory with source-backed physical mechanism, location, duration, reuse and initiating-fault count. Mark confirmed-in-scope, proposed PuM extension, healthy boundary, or excluded.
3. For each site, enumerate complete affected data/checksum coordinates and common paths, including counterexamples to initial trigger and to single-error correction.
4. Assign a supported action: direct correction, independently diagnosed erasure recovery, detect/replay, bounded DUE, or separate protection. A nonzero syndrome alone is not permission to correct.
5. Cost both first diagnosis and repeated use of remembered physical location. Cost checksum bits/precision, physical independent domains, scratch, restoration, additional observations, audit/reference paths and publication.
6. Compare against relevant Count2Multiply/Ambit/SIMDRAM assumptions and the existing exact integer evidence; do not make the old four-lane envelope a PuM theorem.

This objective supplements the larger-G guarantee/cost priority. Existing storage-authority/capture analyses remain useful components but should not silently become the whole PuM research problem. Do not launch an unapproved campaign or deferred FP/T/quality work. No new automation, queue approval or architecture adoption follows from this handoff.
