# Explore — the complete column footprint of a PuM GEMV tile

- **Date:** 2026-10-22, Asia/Seoul; heartbeat 2026-10-21T15:55:18.398Z.
- **Pass / status:** 01 Explore; conditional deductions and **PROPOSED** analytical architecture. No promotion to CONFIRMED.
- **Source of truth:** SeomgimJeong/PIMABFT_GPT / main, read head 071de834f44b6e1cb662b1eee42deb6ac9041e5e; exact source blobs in §11.
- **Work performed:** scoped repository review, primary-literature research, operation/mapping and exact-code analysis, isolated scalar arithmetic. No repository engine, simulator campaign, native codec, server/device/GPU access, T/quality calibration or benchmark.
- **Write scope:** this report only; context, core, CURRENT, queue, completed evidence and schedules are unchanged.

## 1. The single highest-priority unresolved question

> Can a concrete PuM GEMV mapping keep one physical column execution fault within one final augmented data/checksum coordinate through staging, carry, accumulation, movement and recovery, so that two exact checks can safely correct it—and what does that containment cost?

This follows the **new October21 user handoff**, rather than continuing to optimize an abstract raw audit as the entire research task. CURRENT now asks for each PuM operation's site, persistence, complete final-coordinate footprint, eligible action and total cost. The larger-G task remains G={4,8,16,32,64,128,256}. Audit authority and capture coverage remain components and conservative comparators. [CURRENT](../CURRENT.md), [PuM/erasure handoff](../active/2026-10-21_pum_operations_erasure_abft_handoff.md), [progress review](../active/2026-10-21_nightly_progress_review.md), [G/cost priority](../active/2026-10-13_group_size_guarantees_and_cost.md).

**Main deduction:** a vertical, complete-dot-per-column mapping can preserve a singleton final-coordinate footprint even when a confined fault damages many internal bits. The necessary unit is the **entire augmented coordinate**, including each check, for the lifetime of one codeword. Giving each data output a distinct column is insufficient if checks, partial combiners or later movement reuse a faulty owner across coordinates.

**Main limitation:** logical column-local dependence is not evidence of physical isolation. Full SIMDRAM supports the relevant vertical arithmetic but does not supply a universal fault-containment proof; PuDGhost supplies experimental reasons to challenge that isolation. Hence two-check correction is conditional here, not a native PuM protection guarantee or an architecture selection.

The reference tile below intentionally uses exact signed integers to expose the mapping and code conditions. It does not replace the initial FP8 direction, checksum correction/retry or one generous preselected metadata T. FP8 numerical correction, scales, empirical T and task quality remain user-DEFERRED. No new queue item or execution approval is created.

## 2. What the sources actually establish

### 2.1 Repository facts and boundaries

The confirmed initial storage model is one raw W/R bit after correct encoding, persisting until genuine repair; recurrence is the same cell/polarity after correct rewrite and renewed exposure. MAC computation faults are a separate included goal; the complete native catalogue remains OPEN. Shared x, scale/config/reference/metadata, verifier, retained state and normal control/addressing retain explicit healthy/separately protected boundaries. RowHammer, arbitrary selector/control, burst/multiple-cell and simultaneous cell+MAC are not added primary targets. [Context v0.7](../../RESEARCH_CONTEXT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

The October21 request adds **analysis** of PuM primitive risks. It does not automatically classify every scratch/carry/sense-amplifier fault as a CONFIRMED guaranteed fault. This report uses four labels:

- **IN-SCOPE STORAGE:** the declared W/R sole bit.
- **PROPOSED PuM EXTENSION:** a local copy, initialization, MAJ/NOT, carry or arithmetic-column fault envelope, to analyze before adopting a catalogue.
- **HEALTHY/PROTECTED BOUNDARY:** x, ordinary sequencing, mapping, retained state and the independent verifier unless specifically varied in a boundary analysis.
- **EXCLUDED / UNESTABLISHED:** broader faults or physical effects without a chosen protection claim. Literature observations are not silently added to the experiment scope.

Existing DONE evidence is unchanged: the exact-integer cell campaign has 244,480 primary policy records, zero reported wrong publication/misrepair and 5,376 recurrence DUE records. Separate Stage0/K32 MAC evidence has 10,710 initial executions and 19,725 paired outcomes, with six supported candidates reporting zero wrong publication/DUE/storage writes. These do not validate the tile below. Execution provenance includes a base commit plus dirty/untracked source hashes; the base alone is not a complete executed tree. [Completed campaign](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

EXP-20261014/17/18/19/21 remain PROPOSED; EXP19's R0 is a static raw-repair readiness slice, and EXP21 concerns later-query capture/geometry. Neither is a PuM primitive implementation or execution permission for this tile. October20's original staged review stays PARTIAL; later file presence does not retroactively complete it. [Queue](../../30_experiments/QUEUE.md), [latest synthesis](2026-10-21_04_summary_query_capture_closure.md).

### 2.2 Primary literature: facts, with the inference kept separate

**SIMDRAM, full ASPLOS2021 paper, arXiv v1 2021-05-26.** Its vertical layout places an operand's bits in one column; carry can persist in a compute row between bit steps. Section 5.6 explicitly excludes cross-bitline shuffling/reduction without added circuitry and limits the current design to integer/fixed-point operations. Thus a column-local k-accumulator is a plausible analytical mapping; an implicit cross-column dot reduction or native FP8 engine is not established. [Full paper, §§1,4.2.3,5.6](https://arxiv.org/html/2105.12839v1). The handoff's 2012.11890 link is the extended abstract; the detailed claims here use the full paper.

**Ambit / In-DRAM Bulk Bitwise Execution Engine, v3 2020-04-05.** Triple-row majority overwrites its three source cells; its implementation copies operands into designated scratch rows and copies the result out. NOT uses the complementary sense-amplifier path and a dual-contact cell. This motivates explicit original preservation, scratch lifetimes and restart state in our proposal. It does not establish target LPDDR6 command support. [§§3.1.1–3.1.3,3.2](https://arxiv.org/html/1905.09822v3).

**Count2Multiply, HPCA2026 author paper.** Section VII uses row ECC and an XOR-compatible check construction around Boolean intermediates, then specifies restart points. It assumes an ECC/error-reporting interface. SectionVII-B/Fig.11 explicitly admits an undetected single, data-dependent intermediate error and faults spanning the checking computations. We use this as a comparator for primitive-specific coverage and restart analysis, not an unconditional ECC wrapper or a source of PIEC failure rates. [§VII, PDF pp9–10](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf).

**PuDGhost, full ISCA2026 paper, arXiv2606.19119.** The full PDF was available in this pass, extending the handoff's talk/abstract review. Sections 5–6 and 8.1 report dependence on non-activated rows and concurrently computing columns in tested DDR4 devices, contrary to unconditional column isolation. Its electrical explanation in §7 is hypothetical. No target-LPDDR6 rate or universal interference radius follows. [Full paper](https://arxiv.org/pdf/2606.19119).

**Our proposal:** a complete-column output mapping plus a fault-to-final-coordinate invariant. None of these papers proves that this particular GEMV/check/repair composition satisfies it.

## 3. A small, explicit analytical tile

Use G=4,K=2 to expose every boundary; scale G analytically to the required seven values. The pristine logical coefficients are signed W8, x is signed X4 in [-8,7]. Let i=1,...,G and

$$
a_{i,k}=W_{i,k},\qquad
a_{P,k}=\sum_i W_{i,k},\qquad
a_{Q,k}=\sum_i iW_{i,k}.
$$


These check coefficients are computed from the healthy original before any exposure. Define

$$
v_j=\sum_{k=0}^{K-1}a_{j,k}x_k,\qquad
v=(y_1,\ldots,y_G,z_P,z_Q).
$$


Each coordinate j has a distinct vertical column c(j) in this reference tile. All k operands for that coordinate occupy different bit-plane rows above the **same** column. The k dimension is accumulated serially there. It is not distributed over columns and then reduced through an unspecified horizontal fabric.

### 3.1 Chosen resident representation and row roles

The compact W8/P16/Q16-or24 payload is a **comparison**, not the assumed physical footprint of the proposed tile. The concrete uniform tile uses a separately prepared, immutable B-bit two's-complement coefficient image in vertical rows:

- B=16 through G16; B=24 from G32, matching the largest byte-rounded physical check width in the existing exact reference.
- Every logical W, P and Q coefficient is sign-extended to B **at healthy initial preparation**. All B stored bits of every coefficient, including extension bits, belong to the declared protected image. This is a PROPOSED widened representation, not unchanged W8 physical storage or DONE evidence.
- Source rows S[k,t], t=0,...,B−1, store bit t of all G+2 coefficients for k. They are read-only during numerical work. All destructive operations use copies.
- A working coefficient window uses B rows. Accumulator ACC, term TERM and ping-pong NEXT each use A rows. Four staged x-bit rows serve the current k. Carry and gate temporaries use designated compute rows; their actual row-equivalent allocation is q, still OPEN.
- Constants0/1 and all masks/configuration are normal/protected boundaries. A preserved x checkpoint exists outside destructive work. ACC is retained until a complete augmented tuple reaches the normal verifier buffer.

Preparing this uniform image and its original raw reference is charged. We do **not** automatically retain an additional compact copy or a free runtime pristine host oracle. If compact W8/P16/Q24 is kept instead, mixed sign extension needs actual per-class masks or preformatted staging: one row COPY cannot choose W bit7, P bit15 and Q bit23 independently for different columns. That alternative needs its own allocation/operation ledger.

For K2, the immutable coefficient image uses 2B rows. The declared working allocation is B+3A+4+q rows plus two constant rows, before separate result copies, input checkpoint/protection, controller state, allocator padding and physical spare columns. These are allocation terms, not a compiled command trace. A physical row may contain many more columns than the G+2 useful ones; row-wide operations still touch that physical width.

### 3.2 Exact signed arithmetic with local carry

Write

$$
x_k=x_{k,0}+2x_{k,1}+4x_{k,2}-8x_{k,3}.
$$


For each k, form four masked, shifted sign-extended coefficient terms. Add the first three into ACC and subtract the sign term using two's-complement inversion and carry-in1. Bit shifts change vertical bit-row association or use charged row copies; they do not move a word into its neighbor's column.

An explicit full-adder Boolean graph is

$$
c'=\operatorname{MAJ}(a,b,c),\quad
t=\operatorname{MAJ}(a,b,\neg c),\quad
s=\operatorname{MAJ}(\neg c',t,c).
$$


The carry c' proceeds to the next bit row **in the same column**. This has three logical MAJs and two NOTs per bit before optimization. Destructive inputs must survive until both branches have used them; preserved copies and restoration are required. The graph's gate count is not a DRAM command count.

The sign term uses carry-in1 of its existing subtraction ripple for the two’s-complement +1; no separate increment is assumed. The unoptimized fixed four-term schedule has 4K A-bit ripple additions/subtractions,4K B-bit masks and K A-bit sign-term inversions. Its literal Boolean-node ledger is

$$
N_{\rm MAJ}=4K(B+3A),\qquad N_{\rm NOT}=9KA.
$$


At K2 this is 632/378 MAJ/NOT nodes for B16,A21, and 888/522 for B24,A29. Each row-vector node operates the useful columns in parallel; multiplying these numbers by G+2 counts logical bit-lane work, not serial row commands. These counts exclude every preservation copy, scratch initialization, sign-extension placement, row-index/microprogram overhead and readout. No optimality or native timing claim is made.

### 3.3 Widths are part of the protection contract

For pristine W8 let T_G=G(G+1)/2:

$$
b_P=8+\log_2 G,\qquad
b_Q=1+\lceil\log_2(128T_G)\rceil.
$$


The signed Q-coefficient range is[-128T_G,127T_G]. With signed X4 and K2, clean Q outputs lie in[-2032T_G,2048T_G], so a tight clean accumulator width is

$$
A_{\rm clean}=1+\lceil\log_2(2048T_G+1)\rceil.
$$


It is insufficient to choose only that clean width while claiming all stored high-bit cell exposures. For the chosen B-bit source, use the conservative full-input/partial-safe width

$$
A=B+4+\lceil\log_2 K\rceil,
$$


giving21 or29 bits at K2. All source high bits are decoded before arithmetic. The independent verifier uses checked exact wide arithmetic/BigInt in this analytical model, including weighted reductions and diagnosis; native width/cost remains OPEN. Arbitrary faulted intermediate output is interpreted as one A-bit signed word, not an unbounded number or an undefined overflow.

## 4. Operation → site → final footprint → justified action

The table is the complete logical path of this reference tile. “One j” means one **augmented value**, not one raw bit and not necessarily one physical fault in the target device. Copy/MAJ/carry risks are proposed PuM extensions unless the row explicitly concerns the declared source W/R bit.

| Operation and state | Site / duration being analyzed | Complete final footprint under the stated mapping | Evidence and supported action | Cost / boundary |
|---|---|---|---|---|
| Healthy encode and resident S[k,t] | IN-SCOPE STORAGE: one W or R bit persists after encoding; recurrence only after genuine repair | W source at c(i) affects y_i; P/Q source affects only its corresponding z. Across retained invocations, every consumer of that source coordinate is affected | Numerical syndrome may permit output correction; x=0 or masking can hide storage damage. Independent complete raw authority is still required for storage repair | Uniform source allocation and fresh raw PRE/POST observations. Never recompute original R from dirty W |
| Source capture, copy and current coefficient window | PROPOSED local copy/staging result error; transient or confined-column persistent reuse | One j only if source and every destination remain associated with j. A captured dirty value can survive after source repair | Preserve source; invalidate old window/results after a qualified write; rebuild from actual fresh operands | B-bit window, original-preserving copies and actual read/copy units. Source/output IDs alone do not prove freshness |
| x-bit rows, constants, ACC/carry initialization | Local bad constant/uncleared bit is a proposed extension; common x/control corruption is a HEALTHY boundary | A local cell/column can remain one j. A shared dirty x broadcast can affect all y and z coherently, including s=0 | Local containment may allow final correction. A common-input issue needs separate protection; no universal ABFT trigger | Input checkpoint and staging, A-row zeroing, carry reset, constant copies. No rate mixture is assumed |
| Mask, shift, MAJ/NOT and scratch preservation | Proposed sensing/logic intermediate error; one operation or persistent local execution domain | Arbitrarily many descendant bits but one j if all successors stay in c(j). Copying an intermediate into another coordinate enlarges support | Final exact H can cover the singleton; selected primitive checks may reduce replay work only after their own coverage proof | Masks, complementary values, destructive fanout preservation, row-index/copy shifts and restore. Boolean node count excludes these |
| Ripple carry and product accumulation | Proposed faulty carry/ACC state reused over bit rows and k | Carry can change many bits of one word; serial k accumulation remains one j. Reuse for another output in the same codeword expands the fault footprint | Final singleton correction condition applies; a full-column diagnosis is not inferred from an unqualified syndrome | A-bit ACC/TERM/NEXT and q compute rows; K loops, resets and sign handling |
| Partial sums and long-K extension | Per-output chunk/merge state, versus an additional shared recombiner | If every partial for j and its merges retain owner label j, one coordinate. A faultable merger reused for several y/z creates a multi-coordinate owner | Keep serial accumulation in this tile. Any parallel-chunk design must re-prove support and cost; do not credit a free horizontal reduction | Partial buffers, movement, merge precision and complete recombiner exposure. A normal host merge is an explicit trusted boundary |
| Result destination, extraction/transpose and readout | Proposed local destination bit/column error before final observation; shared formatter path otherwise normal | One j only if transfer preserves the association and introduces no shared faultable owner. Damage after the last observation is outside that observation | Verify the actual tuple received after the protected movement; retain it tentative. Protect any later publication path separately | Destination copies, extraction/transpose, complete tuple transfer and protected retention. Same-array ECC on already-wrong arithmetic proves no computation correctness |
| Independent verifier, diagnosis and output replacement | HEALTHY/PROTECTED wide reduction, reference and retained tuple; exposed checker is an ineligible alternative | It combines all coordinates by design; its own corruption is not covered by the singleton-column theorem | Apply the exact qualified decoder only when support premises hold. Ineligible/ambiguous evidence →bounded DUE or a genuinely independent replay | Checked weighted reductions, original raw tuple, candidate/range checks, correction and comparison. No same-fault verifier authority |
| W/R repair and retry | Qualified storage write versus local computation fault; recurrence after actual correct rewrite | Output repair alone leaves W/R unchanged. A located source W bit invalidates all retained dependent consumers and cached copies | Independent warrant, neighbor-safe write, fresh readback, fresh matching replacement, full final audit. A persistent computational owner needs a healthy route or DUE | One existing write/patch budget includes PRE repair; full postpatch validation remains. Source/remapping availability is OPEN |

This is an architectural/Boolean operation map, **not** a compiled AP/AAP trace. The open translation includes allocation of the finite compute rows, exactly which live inputs TRA destroys, when they are saved, copy addresses, actual row/column access units and movement to the verifier. Without that translation the native readiness result is OPEN, rather than a fabricated command count.

## 5. The containment theorem and the actual code condition

Let a node in the execution graph carry the set L(n) of final augmented coordinates that can depend on it. This includes retained earlier outputs, later uses of a temporary, destination copies and repair operands—not merely the next gate. For each allowed physical fault domain d define

$$
F_d=\bigcup_{n\ {\rm affected\ by}\ d}L(n).
$$


The domain identity includes its physical subarray/column/resource and time reuse during the codeword. “Column3” in two different subarrays is not automatically one domain; a shared transfer or merger is not automatically independent merely because its endpoints have different columns.

**Deduction C1 — logical containment.** With immutable correctly prepared sources, normal shared x/control, and all affected operations/retained state for d belonging to one coordinate j, the healthy execution of every other coordinate is unchanged. Induction over column-local copy, mask, MAJ/NOT, carry and k-add nodes gives

$$
\operatorname{supp}(e)\subseteq F_d\subseteq\{j\}.
$$


This holds for arbitrary numerical damage within that word, including many wrong bits and many bad steps. It is not a theorem that a physical PuM fault actually satisfies the premise.

For the pristine exact tile,

$$
Hv=0,\quad
H=\begin{bmatrix}
1&1&\cdots&1&-1&0\\
1&2&\cdots&G&0&-1
\end{bmatrix},\quad
s=H\widehat v=C e_y-e_z.
$$


All H columns are nonzero, and any pair is linearly independent over the exact integer/rational model: two data columns have determinant j−i, a data/P pair has determinant i, data/Q has determinant−1, and P/Q has determinant1.

**Deduction C2 — conditional correction.** If C1 holds, s=δh_j for the single changed augmented coordinate. Its direction identifies j and its scale δ; repair that value by subtraction. The concrete rules are:

- s=(0,0): no numerical value error under the singleton premise.
- s0≠0,s1=0: P-only error e_P=−s0.
- s0=0,s1≠0: Q-only error e_Q=−s1.
- Otherwise, s1/s0 must be an **exact** integer i in[1,G]; then e_i=s0.
- Invalid direction, failed completeness/range/width/reference/fault-domain evidence or inconsistent reconstruction →DUE/qualified independent replay, with no guessed write.

The independent verifier retains the original received tuple before any candidate modification. Rechecking H after correction is necessary for implementation consistency, but it does not prove the singleton premise. The examples below pass that recheck after a wrong repair.

This argument includes a faulty check coordinate; it does not assume both checks always healthy. It does require their **complete physical owners** to be distinct from every other coordinate's owner for this particular singleton mapping. Original R must have been correctly encoded and not regenerated after damage.

This does not conflict with the four-lane bounds in the handoff. Here the number of isolated coordinate paths grows to G+2, rather than reusing four arbitrary-value owners over a group. The price is mapping, lifetime, widened planes and movement, not a new code-distance result. Reuse across different codewords is allowed if each codeword still sees at most one coordinate per bad domain; reuse across coordinates **within one codeword** is the issue.

### 5.1 Detection, correction and remembered erasures use different rank tests

For the unrestricted error-value envelope of a diagnosed domain with footprint F:

$$
\text{detect all nonzero }e_F
\quad\Longleftrightarrow\quad
\operatorname{rank}H_F=|F|.
$$


The same rank condition permits **known-support erasure recovery**, solving s=H_F e_F. For unknown domain correction the competing histories require

$$
\operatorname{rank}H_{F_a\cup F_b}=|F_a\cup F_b|
\quad\text{for every admissible pair }a,b.
$$


These compare alternative single-domain histories; they do not inject two simultaneous faults. Missing full rank is an information limit for the arbitrary-value envelope. A narrower physically justified primitive model might avoid a particular kernel vector, but must prove that restriction.

For this r2 H: any one coordinate is correctable without its location; any known pair is recoverable, and any two-coordinate error is detectable in a reject-only decoder. A two-coordinate footprint can nevertheless imitate another domain's singleton and cause SEC miscorrection. Three coordinates can already contain an invisible error.

For multiple disjoint column owners partitioning the augmented tuple, singleton ownership is the simple r2-safe construction. This is not a general claim that every conceivable overlapping/restricted domain family requires singleton footprints: the actual pair-union rank test governs.

With C physical owners balanced over G+2 augmented values, the largest support is at least ceil((G+2)/C). Reusing only four columns gives at least2 values for G4 and at least3 for G8. Thus the full-column arbitrary-value envelope already exceeds unknown-location SEC at G4 and can exceed detection at G8. G4's historical practical recommendation is not revived.

## 6. Minimal histories: why check ownership and time reuse matter

These are **new literal toy histories**, not observed device faults or adopted primary injection modes. The proposed extension is a persistent arithmetic-destination-write-zero defect in one reused column: source W is normal and immutable, every numerical destination in that column becomes0. It is a computational proxy, not the confirmed weak-cell recurrence model or a claim of permanent stuck storage.

Use G4,K2,x=(1,0); W[:,0] is shown below and W[:,1]=0. Thus each dot equals its first coefficient. Unaffected coordinate owners are normal, and the independent verifier is normal. No corrupted source, shared x or second fault is needed.

| Augmented coordinates assigned to the sole bad reused column | Pristine W[:,0] | Received y ; z_P,z_Q | Syndrome | Unsafe SEC result |
|---|---|---|---|---|
| y1,y3 | (1,0,1,0) | (0,0,0,0) ; (2,4) | (−2,−4)=−2h2 | Change healthy y2 to2: (0,2,0,0) passes the unchanged checks but is wrong |
| y1,z_P | (−2,1,0,0) | (0,1,0,0) ; (0,0) | (1,2)=h2 | Change healthy y2 to0: the all-zero tuple passes but is wrong |
| z_P,z_Q | (0,1,0,0) | (0,1,0,0) ; (0,0) | (1,2)=h2 | Delete the healthy y2: the all-zero tuple passes but is wrong |
| y1,z_P,z_Q | (1,0,0,0) | (0,0,0,0) ; (0,0) | (0,0) | No trigger; wrong data can be accepted even by a reject-only numerical gate |

The first row is the source context's two-output miscorrection mechanism in a concrete proposed owner schedule. The third row matters even if all **data** columns are distinct: sharing one column for both checks is enough to defeat a single-coordinate decoder. The fourth shows why a retry request cannot be credited when the fault never triggers it.

Under the known support F={y1,y3}, the first row instead gives

$$
\begin{bmatrix}1&1\\1&3\end{bmatrix}
\begin{bmatrix}e_1\\e_3\end{bmatrix}
=\begin{bmatrix}-2\\-4\end{bmatrix}
\ \Longrightarrow\ (e_1,e_3)=(-1,-1),
$$


so erasure recovery restores both. The same observations do not reveal that F independently. An unsafe first SEC guess would “remember” healthy column2 and make the situation worse.

The counterexamples do not assert that this proxy is a measured PuM defect. They refute universal claims for a proposed persistent-column envelope with reused outputs. Whether each native primitive can realize the proxy or another alias is a subsequent operation-specific question. The confirmed source sole-bit case remains separately classified.

### 6.1 Two additional boundaries are not cured by a distinct-column diagram

A dirty shared input gives $\widehat y=W\widehat x,\widehat z=R\widehat x$, so s=0 for the intended original relation even with many wrong outputs. x is therefore still a healthy/separately protected boundary; the new mapping does not solve it.

Likewise, physical interference can cross logical column labels. PuDGhost is direct evidence against treating logical column separation as universal physical containment on all PuD devices. It is a reason to leave C1's native premise OPEN, not permission to import that paper's rates, every correlated fault, or RowHammer into PIEC's primary scope.

## 7. Cost across G: the mapping is not free two-column protection

The clean logical widths and the **chosen** uniform source are below, K2. Compact source bytes are 2(G+4) through G16 and 2(G+5) thereafter, using W8/P16/Q16-or24. Uniform source active-cell bytes are KB(G+2)/8. “Active bytes” mean byte-equivalent useful bit-cell volume, not native packed allocation, row-transfer bytes or latency.

| G | bP / bQ | B / safe A | Complete columns | Compact source B | Uniform source active B |
|---:|---:|---:|---:|---:|---:|
| 4 | 10 / 12 | 16 / 21 | 6 | 16 | 24 |
| 8 | 11 / 14 | 16 / 21 | 10 | 24 | 40 |
| 16 | 12 / 16 | 16 / 21 | 18 | 40 | 72 |
| 32 | 13 / 18 | 24 / 29 | 34 | 74 | 204 |
| 64 | 14 / 20 | 24 / 29 | 66 | 138 | 396 |
| 128 | 15 / 22 | 24 / 29 | 130 | 266 | 780 |
| 256 | 16 / 24 | 24 / 29 | 258 | 522 | 1,548 |

The tight clean A widths are 16,18,20,22,24,26,28, but they are not used to truncate the declared physical high-bit exposure. The selected full-input A widths remain 21/29. Returning these as INT32 containers would transfer 4(G+2) bytes per augmented tuple, e.g. 1,032B at G256; a narrower native interface would need its own packing/protection specification.

At G256, the compact comparison has 512B W plus 10B P/Q for this K2 tile. The simple uniform resident image has 1,548B, approximately 3.0234 times the W-only payload, before scratch, x, references or protection. Its low check-count ratio 2/G therefore does not establish low total cost. Conversely, this uniform representation is a deliberately simple reference and **not a storage lower bound**. Variable-width packing or width-class phases may lower its cost if their staging, lifetime and complete owner map remain valid.

### 7.1 Allocation, commands and transport must be separate ledgers

Let C_phys be the actual number of physical columns touched by each row-vector operation. It must accommodate the G+2 useful coordinate paths; spare columns, row alignment and other resident objects are not free physical isolation. The chosen source and working allocation is

$$
N_{\rm rows}=KB+B+3A+4+q+2.
$$


At K2 it is 117+q for B16/A21 and 165+q for B24/A29. Physical occupied-bit capacity is N_rows*C_phys, before DCC row-equivalent differences, result copies, allocator padding, controller programs, retained inputs/outputs and protection. If the scratch is pooled/shared with another tile, lifetime and interference constraints must be stated instead of counting that space twice or treating it as zero.

The Boolean counts in §3 are one possible unoptimized dataflow. Native command cost must additionally count:

- Every source/temporary preservation COPY and reload caused by destructive TRA, constant/carry initialization and result staging; live operands cannot be consumed twice after being overwritten.
- Preformat/transposition at healthy loading, B-row coefficient fills for each k, x-bit row fills and preserved input checkpoint.
- Row-SIMD width and utilization. The uniform schedule executes wider data-column work too; B16/24 versus W8 increases bit-plane depth 2×/3×, but those are not native command/latency ratios.
- If data and checks instead run in width-class phases, charge both phases, preservation of completed outputs, masks/gathers and their actual distinct check columns. Reusing the **same bad column** for a different coordinate of the same codeword is not a valid cost-saving shortcut.
- Readout/transpose, complete augmented-tuple transfer, normal verifier reductions, retained received/candidate tuples, diagnosis state and publication.
- Full raw source audits, original-reference protection/transport, target/neighbor read-write-readback and fresh replay when applicable.

For symbolic comparison:

$$
C_{\rm total}=
C_{\rm prepare}
+C_{\rm source/scratch}
+C_{\rm copy/init}
+C_{\rm Boolean\ schedule}
+C_{\rm transfer/verify}
+C_{\rm diagnosis/recovery}
+C_{\rm raw\ authority}.
$$


These terms measure different resources; they should not be added as if one row command, one byte and one Boolean node had the same unit. Report capacity, operation/command counts, movement and later measured time/energy separately. No native value is filled from another paper's device.

Packing multiple codewords into spare columns can amortize a row operation only if each word keeps its own containment/rank and retained-state conditions. Inter-word sharing does not establish physical independence. K growth increases source rows, phases and accumulator width; capacity-driven cross-subarray movement needs a new complete partial/merge graph.

### 7.2 First diagnosis and remembered erasure cost

A trustworthy known physical owner plus the **current** mapping can reduce location uncertainty. For two owned coordinates, the same r2 H already reconstructs their values with full rank. Keeping r2 unchanged gives no automatic storage saving. If the owner has three arbitrary coordinates, two equations are insufficient even after its identity is known.

First diagnosis is not supplied by the SEC candidate or an injected fault label. Possible additional information includes a separately qualified diagnostic computation or comparison/re-execution on a genuinely off-fault path; neither is specified as free native hardware here. It must establish the owner under the actual data-dependent mode, use fresh sources and account for destination/transfer/check paths. Resetting or reissuing on the same persistent bad column is not an independent observation.

Remembered state must identify the physical domain and its valid mapping/lifetime, not just the logical coordinate that an earlier decoder guessed. Dormant or input-dependent behavior can mask a defect; surrounding-data dependence further weakens an assumed permanent diagnosis. State protection, validity rules, extra initial observations, off-column movement and diagnostic coverage remain OPEN.

The earlier digital-PU D2 comparator adds matching executions/remapping/query observations. It does not prove that a PuM column can be remapped at that cost. Full SIMDRAM does not supply the cross-bitline movement for free; original-value availability and a healthy actual recovery path must be shown. If they are absent, bounded DUE is a supported architectural outcome.

## 8. Publication, storage repair and replay remain separate

**PROPOSED conservative transaction for the analytical tile:**

1. Prepare the widened original image and canonical relation from healthy data; preserve the original raw references. Perform the complete independent raw PRE, retaining the existing one-write/one-patch allowance if a source repair is necessary.
2. Build fresh coefficient/x/carry/ACC state and execute the complete mapped tile. Originals are not scratch. Keep every augmented value tentative through destination movement and readout.
3. Perform complete fresh raw POST after the relevant original operands drain; independently verify the received numerical tuple using exact H. No selected-capture scan removal is proposed for this new PuM schedule.
4. If the numerical singleton-domain premises are established, correct the one augmented value in the normal retained verifier buffer. A numerical alarm does **not** authorize a W/R write or establish a persistent physical-owner diagnosis.
5. If a raw W/R repair is independently qualified, preserve neighboring words, perform the permitted corrective write, fresh readback and source-column/image checks, invalidate all retained consumers and old operand windows, discard cell-induced persistent-owner diagnoses, and recompute matching values from fresh sources. Rebuild numerical validity; replace outputs rather than add a correction onto old work.
6. Keep the default full fresh raw final audit after all patch captures, plus numerical and publication gates. Spent-budget recurrence or failed authority/freshness ends bounded DUE; no second write or hidden gold-assisted repair.
7. A computational-column failure leaves source storage as a separate question. Host-buffer numerical correction can produce a correct current output under C2 without repairing that column. Repeated work needs an independently supported healthy domain, actual state restore and source availability, or bounded DUE.

If the indexed raw-reference proposal is used for this representation, its labels/reference must be prepared for the **new widened bit-plane image**, with every declared B-bit coefficient position covered once. The old compact byte layout, labels and reference cannot simply be reused. The raw checker/readback/write-inhibit path must be independent of the exposed computation graph; a faulty raw-delivery sense path is not magically made trusted by moving the comparison to a host.

Unlike D2, this tile actually consumes R to compute z. Repairing an R coefficient therefore invalidates and recomputes its affected check output for every retained invocation; it is not a zero-numerical-dependency case. A dependency-aware baseline can still avoid replaying healthy data rows when they do not consume that coefficient.

A zero x can hide an original source error numerically, and a late change after its last relevant capture can leave correct current outputs plus latent dirty storage. Raw restoration, historical output safety and later storage health therefore remain separate metrics. The latest capture/query results remain relevant prerequisites for any future optimization, not permission to reuse its strict-D2 theorem for this different schedule.

No runtime gold W, original output oracle, free duplicated source or automatic hardware deconfiguration is assumed. A source-bit location and an output-coordinate location are different information: s=δh_i alone does not identify which of K coefficient bits to write.

## 9. Assumptions, unresolved risks and the resulting decision

| Assumption / issue | Evidence status and consequence |
|---|---|
| Correct original R and widened source preparation | Required reference-model premise. Native initialization/reference path and protection OPEN; do not regenerate from received W |
| One confined computational column domain per augmented coordinate | PROPOSED logical containment condition. The full native physical catalogue and isolation evidence are OPEN; PuDGhost challenges blanket independence |
| No cross-coordinate fanout/merger/time reuse in one codeword | Proved only for the specified abstract graph. A compiled allocation/copy/readout graph is still missing |
| Original sources survive destructive work; x/control/metadata/verifier normal or separately protected | Explicit boundaries. Extra masks, copies and protection are costed terms, not assumed documented facilities |
| Full physical high-bit coverage and checked exact arithmetic | Satisfied by the declared analytical widths/format; native serial signed implementation/codec and command trace are OPEN |
| Known-owner erasure support and diagnosis authority | Rank criterion is mathematical; actual first diagnosis, lifetime and recovery route remain OPEN. A single-error guess cannot supply them |
| Storage repair, neighbor preservation, readback and fresh postwrite use | Existing conservative policy retained as proposal; native access/write/replay interfaces OPEN |
| Low-cost larger-G implementation | Unresolved. Constant r does not pay for G+2 paths, wider planes, scratch and transport; the uniform reference is not recommended as an affordable design |
| Initial FP8, one static metadata T and deferred quality/FP-correction calibration | Preserved. Exact integer teaching results are not FP8/PuM adoption or task-quality evidence |
| Rates, recurrence cadence, usable OD-ECC capacity, native area/latency/energy | OPEN. No rate transfer, native benchmark or usable array budget is inferred |

**Decision of this Explore pass:** establish the complete augmented-coordinate footprint before choosing r or trusting SEC. The simple vertical tile has a conditional singleton proof and an explicit exact arithmetic path, but its physical confinement and native execution/repair are unproved. Its uniform widened representation also shows why a two-check column count is not a total-cost result.

**Single next research handoff, not execution approval:** produce one independently reviewed physical/command allocation for the G4,K2 graph, identifying every source, copy, destroyed/live temporary, carry, output/check owner, movement and restart point. Run the support/rank reasoning over that allocation before proposing a native fault catalogue or reduced-cost width-class layout. Review representative local carry, repeated-column and shared-check histories analytically; preserve the difference between the confirmed sole source bit and proposed primitive-domain proxies. No new experiment ID, queue status change, campaign or deferred FP/T/quality run is requested by this report.

## 10. What was actually verified and read

The pass used isolated JavaScript integer arithmetic for the seven G width/source-volume rows and the four literal write-zero histories. Every received tuple, syndrome, unsafe SEC result and zero post-SEC syndrome in §6 was recomputed. The MAJ/NOT full adder was checked on its eight input triples. The fixed Boolean-node formulas and the widened full-input accumulator bounds were independently reviewed. These checks are mathematical sanity receipts, not fault-rate samples, exhaustive PuM verification or a repository engine campaign.

No SIMDRAM microprogram was generated or executed. Actual q, command counts, physical row allocation, raw visibility, ECC/reporting access, checker protection, domain isolation and recovery movement remain OPEN. The full PuDGhost PDF was read for the relevant interference/assumption sections; it extends the prior handoff's source availability, without changing the historical scope of that earlier review.

Required context/core/CURRENT were read first, with all three core files included. The new PuM handoff and nightly review preceded the continuing group-size handoff and other comparisons. Only CURRENT-linked sources and its explicitly delegated completed analyses/provenance were fetched. The queue is an exact append to the previously read 245,319-character version; its 24,849-character EXP21 addition was read, while unchanged prior material was reconciled by exact content-prefix/blob identity. Direct-linked old files and six completed descendants match previously read blobs. The October21 synthesis is read as the current source; this pass does not claim to independently reread all its predecessor bodies or all 53 historical reports.

No repository-wide tree/history scan, unlinked meeting, source engine, job, schedule or deferred calibration was opened. Existing completed evidence and original PARTIAL chronology are preserved.

## 11. Exact source ledger

All repository reads used main at the read head listed above; no branch or PR was created. The 00_core directory contained the three files below. External primary literature is linked in §2. The report alone is published to main after a fresh head/path preflight and verified readback.

| Source | Main Git blob |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `8a632cb1e0a6921050299ad665699e5ffae17458` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `0e94f5ab19be3d149d4cd7f380efd204da671a17` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `34365362179ec65cabece75a0d42387817a2ed9f` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `58dfb2e7f64de27f35c5fce926c7e128a758bac5` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `525793830b11cb39ce3547c1c865a09a78821915` |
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
