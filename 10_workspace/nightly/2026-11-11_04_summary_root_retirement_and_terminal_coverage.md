# Synthesis — bind the last root decision to the actual returned DATA

Date: 2026-11-11 KST. Trigger: 2026-11-10T21:26:57.364Z.
Repository: SeomgimJeong/PIMABFT_GPT, main.
Input HEAD: b6e73f0d197d8f39e897d276e14c459f0702fb7a.
Status: scoped synthesis and one PROPOSED static audit; no implementation or claim promotion.

The root decoder's verdict does not cover a later faultable destination merely because healthy atomic feedback preceded it. The mixed execution contract explicitly places frontier-preserving LC after check/correction, including root. The decisive missing evidence is the route from that checked/published version to the DATA actually consumed by the epilogue.

Prefer investigating direct retirement from the corrector's owned decision payload. If a final copy is unavoidable, retain terminal binary SECDED as a conditional fallback. Neither is adopted, measured or guaranteed to improve gold quality in every case. Moving or adding numerical DEC is a different correction policy with a concrete nonmonotone counterexample.

One next task is [EXP-20261111-01](../../30_experiments/QUEUE.md#exp-20261111-01--final-root-to-consumer-coverage-static-saved-evidence-audit-only), HIGH, **PROPOSED**, a static saved-evidence root-to-consumer ledger. It is separate from the cancelled mixed campaign. No producer, replay, forced-fault gate, MC, native run, build, RTL/synthesis, process polling, retry/resume or scheduler action is performed or requested as part of that static item.

## 1. Active g/L comparison and selection rule

Keep M=N4096 signed INT8, exact T0, DEC g4/t2/r4, healthy separate corrector/capture/atomic feedback, no numerical retry and original whole raw DATA+CHECK on DUE or unmaterializable correction. PuM computes full products and all reduction; both L1 and L2 check the root and all upper merges. The canonical g4/L4/L8/L12 family remains unchanged.

| M,N;t,g,L / option | Numerical checks per protected GEMV | Width/storage and cost boundary | What the evidence supports |
|---|---:|---|---|
|4096²;2,4,1, compact mixed reference|8,387,584|DATA8/CHECK10,11,11,11 source; nominal clean roots28/30,31,31,31; W16MiB+R21.5MiB. Actual AAP/LC/GB exposures are separate.|More upstream checks do not observe a later terminal copy. Full mixed quality comparison remains incomplete.|
|4096²;2,4,2, compact mixed reference|4,193,280|Same declared code/operand family; actual returned width and route still need binding.|Half as many checks; same terminal floor only if the same terminal model binds. No mixed winner selected.|
|Existing root check relocated after LC|Count unchanged|Different received support and decoder order.|Not reliability-equivalent: typed control changes1%returned error to8.7178%.|
|Existing root check retained plus destination DEC|+1,024 group checks|0.0122085%/0.0244200%more calls for L1/L2; capture, ports, hold, ACK and closing-path cost OPEN.|Can cover qualified late errors but can also miscorrect beyond t2.|
|Owned decision-payload retirement|No new numerical checks|Retained decision/version/status, export buffers, output ports and qualified egress must be charged.|Identity with the existing decision, conditional on route/ownership; not universal gold-quality dominance.|
|Terminal binary SECDED|No new numerical checks; one binary decode/block|Lossless actual bits plus parity, encode/decode, framing, buffers and closing path.|Protects transfer identity with published DATA under its bit-code assumptions; wrong published roots remain wrong.|

For a balanced tree with power-of-two L dividing N, C=ceil(M/g)·(2N/L−1), including upper merges. L12's separate DAG must not be replaced by this formula. Existing canonical L4/L8/L12 counts2,096,128/1,047,552/699,392 remain distinct evidence.

The native500MHz/normalII1 assumption would assign1,024 extra checks2.048µs of service-slot work. This is not measured or predicted total latency. Capture/movement, finite Q16, output/feedback arbitration, slot retention and final drain can dominate. Compact3-MAJ functional arithmetic is not native7-MAJ timing; compact M0 uses M1's DATA layout without CHECK, unlike native optimized M0's layout.

Selection rule: compare g/L only within a stated workload/fault/program/return boundary and complete cost model. Evaluate quality on actual returned DATA, distinguish numerical flag scope and transport status, and retain raw-DUE outputs in PuM's proper denominator. Neither the terminal floor nor shorter L alone chooses a new configuration. An illustrative exact-error floor near11.47ppm is compatible with a99%numerical-quality target and supplies no unattainability claim.

## 2. Updated execution state and source-defined order

The [mixed README](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) and CURRENT now say **CANCELLED_BY_USER**, overriding historical config NOT_STARTED and older QUEUED/WAITING fields. User cancellation on Nov10 preserves4,512completed evaluations/564chunks and evidence for63unfinished chunks. All PuM processes were stopped in that saved record. PuM g8 had already completed60,000evaluations. No continuation is authorized by this heartbeat or a historical SMALL proposal.

The [mixed EXECUTION contract](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md) is explicit:

checked root → candidate/fit or original raw-DUE decision → healthy atomic publication/ACK → eligible frontier-preserve LC → final DATA selection/observation.

Keep four identities: z_checked, z_published, z_preserved and y_returned. The contract establishes post-check order and allows late errors to remain, but does not bind every actual final semantic bit, location/version, overwrite, truncation or source selection. In particular, nominal DATA width28 and transport width40 do not themselves establish terminal exposure U=4096×28.

The cancelled program's declared fault inputs remain:
- W_INIT1e-9/stored INT8 bit once/trial, applied after clean R0=KW0/gold and retained for trial reads.
- MAJ1.7e-6/logical result bit, consistently reflected in destructive recipients.
- AAP/LC/GB each1e-10 per eligible destination-bit write; current source snapshot followed by destination XOR, counted once per occurrence.
- Healthy initialx/R storage, capture, corrector and atomic feedback; runtime operand/frontier movement remains eligible by purpose. No permanent lane, retention, address/control or correlated physical fault is added.

Those are functional MC parameters, not calibrated physical BER. Compact source logical addresses and old COPY/INIT proxy costs are not actual physical terminal-bit counts.

The planned40,000fixture×L combinations share20,000base draws across L and policies. The partial4,512completions do not establish balanced coverage, a unique-base count, endpoint attribution or a completed trial family. No partial root/CSV was analyzed and no numerical rate is inferred from cancellation. Completed g8 is MAJ-only with healthy movement, not evidence about this terminal mixed path.

## 3. What survives all three reports

[Explore](2026-11-11_01_explore_post_root_movement_coverage.md) identifies the uncovered post-root interval and derives one-copy severity math. [Stress](2026-11-11_02_stress_terminal_copy_floor_and_check_order.md) correctly strengthens the exact-mismatch bound and supplies nonmonotone check-order controls. [Alternatives](2026-11-11_03_alternatives_owned_retirement_and_terminal_ecc.md) preserves the original numerical decision while comparing a different consumer source and a transfer code.

Credible conclusions:
1. A correct root followed by a consumed late DATA-bit flip can return wrong DATA without decoder-candidate miscorrection.
2. A fresh epoch/version or successful ACK establishes identity/order, not integrity of a newly flipped payload.
3. DUE, raw DATA correctness, candidate correctness, root flags and final returned quality are overlapping observations, not mutually exclusive buckets.
4. Earlier checkpoints cannot detect an event after their last observation. Same fixed terminal route/width yields a common exact-mismatch floor across L, not necessarily the same additive error increment.
5. New numerical decoding is not an outcome-preserving transport guard. It can change already accumulated errors and create a new wrong patch outside its radius.
6. Transport equality with the published decision is a useful target independent of whether that decision equals gold. It does not replace upstream reliability analysis.

Report orthogonally: checked/candidate/published truth when available; root PASS/CORRECTED/DUE/fit outcome; actual post-root DATA/CHECK deltas; returned DATA exact/L2/NMSE; original status history; and whether any flag covers the checked root or the final destination. Late CHECK-only damage may leave DATA correct. Late DATA damage after a correct candidate is not candidate miscorrection. Earlier DUE must not disappear when a later root passes.

## 4. The precise mathematical correction to Explore

Inside the fixed U-bit, injective common encoding model, each consumed bit receives one independent Bernoulli(p) XOR, independent of pre-copy V and gold Y; no later alteration/acceptance conditioning occurs. Let h=dH(v,y),a=(1−p)^U,ρ=p/(1−p). Then

P(return gold | v,y)=p^h(1−p)^(U−h)=aρ^h≤a, for0≤p≤1/2.

Therefore **P(final exact mismatch)≥q=1−(1−p)^U for any upstream state distribution**. Correct publication need not be frequent. Explore's statement requiring a correct-publication frequency for this floor is too restrictive inside its own fixed terminal model; Stress's correction survives.

This is still not a measured floor for the implementation. The actual route, encoding/consumed-bit mapping, XOR multiplicity, independence and unconditional consumer must first bind. A copied but unused destination, discarded/reconstructed padding, correlated masks or state-dependent masks invalidates a direct transfer of this calculation.

For the illustrative M4096,w28,p1e-10 model:

| Quantity | Independently recomputed value |
|---|---:|
|U|114,688|
|q exact-mismatch floor|1.1468734234138e−5 =11.4687342341ppm|
|Exactly one DATA-bit flip|1.1468668468528e−5|
|4,512q /40,000q|0.0517469289 /0.4587493694|

The count expressions are lower bounds on expected exact mismatches in a fixed collection satisfying the model, equality if publications are all correct. They are not observed counts, actual integer-count bounds, or guarantees for a fault-selected subset of cancelled completions. Cross-L/policy dependence does not invalidate linearity of expectation, but no independent-trial CI follows.

The floor is **not additive** to upstream error. If α=P(V≠Y), sharp alpha-only bounds for0<p≤1/2,U≥1 are

q+αa(1−ρ) ≤ P(post wrong) ≤ q+α(a−p^U).

Some terminal masks heal wrong publications. With U2,p0.2 and every publication one bit wrong, post mismatch0.84 is below upstream1 but above floor0.36. p^U remains symbolic if floating arithmetic underflows; it must not be declared impossible.

For a correct pre-copy DATA vector only, ||y||2≤2^32 follows from signed INT8 M=N4096. Exactly one flip in plane26/27 necessarily exceeds1%; plane27 necessarily exceeds2%/3%. The one-flip subset lower bounds are8.1919060489e−7 and4.0959530245e−7. These are not unconditional quality floors for arbitrary V. Exact mismatch, quality cuts, meanNMSE and model accuracy remain different metrics.

The exact signed-bit SSE moment also survives:
E[SSE|v]=Mp(1−p)(4^w−1)/3 +Σi[(vi−yi)−p(2vi+1)]².
At w28,the geometric sum is24,019,198,012,642,645 and its variance term is≈9.838263505e9. Rare high-bit events can dominate a moment; this is not typical error, a percentile or a quality-failure rate.

Independent lightweight checks here: all BSC states/masks for U1…5 at p0/0.01/0.2/0.5(20settings) verified the conditional probability and maximum-at-gold property. Twenty-one signed8bit(v,y)pairs×256masks at exact p1/5 verified the SSE formula with integer weights. No repository campaign or forced injection was executed.

## 5. Falsified stronger interpretations: final checks are not monotone

Using K=[[1,-1,-1,-1],[1,2,-2,1],[3,-2,1,2],[2,2,-3,-1]], H=[K|-I4], the synthesis independently enumerated all8single+28double integer supports for the following typed states.

Gold z=(100,0,0,0;100,100,300,200).
Pre-root r=(107,0,5,0;100,100,300,200) has syndrome(2,−3,26,−1) and unique correction(DATA0=7,DATA2=5).

| Order | Returned DATA | RelativeL2 |
|---|---|---:|
|Existing DEC restores z,then LC flips DATA1bit0|(100,1,0,0)|1%,inside inclusive1/2/3%cuts|
|LC flips the same bit before relocated DEC|(107,1,5,1)|sqrt76/100=8.7177978871%|

In the second route, syndrome(1,−1,24,1) selects(DATA3=−1,CHECK2=−26), giving a wrong valid codeword. Neither route reports DUE. The typed earlier two-symbol error is not asserted to be two native MAJ events; primitive reachability/frequency remain unbound. This disproves universal quality improvement from moving the root check, not average benefit or t2's guarantee.

Appending DEC can also hurt: correct z1=(1,0,0,0;1,1,3,2),followed by late CHECK XOR2/XOR2/XOR4,becomes(1,0,0,0;3,3,3,6). DATA remains exact without another numerical decode. An appended DEC selects(DATA0=−2,CHECK2=−6),returns DATA0=3 and200%error. Those are three late CHECK-bit faults,not one invented fanout event. Beyond-radius behavior is retained,not mislabelled as a faulty decoder.

Other rejected interpretations:
- Q16,epoch or handshake alone closes the integrity interval.
- More upstream checks remove the same later copy.
- The11.47ppm exact floor is an unconditional1%-L2 floor or implies a99%target is impossible.
- Zero attributed late errors in4,512partial completions proves a healthy return route.
- A transport code corrects an already wrong root,or owned retirement dominates every gold-quality outcome.
- Healthy final serialization in a separate PIM model automatically applies to PuM.

## 6. Ranked conditional alternatives

| Rank | Candidate | Why competitive | Trade-off/limit |
|---|---|---|---|
|1|Retire the actual owned root-decision DATA|Avoids an unobserved consumer transformation and another numerical decode. Potentially removes a redundant final source copy.|Requires actual retained z/patch merge,export route,slots/status/lease and qualified closing path. It may require new ports/buffers; an in-memory model value is not hardware capability.|
|2|Binary terminal SECDED if movement is unavoidable|Protects lossless transfer identity with DATA(z),without consuming damaged numerical CHECKs in a fresh DEC.|Added parity-bit exposure,healthy encoder/receiver logic,framing/bit mapping and output ownership. Corrects one bit/block,not two numeric symbols;3bit miscorrection remains.|

Neither is a selected implementation, a new code invention, measured speedup or final g/L choice.

### Owned retirement contract

Let z be exactly F(r),the existing decoder/fit result: unmodified PASS tuple,actual fitted correction,or complete original raw-DUE/fit fallback. Retain z and its full status history; if only a patch is available,apply that actual committed patch once to still-owned raw,without another decode or gold reconstruction.

After required original feedback ACK,export DATA(z) from that same stable version to the real consumer. Keep frontier LC if another consumer needs it and count its eligible writes; omit only with evidence of no remaining use. Either changed source selection or operation removal is an explicit new fault graph,not replay-equivalent reanalysis of old outcomes.

Reserve output capacity before accepting roots that outlive normal Q retirement. Bind group/member/invocation,width,value/allocation generation and sticky status. Drain incrementally or provision independent storage. Waiting for all1,024groups while holding every Q16root blocks group17; output backpressure must not exhaust the only feedback/drain capacity. Release only at actual consumer acceptance.

Storage illustrations:40B/full40bit tuple,80B/two,640B/Q16,40KiB/all1,024tuples before tags/alignment/ports. Packed28bit DATA is14KiB; int32 DATA is16KiB; eightint64fields/group would hold tuples in64KiB. These are alternative layouts,not free existing budget. Nominal clean widths cannot justify dropping raw-DUE bits.

The invariant is yret=DATA(z) for every upstream fault pattern under a qualified egress path. Gold0,published1 and old terminalXOR1 would return0; retirement preserves1. Thus there is no pathwise or unconditional gold-quality dominance.

### Binary transfer protection contract and counts

Encode actual committed DATA(z) before every eligible terminal movement. Include parity bits in the new exposure law,decode after the last such movement,and own decoded DATA through consumer acceptance. Encoding after corruption or decoding before another noisy copy leaves the interval open. Healthy encoder/decoder logic is a new charged resource,not automatic reuse of existing corrector immunity.

| Semantic protection unit | Standard shortened extended-Hamming code | Code bits/GEMV | Added parity |
|---|---|---:|---:|
|28bit DATA word|[35,28,4]|143,360|3.5KiB|
|4×28bit group|[120,112,4]|122,880|1KiB|
|4×40bit fields if actually consumed|[169,160,4]|derive from actual mapping|9bits/group|

Two errors in different words can be repaired by separate word codes but are only detected within one group code. Transport redundancy protects representation identity,not numerical K-consistency. Two numerical-symbol errors may contain many bits beyond either binary code's correction radius.

The source-independent constructions verified35single/595double and120single/7,140double masks. With parity positions1,2,4flipped,syndrome7/odd parity makes a conventional decoder flip data position7; payload1becomes9. This is an explicit higher-weight boundary,not RTL validation or actual-copy testing.

For one qualified IID copy of all encoded bits at p1e-10,union bounds on transport discrepancy from z / unflagged wrong DATA are:

| Layout | Any discrepancy upper bound | Unflagged wrong DATA upper bound |
|---|---:|---:|
|Word35,4,096blocks|2.43712e−14|2.680832e−23|
|Group120,1,024blocks|7.31136e−14|2.8758016e−22|

They use blocks·C(n,2)p² and blocks·C(n,3)p³. Added parity-bit exposures are included. These are conditional model bounds,not system SDC,gold-quality rates,estimates or CIs. A wrong z is deliberately preserved; correct encoding,healthy decoder/flag path,lossless representation and stable closing path are essential.

Keep a separate sticky transport indication and explicit diagnostic/raw-return semantics for uncorrectable blocks. Do not silently reject a GEMV,retry,retransfer,restore from source or erase earlier numerical DUE. Such recovery choices are separate policies.

A detection-only readback can flag changes relative to retained z without enabling CHECK-poisoned numerical repair,but a flag alone does not improve returned rawL2. Independent clean-input projection addresses wrong z itself and is a different monitor. More K rows or repeated DEC are not automatically justified by this terminal interval.

## 7. One next task — static route binding, independent of the cancelled campaign

[EXP-20261111-01](../../30_experiments/QUEUE.md#exp-20261111-01--final-root-to-consumer-coverage-static-saved-evidence-audit-only) is PROPOSED. It does not reactivate EXP-20261110-01 or its historical validation/run permissions.

Exact reference: same actual OPT4096² family,compact g4/t2/r4,L1/L2,K and T0/fit/no-retry/full-raw-DUE/atomic-feedback rules above. Historical W_INIT1e-9,MAJ1.7e-6,AAP/LC/GB1e-10and their persistence/phase rules are metadata,not a new sampling instruction. New statistical trials/fault draws/RNG namespace=0.

Preselect one full root group(DATA0..3) for each L path if distinct. Read only the saved frozen source/templates and closed metadata needed from capture/decision/publication through preservation and actual return. Record source/destination/version,DATA/CHECK,actual signed bit mapping,transport/padding/sign-extension/truncation,purpose/eligibility,multiplicity,ACK,overwrite,consumer and sticky status. Label DOCUMENT_ONLY/STATIC_BOUND/OBSERVED_METADATA/OPEN with witnesses. Apply to all4,096outputs only if a common static template is proved.

Then add one explicit owned-source alternative: is actual z retained or patch-mergeable,where would the epilogue read it,and what output/Q/feedback hold resources are required? If no route exists,place the conditional terminal-code interval around unavoidable eligible movements and use actual bit widths/extra parity exposure. Do not implement either alternative.

Metrics: selected-route coverage,returned bit mapping/multiplicity,last-observation and closing-path binding,status scope,owned export feasibility,buffer/port/Q16/drain dependencies and known/unknown costs. Any missing bit or edge remains OPEN.

Decision criteria: a bound unused preservation destination excludes those bits from observable return exposure. A bound single IID copy qualifies its matching mathematical model; a different route needs its own model. Favor later retirement design work only with a feasible real source/path and priced resources;otherwise a coverable required transfer can motivate terminal-code work. No route or cost evidence means no winner. Ledger consistency can PASS while endpoint completeness is PARTIAL/OPEN; an identity/width/status contradiction is FAIL with a minimal witness. No measured endpoint rate is invented.

One CPU worker/thread,reserve one logical CPU,BLAS/OMP1,noGPU/model load. A few frozen source/metadata files should be seconds–minutes if available; actual I/O/parser/RSS remain recorded. All wall/stage/tool caps=null,no fixedRAM/AS cap,output≤1GiB/free disk≥20GiBguards. No raw-chunk sweep,actual arrays,source/build/cache duplication,producer/replay/validate/full/report/status launcher,forced fault,MC,native/build/RTL/synthesis,process query,automatic retry/resume or scheduler. Missing data stops with a preserved scoped result.

Future output:
30_experiments/runs/EXP-20261111-01_root_return_coverage/<unique-audit-id>/,
with approval/source bindings,stage coverage,returned-bit/multiplicity map,root/status/consumer contract,owned-route-or-OPEN,code-unit/cost-or-OPEN,analytical scope receipts,missing edges,decision/resource receipt and exact read-only reproduction commands. All are future artifacts. Daytime approval is for this static task only; later publication follows D35.

## 8. Separate PIM progress and potential paper material

CURRENT says completed PIM max-7 SEC60mixed sweep is DONE/independently audited,while the [max-8 on-die RTL handoff](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) is USER_REQUESTED/NOT_STARTED. The [small-integer design](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md) contains historical status; it is not substituted for newer CURRENT receipts. Max-7functional results,max-8K/widths/DUE policy and PuM copy parameters are distinct variants.

The max-8 task explicitly holds original DATA through verdict/final handshake and charges fetch/correction/output arbitration,slot storage and MAC stalls. LOCAL4/LOCAL2andPOOLfetch comparisons remain that separate user's task. Holding a version prevents premature reuse under its control contract; it does not by itself protect payload bits. The completed max-7format summary uses exact trusted INT64merge followed by healthy INT32serialization,not the PuM eligible post-root LC. No PIM numeric table or PPA was reanalyzed,run or transferred here.

If validated, the static ledger could support a figure with four versions—checked,published,preserved,consumed—and explicit covered/uncovered intervals plus status history. The fixed-Ufloor can be a conditional analytical claim once its endpoint premises bind; this report's correction of Explore should be retained. Exact mismatch and quality-cut bounds need separate labels.

The check-order examples can be reproducible typed mathematical figures,not measured native failures or average-performance evidence. The binary-code receipts are standard transport-code controls,not a new code or hardware result. A retirement/terminal-ECC performance or area claim needs actual routing/buffering/logic/closing-path implementation and full costs. Neither establishes a new99%raw-quality certificate,physical BER,model accuracy/PPL,native speed or final g/L Pareto optimum.

## 9. Read/check receipt and write boundary

All repository reads used main. Required context,all3current core files,CURRENT,workflow,queue rules and the complete Nov11Explore/Stress/Alternatives reports were reconciled. Context/core/workflow and unchanged mapping/config/baseline bodies matched prior complete reads by blob SHA. CURRENT had19new/changed paragraphs and186unchanged paragraphs; latest cancellation/completion/max-8 records were read.

Other bodies were only9CURRENT-linked relevant documents; the CURRENT-linked large PIM RESULTS was restricted to opening18lines for format/model context (including initial table rows,not reanalyzed). No recursive source/input/raw/CSV/cancel-receipt tree or external archive was read. No targeted repository exception or external literature lookup was needed: source-defined order and the analytical claims are present in the supplied reports and were independently checked mathematically. External papers/standards cited by those reports are not claimed as newly verified here.

Fresh lightweight checks were20finite BSC settings,21×256exact signed-moment masks,stable tail arithmetic,exact integer geometric sum,three numerical-DEC support searches,and standard binary single/double/parity-triple controls. These are mathematical constructions,not tests on repository code or new campaign observations.

The heartbeat authorizes this summary and one appended PROPOSED queue item directly on main. RESEARCH_CONTEXT.md,00_core/,CURRENT,experimental source/config/results,cancellation state and existing queue entries/statuses are preserved. No proposal is promoted to CONFIRMED. D35does not authorize blanket future publication.

### Input blob ledger

| main input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | cba2e364321c74f61f251367708a156be62be00c |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | a09d527a54793613b28f54ae892ba4d3ac37dba5 |
| [10_workspace/nightly/2026-11-11_01_explore_post_root_movement_coverage.md](../../10_workspace/nightly/2026-11-11_01_explore_post_root_movement_coverage.md) | 1cfc781a7ec836581bdaa45b10ca1b56eda5737f |
| [10_workspace/nightly/2026-11-11_02_stress_terminal_copy_floor_and_check_order.md](../../10_workspace/nightly/2026-11-11_02_stress_terminal_copy_floor_and_check_order.md) | d20fe9704976783509efc38d394632090385b89a |
| [10_workspace/nightly/2026-11-11_03_alternatives_owned_retirement_and_terminal_ecc.md](../../10_workspace/nightly/2026-11-11_03_alternatives_owned_retirement_and_terminal_ecc.md) | ebb8c250c329d94b76aa279cc7ce4a2f68c36445 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md) | bec3b8bd6bf9d72ad6fd8a04313131959ea8fd20 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) | da84541554d4558544b90e615a6dc7b9229c0e26 |
| [30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json) | aed0e6fedeb5c1b5ce87cc64ac4b92c9ea9522c4 |
| [30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/EXECUTION.md](../../30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/EXECUTION.md) | 969873f634a909a8eaa3f3307ccca9fd645d4eff |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](../../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](../../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md) | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| [30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) | bb666325c4cc8be72e131d34211d7238f00f1220 |
| [30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md) (opening18lines only) | e77a8a7ddf630ccab97e47aed7a4d351bb19c47a |

Single next-day review item: approve or revise the static EXP-20261111-01 root-to-consumer binding audit while keeping the mixed PuM campaign cancelled.
