# Alternative Search — sharded retirement and owned result storage

**Night: 2026-11-03 KST. Status: DERIVED / PROPOSED; no adoption or new quality result.**

**Two conditional competitive alternatives were found:** group-sharded ordered retirement, which removes some global head-of-line blocking without arbitrary node-ready retirement; and a depth-first result arena, which gives a finite storage/lifetime certificate at the cost of tree concurrency. They address different parts of tonight's Stress finding. Neither adds correction coverage, proves a hardware speedup or improves the numerical quality of an unchanged producer.

## 1. Decision and scope

[Tonight's Explore](2026-11-03_01_explore_quality_preserving_node_ready_commit.md) proposes tagged node-ready commit at fixed one normal lane, one alarm core and Q16. [Stress](2026-11-03_02_stress_node_ready_commit_identity.md) finds no counterexample inside its complete premises, but shows why those premises are necessary:

- A stale but internally valid child can replace the intended child and pass every arithmetic checksum.
- Releasing DATA before CHECK feedback finishes can turn individually correctable child states into a wrong valid parent.
- Free request descriptors do not guarantee a parent destination: a full live-child pool can deadlock.

These are deliberately weakened healthy-control protocols, **not observed implementation defects or new injected control-fault classes**. The alternative search therefore changes the organization of completion/ownership rather than adding another checksum or assuming more alarm cores cure the problem.

The governing [CURRENT](../CURRENT.md) retains completed signed INT8 products and all balanced reduction in PUM, first-L and every upper/root check, p=1.7e-6 graph-IID MAJ3 proxy, exact T=0, healthy separate corrector/transport and original whole raw DATA+CHECK on DUE or an unmaterializable replacement. No retry, clipping, gold substitution, bit-checkpoint policy or physical-channel claim is added.

Latest operational notices authorize the small-DEC12-cell fixed2000 execution/resource continuation and four-cell small-SEC fixed2000 queue. They remove the specified host duration/RAM/AS caps and allow up to63 one-thread workers while retaining disk safeguards. This does not create63 hardware correctors. This pass reads published notices only: no live process, run manifest, queue state or completion endpoint was queried, and no execution/resource/queue/scheduler action was taken.

The latest directly linked completed analysis still reports no fresh99%-supported point in that fully-PUM campaign:

| Frozen evidence | Success at1/2/3% | Conclusion |
|---|---|---|
|SEC g4/L1, n2000|1939 /1962 /1976|99% excluded at1/2%;3% unresolved|
|DEC g64/L1, n2000|1957 /1963 /1969|99% excluded at all cuts|
|TEC g8/L8, refinement n128|128 /128 /128|No heldout;95% lower .976867595|

Source: CURRENT-linked [completed analysis](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) and [summary](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json). Identical-output scheduling preserves these dispositions; it cannot certify an excluded point or supply missing smaller-group results.

## 2. Literature and standards facts

**Literature fact:** Dally's *Virtual-Channel Flow Control* (1992), pp194–195, separates small queues sharing the same physical bandwidth so active traffic can pass blocked traffic. This motivates independent ordering domains while sharing the expensive service. Its network throughput results are not PIEC predictions. [Primary paper](https://groups.csail.mit.edu/cag/PSRG/papers/dally-ieee92.pdf).

**Standard fact:** Arm's AMBA AXI specification, IHI0022 **Issue J, March2023**, §A6.1, distinguishes ordering within an identifier from freedom across identifiers. That supports an explicit per-domain ordering contract; it does not make an AXI handshake equivalent to a PUM full-tuple publication or certify buffer lifetime. No AXI implementation is introduced here. [Official specification](https://documentation-service.arm.com/static/63ff0ebd56ea36189d4e7ee7?token=).

**Literature fact:** Parks's1995 *Bounded Scheduling of Process Networks*, §§4.1–4.2, models output capacity with reverse credits and discusses artificial deadlock from bounded buffering. Sections6.1/6.3 discuss static capacity/preallocation and static regions within a dynamic organization. These support examining allocation and scheduling together. The finite-tree bounds below are derived here, not imported from a general process-network theorem. [Primary Berkeley report](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1995/ERL-95-105.pdf).

The proposed PIEC mappings, controls and cost comparisons below are separate from these source facts.

## 3. Current candidate and why replication is not the first conclusion

The directly CURRENT-linked [technical Markdown](../../기타/PIEC_Design_Verification_20261102.md), parallel-resource chapter, and [evidence guide](../../기타/README.md) describe:

- One normal ingress lane, II1/first response1cycle; one shared exact alarm core.
- Q16 ordered retirement; later completed PASS requests can wait behind an alarm or feedback ACK.
- Isolated alarm response m+3cycles and next-accept spacing m+4 for m searched candidates, before additional transport/queue holds.
- Multi-lane/core sensitivity settings are MODEL proposals, not replicated RTL area/clock measurements.

Its four n1 DEC benchmark records give intrinsic alarm work per normal request W/V of .020061, .039284, .040293 and .079046 for g4/L1,g8/L1,g4/L2,g8/L2. W sums isolated m+4 spacings. These individual records do not establish actual offered rates, Q16 sufficiency, population utilization or the critical path. They do motivate distinguishing ordering stalls from core arithmetic before paying for replication.

Existing common40/Q16 pipelined DEC generic anchors are152,334 cells at g4 and218,764 at g8, with service-top portions39,100/62,394 and decoder portions113,234/156,370. Retirement control is only part of that service top. A smaller selection domain does not imply a measured area reduction; extra pointers, routing and payload retention must be charged. PDK area, achieved MHz and native timing remain unavailable.

## 4. Alternative A — a few group-affine ordered queues

### Proposed organization

Keep **one normal lane, one alarm core, one commit/ACK port and16 usable request credits**. Partition the credits into K FIFO shards, initially K2×8 or K4×4. Route every arithmetic node in a protection group to the same predetermined shard. This changes scheduling placement, not which output rows form a checksum group or its K matrix.

Accept only actually executable nodes; a parent still waits for both exact committed child versions. Independent ready groups can use available shard credits. Normal and alarm service remain shared. Commit arbitration considers only completed **heads** of the shards, using round-robin among eligible heads. Do not bypass inside a shard and do not inspect future PASS outcomes/search lengths to schedule it.

This is a middle point:

~~~
one global FIFO:       one retirement head, pooled16 credits
K ordered shards:      K retirement heads, partitioned total16 credits
node-ready candidate:  any eligible completed request, plus safe free-credit control
~~~

The reduced head-selection domain is structural, not a cycle/cell ratio. Shared alarm dispatch and response association can still need broader state. A shard does not become another decoder.

### A benefit and a regression under the same resource count

New deterministic illustration: independent executable jobs A(group0), B(group1), C(group0) arrive at0,1,2. Their complete response-ready times are40,2,3. A's40 is an **absolute response time**, compatible with a long alarm after normal classification, not40 additional service cycles. One commit takes one cycle and its end is ACK; credits become visible at that boundary.

| Policy | A ACK | B ACK | C ACK |
|---|---:|---:|---:|
|Global ordered|41|42|43|
|Two ordered shards|41|3|42|
|Arbitrary node-ready|41|3|4|

C is an independent sibling/subtree job, not an operation consuming uncommitted A. Selection uses only currently completed responses. Sharding lets B pass the blocked ordering domain, but C remains behind A. This is an exact small protocol ledger, not a production trace or full-GEMV speedup. Earlier internal ACK need not shorten the last-root path.

**Negative control:** with one long head and only same-shard requests,2×8 accepts only eight outstanding requests while the other eight credits sit unused;4×4 accepts only four while twelve sit unused. A global16-credit pool can accept16. Fixed sharding therefore exchanges cross-shard blocking for local blocking and credit fragmentation. More shards need not be better.

Q16 must mean **usable** credits: two physical eight-entry rings using a one-empty-slot convention hold14, not16. Use explicit full/wrap/count state or charge a larger physical allocation. Round-robin's fairness bound is at most K−1 other successful grants for a continuously eligible head, not K cycles under endpoint backpressure.

### Ownership remains mandatory

Each request still carries semantic group/node/interval/variant identity, destination and the response association needed for the shared normal/alarm paths. Shard order does not eliminate these tags.

Most importantly, split two lifetimes:

1. **Descriptor credit:** reusable after its complete response/full ACK is safely represented.
2. **Payload credit:** reusable only after the designated consumer has captured the complete child tuple.

A parent must reference a stable publication/version, not a recycled ring index. DATA and CHECK visibility is one logical publication; raw DUE/fit rejection preserves the original whole tuple. Reserve completion and destination capacity so an admitted alarm can finish without acquiring a credit held by work waiting for that alarm.

These obligations exclude Stress's stale-child and partial-publication controls. Merely adding more shards does not exclude them. The shared commit arbiter must serialize publication consistently even if normal and alarm completions arrive independently.

**Disposition:** genuinely competitive as a conditional control-versus-overlap trade-off at the current one-core scale. It can remove a demonstrated ordering stall with fewer eligible retirement positions than full node-ready commit. It has no area, latency or quality dominance and may provide no native benefit if a shared MAT/producer barrier blocks all groups together.

## 5. Alternative B — statically owned depth-first result arenas

### Address the allocation cycle directly

Stress's two-child/full-pool counterexample is unaffected by more descriptor credits or alarm cores. An alternative is to assign each active group a bounded result arena and a certified sequential postorder traversal. Keep both children immutable through their parent's full-tuple ACK, allocate a **distinct** parent destination, then release both children. One active traversal frame owns each arena; semantic node identities and matched ACKs are still checked.

For a balanced one-consumer tree with J=N/L leaves and height H=log2(J), let R_H be the maximum persistent full-tuple result slots for this schedule:

~~~
R_0 = 1
R_h = max(R_(h-1), 1+R_(h-1), 3)
R_h = h+2 for h>=1
~~~

Derivation: evaluate the first subtree; pin its one committed root while evaluating the second; then retain two child roots and a distinct parent destination through full ACK. Release the children only afterward. This gives a constructive allocation schedule, rather than hoping arbitrary leaf admission leaves a useful spare slot.

| First-check interval | Leaves/group | Height | Persistent result slots/group |
|---|---:|---:|---:|
|L1|4096|12|14|
|L2|2048|11|13|
|L4|1024|10|12|

New exact slot-count simulation reproduced the recurrence through4096 leaves. Independent abstract lifetime review additionally checked distinct destinations and retained child objects through ACK. These are protocol controls, not native PUM allocation/MAJ tests.

### What the bound does and does not buy

With F active groups, provision F*R_H complete root-capacity result slots. Using the source's common40 transport merely as a declared capacity model, DECg4 has320 payload bits/slot and DECg8 has480. At L1, that gives560/840 payload bytes **per active group**, before metadata, row rounding, producer/ALU/MOV scratch, raw/candidate buffers and normal/alarm request storage. Q16 request credits are additional;14 result slots cannot be compared with16 descriptors as interchangeable capacities.

The very simple alternative of reserving an immutable destination for **every** node of every group avoids reuse until epoch drain, but at L1 its gross common40 payload footprint is about319.961MiB(g4) or239.971MiB(g8), excluding metadata. These are hypothetical gross reservations, not measured extra memory in the present producer. Unlimited host RAM does not make such hardware storage free.

The depth-first arena avoids that full-node footprint and the specific persistent-result allocation deadlock, assuming finite corrector service and fair resource progress. It sacrifices within-tree concurrency; several arenas can overlap different groups, multiplying storage and possibly ports. It is not a complete native liveness proof: MAT scratch, capture, response and feedback resources still need a noncyclic service contract.

Release the final root only after its actual output consumer has captured it, not just because the root's descriptor ACKed. Forked/shared consumers require explicit last-use accounting and do not inherit this one-consumer bound.

This schedule preserves tree shape, node arithmetic and all checks; it does not recompute nodes or retry. However, native implementation might need new moves, mapping or scratch. Quality transfer requires showing that those changes preserve the declared semantic arithmetic/fault functions; the tuple-slot recurrence alone establishes none of that.

**Disposition:** conditional storage/control competitor when retained-state ownership dominates complexity or storage capacity. It directly supplies a bounded admission strategy for Stress's allocation weakness. It is not the default latency winner and must remain separate from §4's multiple-outstanding-jobs timing toy.

## 6. Screened-out shortcuts

- **Larger Q or more alarm cores alone:** neither authenticates the child version nor breaks a live-payload allocation cycle. They may help measured bursts; no general remedy follows.
- **Microbatch drain before reuse:** waiting for every downstream consumer before opening the next batch can deadlock when parents are assigned to that next batch. A dependency-closed batch or stable boundary copy can repair it, but must charge retained roots/copies and barrier cost.
- **In-place parent overwrite:** potentially useful only after a proven final read of every child field into charged stable working/output storage. Overwriting on descriptor ACK or DATA-ready recreates Stress's mutation. The conservative arena deliberately avoids this shortcut.
- **Extra arithmetic checksum or carried CRC:** a coherent stale codeword passes the same H constraints, and a stale tuple accompanied by its own matching CRC can pass that CRC too. A trusted expected node/version and lifetime relation supplies the missing provenance. Rereading the same wrong binding does not establish that relation; no retry or new transport/control fault coverage is introduced.

These are boundary screens, not new campaigns or claims that existing implementations use the unsafe rules.

## 7. Comparison on the required axes

| Organization | Fault coverage | Miscorrection / SDC | Retry | Precision / threshold | Storage / compute overhead | Implementation complexity |
|---|---|---|---|---|---|---|
|Current global Q16 ordered ring|Existing code and full-PUM graph|Existing numeric risks; valid protocol still requires complete identity/publication|None; whole raw tuple on DUE|Exact INT/T0, existing widths|One normal/alarm unit; pooled descriptors; global head stalls|Simplest retirement order; live-result lifetime remains separate|
|Explore node-ready|Same if its complete equivalence premises hold|Identical numeric outcomes; stale/mixed tuples excluded only by protocol validation|Unchanged|Unchanged|More eligible completions; free-list/tag/ready and live-result costs|Maximum listed retirement flexibility; no unconditional speedup|
|A:2×8 or4×4 ordered shards|Same node code/checks; no new reliability envelope|Same conditionally; no checksum authentication of version|Unchanged|Unchanged|Same cores and16 usable credits; extra per-shard state; stranded capacity/local stalls|K-head arbitration; response tags and payload ownership still required|
|B: depth-first owned arenas|Same arithmetic tree/checks if mapped faithfully|Same conditionally; explicit child retention excludes specified reuse mutation|Unchanged|Full tuple/root-capacity slots; no truncation|F(H+2) persistent slots at H>=1 plus other buffers; reduced tree overlap|Static traversal/lifetime, distinct parent destination; native service still unqualified|

For either alternative, topological induction gives identical node tuples if sources, semantic fault draws, local primitive order/widths, deterministic decoding and the exact committed child versions are unchanged. Operand-dependent error propagation is then also unchanged because the operands match. A scheduler-order RNG cursor or modified physical fault mapping does not establish that premise.

Compare complete internal publications and consumption identities, not just a final root hash: internal discrepancies can cancel. Equivalent scheduling preserves both harmful miscorrection and beneficial healing. It preserves existing exact/1/2/3% outcomes without creating an additional independent quality draw, but does not turn an unsupported point into99% support.

## 8. One smallest next task

**Retain Explore/Stress's single proposed saved-trace audit, adding one sharded-retirement comparator rather than a new campaign.** Use one already COMPLETE DECg4/L1 n1 trace at the same(1 normal lane,1 alarm core,16 usable request credits) and the same capture/feedback/ACK ports. Compare global ordered,2×8 ordered shards and the proposed node-ready policy;4×4 remains a later sensitivity, not a new sweep here.

First establish reconstructability of every normal request, semantic node/variant/version, full publication and consumer lifetime. Recompute admission and parent readiness under each policy; do not freeze old arrival timestamps or expose future m/PASS decisions to the scheduler. If the saved evidence lacks that information, report the exact gap and leave the latency benefit unidentifiable.

Run the three-job timing and same-shard fragmentation controls plus Stress's stale/partial-commit/allocation mutations as bounded protocol gates. Charge live-child storage separately and check destination feasibility before interpreting a stall as alarm overload. Report internal tuple/identity equality, last-root makespan, blocked-completed cycles, stranded credits, port holds and peak live payload, with the trace counted once.

The arena bound is a capacity/reference option for this accounting, not another requested implementation or MC batch. If ordered and sharded policies have the same last-root cost after real port constraints, do not select sharding merely for earlier internal ACK. Current small DEC/SEC executions, fixed hardware scenarios, resources and publication state remain untouched.

## 9. Verification and read receipt

New work comprises deterministic retirement/fragmentation controls, recursive result-slot counts, capacity arithmetic and independent protocol review. **Zero new Monte Carlo, production trace replay, synthesis, native benchmark, live-state query or execution change.**

Entry main head:702333dc61f493f9955a090efb3c43b5ec0294e2. Required context/core were freshly fetched: core blobs match the preceding complete reads; context's added no-duration paragraph was read and its historical body reconciled. CURRENT and both tonight reports were read. Workflow's operational-policy insertion was read and remaining content reconciled.

| Required input | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|589816539c62f942002a3c8e4221af692f2e3dc9|
|00_core/CLAIMS_EVIDENCE.md|7e21611998268f87f776967d4499ccd4382982f9|
|00_core/OPEN_QUESTIONS.md|43f1266fe685a5512fe9b47a60e939f4718e9061|
|00_core/ROADMAP.md|95518e3e5d5120aec59609d386d262341814c44a|
|10_workspace/CURRENT.md|824070d50d0fee032ab9c9b3c941a39d1dd0a4f7|
|Tonight01 Explore|3399874992a08403c7e817ca3be3fa0c35005104|
|Tonight02 Stress|07dfa11c17cc8c88f097b6ca834eafc0215c10f6|

Additional selected reads were only CURRENT-named workflow, technical Markdown/evidence guide, small-DEC/resource/small-SEC READMEs and completed EXP-20261101-01 analysis/summary. Technical reading covered scope/code/cost definitions, the full parallel-resource chapter, solver/tree/native-placement boundaries and evidence/references. No Word binary rendering, nested implementation, raw trace, unlinked receipt, live manifest/process or old proposal chain was opened.

Additional blob SHAs: workflow e6668192f4c7b6f1821fa906962fcccef3ede845; technical Markdown/guide021173537560aa2dbc5b811a8bb1a808a4ffd289 /f671e28e2203b704ecd314dafe9c5765038a4a38; small DEC/resource/SEC READMEs f7c7873cf38e45235ac0054fd35c709d44203a19 /66f93caaa24c9c894e7279475cbb96e9e060d81a /29bee51741fc32568c199cad47ffbdcbf7ad196a; completed analysis/summary7b65da399e1965f7e12e8f454d49f6cfdf27ce83 /98d15e3829e0bf8b19446b88a1683b66af2860f8.

Only this dated report is written directly to main. RESEARCH_CONTEXT,00_core,CURRENT, experiment/queue/source/results, schedules and CONFIRMED decisions are unchanged.
