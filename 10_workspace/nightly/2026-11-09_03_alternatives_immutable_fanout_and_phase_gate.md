# PIEC Alternative Search — immutable fanout with a bounded capture phase
Date: 2026-11-09 (Asia/Seoul; trigger 2026-11-08 20:01:39 UTC)
Status: **PROPOSED / OPEN — conditionally competitive protocol alternative; no measured winner**

## 1. Decision and scope

A genuinely competitive simplification is worth retaining: replace a persistent versioned burst cache with **direct fanout into a small immutable cohort snapshot**, protected by a short, fair phase gate shared by capture and every conflicting writer. Reserve capacity before entry; seal the payload and release physical capture protection before decoding. This trades capture/write overlap and cross-window hits for less retained data and a smaller coherence/progress contract.

This is not a new checksum construction. Explore §7 already identifies pinned-batch fanout and possible one-burst scratch. The contribution here is to compare that alternative seriously against retained reuse, supply a concrete all-writer admission rule that addresses tonight's cross-lock counterexample, and identify exactly what evidence would distinguish them. Merely giving the cache a larger version counter does not address that cycle.

**Competitive means a meaningful storage/control trade-off, not established speed, reliability, area or final g/L selection.** None of the new proposals is promoted to CONFIRMED. The frozen PuD baseline, code, precision, T0 decoder, MAJ-only fault proxy, no-retry policy and full raw-DUE fallback remain the comparison reference.

## 2. Main-branch evidence and current candidate

All repository reads were on main, initially at `40bf880bcdcf8e7318463fa46f23d94db3dac47f`. The required inputs were read/reconciled:

| Required input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/10_workspace/CURRENT.md) | 7cbadd6493fbf79fa988b45d05f681b077307eaf |
| [Nov 9 Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/10_workspace/nightly/2026-11-09_01_explore_versioned_capture_reuse_contract.md) | 98b5d215bbd3c96961bdfe6e73f91a8a5b670ac2 |
| [Nov 9 Stress](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/10_workspace/nightly/2026-11-09_02_stress_versioned_capture_reliability.md) | 1ec8b62ff1ca4466ee38392a9410dcc7f282083e |

The three entries shown are all files in 00_core/. [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/AGENT_WORKFLOW.md) was also read; this heartbeat explicitly authorizes this one report's publication. Other background reads were CURRENT-linked baseline, correction/focus/quality and completed-publication documents. New evidence in Explore/Stress justified one targeted lookup: four completed EXP-20261108-01 audit records, linked below, to check capture counts and resource limitations. No recursive historical exploration or producer-source lookup was needed.

**SOURCE-BACKED current state:** the approved L4 audit is DONE/PASS_SCOPED_PROJECTION, covering the first 16 outputs and first 256 terms: 787 projected high-level commands, 14 literal templates, 508 checkpoints, seven waves, 779 pinned-output checks with zero conflicts, and 5,760 symbolic controls. It has zero observed physical-base, dynamic-version or actual-command-timeline coverage. Missing/deleted traces are not reconstructible from file lengths or hashes. [Completed audit results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md).

The saved publication now contains **15 completed healthy gem5 configurations**, including L1/2 M0/M1 and L12 CHECK. L1/2 CHECK/P0 quiet reruns and original L12 P0 remain RUNNING in the saved handoff. These are synthetic seed-20261103 timing results with no injected errors; they do not establish loaded fault quality or physical hardware timing. The separate PIM SECDED one-retry campaign is RUNNING without completed independent postrun audit; its policy is not imported into PuD. This pass made no live process query. [Completed timing publication](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/publication/2026-11-08_gem5_completed_update/README.md), [execution publication](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/publication/2026-11-08_execution_update/README.md).

The quality target remains probability ≥99% for the specified final raw relative-L2 ≤1%/2%/3% thresholds; no target is certified by this report. Cost priorities remain added latency, actual repairs and circuit cost.

The frozen baseline is signed INT8 4096×4096 GEMV, g4/DEC radius two, exact healthy host R=KW, DATA/CHECK MAT partition and sequential output bundles, full products and upper reductions in PuD. External T0 correction must fit original physical fields; DUE/unmaterializable cases retain the original **whole DATA+CHECK raw tuple**, complete atomic feedback, then enable parents. Packed W16 MiB+R21.5 MiB, 33,554,432 numeric products and 33,546,240 ADDs are unchanged. [Baseline](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [correction contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md).

Tonight's candidate retains raw 64-byte bursts under physical/mapping identity, versions, coverage masks and invalidation rules, then assembles each 40-byte tuple from qualified hits. Its potential benefit is repeated capture reads avoided. A fair comparison must preserve the original per-role MAJ primitive/fault identities as well as the captured bits; gating must not merge DATA/CHECK results or silently change the fault population. Its difficult obligations are all-writer coherence, intended-version rather than merely line-valid snapshots, completion generations, fresh neighbor-preserving feedback RMW, and progress across capture/feedback locks.

## 3. Prior work and standards: facts versus application

The following are **literature/standards facts**, not evidence that PIEC implements them:

- Linux's locking guide describes consistent lock acquisition order as a way to prevent the classic circular wait and warns against invoking callbacks while holding locks. **Application proposed here:** do not hold capture pins or the phase gate through decoder/ACK/parent waits. [Linux locking guide, “Preventing Deadlock”](https://www.kernel.org/doc/html/latest/kernel-hacking/locking.html#preventing-deadlock).
- RCU separates completion of pre-existing readers, publication ordering, and transfer to longer-lived protection such as locking/reference counting. It prohibits reader waits that depend on the grace period they block. **Application:** distinguish snapshot-copy lifetime from node allocation/version ownership. RCU alone does not freeze a coherent multi-burst PIEC snapshot. [RCU requirements](https://www.kernel.org/doc/html/latest/RCU/Design/Requirements/Requirements.html).
- Sequence counters accept a copied snapshot only when the surrounding counter observations qualify; changed counters require rereading. Writers still require serialization, and lockless readers can need a locking fallback under sustained writes. **Application:** an optimistic sequence-counter cache is a different retry policy, not a free liveness guarantee. [Linux sequence counters](https://docs.kernel.org/locking/seqlock.html).
- The public C11 committee draft N1570 §5.1.2.4p11 specifies release/acquire synchronization through the same atomic object and an observed release sequence. This is relevant standards precedent for publishing a completed software payload. It does **not** make multiple device bursts atomic or supply DMA ordering. The Linux DMA guide separately states that coherent DMA memory still needs proper ordering barriers before a valid descriptor is exposed. **Application:** payload bytes/masks precede SEALED publication under an implementation-appropriate CPU/device ordering contract. No C11 or DMA conformance is claimed for the current simulator. [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), [DMA guide](https://docs.kernel.org/core-api/dma-api-howto.html#types-of-dma-mappings).

These precedents support changing the ownership problem rather than adding checksum coefficients. They establish neither numerical fault coverage nor a PIEC latency estimate.

## 4. Alternative A: immutable cohort fanout with an all-writer gate

**PROPOSED.** Use an at-most-two-tuple ready window initially. No data survives as a reusable source cache after the window is sealed.

1. **Reserve before protection.** Atomically reserve two Q16 credits, their complete 80-byte payload destinations, completion/feedback escape capacity, and the read-return storage. If two credits cannot be obtained together, let a ready single tuple progress. Never pin sources while waiting for the second credit, a full batch or member 17.
2. **Enter a closed capture phase.** Every conflicting writer participates: destructive AP/ADD/staging, row reuse, feedback and neighboring partial-burst RMW. Close relevant writer admission and drain already granted writers **without holding capture pins**. Alternatively use one arbiter granting complete capture or writer transactions from the outset. Nobody may hold a burst/port lock and then wait to enter the gate. Revalidate intended node generations after admission.
3. **Read and scatter.** Form a deduplicated, physically qualified incidence list. For each burst, issue one read at a time into a 64-byte scratch buffer and scatter the authorized bits into both private payloads before discarding it. An incidence includes source identity/version, exact bit mask and destination offset. All destination masks' versions must be protected at the instant of capture: locking object A's bytes does not authorize reuse of unrelated object B's unlocked bytes in the same burst.
4. **Seal, then release.** Publish each completed payload only after all eight original DATA/CHECK fields and valid masks are present. Seal the window, release capture-only pins and the gate, and allow independent decoding/completion. Retain each node's ordinary allocation/version lease until its authorized feedback and last-consumption rules finish. That lease must permit the owner's feedback; it must not secretly remain a read lock blocking that write.
5. **Commit against current neighbors.** Feedback validates the owned generation and uses a fresh RMW base under exclusive access, or a qualified atomic masked write. The old capture is not the RMW base for neighboring bytes. Full-tuple visibility/ACK precedes parents exactly as before; DUE preserves the complete raw snapshot.

A delayed decode therefore need not keep the source read-locked. A delayed feedback also cannot land on a recycled generation. Window IDs/slot generations and publication ordering remain necessary even without retained burst versions. Source identity must cover both allocation generation and content/repair revision: allocation generation alone cannot distinguish a later correction within the same allocation.

**Progress conditions:** a fair gate, finite capture/commit transactions, reserved return capacity, bounded memory/port service, and no dependency on resources held by a gate waiter. Capture's credit/payload reservation must leave already-granted writers all completion/return capacity needed to drain, through pre-owned credits or a separate escape path. Otherwise a capacity cycle replaces the removed pin cycle. An already-granted writer at the head of a shared command queue must drain before capture; merely closing feedback admission while leaving that writer blocked is insufficient. More arithmetic/writer serialization may be expensive. No global deadlock theorem follows until the complete queue/lease/port graph is closed.

### Conditional cost, with separate ledgers

The completed CSV's first record is two tuples, two credits, 80 payload bytes, 202 separately charged reads and 119 unique **symbolic** bursts; actual physical eligibility and latency are UNIDENTIFIABLE. All 475 records were parsed for schema/count/status; only that first record is used for the following arithmetic. [Capture CSV](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/capture_eligibility_and_cost_or_OPEN.csv).

| Quantity | Calculation | Meaning |
|---|---:|---|
| Separate-reference read traffic | 202×64 = 12,928 B | Local charged reference baseline |
| Ideal qualified unique-version reads | 119×64 = 7,616 B | Conditional cold, once-per-key opportunity |
| Potential avoided traffic | 83×64 = 5,312 B; 83/202 = 41.0891% | Source reads only, not runtime speedup |
| Full-union retained cache data | 119×64 = 7,616 B | Sufficient allocation, not a minimum |
| Streaming data state | 64 scratch + 2×40 payload = **144 B** | One outstanding burst; excludes metadata and other staging |
| Existing full Q16 payload | 16×40 = 640 B | Separate occupancy baseline; no free cache budget |

For a full-union cache with the same two payloads and one return scratch, the illustrative data total is 7,760 B versus 144 B; the difference is the 7,616 B retained union. A smaller eviction/fanout cache could narrow that gap. Its required residency is the peak first-to-last-use live set under a specified order, not the 119-key union automatically.

The 144 B claim excludes addresses, version/ownership tags, incidence tables, offsets/masks, controller state, descriptor/receipt bytes, ECC/alignment, extra response buffering, feedback staging and double buffering. More outstanding reads add buffers. Each other live two-tuple window consumes its own payload storage. Metadata could dominate 144 B. All 202 consumer incidences still need correct assembly; reads saved do not remove their scatter/copy work, MAT operands, scratch planes or arithmetic.

119 is not an observed physical inventory, nor is any specific one of the 83 repeats certified as an actual safe hit. Under an injective mapping and the static access scope, versions can split symbolic keys; a qualified once-per-version count can lie between 119 and 202. Aliasing, remapping, warm state or changed ordering require a new ledger. Streaming starts cold each window; a correct retained cache may exploit cross-window hits that this alternative deliberately gives up. [Window/coverage](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/projection_window_and_coverage.json), [resource constraints](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/shared_resource_and_join_constraints.json), [missing granularity](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/40bf880bcdcf8e7318463fa46f23d94db3dac47f/30_experiments/runs/EXP-20261108-01_l4_cost_projection/audit_20261108T085456_717951Z/missing_granularity.json).

## 5. Alternative B: retain reuse, change resource acquisition

**PROPOSED conditional comparator:** keep the versioned cache but require all participants to deduplicate their actual physical burst footprint, declare the strongest required access mode, and acquire resources in one total order. Forbid read-to-write upgrades. This preserves more overlap than the phase gate, but mapping and discipline must cover every relevant writer, queue and return dependency.

An atomic complete-footprint grant is another implementation of this trade-off: acquire the entire compatible footprint or none, waiting with no burst locks held. A wide transaction needs FIFO/reservation-backed admission that prevents endless younger conflicting grants; weak scheduler fairness alone does not prevent starvation. Its footprint comparison/arbitration storage and ports must be priced. Neither policy is supplied by the symbolic 119-key list.

**New bounded enumeration, not native evidence.** A two-actor state model used progress p=0,1,2,3 (no locks, first lock, both locks, completed/released). Capture C requests R(A) then R(B); writer W requests X(B) then X(A). Every actor already owns its queue/payload capacity. Enabled steps acquire the next nonconflicting lock or release both after p=2. Enumerating reachable states and maximal traces gives:

| Policy in this closed model | States | Transitions | Completing traces | Deadlocked traces |
|---|---:|---:|---:|---:|
| Opposite lock orders, Stress control | 13 | 14 | 2 | 2 |
| Both use A then B | 12 | 12 | 2 | 0 |
| Complete-transaction gate (0→2→3) | 8 | 8 | 2 | 0 |

The blocked state is C holding A and W holding B. These are schedule counts with no probability distribution; **2/4 is not a 50% deadlock rate**. The gate's smaller state count partly reflects its atomic abstraction. The result removes the declared cycle only. It does not certify implementation progress, model a real production bug, or show that atomic tuple visibility inherently needs two simultaneously held RMW locks.

## 6. Comparison across reliability and implementation axes

| Axis | Retained versioned cache (current candidate) | A: immutable fanout + phase gate | B: ordered or atomic-footprint retained cache |
|---|---|---|---|
| Fault coverage | Same DEC/two-symbol contract only with faithful original snapshots and arithmetic | Same conditional numerical coverage; no added CHECK equation or repair | Same; acquisition change adds no correction radius |
| Miscorrection/SDC | Stale/mixed versions, ABA and cached-RMW base are extra protocol hazards; arithmetic aliases remain | Removes long-lived cache reuse/invalidation routes; wrong generation, unauthorized mask and late feedback still need checks; arithmetic aliases remain | Fixes modeled lock cycle under assumptions; retains all version/cache safety obligations |
| Retry behavior | Frozen PuD has no numerical retry | No numerical retry; capacity waits/fallback are admission, not re-execution of a faulty GEMV | Ordered admission waits; atomic grants may defer requests; neither authorizes numeric retry |
| Precision/threshold | Signed raw fields, full products, exact T0 and fit/full raw-DUE contract | Identical literal bits/widths/T0; no tolerance, normalization or recomputation | Identical |
| Storage/compute | Potential cross-window hits; retained data/tags, replacement/invalidation, ports and copies | Conditional 144 B snapshot/scratch data; still metadata/scatters; cold windows and writer pauses can lose throughput | Same cache plus sorted footprint/mode metadata or a larger grant controller; more possible concurrency |
| Implementation complexity | Highest long-lived coherence burden; progress still requires acquisition rules | Smaller lifetime boundary and controller, but complete writer participation and queue closure are mandatory | More concurrency with more mapping/arbitration/proof work; ordering alone is not full-system liveness |

**Selection rule:** retain A as the simplest reference implementation of capture reuse, and compare B if overlap is needed. Do not presume that fewer bytes wins. Added latency includes gate entry/drain, scatter, arbitration and lost overlap; energy includes reads, writes, metadata and control. The correct objective remains the repository's raw-quality/repair requirement with added GEMV latency and complete hardware/software cost, not a byte-count target.

## 7. Numeric alternatives screened against the Stress weakness

The new CHECK-only corruption is decisive about what protocol changes cannot fix. With the current K4, true E4(1) is (1,0,0,0;1,1,3,2). XOR 2 in CHECK0 and CHECK1 and XOR 4 in CHECK3 produces:

```
r = (1,0,0,0;3,3,3,6)
H4 r = (-2,-2,0,-4)
d = (-2,0,0,0;0,0,-6,0)      # two-symbol DEC candidate
r-d = (3,0,0,0;3,3,9,6) = E4(3)
H4(r-d) = 0
```

Exact scalar arithmetic was independently recalculated in this pass. Raw DATA error is zero; published DATA error is 200%, with no DUE. This is a small signed-width algebraic control, not an established rate or proof of reachability at three native MAJ sites. The three raw bit flips are not automatically three MAJ faults.

The same r is three CHECK errors from E4(1) and two errors from E4(3). A decoder retaining the guarantee to repair every radius-two error must select E4(3) in the latter interpretation. A “never modify DATA for CHECK faults” rule cannot tell which interpretation occurred. Vetoing CHECK-only *candidates* does not even catch d, which edits DATA0.

| Screened direction | Meaningful trade-off | Decision tonight |
|---|---|---|
| Radius-one / detect-only handling | Rejects this candidate, reduces some wrong repairs, relinquishes qualified two-symbol correction; may raise raw-DUE error under no retry; same widths/T0 and lower search work possible | Not selected without paired quality/repair evidence; cannot call it a free reliability gain |
| DUE-triggered bounded retry | Extra service/storage and replay assumptions; still needs precision/threshold contract | Does not trigger here because DEC returns CORRECTED; separate PIM policy supplies no PuD authorization |
| Recheck zero syndrome or content-only CRC of the returned tuple | Small added integrity work/storage | A wrong but valid E4(3), or a valid old tuple, passes content-consistency checks; intended-version binding remains external |
| More CHECK equations / changed group mapping | Can change distance or fault correlation, adds MAT/storage/width/decoder costs | Existing fifth-check/TEC proposals already cover meaningful distance trade-offs; no new coefficient family justified by tonight's protocol evidence |
| Optimistic sequence-counter capture | Less writer blocking, counter/read validation and rereads; no new arithmetic coverage | Keep only as a future comparator if reread/admission policy is explicitly modeled; not the frozen no-retry baseline |

A faithful implementation of A or B must reproduce this bad DEC output under the same raw input. Suppressing it would demonstrate a changed decoder policy. Neither a phase gate nor a cache establishes the repository's end-to-end quality target.

## 8. Smallest discriminating next work and stop conditions

**PROPOSED ONLY; not launched.** Extend the existing bounded ledger/state model before any native rerun:

1. On the saved first-two-tuple incidence, qualify physical identities/versions when available; verify each of 202 destinations receives the intended bits. Test 119 once-per-qualified-key captures and maximum 144 B snapshot/scratch only under the declared single-outstanding-read model. If masks require extra versions or buffering, report the increased count/storage.
2. Extend the cross-lock model with one-slot request/response queues, an already-granted writer, a writer blocked at queue head, delayed decode, delayed feedback, generation reuse and neighbor RMW. Every holder's resource dependencies must appear. Check sealing and complete raw-DUE/feedback visibility as well as terminal blocked states; state fairness/bounded-service assumptions separately.
3. Compare A with both acquisition forms of B under identical arrivals and service costs. Include single-member/tail windows, Q16 saturation, head completion before member17, and all-batch ACK before a parent. Qbatch256 descriptors do not enlarge Q16; L1/2 first waves still require 4/2 batches.
4. Price total data+metadata, read/scatter/write traffic, gate drain/hold time, port contention and cross-window hits. A wins only if retained-state/proof savings or measured cost exceed serialization/cold-window loss. B wins if useful overlap/hits pay for its cache/coherence controller.

Do not multiply the local 41.0891% read opportunity by whole-ROI time, CHECK−M1 differences, or checkpoint counts. The static L4 prefix does not establish L1/2/8/12 capture rates, loaded fault costs, real OPT quality, area or achieved MHz. M1/CHECK healthy simulated seconds remain L4 627.538/694.017, L8 622.021/656.034 and L12 622.981/646.444; source timing alone cannot isolate this proposed capture replacement.

No new native/Monte Carlo/server/producer replay/build, live polling, retry/resume or scheduling change occurred. Only this Alternative Search report is authorized for publication; RESEARCH_CONTEXT.md, 00_core/, CURRENT.md and prior reports remain untouched.

**Disposition:** YES, a conditional competitor was found: immutable cohort fanout with a short all-writer phase gate. It offers a concrete reduction in retained state and a direct remedy for the modeled lock cycle. Physical snapshot qualification, complete resource-graph progress and total performance remain OPEN.
