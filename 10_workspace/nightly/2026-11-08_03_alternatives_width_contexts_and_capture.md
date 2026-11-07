# Alternative Search — width contexts and capture transport

- Date: **2026-11-08, Asia/Seoul**; heartbeat 2026-11-07T20:04:44.674Z.
- Read snapshot: main **eb2cc577084c226d6344338faad1ab9684274416**.
- Status: **ANALYSIS COMPLETE / CONDITIONAL COMPETITOR FOUND**: independent width-class execution contexts with the existing full-tuple checkpoint join. It changes control/resource use while preserving the numerical design under explicit equivalence conditions. No native speedup or faulted-cost winner is measured.
- Scope: scoped documents, published counter extraction, primary architecture/protocol sources and bounded exact controls. No new MC, inference, native run/build, synthesis, server/live-state query, process or scheduler change.
- Authority: this heartbeat explicitly requests this report on main; D35 authorizes no unrelated writes. All alternatives remain PROPOSED.

## 1. Start with the current g/L decision and completed evidence

Keep 4096² signed INT8, DEC g4/t2/r4, healthy exact R=KW preparation, full products/all tree reduction in PuD, separate healthy corrector, T=0, no retry, original whole raw DATA+CHECK on DUE/fit rejection and atomic commit before parent consumption. The confirmed family L4/L8/L12 and approved L1/L2 comparison remain intact. [Baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md).

Tonight's [Explore](2026-11-08_01_explore_faulted_reliability_cost_bridge.md) and [Stress](2026-11-08_02_stress_healthy_to_faulted_cost_transfer.md) establish the right boundaries: seven completed full-size cases are healthy, and healthy timing does not identify faulted queue, feedback or quality costs.

| L | Checks/GEMV | Quality evidence in the current publications | Healthy native-model timing |
|---:|---:|---|---|
|1|8,387,584|Ten fixed real pairs: pooled raw 1%99.280%, with stated weighting/sampling limits|Not measured|
|2|4,193,280|Same target: pooled raw1%96.545%|Not measured|
|4|2,096,128|Completed actual-input MC, separate from native fixture|M0 260.219s; M1 627.538s; CHECK694.017s|
|8|1,047,552|Same separate quality/cost scope|M0 258.300s; M1 622.021s; CHECK656.034s|
|12|699,392|Separate DAG/tail/faulted-width qualification|Incomplete snapshot|

Times are ROI simTicks/10^12, not host wall time. L4 P0_FULL also completed, but with no injected errors/alarms/corrections/feedback. L8 P0 and L12 remained incomplete at the published observation; no later status was queried. M0 uses all 16MATs for 32DATA outputs, while protected modes use8DATA+8CHECK MATs for 16DATA outputs. Do not combine L1 quality and L8 time into an unevaluated configuration.

### Targeted existing-record lookup

**Reason for the exception to direct CURRENT links:** Stress identifies the missing cost/ownership bridge, and the new publication names completed counter records. Read its completed-case/comparison CSVs and the three completed L4 M0/M1/CHECK ROI JSONs, plus CHECK's result/contract. This bounds the search with actual counters rather than inferring a bottleneck from mode names. No raw operands, ongoing-case statistics or recursive source tree were opened.

**PUBLISHED COUNTERS / newly extracted:**

| L4 counter | M0 | M1 matched protected compute | CHECK_ONLY |
|---|---:|---:|---:|
|simInsts|3,870,899,721|8,458,400,019|9,318,070,804|
|DRAM bytesRead::cpu.inst|37,937,484,424|83,471,836,016|91,675,833,648|
|nrMaj3|35,401,472|232,204,032|232,204,032|
|nrRowClones|176,554,624|1,157,771,264|1,157,771,264|
|LC commands|264,064|1,584,384|1,584,384|
|GB commands|16,384|32,768|32,768|
|Source staging bytes|33,554,432|72,876,032|72,876,032|
|Checkpoint capture bursts|0|0|222,133,248|
|Captured offers|0|0|2,096,128|

[Completed cases](../../30_experiments/publication/2026-11-07_gem5_completed_cases/completed_cases.csv), [published evidence manifest](../../30_experiments/publication/2026-11-07_gem5_completed_cases/EVIDENCE/EXPORT_MANIFEST.json).

The selected four JSON byte hashes match the export manifest; ROI ticks match the completed table. This is a scoped record consistency check, not a fresh gold/array validation.

**INFERENCE.** M1→CHECK retains these arithmetic/movement command counters while adding 859,670,785 guest instructions and substantial capture traffic. The normalized capture count is 105.9731bursts/checkpoint; it is not a byte count or a hardware-II measurement. The counters motivate submission/transport investigation, but do not assign the 66.479s difference to one component.

M0→M1 changes layout, widths, command counts and staging together. At L8, 91.448% of CHECK−M0 lies in that accounting difference. It is not 91.448% removable arithmetic time. Likewise, instruction-read traffic is part of this configured simulation, not proof that deleting a fraction of it yields the same fractional speedup. nrMaj3 is a reported command counter, not the MC count of active-bitline fault opportunities.

CHECK's saved result additionally reports 32,512 checkpoint batches, peak offered wave 256, Q-ring peak2, and no alarms. Peak 2 does not imply two colocated tuples, two sufficient buffer entries, or a faulted arrival envelope.

## 2. Alternative A: three width contexts, one original checkpoint join

**PROPOSED.** Retain the current contiguous MAT assignment:

| Context | MAT range | Original source/kernel width |
|---|---|---|
|DATA|0–7|signed8×8 products and corresponding growing ADDs|
|CHECK0|8–9|signed10×8 and its growing ADDs|
|CHECK1–3|10–15|signed11×8 and their growing ADDs|

Submit independent µProgram contexts for these disjoint ranges, arbitrate shared resources and join their complete raw outputs at the **same original checkpoint cohort**. Keep all upper/root checks. Do not pad 10-bit kernels to 11bits to merge classes; that changes primitive work and potentially its fault law.

**LITERATURE FACT.** MIMDRAM describes a MAT scoreboard and multiple µProgram engines, each holding its own context. It permits contiguous MAT ranges, preserves each program's ACT/PRE order and limits concurrency by available engines and command timing. Its example/evaluation uses eight engines. This supports an architecture comparator, not proof that the current gem5/VSC path implements three concurrent contexts. Its area/performance results are not imported. [MIMDRAM, §4.2/Fig.7](https://ghose.cs.illinois.edu/papers/24hpca_mimdram.pdf).

The three current ranges satisfy the paper's contiguity form, but physical support, context count, C/A arbitration and completion interfaces still require qualification.

### Precise numerical preservation conditions

Use the literal protected CHECK/P0 program as the equivalence reference, not M0 or M1. Require:

1. Identical per-role primitive functions, source bits, ACT/PRE/MAJ/COPY/NOT order, addresses, active-bitline masks, signed widths and materialization.
2. Private carry/scratch state, or frozen shared read-only state. Shared GB-MOV/global-I/O temporary state must be serialized or privately owned.
3. Fault identities tied to semantic node/role/primitive/bitline, rather than the next global RNG draw after interleaving changes.
4. All three width contexts complete for matching group/term interval/epoch before capture advertises a complete tuple. DATA-only completion is private producer state.
5. The unchanged exact corrector publishes PASS, corrected or whole-raw-DUE under the same fit/ACK rules; parents use the same committed versions. Keep the original shared-MAT cohort barrier unless finer physical independence is separately proved.

Then per-role induction preserves raw tuples, and deterministic correction/parent induction preserves final DATA, **including existing miscorrections and DUE outcomes**. Waiting adds no faults in the current MAJ-only model. This conditional theorem does not resolve the old-MC/native lowering mismatch or establish a physical probability law.

A bounded commutation check used three two-step MAJ-bit programs: 90 legal order-preserving interleavings×64 semantic fault masks = 5760 comparisons, all with identical raw results. Assigning the same mask by global execution position instead can change a pathwise result. This is a small semantic-ID control, not native qualification or a claim about the resulting IID distributions.

### What can improve, and what remains charged

Scheduling alone leaves protected-program primitive, LC/GB, checkpoint and capture counts unchanged. It does not inherently remove CPU interpreter loops or 91.676GB of recorded instruction-read traffic. Savings require legal wait overlap or an explicitly implemented controller sequencer/bulk submission; extra context, issue/scoreboard, join and buffering costs are real.

For a genuinely serial producer stage with isolated durations T8,T10,T11, serial demand is their sum. A coissued implementation still needs at least

~~~
max(T8,T10,T11, shared_C/A_demand, CPU_issue_demand, shared_IO_demand)
~~~

plus applicable context/join costs. Aggregate ROI numbers do not identify those terms.

**Dimensionless discriminator:** three independent contexts each issue three ordered operations through one issue slot. If dependency latency is one slot, serial and coissue both require nine slots; arbitration can only add work. If each operation has a three-slot role-local dependency/completion latency while other contexts may use the shared issue slot, serial takes 27slots while round-robin issues at 0..8 and finishes at 11. A three-slot whole-bank/port occupancy would forbid that overlap. The potential 16-slot gap must exceed added costs. These are abstract service controls, not scaled gem5 cycles or a native speed prediction.

| Required axis | Width contexts versus current serialized width issue |
|---|---|
|Fault coverage|Same DEC envelope only under the literal semantic/state conditions|
|Miscorrection/SDC|Existing aliases remain; incorrect joins or ownership introduce additional failures|
|Retry|None; unchanged whole-raw-DUE behavior|
|Precision/threshold|Same signed field formats and T=0; no narrowing/padding shortcut|
|Storage/compute|Same MAT16, packed W/R 37.5MiB, arithmetic/capture work; extra contexts, scoreboard and join state|
|Complexity|Shared timing/resource arbitration and explicit complete-cohort readiness; current support/performance OPEN|

**Disposition:** a genuinely competitive conditional implementation alternative because it attacks documented width serialization without sacrificing correction strength or changing g/L. It does not recover M0's 32DATA-output layout automatically, eliminate CHECK work, or establish a new joint99%-cost result.

## 3. Alternative B: coalesce capture, retain per-tuple identities and ACKs

**PROPOSED secondary comparator.** Bundle eligible complete raw tuples or common immutable burst reads when the address/version ledger proves compatibility. Retain every logical checkpoint and decoder operation. This can reduce repeated descriptor/transaction setup or repeated reads; it cannot be assumed from Qpeak 2 or MAT16 alone.

For C logical checkpoints and N_b eligible packets, a sensitivity expression is

~~~
potential setup saving
 = (C-N_b)*transaction_setup
   - extra packing/copy/padding
   - added waiting.
~~~

Address overlap, burst boundaries, version stability and per-member readiness determine N_b. Neither CHECK−M1 divided by C nor ideal normalII provides transaction_setup. A lower byte count or fewer descriptors is not by itself a latency ratio.

Credit and lifetime rules are essential:

- A bundle of b logical requests consumes b Q16 credits if held there. Q16 must not silently become sixteen multi-tuple packets.
- Common40 carries 320payload bits per tuple; a two-tuple packet has 80payload bytes. Sixteen tuple slots represent 640payload bytes before tags, packing buffers and any burst cache. Count outside capture buffers separately.
- Keep node/group/term/epoch/version/field offsets distinct. Transport completion means captured bytes are ready, not numeric acceptance or completed correction.
- Retain per-member completion; one alarm must not create an accidental packet-wide retirement barrier.
- Preserve original raw DATA+CHECK for DUE. Recycle payload only after the ACK contract and any later consumer reference are safe; a parent retaining a pointer can require a longer lifetime than ring retirement.
- Tail/partial packets and completion draining must progress while admission is blocked. Never wait for a seventeenth request or a full packet before servicing the head.

A stale complete codeword is still dangerous: reusing a child buffer for E_K(11) before a parent captures the acknowledged E_K(10), then adding E_K(20), yields valid E_K(31) instead of E_K(30). Zero syndrome does not check lifetime identity. This is a negative protocol control, not a new random feedback fault or an observed defect.

| Required axis | Coalesced capture |
|---|---|
|Fault coverage|Unchanged only with lossless capture and identical producer/consumer versions|
|Miscorrection/SDC|Existing arithmetic failures preserved; stale or mixed-member data can add valid-wrong failures|
|Retry|No retry; no dropped/raw-substituted contribution beyond the baseline rule|
|Precision/threshold|All original signed bits and T=0; explicit padding/offsets|
|Storage/compute|Potentially fewer eligible setup transactions; finite packing/cache/tag storage and full payload cost|
|Complexity|Member demultiplexing, per-tuple credit/ACK and version-aware reuse; eligibility unmeasured|

**STANDARD/IMPLEMENTATION FACTS.** Arm AXI permits some bufferable-write responses before final-destination visibility. A transport response therefore cannot universally stand for PIEC's required visible full-tuple commit. [Arm IHI0022H, §A4.4](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/IHI0022H_amba_axi_protocol_spec.pdf?hash=6325311012DDADF238C35A6C0FD734E520754F82&la=en&revision=71bd7c57-2ed7-487b-bc3e-68c4ab56fa5f). Linux's coherent-DMA guide also requires descriptor ordering before publishing VALID. [Linux DMA guide](https://www.kernel.org/doc/html/latest/core-api/dma-api-howto.html). These are protocol precedents, not evidence that this gem5 link uses AXI/DMA.

The [current correction contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md) already demands address-level burst accounting and full-tuple ownership. It also warns that MAT-wide CHECK operations couple groups. Do not replace the cohort barrier with arbitrary per-parent issue merely because logical parents differ.

## 4. Screened mapping alternative: role-phased full-MAT use

A more radical layout processes eight groups' DATA32 using 16DATA MATs, preserves the raw states, then repurposes the 16MATs for CHECK32. For eight groups, baseline width-class allocations are 2×(8,2,6) MATs; phased allocations are(16,4,12). Each MAT packs four streams for one 128-term half, and each field has two halves. Thus the eight groups' 32/8/24 scalar fields correspond to 16/4/12 active-MAT phases. Let u_w mean one MAT's 128-term halfstage work, not elapsed broadcast latency. Both organizations have the same active MAT-work

~~~
16*u8 + 4*u10 + 12*u11.
~~~

If width-broadcast launch cost were independent of occupied MAT count, launch streams could change six→three. Bandwidth/issue scaling can remove that gain. The two mode timings do not identify which regime applies.

At common40, holding32DATA words needs 160bytes and assembling eight complete tuples needs 320bytes **per matching node position**, not for an entire frontier. Multiply by the simultaneous positions and add source/carry/scratch, staging/reload, tags and queues. MATs formerly DATA-only may also need wider CHECK scratch allocations.

Role phasing must occur inside each original checkpoint frontier. A whole-GEMV DATA pass followed by a whole-GEMV CHECK pass bypasses intermediate correction feedback and changes the numerical graph. Parent consumption still waits for all matching checks and ACKs; raw-DUE/precision/SDC limits remain.

**Disposition:** not selected. Its resource reuse is a real trade-off, but extra live state/moves and the strict frontier obligation make it less immediately supported than disjoint width contexts. No reduced primitive count or runtime benefit is established.

## 5. A different validation formulation: functional execution once, causal service replay

**PROPOSED method, not executed here.** Separate expensive realized arithmetic from resource-policy exploration. A record must retain semantic nodes/fault identities, actual raw/committed tuples, widths and decoder work, including miscorrections/raw DUE. Keep original failures; never schedule using gold.

Recompute timing from dependencies, finite credits, MAT/cohort availability, ports, feedback and last-consumer capture. Do not replay original timestamps or add mean alarm time to a healthy completion. At g4 DEC, actual support attempts/patch work matter; an alarm total alone cannot fill service paths.

**PRIMARY PRECEDENT.** gem5 TraceCPU records RAW/order dependencies and delay after the last dependency, rather than only fixed issue timestamps. That supports the methodology, not PuM accuracy, speedups or a native replacement claim. [Official TraceCPU documentation](https://www.gem5.org/documentation/general_docs/cpu_models/TraceCPU).

Pathwise quality can compose under the unchanged functions/faults/state theorem in §2, while timing remains a declared MODEL until its resource paths are qualified. Healthy observations cannot bound unmeasured repair/ACK paths. Preserve dependency references across bounded trace windows; chunking must not drop live children or insert artificial global barriers.

A fork/join control illustrates the granularity requirement: children A/B usable at 40/2 and unrelated C/D at 3/4 allow the second logical parent at 4. But if one native MAT-wide command cohort couples both parents, that cohort remains blocked until 40. Logical readiness does not supply a column-mask implementation.

This method changes neither fault coverage, SDC, retry nor T=0. It adds event/state I/O and live-window storage while potentially reusing one functional realization across several timing configurations. Current aggregate roots/counters do not provide missing node-level records. A new full faulted-native campaign is not universally necessary, but a valid semantic/resource bridge still is.

## 6. Decision and one smallest next task

Retain the user’s g4/L4,L8,L12 family and approved L1/L2 comparison. Keep **width-class contexts with the original full-tuple cohort join** as the leading conditional alternative. Capture coalescing is gated by address eligibility. Role-phased reuse is screened out pending a favorable lifetime/cost ledger. No alternate code, lower precision, retry, queue expansion or extra alarm engine is adopted.

The targeted reads here complete the aggregate part of Explore/Stress's proposed L4 differential ledger. The next smallest task is **one read-only command/address/dependency projection of the existing completed L4 protected case**. Classify width-local work versus shared C/A/IO/GB/capture work; identify immutable eligible burst runs and live payload versions. Bind source/input/ROI/graph identities and preserve the current counters.

A measurable independent-wait interval or repeated eligible capture setup would favor the proposed alternatives. A saturated common issuer, zero eligible runs, or larger context/staging cost would reject them without a new quality campaign. If saved records lack the necessary boundaries/addresses, report UNIDENTIFIABLE rather than reconstruct stage times from aggregate counters. This proposal is not a request to inspect the active L8 process, rerun the simulator or alter its source.

## 7. Read and verification receipt

Mandatory context/core/workflow were freshly fetched and byte-matched to prior complete reads. CURRENT's Nov7 completion notice was read with unchanged history retained. Both tonight's reports were read fully. Direct CURRENT-linked reads: latest gem5 publication, native README/VSC, baseline, focus handoff, MAT16 mapping and prior local-results publication.

Targeted exceptions were limited to the completed-case/comparison CSVs, export metadata, L4 M0/M1/CHECK ROI records, CHECK result and correction contract. New Stress evidence about healthy/faulted cost and lifetime supplied the reason. Metadata selected completed cases only; no raw operand arrays, active-case statistics, source-tree scan, PIM subtree or server/process query followed.

| Source | Blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|db4a6eba5f0d7f9b8c0159590fc1024a5cc58651|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|Tonight Explore|de7ce198aad9a4968dabfb15ef683ed0f7b3b12b|
|Tonight Stress|6d7a4d11cf2aacdbc40920d2d18fc0aa27acff54|
|Latest gem5 publication|2f168c949b46b396c03614f4faae6733c2b75676|
|Native README|2cd9b515307213bda58c912bf54eebee9702a58a|
|Native VSC task|b31dfa8aa60b68780d844238c91e789adb21aa08|
|Confirmed baseline|eec82d958a24e8657cc14808471ab1b536754822|
|Group/checkpoint focus|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|MAT16 mapping|a822135d56d0e429f970716e6c6e8012591fa18c|
|Prior local publication|bb980978aa9273a76bd68ab1fae0ac600f588e16|
|Targeted completed cases|18c978afac3c1fff7def2d6df6af8e2ec69e2abf|
|Targeted comparisons|04dd738f4f3ef0de3eb9de5a028d61079bb1e59c|
|Targeted export manifest|fc321e7d653e58c0668b635ea6060db098c25d86|
|Targeted correction contract|86cc5f30b64844bab7e92cd026f540b6509b0864|
|L4 M0 ROI JSON|b0e25985805b17521fec3ed9cc0289e71f23ce49|
|L4 M1 ROI JSON|64f72d37e8ff5b360984fc6c8232a366ac72162a|
|L4 CHECK ROI JSON|3b429c16b96615c09c74aa153b0247b74fcbcd31|
|L4 CHECK result|d2159f73b653d7e55cfb2127e97aa67f60379c11|

New deterministic work: selected counter/ROI deltas, four JSON byte-SHA matches, role-allocation/payload arithmetic, 90×64 exhaustive commutation controls and abstract service/join/credit checks. Independent reviewers checked shared-state, cohort, ACK and pathwise-equivalence limits. These are not new fault samples, native timing experiments or a re-audit of original arrays.

Only this dated Alternative Search report is added to main. RESEARCH_CONTEXT, core, CURRENT, implementations, completed evidence, running jobs, queues, canonical statuses and scheduler remain unchanged.
