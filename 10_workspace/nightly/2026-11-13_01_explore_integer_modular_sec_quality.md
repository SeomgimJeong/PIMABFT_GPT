# Explore — When does integer SEC dominate modular DATA decoding?

- Date: **2026-11-13, Asia/Seoul**; trigger: 2026-11-12T16:03:04.256Z.
- Status: **EXPLORE / mathematical results under explicit conditions / empirical ranking OPEN**. No proposal is promoted to CONFIRMED.
- Source: SeomgimJeong/PIMABFT_GPT, **main**, head **2bbb3eefe56d26b3d9b5b9b1d9583e4fc351a5a2**.
- Primary question: **Does the integer decoder's advantage in the new zero-codeword, two-bit census imply better returned-DATA reliability or numerical quality on general signed-ACC32 inputs?**

## 1. Answer and current design decision

**No universal ordering follows.** There is a useful narrower theorem: with matched coefficients, prime, interpretation and fit guards, every accepted integer DATA patch is also the same accepted modular patch. With a clean codeword and at most **two physical readout-bit flips**, integer checkpoint-DATA squared error cannot be worse. However, a verified **three-bit** example reverses numerical quality, and a four-bit example reverses exact DATA recovery.

The new CURRENT-direct [Roth comparison](../active/2026-11-12_roth_pimtegrity_comparison.md) makes this the most decision-relevant uncertainty: its controlled pattern counts are concrete, but generalising them could incorrectly select a decoder or g,L operating point. This report develops the boundary rather than treating counts of wrong patches as measured whole-GEMV SDC.

| M,N / current family | g,L | Check calls/GEMV | Decision after this Explore |
|---|---|---:|---|
| 4096,4096 / PuD DEC t2,r4 | 4,4 | 2,096,128 | Retain its own quality/cost evidence; no SEC-census transfer |
| Same | 4,8 | 1,047,552 | Lower call count; no new quality qualification |
| Same, distinct L12 DAG | 4,12 | 699,392 | Preserve graph/width/feedback costs and measured quality |
| 4096,4096 / PIM SEC60 reset-segment MODEL | 60,64 | 4,416 | Compare at matched K, raw fields and output policy |
| Same | 60,512 | 552 | No numerical-quality ranking follows from census counts |
| Same | 60,4096 | 69 | Fewest reads here; higher-weight witness can reverse decoder quality |

These counts are detailed and sourced in §7; they do not select a new optimum. Keep max-8 integer SEC60 as the implemented reference. A modular adaptation with the same K and 2+2 exact signed limbs is mathematically meaningful, but neither a universal DATA-reliability winner nor an intrinsic ten-versus-four-lane difference follows after this matching. The two-bit patch statistic cannot certify 99% final quality.

The current [PuD external-corrector focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) remains intact. The g,L implications and count tables in §7 preserve that distinction.

No server work, Monte Carlo, source implementation, synthesis, replay or process polling was performed. The cancelled PuM g4 mixed run remains cancelled; no retry/resume or scheduler change is made.

## 2. Match the mathematical and architectural comparison first

The CURRENT-linked [max-8 VSC contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) supplies all 30 anchors and their logical order. Anchor k gives DATA columns 2k and 2k+1 equal to (a,+b) and (a,−b). Use

$$
H=[K\mid-I_2],\qquad S=Kd-c,\qquad
c=(lo_0+256hi_0,\ lo_1+256hi_1).
$$

There are **62 logical symbols**: DATA60 and CHECK2. The input has **64 physical signed32 words**, since each CHECK uses two limbs. The two physical columns of a CHECK are parallel, with axis multipliers 1 and 256; do not claim pair-independence for all 64 physical word columns.

The matched comparison in this report assumes:

1. Exactly the same raw DATA60 and CHECK4 words, logical order/tail interpretation and clean truth.
2. Exact signed reconstruction and syndrome arithmetic before any reduction; no intermediate wrap or narrowing.
3. Integer decoder I: zero syndrome → PASS; one zero component → CHECK_CANDIDATE; otherwise an exact DATA-column match, integral error and signed32 patch fit are required.
4. Modular decoder M: reduce the same syndrome modulo **p=8,589,934,609=2³³+17**, use the same columns over GF(p), recover the centred error representative, and apply the same signed32 patch fit.
5. Only a DATA-correction result patches one DATA word. Otherwise the diagnostic DATA image is the original raw DATA. Status is retained separately.
6. MC/control, candidate reads, patch application and subsequent movement are healthy as declared by the source. No address/control fault is introduced.
7. A system comparison states separately whether DUE rejects a GEMV or returns flagged raw DATA.

The candidate-error range is

$$
D=2^{32}-1,\qquad p=2D+19>2D.
$$

In this pass, exact trial division verified p prime. All 1,891 pairs of the 62 logical columns were independently checked from the VSC anchors; their nonzero determinant magnitudes range from 1 to 80, below p. Thus their independence also holds over GF(p).

The [1 GHz source contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) pins the max-8 coefficient SHA256 to **0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa**, specifies the four status values, and does not repair CHECK merely by returning CHECK_CANDIDATE. Its source-reported 66.688 kGE / 1 GHz / normal1, DATA5, II2-cycle result is a standard-cell pre-layout core result. A matched modular RTL/PPA result is not available in the linked comparison. This mathematical decoder M is therefore an **analysed adaptation**, not a newly implemented circuit.

## 3. What Roth does and does not establish

Roth distinguishes L1-error magnitude from Hamming support. Section V uses bounded integer DATA errors, a prime p>2·vartheta, and field decoding. Its digit-recombination map does not increase Hamming support. Figure 8 returns the DATA prefix; it does not promise exact restoration of every redundancy digit. Section II's correction/detection distance condition is a bounded-error guarantee, not an instruction to classify every out-of-radius input as DUE. See [Roth, accessible primary arXiv v1, §§II and V / Figs. 7–8](https://arxiv.org/pdf/1708.06892v1), and the [2019 journal DOI](https://doi.org/10.1109/TIT.2018.2869794).

**Inference for this comparison:** arbitrary signed32-to-signed32 DATA changes are bounded by D, so their centred lift is unique at the chosen p. CHECK reconstruction can have a much larger integer error: Delta_hi=2²⁵ gives Delta_c=2³³=p−17, represented as −17 in the field. This does not refute data-prefix recovery under a qualified support bound. It does prevent calling a field result an exact integer repair of that CHECK representation.

Literal residue-digit storage in Roth Fig. 7 and the present exact signed R=KW storage are different implementations. At q=256, ceil(log_256 p)=5 residue digits, whereas the repository's max-8 signed R ranges fit two signed INT8 limbs per logical CHECK. Since R=KW exactly implies Rx=K(Wx), storing those small exact R values and reducing only for decoding gives a valid matched modular comparison. This is its own adaptation and requires its own arithmetic/ownership implementation.

Consequently, “Roth always needs ten CHECK lanes” is too broad. Ten follows from the cited literal two-field-check, five-digit storage example; both decoders can be compared at 60 DATA + 4 CHECK limbs using the same small K. No area or timing superiority follows before an equal-interface synthesis comparison.

## 4. Two pointwise mathematical results

### 4.1 Every accepted integer DATA patch is a common patch

Suppose I accepts DATA position j, error delta and patch

$$
\widehat d_j=d_j-\delta,\qquad S=K_j\delta.
$$

Both d_j and its accepted patch are signed32, hence |delta|<=D<p/2. Reducing this equality modulo p leaves a valid field match. A nonzero delta cannot become zero modulo p, and both components of K_j are nonzero modulo p. Therefore M's zero/axis branches do not intercept it.

Logical pair-independence selects the same j. Centred lifting returns delta itself, and the identical fit guard accepts the same patch. Thus

$$
I:\mathrm{DATA\_CORRECTED}(j,\delta)
\ \Longrightarrow\
M:\mathrm{DATA\_CORRECTED}(j,\delta).
$$

This relies on both raw and patched DATA fitting signed32, the chosen p and exact matched arithmetic. It is not a theorem about arbitrary moduli, different coefficients, unchecked narrowing or differing guards.

Any extra modular DATA patch is therefore in the set

$$
A=\{I:\mathrm{DUE},\ M:\mathrm{DATA\_CORRECTED}\}.
$$

An exact integer zero or axis syndrome cannot become a modular DATA candidate. Modular PASS/CHECK/DUE status changes can still occur without changing the DATA image.

Let r=d−y be the raw DATA residual to clean truth. On A, M subtracts delta at j while I leaves DATA raw:

$$
\mathrm{SSE}_M-\mathrm{SSE}_I
=\|r-\delta u_j\|_2^2-\|r\|_2^2
=\delta^2-2\delta r_j.
$$

Outside A, the compared DATA images coincide. Hence an extra modular action damages correct DATA when r_j=0, but can improve already-wrong DATA when the cross term dominates. Acceptance-set inclusion alone does not order numerical loss.

### 4.2 With at most two readout-bit flips, integer DATA loss is no worse

Assume a valid clean integer codeword, no other error source, and at most two XOR flips in the 64 physical readout words. For a signed32 word v, a flipped bit contributes

$$
\eta_b(v)=s_b(1-2\,bit_b(v)),\qquad
s_b=2^b\ (b<31),\quad s_{31}=-2^{31}.
$$

A CHECK-high flip has an additional factor 256. All these single-bit contributions are nonzero modulo odd prime p.

If an extra modular patch occurs:

- **Two DATA words:** it cannot target either erroneous DATA word. That would require the other nonzero DATA error to lie in the first column's span, contradicting logical pair-independence.
- **DATA plus CHECK limb:** it cannot target the erroneous DATA word. The unaffected syndrome component fixes its DATA error; the remaining nonzero CHECK-axis contribution cannot disappear modulo p.
- **CHECK plus CHECK:** every DATA word was correct before patching.
- **Two bits in one DATA word:** this is one bounded DATA-symbol error, corrected by both.
- **CHECK-only errors in one logical CHECK:** no DATA patch is needed; the DATA image remains correct.

Thus every extra modular patch in this domain hits a previously correct DATA word and adds delta². Therefore

$$
\mathrm{SSE}_I\le\mathrm{SSE}_M
\quad\text{for any clean codeword under this at-most-two-readout-bit model}.
$$

This is stronger than a zero-codeword count, but weaker than a universal decoder ranking. It concerns checkpoint DATA; multiple segments, additional channels and subsequent merges require their own residual accounting. Relative L2 inherits the checkpoint ordering only with a common nonzero reference norm.

## 5. Higher-weight witnesses, checked with exact arithmetic

All witnesses use the VSC max-8 anchors, exact integer/field syndromes, centred lifts and the same signed32 fit guard. They are **deterministic functional counterexamples beyond SEC's one-logical-symbol guarantee**, not sampled event rates, actual OPT inputs or modular-RTL results. Their initiating faults are physical readout XORs already present in the mixed functional model; MC/control/post-check paths stay healthy.

### 5.1 The existing two-bit harm example

At the zero codeword, flip bit30 of DATA column (1,1) and bit0 of DATA column (2,3):

$$
S=(2^{30}+2,\ 2^{30}+3).
$$

I is DUE. M matches the previously correct (1,−7) DATA column with delta=2³⁰+2 and patches it to −delta. It adds delta² to DATA SSE. The raw DATA was already wrong in two positions, so both DATA images remain inexact. Relative L2 to the zero codeword is undefined; this example supports syndrome/patch/SSE reasoning, not a percentage-quality statement.

This recomputes the witness in the [source comparison](../active/2026-11-12_roth_pimtegrity_comparison.md); the full census was not rerun.

### 5.2 Three physical bits reverse final numerical quality on a legal INT8 GEMV

Construct one full g60 group at **L=N=4096**. Use x_j=−128 for all 4096 input positions. For both DATA rows of anchors

~~~
0, 10, 15, 16, 18, 22, 23, 24, 27, 28, 29
~~~

set all W entries to −128; set other rows to zero. These eleven ± anchor pairs have sum of pair-a coefficients 64. Therefore:

- 22 clean DATA values equal 2²⁶; the others are zero.
- Clean C0=2·64·2²⁶=2³³, C1=0.
- R0 is −16384 per input, exactly (lo=0,hi=−64); R1=0.
- Clean CHECK accumulators are (C0_lo=0,C0_hi=2²⁵,C1_lo=0,C1_hi=0).

DATA column j=(2,1) and column k=(1,−8) are outside those selected pairs, so their clean values are zero. Apply exactly three readout flips:

1. DATA j bit30: 0→2³⁰.
2. DATA k bit0: 0→1.
3. C0_hi bit25: 1→0, changing logical CHECK0 by −2³³.

The received syndrome is

$$
S=(10{,}737{,}418{,}241,\ 1{,}073{,}741{,}816).
$$

I has no DATA direction: |S0|>8|S1|, while every max-8 DATA direction has |a/b|<=8. It is DUE. Modulo p,

$$
S\equiv(2\delta,\delta),\qquad
\delta=2^{30}-8=1{,}073{,}741{,}816.
$$

M patches DATA j to 8; DATA k remains 1. All words and the patch fit their stated widths.

| Metric, with diagnostic raw DATA on I's DUE | Integer I | Modular M |
|---|---:|---:|
| DATA SSE | 2⁶⁰+1 | 65 |
| Gold squared norm | 22·2⁵² | Same |
| Final relative L2 | 3.41121146169 | 2.56132949498×10⁻⁸ |
| Meets 1%, 2%, 3% cuts | No | Yes |
| Exact DATA | No | No |

This can be embedded in the first full group of a 4096-output GEMV with all other rows zero. With one segment, healthy exact merge and signed32 final values, the displayed comparison is also a final-GEMV DATA comparison. No truncation/wrap is needed.

If I's DUE instead rejects the GEMV, its outcome is a rejection rather than this raw return. The diagnostic DATA arithmetic remains valid, but yield and returned-only metrics must be evaluated separately.

### 5.3 Four bits reverse exact DATA recovery

A smaller codeword has DATA y_j=2 at column (1,1), other DATA zero, C0=C1=2. Flip DATA j bit0, C0_lo bits0 and4, and C0_hi bit25. Raw DATA j becomes 3, and

$$
C0=p+2=19+256\cdot2^{25},\quad C1=2,\qquad
S=(1-p,1).
$$

I is DUE and raw DATA has SSE1. M sees (1,1), lifts delta=1 and patches DATA j to2, restoring exact DATA. The CHECK representation remains wrong as an integer; neither the witness nor the DATA-only comparison asserts its repair.

The three-bit example makes the two-bit DATA-SSE ordering boundary sharp for this model family. The four-bit example additionally disproves universal exact-DATA dominance. Neither changes either code's single-symbol guarantee.

## 6. What the existing census actually counts

The source's restricted zero-codeword census has:

| Locations, one bit per physical word | Patterns | Integer wrong DATA patches | Modular wrong DATA patches | Extra modular |
|---|---:|---:|---:|---:|
| DATA + DATA | 1,812,480 | 80,948 | 81,624 | 676 |
| DATA + CHECK limb | 245,760 | 24,046 | 24,737 | 691 |
| Different logical CHECKs | 4,096 | 705 | 742 | 37 |
| Total | 2,062,336 | 105,699 | 107,103 | 1,404 |

**SOURCE-REPORTED:** all 1,404 extra modular wrong-patch cases were integer DUE. These are equal-weight deterministic patterns, not independent Bernoulli trials or actual W/X error frequencies.

There are choose(2048,2)=2,096,128 total distinct two-bit masks. The census excludes 31,744 pairs within one physical word and 2,048 pairs spanning the two limbs of the same logical CHECK. Under the matched conditions these excluded masks leave DATA exact after decoding. Do not silently change denominators.

**New derivation from those counts and the one-DATA-patch policy:** under a matched raw-DATA-on-DUE comparison with all 60 DATA coordinates observed:

- Two different wrong DATA words cannot both be restored by a single DATA patch.
- With DATA plus a nonzero CHECK-bit error, a patch cannot restore the sole wrong DATA word: the other syndrome component fixes its error, leaving the nonzero CHECK contribution inconsistent.
- With CHECK+CHECK, raw DATA is correct and a wrong DATA patch creates the DATA failure.

Consequently the restricted census's exact-DATA mismatch counts are

$$
N_I^{wrong}=1{,}812{,}480+245{,}760+705=2{,}058{,}945,
$$

$$
N_M^{wrong}=1{,}812{,}480+245{,}760+742=2{,}058{,}982.
$$

Exact successes are 3,391 versus 3,354. The difference is **37 additional exact-DATA failures**, not 1,404. This is a derived result under that policy, not a newly observed campaign result. A tail mask or DUE-rejection policy changes the relevant final-output classification.

The DD wrong-patch percentage 4.4661%→4.5034% remains a valid conditional patch statistic. It is not a 0.0373-percentage-point difference in whole-DATA success: all DD patterns already leave DATA inexact under the one-patch/raw-return policy.

Nonzero DATA changes bit-flip signs through eta_b(v), and the fit guard depends on the candidate's actual value. The linear syndrome geometry is translation-invariant for fixed additive errors; the physical XOR pattern ensemble and candidate fit are not. The low-weight theorem survives, but the zero-codeword counts do not become workload rates.

For arbitrary states and a fixed input/fault law, the pointwise result gives

$$
\mathbb E[\mathrm{SSE}_M-\mathrm{SSE}_I]
=\mathbb E[(\delta^2-2\delta r_j){\bf1}_A].
$$

The sign requires the joint distribution of residual, target and accepted error, not merely the size of A. After segment merge, compute each final output residual as the signed sum of its segment residuals before squaring. Local wrong-patch counts or local SSE sums cannot replace that final calculation.

## 7. Consequences for g,L and implementation cost

For an illustrative max-8 **independent reset-segment** PIM schedule, M=N4096, g60 gives 69 groups, with 16 real DATA and 44 active padding words in the tail. If each group/segment invokes the fixed 64-word readout,

$$
C_{\rm PIM}=\lceil M/60\rceil\lceil N/L\rceil,
\qquad U_{\rm read}=2048\,C_{\rm PIM}.
$$

| M,N,g,L | Check calls | Physical readout-bit opportunities | 256 B logical group payload summed over calls | Reliability decision |
|---|---:|---:|---:|---|
| 4096,4096,60,64 | 4,416 | 9,043,968 | 1,130,496 B | Most readout opportunities here; no transferred zero-census quality rate |
| 4096,4096,60,512 | 552 | 1,130,496 | 141,312 B | Fewer reads; pre-readout W/mul/ACC residuals and alarms still matter |
| 4096,4096,60,4096 | 69 | 141,312 | 17,664 B | Fewest reads; the three-bit witness shows a possible quality reversal, not its probability |

These are **MODEL opportunity/payload counts**, not native timing or a max-8 actual-input campaign. They preserve the full physical packet on the tail. A padding-only candidate may not affect returned real DATA, so even a group loss ledger must retain the real-coordinate mask.

A narrow probability statement can be made for the zero-codeword control only. With IID readout-bit probability b, clean pre-readout state and no other channels, the 1,404 named extra-patch masks contribute

$$
q_{A,2}=1404\,b^2(1-b)^{2046}
$$

per group. Expected occurrences over C calls are C·q_A,2. This is neither final-GEMV SDC nor 1%/2%/3% failure probability. Higher-weight events, nonzero input signs and pre-existing errors are separate. No physical nominal b is selected here.

The CURRENT-direct [mixed-execution contract](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md) includes W storage, product, ACC and readout channels, trusted merge and final signed32 serialization. Its completed actual-input result used max-7 and rejected DUE GEMVs for return metrics; DUE-raw diagnostic means were separate. It is not a paired max-8 integer/modular experiment. Replacing its CHECK with a max-8 label, or treating conditional leaves as extra independent samples, would not supply the missing comparison.

For the **separate current PuD g4 DEC baseline**, all upper tree nodes are checked:

| M,N / code | g,L | Calls/GEMV | Logical capture payload at 40 B/call | Result of this SEC analysis |
|---|---|---:|---:|---|
| 4096,4096 / DEC t2,r4 | 4,4 | 2,096,128 | 83,845,120 B | Preserve its own quality/cost evidence |
| Same | 4,8 | 1,047,552 | 41,902,080 B | No SEC60 census or modular PPA transfer |
| Same; distinct L12 DAG | 4,12 | 699,392 | 27,975,680 B | Count advantage does not certify quality |

Sources: [confirmed PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) and [MAT16 VSC DAG/transport contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md). For supported balanced power-of-two schedules, C=ceil(M/g)(2N/L−1); L12 uses its own graph. Actual normal/alarm service, checksum widths, movement, buffering and feedback remain part of the selection.

**Selection rule:** retain configurations whose matched final-output quality and return metrics qualify, then compare full compute/traffic/service/storage cost. Increasing M raises group count; increasing N raises segments or tree nodes and can widen sums; changing g changes K, storage and alias geometry. This one g60 census supplies no universal ranking across those changes. Neither a universal integer winner nor a new g,L optimum is selected here.

## 8. Assumptions, unresolved risks, and one next task

| Finding | Evidence class | Limit |
|---|---|---|
| 105,699 versus107,103 wrong-patch patterns | **SOURCE-REPORTED census** | Zero codeword; two bits in different logical symbols; equal pattern weights |
| Accepted integer DATA patch implies identical modular patch | **NEW mathematical result** | Matched K, prime, exact arithmetic, centred lift and signed32 guard |
| Integer checkpoint DATA-SSE no worse with at most two readout bits | **NEW conditional theorem** | Clean codeword, no prior channels; not arbitrary feedback/merge history |
| Three-bit numerical and four-bit exact recovery reversals | **NEW exact analytical witnesses** | Beyond SEC radius; constructed inputs, not rates or actual OPT |
| 37 extra exact-DATA failures in the restricted census | **NEW derived metric** | All DATA observed; matched raw-on-DUE diagnostic policy |
| Max-8 modular area/latency and actual-input ranking | **OPEN** | No equal-interface modular RTL or paired actual-input evidence in the read sources |

Unresolved: workload-dependent XOR signs and fit; pre-existing W/mul/ACC residuals; CHECK-limb correlation and logical support; actual joint weights of extra-acceptance events; tail filtering; final serialization/merge; DUE yield versus raw diagnostics; and equal-boundary modular hardware cost. Healthy preprocessing, MC/control, candidate binding, patching and subsequent movement remain assumptions, not newly expanded protection targets.

**One smallest next task — PROPOSED, not executed:** turn the existing paired census records into a **terminal-DATA loss ledger**, retaining status, raw DATA truth, candidate index/error, fit, patched DATA truth/SSE and return-policy classification. Start with the 1,404 extra-patch cases; keep the higher-weight witnesses in separate control rows, outside that denominator. If the needed per-pattern records are unavailable, mark the loss magnitudes/weights OPEN rather than regenerate a campaign or infer them from counts. This would identify which missing workload weights can change the decoder or g,L decision.

No new enumeration, actual-input run, RTL comparison, queue item, retry/resume or fault-scope expansion is required by this proposal.

## 9. Provenance and analytical checks

Mandatory context, all three core files and CURRENT were fetched from main before selecting additional files. Unchanged previously read context/core/workflow content was reused after blob verification. CURRENT's previous body is byte-identical apart from the new prefixed Roth entry. Only the following CURRENT-direct active/design-source/experiment documents were read; indirect coefficient/RTL links were not followed. The anchors used in the checks came from the directly linked VSC text. No whole-repository scan or unlinked earlier nightly-report reread occurred.

| File | Git blob SHA at the source head |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | d97f871322ce84b0eb138f169c021181174aea17 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md | 093b6a99fff737c072e134eef501744e17022f3c |
| 30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md | bb666325c4cc8be72e131d34211d7238f00f1220 |
| source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| 30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md | bc5bfdd987b91b5685e20e9168c2ae3ecc88bc69 |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| 10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md | eec82d958a24e8657cc14808471ab1b536754822 |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| 30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md | 05fef89c091298175ac866c7dd7698799291578c |

AGENT_WORKFLOW was consulted through RESEARCH_CONTEXT's explicit workflow reference. It was not used to expand the CURRENT-only research-file scope.

Primary literature: Ron M. Roth, *Fault-Tolerant Dot-Product Engines*, IEEE TIT65(4), 2046–2057, 2019, DOI linked in §3. The linked author PDF timed out on direct fetch; the accessible author arXiv v1 (23 August2017) was used for primary-text verification of the relevant construction. Section/figure references are used without transferring version-dependent equation numbers.

Analytical checks: exact primality trial division through sqrt(p); all1,891 logical minors; independent exact integer/field evaluation of the three named witnesses and their range checks; the eleven-anchor subset sum, clean INT8/R/limb construction and gold norm; census denominator/exact-outcome arithmetic; and g,L exposure/payload counts. The reported two-million-pattern census itself was not rerun. No empirical BER, confidence interval, physical rate, native performance or modular PPA was measured in this pass.

Only this report is written directly to main under the heartbeat's explicit publication instruction. RESEARCH_CONTEXT.md, 00_core/, CURRENT, code, results and cancellation state are unchanged.
