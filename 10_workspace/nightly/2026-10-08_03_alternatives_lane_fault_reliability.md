# PIEC 2026-10-08 — 03 Alternatives: persistent MAC-lane faults

**EXPLORATORY; nothing confirmed.** Read RESEARCH_CONTEXT.md, all three 00_core files, CURRENT.md and linked 2026-10-07 handoff. The current night's 01_explore and 02_stress were *absent on main* at read time; do not pretend to have reviewed them.

## Core new observation: coding lower bound (DERIVATION)

A physical lane reused over time can corrupt q logical outputs in one verification epoch. For an r-by-m checksum matrix H and syndrome s=H e, if the lane's q output changes are arbitrary over a field and q>r, the submatrix H restricted to those q outputs has a nontrivial kernel. Hence **even a nonzero full-lane error can have zero syndrome**. Correction of a known faulty lane requires r>=q independent equations. If the lane is unknown among disjoint candidate supports of q arbitrary error symbols, worst-case unique recovery generally requires r>=2q.

Illustration only: four physical lanes produce 32 outputs per verification window, eight per lane. r=2 or r=3 weighted checks cannot guarantee detection of arbitrary permanent-lane corruption. Known-lane correction needs at least 8 independent output-sized checks. A 4-output verification stripe with one symbol per lane instead has q=1, but needs one parity per four data outputs (25% extra parity-output work, before physical overhead) even for known erasure correction.

Concrete cancellation for checksum rows 1 and position i: changes (+1,-2,+1) on three consecutive output positions leave both checks unchanged. For rows 1,i,i^2, (+1,-3,+3,-1) over four consecutive positions does the same. These worst-case examples are not empirical fault frequencies.

## Alternative A — Detect first, selectively replay on *other physical lanes* (PROPOSAL, strongest)

Instead of insisting that r small checksum rows correct every lane-wide multi-output error, verify a tile cheaply, and if dirty, restore the accumulator/input checkpoint and recompute on a different lane mapping. A persistent faulty lane will often corrupt a same-lane retry again; remapping, quarantine, or trusted host fallback is necessary.

For exact finite-field GEMV y=Wx, compute a checksum row b=a^T W independently and compare bx with a^T yhat. For nonzero error e independent of uniformly random a over F_p, a single check misses with probability 1/p; independent fresh checks give p^-t. NOT valid automatically under FP rounding, reused/adaptive a, shared faulty checker, corrupt W/x, or modular aliasing. For INT8 W, one p-bit checksum-weight row for an m-row group has raw storage fraction about ceil(log2 p)/(8m); one 61-bit field checksum across m=32 rows is ~23.8%, not the 6.25% implied by a hypothetical 16/256 OD-ECC parity-slot ratio. A 16-bit modulus is compact but can miss integer changes divisible by p. Actual checksum storage and computation need architecture-aware costing.

Conditional rescue if one physical lane is permanently faulty: re-execute a logical output on three distinct physical lanes, accepting the exact integer majority. With only one defective lane, trustworthy inputs, lane-local independence and deterministic arithmetic, at least two of three outputs are correct. **Whether LPDDR6-PIM can remap that way is unverified**; FP rounding changes invalidate bitwise voting. With an already diagnosed faulty lane, one clean alternate-lane retry plus independent recheck may suffice.

Advantage: arbitrarily many corrupted outputs can be recovered through new information from clean recomputation, not q extra parity equations. Cost: remap/reload/checkpoint/independent checker/host fallback; permanent corrupted weights remain problematic.

## Alternative B — Lane-interleaved stripes + known-erasure coding (PROPOSAL)

Make each small codeword include at most one output from each physical lane. If independent diagnostics establish a failed lane j, treat its output as an erasure. For clean independent parity z=sum_i y_i, recover y_j=z-sum_(i!=j)y_i. In an exact MDS code, the correction condition is 2E+S<=r for E unknown errors and S known erasures.

**Crucial trap:** One parity cannot verify that lane diagnosis is correct. If some OTHER lane is faulty, reconstructing j can create a wrong result that still passes the SAME parity; require a truly independent check or trusted diagnosis. The parity computation must not share the bad lane. For four utilized data lanes, a direct 4+1 stripe incurs 25% extra parity work (possibly too high). A healthy spare lane could change cost; none is established in the current draft.

## Alternative C — Separate storage integrity from compute-output checks (PROPOSAL)

If old OD-ECC array parity locations are actually accessible, consider a stored-weight CRC/residue checksum over an array block, checked before it enters the PU. On mismatch, reload a known-good weight copy; do not assume output correction repairs the cell. Keep a separate small ABFT/independent compute check for MAC faults and remapped retry.

Why: if W becomes W' and both data and checksum are derived from W', y=W'x and z=(a^T W')x can agree even though the intended W was damaged. Similar common-mode x/config faults require explicit assumptions. A CRC is detection, not repair; its collision behavior depends on the polynomial and fault class. The 16/256 internal-array ratio is NOT packet metadata and is NOT proof that PIEC can access that space.

## Comparative judgment

| Aspect | Current small-r weighted ABFT (not confirmed) | A: detect/remap | B: stripe/erasure | C: storage split |
| --- | --- | --- | --- | --- |
| One transient output | Potential exact single-symbol correction | Detect + replay | Correct if checker/diagnosis sufficient | Needs compute checker |
| Permanent full lane | Not guaranteed when q>r | **Promising if remap feasible** | Promising if <=1 bad output per stripe | Not a compute remedy |
| Multi-error SDC | Fixed-check nullspace, miscorrection risk | Projection/checker/common-mode risk | Wrong erasure diagnosis/parity risk | CRC/common-path risk |
| FP/BF16 | Ratio/threshold sensitive | Threshold/voting sensitive | Reassociation differences | Bitwise CRC good; compute still FP |
| Clean-path costs | r extra checks | Checker and stored projected weights | Parity scheduling, ~25% illustration | Metadata + compute check |
| Recovery | Limited correction or retry | Rerun elsewhere/host | Reconstruct known erasure or retry | Reload weights, then retry |

**Preliminary ranking:** A plus minimal C-like independent stored-weight integrity is the best new candidate pending proof of remapping/checker independence. B provides a rigorous error-domain model but may be too expensive. Detect-only + trusted host fallback is a vital simple baseline for very rare faults. None is adopted.

## Prior-art / novelty warnings (checked 2026-10-08)

- Huang & Abraham (1984), classic ABFT: https://doi.org/10.1109/TC.1984.1676475
- V-ABFT (2026-02), mixed-precision thresholds and pre-quantization checks: https://arxiv.org/abs/2602.08043
- Grid-like error-correcting codes for matrix products (2025): https://arxiv.org/abs/2508.04355
- TR-ABFT (2026-06), scheduled INT8 NPU checks: https://doi.org/10.3390/electronics15122715
- FLARE (2026-05), permanent PE fault localization: https://arxiv.org/abs/2605.08594
- FSA (ICCD 2022), re-computing faulty PE work: https://ieeexplore.ieee.org/document/9978414/
- **SProbe** (2026-09-17 preprint), random field gate + multi-error RS-style integer decoding and recompute fallback; authors report recompute beat repair in their experiments: https://arxiv.org/html/2609.19743v1
- **FP-Sketch** (2026-09-17 preprint), FP sketch localization + independent recomputation, acknowledges persistent common-fault vulnerability: https://arxiv.org/html/2609.19758v1

These sources materially limit novelty claims about modular ABFT, multi-error correction, sketches, localization and retry. PIEC must demonstrate a PIM-specific physical fault-domain or redundancy-budget advantage, not rename known ABFT. The latest preprints' claims are not independently validated here.

## Next experiment priorities for the 07 synthesis pass

**P1: Lane influence map FIRST.** From the LPDDR6-PIM draft's bank-pair PU/four-lane reference, construct explicit tables for contiguous, striped and remapped schedules with verification sizes 4/8/16/32/64. For each physical lane record logical outputs and checksum work touched, q per window, and whether remapping truly exists. Then design server fault injection for transient/permanent multiplier, accumulator stuck-bit and lane-output corruption, measuring #bad symbols, CE/DUE/SDC/miscorrection and retry success conditional on changed placement. Queue as PROPOSED, not as completed.

**P2:** Compare 2/3 weighted moments, independent random field checks + retry, and stripe erasures under identical integer fault patterns including (+1,-2,+1), checksum faults, p-multiple alias and common corrupted W/x. Distinguish symbolic worst case from empirical rates.

**P3:** Measure overhead and feasibility of checkpoint/reload, movement across bank/PU, checksum weight storage, lane remap, host fallback, and BF16 numerical verification. Do not start large Monte Carlo without P1.

**Handoff:** Prefer A if physical mapping allows it; otherwise develop detector-only+fallback. Do not modify canonical state or claim PIEC measured results. Pass 04 should integrate 01/02 if subsequently available.
