# PIEC Explore — r=3 faultable checks, precision and safe decoder policies

- Date: **2026-10-24 (Asia/Seoul)**; trigger: 2026-10-23 15:58:02 UTC.
- Repository: **SeomgimJeong/PIMABFT_GPT, main**. Read head: `bd25127a4272fbb7f4bd8ea50afd5721194e4600`.
- Status: **EXPLORE / conditional mathematical analysis and PROPOSED comparisons**. No design is promoted to CONFIRMED.
- Single primary question: **Which coefficient, representation and complete-lane-ownership conditions let three faultable checks provide SECDED before trusted lane diagnosis, then one-erasure correction with rejection of two additional unknown-symbol errors?**

## 1. Finding and why this question comes first

The October23 D23/D24 decisions replace r=2 as the current study baseline. They select three logical checksum rows per group, PIM symbol SECDED before independent diagnosis, and **e=1, t=0, u=2** afterward. The latest [precision/objective note](../active/2026-10-23_checksum_precision_partial_verification.md), [CURRENT](../CURRENT.md) and core questions make physical footprint and actual coefficient/precision safety the first gates.

**Deduction:** three equations alone do not establish either policy. A usable profile needs all three contracts:

1. **Code:** every three columns of the *augmented* matrix H=[C|-I3] are independent, including check-output columns.
2. **Representation:** stored R, execution, syndrome and decoder operations implement the claimed arithmetic without unaccounted overflow, quantization or rounding.
3. **Ownership:** one permanent physical lane reaches at most one complete data/check symbol in each group. A trusted diagnosis must identify that group's actual erasure coordinate.

This pass develops those contracts together. It finds a concrete danger in an attractive width reduction: replacing positive locators with symmetric centered locators in (1,t,t²) preserves data-only Vandermonde rank but can destroy SECDED when checks can fail. A modified integer comparison, **(1,t,2t²+t+1), distinct nonzero integer t**, avoids that degeneracy. At G29 it needs exact signed W8-derived R widths **13/16/21**, versus **13/17/22** for positive moment weights. It remains a proposed comparison, with no claim of optimality or FP safety.

The reduced widths can matter at packing boundaries. They do not make G29 or G32 fit three exact 13–17-bit rows, supply independent diagnosis, or fix shared-lane execution. Those remain explicit limits.

## 2. Source-backed baseline and literature boundary

**Repository facts, not new adoption:**

- [RESEARCH_CONTEXT v0.12](../../RESEARCH_CONTEXT.md), D20–D24: one permanent physical MAC lane among all participating PUs, held fixed across the full GEMV and data/check reuse; whole-PU failure is excluded from the immediate primary target.
- D23/D24: r=3 per group; compare stored R widths 13,14,15,16,17 and wider, including mixed row widths. Physical checker count, accumulator width and FP format are separate choices.
- The [LP6/HBM source explanation](../active/2026-10-23_lane_reuse_explained_and_sources.md) records LP6's four-row partial-dot example and IR/OR reuse, and the fixed HBM implementation's sixteen partial sums per output. Its 30+2/32+2 and local/pair 32+8 tables are historical r=2 or other-policy comparisons. They are not r=3 measurements.
- [PuM handoff](../active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [intermediate checks](../active/2026-10-22_multistage_abft_checksum_reuse.md): complete numerical boundaries may support matched partial expectations from the same R. Arbitrary Boolean primitives do not automatically preserve a linear GEMV invariant.
- Initial W/R raw single-cell cases and separate MAC cases remain separate. Shared x must be healthy or separately protected; metadata, ordinary control and verifier correctness are declared boundaries. Output correction does not repair W/R.
- Initial FP8 direction, checksum correction/retry and **one preselected static metadata T** remain. No runtime mean/variance threshold or mandatory second tolerance is introduced. Empirical FP/T/quality calibration remains user-DEFERRED.

**External source-backed facts:** Tonchev's Theorem2.12 relates distance to parity-check-column independence; Theorem2.16 gives the Singleton bound. They support the exact rank framework, not this report's native mapping or FP implementation. [Tonchev, PDF p.17](https://pages.mtu.edu/~tonchev/Coding-Theory-Tohoku-June-09).

Fedorenko §2 distinguishes known erasure locations from unknown errors and states 2t+e<d for their joint correction. That correction bound alone does not specify safe rejection outside the correction radius. The acceptance policies below are explicit PIEC deductions. [Fedorenko, 2008 workshop text / arXiv v1 April2009, PDF p.2](https://arxiv.org/pdf/0904.2861).

Plank's systematic Cauchy erasure construction and coefficient optimization operate over GF(2^w); its cost metric uses binary expansions and XORs. This is a useful comparison, but low XOR count does not establish narrow signed numerical R or native MAC execution. [Plank, Technical Report CS-05-569, §§2–5, December2005](https://library.eecs.utk.edu/storage/files/ut-cs-05-569.pdf).

All constructions, ranges, examples, mapping counts and proposals below are this pass's analysis unless explicitly identified otherwise. No novelty claim is made.

## 3. Exact code: check outputs must participate in the rank proof

For one G×K group, use exact rational/integer arithmetic as a correctness reference:

$$
y=Wx,\qquad R=CW,\qquad z=Rx=Cy,\qquad
s=C\widehat y-\widehat z=H e,\quad H=[C\mid-I_3].
$$

The augmented vector is (y,z0,z1,z2). Each coordinate is one numerical symbol, not a bit or physical lane. The minus sign on checksum columns follows the repository convention.

Because H has three rows and the three identity columns, **every augmented triple independent** gives distance four. For systematic H, this is equivalent to requiring every square minor of C of orders 1,2,3 to be nonzero:

| Triple composition | Required property of C |
| --- | --- |
| Three checks | Identity block already independent |
| One data + two checks | Every entry of each data column nonzero |
| Two data + one check | Every corresponding 2×2 minor nonzero |
| Three data | Every 3×3 minor nonzero |

Checking only rank(C)=3, or only three-data Vandermonde determinants, misses two of these obligations.

### 3.1 Positive moment reference

Let h_i=(1,i,i²)^T for i=1,…,G. Over characteristic zero, the entries are nonzero. For i<j the three two-row minors are

$$
j-i,\qquad (j-i)(i+j),\qquad ij(j-i).
$$

Three-data determinants are the nonzero Vandermonde product. Hence the *augmented* H is full-spark, including faulty checksum symbols. This proves an exact reference; it selects neither a native format nor physical mapping.

### 3.2 Unsafe shortcut: naive centering

Take C_i=(1,t_i,t_i²) with t=-2,-1,1,2. Data triples remain independent. But h_{+1}-h_{-1}=(0,2,0), proportional to the weighted-check column -e1. Two data errors, -1 at t=-1 and +1 at t=+1, therefore have syndrome (0,2,0). A one-symbol decoder can interpret this as error -2 in checksum z1, add2 to that check, and accept the still-wrong data with zero syndrome.

The same pair also defeats postdiagnosis DED2 if f=z1 is the erasure: the projected residual is zero and an erasure-only fill absorbs the data errors.

**Classification:** this is an exact augmented-code counterexample to two-error rejection, not a measured two-lane failure rate or adoption of additional primary faults. Including t=0 is also unsafe: the zero entries create dependent data-plus-two-check triples.

An invertible row operation on the *whole* old H preserves its code but changes its check columns to -A. Re-encoding narrower new checks with C'=AC and restoring a systematic -I block changes the physical check coordinates and can change Hamming distance. Thus centering is not a free decoder-only rewrite of the old storage or fault model.

## 4. The two decoder policies must have different acceptance rules

### 4.1 Before diagnosis: radius-one correction with all three equations

For nonzero syndrome, find a unique augmented coordinate j and nonzero amplitude δ such that s=h_j δ. Correct only that coordinate and require all three equations to hold. Otherwise reject. For s=0, accept unchanged only within the stated supported envelope. Checks are candidate locations too.

For any two nonzero errors, a successful false single-coordinate correction would give a nonzero kernel vector supported on at most three columns. Full-spark forbids this. One error is uniquely correctable; two are rejected.

This proof does not justify diagnosing a permanent physical lane from an unqualified SEC guess. Logical correction under a model and independent evidence of permanent hardware failure are separate.

### 4.2 Why a single permanent lane can still cause miscorrection

For positive locators1,2,3,4, let K1, x=1 and true data y=(1,-3,3,0). The healthy checks are (1,4,16). If a single permanent zero-output lane is reused for the first three outputs *inside the same group*, the received data are all zero:

$$
e_y=(-1,3,-3,0),\qquad s=(-1,-4,-16)=-h_4.
$$

A radius-one decoder adds1 to healthy output4, producing (0,0,0,1), which has exactly the original three checks. Rechecking the same equations passes.

**Classification:** one fixed zero-output MAC-lane proxy, with three complete output visits in one group, is in the current MAC analysis class; physical gate realization/frequency is not established. The counterexample violates q_g≤1, not the code proof. It explains why grouping/ownership must precede a permanent-lane correction claim. Raw detection of three errors and correction-enabled safe rejection of three errors are different properties.

### 4.3 After diagnosis: pure erasure fill, not projected SEC

Let f be the independently trusted erased coordinate. Choose a rank-two L_f whose kernel is span(h_f). Compute

$$
v_f=L_f s.
$$

**Accept/fill f only when v_f=0**, solving s=h_f δ, subtracting δ at f, and checking all three equations. If v_f≠0, reject; do not correct another unknown location.

For data f with h_f=(1,t_f,q_f)^T, one explicit projection is

$$
v_f=(s_1-t_f s_0,\ s_2-q_f s_0)^T,\qquad \delta=s_0.
$$

For checksum f=z_a, retain the other two syndrome components; δ=-s_a. The reconstructed checksum is equivalently (C\widehat y)_a, with other coordinates unchanged.

If one or two additional nonzero errors occur outside f, zero projection would imply a linear dependence among at most h_f plus two other columns. Full-spark rules this out. Thus the policy corrects the erasure alone and rejects up to two additional unknown-symbol errors. An additional error merging into f is still one erased coordinate.

**Policy trap:** after erasing z2 in the positive code, extra errors +1 at data1 and data3 produce projected syndrome (2,4). A projected two-check SEC decoder falsely subtracts2 at data2, leaving data errors (1,-2,1). Filling z2 with an additional +2 then restores all three equations. The wrong augmented error vector has support four. Therefore **e1+t1 correction** must not inherit the **e1+t0+DED2 rejection** promise.

A stale f does not automatically cause silent corruption: the pure-erasure rule still rejects at most two actual errors outside that f. It can cause rejection/loss of progress. Safety fails if the outside-f support budget is exceeded, the wrong mapping is trusted without that budget, or nonzero projection is ignored.


## 5. PROPOSED comparison: a centered code that includes the check faults

Use distinct nonzero integer locators, with

$$
h(t)=(1,t,q(t))^T,\qquad q(t)=2t^2+t+1.
$$

For even G=2m choose t=-m,…,-1,1,…,m. For odd G=2m+1 add t=-(m+1). This extra negative locator slightly lowers the quadratic sum versus the positive alternative. The profile must retain an unambiguous locator-to-output mapping.

**Exact proof:** q(t)>0; t≠0; all entries are nonzero. For two locators t≠u the two-row determinants are

$$
u-t,\qquad
(u-t)[2(t+u)+1],\qquad
(u-t)(2tu-1).
$$

The bracketed integer factors cannot vanish. Three-data determinants are twice the Vandermonde determinant. Therefore every required minor, including those needed for one/two faulty checks, is nonzero. The two exact decoder proofs in §4 apply.

This is a **new comparison proposal**, not a selected code, a global minimum-width construction, or a claim of new coding theory. Other integer, rational or field constructions may do better under their own arithmetic/cost constraints. This proposal specifically provides an auditable way to compare narrowing against check-fault safety.

### 5.1 Exact stored-R ranges

For full signed W8, w∈[-128,127], define S+ as the sum of positive coefficients in one row and S- as the sum of absolute negative coefficients. Then each independent R coefficient has attainable extrema

$$
R_{\min}=-128S_+-127S_-,\qquad
R_{\max}=127S_++128S_-.
$$

Choose the least signed b satisfying -2^(b-1)≤R_min and R_max≤2^(b-1)-1. R=CW sums over **G**, not K; K changes the number of coefficients and runtime accumulation, not an individual coefficient's range.

The following are full-W8-domain exact integer widths, with no tensor-specific range reduction, rounding or modular reduction:

| G | Proposed row L1 sums | Positive (1,i,i²) widths | Proposed (1,t,q(t)) widths |
| ---: | --- | --- | --- |
| 4 | 4/6/24 | 10/12/13 | 10/11/13 |
| 8 | 8/20/128 | 11/14/16 | 11/13/15 |
| 16 | 16/72/832 | 12/16/19 | 12/15/18 |
| 29 | 29/225/4524 | 13/17/22 | 13/16/21 |
| 30 | 30/240/4990 | 13/17/22 | 13/16/21 |
| 32 | 32/272/6016 | 13/18/22 | 13/17/21 |
| 64 | 64/1056/45824 | 14/20/25 | 14/19/24 |
| 128 | 128/4160/357888 | 15/22/28 | 15/21/27 |
| 256 | 256/16512/2829312 | 16/24/31 | 16/23/30 |

G30 is included as the source note's 13/17/22-bit anchor, not as the proposed r=3-on32 mapping. G29 has t=-15,…,-1,1,…,14. Its second-row range is [-28680,28695] and third-row range [-579072,574548], giving 16 and21 bits. G32 has second row [-34680,34680] and third row [-770048,764032], giving17 and21 bits.

### 5.2 What the selected 13–17-bit search can and cannot mean

If all three rows use the *same* signed width, the largest G fitting exactly within each of these two constructions is:

| Common R width | Positive moment maximum G | Proposed maximum G |
| ---: | ---: | ---: |
| 13 | 4 | 4 |
| 14 | 5 | 6 |
| 15 | 6 | 8 |
| 16 | 8 | 10 |
| 17 | 11 | 13 |

These maxima were checked for G1…256 and use the specified locator sets. **They are not universal impossibility bounds for every r=3 code.** In particular, they do not prohibit an actual tensor from having much smaller R than the full W8 worst case. They show why “13–17 bits” needs a named C, G, tensor/range and representation.

At G29/G32, at least the third row of both constructions needs wider storage for this exact reference. To force it into17 bits requires a different construction, a restricted actual-value range, scaling/quantization, or modular semantics. Each changes the proof obligations; simply truncating stored coefficients invalidates z=Cy.

Row scaling can preserve exact rank, but fractional coefficients move cost into exact fractional representation, scaling and decoder arithmetic. FP exponent/mantissa allocation is not the same as signed integer range.

### 5.3 Storage packing can reverse a scalar-row ranking

For M=K=4096, W8 occupies16MiB. The examples below use a common full-group profile even for the G29 tail, with no tail compression, padding, metadata, replication or reference protection charged. They are capacity arithmetic, not a hardware budget or measured performance.

| Mapping / code | Groups / total R rows | Row bits | Ideal packed R / W | Byte-per-coefficient packed R / W | Only 16/32-bit coefficient words: R / W |
| --- | --- | --- | ---: | ---: | ---: |
| 29+3, positive | 142 /426 | 13/17/22 | 22.5342% | 27.7344% | 34.6680% |
| 29+3, proposed | 142 /426 | 13/16/21 | 21.6675% | 24.2676% | 27.7344% |
| 32+3, positive | 128 /384 | 13/18/22 | 20.7031% | 25.0000% | 31.2500% |
| 32+3, proposed | 128 /384 | 13/17/21 | 19.9219% | 25.0000% | 31.2500% |

For example, G29 positive uses2+3+3=8 bytes per K-column under independent whole-byte packing; the proposal uses2+2+3=7. Under a hypothetical 16/32-bit-word interface, these become10 and8 bytes. G32 uses10 bytes for either code in that interface. Thus fewer R rows do not by themselves determine physical storage: the G29 proposal can use less than G32 under those packing assumptions, despite its larger row count.

Ideal packed R is3.60546875/3.466796875MiB for G29 positive/proposed and3.3125/3.1875MiB for G32. No supplied native LP6/PuM interface has been shown to implement these packing choices. Wider coefficient access can require extra passes, operands and reconstruction. Smaller logical bits need not save a command, bit-plane or allocated word.

## 6. Numerical and finite-width boundaries

### 6.1 R storage width does not bound accumulators or verification

For |x_k|≤X and an actual R row bounded by B_R,

$$
|z_a|\le K X B_{R,a}.
$$

For G32 proposed code, signed W8/x8 and K4096, conservative healthy accumulation magnitudes are 2147483648,18182307840,403726925824. Signed widths **33/36/40** suffice for those symmetric magnitude envelopes; they are not native MAC specifications. Even the first exact check can exceed signed32 on the healthy W=-128, x=-128 extreme. Healthy data range is [-66584576,67108864].

Received faulty-word bounds must be treated separately. If |y_hat_i|≤B_y and |z_hat_a|≤B_za, then

$$
|s_a|\le\sum_i |C_{ai}|B_y+B_{za}.
$$

Post-erasure projections need at least the ranges B_s1+|t_f|B_s0 and B_s2+|q_f|B_s0. Candidate tests using products/squares need their own wider intermediates. Fault-free accumulation bounds do not establish these faulted verification bounds. Unbounded arbitrary numerical errors cannot be promised exact recovery by finite registers without a declared value envelope.

A generic column-direction test is easier to audit than a numerical division heuristic. For the proposed data code, s0≠0 implies t=s1/s0, and the third equation is equivalent to

$$
s_0s_2=2s_1^2+s_0s_1+s_0^2,
$$

with exact locator membership and all equations checked. This identity is optional decoder algebra; it is not an approved finite-width implementation.

### 6.2 Quantized R changes the clean residual

If the stored reference is R_tilde=CW+ΔR, then even fault-free exact runtime arithmetic gives

$$
s_{\mathrm{clean}}=-\Delta R\,x,\qquad
|s_{\mathrm{clean},a}|\le\sum_k|\Delta R_{ak}|\,|x_k|.
$$

A uniform coefficient error bound ε_a gives KXε_a before execution/verification rounding is added. If this offset is silently treated as a physical single-symbol fault, the exact decoder's zero-clean-codeword premise is absent.

FP or scaled fixed-point checks require a declared numerical function, reduction order, saturation/quantization points and residual normalization. Narrowing can change cancellation and normal residuals; no improved conditioning or numerical reliability follows from a smaller integer L1 range alone.

With one configured acceptance criterion T, let D be a predetermined normalization and η the normalized clean numerical disturbance. For a two-error pattern e to be rejected by a radius-one acceptance search, a sufficient *obligation to verify later* is

$$
\inf_{a:\,|\operatorname{supp}(a)|\le1}
\|D H(e-a)\|_\infty>T+\|\eta\|_\infty.
$$

For the postdiagnosis policy the corresponding condition uses the normalized projection of H e outside f. Exact rank only says the relevant residual is nonzero; it gives no uniform positive margin for arbitrarily small real errors. These expressions introduce no second runtime tolerance and choose no T. They explain precisely what the **deferred** FP/T/quality work must establish for a specified fault/value set.

### 6.3 Modular storage is a different recovery contract

The positive moment construction is full-spark over a prime field if p>2G; its listed determinant factors then remain nonzero. The centered proof must be rechecked modulo the actual p: with p7 and t1,2, the minor (2-1)[2(1+2)+1] vanishes.

Small field symbols can bound stored residues, but recovering δ mod p is not recovering an arbitrary original numerical δ. A change by p can be invisible. For erasure recovery, a residue identifies a unique intended value in a known interval only when that interval contains at most one representative, for example width less than p. At K4096 the full signed-W8/x8 healthy data interval already spans over133million integer values, far larger than p65521. Additional range information or observations would be necessary.

GF(2^w) Cauchy multiplication/XOR is also not ordinary integer or FP multiplication. Its MDS property is useful as a comparator, not a drop-in narrow native-MAC proof.


## 7. Architecture: the codeword lifetime is the ownership unit

Let P_g(j) be the set of faultable physical MAC lanes used anywhere in group g to produce augmented coordinate j: products, resets/accumulation, every wide limb, partial sum, conversion/reconstruction and return path. Trusted verifier functions are outside this fault set only as an explicit assumption.

For every possible faulty lane l, define its complete footprint

$$
F_{g,l}=\{j:l\in P_g(j)\},\qquad
q_{g,l}=|F_{g,l}|.
$$

To obtain the current one-symbol correction objective for arbitrary within-lane numerical corruption, require **q_{g,l}≤1** before diagnosis. Equivalently, the complete producer sets for different coordinates must be disjoint with respect to the single-lane fault domain. Reusing a lane across different groups is allowed; its defect remains fixed over all groups. Reusing it for data and a check *within one group*, even at different times, is not isolation.

The same lane can perform many K updates or all limbs of one coordinate without increasing that coordinate count. This may widen its error amplitude. K-spatial partitioning, a shared reconstruction, or a change in output ownership requires a new footprint trace. Healthy-check assumptions must not silently exclude a checker lane that is in the chosen fault domain.

### 7.1 Recalculate r=3 options

Assume N16/P8 with32 initially available complete output owners, M4096, direct output ownership and no additional shared faultable paths. These are conditional layouts, not demonstrated native configurations:

| Option | Data G / checks per group | Groups / total R rows | Complete-owner assessment |
| --- | --- | --- | --- |
| Reserve29+3 from32 | 29/3 | 142/426;141 full groups plus7 data | Feasible count if32 complete producer sets are disjoint |
| Add3 physical check owners | 32/3 | 128/384 | Requires35 distinct complete owners |
| Time-share32 data +3 checks on original32 | 32/3 | 128/384 | Cannot meet q≤1 under the same32 faultable owners |
| External32-data +8-checker pool, use3 checks | 32/3 | 128/384 | Possible count with distinct added paths; five checkers unused for this group |

At least G+3 distinct nonempty faultable owner sets are needed for this direct systematic one-symbol contract; spreading one check across several lanes may require still more disjoint resources. This is an ownership condition, not a lower bound for every possible diagnostic or restricted-fault architecture.

Time-sharing can assign checks to three different data owners, limiting these owners to two coordinates each. Exact r3 then supports rejection of that two-symbol pattern but not the desired correction/e1 policy. Assigning all checks to one reused data owner permits four-symbol support. It is incorrect to count only the currently executing coordinate and forget earlier retained data.

Eight external checkers can hold two checker triads, but32 data owners still supply only one complete G32 data phase at a time. Pipeline overlap may help when checks are slower; it needs retained group/input identities and actual service times. Eight checkers carved out of the original32 would leave only24 data owners and represent a different configuration.

Without limb expansion, useful numerical dot-product terms are **4522K** for G29 and **4480K** for G32, counting M data and all3J check rows. These exclude Cy aggregation, setup, padding and recovery. If check row a requires ell_g,a actual native passes/planes,

$$
\mathrm{native\ numerical\ work}
=K\left[M+\sum_g\sum_{a=0}^2\ell_{g,a}\right].
$$

The pass counts depend on real arithmetic, not just a logical coefficient-width ratio. Charge source packing/unpacking, R/x delivery, widened accumulators, reconstruction, OR/capture readout, cross-PU weighted aggregation, commands/barriers, protected state and final publication. Hardware additions of3/32 or8/32 are lane-count ratios, not chip-area or throughput results.

### 7.2 Independent diagnosis is still OPEN

The proposed postdiagnosis profile should be eligible only with a qualified certificate containing:

- Physical lane ID and the fault catalogue/state domain for which its diagnosis is supported.
- Current source/configuration, arithmetic profile and mapping epoch.
- Derived erased coordinate f_g for each affected group, including a check-coordinate case or no visit in that group.
- Validity/invalidation rules and protection of the diagnosis record.
- Evidence independent of an unqualified SEC guess: for example a specified known-answer diagnostic or an isolated trusted-reference/remapped comparison, with its coverage and costs.

These are **PROPOSED record requirements**, not implemented metadata or a selected diagnosis protocol. A corrected logical result does not establish that the hardware fault is permanent. A fault can be dormant on diagnostic operands. More precisely, any non-exhaustive test set over the full operand/accumulator/history domain admits a fixed faulty function equal to the healthy function on tested states and different on an untested state. A truly exhaustive finite-domain test is outside this argument. A catalogue and justified diagnostic coverage are therefore needed.

A known physical lane that reaches two coordinates in one group creates two erasures, not e=1. With r3, erasing those two leaves only one general rejection equation: it cannot retain the requested e1+DED2 policy.

### 7.3 Persistent-fault recovery and storage repair

A rejected result must not be published. Replay must restore the matched input/prefix/accumulator state and avoid double accumulation. Repeating the same mapping on a permanent bad lane is not a recovery guarantee.

If a32-owner29+3 tile excludes one bad owner, only31 healthy owners remain. Full healthy remapping with three checks then needs G≤28, an added spare, or a different qualified recovery path; alternatively retain the erasure policy and its rejection behavior. None is selected here.

Output/check-result correction supplies no authority to rewrite W/R and does not repair a persistent stored cell. The repository's separate storage-repair/readback/recurrence boundary remains. Diagnosis work, protected ID storage, fallback copies, checkpoint restoration, remapping, bounded retry and terminal DUE all belong in total cost.

## 8. PuM application of the same reliability question

The current PuM objective is corrected-event coverage for defined operation/migration faults. The exact coefficient contract can be reused at a **completed linear numerical boundary**, but its physical producer sets are column/bit-plane/copy/carry paths, not automatically LP6 output MAC lanes.

**PROPOSED small analytical tile:** G8, K2, signed W8/x8, proposed locators -4,…,-1,1,…,4, R widths11/13/15. Provide eight complete data paths and three disjoint complete check paths. At prefix S={0} and final S={0,1}, the same pre-encoded R supplies q_S=R[:,S]x_S and data partial a_S=W[:,S]x_S. Require C a_S=q_S, matched capture/scale and independent expectation provenance. This is a numerical tile specification, not a native SIMDRAM/Ambit command implementation.

| Operation/site classification | Complete augmented support to establish | Eligible result under the exact contract |
| --- | --- | --- |
| Defined local arithmetic/carry fault confined to one complete word path | q_g≤1, including all later partial/copy steps | SEC at that completed numerical boundary |
| Two affected complete paths in one group | q_g=2 | Reject under SECDED; not correction |
| One initiating site fans into three or more outputs/checks | q_g≥3 | No general SECDED safety claim; regroup, isolate or add qualified observations |
| Destination migration damages one checked result | One destination coordinate, with final check after that transfer | SEC may apply; a check before the transfer does not cover it |
| Shared x corruption, or coherent data/reference change Δz=CΔy | Possibly s=0 even for wrong results | Outside the healthy-input/reference boundary; do not count as corrected |
| W/R raw stored-bit damage | Numerical footprint plus persistent storage state | Numerical correction and actual storage repair must be reported separately |

Operation/migration rows are candidates to qualify before injection, not a blanket fault-catalogue expansion. No arbitrary selector/control fault or physical independence from mere column adjacency is assumed.

All groups affected by an event must complete supported recovery for the **event** to count as safely corrected. A possible deterministic coverage statistic after defining a finite site catalogue E is

$$
C_{\rm event}
=\frac{|\{e\in E:\text{every affected group is correctly recovered and publication is correct}\}|}{|E|}.
$$

Report strata and denominators; no physical probability distribution is supplied here. A large fraction of individually corrected groups can coexist with a failed event if one other group is rejected or wrongly accepted.

Smaller G raises3ceil(M/G) R rows and may improve support containment only if grouping changes the actual fanout/observation graph. A row-buffer fault coherently spanning all group columns is not cured by renaming groups. More K checkpoints reduce an eligible replay span but do not create extra independent equations within a numerical group. Charge source-preserving copies for destructive operations, scratch/constants/carry initialization, R bit planes, partial readout/transport, matching expectations, retained checkpoints and rollback. No primitive-level linearity, native cost or universal migration guarantee follows from this tile.

## 9. Assumptions, unresolved risks and next discriminating work

| Assumption or open item | Why it matters / disposition |
| --- | --- |
| Exact characteristic-zero arithmetic and declared bounded registers | Proven code properties hold here; native FP, saturation and overflow need their own evidence |
| Pristine version-matched W→R encoding | Re-encoding a corrupted source can absorb an error; narrower code requires newly encoded matching R |
| Healthy/separately protected x and trusted verifier/metadata/control boundary | Coherent common-path errors can evade every numerical equation |
| Distinct complete owner sets within each group | Must include all limbs, merges and retained-result visits; physical lane count alone is insufficient |
| Qualified first diagnosis and current mapping | Native source of authority and persistence/validity handling remain OPEN |
| Two extra unknowns after an erasure | User-selected rejection goal, not approval of simultaneous cell+MAC campaigns |
| Coefficient proposal | Full-spark and ranges are established for the exact reference; no optimality, measured benefit or adoption |
| One static T / initial FP8 | Preserved; actual separation margins, numerical correction and quality remain DEFERRED |
| PuM operation/migration catalogue | Proposed local paths need source-backed physical qualification and full event traces |
| Actual reusable redundancy/packing and hardware | No accessible OD-ECC capacity, native wider MAC, area/power/latency result is established |

**Highest information next work, all PROPOSED and unexecuted:**

1. Produce a native-feasibility trace for29+3 versus32+3, with the proposed13/16/21 and13/17/21 profiles and positive-code comparators. A useful rejection gate is any physical lane appearing in two augmented producer sets within a group. Record exact bank/OR/command/limb/return ownership and real packing before choosing G.
2. Specify one independent permanent-lane diagnosis path and its coverage catalogue; review both data-lane and check-lane erasures using the pure-erasure acceptance rule. Include dormant/zero-error cases, stale f, support overflow and bounded fallback. Do not substitute projected SEC for the requested DED policy.
3. For PuM, map the G8/K2 reference tile to a concrete operation/copy/reduction sequence and enumerate group/event supports. Only then compare checkpoint intervals and corrected-event coverage against full storage/bit-serial/migration/rollback cost.

These are reviewable research gates, not new experiment IDs, execution approval or queue changes. They do not restart the deferred numerical calibration. The immediate contribution of this Explore pass is the augmented-check counterexample, safe exact comparison code and explicit precision/ownership/decoder contracts.


## 10. Work actually performed and evidence limits

This pass read the required context, all three files listed under00_core/, and CURRENT first, then the explicitly CURRENT-linked notes/campaign README listed below. The root/core requirements and the selected linked inputs were read in full. No whole-repository tree, meeting directory, historical nightly collection, queue body, binary reference collection or unlinked campaign artifact was rescanned. The repository notes' hardware-source descriptions were used as attributed records; the attached LP6 PDF and external HBM simulator were not newly executed or independently re-audited here.

The [completed campaign README](../../30_experiments/2026-10-11_single_cell_mac_recovery/README.md) reports244480 cell primary policy records, zero wrong publication/misrepair and5376 recurrence DUEs; MAC Stage0/K32 reports10710 initial executions and19725 paired outcomes, with zero wrong publication/DUE/storage writes for six supported candidates. Those are existing exact-integer software evidence, **not new r=3-code results, independent physical-rate samples or native FP8/PuM validation**. Linked run analyses/manifests were not reread or rehashed in this pass, and no campaign was rerun.

**New lightweight arithmetic only, executed in memory:**

- Enumerated every augmented three-column determinant for both coefficient families at G={4,8,16,29,30,32,64,128,256}: **6588778 triples, zero singular triples**. Each family has2862209 triples at G256.
- Independently evaluated exact signed endpoint ranges and widths; checked the common-width maxima for G1…256. Checked all three displayed syndrome counterexamples and the mapping/storage arithmetic.
- Integer-valued JavaScript operations were exact for these bounded inputs; determinant terms remain below the exact-integer limit. These finite checks corroborate the symbolic proof and arithmetic tables. They are not a fault-injection campaign, statistical failure study, FP simulation, runtime/area measurement or proof of native ownership.

Reproduction outline for the rank/range check (no repository program needs to be run):

```javascript
const Gs = [4,8,16,29,30,32,64,128,256];
const det = (a,b,c) =>
  a[0]*(b[1]*c[2]-b[2]*c[1])
 -b[0]*(a[1]*c[2]-a[2]*c[1])
 +c[0]*(a[1]*b[2]-a[2]*b[1]);
const T = G => {
  const t = [];
  for (let k=1; k<=Math.floor(G/2); k++) t.push(-k,k);
  if (G%2) t.push(-Math.ceil(G/2));
  return t.sort((a,b)=>a-b);
};
let tested = 0;
for (const G of Gs) {
  for (const data of [
    Array.from({length:G}, (_,j)=>[1,j+1,(j+1)**2]),
    T(G).map(t=>[1,t,2*t*t+t+1])
  ]) {
    const H = data.concat([[-1,0,0],[0,-1,0],[0,0,-1]]);
    for (let i=0;i<H.length;i++)
      for (let j=i+1;j<H.length;j++)
        for (let k=j+1;k<H.length;k++) {
          const d=det(H[i],H[j],H[k]);
          if (!Number.isSafeInteger(d) || d===0) throw Error("rank");
          tested++;
        }
    // Per row: accumulate min(c*(-128),c*127) and max(...).
    // Select least b with -2**(b-1) <= lo and hi < 2**(b-1).
  }
}
if (tested !== 6588778) throw Error("count");
```

No server/GPU/native job, threshold/quality calibration, experiment source change, queue-status update or scheduler change occurred. Publication is limited to this new Explore report on main. All proposed profiles, mappings, diagnosis and follow-up work remain PROPOSED/OPEN.

## 11. Main-source ledger

Read head remained unchanged during drafting. The file identities below record the actual scoped inputs; source links are pinned to that main head. All three00_core files were read, including the currently empty claims/evidence table.

| Repository source | Git blob SHA |
| --- | --- |
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/RESEARCH_CONTEXT.md) | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/00_core/OPEN_QUESTIONS.md) | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/00_core/ROADMAP.md) | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/CURRENT.md) | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| [10_workspace/active/2026-10-23_checksum_precision_partial_verification.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-23_checksum_precision_partial_verification.md) | `318347cb790f743335648d810088f3efedc1b269` |
| [10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md) | `05e8e5e03f96612c19ab3a92fabfae8ca047f336` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-22_single_lane_gemv_reuse.md) | `73014537aa3810fa233d674dea896055c5752b8c` |
| [10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md) | `01e7b48026b26195fd7e475be78742367e6220a6` |
| [10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md) | `0242cab5d7eefde128060961e0256f57f00d626b` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | `f76965787673eabe286072f415fd53c2c9497490` |
| [10_workspace/active/2026-10-21_nightly_progress_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/10_workspace/active/2026-10-21_nightly_progress_review.md) | `90bd9d1919bb54cd0a72b7c84328ca050d5b85f9` |
| [30_experiments/2026-10-11_single_cell_mac_recovery/README.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/bd25127a4272fbb7f4bd8ea50afd5721194e4600/30_experiments/2026-10-11_single_cell_mac_recovery/README.md) | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |

External reading was limited to the cited coding-theory rank/distance passages, errors/erasures definitions and correction bound, and systematic Cauchy/XOR-cost sections. These support the stated general facts; none validates PIEC physical independence, FP8 correction, numerical T, migration coverage or native performance.
