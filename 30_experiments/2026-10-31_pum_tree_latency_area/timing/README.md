# Finite-resource timing sensitivity MODEL

`prepare(build_dir=None)` compiles the C++ event scheduler. `benchmark_trial`
returns host replay cost and MODEL latency, never native PUM timing.
`freeze_scenarios(root, jobs, absolute_deadline, workers=1, max_scenarios=1)` must
run before any confirmation plan/seeds. It screens the fixed discovery IDs0–15
per full profile and stores an immutable hardware freeze. The default admits one
matched RTL-ring scenario to retain broad discovery coverage. Up to four declared
sensitivity points can be screened. Selection uses discovery only. The first two
points model exact pipelined/shared ring controllers; further multi-stage
sensitivity points are explicitly unmatched to RTL.

`run_campaign(root, absolute_deadline, workers=1)` consumes that freeze and closed
confirmation chunk traces. Deadlines use Unix epoch `time.time()`. No draws or
resampling occur. Partial closed chunk results retain actual n. Empirical P99
from n16 is labelled diagnostic; it is not a stable-tail certificate.

The DAG contains every checked subtree and parent. Every implicit PASS pays PUM,
capture and normal service. Sparse alarms add actual candidate-support work and
full-tuple feedback. Parents wait for complete returned state. Finite outstanding
slots include waiting, executing and blocked responses. Downstream pressure holds
upstream slots. A dedicated bounded writeback queue shares the **same PUM issue
ports** as arithmetic and has priority over new compute. No requests are dropped.
The global comparator delays the next checked level until all groups commit.
The matched ring has the RTL's single outstanding FIFO, shared alarm engine and
one admission/commit per cycle. Full-ring admission uses the previous cycle's
occupancy. A representable CORRECTED head remains until full physical writeback
ACK; its slot and parent readiness remain held until that ACK. Eight actual
Icarus DAG traces compare every admission, output eligibility and commit cycle
against both C++ and the literal cycle-step reference.

This declared sensitivity mapping supplies16 resources of64 bit sites/cycle. It
charges MAJ/COPY/NOT/INIT bit sites and assumes128 bit sites per source-generation
weighted term. Source generation runs behind a global preparation barrier; final
output collection runs after all roots. Both costs are explicit. At4K shape,
each fixed contiguous256 DATA rows belongs to one PU. Its checksum work stays
on that same PU. M0 full-row broadcasts gang across all16 PUs, rather than putting
4096 rows on one PU. The baseline tree and mapping are independent of g/L.
Round-robin source admission prevents one PU from filling every source slot.
Protected grouping uses g+check role work packets on those fixed PUs. These are MODEL
mapping choices, not verified MIMDRAM command lowering or calibrated throughput.
`mapping_fairness.json` retains actual4K2g×2L baseline-invariance and clean
P0>=M0 checks. A fully expanded below-L small-DAG sensitivity comparison retains
equal arithmetic bit-site counts and any macro-versus-full timing difference.
500/1000MHz are hypothetical conversions, not timing closure.

Isolated empty-queue latency is separate from the explicitly reported closed-loop
depth1 stream (inject the next GEMV at the previous completion). Overlapping-GEMV
throughput is unmeasured. Unit utilization, all per-stage waiting/holding, normal,
alarm, feedback and shared-PUM-writeback work are retained per attempt.

`python3 timing/replay.py --selftest` compares160 randomized small DAGs against an
independent literal cycle-stepping simulator, including queue saturation,
same-cycle order, writeback contention and global barriers. TemporaryDirectory
checks cover pre-heldout freezing, exact trace identities and partial coverage.
