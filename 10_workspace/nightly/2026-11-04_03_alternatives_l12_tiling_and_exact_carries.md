# Alternative Search — L12 tiling and exact carry storage

**Night: 2026-11-04 KST. Status: DERIVED / PROPOSED.**

**A conditional competitive layout was found:** use96 terms/MAT and192 terms/tile for literal L12 checkpoints, with a specified64-term tail and balanced final frontier. It reduces the closed integer tree's maximum ADD depth14→13 and widest stored CHECK33→32bits. The price is22 rather than18 tile iterations and lower full-MAT column utilization. This is a new layout/graph candidate, not a measured speedup or quality winner. Exact split carry storage is a second implementation option for strict integer semantics; a direct modulo-2^w reinterpretation of the current code is screened out.

## 1. Governing scope and the Stress result

The user-selected evaluation family is **DEC g4/L4,L8,L12**, not a final config or99% certification. Preserve signed INT8 W/x, healthy exact host R=KW, completed products and all reduction in PUM, every constructed upper/root check, exact T=0, healthy separate correction, no retry and original whole raw DATA+CHECK on DUE/fit rejection. p1.7e-6 is a homogeneous graph-IID MAJ proxy, not physical MIMDRAM calibration. [CURRENT](../CURRENT.md), [family decision](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

[Tonight's Explore](2026-11-04_01_explore_l12_faulted_state_width_contract.md) shows that the first120/240 L12 proposal's clean-count widths are not closed over all representable returned child words at37 joins. Recursive integer closure widens69 nodes and changes root useful bits235→251.

[Stress](2026-11-04_02_stress_l12_wrap_due_to_pass.md) supplies a stronger typed-state control: two raw-DUE children at96+24→120 remain DUE under strict integer addition, but signed23-bit DATA wrapping produces a wrong valid codeword and PASS. A legal nonzero INT8 fixture changes final relative L2 from0.811896% to1.353160%, crossing1% only. This is not a native bug, MAJ-site realization or frequency estimate. The witnesses exceed DEC's correction radius; its supported two-symbol guarantee is not refuted.

The relevant question is therefore which **complete arithmetic contract** to qualify, rather than whether one more ancestor check authenticates a narrowed result. None of the alternatives below changes the active build.

Latest published CURRENT/batch receipt records LAUNCHED_RUNNING_NOT_COMPLETED / RUNNING_NATIVE_BUILD from November3. Host/reference controls are distinct from completed gem5 execution. The prior saved-trace audit is PARTIAL_RECONSTRUCTABILITY_GATE / UNIDENTIFIABLE for physical timing. No live manifest/process, completion endpoint or cache was queried. Approved host duration/RAM policies, existing DEC/SEC campaigns and queues remain untouched.

## 2. Prior work and standards: what transfers

**Arithmetic standard fact:** Arm's ARMv6-M Architecture Reference Manual, DDI0419C, pA2-35, defines AddWithCarry with a low result, unsigned carry and signed overflow as separate outputs, and describes their use for multiword arithmetic. AppendixE distinguishes integer addition from truncated bitstring addition. This supports the representation distinctions in §4, not a PUM command count or a claim that native ADD already exposes the needed carry. [Official manual](https://documentation-service.arm.com/static/5f8feef5f86e16515cdbf7e4).

**Coding literature facts:** Hamming's1950 §9 sphere-packing argument counts radius-two binary neighborhoods. Cavicchioni–Meneghetti's finite-chain-ring framework, §3, distinguishes a ring alphabet, its residue field and Hamming support. These are the antecedents for §5's explicit new impossibility/collision deductions; rational full-spark integer decoding is not automatically ring decoding. [Hamming original paper](https://ineffectivetheory.com/edu/papers/hamming-codes-1950.pdf), [primary chain-ring paper](https://iris.unitn.it/retrieve/handle/11572/384211/660582/CM_finite_chain_rings.pdf).

Classical length/weighted-path tree heuristics are not enough to declare a native winner. The tree-capacity bounds,96/192 mapping and exact controls below are derived for this task; they are not imported literature performance.

## 3. Alternative A — align MAT tiles to a power-of-two number of L12 leaves

### Why the original atomic tiling cannot lose one level for free

The first proposal makes each120-term MAT half from ten12-term leaves, then two halves into240. Those half/tile roots already have strict ADD heights8/9 from product leaves. With17 atomic full240 roots, a total height13 would permit at most four additional edges above each height9 root. A binary tree has capacity16 leaves at depth at most4, so17 such roots cannot fit. Keeping34 atomic120 roots likewise cannot fit within height13.

Thus simply sorting the old tiles by term count or using a different final fold cannot reach height13 while preserving those atomic roots. Their native locality constraint has a real arithmetic-width consequence.

### Concrete competing layout

Within the same128-term physical column capacity per MAT, choose the largest power-of-two count of literal12-term leaves: eight, hence **96 terms/MAT**. Use two halves for192 terms/tile. Keep each12-term product tree as8+4, exactly as in the source proposal.

~~~
4096 = 21*192 + 64
full tile: 96 + 96; each96 is eight12-term leaves
tail64: 48 + 16; 48 is four12-term leaves,16 is12+4
~~~

This retains341 first-check intervals of length12 and one length4. It does not relabel L12 as L8/L16 or split a corrected12-term result backward.

Pair adjacent roots by rounds, carrying an odd remainder; for the online binary frontier, combine the final smaller suffix first, not the old left fold:

~~~
192×21,64
 -> 384×10,256
 -> 768×5,256
 -> 1536×2,1024
 -> 3072,1024
 -> 4096
~~~

All products and merges remain PUM operations and every parent after the first check remains checked. The tail uses48 terms in one half and16 in the other, with explicit valid masks and movement; neither an empty-half fake ADD nor a free move is assumed.

The reconstructed abstract arithmetic tree equals the global adjacent-L12 tree in Explore, including the8+4 internal product subtrees. This supplies a possible MAT-local organization for that abstract comparator. It **does not** equate physical row/column placement, AP/MAJ opportunities, movement, barriers or fault outcomes.

### New exact comparison

Independent complete-tree reconstruction reproduces the source120/240 counts and the new proposal:

| Metric, per protection group unless stated |120/240 proposal|96/192 alternative|
|---|---:|---:|
|Products / binary additions|4096 /4095|4096 /4095|
|Checked leaves / all checked nodes|342 /683|342 /683|
|Root children|3840+256|3072+1024|
|Maximum ADD depth|14|13|
|Immediate clean-width gaps|37|5|
|Nodes widened by recursive closure|69|5|
|Closed root fields|DATA30×4; CHECK32/33/33/33|DATA29×4; CHECK31/32/32/32|
|Closed root useful bits|251|243|
|Summed closed checked useful bits/group|122753|122193|
|Full-MAT useful columns|480/512=93.75%|384/512=75%|
|Tile iterations/output16 bundle|18|22|

Both cover[0,4096) once and have699392 checked nodes over1024 groups.127 checked interval/immediate-child keys differ. Source/checksum input widths and K remain the same; the reduction graph does not.

The new five necessary widened spans are16,64,256,1024,4096, each gaining one bit/field over the clean-count rule. **Clean235-bit root allocation remains insufficient** for arbitrary returned words: the closed root is243bits.

Within binary trees of4096 products that retain a literal12-term subtree, height12 is impossible:4096 leaves at maximum depth12 would force a perfect tree, whose subtree leaf counts are powers of two. The new height13 attains the abstract lower bound for that constraint. This is not a lower bound on hardware latency.

### Why this can compete, and why it may lose

The meaningful benefit is the **33→32-bit maximum stored ADD result**, alongside one less dependency level and fewer widened joins. It may avoid an operator/interface boundary highlighted in Explore. Actual scratch/intermediate, decoder and feedback support still require emitted-code evidence.

Summed useful capture falls by71680bytes over the GEMV, and the corresponding parent-field width sum falls by560 bit positions/group. These are traffic/arithmetic-position counts, not simultaneous storage, cycles or a native MAJ saving. Both variants fit the same eight40-bit transport fields, so packet count and fixed packet payload need not change.

Costs are substantial.22/18 is22.2% more logical tile iterations:5632 rather than4608 across256 output bundles. Lower column use can add source delivery, command issue, tail activation, row reservation and frontier/MOV overhead. Do not convert that ratio directly into latency either. Recalculate allocation/lifetimes and actual padded/masked operations; the earlier590/648/677-row estimates are not a feasibility certificate.

Local DEC coverage remains two augmented symbols, but changed widths and ancestry change fault exposure, materializable candidates, healing and miscorrection. There is no quality dominance or transfer from L4/L8 pilots. Match the new M1 and resource-legal M0 separately, preserve the total16-MAT budget, and distinguish architecture improvement from ECC benefit.

**Disposition: conditional competitive layout**, particularly if33-bit support is costly. It is an alternative to changing only the width formula, not an instruction to patch the running120/240 build.

## 4. Alternative B — exact split carry storage instead of discarding high bits

This is an implementation option for a chosen **strict integer** graph, including the original120/240 tree. It does not add redundancy or narrow the state space.

At a field needing more than a chosen low width w, encode its exact integer as

~~~
X = rho + 2^w*h,    0 <= rho < 2^w
~~~

where rho is unsigned low storage and h a sufficiently wide signed high chunk. Ordinary signed words with no extension can retain their implicit sign extension. Before merging unequal formats, align both operands to the declared low/high convention.

Exact addition requires:

~~~
low_total = rhoA + rhoB
rho' = low_total mod 2^w
c = floor(low_total / 2^w)
h' = hA + hB + c
~~~

Low computation, carry production and high computation must all be implemented by the declared faultable PUM graph. No healthy host addition, free carry extractor or invented reliable side channel is supplied.

### Why a carry or overflow flag is not enough

New exact controls at w23:

| Inputs | Low rho' | Unsigned carry | Signed high h' | Reconstructed exact sum |
|---|---:|---:|---:|---:|
|2^21 +2^21|4194304|0|0|4194304|
|-2^22 -1|4194303|1|-1|-4194305|
|Two already-extended values -2^23|0|0|-2|-16777216|

In the first row, the low word interpreted as signed23 is negative although the exact result is positive. Unsigned carry-out is zero. In the third, a fixed one-bit signed high chunk cannot hold-2. A sticky overflow indicator without the retained numeric high part cannot publish the required original exact raw tuple.

For Stress's120-term parent, retaining the exact high part reconstructs +D*n rather than interpreting the same low bits as-D*n. Its nonzero syndrome remains visible. This removes that particular **fault-free narrowing transformation**; it does not guarantee against faults in the added high/carry operations or against ordinary out-of-radius aliases.

Choose extension size from every node's actual strict child closure:

~~~
D_parent = max(D_left,D_right)+1
~~~

When an extended format uses w nominal low bits and strict width D>w, its signed high chunk has D-w bits. Do not infer a universal one-bit sideband from clean ranges or a root-only example. The original closed root requires16 total extra useful bits over235; it still fits320 transport bits, leaving69 padding bits.

Capture, numerical syndrome, candidate fit and atomic feedback must include **all** high parts. They are parts of the existing eight integer symbols, not healthy extra checksum symbols. On DUE, return the original complete low+high tuple. A mere overflow detector that marks DUE while returning truncated low data does not restore the quality indicator.

**Trade-off:** a narrow main ADD template plus separate extension planes might avoid padding a33-bit operation to64, and packet padding may carry the high bits without more beats. It still needs the same information width as strict widening, plus carry/high-plane operations, alignment, row lifetime and full return semantics. If it is a placement of the same Boolean circuit, representation equivalence may be provable; a new carry/high microprogram has a new fault graph requiring qualification.

**Disposition: conditional backend/layout option, not established cheaper reliability protection.** It is preferable to an undocumented low-word projection, but no cost or quality advantage over a correctly widened reference is claimed.

## 5. Screened out — declare the current integer code modular

The exact-rational column-independence proof cannot be repaired by merely changing the syndrome arithmetic to modulo2^w.

The actual compact K's second DATA column and CHECK0 column are

~~~
h_DATA1 = (-1,2,-2,2)
h_CHECK0 = (-1,0,0,0).
~~~

Let a=2^(w-1). Then

~~~
a*(h_DATA1-h_CHECK0) = (0,2a,-2a,2a) = 0 mod2^w.
~~~

Thus a singleton error at that DATA coordinate and a singleton at CHECK0 have identical modular syndromes. At w23, the legal centered residue-a in either coordinate gives syndrome(a,0,0,0). This direct change loses **single-error uniqueness**, not merely DEC's second-error capability. Equivalently a weight-two modular codeword exists.

There is also a same-rate obstruction beyond this particular K. A full-alphabet systematic[8,4] linear code over Z/(2^w), with four syndrome rows, has only16 possible syndromes for top-bit errors of amplitude2^(w-1). There are37 distinct zero/single/pair patterns. Two must collide, preventing arbitrary two-symbol correction. Equivalently the binary residue code cannot have distance five, since16 radius-two balls of size37 would require592 words in a256-word space.

This argument concerns the **full ring message alphabet and arbitrary whole-word errors**, not every restricted integer codebook, nonlinear code, metric or the actual mixed-width integer implementation. A restricted codebook would need its own canonicalization/lifting proof for accepted and raw-DUE states.

An odd-prime formulation is mathematically different. New exact checks find all70 four-column minors of the actual H nonzero over integers,26 even, and none divisible by23. The same matrix over F23 therefore has abstract DEC distance five. But native five-bit wrapping is modulo32, not modulo23; actual field reductions, source encoding, decoder/feedback and bounded integer output recovery or additional residue channels must be implemented. Outside-radius aliases remain possible. XOR-field coding is likewise not ordinary integer addition.

**Disposition: no competitive drop-in modular fix found.** A prime-field formulation is a separate unmeasured arithmetic problem, not permission to keep the old proof, fault graph or quality data while wrapping words.

## 6. Required-axis comparison

| Approach | Fault coverage | Miscorrection / SDC | Retry | Precision / threshold | Storage / compute | Complexity |
|---|---|---|---|---|---|---|
|First120/240 proposal, actual contract not yet audited|Qualified integer DEC where its implementation premises hold|Nominal wrap can turn over-radius raw DUE into wrong PASS; no native occurrence claim|None; whole raw tuple|Clean-count widths versus actual projection must be explicit; T0|18 tiles, high column use; closed variant needs up to33-bit fields|Emitted arithmetic, fit and feedback gate remains OPEN|
|A:96/192 strict L12|Same local two-symbol code; changed graph has its own error law|Avoids that specific truncation when closed; ordinary aliases/healing changes remain|None|Five widened joins; root243bits, max stored CHECK32; T0|22 tiles,75% full-MAT columns; same check count; different movement/source costs|New tiling/tail/frontier and allocator validation|
|B: exact low/high representation|Same strict integer symbol space if complete|No protection from carry/high faults; no numerical high-bit loss by construction when healthy|None; complete split raw DUE|Node-specific extension, exact reconstruction/decoder/fit; T0|Same useful information as widening; may use packet padding; added high-plane work|Carry/sign alignment, storage and atomic return protocol|
|Current K modulo2^w, rejected|Fails even single-error uniqueness for full residues|New modular aliases; integer proof unavailable|None does not cure ambiguity|Ring arithmetic changes meaning, despite T0|Cheap wrap alone does not buy the target protection|New codebook/decoder proof would be required|
|Odd-prime formulation, deferred|Abstract field DEC possible|Outside-radius errors and lifting ambiguity need analysis|No retry inherently required|True modular reductions and bounded integer recovery|Additional representation/reduction work, unknown native cost|New arithmetic/fault/return contract|

Neither transport capacity nor small summed payload savings proves1024-row residency, allocator correctness, native timing, PDK area or99% quality. All alternatives preserve the user's evaluation family; no new selection is promoted to CONFIRMED.

## 7. One smallest next task

**Retain Explore/Stress's proposed emitted-L12-DAG edge-width audit as the sole next task.** Add a static96/192 counter-layout column; do not launch another native job, MC, rebuild or running-profile edit.

For the actual published emitted graph, join child IDs/intervals with sign extension, ADD width, narrowing/projection, decoder fit, physical publication and parent consumption. Classify boundaries as closed, explicitly wrapped, reachable-range-proved or UNKNOWN. Compare37/69 only when the original graph keys match.

Retain both predecessor DUE controls and the signed low/high controls in §4 as typed arithmetic checks, not fault samples. For the static alternative record the five remaining widened joins and the22-tile/source/movement obligations. If an existing emitted backend already retains all required high bits, record that result rather than assuming the typed wrap control is a current defect.

This audit can decide whether a representation implementation or a different tiling deserves further work. Missing fault compatibility, row/handshake data or native support remains OPEN; p0 agreement does not fill it. The prior trace audit's UNIDENTIFIABLE result is a separate evidence gap. Existing launches, fixed campaigns, resources and queues remain unchanged.

## 8. Verification and read receipt

New work used complete in-memory binary-tree reconstruction, exact BigInt split arithmetic and actual-H modular/minor checks, with independent review. Both trees cover4096 products once, contain4095 additions and683 checked nodes/group. Their127 changed checked keys,5-versus69 widened nodes and71680-byte summed useful-bit difference reproduce. The split controls reconstruct exact integers, and the w23 singleton modular collision reproduces. **Zero new MC, native execution, synthesis, production-source audit or live-state query.**

Entry main head:14d9b561ab927ce03c839ca6436f033a3538241f. Required context/core were freshly fetched and matched the preceding complete reads exactly. CURRENT and both tonight reports were read. The workflow is unchanged.

| Required source | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|589816539c62f942002a3c8e4221af692f2e3dc9|
|00_core/CLAIMS_EVIDENCE.md|7e21611998268f87f776967d4499ccd4382982f9|
|00_core/OPEN_QUESTIONS.md|43f1266fe685a5512fe9b47a60e939f4718e9061|
|00_core/ROADMAP.md|95518e3e5d5120aec59609d386d262341814c44a|
|10_workspace/CURRENT.md|2b5baa72da22634aab7f968f5b0c10ea4f361285|
|Tonight01 Explore|3576ca2223d08660d65066620f9fe46b4d2a4f55|
|Tonight02 Stress|a4e85f4195b7fc3dff221ffadbad940a2687b26f|

Additional selected reads were only CURRENT-named workflow, batch README/launch receipt, native README/VSC task, active MAT16 handoff and family decision. Additional SHAs: workflow e6668192f4c7b6f1821fa906962fcccef3ede845; batch README/launch7e5d5ca6aa7739c181e14a007ae697f998fc61ec /bf2e4dcd9dc72a54fe79931d7c839f27eeaf5e6f; native README/task cab2679f2160c9aa7c18dab02ad584fba71e932f /b31dfa8aa60b68780d844238c91e789adb21aa08; handoff a822135d56d0e429f970716e6c6e8012591fa18c; family decision4829964c0b3c06c19db11bcb7226a0d353f3d510. No nested implementation/contract/receipt, upstream checkout, cache, live manifest/process, raw trace or old nightly chain was opened. Source-audit and launch claims remain attributed to published records.

Only this dated report is written directly to main. Canonical context/core,CURRENT, experiment sources/results/statuses, queues, execution and schedules remain unchanged.
