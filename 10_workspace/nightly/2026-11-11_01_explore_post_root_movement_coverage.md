# Explore — Does the root verdict cover the DATA actually returned?

- Date: **2026-11-11 (Asia/Seoul)**; scheduled trigger: 2026-11-10T15:55:50.168Z.
- Status: **EXPLORE / ANALYTICAL MODEL / OPEN implementation binding**. No proposal is promoted to CONFIRMED.
- Source: SeomgimJeong/PIMABFT_GPT, **main**, head **b0e383499d116737eeb12f0dacf7e1c998d0375f**.
- Primary question: **When fault-eligible frontier LC preservation follows the final root check/correction, what reliability does that root verdict establish about the DATA subsequently returned?**
- Scope: exact integer T=0, healthy separate corrector and atomic feedback, no retry, original whole-tuple raw fallback on DUE. This report performs analysis only and records one possible next static task.

## 1. Result and priority

**Source-backed fact:** the CURRENT-direct [mixed-fault execution contract](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md) explicitly places temporal frontier-preservation LC **after** the corresponding node's check/correction. It also explicitly says an error in the preservation movement after the final root check can remain in output.

**Inference:** the final root verdict concerns a particular checked/published tuple. A healthy decoder and atomic feedback do not, by themselves, establish integrity of a later faultable copy. Correct DATA at root publication can become incorrect returned DATA without a decoder miscorrection. This is a concrete gap in the interpretation of a root verdict, not evidence that the whole implementation is incorrect or that its quality target is unattainable.

**New analytical result, conditional on the one-copy assumptions in §4:** copying all 4,096 correct signed-28-bit DATA roots once through independent destination-bit flips at p=10⁻¹⁰ gives an exact-output mismatch probability of approximately **1.1468734×10⁻⁵**, or **11.47 per million evaluations**. That is a model calculation, not a measured rate from saved records. The corresponding 1%/2%/3% quality-failure probabilities are different quantities.

This question has immediate priority within the [T=0 separate-corrector g,L focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md): a comparison of shorter versus longer checkpoints needs a consistent final observation boundary. Both L1 and L2 check the root, yet both can leave the same terminal movement outside that check. Earlier, more frequent checks cannot remove a fault occurring after the last one.

The recent PIM 60+4 work is relevant to output ownership, but does not replace this source-defined PuD nightly focus or justify transferring PuM fault rates into PIM. The [max-8 PIM RTL handoff](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) is **USER_REQUESTED / NOT_STARTED** in CURRENT. Its instruction to retain DATA until final output handshake is a useful architectural comparison, not evidence of completed protection.

**Execution state preserved:** CURRENT and the new header of the [mixed README](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) supersede its older queue text. PuM g4 mixed is **CANCELLED_BY_USER**, with **4,512 completed evaluations / 564 chunks** and evidence for **63 unfinished chunks** retained. All PuM processes were stopped under the November 10 user instruction. PuM g8 had already completed 60,000 evaluations; PIM 60+2 mixed sweep is DONE. None of those states is changed here. No process polling, replay, new injection, run, retry, resume, implementation, or scheduling action was performed.

## 2. What the repository actually specifies

The mixed execution contract defines a compact functional program, distinct from native gem5 performance:

| Item | Source-backed contract | Consequence for this question |
|---|---|---|
| Workload | Actual OPT W8A8, signed INT8 4096×4096 GEMV; DEC g4/t2/r4; L1 and L2 | M=4096 DATA outputs, G=M/g=1024 groups |
| Check placement | First check after L complete products; all upper merges and root checked | Last root check exists for both L values |
| Arithmetic | Existing 3-MAJ full adder; each MAJ lowered to three scratch AAP copies, destructive AP, result-preserving AAP | These are compact-program results, not native 7-MAJ timing or instruction counts |
| Movement | LC brings a right partial into parent scratch before ADD; GB moves even-MAT partial to odd MAT for 128+128 merge | Intermediate movement normally has a later parent computation/check; final preservation needs separate treatment |
| Preservation order | Temporal frontier LC after node check/correction, including final root | Root preservation is a documented post-check exposure |
| Movement sampling | Source snapshot, then destination XOR once; no extra injection at every bus phase | Count eligible destination bits once per executed movement |
| Healthy boundary | Capture and atomic feedback have no added channel faults | This exclusion does not automatically extend to runtime LC |
| Fault inputs | W_INIT 10⁻⁹/stored bit once; MAJ 1.7×10⁻⁶/logical result bit; AAP/LC/GB each 10⁻¹⁰/destination bit | These are functional MC parameters, not calibrated physical BERs |
| Accounting | Actual *_exposure_bits, with executed roles/coordinates; old COPY/INIT proxy counters are separate | A proxy copy count cannot bind the final-return exposure U |
| Fallback | DUE or unmaterializable correction uses the original entire raw DATA+CHECK tuple | A DUE is not equivalent to withholding the GEMV output |

Sources: [mixed README](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [mixed execution](../../30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md). The nominal g4 DATA root width **28**, CHECK roots **30/31**, and the distinction from the wider transport fields also appear in the CURRENT-direct [MAT16 VSC contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md). That nominal width does not establish which exact source/destination bits the compact mixed program returns after preservation.

The 40,000 planned fixture×L×rep combinations share **20,000 base draws** across L and policies. The 4,512 retained completions are partial evidence, not a completed 40,000-condition campaign. Do not pool L/policy outputs as extra independent trials, or use this report's hypothetical copy count as an observed channel counter.

## 3. The architectural boundary, stated precisely

Let a root tuple consist of DATA d and CHECK c, with exact syndrome

$$
s=Kd-c,\qquad H=[K\mid-I].
$$

Let z_raw be the captured root tuple. A healthy T=0 decoder produces a decision and either a representable corrected tuple or the original whole raw tuple under DUE. Distinguish:

1. **z_checked:** the tuple actually examined by the decoder.
2. **z_published:** the tuple atomically made available by the healthy feedback/commit operation.
3. **z_preserved:** the destination of the subsequent frontier-preserving LC.
4. **y_host:** the DATA actually selected for final return.

The contract implies the following logical order, with return-source binding still OPEN:

~~~
raw root -> T=0 decision / candidate-fit decision
         -> atomic DATA+CHECK publication and its ACK
         -> eligible frontier-preserve LC
         -> final DATA selection / healthy observation
~~~

**Inference, with a minimal counterexample:** suppose the published root is exactly correct, H z_published=0. Flip bit b of DATA output i only in the preservation destination. Its signed numerical error is

$$
\delta d_i=\pm2^b
$$

(including magnitude 2²⁷ for the sign bit of a 28-bit word). If this destination is returned, then y_host differs from gold. A hypothetical fresh check would see K_i δd_i, nonzero for a nonzero DATA column, but the already completed root decision did not observe this error. No control fault, stale ACK, bad decoder, or failed atomic publication is needed for this counterexample.

A root PASS or successful correction therefore cannot be interpreted as a fresh check of every later destination. Likewise, correct version/epoch ownership only establishes which payload is being consumed. A newly corrupted payload can have a perfectly fresh identity. Freshness metadata is necessary for correct binding but is not a substitute for checking the new payload.

**Proposed reporting contract; not adopted:** retain orthogonal observations rather than force every mismatch into a decoder bucket.

| Field | Meaning |
|---|---|
| Root decoder decision | PASS / CORRECTED / DUE, plus representability rejection if applicable |
| Checked/candidate/published truth | Comparison to the appropriate clean checkpoint, when available |
| Post-root movement delta | DATA and CHECK changes separately, with source/destination/version |
| Returned DATA truth | Exact match and final relative L2/NMSE against clean W,x gold |
| Flag scope | Whether the flag refers to the checked root or a final destination |

A correct candidate followed by a late DATA flip is **not decoder-candidate miscorrection**. If returned DATA is wrong with no final flag, it is an unflagged end-to-end mismatch under that metric. A CHECK-only late flip can leave DATA exact. DUE can coexist with correct DATA and still returns raw DATA in this PuM contract. These dimensions overlap; their counts must not be forced to partition one another.

**Literature-backed principle:** Saltzer, Reed and Clark's careful-file-transfer example includes hardware faults during copying and validates the destination's stored copy before declaring completion; their delivery discussion also distinguishes delivery acknowledgment from completed application action. This supports locating the integrity observation at the actual consumer boundary. Applying that argument to root preservation is an inference here. The paper supplies no PuM bit probability, DEC radius, or instruction timing, and its retry examples do not change this project's no-retry rule. See [End-to-End Arguments in System Design, author PDF pp. 2–5](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf).

## 4. A deliberately bounded terminal-copy model

### 4.1 Assumptions required for the numbers

The following are **MODEL assumptions**, not asserted measured facts about the cancelled run:

- **A1:** All M=4096 DATA roots equal gold immediately before terminal preservation.
- **A2:** Each returned DATA word has exactly w=28 semantic signed bits, each copied once by one final eligible LC. No padding bit becomes an additional numerical bit.
- **A3:** Each such destination bit flips independently with p=10⁻¹⁰, independently of the pre-copy state.
- **A4:** The host consumes that destination, with no later overwrite, truncation, sign-extension repair, numeric check, or correction.
- **A5:** Subsequent capture/return is healthy and control/metadata is healthy.
- **A6:** For relative error, clean gold y is nonzero.

These assumptions isolate one terminal mechanism. They do not model W_INIT, MAJ, AAP, earlier LC/GB, CHECK-only corruption, root DUE, or candidate miscorrection. Those mechanisms remain part of the full mixed program.

Set U=Mw. Because a single XOR is applied to each observable semantic bit, any nonempty flip mask changes the returned vector:

$$
P_{\rm tail,exact}
 =P(y_{\rm host}\ne y\mid v=y)
 =1-(1-p)^U,
\qquad U=4096\cdot28=114688.
$$

Numerically,

$$
P_{\rm tail,exact}=1.1468734234\times10^{-5}
                 =0.0011468734234\%.
$$

The exactly-one-flip probability is

$$
Up(1-p)^{U-1}=1.1468668469\times10^{-5}.
$$

This quantifies a conditional residual risk after a correct publication. It is not a lower bound on the full mixed failure rate without an additional statement about how often publication is correct. It also does not refute a 99% numerical-quality target: even this exact-mismatch probability is far below 1%, while some mismatches remain inside every quality cut.

### 4.2 Do not add this probability to pre-existing errors

For an arbitrary pre-copy bit vector v and gold bit vector y of total length U, let h be their Hamming distance in the same signed-width encoding. The exact probability of returning gold is

$$
P(y_{\rm host}=y\mid v)
 =p^h(1-p)^{U-h}.
$$

Some masks damage a correct state; others heal an already incorrect state. Therefore a full mixed error probability is

$$
P(y_{\rm host}\ne y)
 =1-\mathbb E_v\!\left[p^{d_H(v,y)}
                 (1-p)^{U-d_H(v,y)}\right],
$$

not “pre-root failure probability + terminal-copy probability.” This also explains why an individual paired evaluation can improve after a new fault source is introduced.

If there are several terminal copies of the same bit, “at least one injected fault” and “final DATA changes” diverge. For k independent XOR exposures that all propagate to the same final bit without reset, its net flip probability is [1−(1−2p)^k]/2; an even number cancels. Real overwrite/source-selection routes require their actual dataflow. The one-copy formula must not be applied to an unbound sum of exposure bits.

### 4.3 Numerical severity is bit-position dependent

For final relative L2 error

$$
E_2=\frac{\|y_{\rm host}-y\|_2}{\|y\|_2},
$$

an exactly-one-bit flip in plane b has E₂=2ᵇ/||y||₂. With epsilon > 0 define

$$
B_\epsilon
 =M\,\#\{b\in\{0,\ldots,w-1\}:2^b>\epsilon\|y\|_2\}.
$$

Exactly one harmful flip is a subset of quality failures, so under A1–A6,

$$
P(E_2>\epsilon\mid v=y)
 \ge B_\epsilon\,p(1-p)^{U-1}.
$$

For clean signed INT8×INT8 GEMV with N=4096,

$$
|y_i|\le N\,2^{14}=2^{26},
\qquad \|y\|_2\le\sqrt M\,2^{26}=2^{32}.
$$

Consequently planes 26 and 27 necessarily exceed a 1% cut when flipped alone; plane 27 necessarily exceeds a 2% or 3% cut. This gives conservative conditional bounds, even without the fixture norms:

| Metric | One-copy conditional result at M=N=4096,w=28,p=10⁻¹⁰ |
|---|---:|
| Exact DATA mismatch | 1.1468734234×10⁻⁵ |
| E₂ > 1% | At least 8.1919060489×10⁻⁷ |
| E₂ > 2% | At least 4.0959530245×10⁻⁷ |
| E₂ > 3% | At least 4.0959530245×10⁻⁷ |

These lower bounds count only exactly-one-flip events in guaranteed harmful planes; lower planes may also be harmful for a particular fixture. They are not estimates or confidence intervals. The exact-mismatch probability is an upper bound on each quality-failure probability under A1–A6.

For an additional severity diagnostic, write a signed w-bit word using weights

$$
s_b=2^b\ (b<w-1),\qquad s_{w-1}=-2^{w-1}.
$$

Flipping plane b of pre-copy value v_i changes it by
a_ib=s_b(1−2 bit_b(v_i)). Hence

$$
\sum_b a_{ib}=-(2v_i+1),
\qquad
\sum_b a_{ib}^2=\frac{4^w-1}{3}.
$$

Independent Bernoulli flips give the exact conditional squared-error moment

$$
\mathbb E[\mathrm{SSE}\mid v]
 =M p(1-p)\frac{4^w-1}{3}
 +\sum_i\big[(v_i-y_i)-p(2v_i+1)\big]^2.
$$

For correct pre-copy DATA,

$$
\mathbb E[\mathrm{SSE}\mid v=y]
 =M p(1-p)\frac{4^w-1}{3}
 +p^2\sum_i(2y_i+1)^2.
$$

At w=28, (4²⁸−1)/3=24,019,198,012,642,645 exactly. The first term is approximately **9.838263505×10⁹**. Rare high-bit flips drive this moment; its magnitude is not typical per-evaluation error, a percentile, or a quality-failure rate. Fixture norms are still needed to turn SSE into NMSE, and E[E₂] is not sqrt(E[NMSE]).

**Checks performed in this Explore analysis:** direct numerically stable evaluation of the small-p probabilities, exact integer evaluation of the geometric sum, and exhaustive enumeration of all 256 masks for five representative signed-8-bit words at p=0.2. The enumerated means and SSE moments agree with the symbolic expressions within floating-point rounding. These are mathematical checks of the formulas, not MC samples from any repository experiment.

### 4.4 Why the partial run cannot resolve this rare tail

Under the same one-copy assumptions, the expected number of evaluations with terminal-copy mismatch would be approximately:

- **0.45875** in 40,000 completed evaluation combinations;
- **0.05175** in 4,512 completed combinations.

These are hypothetical expectations, not observed counts. Pairing can correlate outcomes across L and policies; no independent-trial confidence interval is inferred. Zero observed terminal errors in a small or cancelled run would not bind the final observation route or establish that the channel is healthy.

## 5. Consequence for the g,L selection table

For a power-of-two L dividing N, with one check at every completed L-item subtree and every higher binary merge, the source-defined logical check count is

$$
C(M,N,g,L)=\lceil M/g\rceil(2N/L-1),
$$

for full groups under this balanced-tree contract. Other tails/nonbinary schedules require their own counts. It is not merely G·N/L, because upper merges also check.

| Variant / boundary | M,N,g,t,L | Normal logical checks C | Conditional final-copy term | Decision implication |
|---|---|---:|---|---|
| Existing compact PuM mixed L1 | 4096,4096,4,2,1 | 8,387,584 | 1−(1−p)^114688 **if A1–A5 bind** | More upstream checks; final gap persists |
| Existing compact PuM mixed L2 | 4096,4096,4,2,2 | 4,193,280 | Same **if identical final route/width** | 4,194,304 fewer logical checks; final gap persists |
| Proposed extra final destination check, L1 | Same, plus G checks | +1,024 = +0.0122085% of C | Can cover this LC only if checked destination is the stable returned version | Transport, slot hold, ACK and any remaining copy cost OPEN |
| Proposed extra final destination check, L2 | Same, plus G checks | +1,024 = +0.0244200% of C | Same qualification | Fractional check-count increase is small, not proof of small latency |
| Proposed explicitly healthy closing path | Same original C | No extra numeric checks implied | p_tail=0 only by the declared model boundary | A changed fault assumption; cannot silently reinterpret current LC |
| PIM 60+4 max-8 RTL handoff | Different g60/SEC, coefficient set, widths and channel model | Not transferred from PuM | No PuM numerical term transferred | Bind retained DATA and output handshake in that design's own contract |

**Inference:** with fixed M and fixed returned word width, this one-copy terminal term is independent of L, and of g except through an actual change in width or routing. Thus it is a common residual term in a correctly bound L1/L2 comparison, not a reason by itself to prefer L1. Changing g may alter CHECK/decoder/route costs but does not remove M DATA words from the return boundary.

The native [MAT16 VSC contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) uses a normal lane with II=1 and **500 MHz only as ASSUMED_SENSITIVITY**. Under that sensitivity, 1,024 additional normal checks represent 1,024 issue slots or **2.048 µs of service-slot work**. This is not an end-to-end latency prediction: capture bandwidth, finite buffers, ordering, DATA+CHECK writeback, output barriers, and contention can dominate. The compact 3-MAJ model does not supply native timing.

Moving the existing root check after preservation would keep C unchanged but change the point at which all accumulated errors enter the decoder; the received support and outcomes can change. Adding a second check retains the old root behavior but costs transport/service and still needs a stable closing path. Neither change is adopted, implemented, or queued here.

**Selection rule for the current question:** preserve the existing per-fixture quality/cost evidence for choosing g,L, but scope a root verdict to its observed tuple version. Evaluate final quality at the actual returned DATA boundary. Require an explicit post-check route before interpreting “root flag absent” as a property of that DATA. This narrows the meaning of the existing evidence without inventing a new universal L threshold or selecting a new configuration.

## 6. What is established, inferred, and still OPEN

| Statement | Evidence class | Limit |
|---|---|---|
| Frontier LC follows the root check/correction and can leave output errors | **SOURCE-BACKED** mixed execution contract | Does not enumerate the exact final DATA bit route |
| A correct root followed by one returned DATA-bit flip gives wrong output without decoder miscorrection | **INFERENCE / algebraic counterexample** | Requires return consuming that destination |
| 11.47-per-million exact mismatch and the quality lower bounds | **NEW CONDITIONAL MODEL RESULT** | A1–A6; not a measured full mixed rate |
| Smaller L does not remove a later common terminal copy | **INFERENCE** | Assumes the same final movement schedule and width |
| Destination verification followed by a protected/stable return closes this particular uncovered interval | **PROPOSED architecture condition** | Does not prove correction outside DEC radius or cover other channels |
| PIM DATA hold through output handshake is explicitly requested | **SOURCE-BACKED** max-8 RTL handoff | Implementation/PPA not established; holding alone does not protect bits |

Unresolved risks and assumptions:

1. **Return binding:** source versus preserve destination, actual semantic width, sign extension, padding, tail masks, overwrite and final selection are not fully bound by the documents read. U=114688 remains illustrative.
2. **Fault eligibility:** healthy capture/atomic feedback and eligible LC must be separated by operation purpose and exact boundary. A transfer must not be counted in both channel classes or silently excluded.
3. **Multiplicity:** root/frontier movement may expose the same eventual bit more than once. Repeated parity, reset, overwrite and routing invalidate a naïve “one fault event = final mismatch” equality.
4. **Prior errors:** root DATA need not be correct under the mixed model. DUE, out-of-width candidates, high-support errors and valid but wrong codewords remain possible; terminal faults can damage or heal them.
5. **Meaning of flags:** no evidence here establishes that a root flag is refreshed after preservation. A decoder decision and a final-return integrity indication need separate scope.
6. **Statistics:** no rate is inferred from the preserved 4,512 partial completions, and no endpoint attribution or full internal trace reconstruction was performed.
7. **Physical interpretation:** IID per-bit probabilities are declared model inputs. Shared/correlated movement faults, retention and real hardware calibration are outside these calculations.
8. **Quality:** exact mismatch, E₂ cuts, mean NMSE and downstream model accuracy/PPL are distinct. No fixture norm or model tolerance is fabricated.
9. **Cost:** normal service-slot arithmetic does not establish bandwidth, achieved MHz, PPA or total latency. The compact/native distinction remains.
10. **PIM variant identity:** the completed PIM max-7-coefficient mixed sweep and proposed max-8 RTL profile are distinct variants. Neither their quality metrics nor PuM's terminal-copy numbers are automatically interchangeable.

## 7. One smallest next task — static binding only

**PROPOSED, not executed or queued:** produce a static stage-coverage ledger for **one final g4 root route** using the existing execution contract and already saved evidence when its reading scope permits. Do not launch or replay the cancelled experiment.

The ledger should connect source/destination node, epoch/version, DATA/CHECK role, semantic width versus transport/padding width, LC/AAP/GB purpose, fault eligibility, final numeric check, publication ACK, overwrite, and the actual return consumer. Current document-level entries are:

| Stage | Known now | Still to bind |
|---|---|---|
| Root check/correction | T=0 healthy separate corrector; original whole-tuple raw fallback | Exact compact endpoint identity and state receipt |
| Atomic publication | Healthy feedback; parent consumes committed tuple | Published root location/version and ACK scope |
| Frontier-preserve LC | Runs after node check; destination-bit p=10⁻¹⁰ | DATA/CHECK widths, count, source/destination and consumed bits |
| Final return | Contract allows final preserve errors to remain | Whether host uses that destination; any later selection, copy or repair |

The task succeeds if every returned semantic DATA bit is linked to either the last numeric observation plus a declared healthy closing path, or a precisely counted eligible post-check path. Unknown edges stay **OPEN**. Its result would decide whether to use the one-copy numerical model, replace U with a different bound model, or avoid a numerical endpoint claim. It does not authorize new forced-fault gates, Monte Carlo, process polling, queue changes, or PuM resumption.

## 8. Read scope and provenance

Mandatory baseline was read first: RESEARCH_CONTEXT.md, all three files in 00_core/, and CURRENT.md. AGENT_WORKFLOW.md was consulted because the context explicitly designates it as the repository workflow. Additional research files below were selected from CURRENT's direct links; links within those documents were not recursively followed. No whole-repository scan or unlinked nightly-report reread was used.

| File | Git blob SHA at the main snapshot |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | cba2e364321c74f61f251367708a156be62be00c |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md | bec3b8bd6bf9d72ad6fd8a04313131959ea8fd20 |
| 30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md | da84541554d4558544b90e615a6dc7b9229c0e26 |
| 30_experiments/2026-11-09_pum_dec_g8_actual_opt_L1_L2_L4/EXECUTION.md | 969873f634a909a8eaa3f3307ccca9fd645d4eff |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| 10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md | eec82d958a24e8657cc14808471ab1b536754822 |
| 20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| 30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md | bb666325c4cc8be72e131d34211d7238f00f1220 |
| 30_experiments/publication/2026-11-09_completed_results/README.md | c2f6d74f55f6860d30f8c5a5d23a6deb9b3c6308 |

External primary source consulted: J. H. Saltzer, D. P. Reed and D. D. Clark, *End-to-End Arguments in System Design*, ACM TOCS 2(4), November 1984, pp. 277–288; author-hosted PDF linked in §3. The attempted Huang–Abraham 1984 PDF mirror timed out in this pass; no new claim in this report depends on that fetch.

This report is the only repository write in this pass. The user explicitly authorized direct-main publication for this task. RESEARCH_CONTEXT.md, 00_core/, CURRENT, experimental sources/results and cancellation state remain untouched.
