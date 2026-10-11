# 2026-10-12 Explore — faultable wide-checksum lane containment

- **Date:** 2026-10-12, Asia/Seoul. Trigger: 2026-10-11T16:03:46.494Z.
- **Repository / source branch:** SeomgimJeong/PIMABFT_GPT, main.
- **Observed source head:** fafd8c1d92229a50dcf28b392348fac6fa4a7385.
- **Status:** EXPLORE. Mathematical deductions and architecture candidates below are conditional; new mechanisms remain **PROPOSED**. No proposal is promoted to CONFIRMED.
- **Execution:** Small exact determinant/ownership checks only. No queued campaign, FP threshold/quality study, GPU job or physical simulation was executed. This pass writes this report only.

## 1. Primary question and answer

> **Can two checks safely correct one confined MAC-lane fault when the wider checksum operands execute on faultable hardware, and what placement/precision contract makes that claim possible?**

**Conditional analytical answer:** In an exact linear-code model with arbitrary numerical errors confined to one lane, two checks can recover a whole augmented word only if every physical lane can influence at most one final coordinate of each protected group. For G4, four data outputs plus two checks therefore require at least six distinct lane fault domains. Four local lanes cannot provide this one-pass guarantee merely by scheduling six dots at different times. A cross-PU G4 ring or local G2 groups can satisfy the structural requirement, but every checksum plane, partial accumulator and reconstruction step must preserve it.

The important unresolved part is the implementation of *wide checksum multiplicands*. An FP32 accumulator does not make a native FP8 multiplier accept FP32 R values. The queue's INT16×INT8 reference and signed-byte decomposition do not establish native FP8 execution. This report derives a certificate for the complete numerical dependency graph, proves the local redundancy bound, and proposes an explicit FP8-representable digit decomposition as a costly architectural comparator. None establishes FP correction safety or a native LPDDR6 instruction path.

**Priority reasoning — inference from current repository evidence:** The cell repair proposal now has a concrete independent audit/rewrite/retry contract in EXP-20261011-01. The companion EXP-20261011-02 explicitly identifies spatial lane containment and widened checksum planes as the principal mapping/precision review. Existing completed experiments used independently correct checksums. Thus the most consequential next uncertainty is whether the *real execution of checks* preserves the error count that the decoder assumes. Resolving it determines whether r=2, G4 and the four-lane PU example can coexist. This priority is a research recommendation, not execution approval. [Current handoff](../CURRENT.md), [queue: October 11 synthesis / EXP-20261011-02](../../30_experiments/QUEUE.md#exp-20261011-02--spatial-mac-containment-including-widened-checksum-planes).

## 2. Source-backed state and scope

**Repository-backed facts:**

- The user selected raw single-cell/single-bit faults in stored W/R after correct encoding, plus MAC computation faults. A full lane is a goal; its final catalogue and guarantee are OPEN. Cell-only and MAC-only evidence should be separated.
- Stored corruption persists until actual repair; renewed retention exposure after a correct write is distinct from permanent stuck-at storage. Output correction alone does not restore W/R.
- Shared x, metadata, scaling, verifier and ordinary addressing need explicit correct-operation boundaries. Their actual protection is OPEN.
- Initial FP8 remains the direction. Two high-precision checks were an initial selection, while final precision, group and full organization are unresolved. Keep one generous preselected metadata T; empirical numerical/correction/quality calibration is user-DEFERRED.
- The repository records four MAC lanes/accumulators per PU in a supplied LPDDR6-PIM draft example. This is repository-reported draft content, not a fresh public-standard verification or evidence of remote-R routing.
- EXP-20261008-01/02 are DONE within their integer/field models. Their ideal independent checks and retry requests do not establish faultable-check execution or completed recovery. EXP-20261011-01/02 and the retained temporal EXP-20261009-01 remain PROPOSED.

Sources: [context §§4–8](../../RESEARCH_CONTEXT.md), [core questions](../../00_core/OPEN_QUESTIONS.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md), [completed full synthesis](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md), [queue](../../30_experiments/QUEUE.md).

**Fault-scope gate for this report:**

| Analysis | Initiating fault and persistence | Classification |
|---|---|---|
| Balanced-lane and shared-plane witnesses | One MAC multiplier or accumulator fault on one fixed physical lane, including that lane's checks | Inside the MAC research target; particular operation modes remain proposed |
| Arbitrary amplitudes on lane-owned results | Conservative mathematical envelope for a confined MAC fault | Conditional guarantee model, not a measured fault catalogue/distribution |
| Persistent one-lane model across phases/groups | Same computation fault remains across resets | In-scope candidate temporal model; reset is not assumed to heal hardware |
| Healthy W/R in MAC analysis | No simultaneous cell initiation | Explicit separation, not omission of the cell research target |
| Arbitrary selector/address/control failure, shared-x corruption, multiple faulty lanes | Outside the stated certificate | Boundary only; not added as a primary campaign |
| FP tolerance and quality | No calibration or native FP fault campaign | Deferred as instructed |

Full hash/version/identity guards and the stopped selector job are not prerequisites. This report does not resurrect them.

## 3. Literature facts and their limits

**SOURCE-BACKED:** Huang and Abraham's original ABFT paper treats processor assignment as part of fault tolerance. Its §IV.B gives distance four for its full-checksum *matrix* code; §IV.C includes correction of a checksum element itself. §V explains that reuse of one faulty processor can corrupt several elements and mask errors. This supports checking physical ownership of encoded outputs; its particular product code is not this G4 two-scalar-check code. [Original 1984 paper, §§IV–V, journal pp. 521–526](https://people.bordeaux.inria.fr/gaupy/ressources/teachings/2021/algo_hpc/articles-2021/abft.pdf), [DOI](https://doi.org/10.1109/TC.1984.1676475).

**SOURCE-BACKED:** Micikevicius et al. specify E4M3/E5M2 interchange formats; their experiments convert FP8-representable inputs back to wider types and perform wider arithmetic. Format-level accuracy results are not a native arithmetic contract. Table 1's E4M3 has maximum finite magnitude 448 and minimum subnormal 2^-9. The digit construction in §8 is our deduction for that specific finite format, not their checksum design. [FP8 v2, §3/Table 1 and §4 opening, PDF pp. 3–4](https://arxiv.org/pdf/2209.05433v2).

**SOURCE-BACKED:** NVIDIA's archived PTX ISA 8.0 distinguishes FP8 A/B multiplicands from FP16/FP32 destination/accumulation types for wgmma.mma_async. It leaves accumulation order, rounding and subnormal handling unspecified. This is one documented GPU instruction family, not a claim about LPDDR6-PIM. **Inference:** wide accumulation alone does not resolve widened R inputs; a documented wide-input path or an explicit decomposition is required. [Official archived specification, §9.7.14.6](https://docs.nvidia.com/cuda/archive/12.0.0/parallel-thread-execution/index.html#asynchronous-warpgroup-level-matrix-multiply-accumulate-instructions).

**SOURCE-BACKED:** The Cauchy construction in Blömer et al. uses nonsingular square submatrices to obtain systematic MDS coding. That is an established coding tool for the optional r=4 bound below, not PIEC novelty. Numerical FP stability and physical fault containment do not follow from it. [An XOR-Based Erasure-Resilient Coding Scheme, Theorems 2.2/5.2](https://www.cs.utexas.edu/~diz/pubs/erasure.pdf).

No first-use claim is made for ABFT, lane interleaving, MDS coding, decomposition or retry. The potential research contribution would be a demonstrated PIM execution contract and its measured reliability/cost.

## 4. Exact correction certificate — new derivation

Let the intended augmented output be

\[
u=(y_1,\ldots,y_m,z_0,\ldots,z_{r-1})^T,\qquad
H=[C\mid-I_r],\quad Hu=0.
\]

Use the repository sign convention s=C\hat y-\hat z=H\hat u. Arithmetic here is a field such as the rationals/reals in an exact mathematical reference, with implemented integer operations widened sufficiently to avoid accidental overflow. This is not an assertion that native FP8 obeys exact field operations.

For physical lane ell and group g, define F_(ell,g) as the set of **final augmented coordinates** that a fault at that lane can influence through the complete execution graph. Let E_ell be the error vectors allowed on that support. Initially take all independently variable amplitudes on F_ell: a conservative envelope rather than a selected hardware distribution.

Two different explanations of the same received word satisfy

\[
\hat u=u+e_\ell=u'+e_{\ell'},\qquad
u-u'=e_{\ell'}-e_\ell\in\ker H.
\]

Therefore unique *intended-word* recovery for all allowed errors is equivalent to

\[
\ker H\cap(E_\ell-E_{\ell'})=\{0\}
\quad\text{for every pair, including }\ell=\ell'.
\tag{1}
\]

For unrestricted coordinate errors this becomes the directly testable certificate

\[
\operatorname{rank}H_{F_\ell\cup F_{\ell'}}
=|F_\ell\cup F_{\ell'}|.
\tag{2}
\]

Proof of necessity: a nonzero kernel vector on the union can be divided into errors permitted by the two lane explanations, producing the same observation from distinct valid codewords. Proof of sufficiency: equation (1) rules out distinct valid words. With an actual decoding implementation, enumerate lane hypotheses, solve the supported error equation, and publish only a unique resulting valid word.

**Detection is weaker:**

\[
\operatorname{rank}H_{F_\ell}=|F_\ell|
\tag{3}
\]

prevents a nonzero lane error from having zero syndrome, but does not distinguish it from a different lane error. Thus “all faults alarm” is not “all faults can be corrected.”

The certificate identifies the *word*, not necessarily the physical lane. Two different lanes affecting only the same coordinate can be indistinguishable while word repair is still unique. If both planes of a check are split across lanes, output recovery can remain valid provided each lane affects only that coordinate in this group. Keeping planes on one owner is a simple sufficient implementation rule, not a mathematical necessity.

**Limits:** restricted sign/bit/product modes can occupy smaller sets than E_ell and admit a weaker certificate, but need their own propagation proof. Known fault-location signals can turn errors into erasures, changing the bound; no trustworthy such signal is established here. Recomputing a gold result from W/x on an independent path supplies additional information and must be charged. A modulo2^q ring or small field needs its own rank/lifting analysis; residue correction is not original-word correction.

## 5. What r=2 and four local lanes can actually guarantee

For G4 use the current queue's exact candidate

\[
C=\begin{bmatrix}1&1&1&1\\1&2&3&4\end{bmatrix},\quad
H=\begin{bmatrix}1&1&1&1&-1&0\\1&2&3&4&0&-1\end{bmatrix}.
\]

All six H columns are nonzero and pairwise nonproportional. Consequently any union of at most two coordinates has full column rank.

**New deduction:** a lane influencing two distinct coordinates either has a rank-deficient support, which allows undetectable errors, or has rank 2 and spans the entire syndrome plane. In the latter case a nonempty other coordinate can produce a syndrome already reachable from that two-coordinate lane. Universal unknown-lane correction fails. Since all six coordinates must be computed, r=2 requires at most one coordinate per lane and hence at least six distinct lane domains. More resets/time slots on the same persistent lane do not add domains.

For one four-lane PU, G4's six coordinates cannot meet this requirement. At least two coordinates must move to two distinct foreign domains, or the group/code/observation scheme must change.

**Local redundancy lower bound, not a recommendation to adopt four checks:** Suppose n=m+r augmented coordinates are partitioned among four local lanes; let q_(1)>=q_(2)>=... be support sizes. Equation(2) implies r>=q_(1)+q_(2)>=n/2. Hence r>=m. For m=4, r=2 and r=3 both fail the universal one-pass lane-correction objective; r=4 can meet it with two coordinates per lane and a code whose every four H columns are independent. With n=6,7,8 the best balanced top-two sums are4,4,4 respectively.

A concrete exact r=4 comparator is C_(q,i)=i^q, q=0..3,i=1..4. The 4×8 H=[C|-I4] has all 70 four-column determinants nonzero (§10). Assign lane i the pair(y_i,z_(i-1)). One arbitrary confined lane changes at most two coordinates; this code uniquely corrects those errors in the exact reference. For full-range W8[-128,127], clean per-column R intervals are[-512,508],[-1280,1270],[-3840,3810],[-12800,12700], all representable in INT16. Wider dot/verifier arithmetic still needs explicit bounds.

This optional comparator stays **PROPOSED**. It increases checks and operand magnitude; it does not establish a preferred FP architecture. r=3 can be useful for conditional one-symbol correction/two-symbol detection followed by retry. The bound says it cannot universally *correct* arbitrary whole-lane errors in this local layout; it does not reject a detect-and-retry objective.

### In-scope witnesses: one physical fault, multiple symbols

**Balanced G4, multiplier-zero:** W=(3,-1,0,0), x=1, R=(2,1). Let local L0 own y1 and z0 and force every product on that lane to zero. Intended u=(3,-1,0,0,2,1); observed uhat=(0,-1,0,0,0,1); s=(-1,-3). A naive singleton decoder interprets this as delta=-1 at y3, changes y3 to 1, and accepts wrong y=(0,-1,1,0). The repaired augmented word has H u=0. This is an actual proposed multiplier proxy, not two independent initiating faults.

**Leaked checksum planes:** W=(1,0,0,0),x=1 has R=(1,1), entirely in the low byte planes. If one foreign lane owns both low check planes and its multiplier is zero, observed uhat=(1,0,0,0,0,0),s=(1,1). The naive decoder changes y1 from 1 to 0 and accepts the all-zero word. Keeping data/check ownership separate at the *dot label* level did not preserve separation after decomposition.

Both witnesses appear in the authorized queue and were algebraically recomputed here. Their failure refutes the unconditional correction claim for those placements, not the narrow single-cell repair theorem or a properly confined mapping. [EXP-20261011-02 witnesses](../../30_experiments/QUEUE.md#exp-20261011-02--spatial-mac-containment-including-widened-checksum-planes).

## 6. Architecture candidates and complete ownership

These refine the queue's candidates; they do not select a final design.

| Candidate | Per-group final-coordinate ownership | Exact arbitrary confined-lane correction | Main unresolved implementation cost |
|---|---|---|---|
| B4 balanced local | L0:y1,z0; L1:y2,z1; L2:y3; L3:y4 | Fails correction certificate; detection alone can hold | Needs additional observations/qualified recovery |
| R4 cross-PU ring | Own PU L0–L3:y1–y4; successor PU L0:z0,L1:z1 | Passes if complete footprints stay singleton per group | Foreign R placement, correct x availability, returned checks |
| L2 local G2 | L0:y1; L1:y2; L2:z0; L3:z1 | Passes per G2 group | More checks, storage and checksum work |
| Optional local G4/r4 | Each local lane owns one y and one of four checks | Passes with the exact four-column certificate | More parity, larger R magnitudes and arithmetic |
| R4 with low-plane sharing | One foreign lane participates in both z0,z1 | Fails correction certificate | Reassign plane work; relabeling final owners is insufficient |

For R4, PUq computes its own four y coordinates and predecessor group's checks. A fault in (PUq,L0) may change y1 of groupq and z0 of group(q-1), yet each group has only one affected coordinate. Domains are identified by **(PU,lane)**, not a lane index shared across PUs. A failure simultaneously spanning both PUs is outside this confined-lane certificate.

**PROPOSED certificate construction:**

1. Build a numerical dependency DAG for every data/check computation. Nodes include physical multiplier sites, every plane/partial accumulator, reset state, local reduction, reconstruction, conversion and final result write. Tag final coordinates with (group,coordinate).
2. For each modeled physical injection site, propagate its possible numerical influence to final coordinates. Ordinary addressing/control is correct; tracing dataflow does not introduce selector faults.
3. Union all sites in one declared fault domain and all operations/phases in its persistence interval. A dot striped across four lanes belongs to all four supports even if a single lane writes its final result.
4. Check equation (2), or equation (1) for a justified restricted error set. For the simple r=2 reference, require at most one coordinate per lane per group.
5. Keep native capability, arithmetic semantics and support proof separate. Record any component declared independently healthy instead of dropping it from the graph without explanation.

Illustrative certificate entry:

(PU1,L0) -> {(group1,y1), (group0,z0)}

This is safe per group if it includes *all* z0 planes/partials. The entry becomes unsafe if a shared low-plane operation or wide recombiner adds (group0,z1).

A healthy shared recombiner is within the current verifier/controller assumption only if that assumption is explicitly mapped to hardware. If the proposed MAC fault physically reaches that recombiner, its affected outputs belong in F; treating it as a separate healthy component cannot hide the connection. Conversely, arbitrary independent controller failures are not automatically added to the initial fault catalogue.

### Width creates a scheduling constraint

For the queue's clean INT16 R (an integer reference, not the selected FP path):

\[
R=l+256h,\quad
h=\left\lfloor(R+128)/256\right\rfloor,\quad
l=R-256h.
\]

Clean G4 bounds give h in [-5,5],l in [-128,127], hence two signed 8 operand planes:

\[
z=z_l+256z_h,\qquad
z_l=\sum l_jx_j,\quad z_h=\sum h_jx_j.
\]

Arbitrary lane errors on both planes combine to one numerical check error e_z=e_l+256e_h. Resets between planes do not split a persistent fault domain. Borrowing another check's owner to improve utilization can turn one lane into a two-check support.

This clean-R decomposition is **not** a representation of every raw corrupted R16 pattern:32767 requires h=128. If a later joint storage/compute implementation reads corrupted R, it needs an explicit all-pattern path. An integer-only example is R=a+16b+256h, a,b in [0,15],h in [-128,127], which represents all signed 16 patterns using three signed 8 operands. That is a possible additional plane cost, not a current cell+MAC campaign or proof that native FP8 accepts signed 8 integers.

## 7. Work, storage and movement ledger — derived, not measured

Take two four-lane PUs and eight data outputs, shared length K input. Let p be the number of native operand-plane streams per numerical check. Count every term, including R work.

\[
D_{\rm R4}=8+4p,\qquad D_{\rm L2}=8+8p.
\]

Each logical plane dot contains K products. Wide combines, resets, transfers and verifier work are additional.

| Execution comparator | p | R4 total logical dots | L2 total logical dots | L2 work premium |
|---|---:|---:|---:|---:|
| Hypothetical native wide-R operation | 1 | 12 | 16 | 33.3% |
| Exact clean signed-byte planes | 2 | 16 | 24 | 50% |
| Proposed FP8 digit planes (§8) | 6 | 32 | 56 | 75% |

These are operation counts, not cycles or native FP8 throughput predictions. With all same-check planes on their owner, the maximum assigned long-dot count per PU lane is p+1 for R4 and max(2,2p) for L2's two G2 groups. That exposes a utilization constraint; actual phases, memory ports and arithmetic latencies can dominate.

For integer W8/R16, eight W rows use 8K bytes. R4's four numerical checks use 8K bytes, a 100% checksum payload overhead; L2's eight checks use 16K bytes, 200%. Optional local r4 has eight checks across the two PUs, also 16K R bytes, but larger coefficient bounds. No physical packing/OD-ECC capacity follows from these counts.

For the conditional W8/R32 FP example, R4 needs 16K canonical R bytes and L2 needs 32K, i.e.200% and400% checksum payload overhead relative to W. If all six digit planes are materialized as ordinary FP8 bytes instead, those totals become 24K and 48K (300%/600%). If digits are derived on read from canonical R32, count extraction hardware/work and buffers; storing both copies adds both capacities. Packing digits into four-bit fields would change storage and require unpacking, and is not assumed in these numbers.

**R4 movement scenarios:**

- **Preplace R on helper PU:** encoder/host writes each check row into the successor's accessible storage. Across two groups, initial placement is 4K×B_R bytes, where B_R is the stored numerical coefficient width in bytes. This is where that design's checks reside; duplication is not intrinsic, but a source-side retained copy is extra if required. Normal logical operand reads are 8K W bytes plus 4K×B_R R bytes if the numerical coefficients are read once. Re-reading materialized planes or canonical R for each plane/chunk adds the corresponding traffic; only documented buffering can amortize those reads.
- **Stream source R each execution:** if foreign placement is impossible but a route exists, charge 4K×B_R cross-domain bytes per GEMV, plus actual command/packing overhead. Streaming is not equivalent to free local access.
- **x:** both PUs already need x for their own data. Incremental input transfer can be zero only under a documented shared/broadcast path and identical required representation. Otherwise charge the helper delivery.
- **z:** route all four checks to the group verifier, 4×B_out payload bytes per eight-output execution (B_out is the returned check width), plus any partials returned for controller reconstruction. With chunked execution, returned partial traffic can be much larger.

Remote W is unnecessary in the illustrative ring when R can be placed independently, but native bank/PU operand sourcing, remote dispatch, scale handling and result movement remain OPEN. The packet's non-data bits are not assumed to supply this R capacity. No latency, area, energy or bandwidth benefit is inferred.

## 8. Conditional bridge to real FP8 operands — NEW PROPOSAL

The signed-byte comparator answers an integer reference question. It cannot simply be renamed “FP8 planes”: many signed 8 integers are not exactly E4M3 values, and an integer instruction's semantics differ from an FP8 instruction's.

An explicit representation-only comparator is possible for **finite unit-scale E4M3 in the cited paper**, G4 and integer C=(sum,weighted 1..4). The actual PIEC FP8 variant/scales are not selected here.

Each W value is a multiple of 2^-9 and |W|<=448. Thus

\[
N_{tj}=512R_{tj}\in\mathbb Z,\qquad
|N_{0j}|\le917504,\quad |N_{1j}|\le2293760.
\]

These bounds fit signed 24 bits. They also make clean R exactly representable in FP32 on this dyadic grid; this is a coefficient-storage statement, not a native dot-product guarantee. Encode N in six radix 16 digits:

\[
N=\sum_{q=0}^{5}16^q d_q,\qquad
d_0,\ldots,d_4\in\{0,\ldots,15\},\quad d_5\in\{-8,\ldots,7\}.
\tag{4}
\]

The upper digit is the signed top nibble of the two's-complement 24-bit image. For example N=-1 has lower five digits 15 and top digit -1; their sum is exactly -1. Every digit in equation (4) is exactly representable in this E4M3 format. In exact arithmetic,

\[
z_t=2^{-9}\sum_{q=0}^{5}16^q
\left(\sum_j d_{tqj}x_j\right).
\tag{5}
\]

This yields six FP8-multiplicand planes per check and a wide reconstruction step. The same-check containment rule applies to all six planes; decomposition does not create six independent check equations.

**What it establishes:** a lossless coefficient representation with exactly FP8-representable multiplicands for this bounded example, avoiding an undocumented FP32×FP8 operation.

**What it does not establish:** native instruction availability, exact FP32 dot execution, safe fault correction, final scaling support, a practical cost advantage, or a stored-cell repair code for the expanded representation. Arbitrary scale differences/nonfinite R cannot inherit equation (4)'s bound. Host encoding from pristine W and correct scale metadata are assumed. Redundant digit storage would change raw cell locations and canonical encoding and must be revisited separately.

### Optional clean-arithmetic bound, analytic only

To expose the cost of making the check execution exact rather than concealing rounding, assume full FP32 product/accumulation and preservation of **FP8 operand subnormals**. Let each digit dot be partitioned into chunks of at most 4 terms. For any partial chunk,

\[
|512\sum d_jx_j|\le4\cdot15\cdot448\cdot512
=13762560<2^{24}.
\]

Every such partial lies on the 2^-9 grid; full FP32 products and sums can represent it exactly under those assumptions. For K=64, convert each chunk to FP64 *before* reducing chunks and reconstruct with powers of two. A conservative bound on the absolute sum of all weighted digit terms, expressed in units 2^-18, is

\[
64(2^{24}-1)(448\cdot512)
=246290589941760<2^{48}<2^{53}.
\]

Hence this particular *healthy check* reference can be exact. It needs 16 chunk dots per plane: R4 has 384 checksum chunk dots plus 8 unchunked data dots; L2 has 768 plus 8. Product totals remain 32K and 56K, but resets/partial storage/returns/combines increase. Table §7 intentionally counts unchunked logical streams, not these chunk invocations.

This is a conditional derivation, **not an FP experiment** or native instruction claim. A tensor operation may have a larger minimum shape and different subnormal/accumulation semantics. Native data GEMV accumulated in FP32 can still round, so exact checks do not imply H u=0 for the native rounded output. Arbitrary faulty FP32 results can also invalidate simple exact-error reconstruction. The selected generous T, FP decoder uncertainty and quality/correction validation remain deferred; no second runtime tolerance is introduced.

The six-plane construction is a useful *cost and capability witness*, not the recommended baseline. A documented wider-input path could be far cheaper. If neither path exists, “high-precision checks on existing FP8 MACs” is still an architectural question, not an established implementation.

## 9. Recovery contract and assumptions

**PROPOSED exact MAC-only publication flow:** prepare W/R before injection; compute data and checks through their declared faultable paths; retain tentative outputs; apply the static footprint certificate and exact augmented decoder; repair only the uniquely identified output/check result; verify using sufficiently wide independent arithmetic; publish the original data/full word when uniquely recovered. Here T=0 is only the exact integer reference; the actual FP policy still accepts residuals at or below its single preselected metadata T and invokes correction above T. Footprint certification is a static guarantee condition, not an additional runtime numerical threshold.

For r=2 with singleton supports, a check error is represented by H's -identity column and repaired in the retained z buffer. That correction does not write stored R. MAC-only alarms with clean independent storage audits authorize **no W/R write**.

If a supported decoder cannot produce a unique valid word, reset all relevant data/check/plane accumulators and partials, retain original x, and use the explicitly bounded retry/recovery path. A same-placement retry does not heal a persistent lane. A transient may disappear; a persistent defect requires a valid correcting mapping or qualified alternate observations/resource to guarantee recovery. No independent retry-success probability is assumed.

For uncertified B4/plane-leak placements, the naive singleton rule cannot be made safe by rechecking the same equations. An exact detector may alarm, but guaranteed corrected publication needs a different supported mechanism. The retained temporal proposal can supply additional observations if its own ownership/retention/rank assumptions are met; it is not automatically implemented or invoked by this report.

**Required assumptions / unresolved risks:**

| Assumption used analytically | Unresolved implementation risk |
|---|---|
| One physical confined computation domain during the interval | Real shared multiplier/reduction circuitry may enlarge F; a lane index is not proof of isolation |
| Correct original W/R and x in MAC-only trials | Storage faults are a separate campaign; shared-input protection remains OPEN |
| All planes/partials tied to the certified group/coordinate | Striped dots, shared combines and borrowed lanes can expand support |
| Wide independent verifier / repair arithmetic | Bounds must include faulty returned values; healthy-range checks alone are insufficient |
| Correct scale/metadata and ordinary addressing | Actual implementation trust boundary remains OPEN, without promoting control faults to primary targets |
| Representable clean R and documented operand operations | FP32 accumulator width does not establish R input capability |
| Retained tentative results and complete reset | Lost/overwritten partials or adding replay onto prior accumulation breaks recovery |
| Stable persistence model per trial | Time-varying lane identity is outside the fixed-domain proof, not silently covered |
| Exact reference arithmetic | FP rounding, nonfinite behavior, T and task-quality harm are unresolved/deferred |
| Available R space, mapping and movement | Native bank constraints, commands and OD-ECC reuse budget are unverified |

For the queue's signedINT32 output proxies, INT64 projection/subtraction is sufficient for the shown G4/r2 and r4 matrices, even when returned values reach INT32 extremes. A 32-bit verifier can overflow despite small healthy outputs. Define plane wrap/bit-forcing semantics explicitly and reconstruct into wide results; finite-field residues must not be center-lifted into arbitrary original integers.

A restricted correlated fault family can change the lower bound: if B4 forced an identical additive bias into each lane's owned coordinates, its effective syndrome directions would be (0,1),(1,1),(1,3),(1,4), which are distinct. This is an illustrative exception, not a physically established MAC model. Different data/R operands and accumulator states do not generally imply identical errors. A future restricted claim must prove that correlation from the actual circuit/operation model.

## 10. Checks performed in this Explore pass

Only compact exact-algebra checks ran in the in-memory JavaScript tool runtime. No repository implementation or queued operation-level campaign was run. Integer values in these checks are small and exactly representable by JavaScript Number; rank uses integer 2×2 determinants, with no numerical tolerance or floating Gaussian elimination.

| Check | Enumerated denominator | Observed result / interpretation |
|---|---:|---|
| G4/r2: assign all 6 augmented coordinates to 4 labeled lanes | 4^6=4096 placements, empty lanes allowed | 0 satisfy pair-union correction certificate; 1440 satisfy within-lane detection only |
| G2/r2: assign all 4 coordinates to 4 labeled lanes | 4^4=256 placements | 24 correction-certified permutations; 204 detection-only-or-better placements |
| G4/r2 H column pairs | 15 determinants | All nonzero; magnitudes 1–4 |
| Optional G4/r4 moment H | choose(8,4)=70 determinants, each evaluated by 24 signed permutation products | All nonzero; absolute values 1–144 |
| Balanced multiplier-zero witness | One exact received/corrected-word calculation | s=(-1,-3); wrong accepted correction has zero residual |
| Shared-low-plane witness | One exact received/corrected-word calculation | s=(1,1); wrong all-zero correction has zero residual |
| R4/L2 supports vs shared-plane supports | Explicit lane sets for one group | R4/L2 pass pair-union rank; shared two-check lane fails correction |

Placement counts are exhaustive only for this small labeled-coordinate assignment problem, not physical trials, hardware fault rates or proof of native routing. The rank proof establishes the corresponding exact envelope; finite test counts check its arithmetic representation. The counts describe placements of logical coordinates, not the number of micro-operations or fault sites.

A compact reproduction of the r=2 placement check:

~~~javascript
function rank2(H, S) {
  if (!S.length) return 0;
  if (!S.some(j => H[0][j] || H[1][j])) return 0;
  for (let a=0; a<S.length; ++a)
    for (let b=a+1; b<S.length; ++b) {
      const i=S[a], j=S[b];
      if (H[0][i]*H[1][j]-H[1][i]*H[0][j] !== 0) return 2;
    }
  return 1;
}
function correctionCertificate(H, F) {
  for (let a=0; a<F.length; ++a)
    for (let b=a; b<F.length; ++b) {
      const S=[...new Set([...F[a], ...F[b]])];
      if (rank2(H,S) !== S.length) return false;
    }
  return true;
}
function enumerate(H) {
  const n=H[0].length;
  let correction=0, detection=0;
  for (let code=0; code<4**n; ++code) {
    let v=code;
    const F=Array.from({length:4},()=>[]);
    for (let j=0; j<n; ++j) { F[v%4].push(j); v=Math.floor(v/4); }
    correction += Number(correctionCertificate(H,F));
    detection += Number(F.every(S=>rank2(H,S)===S.length));
  }
  return {total:4**n, correction, detection};
}
// G4 -> {total:4096, correction:0, detection:1440}
enumerate([[1,1,1,1,-1,0],[1,2,3,4,0,-1]]);
// G2 -> {total:256, correction:24, detection:204}
enumerate([[1,1,-1,0],[1,2,0,-1]]);
~~~

No FP8 bit-pattern enumeration, quality trial, T sweep or physical fault injection was performed. The digit-plane bounds are hand-derived algebra checked by scalar integer arithmetic only.

## 11. Decision-relevant next work — PROPOSED, not approved

The highest-information next artifact is a **real instruction/ownership ledger for one complete G4 R4 execution**, beside a local G2 comparator. Before a large campaign, obtain for every check: stored format/scale, supported multiplier operand types, plane/chunk sequence, physical lane/accumulator/recombiner ownership, output width and source/destination movement. Compile F from the trace and check equation (2). Include all operations that can carry the selected MAC fault.

Use the already proposed EXP-20261011-02 exact deterministic witnesses and contained/leaked plane comparisons for subsequent daytime review. This report suggests a mathematical gate and FP operand-capability comparator; it does not add a queued job or authorize that experiment.

The result changes the design choice as follows:

- **G4 R4 has documented operand execution and singleton footprints at affordable charged movement:** retain two-check spatial correction as a candidate for later numerical validation.
- **Remote placement is unavailable but G2 native paths are documented:** compare local G2's increased checks/work/capacity; select only after cost evidence.
- **Only a four-lane local G4 placement is available:** universal r2 one-pass lane correction is not supported. Consider explicit detect/recovery, additional retained observations or a separately reviewed r4 candidate.
- **Wider-R execution shares hardware across two checks or same-group data:** reject that correction certificate regardless of passing sampled numerical fixtures.
- **FP operand decomposition is necessary:** include its full plane/chunk/combine cost. The native FP8 correction/T question remains deferred until the authorized numerical study.

The remaining research risk is concrete: a mathematically good code may consume redundancy, routing and precision that the target PIM cannot provide. The report resolves the structural criterion, while keeping physical feasibility and FP acceptance safety OPEN.

## 12. Read ledger and evidence boundaries

Required first phase: main's RESEARCH_CONTEXT.md, directory listing of 00_core and all three files found there, then CURRENT.md. Only after that phase, read CURRENT's explicit workflow, active, queue, experiment README, two synthesis and audit links. The experiment README's expressly authorized linked full synthesis was also read. No meeting is linked. No repository-wide scan was performed.

All files below were fetched from **main** during this pass. Files with unchanged blobs were reconciled with their previously read complete contents; the queue's new October 11 synthesis and both proposal bodies were read in full. The unlinked October 11 nightly report bodies were not fetched through the queue's links. Their findings enter this report only insofar as the authorized queue records them. External literature was read separately as identified in §3.

| Read file, permalink at observed source head | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/RESEARCH_CONTEXT.md) | 7df777ec77efa1fc7e958581a52be5166415d90b |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/00_core/CLAIMS_EVIDENCE.md) | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/00_core/OPEN_QUESTIONS.md) | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/00_core/ROADMAP.md) | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/CURRENT.md) | be901d91d4d5996f99a96d21bcd1f073d000be5b |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/AGENT_WORKFLOW.md) | 86c5bc87d58db1a2bc6a126fd1e437f909fe1b41 |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | e13238bfd0ad9bdee66ab3dc9f2171ca882583cb |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | 5a20848ea3391d35ee2a68120b32428d60564f4c |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/30_experiments/QUEUE.md) | 204c9d68923397e0a63c48390a14e7cef34d9077 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | 992d021ea4ba65873099c846c7b4903810307e68 |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | 7239785db0a0786115711972f49600c47bdc76cc |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | eb4c230325364014f813d012fd3c0688bd7b5013 |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/10_workspace/active/2026-10-08_repository_audit.md) | a4f24487719f43c6320b2c46e25f3fd82b5b8cc7 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/fafd8c1d92229a50dcf28b392348fac6fa4a7385/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94 |

**Evidence classification:** repository/user decisions are source-backed; this pass's rank/count/witness outputs are small analytical evidence for exactly stated models; lane-support bounds and digit constructions are new deductions; hardware mappings, certificate implementation and recovery paths are PROPOSED. Rates, physical feasibility, FP correction safety, quality and measured hardware overhead remain unresolved. Historical queue priorities do not override CURRENT's narrower scope.

Only this dated Explore report is authorized for this pass's repository write. RESEARCH_CONTEXT.md, 00_core, CURRENT.md, queue statuses and scheduler configuration are unchanged.
