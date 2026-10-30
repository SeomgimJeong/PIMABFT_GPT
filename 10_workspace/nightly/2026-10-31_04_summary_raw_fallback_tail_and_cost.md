# 2026-10-31 synthesis — raw fallback, residual tails and the cost frontier

Night:2026-10-31 Asia/Seoul; trigger2026-10-30T21:25:41.189Z. Repository SeomgimJeong/PIMABFT_GPT, **main**; initial head `b67f147696ad22af35aceb3b54e2bb1800d6d99b`. COMPLETE coverage of tonight's [Explore](2026-10-31_01_explore_raw_fallback_quality_frontier.md), [Stress](2026-10-31_02_stress_raw_fallback_sign_plane_tail.md) and [Alternatives](2026-10-31_03_alternatives_shared_sources_and_plane_priority.md). **No new fault attempts, trial replay, server/native/GPU/model execution or heavy simulation ran in this pass.**

## Decision

Keep **C/DEC/g1/L2 and B/TEC/g1/L4** as the principal measured99% numerical-quality candidates for256² synthetic_fullrange signed INT8, uniform execution and transferred IID-MAJ p9.2e-5. Neither dominates complete cost: the derived minimum-payload model gives C about2.49× less capture, but B16× fewer decoder calls. Other measured eligible points remain until actual allocation/producer/external costs establish dominance.

The key uncertainty is now **what the final residual tail contains**, not whether these named points have any measured quality evidence. C/TEC/g1/L5 has23 failures in2,000 and remains unresolved against99%; neither a universal maximum L nor intrinsic DEC superiority follows from the allocation. The next smallest task is a read-only audit of those existing records.

Added **[EXP-20261031-01](../../30_experiments/QUEUE.md), PROPOSED**, HIGH priority: reconcile all2,000 existing C/TEC/L5 attempts and attribute plane/decoder/cancellation effects only where lossless detail exists. It creates no samples and launches no new campaign. Source sharing and plane-priority schedules stay conditional proposals, not required implementations before that audit.

## 1. Current authority and completed evidence

RESEARCH_CONTEXT v0.18/D29 and latest CURRENT override older exact-only/refusal-on-DUE language **for EXP30-03**. Keep INT, exact syndrome T0, separate healthy corrector and no retry. The selected goal is whole-GEMV final relative-L2<=1% at99/95/90% probability. DUE contributes its **original received data**, not zero, a partly patched candidate, a previous clean segment or gold. Sum signed residuals inside each output before vector norm scoring. Numerical1% is now the experimental criterion; it is still no universal accuracy/PPL guarantee.

A computes full signed WX products and fresh L-term PuD segments. B captures input-bit contributions and assembles data AND checker products/segments in healthy external logic before decoding. C decodes fresh same-bitplane L-term segments and merges externally with weights1/2/4/8/16/32/64/-128. These are different arithmetic/healthy boundaries; an L value or B/C success cannot be relabeled as A's result.

**EXP30-03 DONE_BOUNDED, source-backed:**51,788 unique physical attempts and114,668 policy outputs, independent postrun audit PASS22:17:46 KST. Counts reconcile1,404 safety+3,584 pilot+4,800 refinement+42,000 heldout. Heldout contains12 protected producer configurations plus9 deduplicated M0 companions,2,000 each; four duplicate replays add no samples. Reconciled refinement fragments, original cap/failure records and exact cost-reporter repair remain preserved. The receipt reports zero new fault attempts during audit. This pass read that evidence, not all raw files.

EXP30-01 is now DONE_SCOPED:1,001 original signed M4/N16/g4/t3/r6/L4 trials replayed and4,004 checkpoints independently checked. All returned values were exact, with declining return yield at high fixed F; DUE withheld publication there. That refusal policy is distinct from EXP30-03's always-output policy. EXP30-02's QEC bitplane software/model evidence is also completed within its declared scope and healthy-external boundary; it is not the DEC/TEC raw-fallback population. Do not repeat yesterday's claim that these jobs are merely proposed.

Historical not-started or broad OPEN wording retained in context/core/request snapshots does not negate CURRENT/README's later completed bounded execution. No canonical file is changed here. Native timing/area, calibrated physical IID p, real model populations and accuracy/PPL remain OPEN. Existing PIM/C2M approvals and older partial/proposed jobs remain separate; no scheduler changes.

## 2. Measured selection table and confidence scope

All rows below are **published measurements**, not new trials: g1, synthetic_fullrange signed INT8, uniform widths, p9.2e-5, original P0 raw-DUE policy and n2,000. Pointwise bounds are one-sided exact95% lower limits for probability of final E2<=1%.

| Arm/shape | Code | L | P0 successes/2000 | Pointwise lower95 | Supported pointwise target |
|---|---|---:|---:|---:|---|
| A256² | DEC | 1 | 103 | .043614 | none of90/95/99% |
| A256² | TEC | 1 | 1468 | .717250 | none |
| B256² | DEC | 1 | 1994 | .994087 | 99/95/90% |
| B256² | DEC | 4 | 1960 | .974044 | 95/90% |
| B256² | TEC | 4 | 1996 | .995429 | 99/95/90% |
| C256² | DEC | 1 | 2000 | .998503 | 99/95/90% |
| C256² | DEC | 2 | 1996 | .995429 | 99/95/90% |
| C256² | TEC | 1 | 2000 | .998503 | 99/95/90% |
| C256² | TEC | 5 | 1977 | .983746 | 95/90%;99% unresolved |
| C256² | TEC | 6 | 1956 | .971803 | 95/90% |
| C256² | TEC | 8 | 1920 | .952023 | 95/90% |
| C1024² | TEC | 4 | 1991 | .992161 | 99/95/90% |

M1 and every named M0 companion have0/2,000 quality successes. This is observed zero, not true probability zero (one-sided95% upper≈.001496745). M0 is genuinely no-check/natural-width; M1 retains the protected trace but disables correction. They answer different overhead/effect questions. M1/P0/P1 share protected physical attempts; three policy outputs are not three independent draws.

P1 has the same observed success counts as P0 in these cells. This does not establish equal vectors, guard inactivity or universal policy equivalence. A C/TEC/L1 example has2,000 quality successes,1,999 exact outputs and one DUE checkpoint, demonstrating that DUE status, exact restoration and numerical quality differ empirically.

For C/TEC/L5, separate one-sided95% lower/upper bounds **.9837463931/.9921278596** straddle.99. It is neither positively certified at99% nor proved below99% by that upper-tail test. The two endpoints are not a joint two-sided95% interval.

Selection across candidates needs an explicit family. Explore's optional family12 covers twelve P0 lower bounds; Stress's family24 covers both P0/P1 across those cells, using alpha=.05/24. Independence between paired policies is unnecessary for Bonferroni. This stronger sensitivity does not rewrite the source's pointwise labels:

| Point | Optional family24 lower | Interpretation |
|---|---:|---|
| B256 DEC L1 | .991531 | retains99% |
| B256 TEC L4; C256 DEC L2 | .993114 each | retains99% |
| C256 DEC/TEC L1 | .996918 each | retains99% |
| C1024 TEC L4 | .989299 | pointwise99%, not family12/24-certified at99% |
| C256 TEC L5 | .979864 | retains95/90%, no99% |
| C256 TEC L8 | .945802 | pointwise95%; family lower supports90% |

These fixed lower-bound families do not cover arbitrary epsilon values, upper-bound exclusions, other populations or discovery cells. No new family-wide result is claimed for the completed broad campaign. Larger4096²/16384×4096/4096×16384 cells have64-attempt exploratory evidence, not2,000-attempt confirmation. Same-shape TEC L2/L3/L4 did not obtain heldout allocation; dimensions and g2/g4 cannot be filled by transfer or monotone interpolation.

## 3. What survived and what was falsified

**Credible within the declared model/measurement scope:**

- Valid signed fresh segments, healthy external merging and actual decoding support the named measured points. Within-radius code guarantees remain exact; unsupported errors still require actual output measurement.
- At g1, moment coefficients are all1: DEC/TEC are5-/7-value repetition codes with whole-integer majority, not bitwise voting. All support<=t fields can be corrected under exact arithmetic.
- Final quality uses e_i=sum of the returned-minus-clean contributions to output i, with signed plane weights for C. Energy includes same-output cross terms; fresh reset prevents dirty initial ACC reuse but does not force zero bias or covariance.
- Exact primary scoring is10000*sum(e_i²)<=sum(gold_i²), equality included. Zero reference needs e=0. Full arbitrary-precision square/sum arithmetic matters independently of producer/decoder bounds.

**Falsified as unrestricted extensions:**

1. Fresh reset or an in-range corrected candidate does not guarantee small final error. Stress's valid signed input W=(1,-1),x=(-127,-128) has y*=1. A one-unit erroneous C sign-plane return gives final-127, e=-128 and E2=128. Both accepted-wrong and DUE/raw tuples can do this. Wrong value1 is inside the clean C/L2 range[-256,254], so the candidate-range guard need not reject it.
2. Correction need not improve every individual attempt. For true sign-plane0, DEC(0;0,1,1,1) or TEC(0;0,0,1,1,1,1) accepts wrong1 while raw data0 was correct. This is outside the true radius; it does not refute the measured population rate or prove these tuples occurred in the23 failures.
3. Longer L has no universal quality monotonicity. Decode-after-merge and merge-after-decode can improve or worsen small controls; actual L additionally changes carry paths, widths and faults. B and C cannot be exchanged by algebra.
4. DUE count/radius exceedance alone cannot determine residual amplitude, sign, reference norm or final success. Check-only DUE may leave data exact; a different valid codeword may pass T0. A ratio of average energies or signed mean across outputs/runs cannot certify the required per-attempt tail.
5. Fewer calls or smaller g is not automatically cheaper. g1's literal added checker coefficient storage is400% DEC/600% TEC before padding/scratch. Independent computational replicas, source movement, captures and normal/alarm external work remain.

These are bounded mathematical controls and model restrictions, not newly discovered bugs in the audited implementation, physical failure frequencies or present raw-snapshot errors. Source/control/copy/transport/external failures are outside the current healthy-boundary claim. PuDGhost p is transferred sensitivity; physical calibration and correlation remain OPEN.

## 4. Three ranked directions and their trade-offs

### 1 — Select within the existing measured eligible set using complete cost

For256² at99%, prioritize the C/DEC/L2 versus B/TEC/L4 comparison, while retaining B/DEC/L1, C/DEC/L1 and C/TEC/L1 until dominance is established. The main pair survives optional family24 selection sensitivity.

| Candidate | Decode calls | Ideal minimal packed capture | Key trade-off |
|---|---:|---:|---|
| C/DEC/g1/L2 | 262,144 | 1,474,560B | lower capture/storage, more normal checks; actual PuD additions |
| B/TEC/g1/L4 | 16,384 | 3,670,016B |16× fewer decisions,≈2.49× capture; healthy product/check merge and7 roles |
| C/TEC/g1/L5 | 106,496 | 1,019,648B |longer interval,99% unresolved |
| C/TEC/g1/L8 | 65,536 | 630,784B |eligible95% pointwise or90% family sensitivity |
| C1024²/TEC/g1/L4 | 2,097,152 | 18,350,080B |pointwise99%; separate shape and family caveat |

Payloads/calls are the predecessors' **structural model**, independently checked for the first three rows here, not newly extracted allocated campaign counters. Use all actual widths/rounding, MAJ/COPY/MOV/NOT, resets/source loads, W+R+scratch/buffers, normal+alarm service, finite link/queue/backpressure and final drain. R generation is amortized over a declared W reuse count.

For g1 C, minimal clean segment widths are8+ceil(log2 ell):9 atL2,11 atL5/L8,8 at theL5 length1 tail. They do not authorize narrowing saved wider faulty returns. B captures all8 bit contributions regardless of decoder L, so fewer B calls do not remove that traffic. A's measured L1 failures remain primary complete-product negative points; B/C cannot prove A feasible.

Keep a Pareto set until resource weights are supplied. A throughput floor max(T_PuD,physical_capture/bandwidth,external_work/service) is only a lower bound, not finite-buffer timing proof. Host simulator time is not hardware latency. Fresh segments are externally consumed/reset; no imaginary live-PuD repair ACK/writeback is charged.

### 2 — Read-only g1 source views, conditional capacity optimization

At g1, R_a=W. Canonical W256² occupies65,536B; literal W+R backing would occupy327,680B DEC or458,752B TEC. Aliasing immutable coefficient sources can reduce that **source payload** to65,536B, before extra routing/cache metadata and live working replicas. That is80%/85.7% of literal backing, not total memory/area/latency savings, and zero incremental saving if the existing implementation already aliases.

Preserve every independent producer role/MAJ event with private operands/ACC/carry/scratch and pristine source staging. Pathwise outcome transfer requires full node/state/fault-identity correspondence. Computing once and broadcasting the faulty result destroys repetition-code protection. Shared-source storage faults invalidate the healthy-source proof; no new W-cell/PIM protection claim follows. Local full R caches, repeated loads or serial ports can erase capacity or throughput benefit.

This is genuinely competitive for backing capacity under the current boundary, not a new quality improvement. It is subordinate to retained-record diagnosis and actual layout accounting.

### 3 — Static plane-priority C checkpoints, only after the tail audit

A concrete **unmeasured** comparator uses low5 planes DEC/L8, high3 TEC/L2; all-DEC at the same intervals is the ablation, with sign-only TEC/L1 as another secondary static variant. Exact T0 and original raw fallback remain; no truncation, clipping, QEC or retry.

Compared with uniform C/DEC/L2, the low5-DEC/high3-TEC structural model reduces calls262144→139264 and normal equations1048576→753664; ideal capture1474560→1055744B. But per-output contributions increase10240→11776 and additions5120→8288, with wider L8 carries and up to six checker roles to provision. Actual byte-rounded capture and physical scheduling can change the ranking.

The top three squared plane weights make up≈98.439% of sum(lambda²), but actual residual magnitudes/bias/cross terms are not equal. Uniform success counts cannot be spliced into this plan's quality probability. The Stress sign-plane alias still exists. Retained plane/branch evidence is needed before a separately reviewed experiment; this pass does not queue that campaign.

## 5. Highest-information next task — EXP-20261031-01

All three predecessors choose the same next step: **read-only audit of the existing C256/TEC/g1/L5 P0 tail**, not more sampling.

A targeted main-branch lookup of the frozen combined confirmation plan resolved exact identities:
`protected-bae3dcba7e885716`, companion M0 `raw-38161842d6caa64e`, namespace `EXP30-03-heldout-v1/confirmation`,2,000 existing trial IDs with saved fragment offsets. M1/P0/P1 share those protected attempts. Parse saved seeds as exact integers: the original JSON examples exceed2^53; floating-point round trips would corrupt identities.

A second targeted lookup, RAW_RECORDS.md, resolves the granularity prerequisite: metadata archives retain scalar metrics/seeds/job inputs; **dense vectors may be server-only originals** with indexed SHA256/size. Metadata-only report reproduction explicitly cannot recreate missing dense residual/covariance factors. Neither final vectors nor moment factors alone establish per-segment DUE/accepted-wrong attribution.

The queue entry fixes C/signed INT8/synthetic_fullrange/uniform/M256,N256,g1,t3,r6,L5,p9.2e-5, positive moment C[a,0]=1, source R=CW, T0, fresh same-plane segments, signed8-plane weights and raw-DUE/P0 with paired P1/M1. Keep actual executed/captured/signed widths from the frozen record; the11-bit clean bound is no substitute. External reference, residual and squared-norm evaluation use arbitrary precision.

Original fault unit remains one MAJ active-bitline sense result, flipped once and consistently restored into all three destructive operand cells, persisting until overwrite. Data/check MAJs are faultable. Sources, x/control, COPY/MOV/NOT, capture, external decoder/merge/final writes are healthy assumptions with nonzero costs. **No events are reinjected by this audit.**

Required reconciliation:1977 P0 successes and23 failures across all2,000; paired P1 count1977, M1 count0 and M0 identity/count0/2000; duplicate/fragment exclusion, hashes, actual missing/abort counts, exact outcome and DUE/miscorrection labels. Preserve wrong-accepted exact labels even when numerical quality passes. Recompute2%/3% as descriptive cuts on the same residuals, not new trials. Report actual reference norms, squared errors, E2/absolute fallback, concentration/sign/high-bit and median/p95/p99/max without reconstructing quantiles from binary counts.

If lossless segment values exist, define a_i,h,s=lambda_h*(returned-clean), E=sum_i(sum_h,s a_i,h,s)², A=sum_i,h,s a_i,h,s², cross=E-A. Cauchy gives0<=E/A<=416 for A>0 because each output has8*52 contributions; A0 implies E0 and rho=NA. Separate observed plane/raw-DUE/accepted-wrong components while retaining cross terms. This is descriptive decomposition, not unique causal identification or new confirmation. If detail is absent, complete valid final-vector/norm analysis and explicitly mark deeper attribution unavailable. No automatic replay/build to fill it.

Limits: availability/hash check<=120s, streaming audit<=600s, one worker/thread,2GiB RSS,100MiB new compact output; original volume/runtime UNKNOWN, stop with exact gaps. No new RNG/MC/native/GPU/RTL/model run or source-view/mixed-plane implementation. Future output:
`30_experiments/runs/EXP-20261031-01_c_tec_l5_tail_audit/<unique-audit-id>/`,
with hashes/selected original IDs, availability/granularity, final residual/norm table, paired-policy comparisons, optional genuinely observed plane/branch energies/cross terms, confidence-scope/resource receipts, analysis and reproduction/figure scripts.

**Decision-changing results:** coherent high-plane raw/accepted-wrong tails supply a concrete target for later plane-priority comparison; small-reference-norm failures require population-specific reporting before frontier transfer. Insufficient records are a useful stopping result. None certifies an untested L, g2/g4, new source layout, physical p or model accuracy. The job stays PROPOSED and requires daytime approval.

## 6. Candidate paper claims and figures, only with supporting validation

The existing audited campaign can support **named pointwise synthetic/IID numerical-quality measurements**, with the exact architecture/population/width/policy/denominator stated. It supports no universal L boundary or native/real-model claim.

A residual-tail figure could show final error energy versus reference norm, weighted-plane/decoder-path contributions and same-output cross terms **if the proposed audit validates lossless attribution**. A cost frontier could compare C/DEC/L2 and B/TEC/L4 after allocated-width/producer/service data are validated. A source-backing claim needs implemented trace equivalence and measured layout costs; a plane-priority claim needs its own validation and heldout population evidence. No proposal becomes CONFIRMED tonight.

## 7. Checks, read provenance and limits

Required context/core/CURRENT were freshly fetched on main. Unchanged paragraphs were reconciled by exact text identity with prior complete reads and every changed paragraph read; workflow and older focused notes were freshly fetched and exactly unchanged. All three current-night reports, current campaign README/request/analysis/audit and directly CURRENT-selected EXP30-01/02 evidence were read fully. Stale canonical execution snapshots were resolved using current completion records, without editing canonical files.

Only two targeted extra file lookups were necessary: frozen confirmation membership/seed identity and RAW_RECORDS availability/granularity. Directory metadata located the confirmation context; no nested raw archive, source implementation, full trial table or unrelated historical chain was traversed. This pass did **not** repeat the campaign's independent postrun audit.

New bounded deterministic checks reproduced four published count groups' pointwise/family24 lower limits and L5's separate upper endpoint, four exact majority/raw sign-plane controls, three model capture/call rows and the416-contribution count. No new physical trials or empirical evidence was created. The predecessors' broader source-view enumeration/transform/literature calculations remain attributed report evidence. The source audit receipt lists frontier SHA256 `ebcd7327a215a4aa27fe1974c6aee563032d08bcd62fe944668a46361786768d` and confidence SHA256 `13276852df48e475a6f073b160f11774ae874e25bf667c4ae34584319a6c4509`; those nested files were not opened here.

| Input on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `6a20f9d99020c90f0b6dc20e1a5b236e2b579466` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `8e7841e166f1c8eb6ccb50d26d33965391fa6c58` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `be915a2002ba82cb738599567add21a8671a15ca` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `08d5498d38134badf0c02b96b1e458e5efaec232` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `1a45d413cc55f54195ca3b6370ebb7ec73c14979` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `99b2eea564eb10a0632f4c01b7ac6abb3c757a0b` |
| [10_workspace/nightly/2026-10-31_01_explore_raw_fallback_quality_frontier.md](../../10_workspace/nightly/2026-10-31_01_explore_raw_fallback_quality_frontier.md) | `23423f752389f6065053814759c6711ecb66be1a` |
| [10_workspace/nightly/2026-10-31_02_stress_raw_fallback_sign_plane_tail.md](../../10_workspace/nightly/2026-10-31_02_stress_raw_fallback_sign_plane_tail.md) | `066036f0d9bbad24d21fbeeeac8cc3b843277b40` |
| [10_workspace/nightly/2026-10-31_03_alternatives_shared_sources_and_plane_priority.md](../../10_workspace/nightly/2026-10-31_03_alternatives_shared_sources_and_plane_priority.md) | `2d1e18670cf91b06572641eb00362dc061966541` |
| [30_experiments/2026-10-30_dec_tec_quality_frontier/README.md](../../30_experiments/2026-10-30_dec_tec_quality_frontier/README.md) | `74e61a8713edc10e780d5c5271eb379f38009eb7` |
| [30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md](../../30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md) | `7f318af4eeb8134be55a9870b97ea1b35e6f2a04` |
| [30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md) | `26251845bafefefc1b4ca28af05d86e6cd7c6aef` |
| [30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json) | `617ba8caf99a30d95573e44c6f7942f48da47336` |
| [30_experiments/2026-10-30_residual_callback_accounting/README.md](../../30_experiments/2026-10-30_residual_callback_accounting/README.md) | `810d823a05bc3ba27d7722b6ce77d7b0c9c53bc9` |
| [30_experiments/runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/RESULT_ANALYSIS.md](../../30_experiments/runs/EXP-20261030-01_residual_callback_accounting/replay_20261030T144445_695456+0900/RESULT_ANALYSIS.md) | `932340a23b064f2f60ea5cf6ed43745e9722a5ae` |
| [30_experiments/2026-10-30_bitwise_reliability_validation/README.md](../../30_experiments/2026-10-30_bitwise_reliability_validation/README.md) | `d11b8ca5f9e9f0db71ab7c259564ae6896d01d15` |
| [10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md](../../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](../../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | `b10e1b8f72d1ed32b950be7f3c62569179362c31` |
| [30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/confirmation_supplement/combined_plan.json](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/confirmation_supplement/combined_plan.json) | `460990155aeb289f42a114d95bfc982cc2abf57d` |
| [30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RAW_RECORDS.md](../../30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RAW_RECORDS.md) | `04cc900fed17947eece015d6118f50947d295924` |

The only writes are this dated summary and an append-only PROPOSED EXP-20261031-01 queue entry. RESEARCH_CONTEXT, 00_core, CURRENT, prior results/approvals and schedulers remain unchanged.

**Single next-day review:** approve the read-only existing C/TEC/L5 tail-audit slice, explicitly allowing a granularity-limit result instead of new samples or invented plane attribution.
