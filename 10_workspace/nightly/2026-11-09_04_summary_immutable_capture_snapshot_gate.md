# Synthesis — preserve the intended snapshot, then price capture reuse

Date: 2026-11-09 KST. Trigger: 2026-11-08T21:32:40.968Z.
Repository: SeomgimJeong/PIMABFT_GPT, main.
Input HEAD: e1925b2cce0455b7ef5cb4da84d33539738668dc.
Status: synthesis plus one PROPOSED follow-up; no design promotion.

The night supports immutable small-cohort fanout as the first capture-reuse comparator, with disciplined retained reuse as its conditional competitor. The completed L4 audit found 83 repeated symbolic reads in the first two tuples, but no particular repeat is yet certified as a safe physical hit. The next decision is whether all intended source bits and writers can be covered by a finite snapshot/progress contract, not whether a local 41.1% read reduction means a 41.1% GEMV speedup.

The numerical-preservation theorem survives Stress when its complete premises hold. Freshness and progress remain separate obligations. A correct reuse path also preserves the baseline's out-of-radius wrong corrections; it does not improve DEC reliability by itself.

**One next task:** [EXP-20261109-01](../../30_experiments/QUEUE.md#exp-20261109-01--l4-snapshotwriter-ledger-and-bounded-capture-progress-audit), HIGH, PROPOSED. It annotates the saved L4 prefix with writer/version/mask witnesses and compares small closed protocol models. EXP-20261108-01 remains completed PASS_SCOPED_PROJECTION. The new ID identifies a separately reviewable follow-up rather than resetting that completed job or repeating its aggregate extraction.

## 1. Active g/L decision output

The D31 family remains M=N4096, signed INT8, DEC t2/r4/g4, L4/L8/L12; separately approved L1/L2 comparisons remain in their own execution namespaces. Full products and all tree reduction occur in PuD. Healthy exact host R=KW preparation, exact T0 separate corrector, no numerical retry, whole original raw DATA+CHECK on DUE/unmaterializable correction, full visible feedback and original cohort barriers remain fixed.

The [latest completed publication](../../30_experiments/publication/2026-11-08_gem5_completed_update/README.md) supplies this table. Times are published rounded simulated ROI seconds, not server wall time, physical hardware time, or exact ticks freshly extracted tonight.

| M,N; t,g,L | Logical checks/GEMV | Healthy M0 | Healthy M1 | Healthy CHECK | Healthy P0 | Reliability/cost interpretation |
|---|---:|---:|---:|---:|---:|---|
|4096²;2,4,1|8,387,584|263.878192001|640.615204472|rerun incomplete|rerun incomplete|No CHECK/P0 latency estimate filled in; L4 reuse ratio not transferred.|
|4096²;2,4,2|4,193,280|263.144316508|633.953763155|rerun incomplete|rerun incomplete|Batch256 descriptors are distinct from Q16 tuple credits.|
|4096²;2,4,4|2,096,128|260.218706472|627.538151793|694.016676526|692.752501776|Saved local two-tuple opportunity, not qualified physical reuse.|
|4096²;2,4,8|1,047,552|258.300042731|622.020583774|656.033905760|654.773225708|Lower observed healthy time than L4 does not establish better fault quality.|
|4096²;2,4,12|699,392|258.605528154|622.981441104|646.443980471|incomplete|Separate120/240 mapping/DAG and widths; no L4 cache qualification transferred.|

These are 15 completed HEALTHY_P0 cases with zero injection/alarm/CORRECTED/DUE. Native quality checks/gold/ROI/DRAIN PASS are attributed to the publication. Small correction controls are separate evidence. No cache/fanout implementation was measured. At the saved handoff, original L12P0 and four quiet L1/L2 CHECK/P0 processes remained active; no live query was made tonight.

M0 retains the same total16MAT budget and32DATA outputs/bundle; protected modes use8DATA+8CHECK MATs for16outputs/bundle. Literal DATA8/CHECK10/CHECK11 classes are submitted sequentially. M1→CHECK differences are66.478525/34.013322/23.462539s for L4/8/12; M0→M1 already combines arithmetic/layout/movement/submission costs. Neither difference isolates a component's independent service time. R preparation remains outside ROI; staging/packing, arithmetic/reduction, LC/GB, checking/waits, output read and drain are inside. Ideal MAT selection, serial DDR LC/GB and500MHz/Q16/capture-feedback controller MODEL limits remain.

**Selection rule:** among configurations supporting the stated final raw-L2 quality target under the same workload/fault semantics and statistical target, compare added GEMV latency, actual repairs and full storage/circuit/software cost. There is no new g/L winner tonight. Existing real-OPT logical fault MC and synthetic F0 timing are different populations; no hybrid99%-quality/native-cost claim is constructed. A valid semantic/workload/resource bridge may eventually compose matching mean quality/cost evidence without requiring a universal new full faulted-native MC. Model PPL/task accuracy remains separate.

## 2. What changed since the last synthesis

[EXP-20261108-01 results](../../30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md) are now PASS_SCOPED_PROJECTION. The approved final audit is audit_20261108T085456_717951Z. It reports:

| Completed evidence | Scope and limit |
|---|---|
|787commands,14ordered AP/AAP templates,508checkpoints,7waves|Static first16outputs×first256terms; not reconstructed dynamic timing. 508=4×(64+63).|
|779pinned output-write checks,0conflicts|Scoped consistency; not all physical aliases or every writer.|
|5,760semantic-mask interleaving controls|90orders×64masks in a tiny model; not native cache certification.|
|First two tuples:202charged64B reads,119unique symbolic bursts|83unversioned repeats; physical identity, write versions and actual hit/miss behavior remain unqualified.|
|20output SHA checks and independent artifact validation PASS|Reported by the completed audit; not rerun as a fresh full artifact/source audit tonight.|
|Actual stage timing, physical address, implementation price/speedup|PARTIAL/UNIDENTIFIABLE, not a negative speedup result.|

The [execution publication](../../30_experiments/publication/2026-11-08_execution_update/README.md) supersedes older snapshots. The approved cleanup deleted closed detailed logs, while numerical/ROI/lifecycle/source records were preserved and historical logging-before source copies were bound by exact SHA. Hashes, head/tail samples and file sizes do not reconstruct deleted address/time streams. Compact geometry evidence is not a complete command/version trace. This report does not search external archives.

The distinct EXP-20261108-02_pim_secded_retry has6,000/6,000raw chunks reported, but final summary/parity/independent-postrun completion is still unconfirmed in the saved handoff. Its48,000first draws,2,016,000paired replay outcomes and1,008aggregate rows are different denominators. Its one-retry PIM policy is not imported into PuD, and an identically numbered local gem5 continuation remains distinguished by full slug/run path. No active process, data, sample, scheduler or source was changed.

## 3. What survived Explore, Stress and Alternatives

[Explore](2026-11-09_01_explore_versioned_capture_reuse_contract.md) states a sufficient snapshot contract; [Stress](2026-11-09_02_stress_versioned_capture_reliability.md) preserves that theorem while finding a weaker progress claim insufficient; [Alternatives](2026-11-09_03_alternatives_immutable_fanout_and_phase_gate.md) supplies the lower-retained-state comparator and concrete acquisition policies. Their source-backed findings agree.

The intended fault proxy remains homogeneous IID p1.7e-6 at each active-bitline logical MAJ3 output in DATA/CHECK products/adds/upper merges. A destructive flipped result is restored consistently in3cells until overwrite. W/x/R storage, MOV/COPY/NOT/INIT, capture/cache/control/metadata and external corrector/feedback are healthy and costed. Waiting alone adds no faults. This is not calibrated native BER, a persistent lane model or a time-based/cache-upset channel.

Under the same literal semantic arithmetic/fault graph, inputs, signed widths and masks, couple the same fault to each semantic site. If every capture supplies the exact baseline intended bits, deterministic decoder/fit/raw-DUE decisions match. If feedback preserves the whole tuple and neighbors, actually commits before parents, and source/carry/scratch lifetimes remain correct, DAG induction gives identical committed states and root output for every coupled fault assignment. Integrating over the same law preserves quality/DUE/miscorrection distributions too.

This theorem preserves wrong accepted results as well as correct results. It requires completion to make an output comparison and does not prove progress, physical coherence or speed. Equal MAJ counts or equal clean roots alone still do not establish fault equivalence. Global RNG consumption order is not a semantic fault-ID binding; pathwise and marginal-law equivalence must be named separately.

A source line's identity must include physical/object mapping and allocation incarnation plus content/repair revision; a consumer descriptor separately identifies node/group/global interval/epoch, expected source versions, required masks, request and credit generations. Per-line validity is weaker than one intended DATA+CHECK tuple snapshot. Validity publication must follow actual payload completion, and hit validation must remain protected through copying. Delayed responses must not target recycled slots.

Full feedback/coherence ACK, fresh neighbor-preserving RMW, carry/scratch ownership, source lease and capture-only read pin have different lifetimes. A short pin may end when an immutable payload is sealed; its allocation/version ownership lease can remain through feedback/last consumption and must permit the owning feedback. Neither a cache tag nor checksum alone proves these properties.

## 4. Falsified interpretations and exact boundary controls

These are conditional mathematical/protocol controls, not observed native bugs or measured rates.

| Interpretation | Verdict |
|---|---|
|Same symbolic address implies a safe hit|False without identity/version/required-bit/lifetime and writer coverage. No particular repeat is physically certified; this does not mean actual safe repeats are zero.|
|A zero syndrome proves current intended content|False for a stale valid tuple and for an out-of-radius wrong correction.|
|Fresh capture plus CHECK-only damage keeps DATA safe|False outside the t2 correction radius; exact example below.|
|Credit-before-pin and feedback escape capacity imply full progress|False when cross-line acquisition or hidden queue/capacity dependencies form a cycle.|
|Consistent per-line reads imply a consistent tuple|False if DATA/CHECK belong to different intended epochs/revisions.|
|119unique symbolic keys imply119actual misses or minimum119-line cache|False; versions/order/alias/eviction/warm state change that interpretation.|
|83/202read savings imply the same runtime/energy reduction|Unsupported: setup, scatter, ports, gate waits, lost overlap and metadata are unpriced.|
|Retried PIM outcomes or raw chunk completion qualify PuD reuse|False scope transfer; separate approval/model/population and unfinished audit.|

### Exact integer DEC boundary

K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4], DATA4thenCHECK4. Tonight's independent BigInt calculation confirmed all70four-column minors nonzero, absolute values1…26, and enumerated8single+28double supports with all4equations/integer divisibility.

Let z=(1,0,0,0;1,1,3,2), Hz=0.

- Whole stale0 for intendedz passes H0 while DATA relativeL2 error is100%.
- Mixed oldz/current2z gives u=(1,0,0,0;1,1,6,4), Hu=(0,0,-3,-2). The unique radius-two candidate edits CHECK2/3 by3/2; u−e=z,50%DATA error relative to intended2z.
- Fresh r=(1,0,0,0;3,3,3,6) arises from XOR2inCHECK0/1 and XOR4inCHECK3. Raw DATA error is0%. Hr=(-2,-2,0,-4), with unique candidate eDATA0=-2,eCHECK2=-6. Committing r−e=(3,0,0,0;3,3,9,6)=E(3) gives zero syndrome and200%DATA error. All values fit signed5bit.

The last control is three corrupted CHECK symbols, outside t2. It is not a contradiction of DEC's two-symbol guarantee. Exact propagation through zero siblings preserves the wrong codeword; a DUE-triggered retry would not fire because the outcome is CORRECTED. Native MAJ-site reachability and probability are unproved: three raw bit flips are not automatically three MAJ events or one physical lane failure. A faithful capture alternative must reproduce this same bad decoder result on this input; suppressing it changes the decoder policy.

Radius-one/detect-only handling would relinquish some two-symbol correction, and another checksum/code would cost additional resources. Neither is a free fix or selected proposal. Rechecking a valid codeword cannot identify the gold value. Physical metadata upset and shared-x corruption remain out-of-scope boundary notes, not additions to the present MAJ-only target.

### Exact progress boundary

Tonight independently reproduced the closed two-actor model: C obtains R(A)thenR(B), W obtains X(B)thenX(A); each holds acquired locks until its transaction completes, with phases0/1/2/3. Both already own queue capacity.

| Policy in this tiny model | States | Transitions | Completing maximal traces | Terminal-blocked traces |
|---|---:|---:|---:|---:|
|Opposite orders|13|14|2|2|
|Both A-before-B|12|12|2|0|
|Atomic full-transaction gate0→2→3|8|8|2|0|

C holding A and W holding B creates the cycle. Two credits out of Q16 suffice. Trace counts have no scheduler probability, so2/4is not a50%deadlock rate. Ordered acquisition/gating removes only this declared cycle; it does not certify full-system progress.

A capture gate must include all conflicting AP/ADD/staging/reuse/feedback/neighbor writers. It must drain already-granted writers before capture without withholding their ports or return capacity. No actor can hold a needed lock and then wait for gate admission. Reserve payload/credits before pins; release capture protection before decoder/ACK waits; retain the distinct node lease. Fair admission, bounded transaction/service and a closed queue/port/lease wait graph remain explicit assumptions.

Additional checks confirmed2bit even-counter ABA0→2→0 and stale RMW0x02versus correct0x12. These are protocol guards, not new random fault models.

## 5. At most two competitive directions

Ranked for the next investigation, not by measured performance:

| Rank | Direction | Competitive advantage | Trade-off and decisive uncertainty |
|---|---|---|---|
|1|Immutable one/two-tuple streaming fanout with a short all-writer phase gate|Avoids long-lived retained cache data/coherence; one burst can scatter directly into immutable payloads. A concrete gate can eliminate the modeled cross-line cycle.|Cold windows, writer drain/serialization and scatter may erase benefit. Requires complete writer/alias coverage, fair gate, reserved returns, generation/lease/payload publication and fresh feedback RMW.|
|2|Retained versioned reuse with ordered or atomic whole-footprint admission|Can preserve useful overlap and cross-window hits that streaming abandons.|Retains mapping/version/invalidation/replacement/port costs; needs actual physical footprint, strongest-mode ordering/no upgrades or fair complete-footprint grants plus full queue closure.|

The first is the simplest comparator to qualify. No production implementation is selected. Width contexts remain a prior conditional idea, with engine/C/A/bank/IO costs still open; the completed audit supplies no new measured overlap result to rank them ahead tonight. Role-phased full-MAT reuse, new code/check count, threshold/FP, g/L changes, numeric retry and a larger Q are not adopted.

### Separate traffic and storage ledgers

| Quantity | Exact local calculation | Scope |
|---|---:|---|
|Reference source read work|202×64=12,928B|First two tuples only.|
|Ideal one-read-per-symbolic-key work|119×64=7,616B|Cold, injective identity, single qualified version, no eviction; not observed physical misses.|
|Potential avoided source work|83×64=5,312B,41.0891089%|Not whole-program latency or energy.|
|Two tuple payloads|2×8×40bits=80B|Two logical Q credits.|
|Streaming data, one outstanding read|64scratch+80payload=144B|Excludes metadata/ports/other staging.|
|Full-union retained data|7,616B|Sufficient illustrative allocation, not minimum residency.|
|Same two payloads+scratch+union|7,760B|Comparator with identical counted payload/scratch.|
|Full Q16 payload|640B|Separate occupancy baseline, not free cache space.|

Read amplification relative to80Bpayload is161.6→95.2under that ideal. The retained union alone is11.9×Q16payload. All202consumer assembly incidences still require correct scatter/packing. Addresses, offsets/masks, source versions, leases, descriptors/receipts, alignment/ECC, feedback staging, return queues and double buffering remain outside144B; metadata may dominate.

Under fixed injective identity/lifetime and version refinement,119≤Uv≤202, ideal bytes=64Uv and saved bytes=64(202−Uv). Actual finite-cache miss counts are different; physical alias/remapping can invalidate even the symbolic lower-bound interpretation. A smaller retained cache needs first-to-last-use live intervals under a stated order. Missing evidence is UNKNOWN, not a guessed Uv.

## 6. One highest-information next audit

The full Linux contract is [EXP-20261109-01](../../30_experiments/QUEUE.md#exp-20261109-01--l4-snapshotwriter-ledger-and-bounded-capture-progress-audit). It is PROPOSED; none of its future output is represented as executed tonight.

**Exact reference:** same4096²seed20261103synthetic fullrange signedINT8 fixture and completed audit's source/ELF/ROI bindings; DECg4,t2/r4,L4,Kabove,H=[K|-I4]; first16outputs×256terms,787commands/14templates/508checkpoints, with the first-two-tuple202read incidence as the reuse window. DATA8/CHECK10,11,11,11, products16/18,19,19,19 and actual growing raw/candidate/committed signed widths are unchanged; clean nominal root28/30,31,31,31. Common40bit fields, Q16,16MAT×1024rows×512cols, protected16/M032outputs per bundle,128terms/MAT/256tile remain. Healthy R prep, exactT0, no retry, original raw-DUE/fit/full feedback and all upper/root checks remain.

**Fault/trials:** zero new MC trials, zero new fault draws, no new RNG namespace. Native reference is F0. The existing MAJ-only p1.7e-6 destructive-three-cell-restoration/until-overwrite proxy is used only for conditional preservation reasoning; capture/control/storage remain healthy. Raw-bit/ABA/lock/RMW mutations are typed negative controls, not fault-rate observations.

**Minimal work:** annotate existing request masks, intended version/object/consumer generations, conservative relevant may-writes and completion/lease/ACK edges. Classify each repeat INVALID/UNKNOWN/SAFE-with-witness-and-scope; symbolic witnesses remain CONDITIONAL_SAFE, not certified physical hits. Missing deleted mapping/time records stay missing. Use frozen saved templates only, not a new producer or full-command expansion.

Then compare streaming gate versus ordered/atomic-footprint retained policies in the small exact model. Extend the declared two-actor lock panel with one-slot request/read-return and independent/pre-owned feedback capacity, b1/b2, already-granted/head-blocked/later writers, abstract1/2step decode/ACK delays, and total pre-admission Qoccupancy0/14/15/16. Keep legal external-capacity admission stalls distinct from internal cycles. Check single-member/tails, head feedback before member17, correct payload sealing, raw-DUE, delayed completion/generation reuse and fresh neighbor RMW. Preserve all-batch ACK before parents; descriptor1024/512→4/2batches at256forL1/2 does not enlarge Q16. All holders' dependencies and fairness/bounded-service assumptions must be explicit.

**Metrics:** qualified/conditional/unknown repeat counts and writer coverage, Uv bounds, peak ordered live set, complete storage/metadata/resource inventory, exact states/transitions/blocked and fair-recurrent cases, raw/committed/neighbor equivalence, missing physical/time/price fields. No fabricated capture setup or native timeline.

**Decision criteria:** exclude a protocol under the modeled panel if it publishes wrong snapshots/neighbors, releases ownership early or creates an internal lock/queue/capacity cycle. Prefer later streaming implementation only if all-writer qualification and closed bounded progress hold and priced state/control savings justify serialization/cold misses. Prefer retained reuse only if qualified hits/overlap can pay for its full coherence/footprint/fairness costs. With no timing/physical evidence, both remain unselected. PASS_SCOPED_CONTRACT can mean an honest useful contract with no winner; missing granularity is PARTIAL/UNKNOWN, integrity contradictions FAIL.

**Resources/output:** one CPU worker/thread, reserve one logical CPU, BLAS/OMP1, arbitrary-precision controls, noGPU. Existing audit/templates are small; seconds–minutes is informational, while state growth/I/O/RSS are recorded, not assumed. All wall/stage/tool caps=null, no fixed RAM/AS cap; output≤1GiB/free disk≥20GiBguards. No simulator/build/RTL/MC/native injection/instrumentation/live query/source change/automatic retry or scheduler.

Future output:
30_experiments/runs/EXP-20261109-01_capture_snapshot_progress/<unique-audit-id>/,
containing approval/config/source bindings, request-mask/writer/version ledger, repeat witnesses, missing-field coverage, A/Bresource/protocol specs, bounded state graphs/counterexamples, snapshot/DEC/neighbor controls, traffic/residency/metadata table, decision/scope report, resource receipt and reproducible compact scripts. Later publication requires its D35 approval scope.

## 7. Potential paper claims and figures

The current validated publication can support a scope-labelled healthy simulated g/L timing table, including incomplete cells and MODEL components. The completed static audit can support a local symbolic incidence/read-work figure if labelled first-two-tuple/conditional and not a physical hit or speedup measurement.

After the proposed contract audit is validated, a figure could compare immutable snapshot lifetime and full resource-dependency graphs against retained reuse, with explicit data versus metadata/storage counts and unresolved physical fields. A bounded model result must retain its actor/queue/fairness scope. A native speedup/area/energy claim still needs implementation and complete resource/cost evidence, while reliability equivalence requires actual snapshot/write/lifetime qualification.

The CHECK-only integer example may illustrate an out-of-radius DEC ambiguity if independently reproducible and labelled typed checkpoint-boundary existence, not an observed SDC rate or three-native-MAJ event. Phase gates and caches do not remove that ambiguity.

No new99%quality, model-accuracy, silicon/frequency, whole-topRTL or final Pareto-optimal g/L claim is made. New proposals are not CONFIRMED.

## 8. Read/check receipt and change boundary

All reads used main. Required context, all three current00_core files, CURRENT, AGENT_WORKFLOW, queue status/handoff rules and all three Nov9reports were reconciled. Context/core/workflow were unchanged by blob identity from prior complete reads. CURRENT had19new paragraphs and138unchanged paragraphs; new execution/audit/logging/continuation records were read. Other bodies were only the ten CURRENT-linked files listed below; unchanged technical contracts were reused by identical blob SHA.

No new targeted subartifact/source lookup was needed: the three passes agree, and their detailed counts are supported by the CURRENT-linked completed audit summary. Alternatives' deeper four-record lookup is attributed to that report; this synthesis did not independently parse its475CSVrecords or full source/artifact tree.

New computations here were exact traffic/payload arithmetic,70integer minors and36support searches per typed raw input, ABA/RMW arithmetic and the three finite lock models. Old5,760controls,20outputSHAchecks,native gold and publication validation are attributed completed evidence, not fresh re-executions.

The heartbeat authorizes this one summary and append-only PROPOSED queue entry directly on main. RESEARCH_CONTEXT.md,00_core/,CURRENT, completed results, existing queue statuses and active experiments remain unchanged. D35 is not blanket permission for future publication.

### Input blob ledger

| main input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | 7cbadd6493fbf79fa988b45d05f681b077307eaf |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | 4606f891a367635de2aa950611eccd22ffb23413 |
| [10_workspace/nightly/2026-11-09_01_explore_versioned_capture_reuse_contract.md](../../10_workspace/nightly/2026-11-09_01_explore_versioned_capture_reuse_contract.md) | 98b5d215bbd3c96961bdfe6e73f91a8a5b670ac2 |
| [10_workspace/nightly/2026-11-09_02_stress_versioned_capture_reliability.md](../../10_workspace/nightly/2026-11-09_02_stress_versioned_capture_reliability.md) | 1ec8b62ff1ca4466ee38392a9410dcc7f282083e |
| [10_workspace/nightly/2026-11-09_03_alternatives_immutable_fanout_and_phase_gate.md](../../10_workspace/nightly/2026-11-09_03_alternatives_immutable_fanout_and_phase_gate.md) | 9d3c3d4658518b80741342acdfdf00429e082827 |
| [30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md](../../30_experiments/2026-11-08_l4_cost_projection/RESULTS_KO.md) | 8ae3a5a0c0c119e246cc6f2770512c2640ac2457 |
| [30_experiments/publication/2026-11-08_execution_update/README.md](../../30_experiments/publication/2026-11-08_execution_update/README.md) | 7a81c1be37bc8e6fe7a6e55dd68a3d930cbc627d |
| [30_experiments/publication/2026-11-08_gem5_completed_update/README.md](../../30_experiments/publication/2026-11-08_gem5_completed_update/README.md) | e3f5e69f5ab76ab93c69defaa798b05f0e5b146c |
| [30_experiments/2026-11-08_gem5_L1_L2_resume/README.md](../../30_experiments/2026-11-08_gem5_L1_L2_resume/README.md) | 41e412f629920cdb60679f95f0b0749602cd225e |
| [30_experiments/2026-11-08_gem5_log_cleanup/README.md](../../30_experiments/2026-11-08_gem5_log_cleanup/README.md) | 2fa554a54c9e39e5b5dafa546446fce7da246866 |
| [30_experiments/2026-11-08_pim_secded_retry/EXECUTION.md](../../30_experiments/2026-11-08_pim_secded_retry/EXECUTION.md) | 23c000cd4deb339975ca9eea78e4a389db4c6f19 |
| [30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md](../../30_experiments/2026-11-07_gem5_mat16_L1_L2_parallel/README.md) | 7e7e3e74a75fb6f4b674674f027130286006e1e0 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](../../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |

Single next-day review item: approve or revise EXP-20261109-01's bounded snapshot/writer/queue contract before choosing a capture-reuse implementation.
