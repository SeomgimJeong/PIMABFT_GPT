# 2026-11-03 synthesis — node-ready commit and owned state

Night:2026-11-03 Asia/Seoul; trigger2026-11-02T21:25:20.689Z. Repository SeomgimJeong/PIMABFT_GPT, **main**, initial head `bbd50a4aea7fb5e0314b89edca79433ea3833929`. COMPLETE coverage of tonight's [Explore](2026-11-03_01_explore_quality_preserving_node_ready_commit.md), [Stress](2026-11-03_02_stress_node_ready_commit_identity.md) and [Alternatives](2026-11-03_03_alternatives_sharded_retirement_and_owned_storage.md). No new MC, production/timing replay, server/process query, synthesis or active-job execution/resource/queue change occurred here.

## Decision

**The quality-preserving scheduling argument survives, conditionally.** Independent nodes can retire when ready without changing any numeric result if semantic faults, local arithmetic/decoder decisions, exact committed child versions and complete publication remain identical. Global issue-order retirement is not a numerical dependency.

That is **not yet a latency or hardware result**. Last-root critical paths, finite credits, retained children, destinations and capture/feedback ports can erase the benefit. A stale valid child or mixed DATA/CHECK publication can pass every checksum and still be wrong; these are protocol validation obligations, not current-source bug findings.

Rank the next design comparisons as tagged node-ready commit, a simpler2×8 ordered-shard compromise, and statically owned result storage as a capacity alternative. **Do not infer more alarm cores from normal-call count or average work alone.**

Add **[EXP-20261103-01](../../30_experiments/QUEUE.md), HIGH, PROPOSED**: one already complete DECg4/L1 n1 trace, comparing global ordered,2×8 ordered shards and node-ready at the SAME1-normal/1-alarm/16-usable-credit resources. First prove reconstructability, internal value/identity equality and progress; then measure the last-root difference. No new samples or running-experiment changes.

## 1. Current scope and operational status

Retain4096² fresh fullrange signed INT8, complete products and all balanced growing-width reduction in PUM, first-L and every upper/root check, p1.7e-6 semantic IID MAJ3 proxy, exact T0, separate healthy corrector/feedback and no retry. DUE/unmaterializable replacement publishes the entire original raw DATA+CHECK tuple. W/x/R/control,COPY/MOV/NOT,capture and trusted logic are healthy assumptions, with their cost still charged. Physical MIMDRAM calibration, native timing, PDK area, achieved clock and real-model accuracy/PPL remain OPEN.

Latest published CURRENT says small DEC EXP-20261102-02 has12 fixed2000 cells,g2/4/8×L1/2/4/8, with a user-approved resource-only continuation preserving original source/matrix/sample IDs/seeds. Small SEC EXP-20261102-03 has4 fresh fixed2000 cells,g2/4×L1/2, queued after DEC quality/audit/MODEL/RTL/summary/controller completion. SEC preparation tests are not its8000 MC results. No completion receipt or live process was queried by this pass; their missing results are not inferred.

Latest authorized host settings allow up to63 one-thread workers,one reserved CPU and remove the specified RAM/AS/duration caps for those executions; disk safeguards remain. Workflow now removes overall/stage/tool wall-time caps by default for future work. Older6h/16-worker/RAM notices are historical where superseded. **63 host workers are not63 hardware correctors**, and unlimited host duration/RAM does not make finite hardware buffers or area free.

Nightly synthesis changes none of those jobs, their lock/DEC-to-SEC chain, resource transition, samples or scheduler. The proposed audit is a separate unlaunched item; it does not expand the existing execution approval.

The latest directly linked COMPLETE quality record still is the closed EXP-20261101-01 partial campaign:

| Frozen profile |1/2/3% successes|Current pointwise99% conclusion|
|---|---|---|
|SECg4/L1,n2000|1939/1962/1976|excluded/excluded/unresolved|
|DECg64/L1,n2000|1957/1963/1969|excluded at all cuts|
|TECg8/L8,refinement n128|128/128/128|no heldout; lower95=.976867595|

Its5869 attempts/17607 paired outputs, two fresh2000 producers and audit PASS remain separate from pending smaller-group confirmations. Same-output scheduling preserves every favorable/unfavorable classification; it cannot certify these excluded/unresolved points or count timing policies as extra quality draws. DEC64 is a different matrix/width context from compact small DEC.

## 2. What survived: the pathwise numerical claim

Write a complete node publication as z_v=F_v(z_left,z_right;theta_v,xi_v). theta includes code/width/primitive order, deterministic solver/fit/raw-DUE/commit format; xi is the original fault sample at its **semantic** operation/role/bitline.

Topological induction gives identical publications and roots under a changed independent-node schedule if:
- Leaves/sources, local operation order, widths and semantic fault opportunities remain the same.
- A node consumes both correct child versions only after complete coherent DATA+CHECK commit/ACK.
- Independent nodes have no unmodeled mutable scratch/alias side effect, and live results remain intact until consumed.
- Every accepted request commits exactly once, with no drop/retry/clipping/tentative DUE patch or scheduling-dependent decoder choice.
- The execution is resource-legal and completes; liveness and capacity need their own validation.

Operand-dependent error propagation is compatible with this proof: identical actual operands imply identical local propagation. A global RNG cursor consumed in issue order does not automatically satisfy semantic identity. Reordering a two-draw stream can change per-seed outcomes even if genuinely IID nonanticipative reassignment preserves a marginal distribution. Distributional equivalence is not a paired identical-output receipt.

The replay must regenerate admission and parent readiness from its own ACKs, not hold baseline arrival times fixed. Recorded m may determine a started alarm's completion, but future m/PASS/gold cannot guide arbitration. Changed physical mapping, operation/width, scratch sharing, time-dependent faults or decoder policy leaves this proof's scope and may require new functional/quality evaluation.

The qualified theorem needs no new MC **once validated for the implementation**, but it supplies no unconditional speedup or new error coverage.

## 3. What the stress tests ruled out

### Checksum validity is not publication provenance

For the actual quoted compact-g4 DATA2 column h=(-1,2,-2,2), write E(a)=(DATA2=a,CHECK=a*h). Intended children E(10),E(10) should make E(20). A broken lifetime rule overwrites A's still-live payload with unrelated E(11); the parent produces E(21), syndrome0 and5% DATA error. Another same-H check cannot identify the intended child. Descriptor ACK does not mean payload last-use.

A separate deliberately premature DATA-ready rule is worse even with individually correctable children. Raw CHECK errors(-1,+2,0,0) on A and(0,0,-2,0) on B are within DEC's2/1-symbol support. Before their CHECK repairs finish, a parent with DATA20 reads CHECK(-21,42,-42,40), syndrome(1,-2,2,0). The unique estimate DATA2=-1/CHECK3=-2 yields wrong E(21), again syndrome0. With full child ACK the parent is exact E(20). One unit error on reference20 fails all1/2/3% cuts exactly.

These are protocol mutations violating the theorem's explicit premises, **not observed current defects, new control-fault campaigns or failures of DEC inside its correctly published radius**. Raw-DUE must preserve all original CHECK fields as well as DATA. Per-node/consumer identities and complete tuple equality are required; final root equality alone can hide compensating internal errors.

### Free credits/fairness do not prove progress

Two children occupying the only live-result slots can prevent a distinct parent destination from being allocated; neither child is released before the parent consumes it. No progress exists despite free request descriptors and fair service. Q16 descriptors and live-child storage are different pools/lifetimes. Charged in-place capture, reserved scratch or a constructive allocation can break the cycle; more alarm cores alone cannot.

### Low average work does not bound credit retention

An abstract4096-request stream with one40-cycle head occupancy has W/V=.009765625. With normal classification at1,alarm response40,ACK41,Q16 accepts cycles0..15 and blocks the next request at16 until41:25-cycle wait under that stated same-boundary credit convention. Tiny aggregate work does not imply a sufficient finite ring or a last-root deadline.

Earlier independent ACKs also need not improve the last root. Explore's complete seven-node toy improves19→16 when the formerly blocked branch is critical; with a later critical alarm it advances an internal parent25→13 but root remains30. These are deterministic MODEL examples, not native timings or production trace results.

## 4. Current service evidence and a quantitative boundary

The technical text/evidence guide describe existing one normal lane II1/first response1cycle,one exact shared alarm core and Q16 **ordered** retirement. A completed younger PASS may wait behind a head alarm/ACK. Isolated core response is m+3 and next-accept spacing m+4; ACK/response holds and ports remain additional stages. MODEL declarations(1,1),(4,2),(16,4),(64,4) are not replicated RTL implementations.

|Existing DEC n1 record|Normal V|Alarms A|Intrinsic W cycles|W/V|
|---|---:|---:|---:|---:|
|g4/L1|8,387,584|19,088|168,261|.020061|
|g8/L1|4,193,792|14,698|164,749|.039284|
|g4/L2|4,193,280|19,060|168,960|.040293|
|g8/L2|2,096,640|14,656|165,732|.079046|

Each row is one different existing benchmark, not a paired fixture/population mean. W sums isolated m+4 spacings, excluding queue/feedback/native-clock cost; DUE also occupies the core. Doubling g4/L1's normal calls relative to g8/L1 does not double its alarm work in these records. At fixed r,N,L, V*rg=rM(2N/L-1): the g factor cancels in this direct normal coefficient-term model, while widths/control/traffic still differ.

At hypothetical accepted rate lambda_v and unchanged empirical service mix, nominal c-core alarm load is lambda_v*(W/V)/c. These records do not show intrinsic overload behind an II1 ingress. They also do not establish burst timing, Q16 capacity or critical path. A continuously saturated64-tuple/cycle g8/L2-like stream with4 cores would have nominal load≈1.264744 under that hypothesis; this is not measured overload of a real(64,4) scenario.

Use offered-ready, admitted, response, ACK and safely freed-slot rates separately. For a retained ring, occupied descriptors=N_accepted-N_safely_freed<=16. An accepted-rate view alone can disguise backpressure. Core completion and safe slot release are not the same service guarantee.

Existing pipelined DEC generic anchors:
g4 total152334=decoder113234+service top39100;
g8 total218764=decoder156370+top62394.
They are single-design unweighted generic cells, not replicable area coefficients. New tags/arbiters/ready/owned-state/ports must be charged. Logical roots235/356bits differ from common40 transport320/480bits plus metadata. No node-ready/sharded area or achieved clock is measured.

## 5. Three ranked organizations

### 1 — Tagged node-ready commit, at unchanged resources

Retire oldest-issued **currently completed and eligible** requests independently, with safe free-list/generation/epoch identity, immutable raw snapshots and coherent full ACK. Parents wait for both specified child versions. Track request descriptors separately from retained payload/destinations.

This removes the global retirement-order requirement without reducing checks or changing arithmetic. It is the most flexible listed completion policy, but more arbitration/state may affect area/clock and a particular heuristic can delay a critical branch. Only a complete matched-resource last-root replay establishes benefit; no unconditional performance claim is made.

### 2 — Two group-affine ordered shards, a narrower-control compromise

Keep1 normal lane,1 alarm,1 commit/ACK endpoint and16 usable credits; route group_id mod2 into2×8 FIFO shards, round-robin among completed heads. It can let one ordering domain pass another's blocked head without arbitrary within-shard retirement. Response tags, full commit and payload lifetime still apply.

For independent jobs A/B/C with ready40/2/3 and group0/1/0,one-cycle commit:
global ACK41/42/43;
2-shard41/3/42;
node-ready41/3/4.
This exact small illustration is not a GEMV speedup.

The losing case is same-shard traffic:2×8 can strand8 credits;4×4 can strand12. Two physical8-rings using an empty-slot convention provide14, not16, usable entries unless full-state/extra allocation is charged. Fair round-robin gives a successful-grant bound, not a cycle bound under backpressure. K-head selection is structurally smaller but has no measured area or latency dominance.

### 3 — Statically owned depth-first result arenas, a capacity alternative

For a balanced one-consumer tree of J=N/L leaves,height H, evaluate one subtree, pin its root, evaluate the other, allocate a **distinct** parent and retain both children through full ACK. R0=1 and R_H=H+2 for H>=1 gives a constructive persistent-result bound:
L1/H12→14 slots,
L2/H11→13,
L4/H10→12.

At common40 transport this is560/840 payload bytes per active g4/g8 group forL1, before metadata, producer scratch,raw/candidate,request/response buffers and physical rounding. F active arenas multiply storage by F. Unlimited host RAM makes none of that hardware free.

The bound avoids the specified live-result allocation cycle under its service assumptions, but sacrifices within-tree parallelism and is not a complete native liveness proof. Shared/forked consumers need last-use accounting beyond this one-consumer bound. It remains a storage/reference option within the proposed audit, not a fourth timing implementation or separate campaign.

Adding alarm engines, increasing Q or a carried checksum alone cannot supply intended child provenance or fix a storage wait cycle. Those resource sweeps remain later trace-driven choices, not new proposals tonight.

## 6. Highest-information next experiment — PROPOSED EXP-20261103-01

All three passes converge on one saved-trace audit; Alternatives adds2×8 shards **inside** that same task. The queue now specifies it with a unique ID.

**Exact target:** one complete n1 DECg4/L1 benchmark from the closed EXP-20261101-01 run `campaign_20261101T235104_129155+0900`, identified by its immutable job/trial/source hashes and V8387584/A19088/W168261. Expected compact-prefix4 K and actual formats must match. M=N4096,signed fullrange,p1.7e-6,t2/r4,L1,canonical full-PUM balanced tree,all upper/root checks,T0,no retry,whole original raw DUE and atomic full tuple feedback. Expected DATA root28/check30,31,31,31;common40 transport320bits plus metadata. Preserve all actual local widths and arbitrary-received solver/fit rules.

**Fault identity:** no events are newly injected. Original one-MAJ/active-bitline flip writes all3 destructive cells consistently and persists until overwrite; all DATA/CHECK PUM arithmetic is faultable under the declared IID proxy. Healthy sources/control/COPY/MOV/NOT,capture/external correction/feedback stay healthy but charged. Preserve original semantic fault samples and exact integer seeds; seed equality or replaying the same numeric error delta alone is insufficient.

**First gate:** reconstruct every normal PASS and node/dependency/version, original raw/candidate/committed tuple, searched m,ports/ACK and safe storage lifetime from actual retained evidence/implicit DAG. If only V/A/W totals or roots exist, state UNIDENTIFIABLE/UNVERIFIED; do not invent order or new producer samples.

Use the stale-codeword, partial-CHECK publication, raw-DUE immutability, destination-cycle,three-job and complete-tree controls before interpreting a timing result. Compare complete per-node publications AND consumer references, not root alone. Gold is offline scoring, never scheduling.

**Fixed arms:** global ordered,2×8 group-affine ordered shards and pooled tagged node-ready; all1 normal/1 alarm/Q16 usable entries with the same capture/feedback/ACK/MAT/PUM/port resources and actual payload budget. Node-ready chooses oldest issued currently completed eligible work; shards use completed heads/round-robin. No clairvoyant service-length/PASS policy. Recompute offered readiness/admission/normal/alarm/ACK/parent readiness under each policy. Preserve same-cycle credit conventions.

**Metrics:** one paired last-root latency/delta%,per-node progress,HOL/blocked-completed cycles,offered-versus-accepted rates,descriptor occupancy/freeing,stranded credits,live-child bytes/lifetimes,destination waits,core idle/busy/holds,ports,critical path and drain. No n1P99/population mean or extra independent quality draw. Exact roots and1/2/3% tests must match; internal mismatches/cancellation do not excuse a failed equivalence receipt.

**Resources and policy:** after daytime approval,one host worker/thread,reserve one CPU; wall/stage/tool caps=null per latest user policy. No new fixed RAM/AS cap; streaming/implicit representation and actual memory reporting. Runtime/memory initially UNKNOWN,informational measurement only; no slow-task truncation. New compact output<=1GiB/free disk>=20GiB. Resource/validation/cancel failures preserve PARTIAL,not retries. No live DEC/SEC source/lock/queue/resource action, new MC, producer/timing scenario changes to their frozen campaigns, native/GPU/RTL/synthesis run.

Future output:
`30_experiments/runs/EXP-20261103-01_node_ready_trace_audit/<unique-audit-id>/`.
Require source/profile/semantic-fault/trace hashes, reconstructability receipt,protocol controls,complete publication/consumption equality,three-policy metrics,descriptor/payload/destination accounting,root/critical-path analysis,resources/missing-fields and reproducible scheduler/figure scripts with lossless references.

**Decision changes:** real last-root reduction at equal resources justifies a later tagged/sharded RTL candidate after area/clock costs; earlier internal ACK only is not enough. Equal roots but mismatched internal state is a protocol failure. Core/port/true-critical-path or storage-destination dominance points to that specific resource, not reflexive engine replication. Credit fragmentation/no improvement is retained as a negative result. Unreconstructable state is a useful missing-evidence outcome. Proven same-output scheduling preserves a baseline's existing quality disposition; it does not repair its numerical tail.

## 7. What could become a paper figure/claim, only with validation

A validated pathwise-equivalence result can support reusing the declared producer's quality evidence under a specific changed scheduler, with semantic-fault and lifetime assumptions explicit. A one-trace latency/credit/HOL timeline is a MODEL case study, not a population or native speedup claim. A performance frontier needs representative frozen traces,resource-legal replay and actual matching protocol/area/clock validation; no replicated cell count or MHz is supplied tonight.

The constructive arena bound and exact stale/partial-publication controls can explain protocol obligations under their specified model. They are not observed defect frequencies or new fault coverage. Real hardware/physical p,PDK area,model accuracy and99% numeric qualification remain separately evidenced. No proposal is promoted to CONFIRMED.

## 8. Checks and read provenance

All required context/core/CURRENT were freshly fetched on main. Core bodies exactly match prior complete reads. Context/workflow inserted the no-duration policy; changed paragraphs were read and unchanged bodies reconciled by exact text identity. CURRENT's20 changed paragraphs and57 unchanged paragraphs were fully covered by reconciliation, avoiding the initial tool-display truncation. All three nightly reports were read completely.

Additional reads were only CURRENT-linked technical Markdown/evidence guide, small-DEC/resource/small-SEC READMEs and completed analysis/summary. Technical scope covered purpose/code/widths,full parallel-service chapter,solver/publication/tree timing,native-placement boundaries and evidence/references; no Word binary rendering, figure assets, unlinked source/receipt/raw trace,live manifest/process or historical archive was opened. The completed analysis/summary were freshly fetched and exactly matched their prior full reads. Operational notices are published snapshots, not fresh server verification.

New bounded checks recomputed compact-g4 partial-publication syndrome/candidate/root5% failure and stale valid-codeword property; V/A/W ratios; the three-job retirement schedule with a tiny deterministic scheduler; arena recurrences/bytes and low-work/Q16 stall arithmetic. No production replay, actual RTL or empirical samples were created. The seven-node full-tree timing and broader protocol results remain attributed predecessor evidence rather than a new run here.

| Main input | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `589816539c62f942002a3c8e4221af692f2e3dc9` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `7e21611998268f87f776967d4499ccd4382982f9` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `43f1266fe685a5512fe9b47a60e939f4718e9061` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `95518e3e5d5120aec59609d386d262341814c44a` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `824070d50d0fee032ab9c9b3c941a39d1dd0a4f7` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `e6668192f4c7b6f1821fa906962fcccef3ede845` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `b0319b454ed061b547625a637bc711438459a8f0` |
| [10_workspace/nightly/2026-11-03_01_explore_quality_preserving_node_ready_commit.md](../../10_workspace/nightly/2026-11-03_01_explore_quality_preserving_node_ready_commit.md) | `3399874992a08403c7e817ca3be3fa0c35005104` |
| [10_workspace/nightly/2026-11-03_02_stress_node_ready_commit_identity.md](../../10_workspace/nightly/2026-11-03_02_stress_node_ready_commit_identity.md) | `07dfa11c17cc8c88f097b6ca834eafc0215c10f6` |
| [10_workspace/nightly/2026-11-03_03_alternatives_sharded_retirement_and_owned_storage.md](../../10_workspace/nightly/2026-11-03_03_alternatives_sharded_retirement_and_owned_storage.md) | `806996676e74ebd365486f65ce55a1a6b5ad048c` |
| [기타/PIEC_Design_Verification_20261102.md](../../기타/PIEC_Design_Verification_20261102.md) | `021173537560aa2dbc5b811a8bb1a808a4ffd289` |
| [기타/README.md](../../기타/README.md) | `f671e28e2203b704ecd314dafe9c5765038a4a38` |
| [30_experiments/2026-11-02_sec_small_group_confirmation/README.md](../../30_experiments/2026-11-02_sec_small_group_confirmation/README.md) | `29bee51741fc32568c199cad47ffbdcbf7ad196a` |
| [30_experiments/2026-11-02_dec_resource_resume/README.md](../../30_experiments/2026-11-02_dec_resource_resume/README.md) | `66f93caaa24c9c894e7279475cbb96e9e060d81a` |
| [30_experiments/2026-11-02_dec_small_group_confirmation/README.md](../../30_experiments/2026-11-02_dec_small_group_confirmation/README.md) | `f7c7873cf38e45235ac0054fd35c709d44203a19` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) | `7b65da399e1965f7e12e8f454d49f6cfdf27ce83` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) | `98d15e3829e0bf8b19446b88a1683b66af2860f8` |

Only this dated summary and an appended PROPOSED EXP-20261103-01 are written. RESEARCH_CONTEXT,00_core,CURRENT,technical documents,previous proposals/results/approvals,active DEC/SEC workflows and schedulers remain unchanged.

**Single next-day review:** the one-trace reconstructability/full-publication/owned-storage gate before approving any node-ready or sharded latency claim.
