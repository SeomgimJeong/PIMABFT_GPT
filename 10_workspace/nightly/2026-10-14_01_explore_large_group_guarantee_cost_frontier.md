# PIEC Explore — larger-group guarantee and cost frontier

- **Date:** 2026-10-14, Asia/Seoul; heartbeat 2026-10-13T16:03:32.942Z.
- **Source:** SeomgimJeong/PIMABFT_GPT, main; read head 4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08.
- **Primary question:** Can larger groups retain low checksum storage cost while guaranteeing correction or safe rejection of one persistent MAC lane, once coefficient precision and complete fault ownership are charged?
- **Status:** Analytical Explore. New constructions, bounds used as design requirements, and review gates are PROPOSED; no group/code/native implementation is adopted.

## 1. Result and source priority

**Main result — conditional derivation.** Larger G reduces coefficient overhead only if the architecture also controls how many coordinates one lane can corrupt. With four reused primary lanes, a lane owns \(q=G/4\) data outputs: exact detection requires at least \(q\) checks, safe rejection with single-error correction enabled requires \(q+1\), and correction of an unknown arbitrary lane requires \(2q\), under appropriate complete code/placement conditions. If the checks share the same four local lanes, the corresponding minima worsen to \(\lceil G/3\rceil\), \(\lceil(G+4)/3\rceil\), and \(G\).

These are different guarantees. A detector that identifies a nonzero syndrome is not automatically a safe correcting decoder. Minimal multiplier-zero examples below show wrong single-error repair with two, three, and four healthy checks.

A low-check-count large group remains a legitimate candidate when it spans sufficiently many independent domains. In particular, \(r=2\) can correct one arbitrary confined lane if **every final data/check coordinate has a distinct owner in that group**, requiring at least \(G+2\) participating lane domains. At G256 that means 258 domains, rather than four repeatedly used lanes. This need not mean installing new PUs, but it does require an actual available placement and execution contract.

Coefficient precision is a separate cost. For full INT8 W and \(C=(1;i)\), R16 suffices only through G16. For the finite unit-scale E4M3 example, exact FP32 weighted coefficients are not guaranteed from G16, and exact FP32 sum coefficients are not guaranteed from G128. Thus the handoff's fixed R32 ratio is a useful nominal calculation, not a universal exact-check implementation.

**Repository-backed priority.** [CURRENT](../CURRENT.md) and the [October13 group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) explicitly prioritize G={4,8,16,32,64,128,256}, larger affordable groups first. The practical G4 recommendation was withdrawn; historical P/Q or other HIGH rankings do not override this priority. This report follows that handoff without selecting G4, P/Q, a field, or a final budget.

Evidence labels used below:

- **Repository fact:** stated in the authorized main sources.
- **Literature fact:** supported by a primary source.
- **Derivation:** mathematical result under the declared comparison model.
- **PROPOSED / OPEN:** candidate implementation or condition awaiting review/evidence.

The comparison retains raw W/R sole-bit storage faults and separately evaluated MAC faults. Shared x, metadata, verifier, scales, ordinary addressing/control, and declared trusted assembly retain their explicit boundary; implementation is OPEN. No selector, RowHammer, burst, simultaneous cell+MAC, or permanent stuck storage target is added. Keep initial FP8, checksum correction/retry, and one generous static metadata T; empirical FP/T/task-quality validation remains user-DEFERRED.

## 2. What the completed evidence does and does not close

**Repository facts.** The [completed campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md), linked analyses, and manifests now supersede the older nightly PROPOSED snapshots:

- EXP-20261011-01 completed its exact-integer gate, K64 deterministic and K128 follow-up: 244,480 primary policy records, zero reported wrong publication/misrepair, and 5,376 primary recurrence records ending DUE after bounded recovery.
- EXP-20261011-02 completed Stage0/K32: 15 fixtures, 10,710 physical execution trials and 19,725 paired outcomes, with zero reported wrong publication/DUE/storage writes for six supported candidates. Deliberately unsafe controls remain separate. The older K64 MAC expansion did not run.
- These are stated software-contract results, not independent physical error-rate samples or native FP8/hardware measurements. Gate/control totals in the automatic analyses must not be substituted for those primary denominators.

The manifests identify base source commit 0986bb0082688b6935cf4c05422f888e06e1c635 **and a dirty/untracked execution tree**, together with source/binary hashes and actual build/commands. The base commit alone does not freeze the executed code. This pass read the provenance, not reran the campaign or independently rehashed its complete source tree.

The [October8 full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) already found S4/r2 wrong acceptance at G8/16/32, with ideal independent exact-wide checksum outputs. Its r3 zero observed SDC for the sampled lane modes was explicitly not a universal lane guarantee. The new larger-group bounds and actual-mode witnesses explain why increasing samples cannot replace a rank/footprint proof.

The [October11](2026-10-11_04_summary_single_cell_mac_footprint.md), [October12](2026-10-12_04_summary_native_checksum_recovery.md), and [October13](2026-10-13_04_summary_native_word_checks.md) syntheses supply conditional storage, ownership, native matching, and lossless-check obligations. They retain analytical value; their then-current experiment-status statements do not override today's DONE evidence. EXP-20261013-01 remains PROPOSED and is not automatically today's leading experiment.

## 3. Derive each guarantee from the complete word

Use an exact field or rational/integer comparison model with

\[
V=(y_1,\ldots,y_G,z_0,\ldots,z_{r-1})^T,\quad
H=[C\mid-I_r],\quad HV=0,\quad s=H\widehat V.
\]

“Full spark” here means every set of at most r columns of H is independent, **including checksum columns**. Such a code has distance \(d=r+1\). It is a mathematical reference, not a property inferred from the checksum count or from native FP arithmetic.

**Literature fact.** Reed–Solomon codes attain \(d=n-k+1\), with errors/known erasures satisfying \(2t+e<d\) for the standard unique recovery guarantee. [Gao, *A New Algorithm for Decoding Reed–Solomon Codes*, §§2–4](https://www.math.clemson.edu/~sgao/papers/RS.pdf). Systematic Cauchy constructions provide an MDS reference using distinct disjoint field elements; the plain construction requires \(G+r\le|\mathbb F|\). [Plank, *Optimizing Cauchy Reed-Solomon Codes*, §2](https://web.eecs.utk.edu/~jplank/plank/papers/CS-05-569.pdf). Neither establishes native FP8 execution of its coefficients.

### 3.1 Detection, correction, and safe rejection are different

For an exact distance-\(r+1\) code:

| Decoder objective | Guaranteed coordinate-error range |
|---|---|
| Reject-only nonzero-syndrome detection | All nonzero errors of weight \(\le r\) |
| Generic unknown-error correction | Weight \(\le\lfloor r/2\rfloor\) |
| Recovery of reliably known erasures | Up to r erased coordinates |
| Correct singletons and safely reject larger errors | Reject weights \(2,\ldots,r-1\); not necessarily weight r |

**Derivation of the last row.** If the actual error has weight t and a wrong codeword is within one change of the received word, that wrong codeword is at distance at most \(t+1\) from the true codeword. For \(t+1<d\), it cannot exist. At \(t=r\), take a minimum-weight codeword v and receive \(v-v_j e_j\) when zero was sent. There are r actual errors, but the received word is one change from wrong v. A singleton decoder can miscorrect and recheck zero.

Thus “r checks detect r symbols” must not be advertised as “an enabled SEC decoder safely rejects r symbols.” Rechecking the same H equations does not provide new information.

### 3.2 One physical lane has an error support, not an error count of one

Let \(F_\ell\) be all final coordinates a fault at lane \(\ell\) can affect during the complete operation interval, and \(E_\ell=\mathbb F^{F_\ell}\). The unrestricted within-lane envelope permits arbitrary amplitudes on that support. It is a robust analytical comparison envelope; the final physical fault catalogue remains OPEN.

**Derived exact requirements:**

\[
\begin{aligned}
\text{detection / known-location recovery:}\quad&
\operatorname{rank}H_{F_\ell}=|F_\ell|,\\
\text{unknown-lane correction:}\quad&
\operatorname{rank}H_{F_\ell\cup F_k}=|F_\ell\cup F_k|
\quad\text{for every }\ell,k,\\
\text{SEC plus safe rejection:}\quad&
\operatorname{rank}H_{F_\ell\cup\{j\}}=|F_\ell\cup\{j\}|
\quad\text{for every lane and singleton hypothesis }j.
\end{aligned}
\]

These follow by ruling out nonzero codeword differences between competing explanations. The first condition identifies a unique error only **after** its support is known. The second certifies the reconstructed word, not necessarily a unique physical lane. The third prevents a multi-coordinate lane error from imitating a singleton elsewhere.

For disjoint owner blocks with sizes \(q_\ell\), full-spark H reduces these to r at least the largest block, the sum of the two largest blocks, and the largest block plus one, respectively. Real supports can overlap through shared work; then use the actual rank conditions, not block counts.

A narrower, proven multiplier/accumulator catalogue could change these bounds. It must be analyzed from actual operations; a final-word mutation or an assumed random error distribution cannot supply that proof. The simple modes below already invalidate several weaker guarantees.

## 4. Group-size frontier under three placements

All tables in this section concern the exact code model and **only the compressed augmented word**. Matching native arithmetic and the runtime T policy are separate obligations in §7.

### 4.1 Four reused primary lanes, helper checks separately contained

Let each primary lane own \(q=G/4\) rows. Checks must use helper domains with no primary ownership in this group and no helper support larger than q for the following table. One check per helper domain is sufficient but not necessary.

| G | Primary rows/lane q | Detection or known-lane erasure: minimum r | SEC with safe rejection: minimum r | Unknown-lane correction: minimum r |
|---:|---:|---:|---:|---:|
| 4 | 1 | 1 | 2 | 2 |
| 8 | 2 | 2 | 3 | 4 |
| 16 | 4 | 4 | 5 | 8 |
| 32 | 8 | 8 | 9 | 16 |
| 64 | 16 | 16 | 17 | 32 |
| 128 | 32 | 32 | 33 | 64 |
| 256 | 64 | 64 | 65 | 128 |

These are necessary dimension bounds for the envelope and sufficient with the required full-spark H and support certificate. They do not establish a realistic mode's incidence rate or physical implementation.

At \(r=2q\), two helper lanes each owning q checks can attain the count bound with the four primary lanes. Putting every check on **one** helper lane cannot guarantee unknown-lane correction: that lane affects all r check coordinates, and its union with any nonempty primary support has more than r coordinates. “Remote” alone does not mean independent.

For the handoff's initial r choices:

| G | r=2 | r=3 | r=4 |
|---:|---|---|---|
| 4 | Corrects the supported lane | Corrects the supported lane | Corrects the supported lane |
| 8 | Detect-only guarantee; SEC can miscorrect | Corrects singletons, safely rejects two-coordinate lane errors | Corrects the supported lane |
| 16 | No universal lane detection | No universal lane detection | Detect-only guarantee; SEC can miscorrect |
| 32 | No universal lane detection | No universal lane detection | No universal lane detection |
| 64 | No universal lane detection | No universal lane detection | No universal lane detection |
| 128 | No universal lane detection | No universal lane detection | No universal lane detection |
| 256 | No universal lane detection | No universal lane detection | No universal lane detection |

“Detect-only” means a nonzero syndrome is rejected without a tentative singleton correction. That policy comparison is not an adoption of a detection-only final design. “No universal detection” does not mean every fault escapes; it means the claimed envelope contains escapes.

### 4.2 All data and checks share four local lanes

In the most favorable balanced disjoint partition, a lane owns up to

\[
q_{\max}=\left\lceil\frac{G+r}{4}\right\rceil.
\]

Checks cannot be left out of this count. Full-spark rank conditions give:

\[
r_{\rm detect}\ge\left\lceil G/3\right\rceil,\qquad
r_{\rm SECsafe}\ge\left\lceil(G+4)/3\right\rceil.
\]

For unknown-lane correction, the two largest owner blocks must fit within r. Their sum is at least \((G+r)/2\), giving \(r\ge G\); for the requested multiples of four, \(r=G\) can attain balanced occupancy and the abstract MDS bound.

| G | Local detect-only r | Local SEC-safe r | Local unknown-lane-correcting r |
|---:|---:|---:|---:|
| 4 | 2 | 3 | 4 |
| 8 | 3 | 4 | 8 |
| 16 | 6 | 7 | 16 |
| 32 | 11 | 12 | 32 |
| 64 | 22 | 23 | 64 |
| 128 | 43 | 44 | 128 |
| 256 | 86 | 87 | 256 |

These are best-case complete-owner counts. Shared planes, recombiners, or writes can only invalidate that optimistic partition. G4/r2 is therefore not a universal four-local-lane correction design either; its successful remote reference has a different footprint.

More generally, if n=G+r coordinates are partitioned among D independent domains, the two largest blocks have total size at least \(2n/D\). Hence

\[
r\ge\frac{2G}{D-2},\qquad D>2
\]

is a necessary continuous unknown-lane-correction bound. Integer occupancy and actual rank must still be checked. With a fixed per-check width, it also gives a storage-overhead floor independent of growing G:

\[
\alpha_{\rm coeff}=\frac{r b_R}{G b_W}
\ge\frac{2b_R}{(D-2)b_W}.
\]

For example, with W8/R32 this floor is 400% for four total domains and 200% for six. These are illustrative logical payload bounds, not available OD-ECC capacity. A larger G cannot make a fixed small set of repeatedly reused domains arbitrarily cheap under this guarantee.

### 4.3 Low r with a group spread across many owners

For r=2, any two H columns are independent, so singleton complete supports suffice. Conversely, a support of size two combined with another owner's nonempty support exceeds two; it prevents universal unknown-owner correction. With G+2 coordinates, each must therefore have its own owner in the group.

| G | Required participating domains for r2 singleton placement | Four-lane PU packing lower bound | Exact sole-bit column audit | Conditional MAC result |
|---:|---:|---:|---|---|
| 4 | 6 | 2 | Correctable with exact r2 code | One confined lane correctable |
| 8 | 10 | 3 | Same | Same |
| 16 | 18 | 5 | Same | Same |
| 32 | 34 | 9 | Same | Same |
| 64 | 66 | 17 | Same | Same |
| 128 | 130 | 33 | Same | Same |
| 256 | 258 | 65 | Same | Same |

The audit statement is for the exact integer storage model described in §6; it is not a blanket raw-FP8 bit guarantee. PU counts use the four-lane illustration in the context and do not assert that these PUs exist, can be jointly dispatched, or are independent in the intended device.

**PROPOSED placement pattern.** Assemble each large group from one row result per participating primary lane, and place both check dots on two foreign lanes. A lane may serve several groups over time, including a check for another group, while owning only one coordinate in each protected group. Each wide check's planes, partials, conversion, and final result must stay in that same coordinate's support. Trusted assembly must not reuse an exposed primary accumulator.

This interleaving trades coefficient count for group-wide routing, result collection, native command support, retention, and release delay. It is the appropriate large-group candidate to investigate before assuming that four-lane sequential grouping retains the same guarantee.

For a confirmed available overhead a, a necessary r2 design condition is

\[
\frac{B_R(G)}{G b_W/8}\le a,\qquad G+2\le D,
\]

where \(B_R(G)\) is the actual total coefficient bytes per column after precision/packing decisions. If no G satisfies both, the candidate needs additional observations, a different guarantee/code, or a separately justified narrower mode model. The accessible array redundancy a and participating D are both OPEN; external packet metadata/Link ECC is not automatically OD-ECC array capacity.

## 5. Minimal in-scope failures of weaker claims

All examples initiate **one persistent primary MAC multiplier-zero fault**, with x, storage, foreign checks, and the verifier healthy. Rows \(1,5,9,\ldots\) share lane 0 in the four-lane reused schedule. Other rows are zero. The arithmetic is an exact integer reference with \(C_{ti}=i^t\); no rounding or golden repair value is used. SEC examples use T=0 as a reference, or a static T below the stated syndrome norm; they do not select the project's T.

| False guarantee | Fixture | Observed decision / failure |
|---|---|---|
| G8/r2 SEC safely handles one reused lane | K1, x=1; \(W_1=W_5=1\) | Clean checks (2,6); fault gives \(s=(-2,-6)\). SEC changes healthy row3 from 0 to 2; wrong data passes both checks. |
| G16/r2 detects every lane error | K1; rows (1,5,9)=(1,-2,1) | Both checks are zero. Zeroing that lane changes three outputs, with \(s=0\); no syndrome-triggered retry occurs for any nonnegative T. |
| G16/r3 SEC safely rejects every detected lane error | K1; rows (1,5,9)=(-3,-6,1) | Clean checks (-8,-24,-72). Fault gives \(s=8h_3\); SEC writes healthy row3=-8, with zero recheck and wrong data. |
| G16/r3 universally detects the lane | K1; rows (1,5,9,13)=(1,-3,3,-1) | All three clean moments are zero; zeroing the lane is invisible. |
| G16/r4 detection implies safe SEC | K1; rows (1,5,9,13)=(-5,-15,5,-1) | Clean checks \((-16,-48,-144,-432)=-16h_3\). Fault gives \(s=16h_3\); SEC writes row3=-16. All four checks pass wrong data, even if SEC only repairs data. |
| G32/r4 universally detects the lane | K1; rows (1,5,9,13,17)=(1,-4,6,-4,1) | All four moments are zero; the fault is invisible. |

All listed W and x operands are legal full-range INT8; they are also representable finite E4M3 values. Clean integer R values are small in these fixtures and can be held exactly, but the general precision bounds below are still needed. No actual native PIM dispatch is inferred.

The invisible constructions are finite differences: r+1 equally spaced rows with binomial coefficients annihilate every polynomial moment of degree less than r. This explains how one persistent simple fault, rather than independently initiated output faults, can produce a null syndrome. Sign inversion produces twice the error and preserves the invisible relation or wrong singleton direction.

The cases do not refute the distinct-owner construction or the qualified G8/r4 correction theorem. They refute carrying a scalar guarantee into the reused-lane graph or enabling SEC at the boundary of detection-only capacity. More checks do not detect an error vector in their kernel; an automatic retry claim is therefore invalid without a real trigger.

A nonzero rejection also does not establish successful recovery. A persistent lane remains faulty after reset. Actual retry needs an independently healthy dispatch/path or correct reconstruction from trustworthy survivors, a bounded budget, and explicit DUE if progress fails.

## 6. Precision and storage costs must be recomputed with G and r

### 6.1 Exact full-INT8 coefficient widths

For \(W_{ik}\in[-128,127]\) and moment row \(C_{ti}=i^t\), define

\[
S_t(G)=\sum_{i=1}^G i^t,\quad
R_{tk}\in[-128S_t,\;127S_t],\quad
b_t=8+\lceil\log_2 S_t\rceil.
\]

This is the minimum signed clean integer width. The \(-128\) endpoint matters: using a symmetric \([-127,127]\) range would undercount weighted widths at G128 and G256.

| G | \(b_0\) | \(b_1\) | \(b_2\) | \(b_3\) | Separate byte-packed R bytes/column, r2 / r3 / r4 |
|---:|---:|---:|---:|---:|---:|
| 4 | 10 | 12 | 13 | 15 | 4 / 6 / 8 |
| 8 | 11 | 14 | 16 | 19 | 4 / 6 / 9 |
| 16 | 12 | 16 | 19 | 23 | 4 / 7 / 10 |
| 32 | 13 | 18 | 22 | 27 | 5 / 8 / 12 |
| 64 | 14 | 20 | 25 | 31 | 5 / 9 / 13 |
| 128 | 15 | 22 | 28 | 35 | 5 / 9 / 14 |
| 256 | 16 | 24 | 31 | 39 | 5 / 9 / 14 |

“Byte-packed” means each signed row gets \(\lceil b_t/8\rceil\) bytes, not an established native format or optimal bit packing. INT16/INT32 r2 storage instead costs four bytes per column through G16, then six; uniformly storing two INT32 rows costs eight. Integer r4 already needs more than INT32 in its highest row at G128.

All these payloads multiply by K. Extra metadata, padding, scale, copies, physical placement, checksums of buffers, and audits are not included. No coding method or packing is adopted.

Clean output/accumulator widths also differ from coefficient widths. At K64, using \(|Wx|\le K16384\), conservative signed weighted-check widths for r2 are 25,27,29,31,33,35,37 bits across the seven G values. Thus even clean weighted checks at G64 cannot always return in INT32. A 32-bit coefficient format is not a 32-bit accumulation guarantee. Reusing the completed pilot's defined INT32 wrap for larger healthy checks would change the algebra: an exact controller cannot recover bits already discarded by a wrapped check return. Wider native accumulation or a separately certified exact partial-combine path is therefore another OPEN dependency.

Raw corrupted words require another bound. A stored INT32 or INT64 R word exposes all of its physical sign/value bits, even if its clean range is much smaller. The column audit and runtime use must decode that full word before widening; truncating it to the clean \(b_t\) bits changes the fault model. Arbitrary-precision reference arithmetic or a proven sufficient checked width is needed for subtraction/products involving corrupted words.

### 6.2 Exact finite E4M3 coefficients — R32 is not uniform

**Literature fact.** The E4M3 encoding described by Micikevicius et al. has finite maximum 448 and minimum subnormal \(2^{-9}\); the format itself does not prescribe arithmetic implementation or rounding. [*FP8 Formats for Deep Learning*, Table1 and §§2–3](https://arxiv.org/pdf/2209.05433v2).

For this **conditional finite, unit-scale profile**, \(512W\) is an integer with magnitude at most 229376. A sufficient exact-significand requirement for canonical row t is

\[
p_t=\operatorname{bitlength}(229376S_t).
\]

It accounts for mixed large values and single lattice units, not just overflow. FP32 has 24 significand bits. For \(C=(1;i)\):

| G | Sum-row sufficient p | Weighted-row sufficient p | Exact standard-format r2 coefficient example | Bytes/column | Extra relative to G W8 bytes |
|---:|---:|---:|---|---:|---:|
| 4 | 20 | 22 | FP32 + FP32 | 8 | 200% |
| 8 | 21 | 23 | FP32 + FP32 | 8 | 100% |
| 16 | 22 | 25 | FP32 + FP64 | 12 | 75% |
| 32 | 23 | 27 | FP32 + FP64 | 12 | 37.5% |
| 64 | 24 | 29 | FP32 + FP64 | 12 | 18.75% |
| 128 | 25 | 31 | FP64 + FP64 | 16 | 12.5% |
| 256 | 26 | 33 | FP64 + FP64 | 16 | 6.25% |

These are sufficient **coefficient-storage** examples, not a native FP64 path, a final precision selection, or exact runtime checking. Fixed-point packing can be smaller, but requires its own access/decode/multiply contract.

The loss is real, not merely a pessimistic bound. At G16, set \(W_1=2^{-9}\) and \(W_i=448\) for \(i\ge2\). The weighted coefficient is

\[
R_1=60480+2^{-9},
\]

whose FP32 spacing is \(2^{-8}\); it cannot be stored exactly. Its scaled integer is 30,965,761, an odd integer in a binade with spacing two. At G128 the analogous sum \(127\cdot448+2^{-9}\) is also not exactly FP32-representable. These are clean encoding constraints, not new fault initiations.

For higher moments, the sufficient FP32 bound already fails for \(i^2\) at G8 and \(i^3\) at G4. Scaling a checksum row by a power of two shifts the exponent and lattice together; it does not remove the lost significand bits in these witnesses. General scales or a different FP8 format need a fresh analysis.

The handoff's W8/r2/R32 ratio therefore remains a nominal capacity reference: at G256 it is 3.125%, while the illustrated exact standard-format coefficients need 6.25%. Neither figure demonstrates that accessible array redundancy or wide native multiplication is available.

### 6.3 The actual H must cover check faults

For positive distinct indices over \(\mathbb Q/\mathbb R\), moment rows \(1,i,\ldots,i^{r-1}\) provide full-spark H: mixed data/check minors reduce to generalized Vandermonde minors at positive nodes. Their nonzero determinant establishes a code property; increasing r can make their coefficient widths enormous.

Over finite fields, inspect the actual mixed minors. Merely choosing \(p>G\) is insufficient. For r3, a two-data/one-check minor is \((b-a)(a+b)\); with a=1,b=256,p=257 it vanishes. Thus distinct data signatures alone do not certify checksum-fault coverage.

For r2 over GF256, there are only 257 projective column directions. \(G+2\) pairwise independent columns require \(G\le255\). The prior bytewise P/Q construction cannot simply be extended to G256 with the same field and two checks. GF257 can supply the r2 directions, or a larger binary field can be considered, but word representation and numerical-T/native integration remain separate.

A systematic Cauchy field code avoids huge power coefficients but introduces modular multiplication and a different encoding contract. Field correction restores field elements; it does not restore a wider integer/native word from a residue without a proved lift or raw-word representation. The completed October8 small-field alias evidence directly warns against that shortcut. Coding raw outputs also does not make those field checks executable as native numeric \(R x\).

### 6.4 Compute and movement are not r/G

For one group, an ideal native-wide numerical path has GK primary products plus rK check products. A lowering into operand planes instead costs

\[
\left(G+\sum_t d_t\right)K
\]

products, with d_t legal native streams per stored/check coefficient representation, plus resets, partial returns, combine, and conversions. In the clean integer r2 byte ledger, the capacity lower bound is four streams through G16 and five from G32; ordinary INT16/INT32 formats use four and six. These are not complete implementations.

Signed-byte carry conventions, upper-plane legality, and all corrupted stored patterns need proof. Two signed planes sufficient for a clean R16 range may not represent every damaged R16 word; a stored INT32 sign-bit fault cannot be processed as if only the clean 24 bits existed. A trusted pre-audit could change when corrupted coefficients reach the MAC, but its reads/latency and policy must be charged.

All check planes may share their check's owner; they must not spread that owner into other same-group coordinates. Shared final combination can violate the code even when the per-plane labels look safe.

With matched independent row-factor checks, r2 instead costs **3GK native products** and **two extra complete W images**, i.e. +200% W-image storage before canonical R/audit overhead, at every G. This is the cost of the queue's separately stored F4 candidate, not an information-theoretic requirement for every repetition scheme. Independent reads/broadcast/replay of an audited healthy W image could reduce copy storage if the native routing and matching contract support it; that alternative is OPEN and still pays its extra executions, delivery, and storage-observation costs. It receives \(2G\) copy-row words if the host assembles checks: FP32 primary plus copy returns total 12G bytes. Two compact final checks do not erase that transfer.

For finite FP32 numerical outer returns with \(C=(1;i)\), this pass rederived the universal G256 bounds: 286 signed bits for the sum object, 294 for the weighted object, 295 for the weighted syndrome, and 296 for a conservative direction-difference intermediate on \(2^{-149}\) units. Five 64-bit limbs still suffice for this particular r2 path through G256. The retained check payload is 80 bytes/group, while raw P/Q would be 8 bytes only under its distinct matching/field/policy contract. This says nothing about the precision of stored canonical R and does not raise the code distance.

Pre-interface exact assembly can transfer \(4G+80\) bytes for those numerical checks rather than 12G raw bytes, only if a healthy assembler is supported there. For r2 P/Q it would be \(4G+8\), with its field-size and T obligations. Copies, native row work, and separate R observation remain. These are payload counts, not latency/energy savings.

If both complete independent copy vectors are retained and used, each row has three distinct-domain observations. A repetition/majority protocol could then repair a large group under one confined lane, even with four reused primary lanes. It uses **additional evidence and a different decoder**, with 3GK work, 2G copy returns, matching raw/native functions, and a separately reviewed T/publication policy. It is not correction proved by only two collapsed checks and is not adopted here.

## 7. Storage guarantees, native arithmetic, and recovery limits

### 7.1 At-rest sole-bit correction can scale differently from MAC correction

**Derivation for the exact integer column code.** A sole raw bit in stored W or R changes one decoded coordinate of one column. With \(C=(1;i)\), all G+2 H columns have distinct nonzero directions over exact arithmetic. A trusted complete column audit therefore identifies and reconstructs that coordinate at every requested G, provided the original encoding was correct, the sole bit is stable during the audit/repair, all raw values are fully decoded, and writes/readback use the declared trustworthy path.

Restoration must also agree with a legal reversal of the identified raw bit and the clean codeword. Output repair alone is not write authority. Unknown column location requires a full scan or a separately certified locator; it is not a free erasure index.

This storage theorem does **not** depend on how many row outputs a persistent MAC lane later owns. It also does not automatically apply to numerical FP8 raw bits. A \(+0\leftrightarrow-0\) sign-cell change has zero numerical delta; NaN-looking mutated words need explicit handling; inexact canonical R loses the exact column relation. Canonicalization/raw-code/validity choices remain PROPOSED, not established all-bit FP8 restoration.

A W bit at column k can remain invisible to runtime checks when \(x_k=0\). Native rounding or the generous T can create additional observation gaps. A complete storage audit is independent of x.

F4/PQ checks do not consume canonical R at all. For example, with \(W=(1,0,\ldots,0)\), K1, \(x=1\), R=(1,1), flip R0's stored INT16 sign bit: \(0x0001\to0x8001\), giving \(-32767\). Independent row-copy outputs/checks remain unchanged, while a healthy column audit has syndrome (32768,0). Correct native output here is compatible with persistent dirty R. Two extra W images introduce their own storage/copy-refresh obligations; they cannot inherit canonical W/R restoration automatically.

For one full coefficient/data scan, payload is

\[
A=K(G+B_R(G))\ \text{bytes}
\]

in a W8 profile. Two full audits per epoch of E invocations add \(2A/E\) bytes/invocation before control/latency. A local column repair reads approximately \(G+B_R(G)\) bytes per column audit, plus the real write/readback and recheck; finding the column may still cost A. Larger G can lower the coefficient ratio while increasing per-group collection/repair size and buffering. A group retry repeats its actual primary/check schedule, not merely a metadata read.

The completed exact campaign demonstrates a particular software rewrite/readback/epoch policy, not a safe physical retention interval. Same-cell/polarity recurrence occurs after correct rewrite and renewed exposure; rereads do not redraw or XOR the fault. Repeated failures can exhaust the budget and end DUE, as recorded. Real PIM repair/retry cadence remains OPEN.

### 7.2 Exact code guarantees need a native matching contract

An exact stored \(R=CW\) does not imply that native rounded encoded dots satisfy \(z=Cf\) for native primary \(f_i=F_{\mathcal P}(W_i,x)\). FMA/product precision, order/reduction tree, resets, scaling, final conversion, and epilogue must be specified. Independent copies must compute the same intended healthy function; outer checks must retain every bit needed through verification and reconstruction. These are carried obligations from the current syntheses, not evidence that a device already supplies them.

**Literature fact about placement.** Bouteiller et al.'s ABFT treatment explicitly allows failures to remove checksum blocks together with data; its particular fail-stop process-row placement needs 2F check blocks to tolerate F failures. [Author manuscript, §6](https://www.netlib.org/utk/people/JackDongarra/PAPERS/topc.pdf). That is a known-failure placement result, not the PIEC unknown-lane theorem or a measured PIM cost. It reinforces the need to include faultable checks rather than assume an ideal oracle.

Complete ownership must cover products, resets/updates, all widened operand planes, partial merges, reconstruction, conversion, returns, retained objects, and publication. “Trusted controller” is an explicit healthy boundary requiring implementation evidence. Reusing a faultable MAC accumulator for shared final checks can violate it without any new selector/control fault.

### 7.3 Preserve T and distinguish publication from code capability

The exact rank/distance tables do not select runtime T=0. Keep the user's one preselected metadata tolerance with checksum correction and uncertain/retry handling.

For \(\rho(s)\le T\), a nonzero numerical error may intentionally remain accepted; the table's nonzero-syndrome visibility is not an unconditional original-output restoration guarantee. Above T, a qualified correction still requires the code, physical support, native matching, and exact/delimited arithmetic conditions. Zero-syndrome witnesses remain invisible regardless of nonnegative T. Invalid/nonfinite cases need the declared uncertain disposition rather than a comparison that silently accepts NaN.

Known-location erasure repair requires an independently trustworthy location. A checksum ratio that has competing lane explanations is not that location. Existing status/alerts must not be presumed to supply exact lane identity. An additional certified observation or diagnosis changes the information available and must be charged.

No tensor/profile T value, quality bound, statistical runtime calibration, compulsory second numerical tolerance, or representative-value replacement is introduced. Field/PQ syndromes have no numerical units; translating a tentative raw-word reconstruction to the existing T decision remains an unadopted protocol obligation.

## 8. Review frontier and unresolved risks

The comparison favors **investigating large groups with explicit domain interleaving and exact precision accounting**, not recommending one group. The architecture must first establish the available independent domains D, supported check execution, and actual redundancy budget a.

| Research direction | What could make it affordable | What would invalidate its claimed guarantee |
|---|---|---|
| Larger G, r2/r3, one coordinate per domain per group | Falling coefficient ratio using existing parallel domains; no mandatory W copies | Too few independent owners, shared check/data work, unsupported wide/native code relation |
| Reused lanes with more checks and safe rejection/recovery | Fewer participating domains, perhaps a useful trusted locator | Parity/precision/work cost exceeds budget; SEC enabled beyond its safe range; retry returns through the same defective path |
| Additional native observations with smaller compressed checks | Matching replay/remap or retained copy vectors provide information absent from the syndrome | Extra W images/row work/traffic dominate; matching or capture cannot be proved; silently claiming repetition repair as an r2 theorem |

This is a research comparison, not a ranked experiment approval or a selected alternative. The next concrete review gate is a joint **G/r/precision/owner budget**:

1. Determine D from the actual complete native command/placement graph, separating real independence from merely different lane labels.
2. Determine \(B_R(G,r)\), legal native streams, accumulators/returns, assembly location, and raw corrupted-word handling.
3. Evaluate the applicable rank condition and coefficient/copy/work/transfer/audit/recovery budget together. Reject the claimed guarantee if either side fails.
4. Preserve partial/negative results and distinguish supported correct recovery from reject-only detection, requested retry, completed recovery, DUE, and latent storage corruption.

Assumptions and risks remaining OPEN include actual physical lane confinement; accessible array redundancy; native wide or digit support; group-wide dispatch/routing; correct x and metadata; trusted wide assembly/retention/publication; native matching and signed-zero/nonfinite semantics; additional-copy storage repair; complete pre/post audit implementation; repeated-failure termination; and all hardware latency/area/energy or physical fault rates. No completed software count establishes those properties.

The most useful design-changing outcome would be either (a) a documented larger-G low-r placement satisfying singleton ownership at acceptable total cost, or (b) a demonstrated domain/width/budget obstruction that requires a smaller effective group, more information, or a different conditional guarantee. Zero sampled SDC and the ratio r/G are insufficient for either conclusion.

## 9. Analytical work performed

Only lightweight scalar BigInt calculations and independent analytical reviews were used:

- Computed full-INT8 moment ranges/widths for r2/r3/r4 and all seven G values.
- Computed the E4M3 common-lattice coefficient precision bounds and the exact odd-integer loss witnesses.
- Checked the explicit multiplier-zero moment/syndrome identities, including the G16/r3 and r4 wrong row3 repairs.
- Checked the local/helper/domain count tables and universal finite-FP32 r2 intermediate capacities through G256.
- Compared the current QUEUE with the previously fully read version: three changed blocks, comprising two DONE updates and EXP-20261013-01. Unchanged content was reconciled rather than recursively reread through its links.

No new decoder, native FP codec, MAC simulator, server campaign, existing campaign rerun, threshold sweep, GPU job, or physical experiment was implemented or executed. All new counts are mathematical capacity/operation/payload quantities. This pass writes only the dated Explore report; it does not change context, core, CURRENT, queue, experiment code, or statuses.

The surviving conclusion is conditional: **larger groups can be cheap in coefficient count when they span enough independent domains, but reusing a small fixed lane set converts the desired guarantee into a parity/information cost that does not vanish with G.**

## 10. Read ledger and saving scope

Read required context/core/CURRENT first, then the newly prioritized October13 handoff before the other linked research sources. Retrieved only CURRENT's named active/workflow/audit/queue/synthesis files, the two named campaign READMEs, the expressly authorized linked completed analyses/provenance/setup validation, and the October8 full-results synthesis. No meeting was linked.

All repository reads used main. Unchanged blob identities were reconciled with their complete prior readings in this conversation. The changed workflow and three newly named syntheses were read; QUEUE was reconciled by exact line comparison with the previous fully read source, and all three changed blocks were inspected. Links inside QUEUE did not trigger a recursive report/source survey. No whole-repository tree, code directory, historical workspace, or reference-folder scan was performed.

Source snapshot: main head 4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08. The ledger records source blobs; snapshot links preserve the reviewed versions.

| Read source | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [CLAIMS_EVIDENCE](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [OPEN_QUESTIONS](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [ROADMAP](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [October13 priority handoff](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [AGENT_WORKFLOW](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [Cell scope](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [Static T review](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [QUEUE](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/QUEUE.md) | `84d709546e0fcd0481705ee967265e7135a4f21e` |
| [Completed campaign README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [October11 synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| [October12 synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| [October13 synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| [October8 campaign README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [October9 synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [October10 synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [October8 audit](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [Campaign setup validation](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| [Completed MAC analysis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [Completed MAC manifest](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [Completed cell analysis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [Completed cell manifest](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| [October8 full results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/4014a3c74ffc0556dcb6cf02ad1038d7c98b8a08/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |

The only authorized write output is `10_workspace/nightly/2026-10-14_01_explore_large_group_guarantee_cost_frontier.md`, committed directly to main. No branch or pull request is created; no proposal is promoted to CONFIRMED.
