# Stress / Falsify — SEC loss after segment merge

- Date: **2026-11-13, Asia/Seoul**. Trigger: 2026-11-12T18:01:35.834Z.
- Read snapshot: main **3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184**.
- Target: [tonight's Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/10_workspace/nightly/2026-11-13_01_explore_integer_modular_sec_quality.md), especially accepted-patch inclusion, the clean two-readout-bit DATA-SSE theorem, and their relevance to final-GEMV quality.
- Result: **The stated checkpoint theorems survive. A new four-bit, two-segment control reverses final quality despite satisfying the two-bit condition at each checkpoint. Matched empirical ranking remains OPEN.**
- SOURCE-BACKED refers to read documents; DERIVED refers to exact mathematics/controls; INFERENCE refers to workload/design implications. No proposal becomes CONFIRMED.
- The heartbeat authorizes this report on main. No context/core/CURRENT, code/config/results, queue or scheduler is changed. No run, replay, actual-input MC, RTL/build/synthesis, live polling or PuM resumption is performed.

## 1. Principal finding

**No inside-premise counterexample was found to either strong Explore theorem:**

1. With the same K, prime, signed interpretation and fit guards, an accepted integer DATA patch is the identical accepted modular patch.
2. For a clean checkpoint codeword with at most two physical readout-bit flips and no other faults, integer DATA SSE is no greater than modular DATA SSE.

The missing implication is composition. **A local SSE ordering does not order the squared norm of the final signed sum of segment residuals.** The control in §4 has two clean segments, exactly two readout-bit flips in each, healthy exact merge, and all final words inside signed32. Integer local SSEs are16 and3; modular local SSEs are17 and3. Yet final SSEs are **11 versus10**, and with the legal gold norm chosen below:

- Integer raw-DUE diagnostic E2 = **1.0363592246%**, failing the1% cut.
- Modular E2 = **0.9881297497%**, passing it.
- Modular has two CORRECTED decisions and no DUE; integer has a DUE in the first segment.

This is a concrete stress of Explore's explicit warning about final residual accounting, not a contradiction of its qualified checkpoint theorem. It refutes a stronger transfer from “integer is locally no worse at every two-bit checkpoint” to “integer is finally no worse.”

Under a DUE-rejection policy, the integer outcome is rejection, not a returned1.036% vector. Modular returns an inexact but1%-acceptable vector in this constructed case. That distinction prevents calling the example an unconditional returned-only accuracy ranking.

The most important surviving risk is **choosing a decoder/g,L from wrong-patch counts without the joint final-residual, return-policy and workload weights**. No matched max-8 integer/modular actual-input or equal-interface PPA result is supplied by these controls.

## 2. Matched contract and sources

**SOURCE-BACKED:** [CURRENT](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/10_workspace/CURRENT.md) links the [Roth/PIMtegrity comparison](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md), which reports a deterministic zero-codeword two-bit census. The [max-8 VSC](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) gives the30anchors and logical ordering. The [1GHz core README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) pins max-8 identity and status/fit semantics.

This pass uses Explore's mathematical adaptation, not a newly built modular circuit:

- DATA60, logical CHECK2, four physical signed32 CHECK limbs.
- H=[K|−I2], exact CHECK reconstruction c=(lo0+256hi0,lo1+256hi1).
- Identical raw fields, real/tail order, clean truth and signed32 patch fit.
- Integer I: exact zero/axis branches, exact DATA direction and integral error.
- Modular M: the same syndrome reduced modulo **p=8,589,934,609=2^33+17**, centred error, same DATA fit guard.
- Otherwise each decoder leaves DATA raw. DUE rejection is a separate system policy.
- Healthy candidate read, MC/control, patch application and subsequent transfer.

The max-8 coefficient SHA256 is **0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa**. The computed H has62 logical columns, with all1,891 pair determinants nonzero, absolute range1…80. The four physical CHECK columns include parallel low/high axes; their64-word representation is not a64-column pair-independent code.

Exact trial division again verified p prime. With D=2^32−1, p=2D+19, so all signed32-to-signed32 DATA error values lift uniquely. CHECK-high errors can be much larger before modular reduction.

The completed [PIM mixed execution](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md) uses independent reset segments, trusted INT64 merge and final signed32 serialization, and explicitly rejects DUE GEMVs for return metrics. Its raw-DUE diagnostic means are separate. Its [README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md) has older CHECK ranges, distinct from the max-8 ranges. That completed campaign is not a paired max-8 I/M measurement.

## 3. Proof audit: what survived

### 3.1 Accepted integer patches

If I accepts index j and error delta, then

\[
S=K_j\delta,\qquad d_j-\delta\in\mathrm{INT32}.
\]

Both raw and patched DATA are signed32, so |delta|≤D<p/2. The equality remains true modulo p; delta is nonzero modulo p. Logical pair independence fixes the same DATA index. Centred lifting returns delta and the same fit guard accepts the same patch.

Thus I's accepted DATA patches form a subset of M's, with identical effects. Integer zero/axis branches cannot become a modular DATA direction. Extra modular DATA actions occur only on integer DUE under this matched definition.

For raw residual r=d−y, an extra M patch at j changes DATA SSE by

\[
\mathrm{SSE}_M-\mathrm{SSE}_I=\delta^2-2\delta r_j.
\]

A patch on previously correct DATA adds delta²; one aligned with existing residual can improve it. Acceptance-set inclusion is not a numerical-loss ordering without the residual/target relationship.

### 3.2 Clean checkpoint with at most two physical bits

The case proof survives:

- One DATA-symbol error, including two bits in that word: both restore it.
- DATA+DATA in different words: an extra M patch cannot target an erroneous word, since the other nonzero DATA error would have to lie in its independent column span.
- DATA+CHECK: the unaffected syndrome component fixes the DATA error; the remaining nonzero CHECK-axis bit cannot vanish modulo odd p.
- CHECK+CHECK: raw DATA is exact; an extra DATA patch damages a previously correct coordinate.
- Both bits in the same logical CHECK: the syndrome remains on that axis, or is zero, so DATA stays unchanged.

Every single CHECK-bit contribution is a nonzero signed power of2 modulo p, including the high-limb factor256. Under these premises every extra M action adds delta² at a previously correct coordinate. No counterexample was found.

The condition is **clean pre-readout state with no other channel**, not merely an observed readout-flip count≤2. Nor does it order DATA after independent segment residuals have been added.

## 4. New four-bit final-quality reversal with two bits per clean segment

### 4.1 Exact columns and legal input

From the directly read max-8 anchors,

\[
K_1=(1,-1),\quad K_{20}=(5,1),\quad
K_{26}=(3,4),\quad K_{13}=(2,-3).
\]

Put this construction in the first full g60 group of an M=N=4096 GEMV with independent L=64 reset segments. All referenced DATA coordinates are real, not padding.

A legal signed-INT8 construction is:

- x0=x1=x2=x3=x64=1, other x=0.
- W row1, columns0…3:80 each.
- W row20, column0:4.
- W row26, column64:1.
- All other W entries0.

Segment A has clean DATA320e1+4e20 and CHECK(340,−316). Its per-input R values are(100,−76) at column0 and(80,−80) at columns1…3; they fit signed8, so CHECK-high weights and clean accumulators are0.

Segment B has clean DATA e26 and CHECK(3,4). All other segments are clean0. The final gold is

\[
y=320e_1+4e_{20}+e_{26},\qquad
\|y\|_2^2=102,417.
\]

No W, multiplier, ACC, MC/control or merge fault is needed in this control. The only faults are four physical readout XOR bits.

### 4.2 Segment A: local integer SSE is smaller

Apply:

1. DATA20 bit2:4→0.
2. CHECK0_hi bit25:0→2^25, adding2^33 to logical CHECK0.

The raw syndrome is

\[
S_A=(-2^{33}-20,-4)=(-p-3,-4).
\]

I has no exact DATA direction and is DUE. Its raw DATA residual is −4e20, SSE16.

Modulo p, \(S_A=(-3,-4)=-K_{26}\). M selects index26, delta=−1, and patches raw0 to1. Its residual is

\[
r_{M,A}=-4e_{20}+e_{26},\qquad \mathrm{SSE}_{M,A}=17.
\]

Thus the clean two-bit theorem holds here:16≤17.

### 4.3 Segment B: both decoders make the same out-of-radius patch

Apply:

3. DATA26 bit0:1→0.
4. DATA20 bit0:0→1.

Now

\[
S_B=K_{20}-K_{26}=(2,-3)=K_{13}.
\]

Both decoders select index13, error1, read the healthy immutable candidate0 and patch it to−1. Their common residual is

\[
r_{I,B}=r_{M,B}=-e_{26}+e_{20}-e_{13},
\qquad \mathrm{SSE}=3.
\]

This is a two-symbol alias beyond SEC's one-symbol certificate. It is CORRECTED, not DUE, and is permitted by both mathematical decoders' stated behavior.

### 4.4 Trusted merge reverses the loss

Add segment residuals before squaring:

\[
r_I=-3e_{20}-e_{26}-e_{13},\qquad
r_M=-3e_{20}-e_{13}.
\]

The extra modular error e26 from A cancels B's −e26. Therefore

\[
\mathrm{SSE}_I=11,\qquad \mathrm{SSE}_M=10,
\]

despite I being locally no worse in both segments. The sums of local SSEs,19 versus20, would give the wrong final ordering.

| Matched observation | Integer I | Modular M |
|---|---:|---:|
|Segment A DATA SSE|16|17|
|Segment B DATA SSE|3|3|
|Sum of local SSEs|19|20|
|Final DATA SSE|11|10|
|Final relative L2|1.0363592246%|0.9881297497%|
|Raw/diagnostic1% cut|Fail|Pass|
|Segment statuses|DUE,CORRECTED|CORRECTED,CORRECTED|
|Exact final DATA|No|No|

The cut comparison is exact integer arithmetic:10·10000≤102417<11·10000. It does not depend on floating-point rounding. Every final output lies in signed32, so serialization does not create this reversal.

Under DUE rejection, I is rejected and M returns an inexact,1%-acceptable DATA vector. Under strict exact-SDC accounting M is still wrong returned; under numerical-quality accounting it passes the cut. Do not collapse those metrics or reinterpret an integer rejection as a returned vector.

An optional final same-decoder recheck is not a general cure. If CHECK limbs are also retained and exactly summed, they are(343,33554432,−312,0), representing(343+2^33,−312). The merged I syndrome is still(−p−3,−4), hence DUE; the merged M syndrome is(−p,0), hence zero modulo p and PASS. This is a conditional calculation, not a claim that the published DATA-only merge implements that extra check.

The clean norm is deliberately constructed to straddle1%. This is an existence witness, not an actual OPT operand, frequency, confidence interval or typical quality advantage.

### 4.5 Sharpness for this composition boundary

Four total readout bits are minimal for a reversal constructed from clean segments each having≤2bits, under matched raw-DUE DATA observation and healthy exact additive merge, without a later wrap/narrowing or other transformation that changes DATA. With≤3total bits, at most one segment has2; all others have≤1 and restore DATA exactly for both. Only that two-bit segment contributes residual, so its local ordering transfers.

The control does not refute Explore's checkpoint theorem. It supplies a precise reason to preserve its final-merge qualification.

## 5. Rechecked higher-weight witnesses and an exact-recovery threshold

**DERIVED:** independent BigInt syndrome, field, lift and guard checks reproduce Explore's existing controls.

| Control | Integer I | Modular M | Verified scope |
|---|---|---|---|
|Zero-codeword DATA(1,1) bit30 plus DATA(2,3) bit0|DUE, raw DATA already wrong|Wrong patch at(1,−7), delta2^30+2|Two-bit harm; zero-reference relative L2 undefined|
|Explore's legal three-bit L4096 input|SSE2^60+1|SSE65, patch at index4 to8|Numerical loss reversal beyond two bits|
|Explore's four-bit DATA/CHECK input|DUE, raw DATA SSE1|Patches3→2, exact DATA|CHECK remains integer-wrong; DATA exactness only|

For the three-bit witness, the selected11anchor-pair a-sum is64. Clean CHECK0=2^33 is represented by lo0/hi2^25. The recomputed syndrome is(10737418241,1073741816), field residue(2147483632,1073741816), delta1073741816. Gold norm²=99079191802150912; E2 values reproduce3.411211461689767 and2.561329494984182e−8.

The same raw state can arise from **one final CHECK-high ACC-update bit flip plus two DATA readout bits**: the last healthy CHECK-high accumulator is2^25, its bit25 flips to0 after the final update, and the two DATA readout bits flip as in Explore. This has only two readout faults but an unclean pre-readout codeword. It does not satisfy the two-bit theorem's other-channel-zero premise. It is a conditional max-8 functional path, not a measured max-7 mixed result or a persistent-lane claim.

### Four bits are also minimal for M-exact/I-inexact at one checkpoint

Patch inclusion implies that M-exact/I-inexact must use an extra modular patch restoring the only erroneous DATA word. With at most3total physical bit flips, at least one DATA flip leaves at most two CHECK-bit contributions. For M to restore the true DATA error, the logical CHECK error vector gamma must satisfy gamma=0 modulo p.

Each CHECK-bit contribution is ±2^u for0≤u≤39. Two such terms cannot sum to a nonzero multiple of p:

- Equal exponents either cancel exactly or sum to a power of2.
- For different exponents, divide by the invertible lower power. If the gap d≤32, \(2^d\pm1<p\).
- For33≤d≤39, \(2^d\pm1\equiv-17\cdot2^{d-33}\pm1\), a nonzero integer of magnitude≤1089.

Therefore gamma=0 modulo p implies gamma=0 as an integer with that CHECK-bit budget. I then sees the true integral DATA direction and also restores it. Contradiction.

Exact enumeration of6,400 signed power-pair combinations agrees. Explore's four-bit example realizes the threshold using three CHECK bits to add p=2^33+16+1, plus one DATA bit. This threshold concerns exact DATA recovery; it does not restore three-bit SSE dominance.

## 6. Census metric audit

**SOURCE-BACKED:** the [comparison](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/3aa93f13ed56121ae3f3ea3ebbb66dc6f2661184/10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md) reports105,699 versus107,103 wrong DATA patches among2,062,336 equal-weight zero-codeword patterns. Its1,404 extra M patches are all integer DUE. This pass did not rerun that two-million-pattern census.

The denominator audit passes:

\[
2,062,336=1,812,480_{\rm DD}+245,760_{\rm DC}+4,096_{\rm CC}.
\]

Full choose(2048,2)=2,096,128 additionally includes31,744 within-word masks and2,048 pairs across limbs of the same logical CHECK. Their exclusion is documented.

Under all60DATA observation and raw-on-DUE, the derived exact counts also pass:

| Metric in restricted census | Integer I | Modular M |
|---|---:|---:|
|Wrong DATA patches|105,699|107,103|
|Exact DATA failures|2,058,945|2,058,982|
|Exact DATA successes|3,391|3,354|

Only **37** of the1,404 extra patches create additional exact-DATA failures; the other1,367 occur where DATA was already wrong. DD cannot be made exact by a one-word patch, and DC cannot restore its sole wrong DATA word while leaving a nonzero CHECK-axis error consistent with that patch. CC has correct raw DATA and a wrong patch creates a DATA failure.

Thus, in the narrow clean zero-codeword IID readout model with probability b:

- The named extra-patch masks contribute1404 b²(1−b)^2046.
- Their **additional exact-DATA-failure** contribution is37 b²(1−b)^2046 under that observation/policy.

Neither is final-GEMV SDC or a1% failure rate. Higher weights, nonzero XOR signs, fit, tail filtering and segment cancellation remain separate. The source's DD patch percentages are not whole-DATA success percentages.

## 7. Reliability corners and failed generalisations

- **CHECK alias:** CHECK-high errors can differ by p while DATA's signed lift remains bounded. Successful field DATA recovery does not imply integer CHECK restoration.
- **No retry signal:** both decoders can produce valid wrong DATA patches outside SEC radius. A CORRECTED/H0 output is not a DUE trigger; no retry is adopted here.
- **Persistent MAC/accumulator faults:** a single physical lane need not mean one logical symbol after reuse. This pass does not import such a fault into the readout-only theorem or assign a rate. The transient last-ACC example above explicitly makes the clean-entry premise fail.
- **Shared paths:** initial W/x/preprocessing, MC/control, candidate identity and post-check movement remain healthy in these matched controls. No arbitrary address/control fault is used as an alleged decoder weakness.
- **FP/threshold:** all proof decisions, syndromes, prime arithmetic, fit and the new1% comparison are exact integers. No NaN/Inf, zero-norm percentage, wrap, narrowing or rounding artifact causes the result.
- **Fit/coefficient matching:** raw and patched DATA must be signed32 with the same guard. Max-7 caches, different K, a different prime or a different output policy invalidate direct use of the inclusion proof.
- **Final observation:** DUE-raw diagnostic loss, returned-only loss, yield, exact SDC and return-and-quality are distinct. A local expected-SSE sum is not final expected SSE without cross-segment terms.

The completed mixed experiment has W, product, ACC and readout channels and rejects DUE for returned metrics. Its root clusters/weighted leaves are not an IID two-bit census or a matched I/M trial. No actual-input ranking is reconstructed from its summaries.

## 8. g,L and cost implications

For the explicit reset-segment max-8 MODEL, g60 gives69groups and calls

\[
C=69\lceil4096/L\rceil.
\]

| L | Calls | Physical readout-bit opportunities at2048/call | Logical payload at256B/call |
|---:|---:|---:|---:|
|64|4,416|9,043,968|1,130,496B|
|512|552|1,130,496|141,312B|
|4096|69|141,312|17,664B|

The new merge control is at L64, not merely L4096. Lower per-check exposure does not supply an end-to-end ordering after summation. The full60-coordinate packet includes active padding in the tail; returned DATA masks still matter.

For the separate PuD DEC g4 baseline, preserve C=2,096,128/1,047,552/699,392 for L4/8/12 and logical40B tuples. DEC t2/r4, hierarchical parent checks and its L12 DAG are not replaced by this SEC t1/r2 reset-segment example.

The matched modular60+4 design is an analysed adaptation, not measured modular RTL. Literal Roth residue-digit storage and small exact signed R storage are different choices. A universal ten-versus-four-lane advantage or an area/frequency ordering does not follow after matching K/interface.

Retain max-8 integer SEC as the implemented reference; no new decoder, prime, coefficient set or g,L winner is selected. Qualification still needs joint final-output quality/return metrics and full compute/movement/service/storage cost at an equal boundary.

**One next task remains Explore's terminal-DATA loss ledger**, starting from existing paired records when directly accessible: raw truth, status, candidate/error, fit, patched truth and final signed merged residual, with real-coordinate and DUE-policy masks. Keep constructed controls outside the census denominator and unknown weights OPEN. This report neither builds that ledger from inaccessible records nor requests a new campaign, RTL comparison, queue entry or resumption.

## 9. Literature, read scope and verification

**REFERENCE:** [Roth's primary arXiv v1](https://arxiv.org/pdf/1708.06892v1), §V/Figs.7–8, uses a prime larger than twice the error-magnitude bound and a Hamming decoder for data-prefix recovery. Its qualified support guarantee does not classify every overload as DUE or establish this adaptation's workload ranking. This pass read that primary text, not the2019 journal PDF. No rate or PPA figure in this report is taken from the paper.

Required RESEARCH_CONTEXT/core/CURRENT/Explore were fetched at the pinned main snapshot. Context, all three core files and workflow matched previously fully read bytes. CURRENT's337-character new prefix was read; the63,471-character suffix matched the preceding complete read. Core metadata listed only the three files below.

Only CURRENT-direct additional bodies were used. No indirect coefficient JSON/RTL, source tree, raw/CSV, evidence receipts, other nightly report, server or live process was read. The max-8 anchors were extracted from the directly linked VSC text.

| Input | Git blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|d97f871322ce84b0eb138f169c021181174aea17|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|10_workspace/nightly/2026-11-13_01_explore_integer_modular_sec_quality.md|ecfe48feba90181a536a1871f427faca3167e99e|
|10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md|093b6a99fff737c072e134eef501744e17022f3c|
|30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md|bb666325c4cc8be72e131d34211d7238f00f1220|
|source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md|b76f78f90971f147cf85c2fc1c5e0b927a9333c0|
|30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md|05fef89c091298175ac866c7dd7698799291578c|
|30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md|c297ac247aec78840880de862187cec17346ba76|
|30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md|b31dfa8aa60b68780d844238c91e789adb21aa08|
|10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md|eec82d958a24e8657cc14808471ab1b536754822|

New verification used BigInt syndrome/field/fit calculations, prime trial division, all1,891 logical minors, all candidate columns for the named witnesses,6,400 signed CHECK-power-pair cases, legal INT8/limb construction and exact final residuals. Census counts were audited arithmetically, not regenerated. These are deterministic controls, not new Monte Carlo observations, physical-site frequency measurements or native/modular-PPA results. Only this report is written.
