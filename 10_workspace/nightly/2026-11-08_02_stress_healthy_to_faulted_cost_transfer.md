# Stress / Falsify — healthy timing does not identify faulted cost

- Date: 2026-11-08, Asia/Seoul; heartbeat2026-11-07T17:58:12.650Z.
- Status: STRESS / QUALIFIED BRIDGE CLAIMS SURVIVE / FAULTED COST OPEN.
- Read branch: main at `0f973dc709ebebfe1eab4d4c28c05d2f626c1670`.
- Target: [tonight’s Explore](2026-11-08_01_explore_faulted_reliability_cost_bridge.md): joining healthy native timing, faulted quality and finite correction service.
- Work: scoped published-source reading and small deterministic arithmetic/circuit/protocol controls. No new simulation, fault MC, build, server/process query, replay or scheduler action.
- This heartbeat explicitly authorizes this one report on main; D35 supplies no additional publication scope.

## 1. Verdict

**No serious counterexample was found inside Explore’s complete stated premises.** Its timing arithmetic, accounting interpretation, extrapolation warning and same-DAG rescheduling argument survive.

The strongest surviving risk is the **unqualified transfer from a healthy cost measurement to the faulted resource/state behavior of a different quality experiment**. Completed full-size P0_FULL is still HEALTHY_P0: no injected faults, alarms, corrections or feedback bursts. It cannot establish population faulted latency or exercise full-size alarm-conditioned credit/lifetime behavior.

Three exact controls sharpen that boundary:

1. Two lowerings can have equal clean outputs and equal MAJ counts but different raw fault laws under the very same IID MAJ-output model.
2. A queue with healthy peak2 can retain16entries after a delayed head ACK; counting compute completion as release gives the wrong capacity.
3. A deliberately incorrect wave/feedback or storage-reuse protocol can pass healthy cases but deadlock or publish a wrong valid codeword when a correction is needed.

These are countermodels and negative controls, **not observed defects in this implementation**. Separate small synthetic fault/protocol controls already exist and may reject the mutations. They must not be erased from the evidence record, or promoted into a full-size fault-population timing measurement.

A new large faulted-native campaign is not a universal prerequisite. Matching reliability and mean-cost marginals can be qualified compositionally through a valid semantic/resource model. The present summaries do not establish that composition.

## 2. What the new completed cases actually establish

[CURRENT](../CURRENT.md) and the directly linked [completed-case publication](../../30_experiments/publication/2026-11-07_gem5_completed_cases/README.md) report seven full-size cases and15smoke cases complete at Nov7 17:58KST. L8 P0 was still running at that observation; L12 and further cancellation/tail cases were incomplete. This pass did not query later state.

| L | M0 | M1 | CHECK_ONLY_HEALTHY | P0_FULL |
|---|---:|---:|---:|---:|
|4|260.218706472s|627.538151793s|694.016676526s|692.752501776s|
|8|258.300042731s|622.020583774s|656.033905760s|Incomplete snapshot|

These are explicit ROI simTicks/10^12, not host wall times. The published checks cover exit0, gold output, counters, drain and frozen source/input/ELF provenance. They are attributed to the published audit, not a new raw-stat/vector audit here.

Every full-size case is explicitly **HEALTHY_P0 / no error insertion**. L4 P0’s2096128 checks and L8 CHECK_ONLY’s1047552 checks all PASS; alarm/CORRECTED/DUE/unmaterializable/feedback bursts are0. Observed maximum ring occupancy is2, with ring-full/HOL wait0.

The full-size fixture is synthetic signed INT8 seed20261103/splitmix64-counter-v1. Real quality MC uses ten selected OPT W/x pairs and a different logical fault execution. Same shape/g/K is not a complete correspondence.

Important resource/ROI facts remain:

- Same16MAT budget: M0 uses all16for DATA/32outputs per batch; protected modes use8DATA+8CHECK MAT/16DATA outputs.
- R=KW preparation is outside ROI. Backing staging/packing, PuD arithmetic, LC/GB, checking/waits, output read and drain are inside.
- DATA8/CHECK10,11,11,11 use full products and growing partial widths; role commands issue serially and reduction groups four columns.
- Ideal MAT selection, serial-DDR movement and500MHz controller/corrector/barrier are stated MODEL boundaries. fully_native_capture=false, whole_top_rtl_equivalent=false, silicon calibration=false.

The [native README](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) also preserves separate small single-symbol, movement and protocol controls. It explicitly leaves previous graph-IID RNG/AP compatibility OPEN/PROXY. Healthy full-size cost is useful evidence within that declared scope.

## 3. Arithmetic audit: useful differences, not causal stage times

Independent recomputation agrees:

| Accounting quantity | L4 | L8 |
|---|---:|---:|
|M1−M0|367.319445321s|363.720541043s|
|CHECK−M1|66.478524733s|34.013321986s|
|CHECK−M0|433.797970054s|397.733863029s|
|CHECK/M0|2.6670514427|2.5398133846|
|Share of increment in M1−M0|84.67523379%|91.44822075%|
|CHECK/M1|1.1059354312|1.0546819878|

The identity CHECK−M0=(M1−M0)+(CHECK−M1) holds. It does not identify three separately removable hardware services. M0→M1 changes DATA resource use, CHECK work/widths, staging, movement and schedule together.

L8’s91.448% share therefore supports examining the protected path in the healthy ledger. It does not show that a particular mover, wider multiplier or reduced DATA parallelism caused that fraction. It also does not establish the bottleneck under a nonzero-fault workload.

The L4 P0−CHECK difference is−1.264174750s. Both are healthy/alarm0 and each mode was run once. Neither a correction speedup, a variance estimate nor a timing bug is established by this difference.

The semantic-checkpoint-normalized differences reproduce31.714916614us/call(L4) and32.469339933us/call(L8). Ideal normalII1/500MHz issue work is4.192256ms and2.095104ms total. The ratios are about15857 and16235. These large ratios motivate inspecting transport/packing/barrier scheduling; they are not a measured per-tuple hardware service or evidence of a unit/clock defect.

The two-point fit also reproduces:

~~~text
D_check = 1.579823538558s
        + 30.961230036735us * call_count.
~~~

It has no validation degree of freedom. L1/L2 plug-ins261.269741215s/131.408930227s are algebraic extrapolations, not accepted predictions. Width/level/burst distributions and L12’s different graph can change the function.

Likewise CHECK/M1 is only the endpoint of the counterfactual “remove exactly that mode increment while keeping M1 unchanged.” It is not a general speedup ceiling for redesigned mapping/overlap.

## 4. Exact fault-law control: even equal MAJ count is insufficient

This small **primitive-model counterexample** uses the selected error unit itself: every MAJ output independently flips with probability p; constants and copies are healthy.

Consider one clean output bit0 and two serial MAJ operations.

~~~text
Program A:
    scratch = MAJ(0,0,0)     # scratch is not consumed
    result  = MAJ(0,0,0)

Program B:
    y       = MAJ(0,0,0)
    result  = MAJ(y,y,0)     # use healthy copies of y.
~~~

Both MAJs are explicitly executed in this primitive program; no compiler removal of the unused write is assumed. Let the two independent output flips be X1,X2. A’s first error is overwritten/unused; B propagates it through a Boolean identity.

| X1 | X2 | A final bit | B final bit |
|---:|---:|---:|---:|
|0|0|0|0|
|0|1|1|1|
|1|0|0|1|
|1|1|1|0|

Therefore

~~~text
P(A wrong bit) = p
P(B wrong bit) = 2p(1-p).

At p=1.7e-6:
    A = 1.7e-6
    B = 3.39999422e-6.
~~~

Both have two MAJs, the same output width and the same p0 answer. In an abstract equal-slot MAJ machine their MAJ service also agrees. Healthy COPYs needed by B must be included as unused COPYs in A before claiming equal **total** command cost; equal MAJ count alone does not establish equal AP/AAP/movement cost.

This falsifies inferring fault equivalence from clean equality plus counts. It changes the dependency graph, so it is **not** a counterexample to Explore’s same-semantic-DAG theorem. It is not a model of either actual multiplier, a decoder failure probability or a claim that B has worse final DEC quality: a one-role raw error may be fully corrected.

The control explains why the compatibility receipt needs dependency/bit-site semantics and publication state, not only p, K, word widths or a total counter. Healthy native validation does not supply that receipt automatically.

## 5. Queue control: healthy peak2 does not identify faulted occupancy

Use **abstract normalized admission intervals**, not native cycles or an assumed capture bandwidth.

In a healthy trace, accept one tuple each interval and release its slot two intervals later. Processing releases before same-boundary admission yields peak occupancy2.

Now retain the same offered stream, but let only the head request’s feedback ACK complete at100. Sixteen requests enter at0..15. All sixteen computations can finish by17, yet an ordered ring releases none before the head ACK.

~~~text
At17:
    accepted = 16
    compute-completed = 16
    ACK-released = 0
    retained slots = 16.

Offer17 at16 must wait.
~~~

If compute completion is incorrectly used as departure, the ledger reports zero live entries while sixteen slots remain unreusable. For actual occupancy the relevant conservation equation is

~~~text
Q = admitted_or_reserved - safely_released_after_ACK.
~~~

This example predicts no current native peak. Actual serialized capture, whole-wave pacing and feedback may prevent this arrival pattern. That unknown flow/service structure is exactly why one healthy peak cannot determine a faulted Q16 envelope.

Correct backpressure keeps admission within capacity and preserves the pending value in its MAT storage; it need not cause overflow or numeric failure. Its stall and row-lifetime costs still belong in the total makespan. Waiting itself adds no faults in the present MAJ-only model.

A normalII or isolated alarm computation time cannot substitute for an end-to-end slot-release service guarantee. Feedback/RMW, head order and live-child storage must have their actual meaning in any queue bound.

## 6. Protocol mutations distinguish healthy evidence from faulted correctness

The following are **negative controls**, deliberately violating the existing protocol contract. They are not injected random control faults, observed source defects or new protection requirements.

### 6.1 A wave/feedback circular wait

Consider a17-tuple wave and Q16. Its first tuple needs a correctable repair. Sixteen tuples are admitted; the17th waits for credit.

A broken scheduler that issues corrected feedback only after **all wave offers are accepted** has this wait cycle:

~~~text
offer17 acceptance
 -> free slot
 -> head feedback ACK
 -> feedback issue
 -> all17 offers accepted.
~~~

No transition can progress. A healthy PASS-only head needs no repair feedback and can release credit, so healthy runs may finish under the same mutation.

This is a liveness failure even with a functioning exact decoder and an in-radius initial arithmetic error. It is excluded by Explore’s capacity/progress/full-ACK assumptions. Published small alarm/protocol controls may already exclude it in the actual implementation.

### 6.2 A late complete patch can still be a wrong patch

Let an old request’s correct repaired tuple be E_K(1), with E_K(d)=(d,Kd). Suppose its row is prematurely freed at decode completion, reused for a new healthy intended tuple E_K(10), and then overwritten by the delayed old patch E_K(1).

The final syndrome is zero, while the new owner’s DATA is1instead of10:90% relative error in a nonzero one-coordinate fixture. Both complete writes can finish and leave zero outstanding ledger events. Event conservation and coherent DATA+CHECK alone do not establish correct ownership/version/lifetime.

Again, this violates the specified lifetime/tag/commit contract; it is not evidence that the current system does it. Separate stale-epoch/full-tuple tests must be credited. The narrow conclusion is that the seven full-size feedback-zero cases and their final drain alone cannot prove this faulted-state obligation.

A valid wrong final tuple supplies no checksum trigger. Retry is disabled; rechecking the same tuple with H cannot identify the intended owner.

## 7. What can legitimately compose across studies

Quality and time require a compatible target:

~~~text
Q_c(mu) = P_(u~mu,F)[return and raw_quality]
C_c(mu) = E_(u~mu,F)[T_c - T_M0].
~~~

The healthy native observation is T(c,u0,F=0,h). It is neither the real-input expectation nor a faulted conditional mean. In particular, “no alarms” and “no injected faults” are different events: wrong valid states can remain PASS.

For a partition into complete outcome/state classes O,

~~~text
E[T] = sum_o P(O=o) * E[T | O=o].
~~~

The current healthy cases identify one restricted execution. They do not identify the missing state probabilities or conditional transport/service times. An alarm-count mean alone also loses burst placement, critical-path and ACK dependencies.

However, the user’s separate quality constraint and **mean** cost objective do not logically require literal paired measurements of quality/time or their covariance. Correctly matched marginal estimands may be combined. One route is:

- Qualify the same arithmetic/decoder/physical publication function and semantic fault identities, or a valid distributional equivalence.
- Bind the workload or establish an applicable input-independence/transport result.
- Use a validated resource/dependency model for faulted admission, service, ACK and drain, labeling proxy/sensitivity scope.

This may use existing MC outputs and mapped resource replay. A new full faulted-native MC campaign is not a universal prerequisite. It is the **valid transport/composition argument** that is missing from the directly read summaries.

The rescheduling theorem survives precisely in its scope: identical deterministic node functions/fault identities, actual committed children, separate live state, exact-once complete execution and no waiting-induced faults give identical values by topological induction. It does not preserve timing, prove liveness, authorize a different MUL/width/L graph or qualify stale/partial feedback.

No deadline metric is added here. If a future task asks for joint quality-before-deadline, that would need its own coupling/metric contract.

## 8. Reliability interpretation and g/L decision

The healthy evidence establishes a scoped L4→L8 normal-cost reduction for one shared synthetic fixture. It does not establish L8’s faulted quality or that extra alarm cores are unnecessary under every workload.

Preserve the useful distinctions:

| Inference attempted | Stress result |
|---|---|
|Completed P0_FULL means faulted cost was measured|False for these HEALTHY_P0 cases|
|Millions of all-PASS checks give a fault-alarm-rate confidence bound|Unsupported when fault injection was disabled|
|Same p0 result and MAJ total imply same fault law|False by the two-MAJ control|
|Healthy maxQ2 proves Q16’s alarm capacity/progress|Unsupported without admitted-arrival/ACK service evidence|
|91.448% accounting share identifies one hardware cause|Unsupported; several mode changes coexist|
|Fault-induced waiting must add bit errors|False under the current healthy-storage/transport model|
|Same-DAG safe rescheduling preserves numeric outcomes|Survives its explicit state/fault assumptions|
|Separate MC and timing can never be composed|False; a validated marginal/semantic/resource bridge can suffice|

The actual quality evidence stays in its original scope: real10pair L1 pooled1%99.280% and L2 96.545% are completed raw-MC descriptions with their sampling/weight assumptions. Combining L1’s quality with L8’s healthy runtime would describe no evaluated configuration. L4/L8/L12 remain the user’s basic family; L1/L2 native timing and the L12 completion/width bridge are separate OPEN fields.

Physical persistent MAC/cell/shared-input or arbitrary control/feedback corruption is not added to the current PuD fault model. The primitive control uses only independent MAJ output flips; the protocol controls mutate implementation rules explicitly. FP/T>0/clipping and retry are not introduced as cost fixes.

The small P0−CHECK difference has no demonstrated correction cause, and the mode snapshots supply no faulted tail estimate. Cost cells should retain their SOURCE/MODEL/OPEN labels.

## 9. One smallest next task

Retain Explore’s proposed **completed-L4 M0/M1/CHECK ROI/counter differential ledger**, read-only when CURRENT directly scopes the individual records.

Bind case/input/ROI/resource identities and show source staging/packing, arithmetic, movement, capture/check, whole-wave wait and drain in a common unit. Use saved intervals only where available to discuss overlap/critical path. Aggregate counters alone cannot uniquely reconstruct component durations.

This ledger can explain what the large healthy accounting differences contain. It will not, by itself, turn healthy timing into faulted cost or complete the quality bridge. Record unmatched MC/native graph and state semantics alongside it, rather than filling them from mode names.

No new sweep, core replication, queue expansion, native build, fault replay or live L8P0 query is proposed here. Existing small protocol controls remain evidence in their actual scopes. No running source/configuration or experiment is modified.

## 10. Reproducibility and read receipt

Mandatory context/core/CURRENT/workflow were freshly fetched at the pinned main head. Context v0.23, all three core files and workflow are byte-identical to preceding complete reads. CURRENT’s six added lines were read with unchanged historical content retained.

Additional repository bodies were only directly CURRENT-linked latest gem5 publication, native README/VSC task, confirmed baseline and prior local-results publication. The VSC/baseline/prior local-results bodies match their prior complete reads. The changed native README was read in full. Its earlier status notices remain historical beneath latest CURRENT/publication.

No nested completed_cases.csv, stats/result/trace, contract/source tree, live state/process, original arrays, PIM subtree or older nightly body was opened. Published native/provenance audit claims are attributed to the directly read documents. No new external factual claim was required for the exact controls.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | db4a6eba5f0d7f9b8c0159590fc1024a5cc58651 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| Tonight’s Explore | de7ce198aad9a4968dabfb15ef683ed0f7b3b12b |
| Latest completed-case publication | 2f168c949b46b396c03614f4faae6733c2b75676 |
| Native README | 2cd9b515307213bda58c912bf54eebee9702a58a |
| Native VSC task | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| Confirmed baseline | eec82d958a24e8657cc14808471ab1b536754822 |
| Prior local-results publication | bb980978aa9273a76bd68ab1fae0ac600f588e16 |

Deterministic work reproduced all mode deltas/ratios, unit conversions, per-call quantities and fit values. New four-state enumeration verifies the two-MAJ fault laws. Queue conservation, the circular wait and wrong-owner complete-patch controls were checked analytically; independent reviewers confirmed their scope and qualifications. These are not production tests, sampled faults, native timing or evidence of current defects.

Only this dated report is added to main. Context/core, CURRENT, source/configuration, completed results, active experiments, queues and canonical statuses remain unchanged.
