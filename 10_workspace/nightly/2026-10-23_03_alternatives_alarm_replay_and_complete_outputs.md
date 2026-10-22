# 2026-10-23 Alternative Search — alarm-directed replay and complete-output ownership

- **Date:** 2026-10-23, Asia/Seoul; pass03 Alternative Search.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `8bbba808ba1868ad2c84ddb0b98ec4dfaa048e6a`.
- **Input coverage:** COMPLETE. Context v0.8, all three core files, CURRENT and both current-night predecessors were read.
- **Disposition:** PROPOSED alternatives and conditional exact deductions. No proposal is promoted to CONFIRMED.
- **Competitive alternative found:** **yes, conditionally**. One-check alarm-directed replay trades half the R storage for a qualified recovery route; complete-output ownership offers a stronger architectural simplification. A second coded merge is a narrower alternative where reduction must remain faultable.

## 1. Decision and scope

Do not choose another coefficient merely to look different. The decision-changing options are:

1. **One shifted check plus replay outside a coarse suspect set.** Detect a bad semantic plane, then recompute its complete data vector on a provably unaffected SIMD index without first identifying the failed PU/lane.
2. **Complete-output ownership through a reduction-free outer-product layout.** Change the dataflow so each physical lane owns a full output/check value across K. This removes the horizontal partial merge and permits much larger groups.
3. **A second coded merge stage.** Keep tonight's partial construction but replace its healthy-combine assumption with a new complete singleton-owner merge map and final verification.

These are different trade-offs, not three selected designs. Option2 is already a CURRENT-linked comparator, not a new algorithm. It is especially relevant now because it removes the operation at the center of Stress's merge witness.

The current primary analysis is **ONE permanently faulty physical MAC lane among all P=N/2 participating PUs**, fixed over the complete W=M×K, x length K computation, checks, resets and recovery. Whole-PU failure is not added: several lanes can share a final-output footprint without the whole PU having failed. Exact gate modes/native coverage remain OPEN.

Preserve the separate post-encoding raw W/R sole-cell model and same-cell/polarity recurrence after genuine rewrite. No simultaneous cell+MAC, arbitrary selector/control/address fault, broad burst, permanent stuck storage or RowHammer expansion is made. Shared x, references, metadata/scales, normal control, verifier and retained state require explicit healthy/protected boundaries. Their hardware implementation remains OPEN.

The initial FP8/checksum correction/retry direction and **one preselected metadata T** remain. Exact T=0 is a mathematical comparator, not a new FP runtime requirement. No runtime statistical T, representative-value replacement, compulsory dual threshold or deferred GPU/FP/T/quality campaign is introduced.

## 2. Baseline and what Stress actually weakened

[Explore](2026-10-23_01_explore_lane_shifted_partial_checks.md) proposes G=P data outputs per group with A SIMD residue planes. For each disjoint K chunk t:

    U[i,a,t] = sum_(k in S[a,t]) W[i,k]*x[k]
    Q[j,a,t] = sum_(k in S[a,t]) R[j,k]*x[k]
    R = C*W, C rows = ones and i=1..G
    H = [C | -I2], s[a,t] = C*U_received - Q_received

Data semantic plane a executes on physical index a; its matching checks execute on pi(a)=a+1 modA, with both R and x permuted together. P/Q checks use distinct PUs. A single physical defect can damage a data value in plane b and one check in another plane, but at most one augmented coordinate in each observed plane. Correct each plane before reduction.

The exact construction survives [Stress](2026-10-23_02_stress_partial_merge_and_tolerance.md), conditional on complete ownership, correct sources, retained observations and healthy exact combining. Its new information is 2A partial syndrome scalars per group, not two global checks for the whole GEMV.

For P8,A16,M=K4096, G8 gives 512 groups,1,024 stored R rows,20,971,520 useful coefficient terms and 81,920 partial-result scalars for one full-K boundary set. R16 coefficient payload is 8MiB;32-bit partial payload is 320KiB. These exclude packing, physical granules, audit/protection, widened computation and commands.

Stress falsifies three shortcuts, not the stated exact theorem:

- Corrected partials sent through a reused bad final accumulator can become a two-coordinate final error. Its all-zero-source accumulator-LSB-stuck-one example returns (y1=1;P=1,Q=0); naive final SEC changes healthy Q to1 and passes a wrong valid codeword.
- Unchanged local tolerance does not compose. One fixed bit-low accumulator can produce residual(-1,-1) in every disjoint chunk. Local tau1 acceptance leaves final residual(-B,-B) after B chunks, with no local trigger.
- Reducing before decoding discards the separating information and permits Explore's wrong-valid SEC witness.

All three use one fixed computational proxy and ordinary control; the first/third violate explicit mapping/order premises, while the second concerns the OPEN numerical publication contract. They are not native defect-rate observations or FP task-quality measurements.

## 3. Prior work and standards — facts versus proposals

**Literature facts.** [Chen–Dongarra, §§2.2–2.3](https://www.cs.ucr.edu/~chen/papers/tpds2008.pdf) distinguish final checksum relations from schedule-specific intermediate invariants, including an outer-product invariant. Their recovery setting is fail-stop processes with location support; it does not prove arbitrary permanent MAC-error correction here.

[AME-PIM, §§2.1–2.3,3.1,3.2.5](https://arxiv.org/html/2604.27808v1) supplies a reduction-free outer-product execution precedent on a described16-lane FP16/eight-PU HBM substrate. It describes lock-step execution, a two-instruction operand broadcast, and unavailable native widening/comparison/cross-lane reduction in that datapath. Those are implementation constraints and dataflow precedent, not PIEC reliability or precision results. Its performance figures are not imported.

[Wang, IEEE TC1994, §I/Definition2](https://msuweb.montclair.edu/~wangd/Reprints/IEEE-TransComp1994Vol43No9.pdf) distinguishes exact diagnosis from finding a suspect set containing the faults while potentially sacrificing healthy resources. Its PMC network tests/topology do not establish an arithmetic alarm-to-lane inference. The suspect-residue proof below is our deduction, without a novelty claim.

**Standards boundary.** [OpenMP5.2 §5.5.6](https://www.openmp.org/spec-html/5.2/openmpsu50.html) leaves reduction combination order unspecified and does not guarantee bit-identical results across executions. This matters for any parallel host comparator: specify arithmetic/order rather than assuming an unchanged numeric profile. OpenMP is not the PIM ISA or a guarantee about this device.

All constructions, bounds and comparisons below are proposals/deductions. No source is credited with their exact physical-owner proof.

## 4. Alternative A — one shifted check and alarm-directed healthy replay

### Detection supplies enough location information for routing

Use G=P data rows and just the pre-encoded sum R[k]=sum_i W[i,k]. Data plane a uses (p,a), while its sum-check partial uses (pC,pi(a)), pi(a)=a+1 modA. Jointly pack the original R and matching x residues. Preserve the complete owner/capture assumptions through every limb, staging operation and return.

For the one fixed defective lane d=(p,b), any semantic plane has at most one erroneous augmented coordinate. With H1=[1,...,1,-1], every single column is nonzero. In exact arithmetic:

    s[a] = sum_i U_received[i,a] - Q_received[a]
    s[a]=0  => no numerical error in this plane, within the qualified family
    s[a]!=0 => b is in B[a]={a,pi(a)}

The nonzero residual cannot tell which data row or whether the check was damaged. It nevertheless excludes every other physical SIMD index across ALL PUs. For A>=3, choose c outside B[a]. All lanes(p,c) are then healthy under the global sole-lane model.

Recompute **all G data partials for the alarmed plane** on index c, from fresh verified original W and matching x, and replace the old tentative plane. Do not use r1 to guess a row. For cyclic pi, c=rho(a)=a+2 modA works for every a. A vector rerun may calculate several planes together, but select only the destinations certified for the actual alarmed planes; other returned lanes can remain faulty. An arbitrary fixed-point-free pi with two-cycles does not justify rho=pi².

This is extra execution/information, so it does not evade the checksum-only unknown-correction bound. No exact physical PU diagnosis, injected fault label, assumed healing or gold output is needed by the runtime recovery rule.

### Required protocol and boundaries

Source authority must first exclude a W/R-cell episode before a numerical alarm is used as a MAC-routing warrant. With a damaged W bit and healthy MACs, replaying the same damaged source can reproduce a wrong result; an alarm is not a storage-write warrant. Keep the conservative original-reference/raw/freshness gates. Routing/replay remains tentative until required source observations through its last source use have drained; a later qualified source repair invalidates the retained warrant and dependent results.

Retain the original nonzero residual and current owner map. The complete replay must avoid the suspect path during preparation, accumulation, limb reconstruction, load/copy and return. Merely moving the last MAC to c is insufficient if an earlier faulty staging operation fans out its corrupted operand. If a repacked image is another faultable resident W/R source, its actual bits and captures need original-reference coverage too; otherwise copy/retained-buffer integrity must be explicitly healthy/protected, charged and OPEN. Auditing only original W cannot certify a newly corrupted alternate image.

A check-only error leaves the old check wrong even after all data have been replayed. The counted data-only route therefore **retires that old check** under the qualified routing warrant and accepts the complete newly proved healthy data plane. A temporary check may be derived in the healthy verifier from those proved-correct values; this does not re-encode canonical R or authorize a write. That regenerated temporary sum adds no recovery authority: the original alarm and complete healthy replay supply the warrant. Alternatively replay R*x too, charging G+1 rather than G dots per plane. Do not claim a zero-H recheck against an unchanged bad check.

At most one qualified replay per alarmed plane is needed in this exact model. Missing source authority, mapping, width or unaffected route means bounded DUE; identical retries are not a fallback proof. The final combine remains the baseline's healthy/protected wide boundary, unless Alternative C is separately established.

### Storage and recovery ledger

For P8,A16,G8,M=K4096 and one full-K boundary:

| Quantity | A: one check + replay | Baseline: shifted r2 |
|---|---:|---:|
| Groups / stored R rows | 512 /512 | 512 /1,024 |
| R16 coefficient payload | 4MiB | 8MiB |
| Clean useful coefficient terms | 18,874,368 | 20,971,520 |
| Initial partial returns | 73,728 scalars | 81,920 scalars |
|32-bit initial useful partial payload | 288KiB | 320KiB |

A single lane can affect at most two planes per group: its data plane b and, when its PU hosts the check, plane b-1. With K divisible by A, the loose data-only replay bound is 2MK/A=2,097,152 useful terms, making total useful terms at most 20,971,520.

Rotating pC(g)=g mod8 tightens this for 512 full groups: at most 512 data-plane plus 64 check-plane alarms,576 planes. Data-only replay then adds at most 1,179,648 useful terms, total20,054,016. Selected returns add at most 4,608 data scalars/18KiB, yielding 306KiB useful returned payload.

**Those bounds are not native work or latency.** One selected-plane retry may issue full SIMD vectors. A full-vector replay in every group executes up to another MK=16,777,216 physical lane-term slots, even while only a small subset is useful; data/check/replay may require three phases instead of two. Invalid-lane returns must be discarded. A fully retained alternate W8 layout costs another 16MiB and erases the4MiB R saving. Streamed packing requires real reads/writes, scratch, vector padding, barriers and current mapping. No independent-alarm or rare-retry assumption is valid for a permanent lane.

For multiple chunks, alarm opportunities and returns multiply; K partitions with unequal residue sizes need sum of actual replayed n[a,t], not a blind K/A formula. First-diagnosis/coarse-set state and source/publication protection are additional.

**Failure boundaries:** A2 leaves no c outside the suspect pair. Unshifted checks can share a damaged data plane: a product-zero lane can zero both its sole nonzero data value and sum check, leaving s0. Neither case is supported. In FP, a healthy rounding residual can cause an alarm while the actual defect is dormant elsewhere; its inferred suspect set is then false. Any FP extension needs justified clean-residual/profile semantics and acceptance composition, which remain deferred. A generous unvalidated T is not that proof.

Optional set-based quarantine could exclude both suspect SIMD indices across all PUs after a qualified alarm, sacrificing two nominal slots (A16→14) and repacking subsequent work. This is not a whole-PU fault model, a native disable feature or a measured throughput result. Direct plane replay is the narrower comparator analyzed above.

## 5. Alternative B — make each final output a complete lane-owned object

Use a reduction-free outer-product layout. A physical lane accumulates **all K terms** of one data output or one check output in a group; assign G+2 augmented coordinates to distinct complete owners. Every continuation, spill/reload, operand staging, wide limb/reconstruction and last transfer must preserve this one-coordinate footprint. No corrupted lane-local staging value may be broadcast into other owners.

For D=AP complete owners, choose G=D-2 and two ordinary sum/weighted checks. Every H column is nonzero and every pair independent over exact rationals. The same global permanent defect affects at most one coordinate per group across all K updates, so exact r2 correction works repeatedly. No horizontal partial-to-final merge remains, and no precise first diagnosis or physical repair is needed for supported forward correction.

At P8,A16,M=K4096, G126 gives 33 groups, the last with 64 data outputs:

| Quantity | Shifted partial baseline | B: complete outputs |
|---|---:|---:|
| Stored R rows | 1,024 | 66 |
| Useful coefficient terms | 20,971,520 | 17,047,552 |
| Returned numerical scalars | 81,920 | 4,162 |
| Uniform R32 coefficient payload | 16MiB | 1.03125MiB |

This is 18.7109% fewer useful terms and 94.9194% fewer returned scalars. The33×128 physical slots total4,224, not4,162 active coordinates; padding/actual bursts remain charged.

For exact W8 at G126, clean P lies in[-16128,16002], Q in[-1024128,1016127], needing15/21 signed bits, byte-rounded to16/24. Packed R is 33×4096×5=675,840B,0.64453125MiB. This is a capacity example, not native FP16 execution.

Full physical R16/R24 with X8,K4096 conservatively need36/44-bit accumulators; W8 data needs 28 bits. An explicit uniform64-bit result container yields33,296B; data32/check64 yields16,912B before physical packing. Four-byte check returns are unjustified. Complete-owner serial limbs, a supported precision format or additional hardware must be specified; the cited FP16 datapath does not supply widening for free.

This is not automatically faster. It needs a different bank/column layout, input broadcast, full-K accumulator lifetime, command loops and tail handling. R must be encoded for its actual G126 grouping at correct preparation; an existing G8 reference is not reusable as a new G126 code. It uses no A-fold R replication and does not call two checks global protection for all M outputs.

A critical negative control assigns data1 and a Q limb to the same bad accumulator. With zero sources and a bit0-stuck-one proxy, received(y1=1;P=0,Q=1) has s=(1,0). Unqualified SEC changes healthy P to1 and passes wrong-valid(1;1,1). The word “outer product” cannot replace the full limb/return owner proof.

## 6. Alternative C — preserve the code through a separately owned merge

Suppose stage1 has established the **intended exact corrected partial tuples** v[b]=(U[b],Q[b]) under its qualified singleton proof. Merely H*v[b]=0, or local tolerance acceptance, does not supply that checkpoint.

For n=A*B partial blocks across B disjoint K chunks, exact linearity gives H*sum_b v[b]=0. Now place each of the G+2 final coordinate sums on a different complete physical merge owner. All n loads, updates, limbs, reconstruction and return for one coordinate stay in that owner. Sum corrected P/Q independently; never regenerate expected checks from newly received final y. Apply the existing independent H verifier after return.

The same faulty lane may damage stage1 and stage2. Stage1's qualified correction removes its earlier numerical errors; the new complete merge map then permits at most one new coordinate error, which final r2 corrects. This extends the protected exposed computation rather than assuming that all merging is healthy.

For G8,A16,B1,M4096:

- 81,920 corrected-word loads and 76,800 mathematical additions with first-term initialization; reset-zero implementations may execute81,920 additions.
- 5,120 final result coordinates. A declared64-bit container is 40KiB, because full R16/X8 aggregate bounds exceed32 bits.
- Loading32-bit partials back to the merge engine adds 320KiB **after** the baseline320KiB partial return. It is not a replacement return saving.

No extra R coefficients are stored. Transpose/scatter, reload, buffering, final verification and native wide output-contained reduction are additional. If host combining is already cheap and protected, C may lose decisively. Its strongest use is a requirement to perform faultable in-PIM merging.

Three exact scalar controls expose the boundary, all with zero W/R/x and one fixed accumulator-LSB-stuck-one lane:

1. Exact partial correction; bad merge owner handles only y1: received(1;0,0), s=(1,1), corrected to all 0.
2. Bad merge owner handles y1 AND P: received(1;1,0), s=(0,1), naive Q repair publishes wrong-valid(1;1,1).
3. Local tau1 acceptance leaves stage1 sums(y1=B;P=B,Q=0). Even with distinct stage2 owners, assigning Q to that same bad lane yields(B;B,1). B1 already has zero syndrome and wrong data; B4 has s=(0,3), and SEC produces wrong-valid(4;4,4).

Thus distinct final merge owners do not rescue an unqualified tolerant checkpoint. This is an exact-policy countercondition, not an FP quality claim or a reason to impose T0 on the user's FP design.

## 7. Six-axis comparison and larger groups

| Axis | A: one-check routed replay | B: complete-output ownership | C: second coded merge |
|---|---|---|---|
| Fault coverage | Exact singleton-per-plane detection plus certified unaffected replay; same one global permanent lane | One complete final coordinate per lane/group; removes horizontal merge | Adds faultable merging after an exact qualified checkpoint |
| Miscorrection / SDC | No r1 SEC guess; false/source-induced alarms or incomplete routing invalidate the warrant | Exact r2 singleton guarantee only; shared limbs/returns recreate aliases | Wrong-valid input checkpoints or shared merge owners recreate aliases |
| Retry behavior | One complete-plane replay, with defect fixed; missing route/evidence→bounded DUE | Supported groups correct forward; unsupported mapping/width requires qualified route/DUE | Supported new merge error corrects forward; reset/repeated same bad merge is not a proof |
| Precision / T | Exact comparator; alarm provenance and final tolerance composition unresolved in FP | Larger Q width; final-only checking avoids the unchanged local-T shortcut but does not validate FP/T | Exact codeword closure is essential; tolerance-passed partials are insufficient |
| Storage / compute | Half R rows; extra packing, source/state protection and potentially full-vector replay erase savings | Fewer rows/observations, but new layout/broadcast, full-K state and widening costs | Same R, extra corrected-partial redistribution, wide sums, final returns/check |
| Implementation complexity | Simple detector; more complex qualified recovery/source classification and return selection | Simpler final footprint proof; substantial GEMV layout/command/precision change | Smaller trusted combine boundary, but another full owner/capture/checkpoint boundary |

For the stated P8/A16 constructions, “eligible” means the exact complete-owner construction is available conditionally, not native or FP validation:

| G | Shifted r2 partials | A shifted r1 detection/replay | B complete-output r2 |
|---:|---|---|---|
| 4 | Eligible | Eligible | Eligible |
| 8 | Eligible | Eligible | Eligible |
| 16 | Ineligible | Ineligible | Eligible |
| 32 | Ineligible | Ineligible | Eligible |
| 64 | Ineligible | Ineligible | Eligible |
| 128 | Ineligible | Ineligible | Ineligible |
| 256 | Ineligible | Ineligible | Ineligible |

A and baseline require at most one data row per PU/plane, so G<=8. B's maximum is 126 because the two faultable checks also need owners. Larger G requires more equations or genuinely different information. G4 remains a reference, not a selected cheap design. The LP6 complete-output D32 comparator retains its separate G30/274-total-check-row example; HBM partials are not automatically that mapping or D128.

Screened out as a drop-in numerical cure: modular/residue P/Q. An error multiple of the modulus is invisible; exact recovery needs a declared injective range/modulus product. Residues of an ideal dot product do not automatically certify rounded FP8 execution. No new modulus, raw-GF check or threshold policy is advanced without matching native expectations and costs.

## 8. Recovery, publication and experiment discriminator

All options preserve output correction versus source repair. Keep independent original references, conservative raw PRE/POST and full post-repair FINAL validation, neighbor preservation, the bounded one-write/one-patch accounting and fresh affected-E replacement. R is numerically consumed: qualified R repair invalidates check consumers and requires fresh corresponding computation. Do not rebuild R from dirty W, infer storage-write authority from a numerical decoder, or reset the recurrence budget.

Do not repair Stress's local-T problem by silently choosing a new runtime tolerance. A sum of B accepted residuals can reach B*T. Carrying residuals to a final aggregate gate or preallocating static stage scales are possible contracts, but neither automatically preserves partial correction eligibility or output quality. Any FP port must define the one-T publication semantics, healthy residual bounds, rounding/order, profile and unsupported evidence; calibration/quality remains user-DEFERRED.

**Report-only next discriminator; no queue mutation or job approval:**

- First produce the smallest actual packing/ownership/width receipt for A's alarm→safe-index replay, B's complete-output path, and C's final merge. Use the same sources, tentative-publication gates and globally fixed defect. Mark unsupported interfaces OPEN/UNAVAILABLE; do not simulate them into existence.
- A must include check-only alarms, masking, raw-cell alarms blocked from MAC diagnosis, A2/no-route, full-vector padded work, duplicated versus streamed W layouts, and faulty staging/invalid-lane return negatives. It advances only if real packing/state/transport retains an advantage over8MiB R and direct r2 correction.
- B must retain every K update and all check limbs in the correct owners, including tails/spills/readout. It advances if native layout/precision costs preserve the reductions in rows/returns; the shared-Q-limb witness must remain ineligible.
- C must reproduce the exact, shared-owner and tolerant-checkpoint controls above. It advances only if an actual faultable merge is required and its extra transfer/width cost beats the existing protected combine.
- Compare physical allocation, native commands, full transfers, useful versus padded work, retained/diagnosis state, fresh source capture, supported correction, wrong publication and bounded DUE. A zero post-correction H residual alone is not success.

Any future bounded CPU graph check can begin with G8/A16/K32 and one/two groups, a 120s/512MiB/10MiB/one-worker stop cap, runtime UNKNOWN. This is not execution approval for a new server/native/FP campaign. Latest EXP-20261022-01 stays PROPOSED; it concerns the older destructive PuM gate, not approval or implementation of this new HBM recovery path.

## 9. Checks actually performed

Small isolated JavaScript arithmetic/support checks ran; no repository engine, native simulator/device, server/GPU job, FP8 codec, threshold calibration or benchmark ran.

- **16,384 structural cases:** P8/A16, all 8 rotating check-PU positions,128 fixed physical lanes and 16 semantic planes. Every permitted footprint was singleton; all 1,152 potentially affected plane cases put the bad index in{a,a+1}, with a+2 outside it.
- **768 deterministic scalar episodes** tested A over M16,G8,A16,K32, two groups per episode and one fixed bad physical lane throughout. Modes: product0 and accumulator bit0 forced low/high after reset and every update. Partitions: [0,32) and [0,7),[7,19),[19,32); global k mod16 defines residues even at nonaligned cuts.
- Fixture, zero-based g/i/k: W[g,i,k]=(((i+1)*(k+3)+5g) mod11)-5, x[k]=(k mod5)-2. R was correctly encoded before exposure. Runtime used only actual returned tuples, the nonzero sum residual and c=a+2; all G alarmed data partials were replayed through the actual selected scalar owner. Independent gold served evaluation only.
- **0 final-data mismatches**,2,101 replayed plane blocks;82 episodes had no numerical alarm, including masked defects. These are deterministic model receipts, not independent physical fault samples, performance or a universal sampled-zero guarantee. The checker, source delivery, retention and final combine were ideal boundaries.
- Recomputed the M/K storage, useful-work, selected-return and merge counts above. Independent reviewers checked the complete-output rank/width argument, set-based replay proof and coded-merge positive/negative controls.

The model's scalar MAC resets to0 (forced1 for the high-bit mode), iterates all actual selected k including zero products, applies product0 or bit force only on the fixed owner, and retains every returned value independently. For each nonzero r1 residual it replaces all data with fresh MACs on c; it retires the old check. Sum corrected/accepted disjoint data partials in the healthy verifier. This describes a reproducible arithmetic model, not actual lane permutation, source auditing, native transfer/widening or an FP implementation.

The linked calculator/CSV were read, not executed. Earlier DONE integer campaigns and their model-specific evidence remain preserved; their results are not rerun, pooled with these checks or promoted to native validation.

## 10. Source ledger and main handoff

All source-repository fetches used main. No unrelated historical-report sweep was made. Optional inputs were CURRENT-linked notes/calculator/CSV and targeted queue sections; unchanged older handoff/workflow blobs were reconciled with the already read bodies. External lookups were targeted primary literature/standards.

| Source | Main blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.8 | 79f926aaae31be691022e9362921df1bd0ceb633 |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | d2d0df3c55fd157319e4077a09a18f5a6c3c4fef |
| 00_core/ROADMAP.md | 79a6bbaeaa66b7ac23f359ceff3992826ca67351 |
| 10_workspace/CURRENT.md | 67393849cd80a6bfabe4a236da8ced7a77661a73 |
| 10_workspace/nightly/2026-10-23_01_explore_lane_shifted_partial_checks.md | cf62d3d5f6818c4bb3df24d24dc8e0205325b8cd |
| 10_workspace/nightly/2026-10-23_02_stress_partial_merge_and_tolerance.md | a8f269f05cd153223b3e80de07469e02c38a4589 |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse.md | f243951f46fc3e5c1086c38c64171e80a7d6be5c |
| 10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md | 01e7b48026b26195fd7e475be78742367e6220a6 |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse/calculate_bounds.py | 9bf79e9e7f343d26663ba6868d84a85f0cd2b6b8 |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse/bounds_N16.csv | 0a71b27e079553dddf265ae9951ee45a6c6fdd83 |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | f76965787673eabe286072f415fd53c2c9497490 |
| 10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md | 0242cab5d7eefde128060961e0256f57f00d626b |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 30_experiments/QUEUE.md, headings/latest EXP22 body | d86b58a8883b12bde9db1c0433884f091eba790c |

Only this dated report is written directly to main. Context/core, CURRENT, queue, completed evidence and scheduler remain unchanged. The task verifies the resulting commit, sole added path and exact main readback before claiming completion.
