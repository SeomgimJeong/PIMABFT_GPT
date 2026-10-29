# 2026-10-30 synthesis — selecting g,L with a finite external corrector

Night: 2026-10-30 Asia/Seoul; scheduled trigger2026-10-29T21:29:17.739Z. Repository SeomgimJeong/PIMABFT_GPT, **main**; initial read head `4dc117c63719bdeda85ec06d7bcbec08fa93438a`. COMPLETE coverage of today's [Explore](2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md), [Stress](2026-10-30_02_stress_external_service_selection.md) and [Alternatives](2026-10-30_03_alternatives_nonuniform_checkpoints_and_batched_service.md). All probability/cost rows below are **MODEL**, not new functional/native results.

## Decision first

**The uniform g,L table survives, with resource-dependent recommendations.** Use completed-term checkpoints and a healthy **separate** corrector at INT/T=0/no PIEC retry. Prefer the least costly feasible operating point after charging width-dependent normal verification, actual alarm/repair work, link/buffer limits and final drain. Neither fewer calls nor lower PuD arithmetic alone selects the winner.

At the transferred9.2e-5 MAJ reference, only the tiny8×16 QEC g2/L1 row reaches the declared whole-radius0.99 target; neither larger shape does in the fixed grid/model. At lower p, the table yields useful TEC/QEC or SEC/DEC alternatives. Static nonuniform windows spend spare model margin on modest traffic reductions. Batching/group-local service can materially change the ranking without new codes.

**One next task only:** [EXP-20261030-01](../../30_experiments/QUEUE.md), HIGH, **PROPOSED**, formalizes D28's already-requested residual/return-and-callback accounting on one immutable existing TEC case. A targeted provenance lookup found that this case is **signed M4,G4 with fresh-reset L4 segments**, unlike the table's UINT8 live-prefix program. Reuse it for scoped actual residual/service evidence; do not relabel it as validation of the analytical table. No new job was run or approved tonight.

## 1. Authoritative scope and evidence state

RESEARCH_CONTEXT v0.17/D27 makes **M outputs, N inner-product terms, g data outputs/group and L completed terms/checkpoint** the immediate variables. T>0 is deferred. PuD does y=Wx and z=Rx with original R=CW; external logic forms/checks/decodes the tuple. Healthy external verification/capture/repair is an explicit reliability boundary with finite cost. Existing OD-ECC is not assumed to supply ABFT.

D28 retains exact outcomes and adds final residual quality, return yield and eventual model accuracy/PPL. E2=1% and accuracy drop0.5%p are proposed search points, not verified tolerances. Bit frontiers, Pascal/CRT/cones and PuD-internal correction are secondary; the October29 proposal's full package is not a prerequisite. PIM61+3 and existing native-C2M RAW/XOR-ECC versus same-MIMDRAM adapter work remain separate with their prior approvals.

Published pilot evidence remains17,234 completed jobs/763,932 heterogeneous records, not a pooled physical BER denominator or zero DUE/SDC claim. EXP27-02 is BLOCKED with completed proxy/functional subgates, capped native builds and unresolved4.473% cost disagreement; EXP27-03/04 are PARTIAL with remaining approved scope; EXP28-02 is analytical DONE; EXP28-01/29-01 remain PROPOSED. No status is reset or promoted.

## 2. Standalone conditional selection table

Fixed reference: **UINT8 W/x in0..255; positive moment C[j,i]=i^j, i1..actual group size,j0..2t-1; r=2t; square-padded per-role multiplication and full live-prefix accumulation**. Independent per-active-bitline MAJ events, independent absorbing symbol cones, exact supported decoder and complete healthy restoration are assumed. Per-role precision contexts and physical source tiling are MODEL/OPEN. The objective P_radius is whole-GEMV probability that every group/window remains within t; it is not actual exact acceptance, DUE, wrong acceptance or quality goodput.

Within each strength Explore minimized PuD arithmetic, then request count, then preferred radius margin among count ties. The following are starting points before finite external cost. A dash means no qualifying profile among g2/4/8/16 and completed-term partitions represented by the model, not hardware impossibility. M8/g16 is the same actual eight-output group as g8.

| M×N | MAJ p sensitivity | SEC g/L; P_radius | DEC g/L; P_radius | TEC g/L; P_radius | QEC g/L; P_radius |
|---|---:|---|---|---|---|
| 8×16 | 9.2e-5 | — | — | — | 2/1;0.9952212 |
| 8×16 | 1e-5 | 8/1;0.9909033 | 8/4;0.9943227 | 8/6;0.9958517 | 8/8;0.9916110 |
| 8×16 | 1e-6 | 8/16;0.9985606 | 8/16;0.9998997 | 8/16;0.9999871 | 8/16;0.9999973 |
| 256×64 | 9.2e-5 | — | — | — | — |
| 256×64 | 1e-5 | — | — | 8/1;0.9956031 | 16/1;0.9970776 |
| 256×64 | 1e-6 | 4/1;0.9916151 | 16/8;0.9921156 | 16/16;0.9946286 | 16/22;0.9950101 |
| 4096×4096 | 9.2e-5 | — | — | — | — |
| 4096×4096 | 1e-5 | — | — | — | — |
| 4096×4096 | 1e-6 | — | — | 16/1;0.9982240 | 16/4;0.9906252 |

The medium anchor's best QEC L1 probability is only0.521927 at g2. Large1e-5 QEC's best near miss is0.983819747 at g2/L1, and large1e-6 DEC's best is0.986176877. Preserve these failures rather than substituting a new code, ε-quality criterion or retry to manufacture a pass.

### Width and storage contract

For actual group size a, S_j=Σ(i1..a)i^j, b_R,j=bitlength(255S_j), A_d=bitlength(65025N), A_j=max(2b_R,j,bitlength(65025NS_j)). Widths depend on the **full N-prefix**, not L; square-product high planes are retained. Use the first r check entries in each profile.

| Profile N,g | Data ACC bits | R bits j0..7 | Check ACC bits j0..7 | Full-return syndrome maximum |
|---|---:|---|---|---:|
| 16,2 | 20 | 9/10/11/12/13/14/15/16 | 21/22/23/24/26/28/30/32 | 33 signed bits |
| 16,8 | 20 | 11/14/16/19/22/24/27/30 | 23/28/32/38/44/48/54/60 | 61 |
| 64,4 | 22 | 10/12/13/15/17/19/21/23 | 24/26/27/30/34/38/42/46 | 47 |
| 64,8 | 22 | 11/14/16/19/22/24/27/30 | 25/28/32/38/44/48/54/60 | 61 |
| 64,16 | 22 | 12/16/19/23/26/30/34/38 | 26/32/38/46/52/60/68/76 | 77 |
| 4096,16 | 28 | 12/16/19/23/26/30/34/38 | 32/36/39/46/52/60/68/76 | 77 |

The full eight-row maxima are not the decoder's entire intermediate bound; use multiprecision or prove every locator/elimination operation. A physical COMMON layout with different returned data width needs its own bounds. Healthy-range slicing cannot inherit full-word state semantics.

| Shape/p; candidate | Extra packed R/W | PuD MAJs | AP/AAP role work | Calls | Capture bytes, each field rounded |
|---|---:|---:|---:|---:|---:|
| 8×16/9.2e-5; QEC2/1 | 625% | 385,528 | 1,080,600 | 64 | 2,176 |
| 256×64/1e-5; TEC8/1 | 165.625% | 21,849,440 | 61,019,968 | 2,048 | 108,544 |
| Same; QEC16/1 | 154.688% | 27,849,568 | 77,481,856 | 1,024 | 103,424 |
| 256×64/1e-6; SEC4/1 | 68.750% | 9,197,696 | 25,873,024 | 4,096 | 77,824 |
| Same; DEC16/8 | 54.688% | 10,363,744 | 29,034,432 | 128 | 8,576 |
| Same; TEC16/16 | 98.438% | 16,985,696 | 47,402,912 | 64 | 5,248 |
| Same; QEC16/22 | 154.688% | 27,849,568 | 77,481,856 | 48 | 4,848 |
| 4096²/1e-6; TEC16/1 | 98.438% | 17,759,184,128 | 49,516,487,168 | 1,048,576 | 103,809,024 |
| Same; QEC16/4 | 154.688% | 28,890,756,352 | 80,335,937,536 | 262,144 | 30,932,992 |

These are full planned attempts, arithmetic/movement counts rather than measured cycles. Capture excludes headers/native alignment and source-tile transfers. R/W excludes workspace/metadata. For8×16,p1e-5, SEC/DEC/TEC/QEC use58,279/99,237/169,009/275,659 MAJs with16/4/3/2 requests and496/160/156/134 bytes; atp1e-6 each uses one request and31/40/52/67 bytes. Source tiling is separate from L: g16 QEC's38-bit source needs2432 rows forN64 before workspace, exceeding1024. Do not infer physical feasibility from spare columns; parameterize source movement while keeping the analytical table usable.

## 3. What survived the night

**The exact, conditional mathematics survives.** For each real row group/window, u_i=ell*mul_i+(ell-first_window_indicator)*add_i, q_i=1-(1-p)^u_i. Poisson-binomial mass through t gives B_window; multiply all B in log space. First-add omission occurs once per dot. Both tails count: N64/L22 is22/22/20; M10,N18,g4,L5 is groups4/4/2 and windows5/5/5/3.

Within this fixed absorbing/no-extra-repair-exposure model, L1 refines any coarser partition and maximizes radius coverage. If L1 fails for g,t, coarsening cannot rescue it. M raises group count; N raises exposure and sometimes width. A fixed fraction L/N is not a reliability-preserving rule.

External health and exact support<=t correction remain legitimate baseline assumptions. They need frozen group/prefix identity and committed restoration before future consumption. They do not imply free external service, a native decoder or actual out-of-radius outcomes.

**The following extensions were falsified or restricted.**

- Fewer requests does not imply less normal verifier work. The medium TEC/QEC pair performs98,304/131,072 direct Cy coefficient terms, despite QEC having half as many calls.
- Fewer requests does not imply fewer alarm/repair branches. Stress derives17,609.647 versus27,355.651 supported-path branches for the large TEC/QEC pair, each conditioned on its own all-radius event. This is a sensitivity, not actual unconditional time or matched-population measurement.
- Q>t is not automatically DUE or harmless check-only damage. The known moment node1 all-ones alias lets t+1 check-only errors be decoded as a t-sparse alternative that overwrites healthy data and reaches a different valid codeword. Healthy external T0 logic cannot distinguish it by repeating the same H.
- Asynchronous callbacks cannot write an old corrected prefix over newer progress. The barrier premise excludes that implementation: group waits until the matching corrected state is committed. A coherent old codeword is still the wrong prefix.
- Radius violation probability and affected-group fraction do not bound residual magnitude or model quality. Same-output cancellation is valid; averaging signed residuals across outputs/trials is not an error metric. Yield must remain visible.

No counterexample defeats all the stated exact-code/healthy-capture/frozen-prefix/restoration premises. Actual propagation, masks, widths, source layout and transport/repair exposure remain conditional. PuDGhost9.2e-5 is a previously sourced transferred MAJ3 sensitivity; IID/absorbing MIMDRAM transfer and MOV health are declared assumptions, not calibrated facts.

## 4. Three ranked candidate directions

### 1 — Cost-aware uniform completed-term policies

Keep the existing coefficient/arithmetic baseline and the table first. At256×64,p1e-5, TEC8/1 is the lower-PuD-work start; QEC16/1 offers higher radius margin and fewer requests. With per-profile normal external work α_T/α_Q and per-byte β, QEC beats TEC in the normal aggregate-work score exactly when

`2048α_T -1024α_Q +5120β > 6,000,128.`

Equal α gives the reported5859.5/request crossover at β0, but α_Q=2α_T removes the apparent call saving at β0. Do not replace width-dependent service with a universal constant.

At256×64,p1e-6, DEC16/8 trades1,166,048 additional PuD MAJs against3968 fewer calls and69,248 fewer bytes than uniform SEC4/1. At4096²,p1e-6, QEC16/4 trades11,131,572,224 MAJs against786,432 fewer calls and72,876,032 fewer bytes than TEC16/1. These identify parameter regions, not silicon timing.

Error work can reverse normal-only preferences: Stress's illustrative large comparison at α15000,β0 changes by -664,907,776 +9746.004*γ on each scheme's own supported completed paths, crossing atγ≈68,223.63. Actual reached outcomes, early/late stopping, patch sizes and width-specific c1 remain OPEN.

**Recommendation:** preserve both feasible TEC/QEC rows until role-dependent normal/alarm costs are supplied; retain actual exact/quality fields as OPEN rather than guessing them.

### 2 — Simple static nonuniform term windows

Spend a little existing model margin without changing C/R/precision or total PuD work.

| Shape/p; t,g | Fixed partition per group, order fixed before execution | P_radius | Calls | Capture B |
|---|---|---:|---:|---:|
| 256×64/1e-6; SEC,g4 | First2, five more2, then52×1 | 0.990095470 | 3,712 | 70,528 |
| Uniform reference | 64×1 | 0.991615100 | 4,096 | 77,824 |
| 4096²/1e-6; QEC,g16 | First5,35 more5, then979×4 | 0.990054513 | 259,840 | 30,661,120 |
| Uniform reference | 1024×4 | 0.990625212 | 262,144 | 30,932,992 |

The SEC saving is9.375%; large-QEC only0.879%. Both lose radius margin, and the large saving is too small to imply a robust hardware gain. Seven length2 windows for every SEC group or40 length5 windows for every large QEC group fail0.99 in tested neighboring partitions. More aggressive per-group heterogeneous schedules consume nearly all model margin for tiny further savings; rank below these simple points.

Against the mixed SEC plan, DEC16/8's equal-service crossover becomes3584α+61952β>1,166,048 (α>325.348 atβ0). Thus the static partition expands SEC's cost-preferred region, not necessarily its actual-goodput region. No global optimum over arbitrary schedules is claimed.

### 3 — External service organization within the same code

Batch compatible **independent** ready group tuples, preserving every group's equations/status/identity. Fixed dispatch can be amortized; payload, Cy arithmetic and repair remain. Flush tails/bounded wait and charge finite buffers. With Alternatives' illustrative F10000/batch and100/Cy term, batch4 reverses the medium normal-score preference from QEC to TEC. This is a parameter demonstration, not hardware timing.

Group-local blocking can overlap independently schedulable contexts while leaving each group frozen until matching commit. The report's toy FIFO example changes the global-barrier preference, but independent mats, x access, scratch and ports are additional requirements. If the actual mat is indivisible SIMD, use its real barrier. Do not speculate beyond unchecked prefixes.

An exact triangular Stirling/Horner normal-verification filter is a subordinate service implementation, retaining zero-test equivalence and the original decoder on alarm. Reported nonunit constant multiplies fall35→13 (TEC) and105→26 (QEC), with unchanged add totals and some wider transformed words. No check sparsity or old alias disappears; alarm inversion/buffering and exact bounds are charged. It is not a new required campaign.

## 5. Selection rule with finite service

For a named M,N,p, code/word contract and target:

1. Compute widths, full arithmetic/source/capture counts and P_radius using actual last group/windows. Screen failing g,t atL1 only within the declared model; retain feasible uniform and simple mixed Pareto rows.
2. Attach profile-dependent normal c0(g,r,width), actual alarm/correction service c1, capture/ingress/ACK/repair/writeback stages, source tiles and finite E engines, links and buffers. Unknowns remain parameters.
3. Intersect the feasible table with the actual resource schedule. For an aligned wave of G groups and producer intervalΔ, ceil(G/E)c0<=Δ and G*payload_bits/B_link<=Δ are necessary separate bottleneck checks, not a proof for serialized stages. Group/prefix must wait for commit; final drain and backpressure count.
4. Compare total cost/latency and, when measured, exact/quality goodput on actual attempts. Do not turn a common α/γ sensitivity or aggregate MAJs into elapsed native cycles. If nothing survives, name the binding model/resource constraint.

For medium TEC8/L1 versus QEC16/L1, E1 normal engine thresholds are c0/τ<=1/32 versus1/16, with logical ingress12512 versus12000 bits/τ. Large TEC16/L1 versus QEC16/L4 requires c0/τ<=1/256 versus1/64, and182528 versus54848 logical bits/τ. τ is the **layout-specific producer term time**, OPEN; it cannot be equated across arms from aggregate work. Headers, bytes, variable service and real overlap tighten these checks.

All selected rows currently have **actual exact/DUE/wrong-accepted, E2 tails, P(return), P(quality|return), P(return and quality), Δaccuracy/ΔPPL and native timing OPEN**. These missing measurements do not prevent the conditional table above.

## 6. Highest-information next task and a resolved reuse conflict

**EXP-20261030-01, PROPOSED**, records one existing TEC profile's actual residual/return and callback/service accounting. It formalizes the current queue's unnumbered D28 §8-A task, rather than opening multiple proposals.

A narrow lookup of the EXECUTION/QUEUE-linked frozen run manifest/config and one profile resolves the next-task identity:

`pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027`

- M4,N16,g4,L4,t3,r6, signed INT8 W/x, positive moments, dense seed20261027, T0/no retry.
- Source role bits8/8/8/8/10/12/13/15/17/19, uniform source/mat execution, declared product27/ACC29. Full signed29-bit returned tuples need direct syndrome32/33/34/36/38/40-bit bounds; later intermediates need independent bounds or BigInt.
- Saved backend `PuD_PROXY_DESTRUCTIVE_SCALAR_BITLINE`, N_op=135680 (data54272/check81408), four33920-site segments, M0 N_ref31744. Symbols and primitive events are different counts.
- Checkpoints are `numeric_prefix_segment_fresh_reset`, not cumulative live prefixes. All four segments run even after DUE, with publication withheld. Their clean data sum is[14893,-8637,-4643,-32786]. The saved whole reference matches that sum.
- The archived run config's historical APPROVED_NOT_RUN string is not current execution status: manifest is DONE_PILOT, whole request PARTIAL. Profile identity, widths and state semantics are preserved; no result pooling with UINT8 live-prefix or integer-RS.

The queue supplies exact hashes and output contract. Re-analyze retained data first, selecting at most one unique F0 and the first min(100,available) trials per f1..10 in frozen ID order for that **one seed/profile**, <=1001 total. Preserve original sites/derived RNG seeds, with actual missing counts; no fresh sampling. If raw vectors were not retained, a bounded exact replay of those same trials can follow daytime approval only when frozen inputs/sites/code suffice. If they do not, publish the gap and precise replay requirement and stop. No summary-count reconstruction of residuals.

Fault unit is one active-bitline MAJ sense result, including data/check arithmetic; flip once and consistently overwrite all three TRA cells, persisting until real overwrite. No output XOR or per-read reinjection. Non-MAJ copy/MOV p0 is explicit, and healthy external correction is the chosen boundary. Keep reached repair exposure separate if actual PuD MAJs implement it.

Require actual syndrome/status, offline F/Q, candidate/magnitude/miscorrection, returned flag/DUE, exact partition and final e vector or lossless replay reference. Report E2 only with a valid nonzero norm; use absolute L2/RMS/Einf for zero reference, plus p95/p99/max/high-bit/sign/concentration and sample sizes. Wrong accepted retains its exact label even when numerically tolerable. Numeric ε columns0.1/0.5/1/2/5% remain offline proposed budgets; no accuracy/PPL or99% claim from these records.

The same instrumentation separates fixed setup, full-width normal verification, alarm decode, capture/transfer, ACK/patch, commit/merge counts/bytes/order. Ten29-bit fields give290 logical bits/40 per-field byte-rounded bytes before metadata/alignment. Missing real callback events remain OPEN cost hooks; no invented hardware c0/c1 or packet latency. Host functional timings are not native service measurements.

Resources: initial availability/reanalysis<=300s, one worker/thread,2GiB aggregate RAM/100MiB compact output; optional exact retained-trial replay<=600s additional, same caps, no builds/GPU/RTL/native or new MC. Stop with exact missing evidence at a limit. Required future output:
`30_experiments/runs/EXP-20261030-01_residual_callback_accounting/<unique-run-id>/`,
including immutable provenance/selected IDs, mismatch/availability receipt, checkpoint and final quality tables/lossless residuals, callback service/bytes, count/merge controls, parametric selection and limitations.

**What changes the decision:** large accepted residual/high-bit tails block treating radius exceedance as benign quality loss; small residuals justify only a scoped subsequent tolerance question. Dominant fixed dispatch supports batched-service sensitivity, while width-dependent Cy/alarm work can remove QEC's call-count advantage. A single signed tiny case cannot validate large UINT8 rows, native timing or a universal tolerance. Success means an auditable residual/return-and-reached-cost receipt, including negative/gap results, not a fabricated BER target.

## 7. Potential paper claim or figure, only if validated

A shape-dependent g,L operating map could show conditional radius feasibility plus measured exact/quality goodput and finite corrector-resource regions. A traffic/work Pareto plot could compare uniform and simple mixed partitions at matched targets. A normal-versus-alarm service breakdown could establish when batching or correction strength changes the ranking. These become hardware claims only after actual widths/state semantics, trace/placement and finite service/cost are validated; numeric/model-quality claims also require measured residual distributions, yield and the same clean quantized model baseline. Tonight supplies conditional analysis and one precise next task, not physical99%, native superiority or CONFIRMED proposals.

## 8. Verification, provenance and limits

This pass read all three current-night reports completely. Context/core/workflow were freshly fetched from main; unchanged paragraphs were reconciled by exact text identity against the prior complete read and all changes read. CURRENT and both focused active notes were read fully. Directly CURRENT-linked October28 analysis/reproduction and October27 execution were freshly fetched and exactly matched prior full-read bodies.

The targeted run manifest/config and **one** profile lookup was necessary to resolve the proposed reuse conflict (M4/signed/fresh-reset versus an assumed live-prefix calibration). Directory metadata located that exact profile; no large plan, raw archive, aggregate outcome table, source checkout or other historical chain was read. Config blob is `8413ae01193c4a6d03de21a11c5e9b13c90cbeb4`; profile/manifest are below.

Bounded new checks here independently rebuilt **five selected** model rows: medium uniform/mixed SEC, medium TEC/QEC, and large mixed QEC, including BigInt widths, tails, MAJ/request/byte counts and stable Poisson-binomial products. They reproduce the reported values. Also summed the four saved gold segments and derived the six signed29-bit-return syndrome bounds. These are deterministic mathematical/metadata checks, not new injected trials, actual decoder replays or hardware service results. The predecessors' exhaustive-L/minor/FIFO/transform checks remain attributed report evidence rather than reruns here. No empirical CI belongs on deterministic model arithmetic.

| Input read on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `c6e3608dc595650099955edf65b9580dea58b4a0` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `538d9f2aee5916cccd38c34bdc8d8519f20d5e1e` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `1e747a4e082cd4d88c70d98971dc24685a7e3eb1` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `6777ab564a98e2c0e20c2c237119af408322255e` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `5468f30a3b506b56259b4b8907baa2689b705764` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `69dec53e1cbead71320bf5e7a7091b7b32bae0e3` |
| [10_workspace/nightly/2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md](../../10_workspace/nightly/2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md) | `0d7f0d4b9ea83a5a4082c24da150788ccf9a48be` |
| [10_workspace/nightly/2026-10-30_02_stress_external_service_selection.md](../../10_workspace/nightly/2026-10-30_02_stress_external_service_selection.md) | `c39e5342bd9e3a2ec0e8760e245c2bfb2dfe22c1` |
| [10_workspace/nightly/2026-10-30_03_alternatives_nonuniform_checkpoints_and_batched_service.md](../../10_workspace/nightly/2026-10-30_03_alternatives_nonuniform_checkpoints_and_batched_service.md) | `9d726c3ac9e0e6310e925b5755d25962b55c0729` |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](../../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | `b10e1b8f72d1ed32b950be7f3c62569179362c31` |
| [10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md](../../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` |
| [10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md](../../10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md) | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` |
| [30_experiments/2026-10-28_pudghost_ber_analysis/README.md](../../30_experiments/2026-10-28_pudghost_ber_analysis/README.md) | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` |
| [30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md](../../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md) | `e187d1780bde61d06816957a2b3d4bc7e8078184` |
| [30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/manifest.json](../../30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/manifest.json) | `1c49f4828a3ad3f29bedfe3888c058a365d122be` |
| [30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/profiles/pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027/profile.json](../../30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/profiles/pum_MAJ_moment_g4_M4_k16_m4_t3_dense_s20261027/profile.json) | `f5098fe6553e3b017d0136f5b0c8cdd8f6e1f777` |

Queue update is append-only and names only EXP-20261030-01 as PROPOSED. RESEARCH_CONTEXT, 00_core, CURRENT, prior results/approvals and scheduler are unchanged. No server/native/GPU/Monte Carlo campaign ran and no proposal was promoted to CONFIRMED.

**Next-day review, one item:** approve the bounded, identity-preserving residual/return-and-callback accounting slice for the frozen signed M4 TEC profile, with its fresh-reset semantic limit explicitly retained.
