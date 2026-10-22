# 2026-10-23 — Complete-lane and replay publication gate

**04 Synthesis / Experiment Planner · COMPLETE current-night coverage · proposals only.**

Repository: SeomgimJeong/PIMABFT_GPT, main. Read head:693a360262368bba20c3566e9a8d34bc02a21c51. All three October23 reports are present and read in full. Context v0.8 and the October22 daytime priority govern this synthesis: ONE permanent physical MAC lane among all participating P=N/2 PUs, fixed across the ENTIRE GEMV, checks, output/K reuse and recovery. Whole-PU failure is not the primary target.

**Decision:** rank (1) complete-output ownership, (2) shifted r2 partial correction, and (3) shifted r1 alarm-directed replay as conditional directions. First obtain a concrete full-path ownership/precision/packing/publication receipt, then run only a separately approved bounded model. Complete outputs offer the largest structural saving but require a different layout and wide-check implementation. Shifted r2 is the strongest partial-layout reference. R1 saves check storage only if its actual qualified rerouting and issued replay costs remain affordable. No architecture is selected.

The single most important uncertainty is whether the REAL preparation, every wide limb, retained return, safe replay and final combine preserve the mathematical owner contract. No amount of zero-failure ideal scalar trials establishes that interface.

## 1. What survived and what was falsified

| Question/assumption | Synthesis |
|---|---|
| Same pre-encoded R=CW can supply matching intermediate checks | Survives in exact linear arithmetic for the SAME group and actual completed K set S: U_S=W[:,S]x_S,Q_S=R[:,S]x_S, C U_S=Q_S. It does not reuse unchanged final z or create arbitrary output-subgroup checks. |
| Separating conventional SIMD partials automatically reduces required check rows | Rejected. H_lift=I_A tensor H does not add rank within the bad residue plane. An oversized group still permits product-zero (1,-2,1) cancellation. Observing residue a may locate an index, not the faulty PU or missing values. |
| Jointly shifted check execution can improve the partial construction | Survives conditionally. Data plane a uses physical a; matching checks use pi(a)=a+1, on DISTINCT PUs. A fixed lane can damage data in one plane and a check in another, at most one augmented coordinate per plane. Exact r2 correction BEFORE reduction remains valid over all groups/chunks. |
| Corrected partials remain safe through any later merge | Falsified. Reusing the same bad accumulator for y1 and P creates a new two-coordinate final error; even a final SEC/recheck may publish a wrong valid codeword. Keep a protected exact combine or prove a new complete merge contract. |
| Reduce first, then use the two final syndromes | Falsified for the shifted map. Reduction discards the separating observations and admits a reached wrong-valid SEC result. |
| The same local tolerance preserves the same aggregate acceptance envelope | Falsified as a policy shortcut. Same-direction residual(-1,-1) can pass every tau1 local gate and accumulate to(-B,-B). This is an exact countermodel, not native FP/task-quality evidence or a new T choice. |
| R1 detection must identify the exact physical lane before replay | Too strong. A qualified alarm can exclude all SIMD indices except {a,a+1}; c=a+2 is safe across all PUs for A16. This is coarse route information plus extra computation, not checksum-only correction or exact diagnosis. |
| More physical lanes always means more disjoint final-output owners | Rejected. Conventional HBM inner-product mapping can have overlapping final supports D=P8 despite128 physical lanes. D128 requires complete-output containment through the actual layout. |

The shifted r2 theorem had **no inside-premise counterexample** in Stress. Its explicit exact arithmetic, complete ownership, matched capture/progress, retained partials, correction-before-combine and healthy final-combine premises remain material.

Preserve separate post-encode raw W/R sole-cell cases, persistence until restoring rewrite and same-cell/polarity recurrence afterward. A permanent accumulator proxy is not permanently stuck storage. No source+MAC compound, faulty shared x/control/selector, burst/multicell or RowHammer target is added. Concrete MAC/gate modes and native coverage remain OPEN. Initial FP8/checksum correction/retry and ONE generous preselected metadata T remain; FP/T/quality calibration is user-DEFERRED. No runtime statistics, representative replacement or compulsory second threshold.

## 2. The three reached failure boundaries

**Decode after reduction:** G8,A16,pi=a+1,pP0,pQ1,d=(0,1),product0. With x0=x1=1,W1,1=-2,W2,1=2,W2,0=-1, other W/x0, plane syndromes are(2,2) and(-1,0). Correct them first and combine to y=(-2,1,0,...),P=-1,Q=0. Reduce received values first and get y=(0,1,0,...),P=Q=0,s=(1,2). Naive SEC deletes healthy y2 and passes wrong all-zero.

**Corrupt after exact partial correction:** all source values0,K16,d=(0,0),accumulator bit0-force1 at reset/every update. Partial correction restores all0. Reuse d to reduce BOTH final y1 and P: received(1,0,...;1,0),s=(0,1). Naive SEC changes healthy Q to1, yielding wrong-valid(1,0,...;1,1). One persistent physical fault, pristine source storage, ordinary control; the unsafe route violates complete final ownership. Resetting it again does not heal it.

**Local acceptance accumulation:** d=(0,1),bit0-force0, disjoint B chunks of16. Only W1,16t+1=x16t+1=1. Each affected local plane has data0/checks1 and s=(-1,-1), accepted unchanged at tau1. Healthy combine yields y1=0 versus intended B and residual(-B,-B). Exact T0 correction restores B. A common-norm bound is at most B*tau, not tau; any FP extension needs the user's one-T publication/composition contract, without silently selecting another tolerance now.

All are computational proxies within the requested single-lane ANALYSIS scope, not measured native defect modes/rates. The first two reject ineligible orders/routes; the third rejects unchanged local-policy transfer into an OPEN numerical boundary. None falsifies the fully qualified exact construction or proves task harm at an adopted FP profile.

## 3. Ranked directions and trade-off

| Rank | Direction | Conditional advantage | What would change the decision |
|---|---|---|---|
|1|**O2: complete final output per physical lane**|With D128,G126,r2, each lane owns all K terms of one data/check value; no horizontal merge. Large groups drastically reduce stored R rows and observations.|Advance if bank/input layout, full-K lifetime, all check limbs/spills/returns and broadcast/precision costs preserve complete ownership. Shared data/check reconstruction or unavailable widening defeats the claimed native implementation.|
|2|**S2: shifted r2 partial correction**|G8 data rows on P8; data residue a and checks pi(a) separate errors before healthy combine. Direct exact forward correction includes faultable checks and persistent reuse.|Retain as the reference if actual joint R/x packing, data retention across check resets, wide ownership and protected combine are available. It needs 2A syndrome scalars, not two reduced checks.|
|3|**S1: shifted r1 alarm + qualified safe-index replay**|Half S2's R rows; nonzero exact residual implies b in{a,a+1}, permitting c=a+2 without first diagnosing PU.|Advance only if source-qualified routing, full-path fresh preparation, selective valid returns and issued SIMD costs retain a net benefit. Copies, full-vector retries and false/source-induced alarms can erase it.|

S1 replays ALL G data partials for an alarmed plane; it never guesses a row from r1. All replay paths through staging/limbs/returns must avoid the suspect resource. A check-only alarm leaves the old check wrong: retire it under the proven replay warrant, or explicitly pay to replay R*x too. Recomputing a temporary sum of already proved-correct data supplies no independent recovery authority and does not re-encode canonical R.

The warrant cannot use an injected physical owner or numerical gold. A W/R-cell alarm must be excluded/revoke the provisional MAC inference through independent raw-source evidence, including any alternate resident copies and later replay captures. A2 has no outside index; unshifted checks can hide a fault; healthy FP rounding may invalidate alarm-to-owner inference. These are boundaries, not selected new protections.

A second coded merge is a **gated extension**, not a fourth ranked direction: if final combining must remain faultable, exact corrected partial tuples can be independently summed coordinate-by-coordinate on distinct complete merge owners and final-H checked. It adds partial reload/scatter, wide sums and final verification. It cannot rescue merely tolerance-passed wrong codewords. With an already protected host combine it may lose; no job for it is automatically authorized.

## 4. Full-GEMV counts, dimensions and costs

For N16,P8,A16,M=K4096, the following are **conditional exact useful counts**, not native timing, physical allocation or device comparisons:

| Mapping | G / groups | Total R rows | Useful W+R terms | Initial returned scalars | Packed R payload |
|---|---|---:|---:|---:|---:|
|Conventional HBM final-only|6 /683|1366|22,372,352|5,462|10.671875MiB, P16/Q16|
|S2 shifted partials|8 /512|1024|20,971,520|81,920|8MiB, P16/Q16|
|S1 shifted alarm/replay|8 /512|512|18,874,368 before replay|73,728 before replay|4MiB, P16|
|O2 complete output|126 /33|66|17,047,552|4,162 active|0.64453125MiB, P16/Q24|

O2 issues33*128=4,224 coordinate slots, including tail padding. It must freshly encode R for G126, not claim an old G8 reference supplies it. LP6 D32/G30 remains a distinct source-handoff comparator:137 groups/274 check rows at M4096, conditional on actual cross-PU complete output ownership. Neither shifted partials nor HBM lane count establishes that LP6 mapping.

R=CW coefficient storage is K*sum b_R,j. Intermediate matching Q needs runtime state, association, readout/comparison and protected retention, but not A-fold or chunk-fold copies of canonical R. Increasing K with fixed owner does NOT multiply final error coordinates; it increases source/R bytes, visits and accumulator range. Increasing M increases groups/check rows and lane reuse. Full owner support must be recalculated if K is spatially split or a merge changes owners.

Group grid G={4,8,16,32,64,128,256}: under these r2/r1 constructions, conventional HBM supports G<=6, S2/S1 G<=8, complete HBM O2 G<=126, LP6 complete-output G<=30. The grid's eligible maxima are4,8,64,16 respectively; endpoints6/126/30 also matter. G128/256 need additional equations/information or another complete mapping. G4 remains a reference, not a low-cost selected design.

**R1's small payload is not the full cost.** With rotating check PU, the alternative's selected-plane useful replay bound at M4096,K4096 is1,179,648 terms and selected return up to4,608 scalars under its stated divisible-K conditions. But if every group needs one full-vector replay, the actual issue model adds MK=16,777,216 lane-term slots: total35,651,584, or **1.7 times S2 useful terms** before other overhead. A retained alternate W8 image is16MiB versus the4MiB R saving. Streamed packing may avoid full duplication but must count read/write/scratch/transport/protection. A permanent lane is not a rare independent retry event.

S2 can also be slower despite fewer R rows: simple data+check global phases1024 versus conventional683 equal-row-time slots, ratio1.49927. Rotating check PUs balances logical jobs without proving native overlap/dispatch. Charge x rotation, all-bank phase/barrier and retained-data restoration.

**Precision is a feasibility gate.** G8 clean W8 P/Q need11/14 bits, each physically16. Full R16/X8 at K4096,A16 requires conservative32-bit partial and36-bit full combine bounds; clean weighted Q can already reach2,415,919,104, outside INT32. O2 G126 clean P/Q need15/21 bits, physically16/24; full-R24/X8/K4096 needs44-bit aggregate capacity, W8 data28. All correction/syndrome candidates need adequate independent width. Native FP16 does not supply exact wider execution because a capacity table says R16/R24. The queued64-bit MAC model plus BigInt checker is explicitly a MODEL, not a native or FP implementation.

Final protected combine, retained/candidate state, every limb/copy, raw audit/repair, mapping metadata, full physical granules/padding and post-check transfer belong in every cost ledger. External LinkECC metadata is not available array redundancy; OD-ECC replacement/reuse remains unimplemented. No speed, area, energy, FP-quality or low-cost claim is established.

## 5. Highest-information next experiment

**EXP-20261023-01 — HIGH, PROPOSED**, appended to [QUEUE](../../30_experiments/QUEUE.md). The queue is the exact execution contract; no stage ran tonight and no item became APPROVED.

**Stage0 first:** emit a source/command-backed versus MODEL/OPEN/UNAVAILABLE receipt for the three candidates, including joint input/coefficient preparation, wide limbs and reconstruction, full-K retention/spills, alarm-to-safe-index replay, masks/returns, final combining/publication and physical cost. Derive complete owner footprints/ranks from that actual operation/capture graph. A last-MAC label or exposed burst is insufficient. Missing native interfaces remain OPEN/UNAVAILABLE; no device/native simulator run invents them. Target <=120s CPU/one worker/512MiB/10MiB for the static check, implementation time UNKNOWN.

**Stage1 separately approved:** main M130,K32 forces repeated groups/tails: O2 groups126+4; S2/S1 seventeen groups, tail2. W8/X8 deterministic fixtures Z/dense/sparse; P/Q sources16/24 as specified. All128 fixed physical owners and eight modes(product0/sign, accumulator bits0/31/63 forced0/1 after reset/every update). S2/S1 use one aligned whole, two aligned, and three nonaligned disjoint K partitions with GLOBAL residues. Signed64 wrapping MACs are declared model proxies; BigInt gold evaluates only and runtime verifier/recovery receives no injection IDs.

Planned primary episodes:9,216 S2 +9,216 S1 +3,072 O2 =21,504, plus21 clean controls. Each episode spans the ENTIRE M130 GEMV, checks and actual replay with the same permanent defect. Count alarms/replays/paired policies/returned scalars separately, not as new faults or iid rate samples. Gates include all reached unsafe-merge/reduce-first/tolerance witnesses, check-only/latent-source alarms, full-vector replay/discarded returns, shared wide-limb/staging negatives, tail/nonaligned captures and protected final publication. Eleven separate raw sole-cell routing-control slots preserve the source-authority boundary; recurrence never resets the one-write budget.

Stage1 cap <=600s CPU/one worker/1GiB/50MiB including validators, not a runtime estimate. Stop with exact partial/missing counts on cap or supported failure. No automatic scaling or unapproved native/server benchmark/GPU/FP campaign.

Success requires exact independent healthy equivalence, correct manifested supported r2 corrections, S1's actual source-qualified healthy route/full-plane replacement, ZERO supported wrong publication/misrepair/unauthorized or compute-only source writes, and no gold-assisted diagnosis. Mandatory rejected mappings must expose their unsafe aliases or stop/reconcile the model. Source repair needs independently qualified original information, genuine write/readback/neighbor preservation, fresh dependent data/check replacement and FULL FINAL within one write/patch budget. Numerical correction alone is not storage repair.

Required future run root:
30_experiments/2026-10-23_complete_lane_replay/runs/EXP-20261023-01_publication_gate/<unique-run-id>/

Decision: advance O2 if its layout/precision/full owner receipt survives; keep S2 if partial interfaces cost less than reshaping the whole output path; advance S1 only if REAL packing/source protection/issued retry cost retains savings. If the native receipt remains unresolved, report that result rather than declare a winner from exact scalar success. Older queue entries, including EXP22's destructive PuM model, retain statuses and are not executed or rewritten by this priority change.

## 6. Evidence and potential paper material

Stress actually reports6,912 small deterministic scalar episodes under IDEAL retained/checker/combine boundaries:0 final mismatches,15,876 corrected plane blocks,2,763 masked/no-error episodes; structural8256 pair-unions passed for the shifted map, while controls failed. Alternatives reports16,384 footprint cases and768 r1 scalar episodes,0 final-data mismatches,2,101 replayed plane blocks,82 no-alarm episodes. These are the REPORTS' analytical receipts, not a repository/native campaign newly run by this synthesis; they are not pooled or interpreted as measured rates.

This synthesis ran only small independent arithmetic: four M/K/group storage/work/return rows, r1 full-vector/duplicate-image cost comparisons, and four syndrome identities covering faulty merge, wrong-valid repair, reduce-first and correct witness. Calculator/CSV were read, not executed. No operation engine, simulator, Monte Carlo, long/native/server/GPU/RTL job or FP codec/calibration ran.

The CURRENT-linked completed README still reports cell244,480 primary policy records/5,376 recurrence DUE and MAC10,710 initial/19,725 paired outcomes with six supported candidates' zero wrong publication/DUE/storage writes, at exact-integer stated scope. Those campaigns were not rerun or newly provenance-audited here. They do not validate today's mappings/route/width/native interface. Historical PARTIAL chronology and the October21 status snapshot are not retroactively changed by today's COMPLETE input coverage.

Possible claims/figures **only if validated**:
- An operation-to-physical-owner-to-semantic-plane figure showing why shifted checks plus decode-before-merge permit r2, contrasted with the reached wrong-valid merge/reduction witnesses. Standard SEC/rank algebra itself is not novelty.
- A full-M/K Pareto plot of R bits, actual allocation/copies, issued versus useful work, retained state, transfer and clean/replay cost across O2/S2/S1. Useful rows alone cannot substantiate native efficiency.
- A proof-backed alarm-to-suspect-set/replay diagram and measured full-vector versus selected-return cost, including source-induced alarm rejection and check-only retirement. No exact diagnosis claim from coarse index evidence.
- A publication-boundary illustration of local accepted residual accumulation and the required numerical contract. This is not an FP quality result; native profile/T/correction safety needs later deferred validation.

## 7. Primary sources and read ledger

[Samsung test code at fixed revision3703d1f19c8f027360cc33a3243eb271e3bb6898](https://raw.githubusercontent.com/SAITPublic/PIMSimulator/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/KernelTestCases.h), expectAccuracy, invokes host fp16ReduceSum on GEMV bursts. This confirms that reference's reduction boundary, not protected deployment combining or shifted replay support.

[AME-PIM v1, §§2.2–2.3,3.1,3.2.5](https://arxiv.org/html/2604.27808v1) describes lockstep execution, missing native widening/comparison/reduction and a two-instruction broadcast in its reduction-free outer-product path. That is a dataflow precedent and constraint, not PIEC reliability or native exact-width implementation. The ranking, ownership proofs, experiment and full-cost inference are conditional design reasoning from this night's reports and handoff. No source performance figures or novelty claim is imported.

All PIMABFT_GPT reads used main. Context, every file in the three-entry core directory, CURRENT, queue rules/status headings/latest-proposal tail, all three current-night reports and selected CURRENT-linked handoffs were read. The single-lane handoff explicitly delegates its calculator/CSV; these were read without execution. AGENT_WORKFLOW is explicitly named by CURRENT/context. No unrelated history/meetings or repository source sweep. Pre-publication head/input reconciliation and exact two-file readback/diff are required.

|Input|Main blob SHA|
|---|---|
|RESEARCH_CONTEXT.md v0.8|79f926aaae31be691022e9362921df1bd0ceb633|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|d2d0df3c55fd157319e4077a09a18f5a6c3c4fef|
|00_core/ROADMAP.md|79a6bbaeaa66b7ac23f359ceff3992826ca67351|
|10_workspace/CURRENT.md|67393849cd80a6bfabe4a236da8ced7a77661a73|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|30_experiments/QUEUE.md pre-update|d86b58a8883b12bde9db1c0433884f091eba790c|
|10_workspace/active/2026-10-22_single_lane_gemv_reuse.md|f243951f46fc3e5c1086c38c64171e80a7d6be5c|
|10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md|01e7b48026b26195fd7e475be78742367e6220a6|
|10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md|0242cab5d7eefde128060961e0256f57f00d626b|
|10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md|f76965787673eabe286072f415fd53c2c9497490|
|single_lane_gemv_reuse/calculate_bounds.py|9bf79e9e7f343d26663ba6868d84a85f0cd2b6b8|
|single_lane_gemv_reuse/bounds_N16.csv|0a71b27e079553dddf265ae9951ee45a6c6fdd83|
|30_experiments/2026-10-11_single_cell_mac_recovery/README.md|ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a|
|2026-10-23_01_explore_lane_shifted_partial_checks.md|cf62d3d5f6818c4bb3df24d24dc8e0205325b8cd|
|2026-10-23_02_stress_partial_merge_and_tolerance.md|a8f269f05cd153223b3e80de07469e02c38a4589|
|2026-10-23_03_alternatives_alarm_replay_and_complete_outputs.md|fd629a3de7662bd18d0110ece96e171bd1ad67b7|

Only this summary and the append-only PROPOSED queue item are changed, in one expected-head/no-force main commit; the resulting commit and exact readback are recorded by the task. Canonical context/core, CURRENT, earlier reports/results, statuses, scheduler, branches/PRs are unchanged.

**Single next-day review item:** review/approve or revise EXP-20261023-01 Stage0's concrete complete-owner/precision/publication receipt before any pilot; prioritize whether complete-output widening or shifted-check/replay routing can actually be implemented.
