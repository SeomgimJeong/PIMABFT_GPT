# Stress / Falsify — raw fallback and the sign-plane residual tail

- Night: **2026-10-31, Asia/Seoul**; heartbeat `2026-10-30T18:03:07.520Z` (03:03:07 KST).
- Read/write branch: **main**; read snapshot `336df484b9517b88989e06aa8812c0bb3061dce2`.
- Predecessor: [tonight's Explore](2026-10-31_01_explore_raw_fallback_quality_frontier.md), blob `23423f752389f6065053814759c6711ecb66be1a`.
- Coverage: **COMPLETE scoped analytical Stress pass**; no missing predecessor. No new fault sampling, functional campaign, native build, model execution or queue change.

## 1. Verdict and retained decision

**No serious contradiction was found in Explore's named measured claims.** Published attempt counts, pointwise limits, family12 sensitivities, raw-return residual algebra, signed widths and modeled capture counts reproduce. Final A/B/C quality is now actually measured for the named cells; the older blanket limitation “post-decoder quality unmeasured” is obsolete.

For256², synthetic_fullrange signed INT8, uniform execution, g1 and IID-MAJ p9.2e-5, retain **C/DEC/L2 and B/TEC/L4** as eligible99% numerical-quality candidates, alongside the other named eligible points. Their tradeoff remains capture/service/producer work, not a demonstrated native winner. A's tested full-product L1 failures cannot borrow B/C's result.

The strongest surviving risk is the **tail outside the repetition-code correction radius, amplified by signed high-plane weighting and small clean output norms**. A concrete valid-INT control below produces E2=128 even though the wrong candidate is in range. It falsifies universal small-residual or safe-range extrapolation, **not** the stated probability for the held-out synthetic population. Neither its frequency nor its presence in the23 observed C/TEC/L5 failures is established here.

C/TEC/L5 remains statistically unresolved against99%. No missing TEC L2/L3/L4 cell, monotone L frontier, g2/g4 frontier or real-model tolerance is filled by inference.

## 2. Authority and evidence receipt

**D29/current campaign, superseding conflicting old policies:**

- INT and exact syndrome T=0, separate healthy corrector, no retry.
- DEC/TEC, small data groups including g1.
- Detected uncorrectable segments are **returned raw**, not withheld or replaced with zero/gold. Decoder DUE is therefore not a loss of output yield in this completed always-output software campaign.
- Sum signed residuals inside each final output before computing the final vector's relative L2 error. Do not cancel across outputs/runs.
- Architecture A computes complete WX fresh segments; B captures bit contributions and merges products externally before decoding; C decodes same-bitplane fresh segments and performs the signed weighted final merge externally. Their L values are different contracts.

**SOURCE EVIDENCE:** directly CURRENT-linked README, saved RESULT_ANALYSIS and audit receipt describe EXP30-03 as DONE_BOUNDED. Totals reconcile:

```text
1,404 safety +3,584 discovery +4,800 refinement +42,000 heldout
=51,788 unique physical attempts.

heldout =(12 protected producers +9 deduplicated M0 companions) ×2,000
=42,000.
```

The receipt records114,668 policy outputs, four duplicate replays, zero newly sampled attempts during audit and PASS. M1/P0/P1 share protected physical attempts; they are not three independent samples. This Stress pass read the account/receipt, not every nested archived trial or implementation file. It does not claim a second raw-record audit.

Initial not-started language retained lower in context/core/request documents is historical; CURRENT and README explicitly supersede it. No canonical state is edited or proposal adopted by this report.

## 3. Concrete high-plane counterexample

### 3.1 A legitimate nearly cancelling input

Use one C-arm data output, g1, L2:

```text
W =(1,-1)
x =(-127,-128)
y* =1.
```

Both operands are valid signed INT8. With input weights

```text
λ =(1,2,4,8,16,32,64,-128),
```

the clean same-plane segments are (1,0,0,0,0,0,0,0). In particular, the sign-plane contribution is1−1=0. The reference norm is nonzero, so no zero-denominator convention is involved.

For g1, every clean data/check field is the same integer. DEC has five fields; TEC has seven. Supported-radius decoding is whole-integer majority. The following received sign-plane tuples are exact **tuple-level stress controls**:

| Code / received tuple, data first | Decoder path | Returned sign-plane value | Final output |
|---|---|---:|---:|
| DEC (0;0,1,1,1) | wrong majority1 accepted | 1 | −127 |
| TEC (0;0,0,1,1,1,1) | wrong majority1 accepted | 1 | −127 |
| DEC (1;0,0,2,4) | no three-value majority; DUE raw return | 1 | −127 |
| TEC (1;0,0,2,2,3,4) | no four-value majority; DUE raw return | 1 | −127 |

All other planes are clean. In every row,

```text
yhat =1-128 =-127
e =-128
E2 =128 =12,800%.
```

**BOUNDED RESULT:** literal majority/raw selection, signed bit decomposition, final summation and exact squared-norm failure were checked in memory for all four rows. The accepted value1 is inside the declared C L2 clean signed range[-256,254]. Thus the specified candidate-range guard cannot reject this wrong majority merely on that range. The DUE rows return raw data regardless; P1 is not raw clipping.

The accepted-miscorrection rows begin with healthy raw data0 in the sign plane: matched correction-off M1 would give the exact final1, while P0/P1 give−127. Therefore correction's strong observed aggregate benefit does not imply per-attempt dominance over raw data.

### 3.2 What is and is not falsified

The examples disprove unrestricted claims such as:

- “Fresh resets make raw or miscorrected residuals small.”
- “An in-range majority candidate is close to the clean result.”
- “A DUE count alone determines the final quality loss.”
- “A decoder improving average success never harms a previously correct raw output.”

They **do not** violate support≤t correction. The wrong-majority examples have t+1 erroneous checks; the DUE examples are also outside radius. They do not contradict any named99% population claim: a valid adverse input/tuple establishes possibility, not a failure probability above1%.

No specific primitive fault sites, one-MAJ fanout, physical correlation or observed held-out failure mechanism is asserted. Reaching these tuples under the actual destructive MAJ graph needs retained/replayed trace evidence. They can be embedded in larger matrices with other clean zero outputs, but that does not transfer their probability to the dense synthetic population or actual models.

The control identifies the sign/denominator mechanism that the existing residual-tail audit should distinguish. It does not claim that this mechanism explains the23 C/TEC/L5 failures.

## 4. Decode/merge nonlinearity: no monotone L theorem

Raw fallback and majority decisions change with the tuple. Two small exact controls show both directions while holding received contribution vectors fixed.

Clean contribution values are0 and1, so the clean total is1. Decode each tuple with DEC, or sum the tuples first and decode the merged value:

| Received contribution tuples | Separate decode then sum | Sum tuple then decode | Effect |
|---|---:|---:|---|
| (0,1,1,1,0) and (1,1,0,0,1) | 1+1=2 | (1,2,1,1,1) →1 | merging removes an error |
| (0,1,1,0,0) and (1,1,1,2,2) | 0+1=1 | (1,2,2,2,2) →2 | merging creates an error |

These are bounded decoder algebra, not actual longer-L measurements. A real L change also changes additions, widths, fault opportunities, resets and masking. It cannot be assigned either trend from these examples alone.

They support Explore's refusal to interpolate an untested L or relabel B and C as equivalent. The current allocation—not an intrinsic DEC superiority theorem—explains why C/DEC/L2 has99% held-out evidence while same-shape TEC L2/L3/L4 were not confirmed in that allocation.

## 5. Raw fallback atomicity and the correct scope of failure controls

DEC tuple (0;0,1,2,3) has no three-value majority. Its correct raw-return value is0. If a trial decoder modifies the data field to1 before ultimately refusing, that trial value must not leak into fallback. An immutable raw snapshot excludes this error.

Likewise, an optimized implementation starting with a clean aggregate must add raw-clean on DUE. Silently continuing instead would drop the raw residual and inject the clean contribution. In the high-plane DUE example that mistake would incorrectly leave output1 rather than−127.

**These are excluded implementation controls, not present-bug findings.** VSC_TASK explicitly documents both raw-snapshot protection and the old clean-aggregate/continue pitfall; the published independent campaign audit is retained as evidence. No prohibited implementation-code traversal was performed, so no current mutation or golden-substitution bug is alleged.

Fresh segments and healthy external final accumulation also remove the old cumulative-prefix callback/writeback race from this campaign. Returning a raw segment does not seed the next segment's PuD accumulator. Persistent PIM lanes, shared-source/corrector failures, transport faults and faulty external accumulation are outside this measured IID-MAJ/healthy-boundary claim; they cannot be inserted as counterexamples to it.

T>0, FP/NaN, retry, raw clipping and input truncation were not reintroduced.

## 6. Statistical stress: the strongest candidates survive

Independent binomial-tail inversion reproduced the published limits. For C/256²/TEC/L5, k=1977,n=2000:

```text
one-sided95% lower =0.983746393128
separately computed one-sided95% upper =0.992127859632.
```

They straddle0.99. The two one-sided95% endpoints are not a joint two-sided95% interval. This point lacks positive99% certification but is not proved below99% by that upper-tail test.

Explore's family12 sensitivity also reproduces. As an additional deterministic stress, allow a selector to choose **either P0 or P1 across the same twelve predeclared cells** and allocate0.05/24 to each lower-tail bound. Bonferroni does not require independent policies. The scope is only these24 numerical-quality probabilities, not other epsilons, upper-tail exclusion claims, pilot/refinement cells or real models.

| Named count | Pointwise lower95 | Family12 lower | Optional family24 lower |
|---|---:|---:|---:|
| B256 DEC L1:1994/2000 | .9940874480 | .9920498415 | .9915307902 |
| B256 TEC L4 and C256 DEC L2:1996/2000 each | .9954291346 | .9935894246 | .9931142805 |
| C256 DEC L1 and TEC L1:2000/2000 each | .9985032551 | .9972634318 | .9969178665 |
| C1024 TEC L4:1991/2000 | .9921605538 | .9898736553 | .9892989656 |
| C256 TEC L5:1977/2000 | .9837463931 | .9806259685 | .9798639563 |
| C256 TEC L8:1920/2000 | .9520232811 | .9469943978 | .9458016537 |

**Result:** the main256² C/DEC/L2 versus B/TEC/L4 eligible pair retains99% even under this optional stronger policy-selection family. B/DEC/L1 and the all-success points retain it too. C1024 TEC/L4 is pointwise99% but not family12/24-certified at99%; C256 TEC/L8 is pointwise95%, but the family lower supports90% rather than95%. These are selection sensitivities, not corrections to the source's explicitly pointwise labels.

M0/M1 0/2000 has one-sided95% upper0.001496744895, not a true zero quality probability. P0/P1 equal observed counts do not establish identical outputs, guard inactivity or equal underlying success probabilities. Paired policy outputs and duplicate replays add no independent attempts.

No confidence calculation here certifies real W/activation populations, physical p, unseen g/L values or an intrinsic code ranking.

## 7. Arithmetic, residual and cost claims that survived

The following Explore derivations check out:

- A/B final error is the sum of returned raw or accepted residuals. C multiplies plane residuals by signed λ before final output formation.
- Error energy includes cross terms between contributions to the **same** output. Fresh resets do not imply zero bias or independence after averaging over common random W/x.
- For fixed nonzero y*, the primary criterion is exactly10000·||e||²≤||y*||². At zero reference it requires e=0.
- Markov's sufficient1% failure condition E||e||²≤1e-6·||y*||² is mathematically valid but usually loose. A ratio of average energies does not bound the expectation/tail of the per-attempt relative error.
- Positive-moment signed coefficient widths and the distinct full-product versus same-plane segment widths reproduce. They are clean-format bounds, not permission to discard wider faulty received values.
- g1 gives5/7-value repetition with **additional** packed checker coefficient overhead400%/600%, before workspace/alignment. It is not free narrow-check protection.

Coordinator and reviewer computations reproduced the principal dense-schedule capture tradeoff:

| Candidate | Decode calls | Ideal minimal packed capture |
|---|---:|---:|
| B256 TEC/g1/L4 | 16,384 | 3,670,016 B |
| C256 DEC/g1/L2 | 262,144 | 1,474,560 B |
| C256 TEC/g1/L5 | 106,496 | 1,019,648 B |
| C256 TEC/g1/L8 | 65,536 | 630,784 B |
| C1024 TEC/g1/L4 | 2,097,152 | 18,350,080 B |

B/TEC/L4 has16× fewer decode calls than C/DEC/L2 but about2.49× the ideal capture. Actual uniform field allocation, alignment, source traffic, MAJ/copy counts, healthy product assembly, alarm service, finite buffers and native timing can change cost ranking. Simulator wall time is not chip latency. These payload numbers are **derived models**, not newly opened campaign cost rows.

Final residual quality is measured in the named campaign; its detailed tail mechanism and per-segment DUE/accepted-wrong split were not re-audited in this pass. Binary success counts cannot reconstruct those vectors, plane attribution or cancellation cross terms.

## 8. Verification and scoped source ledger

Executed in-memory checks:

1. Four DEC/TEC accepted-wrong/raw-DUE sign-plane controls, exact signed bit decomposition and final integer norm test.
2. Both directions of decode/merge nonlinearity and the raw-immutability DUE control.
3. Binomial-tail inversion for all distinct published held-out counts, reproducing pointwise/family12 limits and adding the explicitly scoped family24 sensitivity.
4. Physical-attempt/heldout count reconciliation and the direct audit receipt totals.
5. Signed coefficient storage/capture formulas and the selected dense-schedule traffic/call values, including the L5 length1 tail.

Independent reviewers checked residual/covariance/Markov identities, widths, g1 decoder algebra and source statistical scope. These are deterministic controls, **zero new physical fault attempts**, and no second full code/raw-record audit.

Required context/core/CURRENT were freshly fetched; unchanged portions were reconciled with earlier complete reads and every changed line reviewed. Tonight's Explore and the direct CURRENT campaign links were read in full. Workflow/focused notes retain their earlier identities, with latest D29 policy applied. No nested trial archive, source code, unrelated queue/proposal chain, or old nightly body was opened. External literature was not required for these exact controls; no new hardware fact or paper-derived tolerance is claimed.

| Path | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `6a20f9d99020c90f0b6dc20e1a5b236e2b579466` | Complete coverage by prior-body reconciliation; all changes read |
| 00_core/CLAIMS_EVIDENCE.md | `8e7841e166f1c8eb6ccb50d26d33965391fa6c58` | Complete coverage by prior-body reconciliation; all changes read |
| 00_core/OPEN_QUESTIONS.md | `be915a2002ba82cb738599567add21a8671a15ca` | Complete coverage by prior-body reconciliation; all changes read |
| 00_core/ROADMAP.md | `08d5498d38134badf0c02b96b1e458e5efaec232` | Complete coverage by prior-body reconciliation; all changes read |
| 10_workspace/CURRENT.md | `1a45d413cc55f54195ca3b6370ebb7ec73c14979` | Full body / team coverage |
| AGENT_WORKFLOW.md | `f75dbcf591c97313d255b6a8dfc23e78375a149f` | Fresh identical blob reconciled with prior full read; D29 precedence applied |
| 10_workspace/nightly/2026-10-31_01_explore_raw_fallback_quality_frontier.md | `23423f752389f6065053814759c6711ecb66be1a` | Full body / team coverage |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | `b10e1b8f72d1ed32b950be7f3c62569179362c31` | Fresh identical blob reconciled with prior full read; D29 precedence applied |
| 10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` | Fresh identical blob reconciled with prior full read; D29 precedence applied |
| 30_experiments/2026-10-30_dec_tec_quality_frontier/README.md | `74e61a8713edc10e780d5c5271eb379f38009eb7` | Full body / team coverage |
| 30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md | `7f318af4eeb8134be55a9870b97ea1b35e6f2a04` | Full body / team coverage |
| 30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md | `26251845bafefefc1b4ca28af05d86e6cd7c6aef` | Full body / team coverage |
| 30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json | `617ba8caf99a30d95573e44c6f7942f48da47336` | Full body / team coverage |

The directly read audit receipt lists frontier SHA256 `ebcd7327a215a4aa27fe1974c6aee563032d08bcd62fe944668a46361786768d` and confidence SHA256 `13276852df48e475a6f073b160f11774ae874e25bf667c4ae34584319a6c4509`. Those nested files were not opened here. PASS and provenance are source evidence, not a claim that this pass replayed all51,788 attempts.

This save adds only this dated Stress report to **main**. Context/core, CURRENT, experiments/statuses, source data, schedules and CONFIRMED decisions remain unchanged.

## 9. One smallest next task

**Retain Explore's proposed read-only tail audit of the existing2,000 C/256²/TEC/g1/L5 P0 attempts**, matched to M1/P1 and their M0 identity; no new fault sampling. Reconcile the23 failures and all denominators, then distinguish high-plane/coherent residuals from small-reference-norm cases using actual retained data. Attribute DUE/raw versus accepted-wrong contributions only if lossless segment detail exists; otherwise report that precise granularity limit. This describes the existing observed tail and does not certify an untested L or a new population.
