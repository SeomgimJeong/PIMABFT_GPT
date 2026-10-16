# PIEC Alternative Search — preserve recovery evidence before aggregation

- **Date:** 2026-10-16, Asia/Seoul.
- **Status: PARTIAL — current-night Explore remains absent; the newly arrived current-night Stress was read before saving.**
- **Missing input:** 2026-10-16_01_explore_*.md.
- **Initial read head:** dddeb5d726757220c14cefd60cca6f8ec6b76223, main. **Refreshed source head:** d978abec263e9f51d1d52cf9cbd6f93af5f80c16; CURRENT remained unchanged.
- **Comparison sources:** targeted latest available [October15 Explore](2026-10-15_01_explore_sparse_checks_adaptive_lane_recovery.md), and the subsequently arrived [October16 PARTIAL Stress](2026-10-16_02_stress_partial_sparse_checksum_boundaries.md). The October15 report is not substituted for today's missing Explore.
- **Priority:** [CURRENT](../CURRENT.md) and the [group-size guarantee/cost handoff](../active/2026-10-13_group_size_guarantees_and_cost.md). All integrations below remain PROPOSED.

## 1. Result and limitation

**Two conditionally competitive alternatives were found for the latest available candidate:** preserve a disagreement witness while P is assembled, or delay the Q row-copy pass until an informative stripe has been selected. Both recover useful information that would otherwise be discarded by aggregation.

The first replaces a four-row diagnostic replay with **one row**, using only a small trusted witness record. The second captures a diagnostic scalar from an **already required Q row-copy pass**, needing no extra row executions but imposing a phase barrier. These are changes to evidence representation and scheduling, not new checksum-distance theorems or claims to have invented selective redundancy.

Neither reduces the candidate's large coefficient-storage overhead or establishes a native implementation. At G256, replacing four replay dots by one changes a 3GK baseline's worst row-product count from772K to769K: useful for recovery, modest for total work. The newly arrived October16 Stress was incorporated below: its rounded-global-tag counterexample remains unresolved by these recovery optimizations. Missing October16 Explore prevents claiming a complete current-night candidate comparison. Reconcile that input when it becomes available.

No branch, PR, scheduler action, canonical promotion or experiment execution is proposed by saving this report.

## 2. The actual comparison candidate

**Repository facts from the targeted October15 read.** Candidate S uses G=4q rows, four reused primary owners, one foreign P helper and one distinct Q helper:

\[
P_j=\sum_{\ell=0}^{3}f_{j\ell},\qquad
Q=\sum_{j,\ell}a_\ell f_{j\ell},\qquad
a=(-2,-1,1,2).
\]

The healthy row function f includes its exact native execution profile. The captured syndrome is

\[
v_j=\sum_\ell A_{j\ell}-\widehat P_j,\quad
E=\sum_jv_j,\quad
w=\sum_{j,\ell}a_\ell A_{j\ell}-\widehat Q.
\]

Under the exact finite, one-fixed-owner model:

- A primary-lane error vector e gives \((v,w)=(e,a_\ell\sum e)\).
- A P-helper error gives arbitrary v and w=0.
- A Q-helper error gives v=0 and possibly nonzero w.

Thus v≠0 excludes Q as the sole defective owner. If E≠0, the tag relation identifies a primary owner or the P helper. If v≠0 but E=w=0, the initial compressed checks are ambiguous. The proposed October15 decoder replays **all four rows of one nonzero-v stripe** on Q, then reconstructs the bad primary owner's rows from healthy P and survivors, or rebuilds P if the helper is bad.

**Newly available current-night Stress.** Its exact queued sparse theorem survived its audit, while a hypothetical E4M3/two-level FP32-check port has a raw-bit ambiguity at G64/G128/G256: the global tag loses a distinguishing small term. That is an encoding-information failure, not a replay-count problem. Both alternatives below retain exact native eligibility and do not repair that rounded port.

A separately proposed reserved-helper variant executes only P initially. Its unused sixth owner is healthy after an eligible P alarm and replays four rows on every alarm. It retains canonical stored Q for the independent W/R storage obligation. It is not the queued S pilot.

The current queue's EXP-20261014-01 remains PROPOSED. Its original sparse S decoder does not implement this adaptive extension; no queue contract is silently changed here. Completed EXP-20261011-01 and Stage0/K32 EXP-20261011-02 remain model-specific DONE evidence. Their source-backed counts are not native matching, larger-group cost or physical-rate results.

### Scope retained

W/R raw single-bit storage cases and MAC cases remain separate. A stored fault stays until correct rewrite; same-cell recurrence follows renewed exposure. A persistent MAC owner survives reset. Shared x, metadata, scales, verifier, ordinary addressing/control and declared trusted retention/assembly keep their stated boundaries. No selector, RowHammer, burst, joint cell+MAC or permanent stuck-storage target is added.

Keep initial FP8, checksum correction/retry and one preselected metadata T. FP threshold/calibration, task quality and numerical correction evaluation remain user-DEFERRED. A positive T may intentionally retain a numerical error; exact recovery is not claimed for every accepted invocation.

## 3. Prior work, standards and what is new here

**Literature fact — selective third execution is established.** Liang–Mishra–Wu compare an original computation with a recomputation and trigger another recomputation on disagreement. Their published claim distinguishes transient SEU correction from permanent SEL detection; it does not prove correction of PIEC's persistent lane. [*Error correction on-demand*, IEEE TC56(2), 2007, author/institutional record](https://digitalcommons.mtu.edu/michigantech-p/10974/).

**Literature fact — replay organization depends on its fault assumptions.** Otsuka–Ito use DMR comparison and replay of necessary operations with separately retained correct inputs. Their model assumes isolated soft errors and nonpersistent combinational effects. Our persistent-owner argument must instead come from the explicit independent owner certificate. [IEICE2025, §§2.1–2.4](https://globals.ieice.org/en_transactions/fundamentals/10.1587/transfun.2024VLP0014/_f).

**Literature fact — ABFT can target recomputation.** BLIS ABFT work discusses checksum-localized entry/micro-kernel recomputation and deferred scheduling. Its conclusion excludes failures during checkpointing/rollback/recomputation and assumes safe caches/main memory. Neither its timing nor those assumptions are PIM guarantees. [Smith et al., *Towards ABFT for BLIS GEMM*, §§4–5,7](https://www.cs.utexas.edu/~flame/pubs/FLAWN76.pdf).

**Arithmetic/standards boundary.** IEEE754 compliance alone does not make different dot/reduction organizations bit-identical or numerically equal. Primary, check-copy and replay functions still require an explicit matched profile. [NVIDIA, *Floating Point and IEEE754*, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html). No IEEE/JEDEC or safety-standard conformity is inferred for these proposals, and packet Link ECC/metadata is not assumed to be usable array redundancy.

**New deployment proposals.** Capture an informative disagreement *before* P discards row-level evidence, or arrange for a selected local tag to be retained *during* an existing Q pass. The healthy replay path, native arithmetic and storage eligibility are explicit preconditions. These are more specific than simply retaining every copy or repeatedly running the same defective lane.

## 4. Alternative A — streaming mismatch witness

### 4.1 What changes

This alternative applies when P is already formed from **matching native row returns** B computed on the P helper:

\[
\widehat P_j=\sum_{\ell=0}^{3}B_{j\ell}
\]

in trusted exact assembly. It does not apply for free to an encoded wide P dot, which never exposes those four native row targets.

As each B_i arrives at a trusted observer, compare it with the corresponding captured primary A_i. Latch the first **exact numerical** disagreement:

\[
\mathcal W=(i,A_i,B_i).
\]

Retain the raw words for provenance, but choose the witness by finite numerical inequality. Do not use the first raw mismatch unless healthy bitwise identity is separately certified: a harmless +0/−0 difference could otherwise precede the informative numerical disagreement.

No need to retain the full B vector. An illustrative record with a32-bit index, two raw32 words and validity flags occupies16 payload bytes; framing/profile identification, retention protection and interface placement remain additional obligations. A may already be retained, but the provenance record should be explicit.

Keep S's initial acceptance decision. Enter this adjudication only on its qualified above-T cancellation branch v≠0,E=w=0, or on the reserved-helper variant's eligible alarm. Structural capture/comparison is not filtered by T.

### 4.2 Why one row is enough

**Derivation under the stated model:**

1. Exact \(\widehat P_j=\sum B_{j\ell}\) gives \(v_j=\sum_\ell(A_{j\ell}-B_{j\ell})\). Therefore v≠0 guarantees a numerical disagreement exists and the latch is valid.
2. v≠0 excludes Q as the sole faulty owner in S. In the reserved-helper version, a genuine alarm excludes the unused helper as well.
3. Replay only the latched row i on that qualified healthy helper, using the same pristine W, captured x and matched row function. Let the fresh result be c=f_i.
4. If c=A_i, the P helper is faulty. All primary outputs are healthy; preserve them and rebuild P.
5. If c=B_i, the primary owner of i is faulty and P is healthy. Reconstruct every row belonging to that owner from its P stripe and the other three primary outputs.
6. A third value, invalid return, changed execution/input contract or inconsistent owner relation requires abstention and bounded uncertain handling.

A_i and B_i are distinct, so both choices cannot be true. The witness need not be in the first nonzero-v stripe: a P-helper error can produce cancelling internal discrepancies in one stripe, and the healthy replay still correctly identifies it.

The reconstruction remains

\[
y^\star_{j\ell}=\widehat P_j-\sum_{k\ne\ell}A_{jk}.
\]

All terms are healthy after owner qualification. Recheck all P and independently retained Q where S promises it, validate serialization/ranges, and publish through the trusted output path. The reserved-helper variant's absent runtime Q is not retroactively independent evidence; it retains its original correctness/qualification obligations.

This is additional **nonlinear disagreement evidence** beyond the compressed linear word. It does not contradict the four-ordinary-row lower bound for the old method with no such witness, or the one-pass q/q+1/2q rank frontier.

### 4.3 Costs that can overturn the saving

Recovery needs K products, one row reset/dispatch, K W8 replay bytes and one raw32 return, rather than4K products, four row reads/resets and16 return bytes. Thus it saves3K replay products and12 query-return bytes when that diagnosis is required. The common path adds O(G) paired comparisons and a small record.

O(1) **retention is not O(1) transport**. The trusted observer must see B_i and A_i. If the host already receives all P-copy returns to assemble P, the witness does not add B traffic. If a healthy pre-interface assembler previously returned only q check objects, the implementation must expose the row stream, supply A to that assembler, or provide another certified comparison path. Those reads/transport/logic are charged; placing the latch inside the faultable P MAC is not sufficient.

A_i must be available when B_i arrives. This may require primary-before-P ordering, an alignment buffer or backpressure, potentially losing overlap. No measured latency or energy saving follows from the product count.

A full retained B vector remains an optional different trade-off. It lets a diagnosed primary owner be repaired by copying B words, with a stronger raw-bit target only after a matching raw-word contract is proved. It costs4G bytes if added. If it **replaces** retained universal320-bit P objects, however, each stripe uses16 B bytes instead of40 P bytes:60% less P retention. At G256, A+P+Q is3,624 bytes while A+B+Q is2,088 bytes, before other buffers. Against compact INT64 P,16 instead of8 bytes per stripe is a cost increase. Exact temporary syndrome/T arithmetic is still needed; smaller retained objects do not remove it.

The compact witness alone supports numerical survivor reconstruction, not automatic preservation of every original zero sign or NaN payload.

## 5. Alternative B — choose the stripe before the normal Q pass

### 5.1 A different scheduling trade

If Q is already evaluated as **G independent matching native row dots plus exact tagged assembly**, its full pass visits every stripe. Reorder phases:

1. Finish primary/P observations and calculate v and E.
2. If v≠0,E=0, select the first J with v_J≠0. Do this before the Q pass reaches that stripe.
3. Execute the normal full Q-copy pass once. Alongside its ordinary global assembly, retain the selected stripe's exact local tag

\[
L_J=\sum_{\ell=0}^{3}a_\ell f_{J\ell}.
\]

4. Finish w and S's normal one-T acceptance decision. If the eligible cancellation alarm occurs, use

\[
d_J=\sum_\ell a_\ell A_{J\ell}-L_J.
\]

Under one fixed owner, v≠0 already excludes Q as defective. The selected tag is therefore healthy. A primary-lane fault gives \(d_J=a_\ell v_J\); a P-helper fault gives d_J=0. These five values are distinct. Identify the owner and finish S's normal survivor repair/recheck without a fresh diagnostic dot.

This is a **capture during an existing independent pass**, not rebuilding Q from suspect data or using an observed primary value as its own reference. Q-only faults have v=0, so they do not enter this branch. If E=0,v≠0 but final w≠0, the model relation fails and the decoder must abstain.

### 5.2 Charges and applicability limits

This preserves the native row-factored S baseline of3GK and adds no new row products. One exact local-tag object, index and validity metadata remain until the final decision. In the finite-FP32 universal accounting,40 bytes for a320-bit tag are sufficient for this four-row sum with tags ±1/±2; healthy magnitude is at most6M on the \(2^{-149}\) grid. Existing exact arithmetic/exception assumptions remain.

The cost is a **phase barrier**: primary/P evidence must select J before Q's relevant rows are consumed. It can reduce concurrency, stretch retained-buffer lifetime and add selection/dispatch traffic. If P and Q must overlap, either buffer Q's row evidence or local tags, or retain the original fresh replay. Retaining q tags to avoid a barrier is a different storage cost, not the one-object proposal.

There is no such free capture for an encoded numerical Q dot: its internal MAC terms are coefficient products, not the G healthy native row results. Likewise, the reserved-helper P-only design has no normal Q pass. Adding G row dots there would cost GK, generally worse than its4K fallback or Alternative A's K. Do not apply the zero-extra-work claim to those architectures.

The code and fault coverage do not change. A remapped call shape or revised reduction schedule can itself change the healthy row function, so the phase change needs native matching evidence.

## 6. Seven-G comparison and the size of the benefit

All counts below are native row-product coefficients multiplied by K, **conditional on row-factored P/Q**. They exclude compare/assembly, resets, buffering, routing, transfer, audit and replay setup. They are not hardware timings.

| G | q | Stored integer S checks, bytes/column | S with four-row cancellation replay | S + witness | S + phase-captured tag | Reserved P-only + four-row replay | Reserved + witness |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 4 | 12 | 12 | 12 | 12 | 9 |
| 8 | 2 | 6 | 28 | 25 | 24 | 20 | 17 |
| 16 | 4 | 10 | 52 | 49 | 48 | 36 | 33 |
| 32 | 8 | 18 | 100 | 97 | 96 | 68 | 65 |
| 64 | 16 | 34 | 196 | 193 | 192 | 132 | 129 |
| 128 | 32 | 66 | 388 | 385 | 384 | 260 | 257 |
| 256 | 64 | 131 | 772 | 769 | 768 | 516 | 513 |

S's cancellation branch is unreachable at G4; its12K row-factored baseline is shown without a replay. The reserved detector can require diagnosis at G4 because it omits initial Q. Its stored Q is nevertheless retained for storage auditing.

These counts do not remove existing W images, scratch relocation, retained x or audit traffic. A separately stored two-copy factored realization adds2GK W8 bytes (+200% W-image payload); streaming an audited healthy W image is a different access/routing contract, not an assumed free replacement.

S's integer coefficients remain approximately50% of W8 at large G; the sufficient standard FP coefficient examples remain roughly100% or more. These alternatives do not meet a low-single-digit coefficient budget by relabeling a large batch. The current practical G4 recommendation remains withdrawn.

At G256, A cuts the diagnostic row work75%, but only about0.389% of the S worst total, or0.581% of the reserved-helper worst total. B avoids4K extra products but may sacrifice overlap in a3GK schedule. No event probability is assigned and no average/tail performance claim is inferred.

## 7. Compare promising alternatives on the six required axes

| Axis | Latest available adaptive S | A: disagreement witness | B: phase-captured Q tag |
|---|---|---|---|
| Fault coverage | Finite numerical one-fixed-owner recovery under exact matched checks and certified helper | Same guarantee; informative P-row mismatch is preserved before aggregation | Same guarantee when full Q row-copy pass exposes the selected stripe |
| Miscorrection/SDC | Unmatched kernels, dirty W, shared replay owner or changing owner can approve wrong repair | Same boundaries plus trusted latch/provenance and stream alignment; a third replay value abstains | Same boundaries plus causal stripe selection and independent selected-tag capture; no generic new distance |
| Retry behavior | Four fresh row dots in cancelling branch | One fresh row; faulty original owner remains bypassed | No fresh row beyond normal Q pass; unsupported evidence still goes to bounded uncertain/DUE handling |
| Precision / one T | T triggers recovery; structural diagnosis is exact; zero-sign-only faults may be invisible | Numerical inequality selects the witness without T filtering; current invalid/nonfinite route remains | Exact local tag and global assembly needed; same initial T, no extra tolerance |
| Storage / compute | q+1 coefficient rows;3GK native factored baseline,4K diagnosis | Same coefficients/clean row products; O(G) comparisons and O(1) record; optional full-B replacement has profile-specific retention trade-off | Same coefficients/3GK baseline; one retained tag; barrier may cost more than saved replay |
| Complexity | Healthy-owner inference, matching four-row replay and survivor reconstruction | Adds paired-return observer and one-row arbitration; needs actual row stream | Adds phase/control dependence, selected-stripe aggregation and tag lifetime |

For all three, exact code capability is separate from the policy's allowed below-T numerical errors. Invalid FP words are classified before ordinary comparisons. No runtime statistics, second mandatory task/numerical threshold, representative replacement or T value is introduced.

## 8. Actual-mode discriminators and rejected shortcuts

### 8.1 Cancelling primary multiplier-zero

G8,K1,x=1; W4=1,W8=−1, other weights0. One persistent multiplier-zero on primary lane3 yields A=0 on both affected rows, healthy B, v=(−1,1),E=w=0.

A latches row4's disagreement and replays just that row on Q, returning1=B4 and identifying lane3. Healthy P=(1,−1) reconstructs both original rows. B captures the first stripe's normal Q tag2; d=−2=2v0 identifies the same owner without an extra row execution. Three arbitrary agreeing row replays would have missed lane3 in the old method.

### 8.2 A valid witness can be in a zero-residual stripe

G16,K1,x=1; W1=1,W2=−1,W5=1,W9=−1, others0. A P-helper multiplier-zero makes all B and P zero while primary A is healthy. Here

\[
v=(0,1,-1,0),\quad E=w=0,\quad Q=-1.
\]

The first A/B disagreement is row1 in stripe0, whose v0 is zero. A healthy Q replay returns1=A1 and correctly identifies P helper. The internal cancellation does not make this witness uninformative.

If the replay instead uses the same defective P path, it returns0=B1 and falsely identifies primary lane0. Reconstructing from bad P removes W5/W9's cancelling outputs, while P and retained Q can still recheck zero. This is one physical P-helper fault in a deliberately invalid shared-owner schedule, not an added controller fault. The distinct replay certificate remains essential.

### 8.3 Storage-only counterexample remains

A sole stored bit clearing W4=1 to0 after correct encoding can make primary, P-copy and replay all consume that same damaged weight. Their agreement does not restore the original. In the reserved-helper design, storing Q without reading/auditing it supplies no observation. A separate qualified W/R audit, actual write/readback and bounded recurrence policy remain necessary.

The current-night Stress strengthens this boundary. With t=2^-9, its first stripe is (0,0,t,448) and remaining stripes are (−448,−448,448,448). At G64/G128/G256, rounded global Q drops t while local P0 retains it. Two correctly rounded stored images differ in only the W bit and one P0 bit. A sole W-bit clear can imitate local-check corruption and pass a wrong repair. A/B's fresh row evidence does not reconstruct that missing pristine storage history. Applying either proposal to an ineligible encoded-dot port does not make its owner diagnosis trustworthy. Exact coefficient/native relations and separate raw-storage observation remain required.

These MAC evidence alternatives add no W/R rewrite authority, make no joint cell+MAC promise, and do not heal a retention cell by rereading it. Audit traffic and held-output/replay cost remain charged; no safe physical audit interval is selected.

### 8.4 Other approaches screened

- **Same-lane sign inversion/scaling:** even granting a healthy sign identity, a persistent multiplier-zero returns0 on both transformed runs and passes while the true result is nonzero. Merely reversible arithmetic does not replace an independent owner.
- **Checksum/CRC created from an already wrong result:** it can faithfully protect the wrong return in transport without independently establishing the intended result or faulty owner.
- **Positive-only known-answer tests:** potentially useful as a mode-specific shortcut before fallback, but not ranked ahead of A/B without short-dispatch evidence. A failed exact known answer can identify a fixed faulty owner; passing never proves health or permits blaming P. For the stipulated FP32 accumulator-bit proxy, patterns0,+1,−1 and \(64\cdot64-2^{-6}\cdot2^{-6}=4096-2^{-12}\) cover all one/zero bit positions at final update. The raw expected words are00000000/3f800000/bf800000/457fffff. This is a proxy derivation, not hardware BIST coverage. A full four-owner suite costs up to20 active products and16 returns; padded length-K commands can erase the apparent saving, and a missed/transient fault adds testing before the original fallback. Manufacturer self-test guidance uses computed responses interpreted by a separate processor, but provides no PIM coverage or safety-standard compliance for this proposal. [Microchip CPU Self-test Library](https://www.microchip.com/en-us/software-library/dspic33-pic24-cpu-self-test-library).

Raw P/Q codes, random guards, stored raw-bit sidecars and cyclic D2 remain previous alternatives with their existing costs and guarantees. They are not renamed as new findings here.

## 9. Discriminating experiment — proposal only

First reconcile the missing October16 Explore and retain the now-read Stress precision controls. Then review a bounded native-evidence/trace gate, without changing the current queue contract:

1. Document whether actual P/Q execution is encoded-dot or native row-factored, where individual returns exist, which healthy observer can compare/capture them, and whether phase ordering changes the row function.
2. On the two exact fixtures above, compare original four-row S, witness S and phase-captured S with the same captured primary/P/Q data and fixed owner. Preserve the shared-replay negative control. No hidden original value may select the witness, owner or repair; the oracle is classification only.
3. Exercise no discrepancy, noncancelling primary, P-helper, Q-only, cancelling primary/helper, zero-v-stripe witness and third-result/invalid branches. Never filter the stored witness by T. Q-only faults must not become reachable replay-on-Q cases.
4. Charge all raw rows crossing the measured interface, comparator placement, alignment/barriers, record lifetime, exact temporary arithmetic, completed recovery, storage audits and release delay. Distinguish a saving in products from latency, bytes or energy.
5. Require original numerical recovery under the supported model; do not treat whole-code revalidation or universal abstention as sufficient. Keep pure zero-sign, nonfinite and stored-state outcomes separate.

A favors an architecture that already exposes row-factor P returns to a trusted observer. B favors one that can defer Q without harmful loss of overlap. Encoded-dot implementations or low memory-bandwidth designs may favor the existing four-row recovery instead. None is a low-cost winner until the coefficient/domain/native budget also qualifies.

No native FP8 campaign, deferred T/quality study, GPU/server job or existing campaign rerun was executed or authorized.

## 10. Lightweight receipt, missing-input record and read scope

This session ran isolated scalar algebra, not a new fault simulator:

- For q=1,2,4, used all nonzero vectors in \(\{-1,0,1\}^q\) on each of four primary supports and the P-helper support, plus Q-coordinate errors ±1: **456** supported finite-integer scalar cases (12,42,402). Both analytical witness and captured-tag decoders reconstructed the original numerical word.
- **100** cancellation cases entered the one-row witness branch (0,10,90). Q-only cases never queried Q.
- Checked the G8 primary and G16 zero-v-stripe P-helper multiplier-zero identities.
- Computed seven-G row-product/coefficient/retention counts and the four known-answer FP32 words. The challenge bit-pattern check is not a per-bit native campaign.
- Independent reviews checked witness sufficiency, phase-capture applicability, selective-replay prior art, self-test limits and unchanged storage/native boundaries.

These support-envelope scalar cases are not physical or operation-level trials. They supply no fault rates, native dispatch, latency/energy or numerical-T quality evidence.

Both predecessor patterns were absent at initial inspection. At pre-commit refresh, October16 Stress and a partial Synthesis had arrived; this pass read the complete required Stress report, rechecked CURRENT, and revised the analysis. October16 Explore remained absent. The latest October15 Explore was read in full as a **targeted exception** because the missing current-night candidate made that lookup necessary. It is explicitly not treated as October16 Explore. The new Synthesis body was not needed or opened. Source dates and blobs are retained below.

Required context/core/CURRENT were freshly retrieved from main. All three core files were read; unchanged context and workflow blobs were reconciled with complete prior readings. The group-size priority note was read first among linked research material. Other retrievals were limited to CURRENT's named QUEUE and completed campaign README; review of the queue targeted EXP-20261014-01 and current statuses. The required newly arrived current-night Stress was then read. No queue-linked historical report body, source/shard scan, meeting, reference-folder scan or repository-wide content search was performed.

| Source | Blob SHA / disposition |
|---|---|
| RESEARCH_CONTEXT.md | 7df777ec77efa1fc7e958581a52be5166415d90b |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b |
| 00_core/ROADMAP.md | 38e71e43d300cfcecfe26ac8ba9c88423c1691ac |
| 10_workspace/CURRENT.md | 3efcf8300a89d410739c09082fb22be1c4c83d49 |
| Group-size priority handoff | f76965787673eabe286072f415fd53c2c9497490 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| October16 01_explore | MISSING from main at read/preflight; not fabricated |
| Newly arrived October16 02_stress_partial_sparse_checksum_boundaries.md | cdebd2f5ea059a33969403f57e09bc496398f0b1 |
| Targeted October15 Explore | d83ce23cbc430f36345120b5356e213a33cc3598 |
| 30_experiments/QUEUE.md | 5fc71f5aac77053709fae75d476e2d575e21b7e8 |
| Completed campaign README | ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a |

Only this dated PARTIAL report is saved directly to main, followed by exact content/commit verification. RESEARCH_CONTEXT, core, CURRENT, QUEUE, completed artifacts, classifications and scheduler settings are unchanged.
