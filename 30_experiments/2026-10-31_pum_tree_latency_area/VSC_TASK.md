# VSC handoff — EXP-20261031-03

## Question and scope

Can fully-PUM4096² signedINT8 GEMV attain P(relativeL2<=1/2/3%)>=99% with SEC
preferably, or TEC, at acceptable end-to-end latency and corrector area?
Minimize added latency, repair service and total checking/correcting circuitry;
g,L are design coordinates, not independent optimization goals.

Publication is within the user's earlier explicit request to upload necessary
long experiments. This package is PROPOSED/HANDOFF_READY. It does NOT launch
heavy execution or approve scheduler changes. Use a new explicitly launched run.
Read AGENT_WORKFLOW, CURRENT, this README/config and the predecessor's current
manifest, frozen plans, validation and audit before implementation.

Do not edit/restart/extend EXP31-02, change its confirmation selection, or consume
its remaining budget. The source snapshot in config is immutable provenance,
not a claim that remote main or the running process remains at that snapshot.

## Stage0 — reconcile evidence and instrument without changing arithmetic

1. Inspect EXP31-02 completion/partial status. Audit saved dense outputs and counters
   before importing discovery. Its nomination record's fully-PUM SEC g8/L4,
   p2.6e-6 rate0.375 is48/128 at1%; do not substitute the external-merge4/4 pilot.
   Importing a draw does not create a new sample or belong to fresh heldout.
2. Reuse validated exact integer SEC and compact TEC g2/4/8. Larger TEC parents
   remain UNAVAILABLE until a separately validated decoder exists. Keep source,
   build, code-matrix, fault-graph and profile hashes. Check overflow.
3. Primary producer: wx_pud_hierarchical_checked_tree, complete signed products,
   balanced growing-width trees; L is bottom checked subtree size. Check every
   later parent merge including the final root. Children cannot be consumed before
   their checked/returned state is committed. Data AND check state are preserved.
4. Keep M0 natural-width/no-check and M1 correction-disabled separate from P0's
   stateful corrected path. Feedback changes future operands. M0's canonical full
   balanced-tree arithmetic must not change with g,L when only check placement
   changes: stable node coordinates and fault-site mapping, widths and same inputs.
   Compare graph hashes and use paired samples where operations truly match.
   Any topology, timing, mapping, resource or external-merge change gets a distinct
   baseline ID. Fix the earlier label conflation of L/check placement and offload.
5. Nonzero syndrome + no <=t valid candidate is DUE. CORRECTED is a decoder action,
   not gold-certified success. Distinguish miscorrection from syndrome-zero
   undetected errors, wrong acceptance, unmaterializable candidates and raw DUE.
   One faulty integer role may contain many bit errors; do not count MAJ faults as
   role errors. Gold is evaluation-only.
6. On DUE keep the WHOLE received raw tuple, continue later operations, never retry.
   Baseline correction rewrites the complete tuple. An optional changed-fields-only
   return must preserve identical logical state, include checker-only changes,
   guarantee atomic parent readiness and document actual partial-write support.
7. Add an implicit deterministic node DAG and sparse records for ALL nonzero-syndrome
   events: trial/profile/node IDs, interval/depth, parent/child IDs, PASS/CORRECTED/
   DUE, changed data/check fields, full feedback, solver work and branch width.
   Omit ordinary PASS records only when exactly regenerable from the DAG. Record
   no gold-dependent event used for scheduling or decoding. Export both raw and
   repaired state paths where relevant; do not reuse M1's divergent operands.
8. This timing replay assumes time-independent semantic IID faults. If scheduling
   changes operands, physical column mapping, timing-dependent probabilities or
   interference, regenerate the actual producer; the prior fault trace is not valid.

Validate clean signed products, exact code supports/checker errors, postrepair state,
DUE continuation, first/middle/root feedback, tail groups, scalar/fault-accelerated
agreement, independent NumPy gold, and small hand-counted DAG/event schedules.
Demonstrate baseline invariance for at least two g and two power-of-two L choices.
Prove event-enabled and event-disabled runs have identical values/counters/seeds.
The no-ECC graph must include every reduction node in PUM.

## Stage1 — dedicated hierarchy quality frontier

Primary4096² fullrange signedINT8 W/x; p1.7e-6 and2.6e-6 graph-IID proxies.
The user expanded the g,L evaluation on2026-11-01. Use these canonical candidate
sets from config, with g1 excluded:
- SEC g={2,4,8,16,32,64};
- supported compact TEC g={2,4,8};
- L={1,2,4,8,16,32,64,128,256,512} for either strength.
Conditional TEC g={16,32,64} is UNAVAILABLE_DECODER until the exact code/solver/
width/full-producer gates pass. A mathematical matrix alone is not an implementation.

The supported universe is180 p-specific cells (90 code/g/L combinations x2 p).
The60 larger-g TEC cells are a separately labeled unavailable catalogue.
Nineteen SEC plus eleven TEC coarse anchor pairs give60 primary-p pilot requests.
g4/L2 for BOTH SEC and TEC at BOTH primary p is the retained reference.
Pilot16/profile, maximum64 producers total, then refinement64 for at most12 frozen
profiles. Exact initial pairs and coverage labels are in config/search_plan.json.
These are requested cells, not already sampled or guaranteed runtime admission.
Use existing audited discovery to avoid duplicate sampling where hashes agree.
1K diagnostics are useful for implementation, not4K quality pruning.
Do not launch the full Cartesian grid blindly. Check both axes independently:
at fixed g vary L, and at fixed L vary g; do not compare only diagonally larger
g,L. The extra four pilot slots may serve newly frozen axis neighbors. Use discovery
to freeze any further/refinement list before its fresh draws, separately per p,
code and epsilon. Do not assume monotonic quality or automatically infer a full
frontier from one passing/failing neighbor.

Return per-epsilon tested boundary tables/heatmaps and latency/repair/area Pareto
points. The largest supported tested g or L is not a proven global maximum.
A1%-passing point also covers2/3%, while larger low-cost2/3% points need their own
evidence. Every universe cell must appear with actual n/stage and one of MEASURED,
NOT_RUN/ADAPTIVE_POOL, NOT_ALLOCATED_BUDGET, PARTIAL or UNAVAILABLE_DECODER.
Never turn missing allocation or slow simulation into a quality failure.

Reserve nomination and runtime capacity for hierarchy SEC AND TEC. The predecessor
spent its confirmation capacity on other architectures; do not silently repeat that
allocation. At least one promising SEC and one TEC fallback per primary p should be
considered for the first four strength/channel heldout slots. Up to four additional
slots may compare distinct cost-saving2/3% points or competing g,L at the measured
boundary. Do not fill a reserved slot with an obviously failing cell just to meet
a count. This is a coverage reservation, not a demand
to confirm clearly failing points. Use fixed-sample discovery confidence to exclude
a named4K cell, never infer monotonicity or physical impossibility from a bad bound.

Benchmark each prospective stage at actual4K. Freeze supported profile/population/
p/widths/K/fault graph/policy and n2000 before independent heldout sampling.
Use fresh namespaces. Cap eight heldout producers. Declare each nomination's target
epsilon; a2/3%-cost point is not a1% nominee. If all intended fixed batches cannot fit
theUNCHANGED6h budget, freeze fewer by the reserved priorities BEFORE drawing heldout,
or mark missing class/channel PARTIAL and save a concrete continuation proposal.
Never quietly reduce n, drop a strength because it is slow, or stop on outcomes.
The larger producer caps do not authorize extending6h, adding workers or creating
automatic continuation runs. Save the admission projection and unallocated cells;
a partial grid is reported as PARTIAL coverage, not as an evaluated180-cell grid.

Evaluate exact E=sum((yhat-y)^2), Q=sum(y^2):
1%10000E<=Q;2%2500E<=Q;3%10000E<=9Q;Q0 requires E0.
Report success/n and exact one-sided95% Clopper-Pearson bounds. Lower>=.99 supports,
upper<.99 excludes, otherwise UNRESOLVED. Discovery is not heldout. Simultaneous
claims require a frozen family/alpha adjustment; paired policies/replays are not
independent samples. Keep all negative outcomes and norm/absolute-error tails.

An optional input-controlled COPY producer may replace AND under the healthy-MOV
assumption, as a NEW graph after clean/fault validation. For8bit full products,
253->189 is only a structural MAJ calculation, not a transferred probability or
native latency claim. Compare matched baselines; do not add this ablation to every
cell or substitute it silently when a baseline fails.

## Stage2 — finite-service latency and repair work

Use the EXACT same full-PUM M0 graph, mapping, PUM resource budget and input draw
as the protected comparison. Checksum producer time/resources count too.
An extra checksum lane is neither free nor automatically serial: map it explicitly.

Keep all of these separate:
- normal verification calls;
- nonzero-syndrome alarms;
- decoder CORRECTED invocations, changed fields and full feedback commits;
- gold-confirmed repairs, miscorrections, undetected errors and raw DUE;
- computational solve work and physical writeback commands.

Implement a dependency-aware discrete-event scheduler. Represent PUM operations and
MOV, input capture, normal syndrome pipeline, alarm solving, commit/writeback and
parent readiness. Finite ports/queues/buffers, initiation interval AND response
latency, backpressure, nonpreemptive service and resource contention must be explicit.
Never drop requests or assume an infinite queue. Compare per-group/subtree progress
with a global barrier comparator. A rare per-tuple alarm can frequently stall a wide
SIMD batch; do not estimate global slowdown as just the alarm fraction.

Timing tiers:
A. MODEL sensitivity with a declared parameter file, bounded resources and provenance.
B. Native command lowering mapped and checked against MIMDRAM-style moves/MAJ/ADD
   schedules; otherwise keep NATIVE_TIMING_UNAVAILABLE.
Host C++ runtime is neither tier. Summed MAJ bit-sites and log-depth are not cycles.
Include realistic collection/feedback service or explicitly name an ideal-interface
bound; byte count is secondary but cannot become zero-time movement by omission.

Screen hardware-resource scenarios on16 predeclared discovery trace IDs/profile,
not hand-picked alarm-free traces. Use config's verifier/repair lanes and queue
sizes. Freeze at most four hardware scenarios before replaying ALL fixed heldout
attempts. Sparse event logs plus deterministic PASS DAG are sufficient; do not
materialize billions of ordinary PASS rows. Benchmark replay cost, retain full
trace identities and lossless compression. Any batching optimization must match a
literal small-DAG simulator, including queue saturation and same-cycle ordering.

Deliver per attempt:
baseline and protected total latency, increase%, normal/solve/feedback/queue stall
components, critical path, correction invocations, changed fields, DUE, max queue/
buffer occupancy and unit utilization. Summarize P50/P95/P99/max with the actual n.
Few diagnostic traces do not support a stable P99 claim. Report throughput separately
from isolated empty-queue GEMV latency; any steady stream must name injection timing.

A useful sanity check is total normal service C*II/(P*f), with
C=(M/g)*(2N/L-1), depth=1+log2(N/L) for divisible power-of-two geometry.
This is a resource-work scale/lower constraint, NOT added latency.
L grows -> fewer checks, but not proportional reduction in actual repairs; label
the same faulty arithmetic graph explicitly.

## Stage3 — RTL size/latency of the service, not just a decoder function

Implement synthesizable integer logic with exact reference-equivalent policies:
- normal syndrome/check fast path;
- alarm locator/solver and repair;
- pipeline registers, input/response queues, readiness state and atomic feedback
  controller necessary for the reported scheduler throughput.
Charge each replicated instance and shared unit. Report source/check-producer
resources separately from the correcting digital circuit.

Compare at least SEC shared versus SEC pipelined-normal/shared-alarm; add compact
TEC as fallback. Use candidate-support sequential work as a design input, not a
direct area ratio. SEC can locate by s2=a_i*s1, no compulsory general divider.
TEC must perform the actual exact/integral/candidate validation, not a BCH/GF
decoder with different arithmetic.

Derive widths for ARBITRARY received words and solver intermediates, not only clean
outputs. Example root data28bits, SECg8 check fields31/33bits; syndrome can require
34bits. This is a range example, not a universal solver width. Reject truncation
and preserve unmaterializable-candidate semantics. Do not reuse a13bit/32bit cap.

Validate RTL versus the exact C++/Python reference on no-error, every correctable
data/check support, overflow boundary, out-of-radius DUE/miscorrection, and protocol/
backpressure controls. Required checks should target arithmetic and state behavior.
Use the same library/PVT/timing constraints for comparisons. Scenario500/1000MHz is
not an established target. Report cell area (or clearly named generic normalized
area), actual slack, normal/alarm latency and II, queue/control storage, and area
scaled by the frozen resource configuration. No PDK/tool means UNAVAILABLE rather
than invented um²; no native schedule means MODEL rather than measured ns.

## Resources, output and decision

Use new run path in README, immutable manifests/seeds/source/build hashes, temporary
writes/fsync/rename, EOF/CRC readback and independent audit. One explicit launch:
6h wall including gates/analysis,8 default/16 maximum single-thread workers,
reserve2 CPUs,20GiB raw/output cap. Benchmark first, preserve PARTIAL at caps.
No automatic second launch, budget extension, predecessor edits or scheduling.
Do not start alongside the predecessor by default.

Final candidate table: architecture/code/g/L/p/epsilon; success/n/CI; full-PUM M0
latency and protected P50/P95/P99; repair/feedback counts; verifier/repair instance
counts, II and response latency; normal/solver/queue/control area; status/provenance.
Return a Pareto set in added latency, repair service and area subject to the99%
quality condition. Always include measured no-ECC outcomes; ABFT benefit is not
assumed. SEC-only and TEC points may have different optima per epsilon/channel.
Explain what remains MODEL, UNAVAILABLE or unconfirmed, and what result would
change the recommendation. No automatic canonical architecture adoption.

Publish compact source/config/validation/results/analysis and update indexes on main
without force, reconciling remote changes first. Large lossless events/vectors stay
outside Git with checksums and retrieval instructions; never discard negative data.

