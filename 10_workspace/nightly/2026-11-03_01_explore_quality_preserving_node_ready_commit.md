# Explore — quality-preserving node-ready commit for the shared corrector

- Date: 2026-11-03, Asia/Seoul; trigger2026-11-02T15:55:44.264Z.
- Status: EXPLORE / DERIVED ANALYSIS / PROPOSED SCHEDULING COMPARISON. No proposal is promoted to CONFIRMED.
- Repository/main snapshot: 11a0509c286c46dab97eeab9bbe7c07b8929986c.
- **Primary question:** Can node-local completion remove head-of-line blocking in the Q16 shared-corrector path without changing PIEC quality, and what evidence is needed before adding alarm engines?
- Work: selected main-source reading, primary literature and small deterministic calculations. No new MC, native replay, synthesis, process inspection, experiment modification, resource transition or scheduler change.

## 1. Finding and scoped recommendation

**DERIVED:** Yes, a node-ready commit policy can remove ordering stalls while preserving every numerical result under a precise unchanged-graph/semantic-fault condition. A parent must still wait for both coherent, fully committed child tuples. Global issue-order retirement across unrelated nodes is not required by that numerical dependency.

This does not prove a speedup for the actual hardware. Finite request credits, live-child storage, alarm-core work, capture/feedback ports and the last root can remain limiting. It also does not improve the numerical quality of an unchanged producer: a quality-excluded baseline remains excluded if every output is preserved.

The four published n1 DEC benchmarks have only2.0–7.9% intrinsic alarm-core work per normal tuple at a hypothetical continuous one-tuple/cycle input. That is an aggregate capacity observation about those records, **not** proof that one core with Q16 avoids stalls or provides a P99 latency guarantee. One slow head can retain many completed PASS requests even at low average alarm load.

**PROPOSED next comparison:** retain one normal lane, one alarm core, Q16 and the same port/ACK resources; compare ordered retirement with tagged node-ready commit on one existing complete saved trace. Establish this avoidable-stall contribution before interpreting engine replication as the remedy. This is a proposal for later read-only replay, not a change to the current DEC/SEC executions.

## 2. Latest authority and evidence boundary

The mandatory context/core/CURRENT reads retain full-PUM signed INT8, exact T=0, no retry, healthy external corrector/feedback and original whole-tuple raw DUE. Primary p remains1.7e-6, a graph-derived homogeneous IID MAJ-output proxy, not calibrated physical MIMDRAM reliability. All upper merge/root checks remain; no bitplane or sparse-check policy is introduced here.

[CURRENT](../CURRENT.md) now records:

- Small DEC:12 fixed2000 cells, g2/4/8 × L1/2/4/8; a user-authorized resource-only continuation preserves completed IDs, seeds and scientific sources.
- Small SEC:four new fixed2000 cells, g2/4 × L1/2, queued after the complete DEC quality/audit/MODEL/RTL/summary/controller-termination condition. Preparation validation is not new SEC MC.
- The latest host policy allows up to63 one-thread workers and removes the specified RAM/AS and duration caps for those approved executions; disk protection remains. Older16-worker/6h/RAM wording is historical where superseded.

This pass does not verify server completion, move the queue, query PIDs, launch, resume or publish unfinished experiment results. [DEC scope](../../30_experiments/2026-11-02_dec_small_group_confirmation/README.md), [resource-only continuation](../../30_experiments/2026-11-02_dec_resource_resume/README.md), [SEC queue/scope](../../30_experiments/2026-11-02_sec_small_group_confirmation/README.md). Host workers execute independent simulation jobs;63 workers do not instantiate63 hardware verifier lanes or corrector cores. Unlimited host duration does not remove finite hardware queues or the added-latency objective.

The directly linked [technical Markdown](../../기타/PIEC_Design_Verification_20261102.md), especially its parallel-resource chapter, and [document evidence guide](../../기타/README.md) are the source for the current service architecture. The guide explicitly says that the November2 parallelism revision ran no new MC, synthesis or performance replay. Its source-review anchor is cfc67a1705060da20bbb585d13db487bc9c60e8e. This report reads the text counterpart; it does not claim independent Word rendering or inspection of unlinked RTL.

The latest completed campaign analysis still has no fresh99%-supported point in that fully-PUM scope: SEC g4/L1 has1939/1962/1976 successes of2000 at1/2/3% (first two excluded, third unresolved); DEC g64/L1 has1957/1963/1969 (all excluded); TEC g8/L8 is refinement128/128, not heldout. The running smaller-group results are not filled in. [Completed analysis](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md), [summary](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json).

## 3. What is implemented, and what is only a MODEL scenario

**SOURCE-BACKED current RTL description:**

| Resource | Reported implementation |
|---|---|
| Normal ingress | One pipelined lane, II1, first response1cycle |
| Alarm solver | One shared exact core; no two alarm searches execute simultaneously |
| Outstanding requests | Q16 ordered ring; includes retained tuples/responses/state, not16 correctors |
| Retirement | Head order; a long alarm or feedback ACK can block later completed PASS entries |
| Time-shared normal alternative | II4, first response5cycles |
| Isolated alarm with m searched candidates | Response latency m+3; next-accept spacing m+4 |
| Declared MODEL sensitivities | (normal lanes,alarm cores)=(1,1),(4,2),(16,4),(64,4) |
| Hardware qualification | Multi-lane/core replication, its area and achieved clock are not established by those MODEL declarations |

Use response latency to determine when a result exists, and next-accept spacing to determine throughput. If output backpressure actually retains an engine, include that hold time as well; isolated m+4 is not automatically end-to-end effective occupancy. Capture, ring arbitration, feedback and ACK are additional resources.

The source's n1 benchmark counters are reproduced below. Each row is one existing attempt, not paired across rows, a population mean or a quality certificate. W is **derived intrinsic alarm-core work**, summing the saved m+4 spacings; it excludes queue wait/feedback/native clock.

| DEC profile | Normal calls V | Alarms A | W cycles | A/V | W/A, within that attempt |
|---|---:|---:|---:|---:|---:|
| g4/L1 | 8,387,584 | 19,088 | 168,261 | .227574% | 8.815 |
| g8/L1 | 4,193,792 | 14,698 | 164,749 | .350470% | 11.209 |
| g4/L2 | 4,193,280 | 19,060 | 168,960 | .454537% | 8.865 |
| g8/L2 | 2,096,640 | 14,656 | 165,732 | .699023% | 11.308 |

g4/L1 has twice g8/L1's normal calls, but only about1.30 times its alarms, and nearly the same total intrinsic core work. A g4 alarm searches less work on average in this record. g4/L2 includes12 DUE events; DUE consumes solver work too. No monotonic Monte Carlo conclusion is drawn from these n1 records.

For divisible geometry, V=(M/g)(2N/L−1). At fixed r,N,L, total weighted DATA terms for normal syndrome calculation are

$$
V\,rg=rM(2N/L-1).
$$

Thus the g factor cancels from this arithmetic count, although requests, coefficient widths, per-lane circuitry, descriptors, ports and tuple traffic differ. Twice as many normal calls is not a theorem of twice the entire normal arithmetic or alarm cost.

## 4. Aggregate workload is useful, but cannot certify Q16

**NEW deterministic calculation:** normalize each row's intrinsic core work per normal request, w=W/V. If normal requests could sustain rate lambda_v and retained the same empirical alarm/service mix, the nominal alarm load for c identical cores would be

$$
\rho_a=\lambda_v\,w/c.
$$

This is a hypothetical workload sensitivity, not a stationary arrival model fitted from a single attempt.

| Profile | w=W/V | One-core input rate where nominal load reaches1, V/W |
|---|---:|---:|
| g4/L1 | .020061 | 49.849 tuples/cycle |
| g8/L1 | .039284 | 25.456 |
| g4/L2 | .040293 | 24.818 |
| g8/L2 | .079046 | 12.651 |

A one-lane II1 input cannot continuously exceed one accepted tuple/cycle, so these records do not show aggregate intrinsic alarm-work overload behind that ingress. They say nothing about offered burst timing or slot-release delays. The source producer may also be much slower than the normal lane.

Increasing normal lanes can expose a different bottleneck. For illustration, under a **continuously saturated64-tuple/cycle** input retaining the g8/L2 empirical mix, four alarm cores would have nominal load64×.079046/4≈1.265. Such a stream could not be sustained without buffering/stalls or more alarm capacity under this hypothesis. This is not a measured overload of the existing (64,4) MODEL: actual DAG releases and backpressure determine its rate.

Use offered-ready requests, accepted requests and slot releases separately. Backpressure can reduce the accepted rate enough to make a busy/blocked system look lightly loaded if only accepted requests are inspected.

### 4.1 Exact finite-core recurrence

For ordered alarm arrivals a_j at one core, let S_j include the effective next-accept occupancy. For the isolated baseline S_j=m_j+4:

$$
b_j=\max(a_j,b_{j-1}+S_{j-1}),\qquad
c_j=b_j+S_j-1.
$$

Here b is service start and c the response time under the stated cycle convention. Equivalently,

$$
c_j=\max_{k\le j}\left(a_k+\sum_{h=k}^{j}S_h-1\right).
$$

Every actual response deadline must satisfy this recurrence; an average rho<1 cannot replace it. For multiple cores, maintain each next-free time and apply the real dispatch/arbitration rule. ACK holds or shared result-port constraints must appear in the resource graph rather than be lost from S or queue state.

A finite GEMV always has a final drain cost; steady-stream stability and isolated empty-system latency are different questions. The sum of core work is neither added GEMV latency nor necessarily its dominant critical path.

### 4.2 Ring capacity is about reusable credits

Let N_acc(t) count admitted requests and N_free(t) count slots that can safely be reused:

$$
Q_{\rm req}(t)=N_{\rm acc}(t)-N_{\rm free}(t)\le16.
$$

Computing a later PASS does not increase N_free while a global ordered reclaim head remains blocked. Conversely, freeing a request descriptor after ACK does not free a committed child tuple still needed by its parent. Track descriptor, alarm/response and live-child storage capacities explicitly; do not use one counter for all three.

In a simplified serial commit/ACK model with result-ready times r_i and commit/ACK durations h_i, ordered acknowledgements obey

$$
d_i=\max(r_i,d_{i-1})+h_i.
$$

This exhibits artificial cross-node ordering. Actual pipelined transport/ACK behavior needs its own schedule; the formula is not asserted as a complete RTL timing model.

For a deterministic backlog guarantee, an arrival envelope alpha and valid service guarantee beta give a bound sup(alpha−beta). The relevant service for a retained ring is **safe slot release**, not just alarm arithmetic completion. Average load does not supply either envelope or guarantee. [Le Boudec–Thiran, Network Calculus, §1.4.1, Theorems1.4.1–1.4.2, primary author PDF](https://leboudec.github.io/netcal/latex/netCalBook.pdf). This report does not assign an unverified service curve to the PIEC ring.

## 5. A complete seven-node toy: early progress is not always a faster GEMV

**NEW deterministic timing illustration, not source replay or native timing.** All seven verification nodes remain:

~~~mermaid
graph TD
  A --> P
  B --> P
  C --> Q
  D --> Q
  P --> R
  Q --> R
~~~

Assumptions: raw leaf requests A/B/C/D arrive at0/1/2/3; one normal lane has latency/II1; each parent PuM merge takes1cycle after both child ACKs, followed by normal checking; one feedback/commit port takes1cycle and its end is ACK. Q16 is ample. Alarm responses are decoupled from later ACK while retained in their allocated slots. The scheduler commits the oldest currently completed request; it cannot use future alarm labels or search lengths to choose work.

A is an alarm with m=5: after normal classification at1, the core responds at9 and next accepts at10. Compare a normal D with an alarm D having m=10 (which starts at10 and responds at23). Parent requests are admitted when their recomputed dependencies allow; old timestamps are not held fixed.

| Case | Commit policy | A ACK | B ACK | C ACK | D ACK | P ACK | Q ACK | Final R ACK |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| D normal | global issue order | 10 | 11 | 12 | 13 | 14 | 16 | 19 |
| D normal | tagged node-ready | 10 | 3 | 4 | 5 | 13 | 8 | 16 |
| D alarm | global issue order | 10 | 11 | 12 | 24 | 25 | 27 | 30 |
| D alarm | tagged node-ready | 10 | 3 | 4 | 24 | 13 | 27 | 30 |

In the first pair the last root improves19→16. In the second, P advances25→13 but R remains30 because D→Q is critical. The maximum occupied request slots are4 versus3 in these examples; they do not test Q16 saturation. They demonstrate ordering effects independently of a capacity overflow.

Allowing node-ready commit expands the feasible schedule set if resources and overhead are identical, so an optimal scheduler can always choose the old order. That is not a claim that a chosen heuristic or real new circuit is faster: arbitration can hurt a critical branch, extra control can affect clock/area, and more than16 pending requests can still exhaust credits.

## 6. Why quality can be preserved without another MC campaign

**DERIVED pathwise equivalence theorem, with explicit conditions.** Let the unchanged finite arithmetic/check DAG have a complete node function

$$
z_v=F_v(z_{\mathrm{left}},z_{\mathrm{right}};\theta_v,\xi_v).
$$

theta includes matrix variant, widths, primitive sequence, deterministic decoder/fit rule, whole raw-DUE policy and publication format. xi is the same realized fault sample attached to the same semantic operation/role/bitline opportunity. F includes actual operand-dependent fault propagation and the DATA+CHECK tuple finally published after ACK.

Assume:

1. The same leaves/sources, nodes, local operation order and semantic fault opportunities are retained.
2. A node runs only after its exact child versions have fully committed.
3. Independent nodes have no unmodeled shared mutable scratch/alias side effects, and live results survive until consumed.
4. Each admitted node is processed/committed exactly once; no drops, hidden retry, clipping, tentative DUE patches or scheduling-dependent decoder decisions.
5. The execution is complete and resource-legal. Fair arbitration and safe capacity/credit handling must be validated separately from value equivalence.

Induct over a topological order. Leaves receive the same sources and xi, so publish identical tuples. When an internal node fires, its two child tuples are identical by induction; its theta and xi are unchanged; therefore it publishes the same tuple. Every root, final norm, exact outcome and E2 quality indicator is identical.

Operand-dependent numerical error does not invalidate the proof: the operands themselves become identical inductively. What is required is fixed **semantic fault assignment**, not the assertion that a numeric error delta is independent of operands.

A global RNG consumed in scheduler order does not meet that condition automatically. Either the implementation already fixes operation identities, or saved original draws must be mapped faithfully to those identities. This pass has not inspected unlinked source to certify its RNG mapping. Do not hold old arrival timestamps fixed; regenerate parent readiness and resource admission from each policy's actual ACKs.

This transfer is limited to the declared semantic IID model. Changed physical mapping, primitive execution/width, order-dependent shared state, time-dependent/retention faults or a changed guard/code can require new functional/quality evaluation. These are boundaries, not additions to the confirmed fault target.

The classic dataflow model enables an operator when its inputs exist and output capacity is available; destination-tagged packets deliver to dependents. That supports readiness-based organization, but not our particular epoch/ACK/Q16 protocol or a universal speedup. [Dennis–Misunas, A Preliminary Architecture for a Basic Data-Flow Processor, pp126–127, primary paper](https://www.cs.cmu.edu/~15740-f20/papers/dennis-75.pdf).

Thus same-output scheduling optimization can preserve already measured quality without new random trials **once its equivalence conditions are established**. It cannot upgrade failed/unconfirmed quality to99%, and it cannot convert a MODEL latency into native timing.

## 7. Protocol obligations and implementation cost

**PROPOSED architecture obligations**, within healthy-control implementation validation:

| Obligation | Required behavior |
|---|---|
| Ownership/tag | Preserve epoch, node/group/interval, code/width variant, source/destination and slot generation; a late response cannot target a reused slot |
| Raw snapshot | Keep the original received whole tuple immutable until the exact decision is published |
| Full commit | Publish coherent DATA and CHECK state; DUE/unmaterializable candidate preserves all original raw fields |
| Readiness | Parent issues only after both specified child versions have committed, including required feedback ACK |
| Request credits | Release independently completed entries with an explicit free-list/tag mechanism; a done bit plus one global reclaim head can retain admission HOL |
| Live results | Preserve committed child storage until its actual parent consumes it; slot release is not permission to overwrite the data |
| Capacity/deadlock | Account for requests, pending alarms, responses, destinations and live children; provide progress/fair arbitration without dropping a tuple |
| Non-clairvoyant scheduling | Use current readiness, age and available responses, not future m, future PASS flags or gold-derived quality |
| Physical resources | Preserve actual capture/feedback ports, widths and MAT conflicts; more cores cannot bypass a serial endpoint |

A normal PASS may simply validate the resident tuple rather than require a numerical repair. Retain the actual baseline control/capture/feedback costs; do not invent full physical writes for every PASS or remove transport costs by declaring them healthy.

Source generic-bit decompositions are DECg4 total152,334=113,234 exact-decoder module+39,100 service top, and DECg8 total218,764=156,370+62,394. They are existing single-source synthesized hierarchies. Neither multiplying the full block nor blindly multiplying the named decoder module by c establishes a replicated design: fast-path/alarm/common state, ports and sharing must first be separated.

Node-ready commit also adds tags, ready/credit arbitration and potentially more live-result storage. Its area and achieved clock are unmeasured. A conceptual decomposition is

$$
A(v,c,Q)=A_{\rm normal}(v)+A_{\rm alarm}(c)+
A_{\rm buffers,ports,tags,ready,commit}(v,c,Q).
$$

This is accounting structure, not a fitted area law. Logical DEC root payloads235bits(g4) and356bits(g8) differ from the common40-bit-per-field transport320/480bits plus metadata. Keep transport and resource calibration aligned. PDK area, achieved MHz and native MIMDRAM timing remain unavailable.

## 8. What the current g,L decision can and cannot use

| Evidence or model | Useful conclusion | Still unresolved |
|---|---|---|
| Millions of normal calls at small g | Normal ingress, tags/capture and descriptor service matter | Required hardware lane count from totals alone |
| Four n1 W/A/V records | Aggregate alarm work does not scale with V | Burst distribution, tail service, Q16 sufficiency, population expectation |
| Existing ordered Q16 implementation | Completed younger requests can wait for an unrelated head | Actual last-root cost of that wait |
| Complete-tree toy | Node progress and whole-GEMV progress can differ | Magnitude of benefit in production traces |
| Equivalence theorem | Same semantic DAG/decisions can preserve exact quality under reordering | Whether all production/protocol assumptions hold |
| Existing generic synthesis | A concrete one-ingress/one-core area anchor exists | Replicated or node-ready area/clock |
| Pending smaller DEC/SEC confirmations | Those fixed cells will supply their own evidence when published | No fresh quality is inferred here |

The selection remains: first require the declared per-cell quality support, then compare matched M0/M1/P0 overlapped makespans, actual repair/commit work and compatible hardware area. P0−M1 is a net critical-path difference, not the sum of solver cycles. Keep host R=KW preprocessing/loading separate or explicitly amortized over fixed-W reuse. Do not claim smaller g always needs proportionally more alarm engines, or larger L automatically saves repairs.

## 9. One smallest next task

**PROPOSED only:** on one already COMPLETE saved n1 DECg4/L1 trace from the published benchmark family, make a paired ordered-versus-node-ready timing audit at fixed(v,c,Q)=(1,1,16) and the same capture/feedback/ACK resources.

First verify that the saved DAG/node identities, intrinsic m, decision/publication states and handshake information can reconstruct all normal PASS requests and semantic dependencies. If only V/A/W totals are available, report the HOL benefit as unidentifiable; do not invent arrival order.

Recompute admission, normal classification, alarm starts, ACKs and parent readiness. Preserve every node and root output hash. Do not use recorded future alarm outcomes to make scheduler choices. Report last-root commit, blocked-completed cycles, offered-versus-accepted rates, slot release, alarm idle/busy, port occupancy and peak live-child storage. Count the same trace once, not as two independent quality samples.

This one audit distinguishes an avoidable global-order stall from core/port/critical-path work. It launches no new MC or synthesis and does not alter any running DEC files, pending SEC queue, resource transition or hardware scenario frozen for those campaigns. Further engine-count/queue sweeps remain separate proposals in the technical document.

## 10. Assumptions and open risks

- The current published operational state is not a fresh server-completion observation. Historical resource notices are reconciled by latest user instruction; this pass changes none.
- Low intrinsic utilization does not bound slot retention, bursts or the last-root deadline. Backpressure preserves values but can be expensive.
- Reordering must preserve full actual child state and fault-site identities, not just inject the same numeric error into a different path.
- Finite-resource liveness, stale-slot prevention and atomic publication are healthy-control correctness requirements, not newly injected control-fault classes.
- Freed descriptors and live PuM child storage are different lifetimes; conflating them can overwrite needed data or deadlock an otherwise valid dependency graph.
- The timing illustration has explicit abstract latencies; it is not RTL verification or a lowering to MAT/C/A/MOV schedules.
- Existing n1 counters, generic synthesis, MODEL scenarios, native timing and physical BER calibration remain distinct evidence.
- Quality still needs the fixed2000 per-cell/epsilon result. Same-output scheduling does not repair a low quality probability, a rare miscorrection tail or a different code variant.

## 11. Read scope and reproducibility

Required context/core/CURRENT were fetched on main first. Core hashes are unchanged from the preceding pass. Context adds the no-wall-time operational policy; changed content was read and previously read unchanged historical text reused. CURRENT was read in full. AGENT_WORKFLOW adds the same operational policy; its remaining prior text is unchanged.

Subsequent selected reads were only CURRENT-named workflow, the directly linked technical Markdown/evidence guide, the three DEC/SEC/resource READMEs, and the directly linked completed EXP-20261101-01 analysis/summary. Technical reading focused on its scope, code/cost definitions, full parallel-resource chapter, tree/latency discussion and evidence/references. No nested implementation, cost CSV, figure asset, binary Word file, live run/process or unrelated archive was opened. The source benchmark table is therefore attributed to the directly read technical document, not independently reconstructed production records.

| Source | Main blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 589816539c62f942002a3c8e4221af692f2e3dc9 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| 10_workspace/CURRENT.md | 824070d50d0fee032ab9c9b3c941a39d1dd0a4f7 |
| AGENT_WORKFLOW.md | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| Technical Markdown | 021173537560aa2dbc5b811a8bb1a808a4ffd289 |
| Technical evidence guide | f671e28e2203b704ecd314dafe9c5765038a4a38 |
| Small SEC README | 29bee51741fc32568c199cad47ffbdcbf7ad196a |
| Small DEC README | f7c7873cf38e45235ac0054fd35c709d44203a19 |
| Resource continuation README | 66f93caaa24c9c894e7279475cbb96e9e060d81a |
| Completed RUN_ANALYSIS_KO | 7b65da399e1965f7e12e8f454d49f6cfdf27ce83 |
| Completed EXPERIMENT_SUMMARY | 98d15e3829e0bf8b19446b88a1683b66af2860f8 |

New checks were deterministic arithmetic on V/A/W and a small cycle-event simulation of the complete seven-node example, including all nodes, one normal lane/core/commit port, ACK-gated parents and Q16 accounting. No production replay or quality sampling occurred. Primary literature supports the finite-service and dataflow concepts; the PIEC protocol and pathwise theorem are explicitly derived/proposed. Only this dated report is added to main; context/core, CURRENT, technical documents, experiments and queues are unchanged.
