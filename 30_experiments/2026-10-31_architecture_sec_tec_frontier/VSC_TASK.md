# VSC task — EXP-20261031-02

## Deliverable and authorization

The user requests4K² CS-1/CS-2-referenced error/overhead research and GitHub
publication of a necessary long experiment. This is the concrete implementation
and bounded execution contract. Long execution has NOT started in ChatGPT.
Existing32-attempt SEC discovery is complete and retained; do not relabel it as
99% certification or pretend the remaining architectures are implemented.
No scheduler, global core_config, unrelated PIM/C2M campaign or existing result
is changed by this task.

Deliver per epsilon1/2/3% and each declared fault channel: true M0 and corrected
rates, exact confidence, a SEC frontier and a TEC frontier, normal/alarm costs,
and the lowest-cost supported choices. Do not require M0 to fail; do not tune
input distributions or fault directions to manufacture an ABFT benefit.

## Stage0: first read and implementation gates

Read AGENT_WORKFLOW, CURRENT, this README/config, pilot source/receipts and relevant
primary paper sections. Run `python3 preflight.py` before changing implementation.
Use a new timestamped run directory under
`30_experiments/runs/EXP-20261031-02_architecture_sec_tec_frontier/`.
Keep seed namespaces, source hashes, build commands, original records and failures.

Implement architectures by priority in config.json. The existing C++ pilot only
implements integer SEC for complete-product tree blocks plus healthy external
block accumulation. It is a starting point, not a universal campaign executable.

- Generalize SEC, compact integer TEC g2/g4/g8; choose and validate larger-g codes
  explicitly. `design.py` supplies matrices/ranges. Never reuse old moment solvers
  for a changed K. Exact rational/integer arithmetic and checked overflow required.
  The old backend intentionally blocks g>8 for t>1; remove that gate only after
  implementing/validating a suitable decoder, not by suppressing the exception.
- Separate reduction topology from execution width: include serial fixed-final-width,
  serial growing-prefix-width, and balanced-tree growing-level-width controls.
  Earlier serial/tree NMSE differences combine both changes; never attribute the
  full gain to topology alone or claim native log-depth latency without mapping.
- A sensed MAJ output flip consistently restores destructive operand cells.
  Reuse actual full-adder equations. Fault-free bypass and sparse event skipping
  must match scalar faulted evaluation. COPY/MOV/NOT remain healthy but charged.
- Implement signed row/column bit weighting for MVDRAM-derived execution. For
  whole-integer ABFT encode R=KW BEFORE decomposing each role. Reconstruct every
  complete role integer before decoding. Per-plane checks require separately
  encoded R_h and genuine computation of its multi-bit checks.
- B is physical chunk size, L logical decision interval. For L>B, capture still
  occurs per B; record chunk and bit-weight external work. No g/L limit inferred
  from MVDRAM's128-row chunk implementation without accounting for partitions.
- Prefix feedback is a distinct stateful producer. For each checkpoint, compute
  new L products and block tree in PuD, merge with the prior prefix in PuD, then
  decode all data/check prefix states and return the entire corrected tuple.
  On DUE retain the original whole received tuple, not partial patches.
- M1/P0 feedback changes future operands. Simulate separate counterfactual state
  paths; common IID random numbers do not make them the same physical trajectory.
  A data-dependent channel may also change probabilities after state divergence.
- Hierarchical reduction must check later merge/root operations. A corrected leaf
  followed by unchecked faulty global reduction is a separate unprotected-tail arm.

Required validation before MC:

1. signed source/product/partial/prefix ranges and all sign extensions;
2. H column independence and all <=t supports including checker errors;
3. T0 syndrome, exact repairs, raw DUE immutability, out-of-radius miscorrection;
4. scalar/accelerated MAJ and carry behavior, deterministic single-fault controls;
5. p0 full GEMV for every implemented architecture; initial/middle/final feedback;
6. independent hash-verified input regeneration plus NumPy integer gold;
7. hand-derived tiny operation/capture/writeback counts; tail groups/chunks;
8. end-to-end fixed trace after DUE: do not stop sampling because failure was seen.

For the original MVDRAM dual-track MAJ3/MAJ5 implementation, Pe(MAJ5) is not supplied
by the MAJ3 plots. Use an explicitly labeled MAJ3-only functional lowering first,
or report MAJ5 calibration UNAVAILABLE. Do not assign equal p silently.

## Stage1: benchmark and bounded pilot

Primary shape4096×4096, fresh joint uniform signed INT8 W/x. 1024² is a development
and runtime check, not a quality-pruning oracle. Retain positive/narrow/near-zero
controls separately; do not pool them or claim model accuracy/PPL results.

Primary probabilities are Fig21 graph-IID proxies1.7e-6 and2.6e-6; source metadata
must retain approximation and geometric-mean semantics. Keep1.1e-6/1e-6 MAJ
benchmark proxies and9.2e-5 Base as distinct secondary anchors. Physical CS
calibration, per-input tables and joint masks are currently UNAVAILABLE.

Start SEC with config's anchor sets. In particular verify g8/L4 with more than
the four retained discovery inputs; test its neighbors g4/L4,g8/L2,g8/L8,g16/L4.
For MVDRAM integer reconstruction, prioritize B64/128, g4/8/16/32, L=B,2B,4B.
Do not launch the full Cartesian product of every architecture/g/L/p.

Pilot32 per allocated cell, cap72 protected producers total. Keep matching M0
and M1, deduplicate true identical companions without adding samples. Same W/x
fixtures may be paired across profiles; fault identities may be shared only where
semantic operations agree. Physically coupled channels need explicit event/mapping.

Benchmark per-profile time and memory first. Defaults8 workers, cap16 subject to
affinity minus2 CPUs and memory. One thread/worker. Total long-run wall cap6h,
output20GiB. Do not launch a predicted stage beyond the remaining budget.
Save PARTIAL/UNAVAILABLE instead of filling missing outcomes with gold or counts.

## Stage2: refine measured frontiers

Allocate at most24 additional producers,128 attempts each. Freeze their candidates
before drawing the refinement data. SEC first; add TEC near SEC boundaries and
where larger g/L could lower total cost. Consider g64 or L256/512 only after code,
precision and physical chunk allocation gates. Failure to certify a cell is not
proof of failure. Do not assume monotonic quality in g,L or matrix dimensions.
Do not discard a4K candidate because its1K diagnostic failed.

Compare M0 architecture changes separately from ECC benefits. If input-controlled
COPY removes every MAJ in a L1 offload path, report M0's resulting quality and
external work rather than crediting SEC with computation that was moved away.

## Stage3: freeze independent confirmation

Select at most8 producer configurations and fix the population, code, widths,
topology, B,L,p, policies, seed namespace and n=2000 before running. Use a new
independent namespace. Do not pool discovery/refinement with confirmation.
Paired policy outputs or duplicate replays are not independent samples.

For every attempt evaluate exact integer e=yhat-y, E=sum(e_i²), Q=sum(y_i²).
1%:10000E<=Q; 2%:2500E<=Q; 3%:10000E<=9Q. If Q=0 require E=0.
Report successes, n, one-sided exact95% lower/upper, pointwise target support.
Lower>=.99 supports the target; upper<.99 excludes it; otherwise UNRESOLVED.
Do not stop a fixed confirmation cell early based on outcomes. If interrupted,
preserve completed/remaining identities and do not call it confirmed.

A simultaneous multi-cell guarantee requires a predeclared family and adjusted
alpha; distinguish it from pointwise results. A1% certificate includes2/3% for
the same frozen cell, but independently selected per-epsilon cells are separate.

## Mandatory counters and final comparison

- exact restoration, DUE, wrong acceptance and numerical quality remain distinct;
- E2 distribution, reference norm, absolute residual and high/sign-bit tails;
- MAJ/COPY/NOT/reset/source loads, role widths and live scratch/state;
- W/checksum storage with packed and actual allocation, amortized generation;
- capture, intermediate reads and corrected full-state feedback bytes;
- normal syndrome equations/terms, alarms, solve work and postrepair checks;
- external row-weight and chunk aggregation terms, queue/bandwidth/buffer demand;
- logical field packing versus actual row/burst/column allocation;
- physical/native cycles and synthesized corrector area remain OPEN unless measured.

g or L alone is not cost: larger g can enlarge the solver; larger L can add PuD
arithmetic; L>B may not reduce capture. Return nondominated cost/quality candidates
and select SEC first where the target is supported, with TEC cost alternatives.

## Records, audit and publication

Write raw vectors/receipts via temporary files, close, fsync, atomic rename, and
read compressed records to EOF before reporting completion. Preserve failed or
truncated originals. Identical-seed recovery is a replay, not added samples.
Audit saved results independently and regenerate selected W/x for NumPy gold.
All runs must retain exact seeds as integers, never JSON float round-trips.

Publish compact source/config/results/analysis and index to main after reconciling
remote changes, no force. Large lossless raw trees stay outside Git with checksums
and accessible retrieval instructions. Do not label the physical CS model or final
4K²99% frontier DONE merely because this functional bounded campaign finished.
