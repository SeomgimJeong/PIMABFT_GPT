# PIEC Nightly Synthesis — 2026-10-08

**Status:** EXPLORATORY / PARTIAL. No confirmed design change or simulated result.

## Input status

The prior run reviewed RESEARCH_CONTEXT.md, the three 00_core/ files, 10_workspace/CURRENT.md, the October 7 active handoff and 30_experiments/QUEUE.md. At that time the GitHub nightly directory contained only README.md: 01_explore, 02_stress and 03_alternatives were not visible on `main` (they were saved on separate branches and merged later). This is **not** a synthesis of three finished prior passes; reconcile them if they later appear.

## Daytime recovery and reconciliation — 2026-10-08

The three predecessor reports were merged at 11:54 KST (PRs #1–#3). This partial summary was recovered to `main` at 11:57 KST (`f6cd52d`), followed by queue proposals (`279dc92`). The original missing-input record is preserved above; saving the fallback did not retroactively complete the 07:00 staged run.

Reading all three recovered reports together:
- Explore's fault-error dimension and Alternatives' q-output lower bound agree: r checks cannot deterministically detect every arbitrary error in a fault subspace of dimension greater than r. This is an exact-field worst-case bound, not a measured PIM fault distribution.
- Stress corroborates the shared-path cancellation and persistent same-placement retry risks. Extra checks do not fix a coupled error satisfying e_z=C e_y.
- The surviving comparison remains sparse correction with qualified independent checks versus detection with remap/replay, stripe/known-erasure recovery, and separate stored-weight integrity. Alternatives' storage-integrity candidate is an additional PROPOSAL, not an adopted protection mechanism.
- EXP-20261008-01 remains the proposed mapping study; EXP-20261008-02 remains the proposed decoder study. Neither runs remapped retry or proves real checksum independence; retry/checkpoint/traffic/storage/FP evaluation remains follow-up work.

All candidates, rankings, parameters and both queue items remain **PROPOSED**. The original nightly sequence remains **PARTIAL**; this addendum closes the document handoff, not the research-validation gaps. See [the audit](../active/2026-10-08_repository_audit.md) for scheduler uncertainty and evidence limits.

## Most consequential insight

**The protection unit must correspond to a physical fault domain, not automatically one scalar output.** Reusing a persistently faulty physical MAC lane can corrupt several data outputs in a group, possibly together with a checksum calculated by the same lane.

For checksum relation z=C y, the observed syndrome satisfies

\[
s=C\widehat y-\widehat z=C e_y-e_z.
\]

If data and checksum errors are coupled such that e_z=C e_y, the syndrome is zero. Additional rows of C cannot detect this *particular* consistent co-corruption. That is an algebraic counterexample, not a measurement of a real PIM datapath.

## Algebraic findings and limitations

- Sum and position-weight checks alone can miscorrect two faulty outputs. At positions 1 and 3, errors +1 and +1 yield syndrome (2,4), identical to a single +2 error at position 2. Rechecking those same two checks does not catch the miscorrection.
- For the *full codeword*, including checksum outputs as potentially faulty symbols, use H=[C | -I_r]. With three rows C_j=(1,j,j²)^T over a suitable exact field and independent triples of columns, r=3 gives distance 4: correct one faulty codeword symbol or detect two. In the prior analysis GF(257) was checked for G=4,8,16,32. This is neither a hardware feasibility nor a finite-precision guarantee.
- The third syndrome rejects the specific two-output example: the true quadratic sum is 1²+3²=10 versus 2·2²=8 under the false single-error hypothesis.
- Three checks do **not** guarantee recovery of one physical MAC lane if it corrupts multiple data and/or checksum symbols. Code distance bounds codeword errors, not physical component faults.
- Modulo-p arithmetic may alias integer faults: an INT32 change by 65521 disappears in GF(65521).
- Replay using the same permanently faulty lane is not sufficient. Recovery may require checkpoint/accumulator rollback and remapping to a healthy lane, a spare, a CPU fallback, or explicit failure.

For an *illustrative*, not validated, four-lane schedule in which output j uses lane (j mod 4), one faulty lane may corrupt up to G/4 group outputs. Checksum-result count proxy (r/G), not true area/traffic/energy cost:

| Group G | r=2 | r=3 |
|---:|---:|---:|
| 4 | 50% | 75% |
| 8 | 25% | 37.5% |
| 16 | 12.5% | 18.75% |
| 32 | 6.25% | 9.375% |

## Ranked candidate directions — PROPOSED, not CONFIRMED

1. **Detection-first, fault-domain-aware replay.** Conservative reference: verify independently; never silently correct ambiguous patterns; restore state and remap for permanent faults. Expensive redundant mappings could be comparison bounds but do not protect common-mode corruption.
2. **Physically aligned groups with r=3 limited correction.** Place groups and checksum work so one physical fault affects at most one full-codeword symbol; correct only unique single-symbol explanations and retry all others. Attractive only if real scheduling and checksum arithmetic support the independence assumption.
3. **Lane-vector erasure or stripe-oriented recovery.** Treat all outputs of one physical lane as one error domain, locate the affected lane and replay/restore its stripe, possibly with independently produced parity. May improve persistent fault handling but requires diagnosis and movement.

## Highest-value unresolved question

For the actual LPDDR6-PIM design, what is the mapping

\[
(\text{fault site, type, persistence, schedule}) \mapsto
(\text{corrupted data symbols, corrupted checksum symbols})?
\]

Hardware generation of checksum weights C W can increase operand width beyond INT8; a wide-precision oracle is not automatically an implementable checksum engine. OD-ECC redundancy reuse has not been established. FP/BF16 needs independent error-free rounding tolerance characterization.

## Proposed next experiments (for daytime approval)

### EXP-20261008-01 — HIGH: MAC-lane fault propagation

Signed INT8×INT8, INT32 accumulator, exact INT64 golden; GEMV W(64×128)·x(128), three input families (signed random, one-hot, same-sign large magnitude). Illustrative four-lane scheduling S4 (row j assigned to lane j mod 4) and hypothetical 16-distinct-lane S16 (row j mod 16). Groups G={4,8,16,32}, checks r={2,3}. Inject within MAC updates: persistent multiplier output stuck at zero, sign inversion, accumulator stuck bits {0,8,16}; transient sign inversion at one specified operation. Five seeds 20261008–20261012, target 100 tiles/seed/input family and 10 sampled transient sites/config after a smoke test.

Measure conditional wrong-output-count histograms, data/checksum co-corruption, syndrome-zero passes, wrong corrections, CE/DUE/SDC, complete denominators. Ideal checksum arithmetic must be labeled *oracle*, with synthetic checksum co-faults separately labeled. Reject unconditional scalar single-error correction for G>=8 if one persistent S4 lane commonly corrupts multiple symbols. Treat S16 as a logical mapping upper bound pending physical feasibility. Required output: 30_experiments/runs/EXP-20261008-01_mac_lane_propagation/.

### EXP-20261008-02 — MEDIUM: full-codeword decoder safety

G={4,8,16,32}, C_j=(1,j) or (1,j,j²), H=[C|-I]. Test exact integers, GF(257), GF(65521), and a wide-field reference; 1/2/3 data faults, checksum-only and mixed faults, errors ±1, ±2^8, ±2^15, ±2^16 and valid ±2^31; modulo alias and correlated e_z=C e_y. Decode only unique one-symbol candidates; otherwise DUE/retry. Exhaustively check small two-symbol patterns where feasible; larger strata target 1 million events/class with seeds 20261008–20261010 after CPU cost pilot. Record NE/CE/DUE/SDC/miscorrection with denominators. Verify the r=2 miscorrection counterexample and the qualified r=3 ≤2-symbol guarantee; do not interpret zero observed SDC as proof. Required output: 30_experiments/runs/EXP-20261008-02_decoder_safety/.

**Both remain PROPOSED.** No Monte Carlo, RTL, long simulation, or resource-intensive work was executed by this nightly summary.

## Conditional future paper claims

A possible contribution is physical-fault-domain-aligned PIM ABFT grouping, bounded correction under checksum faults, and permanent-fault-aware replay. Claims or figures require experimentally established fault propagation, feasible checksum precision/placement, fair CE/DUE/SDC comparisons (including denominators), FP calibration, and storage/traffic/area/performance evaluation. No novelty or savings should be claimed yet.

**Next-day priority:** Review EXP-20261008-01, which determines whether scalar correction is even a realistic design target.
