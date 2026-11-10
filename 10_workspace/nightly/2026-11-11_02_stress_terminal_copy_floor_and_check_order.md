# Stress / Falsify — terminal-copy floor and nonmonotone final checks

- Date: **2026-11-11, Asia/Seoul**. Heartbeat: 2026-11-10T17:57:22.319Z.
- Read snapshot: main **9585f016e360a362ca3d8c45e8cb8408c60081d0**.
- Target: [tonight's Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/10_workspace/nightly/2026-11-11_01_explore_post_root_movement_coverage.md), especially its post-root observation boundary, §4.1–4.2 probability qualification, and proposed final-check placements.
- Status: **ANALYTICAL STRESS COMPLETE; actual return-route binding OPEN.** SOURCE-BACKED, DERIVED and INFERENCE are distinguished below. No proposal becomes CONFIRMED.
- This heartbeat explicitly authorizes this report's direct-main publication. Canonical/core, CURRENT, sources/configurations/results, queues and scheduler are untouched. No cancelled run is resumed; no process polling, replay, MC, native/build, forced-fault gate or implementation is performed.

## 1. Verdict

The strongest architectural conclusion **survives**: a root decision applies to its observed/published tuple, and healthy atomic feedback does not protect a later eligible LC destination. A correctly checked root can produce incorrect returned DATA without decoder miscorrection.

Two qualifications matter:

1. **Explore §4.1 is too restrictive about the exact-error floor.** Within its fixed-U, independent one-copy XOR model, \(1-(1-p)^U\) lower-bounds final exact mismatch for **any** pre-copy state distribution when \(p\le1/2\). The frequency of correct publication is unnecessary. Its own §4.2 identity proves this. The missing implementation evidence is the actual route/width/noise binding, not an unknown correct-publication frequency.
2. **Moving or adding a final DEC check is not universally quality-improving.** A concrete typed control changes a returned error from exactly **1% to 8.7178%** when the root check is moved after the late copy. Two formerly correctable DATA errors combine with one late DATA-bit error and miscorrect. An extra check can also turn late CHECK-only corruption into DATA corruption outside t=2.

Neither result establishes a native implementation defect, a measured tail rate, or average inferiority of a proposed check. The real surviving risk is that the **last checked tuple and the DATA actually returned are not yet bound bit by bit**. The 11.47-ppm number remains a conditional model result for the cancelled implementation.

## 2. Source-defined boundary and cancellation

**SOURCE-BACKED:** [mixed EXECUTION](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md) explicitly places temporal frontier-preserving LC after the corresponding check/correction and says a post-root preservation error can remain in output.

The contract uses the compact **3-MAJ full-adder** program, lowering each MAJ into scratch AAPs, destructive AP and result-preserving AAP. It distinguishes this from native gem5's 7-MAJ sequence. AAP/LC/GB probabilities are functional destination-bit parameters; healthy capture/atomic feedback are excluded from those injection exposures. An executed preservation LC is not automatically healthy because it follows feedback.

[CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/10_workspace/CURRENT.md) and the updated [mixed README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) resolve the historical queue/config text:

| Item | State/evidence at this snapshot |
|---|---|
| PuM g4 mixed | **CANCELLED_BY_USER**, 4,512 completed evaluations / 564 eight-evaluation chunks |
| Unfinished work | Evidence for 63 unfinished chunks retained; not completed observations |
| Original plan | 40,000 fixture×L combinations from 20,000 shared fixture/rep base draws |
| Config NOT_STARTED | Preserved request history, not the current execution state |
| PuM g8 | Already completed 60,000 evaluations, per CURRENT |
| PIM max-8 RTL handoff | USER_REQUESTED / NOT_STARTED; separate variant and channel model |

No partial balanced coverage or unique-base-draw count is inferred from 4,512 alone. Policies/L remain paired. No nested completion, raw vector, CSV or source was inspected to reconstruct endpoint attribution.

Use separate identities:

~~~text
checked root -> candidate/fit or original whole-raw DUE
             -> healthy atomic publication/ACK
             -> eligible frontier LC destination
             -> actual returned DATA
~~~

The source documents establish the order and allow late errors. They do not specify every consumed semantic bit, destination/version, overwrite, truncation, or final selection sufficiently to certify U=114688.

## 3. Correction to the terminal-copy floor

### 3.1 Pointwise proof, including already wrong publications

**DERIVED:** retain Explore's route/encoding assumptions: a fixed U-bit signed representation of returned DATA, each bit XORed exactly once with independent Bernoulli p, independent of pre-copy value V and gold Y; the destination is consumed without later alteration. Gold must be representable in that same encoding. Every modeled evaluation returns the consumed value; no post-tail acceptance/selection conditioning is applied. Drop only A1, which required V=Y.

For h=d_H(v,y),

\[
P(\text{return gold}\mid V=v,Y=y)
=p^h(1-p)^{U-h}
=a\rho^h,
\quad a=(1-p)^U,\quad \rho=\frac p{1-p}.
\]

For \(0\le p\le1/2\), \(\rho^h\le1\), so

\[
P(\text{return gold}\mid v,y)\le a,
\qquad
\boxed{P(\text{final exact mismatch})\ge q=1-a.}
\]

This holds pointwise for every v,y in the same encoding, and hence after averaging over arbitrary publication states and inputs. Equal-width injective encoding, independent terminal noise and consumption of that destination are essential. No assumption that publication is usually correct is needed.

**Precise correction to Explore:** its statement that the number is not a full-mixed lower bound “without an additional statement about how often publication is correct” is false **inside the fixed terminal model**. It is still inappropriate to claim this numerical floor for the actual mixed implementation until its return route, semantic width and sampling law are bound. This report does not convert that analytical correction into a measured hardware claim.

At M=4096,w=28,p=10⁻¹⁰:

| Quantity | Recomputed value |
|---|---:|
|U|114,688|
|q=1−(1−p)^U|1.1468734234138e−5 = **11.4687342341 ppm**|
|Exactly one terminal DATA-bit flip|1.1468668468528e−5|
|4,512·q|0.0517469289|
|40,000·q|0.4587493694|

For a fixed collection of evaluations satisfying the terminal assumptions, the last two values lower-bound expected exact-mismatch counts regardless of upstream state; they are equalities when every publication is correct. Linearity of expectation needs no independence between L/policy evaluations. This is not assumed for a fault-dependent completion-selected subset of the cancelled run. These are neither observed counts nor lower bounds on the integer count in a particular run.

### 3.2 The floor is not an additive increment

Let \(\alpha=P(V\ne Y)\). For 0<p≤1/2 and U≥1, the largest gold-return probability among wrong states is \(p(1-p)^{U-1}=a\rho\), attained at h=1; the smallest is \(p^U\), at h=U. Thus the sharp alpha-only bounds are

\[
q+\alpha a(1-\rho)
\le P(\text{post-copy mismatch})
\le q+\alpha(a-p^U).
\]

Equivalently,

\[
P(\text{post wrong})
=\alpha+(1-\alpha)q
-P(\text{pre wrong and terminal mask heals exactly}).
\]

A tail mask can heal an individual evaluation, and even reduce an ensemble's error rate when almost every pre-copy value is wrong. This does not defeat the floor. For a small diagnostic model U=2,p=0.2 and every pre-copy state one bit from gold, final mismatch is0.84: less than pre-copy1, but still above q=0.36.

Consequently, do not add q to pre-root failure. For L1/L2 sharing the same bound terminal route, q is a **common floor**, not necessarily the same added failure probability. Their pre-copy error rates and Hamming-distance distributions can differ.

### 3.3 Negative controls for the assumptions

These are mathematical exclusions, not newly adopted fault classes or observed bugs.

| Removed premise | Minimal control | Why the numerical floor cannot be transferred |
|---|---|---|
| Destination is returned | Faultable copy is made, but host reads the untouched original | Those copy bits are not observable DATA exposures |
| Independent bit flips | U=2, mask=(B,B), B~Bernoulli(p), publication correct | Mismatch=p, smaller than independent q=2p−p² |
| Noise independent of V | U=1,Y=0,V~Bernoulli(p), mask=V | Marginal flip rate is p but every error heals; final mismatch0 |
| One copy per consumed bit | Two propagated XOR opportunities for the same bit | Net error is2p(1−p), not the occurrence probability2p−p² |
| Same numeric encoding | Padding/sign-extension bits are discarded or reconstructed | Count consumed semantic bits, not an unbound transport count |

The declared mixed channel is IID; the correlation controls do not claim otherwise. They show why physical calibration or marginal bit rates alone cannot justify this proof. Real reset/overwrite/fanout routes require their actual net dataflow.

## 4. Other Explore calculations that survived stress

**DERIVED:** the quality/severity bounds remain correctly conditional on a correct pre-copy DATA vector and the one-copy route. A single flip in plane b changes one integer by magnitude2ᵇ, including the sign plane.

For clean signed INT8 GEMV with N=M=4096,

\[
|y_i|\le2^{26},\qquad \|y\|_2\le2^{32}.
\]

Planes26/27 alone necessarily exceed a1% relative cut; plane27 exceeds2% and3%. Recomputed one-flip subset bounds match Explore:

| Conditional event, publication correct | Lower bound |
|---|---:|
|E2>1%|8.191906048948e−7|
|E2>2% or E2>3%|4.095953024474e−7|

These are not estimates, CIs, or unconditional numerical-quality floors. The stronger exact-mismatch result in §3 does not automatically extend them to arbitrary wrong publications. Exact mismatch, quality cuts, mean NMSE and model accuracy remain different metrics.

The signed-bit identities also survive:

\[
\sum_b s_b(1-2\,bit_b(v_i))=-(2v_i+1),
\quad
\sum_b s_b^2=\frac{4^w-1}{3}.
\]

Hence Explore's conditional SSE moment, including an arbitrary pre-copy v,

\[
E[\mathrm{SSE}\mid v]
=Mp(1-p)\frac{4^w-1}{3}
+\sum_i[(v_i-y_i)-p(2v_i+1)]^2,
\]

is correct. At w=28 the geometric sum is exactly24,019,198,012,642,645; its variance term is approximately9.838263504995e9. This moment is not typical error or a failure percentile.

Checks in this pass:

- Exhaustive U=1…5 BSC states and masks at p=0,0.01,0.2,0.5: 20 model settings verified the conditional probability and maximum-at-gold property.
- Twenty-one signed-8-bit (v,y) pairs, all256 masks each, at rational p=1/5: exact integer-weighted SSE matched the symbolic formula.
- Stable log1p/expm1 evaluation of small-p probabilities, and exact integer evaluation of the geometric sum. Extremely small p^U remains symbolically positive even if a floating-point implementation underflows.

No serious counterexample was found to these bounded formulas. The checks are deterministic mathematics, not new fault samples or replay of repository records.

## 5. Moving the root check later can worsen returned DATA

### 5.1 Typed control and its scope

**DERIVED:** use the literal compact K from the CURRENT-direct [mixed config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json):

\[
K=\begin{pmatrix}
1&-1&-1&-1\\
1&2&-2&1\\
3&-2&1&2\\
2&2&-3&-1
\end{pmatrix},\qquad H=[K|-I_4].
\]

Tuple order is DATA0…3;CHECK0…3. Gold is

\[
z=(100,0,0,0;\ 100,100,300,200).
\]

A legal clean INT8 fixture has W[0,0]=100,x[0]=1 and all other contributions0. A typed pre-root state has two erroneous DATA coordinates:

\[
r=(107,0,5,0;\ 100,100,300,200).
\]

Those compound computation errors are not asserted to be two MAJ sites or an observed fault trace. Their primitive reachability/rate remains unbound. All values and correction candidates fit the current integer formats.

The only new terminal fault in the comparison is an eligible LC destination flip of **DATA1 bit0**, changing0→1. It is the same logical copy coordinate in both orderings.

### 5.2 Existing check, then LC

\[
Hr=(2,-3,26,-1).
\]

The unique radius2 integer candidate is DATA0=7,DATA2=5. The healthy root decoder restores z. The subsequent LC sets DATA1 bit0, so returned DATA is

\[
(100,1,0,0),\qquad E_2=1/100=\mathbf{1\%}.
\]

No decoder miscorrection occurred. The late bit is simply outside the completed root check. This lies inside the inclusive1/2/3% quality cuts.

### 5.3 LC, then the relocated root check

Without the earlier correction, the same late bit produces

\[
r'=(107,1,5,0;\ 100,100,300,200),\qquad
Hr'=(1,-1,24,1).
\]

The unique radius2 explanation is now

\[
c_{\rm DATA3}=-1,\qquad c_{\rm CHECK2}=-26.
\]

The delayed decoder publishes

\[
\hat z=(107,1,5,1;\ 100,100,326,200),\qquad H\hat z=0.
\]

The DATA error is (7,1,5,1), giving

\[
E_2=\sqrt{76}/100
=\mathbf{8.7177978871\%},
\]

which fails all three cuts. There is CORRECTED, but no DUE in either ordering. A later repetition of the same checksum equations passes the wrong codeword.

All8 single and28 double supports were checked, including exact BigInt division and all four equations; each stated candidate is unique. This is a counterexample to **universal quality improvement by moving the last check after the copy**. It does not refute t=2: the delayed receiver has three erroneous numeric DATA coordinates. It does not establish average inferiority, a physical event rate or an actual implementation change.

Explore already warns that relocation changes received support/outcomes. This control supplies a decision-relevant example of that warning, rather than treating an unchanged check count as an equivalent reliability policy.

## 6. Appending a check also needs an out-of-radius qualification

**DERIVED / eligible CHECK-copy route conditional.** Suppose the original root correctly publishes

\[
z_1=(1,0,0,0;\ 1,1,3,2).
\]

Three late CHECK destination bits flip: CHECK0 XOR2, CHECK1 XOR2, CHECK3 XOR4. The preserved tuple becomes

\[
u=(1,0,0,0;\ 3,3,3,6),\qquad Hu=(-2,-2,0,-4).
\]

Without an appended check, returned DATA remains exactly1; only CHECK is damaged. An appended exact DEC check selects DATA0=−2,CHECK2=−6 and publishes

\[
(3,0,0,0;\ 3,3,9,6),
\]

with syndrome0 and200% DATA error. All36 candidate supports were enumerated. This control uses three late destination-bit faults, not a single-copy bit with invented fanout. Actual eligible CHECK destinations still require binding.

Thus an added destination check plus stable closing path does not establish unconditional correction of arbitrary late masks. It can repair ≤2 numeric errors under its qualified code/fit/state contract, but can miscorrect beyond that radius. The example is not a claim that added verification generally hurts or should be rejected; no design is adopted.

In particular, the DATA-only q of §3 does not count late CHECK-only errors as immediate DATA mismatch. Once a new decoder consumes those CHECKs, a different transformation and outcome model applies.

## 7. Reliability interpretation and unresolved corners

**INFERENCE:**

- **No retry signal:** an unobserved late DATA flip can follow a correct root decision, and an out-of-radius candidate can end CORRECTED/H0. A DUE-only retry would not necessarily trigger. Current PuM remains no retry.
- **Whole-raw DUE:** the mixed program returns a raw tuple rather than discarding the entire GEMV. DUE and DATA correctness are not complements. If a proposal adds another decision after an earlier DUE, that earlier status must not be silently erased.
- **Freshness versus integrity:** correct node/epoch/version and ACK establish identity/order. They do not detect a newly flipped payload bit. Conversely, wrong returned DATA after a correct candidate is not decoder-candidate miscorrection.
- **Persistent MAC/accumulator faults:** the uniform mathematical floor allows any pre-copy state distribution, but only with independent terminal noise. It does not add persistent faults to this campaign: config explicitly excludes them. No PIM H1 rate or MAC-lane guarantee is transferred to PuM.
- **Shared-path faults:** independent-bit math cannot cover arbitrary correlated burst/copy faults. The controls in §3.3 expose this boundary without adopting them as primary fault classes.
- **Widths/FP:** the root width28 is nominal semantic DATA width, distinct from40-bit transport and CHECK roots30/31. Discarded padding and reconstructed sign extension can change observability. The controls use small exact integers, nonzero gold norms and T0; FP thresholds/NaN/Inf are not their cause.
- **PIM comparison:** the [max-8 RTL handoff](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/9585f016e360a362ca3d8c45e8cb8408c60081d0/30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) requests DATA hold through final handshake, but is NOT_STARTED. Holding prevents reuse/overwrite only under its control contract; it is not evidence that stored bits cannot corrupt. Its max-8 variant, SEC strength and widths are separate from this DEC/copy model.

The evidence that must still bind the endpoint is source→destination→version, semantic/transport bit mapping, actual terminal XOR multiplicity, returned location, and every later overwrite/selection/check. No such binding was inferred from a root flag or from the absence of attributed errors in a partial run.

## 8. g,L and cost consequence

| M,N;t,g,L | Existing logical checks | Stress result |
|---|---:|---|
|4096²;2,4,1|8,387,584|Post-root exposure remains; q is a common floor only if the same terminal model binds |
|4096²;2,4,2|4,193,280|Same qualification; fewer upstream checks do not close the later interval |
|Either, relocated root check|Count unchanged|Typed control shows changed received support can worsen DATA quality |
|Either, appended group check|+1,024|Coverage and t2 conditions remain; service/transport/hold cost is not established |

The 1,024 additions are0.0122085%/0.0244200% of L1/L2 logical counts. At the existing assumed500MHz/II1 sensitivity they represent2.048µs of issue-slot work, not measured or predicted completion latency. Capture, ports, Q16/ordering, slot retention and final drain remain separate. Compact3-MAJ functional and native7-MAJ timing results must remain separate.

Preserve the existing g4/L4·8·12 baseline and completed per-fixture quality/cost evidence. Neither this floor nor these existence controls select a new winning g/L. A 11.47-ppm exact-error floor under an illustrative route is compatible with a99% numerical-quality target; no unattainability claim follows.

**One smallest next task, unchanged in scope:** retain Explore's proposed static stage-coverage ledger for one final root route. Identify the last numerical observation, actual returned semantic DATA bits and eligible post-check path. Distinguish DATA/CHECK effects and record where a proposed check would alter the decoder's received support. Keep unknown edges OPEN. The ledger is not produced, executed, queued or authorized as a new run by this report; the cancelled campaign remains cancelled.

## 9. Sources and verification provenance

**REFERENCE:** the author-hosted [Saltzer–Reed–Clark, End-to-End Arguments](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf), careful-file-transfer discussion on PDF pp.2–4, distinguishes faults during buffering/copying from transport protection and validates the stored destination before completion. This supports the endpoint-boundary reasoning. It supplies no PuM probability or DEC guarantee; its retry examples do not change no retry here. The probability proof and decoder controls above are this report's DERIVED results.

Required context/core/CURRENT/Explore were fetched at the fixed main snapshot. Context, all three core files and workflow were byte-identical to prior full reads. CURRENT's new/changed leading6,456 characters were read; its remaining55,078 characters were byte-identical to previously read text. Core directory metadata listed only the three files below.

Additional repository bodies were selected only from CURRENT's direct links/names. No recursively linked source/input/raw/CSV/cancellation receipt, other night's report, full tree or live process was read. Status statements are the published snapshot, not a new server check.

| Input | Git blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|cba2e364321c74f61f251367708a156be62be00c|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|10_workspace/nightly/2026-11-11_01_explore_post_root_movement_coverage.md|1cfc781a7ec836581bdaa45b10ca1b56eda5737f|
|30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md|da84541554d4558544b90e615a6dc7b9229c0e26|
|30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md|bec3b8bd6bf9d72ad6fd8a04313131959ea8fd20|
|30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json|aed0e6fedeb5c1b5ce87cc64ac4b92c9ea9522c4|
|30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md|b31dfa8aa60b68780d844238c91e789adb21aa08|
|30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md|bb666325c4cc8be72e131d34211d7238f00f1220|
|10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md|b10e1b8f72d1ed32b950be7f3c62569179362c31|

New checks are bounded BSC/moment enumerations, stable tail arithmetic, exact candidate-support searches and typed state transformations. They are not new MC observations, native-site reproductions or resumed experiments. This report is the only repository write.
