# PIEC nightly Stress/Falsify — shared check owners and remembered erasures

- Date: **2026-10-22, Asia/Seoul**.
- Pass: **02 Stress/Falsify**; same-night Explore input present and read. **COMPLETE for the stated analytical review**, not a completed PuM implementation or campaign.
- Repository/branch: **SeomgimJeong/PIMABFT_GPT / main**.
- Read snapshot: **1fe3911d66fac422a53e3206b57ef07f776d6f16**.
- Target: [tonight’s Explore](2026-10-22_01_explore_pum_column_fault_footprint.md), blob `7aa28218185f3254680f704fdbe2a95dcfbc5464`.
- Status of new reasoning: analytical evidence and **PROPOSED computational proxies**. No proposal is promoted to CONFIRMED. No canonical, CURRENT, queue, campaign or schedule change is made.

## 1. Verdict

**No counterexample was found to Explore’s complete conditional singleton-owner argument.** If every fault-affected source, copy, carry, accumulator, retained destination and readout dependency reaches only one augmented coordinate, exact r2 correction can repair that coordinate, including a checksum coordinate. This condition must hold over the lifetime of the whole codeword.

Two tempting relaxations fail with small, deterministic witnesses:

1. **Separating the data columns while reusing a faultable check accumulator is insufficient.** One persistent accumulator bit forced low can corrupt both checks, cause generic SEC to delete healthy data, and pass the same two checks afterward. Reusing it for one data coordinate too can produce a wrong zero-syndrome tuple with no retry trigger. Whole-word write-zero is unnecessary.
2. **A truthful old physical-owner diagnosis does not authorize an old logical erasure mask after remapping.** The same persistent computation fault, under a legitimate new mapping, produces a received tuple that an obsolete mask repairs to the wrong codeword. Integrality, ordinary range checks and a complete H recheck all pass.

Explore already excludes both shortcuts. These are negative controls that demonstrate why its premises are necessary, not refutations of C1/C2. The principal surviving risk is the missing implementation evidence for **complete physical containment**, particularly destructive copies, carry state, retained outputs, temporal reuse and transfer into the trusted verifier. Native LPDDR6/PuM isolation has not been established by a logical column diagram.

## 2. Scope and claim under attack

The governing October21 handoff requests operation-by-operation PuM analysis while preserving the confirmed initial raw W/R sole-cell model and separate MAC target. It does not adopt an unrestricted PuM fault catalogue.

| Case | Initiating site/persistence | Classification in this review |
|---|---|---|
| One stored W or R bit changed after correct encoding | One fixed stored bit, retained until a qualified repair; recurrence only after actual rewrite/exposure | Confirmed initial storage scope |
| One accumulator computation bit suppressed after every update, surviving reset and reuse | One physical execution resource; several logical results may use it | PROPOSED persistent computation proxy for PuM; related to the MAC protection goal, but its native primitive realization is unestablished |
| Normal reassignment of that resource between codewords | Healthy scheduling/mapping change; same defect remains | A decoder-validity boundary, not a selector/control fault |
| Healthy x, reference preparation, mapping record and verifier | Assumed boundary | Their physical protection remains OPEN |
| Arbitrary control/selector faults, RowHammer, multiple stored-cell faults or simultaneous cell+MAC faults | Not introduced | Outside the initial target; not needed for these witnesses |

No computational proxy below is presented as a retention cell, a permanent stuck storage cell, a measured DDR failure mode, or an approved new injection catalogue. Storage remains pristine in the computational witnesses. Every faulty coordinate listed in a shared case is executed on the **same** bad resource, not on independently faulty resources.

For G data outputs define

```text
v = (y1,...,yG,zP,zQ)
H = [ 1  1 ... 1  -1   0
      1  2 ... G   0  -1 ]
s = H v_received = C e_y - e_z
```

Explore’s candidate uses a separate **complete** vertical path for each of the G+2 augmented coordinates, with K contributions accumulated within that path. If a physical domain d has complete final footprint F_d contained in one coordinate, then supp(e) is contained there. All columns of H are nonzero and pairwise independent over exact rational/integer arithmetic, so that error has a unique singleton explanation.

This is a sound logical implication. The unproved part is establishing the actual F_d on a native execution, including every later consumer. A final numerical syndrome cannot certify that premise.

## 3. One bad accumulator bit can erase healthy data

### 3.1 Reproducible operation proxy

Use Explore’s G4, K2 integer reference: signed W8 values widened correctly into B16, signed X4 inputs, A21 accumulator. All values below fit without wrap, saturation or rounding.

Take

```text
W = [1 0
     0 0
     0 0
     0 0],     x = (1,0)
R_P = (1,0),   R_Q = (1,0)
v_correct = (1,0,0,0;1,1)
```

Correct W/R encoding and independent raw references precede the fault. The computational proxy acts only on accumulator state: force bit0 to 0 after reset and after **each** of the four signed-X4 term updates for every k on resource d. Reset does not remove it. Coefficients, x and stored W/R are untouched.

The lightweight executed scalar check uses the following semantics; it is not a MAJ/NOT compiler or device simulator:

```python
# coeff is one already correctly encoded data/P/Q row.
# All examples use x in {0,1}; signed-X4 weights remain explicit.
a = 0
if executing_on_d:
    a = a & ~1
for k in range(2):
    for b, weight in enumerate((1, 2, 4, -8)):
        a += coeff[k] * (((x[k] & 15) >> b) & 1) * weight
        if executing_on_d:
            a = a & ~1
return a
```

For coeff=(1,0), x=(1,0), the healthy trace after reset and eight updates is `0,1,1,1,1,1,1,1,1`; the defective trace is nine zeros. This is an operation-state injection, rather than substitution of a chosen final syndrome. It still abstracts the bit-serial adder’s internal gates; the corresponding native fault/command trace remains missing.

### 3.2 Positive and negative controls

Generic exact SEC treats a nonzero P-axis or Q-axis syndrome as a check error, otherwise uses i=s1/s0 when it is a legal integer data index. Corrections occur in the trusted retained numerical buffer.

| Use of the single defective d within this codeword | Received tuple | Syndrome | Generic SEC / acceptance outcome |
|---|---|---|---|
| None | (1,0,0,0;1,1) | (0,0) | Correct acceptance |
| P only | (1,0,0,0;0,1) | (1,0) | Correctly restores P=1 |
| Q only | (1,0,0,0;1,0) | (0,1) | Correctly restores Q=1 |
| y1 only | (0,0,0,0;1,1) | (-1,-1) | Correctly restores y1=1 |
| P then Q, with data paths healthy | (1,0,0,0;0,0) | (1,1)=h1 | **Sets healthy y1 to 0; wrong all-zero tuple passes H** |
| y1, P and Q | (0,0,0,0;0,0) | (0,0) | **Wrong data accepted without a numerical trigger** |

The P/Q-only case is a two-symbol error `eP=eQ=-1`. Its syndrome is identical to a single data error `ey1=+1`. A decoder that assumes an unknown singleton applies the latter explanation and damages healthy data. Rechecking H after that correction returns zero.

The all-three case has `ey1=eP=eQ=-1`, a nonzero kernel error. Independent raw PRE/POST/final W/R comparisons remain clean, because no original source bit changed. Those source checks supply no computation alarm.

**Threshold qualification:** the miscorrection row uses the exact T=0 reference, or an unnormalized unit residual that exceeds T. With T>=1 and a <=T acceptance policy, that row can instead retain the correct data with faulty checks; it is not a current-data SDC witness for every T. The all-three row has zero residual and wrong data, so no nonnegative numerical tolerance repairs its missing trigger. No FP threshold calibration or profile is inferred from these integers.

**Decoder qualification:** this attacks generic SEC without independent knowledge of the exact mode/current footprint. If the trusted current footprint is known to be {P,Q}, rank2 erasure recovery restores both checks safely. A separately justified mode-aware diagnostic could also reject explanations that its mode forbids. Neither knowledge is supplied by the syndrome itself. In particular, the SEC choice y1 does not prove that physical resource y1 is defective.

In Explore’s qualified flow, singleton correction is ineligible without the required complete-owner contract; a known pair needs its actual erasure contract, otherwise supported recovery or bounded DUE is required. These are shortcut negative controls, not executions of a qualified native implementation.

These witnesses narrow Explore’s whole-destination write-zero examples to suppression of one accumulator bit. They falsify “data columns are separate, so checks may share a bad execution column safely.” They do not contradict the complete G+2-path mapping, which forbids this reuse.

## 4. Remembering a physical owner requires its current mapping

A second witness keeps the **same bit0 computation proxy** and one fixed physical resource d across two codewords. The first diagnosis is assumed independently trustworthy; it is not obtained from an unqualified SEC guess. The schedule is allowed to remap coordinates normally between codewords.

Keep x=(1,1), K2, G4. Healthy checksum paths and all sources remain pristine.

| | Prior codeword A | Current codeword B |
|---|---|---|
| Correct nonzero W rows | W1=W3=(1,0) | W2=(1,1) |
| Correct data | (1,0,1,0) | (0,2,0,0) |
| Correct P,Q | (2,4) | (2,4) |
| Actual coordinates executed on d | {y1,y3} | {y2} |
| Received data | (0,0,0,0) | (0,0,0,0) |
| Received P,Q; syndrome | (2,4); (-2,-4) | (2,4); (-2,-4) |

In A the remembered mask F_old={1,3} is correct. The erasure equations

```text
e1 + e3 = -2
e1 + 3e3 = -4
```

give e1=e3=-1 and restore (1,0,1,0) correctly.

In B, each of y2’s two unit contributions is cleared after its actual update. Its total error is -2. The correct current support {2} therefore restores y2=2. But reusing the old logical mask solves the same equations, fabricates errors at healthy y1/y3, and “repairs” to

```text
(1,0,1,0;2,4)
```

which has zero full syndrome and the wrong current data. All values are small, integral and in range. The inferred -1 errors are also compatible with a simple bit0-clearing candidate-value test; a mode parity check alone does not fix this variant. A full source/operand-aware recomputation could distinguish the histories, but that is additional evidence/work.

No physical defect migrated and no second fault or corrupt mapping memory was required. The unsafe step was treating an old logical mask as applicable after a healthy mapping change. Using the **current** physical-owner mapping avoids this failure, as Explore already requires.

The general condition is `supp(e_current) subseteq F_current` and `rank(H_Fcurrent)=|F_current|`. Mere dormancy or disappearance of an old defect is not itself a counterexample: with no current error the erasure solution is zero. Conversely, even a perfectly diagnosed three-coordinate owner cannot recover arbitrary missing values from rank2; for data coordinates 1,2,3 the vector (1,-2,1) is in the kernel. Location memory reduces uncertainty about support; it creates neither values nor extra equations.

## 5. What survived direct stress checks

Only small deterministic JavaScript scalar checks were executed in this review. The reproduction rules and outputs are given here; no new experiment directory or campaign result is claimed.

| Check actually performed | Scope/count | Result and limit |
|---|---|---|
| Complete augmented singleton correction | G={4,8,16,32,64,128,256}; every data/P/Q coordinate; deltas {-32768,-2,-1,1,2,32768} on a zero codeword | **3,132 cases, zero failures**. Algebra/decoder control, not physical injection coverage |
| H pair independence | All coordinate pairs for the same seven G values | **44,457 nonzero determinants, zero failures**. Exact rank over Q, not FP conditioning |
| Full-adder identity | All eight Boolean (a,b,carry) inputs; Explore’s 3-MAJ/2-NOT expressions | **8 cases, zero failures** |
| Computational reuse controls | Six G4 tile executions in §3 | Four correct controls, one miscorrection and one zero-syndrome wrong acceptance under the stated decoder |
| Remembered erasure | Two G4 tile executions in §4; correct old/current recovery versus stale-mask recovery | Old/current correct masks succeed; stale mask returns wrong valid codeword |
| Confirmed sole source-bit controls | Three G4 tile executions described below | Correct output correction or correctly classified masking; storage remains a separate obligation |
| Width/cost arithmetic | All seven G rows | No discrepancy in Explore’s stated reference ledger |

These 11 small tile executions and the final-tuple/rank checks are deterministic analytical controls. They are not independent physical trials, new native PuM validation, measurements of failure probability, or a rerun of an existing completed experiment.

### 5.1 Confirmed source-bit controls

Start from §3’s correctly encoded coefficients, then clear bit0 at exactly one stored site:

- **W1,0: 1->0**, x=(1,0): received (0,0,0,0;1,1), s=(-1,-1). Singleton output correction succeeds. The W bit is still wrong; reading/retrying from it without qualified repair repeats the source error.
- **R_P,0: 1->0**, x=(1,0): received (1,0,0,0;0,1), s=(1,0). Check-coordinate correction succeeds, with data already correct. The stored R bit still needs its own qualified recovery.
- **W1,0: 1->0**, x=(0,0): output and syndrome remain zero. Current data is correct; this is **latent storage damage, not current-output SDC**. A complete independent raw-reference comparison sees the changed bit.

R was prepared before corruption and never regenerated from the corrupted W. No XOR-on-read, fault redraw, second cell or cell+MAC combination was used. Raw comparisons here are ideal byte/bit-equality controls; they do not validate a native raw-audit circuit or repair implementation. Weak-cell recurrence was not simulated in this pass.

### 5.2 Arithmetic corners and representation

The signed-X4 decomposition `x0+2*x1+4*x2-8*x3` handles -8 and -1 correctly. Explore’s larger A widths cover full widened source values, not merely the clean INT8 checksum range. For K2 the positive full-source corners are

```text
B16: 2 * (-32768)   * (-8) =     524288
B24: 2 * (-8388608) * (-8) =  134217728
```

The inclusive positive endpoint needs the extra signed bit; A21/A29 are sufficient. Replacing them by the tight clean-output widths would lose the advertised all-bit exposure. No such truncation is present in the candidate.

Uniform sign extension is a representation change: W source rows occupy B16/B24, and their extension planes are included in the proposed exposure. Raw labels and original references must cover that new image; a reference for old compact W8 bytes does not cover it automatically. This is an explicit cost/scope of the proposal, not a newly confirmed original W8 cell model.

## 6. Operation-by-operation surviving risks

| Operation/site | Complete footprint question | Supported conclusion / missing evidence |
|---|---|---|
| Original W/R storage and source staging | Does a changed source bit feed only its encoded coordinate, and are destructive destinations separate from originals? | Exact sole-coordinate source controls survive. Complete original-image coverage, fresh captures and preservation remain necessary; no source repair follows from numerical SEC alone |
| COPY, constant and carry initialization | Are all touched cells/copies dedicated to one coordinate through their lifetimes? | Local wrong values can still collapse to one output. Shared faultable constants/x/carry delivery can defeat the premise; source audits do not certify working state |
| MAJ/NOT and ripple arithmetic | Which later sums consume each intermediate and scratch value? | The Boolean full-adder identity passes. A physical fault model and compiled destructive preservation/restore schedule are still absent |
| Accumulation over K | Is the same bad owner reused only for the same augmented coordinate? | Serial accumulation within one coordinate is consistent with C1. §3 shows the failure of cross-coordinate reuse, even with resets |
| Partial reduction / cross-subarray combine | Does a faultable merger serve more than one coordinate? | Complete-dot-per-column avoids assuming a free horizontal reduction. Capacity-driven splitting needs a new whole partial/merge graph; it inherits no singleton guarantee automatically |
| Retained ACC/result storage and readout | Can a faulty return resource affect several coordinates after apparently isolated computation? | Final ownership includes these paths until the trusted buffer. A compute-only map is insufficient; real transfer/protection boundaries remain OPEN |
| H evaluation / correction | Is the received tuple retained, and is the verifier independently healthy? | Exact singleton and known-pair algebra passes. An H recheck validates a codeword, not its provenance or support premise |
| First diagnosis and remembered erasure | Which independently justified physical d maps to the current F? | A trusted current map works in §4. SEC guesses, stale masks and injected fault labels are not diagnosis authority |
| Qualified W/R repair / recomputation | Which retained outputs actually consumed the repaired coefficient? | W repair invalidates affected data consumers; **R is numerically consumed in this candidate**, so R repair also invalidates affected check computations. Rebuild from fresh operands and replace values; the earlier D2 R-zero-replay shortcut does not apply |
| Retry | Will detection happen, and does the re-execution escape the defect after restoring all modified state? | Neither is automatic. Identical execution on the same persistent bad resource reproduces the §3 traces. A supported independent recovery route or bounded DUE is still required |

Shared x or shared verifier/control failures remain declared boundaries, not new adopted initial targets. In particular, a common wrong input can preserve z=Cy; testing it would not establish a defect within the healthy-x singleton theorem.

## 7. Literature: evidence versus inference

The primary sources support investigating the implementation premise, without supplying a PIEC fault rate.

| Primary source actually inspected | Source-backed evidence | Inference for this candidate |
|---|---|---|
| [SIMDRAM full paper](https://arxiv.org/html/2105.12839v1), especially §5.6 | The framework supports integer/fixed-point arithmetic. Vertical row copies support shifts; cross-bitline shuffling/reduction and FP require additional support | A physical recovery remap, horizontal reduction or FP8 port is not supplied for free by the logical column model |
| [Ambit / In-DRAM Bulk Bitwise Execution Engine](https://arxiv.org/html/1905.09822v3), TRA caveats | TRA overwrites all three source cells; its fully charged/empty premise can be affected by charge loss | The arithmetic DAG alone cannot establish preservation, safe reuse, restore cost or the complete lifetime footprint |
| [PuDGhost full paper](https://arxiv.org/pdf/2606.19119), introduction and §§3.3,6–8 | Experiments on 96 DDR4 chips show computation interference from non-activated adjacent-row data and concurrently computing columns. The electrical explanation in §7 is explicitly hypothetical | Logical columns alone are not a universal physical-isolation proof. This is not evidence of a particular LPDDR6 containment radius, defect mode or occurrence rate |

These literature observations do **not** demonstrate the exact bit-forcing proxy in §3 or a simultaneous fault in every column. PuDGhost’s reported output statistics are not PIEC BER/SDC measurements. Its interference discussion is not being used to reintroduce excluded RowHammer/control fault coverage.

Count2Multiply is discussed in Explore/the daytime handoff, but its mechanisms are not used as new premises for the witnesses here. There is no claim that a cited paper proves native PIEC protection.

## 8. Larger G and FP do not close the remaining gap

The independent ledger check reproduces Explore’s K2 reference:

| G | P/Q tight coefficient bits | B/A | Complete coordinate paths | Compact coefficient bytes | Uniform active coefficient bytes |
|---:|---:|---:|---:|---:|---:|
| 4 | 10/12 | 16/21 | 6 | 16 | 24 |
| 8 | 11/14 | 16/21 | 10 | 24 | 40 |
| 16 | 12/16 | 16/21 | 18 | 40 | 72 |
| 32 | 13/18 | 24/29 | 34 | 74 | 204 |
| 64 | 14/20 | 24/29 | 66 | 138 | 396 |
| 128 | 15/22 | 24/29 | 130 | 266 | 780 |
| 256 | 16/24 | 24/29 | 258 | 522 | 1548 |

At G256, W alone is 512B; the simple uniform image is **3.0234375 times** that payload before scratch/protection/references. This is not a storage lower bound: another representation may trade staging phases, masks and transfers differently. It is enough to reject a total-cost claim based on 2/G alone.

The allocation remains **117+q or 165+q rows**, times the actual physical row width, plus exclusions already named by Explore. The logical schedules require **632 MAJ+378 NOT** or **888 MAJ+522 NOT**, excluding destructive preservation copies, reloads, constants, placement and transfer. These are not command counts or measured latency. q remains unallocated. An INT32 G256 augmented tuple is 1032B before transport protection.

The arbitrary-value r2 limit also does not disappear at larger G. If G+2 coordinates share only four balanced fault owners, the largest owner contains at least ceil((G+2)/4) coordinates: two already at G4 and three at G8. A known two-coordinate footprint is recoverable; unknown two-coordinate faults can alias SEC, and arbitrary three-coordinate errors may have zero syndrome. The G+2-complete-path proposal pays a different ownership cost from the four-reused-owner comparator. A specific restricted fault mode may have a smaller feasible error set; the arbitrary-value bound must not be presented as that mode’s measured minimum.

No numeric FP8/T/quality test ran. W8 values, X4 decomposition, A21/A29 and exact rational rank cannot be copied into an FP8 guarantee by reinterpreting bytes. A real FP path needs its declared encoding, accumulation/check precision, scaling and rounding order; nonfinite/overflow behavior and correction ambiguity also require an actual implementation/profile. For illustration only, with residual perturbations eta0,eta1 around a single data error delta at j,

```text
s0 = delta + eta0
s1 = j*delta + eta1
s1/s0 - j = (eta1 - j*eta0)/(delta + eta0)
```

Exact pair independence alone supplies no numerical margin when delta is comparable to the residual uncertainty. This is a missing FP-port proof, not an observed flaw in a supplied FP implementation. Keep the user’s **one preselected metadata threshold and checksum correction**; no new runtime statistical or dual-threshold policy is proposed. GPU/large-simulator calibration and task-quality evaluation remain user-DEFERRED.

## 9. Evidence still needed; disposition for later passes

The highest-information follow-up is to try to invalidate the **physical footprint premise**, before adding a new code or guard mechanism:

1. For one declared small tile, supply the actual destructive-row allocation/command trace, including preservation copies, initialization, carry, retained results and readout. Derive each physical resource’s complete descendant set across the whole codeword. A shared ancestor with two augmented descendants invalidates the singleton claim unless its actual fault mode is separately constrained.
2. Replay the narrowly specified persistent computation proxy on that concrete trace, with correct singleton and known-current-pair controls, shared-check negative controls and the remapped stale-mask witness. Record received data/checks, exact inference and repair, raw-write authority, actual retry trigger and final publication. No gold fault label may silently supply the first diagnosis.
3. Require the actual current mapping/diagnosis evidence and the cost of obtaining it. A prior diagnosis plus an H recheck is insufficient; a claimed safe recovery must include fresh source availability, an off-fault path where needed, retained state and bounded failure handling.

These are evidence requirements for synthesis to consider, **not an executed/approved campaign or a new queue entry**. No heavy job, native experiment or deferred FP study was launched.

Preserve C1/C2 as a conditional analytical result. Reject the two relaxed assumptions demonstrated above. Do not invent an inside-premise failure because native evidence is missing. No low-cost G, architecture, extra checksum count, diagnosis mechanism or expanded fault catalogue is selected by this stress pass.

## 10. Read and provenance ledger

All repository reads for this pass used main or the pinned main snapshot. Required bodies were reviewed in full: context, every file listed in 00_core/, CURRENT, and tonight’s Explore. The three active handoffs below were read in full. AGENT_WORKFLOW is explicitly linked by CURRENT. No meeting input is linked. Other optional linked historical/campaign bodies were not exhaustively reopened.

| Input | Blob SHA at read snapshot |
|---|---|
| RESEARCH_CONTEXT.md, v0.7 | `8a632cb1e0a6921050299ad665699e5ffae17458` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `0e94f5ab19be3d149d4cd7f380efd204da671a17` |
| 00_core/ROADMAP.md | `34365362179ec65cabece75a0d42387817a2ed9f` |
| 10_workspace/CURRENT.md | `58dfb2e7f64de27f35c5fce926c7e128a758bac5` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md | `0242cab5d7eefde128060961e0256f57f00d626b` |
| 10_workspace/active/2026-10-21_nightly_progress_review.md | `90bd9d1919bb54cd0a72b7c84328ca050d5b85f9` |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | `f76965787673eabe286072f415fd53c2c9497490` |
| 10_workspace/nightly/2026-10-22_01_explore_pum_column_fault_footprint.md | `7aa28218185f3254680f704fdbe2a95dcfbc5464` |
| 30_experiments/QUEUE.md | `525793830b11cb39ce3547c1c865a09a78821915` |

QUEUE was fetched whole; reviewed scope/status headings and relevant latest EXP21 text were selective, not a claim to have read every 270KB. Its prior 245319-character body remains an exact prefix, with the October21 proposal appended. No EXP22 entry/result was found. The historical completed integer software evidence remains DONE within the scopes summarized by CURRENT/the October21 progress review; it is not invalidated or reclassified by these new analytical controls. Completed campaign source/results were not rerun or independently revalidated in this pass.

Parallel reviewers independently checked the full-adder/range/cost arithmetic, reused-check witnesses and erasure reasoning. Their checks agree with the dispositions above. External primary-source findings, logical inference and scalar proxy observations are kept separate throughout.

**Handoff:** complete-owner singleton correction survives. Physical whole-path isolation remains OPEN; shared-check reuse can miscorrect, and remembered erasure needs the current mapping.
