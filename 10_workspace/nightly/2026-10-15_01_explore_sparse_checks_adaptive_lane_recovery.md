# PIEC Explore — sparse checks with adaptive lane recovery

- **Date:** 2026-10-15, Asia/Seoul; heartbeat 2026-10-14T16:03:53.443Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** c2859134e6bfc2fd0fd0990bf701176fbe19dce0.
- **Primary question:** Can a sparse large-group checksum identify a trustworthy replay owner and complete persistent-lane recovery with a small adaptive observation, without hiding native arithmetic or storage costs?
- **Disposition:** Analytical development. Adaptive recovery and the reserved-helper comparison are PROPOSED, not implemented, approved, or adopted.

## 1. Finding and why this question comes first

**Conditional result.** The queue's six-domain sparse Candidate S can recover a whole group after one confined numerical lane fault using its existing checks plus, only in a cancellation case, a fresh observation of one stripe. A nonzero exact local-check syndrome excludes the Q helper as the faulty owner. That helper can then replay four rows of the selected stripe. The resulting information distinguishes a faulty primary lane from a faulty P helper; trustworthy surviving P checks reconstruct all affected rows without reexecuting the defective lane.

One independently computed local tagged scalar is mathematically sufficient. Four matching row replays are a conservative way to obtain it without storing an extra tag for every stripe. Three ordinary row replays can misdiagnose a real persistent fault and publish wrong data, even after all checks pass.

This closes a *conditional recovery* gap, not the native implementation gap. The inference requires exactly matching clean checks, one fixed fault owner throughout the episode, healthy captured operands, and complete independent ownership of the replay. Ordinary rounded checksum dots can have clean nonzero local residuals and invalidate the healthy-helper inference.

**Source-backed priority.** [CURRENT](../CURRENT.md) and the [October13 handoff](../active/2026-10-13_group_size_guarantees_and_cost.md) still prioritize G={4,8,16,32,64,128,256}, with affordable larger groups first. Their contents are unchanged. The newly appended [EXP-20261014-01](../../30_experiments/QUEUE.md) now proposes Candidate D with G+2 distinct domains and Candidate S with six domains. S promises detection/SEC-safe rejection, followed by a bounded retry on the same owners; persistent multi-output faults can exhaust as DUE. The new unresolved question is whether its retained syndrome can justify a genuinely healthy recovery path.

The cost boundary remains significant. S's separately byte-packed integer coefficients approach 50% of W8 storage, not a low-single-digit redundancy budget. A native row-factored realization may already cost 3GK products. Small recovery work does not erase those clean-path costs or establish affordability relative to large-group D. No group or candidate is selected here.

A further **PROPOSED comparison** reserves the Q helper instead of executing Q on the initial MAC path. Exact local P checks then establish its health after any real alarm. This can reduce a row-factored baseline to 2GK, but global Q information must still be retained for the separate W/R storage code, and the numerical acceptance rule needs an explicit bound. This comparison does not amend the existing queue job.

**Scope.** Preserve initial FP8, checksum correction/retry, and one generous preselected metadata T. W/R raw sole-bit storage faults and MAC faults remain separate evaluation slices. Shared x, scales/metadata, ordinary addressing/control, and declared verifier/assembly boundaries are healthy or separately protected, with implementation OPEN. No selector, RowHammer, burst, simultaneous cell+MAC, or permanent stuck-storage target is added. Empirical FP/T/task-quality/correction work remains user-DEFERRED.

Labels below distinguish **repository facts**, **literature facts**, **derivations**, and **PROPOSED/OPEN** implementation conditions. Nothing is promoted to CONFIRMED.

## 2. Start from the actual sparse code and ownership

**Repository fact.** Candidate S uses G=4q rows, four primary lane owners 0–3, all local P checks on foreign owner 4, and global Q on foreign owner 5. Let

$$
a=(-2,-1,1,2),\qquad
P_j=\sum_{\ell=0}^3 f_{j\ell},\qquad
Q=\sum_{j=0}^{q-1}\sum_{\ell=0}^3 a_\ell f_{j\ell}.
$$

The healthy primary target $f_{j\ell}$ is the declared row function of the pristine W and captured x. In the proposed integer reference, this is the exactly bounded healthy dot product. A native FP target requires its own matched execution profile.

Define the captured syndromes

$$
v_j=s_{P,j}=\sum_\ell\widehat y_{j\ell}-\widehat P_j,\quad
w=s_Q=\sum_{j,\ell}a_\ell\widehat y_{j\ell}-\widehat Q,\quad
E=\sum_j v_j.
$$

For one fixed numerical owner, the complete possibilities are:

| Fault owner | v | w |
|---|---|---|
| Primary lane $\ell$ | Historical row-error vector e | $a_\ell\sum_j e_j=a_\ell E$ |
| P helper 4 | Negative P-check error vector | 0 |
| Q helper 5 | 0 | Negative Q-check error |

Products, resets/updates, all coefficient planes, partials, returns, conversions, and final writes must preserve these supports. Trusted combine, retained buffers, verification, and publication lie outside the exposed MAC owners. A lane label alone does not establish that boundary.

### 2.1 Its guarantee is structural, not a generic MDS claim

For H=[C|-I], a primary column is $(e_j,a_\ell)$, a P-check column is $(-e_j,0)$, and the Q column is $(0,-1)$, where $e_j$ is a stripe basis vector.

Each single-owner support is injective: a primary lane has one coordinate per stripe, the P helper has the q independent check columns, and Q has one nonzero column. Every nonzero final numerical error from one owner is therefore visible in exact syndrome arithmetic.

The code also supports SEC-safe rejection for those supports. An outside data singleton added to a primary-lane support leaves a tag difference $a_k-a_\ell\ne0$; a P singleton leaves $a_\ell\ne0$. A data singleton added to the P-helper support has a nonzero tag. A Q singleton is also independent of every primary support; the remaining P/Q-helper cases follow directly from the stripe basis and Q coordinate. These facts give full rank for each owner support plus any outside singleton.

However, the unrestricted code has distance three, even when r=q+1 is large: two data columns in one stripe can combine with Q to form a weight-three codeword. It is **not** a generic distance-$q+2$ MDS code.

For q>1, unknown-owner one-pass correction fails. Any nonzero $v$ with $\sum v_j=0$ produces $(v,0)$ for every primary lane and for the P helper. Their competing support unions have more unknowns than the initial observations resolve. This is the missing information addressed by the adaptive query.

## 3. A complete adaptive decoder — PROPOSED

Keep the existing numerical acceptance step first. If the configured whole-group residual norm is at most T, retain the authorized acceptance policy; no exact original-value restoration is claimed for a tolerated nonzero error. The steps below concern an alarm above T in an eligible exact-code profile.

Use exact equality/cross-multiplication for owner qualification, not approximate ratios or a second tolerance.

### 3.1 Most cases need no replay

| Captured evidence after an alarm | Qualified explanation / action |
|---|---|
| v=0, w nonzero | Q helper; primary data and P checks are healthy. Rebuild Q in trusted arithmetic. |
| v nonzero, E nonzero, $w=a_\ell E$ for one tag | Primary lane $\ell$; use healthy P checks and other primary lanes for direct reconstruction. |
| v nonzero, E nonzero, w=0 | P helper; primary data are healthy. Rebuild all P checks. |
| v nonzero, E=0, w=0 | Cancellation ambiguity; obtain the fresh stripe observation below. |
| E=0 with w nonzero and v nonzero, or another unmatched relation | Model/arithmetic qualification fails; abstain and use bounded uncertain handling. |

The tags are distinct and nonzero, so the valid cases do not conflict. At G4, q=1, a nonzero v necessarily has E nonzero: the existing S code needs no additional query.

This is an owner-aware extension of the queue's SEC-direct policy. It is not claimed to be implemented by that job, nor silently substituted for its specified rejection/retry behavior.

### 3.2 Cancellation certifies the query owner

When v is nonzero, the table in §2 excludes owner 5 as the sole faulty domain. This inference does not depend on w being nonzero. Under the fixed-owner model, owner 5 remains healthy during the additional work.

Choose the first observed stripe J with $v_J\ne0$. This selection uses captured runtime evidence, never hidden pristine outputs. Replay its four original rows on owner 5 using the same x, healthy W, and the exact same healthy row-function contract as the primary.

Let the replay return $b_\ell=f_{J\ell}$. Then:

- Exactly one numerical mismatch $\widehat y_{J\ell}\ne b_\ell$ identifies the primary lane. Require $\widehat y_{J\ell}-b_\ell=v_J$ and consistency with the full syndrome.
- No numerical mismatch identifies the P helper.
- Multiple mismatches, invalid returns, changed inputs/profile, or inconsistent amplitude imply uncertain/model failure. Do not choose a convenient owner.

The original defective lane is not reset into health; it remains defective. All new row execution is on the conditionally healthy owner.

### 3.3 The minimum new numerical information is one tag

Instead of retaining four replay words as the diagnostic evidence, form the exact independent scalar

$$
A_J=\sum_\ell a_\ell f_{J\ell},\qquad
d_J=\sum_\ell a_\ell\widehat y_{J\ell}-A_J.
$$

For the selected $v_J\ne0$:

$$
d_J=
\begin{cases}
a_\ell v_J,&\text{primary lane }\ell,\\
0,&\text{P helper}.
\end{cases}
$$

The five values are distinct. Compare $d_J$ against 0 and $a_\ell v_J$ exactly. The diagnostic value $A_J$ does not alter the acceptance threshold T.

The scalar must be freshly computed from trustworthy operands. Forming it from the observed primary results is circular. A native implementation can use four matching row replays plus exact assembly. A hypothetical encoded local-tag dot can cost fewer MAC terms only if its arithmetic reproduces the same target and its preparation/transfer is charged (§5).

A fixed preselected stripe would not suffice: a fault may have zero error there while corrupting other stripes. Selecting J from nonzero v makes this single diagnostic informative.

### 3.4 Finish recovery without a faulty-value subtraction

After identifying primary lane $\ell$, all P checks and the other three primary lanes are healthy. For every stripe:

$$
y^\star_{j\ell}=\widehat P_j-\sum_{k\ne\ell}\widehat y_{jk}.
$$

Replace all q outputs belonging to that lane, including those whose observed error happened to be zero. Do not subtract a huge estimated error in finite FP arithmetic. Verify every local P relation and the independently retained global Q, require admissible serialization/ranges, then publish the repaired group.

For a P-helper fault, rebuild every P from healthy primary data and verify Q. For a Q-helper fault, rebuild Q from the intact data; no query is sent to the faulty Q helper. Corrected values remain in the trusted output path; no W/R storage edit is authorized by this MAC diagnosis.

**Conditional theorem.** With one fixed owner, exact matching finite numerical checks, healthy captured operands/controller, and the complete graph above, an above-T alarm can be resolved to the original augmented numerical word using at most four extra row executions. The query adds information absent from the initial r=q+1 observations; this does not contradict a one-pass coding bound.

## 4. Actual-mode witnesses and proof limits

### 4.1 Cancelling primary fault, successful four-row diagnosis

Use G8, K1, x=1; $W_4=1,W_8=-1$, all other weights zero. Both rows belong to primary lane 3. Clean P=(1,-1), Q=0. One persistent multiplier-zero on lane 3 makes every captured primary output zero:

$$
v=(-1,1),\quad E=0,\quad w=0.
$$

Choose stripe 0. Healthy owner 5 replays (0,0,0,1), giving exactly one mismatch at lane 3. Its fresh tag is 2, so $d_0=-2=a_3v_0$. The two intact P checks recover 1 and -1. The original lane remains faulty.

The same fixture with multiplier-zero on the P helper instead leaves primary data intact, returns P=(0,0), and produces v=(1,-1), w=0. Healthy replay agrees with all primary rows; rebuilding P is the correct action. A Q-helper zero fault with a nonzero clean Q is handled without replaying that helper.

These are analytically evaluated operation-mode fixtures, not newly executed fault-engine trials.

### 4.2 Three agreeing replays can certify the wrong owner

In the first fixture, replay only lanes 0,1,2 of stripe 0. All three healthy targets and captured values are zero. If the decoder concludes “P helper faulty,” it rebuilds P=(0,0) from wrong primary data. Q remains zero. Every check now passes a wrong all-zero output.

This is one in-scope persistent primary multiplier-zero fault with healthy operands/checks/query hardware. It proves four ordinary row-value queries are necessary in the worst case for that diagnosis method. A weighted scalar query can distinguish the case, but its independent computation is additional work.

### 4.3 Replay placement and fault timing are essential

If the purported spare is the same physical MAC path as the P helper, one helper multiplier-zero can corrupt P and the replay. In the same G8 fixture, primary data remain (1,-1) on lane 3 while P=(0,0), so v=(1,-1), E=0, w=0. The bad stripe-0 replay returns all zero and creates one apparent primary-lane mismatch of 1=v0. Reconstructing lane 3 from the already bad P yields wrong all-zero data; both rebuilt local relations and the retained Q=0 pass. This rejects the shared-owner graph, without adding an arbitrary control fault.

If a primary fault migrates to the Q helper before the cancelling-fixture replay, the helper can reproduce the wrong all-zero primary values. The decoder may rebuild P around them and recheck Q=0. Two simultaneous owners can do the same. These are outside the fixed-single-owner theorem; they do not expand the selected fault scope or justify a universal claim.

A transient that simply ends on its original owner is compatible with the proof: the retained error is diagnosed by a different healthy owner. Recovery-only sites on owner 5 are unreachable for an owner-5-only fault in the exact eligible profile. Do not manufacture a prior trigger with a second fault to count those sites as covered recovery trials.

## 5. Cost across all requested group sizes

### 5.1 Existing S, with a four-row numerical diagnosis

For full INT8 W in [-128,127], each local P coefficient needs 10 signed clean bits. With $a=(-2,-1,1,2)$,

$$
R_Q\in[-765q,765q],\qquad b_Q=11+\log_2 q.
$$

Separate whole-byte storage is two bytes per P and $\lceil b_Q/8\rceil$ for Q. The entire physical stored word, including sign/padding bits, must be decoded on faults.

| G | q | r=q+1 | Q clean bits | Check bytes/column | Extra relative to W8 | Logical wide baseline products/K | Worst products/K with numerical probe |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 2 | 11 | 4 | 100% | 6 | 6 |
| 8 | 2 | 3 | 12 | 6 | 75% | 11 | 15 |
| 16 | 4 | 5 | 13 | 10 | 62.5% | 21 | 25 |
| 32 | 8 | 9 | 14 | 18 | 56.25% | 41 | 45 |
| 64 | 16 | 17 | 15 | 34 | 53.125% | 81 | 85 |
| 128 | 32 | 33 | 16 | 66 | 51.563% | 161 | 165 |
| 256 | 64 | 65 | 17 | 131 | 51.172% | 321 | 325 |

The G4 query is unreachable under S's valid cancellation condition. G256 Q storage becomes four bytes in an ordinary INT32 format, making its total 132 rather than 131. Bit packing can reduce payload, but access, serialization, corruption handling, and native streams remain unproved.

The table assumes an executable exact wide-check path. INT8 plane capacity instead starts at $2q$ P streams plus two Q streams, rising to three Q streams at G256. Legal signed digit/carry conventions and corrupted coefficient words can require more. Combine, resets, dispatch, reads, and returns are extra. The queue's hypothetical INT64 check path is not documented native PIM capability.

S uses six domains regardless of G, whereas the low-r distinct-coordinate candidate requires G+2. Its coefficient saving relative to dense same-objective checks is real in the reference, but its roughly 50% byte overhead does not meet the queue's illustrative 3.125–12.5% coefficient-budget points. The diagnostic changes recovery work, not that storage floor.

### 5.2 Query execution and retention

A four-row replay needs:

- Four row-dot executions: 4K products, four resets, matched accumulation/conversion, and four native returns.
- Four current W row reads/delivery: 4K W8 payload bytes before relocation/alignment.
- The retained input x: K bytes if broadcast once, up to four deliveries if independently supplied.
- Four raw32 query words: 16 bytes if exposed across the measured interface.
- O(G) trusted reads/arithmetic to reconstruct q rows and check the full group, plus output serialization.

For the proposed integer return formats, retaining primary raw32 data and q+1 raw64 checks costs $4G+8(q+1)$ bytes: 1,544 bytes at G256, before wider syndrome objects, replay state, metadata, and retained x. On-device assembly may reduce return traffic only if its actual placement is certified. Replay routing or temporary scratch copies are not free merely because no permanent W image is added.

The additional scalar tag $R^{\rm tag}_J=\sum_\ell a_\ell W_{J\ell}$ lies in [-765,765], fitting signed 11 bits in the exact integer reference. Pre-storing a tag row for every stripe adds q R16 rows, another 50% of W8 bytes. Fresh construction avoids that persistent payload but reads four rows, performs the encoding, delivers a new operand, and may use temporary storage. An ideal single tagged dot is not a free one-MAC diagnostic.

For **already diagnosed** native numerical errors, four replays plus exact P reconstruction restore numerical values. Native bit identity is a stronger target. Numerical checks lose zero polarity; in a cancelling primary case, replaying the other q-1 suspect-lane rows gives q+3 total replay dots and their original words. Alternatively, retain the full P-helper copy-return vector and use it only after proving that helper healthy, charging G extra raw words. Neither option detects a purely signed-zero-only error that generated no numerical alarm.

### 5.3 Native FP changes the clean-path ledger

Exact coefficient representation does not make a rounded native dot linear. Native S may need independent matched row executions for the P checks and Q, with lossless outer combination. Then its baseline is $3GK$, not $(G+q+1)K$, plus 4K in a cancellation diagnosis. The query's small cost must be added to the correct baseline.

For a finite unit-scale E4M3 profile, $|512W|\le229376$, using the format's maximum finite value 448 and minimum subnormal step $2^{-9}$. [Micikevicius et al., *FP8 Formats for Deep Learning*, v2, §3, Table1](https://arxiv.org/pdf/2209.05433v2). A local P coefficient has sufficient significand width 20; Q has sufficient width $21+\log_2q$. Thus standard exact coefficient examples are:

| G | Exact coefficient example | Bytes/column | Extra vs W8 |
|---:|---|---:|---:|
| 4 | q FP32 P rows + FP32 Q | 8 | 200% |
| 8 | Same | 12 | 150% |
| 16 | Same | 20 | 125% |
| 32 | Same | 36 | 112.5% |
| 64 | q FP32 P rows + FP64 Q | 72 | 112.5% |
| 128 | Same | 136 | 106.25% |
| 256 | Same | 264 | 103.125% |

These are sufficient storage capacities for that worked profile, not a format selection, FP64 native path, or proof of $Rx=Cf$. Exact fixed-point packing is another unimplemented access/arithmetic contract.

A row-factored implementation can stream an audited healthy W image without necessarily storing two permanent copies; independently placed row executions, their reads/transport, matching target, retained checks, and exact assembly are still costs. The separately stored queue/F4 variants must continue charging their actual W images.

## 6. Reserved-helper comparison — PROPOSED, separate from S

A minimal MAC detector can compute only q local P checks on owner 4 and leave owner 5 numerically unused on the initial path. Its runtime code has r=q and distance two. It does not localize singletons or permit SEC before a query.

Any exact nonzero P syndrome then implicates one of the five active participants: four primaries or the P helper. Under the sole fixed-owner model, the unused sixth owner is healthy. Replay all four rows of a nonzero stripe there; one mismatch identifies a primary lane, none identifies the P helper. Direct reconstruction or check rebuilding follows as in §3.

If owner 5 is the sole defective lane, its initial numerical support is empty: healthy data/P computations produce no alarm and no query, so the defect has no final-output effect in that invocation. A hidden initial partial, conversion, combine, or publication dependency on that owner would invalidate this inference.

This variant needs all four row queries on **every above-T P alarm**, including G4: without the initial Q observation, three agreeing rows still leave the fourth primary lane and the P helper indistinguishable. Its costs are:

$$
\text{logical exact check baseline: }(G+q)K,\quad
\text{alarm adds }4K;
$$

$$
\text{native row-factored P baseline: }2GK,\quad
\text{alarm adds }4K.
$$

At G256 the ideal exact ledger is 320K or 324K with diagnosis, compared with S's 321K or 325K in a cancellation case. On noncancelling alarms S can avoid the four-row query, while this detector cannot. A native factored comparison is more consequential: 512K/516K versus S's 768K/772K. These are product counts, not timing or an available device command.

**Keep storage Q information.** Removing Q from the stored column code makes four W coordinates in each stripe have identical signatures. For example, the received W=(0,0,0,0), stored P=1 could originate from W=(1,0,0,0) or W=(0,1,0,0) after one bit clears. Normal MAC replay reads the same damaged words and cannot recover the lost original location.

Therefore the cost comparison retains the exact canonical global Q coefficients for the separate storage audit. Stored redundancy remains q+1 rows and the byte table in §5; only the initial runtime Q computation is omitted. An alternative raw storage code is a separate proposal, not an automatic saving.

P revalidation after reconstruction is mainly true by construction. The correctness argument comes from the healthy replay and qualified survivor ownership. A late independent Q check can provide extra revalidation, but charge its actual path: K terms for a qualifying encoded integer dot, or potentially G matching native row executions. Rebuilding Q from repaired data supplies no independent validation.

### 6.1 Preserve the single-T sensitivity explicitly

Simply removing Q and using $\max|v_j|\le T$ changes acceptance. With tag 2, q=2, and errors $e_1=e_2=3T/4$, both local residuals are below T but S's Q residual is 3T. This is a symbolic example, not a selected T or empirical harmful-error claim.

For the illustrative normalized max norm, with static positive row scales $d_{P,j},d_Q$, form the **PROPOSED conservative bound**

$$
\rho_{\rm bound}=
\max\left(
\max_j\frac{|v_j|}{d_{P,j}},
\frac{2|\sum_jv_j|}{d_Q}
\right).
$$

Sum the raw common-unit residuals before normalization. Under one primary fault, hypothetical healthy-Q residual is $a_\ell\sum v_j$; under a P-helper fault it is zero. Hence this bound dominates the corresponding S norm for those exact cases. Comparing it with the same one static T can preserve that acceptance envelope conservatively, while sometimes probing a harmless P-helper error more often.

The aggregate is **not another independent checksum** and adds no localization information. It is not a second numerical threshold, statistical runtime T generation, or task-quality proof. Actual metadata units/norm/profile compatibility and quality validation remain OPEN/deferred. A defective unused spare has no initial output influence; this comparison does not promise the same alarms as S when its actively computed Q is itself faulted.

The reserved-helper protocol remains a separate unadopted design. It must not be substituted for the queued S pilot or described as an implemented native saving.

## 7. Native arithmetic and T are proof conditions, not cleanup details

### 7.1 A healthy rounding residual can invalidate helper exclusion

The proof uses **v exactly zero for every healthy P computation**. Preencoded native checksum dots need not have this property. For example, healthy native row results $2^{19}$ and $2^{-18}$ have exact sum $2^{19}+2^{-18}$, while an FP32 outer/check sum can return $2^{19}$. The healthy local residual is then $2^{-18}$.

If only the Q helper is physically faulty and causes an overall alarm, this ordinary local residual makes v nonzero. It no longer excludes the Q helper; probing it would use the defective domain. A robust implementation may abstain on a mismatch, but the asserted healthy-replay guarantee has already failed.

**Literature fact.** Compliant floating-point dot results can differ with association and FMA organization. [NVIDIA, *Floating Point and IEEE754*, §§2–3](https://docs.nvidia.com/cuda/floating-point/index.html). A replay's higher precision, identical dtype label, or successful reset is not proof that it returns the intended healthy primary function.

Eligible native options include independent matching row executions plus exact outer P/Q combination, or another independently proved arithmetic profile. Freeze kernel/call shape, padding, product/accumulator precision, order and merge tree, resets, scales, rounding, conversion, and epilogue. Helper 5 must be able to execute the **primary row function**, even if its initial Q check uses a different wide mode. The command and routing capability is OPEN.

Raising the generous T does not make a clean residual algebraically zero. It can suppress a clean alarm while an actual Q fault still supplies an above-T alarm. A bounded nonexact exclusion rule would need its own clean-error and reconstruction proof; the deferred numerical study is not assumed complete.

### 7.2 Do not turn tolerated discrepancies into zero during diagnosis

Even in an exact code, treating every $|v_j|\le T$ as zero is unsafe. Two tag-2 primary errors of $3T/4$ give w=3T. Classifying those local residuals as zero blames the Q helper and can rebuild Q around wrong primary data.

Similarly, applying T to the replay comparison can miss the selected mismatch. T controls the initial acceptance/correction decision. Once an alarm qualifies the adaptive branch, exact structural relations identify trustworthy owners. These tests do not introduce a mandatory second numerical/task threshold.

All norm units and any row normalization are static profile obligations. No T is selected, statistical weight/input threshold is generated, or task-quality guarantee inferred.

### 7.3 Numerical restoration is not full native-bit coverage

The theorem concerns exact finite numerical values, or exact integers. Signed-zero-only changes can be invisible to numerical P/Q. NaN/Inf returns cannot be coerced into zero, fed to an ordinary comparison, or used as an exact field element. Until an invalid/erasure extension is reviewed, they require the declared uncertain/retry/DUE handling.

A diagnosed lane's original raw words can be obtained by additional matching target replays or certified retained copy words (§5). That does not establish detection of all raw-word faults. No canonical-zero policy, nonfinite publication extension, or native codec is adopted.

## 8. W/R storage remains a separate obligation

Replaying from W is not evidence that W is pristine. Consider a stored raw bit clearing W4=1 to0 after correct encoding, with P0=1 and stored Q=2. Primary and query executions both read W4=0. In the reserved-helper variant, the query agrees with the wrong primary result, can falsely blame the P helper, and rebuilding P=0 passes the local checks.

This is an in-scope single-cell boundary for using the MAC-only protocol without storage eligibility. All MAC hardware can be healthy. Retaining global Q for an independently trustworthy column audit, or executing an appropriately qualified independent Q check, exposes the discrepancy. Merely storing Q while never observing it does not.

The exact integer S column code has distinct data/check directions and can supply sole-bit location/amplitude for a complete trusted audit. Actual full-byte decoding, reversal of the identified raw bit, authorized write, fresh readback, unaffected-byte preservation, and bounded recurrence still need their declared implementation. A numerical output repair or helper diagnosis never authorizes a W/R rewrite.

The completed EXP-20261011-01 supplies a model-specific software repair/recurrence reference; it is not proof of native access or a safe audit interval. A masked W bit with $x_k=0$, or an unconsumed stored Q bit, can remain latent without runtime output error. Full audit traffic remains approximately $K(G+B_R)$ bytes per scan, including the retained Q row; pre/post epoch amortization and buffering must be charged.

Same-cell/polarity recurrence occurs after a genuine correct rewrite and renewed exposure. Rereads do not redraw/XOR the fault, and a successful rewrite is not permanent healing. Stored-state restoration, correct output publication, and eventual DUE are separate metrics. Joint cell+MAC coverage and broader integrity/selector mechanisms are not added.

## 9. Literature position and the next decision

**Selective replay is established practice.** Smith et al.'s BLIS work uses checksum evidence to recompute selected micro-kernel results or affected entries and discusses delayed scheduling. It also identifies false negatives when the same damaged operand feeds the result and checksum. [*Towards ABFT for BLIS GEMM*, revised November5,2015, §§4–5](https://www.cs.utexas.edu/~flame/pubs/FLAWN76.pdf). Its performance or replay strategy does not certify PIEC's persistent-fault replay owner.

**Active observations have precedent with model-specific assumptions.** FLARE v1 adds a second probe to resolve first-pass ambiguity, using a common weight-register error across its tests. [Venkatasubramanian–Wan–Cadambe, May9,2026 preprint, §§3.2,4.4](https://arxiv.org/pdf/2605.08594v1). That fault model and ratio theorem are not imported into PIEC. The present derivation allows row-error amplitudes to vary; it relies on a fixed owner, an exactly informative selected stripe, and a separately healthy replay path.

**Decision recommendation — PROPOSED.** Review adaptive S as a recovery-completion extension before treating its same-owner bounded retry as the only outcome for persistent multi-output faults. Compare the reserved-helper runtime variant only with its exact native-check, single-T sensitivity, retained storage-Q, and routing costs made explicit. Neither becomes a low-budget winner solely because the query is small.

The decision-changing gates are:

| Gate | Evidence required | Result that changes the design |
|---|---|---|
| Healthy-reference arithmetic | Exact clean P relation and matched primary/replay function | Ordinary rounding or mismatched replay invalidates the owner certificate; keep native eligibility OPEN |
| Complete conditional owner graph | Helper 5 has only Q initial support in S, or empty initial support in reserved variant; query dispatch truly separate | Shared MAC paths or reachable bad-helper queries reject the implementation |
| Actual adaptive trace | Runtime stripe selection, all four rows or a valid independent scalar, no gold-assisted branch/repair, fixed fault episode | Three-row false diagnosis or unsupported owner ratio rejects publication |
| Completed numerical repair | Original data and checks, qualified serialization, retained independent Q where promised | Same-check revalidation alone is insufficient evidence |
| Storage eligibility | Independent W/R observation and real bounded write/readback/recurrence | Wrong shared-W replay or latent Q cannot be relabeled repaired storage |
| Total budget | Coefficient widths, actual native streams, query reads/returns, copies/buffers, audits and release delay | If the ~50% integer or ~100% FP coefficient ledger exceeds budget, small recovery work does not select S |

Current queue EXP-20261014-01 remains PROPOSED. Its S pilot does not implement this owner-aware/query decoder. A later separately approved amendment could first check the cancelling multiplier-zero fixture, three-row/shared-owner controls, every owner branch, and actual recovery trace. No such implementation, new campaign, or existing-run rerun occurs in this pass.

Native dispatch, correct input protection, trusted assembly/retention, physical fault confinement, finite/nonfinite semantics, actual redundancy availability, audit cadence, all empirical FP/T/quality validation, and hardware latency/area/energy remain OPEN. No fault rate or recovery-event probability is assigned.

## 10. Checks performed and evidence status

This pass used only isolated scalar BigInt arithmetic and independent mathematical/architecture/literature review:

- Checked all seven q/r/coefficient-width/payload and product-count rows.
- Checked the five distinct diagnostic values for one nonzero selected residual.
- Checked the G8 primary/P-helper/Q-helper multiplier-zero syndrome identities and the three-row wrong recheck.
- Checked the tagged-aggregate norm bound, full-INT8 Q range, and conditional E4M3 coefficient precision capacities.

These are equation and payload receipts, not physical fault trials, a decoder implementation, a native FP simulator, or reliability/quality measurements. No server/GPU job, threshold sweep, extra scheduling action, or canonical promotion occurred.

**Repository evidence preserved.** The current DONE cell campaign reports 244,480 primary records and 5,376 bounded-recurrence DUEs; the DONE Stage0/K32 MAC campaign reports 10,710 executions and 19,725 paired outcomes with supported wrong publication/DUE/storage writes zero. These are source-backed results for their stated exact models, not newly rerun or independently rehashed evidence. Their manifests record base commit plus dirty/untracked source state and hashes; the base commit alone does not identify the executed tree. Negative controls and gate totals remain separate.

The surviving result is limited and useful: **a small adaptive observation can finish sparse large-group numerical recovery when the syndrome genuinely certifies an independent healthy replay owner. That certificate, the clean native code relation, and the retained storage information are part of the design, not assumptions supplied by a zero recheck.**

## 11. Main read ledger and reproducibility

Required inputs were read first: RESEARCH_CONTEXT.md, all three files in 00_core/, and CURRENT.md. The priority group-size handoff followed, then the explicitly named active/workflow/experiment/synthesis inputs. The two campaign READMEs explicitly authorize the six analysis/provenance/full-synthesis descendants below. No meeting input is linked by CURRENT.

All 24 file versions were retrieved from main for this pass. Required canonical/core/current material was reviewed first; unchanged linked-file blobs were reconciled against their prior complete readings. The queue's prior 131,915-character content (blob `84d709546e0fcd0481705ee967265e7135a4f21e`) is an exactly unchanged prefix; the 20,734-character appended EXP-20261014-01 was read completely. None of its new links was used to widen the source scan.

The following links pin the observed main snapshot. All canonical and core files remain unchanged; the only requested write is this dated report.

| Input | Repository path | Blob SHA |
|---|---|---|
| Research context | [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/RESEARCH_CONTEXT.md) | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| Core claims/evidence | [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| Core open questions | [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/00_core/OPEN_QUESTIONS.md) | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| Core roadmap | [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/00_core/ROADMAP.md) | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| Current handoff | [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/CURRENT.md) | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| Priority group-size handoff | [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| Agent workflow | [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/AGENT_WORKFLOW.md) | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| Cell-scope handoff | [10_workspace/active/2026-10-10_fault_model_cell_scope.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/active/2026-10-10_fault_model_cell_scope.md) | `e13238bfd0ad9bdee66ab3dc9f2171ca882583cb` |
| Static-threshold review | [10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) | `5a20848ea3391d35ee2a68120b32428d60564f4c` |
| Experiment queue | [30_experiments/QUEUE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/QUEUE.md) | `5fc71f5aac77053709fae75d476e2d575e21b7e8` |
| Completed cell/MAC campaign README | [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| October11 synthesis | [10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md) | `89f49f8412ac2c3b2eec26eb151650feef68c4ac` |
| October12 synthesis | [10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md) | `33e37ebb302d3e9fa67aba3e5ffaff13ca5a0441` |
| October13 synthesis | [10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md) | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| Earlier operation-level campaign README | [30_experiments/2026-10-08_mac_lane_abft_safety/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-08_mac_lane_abft_safety/README.md) | `992d021ea4ba65873099c846c7b4903810307e68` |
| October9 synthesis | [10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/nightly/2026-10-09_04_summary_trigger_recovery_provenance.md) | `7239785db0a0786115711972f49600c47bdc76cc` |
| October10 synthesis | [10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/nightly/2026-10-10_04_summary_verified_consumption.md) | `eb4c230325364014f813d012fd3c0688bd7b5013` |
| Repository audit | [10_workspace/active/2026-10-08_repository_audit.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/10_workspace/active/2026-10-08_repository_audit.md) | `a4f24487719f43c6320b2c46e25f3fd82b5b8cc7` |
| Current campaign validation report | [30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/VALIDATION_REPORT.md) | `33a2328dcae61ee53b9ef8a57472c754bb7fe9e3` |
| Stage0/K32 MAC analysis | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) | `8cbf8d33b43d33c3ea0c798cdf2917383ad34f53` |
| MAC execution provenance manifest | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/manifest.json) | `aeadf09b4aded570060bda2acedb8dff8fd380a7` |
| Cell repair/epoch analysis | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) | `a09abbc294d055c666f7d73d563c737dca8633d1` |
| Cell execution provenance manifest | [30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-11_single_cell_mac_recovery/runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/manifest.json) | `a7fbe9a1855960927f612244ffa10ad85ab8d79e` |
| Earlier full campaign synthesis | [30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/c2859134e6bfc2fd0fd0990bf701176fbe19dce0/30_experiments/2026-10-08_mac_lane_abft_safety/FULL_RESULTS_2026-10-08.md) | `ff3c9eacbc82a31e2c7c25f384e03b66a93b7d94` |

No repository-wide tree/content scan, unlinked meeting/design/reference read, new native codec/decoder, campaign rerun, FP/T/quality job, branch, pull request, queue edit, CURRENT edit, or scheduling change was made. Analytical fixtures above are scalar equations evaluated independently of the completed campaign engine. Literature is cited where used; performance numbers and fault rates were not transferred from those sources.
