# Explore — lane-shifted partial checks under one persistent global MAC fault

- **Date:** 2026-10-23, Asia/Seoul; heartbeat 2026-10-22T16:04:05.554Z.
- **Pass / status:** 01 Explore; source-backed facts, conditional deductions and **PROPOSED** architecture are distinguished below. No proposal is promoted to CONFIRMED.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main; read head e9a821020a45890778208ffd358a84de6f58fd1f. Exact input blobs are recorded in §10.
- **Performed:** scoped source/literature review, exact rank/dataflow analysis and isolated integer/support calculations. No repository engine, simulator run, native device/server/GPU access, FP8 codec, calibration or benchmark.
- **Write scope:** this report only. RESEARCH_CONTEXT, core, CURRENT, queue, completed artifacts and schedules are unchanged.

## 1. The single highest-priority question

> Can the same pre-encoded R=CW support pre-reduction checking that reduces checksum storage for a full GEMV with one persistent physical MAC lane, and what change in checksum placement is required?

CURRENT v0.8 now prioritizes **one fixed physical lane among all participating P=N/2 PUs**, including every data/checksum visit over W∈D^(M×K) and x length K. Whole-PU failure is not the current primary target. The additional handoff asks whether R can be reused at matching intermediate boundaries. This pass connects those two requests. [CURRENT](../CURRENT.md), [single-lane/full-GEMV handoff](../active/2026-10-22_single_lane_gemv_reuse.md), [intermediate-stage handoff](../active/2026-10-22_multistage_abft_checksum_reuse.md).

**Answer in the exact model:** merely exposing conventional SIMD partials does not remove the rank limit inside the damaged lane plane. However, a **new placement proposal** can remove part of the checksum-owner inflation: run each semantic checksum residue on a different physical lane from the data residue it checks, and decode before reducing. With P8/A16 this permits G8/r2 rather than the simple conventional G6/r2 construction. At M4096 the stored checksum-row count becomes 1,024 rather than1,366.

That is not the D=128 output-per-SIMD design, and not a native capability claim. It buys additional separated intermediate observations and changes operand/check scheduling. It may reduce R storage while making a simple synchronous schedule slower. Every shifted operand, widened limb, retained partial, comparison and final reduction must be accounted for.

The initial FP8/checksum correction/retry direction and one preselected metadata T remain unchanged. The exact integer model below supplies algebra and reference costs; it does not validate native FP8 rounding, correction, T or task quality. Those empirical tasks remain user-DEFERRED.

## 2. Facts and evidence boundaries

### 2.1 Current repository state

**Source-backed facts.** The latest handoff distinguishes physical lane count L from disjoint final-output support count D. In its HBM inner-product reference, all A=16 SIMD lanes of a PU contribute to each assigned output; a single bad lane can therefore affect that PU's many outputs. D=P describes those overlapping final supports, not a newly assumed whole-PU fault. A different output-per-SIMD mapping may give D=AP, subject to actual layout/commands and complete ownership.

For arbitrary error values within balanced output-contained data/check supports, the handoff gives conditional checksum-only totals ceil(M/(D−1)) for detection/known erasures, and 2ceil(M/(D−2)) for unknown correction. Required restricted H ranks, arithmetic and physical mapping are essential. Its calculator checks support-size arithmetic, not a native code, rank of a chosen large C, or FP protection.

The confirmed W/R raw sole-cell model remains separate: post-encoding bit damage persists until genuine repair; recurrence is the same cell/polarity after correct rewrite and renewed exposure. No simultaneous cell+MAC, selector/control, burst or RowHammer protection target is added. Shared x, scale/config/reference/metadata, retained state, ordinary addressing/control and the verifier keep explicit normal/protected boundaries. [Context v0.8](../../RESEARCH_CONTEXT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

The queue's new EXP-20261022-01 concerns a proposed destructive PuM schedule. It remains PROPOSED and does not supersede the later daytime global-lane priority or authorize execution. Its source/authority/freshness lessons remain relevant; no PuM command or experiment is run here. [Queue](../../30_experiments/QUEUE.md).

**Completed evidence remains limited.** The exact cell campaign reports 244,480 policy records, zero wrong publication/misrepair and 5,376 bounded-recurrence DUEs. The separate Stage0/K32 MAC pilot reports 10,710 initial executions/19,725 paired outcomes; six supported candidates report zero wrong publication/DUE/storage writes. Neither validates partial permutation or this mapping. Execution provenance includes dirty/untracked hashes beyond the base commit; no engine or source/binary rehash was rerun here. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

### 2.2 Relevant primary literature

At Samsung simulator revision 3703d1f19c8f027360cc33a3243eb271e3bb6898, preloadGemv/computeGemv tile weight/input bursts and accumulate GRF_B output bursts. The test's expectAccuracy applies fp16ReduceSum() to each GEMV burst before scalar comparison. This supports a lane-partial interpretation for that kernel and a later host-side test reduction; it is not a device timing or checker-integrity result. [PIMKernel.cpp](https://raw.githubusercontent.com/SAITPublic/PIMSimulator/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/PIMKernel.cpp), [KernelTestCases.h](https://raw.githubusercontent.com/SAITPublic/PIMSimulator/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/KernelTestCases.h).

AME-PIM describes a 16-lane FP16 substrate and an output-per-lane outer-product mapping that avoids horizontal reduction. Its operand-routing limits require an explicit two-instruction broadcast sequence in the reported MAC path; widening is unsupported in its FP16 datapath. These facts motivate charging packing, phases and precision rather than assuming a free permutation or wide checker. Its mapping is a separate comparator, not PIEC adoption or a reliability proof. [Venieri et al., arXiv2604.27808v1, §§2.1,3.1,3.2.1,3.2.5](https://arxiv.org/html/2604.27808v1).

Chen–Dongarra distinguish final checksum relations from intermediate invariants and prove a schedule-specific outer-product invariant. That is precedent for aligning progress, rather than evidence for unknown permanent MAC corruption or native FP correctness. [Algorithm-Based Fault Tolerance for Fail-Stop Failures, §§2.2–2.3, author PDF](https://www.cs.ucr.edu/~chen/papers/tpds2008.pdf).

The lifted rank argument and shifted-check construction below are **our deductions/proposal**, not results attributed to these sources. No novelty claim is made.

## 3. What unchanged partial checking can—and cannot—add

Consider one output group of G rows. Let C have rows1 and i=1,...,G, R=CW, and

$$
H=[C\mid-I_2].
$$



For A SIMD residues, define disjoint input sets S_a={k:k mod A=a}. More generally a completed chunk t supplies S_(a,t), and all data/check consumers must use that exact set. Define

$$
U_{i,a,t}=\sum_{k\in S_{a,t}}W_{ik}x_k,\qquad
Q_{j,a,t}=\sum_{k\in S_{a,t}}R_{jk}x_k.
$$



Then in healthy exact arithmetic,

$$
C U_{:,a,t}=Q_{:,a,t},\qquad
s_{a,t}=C\widehat U_{:,a,t}-\widehat Q_{:,a,t}.
$$



Stored R remains r×K, not A×r×K or T×A×r×K. Runtime expected partials, comparisons and progress are extra objects.

In the **unchanged conventional placement**, physical lane(p,a) produces every semantic a-partial for the data/check rows assigned to PU p. Stack partials plane-major:

$$
H_{\rm lift}=I_A\otimes H.
$$



A sole fixed bad(p,a) has errors in only that a-block. Candidate owners with the same a still require the original rank condition on H_(F_p union F_p'). The extra syndrome blocks do not increase rank inside that block:

$$
\operatorname{rank}\!\left((I_A\otimes H)_{\mathcal F_{p,a}\cup\mathcal F_{q,a}}\right)
=\operatorname{rank}\!\left(H_{F_p\cup F_q}\right).
$$

Full unknown-owner correction still requires that rank to equal the union's number of coordinates.

With one completed full-K partial per residue and a healthy exact final reduction,

$$
s_{\rm final}=\sum_b s_b=s_a.
$$



Thus **a-only separation has the same detection power in this specific one-fixed-lane model**. It can expose the residue index a when an error is detectable, but does not independently identify PU p or create missing equations. Preventing arbitrary cancellation between different bad residue lanes would concern a broader fault model, not this primary one.

Multiple K-chunk boundaries can expose cancellation between times even for the same lane. They improve when an error is observed, but cannot provide a worst-case count guarantee: a whole nullspace witness can occur inside one chunk. Likewise, global persistence does not ensure helpful alarms in other output groups—a product-zero fault can be masked by zero operands everywhere else.

### 3.1 An in-scope arithmetic proxy that remains invisible

Use conventional cyclic output assignment over P8, and one active k0∈S_a with x_k0=1. Rows1,9,17 belong to the same PU; give their W[:,k0] values(1,−2,1), with all other relevant weights zero. A **single persistent product-zero lane**(p0,a) makes all three partials zero. Other SIMD lanes remain healthy.

Both pre-encoded check coefficients at k0 are zero:

$$
1-2+1=0,\qquad 1-2(9)+17=0.
$$



Every partial syndrome and the final syndrome are zero, but intended data(1,−2,1) becomes(0,0,0). Checks are included in the faultable schedule; their zero contributions can remain masked. This is a reachable exact proxy within the selected single-lane analysis scope, not a measured gate defect catalogue or fault rate.

The example concerns an overlarge/global r2 group; it does not refute the handoff's G6/r2 construction with separate complete owners per group. It also does not depend on a faulty x, a second lane, whole-PU failure or a selector error.

## 4. A proposed escape: shift the physical checksum lanes

This is a changed **HBM partial/check mapping**, not an optimization proved for the unchanged kernel.

Use G=P data outputs per independent group, with data output i=p+1 assigned to PU p. Each retains the conventional K-residue computation across A SIMD lanes. Let A≥2 and choose a fixed-point-free permutation, for example

$$
\pi(a)=(a+1)\bmod A.
$$



Choose distinct checksum PUs p_P and p_Q. For semantic plane a the complete numerical owners are

$$
U_{p+1,a,t}\longrightarrow(p,a),\qquad
Q_{P,a,t}\longrightarrow(p_P,\pi(a)),\qquad
Q_{Q,a,t}\longrightarrow(p_Q,\pi(a)).
$$



The code in each semantic plane remains H=[C|-I2]. R values do not depend on a new code per SIMD lane: both expected partials still come from the original R[:,S_(a,t)] and x[S_(a,t)].

### 4.1 Both operands must move together

For k=Aq+a, a conventional data burst places W[:,k] and x_k in physical lane a. A checksum burst must instead place R[:,k] **and the same x_k** in physical lane π(a). Thus at physical lane b, checksum execution consumes the coefficient/input residue belonging to semantic a=π^(-1)(b).

The R coefficients can be stored once in this permuted packing at healthy preparation. Rotated x bursts must be formed/delivered for the check phase. Returned check values must be associated back with semantic a before comparison. Rotating R alone, or merely relabeling results, does not establish Q=C U. For example, sum coefficients(4,6), x=(2,3), A2 have true partials(8,18); rotating coefficients without x instead gives semantic partials(12,12), a healthy mismatch.

A reference schedule uses a data phase, retains its complete partials, then a check phase with rotated inputs. p_P/p_Q may be PUs that also produced data, so their old data accumulators must survive before reset/reuse. Whether existing GRF slots, bank storage or an external buffer can do this efficiently is OPEN. A global broadcast interface can force a separate phase; a cross-lane shuffle instruction is not assumed.

### 4.2 Conditional ownership proof

Fix the one bad physical lane(p,b) over every group, chunk, check phase and retry. In a group it can affect:

- Its one data coordinate in semantic plane b, if that PU holds a data row.
- If p=p_P, the P check in plane π^(-1)(b).
- If p=p_Q, the Q check in plane π^(-1)(b).

Because p_P≠p_Q, the last two cannot both occur for the same faulty lane. Because π has no fixed points, the possible data and check damage lie in **different semantic codewords**. All other SIMD lanes remain healthy.

Equivalently, for every exposed physical domain d and semantic plane a, the complete footprint must satisfy

$$
|\mathcal F_d^{g,t}\cap(\{a\}\times\{1,\ldots,G+2\})|\le1.
$$

Hence every semantic plane has at most one erroneous augmented coordinate. The standard exact H columns are(1,i),(-1,0),(0,-1); each is nonzero and every pair is independent. Two checks can therefore identify and correct the changed value **within each plane before reduction**.

This proof permits arbitrary values on the damaged lane's declared outputs, not only product-zero. It includes faultable checks, repeated K accumulation, all output groups, and masked faults. A single physical defect can damage two planes in a group; it is not being redrawn or assumed to heal between phases.

For the full job, the observation operator is the direct sum

$$
\mathcal H=\operatorname{diag}_{g,t,a}(H_g).
$$

One fixed physical lane has at most one coordinate in each block; two alternative physical-lane histories have at most two in each block. Pairwise column independence in every block therefore gives the required full union rank over the entire GEMV. Repetition over groups/chunks is explicitly included, with no independence assumption about successive error values and no resetting of the defect.

The exact decoder uses:
- s=(0,0): no numerical value error under the singleton-per-plane premise.
- s0≠0,s1=0: P-only error e_P=−s0.
- s0=0,s1≠0: Q-only error e_Q=−s1.
- Otherwise s1/s0 must be an exact integer i in[1,G], giving data error e_i=s0.
- Invalid/incomplete/unsupported evidence →bounded DUE or a separately qualified independent route.

Retain the original received partial tuple. A passing post-correction syndrome is a consistency check, not proof of the physical-owner premise. If nonzero decoded coordinates imply incompatible physical owners across planes/groups, the one-lane model is not supported by that record; do not force a diagnosis.

Both check PUs may vary by group while remaining distinct, e.g. p_P(g)=g mod P and p_Q(g)=(g+1) mod P. The same proof holds with the current mapping. This balances logical jobs without claiming the native scheduler can overlap them. No extra hash/identity-guard architecture or arbitrary control-fault target is introduced.

### 4.3 What the construction does not achieve

It yields

$$
J_{\rm shift}=\lceil M/P\rceil,\qquad
r_{\rm total,shift}=2J_{\rm shift}.
$$



It does **not** make G=AP−2 available in this conventional data layout. If two possible PUs each own multiple data rows in the same semantic a-plane, the data-only pair-union rank still requires enough equations for those rows. Roughly r≥2G/P remains for the unrestricted envelope. Rotation removes the extra burden of data and checks sharing the same partial-plane owner; it does not distribute one PU's many data rows across AP final-output owners.

The source handoff's final-only bound is not contradicted. The observation changed from two reduced scalars to2A separately retained syndrome scalars per group, with a different check-producer map. After reduction the faulty physical lane can again have a two-coordinate data/check footprint. Discarding partials before decoding loses the construction's guarantee.

Changing the group size from6 to8 changes C and its initially encoded R. The compared configurations each require correctly prepared R for their own groups. This is **no runtime re-encoding or A/T-fold R replication**, not a claim that an old G6 reference can be reused as an unencoded G8 reference.

## 5. A reached failure if reduction happens before decoding

Use P=G8,A16, p_P=0,p_Q=1 and π(a)=a+1 mod16. Choose bad physical lane(0,1), so its data damage is in semantic plane1 and its P-check damage in plane0. Let x_1=x_0=1 and every other x be0. Set:

$$
W_{1,1}=-2,\quad W_{2,1}=2,\quad W_{2,0}=-1,
$$



with all other W zero. Sources and x are healthy. A **persistent product-zero fault on that one lane** acts during both data and check work.

| Semantic plane | Pristine data ; checks(P,Q) | Received data ; checks | Syndrome | Correct per-plane action |
|---|---|---|---|---|
| 1 | (−2,2,0,...) ; (0,2) | (0,2,0,...) ; (0,2) | (2,2) | Restore data1 to−2 |
| 0 | (0,−1,0,...) ; (−1,−2) | (0,−1,0,...) ; (0,−2) | (−1,0) | Restore P to−1 |

Healthy reduction of the **corrected** planes gives y=(−2,1,0,...), z=(−1,0).

If the implementation reduces the received planes first, it instead obtains y=(0,1,0,...), z=(0,0), with s=(1,2). A final single-error decoder deletes healthy y2 and returns the wrong all-zero codeword, which passes both checks. The changed mapping is safe only with its full observation/decoding order.

Likewise, placing both checks on the same PU with the **same** π can put both in one damaged plane. Healthy data e_j and both received checks0 then give s=(1,j), falsely suggesting the healthy data should be erased. That placement is ineligible for this construction. Other permutations/packing would need their own owner proof.

This witness uses one persistent MAC computation proxy, pristine source storage and normal control. It does not add a whole-PU fault or mixed cell+MAC episode.

## 6. A concrete numerical-boundary schedule using the same R

The analytical implementation uses **disjoint K chunks**, not cumulative prefixes. Let t partition K into disjoint completed intervals; S_(a,t) is that chunk's residue-a subset. One full-K boundary is T=1. More frequent boundaries use the same stored R slices and the same code.

1. **Prepare and audit sources.** Encode each group's R from the healthy original W; retain protected references/input/profile/current mapping. Preserve the existing conservative full raw source observation/repair contract. No numerical syndrome grants a W/R write.
2. **Data phase for chunk t.** Reset ordinary accumulator state, compute all P data rows' A partials with the same physical lane identity throughout. Reset does not heal the bad lane. Retain actual returned partials before any check-phase overwrite.
3. **Shifted check phase.** Deliver both permuted R and x residues, run P/Q on distinct PUs, retain their A returns, and restore their semantic-plane association.
4. **Independent observation and decode.** Verify each complete matching plane after readout/transfer. Correct only with the established singleton-per-plane, representation/range and independent-checker conditions; otherwise DUE/qualified independent replay. Never use injected owner labels or expected gold outputs as runtime authority.
5. **Trusted exact combine.** Sum corrected disjoint chunks/planes in a normal/protected wide verifier accumulator. Do not sum cumulative prefixes as independent contributions. The host combine is an explicit boundary with storage, arithmetic and movement cost.
6. **Final publication.** Hold the epoch tentative through source and numerical gates. A raw source repair invalidates all retained affected consumers and stale operands, followed by genuine repair/readback, fresh replacement work and full final validation within the existing bounded budget.

Every widened checksum limb, partial accumulator and carry/combine dependency must preserve the per-plane physical ownership premise. A sufficient implementation keeps all limbs of a semantic check partial on its assigned shifted lane and assembles them in the normal verifier. A parallel widening strategy that creates additional data/check dependencies needs a fresh support proof.

Partial checking alone does not certify a later faulty reduction. For example, a persistent accumulator-LSB-stuck0 lane can produce its own correct 0 partial, then corrupt a later 0+1 merge if that merge is routed back through it. The specified simulator test reduces in host code; a deployment must establish that route's integrity or protect a later merge separately. A final r2 check sharing an unqualified merger is not a universal substitute.

### 6.1 K changes work, ranges and opportunities, not owner identity

For a lane's n-term partial, n is the number of k values in S_(a,t), not the full K. Conservative signed widths for source b_R and x width b_x are

$$
b_{\rm partial}=b_R+b_x+\lceil\log_2\max(1,n)\rceil;
$$



trusted final accumulation must cover full K and all candidate/correction arithmetic.

For an exact signed-W8/X8 reference at G8, clean P coefficients need 11 bits and Q14 bits, each byte-rounded to16. At K4096,A16,T1, each lane has256 terms. Full physical R16/X8 source corners need 32-bit partial capacity and 36-bit full reduction capacity by the conservative formula. Clean weighted-Q full output can reach 2,415,919,104, already outside signed INT32. Four-byte coefficient storage or partial readout therefore does not establish a safe four-byte final/check accumulator.

The analytical verifier uses checked wide integers/BigInt. Native FP16 has different representation, rounding and widening constraints. The exact proof is not transplanted to FP8/FP16 by naming a dtype or enlarging T. Any future stage-specific residual scales/profile must use the user's one preselected acceptance criterion, without runtime statistics or mandatory dual thresholds; empirical calibration remains deferred.

## 7. Full-GEMV storage, work and scheduling costs

Use N16,P8,A16,M4096,K4096 for the handoff's illustrative HBM case. Counts assume the stated complete owner mappings and exact code conditions. Scalar coefficient-product counts are **logical useful work**, not native MAC instruction/cycle counts; padding, widened-check execution and movement are additional.

| Mapping / observation | G | Groups J | Stored R rows | Useful coefficient terms | Returned scalars for one boundary set |
|---|---:|---:|---:|---:|---:|
| LP6 complete-output-lane candidate, final check | 30 | 137 | 274 | 4,370K | 4,370 |
| HBM conventional inner product, final only | 6 | 683 | 1,366 | 5,462K | 5,462 |
| Same conventional HBM mapping, partial checks | 6 | 683 | 1,366 | 5,462K | 87,392 |
| Proposed HBM shifted-check partials | 8 | 512 | 1,024 | 5,120K | 81,920 |
| HBM output-per-SIMD candidate, final check | 126 | 33 | 66 | 4,162K | 4,162 |

The first and last rows are source-handoff comparators with different physical dataflows; this table does not rank devices or establish native commands. The last row requires a complete output per SIMD lane, rather than K-sliced data partials. Intermediate readout alone cannot obtain its66-row result.

For the two HBM inner-product placements:
- R rows fall 1,366→1,024, a 25.0366% reduction.
- Useful work falls 22,372,352→20,971,520 coefficient terms, only 6.2614%.
- Data partials remain A*M=65,536 scalars; check partials fall 21,856→16,384.
- Full R coefficient count is r_total*K, not A*r_total*K. M and group count set stored rows; K scales absolute storage/work.
- At one boundary, the shifted path returns A*(M+r_total)=81,920 scalars. Relative to a **final-only** conventional 5462-scalar return, this is about 15 times as many scalars, rather than a readout saving.

### 7.1 Bytes, state and K checkpoints

Two separate exact storage examples make the precision dependency explicit:

- With a declared 32-bit allocation for every R coefficient, K4096 needs 21.34375MiB of R for the conventional placement versus 16MiB shifted. W8 alone is16MiB. This is coefficient-capacity arithmetic, not native FP32 execution.
- For this exact signed-W8 example, both G6 and G8 can use P16/Q16 coefficients. Byte-packed R then needs 10.671875MiB versus 8MiB. Protection, packing/padding and audits remain extra. A raw high-bit R16 exposure still needs the wider partial/final accumulators in §6.

Assuming 32-bit partial containers for that R16/X8 partial reference, shifted readout is 320KiB per complete boundary set: 256KiB data plus 64KiB checks. For T disjoint K chunks this is 320KiB*T—1.25MiB at T4 and 5MiB at T16. These are logical transfer payloads; actual native burst/packing/format overhead remains OPEN. If R32 physical source corners are covered, the conservative partial/full widths become 48/52 bits, so four-byte return/state assumptions must be revisited.

For a streamed active G8 group, A(G+2)=160 partial scalars occupy 640B at that32-bit partial format, of which Ar=32 scalars/128B are check partials. Protected wide running sums, original received tuples, correction candidates and input/mapping state are additional. Returning/storing every group's intermediate at once is not required, but final outputs remain tentative through the epoch gates.

A rotated x image can be prepared once for the shared input vector, costing K*b_x payload if fully retained, or formed in temporary bursts. It is not automatically J copies in storage, and not automatically one free transport: actual register reuse, reloads, check phases and native packing decide traffic. R itself is stored once per selected group reference, in the declared permuted packing.

Verifier work still includes roughly T*A*r*M coefficient-term evaluations for C*U, plus T*A*r*J comparisons/decoding. With A16,r2,M4096, the first term is 131,072*T; ones/indices may simplify operations but do not remove readout/independence. More frequent checking buys earlier observations at these costs. It does not multiply the number of simultaneously faulty physical lanes or the final error support by K.

### 7.2 Fewer checks can still mean a slower schedule

Fixed p_P/p_Q each perform 512 data jobs plus 512 check jobs; the other PUs perform 512 data jobs. The conventional G6 construction can run approximately 683 coordinate jobs per PU with one coordinate per PU in each group. The shifted candidate's fixed check PUs are therefore bottlenecks.

A simple global data phase followed by a global check phase takes 2*512=1024 phase-row slots, versus 683 for the simple conventional placement, if all row jobs took the same time. This 1.4993 ratio is a **scheduling model**, not native latency. Check widening and phase/barrier/readout costs may change it substantially.

Let τ_d be a data-row time, τ_c the slower check-row time, and δ the extra shift/retention/synchronization cost per shifted group in a hypothetical synchronous implementation. Compare

$$
L_{\rm conventional}\approx683\max(\tau_d,\tau_c),\qquad
L_{\rm shift}\approx512(\tau_d+\tau_c+\delta).
$$



When τ_c≥τ_d, the shifted schedule wins this model only if

$$
\tau_c>{512\over171}(\tau_d+\delta)
\approx2.9942(\tau_d+\delta).
$$



This identifies a decision variable; it does not supply its physical value.

Rotating distinct check PUs by group balances total logical jobs: each PU can have 512 data and 128 check jobs, 640 total versus approximately 683 conventional jobs. That is a work-balance opportunity/lower-bound argument. Achieving it needs actual overlap/dispatch and sufficient retained state; lock-step all-bank execution may still impose the two global phases. No pipeline throughput is inferred from dividing jobs by P.

### 7.3 Carry-forward G comparison for r2

“Eligible” here means the simple conditional complete-owner construction is available under its mapping assumptions; native feasibility and numerical FP safety remain OPEN. “No” means this r2 construction does not guarantee arbitrary within-support unknown correction, not that every restricted physical mode is impossible.

| G | LP6 output-contained D32 | Conventional HBM partials P8 | Shifted HBM partials P8 | Output-per-SIMD D128 candidate |
|---:|---|---|---|---|
| 4 | Eligible | Eligible | Eligible | Eligible |
| 8 | Eligible | No: check-owner reuse | Eligible | Eligible |
| 16 | Eligible | No | No: multiple data rows per PU/plane | Eligible |
| 32 | No: check-owner reuse | No | No | Eligible |
| 64 | No | No | No | Eligible |
| 128 | No | No | No | No: check-owner reuse |
| 256 | No | No | No | No |

The simple capacities are respectively G≤30, G≤6, G≤8 and G≤126. Larger groups require more equations, a different complete mapping or genuine additional information. G4 is not selected as a cheap practical design; the new construction is also not selected. All storage/precision/transport/recovery costs and actual accessible OD-ECC capacity remain unresolved.

## 8. Conditions, risks and bounded recovery

| Condition / unresolved issue | Consequence |
|---|---|
| Exactly one permanent physical MAC lane across all groups, chunks and checks | The proposed per-plane support proof applies; no redraw/healing, whole-PU fault or mixed cell+MAC claim |
| One data output per PU per group; shifted checks on distinct PUs with a fixed-point-free lane map | Core construction. Same-lane check reuse or multiple data rows per PU/plane invalidates r2 unknown correction |
| Matching R/input residues, progress, scale and semantic readout association | Required mathematical invariant. A label or a final z value cannot replace the actual matching q_(a,t) |
| Complete widened check/partial/merge ownership | Every limb and reconstruction must preserve the support proof. Ordinary wide arithmetic and native routing remain OPEN |
| Data partials survive check-phase resets/overwrites | Required retained-state interface. Actual GRF/bank/external buffering, packing and synchronization are OPEN |
| Independent verifier and normal/protected final reduction/publication | Required boundary, with explicit cost. Passing an earlier partial check does not certify a later shared faulty merger |
| Correct original W/R, x and metadata | Existing boundary. A raw source cell can be masked numerically; output repair does not restore source storage |
| Exact code and checked widths | Mathematical reference only. Native FP8/FP16 residual/rounding/correction and one static-T profile remain deferred/OPEN |
| Raw observation, repair/readback, freshness and recurrence budget | Keep the conservative existing contract; no scan removal, second write or numerical-alarm storage warrant |
| Native speed, energy, area, command support and reusable redundancy | OPEN. No benefit follows from scalar row count alone |

For a supported numerical MAC-only record, correct the returned partials in the normal verifier buffer; no W/R write is authorized. Continued use of the persistent bad lane remains within the proven per-plane envelope, but does not physically repair it. An unsupported observation, failed independence/freshness or unimplemented required route ends bounded DUE rather than inventing recovery.

If a separate raw source fault is qualified, invalidate every retained dependent result and operand, repair/readback with neighbor preservation, and replace affected results from fresh matching sources. R participates numerically here, so its repair invalidates the corresponding check consumers too. Preserve full final validation and the existing bounded one-write/one-patch accounting, including PRE repair; same-cell recurrence cannot reset the budget. Do not diagnose/deconfigure a physical MAC lane solely from a source-cell syndrome.

A changed numerical schedule does not make an unchanged FP profile safe. The user's one generous preselected metadata T and checksum correction/retry stay in force; no runtime statistics, representative replacement or compulsory second tolerance is introduced. PuM operation-level questions remain continuing work, but the HBM lane/residue construction is not automatically a MAJ/NOT bitline implementation.

**Decision of this Explore pass:** unchanged same-R partial observation gives no universal within-plane rank saving. A specifically shifted checksum-producer map can reduce the storage penalty of faultable checks while preserving one bad coordinate per observed plane. It does so by changing the information and scheduling available before reduction. Its useful next gate is native operand/retention/ownership feasibility and total cost, not another abstract global-r2 success claim.

**Single next review item—PROPOSED, no execution:** specify one G8/A16 check-phase packing/capture/return graph, with distinct check PUs, joint R/x permutation, widened-limb ownership, data retention, independent verification and trusted reduction. Compare it to the unchanged G6 placement and the separate output-per-SIMD mapping at equal publication/source obligations. Record unavailable interfaces as UNAVAILABLE/OPEN; do not manufacture partial readout, protected arithmetic or overlap. No new EXP ID, queue approval, server/native job or deferred FP/T/quality run is created.

## 9. Actual checks, source coverage and limits

Only isolated JavaScript support/rank identities and dimension arithmetic ran. For P8/A16 the calculation constructed 128 physical-domain supports and checked 8,256 pair unions including self, using exact per-plane one/two-column determinants. The shifted map passed that declared rank check; deliberately unrotated/shared-check maps failed. This is a finite structural sanity receipt supporting the general proof, not 128 physical fault trials or an injection campaign.

The literal product-zero example in §5 was recomputed plane by plane: syndromes(2,2) and(−1,0), correct restored tuple(−2,1,0,...;−1,0), and the unsafe reduce-first tuple's syndrome(1,2), wrong all-zero repair and zero post-syndrome. The global invisible(1,−2,1) moment identity and the M/K/storage/traffic formulas were also checked. Independent mathematical/architecture reviews verified the construction and its phase/width caveats. No source calculator or simulator was executed.

The required context, every file in the three-entry core directory and CURRENT were fetched/read first. The new October22 priority notes and their explicitly linked arithmetic Python/CSV were read next. Remaining reads were CURRENT-linked handoffs/queue/references and its explicitly delegated completed analyses/provenance. Older unchanged inputs were reconciled with previously read blob identities; the queue's current EXP22 proposal and current status/readiness portions were reviewed without opening the linked unrequested October22 report bodies. No whole-repository scan or source-engine sweep was used.

The current queue and dated October21 status review are different snapshots. This pass does not reinterpret that historical 53-report inventory as today's full count, claim complete current-night predecessor coverage for an Explore pass, retroactively fix October20's PARTIAL chronology, or infer scheduler activation. The broad PuM proposal remains a proposal; the latest daytime single-lane direction governs this report.

## 10. Exact source ledger

All source-repository fetches used main; the read head is recorded above. The complete 00_core inventory contained only the three listed files. Calculator/CSV and completed provenance are explicitly delegated by CURRENT's linked notes/READMEs. External primary references are linked near their claims. Only this report is added on main after head/path preflight and exact readback verification.

| Source | Main Git blob |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `79f926aaae31be691022e9362921df1bd0ceb633` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `d2d0df3c55fd157319e4077a09a18f5a6c3c4fef` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `79a6bbaeaa66b7ac23f359ceff3992826ca67351` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `67393849cd80a6bfabe4a236da8ced7a77661a73` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `d86b58a8883b12bde9db1c0433884f091eba790c` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse.md](../../10_workspace/active/2026-10-22_single_lane_gemv_reuse.md) | `f243951f46fc3e5c1086c38c64171e80a7d6be5c` |
| [10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md](../../10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md) | `01e7b48026b26195fd7e475be78742367e6220a6` |
| [10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md](../../10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md) | `0242cab5d7eefde128060961e0256f57f00d626b` |
| [10_workspace/active/2026-10-21_nightly_progress_review.md](../../10_workspace/active/2026-10-21_nightly_progress_review.md) | `90bd9d1919bb54cd0a72b7c84328ca050d5b85f9` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [10_workspace/nightly/2026-10-21_04_summary_query_capture_closure.md](../../10_workspace/nightly/2026-10-21_04_summary_query_capture_closure.md) | `af74bc3d8c48969f2771ae06fbd4b309fbf5e661` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](../../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](../../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](../../10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](../../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](../../10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [10_workspace/active/2026-10-08_repository_audit.md](../../10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse/calculate_bounds.py](../../10_workspace/active/2026-10-22_single_lane_gemv_reuse/calculate_bounds.py) | `9bf79e9e7f343d26663ba6868d84a85f0cd2b6b8` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse/bounds_N16.csv](../../10_workspace/active/2026-10-22_single_lane_gemv_reuse/bounds_N16.csv) | `0a71b27e079553dddf265ae9951ee45a6c6fdd83` |
