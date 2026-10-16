# PIEC Explore — large-group remapping with one selective replay

- **Date:** 2026-10-17, Asia/Seoul; heartbeat 2026-10-16T16:00:38.529Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** ac3dbcc0115e83316ef814e1af339c7fdd61ddf4.
- **Primary question:** Does the existing D2 selective-remap comparison retain its one-row recovery bound when a large group repeatedly reuses four lanes, and what total cost and policy conditions does that bound require?
- **Disposition:** Conditional mathematical extension and architecture/cost comparison. The large-group and streaming refinements are **PROPOSED**. D2 remains a comparison, not an adopted replacement for checksum correction or the single-T policy.

## 1. Finding and why this comes first

**Derived result.** For any G=4q, two complete matching row executions on cyclically different owners can recover the entire native output word vector after one fixed confined owner fault with **at most one additional row execution for the whole group**. The fault may affect many rows and may be masked on some operations. Its error amplitudes need not be constant.

The right diagnostic object is the intersection of **owner pairs for all raw disagreements**, not a limit of two disagreeing rows. At G256, a fixed lane can affect up to128 row observations in the two passes. They still contribute only two incident edge types; their intersection either identifies that lane directly or leaves two suspects that one outside-owner query resolves.

This develops the repository's existing D2 comparison. It does not invent duplication, selective third execution, or the G4 cycle-remap idea. The current documented G4 D2 rule rejects more than two disagreements and requires a singleton intersection for the two-row case. That rule must not be copied unchanged to a larger group, where many legitimate disagreements or repeated identical edges are possible.

**Cost result.** Clean work is 2GK products; worst qualified batch work is (2G+1)K. There are four active numerical owners, without extra stored coefficient rows for the MAC comparison itself. However, the second full execution, raw returns, input checkpoint, real remapping and storage eligibility are paid costs. Retained canonical W/R and its storage protection are not removed. Native one-row dispatch and matching results remain OPEN.

**Repository-backed priority.** [CURRENT](../CURRENT.md) and the [group-size handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) prioritize affordable G={4,8,16,32,64,128,256}, rather than a practical G4 recommendation. The [queue](../../30_experiments/QUEUE.md) preserves low-r Candidate D, sparse Candidate S and the later PROPOSED adaptive-S gate. D trades small check storage for G+2 complete domains. S has six domains and roughly50% large-G integer coefficient payload. D2 is a directly relevant alternative already named in CURRENT-linked synthesis/evidence: exchange stored runtime checks for additional observations over time.

A conditional 2G+1 bound is more informative than another small checksum-payload claim, but it is not a hardware win. It is cheaper in row products than a 3G matched-row factored implementation, and more expensive than an available exact wide-check path. Native capabilities and total movement decide the comparison.

**Scope preserved.** Stored W/R raw sole bits and MAC faults remain separate slices. Same-cell/polarity recurrence follows correct rewrite and renewed exposure; reads do not heal or reinject a bit. Shared x, metadata/scales, retained controller state and ordinary address/control retain the healthy/separately protected boundary, with implementation OPEN. No selector, RowHammer, burst, permanent stuck-storage or simultaneous cell+MAC target is added.

Preserve initial FP8, checksum correction/retry and one generous preselected metadata T. Empirical FP/T/quality/correction calibration remains user-DEFERRED. This report analyzes a comparison and its policy adapter; it adopts neither. No implementation, campaign rerun, GPU/server job or schedule change occurs.

Labels below separate **repository facts**, **literature facts**, **derivations**, and **PROPOSED/OPEN** implementation.

## 2. Start from the existing comparison and its evidence

**Repository fact.** The October12 queue refinement defines D2 within each illustrative four-lane PU: A row r uses lane r−1 and B uses lane r mod4, for r=1..4. It requires fresh A then B arithmetic, identical operands/order, separate raw32 observations and complete physical ownership. No cosmetic relabeling or result/partial reuse is allowed.

Its online rule is:
- zero disagreements: use a matching observation;
- two: intersect the two suspect pairs and require one owner;
- one: execute that disputed row once on the lowest-numbered lane outside its pair;
- more than two or an invalid certificate: uncertain/DUE.

This is a valid restricted G4 contract. Its count-specific branches are not a larger-G theorem.

The completed Stage0/K32 [MAC analysis](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) lists D2 supported:1,995 policy records, zero wrong publication/storage rewrites and596 completed-recovery records. It separately lists a D2 control with one wrong publication. The [campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) reports15 K32 fixtures and10,710 physical executions across six supported candidates, with19,725 paired outcomes. These are exact-integer model results, not native FP8, large-G D2 or independent error-rate evidence.

The manifests record a base commit plus dirty/untracked source state and source/binary hashes. The base commit alone does not identify the executed tree. This pass reads the existing evidence/provenance; it does not rerun or rehash it. Older synthesis snapshots saying the campaign was PROPOSED do not override the later DONE state.

## 3. Generalize the owner argument, not the disagreement count

Let i=0,...,G−1 and q=G/4. Assign

$$
a_i=i\bmod4,\qquad b_i=(a_i+1)\bmod4.
$$

Let F_i be the complete deterministic healthy native word for row i, using the pristine captured W/x and frozen execution profile. Retain words A_i and B_i from their respective owners.

**Required fault contract.** At most one numerical owner f is faulty throughout both passes and any query. Its words may vary arbitrarily across calls, sometimes equaling the healthy word. Every execution by another owner returns F_i. Products, resets/updates, reductions, conversion/epilogue and numerical return dependencies must satisfy this complete-owner model. Controller comparison, retention, selection and publication are outside those exposed owners.

Because a_i differs from b_i, at least one of A_i,B_i equals F_i. Define

$$
\mathcal D=\{i:A_i\ne B_i\},\qquad
e_i=\{a_i,b_i\},\qquad
\mathcal C=\bigcap_{i\in\mathcal D}e_i.
$$

Equality here is complete-word equality, not a numerical tolerance.

### 3.1 No disagreements: correct words, no health diagnosis

If D is empty, each agreeing pair includes a healthy computation. Therefore A_i=B_i=F_i for every i.

This does **not** prove that either owner is fault-free. A defective multiplier may be masked by zero operands; a transient may end. It establishes the returned words only, not permanent hardware health or permission to reuse a prior diagnosis forever.

### 3.2 Nonempty disagreements: one or two candidates

Every disagreement edge contains f: two healthy executions of the same target cannot disagree. Thus f belongs to C. Since C is a subset of any two-element edge,

$$
1\le|\mathcal C|\le2.
$$

An empty intersection is a model/profile violation, not evidence for arbitrarily choosing an owner.

If C={f}, select, for **every row**, an observation whose owner is outside f. This also handles matching rows. No new row execution is needed.

### 3.3 Two candidates: one fresh row resolves the whole group

If C={u,v}, every disagreement edge is that same pair. Choose any retained disputed row J and a third owner c outside C, e.g. the lowest-numbered available lane outside the pair.

The fixed bad owner is inside C, so c is healthy. Execute row J once with the original operands/profile, obtaining Z=F_J.

Since A_J and B_J differ and one is correct, Z must equal exactly one of them. The other word's owner is f. Then choose an off-f retained observation for every row. Multiple old erroneous rows are repaired by selection; they do not each need replay.

If Z matches neither, or the query does not return a valid comparable word, abstain under the declared uncertain handler. No repeated search, hidden pristine oracle, or a second initiating fault is used.

**Conditional theorem.** Under the stated fixed-owner, matching-target and trusted-retention contract, all returned native words can be reconstructed using two complete passes plus at most one extra row execution, independently of G and the number of effectful errors. The additional observations supply information absent from one-pass low-r checks; no static coding bound is contradicted.

The cyclic assignment is sufficient, not necessary. The same edge-intersection proof works for any rowwise pair of distinct complete owners, if a third available owner exists for the two-candidate branch.

### 3.4 Why two suspects really need new information

A transcript with one disagreement can be explained by “u bad, v correct” or “v bad, u correct.” The remaining agreeing rows can be masked under either hypothesis. With only those two owners and no independent reference, universal selection is impossible. A third owner or other independently trustworthy information is necessary.

This is not a claim that an unrestricted two-owner system with extra checks can never recover. Those checks would be additional information and cost beyond this comparison.

### 3.5 Disagreement multiplicity at large G

For fixed f, the affected A rows have a_i=f, while affected B rows have a_i=f−1 mod4. These are disjoint q-row sets:

$$
|\mathcal D|\le2q=G/2.
$$

Their edge types are {f,f+1} and {f−1,f}. If both types occur, C={f}; if only one occurs, two candidates remain and at most q rows disagree.

This is why a repeated identical edge must not be mistaken for two independent diagnostic edges, and why “more than two disagreements” is no longer a valid fault-count test.

## 4. Actual-mode witnesses and proof limits

These are analytically evaluated operation-mode fixtures, not new engine trials.

### 4.1 Many disagreements, no query — in scope

G16,K1,x1, all W rows1. One persistent multiplier-zero on owner0 makes A rows i=0,4,8,12 return0 and B rows i=3,7,11,15 return0. There are eight disagreements. Their edge types are {0,1} and {3,0}; C={0}.

Choose B for the four A-owned-by0 rows and A elsewhere. Every output is1 and no query is needed. “Eight disagreeing rows” still represents one physical lane fault.

A larger-G decoder that retained the old G4 “more than two” branch would unnecessarily return DUE. That does not invalidate the old decoder within its stated G4 scope; it demonstrates the needed qualification change before extending it.

### 4.2 Repeated identical edges, one query — in scope

Keep G16,K1,x1, but set only W rows i=0,4,8,12 to1 and all other rows0. Owner0 multiplier-zero corrupts those four A words. Its B-owned zero rows are masked. All four disagreement edges are {0,1}; C still has two members.

Replay row0 on owner2, obtaining1. This matches B, identifies owner0 as the bad endpoint, and recovers all four wrong A words from retained B. Four disagreements require one query, not four. Their repetition alone never collapses the pair to a singleton.

### 4.3 Shared faultable partials defeat a label-only remap — in scope for that implementation

Let a primary row have healthy value1. If both “A on owner0” and “B on owner1” actually reuse a product/partial produced by owner0, its multiplier-zero can supply0 to both returns. They agree on the wrong word.

This is one MAC-path fault in a sharing implementation. It violates the declared complete-row ownership; it is not an arbitrary addressing/control fault. Separate final lane names or separate output buffers do not create independent observations. The trace must reject the graph before claiming the theorem.

### 4.4 Moving or multiple faulty owners — outside the fixed-owner theorem

For row0, owner0 can return wrong0 in A, followed by owner1 returning the same wrong0 in B after the fault migrates. With healthy target1, there is no disagreement. Two simultaneous bad owners can do the same.

These delimit the selected model. They do not refute its fixed-owner theorem or add migration/compound faults as new primary targets. A transient that ends on its original owner is compatible with the proof; no assumption that its error persists is needed.

### 4.5 A missing result is not an arbitrary returned word

A hang, trap or absent response does not provide a word for equality or the edge proof. It needs a separate bounded liveness/fallback policy. This report supplies no timeout, hardware-status interpretation or unconditional recovery guarantee for missing returns.

## 5. Whole-group cost across all requested G

Let one native row require K product terms. The table compares conditional computational contracts; it is not a latency, energy or area measurement.

| G | q | D2 clean row dots | D2 worst row dots | Low-r D ideal dots | Sparse S ideal dots | Matched-row factored S dots |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 8 | 9 | 6 | 6 | 12 |
| 8 | 2 | 16 | 17 | 10 | 11 | 24 |
| 16 | 4 | 32 | 33 | 18 | 21 | 48 |
| 32 | 8 | 64 | 65 | 34 | 41 | 96 |
| 64 | 16 | 128 | 129 | 66 | 81 | 192 |
| 128 | 32 | 256 | 257 | 130 | 161 | 384 |
| 256 | 64 | 512 | 513 | 258 | 321 | 768 |

Multiply each count by K. D uses G+2 complete singleton domains in its exact reference; S uses four primary and two helper domains. D2 uses four active domains but two real execution passes.

The ideal D/S counts assume a valid encoded wide-check execution path, including its actual widths. The factored-S column instead computes matching native rows independently for P and Q with exact outer assembly, costing3G rows. It is one conditional way to obtain checks of rounded native outputs, not proof that encoded FP8 checks must always cost3G.

Consequently:
- D2's2G is more work than an eligible near-unit-cost encoded S path.
- D2 uses fewer row products than3G factored S.
- Low-r D may be cheaper in products if its many domains and wide/native path actually exist.
- No candidate dominates merely from checksum count, number of owners, or query size.

As a simple compute-only boundary, let c_row be primary-row cost and C_checks the actual total clean S-check compute cost. D2 is cheaper in this component only if C_checks > G*c_row. If all q+1 checks had a common mean cost c_check, that requires c_check/c_row > G/(q+1), about3.938 at G256. Routing, audit, return and buffer costs must then be added; no native ratio is measured here.

### 5.1 Returns and retention

For an illustrative **four-byte returned word**, a complete A/B transcript transfers8G bytes to a trusted controller, plus4 for a query. This size example does not select a native return dtype.

| G | Worst raw return bytes | Two complete arrays | A plus disputed B words, payload upper bound |
|---:|---:|---:|---:|
| 4 | 36 | 32 B | 24 B |
| 8 | 68 | 64 B | 48 B |
| 16 | 132 | 128 B | 96 B |
| 32 | 260 | 256 B | 192 B |
| 64 | 516 | 512 B | 384 B |
| 128 | 1028 | 1024 B | 768 B |
| 256 | 2052 | 2048 B | 1536 B |

The last column retains all G A words and only the m disagreeing B alternatives:

$$
4G+4m\le4G+4(G/2)=6G\ \text{bytes}.
$$

Row indexes/bitmaps, candidate state, query word, x checkpoint, W staging and output publication buffers are additional. In a two-candidate episode m<=q, but the conservative table does not rely on exploiting that optimization during streaming.

Discarding matching B words does not reduce the raw return interface traffic if comparison occurs after transfer. A pre-interface trusted comparator/selector can reduce traffic only if its actual placement, retained state and complete ownership are certified and charged.

### 5.2 Inputs, movement and dispatch

Two passes require actual fresh numerical execution and operand delivery. If W is raw W8, the straightforward ledger is2GK W bytes read/delivered, plusK for one replay, before locality/burst effects. Captured x costs K input elements of checkpoint storage; delivery may be shared/broadcast or repeated per row. Both passes and the query need their own resets and matching accumulation/epilogue.

One healthy W image may be routed to multiple owners in the MAC-only model. That mathematical possibility is not proof of LPDDR6 commands or bank access. If native routing needs a second resident W image, add GK W8 bytes, a100% W payload increase, plus copying and a revised storage audit for those new objects. Do not infer a zero-copy implementation from owner labels.

The one-row bound also requires legal targeted dispatch with the same healthy row function. If minimum native replay granularity is h rows, charge2G+h row work, not2G+1. A full third-group execution costs3G; only the selected target need be trustworthy under the properly certified third placement. Native shape changes that alter F_i invalidate raw matching.

Retaining canonical numerical R remains charged and its cells still need observation. “No extra stored MAC check coefficients for D2” does not authorize deleting R, declaring its storage repaired, or claiming a zero-redundancy complete design.

## 6. A streaming implementation can reduce retention — PROPOSED

A T=0 comparison can process one row pair at a time rather than complete all A then all B:

1. Execute row i on its two distinct owners.
2. If the raw words agree, stage that known-correct word.
3. At the first raw disagreement, query one outside owner immediately and identify f.
4. For subsequent rows, execute once on a qualified owner outside f and stage its result.

No earlier staged word needs correction: each was an exact agreement including a healthy execution. If the first disagreement is at one-based position t, total row executions are

$$
2t+1+(G-t)=G+t+1\le2G+1.
$$

With no disagreements the work is2G. Staging is G returned words plus constant word scratch/owner state, excluding W/x and layout metadata.

This is a different schedule from the completed A-then-B D2 trace. It needs separately reviewed dispatch, healthy function matching and operation-site accounting. An ended transient still cannot make an outside-pair owner bad. The identified faulty owner is avoided; it is not reset into health.

The streaming variant does not necessarily improve measured time. Pairwise dispatch may reduce native utilization; single-row calls may not exist or may change reduction geometry. It is a memory/work-bound comparison, not an implementation result.

### 6.1 Positive-T suppression can reintroduce many replays

The first-raw-disagreement rule is essential to the small streaming memory proof. Suppose a positive-T policy accepts an early unequal A/B pair, keeps A and discards B, then a later larger mismatch triggers diagnosis. After f is identified, the earlier retained A may be from f. Its original word is no longer available.

Actual-mode illustration: owner0 multiplier-zero, K1,x1, row i0 has a small healthy value epsilon, and a later row with a_i=3 has healthy M, with0<epsilon<=T<M in the illustrative pair-difference units. The early A from0 is wrong0 but is accepted/discarded against B=epsilon. Later B from0 is wrong0 against healthy A=M; a third execution matches A and identifies0. The early epsilon still needs another execution or retained alternative/difference information.

Arrange q A-owned-by0 small rows before the first above-T B-owned-by0 row; up to q earlier A words can need new execution. After two full passes, this can mean **one diagnostic query plus up to q additional row replays**, rather than one total. This is not a chosen T or empirical quality test.

Therefore, to claim exact whole-group restoration after a delayed numerical alarm:
- retain every raw-disagreement alternative (or equivalent lossless information) until resolution; or
- resolve the first raw disagreement; or
- charge the extra replays and narrow the restoration claim.

Intentionally retaining below-T approximations is a separate policy outcome, not exact native-word restoration. The completed T=0 bound must not silently cover that tradeoff.

## 7. Numerical T and opaque-word evidence answer different questions

D2 is explicitly a different comparison policy in the queue. The exact-word theorem does not adopt it as a replacement for the user's checksum/T acceptance rule.

Raw equality is a structural predicate about two executions of one target. It is not a calibrated second numerical threshold. It must remain exact wherever the proof uses it; “within T” cannot replace “same word” while preserving the exact theorem.

### 7.1 A possible single-T adapter — mathematical proposal only

For finite returned values, let alpha_i, beta_i and tau_i decode A_i,B_i,F_i. With static positive row scales d_i, define

$$
\rho_{\rm pair}=\max_i\frac{|\alpha_i-\beta_i|}{d_i}.
$$

At least one value in each pair equals tau_i. Therefore

$$
\max\left(
\left\|D_d^{-1}(\alpha-\tau)\right\|_\infty,
\left\|D_d^{-1}(\beta-\tau)\right\|_\infty
\right)
=\rho_{\rm pair},
$$

where D_d=diag(d_i). In particular the first-pass native-target error is bounded by rho_pair.

A separately reviewed policy could accept A when rho_pair<=T and diagnose/recover when it exceeds that **one** preselected T. It may trigger on a second-pass-only error even if A was healthy. Below-T acceptance deliberately does not promise original raw words; above-T exact recovery still requires all raw alternatives retained or the properly charged replay variant.

This is a bound relative to the matching healthy native row function, not ideal-real Wx or task quality. The metric has row-difference units, unlike a configured checksum residual norm. Existing metadata T values cannot be copied across those units without a reviewed profile. No values, calibration, quality results or adopted adapter are supplied.

Computing the difference/scale comparison also has a cost. Ordinary finite machine subtraction can overflow or round; use an exact or separately justified bounded comparison before claiming the inequality at a decision boundary. Raw equality alone does not eliminate all wider controller arithmetic needed by a numerical-T adapter.

### 7.2 Zero signs and invalid words

Opaque comparison can distinguish signed zeros and compare raw faulty NaN/Inf patterns if the interface returns them. This supplies information; it does not authorize extending numerical publication rules.

A purely signed-zero discrepancy has rho_pair0 and can remain accepted under a numerical policy. Nonfinite discrepancies do not define the finite norm above. Keep invalid/uncertain handling explicit; do not coerce them to zero, use host NaN equality as a raw comparator, or count a trap as a word.

The information theorem can describe deterministic nonfinite target words as well, but the carried conservative numerical policy may still reject them or end DUE. No canonical-zero, nonfinite-correction or publication extension is adopted.

### 7.3 Native matching remains the decisive arithmetic condition

**Literature fact.** Association, FMA contraction, precision and reduction geometry can change healthy floating-point dot results. [NVIDIA, *Floating Point and IEEE754*, archived13.1.1, §§2.2–2.3,3.2,5.3–5.4](https://docs.nvidia.com/cuda/archive/13.1.1/floating-point/index.html).

Freeze call shape/padding, product/FMA behavior, accumulation order, reduction/merge tree, reset, scale, rounding, conversion/epilogue and returned-word serialization for A,B and query. If stochastic rounding is used, its reproducibility/state must be part of the matching contract; identical dtype names do not suffice.

A query's higher precision is not automatically a correct reference for the primary native function. The CURRENT-linked October12/13 syntheses already explain how mismatched native row functions can select a wrong target and still recheck. No native codec/simulator or deferred FP validation was built here.

## 8. Stored W/R and temporal stability remain independent obligations

### 8.1 Shared dirty W: wrong agreement — cell-only, in scope

K1,x1, intended W row1=1. A sole stored bit0 clears it to0 before both passes. All MACs are healthy; A,B and any query read0. They agree on the wrong intended-model output.

A matching-word comparison cannot observe every stored bit, and x0 can mask a W fault numerically. This is inside the initial cell target and outside the MAC-only theorem's healthy-operand prerequisite. It is not a joint cell+MAC fault.

Stored R is even more direct: a D2 runtime that never reads canonical R cannot observe its bit corruption for any x. Correct output does not imply R restoration.

### 8.2 Cell change between passes: false lane diagnosis — cell-only, in scope

Suppose a clean audit precedes A. A computes intended row1=1 on owner0. Before B, the same W bit clears1→0; B on owner1 and the query on owner2 both read dirty0. The single edge {0,1} leads the query to blame healthy owner0 and select0.

This uses one stored-cell event after encoding and healthy numerical owners. It refutes treating an initial audit or the third numerical result as a continuous pristine-source certificate. It does not refute the fixed-owner MAC theorem with stable healthy operands.

Source eligibility must cover both passes and the query, e.g. a certified retained operand snapshot or a separately justified stable interval/audit protocol. Their buffers, reads, write/readback and timing are charged. Broad source/selector guard machinery remains narrowed/deferred; no new address-binding protection is prescribed.

### 8.3 Storage writes and recurrence

A MAC disagreement/owner diagnosis never authorizes W/R writes. A separately trustworthy raw storage audit must establish repair authority. If the audit runs on the same exposed faultable arithmetic path, that authority needs its own certificate; the initiating slice is not known in advance.

For recurring weak cells, carry the same cell and polarity, perform a genuine correct rewrite, then model renewed exposure. Rereading is neither a new XOR nor a repair. A recurrence before post-audit may exhaust bounded recovery; recurrence after the last check is new corruption, not proof that the earlier restored snapshot was wrong.

The completed cell campaign supplies its specified software repair/readback/recurrence evidence. D2 adds no native storage repair mechanism, safe retention cadence or simultaneous cell+MAC guarantee.

## 9. Complete architecture contract and next decision

| Requirement | Why the one-query proof needs it | Missing capability/cost to resolve |
|---|---|---|
| Rowwise distinct complete owners | Every pair must include one healthy computation | Real bank/PU/lane routing, all partial/reduction/return ownership |
| Fresh second arithmetic | Reused faulty values can agree wrongly | Reset/accumulation trace, no shared exposed products or partials |
| Matching healthy F_i | A dispute must imply an owner fault in the eligible slice | Same native kernel geometry, scaling, rounding and epilogue |
| Fixed sole owner over the whole episode | Every disagreement must contain the same endpoint | Physical confinement/persistence; do not merge per-PU multi-fault assumptions |
| Trustworthy retained words/controller | Offline copy selection must not change evidence | Capture/return format, buffers, compare/select/publication placement |
| Outside-owner query | Two suspects otherwise remain indistinguishable | Native selective dispatch or honest minimum-tile/full-pass cost |
| Stable healthy W/x | Agreement and the query do not prove intended operands | Independent storage observation, input boundary, audit-to-use buffering/timing |
| Declared numerical policy | Exact words and tolerated differences differ | One-T adapter/profile review; FP/T/quality work remains deferred |
| Finite completion | A missing result is not a comparable word | Bounded uncertain/liveness policy, no invented success for hangs |

**PROPOSED decision.** Keep large-group D2 as a cost/eligibility comparison alongside D and sparse S. Extend its mathematical qualification from a disagreement-count limit to the owner-edge intersection. Do not select it from its zero extra runtime-check coefficients or extend the old DONE evidence to larger groups.

The highest-information next review is whether the actual platform can perform two fresh, bit-matching remaps and an outside-owner row query while maintaining trustworthy storage/capture. If the minimum legal query is a full pass, second-pass delivery dominates, or storage replication erases the coefficient saving, the attractive selective bound does not establish affordability.

A later separately reviewed large-G slice could first discriminate:
- G16 allones multiplier-zero: eight disagreements, singleton intersection, no query.
- G16 one-role nonzero fixture: four identical edges, exactly one outside query.
- Masked and ended-transient cases: correct matched words without falsely declaring an owner healthy.
- Shared-partial and moving-owner boundaries: reject the graph/model rather than fabricate a safe choice.
- Positive-T delayed-dispute retention: retain alternatives, narrow the exact claim, or count extra replays.
- Cell-only between-pass mutation and R blindness: preserve the separate storage prerequisite and zero MAC-only storage writes.

No such larger-G implementation, approval, campaign or queue edit is made here. The existing DONE Stage0/K32 records remain immutable model-specific evidence; a new schedule/size changes actual operation sites and cannot be called a reproduction of those trials.

## 10. Literature position

**Selective third execution is established practice.** Schölzel's *Reduced Triple Modular Redundancy for Built-In Self-Repair in VLIW-Processors* (SPA2007, pp21–26), §3, executes operations twice on different operators and obtains a third result only after a mismatch; later sections discuss remembering and avoiding identified faulty operators. [Author-uploaded original text](https://www.researchgate.net/publication/224242808_Reduced_Triple_Modular_redundancy_for_built-in_self-repair_in_VLIW-processors), [DOI](https://doi.org/10.1109/SPA.2007.5903294).

That source establishes close prior art, not PIM dispatch, FP8 matching, area/energy, or a large-group PIEC guarantee. Its VLIW hardware/performance claims are not transferred here. The general comparison-graph idea also does not justify assuming that a defective operator always disagrees; the present proof explicitly permits masking and never diagnoses owner health from agreement alone.

**Our derivation/proposal** is the G4-to-arbitrary-G owner-intersection qualification, one-query whole-group proof, complete cost/retention comparison, streaming bound and the positive-T retention caveat within the current PIEC scope. These are analytical developments of an existing repository comparator, not a novelty claim.

## 11. Checks performed and surviving uncertainty

This pass used isolated scalar arithmetic/set checks and independent mathematical, architectural and literature review:

- Checked all four bad-owner possibilities and the three nonempty incident-edge presence cases:12 owner-set identities, including safe outside-owner selection.
- Checked seven-G row-product, return and retention arithmetic.
- Checked the G16 allones fixture's eight disagreements and singleton intersection; derived the one-role repeated-edge fixture separately.
- Checked the streaming count G+t+1 and the loss of earlier raw evidence under delayed positive-T diagnosis.
- Reviewed complete graph, masked-fault, operand-stability and invalid/missing-return boundaries.

These are proof/ledger checks, not an operation engine, native codec, new implemented decoder, large-G fault campaign or empirical numerical evaluation. No statistical fault rate, retry probability, native latency, physical redundancy budget, area or energy is inferred.

The source-backed completed cell campaign reports244,480 primary records, zero wrong publication/misrepair and5,376 recurrence DUEs. MAC pilot totals and D2-specific records are preserved in §2; gate/control aggregates and paired outcomes are separate. Neither completed evidence nor this analysis validates native FP8, task quality, full physical lane coverage, actual storage-to-use stability or large-G execution.

The remaining decision is concrete: **whether the actual matching/remapping/retention path can buy the additional observations more cheaply than a qualified checksum path at larger G.** The one-query theorem removes disagreement multiplicity as an information obstacle; it leaves those physical, storage and policy costs OPEN.

## 12. Main read scope and pinned source ledger

Required context, all three 00_core files and CURRENT were read first on main. Only 00_core was listed to enumerate required files. The priority handoff followed, then CURRENT-named workflow/active/queue/campaign/synthesis inputs. The campaign README expressly delegates its linked analyses/provenance; the older campaign's linked full synthesis was also read. No meeting is currently linked.

Fresh retrieved blob versions match the preceding complete readings. This pass's substantive re-review focused on D2's original/refined queue contract, the October12/13 synthesis implications, scope/threshold boundaries, current DONE analysis and provenance. The queue's dated PARTIAL predecessor-availability notices are historical observation snapshots, not approval or evidence of a completed review of this new Explore report.

No unlinked October14–16 report body, newly mentioned queue-link report, source-tree, reference-directory or meeting survey was opened. Explore is the first pass, so no same-night predecessor is required. No later pass is claimed to have reviewed this report. Literature was researched through primary paper/author text and official numerical documentation, separately cited above.

The following links pin the observed main snapshot. They identify repository inputs, not newly reproduced binaries or hardware evidence.

| Input path | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/QUEUE.md) | `84002b2cea480682540d8443a05ca1f574c2056e` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/ac3dbcc0115e83316ef814e1af339c7fdd61ddf4/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |

Only the dated Explore report is added by this pass. RESEARCH_CONTEXT, 00_core, CURRENT, queue, earlier reports and completed evidence are unchanged. No proposal is promoted, no branch/pull request is created, and no scheduler or deferred numerical experiment is modified.
