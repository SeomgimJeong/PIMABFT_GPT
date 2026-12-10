# Explore — Can SEC60 add an independent checksum within 64 MAC lanes?

2026-11-15 Asia/Seoul. Source main **cf3d833b9d1126828693cdec5f91aa2f873cc4a8**. Both new rows and lane schedules below are proposals with mathematical checks.

## Decision for the current design

A third exact checksum can preserve single-logical-symbol correction and remove every two-logical-symbol alias into the existing CHECK-candidate branch using two additional signed-byte weight components. The concrete two-component row still admits some two-DATA errors as DATA corrections. A second row proves joint single-symbol correction and double-symbol detection with three additional signed-byte components. Both can be scheduled across the original 64 lanes by giving each logical CHECK a disjoint set of physical owners and serializing some components. The resulting ideal per-packet compute bound is twice that of the original simultaneous limb schedule.

The linked max-8 contract already gives a two-DATA example classified as CHECK_CANDIDATE. It returns raw DATA on that branch. The paper comparison treats CHECK candidates separately from wrong DATA patches. A third independently computed CHECK addresses the classification at its source. Under raw-DATA fallback, correctly detecting a two-DATA event still releases its wrong values with an error status. The question is whether that stronger status is worth the weight storage, lane service and capture cost at the chosen g,L. [Max-8 contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [Roth comparison](../active/2026-11-12_roth_pimtegrity_comparison.md)

| M,N and configuration | g,L | Checks/GEMV | Logical capture bytes | Decision |
|---|---|---:|---:|---|
| 4096,4096 PuD DEC t2,r4 | 4,4 | 2,096,128 | 83,845,120 | Compare with the existing DEC service and whole-GEMV quality model |
| Same, L8 graph | 4,8 | 1,047,552 | 41,902,080 | Lower capture and service demand under its graph |
| Same, L12 graph | 4,12 | 699,392 | 27,975,680 | Use its own residuals and movement cost |
| 4096,4096 PIM g60, reset-segment sensitivity | 60,64 | 4,416 | 1,165,824 / 1,183,488 | Two-component row / three-component row |
| Same | 60,512 | 552 | 145,728 / 147,936 | Same added MAC work over the GEMV, fewer captures |
| Same | 60,4096 | 69 | 18,216 / 18,492 | Minimum capture count in these rows |

The PuD rows use the specified all-node graphs and 40 B logical capture per check. Their root DATA and CHECK widths, repair traffic and finite corrector queues still govern that comparison. For C checks and a capture interval H seconds, logical bandwidth must reach 40C/H B/s. A serial corrector with H seconds of service budget requires mean occupied service at most H/C. At the same capacities, L4 requires 2.001 times the L8 check count and 2.997 times L12. PIM counts use 69 full-format groups per segment and 264 B or 268 B per packet. The check counts and payload widths are separate from native latency or reliability. [PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) · [PuD selection focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) · [PuD graph, widths and service](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) · [PIM reset-segment model](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

## Existing contract and the additional equation

**Source.** The max-8 proposal has 60 DATA outputs, two logical CHECK values and four signed32 physical CHECK fields. Each old logical CHECK is lo+256hi. The DATA columns are the 30 ordered anchors expanded as (a,+b), (a,−b). Both entries are nonzero and all pairs of logical columns of the systematic check matrix are independent. The MC core publishes a DATA patch and status metadata from a leased raw tuple. [Max-8 contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [MC-core contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)

**Proposal.** Append an integer row c to the old two rows. Compute its independent reference as z₃=(cW)x using the same segment and operands as the original DATA and CHECK computations. With observed DATA d and observed checks z, use the three-component syndrome

$$
S=H_3(d,z)^\mathsf{T},\qquad
H_3=[(a_i,b_i,c_i)_{i=0}^{59}\mid-I_3].
$$

Keep the raw tuple available until the final decision. A candidate requires an exact integer multiple of one column of H₃ and an in-range DATA edit. The three CHECK columns are axes. A CHECK-only candidate leaves DATA unchanged. A decoder that implements CHECK repair would need to construct and validate a representable physical limb tuple for the repaired logical value.

Under exact arithmetic, the old pair independence survives the extension. A pair of old columns remains independent by projection, and the new CHECK column is independent of each old column. A nonzero syndrome from two logical errors can coincide with a one-symbol candidate only through a dependence among at most three columns. Hence every three columns independent is sufficient for SEC and double-symbol detection, and necessary for that universal guarantee when arbitrary integer amplitudes are admitted. Any rational dependence can be scaled to integers. In bounded physical domains the relevance of a dependence also depends on reachable amplitudes. Roth gives the DATA-prefix condition d>2τ+σ for correcting through τ and detecting through τ+σ. Singleton relates the minimum distance to the first dependent set of check-matrix columns over a field. The kernel argument here uses exact integers. [Roth §II and Appendix A](https://arxiv.org/pdf/1708.06892v1) · [Singleton, Theorem 4 and Corollaries 1–2](https://luca-giuzzi.unibs.it/corsi/Support/papers-coding/%40private/01053661.pdf)

Independent numerical prediction and physical transport parity cover different fault boundaries. Parity formed after a valid capture can detect an odd-bit change after that capture. The third numerical reference is formed from W and x upstream of the DATA readout and protects the specified logical computation tuple. A common error in x or in the association of both DATA and CHECK operands can still produce a consistent wrong codeword.

## Two signed-byte components cover the CHECK axis

**Mathematical result.** For every DATA pair i,j, require the two minors on rows (a,c) and (b,c) to be nonzero and every cᵢ to be nonzero. These conditions supplement the original (a,b) minors. If two DATA errors cancel one old syndrome component, the corresponding new minor prevents cancellation of the third component as well. If both old components are nonzero, the syndrome already has at least two nonzero components. Thus any two DATA errors fail all CHECK-axis tests.

The same conditions ensure that every triple containing a CHECK column is independent. Two errors with at least one on CHECK cannot match any one-symbol candidate. Single-symbol SEC remains in force. The remaining test for full SECDED is independence of all DATA triples.

A concrete row in the VSC DATA index order is

~~~text
AXIS: -3, 6, 1, -7, 5, -7, -1, 8, -8, -2, 3, -9, -11, -5, -1, 5, -5, 7, 2, -4, -4, 2, 4, -5, 1, 3, 7, -5, -7, 5, -3, 7, 8, 1, -6, -2, 4, -6, 7, 5, -3, -1, 3, 1, -7, -1, 3, -5, 3, -1, 1, 11, -1, -3, -1, 5, 1, -7, 3, 1
~~~

**Exact checks.** Maximum |cᵢ| is 11. Each set of 1,770 (a,c) and 1,770 (b,c) minors has minimum absolute value 1. All cᵢ are nonzero. The 262 dependent triples are all DATA triples. One is on indices 0,7,20 with columns (1,1,−3), (1,−3,8), (5,1,−4). Its relation is

$$
16h_0+4h_7=4h_{20}=(20,4,-16)^\mathsf{T}.
$$

From the all-zero packet, bit4 on DATA0 and bit2 on DATA7 are legal isolated readout flips. The decoder can accept a patch of −4 on clean DATA20, increasing SSE from 272 to 288. The row therefore qualifies the CHECK branch for at most two logical errors, including the mirrored-pair case in the VSC contract. It still permits a wrong DATA patch on a two-bit event.

The two-component requirement remains a useful design constraint for any candidate with full distance. If A and B are the sums of positive and absolute negative entries of c and W is full-range signed INT8, two balanced signed radix-256 components require

$$
-32896\le -128A-127B,\qquad 127A+128B\le32639 .
$$

The resulting necessary bound A+B≤257 is a tight search budget. Actual sign balance determines the endpoint checks. For the fixed anchors, an all-positive row with distinct cᵢ/aᵢ already exceeds this budget. Within each a bucket with n entries, distinct positive c cost at least n(n+1)/2. Counts (16,8,8,8,8,2,6,4) give 314. Mixed-sign two-component full SECDED remains open.

## A three-component row with full logical SECDED

**Construction.** The largest absolute pre-existing two-column determinant is 80. Use prime p=83 only to generate coefficients. Take λ=30 with every aᵢ+λbᵢ nonzero modulo 83. Set cᵢ to the centered residue of

$$
a_i b_i(a_i+\lambda b_i)^{-1}\pmod{83}.
$$

For the field proof normalize each DATA column to (1,t,t/(1+λt)), with t=b/a. The t values are distinct. Ratios c/a and c/b are injective, as seen directly from t/(1+λt) and 1/(1+λt). Each coordinate is nonzero. If a linear form vanishes on three normalized DATA columns, multiplying by 1+λt gives a degree-at-most-two polynomial with three distinct roots. Its coefficients are all zero, which forces the original linear form to be zero for λ≠0. Hence all DATA triples and triples with CHECK axes are independent in GF(83). The same determinants are nonzero over the integers.

~~~text
SECDED: -8, -20, 15, -7, 26, 6, -10, -41, -15, 37, -13, 37, -27, -32, 8, -13, 5, -19, -28, 29, 12, -33, 17, 26, 23, -19, -8, 15, -14, 4, -19, -30, 14, 21, 2, -23, -20, 40, -1, -34, 40, 28, 26, -1, 40, 11, -32, -6, -26, 23, -4, -2, -34, 9, -22, 12, -15, -24, -10, 9
~~~

**Exact checks.** All 39,711 three-column determinants of H₃ were checked over the integers. Their absolute values range from 1 to 5,232. The row has maximum |cᵢ|=41. Deployment uses the integer coefficients and exact syndrome. The field construction adds no modular reduction or alias to the decoder.

## Numerical range from precompute through the decoder

For each input column j, the new weight R₃ⱼ lies in [−128A−127B,127A+128B]. Split into balanced signed-8 digits by repeatedly selecting the signed low residue l in [−128,127] and replacing the value by (R−l)/256. Decode the third logical CHECK as the integer weighted sum of the raw signed32 limb outputs.

| Profile | A,B | Full R₃ range | Signed-byte components | Highest digit range | Clean z₃ magnitude bound at L4096 | Raw third syndrome width |
|---|---|---|---:|---|---:|---:|
| AXIS | 123,131 | [−32,381,32,389] | 2 | [−126,127] | 16,981,164,032 | 41 signed bits |
| SECDED | 535,610 | [−145,950,146,025] | 3 | [−2,2] | 76,559,155,200 | 49 signed bits |

Both rows fit signed8 as code coefficients. The R₃ extrema are attainable on full-range W. The three-component row requires signed19 for the precomputed weights. Every integer in each stated R₃ interval passed the respective balanced-digit round trip. Each healthy limb accumulates a magnitude at most 16384L, so L≤4096 fits signed32. The clean logical bounds use 128L max|R₃|, which require 35 and 38 signed bits, respectively.

Raw syndrome width accounts for any signed32 received limb and DATA word. With d₃ components, a safe magnitude bound is 2³¹(A+B+Σₖ₌₀ᵈ³⁻¹256ᵏ), yielding 1,097,364,144,128 and 143,748,260,429,824, respectively. These bounds precede any fit test. Keep the old two syndrome widths and prove the widths of candidate products, cross-products, signed comparisons and any repaired CHECK reconstruction separately. The 1 GHz implementation of the old two-equation core supplies the interface baseline. Area, frequency, status latency and arbitration for the added equation are open. [Old 1 GHz MC core](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)

## MAC ownership, service and capture

With 60 dedicated DATA lanes and k available CHECK lanes, assign disjoint owner sets of sizes k₀,k₁,k₂. A lane can calculate different components of its own logical CHECK in serial phases. For component counts (2,2,d₃) and per-dot issue time τ(L), an ideal isolated compute bound for that lane assignment is τ(L)·maxⱼ ceil(dⱼ/kⱼ). It assumes independent banks, matching operands and no port, reset, drain or command stalls.

| Total owners | AXIS owner counts and bound | SECDED owner counts and bound |
|---:|---|---|
| 64 | (2,1,1), 2τ | (1,1,2), 2τ |
| 65 | (2,2,1), 2τ | (2,1,2), 2τ |
| 66 | (2,2,2), τ | (2,2,2), 2τ |
| 67 | (2,2,2) with spare lane, τ | (2,2,3), τ |

Disjoint ownership can preserve one logical symbol per persistent physical MAC lane, including a lane that corrupts several limbs of its own CHECK. It requires binding source, accumulation and raw fields to private logical owners. Exact logical CHECK may survive cancellation between corrupted limbs. Restoring the original physical words would require more information.

A cheaper mapping change would keep all four original simultaneous CHECK-limb owners and also use some of them for the new CHECK, with DATA owners untouched. One fixed CHECK owner can then contaminate two logical CHECKs. For the full three-component code, such a fault gives DUE with exact raw DATA if both CHECK errors survive, or at most one logical error otherwise. This preserves terminal DATA under the stated raw policy, while allowing DUE on a single physical owner fault. Two physical owner faults in that schedule can affect more than two logical symbols. Neither schedule alone establishes a support bound for shared operand, control, combiner or movement faults.

At the illustrative VSC rate of eight products per lane per cycle, τ(64)=8 and a 64-owner schedule has an ideal isolated 16-cycle compute bound. The existing eight-cycle II target would require checking sustained per-owner service and buffering. A fixed owner with two dots per packet needs 16 issue cycles per packet even with overlapping captures. More flexible ownership must prove its support mapping across phases and packets. [VSC scheduling assumptions](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

At 69 groups and N4096, the added limb work is 565,248 or 847,872 MACs per GEMV, and the same counts in bytes for stored INT8 CHECK source digits. Relative to 64 base products per term per full-format group, these are 3.125% and 4.6875%. The added raw payload over the 256 B packet is 8 B or 12 B per checkpoint, with full 60 DATA positions checked in the tail. Physical transaction rounding, SRAM/bank port use and the retained tuple high-water mark remain open.

Serial phases retain the original input segment identity and tuple ownership until the third reference is available. The existing two-equation verdict can propose an edit. Publication under the stronger contract waits for validation against the full, original three-component syndrome and the candidate's range. For a targeted CHECK-axis policy, a third reference could be computed only on old axis alarms with an explicit raw tuple and operand lease. That reduces mean added work to d₃L times the axis-trigger probability under a matched workload and keeps the triggered-path cost. Universal SECDED requires the third equation for PASS and all candidate decisions as well.

## Limits and one follow-up

The two-component result proves a narrower status guarantee within two logical errors. The three-component result proves logical SECDED with exact syndrome and correctly bound raw fields. Yield, 1–3% numerical quality and exact final DATA depend on the fault support at each segment, the terminal return policy and error accumulation after segment merge. The older max-7 mixed statistics and the existing PuD DEC results retain their own injection and return contracts. Native SEC60 scheduling and the support distribution of persistent and shared physical faults need evidence for the proposed profiles. [PIM mixed execution and return contract](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

**Proposed smallest follow-up.** Audit one 64-owner, three-component packet schedule at L64 with owner counts (1,1,2). Record each lane's CHECK/limb assignment per phase, each buffer and operand release point, full-syndrome validity time and actual lane issue/return restrictions. Score both one fixed DATA lane and one fixed CHECK lane as logical support cases, and retain the current two-DATA CHECK-axis witness as the detection control. This single static audit would determine whether the 2τ bound and single-owner support assumption apply to the intended hardware before assigning a throughput or area result.

## Provenance

The mandatory main baseline blobs matched the previous reading. The listed additional research inputs are direct CURRENT links. The workflow was consulted through the baseline reference. Determinants, fit bounds, witness arithmetic and balanced-digit ranges were checked in memory.

| Input | Git blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 10_workspace/CURRENT.md | d97f871322ce84b0eb138f169c021181174aea17 |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| 10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md | 093b6a99fff737c072e134eef501744e17022f3c |
| 30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md | bb666325c4cc8be72e131d34211d7238f00f1220 |
| source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| 30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md | 05fef89c091298175ac866c7dd7698799291578c |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| 10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md | eec82d958a24e8657cc14808471ab1b536754822 |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |
