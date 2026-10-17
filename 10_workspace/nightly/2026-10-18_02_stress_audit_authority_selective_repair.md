# Stress / Falsify — audit authority and selective repair

- **Date:** 2026-10-18, Asia/Seoul; Stress heartbeat 2026-10-17T18:01:36.755Z.
- **Target:** [tonight's Explore: ordered raw audits and selective epoch repair](2026-10-18_01_explore_ordered_audit_selective_repair.md), especially deductions T1/T2 and the PRE_AUDIT → repair → PATCH → final-audit transitions.
- **Read snapshot:** main, e21d1a07ac702e6a31d312a7cd07332cb3435bcc.
- **Status:** analytical stress review; conditional theorem survives. Concrete failures below concern weakened implementation contracts. No proposal is promoted to CONFIRMED.
- **Work:** scoped repository reads, primary-source verification, independent mathematical reviews and isolated scalar JavaScript/BigInt checks. No repository experiment, native FP8 codec, GPU, threshold/quality calibration or server campaign was executed.
- **Write scope:** this report only, directly to main.

## 1. Verdict

**No internal counterexample was found to T1 or T2 under all their stated assumptions.** A persistent sole-bit change that affected an earlier operand capture must remain visible at that location's later raw audit capture. An authoritative cell witness, complete dependency invalidation, a matching replacement computation and a final write-free ordered audit suffice for selective replacement in the exclusive cell/MAC model.

The strongest surviving reliability risk is **the authority of the raw auditor's arithmetic**. Consistent raw bytes, a plausible one-bit reconstruction, readback and another scan do not establish that authority if their equation evaluation reuses an exposed accumulator. A single persistent accumulator-bit fault can fabricate an R-cell diagnosis, cause a wrong checksum write, and make the resulting invalid storage pass that same auditor indefinitely (§3). This is an in-scope MAC initiating fault for such a mapping, but it violates Explore's explicitly trusted independent-auditor premise. It is **not** evidence that the complete theorem or a completed supported campaign is wrong.

A second consequential boundary is repair-kernel operand freshness: resetting arithmetic and rereading repaired DRAM in the auditor cannot validate a patch that reused a pre-repair dirty operand capture (§4). Both boundaries already fit Explore's assumptions; they now have minimal operation/timing witnesses. Native evidence establishing these assumptions is still absent.

## 2. Exact claim attacked and fault-scope gate

T1 certifies **historical operand captures**, not that the whole array is clean when a sequential scan returns. For every relevant protected location c, its last relevant operand capture U_c must precede its validating raw capture A_c, with no restoring write between them. A global drain before starting the audit is sufficient but not logically necessary.

T2 additionally needs a unique, authoritative sole-cell witness; exclusive cell-only versus MAC-only fault families; raw row-local retained values; all E affected rows and dependent state invalidated; qualified neighbor-preserving repair; matching replacement kernels; and another full read-only audit after all replacement operand captures. It does not infer healthy computation from a negative scan.

The initiating faults examined were:
- One manifested raw W or R bit, persisting until a correct write, including same-cell/fixed-polarity recurrence after that write.
- Separately, persistent multiplier/accumulator failures and a transient product fault, with a declared physical footprint.
- Ordinary program behavior such as stale healthy operand buffers, different kernel reductions or reuse of the same exposed audit arithmetic.

No second cell, selector/address/control fault, RowHammer, permanent stuck storage or simultaneous cell+MAC event is needed for the implementation witnesses below. A wrong repair introduced by the algorithm is an outcome of the initiating fault, not a second injected fault. Shared x, metadata/scales, controller and retained-state correctness remain explicit boundaries; their implementation is OPEN. [CURRENT](../CURRENT.md), [cell scope](../active/2026-10-10_fault_model_cell_scope.md).

## 3. Strongest witness: one accumulator fault fabricates a cell-repair warrant

**New deduction / implementation counterexample.** Consider an attempted implementation that captures the full correct column consistently but computes its P equation and candidate validation on one exposed physical accumulator. Its Q equation runs on an independent healthy accumulator. The controller's ordinary decisions and raw reads are healthy.

Use G4 or G256, K1:
- W=(1,0,...,0), P=sum W=1, Q=sum iW_i=1, with one-based i.
- For G256, packed P16=0x0001 and Q24=0x000001. Storage is initially pristine. There is **no cell injection**.
- The sole persistent MAC fault is accumulator bit0 stuck at0 after reset and every update, the same operation-level proxy already in the queue. Map the P audit sum to that accumulator.

Its execution is explicit:
1. Reset accumulator to0; forcing bit0 leaves0.
2. Accumulate W_1=1: normal 0+1=1, then bit0 forcing produces 0.
3. Accumulate the remaining zeros: it stays 0.
4. The healthy Q sum returns 1.
5. Correct raw captures P=Q=1 therefore produce the **reported** syndrome (0−1,1−1)=(-1,0).

That axis syndrome appears to locate P as +1 corrupted. Candidate P_clean=P+s_P=0 is legal and differs from captured P=1 by exactly one raw bit. If candidate validation repeats or reuses the same faulty P sum, it reports (0−0,1−1)=(0,0). A controller relying on that evidence writes **healthy P:1→0**. Raw readback correctly returns the wrongly requested 0; it cannot establish that0 was the intended value.

Every subsequent full audit on that same persistent path again reports (0−0,1−1)=0. An independent exact evaluator instead obtains **(1−0,1−1)=(1,0)** and rejects the candidate before any write.

| Stage | True raw column | Exposed P sum / healthy Q sum | Same-path decision |
|---|---|---|---|
| Initial audit | W_1=1, P=1, Q=1 | 0 / 1 | False P-cell witness (-1,0) |
| Candidate validation | Same W; proposed P=0 | 0 / 1 | False CLEAN |
| Write/readback | W_1=1, P=0, Q=1 | Readback faithfully returns P=0 | Wrong repair appears successful |
| Later audit | Invalid column remains | 0 / 1 | False CLEAN indefinitely |

This can occur at PRE_AUDIT and spend the sole write budget before RUN. A separately supported D2 computation can still recover the data output correctly: A row1 on bad owner0 returns 0; B and an outside-owner query return1. The outcome is nevertheless a **MAC-only unauthorized storage write/misrepair**. No wrong-output claim is needed to make this a serious reliability failure.

The exact trace was evaluated for G4 and G256 with a scalar stuck-bit update model; both produce the table above. This is a constructed arithmetic witness, not a native implementation run or a physical failure probability.

**What is falsified:** the shortcut “consistent capture + legal one-bit reversal + same-path zero recheck/readback makes a cell witness authoritative.” A persistent fault is not healed by reset, repetition, a fresh input buffer or an additional same-path scan.

**What survives:** Explore explicitly requires healthy independent checked audit arithmetic. A genuine trusted BigInt/INT64 evaluator of those captured bytes sees the original syndrome 0 and grants no write; it rejects proposed P=0 with syndrome(1,0). The witness is therefore outside that complete theorem's eligibility, while remaining relevant to the in-scope MAC fault's actual audit footprint. No additional primary fault family or new hardware mechanism is adopted here.

## 4. Repair can erase the evidence while a healthy buffer preserves the error

**Deduction / freshness counterexample to an incomplete patch implementation.**

Take W_1=1, x=1. A sole stored bit clears W_1 to0 and persists. Original computation captures0 into an otherwise healthy immutable operand buffer and returns 0. A full consistent raw audit authoritatively locates the bit; repair writes physical W_1=1 and verifies it.

If PATCH resets its accumulator but reuses the pre-repair captured0, it again returns 0. A fresh raw DRAM scan is clean, yet the replacement output is stale and wrong. The buffer is functioning correctly; no buffer fault, second cell or MAC failure is involved.

The complete T2 excludes this execution: the patch's actual operand capture occurred **before** the restoring write, so it is not in the promised new write-free interval. Replacing the output and resetting its accumulator do not, by themselves, invalidate derived operand/cache state. The dependency closure must include consumed copies of the repaired location, not merely an output-row index. A fresh post-repair capture, or a correctly established equivalent current operand, closes this witness.

The same issue applies to E retained invocations: repairing only the latest output leaves any earlier dirty row values eligible unless all E dependencies are invalidated. R-only zero replay remains valid only for D2 raw data rows that never consumed R; it does not carry over to an R-consuming algebraic decoder.

## 5. Temporal attacks against the full theorem

These are reasoning controls, not measured event rates.

| Event/order attack | Result under the full contract | Failure if the named condition is dropped |
|---|---|---|
| Fault after pre-audit, before original operand use | Post-audit sees persistent dirt; qualify repair or DUE | Pre-audit alone permits two healthy D2 passes to agree on dirty W |
| W changes between A and B | Positive raw witness; discard cell-induced owner diagnosis and replace affected raw rows | A healthy query can select the dirty value and falsely blame a healthy owner |
| Fault after completed numerical work, before its raw capture | Audit detects it; conservative replacement may redo an already correct row | Calling an output masked by timing “repaired storage” is incorrect |
| Fault after target's final audit capture | Earlier operands were pristine; current result can be correct while storage becomes latent-dirty | Treating CLEAN as clean storage at scan return is false |
| Correct repair after dirty computation | Original affected values lose eligibility; replace them | Clean readback cannot retroactively certify the old output |
| Same-cell recurrence before readback, or before/during patch | Readback/final full audit fails; exhausted budget ends whole epoch DUE | Second repair or early publication defeats the bounded contract |
| Recurrence after target's final audit read | Current completed patch can be correct; latent storage must remain a separate outcome | A hidden end-of-trial gold check must not trigger an unobserved runtime repair |
| Pre-audit repair followed by renewed exposure before RUN | Write allowance already spent; dirty post-audit ends DUE | Resetting the budget at POST_AUDIT permits an unauthorized second repair |

**Why no T1 counterexample remained:** with persistence and U_c<A_c, any mutation early enough to affect U_c is still manifested at A_c. A complete healthy raw detector cannot return CLEAN. Sequential reads at other locations do not alter that implication. If corruption occurs after A_c, it also occurs after U_c.

**Why no T2 counterexample remained:** the authoritative sole-cell witness supplies the healthy-compute branch only under exclusivity. Unaffected row-local raw values consumed pristine operands. Invalidate all affected values and derived state, repair once, use matching postwrite operands, then audit after their captures. An earlier recurrence remains detectable; a later one cannot change already captured operands.

Physical aliasing, write-unit neighbors, cross-row reconstruction/normalization and in-flight operand fetches belong in the actual dependency/capture certificate. A logical row number or API return is insufficient evidence. Explore already states these obligations. Hidden restoring scrubs or a differently corrected audit view break the proof's premises; they are implementation boundary cases, not counterexamples satisfying T1.

## 6. Raw checksum bits and repair localization

For the declared exact integer reference, the column code is P=sum W_i, Q=sum iW_i. The audit must decode full physical W8/P16/Q16-or24 words before widening. Its sole-bit syndromes are:
- W_i changes by nonzero delta: (delta,i delta).
- P changes by delta: (-delta,0).
- Q changes by delta: (0,-delta).

Exact legal integer division distinguishes W locations; the two axes distinguish P and Q. The signatures are pairwise noncollinear, so two distinct one-coordinate reconstructions cannot both satisfy the exact code. Every physical bit in the declared two's-complement words changes the represented integer by a nonzero signed power of two.

**Isolated scalar check actually performed:** for every G in {4,8,16,32,64,128,256}, encode four one-column fixtures: all0, all−128, all127, and W_i=((71j+195) mod256)−128 with zero-based j. Enumerate each physical W/P/Q bit exactly once, toggle it once, signed-decode at the full width, form exact BigInt syndromes and apply the axis/exact-ratio locator. Check returned coordinate, amplitude, nonzero detection and restoration of the original raw word.

| G | Manifested bit mutations checked | Wrong locator/restoration or zero syndrome |
|---:|---:|---:|
| 4 | 256 | 0 |
| 8 | 384 | 0 |
| 16 | 640 | 0 |
| 32 | 1,184 | 0 |
| 64 | 2,208 | 0 |
| 128 | 4,256 | 0 |
| 256 | 8,352 | 0 |
| **Total** | **17,280** | **0** |

Breakdown: W: 16,256; P: 448; Q: 576. Direction counts were 10,866 0→1 and 6,414 1→0. These are deterministic manifested-bit checks, **not** uniform exposure/retention samples, independent physical trials, a codec implementation, a complete decoder validator or a campaign zero-SDC result. XOR was used once to construct each independent mutated fixture, never on repeated reads.

For reproducibility, the per-fixture count is 8G+32 bits through G16 and 8G+40 thereafter. Arithmetic construction was raw=BigInt.asUintN(width,value), mutated=raw XOR (1n<<bit), then full-width signed decode; the known intended column was used only to label the isolated check.

**Sharp porting control:** at G32, an all-zero column has Q24=0. A sole physical Q bit18 change produces raw 0x040000, numeric262,144. A decoder that masks Q down to a supposed clean-range18-bit value before auditing sees0 and misses the fault. D2 does not consume R, so it supplies no numerical alarm. Full signed24 decoding instead gives syndrome(0,−262144), detects and reconstructs Q=0. This shortcut violates the queue/Explore full-bit contract; high clean-range bits cannot be discarded as irrelevant.

**Existing split-capture control preserved:** W initially all0, P=Q=0; a P pass reads before W_1 bit0 sets, a Q pass rereads after it sets. The mixed syndrome(0,1) can suggest a legal Q:0→1 write although W is the actual damaged word. One consistent capture or equivalent validation rejects it. The sole physical event is enough; a second injected cell is unnecessary.

## 7. MAC, shared-path and retry limits

A negative raw scan cannot certify arithmetic. With pristine W=x=1, a persistent product-zero MAC returns 0 and leaves every W/R byte unchanged. T1 still holds for storage; a separate eligible MAC mechanism is necessary.

D2's matching fresh owner paths can recover supported fixed-owner faults, but not by assuming reset heals a multiplier or stuck accumulator. Shared faulty products/partials upstream of both nominal A/B returns can create wrong agreement and no retry trigger. Those paths violate its complete owner-separation certificate; two labels for one shared arithmetic result are not independent observations. This remains an in-scope MAC footprint question, not an added selector/control target.

Similarly, repeated raw scans on the exposed P path in §3 never detect the invalid checksum they caused. Additional retries on an unchanged physical fault cannot create trustworthy repair authority. An actual independently eligible path or bounded uncertain/DUE outcome is needed; this report does not choose that implementation.

Shared x can coherently affect every computation and the ABFT relation, but it remains outside the initial W/R cell claim and requires the already declared correct/protected boundary. No x fault was used to refute T1/T2.

## 8. FP and threshold corners: no integer-to-FP promotion

Explore does not claim its integer raw-audit proof instantiates a native FP8 code. Two independent boundaries remain.

**Matching patch arithmetic.** With unit-scale finite E4M3FN operands
W=(-448,448,2^-9), x=(1,1,2^-9), the exact row products are(-448,448,t), t=2^-18. Sequential FP32 round-to-nearest evaluation returns
RN32(RN32(-448+448)+t)=t, raw 0x36800000.
A reassociated healthy patch returns
RN32(-448+RN32(448+t))=0, raw 0x00000000.
The latter loses t when adding it to448. These two scalar expressions were evaluated with Math.fround and yielded exactly those words. Same input dtype, mathematical dot product and repaired W do not imply a matching native function.

This is a no-fault arithmetic mismatch control, not a claim that an actual PIM patch uses that reduction or that T2 permits it. It shows why call shape, rounding, reduction and epilogue equivalence remain eligibility conditions. ONNX documents E4M3FN's finite encodings, minimum positive 2^-9 and maximum encoding from which 448 follows; NVIDIA documents the effect of operation order/FMA on dot products. [ONNX format](https://onnx.ai/onnx/technical/float8.html#e4m3fn-and-e5m2), [NVIDIA floating-point guide, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html).

**Recovery-start comparison.** The CURRENT-linked queue retains the A=128,B=−2^-18,T=128 control: exact difference128+2^-18 exceedsT, while RN32(A−B)=128 and a naive >T comparison suppresses recovery. Its units also differ from canonical checksum residual units. A generously chosen static T does not make rounded comparison exact or authorize copying an unrelated checksum profile to a pair metric. This is a fixed analytical boundary control, not a selected T or quality claim. [Queue, Stage0](../../30_experiments/QUEUE.md#exp-20261017-01--large-group-remap-and-selective-epoch-repair-gate).

FP signed-zero/NaN representations and rounded coefficient encodings also require their own raw-observation/repair argument. Numeric equivalence alone cannot establish detection of every physical bit. No such FP proof, codec experiment or threshold sweep was attempted here. The user's one preselected metadata T, checksum correction and deferred empirical FP/quality work remain unchanged.

## 9. Evidence and cost checks

**Repository evidence, preserved at its actual scope.** The completed campaign README reports:
- Cell K64/K128: 244,480 main primary policy records, zero wrong publication/misrepair and 5,376 recurrence DUE outcomes.
- Separate MAC Stage0/K32: 10,710 initial physical executions and 19,725 paired outcomes; six supported candidates with zero wrong publication/DUE/storage writes.
- D2's analysis has 1,995 supported aggregate rows and 596 completed-recovery rows; these include gates/controls in the surrounding analysis and are not a replacement for the main campaign denominator.

The analyses' larger aggregate totals must not be relabeled as main independent physical trials. Both manifests specify source commit 0986bb0082688b6935cf4c05422f888e06e1c635 plus dirty/untracked execution state, source/binary hashes and commands. We read these provenance records; no binary or source tree was independently rehashed or rerun. [Campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md).

EXP-20261017-01 remains **PROPOSED**. Its planned 20,412 initial MAC trials, 2,400 cell exposure episodes/12,000 paired policy records and maximum 960 recurrence event records are not executed evidence for the new large-G policy. The constructed shared-audit path in §3 is not a defect observed in any supported DONE candidate.

**Cost arithmetic independently rechecked.** For K32,E4 and packed R bytes/column B_R=4 through G16,5 from G32, a full audit reads at least L=(G+B_R)K logical bytes. A completed late-repair branch retains three full scans, plus local verification, write/readback and neighbor traffic.

| G | R/W extra payload | One scan L, B | Late branch 3L, B | F1 replay products | S1 / S4 products |
|---:|---:|---:|---:|---:|---:|
| 4 | 100% | 256 | 768 | 512 | 128 / 512 |
| 8 | 50% | 384 | 1,152 | 1,024 | 128 / 512 |
| 16 | 25% | 640 | 1,920 | 2,048 | 128 / 512 |
| 32 | 15.625% | 1,184 | 3,552 | 4,096 | 128 / 512 |
| 64 | 7.8125% | 2,208 | 6,624 | 8,192 | 128 / 512 |
| 128 | 3.90625% | 4,256 | 12,768 | 16,384 | 128 / 512 |
| 256 | 1.953125% | 8,352 | 25,056 | 32,768 | 128 / 512 |

No arithmetic or fair-baseline failure was found. F1 receives the same authoritative exclusive-cell witness as S1/S4; it therefore uses one healthy full replay rather than unnecessarily duplicating everything. A dependency-aware F1 also avoids data replay for R-only D2 faults. F2's 65,536 products at G256 is base duplicated recovery work; recurrence between recovery passes may add a query before final DUE. Actual in-flight work and failure paths must remain charged.

At G256, the packed column capture buffer is 261 B; W staging alone is 8,192 B; selected raw INT32 outputs for E4 are 4,096 B; x retention is 128 B. These are components, not total protected storage. Audit arithmetic protection/transport, alternatives, indexes, write units and real matching dispatch may dominate the saved row products. No latency, energy, area, accessible OD-ECC budget or winning G is established. The withdrawn G4 low-cost recommendation is not revived.

## 10. What evidence is still missing

The most decision-relevant gap is a concrete **native eligibility and fault-footprint account**, rather than another unqualified zero-SDC assertion:

1. Show that the raw auditor sees the same physical W/R image as PIM, at the full stored bit width, with consistent captures and no hidden restoring path between the relevant use and its audit.
2. Identify the complete P/Q equation, locator, candidate validation and readback decision paths. Establish why an in-scope lane/accumulator fault cannot supply its own repair warrant as in §3. Naming a path independent is not implementation evidence.
3. Demonstrate actual operand drain and post-repair capture freshness, including resident operands and derived cache state (§4), and the physical dependency/write-neighbor closure.
4. Establish matching replacement/replay kernels at actual dispatch granularity. Retained raw outputs, all E inputs, bounded budget and final no-write audit must survive the real execution schedule.
5. Keep numerical FP representation/T/quality evidence separate and deferred. Neither the exact integer code nor a clean raw scan supplies those results.

BEER establishes that on-die ECC can alter externally observed errors and hide raw error information; it does not establish the required PIEC audit path. Using a corrected host view as interchangeable with raw PIM operands therefore needs evidence, not inference from a successful host read. [Primary paper, introduction and §2](https://arxiv.org/pdf/2009.07985). No LPDDR6 behavior, retention cadence or rate is inferred from that paper.

These are bounded challenges to the existing proposal, not adoption of new fault families, an additional mandatory snapshot, another threshold, a new campaign or an execution approval. If the stated premises hold, the ordered historical certificate and selective row replacement remain viable analytical candidates. If they cannot be established, the theorem cannot authorize that implementation's publication or writes.

## 11. Source and execution ledger

Required context, every current 00_core file, CURRENT and tonight's Explore were read. The group-priority note was the first linked research handoff read. Other repository content was restricted to CURRENT-named scope/threshold/workflow/queue and its expressly delegated completed analyses/provenance. The queue's new EXP-20261017-01 section was read in full; its older prefix is byte-identical to the previously reviewed queue. Links from that section into unlinked prior-night reports were not followed. No unrelated meeting, repository-wide source/tree scan or run shard was read.

Three independent reviews examined temporal proof, arithmetic/shared paths, and evidence/cost limits. The new executions were the 17,280 isolated exact one-column checks, the two scalar stuck-accumulator witnesses, a small synthetic ordered-timing sanity check, seven cost rows and the two FP32 reduction expressions. The synthetic timing check was a logical ordering sanity check only; it supplies no campaign or physical coverage denominator. No existing experiment program was executed.

Exact input blobs at the read snapshot:

| Input path | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](../../10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [10_workspace/active/2026-10-10_fault_model_cell_scope.md](../../10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](../../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `49065a2a9cb93e3b355e48064f390c9760fc1d02` |
| [10_workspace/nightly/2026-10-18_01_explore_ordered_audit_selective_repair.md](../../10_workspace/nightly/2026-10-18_01_explore_ordered_audit_selective_repair.md) | `39888e2b47a736ae21105e2a7c4091f59c7503dc` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](../../30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |

Main is rechecked before publication; the resulting commit and exact main readback are verified by the task's write receipt. No future commit ID is invented inside this precommit report.
