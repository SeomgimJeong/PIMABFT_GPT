# Fully-PUM GEMV: quality, latency, repair frequency and corrector area — EXP-20261031-03

**RUNNING —2026-11-01 16:39:15 KST; single original 6h launch.**

The user explicitly requested pulling, executing this new experiment and pushing
its results. Implementation controls passed and the official launch is running
with16 one-thread workers. Run: `30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900`.
Completion will be received from the controller
output/exit signal, without repetitive manual progress queries. The original
proposal status retained in config/preflight is historical registration provenance.
The user prioritizes added GEMV latency, actual correction operations and correction
circuit size over capture-byte volume. Complete signed multiplication and ALL
reduction stay in PUM. A separate healthy verifier/corrector remains the baseline.

This dedicated launch follows the explicit execution request. It preserves the
predecessor's frozen confirmation and does not change a scheduler. The historical
proposal below is registration provenance, superseded by this execution status.

## Why this follow-up is needed

Read [VSC_TASK.md](VSC_TASK.md) and [config.json](config.json).
The predecessor at snapshot `029daa6c68736308bbe15d96828fc71e9c295a1f` has completed
59x32 pilot and12x128 refinement attempts; five SEC producers are in a frozen
2000-attempt confirmation that was still RUNNING in the inspected snapshot.
The hierarchy nominee and both TEC nominees were NOT_ADMITTED_BUDGET.
Their missing heldout data are not measured failures or certificates.

[The nomination record](../runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/confirmation_nominations.json)
records fully-PUM hierarchical SEC g8/L4, p2.6e-6, at **48/128 (37.5%) for the1% cut**.
This is scoped refinement evidence. It is not the earlier4/4 discovery result
from a different architecture with healthy external final accumulation; it says
nothing by itself about that point's2/3% cuts or all other SEC configurations.

The predecessor reporter explicitly leaves native cycles, corrector area and a
finite service model OPEN. Hence simply repeating its broad architecture search
will not answer the user's current decision.

## One campaign, three linked deliverables

1. **Quality boundary:** dedicated fully-PUM hierarchical SEC/TEC discovery,
   followed by independent frozen confirmation of promising candidates. Return
   P(E2<=1/2/3%) with exact confidence; do not maximize g,L at the expense of
   latency, area or reliable output.
2. **Latency and repair scheduling:** preserve stateful arithmetic; export a
   deterministic DAG plus sparse alarm/repair events. Replay finite verifier,
   corrector, queue and writeback resources against the matched no-check tree.
   Measure end-to-end latency, P50/P95/P99, stalls, actual repair invocations,
   changed fields, DUE and wrong acceptance. CPU simulation wall time is not PUM
   latency. Counts and log-depth are not native timing.
3. **Corrector implementation:** synthesize normal syndrome/check logic,
   alarm decoder, buffers and feedback controller under common constraints.
   Compare shared and pipelined SEC against compact integer TEC. No PDK means
   normalized generic area, not fabricated square-micrometre silicon area.

Primary p1.7e-6 and2.6e-6 are approximate PuDGhost Fig21 geometric-mean **IID
transfer proxies**, not measured MIMDRAM CS channels. Keep p1e-6 and9.2e-5 as
secondary anchors. No retry, T=0, raw whole-tuple DUE fallback, no clipping/gold
replacement; data/check MAJ are faulty, MOV/COPY/NOT/capture/corrector healthy.

## 2026-11-01 user-requested g,L expansion

| code | supported g candidates | L candidates |
|---|---|---|
|SEC|2,4,8,16,32,64|1,2,4,8,16,32,64,128,256,512|
|compact TEC|2,4,8|1,2,4,8,16,32,64,128,256,512|
|larger-g TEC|16,32,64: conditional, currently UNAVAILABLE_DECODER|same L catalogue; no extrapolated results|

g4/L2 remains the reference for both codes. Preserve the main practical g>=4
target; g2 is a small-group reference and g1 is excluded. L remains the bottom
checked subtree size; every upper merge/root is still checked in PUM. Larger L
does not move final accumulation externally.

The supported candidate universe has180 p-specific cells; the separate conditional
TEC catalogue has60 unavailable cells. Nineteen SEC and eleven TEC anchor pairs
request60 coarse pilot cells across the two p. A staged plan caps producers at
64 pilot /12 refinement /8 heldout, keeping n16/64/2000 per admitted cell.
The existing6h/16-worker/20GiB maximum remains; requested or unallocated points
are not measured points. [search_plan.json](search_plan.json) lists the exact
candidate identities, anchor requests and unavailable cells, all initially NOT_RUN.

Compare same-g/different-L and same-L/different-g neighbors, then freeze fresh
refinement/confirmation per1/2/3% frontier. Reserve strength/channel confirmation
coverage before using extra slots for larger low-cost g,L points. Return actual
coverage, confidence, latency/repair/area Pareto choices and unresolved cells.
Do not infer monotonicity or a universal maximum from the bounded grid.

## Small implemented part

`python3 preflight.py --output preflight_result.json --plan-output search_plan.json` is runnable now. It verifies the pinned analytical source,
validates the compact code minors, and reproduces structural checks/depth,
full-tree MAJ, word widths, candidate-support counts and conditional TEC exact-event
bounds. [preflight_result.json](preflight_result.json) is **analytical preflight
only**, not a new Monte Carlo run, native latency result or RTL synthesis.

For4096² and all upper merges checked:

| candidate | total checks | checks on one dependency path |
|---|---:|---:|
|SEC g8/L4|1,048,064|11|
|TEC g4/L2|4,193,280|12|

The conditional IID model gives TEC g4/L2 at p2.6e-6 a whole-exact sufficient lower
of approximately99.62597%, including upper merges. This is a conservative existence
point, not the cheapest config or a physical certificate. Its cost motivates the
SEC-first latency/area search.

## Execution and publication

Use the existing five-engine backend as a pinned dependency; implement the missing
timing/event/RTL components in this new campaign. Inspect and audit predecessor
outputs before reuse. Do not mutate an active predecessor producer or its seeds.
Benchmark first, cap one explicitly launched batch at6h,8 workers default/16 maximum,
and20GiB outputs. A cap produces PARTIAL, never a smaller hidden confirmation size.

Output path:
`30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/<unique-run-id>/`.

The final selection table must show code/g/L/p, quality successes/n/confidence,
latency increase versus the same fully-PUM M0, repair count distribution, verifier/
corrector lane counts and total synthesized area including queues/control.
Unsupported or unmeasured fields stay OPEN. Architecture selection remains a
proposal until the user reviews the evidence.

