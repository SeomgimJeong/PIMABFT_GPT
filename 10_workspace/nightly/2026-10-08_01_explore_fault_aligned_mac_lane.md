# Nightly Explore — Fault-Aligned ABFT for a MAC-Lane Fault

**Date:** 2026-10-08
**Status:** Exploratory; no proposal is CONFIRMED.

## Primary question
How should one persistent physical MAC-lane fault map into ABFT symbols so PIEC can safely correct sparse faults and retry/remap persistent-lane cases?

## Why this comes first
A single physical lane fault is not automatically one logical output error. If a lane is reused over many outputs before verification, one persistent fault can corrupt many symbols. If checksum work reuses the same lane pool, the same fault can corrupt data and redundancy. Therefore mapping/protection-domain choice must precede checksum-count choice.

## Literature observations
- Classical ABFT distributes encoded work across compute units and can protect against a single processor failure, so compute-unit mapping is part of the protection model: https://doi.org/10.1109/TC.1984.1676475
- TR-ABFT reuses the same PE array for checking but explicitly excludes permanent hardware faults; same-array checksum reuse is therefore not evidence that a persistent bad lane is covered: https://www.mdpi.com/2079-9292/15/12/2715
- V-ABFT derives weighted-checksum localization under a single-error model; its FP threshold work does not solve multi-output lane faults: https://arxiv.org/abs/2602.08043
- Permanent accelerator faults are commonly handled via localization plus reconfiguration/recompute: https://arxiv.org/abs/2503.04426 and https://arxiv.org/abs/2605.08594
- SProbe (Sept. 2026 preprint) is a novelty warning for generic “strong syndrome + repair/recompute”: https://arxiv.org/abs/2609.19743

## Fault-domain model
For exact arithmetic use an augmented ABFT word v=[y;z] with z=Cy and parity check H=[C,-I]. An error e produces syndrome s=He.

For physical fault domain f, let all errors it can create in one recovery window be e=B_f a. Define its **fault error dimension** d_f=rank(B_f). Deterministic detection of every nonzero error requires H to be injective on im(B_f), equivalently rank(HB_f)=rank(B_f) (ker(HB_f)=ker(B_f)). If B_f uses a full-column-rank basis, HB_f itself is injective. Thus necessarily

r >= d_f,

where r is the number of scalar checks.

Therefore, if one persistent lane can create m independently varying output errors and m>r, some nonzero lane-fault pattern is necessarily invisible to r scalar linear checks. This is a linear-algebra limit, not a Monte-Carlo artifact.

Localization is harder: possible syndromes for f form U_f=im(HB_f). If syndrome spaces for two fault domains overlap, one syndrome has multiple physical explanations. Reducing d_f through mapping can therefore be cheaper and more reliable than adding checks.

## Checksum-path contamination
With y_hat=y+e_y and z_hat=Cy+e_z,

s=C e_y-e_z.

If the same bad lane computes both data and checksum work, one physical fault can corrupt both. A common-mode pattern satisfying e_z=C e_y is invisible. Thus checksum reuse on the same lane is not automatically independent redundancy.

## Candidate direction
The strongest current direction is **two-tier recovery**:

1. **Sparse/transient output-local error:** correct only when the syndrome lies in a provably safe one-error region; otherwise retry.
2. **Persistent physical lane:** detect, use repeated stripes or mapping-diverse retry to localize persistence, then remap/quarantine and replay.

A promising mapping is **fault-aligned striping**: construct each verification stripe so a physical lane contributes at most one independently valued symbol. A four-lane PU alone makes small stripes expensive, so the useful form may span multiple independent PUs at the same logical epoch.

A retry can also add information. If run q uses logical-output-to-lane permutation pi_q, a permanently faulty lane l appears at logical position j_q=pi_q^{-1}(l). Changing the permutation makes the error move predictably if it follows the physical lane. Retry is therefore temporal redundancy, not merely repetition.

## Design implication
Do not fix r=2/3/4 yet. First construct a fault-to-symbol incidence matrix for candidate schedules and derive:
- symbol multiplicity per physical fault,
- fault dimension d_f,
- whether data/checks share a fault domain,
- syndrome aliasing,
- checkpoint/retry state.

Then choose the checksum/code.

## Experiment candidate for later synthesis
Model four lanes with configurable output epochs and compare:
1. naive multi-epoch grouping,
2. per-epoch striping,
3. synthetic cross-PU striping,
4. cyclic lane permutation on retry,
5. checksum work on same vs separate fault domains.

Measure corrupted data/check symbols, syndrome rank, zero-syndrome nonzero errors, localization ambiguity, and whether a second permuted run resolves it.

**Decision:** if mapping/retry reduces a full-lane fault to one logical error or known erasure, small-r ABFT remains viable. Otherwise PIEC should handle full-lane failure as detection + quarantine/remap/replay, not direct algebraic correction.

## Main conclusion
A MAC-lane failure must be treated as a physical fault domain, not assumed to be one ABFT symbol error. The strongest current direction is fault-aligned striping + strict sparse-error correction + mapping-diverse retry/remap for persistent lanes.

The stress pass should try to break this by testing the practicality of cross-PU striping, independence of checksum execution, and novelty against permanent-fault localization/remapping work.
