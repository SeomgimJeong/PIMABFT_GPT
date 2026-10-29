# Stress / Falsify — external service can reverse the g,L choice

- Night: **2026-10-30, Asia/Seoul**; trigger `2026-10-29T17:55:14.171Z` (02:55:14 KST).
- Read/write branch: **main**; read snapshot `2b44edb57575a862869de8a4b608594636174ca3`.
- Predecessor: [tonight's Explore](2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md), blob `0d7f0d4b9ea83a5a4082c24da150788ccf9a48be`.
- Coverage: **COMPLETE scoped analytical Stress pass**; no missing predecessor. This does not mark a functional/native experiment complete.
- Evidence: deterministic in-memory calculations and scoped repository reading. No new server/GPU/native/Monte Carlo campaign, simulator installation, code change or queue entry.

## 1. Decision first

**Explore's conditional g,L table survives.** Independent replay reproduced its17 nonempty selections, widths, arithmetic/traffic totals, all-integer-L choices and reported cost crossovers. Its L1 feasibility pruning is valid under the stated fixed absorbing-error model.

The selection is **not robust to treating all corrector calls as equal work**:

- For M256,N64,p1e-5, feasible TEC g8/L1 and QEC g16/L1 make2,048 and1,024 calls. A simple direct Cy reduction model has **98,304 versus131,072 coefficient terms**, so QEC performs one-third more normal reduction work despite half the calls.
- Allowing QEC twice TEC's per-call normal service reverses an explicit common-cost preference without changing either radius probability.
- For4096²,p1e-6, QEC g16/L4 has four times fewer calls than TEC g16/L1 but approximately **27,355.65 versus17,609.65 nonzero-syndrome branches on modeled all-in-radius completed attempts**. A bounded error-service sensitivity reverses the normal-only work ranking.

These do not falsify Explore's parametric equations; they falsify an **unqualified extension from fewer callbacks to a cheaper external corrector**. Hardware recommendation requires role/width-dependent normal service, actual repair-path work and the finite resource schedule. Those are OPEN parameters, not reasons to withhold the useful analytical table.

No serious counterexample was found inside all of the stated healthy capture, exact decoder, frozen-prefix and complete-restoration premises. Accepted miscorrection outside the radius and stale callbacks remain important implementation controls, with their scope stated below.

## 2. Current authority and what is actually being selected

**REPOSITORY EVIDENCE:** context v0.17/D27 and CURRENT now make the primary question T=0, INT PuD with a **separate corrector**, choosing g and completed-term interval L for W[M,N]. PIEC has no retry; data and checks are faultable. Healthy external capture/verification/repair is an explicit reliability baseline with finite costs.

D28 adds final residual quality, model quality and yield. It does not establish1% E2 or0.5%p accuracy loss as safe, change syndrome T, or approve a new quality/native campaign. PuD-internal decoding, BIT/Pascal/CRT/replication and T>0 are not prerequisites or replacement axes. PIM61+3 and existing C2M work remain separate.

Tonight's table is explicitly **UINT8 positive moment code, square-padded per-role arithmetic and independent absorbing symbol cones**. Its P is whole-GEMV **in-radius probability**, not measured exact accepted/DUE/SDC or quality goodput.

The current statuses remain: EXP27-02 BLOCKED with completed proxy/functional subgates; EXP27-03/04 PARTIAL completed with remaining approved work; EXP28-02 analytical DONE; EXP28-01/29-01 PROPOSED. Existing17,234 jobs/763,932 heterogeneous records do not validate these large wide-word profiles or create a pooled physical BER denominator.

## 3. The decisive feasible comparisons reproduce

| Shape / p | Candidate | Whole-radius P | Planned PuD MAJs | Calls J | Byte-aligned capture |
|---|---|---:|---:|---:|---:|
| 256×64 /1e-5 | TEC g8/L1 | 0.9956031 | 21,849,440 | 2,048 | 108,544 B |
| Same | QEC g16/L1 | 0.9970776 | 27,849,568 | 1,024 | 103,424 B |
| 4096×4096 /1e-6 | TEC g16/L1 | 0.998223956 | 17,759,184,128 | 1,048,576 | 103,809,024 B |
| Same | QEC g16/L4 | 0.990625212 | 28,890,756,352 | 262,144 | 30,932,992 B |

All four pass the declared0.99 radius target; passing does not remove their unknown actual outcomes or service costs. Counts are full planned attempts, not early-abort runtime measurements. The medium pair trades arithmetic for calls/bandwidth; the large pair also trades stronger-code exposure and lower radius margin against service volume.

### L1 pruning did not break

Under the same primitive-event realization, a coarse window's set of corrupted symbols is the union of its refined one-term sets in the absorbing model. Each refined set is a subset of that union. If every coarse window is within t, every refined window is within t. Refinement adds no modeled arithmetic exposures, and supported corrections restore clean state. Therefore L1 gives the highest radius probability for a fixed g,t in this model.

This proof would not cover real cancellation/overwrite, added faultable repair commands or dirty continuation state. Those are expressly outside this calculation; it does not prove universal hardware monotonicity.

Independent reviewers reproduced144 profile combinations,62 L1-feasible profiles and34,640 interval evaluations, including duplicate actual-tail profiles retained in that count. The L6 and L22 choices and both kinds of tails reproduce. For M10,N18,g4,L5, the check gives groups4/4/2, windows5/5/5/3, J12, capture2,820 bits,308,565 MAJs and P≈0.999999878435. No erroneous omission of the first addition at every checkpoint was found.

## 4. Normal corrector cost: a concrete preference reversal

Write α_T and α_Q for normal service work per request of the medium TEC and QEC profiles, and β for per-byte inbound work. Ignoring error-path work only for this comparison,

```text
C_Q - C_T =
  6,000,128
  + 1,024 α_Q - 2,048 α_T
  - 5,120 β.
```

Thus QEC wins iff

```text
2,048 α_T - 1,024 α_Q + 5,120 β > 6,000,128.
```

The published shared-α crossover is recovered when α_T=α_Q. It is not the general role-dependent condition.

At β=0:

| Explicit service assumption | C_Q−C_T, work units | Preferred by this normal-work score |
|---|---:|---|
| α_T=α_Q=10,000 | −4,239,872 | QEC |
| α_T=10,000; α_Q=20,000 | +6,000,128 | TEC |

This is a declared parameter example, not measured decoder latency. No fault, code or reliability target was changed to produce the reversal.

A simple service implementation can expose why role dependence matters. Direct formation of all Cy rows visits g·r coefficient terms per request:

```text
TEC g8,r6:   48 terms/request ×2,048 = 98,304 terms
QEC g16,r8: 128 terms/request ×1,024 =131,072 terms.
```

If that component dominates and has a common cost per term, QEC's aggregate normal reduction work is33.3% larger. Wider words and multiprecision may increase the difference. This is **one explicit engine model**, not a universal lower bound: constants, shifts, structured reductions and parallel hardware can change the service. Fixed request overhead or bandwidth savings can still favor QEC.

### Queue feasibility can reverse too

For an illustrative common producer wave interval Δ, E1 and no other bottleneck:

```text
TEC: 32 groups ×c0_T, c0_T=0.025Δ →0.8Δ of engine service
QEC: 16 groups ×c0_Q, c0_Q=0.1Δ   →1.6Δ.
```

TEC clears the normal wave; QEC cannot under that declared interval. The examples do not infer equal producer term times from MAJ totals—actual layout-specific τ remains OPEN.

With the barrier baseline, overload must produce backpressure/drain cost. It does not license dropped requests, unchecked continuation or optimistic unchanged producer throughput. Passing a mean utilization or separate link/engine inequality is still not a complete serialized-stage deadline proof, as Explore already notes.

## 5. Error-path service: fewer calls can mean more repairs

Explore sets γ=0 for its clean crossover examples and correctly leaves actual error-path demand unresolved. A useful bounded refinement is possible **inside the same probability model** without inventing fault amplitudes.

For frontier s, let B_s=Pr(Q_s≤t) and P0_s=Pr(Q_s=0). On all-in-radius attempts, exact full-spark H implies:

- Q=0 gives syndrome0.
- Any1≤Q≤t gives nonzero syndrome and invokes the supported error branch.

Independent frontiers and perfect restoration let conditioning on the whole all-radius event factorize. Hence

```text
E[A_error | all-radius] = Σ_s (B_s-P0_s)/B_s.
```

The decoder still uses its actual syndrome, not injected Q or gold. Q is used only to derive the model probability.

For the large comparison:

| Profile | Planned requests | E[nonzero-syndrome branches \| its own all-radius event] |
|---|---:|---:|
| TEC g16/L1 | 1,048,576 | 17,609.6469583 |
| QEC g16/L4 | 262,144 | 27,355.6509710 |
| QEC−TEC | −786,432 | +9,746.0040128 |

The QEC ordinary frontier has more accumulated exposure per window; fewer frontiers do not force fewer error branches.

Consider the **conditional planned full-attempt work score** on these supported completed paths, with common α=15,000, β=0 and common γ per nonzero-syndrome branch:

```text
normal-only C_Q-C_T = -664,907,776
C_Q-C_T including error service
 = -664,907,776 + 9,746.0040128 γ.
```

At γ≈68,223.63 the preference flips. At γ=100,000 the difference is **+309,692,625.28**, favoring TEC instead of the normal-only QEC preference.

**Limits of this stress calculation:** each scheme is conditioned on **its own** all-radius event. The result is not a matched-population experiment, actual unconditional runtime or measured exact/quality-goodput ranking. Real DUE stopping, out-of-radius decoding, callback sizes, service-time variability, return policy and finite queues must be measured on reached requests. Uniform α/γ are sensitivity parameters; actual service can differ by g,r,width and correction support.

The calculation nevertheless falsifies a general “four times fewer checks means four times less correction work” inference while preserving the useful current table. It supplies a concrete error-service scale at which that conditional starting choice changes.

## 6. Reliability attacks on a healthy separate corrector

### Out-of-radius checksum-only faults can create data SDC

External logic being healthy does not make a bounded decoder omniscient. For moment node i=1, C[:,1]=(1,…,1). At r=2t, start from a zero codeword with all data healthy and change only the first t+1 checks to +1. The syndrome is

```text
(-1 repeated t+1 times, 0 repeated t-1 times).
```

It equals the syndrome of the t-sparse alternative d with data1=−1 and the remaining t−1 checks=−1. Subtracting d produces wrong data1=1 and every check=1, with zero full residual. For QEC, five erroneous checks can therefore make legitimate four-coordinate correction overwrite healthy data.

This known algebraic boundary was rechecked as a small control; it is not a new single-MAJ vulnerability or a counterexample to support≤t correction. An actual primitive graph must establish reachability/amplitudes; one shared command is not one correlated bitline event. It specifically forbids translating radius-exceedance mass into DUE-only or harmless checksum-only outcomes.

T=0 does not reject a different valid codeword. Repeating the same H check cannot distinguish it. The exact-label record must preserve wrong acceptance even if later quality evaluation finds the error tolerable.

### A stale callback can silently undo later progress—but is excluded here

A deterministic implementation control needs no extra physical fault:

```text
correct prefix k =5; captured faulty value=6
corrector repairs that snapshot to5
next legitimate contribution=7
unchecked continuation has reached13
blindly writing the old corrected full prefix gives5, not intended12.
```

If the old data/check tuple is refreshed together it can remain a valid **old** codeword, so a group-local syndrome does not establish that the current N-prefix result was preserved. Out-of-order processing can similarly let an old valid callback overwrite a newer valid tuple.

**This removes a stated invariant, so it does not refute tonight's baseline.** The Explore barrier freezes the group until correction is committed; then5+7=12. Coherent group/prefix/format identity, committed writeback and later reads must be implemented consistently. This is a baseline implementation control, not a request for a new selector/control-fault campaign.

### State, transport and width limits

- Separate-corrector health plus healthy capture/writeback is a permitted reliability assumption here. It must not be attacked by silently injecting transfer/controller faults. Their finite timing/bytes remain charged.
- Actual PuD MAJs used for repair/canonicalization would add exposure and can change L1 dominance or the selected L; they cannot inherit the healthy-external model without qualification.
- Live ACC/carry/limbs/copied partials must be repaired or made dead before reuse. Repairing only the displayed tuple is insufficient.
- The large QEC check can return76 bits; the corresponding syndrome row needs77 bits under this return contract, and locator intermediates can need more. A “healthy external CPU” does not prove a64-bit port/kernel can implement it.
- PIM persistent MAC/ACC lane reuse remains a separate existing panel. It is not an IID PuD rate or an extra premise for today's g,L ranking. Replaying the same permanent bad path need not help, and accepted aliases have no rejection trigger.

No T>0, FP/NaN, erasure or new internal-corrector axis was introduced. Current D27 explicitly defers them.

## 7. Radius, residual quality and yield remain distinct

No numeric output vectors or model executions were generated here. A radius probability supplies no actual out-of-radius partition, amplitude distribution or model-accuracy result.

Explore's OPEN cells survive the attack:

- Actual exact accepted / DUE / wrong accepted for the selected width/schedule.
- Final E2/absolute RMS/E∞ tails, high-bit/sign changes and output concentration.
- P(return), P(quality|return) and P(return∧quality).
- Model accuracy/PPL against the same clean quantized baseline.
- Actual reached normal/error callback work and end-to-end time.

Same-output cancellation is a valid property of an observed final residual, not a license to average signed errors across outputs or runs. A tiny affected-group fraction alone does not bound residual magnitudes. In-radius exact guarantees and out-of-radius quality assumptions must not be mixed to make a candidate pass the current target. Candidate1% E2 or0.5%p accuracy loss is still a proposed search point.

The external-corrector selection can proceed parametrically with these OPEN fields; finishing a new GPU/native/RTL package is not a prerequisite to the scoped table.

## 8. Verification and source receipt

**Bounded new/replayed work:**

- Independent reviewers reproduced all17 selected rows,144 profile combinations and34,640 integer-L cases, including initialization and both tails.
- Work/traffic crossovers reproduce6,000,128/(1,024 calls;5,120 bytes), TEC bandwidth β≈159.51855, SEC→DEC α≈293.86290 and the large11,131,572,224/(786,432 calls;72,876,032 bytes).
- Coordinator independently rebuilt both large role-width/exposure profiles, Poisson-binomial laws and whole-radius probabilities; derived/replayed conditional error-branch means and the γ crossover. A second mathematical review reproduced those new values.
- Direct arithmetic checked the service-weight and queue examples. A small exact moment-code control checked the checksum-only syndrome alias; no real decoder, callback implementation or native restoration was run.
- BigInt was used for coefficient/range construction. Probability recurrences use stable q=-expm1(u*log1p(-p)), positive tail sums and log-space products. Deterministic calculations have no empirical CI and are not physical samples.

Source reading followed required context/core/CURRENT and then only directly CURRENT-linked relevant files plus the named workflow. No nested result/code archive, unlinked historical proposal chain or repository-wide tree scan was used. The explicitly linked October29 synthesis was read only for retained findings/status; its superseded BIT/CRT priority did not displace D27. External literature was not needed for these exact algebra/cost countermodels; source counts were reused from the linked audited analysis rather than newly asserted upstream execution.

| Path | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | `c6e3608dc595650099955edf65b9580dea58b4a0` | Complete coverage by prior-body reconciliation; all changes read |
| 00_core/CLAIMS_EVIDENCE.md | `538d9f2aee5916cccd38c34bdc8d8519f20d5e1e` | Full relevant body / team coverage |
| 00_core/OPEN_QUESTIONS.md | `1e747a4e082cd4d88c70d98971dc24685a7e3eb1` | Complete coverage by prior-body reconciliation; all changes read |
| 00_core/ROADMAP.md | `6777ab564a98e2c0e20c2c237119af408322255e` | Complete coverage by prior-body reconciliation; all changes read |
| 10_workspace/CURRENT.md | `5468f30a3b506b56259b4b8907baa2689b705764` | Full relevant body / team coverage |
| AGENT_WORKFLOW.md | `f75dbcf591c97313d255b6a8dfc23e78375a149f` | Full relevant body / team coverage |
| 10_workspace/nightly/2026-10-30_01_explore_external_corrector_group_checkpoint_selection.md | `0d7f0d4b9ea83a5a4082c24da150788ccf9a48be` | Full relevant body / team coverage |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | `b10e1b8f72d1ed32b950be7f3c62569179362c31` | Full relevant body / team coverage |
| 10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md | `b91b4c0e561dcb126a9faf518a4f1608da84d10f` | Full relevant body / team coverage |
| 10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` | Fresh identical blob reconciled with prior full read; linked artifacts not opened |
| 30_experiments/2026-10-28_pudghost_ber_analysis/README.md | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` | Fresh identical blob reconciled with prior full read; linked artifacts not opened |
| 30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md | `e187d1780bde61d06816957a2b3d4bc7e8078184` | Fresh identical blob reconciled with prior full read; linked artifacts not opened |
| 10_workspace/nightly/2026-10-29_04_summary_wide_checks_bit_frontier_gate.md | `22eed4a7db56363e0b11efec169c5a8fa0cb6b7b` | Decision, evidence/status and survived/falsified findings; later proposal detail not used |
| 30_experiments/QUEUE.md | `69dec53e1cbead71320bf5e7a7091b7b32bae0e3` | Current focus/quality notices and relevant EXP27/28 status sections only |

This publication is confined to this dated Stress report on **main**. It does not modify context/core, CURRENT, queue or experiment status, schedulers, prior evidence, or any CONFIRMED proposal.

## 9. One smallest next task

**PROPOSED: keep Explore's single residual/return-and-callback accounting task.** On one verified compatible immutable primary-moment TEC G4,N16,L4 profile, reuse retained outputs/gold if available; otherwise identify the required bounded functional replay without launching it here. In the same record capture actual decoder residuals/return status and normal/error service work, ACK/repair bytes and commit completion. This one instrumentation task tests whether observed branch/cost and residual tails can change the g,L choice. It does not open a new code, quality-model, native or RTL campaign.
