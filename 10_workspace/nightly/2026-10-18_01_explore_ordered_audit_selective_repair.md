# Explore — ordered raw audits and selective epoch repair

- **Date:** 2026-10-18, Asia/Seoul (heartbeat: 2026-10-17T15:59:04.651Z).
- **Pass / status:** 01 Explore; analytical deductions and **PROPOSED** implementation conditions. No adoption or promotion to CONFIRMED.
- **Source:** SeomgimJeong/PIMABFT_GPT, main; read snapshot **95c0d5178bd9e55d7bc5a725496ac5edf58b5929**. Exact input blob ledger is below.
- **Work performed:** scoped source review, primary literature review, mathematical derivation and isolated scalar arithmetic. No repository experiment, native codec/FP8/T/quality job, server campaign or benchmark was run.
- **Write scope:** this report only. RESEARCH_CONTEXT.md, 00_core/, CURRENT.md and QUEUE.md are unchanged.

## 1. The single question and why it comes first

> Can an ordered, read-only raw W/R audit certify the storage operands of completed outputs without a pristine whole-group snapshot, and permit reuse of unaffected epoch rows after one qualified cell repair?

This is one composition question: what exactly does the audit certify across computation, repair and publication? The large-group handoff asks for guarantees together with total cost, rather than selecting G4/r2 or a particular checksum construction in advance. The newest CURRENT-linked queue entry, **EXP-20261017-01 (PROPOSED)**, now compares full replay against selective epoch patching. Its cell slice already requires all numerical epoch work before the post-audit, retained raw rows, one repair budget and a further full audit after recovery computation. Those requirements need a proof that also identifies their physical implementation obligations. [Priority handoff](../active/2026-10-13_group_size_guarantees_and_cost.md), [queue](../../30_experiments/QUEUE.md).

**Deduction:** under the stipulated sole, persistent stored-bit model, a full audit need not be an instantaneous snapshot to validate *earlier* operand reads. Per-location read ordering and persistence suffice. This can remove a logical need to retain a pristine GK-byte W copy solely for that certificate. A scan still costs O(GK) accesses, and actual raw visibility, ordering, retained outputs and matching repair kernels remain OPEN.

**Important limitation:** this is a storage-channel result. A negative W/R audit does not establish healthy MACs. A positive, uniquely supported sole-cell witness can establish the healthy-compute branch only under the current mutually exclusive cell/MAC model. Selective repair is eligible only when the retained values have the declared row-local dependency. None of this chooses D2, an FP8 code, a numerical threshold, or a usable OD-ECC budget.

The new contribution over the queue contract is an explicit causal proof, a distinction between historical output correctness and storage state at scan return, and a capture-consistency requirement for positive repair. In particular, separately rereading W to form different check equations can create a false location even with only one physical cell event.

## 2. What the sources establish

**Repository-backed facts / decisions.**

- The governing cell scope is raw single-cell/single-bit corruption of W/R after correct encoding. A manifested error persists through reads until genuine repair; recurrence is renewed exposure of the same cell/polarity after a correct rewrite. MAC faults are evaluated separately. x, metadata/scales, verifier, ordinary control/addressing and declared retained buffers require healthy/protected boundaries whose physical implementation remains OPEN. Selector/control faults, RowHammer, burst/multiple cells, permanent stuck storage and simultaneous cell+MAC do not become primary targets here. [Fault scope](../active/2026-10-10_fault_model_cell_scope.md), [CURRENT](../CURRENT.md).
- The October12 campaign is DONE. Its cell primary denominator is 244,480 policy records, with zero wrong publications/misrepairs and 5,376 terminal DUE records upon exhausted recurrence recovery. Its separate Stage0/K32 MAC pilot has 10,710 initial executions and 19,725 paired outcomes; six supported candidates have zero wrong publication, DUE and storage writes. These are exact-integer T=0 software observations, not physical failure rates or coverage of the new large-G selective policy. [Campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).
- Analysis tables also contain gates, controls and paired methods; their aggregate ACCEPTED/CORRECTED counts must not replace those primary denominators. The two manifests record base commit 0986bb0082688b6935cf4c05422f888e06e1c635 **plus dirty/untracked execution sources and hashes**. That base commit alone is not the complete executed tree. [Cell analysis / manifest](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md), [MAC analysis](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md); exact manifest paths are in the ledger.
- EXP-20261017-01 is a proposal, with no implementation, approval or results established by this review. Its analytical frontier is G={4,8,16,32,64,128,256}, with E={1,4} retained invocations in the cell slice. Its D2/raw-row comparator does not numerically consume R. Canonical R still requires independent raw storage observation. This restriction matters when calculating the invalidation set.
- FP8, checksum correction/retry and one generous preselected metadata T remain the research direction. Empirical FP correction, threshold calibration and task quality remain user-DEFERRED. The exact raw integer audit below supplies no FP8 tolerance result. [Threshold handoff](../active/2026-10-08_static_threshold_rangeguard_review.md), [priority handoff](../active/2026-10-13_group_size_guarantees_and_cost.md).

**Literature-backed facts, with limits.**

Patel et al., *Bit-Exact ECC Recovery (BEER)*, §§3.1–3.2, describes true/anti-cell encoding and repeatable, charged-to-discharged retention errors. This supports examining a fixed-polarity model. Its introduction also explains how on-die ECC changes externally visible error patterns. Therefore an audit of an ECC-corrected host view cannot simply be assumed equivalent to the raw image consumed by PIM. The paper does not establish PIEC raw access or a safe scan interval. [Primary paper](https://arxiv.org/pdf/2009.07985).

Qureshi et al., *AVATAR*, DSN2015, §§III.E–F and VI, observes changing retention states and a changing active population, and combines ECC-driven correction with refresh changes and scrubbing. A sole fixed weak cell is consequently an explicit scope assumption here; it is not a universal statement about VRT. Its measured/modelled cadence must not be transferred to a PIM epoch. [Author paper](https://memlab.ece.gatech.edu/papers/DSN_2015_1.pdf).

Chung et al., *Containment Domains*, SC12, §III, places detection after execution and before advertising outputs, and permits partial preservation and rematerialization. §III.C assumes detector support. This is useful architectural precedent for holding outputs tentative until validation, but does not prove the raw detector or the monotone-bit argument developed below. [Author paper](https://www.mbsullivan.info/attachments/papers/chung2012cds.pdf).

## 3. Model and assumptions used by the deductions

Let M⁰ be the correctly encoded physical W/R image for one group and its K columns. It is an analytical reference, **not a hidden pristine runtime oracle**. The runtime uses the stored redundancy and the declared trusted audit. Let y⁰_e=F(W⁰,x_e) be the healthy row function for invocation e.

Within one interval between qualified restoring writes:

1. **Sole bit and persistence:** either no mutation manifests, or one bit c changes at time τ to the fixed faulty polarity and remains changed. Reads do not toggle it, resample it or heal it.
2. **No erasure of history:** no explicit or hidden operation restores that bit between a relevant operand capture and its validating audit capture. Correcting scrubs, corrective reads, regenerated R, host reloads or other restoring writes cannot silently be inserted into this interval. Ordinary refresh behavior must satisfy the stipulated persistence model; no device behavior is inferred here.
3. **Same physical image:** the auditor observes the protected W/R image actually supplying the relevant PIM reads. A pristine cache/host mirror, a different version or a differently corrected view is insufficient.
4. **Complete, trusted validation:** the audit covers every allowed raw W/R bit, including physical sign/high bits, with healthy checked arithmetic, mapping, retained audit data and controller. Detection rejects every manifested sole-bit change. Repair additionally requires a unique legal one-bit reconstruction.
5. **Ordering:** each protected-value capture feeding retained current work precedes the audit capture of that location. Captured operand buffers subsequently remain normal/immutable. Completing and draining all current numerical work before starting the scan is a conservative sufficient implementation.
6. **Tentative state:** no output or dependent external side effect is released before the final gates succeed. Retained x, raw outputs and provenance survive until acceptance or terminal DUE.
7. **Composition:** a MAC protocol separately supplies its supported compute guarantee. Only a positive authoritative storage witness, together with the exclusive fault-family assumption, permits the healthy-compute inference for cell recovery.

These are explicit assumptions or proposed implementation obligations. None is established merely by a DONE software campaign, an API returning, a dtype label, an inactive injection, or a negative scan. Detection and repair authority are different strengths; an output residual near zero is not an independent raw-storage witness.

## 4. A sequential audit can certify historical operands

**Deduction T1 — clean historical storage certificate.**

Write A_c for the audit capture time of bit c, and U_{o,c} for any physical protected-value capture of c that can affect retained output/certificate o. A sufficient condition is

\[
\forall(o,c)\text{ actually used},\quad U_{o,c}\prec A_c,
\]

with no history-erasing write in the applicable interval. A global compute-complete/drain → audit-start barrier is stronger than necessary. An arithmetic operation may finish later if all its operands were already captured into healthy immutable buffers; issuing a command is not such a capture.

For a scan that captures each raw location once, its assembled image is

\[
\widehat M=
\begin{cases}
M^0,&\tau>A_c\text{ or no manifested event},\\
M^0\oplus e_c,&\tau\le A_c .
\end{cases}
\]

Although reads occur at different times, all other bits remain unchanged. Thus the assembled image is still pristine or differs at exactly c. By full sole-bit detection,

\[
\operatorname{Audit}(\widehat M)=\mathrm{CLEAN}
\Longrightarrow \tau>A_c \quad\text{(if an event exists)}.
\]

Every earlier U_{o,c} then preceded τ. All protected operands of the retained work were pristine when captured. This proves the storage-channel claim without requiring an instantaneous full-image snapshot.

**It does not prove M(t_return)=M⁰.** An event can occur after the audit reads c and before the scan returns. It could not have affected the already completed operand captures, but storage is now latent-dirty. Every later reuse needs its own applicable validation; a clean scan is not a perpetual storage-health certificate.

**It does not prove overall output correctness on a negative scan.** A MAC-only product-zero fault can return 0 for W=x=1 while W/R remain pristine and the raw audit is clean. The independent MAC guarantee remains necessary. A clean audit neither diagnoses a bad owner nor authorizes a storage write.

**Why the pre-audit alone is insufficient — in-scope witness.** W₁=1, x=1. Audit reads W₁=1; its bit0 then clears to 0; later healthy A and B both reload 0 and agree on 0. One stored-cell event suffices. A completed pre-audit, or an asynchronous compute submission followed by an overlapping scan, does not meet U≺A for the relevant computation. No selector or second fault is involved.

**Assumption boundary.** If a dirty bit can restore itself without a recorded write, a transient storage error could affect computation and disappear before A_c. That breaks persistence and this proof; it is not a newly added primary fault. Likewise two cells or simultaneous MAC+cell faults are outside this theorem's scope.

## 5. Instantiate the audit without assuming a native FP code

**Repository proposal being analyzed:** EXP-20261017-01 uses signed INT8 W and, column by column,

\[
P_k=\sum_{i=1}^{G}W_{ik},\qquad
Q_k=\sum_{i=1}^{G}iW_{ik}.
\]

Use two signed INT16 coefficients through G16; use signed INT16 P and signed24 Q from G32. All physical bits are decoded before widening, with checked exact INT64/BigInt arithmetic. This is the proposed integer reference, not a selected hardware encoding.

**Derived bounds:**

\[
-128G\le P_k\le127G,\qquad
-128\,G(G+1)/2\le Q_k\le127\,G(G+1)/2.
\]

At G256 these are P∈[-32768,32512] and Q∈[-4210688,4177792]; signed16 and signed24 respectively suffice. At G16, Q∈[-17408,17272] fits signed16; at G32 its minimum -67584 does not. Packing/padding rules are part of the representation and cost.

For a *single consistently captured column*, define

\[
s_P=\sum_i\widehat W_i-\widehat P,\qquad
s_Q=\sum_i i\widehat W_i-\widehat Q.
\]

A sole W-word numeric change Δ at i gives (s_P,s_Q)=(Δ,iΔ); a sole P change Δ gives (-Δ,0); a sole Q change Δ gives (0,-Δ). Each raw bit change in canonical two's-complement storage changes the represented integer by a nonzero signed power of two. There is no signed-zero or ignored padding alias in these declared full-byte formats.

Consequently a manifested sole-bit change is detected. For W, i=s_Q/s_P must be an exact legal integer; for R, the nonzero axis identifies the coefficient. Repair requires all of the following: the unique supported coordinate and amplitude, a legal reconstructed clean word/range, exactly one raw-bit reversal, and full exact validation of the candidate captured column. No modular division, rounded ratio, T tolerance, regenerated R or pristine oracle enters the authority path. Reject ambiguous or unsupported evidence without writing.

This establishes detection/localization **conditionally on one physical bit and the declared exact representation**. It does not grant safe two-symbol correction, arbitrary lane coverage, finite-field lifting, FP8 representation coverage or permission to convert a compute residual into a stored-word rewrite. The October8 full results already distinguish single-symbol code guarantees from correlated data/check common-mode failures. [Completed full results](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md).

### 5.1 Capture consistency matters especially for a positive diagnosis

**New implementation condition / PROPOSED:** capture each raw column's W and R bytes once into a healthy temporary buffer, and derive *all* equations, raw-bit/range checks and candidate validation from those same captures. Finish all K columns before granting any write. This is sufficient to preserve the one-bit-image premise of T1 and the unique-location argument. A mathematically equivalent coherent view would also suffice.

**In-scope counterexample to independently reread check passes.** Start with W=(0,0,0,0), P=Q=0. A P pass reads all zeros. W₁ bit0 then changes 0→1 and persists. A separate Q pass rereads W and obtains 1. Mixed syndrome (0,1) looks like a Q error -1; the tempting Q:0→1 repair is itself a plausible one-bit reversal. But actual current storage has syndrome (1,1), locating W₁. Writing Q would corrupt healthy redundancy.

A full candidate check against a consistently captured current column rejects that false Q candidate. Checking only the equations from the two inconsistent passes does not provide authority. Subsequent detection after the wrong write is too late to call the repair correct. This example concerns **positive localization**; with all computation before both scans and persistent storage, it does not refute the negative historical certificate.

A column buffer costs G+B_R bytes in the packed integer layout, where B_R is 4 or 5. At G256 it is 261 bytes plus accumulators, candidate/global status, metadata and control. Columns can stream and the first witness can be retained compactly; a complete pristine GK-byte matrix snapshot is not logically required. This is a feasibility proposal with access/protection costs, not a documented native buffer capability. Repeated target reads for readback are separate, explicitly charged phases.

## 6. Repair creates a new evidentiary interval

**In-scope stale-output witness.** W₁=1 becomes0, healthy computation returns0, a qualified repair writes1, and a later audit is clean. The old output remains0 rather than1. The write erased the evidence that the old computation saw the wrong operand. Readback, restored parity and healthy hardware cannot retroactively certify it.

Similarly, recomputing R=CW from dirty W can turn an originally invalid image into a valid but wrong codeword. Such regeneration is an algorithmic write, not a second physical initiating fault. It violates the no-history-erasure premise and the queue's explicit prohibition.

**Deduction T2 — selective replacement after an authoritative cell witness.** Let a positive full raw audit uniquely identify a W bit in physical row r, column k. Under the exclusive model and healthy audit assumptions this supplies the cell branch, hence healthy arithmetic. For each invocation e retain a raw row value v_ei. Require:

\[
v_{ei}\text{ is a raw return of }F_i(W_i,x_e),\qquad
\operatorname{Operands}(v_{ei})\subseteq W_i\cup x_e\cup\text{healthy state}.
\]

For i≠r, every W operand was pristine throughout the original interval. Thus every healthy raw A_i/B_i/query_i value is the same intended F_i(W_i⁰,x_e). Even if a cell-induced disagreement made a global selector blame a healthy owner, choosing among those unaffected equal values cannot change them. This is a value-invariance argument; it does not pretend the selector has no control dependence.

For row r, different invocations/copies may have seen different storage states. Invalidate **all E** retained row-r values and the decisions/certificates that relied on them. Do not infer safety from x_e,k=0: the reference may mask a particular numeric change, but future formats can introduce nonfinite behavior and the primary policy uses a conservative structural dependency.

After one correct repair and fresh readback/column verification, recompute a complete matching row r for every retained x_e; replace each old row value. Drain all actual patch operand reads and perform a **fresh full read-only W/R audit** before any release. No subsequent restoring write may erase recurrence evidence. Unaffected retained rows and postwrite replacement rows can then compose into the intended epoch result, provided the applicable MAC/numerical validity gates also succeed.

The retained unaffected rows span the repair write chronologically, but their physical operands are not written or corrupted; their earlier clean provenance survives. The replacement rows begin a new write-free evidentiary interval. This is why a whole-epoch replay is sufficient but not mathematically necessary for a strictly row-local raw interface.

### 6.1 When the dependency is larger than one row

The invalidation set is the transitive set of *consumed values*, not simply the physical row number:

\[
\mathcal I(c)=
\{o:\text{a pre-repair value reachable from dirty/written location }c
\text{ can affect }o\}.
\]

Retained cross-row algebraically corrected outputs are ineligible for the row-local proof. R-based correction, shared reconstruction, reductions and downstream normalization may spread the dependency. For example, normalizing all raw rows by a sum involving row r can affect every normalized output. Keep normalization tentative and rebuild it, or enlarge the recovery closure to G rows. This is ordinary program dataflow from one cell event, not a second fault.

The queue's R-only zero-replay case is narrower: D2 data rows never consumed R and retained outputs are raw row returns. Repairing R then needs no numeric replay for those data rows, but the raw final audit and storage repair still apply. An R-consuming checksum decoder must instead rebuild its dependent checks/decisions and possibly outputs. A dependency-aware full baseline can also skip R-only replay; it is not evidence of a selective speedup.

After any positive cell audit, discard cell-induced owner diagnoses and rebuild numerical certificates from valid raw records. A temporal change of W between A and B can make healthy owners disagree; it does not establish permanent hardware failure. Do not deconfigure a healthy owner based on that history.

### 6.2 Recurrence and bounded failure

The queue permits one qualified write and one bounded replay/patch round per epoch. A pre-audit repair already spends the write allowance; a later dirty post-audit must end DUE rather than silently start a fresh repair budget.

After a correct rewrite, a renewed exposure can corrupt the same cell/polarity again:

- Before readback/column verification: failed verification → DUE.
- After readback but before/during patch operand capture: the dirty bit persists to the final read-only audit → DUE; all outputs remain withheld.
- After the target's final audit capture: the already completed patch used pristine operands, so current output can be correct while storage is latent-dirty.
- After the first patched row MAC: do not write again before the final audit to remove evidence. A fresh scan is required even if every recomputed row looked plausible.

The final late event is not a current-output SDC. Record output correctness, last observed repair/readback success, and latent storage state separately in an outcome oracle. Runtime acceptance cannot consult a hidden end-of-trial gold image to repair an event it never observed.

This is conditional safety with bounded termination, not a guarantee that a weak cell heals, a particular epoch succeeds, or E invocations constitute a physical safe cadence. Permanent stuck storage remains outside the primary model.

## 7. Proposed controller architecture

This is an elaboration of the unapproved queue cell slice, **not an adopted PIEC controller**.

| State | Required evidence/action | Permitted transition |
|---|---|---|
| PRE_AUDIT | Full captured-column raw audit; no outputs released | Clean → RUN. Unique supported cell → one qualified repair if budget available. Unsupported → DUE. |
| PRE_REPAIR | Preserve physical neighbors; correct one word/bit; fresh readback + full target-column validation | Success → RUN with write budget spent. Failure → DUE. |
| RUN | Retain original E inputs and tentative raw rows; execute all required A/B/query work | Drain actual work → POST_AUDIT. No speculative publication. |
| POST_AUDIT | Independent full raw scan, same physical image, consistent captures | Clean + applicable compute/validity evidence → RELEASE. Unique cell + remaining budget → INVALIDATE. Otherwise → DUE. |
| INVALIDATE | Determine complete dependency cover; clear obsolete owner/correction decisions | Eligible S1/S4 or predeclared F1/F2 within remaining budget → REPAIR. Unsupported closure → DUE. |
| REPAIR | One qualified corrective write, neighbors preserved, fresh readback/full column verification | Success → PATCH. Failure → DUE. |
| PATCH | Recompute all invalidated rows using matching kernels and retained x; replace old values, rebuild derived decisions | Drain → FINAL_AUDIT. |
| FINAL_AUDIT | Fresh full read-only raw scan after patch, no evidence-erasing rewrite | Clean + all validity gates → RELEASE. Any failure → DUE, no second write. |
| RELEASE / DUE | Commit accepted current outputs, or withhold whole tentative epoch and record failure | Terminal for this epoch. |

A positive pre-audit repair does not require an extra post-patch scan before RUN merely because a write occurred: the ordinary numerical work follows that write and the original post-audit certifies it. A **late dirty post-audit** does require the additional final scan after replacement computations. Readback/full column verification cannot substitute for that scan.

The conservative global drain includes all relevant native/DMA operand fetches, D2 recovery queries and epilogues that reread protected storage. A call's nominal completion or cancellation must have documented semantics; charge submitted/in-flight/canceled tile work actually executed. Per-word last-use tracking could weaken the barrier, but requires a separate correct schedule certificate. Do not invent a late recovery query using a second fault when the sole initiating fault cannot reach that query.

The trusted audit can stream one captured column at a time. Keep all tentative outputs and enough original x for replay; do not publish unaffected rows early if whole-epoch acceptance remains the contract. The audit buffer and the output/input retention serve different purposes.

**Physical feasibility remains OPEN:** raw PIM-equivalent reads, coherent capture, ordering/drain, word/write-unit access, neighbor preservation, protected audit/retention memory and dispatch of an exactly matching one-row or four-row kernel. This report does not add selector-fault guards or assert a new native command. If these capabilities are unavailable, preserve full discard/replay or another already eligible comparator; the mathematical possibility does not establish implementation support.

## 8. Cost at every G: saved replay does not remove the audit

Use the queue's exact integer layout, K=32 and E=4 only for the following scalar comparison. No timing or energy is inferred. Let

\[
B_R(G)=4\ (G\le16),\quad5\ (G\ge32),\qquad
L=(G+B_R)K .
\]

L is a logical minimum full raw read; physical bursts, gather/alignment, transport, metadata and audit arithmetic add cost. The clean epoch has **2L** pre/post bytes. A late positive post-audit followed by repair and patch has **3L**, plus actual local verification/readback/write/neighbor traffic. A pre-audit repair that succeeds before RUN still has 2L original scans; it does not automatically incur the third scan.

For a W-row repair, incremental recovery work is

\[
D_{\mathrm{F1}}=EG,\quad D_{\mathrm{F2}}=2EG,\quad
D_{\mathrm{S_h}}=Eh,\qquad
P=D\,K ,
\]

in row dots D and products P, with h∈{1,4,G}. S4 repairs the full aligned four-row tile. SG equals F1 in its recomputation term. F1 uses the **same positive exclusive cell witness** as S1/S4, hence the same healthy-compute premise; it is the fair simpler compute baseline. F2's duplicated replay remains a separately charged comparator.

| G | R bytes/column | R/W payload | One full audit L, bytes | Late branch 3L, bytes | F1 E4 products | S1 / S4 E4 products |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 100% | 256 | 768 | 512 | 128 / 512 |
| 8 | 4 | 50% | 384 | 1,152 | 1,024 | 128 / 512 |
| 16 | 4 | 25% | 640 | 1,920 | 2,048 | 128 / 512 |
| 32 | 5 | 15.625% | 1,184 | 3,552 | 4,096 | 128 / 512 |
| 64 | 5 | 7.8125% | 2,208 | 6,624 | 8,192 | 128 / 512 |
| 128 | 5 | 3.90625% | 4,256 | 12,768 | 16,384 | 128 / 512 |
| 256 | 5 | 1.953125% | 8,352 | 25,056 | 32,768 | 128 / 512 |

At G256,E4,K32: F1 is 1,024 row dots/32,768 products; S1 is 4/128; S4 is 16/512; F2 is 2,048/65,536. Every late branch still includes **25,056 logical full-audit bytes**, plus the local repair phases. Initial A/B/query work is additional and common only when the paired initial observations/schedule truly match. Original checks and recovery decisions cannot be omitted from the ledger.

The packed raw audit buffer proposal needs at most 261 column bytes at G256, versus8,192 W bytes for a full protected W staging image, or 8,352 bytes including this R. Neither figure includes protection, alignment, coefficients, indexes or working arithmetic. A full snapshot remains an option with its own capture/copy/audit/use costs, rather than a mandatory feature inferred from an audit-to-use counterexample.

Retained outputs can dominate the column buffer. One INT32 selected raw value per row for G256,E4 costs4EG=4,096 bytes; four original INT8 x vectors add EK=128 bytes. These are **lower components**, not total storage: retaining both A and B costs8EG=8,192 output bytes, with unequal alternatives, query records and ownership/decision metadata charged as actually retained. Discarding alternatives changes recovery eligibility; no unexplained free retained state is assumed.

The selective advantage relative to F1 requires

\[
T_{\mathrm{replay}}(G,E)-T_{\mathrm{patch}}(h,E)
>
T_{\mathrm{extra\ selective\ dispatch/retention/decision}},
\]

when audit/repair phases are identical. If a candidate adds scans, copies or transfers beyond the baseline, include them on the right. Products and bytes have different units; row counts alone cannot evaluate this inequality. Increasing E amortizes scans per invocation but increases held state, latency and exposure duration. No E or G here establishes a physical recurrence rate, reliability target or safe cadence.

For R-only D2 storage damage, a dependency-aware F1 can also do zero data replay. Compare identical validity and observation conditions; do not advertise an S1 speedup over an unnecessarily replaying baseline.

## 9. Assumptions and unresolved risks

| Item | Present basis | Consequence / unresolved question |
|---|---|---|
| Sole persistent raw bit | Current user scope, not measured device statistics | T1/T2 are conditional; VRT literature supplies no universal single-cell interval. |
| Actual raw image visible to audit | Assumption; native support OPEN | Cached or on-die-corrected views can invalidate physical equivalence. Need documented data path before a hardware claim. |
| No hidden restoration | Persistence contract; implementation OPEN | A corrective scrub/read or R regeneration can erase evidence of a wrong retained output. |
| Consistent audit capture | New explicit sufficient proposal | Separate reread passes can give a false positive location. Capture-once/equivalent consistency must be checked before write authority. |
| Full raw representation coverage | Proven here for declared exact packed integer reference | FP8 R format, sign/NaN/padding equivalence and any tolerance audit require their own proof; no deferred codec run was restarted. |
| Unique repair and actual write unit | Exact candidate conditions + existing software invariants | Native units, neighbors, readback and trusted repair engine remain unverified. |
| Row-local retained raw values | Queue restriction, healthy-program assumption | Cross-row corrections/normalization or unmatched kernels expand closure; one-row replay may be ineligible. |
| Compute correctness | Separate MAC mechanism; positive cell witness only within exclusive model | Negative storage audit alone never makes arithmetic safe. Simultaneous faults remain outside scope. |
| Protected x/metadata/audit/buffers | Explicit boundary assumption | Implementation/capacity cost is not zero or already available OD-ECC space. |
| Budget and release discipline | Queue proposal, bounded state machine above | Recurrent failure must withhold outputs and terminate DUE; no repair loop or fault-label branch. |
| Native matching and drain | OPEN | Smaller patch call must preserve native arithmetic/rounding/epilogue and raw serialization; a more accurate result is not automatically matching. |
| Latent-after-read event | In-scope temporal outcome | Current result may be right while current storage is dirty; future reuse still needs validation. |
| Cost | Scalar dimensions only | Scan/gather/buffer/dispatch costs may outweigh saved replay. No speed/energy/area claim. |

## 10. Narrow handoff for the next pass

**PROPOSED analytical target, not execution approval:** attack T1/T2 and the state transitions before broadening candidate codes or fault scope. Use the existing EXP-20261017-01 chronology/dependency contract; this report does not create another campaign or modify that queue item.

The most discriminating checks are:

1. Classify every protected operand capture, not just the command issue/return, against its audit capture. A clean pre-audit followed by a later dirty reload must fail the historical certificate.
2. Preserve the in-scope split-P/Q sole-cell witness. A false R candidate must be rejected before any write using a consistent captured image.
3. Preserve the repair-erases-history witness. Clean readback plus stale row output must fail; recomputation must replace all E affected rows.
4. Compare events before computation, between A/B, after all computation but before audit, and after the target audit read. The last case must separate correct current output from latent storage; it must not trigger a hidden gold-assisted repair.
5. Apply same-cell recurrence after readback and during patch, then after final target audit read. No second write; prior/during-patch recurrence must be observed or end DUE, while a genuinely later event cannot be charged as current-output corruption.
6. Include a MAC-only wrong result with pristine W/R. A negative audit must not waive independent numerical protection or authorize a write.
7. Reject row-local eligibility for retained cross-row corrected/normalized values or unmatched patch kernels, and compare F1, F2, S1, S4 and SG with the same full-audit and budget costs.

**Decision that could change:** whether an ordered streaming raw audit plus selective replacement is a viable low-storage comparator for large G, or whether raw visibility, dependency closure or real dispatch cost requires full replay/staging. The proof supports further consideration of this comparator under explicit conditions; it does not adopt it or settle the current checksum/FP8/T architecture.

## 11. Reproducibility and source discipline

Only isolated JavaScript scalar arithmetic was evaluated in this pass: the seven G rows in §8, P/Q extrema and the small hand-constructed witnesses. No file from the experiment implementation was executed, no random sample was generated, and there is no new campaign denominator or empirical zero-SDC claim. Independent mathematical and architecture reviews checked the causal argument, negative/positive distinction, dependency closure and cost labels.

Required sources were read first: RESEARCH_CONTEXT.md, every file in 00_core/ and CURRENT.md. The group-priority handoff was then read first among linked inputs. Further repository reads were restricted to CURRENT's named handoffs/experiments/summaries and their expressly delegated completed analysis/provenance. The queue's new EXP-20261017-01 section was read in full; older already reviewed inputs were reconciled by unchanged blob identity. Its links to the October17 nightly sequence were not followed for this pass. No repository-wide tree/history scan, unrelated meeting read or unlinked design/reference traversal occurred.

The ledger below records the exact main blobs underlying the review. Main was rechecked before publication. The report's resulting commit and exact main readback are verified by the task's write receipt; that future commit is not invented inside this precommit artifact.

| Input | Path on main | Blob SHA |
|---|---|---|
| R01 | [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| R02 | [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| R03 | [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| R04 | [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| R05 | [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| R06 | [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| R07 | [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| R08 | [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| R09 | [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| R10 | [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `49065a2a9cb93e3b355e48064f390c9760fc1d02` |
| R11 | [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| R12 | [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](../../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| R13 | [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](../../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| R14 | [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](../../10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| R15 | [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| R16 | [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](../../10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| R17 | [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](../../10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| R18 | [10_workspace/active/2026-10-08_repository_audit.md](../../10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| R19 | [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| R20 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| R21 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| R22 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| R23 | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| R24 | [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](../../30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |
