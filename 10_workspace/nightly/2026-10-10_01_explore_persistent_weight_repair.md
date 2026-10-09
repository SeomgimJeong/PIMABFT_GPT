# PIEC Explore — Persistent weight repair with fallible checksum storage

- Date: **2026-10-10 (Asia/Seoul)**; scheduled Explore pass.
- Repository: **SeomgimJeong/PIMABFT_GPT**, read/write **main** only.
- Source main head observed before analysis: **dbf99bef46be83155ddfa8ba39678762c59f74cd**.
- Status: **EXPLORATORY**. All mechanisms and experiment extensions introduced here are **PROPOSED**, not adopted decisions or implementation results.
- Primary question: **Can PIEC safely restore persistently corrupted stored weights when OD-ECC is removed and checksum storage is itself fallible, rather than repeatedly correcting individual outputs?**

## 1. Decision-relevant answer

**Inference:** the current checksum-correction/retry direction does not yet establish stored-weight repair. Output correction restores one observation, whereas storage repair must restore the intended weight representation and matching checksum generation, write it to usable storage, and verify what subsequent execution consumes. Retrying unchanged damaged storage is not a repair mechanism.

The most useful next baseline is **independent original-weight reload plus verified publication**. A second candidate is local reconstruction using an exact storage code whose data/checksum fault domains and raw-value lifting are proved. Both need an information-bearing restoration source; a digest can validate a candidate but cannot reconstruct arbitrary lost bytes. Numerical ABFT checks remain valuable for compute errors, but code consistency alone cannot establish that the stored model is the intended model.

This is the highest-priority gap because removing OD-ECC makes stored-state reliability part of PIEC's responsibility. The current queue already proposes faultable checksum recovery and intended-state guards; neither proposal establishes a completed persistent storage-repair path. A full MAC-lane recovery demonstration would still leave this gap if it repaired outputs while damaged weights persisted.

Here, **persistent corruption** means a changed DRAM image that survives ordinary retries. A permanent bad cell/read path is a stronger fault and may require relocation or fallback. “Restored storage” is a verified image at a stated time under a declared fault model; it does not imply nonvolatile crash/power-loss durability.

## 2. Source-backed state and scope

**Repository facts / user-selected boundaries.** [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/RESEARCH_CONTEXT.md), [CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/CURRENT.md) and the [static-threshold review](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) require ABFT/checksum correction with retry for uncertain cases, explore replacing OD-ECC and reusing redundancy, retain FP8 as the research direction, and exclude RowHammer. A full MAC-lane fault is a protection goal, not a proven guarantee. The initial two high-precision checksums do not settle final precision, group size or physical placement.

The confirmed numerical policy uses **one preselected metadata acceptance threshold T**. Below or at T, use the output; above T, attempt checksum correction and retry if uncertain. Runtime mean/variance threshold generation and RangeGuard representative replacement remain excluded. FP profile values, quality effects and correction calibration remain **deferred by the user**; none is executed or approved here.

**Repository evidence.** The [full campaign synthesis](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) reports operation-level integer fault propagation and exact/finite-field decoder tests. Its conditions include ideal independent checksums in the propagation model. Actual retry, persistent stored-weight restoration, physical checksum placement, FP calibration and end-to-end quality are outside the demonstrated scope. Its raw-integer versus field-residue warning remains relevant; sample classifications are not device fault rates.

**Fresh queue evidence.** [QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/QUEUE.md) now contains:
- **EXP-20261009-01**, faultable checksum schedules and completed fixed-lane recovery, **PROPOSED**.
- **EXP-20261009-02**, intended operand and retained-observation integrity, **PROPOSED**. This specifies an independently retained original reference, SHA-256 guards, version binding, check-to-use intervals, reload/reset and persistent-delivery failure controls.

These are plans, not executed evidence. This report extends the second proposal from identity checking to reconstruction and safe storage publication. CURRENT does not link the October 9 report bodies; those bodies were not fetched during this pass. The queue entries themselves supply the authorized current evidence.

**Read boundary.** Required context/core/CURRENT were read first on main, followed by the explicitly linked workflow, active notes, queue, October 8 reports, campaign README and its authorized linked analyses. No repository-wide rescan, unlinked meeting history or simulator source scan was performed. No canonical file or queue entry is changed by this Explore pass.

## 3. Mathematical separation: stored state versus observed output

**Derived exact model.** Let the intended generation have
\[
W\in\mathcal D^{m\times k},\quad R=CW,\quad C\in\mathcal D^{r\times m}.
\]
Stored corruption is
\[
\widetilde W=W+\Delta W,\qquad \widetilde R=R+\Delta R.
\]
Define the full stored-state syndrome
\[
S=C\widetilde W-\widetilde R=C\Delta W-\Delta R
\quad\in\mathcal D^{r\times k}.
\]
For one input and faulty computation,
\[
\widehat y=\widetilde W x+u(x),\qquad
\widehat z=\widetilde R x+v(x),\qquad
s(x)=C\widehat y-\widehat z=Sx+Cu(x)-v(x).
\]
A floating-point implementation additionally has normal arithmetic discrepancy and possible checker faults. These equations are an exact-arithmetic correctness model, not an established FP8 implementation.

For a single damaged weight row, \(\Delta W=e_i d^\top\), and healthy R,
\[
S=c_i d^\top,\qquad s(x)=c_i(d^\top x)
\]
when compute/checker paths are healthy. A single-output decoder may recover the scalar \(d^\top x\). **It does not recover the k-entry row d, nor modify the damaged weight bytes.**

### 3.1 One input, or repeated identical inputs, cannot identify a damaged row

Knowing \(d^\top x=\delta\) gives one equation. For nonzero x, there are k−1 unconstrained dimensions in the real-valued row error. Repeating the same x adds no independent equation.

With probe inputs \(X=[x_1,\ldots,x_n]\), storage-only residuals are \(SX\). For arbitrary S,
\[
SX=0\Rightarrow S=0\quad\text{if and only if}\quad
\operatorname{rank}(X)=k.
\]
This statement requires exact arithmetic and healthy measurement paths. Ordinary workloads need not span the full input space; arbitrary compute faults can mimic a storage syndrome even across spanning probes. A trusted full-storage scan or independently validated storage read is therefore needed before diagnosing a weight-write target.

**Exact witness:** a damaged row \(d=(1,-1)\) is invisible for \(x=(1,1)\): \(d^\top x=0\). It changes the result by 1 for \(x=(1,0)\). An accepted or even exact current output does not certify healthy storage.

### 3.2 Even complete storage consistency is not original-state identity

For \(m>r\), nonzero vectors can lie in \(\ker C\). With the two checksum rows \(C_0=(1,1,1,1)\), \(C_1=(1,2,3,4)\), the vector \(a=(1,-2,1,0)^\top\) satisfies \(Ca=0\). A changed matrix \(\Delta W=aq^\top\) and healthy R has \(S=0\), so every input passes this relation despite the changed weights.

More generally,
\[
\Delta R=C\Delta W\quad\Rightarrow\quad S=0
\]
for any \(\Delta W\). Regenerating R from dirty W creates precisely this coherent wrong generation. Full-rank probes cannot distinguish it from the intended generation. An independent original reference or a justified bound excluding that codeword transition is indispensable.

### 3.3 Never feed an output correction back into weights without diagnosis

A transient MAC error \(\delta e_i\) on healthy W is observationally compatible with a stored-row error satisfying \(d^\top x=\delta\). Updating
\[
W_i\leftarrow W_i-\delta x^\top/\|x\|^2
\]
would corrupt healthy weights in the transient-compute case.

Even a real damaged row cannot be safely repaired by this underdetermined update. For \(d=(a,0)\), \(x=(1,1)\), subtracting the guessed vector \((0,a)\) leaves \((a,-a)\): the current output is repaired, but the stored error persists. Dividing a scalar correction by one activation component has the same identification problem.

**Proposed rule:** output correction may finish a permitted output-recovery decision, but it supplies no authority to mutate W. Storage diagnosis and restoration are separate operations.

## 4. Exact storage coding: what existing R could and could not supply

**Derived conditional model.** Treat each column of
\[
A=\begin{bmatrix}W\\R\end{bmatrix},\qquad
H=[C\mid-I_r]
\]
as a systematic codeword: \(HA=0\). A full scan yields \(H\widetilde A=S\). Stored checksum rows are code symbols and faultable, not trusted constants.

If exactly one augmented logical row j is damaged,
\[
\widetilde A-A=e_j d^\top,\qquad S=h_jd^\top.
\]
Nonzero, pairwise nonproportional H columns identify the row from any nonzero syndrome column; choosing a nonzero component of \(h_j\) then recovers each \(d_\ell\). Correcting \(\widetilde A_j-d^\top\) reconstructs the row in the **same arithmetic domain**. Silent columns with \(d_\ell=0\) need no correction.

Rank is evaluated over the declared field, or over the rational embedding for exact integer comparisons. Finite-field guarantees refer to residues unless a separate lifting contract establishes raw values.

For universal correction of t unknown logical row domains, every set of at most 2t columns of H must be independent. This follows because two different t-row error explanations differ on at most 2t rows. Shared row support over many weight columns does not remove the worst case: all row-error vectors can be proportional.

| Conditional code property | Safe algebraic capability |
|---|---|
| r=2, every H column pair independent | One unknown augmented row correction; two independently known erasures |
| r=3, every H column triple independent | One unknown row correction and detection/rejection of two-row errors by a bounded one-row decoder |
| r=4, every H set of four columns independent | Universal two unknown row correction |
| Independently known q erased rows, rank \(H_J=q\) | Reconstruct those rows; requires trustworthy location information |

These are candidate exact-code guarantees. A checksum count alone does not prove the corresponding H property, and three/four checksums are not adopted project decisions. Cauchy constructions provide an established systematic MDS baseline: all square minors of C are nonsingular, yielding the required full-codeword independence. This is standard coding theory, not a PIEC novelty claim. [Blömer et al., *An XOR-Based Erasure-Resilient Coding Scheme*, Theorems 2.2 and 5.2](https://www.cs.utexas.edu/~diz/pubs/erasure.pdf).

### 4.1 Fallible R can turn a repair into a wrong, code-valid model

Use \(C_0=(1,1,1,1)\), \(C_1=(1,2,3,4)\), intended W=0 and R=0. For one weight column, corrupt data row 1 to 4 and checksum row 0 to 3:
\[
\widetilde W=(4,0,0,0)^\top,\quad
\widetilde R=(3,0)^\top,\quad
S=(1,4)^\top.
\]
That syndrome looks exactly like a sole data-row-4 error of +1. A single-row decoder subtracts 1 from row 4:
\[
W_{\rm candidate}=(4,0,0,-1)^\top,\qquad
CW_{\rm candidate}=(3,0)^\top=\widetilde R.
\]
It passes **full storage checksum revalidation**, yet the original W was zero. All shown weights fit the INT8 reference range. Thus “recheck the same checksums after repair” does not validate intended-state restoration when the assumed one-row fault bound is violated. A trusted original-byte comparison/guard rejects this candidate.

### 4.2 Logical storage rows must be tied to physical fault footprints

A logical W row is not automatically a DRAM row, ECC codeword, bank or lane. Let \(J_f(\ell)\) name the augmented code symbols affected in weight column \(\ell\) by physical fault f. The storage-code proof must hold for those supports, including checksum storage and the scan/read path. A single physical event may affect several logical rows; a MAC lane fault is a computation fault and does not itself identify a damaged memory row.

Known erasures require independent diagnosis or a trustworthy original block manifest. A location guessed from an output syndrome is not independent erasure information. Performing the storage scan through the suspect PU can add compute faults and invalidate \(S=H\widetilde A\). Controller/host exact scans are a proposed measurement path, whose health and access to the actual cells remain assumptions.

## 5. Arithmetic contract: reconstruct the original symbol, not merely an error residue

### 5.1 Bounded INT8 storage admits intended-value lifting

**Derived comparison model, not a replacement for FP8.** With intended integer weights in \([-127,127]\), reduction modulo p=257 is injective on the 255 allowed values. After an exact storage decoder determines the intended residue
\[
w^*=(\widetilde w-\delta_{\mathbb F})\bmod257,
\]
lift **w\*** into that interval. Residues 128 and 129 have no allowed lift and must be rejected.

Do not first center the field error and subtract it as an ordinary integer:
\[
w=-127,\quad\widetilde w=127,\quad
\delta=254\equiv-3\pmod{257}.
\]
Subtracting −3 gives 130, the wrong integer. The intended residue 130 instead lifts uniquely to −127. This distinction can fix bounded stored-weight reconstruction after the code has actually identified the correct intended residue; it does not cure miscorrection outside the fault bound.

**Lightweight check executed in this pass:** enumerate every original/stored pair in \([-127,127]^2\), compute its exact field error, then compare intended-value lifting with centered-error subtraction.

| Check | Result |
|---|---:|
| Enumerated pairs | 65,025 |
| Incorrect intended-value lifts | 0 |
| Incorrect centered-error integer subtractions | 16,002 |

The second count also follows analytically from
\[
2\sum_{d=129}^{254}(255-d)=16{,}002.
\]
This is an exhaustive tiny arithmetic check over the stated interval, not a fault campaign or physical reliability rate. It assumes the correct error residue is supplied; it does not test decoder identification. Corrupted values outside the enumerated interval were not part of this pair-count check.

A reproduction of the enumerator is:

~~~javascript
const p = 257, mod = x => ((x % p) + p) % p;
const lift = residue => {
  const candidates = [];
  for (let w = -127; w <= 127; ++w)
    if (mod(w) === residue) candidates.push(w);
  return candidates;
};
let pairs = 0, intendedFailures = 0, centeredFailures = 0;
for (let original = -127; original <= 127; ++original) {
  for (let stored = -127; stored <= 127; ++stored) {
    ++pairs;
    const delta = mod(stored - original);
    const centered = delta <= 128 ? delta : delta - 257;
    const candidates = lift(mod(stored - delta));
    if (candidates.length !== 1 || candidates[0] !== original)
      ++intendedFailures;
    if (stored - centered !== original) ++centeredFailures;
  }
}
// pairs=65025, intendedFailures=0, centeredFailures=16002
~~~

### 5.2 A small storage field does not protect a wide integer output automatically

**Derived counterexample:** let one stored weight row change by \(d=(2,3)\) and use \(x=(127,1)\). Intended weights zero and changed weights (2,3) both fit the reference INT8 range. The integer output error is
\[
d^\top x=257,
\]
which is zero modulo 257. A modulo-only runtime checker misses it; an exact-wide integer checker with healthy checks detects it. Thus a field large enough to represent one weight symbol need not represent an accumulator error.

For the four-row sum/weighted checksum example, intended raw integer checksum ranges are respectively \([-508,508]\) and \([-1270,1270]\). GF(257) does not uniquely encode either complete raw range. Injective intended-checksum lifting would require \(p>1016\) and \(p>2540\), respectively. A raw checksum changed by +257 is invisible to a residue-only audit.

Possible **PROPOSED** contracts are:
- Protect raw integer R in a sufficiently wide exact representation/code.
- Store separate canonical field checks, reconstruct bounded W, then generate raw numerical R from **verified original W** with the fixed original recipe.
- Reload the original W/R pair and validate both against the intended version.

These choices have different representation and hardware costs. Canonical GF(257) symbols need nine bits; they are not eight-bit FP8 weights or free spare bits.

### 5.3 FP8 numerical equality is not byte identity

**Literature fact:** Micikevicius et al., *FP8 Formats for Deep Learning*, arXiv:2209.05433v2 (2022-09-29), Section 3/Table 1, specifies sign/exponent/mantissa encodings for E4M3 and E5M2 with different ranges and special-value conventions. [Original v2 paper](https://arxiv.org/pdf/2209.05433v2).

**Inference:** numerical \(R=CW\), especially with rounded check generation, is not automatically a lossless code for original FP8 bit strings. Signed zero, special-value handling, scaling and conversion rules can matter independently of a numerical residual. “Recovered value,” “same FP8 byte” and “same intended quantized generation” must be separate assertions.

A **PROPOSED** alternative is an exact byte-storage code for the weight payload B, with its own parity P, alongside numerical ABFT R. A suitable finite field can encode byte symbols losslessly, but P need not equal R; parity/checksum layouts, metadata and fault domains must be protected and generation-bound. This abandons the assumption that one checksum allocation necessarily provides both exact storage reconstruction and numerical compute checking. No additional parity allocation or OD-ECC space access is established.

## 6. Architecture: a repair transaction with an explicit source of original bytes

### 6.1 Candidate restoration paths

| PROPOSED path | Restoration content | Required evidence | Main unresolved cost/risk |
|---|---|---|---|
| A. Version-matched original reload | Independently retained original W and matching R/recipe | Original reference identity, trusted transport, staged physical readback | Host transfer, clean destination, trusted controller/reference |
| B. Reconstruct from existing R | Exact full-storage code redundancy | Mapped correction bound, correct arithmetic/lifting, trusted scan, original-generation validation | R faults, numeric/bit mismatch, multi-row aliasing |
| C. Separate byte storage code plus numerical R | Exact byte-code redundancy or original reload | Byte-code fault bound, version consistency, protected numerical R | Extra storage and accesses; no demonstrated redundancy budget |

**Inference / recommendation for comparison:** A is the clearest correctness baseline. B is worthwhile only where it proves lower-cost exact restoration under realistic shared data/checksum faults. C makes the storage/computation contracts explicit but may defeat the hoped-for redundancy reuse. None is selected as the final PIEC architecture.

The queue's independent SHA-256 reference is a validation mechanism for these paths, not itself a repair payload. Without correct code redundancy or original bytes, recognizing corruption cannot reconstruct an arbitrary row. Hash equality is conditional on the reference and checking path being intact and on the stated collision model; no unconditional \(2^{-256}\) arbitrary-fault coverage claim is made. A trusted direct byte comparison gives deterministic equality of the compared images, but still depends on truthful reads and comparison.

### 6.2 PROPOSED state machine

~~~text
ACTIVE(v)
  -> SUSPECT(v): output recovery may run; never infer W writeback from delta alone
  -> QUIESCED(v): stop affected new uses; drain/invalidate old observations
  -> CLASSIFIED(v): validate live bytes/metadata through an independent path
  -> STAGED(v, destination): reconstruct or reload version-matched content
  -> READBACK_VERIFIED(v, destination)
  -> ACTIVE(v, destination): publish one complete descriptor and reset/retry work

Any unresolved identity, readback, publication or repeated delivery failure
  -> remain unpublished; exclude suspect storage or use trusted fallback/fail.
~~~

“v” identifies immutable intended content, while a separate repair/publication epoch identifies placement changes. A placement-only repair must preserve the original model version. The queue's model/W/R/tile/input/config/profile/pass/mapping fields are useful starting points; the following transaction details are new proposals.

1. **Quarantine the affected unit.** Preserve diagnostic evidence and declare the storage state unknown. A correction that produces a valid output is not a storage-health certificate. Isolate by protected tile/block rather than assuming a lane alarm names a DRAM row.

2. **Classify before writing.** Read actual W, R and the version/layout/check-generation metadata independently of the suspect compute path. If they match the intended state while computation failed, pursue compute-path recovery without changing weights. A hash mismatch diagnoses “different bytes,” not which physical component failed. If every available read path is suspect, storage diagnosis remains unresolved.

3. **Materialize a candidate original generation.** Obtain W from independent original bytes or a proved correcting code. Obtain R from the original matched payload or a trusted fixed recipe applied only after W is verified original. Preserve the original expected reference; never make dirty W, a corrected output, or newly computed dirty-state R the reference. Verify unaffected blocks too if selecting a partial restoration unit.

4. **Stage an inaccessible replacement.** Prefer a destination outside the suspect physical fault domain. Write W, R, layout, precision/scales, C identifier, intended version and metadata together while the destination remains invalid to readers. Staging capacity, allocation control and fault-domain separation are architectural assumptions, not demonstrated LPDDR6 features.

5. **Verify fresh physical readback.** Compare the complete staged payload/metadata with the intended reference, plus the relevant exact coding invariants where applicable. A write buffer/cache echo is not evidence about DRAM cells. Record which path, addresses and mapping were read. A controller path can pass while a faulty PIM internal read/PU still delivers corrupted values; that failure belongs in the acceptance contract.

6. **Publish one generation descriptor.** After validation, switch a trusted descriptor binding W, R, representation, coefficient/profile identifiers and physical mapping. Readers must observe the complete old or complete new placement, never mixed W/R generations. If no atomic descriptor update exists, quiescence plus a protected invalid/valid protocol must supply equivalent exclusion. Old readers drain before old storage is retired. The descriptor/publication logic itself is part of the assumed trusted boundary.

7. **Reset and retry from intended inputs.** Invalidate affected accumulators and retained observations; bind input epoch and profile to the restored generation. A retry reads original inputs and the published image. Post-readback faults remain possible, so continued ABFT and relevant structural guards still matter.

8. **Bound recurring failure.** Failed readback never publishes. If the same cell/read domain repeatedly fails, overwriting it does not establish hardware repair. Exclude/remap it, move work to a justified healthy path, or report failure. Retry count, spare availability and fallback behavior remain open; no independent-retry success probability is assumed.

### 6.3 Preserve the single numerical threshold

The existing single metadata T still controls numerical output acceptance/correction. Byte identity and version consistency are **structural requirements for a storage repair/publication transaction**, not a second numerical/task threshold.

Residual \(\le T\) may accept an output whose stored bytes differ from the original; even residual zero can do so by Section 3. No promise is added that all storage corruption initiates an alarm. Independent load-time, periodic or repair-time storage guards could detect inactive faults, but their cadence and cost are new proposals. Whole-weight hashing on every execution is not assumed free or adopted. No runtime input-statistics threshold generation, new T calibration or deferred FP campaign is introduced.

## 7. Primary literature: what carries over, and what does not

**Source-backed precedent — stored checks can be fallible, and reconstruction needs redundancy.** Xu et al., *NOVA-Fortis*, SOSP 2017, Sections 4.2–4.3, protects metadata with replicated CRC-bearing copies and uses duplicated CRC32 plus RAID-4 parity for file data. It validates reconstruction using checksums; recovery depends on the other strips being intact. Copy-on-write data/checksum/parity become visible through an atomic log append. [Original author paper](https://cseweb.ucsd.edu/~swanson/papers/SOSP2017-NOVAFortis.pdf).

**Inference:** detection, reconstruction, reconstruction validation and publication should be separate PIEC operations. NOVA-Fortis is a filesystem for persistent memory, not a PIM protocol. Its platform atomicity, recovery guarantees or overheads do not establish PIEC hardware support or cost. The proposed DRAM publication state machine does not assume persistent-memory instructions.

**Source-backed PIM context.** Jung, Lee and Erez, *ECC Enabled Reliable and Performant Processing-in-Memory*, ISCA 2026, pp. 131–146, DOI 10.1109/ISCA66397.2026.00025, describes bank-PIM multi-bit detection, rank-level correction and Codeword Flip for VRT recurrence in its institutional abstract. [Author institutional record](https://cris.technion.ac.il/en/publications/ecc-enabled-reliable-and-performant-processing-in-memory/).

**Verification boundary:** the full original paper was not accessible in this pass, so exact corrected-data writeback/retry command sequences are not attributed to it as freshly verified facts. Its ECC-based architecture is a reference, not an adoption of OD-ECC as PIEC's primary mechanism. The repair transaction in Section 6 is this report's proposal.

**Source-backed hidden-parity caution.** Patel, Shah and Mutlu, *BEER*, arXiv:2009.07985v1 (2020-09-17), explains the hidden on-die ECC interface of the studied DRAMs and infers its function from externally observed behavior; internal check bits and syndromes are unavailable through that interface. [Original version](https://arxiv.org/pdf/2009.07985v1).

**Inference:** eliminating OD-ECC does not by itself prove that its internal redundancy becomes addressable by PIEC. The reported LPDDR4 setting cannot settle LPDDR6-PIM internal accessibility. Redundancy capacity, commands and layout need independent architectural evidence; external packet non-data bits are not an OD-ECC allocation.

## 8. Cost and explicit assumptions

For a selected restoration unit with total W/R/metadata payload N bytes, original reload requires approximately N bytes of source read, N of destination write and N of fresh readback—about **3N payload movement**, before diagnostics, protocol overhead and retry. The source may be host memory; not all movement necessarily traverses the same link. A full live diagnosis adds reads. Local code reconstruction may write fewer rows but can still need the whole protected group to read/validate the remaining symbols.

A staged destination needs about N extra live-device capacity. An independent reference needs storage somewhere; if all copies share a device, the live/reference/staged payloads can approach 3N capacity. If the reference is host-side, device and host costs must be reported separately. A block manifest can reduce repair size only when unaffected blocks and the manifest generation are verified.

For r numerical check rows with width \(b_R\) and m weight rows with width \(b_W\), raw checksum-to-weight capacity is
\[
\rho_R=\frac{r b_R}{m b_W},
\]
before guards, metadata, alignment and staging. It is not simply r/m when checks are wider. A separate byte code adds its own parity budget. Reduced host arithmetic does not establish a hardware saving without including host-generated/cached-weight V-ABFT and transfer costs.

| Assumption for a conditional repair claim | What remains unresolved |
|---|---|
| Independent original content/reference is correct and generation-matched | Placement, protection, reload bandwidth; correlated reference corruption |
| Storage scan/readback and verifier are trustworthy | Shared address/control/read-path failures; PIM versus controller path disagreement |
| Coefficients, shapes, scales, profile and mapping are version-bound | Metadata protection and exact serialization; no adopted command protocol |
| Local code support bound holds over data and checksum symbols | Actual DRAM placement, temporal faults and multi-domain propagation |
| Representation is lossless within the promised domain | Raw checksum ranges, FP8 bytes, rounding and special values |
| Destination is isolated until complete publication | Spare capacity, quiescence, trusted valid-bit/descriptor semantics |
| Subsequent consumers use the verified image | Check-to-use interval and faults after readback |
| Persistent hardware faults can be excluded or bypassed | Available remap/fallback and progress guarantees |

No scheme here covers a jointly corrupted original reference, verifier and payload without further redundancy/assumptions. A wrong but coherently produced model can pass hashes made from that same wrong model. Input/config/scale/verifier health remains an explicit research assumption, not a user-confirmed protection guarantee.

## 9. Highest-information next test — PROPOSED, not executed

Extend the intent of **EXP-20261009-02** with a **stored-restoration oracle**; do not count a corrected output as restored W. This proposal is recorded in this report only. The queue is unchanged, and no server/GPU campaign is launched.

**Stage A: deterministic exact software model.**
- m=4, k=2; intended W bytes in \([-127,127]\), R computed as exact signed integers, with sufficiently wide intermediates and no saturation.
- Two fixture generations: all-zero W; and W rows (10,20), (30,40), (50,60), (70,80).
- C rows (1,1,1,1) and (1,2,3,4). Inputs (1,1), (1,0), (0,1), (127,1), each separately epoch-bound.
- T=0 is an exact-model oracle only; it neither selects nor calibrates the FP acceptance threshold.
- Compare (a) output correction plus unchanged-storage retry, (b) naive syndrome-to-weight writeback, (c) independent original reload, staged replacement, exact byte/metadata readback and protected generation publication.
- Optional local-code comparator: GF(257) with three C rows (1), (i), (i²), i=1..4. Verify every H triple has full rank before using its conditional one-row correction/two-row rejection guarantee; reconstruct intended weight residues. Treat canonical field checks separately from raw integer R. Do not compare field-zero output residuals with exact integer output correctness.

**Deterministic controls and witnesses:**

| Fault/control | Required observation |
|---|---|
| Clean generation | No repair; unchanged intended bytes and correct output |
| Stored row difference (1,−1), current input (1,1) | Zero current residual; next input exposes fault unless an independent storage guard intervenes |
| Transient MAC output fault on healthy W | Correct/retry output; W must not be altered |
| Real row error with same current projection | Distinguish storage repair from a guessed output-derived update |
| Data row 1 +4 plus R row 0 +3, zero fixture | Naive row-4 repair passes parity but fails original-byte identity |
| Two/checksum-only stored row faults | Apply the declared full-codeword bound, never assume R healthy |
| Coherent \(R\leftarrow C\widetilde W\) | Parity passes; independent original reference rejects |
| Stale W/R/profile/mapping generation | Reject mixed descriptor even if a local numerical relation happens to pass |
| Check-to-use mutation after live guard | Cached guard cannot certify later bytes; require renewed evidence for the promised use |
| Fault during staging, partial W/R write or interrupted publication | No mixed or unverified generation becomes active |
| Destination stuck fault / PIM-read-only fault | Controller readback alone must not be called repaired execution; exclude/fallback/fail |
| Coherently corrupted expected reference | Explicit assumption-negative control; cannot claim original recovery |
| Single row (2,3), input (127,1) | Integer error 257; demonstrate the modulo-only output blind spot |

For publication modeling, enumerate interruptions after W staging, after R staging, after metadata staging, after readback, and before/after descriptor switch. Readers observe only a locked/invalid image or a complete generation. Include a readback that returns a cached write-buffer copy as a negative control. Use exact original byte equality as the software oracle; a later SHA-256 implementation must retain the same independent expected-reference and timing contract.

**Metrics:** current output correctness, next-input correctness, exact W restoration, exact R restoration, version consistency, accepted wrong publication, naive misrepair, detection/retry/fallback/failure, bytes read/written, staging size, number of placement attempts, quiesced interval, and physical/read-path fault identifier. Record output recovery separately from storage restoration and from recurring-fault exclusion.

**Pass criterion for candidate (c):** within its stated healthy-reference/verifier/publication model, no wrong or mixed generation is published; each permitted repair reproduces intended W/R bytes, otherwise the unit stays unpublished or reaches an explicit fallback/failure. Mutation after successful validation is a new fault; report the exposure interval and next-use policy rather than claiming permanent protection. Use at most two modeled placement attempts and one reset/retry per case as reproducible proposed bounds, not project decisions.

**Decision that would change the architecture:** if local code repair needs extra parity, nearly full-group trusted reads and original identity checks comparable to reload, use reload as the default recovery baseline and justify local repair only for a measured benefit. If independent original reload or safe publication is impossible with the available interface, claims must remain at output recovery with explicitly unresolved persistent storage integrity. If a mapped exact storage code plus validation safely reduces transferred bytes, investigate it without promoting checksum count or redundancy reuse.

Stage A is a small deterministic correctness scaffold. Hardware mapping, recurring-cell behavior, bandwidth and FP quality validation require separate reviewed follow-up; resource estimates for those campaigns are not available. The deferred FP/GPU experiment remains deferred.

## 10. New implications and unresolved risks

**Derived implications supported by the exact model:**
1. Output correction and same-input retry cannot identify or restore a general corrupted weight row.
2. Even a full trusted storage syndrome certifies code membership, not intended-model identity outside the code's fault bound.
3. Fallible checksum storage creates a concrete wrong-model repair that passes full checksum revalidation.
4. Bounded intended-weight lifting can make field storage reconstruction exact without making wide output checking exact.
5. “Repair” must name a restoration source, a staged write/readback path and a publication/consumption boundary.

**PROPOSED architectural direction:** make storage restoration a distinct transaction and use independently original reload as its comparison baseline. Evaluate reuse of numerical R as exact storage redundancy only where representation, code distance and physical supports are proved.

**OPEN risks:** trusted reference availability; correlated/reference/metadata faults; reconstruction outside the physical support bound; numeric-versus-byte identity; unaddressable internal redundancy; recurring bad storage or PIM read paths; invalidation and generation-switch support; post-check mutations; protection traffic and staging capacity; and whether any real cost advantage survives a fair host-generated/cached-weight baseline. None is resolved by this report, and no proposal becomes a confirmed project decision.

## 11. Read ledger and verification scope

All repository file reads used ref **main**. Below are the observed blob SHAs, allowing future review to identify the exact inputs without treating mutable main links as immutable evidence. The source-head identifier above records the branch state observed at the beginning of this pass. No unlinked October 9 report body was read.

| Input | Observed blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/RESEARCH_CONTEXT.md) | 30fb8d4ea721a3ef8c28a27a2550e7e8bc86d3ee |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/CURRENT.md) | c141c47342d016c1b5ce2cf4437c5e670e9410ac |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/CLAIMS_EVIDENCE.md) | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/OPEN_QUESTIONS.md) | ccda68d0de36a44c244148921e7bf498c6f814c4 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/00_core/ROADMAP.md) | 01c7d924ad70c1fdd2c2ea6923fd7943baac94a0 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/AGENT_WORKFLOW.md) | 3560ba55ff6a570bb7002cfc25f0f4d81151443e |
| [10_workspace/active/2026-10-07_nightly_handoff.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-07_nightly_handoff.md) | d8501688fc0d48f12921b5103bff03d6635465a0 |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/QUEUE.md) | 15432b8be7f93c63c2ec80b2d9a5cf43b30e63d2 |
| [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-08_repository_audit.md) | a4f24487719f43c6320b2c46e25f3fd82b5b8cc7 |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | 5a20848ea3391d35ee2a68120b32428d60564f4c |
| [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | 992d021ea4ba65873099c846c7b4903810307e68 |
| [10_workspace/nightly/2026-10-08_01_explore_fault_aligned_mac_lane.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-08_01_explore_fault_aligned_mac_lane.md) | fea5ee6cfc6ec717f4ea3e4d67fa39be5285a2cf |
| [10_workspace/nightly/2026-10-08_02_stress_lane_checksum_common_mode.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-08_02_stress_lane_checksum_common_mode.md) | 8e3ccf298f95d2e0058ee701fd3a6c75fe5c3fe2 |
| [10_workspace/nightly/2026-10-08_03_alternatives_lane_fault_reliability.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-08_03_alternatives_lane_fault_reliability.md) | 219c65c873a1ef7579c52e950fa884a4256f2157 |
| [10_workspace/nightly/2026-10-08_04_summary_fault_domain_mapping.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/10_workspace/nightly/2026-10-08_04_summary_fault_domain_mapping.md) | d98450fa7d0a60fa3ef3fd7f5b24b1afbf037a4d |
| [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/ANALYSIS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/ANALYSIS.md) | 2b63fc4b6a928170202ce39c640e594887b11cd1 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/VALIDATION_REPORT.md) | e8e701b16c8f2a7dc17ab4479376b9047ef28a11 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md) | e45777817b0ed6b794b88c8b8cbbd74f3b5d1874 |
| [30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/main/30_experiments/2026-10-08_mac_lane_abft_safety/runs/EXP-20261008-02_decoder_safety/full_20261008T143736_977555+0900/analysis.md) | b602c11bc434ab06374c95f034aae6abfd4e4cfe |

**Executed here:** narrowly scoped repository reads, primary-source web reading, exact mathematical derivation and the 65,025-pair in-memory enumerator. The concrete full-storage misrepair, inactive-input witness and integer-257/modulo-zero witness were also evaluated by integer JavaScript arithmetic. No implementation of the repair state machine, actual writeback/retry simulation, hardware campaign, FP threshold selection or task-quality test was run.

**Write scope:** this dated Explore report only, committed directly to main and read back for exact content verification. RESEARCH_CONTEXT.md, 00_core/, CURRENT.md and QUEUE.md are outside the mutation scope.
