# Synthesis — healthy cost, width contexts, and the remaining decision gate

Date: 2026-11-08 KST. Trigger: 2026-11-07T21:33:16.056Z.
Repository: SeomgimJeong/PIMABFT_GPT, main.
Input main HEAD: dc55e1986b8b6b25087f91fec3c33fe300728dc9.
Status: scoped synthesis and one PROPOSED audit; no design promotion.

The night supports prioritizing the cost of the protected arithmetic/layout before optimizing the normal checker alone. Seven completed healthy native cases now give a useful whole-program cost comparison, but neither their aggregate counters nor the old functional fault results identify the cost of a faulted real-OPT invocation. The most useful next action is a bounded command/address/dependency projection of the completed L4 evidence. It can decide whether independent width contexts or capture coalescing deserve implementation without starting another simulation.

The largest remaining uncertainty is where legal overlap or avoidable transport setup actually exists inside the protected path, under the same shared resources and full-tuple ownership rules. The numerical-quality/cost bridge also remains OPEN. A scoped MODEL can be useful before that bridge is complete; a new full faulted-native Monte Carlo is not a universal prerequisite for every comparison.

## 1. Reconciliation of this night's three passes

- [Explore](2026-11-08_01_explore_faulted_reliability_cost_bridge.md) establishes the new healthy L4/L8 cost comparison and asks for one completed-mode differential ledger.
- [Stress](2026-11-08_02_stress_healthy_to_faulted_cost_transfer.md) shows why clean arithmetic agreement, equal MAJ counts, healthy peak occupancy, and mode names do not supply the missing fault-law, queue, or ownership proof.
- [Alternatives](2026-11-08_03_alternatives_width_contexts_and_capture.md) identifies two conditional implementation directions and already reads selected completed L4 ROI/result records. This advances the proposed ledger beyond the README-only state in the first two passes.

I reconciled that difference by a targeted lookup of the published completed-case CSVs, export-manifest metadata, three completed L4 ROI JSONs, and the matching CHECK result schema/primitive fields. This lookup was necessary to avoid proposing the same aggregate extraction again. It was confined to the named completed cases; no recursive raw/source exploration or live-case query occurred.

The four selected JSON SHA256s match the published manifest, and the three ROI tick counts match the CSV. This pass did not independently recompute the 4K gold arrays, read the full output-value array, verify ELF bytes, audit all 298 exported files, or reconstruct a physical command timeline. The publication's broader validation remains attributed evidence.

**One queue addition:** [EXP-20261108-01](../../30_experiments/QUEUE.md#exp-20261108-01--completed-l4-commandaddressdependency-cost-projection), HIGH, PROPOSED. Its new task is the bounded projection and identification of missing fields, rather than redoing tonight's aggregate extraction. Existing approvals, the EXP-20261106-01 paired decision audit, sources, samples, active processes, and scheduler remain unchanged.

## 2. What remains credible

The D31 baseline remains 4096×4096 signed INT8 GEMV, DEC t=2/r=4, g=4, with L4/L8/L12 as the basic evaluation family. Full products and all reduction occur in PuD. The first L-term frontier and every upper/root merge are checked. R=KW is healthy exact host preparation; the separate shared corrector uses exact T=0, no retry, whole original raw DATA+CHECK on DUE or unmaterializable correction, and complete visible feedback before parent consumption. MAT16/output16/tile geometry is an implementation being evaluated, not a universal final mapping.

The intended logical fault proxy remains homogeneous independent p=1.7e-6 per active-bitline logical MAJ3 output in DATA and CHECK arithmetic. A flipped destructive result is restored consistently into its three cells and remains until overwrite. Operand/R storage, control, MOV/COPY/NOT/INIT, capture and external corrector/feedback are healthy and costed. Waiting introduces no extra faults in this model. This is not a calibrated native physical channel or a new permanent-lane fault model.

A reschedule can preserve numerical outcomes pathwise if it preserves each role's literal function and primitive order, semantic fault IDs, active masks, actual child versions, private or arbitrated mutable state, exact-once full publication, and progress. The argument is induction over the same committed graph: the next operation reads the same state and assigned fault, hence writes the same state. Wrong accepted results and raw-DUE outcomes are preserved too. This is a conditional numeric invariant, not evidence of speedup or liveness, and it does not cover a changed multiplication kernel, width, checkpoint graph, or trust boundary.

Separate quality and mean-cost marginals may eventually compose when target inputs/weights, arithmetic/fault semantics, state, and resource accounting match or have a justified bridge. Literal paired native faulted runs are not always necessary for a mean objective. A covariance, deadline, or joint-tail target would need more information; no such new target is introduced here.

## 3. What the completed native evidence measures

The [Nov7 publication](../../30_experiments/publication/2026-11-07_gem5_completed_cases/README.md) is a **17:58 KST snapshot**: 7/12 full-size cases PASS, plus 15 smoke cases. L4 M0/M1/CHECK/P0 and L8 M0/M1/CHECK are complete; L8 P0 was RUNNING, while L12 and cancellation/tail controls were incomplete. This pass did not refresh the server state.

All seven full-size cases are HEALTHY_P0 with fault injection disabled. L4 P0_FULL is a mode name, not a population of faulted invocations. Full-size alarm, CORRECTED, DUE, unmaterializable and feedback-burst counts are zero. Separate small synthetic controls establish only their stated functional/protocol scope.

Times below are simulated ROI seconds, obtained from saved integer ticks divided by simFreq=10^12, not server wall time.

| L | M0 DATA only | M1 DATA+CHECK, check bypass | CHECK healthy | P0 full, healthy |
|---|---:|---:|---:|---:|
| 4 | 260.218706472 | 627.538151792750 | 694.016676526 | 692.752501775500 |
| 8 | 258.300042730500 | 622.020583773750 | 656.033905759500 | incomplete in snapshot |
| 12 | incomplete | incomplete | incomplete | incomplete |

| L | M1−M0 seconds | CHECK−M1 seconds | CHECK−M0 seconds | (M1−M0)/(CHECK−M0) | CHECK/M0 |
|---|---:|---:|---:|---:|---:|
| 4 | 367.319445320750 | 66.478524733250 | 433.797970054 | 84.675234% | 2.667051443 |
| 8 | 363.720541043250 | 34.013321985750 | 397.733863029 | 91.448221% | 2.539813385 |

These are accounting identities between whole-program modes. M0 uses the same total 16 MATs for 32 DATA outputs per bundle. Protected modes divide 8 DATA MATs and 8 CHECK MATs for 16 outputs per bundle. They execute literal DATA8/CHECK10/CHECK11 width classes sequentially. M0→M1 therefore combines lost DATA parallelism, additional/wider CHECK arithmetic, movement and submission effects. It does not isolate one component responsible for 84.7% or 91.4%.

If only the CHECK−M1 increment vanished while all other behavior stayed fixed, the endpoint would be the observed M1 time: CHECK/M1=1.105935431 at L4 and 1.054681988 at L8. This conditional endpoint is useful for prioritization. It is not an Amdahl ceiling on an architecture that also changes layout or arithmetic submission.

L4 P0−CHECK = −1.2641747505 s, about −0.1822%. Each is one healthy run with zero repairs. Its cause and variance are unresolved; it is neither measured correction speedup nor proof of noise or a bug.

### Selected L4 counters

| Counter | M0 | M1 | CHECK |
|---|---:|---:|---:|
| guest simInsts | 3,870,899,721 | 8,458,400,019 | 9,318,070,804 |
| CPU instruction-read bytes | 37,937,484,424 | 83,471,836,016 | 91,675,833,648 |
| nrMaj3 | 35,401,472 | 232,204,032 | 232,204,032 |
| nrRowClones | 176,554,624 | 1,157,771,264 | 1,157,771,264 |
| LC commands | 264,064 | 1,584,384 | 1,584,384 |
| GB commands | 16,384 | 32,768 | 32,768 |
| staging bytes | 33,554,432 | 72,876,032 | 72,876,032 |
| capture bursts | 0 | 0 | 222,133,248 |
| actual captured offers | 0 | 0 | 2,096,128 |

M1's 2,096,128 checkpoint positions are logical locations, not actual offers or PASS decisions. CHECK has 32,512 batches, peak wave 256, observed ring 2, and zero ring-full/HOL wait. M1→CHECK adds 859,670,785 guest instructions while the listed MAJ/row-clone/LC/GB/staging totals stay equal. This narrows the questions to capture, guest submission, synchronization and associated resources, but counts still do not supply their disjoint service times. Native nrMaj3 is not the number of active-bitline logical fault opportunities.

Capture bursts/offers ≈105.973 is a counter ratio, not bytes per tuple, setup cycles or normal-II service. Likewise CHECK−M1 divided by checkpoint count is about 31.714917 μs at L4 and 32.469340 μs at L8; it is a normalized whole-mode difference. Ideal normal-II1 at assumed 500 MHz gives only 4.192256 ms/2.095104 ms of normal service work. Comparing these quantities does not by itself prove a unit bug. A two-point affine fit has zero validation degrees of freedom and supplies no qualified L1/L2/L12 latency.

The ROI includes staging/packing, PuD products/reduction, LC/GB, capture/check waits, output read and final DRAM drain; R generation is outside it. The implementation retains ideal MAT selection, serial DDR LC/GB, and 500 MHz controller/corrector and whole-wave-barrier MODEL assumptions. fully_native_capture=false, whole_top_rtl_equivalent=false, silicon_calibrated=false. These are gem5 results under that model, not LPDDR6/HBM measurements or achieved whole-top hardware frequency.

## 4. Assumptions falsified or still unidentifiable

| Assumption | Surviving conclusion |
|---|---|
| P0_FULL completion establishes faulted quality or recovery latency | Falsified by the saved HEALTHY_P0 configuration and zero fault/repair counts. |
| Equal clean outputs and equal MAJ count imply equal fault law | Falsified by an exact two-MAJ counterexample below. This is not evidence against the actual multiplier. |
| Healthy max ring 2 proves Q16 is adequate under alarms | Falsified as an inference. Release depends on safe ACK, not compute completion. Actual faulted arrival/service/ACK envelopes remain unknown. |
| Adding average alarm service to healthy time determines faulted makespan | Unsupported: barriers, ownership, blocking, shared resources and committed dependencies may change the path. |
| CHECK−M1/checkpoints measures isolated capture setup | Unsupported; aggregate mode differences do not separate setup, interpreter, transfer and waiting. |
| Per-node numeric readiness permits arbitrary parent issue | False without original full-cohort/MAT ownership and complete visible feedback. |
| Zero syndrome means intended value/epoch is correct | False for stale or reused valid codewords; this is a protocol-control distinction. |
| Faulted real-OPT quality plus healthy synthetic timing gives one 99%-quality/cost configuration | Unsupported without the explicit workload/fault/state/resource bridge. |
| Missing command intervals prove no overlap or no eligible capture runs | False. Missing granularity is UNIDENTIFIABLE, not a negative performance result. |

Tonight's small deterministic checks, with no fault sampling or production execution:

1. **Fault-law discriminator:** A executes an unused scratch MAJ then a fresh MAJ(0,0,0); B executes y=MAJ(0,0,0) then MAJ(y,y,0), with healthy copies. Both clean outputs are zero and each has two MAJs. With independent semantic output flips X1/X2, A is wrong with probability p, B with 2p(1−p): at p=1.7e-6, 1.7e-6 versus 3.39999422e-6. Equalize copy work before claiming equal total command cost. This is a four-state analytical control, not measured DEC failure.

2. **Commutation control:** three private two-step MAJ-bit programs from the queue contract have 90 order-preserving interleavings and 64 semantic flip masks. All 5,760 comparisons of complete private states match the serial reference. A global-execution-position mask changes a paired path under rescheduling; that observation alone does not imply different IID marginal distributions. This is a tiny model of the proof condition, not validation of native scheduling.

3. **Shared-resource control:** three contexts × three ordered operations with one issue slot need 9 slots for either schedule at local latency 1. With local latency 3 but only one-slot shared issue, serial/coissue are 27/11; with three-slot exclusive bank occupancy, both are 27. These dimensionless examples explain which missing occupancy fields could reverse the priority, not predicted gem5 speedups.

4. **Queue/ownership controls:** Q=reserved/admitted−ACK-safe releases. Sixteen completed computations with a delayed ordered head ACK can still occupy all Q16 slots; offer 17 stalls. A mutated 17-tuple wave that waits for all offers before allowing head repair has a circular wait. Overwriting a new valid E_K(10) with delayed E_K(1) gives zero syndrome and 90% relative error; reusing intended E10 as E11 before adding E20 gives valid E31 instead of E30. These are violations of the healthy-control/lifetime contract, not observations of present defects or random control faults. Existing small alarm/stale-epoch/RMW controls retain their credited scope.

The selected CHECK result lists 2,047 logical checkpoint graph keys, beginning with intervals [0,4], [0,8], [0,16], [0,32]. Logical keys do not fill physical address, command-time, producer-version or last-consumer records. Exported filenames also do not prove that no external debug record was preserved.

## 5. Ranked directions and trade-offs

The ranking is for investigation priority, not measured speed.

| Rank | Candidate | Why competitive | Cost/decision risk |
|---|---|---|---|
| 1 | Three independent width contexts, retaining one original full-tuple cohort join | Targets observed serial DATA8/CHECK10/CHECK11 submission in the larger protected-path difference. Can preserve literal per-role arithmetic and fault semantics. | Needs real context/engine support, private carry/scratch, shared-resource arbitration, join/scoreboard state and complete versioned ACK. CPU interpreter, C/A, bank or IO saturation can erase overlap. Does not recover all M0 DATA parallelism or remove CHECK work. |
| 2 | Coalesce eligible immutable capture runs, preserving every logical tuple | 222,133,248 capture bursts and 2,096,128 offers make transport/setup worth investigating. Retains checks, code and numeric schedule. | Actual address/version runs and setup price are missing. Packing, tags, wait, outside-Q buffers and feedback ownership may exceed savings. Fewer bytes or packets alone does not prove lower latency. |

**Width-context contract:** MAT0–7 use the literal DATA8 kernel; MAT8–9 CHECK10; MAT10–15 CHECK11. No padding 10→11 or changing primitive order/functions/masks to obtain clean agreement. A context's DATA completion stays private until all three widths have the matching group/interval/epoch and complete raw tuple. Retain the original MAT-wide cohort join, exact DEC/fit checks, whole-raw DUE, and actual full visible feedback before parents. Current serialized gem5 does not establish three-context support. Charge shared IO/GB/temp rows, C/A/AP/AAP, issue and CPU submission limits; do not silently credit a free bulk sequencer.

**Capture contract:** only coalesce compatible immutable address/version runs, preserving per-member offsets, widths, epoch, decoder action and independent safe completion. Common transport is 8×40 bits=40 bytes/tuple; two tuples are 80 bytes, Q16 payload is 640 bytes before tags and other buffers. A b-tuple packet consumes b logical credits. Response arrival is not committed visibility. Slot retirement, raw-DUE snapshot lifetime and the last consumer of MAT/temporary state are different events. Never require a full packet or seventeenth admission before servicing the blocked head.

Role-phased full-MAT reuse is screened out of this next task: it requires extra held raw/frontier state, reload/ownership accounting and preservation of the original feedback graph. A whole-GEMV DATA pass followed by CHECK is not the existing checked tree. Changing code, L, strength, Q, precision, retry or trust boundary is outside these two candidates.

A later functional-once causal resource replay could be useful if actual raw/committed tuples, versions, solver outcomes, resources and physical cohort constraints are available. Root aggregates cannot manufacture those traces. This is a validation formulation, not a third ranked implementation.

## 6. The g/L choice remains scoped

| Evidence family | What it supports | What it does not supply |
|---|---|---|
| Completed real-OPT fixed ten-pair DEC g4 L1/L2 functional MC | Descriptive pooled 1% quality success: L1 99.280%, L2 96.545%, under that logical fault model. Pair-specific, weighting, dependence and selection qualifications remain. | Native L1/L2 timing or a universal 99% claim across future prompts/physical faults. |
| Completed synthetic native L4/L8 healthy cases | Under the declared resources/model, L8 healthy CHECK time is lower than L4; whole-mode costs/counters above. | A faulted real-OPT quality/cost winner or any proof of better L8 reliability. |
| L12 native campaign at publication snapshot | Defined evaluation family/configuration | A completed latency or quality result for this snapshot. |

The [previous local publication](../../30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) and existing EXP-20261106-01 keep the L1/L2 statistical/stream-binding question separate. No new CI, endpoint mixture or policy selector is claimed here. In particular, L1 quality cannot be attached to L8 latency. PIM H0/H1 p_eff results use a different fault/process/segment contract and are not pooled into PuD CS-1 evidence.

Select a nondominated g/L only after stating the same target workload/fault semantics and full expected cost, repair, storage/area boundary. Current observed healthy cost is useful evidence and can be shown honestly before that complete selection is possible.

## 7. Highest-information next task — EXP-20261108-01

The [queue entry](../../30_experiments/QUEUE.md#exp-20261108-01--completed-l4-commandaddressdependency-cost-projection) is the complete Linux execution contract. It is PROPOSED, not approved or executed tonight.

**Decision question:** do saved completed L4 command/address/dependency records expose legal width overlap or immutable capture runs, and which causal cost fields remain unidentifiable?

**Exact configuration:** 4096² signed INT8 fullrange seed20261103, splitmix64-counter-v1; DEC g4, t2/r4, L4, K=[[1,−1,−1,−1],[1,2,−2,1],[3,−2,1,2],[2,2,−3,−1]], H=[K|−I4], exact T0/no retry/raw DUE/full feedback. R=KW outside ROI. DATA/CHECK source widths 8/10,11,11,11; product widths 16/18,19,19,19; preserve growing signed partial/raw/committed widths (clean root nominal DATA28/CHECK30,31,31,31), transport 40-bit fields. One active chip/subarray, 16 MAT×1024 rows×512 columns, 128 terms/MAT, 256/tile, 16 tiles, protected output16/M0 output32 per bundle. Same upstream pin, saved patch/source, fixture, guest/native ELF and checkpoint graph hashes as the completed cases. The queue records exact hashes and ticks.

**Fault location/persistence and trials:** reference data are injection-disabled F0. New trials=0, new fault draws=0; seed20261103 identifies the existing operand fixture, not a new RNG experiment. The p1.7e-6 MAJ3 DATA/CHECK graph-IID destructive-output/restored-three-cell-until-overwrite model is retained only for conditional equivalence reasoning. No native injection or rate conversion is performed. Tiny typed deterministic controls are not population samples.

**Procedure/dependencies:** first bind the already-completed M0/M1/CHECK ROI/count ledger to frozen source/config/ELFs and actual 32-versus-16 output semantics. Use a preserved command window if available. Otherwise make only a STATIC projection from the frozen literal CHECK/P0 lowering for protected outputs i0..15 and first tile k0..255, including the first L4 frontier and one dependent parent join. Preserve semantic role/node/order, widths, addresses or symbolic addresses, state ownership, shared-resource demand and readiness/last use. Record coverage. Unknown time/address/version is UNKNOWN; do not expand the full 4K² command stream, rerun arithmetic/fault propagation, or access active L8/L12 cases.

**Metrics:** exact unit/binding/ROI deltas; role-local versus shared demand; physical/symbolic/time/version coverage; issue/bank/IO/CPU/GB constraints; eligible immutable capture runs or UNIDENTIFIABLE; context/join/buffer/tag/packing/setup/ACK cost fields; deterministic-control consistency; healthy/faulted/MC/native/MODEL scope matrix.

**Results that change the decision:**
- A usable role-local wait plus a feasible priced shared-resource schedule favors a later width-context implementation. A fully occupied common resource with no legal overlap rejects that particular schedule. Missing intervals leave UNKNOWN.
- Proved eligible immutable runs and a compatible setup price favor coalescing only if saved setup exceeds packing/copy/wait/resource costs. Complete address analysis with zero eligible runs rejects that bundling case. Missing addresses or setup price leave OPEN.
- Consistent hashes/units/control results and honest scope earn PASS_SCOPED_PROJECTION even if no alternative wins. Missing granularity yields PARTIAL/UNIDENTIFIABLE and an exact field list. Integrity/semantic/ownership contradiction yields FAIL with a minimal fixture. No invented stage durations or speedup.

**Resource/runtime:** one CPU worker/thread, reserve one logical CPU; stream metadata/window records, use arbitrary-precision integers and lossless uint64 handling. No GPU. Seconds–minutes is an informational estimate if static metadata is available; debug I/O and peak RSS remain unknown. Overall/stage/tool wall caps=null; no fixed RAM/AS cap; output≤1 GiB/free disk≥20 GiB guards. No simulator/build/MC/RTL, new instrumentation, full trace expansion, retries/resume or scheduler work. Missing evidence stops at a preserved PARTIAL result.

**Required output:** 30_experiments/runs/EXP-20261108-01_l4_cost_projection/<unique-audit-id>/, with config/approval, bindings and ledger, window/coverage, bounded projection or missing-granularity record, shared-resource/join constraints, capture eligibility/cost-or-OPEN, exact controls, scope bridge, decision report, resource receipt and compact reproducible scripts. All are future artifacts. Later publication follows D35 unless included in explicit daytime approval.

## 8. Paper claims/figures, conditional on validation

A scope-labelled figure of the seven published healthy simulated times and M0→M1→CHECK differences is supportable now using the existing validated publication. It must show the synthetic fixture, same 16-MAT budget, M0/protected output-bundle difference, modeled components, and incomplete cases; labels must say whole-mode differences rather than causal component service.

After the proposed projection is validated, a figure could show a source-supported dependency/resource graph, separate known and missing fields, and contrast shared-resource-limited versus role-local opportunities. A width-context speedup claim still requires an implemented, resource-priced schedule and validation of literal numeric/ownership preservation. A capture-overhead claim requires actual eligible runs, setup/packing/wait costs and correct per-member lifetime/ACK behavior. Tonight's toy controls are explanatory analytical fixtures, not native performance data.

A joint 99%-quality/added-latency claim requires the explicit semantic/fault/workload/resource bridge and appropriate statistical target. Generic relative L2 success is not model PPL/task-accuracy evidence. No proposal is promoted to CONFIRMED, no canonical research file is edited, and no new measured fault or performance result is fabricated.

## 9. Read and lightweight-check receipt

All repository reads used main. Required context, all three current core files, CURRENT, queue handoff rules and all three Nov8 reports were reconciled. Unchanged context/core/workflow bodies were reused from prior complete reads after blob identity checks. CURRENT had three new paragraphs about the Nov7 completed-case publication and 135 unchanged paragraphs. Linked-file reuse was similarly hash checked; newly changed publication/native notes and current-night reports were read. The ledger below records the exact input blobs.

Additional reads were only the six CURRENT-linked relevant files and the bounded conflict-resolving completed-case lookup described in §1. Export-manifest metadata was filtered to the completed L4 records; only selected ROI/result schema and primitive fields were inspected, not all raw arrays or recursive source trees. A uint64 output hash parsed through floating JSON is not used as validation. Future audit parsing must preserve all integer bits.

Nightly computations were CSV/ROI tick arithmetic, four JSON SHA256 checks (with a known SHA256 test vector), the four-state fault law, 5,760 tiny commutation comparisons, small dependency-service/queue controls and payload arithmetic. They are deterministic analytical checks, not MC, native runs, physical fault trials, or current-implementation protocol tests.

The heartbeat explicitly authorizes this summary and PROPOSED queue addition directly on main. D35 is not treated as blanket publication permission for future output. Final commit is constrained to these two files; RESEARCH_CONTEXT.md, 00_core/, CURRENT and existing queue content/statuses are preserved.

### Input blob ledger

| main path | blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/10_workspace/CURRENT.md) | db4a6eba5f0d7f9b8c0159590fc1024a5cc58651 |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/QUEUE.md) | e0d1bd4dde5655a286c4ae69c52cb0d7fc0bd2aa |
| [10_workspace/nightly/2026-11-08_01_explore_faulted_reliability_cost_bridge.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/10_workspace/nightly/2026-11-08_01_explore_faulted_reliability_cost_bridge.md) | de7ce198aad9a4968dabfb15ef683ed0f7b3b12b |
| [10_workspace/nightly/2026-11-08_02_stress_healthy_to_faulted_cost_transfer.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/10_workspace/nightly/2026-11-08_02_stress_healthy_to_faulted_cost_transfer.md) | 6d7a4d11cf2aacdbc40920d2d18fc0aa27acff54 |
| [10_workspace/nightly/2026-11-08_03_alternatives_width_contexts_and_capture.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/10_workspace/nightly/2026-11-08_03_alternatives_width_contexts_and_capture.md) | e5f2e43de18bcf7a51638c41ba54c596c2bb1a6c |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/README.md) | 2f168c949b46b396c03614f4faae6733c2b75676 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) | 2cd9b515307213bda58c912bf54eebee9702a58a |
| [30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-06_local_L1_L2_and_gem5/README.md) | bb980978aa9273a76bd68ab1fae0ac600f588e16 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/%EA%B8%B0%ED%83%80/DEC_g4_L4_L8_L12_%EA%B8%B0%EB%B3%B8%ED%8F%89%EA%B0%80%EC%84%A4%EC%A0%95_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/completed_cases.csv](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/completed_cases.csv) | 18c978afac3c1fff7def2d6df6af8e2ec69e2abf |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/comparisons.csv](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/comparisons.csv) | 04dd738f4f3ef0de3eb9de5a028d61079bb1e59c |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/EXPORT_MANIFEST.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/EXPORT_MANIFEST.json) | fc321e7d653e58c0668b635ea6060db098c25d86 |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_M0_DATA_ONLY/roi_stats.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_M0_DATA_ONLY/roi_stats.json) | b0e25985805b17521fec3ed9cc0289e71f23ce49 |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_M1_MATCHED_CHECK_COMPUTE_BYPASS/roi_stats.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_M1_MATCHED_CHECK_COMPUTE_BYPASS/roi_stats.json) | 64f72d37e8ff5b360984fc6c8232a366ac72162a |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_CHECK_ONLY_HEALTHY/roi_stats.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_CHECK_ONLY_HEALTHY/roi_stats.json) | 3b429c16b96615c09c74aa153b0247b74fcbcd31 |
| [30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_CHECK_ONLY_HEALTHY/result.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/dc55e1986b8b6b25087f91fec3c33fe300728dc9/30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/native_full/artifacts/gemv_fullrange_L4_CHECK_ONLY_HEALTHY/result.json) | d2159f73b653d7e55cfb2127e97aa67f60379c11 |

### Selected published-byte verification

| selected JSON | SHA256 | equality to manifest |
|---|---|---|
| gemv_fullrange_L4_M0_DATA_ONLY/roi_stats.json | df3aa5a46c18ffd30b05467e5ae415eaae88f12454ea561d935ab471dc117dcc | PASS |
| gemv_fullrange_L4_M1_MATCHED_CHECK_COMPUTE_BYPASS/roi_stats.json | 3a5e2e66f2a55fe18d886b89ff25ca3da422467a748575ff855573f81c2a011a | PASS |
| gemv_fullrange_L4_CHECK_ONLY_HEALTHY/roi_stats.json | cfa7049befef67bdf0002d9887afdc9aa1d61c608ddbd9607e91ce29e09adae5 | PASS |
| gemv_fullrange_L4_CHECK_ONLY_HEALTHY/result.json | f5e253e9bfd18ad0277ae37570e6693be22ef1afbdb60efe2133bba6e74e6237 | PASS |

Single next-day review item: review EXP-20261108-01's bounded L4 command/address/dependency projection before approving any width-context or capture implementation.
