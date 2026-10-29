# Alternative Search — nonuniform checkpoints and batched external service

- Night: **2026-10-30, Asia/Seoul**; heartbeat `2026-10-29T20:00:16.292Z` (05:00:16 KST).
- Branch: **main**, initially `144425abde336fa7d5bea5a0bd3ab100df87712e`.
- Predecessors: [01 Explore](2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md) and [02 Stress](2026-10-30_02_stress_external_service_selection.md), both present and read completely.
- Coverage: **COMPLETE scoped analytical Alternative-Search pass**. No native/server/GPU/Monte Carlo campaign, implementation adoption, new queue entry or experiment-status change.
- Labels distinguish **REPOSITORY EVIDENCE**, **LITERATURE FACT**, **DEDUCTION**, **MODEL**, and **PROPOSED**. No alternative is promoted to CONFIRMED.

## 1. Selection result first

**Genuinely competitive alternatives were found within the current design.** Static nonuniform completed-term windows spend existing reliability margin on fewer corrector requests, without changing C, R, arithmetic precision or total PuD MAJs. Batched external dispatch and group-local blocking can change the TEC/QEC cost ranking. A separate exact normal-verification implementation can reduce constant multiplications while preserving the original syndrome and decoder.

These are conditional operating points, not measured hardware winners. Retain Explore's uniform-g/L table as the baseline and add the following rows. P means **whole-GEMV probability of remaining within the symbol correction radius in the declared model**, not measured exact acceptance.

| M×N; p | t; g | Completed-term schedule per group | P_radius | PuD MAJs | Requests J | Whole-byte capture | Decision |
|---|---|---|---:|---:|---:|---:|---|
| 8×16;9.2e-5 | QEC;2 | Uniform L1 | 0.9952212 | 385,528 | 64 | 2,176 B | Keep Explore's only qualifying strength at this point; scheduling cannot rescue an L1-infeasible code profile |
| 256×64;1e-6 | SEC;4 | Uniform L1 | 0.991615100 | 9,197,696 | 4,096 | 77,824 B | Baseline with more radius margin |
| Same | SEC;4 | **Six length2 +52 length1 windows; first window2** | **0.990095470** | **9,197,696** | **3,712** | **70,528 B** | New feasible tradeoff:9.375% fewer requests/capture, smaller margin |
| 256×64;1e-5 | TEC;8 | Uniform L1, independent group checks | 0.9956031 | 21,849,440 | 2,048 | 108,544 B | Compare batched service; normal Cy has98,304 coefficient terms |
| Same | QEC;16 | Uniform L1, independent group checks | 0.9970776 | 27,849,568 | 1,024 | 103,424 B | Half as many calls, but131,072 normal Cy terms and wider words |
| 4096²;1e-6 | QEC;16 | Uniform L4 | 0.990625212 | 28,890,756,352 | 262,144 | 30,932,992 B | Baseline |
| Same | QEC;16 | **36 length5 +979 length4 windows; first window5** | **0.990054513** | **28,890,756,352** | **259,840** | **30,661,120 B** | New modest tradeoff:0.879% fewer requests, reduced radius margin |

The medium anchor9.2e-5 and large1e-5 no-feasible-row conclusions remain unchanged in Explore's fixed g/t grid: their L1 curves already fail. Nonuniform coarser partitions, batching or queue scheduling do not improve that L1 reliability bound.

### Width/storage contract for these rows

All numbers retain **UINT8 W/x, positive moment C[j,i]=i^j, square-padded multiplication, full live-prefix accumulators and a healthy separate corrector**. They are not signed-INT or different-code results. Read the first2t entries where applicable.

| Profile | R coefficient bits | Data ACC; check ACC bits | Additional ideal R/W storage |
|---|---|---|---:|
| N16,g2,QEC | 9/10/11/12/13/14/15/16 | 20;21/22/23/24/26/28/30/32 | 625% |
| N64,g4,SEC | 10/12 | 22;24/26 | 68.75% |
| N64,g8,TEC | 11/14/16/19/22/24 | 22;25/28/32/38/44/48 | 165.625% |
| N64,g16,QEC | 12/16/19/23/26/30/34/38 | 22;26/32/38/46/52/60/68/76 | 154.688% |
| N4096,g16,QEC | Same g16 coefficients | 28;32/36/39/46/52/60/68/76 | 154.688% |

Nonuniform schedules leave these widths, R storage and PuD arithmetic unchanged. Source-tile movement/placement remains OPEN; capture bytes are calculated and exclude headers/native alignment. The SEC and large-QEC AP/AAP work also remains25,873,024 and80,335,937,536 respectively. Aggregate work is not elapsed SIMD command time.

**REPOSITORY AUTHORITY:** v0.17/D27 makes T=0, INT, separate-corrector g/L selection primary; no PIEC retry. D28 adds actual residual quality/yield without establishing1% E2 or0.5%p accuracy loss as safe. T>0, internal-PuD correction, new codes/BIT/CRT/cones do not displace this deliverable. PIM61+3 and existing C2M work remain separate. QUEUE retains EXP27-02 BLOCKED with completed subgates, EXP27-03/04 PARTIAL, EXP28-02 analytical DONE, and EXP28-01/29-01 PROPOSED. Published pilot records are not pooled physical fault samples.

## 2. Alternative A — static nonuniform term windows

### Mechanism and calculation

**PROPOSED:** Replace the restriction “one constant L, followed by one short tail” by a predetermined integer partition

```text
ell[0],…,ell[J_group-1] >=1; sum ell = N.
```

Every boundary still follows completed terms, all data/checks use the same prefix, and each group waits for committed correction before continuing. The plan depends on the declared profile and p sensitivity, not runtime gold, injected Q, observed residual quality or a retry trigger. Metadata can store a short repeated pattern or its counts plus explicit order.

**DEDUCTION:** With the unchanged arithmetic, symbol work over the full dot is N·mul+(N−1)·add, independent of the partition. For a window ell,

```text
u_i(first) = ell*mul_i + (ell-1)*add_i
u_i(later) = ell*(mul_i+add_i).
```

Use the same q_i=1-(1-p)^u_i and Poisson-binomial B_t, then multiply all group/window B_t in log space. Both actual row-group sizes and term-window lengths must be included. The omitted first addition occurs once per dot, not once per window.

**MODEL premises:** independent per-active-bitline MAJ events and independent symbol cones, absorbing symbol errors, exact supported decoding, healthy external capture/repair and complete restoration. p remains the transferred sensitivity, not calibrated hardware BER. No MOV BER is inferred. Actual cancellation, correlations, extra faultable writes or dirty continuation need different accounting.

### Medium SEC discriminator

For g4,N64, the six numeric outputs have:

```text
mul = 232/232/232/232/370/540
add = 66/66/66/66/72/78.
```

A uniform L1 policy leaves some of its0.99-model budget unused. Six length2 windows and52 length1 windows per group consume that margin while saving six frontiers in each of64 groups. Seven length2 windows per group give P=0.989834303 and fail the target.

Put a length2 window first: moving that first length2 window later instead gives0.990046730, versus0.990095470 with it first. This is a checked initialization effect for this profile, not a universal optimal-placement theorem. Later-window order leaves the radius product unchanged in this model but can affect queue bursts, reached work and early-DUE runtime.

The normal-work crossover against Explore's feasible DEC g16/L8 changes too. DEC costs1,166,048 more PuD MAJs. With α per normal request and β per captured byte, DEC beats the new SEC plan when

```text
3,584 alpha +61,952 beta >1,166,048.
```

At β=0 the crossover is α>325.348 work-equivalents/request, compared with293.863 against uniform SEC. Thus the new schedule enlarges SEC's cost-preferred region; it does not automatically defeat DEC's wider reliability margin.

A more aggressive allocation—41 groups with six length2 windows,23 with seven—can reach3,689 calls and0.990001605. It saves only23 more calls than the simple plan and nearly exhausts the model margin. **Screen it below the one-shape plan** unless measured parameter uncertainty and service benefit justify the extra schedule classes. No global optimum over every possible partition is claimed.

### Large QEC discriminator

For4096²,g16,QEC,p1e-6, replace1024 length4 windows per group by36 length5 and979 length4 windows, first5. The request/capture saving in §1 is small but real at unchanged arithmetic/storage. The next tested one-shape plan,40 length5 plus974 length4 windows, has P≈0.989990924 and fails.

The supported-path conditional mean of nonzero-syndrome branches is approximately27,339.56 rather than27,355.65. These are each conditioned on the scheme's own all-radius event; they are not actual unconditional repairs or attempted-path runtime. Real DUE stopping, out-of-radius aliases and variable writeback still require actual records.

**Selection rule:** retain simple nonuniform partitions as additional Pareto points, not a mandatory replacement for uniform L. The first opportunity is profiles that barely allow L1 or have a short final window. If L1 itself fails, stop: coarsening cannot rescue it in this model.

## 3. Alternative B — batch independent requests; release groups locally where placement permits

### Batch dispatch without merging checksum equations

**LITERATURE FACT:** DPDK's official accelerator API uses burst-oriented asynchronous enqueue/dequeue with per-operation status; its FAQ explains that batching amortizes dispatch/MMIO overhead while increasing waiting latency. This is engineering precedent, not an ABFT implementation or a measured cost for this repository. [BBDEV §10.4](https://doc.dpdk.org/guides/prog_guide/bbdev.html#operation-processing), [DPDK FAQ](https://github.com/DPDK/dpdk/blob/main/doc/guides/faq/faq.rst).

**PROPOSED:** Batch currently ready, compatible group snapshots for transport/dispatch and coefficient-table reuse. Keep each group's full tuple, every syndrome equation, decoder result and completion identity separate. Do **not** sum syndromes across groups: cancellation between requests would change detection.

A batch does not contain future unchecked prefixes from the same blocked group. Flush partial batches at the tail or a bounded wait; never deadlock a one-group job while waiting for four requests. Group/width buckets, finite input buffers, link bandwidth, per-group ACK/patches and all normal Cy work remain charged.

Separate normal fixed setup F from width/role-dependent reduction work. For the medium pair, direct normal verification has98,304 versus131,072 coefficient terms. If b=4 independent groups share one fixed setup,

```text
normal-work = U + F*number_of_batches + d*total_Cy_terms
              + payload/response/error-path costs.
```

With illustrative F=10,000 and d=100 work-equivalents, β=γ=0 solely to isolate normal service:

| Dispatch contract | TEC g8/L1 | QEC g16/L1 | Lower normal-work score |
|---|---:|---:|---|
| One setup/request | 52,159,840 | 51,196,768 | QEC |
| One setup/4 ready groups | **36,799,840** | 43,516,768 | **TEC** |

Payload and each Cy term are unchanged; the batch counts are512 and256, versus2,048 and1,024 group decisions. This cost reversal is deterministic under the stated weights, not measured latency or a full error-dependent goodput ranking. Different setup costs, word-width arithmetic and repair service can reverse it again.

M matters: a one-group job has no same-frontier cross-group batching opportunity. Large M supplies batches but also more backlog. Tail groups with different widths may form their own partial batch. N and L determine how often batches recur. The batch size is therefore a bounded resource choice, not a universal constant4.

### Group-local blocking versus a whole-wave barrier

**PROPOSED:** Keep one outstanding snapshot per group. That group stops until its matching validation/repair/writeback completes; other independently schedulable groups may continue. This is not speculative arithmetic past an unchecked frontier and does not introduce retry.

A small **synthetic normal-path schedule** shows the significance. It assumes G private compute contexts, one finite serial verifier,64 windows, per-group compute time c, and service v=10+rg/16 normalized time units. Full-profile-width throughput and sufficient finite link bandwidth are assumed; these values are not MIMDRAM measurements.

| Medium profile | G | c | v | Global-wave barrier time | Group-local completion time |
|---|---:|---:|---:|---:|---:|
| TEC g8/L1 | 32 | 400 | 13 | 52,224 | **27,024** |
| QEC g16/L1 | 16 | 500 | 18 | **50,432** | 33,422 |

The matched closed forms are

```text
T_global =64*(c+Gv)
T_local  =c+Gv+63*max(c+v,Gv).
```

A finite FIFO event calculation reproduces them. Starting group i at phase i·v preserves these completion times while reducing peak ready requests from32/16 to one. It does **not** eliminate the G retained accumulator/continuation contexts.

**Binding implementation cost:** actual independently controlled mat ranges, scratch, immutable x access and ports must exist. Moving away from a shared lockstep x broadcast can add input buffering/traffic. If all groups occupy one indivisible SIMD schedule, use its real barrier. Width-dependent v, ingress serialization, repair branches, final drain and finite buffers must replace the toy service.

Separate normal verification and error-decoding pools may keep an error branch from blocking unrelated clean groups, but the extra engine/queues are additional resources. Stress's larger QEC error-service demand remains relevant; load depends on actual reached branch frequency and service distribution, not J alone.

**PRIOR WORK / standards context:** Le Boudec–Thiran derive backlog/delay from explicit arrival and service guarantees. IETF RFC9320 applies bounded-latency/backlog accounting to deterministic networks and distinguishes admission/queuing stages; it is **Informational**, not an ABFT hardware standard. These frameworks motivate explicit burst, buffer and service contracts, not free bandwidth or automatic queue stability here. [Network Calculus §1.4](https://leboudec.github.io/netcal/latex/netCalBook.pdf), [RFC9320](https://www.rfc-editor.org/rfc/rfc9320.html).

## 4. Secondary external implementation — exact transformed normal verification

Stress correctly warns that normal service is not proportional only to request count. The direct gr-term model is also an implementation choice.

**LITERATURE FACT:** Signed Stirling numbers relate powers and falling factorials; the inverse uses Stirling numbers of the second kind. [NIST DLMF26.8.7 and26.8.10](https://dlmf.nist.gov/26.8#E7). The following is a proposed application of classical identities, not new coding theory.

For captured data y_i, define B_k=Σ_i binomial(i,k)y_i. A truncated Horner evaluation of P(1+v), P(t)=Σ_i y_i t^i, computes B with additions. Let T[k,j] be signed Stirling-first coefficients, with diagonal1. Then

```text
u_k = k!*B_k - sum_j T[k,j]*z_j
    = sum_j T[k,j]*(Cy-z)_j.
```

T is an integer lower-triangular matrix with determinant1. Thus **u=0 iff the original syndrome s=0 for every received tuple**, including arbitrary check corruption and unsupported aliases. On alarm, invert exactly using Stirling-second coefficients, or recompute s and charge that work, then call the **unchanged original decoder**.

This does not re-encode R, change C, assume sparsity in transformed check coordinates, reduce equations or trust PuD to calculate the syndrome. It preserves the old acceptance/decoder interface when implemented with exact bounds.

| Per normal request | Direct TEC g8/r6 | Transformed TEC | Direct QEC g16/r8 | Transformed QEC |
|---|---:|---:|---:|---:|
| Add/subtract operations | 48 | 48 | 128 | 128 |
| Nonunit constant multiplications | 35 | **13** | 105 | **26** |

Counts include Horner, transformation of z, factorial scaling and final subtraction; copies and coefficients±1 are treated separately. Across the medium pair, transformed nonunit multiplication counts are both26,624, versus direct71,680/107,520. Addition totals remain98,304/131,072.

For an explicit common-operation sensitivity, F=10,000/request, addition=100 and nonunit multiplication=100 work-equivalents:

| External normal implementation | TEC score | QEC score | Preferred |
|---|---:|---:|---|
| Direct moment reductions | **59,327,840** | 61,948,768 | TEC |
| Exact transformed filter | 54,822,240 | **53,859,168** | QEC |

These are new declared cost examples, not additions to the batching example. Width/constant-specific implementation can invalidate equal operation weights. Alarm-path inversion increases error service and must enter c1.

The transform provides **no final-residual width saving**. For the full unsigned return contracts, conservative signed transformed widths are

```text
TEC: 26/29/33/40/46/50
QEC: 27/33/39/48/54/62/70/78.
```

The corresponding direct maxima are49 and77 bits. Full exact buffers, widen-before-arithmetic and locator bounds remain necessary. Horner consumes data in reverse coefficient order and therefore needs retained capture/reverse reads. Existing64-bit ports or OD-ECC are not automatically suitable.

**Disposition:** useful service sensitivity, subordinate to the g/L table. Evaluate with actual normal/alarm widths and shift/add costs before preferring it. It does not justify a new code or an independent implementation campaign ahead of the current callback/residual task.

## 5. Required six-axis comparison

| Alternative | Fault coverage | Miscorrection / SDC | Retry behavior | Precision / threshold | Storage / compute | Implementation complexity |
|---|---|---|---|---|---|---|
| Static mixed term windows | Same t-symbol envelope at each valid prefix; fewer checks spend modeled radius margin | Unsupported aliases remain; lower P margin must remain visible | None; failed correction/closure→DUE | Same full-prefix widths; exact T0 | Same R and PuD arithmetic, fewer captures/decisions; small schedule metadata | Static prefix plan, both tails, actual restoration and per-group identity |
| Batched dispatch | Same independent group checks when every equation/status is retained | No new coverage; aggregation/cancellation or dropped records would be invalid | None; group stays blocked until committed completion | Full captured words; T0 unchanged | Amortizes setup/headers, not payload or Cy terms; buffers and wait increase | Bounded batching/flush, width buckets, per-operation results and backpressure |
| Group-local release/phasing | Same per-group model only if primitives/physical containment remain qualified | Stale or mismatched callbacks remain hazards; no alias reduction | None; no unchecked dependent progress | Same exact widths/T0 | Same work/capture, possible overlap; extra contexts, activation access and queues | Independent mat placement, one outstanding/group, finite scheduling and final drain |
| Exact transformed external filter | Exactly equivalent zero test and original decoding with bounded arithmetic | Preserves every old alias/outcome; not extra redundancy | None | Some transformed words one bit wider; exact T0 essential | Fewer nonunit constant multiplies; same adds; alarm inversion and buffer costs | Classical integer transform, original-basis decoding, width/constant-specific implementation |

No alternative licenses ignoring Stress's check-only t+1 alias, assigning every radius violation to DUE, or writing a stale corrected prefix over later progress. Final publication still requires every group's last update to be checked and every future-consumed state to be correct or dead.

D28's actual exact/DUE/wrong-accepted, E2/absolute-error tails, yield, P(return∧quality), accuracy/PPL and measured service columns remain **OPEN** for these configurations. A smaller checker count or affected-group fraction supplies no residual-magnitude bound. The candidate1% E2 and0.5%p accuracy targets are not used to turn an infeasible exact row into a pass.

## 6. Calculations performed and reproducibility

Only bounded in-memory JavaScript/BigInt mathematics and deterministic event schedules ran:

- Rebuilt the selected SEC g4/N64 and QEC g16/N4096 moment widths/exposures; replayed uniform baselines and11 fixed SEC1/2 schedules plus three QEC4/5 schedules. The first-window omission, total terms and full-word byte rounding were checked. No universal nonuniform-schedule optimum is claimed.
- Independent mathematical review reproduced the new uniform-per-group mixed schedules and their model probabilities. Larger heterogeneous edge-budget schedules were screened, not promoted.
- Checked batching and transformed-filter work-score reversals from their stated integer weights; they are not timings.
- Executed finite normal-path FIFO schedules:2 profiles×2 initial-phase policies,6,144 total group requests, matching the closed-form completions and ready-buffer peaks.
- Exact BigInt checks on128 captured tuples across TEC/QEC verified896 transformed residual/inverse equations and Horner binomial coefficients, including full-width patterns. Computed conservative signed bounds from all allowed return bits. No actual decoder, callback implementation or injected-MAJ trace was exercised.

Reproduce the window probabilities with q=-expm1(u·log1p(-p)), the Poisson-binomial polynomial product Π_i[(1-q_i)+q_i z], positive tail sums above degree t, and log1p(-tail) composition. Use actual group size and each ell. The schedule definitions in §1 sum exactly to64 or4096.

For the transformed bounds, if Ymax=2^A_d−1 and Zmax,j=2^A_j−1,

```text
Bmax,k = Ymax * sum_i binomial(i,k)
u_lo,k = -sum_[T(k,j)>0] T(k,j)*Zmax,j
u_hi,k = k!*Bmax,k +sum_[T(k,j)<0] |T(k,j)|*Zmax,j.
```

Declare the accumulation order and bound intermediates as well. Deterministic arithmetic has no empirical CI; a measured99% claim needs the actual attempt denominator and confidence/tail accounting.

## 7. Scoped main-branch read ledger

Required inputs were freshly fetched from main. Previously fully read unchanged context/core/workflow portions were reconciled by exact content identity, and all changes were read. CURRENT, tonight's predecessors and the two focused active notes received complete coverage. Other reads were limited to directly CURRENT-linked evidence/status sources; no historical report chain, nested run archive or unlinked project code was opened. QUEUE coverage was its current focus/quality notices and relevant EXP27/28 status prefix.

| Input | Blob SHA |
|---|---|
| `RESEARCH_CONTEXT.md` | `c6e3608dc595650099955edf65b9580dea58b4a0` |
| `00_core/CLAIMS_EVIDENCE.md` | `538d9f2aee5916cccd38c34bdc8d8519f20d5e1e` |
| `00_core/OPEN_QUESTIONS.md` | `1e747a4e082cd4d88c70d98971dc24685a7e3eb1` |
| `00_core/ROADMAP.md` | `6777ab564a98e2c0e20c2c237119af408322255e` |
| `10_workspace/CURRENT.md` | `5468f30a3b506b56259b4b8907baa2689b705764` |
| `10_workspace/nightly/2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md` | `0d7f0d4b9ea83a5a4082c24da150788ccf9a48be` |
| `10_workspace/nightly/2026-10-30_02_stress_external_service_selection.md` | `c39e5342bd9e3a2ec0e8760e245c2bfb2dfe22c1` |
| `AGENT_WORKFLOW.md` | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| `10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md` | `b10e1b8f72d1ed32b950be7f3c62569179362c31` |
| `10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md` | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` |
| `30_experiments/QUEUE.md` | `69dec53e1cbead71320bf5e7a7091b7b32bae0e3` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md` | `e187d1780bde61d06816957a2b3d4bc7e8078184` |
| `10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md` | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` |
| `30_experiments/2026-10-28_pudghost_ber_analysis/README.md` | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` |

External reading was limited to the cited primary documentation/math/queue references. Literature facts and established identities do not supply this design's native costs. The report is the only requested write; context/core, CURRENT, QUEUE, prior results and schedules remain unchanged.

## 8. One smallest next task

**PROPOSED: retain the existing single residual/return-and-callback accounting task**, on a verified compatible immutable primary-moment TEC G4,N16,L4 case. Reuse retained output/gold/event records if available; otherwise identify the bounded functional replay required without launching it here. In that same record separate fixed dispatch, full-width normal verification, alarm decoding, transfer/ACK/patch and committed writeback, with group/prefix identity and actual completion order.

Those measurements can populate F,c0,c1 and a finite trace replay for uniform/mixed windows and bounded batching while also preserving D28's residual/yield outputs. Do not require new GPU/native/RTL or a new transformed-filter implementation before using the parametric table. All proposed alternatives remain PROPOSED.
