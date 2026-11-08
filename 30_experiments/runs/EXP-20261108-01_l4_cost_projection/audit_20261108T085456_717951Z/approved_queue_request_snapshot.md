### EXP-20261108-01 — Completed L4 command/address/dependency cost projection

- **Status:** PROPOSED
- **Priority:** HIGH — one smallest existing-evidence task shared by the 2026-11-08 passes.
- **Proposed by:** 2026-11-08 nightly Synthesis/Experiment-Planner.
- **Decision question:** What do the completed L4 M0/M1/CHECK mode differences contain, and do preserved command/address/dependency records show legal width-context overlap or immutable capture runs worth a later implementation? Which causal stage times or faulted costs remain UNIDENTIFIABLE?
- **Related:** [synthesis](../10_workspace/nightly/2026-11-08_04_summary_healthy_cost_and_width_context_gate.md), CURRENT-linked [seven-case publication](publication/2026-11-07_gem5_completed_cases/README.md), [native VSC contract](2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [native README](2026-11-03_gem5_cimd_mat16_gemv/README.md), [D31 baseline](../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md).
- **Executor / approval:** user's VS Code Codex on Linux after daytime approval. Read immutable completed-case evidence and, if needed, its frozen source/configuration to make a small static projection. No new MC, producer/fault replay, native/gem5 run, build, RTL/synthesis, live-case polling, source/patch/resource change, automatic retry/resume or scheduler. Preserve active L8/L12/native work, all completed results and existing PROPOSED audits, including EXP-20261106-01.
- **Dependencies:** the published completed L4 M0_DATA_ONLY, M1_MATCHED_CHECK_COMPUTE_BYPASS, CHECK_ONLY_HEALTHY records, case/fixture/source/ELF/ROI hashes and export manifest. Aggregate ROI/counter extraction is already done tonight;do not repeat it as a new measurement. Use only saved completed records. Missing intervals/addresses/versions yields PARTIAL/UNIDENTIFIABLE, not a request to instrument or rerun the active simulator.
- **Publication:** this heartbeat authorizes this proposal and summary. Later output publication follows D35 unless explicit daytime approval includes it;preserve local artifacts even when publication is pending.

#### Exact reference configuration, inputs and fault scope

Primary reference: M=N4096, DEC t2/r4, g4, L4;synthetic signed INT8 fullrange seed20261103, splitmix64-counter-v1. Use the original W/x/R/gold bytes rather than newly drawing a fixture. Expected fixture_manifest_sha256=f347f083386a61877434f250bb8dc5777f3c8517349e42667327f9b9164c71a1.

K=[[1, -1, -1, -1], [1, 2, -2, 1], [3, -2, 1, 2], [2, 2, -3, -1]], H=[K|-I4], matrix SHA25672d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083. Healthy exact host R=KW, full signed products/all tree reduction inside PuD, first4terms and every upper/root merge checked, T0, no retry, whole original raw DATA+CHECK on DUE/unmaterializable correction, atomic visible full feedback before parent use.

DATA source8/CHECK10, 11, 11, 11;products DATA16/CHECK18, 19;preserve actual growing ADD/raw/candidate/committed widths (clean nominal root DATA28/CHECK30, 31, 31, 31). Common transport8×40=320payload bits plus metadata is distinct from field/operator width. Use lossless integer parsing for uint64 IDs, addresses, hash counters and ticks;Python int/BigInt for exact norms/syndromes/control calculations. Do not silently round uint64 fields through a floating JSON parser.

Active chip0, one subarray, 16MAT×1024rows×512columns. Protected mode: MAT0–7DATA8, MAT8–9CHECK10, MAT10–15CHECK11;output16/bundle, 128terms/MAT, 256/tile, 16tiles. M0 uses the same total16MAT budget for DATA32/bundle. Preserve this resource-legal baseline;do not idle half M0 to inflate overhead or assign all M0 time to only16of its32outputs.

Primary immutable CHECK case identifiers:
- guest SHA2561007c6332db729aee6297aeab7829150faa0955cab44fa0a8dec62eb66050e8e
- native ELF SHA2566c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf
- checkpoint graph SHA256e0a3756be7c49346db6c1c6f7f1b0b27f8fca28ffb68a6251c30bbd9f4e6acbb
- Upstream gem5-CIMD pin f430790813eaefdd092335f1a03c632cb6c53a85, with the case's saved patch/build/source inventory;do not substitute current cache/HEAD.

Run namespace:
runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900/.
Publication root:
publication/2026-11-07_gem5_completed_cases/EVIDENCE/.
Use completed native_full/artifacts/gemv_fullrange_L4_{M0_DATA_ONLY, M1_MATCHED_CHECK_COMPUTE_BYPASS, CHECK_ONLY_HEALTHY}/ records only. L8 completed table is a secondary aggregate reference;do not query L8 P0 or unfinished L12/controls.

**Sampling requirement: new trials=0, new fault draws=0.** Every primary full-size reference here is HEALTHY_P0 / injection disabled, including completed L4 P0_FULL. Saved synthetic protocol controls remain separately labelled, not population samples.

The intended fault model for numerical-preservation reasoning remains existing homogeneous IID p1.7e-6 per active-bitline logical MAJ3 output in DATA/CHECK products/adds/upper merges;flipped destructive result is restored consistently into3cells and persists until overwrite. W/x/R storage, control, MOV/COPY/NOT/INIT, capture, external corrector/feedback are healthy and costed. This is the old logical proxy, not a calibrated native channel. Do not inject this p into timing counts or synthesize missing faulted outcomes. Waiting alone adds no faults in this model.

#### A. Completed-mode differential ledger

Bind input/source/ELF/config, per-mode graph/MAT/output-bundle semantics, ROI start/end/timebase and the first explicit post-reset ROI selection. Verify final drain/lifecycle receipts in their actual scope. Do not rerun W@x/K@W or full-array validation.

Known exact ROI ticks:
M0=260218706472000,
M1=627538151792750,
CHECK=694016676526000,
simFreq=10^12 ticks/s.
Their selected ROI JSON SHA256s are:
df3aa5a46c18ffd30b05467e5ae415eaae88f12454ea561d935ab471dc117dcc,
3a5e2e66f2a55fe18d886b89ff25ca3da422467a748575ff855573f81c2a011a,
cfa7049befef67bdf0002d9887afdc9aa1d61c608ddbd9607e91ce29e09adae5.
CHECK result SHA256f5e253e9bfd18ad0277ae37570e6693be22ef1afbdb60efe2133bba6e74e6237.

Keep M1 logical checkpoint locations separate from actual captured offers: 2096128locations but0capture/PASS in M1;CHECK has2096128offers/allPASS, 32512batches, peak wave256, observed ring2, alarm/CORRECTED/DUE/feedback0.

Place staging/packing, MUL/ADD, LC/GB, CPU submission/instruction fetch, capture/check, cohort waits/ACK and final drain on a single unit-labelled table. R preparation/initialization excluded from ROI stays separate. Report count deltas and time differences as accounting, not disjoint component service times. M0→M1 changes DATA parallelism, CHECK arithmetic/width and movement simultaneously.

Known L4 counters M0/M1/CHECK:
simInsts=3870899721/8458400019/9318070804;
instruction-read bytes=37937484424/83471836016/91675833648;
nrMaj3=35401472/232204032/232204032;
nrRowClones=176554624/1157771264/1157771264;
LC commands264064/1584384/1584384;GB16384/32768/32768;
staging bytes33554432/72876032/72876032;
capture bursts0/0/222133248.
Native command counters are not active-bitline MAJ fault-opportunity counts.

Only saved start/finish/resource/dependency intervals may identify overlap/critical paths. Missing stage boundaries, unit definitions or physical versions remain UNKNOWN/UNIDENTIFIABLE. CHECK−M1 divided by offers is not isolated capture setup or normal-II cost;normalII1 at assumed500MHz is not measured whole-program throughput. Two L points do not qualify an L1/L2/L12 latency fit.

#### B. Bounded command/address/dependency projection

First inventory completed static records/source templates and identify whether actual command time/address/version information was preserved. The selected ROI/result schemas have aggregate stats and logical graph keys, not a full per-command ledger. Names in an export manifest do not prove no external debug record exists.

Use an existing preserved window if available. Otherwise a bounded STATIC projection may use the frozen literal CHECK/P0 lowering/configuration, without executing arithmetic/fault simulation: preselect protected output bundle i0..15, first inner-product tile k0..255, including its first L4 frontier and one dependent parent join. It is a capability/template analysis, not a reconstructed measured timeline. Do not expand the full4K²command stream or read raw operands to invent missing addresses. Record exact window coverage and what is not representative of later frontier/tail behavior.

For each projected operation, retain semantic group/node/term interval/role/primitive order, actual signed width, MAT/row/column or symbolic address, read/write/carry/scratch ownership, resource demand and readiness/last-use dependency. Mark addresses/time/versions not derivable from frozen evidence UNKNOWN. M0 logical output overlap does not license discarding its additional16outputs' actual work from the fair whole-job baseline.

Classify:
- role-local DATA8, CHECK10, CHECK11work/dependency waits;
- shared command issuer, C/A, bank/AP/AAP constraints;
- CPU submit/descriptor/interpreter limits;
- shared GB/LC/global-IO/temp rows;
- capture/gather, RMW/feedback, original cohort join and final drain.

A source-only graph cannot price a measured wait. Aggregate count equality cannot identify where idle intervals lie. Keep support/capability feasibility separate from actual cost and from old-MC/native fault equivalence.

#### C. Two conditional alternatives, not implementations

1. **Independent width contexts with the original full-tuple cohort join.**
Retain literal MAT ranges0–7/8–9/10–15 and exact8/10/11kernels;no padding10→11, narrowing, newchecks or global DATA-first pass. Preserve each role's primitive/ACT/PRE order, active-bitline masks, addresses, source/function/materialization and semantic fault identities. Private carry/scratch or explicitly frozen shared-read state is required;shared IO/GB/temp state must be arbitrated/owned.

All three width contexts must complete matching group/interval/epoch before a full raw tuple is advertised. DATA readiness is private, not parent permission. Retain original exact DEC/fit/full ACK, whole-raw-DUE and MAT-wide cohort barrier. A wrong accepted tuple remains wrong under equivalence;the theorem does not improve numerical quality.

Qualify simultaneous execution against actual engine/context count, issue/C/A/bank/IO occupancy and join costs. The current serialized gem5 path is not assumed to implement three contexts. Scheduling alone leaves primitive/move/capture work and may leave CPU interpreter/instruction traffic unchanged. A later bulk sequencer is another explicitly priced implementation;do not credit it for free.

2. **Lossless eligible capture coalescing.**
Only use actual/symbolically proved compatible immutable address/version runs. Preserve every logical checkpoint and decoder work, per-member node/epoch/width/field offsets and independent completion. A b-tuple bundle consumes b logicalQ16credits;320payload bits/tuple means40bytes, 2tuples80bytes, Q16payload640bytes before tags/buffers. Transport completion is not full visible numeric commit.

Count packing/cache/outside-Q buffers and raw/corrected last-consumer lifetime separately from request-slot retirement. A delayed alarm must not force a packet-wide barrier or wait for a seventeenth member/full batch before head feedback/drain. Preserve whole original raw DATA+CHECK on DUE, neighbor CHECK fields and exact once contributions. Missing address/version/time evidence does not mean zero eligibility;it means UNIDENTIFIABLE.

Neither alternative changes current sources, core count, Q16, code, strength, L or trust boundary in this audit. Role-phased full-MAT reuse and arbitrary node-ready parent issue are not selected: they need extra held-state/reload/cohort proof. Do not implement an alternate mode or claim measured speedup.

#### D. Exact controls and fault/state classification

All controls are small deterministic models, not production tests, rate samples or observed bugs.

- **Equal-clean/count fault-law discriminator:**two explicitly executed MAJs on clean0. A computes unused scratch then freshMAJ(0, 0, 0);B computes y=MAJ(0, 0, 0), then MAJ(y, y, 0)using healthy copies. With semantic independent output flipsX1, X2, Afinal=X2, Bfinal=X1 xor X2. Four-state enumeration gives p versus2p(1-p), at p1.7e-6 values1.7e-6/3.39999422e-6. Equalize healthy copies before claiming equal total command cost. This is not actual multiplier/DEC failure evidence.
- **Commutation:**three private two-step MAJ-bit programs, constants/copies healthy. A: MAJ(0, 0, 1) thenMAJ(u, u, 0);B: MAJ(1, 1, 0) thenMAJ(u, 1, 0);C: MAJ(0, 1, 0) thenMAJ(u, 0, 0). Enumerate90within-role-order-preserving interleavings×64six-semantic-output flip masks;full raw role states must match the serial reference. A global-execution-position mask can change a paired path;that alone does not prove different IID marginal distributions. This validates the semantic-ID distinction, not native scheduling.
- **Service discriminator:**three contexts×three ordered ops, one issue slot. Local dependency latency1gives serial/coissue9slots;latency3with only one-slot common issue gives27versus11;three-slot exclusive bank occupancy forbids the overlap and remains27. Dimensionless controls are not scaled gem5 predictions.
- **Q/ACK:**normalized healthyrelease2afteradmission has peak2. Delayed ordered headACK100can leave16admissions/computations completed by17but0safelyreleased;offer17at16stalls. Actual Q=reserved/admitted−ACK-safe releases. This is not an actual arrival envelope.
- **Negative protocol mutations:**17tuplewave/Q16 that waits for all offers before servicing head repair has a circular wait. Premature row reuse before delayed oldE_K(1)patch overwrites newE_K(10)with a zero-syndrome90%wrong result. Reusing a live expected childE10asE11before a parent addsE20gives validE31instead ofE30. These violate the existing healthy-control/lifetime contract;do not add random control faults or allege a current defect. Credit existing small stale-epoch/alarm/RMWcontrols in their scoped evidence.

Independent-node numeric preservation requires the literal CHECK/P0 per-role function/fault graph, actual committed child versions, private/arbitrated mutable state, exact-once complete publication and progress. Waiting adds no faults in this MAJ-only model. The safe-rescheduling theorem is not a proof of liveness or timing benefit, and M0/M1 bypass is not its faulted numerical reference.

#### Metrics, decision criteria and stop conditions

Required metrics: per-mode ROI/count/unit/binding ledger;projected role-local versus shared demands;known/unknown time/address/version coverage;common issue/IO/bank constraints;eligible immutable capture runs or UNIDENTIFIABLE;extra context/join/buffer/tag/setup/packing/wait cost fields;all exact controls;healthy/faulted/MC/native/MODEL scope matrix.

An independently usable role-local wait with a feasible shared-resource schedule can favor later width-context implementation once overhead is priced. Fully occupied shared resources with no overlap opportunity under the stated model reject that schedule;missing intervals give UNKNOWN, not a universal no-speedup proof.

Proved eligible burst runs plus saved/measured compatible setup-cost evidence may favor coalescing if setup saved exceeds packing/copy/padding/wait/resource cost. Zero eligible runs after complete address analysis rejects that bundling case. Missing addresses/setup price leaves eligibility/cost OPEN;do not estimate setup as(CHECK−M1)/C or turn fewer bytes into a latency ratio.

PASS_SCOPED_PROJECTION means evidence/unit/binding/control consistency and honest causal/eligibility labels, not that an alternative wins. Missing necessary granularity is PARTIAL/UNIDENTIFIABLE with an exact requested field list. Hash/ROI/semantic/ownership contradiction is FAIL with a minimal fixture. Do not fabricate durations, deadlock fixes, mapped faults or missing command traces.

The audit does not compose real10pair MC quality with this synthetic F0timing as one joint configuration. Matching quality and MEAN-cost marginals could later compose through a valid semantic/workload/resource bridge;literal paired full faulted-native MC is not universally required. Current missing fault/graph/feedback compatibility remains OPEN;no new deadline goal is added.

#### Resources and required future output

One CPU worker/thread, reserve one logicalCPU;stream existing metadata/window records, arbitrary-precision controls, no GPU/model load. Aggregate JSON/CSV scope is small;bounded one-tile symbolic analysis should be seconds–minutes when metadata is available. Preserved debug I/O/parser cost and actual peakRSS are UNKNOWN until inventoried. Estimates are informational, not time admission.

Overall/stage/tool wall caps=null, no fixed RAM/AS cap. Output<=1GiB/free disk>=20GiB guards. Do not duplicate source/build/cache/raw arrays or expand a full native trace. Preserve PARTIAL on unavailable data/resource/cancel failure;no automatic retry/resume. Additional instrumentation/native execution requires separate future authorization, not this audit.

Required future path:
`30_experiments/runs/EXP-20261108-01_l4_cost_projection/<unique-audit-id>/`

Save config/approval slice, source_input_ELF_ROI_bindings.json, mode_roi_counter_ledger.csv, projection_window_and_coverage.json, command_address_dependency_projection.jsonl.gz OR missing_granularity.json, shared_resource_and_join_constraints.json, capture_eligibility_and_cost_or_OPEN.csv, exact_commutation_and_protocol_controls.json, healthy_faulted_scope_bridge.json, decision_and_missing_fields.md, resource_receipt.json, reproduction command and compact scripts. All listed outputs are future artifacts. Status remains PROPOSED.
