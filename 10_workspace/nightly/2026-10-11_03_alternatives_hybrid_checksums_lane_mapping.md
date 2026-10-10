# PIEC Alternative Search — Hybrid checksums and spatial MAC recovery

- **Date:** 2026-10-11, Asia/Seoul; pass 03 Alternative Search.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** fd8b9f27b3de4f72fe1069f97c6fcecd77803061.
- **Status:** RESEARCH / PROPOSED. Mathematical contracts and isolated checks below are not adopted designs, implemented repair, FP correction validation, or hardware measurements.

## 1. Decision

**Genuinely competitive alternatives were found, conditionally.** The strongest are:

1. **Spatially separate a group's data and checksum MAC work**, so one confined faulty lane changes at most one augmented output in each code group. This makes the existing two checks useful for exact one-pass correction, instead of trying to recover a six-symbol group after a lane has already corrupted both data and checks.
2. **Add one raw parity bit to Explore's restricted FP8 storage codeword.** This changes its minimum raw distance from three to four, retaining single-bit repair and rejecting the secondary two-bit misrepair for much less redundancy than another numerical checksum row.
3. **Audit a protected tile at computation-epoch boundaries**, holding tentative results until a complete post-computation codebook check passes. This changes repair entry from purely residual-triggered to an explicit cadence, addressing a stored bit that remains repairable but produces no numerical alarm.

These are complementary trade-offs, not one compulsory combined architecture. Spatial execution containment addresses MAC faults; raw parity changes storage decoding; audit cadence changes detection/publication. None proves the other two obligations or establishes FP task quality.

The report follows the updated scope. Selector/consumer-coordinate proposals are STOP IN CURRENT SCOPE, and the full hash/version framework is NARROW AND DEFER. They are not ranked here. All new mechanisms remain PROPOSED; no canonical files or experiment statuses are changed.

## 2. Baseline and the stress-pass weaknesses that matter now

Required inputs were read from main: RESEARCH_CONTEXT.md v0.6; every current 00_core file; CURRENT.md; complete [01 Explore](2026-10-11_01_explore_single_cell_checksum_repair.md) and [02 Stress](2026-10-11_02_stress_single_cell_repair_boundaries.md).

The confirmed targets are a raw single W/R cell after correct encoding, or a separately evaluated MAC fault. One-time stored corruption persists until repair; recurring retention uses the same weak cell and polarity after correct rewrite and renewed exposure. Shared x and metadata/verifier/normal addressing are correct or outside the initial protection claim. No address fault, permanent DRAM stuck-cell substitute, RowHammer or unannounced cell+MAC overlap is required.

Explore's strongest storage candidate survives Stress: trusted column audit and local rewrite, using exact integer reconstruction or a restricted FP8 raw codebook. The FP bridge has four canonical finite E4M3 weights and two exactly generated binary32 R coefficients, scale 1, C rows (1,1,1,1) and (1,2,3,4). Its 96-bit column image has minimum raw distance exactly three. The decoder searches the unchanged image plus 96 one-bit neighbors. Original finite/canonical-zero rules, correct encoding and truthful stable audit are essential.

Three live gaps deserve alternatives:

- **MAC alias:** on balanced same-PU placement L0={y1,z0}, L1={y2,z1}, L2={y3}, L3={y4}, a persistent multiplier-zero L0 with W=(3,−1,0,0), x=1 and R=(2,1) yields y_hat=(0,−1,0,0), z_hat=(0,1), s=(−1,−3). A naive output decoder changes y3 to 1 and passes both checks with wrong data. Clean storage auditing prevents a W/R edit but does not recover that output.
- **Storage trigger:** Stress's E4M3FN/binary32 fixture changes one W bit 0x00→0x01, producing y_hat=(200704,2^−18,0,0), but computed residual is (0,0). Exact at-rest repairability does not cause runtime entry. NaN-producing one-bit faults also require an explicit validity/acceptance predicate.
- **Secondary two-bit boundary:** the intended column W1=1, R0=R1=1 and the different valid column W1=0.5, R0=R1=0.5 differ in three raw bits. Two of those flips leave an image one bit from the wrong valid column. This does not refute primary single-cell repair; it motivates a very cheap rejection extension.

Keep checksum correction and the one generous preselected metadata T. No runtime statistics, representative substitution, second numerical tolerance or threshold/quality campaign is introduced. Exact T=0 references below are algebraic controls, not FP profile selections.

## 3. Literature facts, distinct from the proposals

- **Fault distribution is part of ABFT:** [Huang and Abraham, Algorithm-Based Fault Tolerance for Matrix Operations, 1984, §§III and V](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2019/algo_hpc/articles-2019/abft.pdf) connects correction/detection to how computations are assigned to faulty processors and discusses masking when one processor changes multiple result elements. The ring below is a PIEC placement proposal, not new coding theory or their reported PIM design.
- **Parity extension is classical:** [Kohnert, (l,s)-Extension of Linear Codes, introduction / Corollary 2](https://arxiv.org/pdf/cs/0701112) describes the established parity-bit extension for binary linear codes with odd minimum weight. Explore's raw FP codebook need not be linear; Section 5 gives its own elementary distance proof.
- **FP8 representation is conditional:** [Micikevicius et al., FP8 Formats for Deep Learning, Table 1](https://arxiv.org/pdf/2209.05433v2) specifies E4M3/E5M2 encodings and ranges. [Official ONNX float8 documentation](https://onnx.ai/onnx/technical/float8.html) distinguishes signed-zero and unsigned-zero variants and special values. Neither source selects PIEC's format, canonicalization or accumulation policy; an interchange-format description is not a complete MAC reliability standard.
- **Retention is stateful:** [BEER, §§3.1–3.2 and 5.1.1](https://arxiv.org/pdf/2009.07985v1) distinguishes charge-loss direction and vendor-dependent true/anti layouts. [AVATAR, DSN 2015](https://istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf) studies changing VRT states/weak-cell pools. No measured polarity mixture or safe post-write interval is transferred to LPDDR6-PIM.
- **Refresh and representation are known alternatives:** [RAIDR, ISCA 2012](https://istc-cc.cmu.edu/publications/papers/2012/raidr-isca12.pdf) assigns refresh according to retention bins. [Kraft et al., DATE 2018, §VI](https://www.date-conference.com/proceedings-archive/2018/pdf/0287.pdf) uses retention-aware data inversion with protected flip information; its particular redundancy trade removes double-error detection. The [institutional primary abstract for ECC-PIM, ISCA 2026](https://cris.technion.ac.il/en/publications/ecc-enabled-reliable-and-performant-processing-in-memory/) describes Codeword Flip for VRT weak cells. These are precedents, not imported ECC, PIEC rates or verified LPDDR6 commands.

The repository's LPDDR6-PIM draft summary supplies the bank-pair PU / illustrative four-lane context. It does not establish remote checksum routing, access to on-die redundancy, a raw-parity engine, selective refresh, or inversion before the MAC. Those are feasibility questions.

## 4. Alternative A — Change spatial ownership before adding recovery passes

### A1. Cross-PU checksum ring, same G4/r2 code

**PROPOSED placement:** use at least two PUs. For group q, its own PU computes y1–y4 on four distinct lane fault domains. PU q+1 computes that group's z0 and z1 on two distinct lanes. PU indices wrap in a ring. A PU may execute its own data and its predecessor's checks, but never both data and checks of the same code group.

| Physical lane in PU q | Owned augmented coordinates |
|---|---|
| L0 | group q: y1; group q−1: z0 |
| L1 | group q: y2; group q−1: z1 |
| L2 | group q: y3 |
| L3 | group q: y4 |

All dots reset their accumulators. Ownership includes operand products, accumulation, partial-result transport and result writes; labels alone do not supply containment.

**Own exact argument:** one confined faulty lane in PU q changes at most one data coordinate of group q and at most one checksum coordinate of group q−1. Each affected codeword therefore has at most one bad augmented symbol. For H=[C|−I2], the six columns (1,1), (1,2), (1,3), (1,4), (−1,0), (0,−1) are pairwise nonproportional. A nonzero singleton error has nonzero syndrome and a unique location/amplitude. Exact correction works even if the bad symbol is a checksum and even if a persistent fault changes every product in its dot.

This does not assume healthy checksum hardware: the same faulty lane can damage a neighbor's check. It assumes its damage remains in those stated symbols.

For Stress's multiplier-zero case, group q now retains healthy remote checks (2,1). Its residual is (−3,−3), identifying y1 and restoring 3 rather than modifying y3. A faulty z0 in the neighboring group gives a checksum-only direction, leaving that group's data intact. The zero-data accumulator-LSB case similarly separates erroneous y1 from erroneous neighboring z0. It no longer creates a multi-symbol error inside one group.

A corrected runtime checksum is a result-buffer repair, not a stored R rewrite. A clean independent storage audit still authorizes no W/R writes.

**Trade-off against balanced G4:** six dots per group and two R rows remain; there is no second full observation pass. R may need remote placement, copying or streaming; x delivery and z return may cross PU/bank boundaries, and raw column audits may gather distributed coefficients. Cross-PU phases can constrain overlap and occupancy. Symbol counts are not measured cycles. A shared datapath or wide-check decomposition that spreads one fault into several coordinates invalidates the certificate.

This specific ring was not found in CURRENT's linked October 9/10 syntheses, which rank temporal remapping/checksum-majority and then selector alternatives. Placement separation itself is established ABFT practice, so no novelty claim follows.

### A2. Single-PU fallback: G2/r2

If remote routing is unavailable, group only two data outputs with C=((1,1),(1,2)). Assign y1,y2,z0,z1 to four distinct local lanes. Again one confined lane changes one augmented symbol; exact two-check correction is valid.

For four data rows, two groups require eight dots versus six for G4, a 33.3% logical-dot increase. With W8/R32, checksum payload is 16 bytes beside four data bytes: 400% overhead versus G4's 200%; total payload is 20 versus 12 bytes per column. W8/R16 gives 200% versus 100% checksum overhead. Packed widths can change these counts, not the need for four check coefficients.

A1 trades communication/placement for containment; A2 trades group size, checksum capacity and work. Both retain the separate storage-repair procedure.

**Limit:** these exact proofs do not cure FP32 residual absorption, establish singleton FP localization or qualify a generous T. Nonfinite results need validity handling and uncertain FP correction still goes to qualified retry. Two lanes, a nonconfined defect, or simultaneous cell+MAC initiation do not inherit the one-domain guarantee.

## 5. Alternative B — One raw parity bit extends the existing storage code

**PROPOSED hybrid checksum:** append p(B), the XOR of all 96 bits, to every valid Explore column image B. Numerical R and computational ABFT remain unchanged. The side bit is a structural controller/audit checksum, not reinstated OD-ECC or a model-sized hash/version mechanism.

For any two raw images at distance d,

    distance((B,p(B)),(B',p(B'))) = d + (d mod 2).

The existing minimum distance is three. Every distance-three pair gains one differing parity bit; every even distance was already at least four. Thus the new minimum is at least four. Stress's explicit pair has different parity and extended distance four, so the minimum is **exactly four**. This argument does not require a linear codebook.

Capture a stable **97-bit** image. Test the unchanged image plus all 97 one-bit neighbors: **98 candidates**. Require both the original clean-codebook rules and raw parity. Accept a unique radius-one valid image; otherwise abstain.

- One manifested W/R bit is still repaired under the original assumptions. Mathematically, a sole side-bit fault is also covered; its inclusion in a later injection catalogue is not selected here.
- Every exactly two-bit corruption is rejected. If a received image were distance two from its original and distance at most one from another valid image, those valid images would be distance at most three, contradicting the new distance.
- Three-bit misrepair remains possible. Flipping all three differing payload bits in Stress's pair produces the wrong payload with the original parity; the decoder can flip the side bit and accept the wrong column. Do not interpret a parity mismatch as proof of one fault.

For Stress's intended A and wrong B, original parities are 1 and 0. Its two-bit received image is distance two from both extended images, so the earlier wrong singleton candidate disappears.

**Cost:** packed storage is approximately 12k+ceil(k/8) bytes for k columns, before alignment. Relative to the four weight bytes per column, redundancy rises from 200% to **203.125%** asymptotically. Allocating a whole byte per side bit instead gives **225%**. k=64 adds eight packed bytes to the 768-byte W/R tile. No additional GEMV dot is required; parity reduction and one extra candidate remain trusted-audit work. Physical access/write granularity may dominate that tiny logical addition.

**Limits:** canonical finite E4M3 and original +0 rules still matter. Allowing original +0/−0 images can yield raw distance one; parity only raises that to two, which is insufficient for general single-bit restoration. No clean NaN policy is supplied. The side bit does not validate MAC results or guarantee runtime repair entry.

A periodic raw parity check catches every manifested single-bit mutation in its captured protected image, independently of activation/numerical T, but its cadence and complete-column read cost must be specified. The original parity must not be silently regenerated from damaged storage.

**Representation-preserving comparator, not the leading recommendation:** a raw 12×8 bit product-parity matrix with row/column/corner parity adds 21 bits, giving 117 bits. This applies the classical product-code construction: component parity codes have distance two, so the product has distance four; see [Emmadi, Half-Product Codes, 2014, §2.1](https://oaktrust.library.tamu.edu/server/api/core/bitstreams/4e19848d-286b-47bd-8324-3c9881fcd32e/content). A single bit yields one odd row and column; exactly two distinct bits cannot mimic that pattern. It preserves arbitrary raw payloads including signed-zero identity, at higher cost and with three-corner/four-corner rectangle failures beyond the bound. At byte allocation it needs 15 bytes/column, or 275% redundancy relative to four weight bytes. This is worth revisiting only if Explore's clean-codebook restrictions or repeated candidate re-encoding are unacceptable. It is not a selected primary storage ECC.

## 6. Alternative C — Repair-independent audit epochs

**PROPOSED cadence:** before an epoch of E computations on a protected W/R tile, run a complete trusted raw/codebook membership check and repair any supported corruption. Hold the epoch's outputs and dependent state. After its **last MAC completes**, audit the whole protected tile again before releasing those outputs. Do not rewrite/re-encode the tile between those MACs and the post-audit.

This audit uses the exact clean storage contract, not merely numerical sum residuals. Canonical raw representation and exact R encoding are checked; a damaged NaN/−0 image fails membership and can then enter candidate repair. The repair decoder must still preserve the received raw image and allow a nonfinite received value to have a finite valid original.

**Own single-cell argument:** any manifested storage mutation that affected an epoch MAC remains until correct repair. Since no intervening repair is allowed, it is still present when its word is read by the post-audit. The distance-three baseline codebook already rejects a one-bit neighbor as a clean image; B supplies additional two-bit rejection if chosen. Consequently a sole stored-bit error cannot escape this post-audit merely because x_j=0, the FP residual was absorbed, or a literal numerical predicate failed to start repair.

A bit failing after its own post-audit read cannot change MACs that have already completed. It matters for later reuse, hence the next pre-audit. Reusing the preceding post-audit as the next pre-audit requires a justified exposure/write boundary; it is not assumed free.

This is a conditional **storage publication** property, not a MAC-output theorem. Clean storage can coexist with wrong MAC outputs, as Stress shows. Candidate A or another qualified compute policy is still needed. A nonfinite computational result must not be accepted by default; explicit finite/valid acceptance is a Boolean condition alongside the same T, not another numerical tolerance.

**Cost:** let N be bytes read by one full tile audit. Separate pre/post audits add approximately 2N/E bytes per computation, plus codebook work. Explore's illustrative W8/R16 tile has N=8k, yielding 16k/E bytes/task; its FP8/R32 tile has N=12k, yielding 24k/E. These are per protected group/tile counts, not whole-model traffic. Staging E·m output values and dependent state increases buffer use and release latency. Scheduled audits can process existing transfers only when a trace shows the overlap.

On audit failure, discard the affected tentative epoch, perform the same validated local repair, reset all affected data/check accumulators and replay from the retained normal inputs/checkpoint. Bound attempts and report exhaustion. Recurrent failure before every use can defeat progress despite truthful readback; extra retries give no deterministic success bound.

Compared with residual-triggered full audit, C spends work on clean epochs but supplies detection independent of the ordinary activation and threshold. Compare several small E values later; no cadence, time-to-failure distribution or T is selected tonight.

### Recurrence policies considered but not ranked ahead of A–C

Polarity-aware representation is a legitimate distinct comparator to repeated rewrite. If a diagnosed fixed-polarity weak cell fails toward logical d and the intended bit b=1−d, complementing the repaired raw block stores that bit as d. Trusted XOR decoding restores the original numerical bytes before audit/MAC. In the sole fixed-cell model it removes that cell's charged-state opportunity; numeric negation or changing only the sign bit does not generally do so.

It needs healthy flip metadata and an actual inverse transform before the PIM MAC; conventional controller inversion alone may not affect an internal PIM read. Inverting a block can charge other cells, and an unknown/dynamic layout or multiple weak cells invalidates the narrow benefit. Do not sacrifice B's parity to pay for the flag as the DATE design did. Codeword Flip is prior work; its transfer is not a novelty result.

Selective refresh/shorter exposure needs a validated retention-time bound and an available command. Relocation needs known destination capacity and correct migration. Neither is a promised LPDDR6 capability. Until such support exists, repair plus bounded replay/DUE is the honest comparator.

## 7. Six-axis comparison

| Axis | Current local reconstruction / residual-triggered recovery | A: spatial MAC containment | B: raw parity extension | C: epoch audits |
|---|---|---|---|---|
| Fault coverage | Stable sole stored W/R bit under exact audit/codebook; MAC footprint unresolved. | One confined lane affects ≤1 augmented symbol/group; ring keeps G4, local fallback G2. Separate single-cell repair retained. | Same primary single-bit storage coverage; adds rejection of the secondary two-bit case. | Any manifested sole storage bit affecting an epoch is caught after computation under persistence/no-intervening-rewrite assumptions. |
| Miscorrection / SDC | Storage theorem survives; balanced MAC alias and d=3 two-bit escape remain; FP alarms can vanish. | Removes the stated exact MAC multi-symbol aliases under its ownership contract. FP uncertainty and wider footprints remain. | d=4 prevents two-bit wrong storage rewrite; three-bit escape remains. Runtime MAC/FP acceptance unchanged. | Stops release after undetected stored corruption; clean-storage MAC errors remain possible. No oracle-triggered recovery. |
| Retry behavior | Local rewrite/readback/reset; same weak cell or lane can refail; requested retry is not completion. | Exact supported output correction can finish without a full replay; persistent lane not healed. Uncertain cases still use qualified retry/DUE. | Reject unsupported images, then fallback/DUE; one-bit rewrite and recurrence rules unchanged. | Failed epoch is discarded, validated repair precedes bounded replay; no unconditional liveness claim. |
| Precision / T | Restricted canonical E4M3/R32 or exact integer reference; one generous static T; FP calibration deferred. | Same FP T, with placement/reduction profile implications; exact proof does not transfer automatically. | Structural raw parity adds no numerical tolerance or runtime statistics; original representation restrictions remain. | Exact storage validity/cadence independent of numerical T; no second task tolerance. |
| Storage / compute | FP bridge 12 bytes/column; 97 candidates; discovery/scan cost remains. | Ring six dots/G4 and same R count but remote movement; G2 eight dots/four data rows and doubled R count. | One packed bit/column, parity work, 98 candidates; wide numerical R cost stays. | About 2N/E read bytes/task plus audit work and tentative-output/checkpoint capacity. |
| Complexity | Trusted snapshot, decoder, physical write/readback, accumulator restore and budget. | Certified full lane ownership, real dispatch/remote placement, remote result/audit handling; shared/wide paths need recertification. | Small format/decoder extension; packed sidecar consistency and write granularity required. | Epoch boundaries, raw validity, output hold/discard, retained input/checkpoint and bounded replay. |

None assumes the external LPDDR non-data bits are usable OD-ECC storage. No parity slot, remote MAC, checker, replay command or area/energy advantage is established by these counts.

## 8. Isolated checks executed, and what remains proposed

This pass used in-memory JavaScript/BigInt checks only:

| Check | Result |
|---|---|
| Dense H column pairs | All 15 determinants nonzero. |
| Stress A/B raw images | Base distance 3; parities 1/0; extended distance 4. |
| Two-bit / three-bit extension controls | Two-bit received image distances 2/2 to A/B; three-bit distances 3/1. No full FP candidate decoder was implemented. |
| Two-PU ring, k=1 | Groups W=(3,−1,0,0) and (2,5,−2,1), x=1; eight lanes × multiplier-zero, product-sign inversion and accumulator-LSB-stuck-at-1. |
| Ring reconstruction receipt | 24 constructed physical cases / 48 group decisions; 32 effectful decisions correctly reconstructed, 16 unchanged; zero wrong reconstructions or abstentions. Accumulator defect applied at reset and update. This is a tiny ownership fixture, not hardware incidence or a general campaign. |
| Finite FP gate control | Reproduced Stress's (0,0) binary32 residual for y=(200704,2^−18,0,0) using Math.fround after products/updates. |

No FP repair sweep, threshold calibration, task-quality evaluation, queued server job, actual physical rewrite/retry, RTL or PIM measurement ran.

**Discriminating next experiment, PROPOSED only:** compare balanced G4, cross-PU G4 and local G2 under matched exact operation-level fixtures. Trace every product, reset, accumulator, partial and result write; include checksum execution and any wider operand decomposition. A wrong publication within the claimed single-domain support rejects the mapping/decoder; universal abstention fails the recovery objective. The balanced multiplier-zero/LSB controls should reproduce their escapes, while spatial ownership should recover the original augmented word.

For storage, compare the existing 96-bit codebook with its 97-bit extension using the exact Stress two-image witness and a later reviewed codec implementation. Preserve one-bit restoration and secondary two-bit abstention; include the explicit three-bit escape. Measure packed/aligned sidecar traffic and actual write/readback unit. This report's proof is not execution approval for deferred FP correction validation.

For cadence, use named sole-cell events before the epoch, during a MAC, after last MAC before post-audit, after the word's post-read, and after correct rewrite before replay. Compare residual-only recovery with pre/post audits; keep fixed cell/polarity, no XOR-on-read, and hold release until post-audit passes. Measure restored storage, intended output, actual replay, repeated failure, bytes/work, retained state and release latency separately. No recurrence probability is inferred.

Repeated odd-input probes are not a substitute for a MAC ownership certificate: in the balanced k=1 multiplier-zero witness, any scalar x=alpha gives s=(−alpha,−3alpha), and naive correction yields wrong (0,−alpha,alpha,0) satisfying both checks. The zero-input/LSB case also persists. Diagnostic input algebra can locate a stored-bit hypothesis, but independent clean storage still means no storage write.

**Decision impact:** prefer A1 if real remote checksum placement/width/traffic is feasible and cheaper than alarm-time temporal recovery. Prefer A2 only if its simpler local ownership justifies its extra work/capacity. B is the smallest storage-code extension worth evaluation if the restricted FP codebook is retained. C is useful when preventing latent storage escapes warrants unconditional audit traffic and buffering. If costs/support fail, retain the current narrow local decoder and explicitly separate uncovered detection/MAC/progress obligations.

## 9. Read and write receipt

Required main input blobs:

| File | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| CURRENT.md | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| Tonight's 01 Explore | 6c9d2b77a772d695ef8e9e39535ccbaf84c622b9 |
| Tonight's 02 Stress | acea6981ffa4bbe1735bf4c1a37546cba4f04a54 |

Additional reads were limited to CURRENT's named workflow, cell-scope/static-threshold notes, queue, October 9/10 syntheses and campaign README/full synthesis. Unchanged campaign evidence was verified against fresh blob identities and prior read contents. No unlinked historical report body, meeting folder, source tree or repository-wide content survey was needed. External primary literature was searched separately.

The queue still records October 8 01/02 DONE only for their specified integer/field software models; 08-03 is user-DEFERRED and later recovery/source/selector entries remain PROPOSED. CURRENT's later disposition governs historical priorities; it does not turn them into execution authorization.

Only this dated Alternatives report is saved directly on main. No new branch/PR, context/core promotion, CURRENT/QUEUE edit, scheduler change or experiment approval is part of this pass.
