# Alternative Search — shared g1 sources and unequal plane checkpoints

- Night: **2026-10-31, Asia/Seoul**; heartbeat `2026-10-30T19:56:39.684Z` (04:56:39 KST).
- Repository/branch: **SeomgimJeong/PIMABFT_GPT / main**; initial inspected head `699d7a6757236b36f94f307379ba13fa4a3afc3d`.
- Predecessors: [01 Explore](2026-10-31_01_explore_raw_fallback_quality_frontier.md) and [02 Stress](2026-10-31_02_stress_raw_fallback_sign_plane_tail.md), present and read completely.
- Coverage: **COMPLETE scoped analytical Alternative-Search pass**. No new campaign, random fault sampling, native/GPU/model execution or experiment-status change.
- Evidence labels distinguish **SOURCE EVIDENCE**, **LITERATURE FACT**, **DEDUCTION**, **MODEL** and **PROPOSED**. No proposal is promoted to CONFIRMED.

## 1. Decision and retained measured frontier

**A genuinely competitive alternative was found, conditionally:** g1's identical check weights can use read-only views of one canonical W backing store while retaining every independent faultable computation. This removes duplicate backing coefficients under the current healthy-source boundary. It does not remove live replicas, arithmetic or traffic, and it does not improve SDC or quality by itself.

A second useful candidate is a static plane-specific DEC/TEC checkpoint schedule in C. It spends more protection and shorter segments on large-weight planes while allowing longer low-plane segments. Its structural cost tradeoff is meaningful, but **no new99% quality point is established**. The existing residual-tail audit should decide whether it is worth testing.

**SOURCE EVIDENCE:** CURRENT/D29 and the completed EXP30-03 account supersede historical not-started, exact-only and refusal-on-DUE language. The current campaign is signed INT, T0, healthy external correction/accumulation, no retry, and **original raw data returned on DUE**. A uses full-WX fresh segments; B merges captured bit contributions into products externally before decoding; C decodes same-plane fresh segments. Their L units and healthy-computation boundaries remain distinct.

Retain the measured eligible set rather than claiming a new winner:

| Named g1, uniform, signed synthetic_fullrange point; p9.2e-5 | P0 final1% successes /2000 | Pointwise one-sided95% lower | Disposition |
|---|---:|---:|---|
| A/256² DEC L1 | 103 | .043614 | Does not support90/95/99% |
| A/256² TEC L1 | 1468 | .717250 | Does not support90/95/99% |
| B/256² TEC L4 | 1996 | .995429 | Retain99% numerical candidate |
| C/256² DEC L2 | 1996 | .995429 | Retain99% numerical candidate |
| C/256² TEC L5 | 1977 | .983746 | 99% unresolved |
| C/256² TEC L8 | 1920 | .952023 | Retain pointwise95/90% candidate |
| C/1024² TEC L4 | 1991 | .992161 | Pointwise99%; family12/24 sensitivity falls below99% |

B/DEC L1, C/DEC L1 and C/TEC L1 remain other eligible points from Explore. Untested TEC L2/L3/L4 at256² and unconfirmed g2/g4 cells remain OPEN. Pointwise statements are not a universal L limit or an intrinsic DEC/TEC ranking.

The [campaign account](../../30_experiments/2026-10-30_dec_tec_quality_frontier/README.md) and directly linked audit receipt report **51,788 unique attempts /114,668 policy outputs**, with fixed held-out batches and PASS. This pass read that evidence, not every nested trial archive. M1/P0/P1 share physical attempts; duplicates and policy outputs add no independent samples. Named held-out M0/M1 configurations have0/2000 quality successes, which is not a true zero probability. P0/P1 equal success counts do not imply identical outputs or policies.

For the measured256² pair, Explore's **derived minimum-payload** model gives C/DEC/L2:262,144 decoder calls and1,474,560B capture, versus B/TEC/L4:16,384 calls and3,670,016B. B has16× fewer decisions but about2.49× capture. Actual uniform allocation, producer work and finite corrector resources still decide cost.

## 2. Alternative A — share immutable g1 coefficient backing, preserve all executions

### 2.1 The exact opportunity

**DEDUCTION:** For the current positive-moment code at g1,

```text
C[a,0] =1^a=1;
R_a[i,k] = W[i,k] for every check row a.
```

Literal DEC stores four identical additional coefficient matrices; TEC stores six. The clean data/check tuple is still a five-/seven-value repetition code.

**PROPOSED:** Represent R sources as read-only aliases of canonical W. Materialize separate role-private working operands on tile load and execute the existing data/check producers independently. Preserve each role's accumulator, carry/scratch, fault-site identity, raw result and original whole-word decoding/raw-fallback policy.

This is source reuse, not result reuse. It does not mean computing one value and copying it five/seven times.

**LITERATURE FACT:** Read-only broadcast views are established software practice; NumPy explicitly documents that multiple view elements may refer to one source location. That is a semantic precedent, not a native DRAM broadcast guarantee. [NumPy broadcast_to](https://numpy.org/doc/stable/reference/generated/numpy.broadcast_to.html).

### 2.2 Conditional pathwise equivalence

Under the campaign's healthy immutable source, COPY/NOT and control assumptions, compare a literal-R implementation with a source-view implementation:

1. Every staged data/check operand starts with the same bits, width and format in both.
2. Retain the same complete producer operations and corresponding role/operation/active-bitline MAJ opportunities.
3. Couple each corresponding MAJ outcome, including consistent destructive restore to all three operand cells.
4. Inductively, all subsequent working states and captured raw tuples match.
5. Therefore the original decoder, raw DUE fallback, final signed sum, exact/quality classification and M1 counterfactual match for every coupled pattern.

This is an analytical equivalence condition, **not another set of1996/2000 samples**. A real layout must exhibit the node/state correspondence before reusing an existing functional outcome claim. Changed producer widths, pruning, shared scratch, destructive source reads or altered fault exposure invalidate the argument. Native physical p and correlations remain uncalibrated even if the functional IID model is equivalent.

### 2.3 Storage saving, with its limits

For W256×256 signed8, S=65,536 coefficient bytes:

| Source payload model | DEC r4 | TEC r6 |
|---|---:|---:|
| W | 65,536B | 65,536B |
| Literal additional R | 262,144B | 393,216B |
| Literal W+R backing | 327,680B | 458,752B |
| Shared canonical backing | **65,536B** | **65,536B** |

The80%/85.7% reductions are **canonical source-payload reductions only**. This is a comparison with the literal coefficient-storage model, not a finding that the current simulator or hardware already allocates those physical duplicates.

```text
B_old = (r+1)S + B_live
B_new = S + B_live + B_extra
net capacity saving = rS - B_extra.
```

B_live retains every parallel working role; B_extra includes routing/cache/metadata needed by the new source path. If native placement requires full R-sized local read-only caches, physical array savings can vanish. If the baseline already aliases R=W, incremental saving is zero.

For illustration only, materializing all256 rows of checker coefficients for a tile of2 DEC terms needs2,048B; a tile of4 TEC terms needs6,144B, excluding data operands, x, accumulators, scratch and physical allocation. Source-tile size and numerical L are separate variables; these examples are not complete mat-capacity proofs.

All five/seven producer roles, primitive MAJ computations, capture fields and normal/alarm decoder work remain. Source-port contention, repeated reads, AAP/LC/GB movement or serial execution can make latency worse.

**LITERATURE FACT:** MIMDRAM documents destructive TRA and explicit copying/movement, including four-bit LC-MOV/GB-MOV paths. It supplies no free arbitrary one-to-many source delivery. [MIMDRAM §§2.2,4.1](https://ghose.web.illinois.edu/papers/24hpca_mimdram.pdf).

### 2.4 Three decisive boundaries

- **Keep canonical W out of destructive TRA.** Copy to private working operands first. Otherwise an in-model MAJ can change the source seen by later roles.
- **Forbid result common-subexpression elimination.** With true value0, independent tuple(1,0,0,0,0) corrects to0. Broadcasting the faulty data result produces(1,1,1,1,1), accepted wrong. Mark fault-bearing execution roles nonmergeable even though their algebra is identical.
- **Do not extend the healthy-source proof to storage faults.** If true W1 becomes0 before staging, every aliased role computes0. Separate pristine R sources could retain a reference. This is outside the current healthy-source MAJ claim and prevents a new PIM/W-cell protection claim.

**Standards/guidance considered:** NIST SP800-160v1r1 §E.26 distinguishes replication from common-mode resilience; it warns that redundant elements can fail together. This is systems-engineering guidance, not an ABFT performance or1%-quality certification. Here it motivates keeping the shared-source assumption explicit and computational roles private. [NIST §E.26](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-160v1r1.pdf).

**Disposition:** conditionally competitive for backing capacity and coefficient-generation/storage traffic. It preserves the current measured operating point only after implementation equivalence is established; it offers no new numerical-quality or throughput result.

## 3. Alternative B — plane-specific L and DEC/TEC in C

### 3.1 Why significance is a useful design axis

**LITERATURE FACT:** Unequal protection and numerical-error cost are established ideas. Masnick–Wolf's original introduction motivates stronger protection for numerically important digits; Buchner distinguishes numerical distortion from mere message-error probability. Their communication-code results are not PIEC fault laws or a99% tail guarantee. [Masnick–Wolf1967](https://doi.org/10.1109/TIT.1967.1054054), [Buchner1967, Bell Labs publication abstract](https://www.nokia.com/bell-labs/publications-and-media/publications/coding-for-numerical-data-transmission/).

For C, use the actual signed input weights

```text
lambda = (1,2,4,8,16,32,64,-128);
e = sum_h lambda_h e_h.
```

Each e_h includes accepted-wrong and **original raw DUE** residuals. The top three weights contribute21504/21845≈98.439% of the sum of squared weights. That arithmetic is motivation only: residual magnitudes, bias and cross-plane inner products need not be equal or zero. The true final norm contains all cross terms.

Stress's y*=1 control shows the limit: a one-unit sign-plane residual yields error128. Low-plane raw values can also be arbitrarily bad within their returned-word representation. No significance rule supplies a small relative-error bound without actual residual evidence and reference-norm conditions.

### 3.2 A concrete static comparator

**PROPOSED, unmeasured:** at C/g1/M=N256, use DEC L8 for h0…4 and TEC L2 for h5…7. Keep exact T0, independent fresh segments and raw return on every DUE. Use no online gold, input truncation, raw clipping, QEC, retry or forced zero contribution.

The all-DEC schedule with the same L_h is the required ablation. A sign-focused version sets only h7's TEC interval to1. These are candidates, not inferred success from the existing uniform cells.

The following are **structural MODEL counts**; they are not actual uniform-width campaign counters or native timing:

| C schedule | Decoder calls | Normal syndrome equations | Captured bytes, ideal packed / separately byte-rounded fields | Numeric contribution evaluations per output | Integer accumulator additions per output |
|---|---:|---:|---:|---:|---:|
| Measured baseline: all DEC L2 | 262,144 | 1,048,576 | 1,474,560 /2,621,440 | 10,240 | 5,120 |
| All DEC; low5 L8/high3 L2 | 139,264 | 557,056 | 834,560 /1,392,640 | 10,240 | 7,520 |
| Low5 DEC L8/high3 TEC L2 | **139,264** | **753,664** | **1,055,744 /1,785,856** | **11,776** | **8,288** |
| Same, sign plane TEC L1 | 172,032 | 950,272 | 1,256,448 /1,785,856 | 11,776 | 7,392 |

The main candidate reduces calls46.875% and normal syndrome equations28.125%, but increases contribution evaluations15% and additions61.875% relative to uniform DEC L2. L8 additions are wider than L2 additions. These are same-plane W×bit contributions, not full signed WX multiplications; counts must not be transferred to A or B.

For each plane h and segment ell,

```text
fields_h =1+2*t_h
J = M * sum_h ceil(N/L_h)
contribution evaluations/output =N * sum_h fields_h
accumulator additions/output =sum_h fields_h*(N-ceil(N/L_h)).
```

The ideal g1 clean segment width is8+ceil(log2 ell), so L1/L2/L8 use8/9/11 bits. These widths explain the model capture table; they do not authorize dropping wider faulty returned fields or reusing the current uniform-layout cost as a measurement.

If one source/state pool supplies TEC, provision up to six check roles: a weighted average of r is not a physical storage plan. Literal maximum R backing is393,216B here versus262,144B for all-DEC; source views from §2 may change backing storage but not required working roles. Distinct plane programs may require separate mat contexts or serialization; extra ports and final signed external accumulation remain charged.

### 3.3 What this alternative does not establish

Each actual DEC/TEC tuple retains its own supported-radius guarantee, including faulty checks. But longer low-plane segments can increase raw-error magnitude and nonlinear miscorrection; a shorter high-plane interval changes primitive opportunities and reset behavior. Neither quality nor cost is monotone in L.

The candidate does not universally defeat Stress. A TEC sign-plane tuple with four wrong checks can still form the wrong in-range majority; a raw DUE can still carry a large error. The proposal changes how likely particular histories might be, which must be measured rather than assumed.

Current uniform success counts cannot be spliced into a success probability for this plan. Reuse needs matching W/x, lossless per-plane/segment raw tuples, stable primitive identities, validated fresh-state independence and the correct signed final merge. New L changes carry paths and widths; final-vector summaries alone cannot generate those traces. Any reused data that select a plan become discovery evidence, not independent new held-out confirmation.

**Disposition:** a meaningful service/quality tradeoff to consider only after the retained tail audit identifies which planes and decoder branches dominate. There is no evidence yet that it reaches99%,95% or90%.

## 4. Brief secondary screens

### Balanced affine checker encoding

**PROPOSED algebraic comparison, not adopted:** at g1 split the2t checks into t direct W sources and t signed8 complementary sources ~W=-W-1. Complementation stays inside signed8 even at -128. For a segment with healthy input sum H=sum x_j,

```text
z_complement = sum_j (~W_j)*x_j = -v-H;
canonical check = -z_complement-H.
```

For C, H is the healthy count of set bits in that plane/segment. Exact external normalization restores the original repetition-code observations before the same decoder and raw fallback. Coordinate-wise affine inversion preserves symbol support and distance; full faulty-word normalization needs widening and helper/port costs.

In a **synthetic received-value control** where t+1 or more checks have the same encoded raw error+1, the direct code forms a wrong majority. Balanced normalization splits that error into+1 and-1 and falls back to healthy raw data instead. All27 subset controls for DEC/TEC were checked.

This is not a demonstrated MAJ-fault improvement: complementing operands changes actual gate propagation, input patterns and error polarity. Oppositely signed encoded errors can re-form a wrong canonical majority. An actual new producer trace and quality evaluation would be necessary. Keep it below the compatible source/layout and checkpoint choices; no existing confidence bound transfers.

### Voting and guard changes

Median- or bitwise-majority completion on whole-word DUE can reuse g1's existing observations, but **changes D29's raw-on-DUE output policy**. Check unanimity before modifying raw data preserves fallback but sacrifices legitimate t-error corrections. Neither is adopted here.

The basic ambiguity remains: raw0, t+1 checks1 and t-1 checks0 can mean true0 with excessive check errors, or true1 with exactly t errors. Any decoder preserving all t-error corrections must return1 in the latter history and harm the former. A range guard cannot distinguish them when both values are legitimate. No proposed guard is claimed to make correction dominate M1 on every attempt.

## 5. Six-axis comparison

| Alternative | Fault coverage | Miscorrection / SDC | Retry / DUE | Precision / threshold | Storage / compute | Complexity |
|---|---|---|---|---|---|---|
| Read-only g1 source views | Same current healthy-source MAJ coverage under full trace coupling; not storage-fault protection | Same tuples/outcomes, including every sign-plane alias | Unchanged no retry and original raw return | Same source bytes, widths, C and T0 | Removes duplicate backing only; retains live replicas, arithmetic and capture; extra staging/ports charged | Source views, immutable version binding, private scratch and nonmergeable producer roles |
| Plane-specific L_h/t_h in C | DEC/TEC bound separately for each actual plane segment; no global primitive-fault guarantee | Can target weighted tail but accepted-wrong/raw residuals remain; numerical success unknown | No retry; every DUE contributes its original raw value | Exact signed weights/T0; actual wider captures and decoder bounds retained | Fewer decisions/capture may accompany more/wider PuD additions and six-role provisioning | Small static plane table, scheduling/width buckets and complete final-output validation |
| Affine complementary checks, secondary | Same symbol radius after exact canonicalization; new primitive graph | Rejects one coherent-error family in controls; other aliases remain, probability unknown | Same raw fallback/no retry | Signed8 encoding; widened external normalization and exact H | Same5/7 numeric producers, added helper/normalization; no free physical diversity | New source encoding and trace, not a drop-in replay of old rates |

Native time/area, actual device IID calibration and real-model accuracy/PPL remain OPEN. Numerical1% is the current selected GEMV experiment criterion; it is not a learned-model tolerance. Existing empirical exact/quality, DUE and miscorrection labels remain separate.

## 6. Bounded checks and evidence scope

All new execution was deterministic in-memory arithmetic or Boolean controls, **zero new EXP30-03 physical attempts**:

- Derived source-payload and transient-panel arithmetic in §2.
- Checked50,176 signed C/L1 source-view coupling controls: all256 W values, both input-bit values, DEC/TEC, no-fault and each single role/bit AND-MAJ flip. The literal model stages private scratch and restores each sensed result consistently to its three operands. Literal-source and view-source raw tuples and decoder/fallback outputs matched. This is not a native layout audit or validation of all L>1 carry programs; the general equivalence proof is conditional on the complete operation mapping.
- Checked result-broadcast and shared-dirty-source negative controls.
- Recomputed all four plane-plan call/capture/contribution/addition tables, including separate byte rounding. They use the stated structural widths, not newly extracted campaign counters.
- Verified512 signed W×bit affine identities and27 coherent check-error subset controls for the secondary encoding.
- Independent mathematical reviewers examined the source-equivalence conditions, plane cost counts and raw-fallback/voting ambiguity. No actual decoder implementation, archived trial replay, new confidence estimate or physical propagation law was claimed.

The source audit receipt's PASS and counts are **published evidence**, not a second audit performed by this pass. Existing P0/P1/M1 samples and duplicate replays retain their original denominators. We did not open nested archives, source implementations or per-trial residuals.

## 7. Scoped main-branch read ledger

Required blobs were freshly fetched. Unchanged portions of context/core/workflow and the older focused notes were reconciled with prior complete reads; every changed line was reviewed. CURRENT, tonight's two predecessors and the directly selected campaign README/request/analysis/audit received complete coverage. Later CURRENT execution notices supersede stale not-started language in historical canonical/request sections.

| Input on main | Blob SHA |
|---|---|
| `RESEARCH_CONTEXT.md` | `6a20f9d99020c90f0b6dc20e1a5b236e2b579466` |
| `00_core/CLAIMS_EVIDENCE.md` | `8e7841e166f1c8eb6ccb50d26d33965391fa6c58` |
| `00_core/OPEN_QUESTIONS.md` | `be915a2002ba82cb738599567add21a8671a15ca` |
| `00_core/ROADMAP.md` | `08d5498d38134badf0c02b96b1e458e5efaec232` |
| `10_workspace/CURRENT.md` | `1a45d413cc55f54195ca3b6370ebb7ec73c14979` |
| `10_workspace/nightly/2026-10-31_01_explore_raw_fallback_quality_frontier.md` | `23423f752389f6065053814759c6711ecb66be1a` |
| `10_workspace/nightly/2026-10-31_02_stress_raw_fallback_sign_plane_tail.md` | `066036f0d9bbad24d21fbeeeac8cc3b843277b40` |
| `AGENT_WORKFLOW.md` | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| `30_experiments/2026-10-30_dec_tec_quality_frontier/README.md` | `74e61a8713edc10e780d5c5271eb379f38009eb7` |
| `30_experiments/2026-10-30_dec_tec_quality_frontier/VSC_TASK.md` | `7f318af4eeb8134be55a9870b97ea1b35e6f2a04` |
| `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/RESULT_ANALYSIS.md` | `26251845bafefefc1b4ca28af05d86e6cd7c6aef` |
| `30_experiments/runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053+0900/postrun_audit_20261030T221642_012664+0900/audit_receipt.json` | `617ba8caf99a30d95573e44c6f7942f48da47336` |
| `10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md` | `b10e1b8f72d1ed32b950be7f3c62569179362c31` |
| `10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md` | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` |

Primary literature/documentation consulted is cited at its claim. The unavailable publisher PDF for Masnick–Wolf was supplemented by the indexed original-paper introduction; no full-paper implementation theorem is imported. NIST guidance, NumPy views and communication-code reasoning do not establish a native MIMDRAM cost or numerical success.

This save adds only this report on main. RESEARCH_CONTEXT, 00_core, CURRENT, experiment artifacts/statuses, prior reports and schedulers remain unchanged.

## 8. One smallest next task

**Retain Explore/Stress's read-only tail audit of the existing2,000 C/256²/TEC/g1/L5 P0 attempts**, with matched M1/P1 and M0 identity; no new sampling. Reconcile the23 failures and all final signed residual/norm decisions. Where lossless records permit, attribute weighted error to plane and raw-DUE versus accepted-wrong branches, including same-output cross terms. If per-segment detail is absent, report that exact limit rather than inventing attribution.

This single audit determines whether a plane-priority schedule has an observed target and whether correction harms need a separate policy study. It does not certify a new L, input population or source layout. Keep C/DEC/L2 and B/TEC/L4 as the measured99% candidate pair until complete costs or new properly scoped evidence change that choice.
