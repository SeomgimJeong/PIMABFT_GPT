# Stress/Falsify — SEC60 axis withholding misses two-bit DATA miscorrection

2026-11-14 Asia/Seoul. Read snapshot on main **763b709d54be0958f577c95e8da3008afc6d8e7a**. Analytical controls for the max-8 integer SEC60 profile. [Tonight's Explore](2026-11-14_01_explore_sec60_check_candidate_data.md)

## Decision

**Falsified policy implication.** Withholding CHECK_CANDIDATE and DUE still permits wrong DATA from two terminal readout flips. There are **62 explicit masks per legal clean packet**, including the 16-output tail, that make the exact decoder report CORRECTED, patch a third active word, and produce a zero postpatch syndrome. Some exceed the 1%, 2%, and 3% final relative-L2 cuts even at the largest possible gold norm. This result uses the same clean-entry, healthy checker and healthy publication premises as Explore's isolated-readout analysis.

**Surviving result.** CHECK_CANDIDATE preserves exact DATA under the single-logical-symbol premise. Explore's identical-packet ambiguity and IID two-flip axis counts reproduce. Its suggested status audit can quantify the trade only when joined to the returned DATA and the whole-attempt disposition. The max-8 workload weights, native shared fault domains, consumer disposition, and g,L choice remain OPEN.

## Evidence and assumptions

The max-8 contract uses 60 signed32 DATA words and four signed32 CHECK limbs, with logical CHECK values reconstructed as lo + 256 hi. Let d denote the DATA presented to the checker, c the two reconstructed CHECKs, and S=Kd−c. The 30 anchors generate columns (a,+b),(a,−b). PASS has S=0. An axis syndrome means exactly one component is nonzero, producing CHECK_CANDIDATE with raw DATA and no CHECK repair. An accepted DATA patch subtracts the unique matching error from that word, with a signed32 fit check. The tail checks all 60 DATA words and publishes indices 0–15. The on-die fetch plan is requested and unstarted in the handoff. The 1 GHz MC RTL reports status and patch metadata against a held original tuple. Consumer application of that patch and final delivery sit outside the core. [Max-8 on-die contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [MC contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) · [Current handoff](../CURRENT.md)

For the terminal controls, the corrupted packet is the one checked and used as the source of publication. The checker, candidate read, patch and downstream movement are healthy. For the isolated whole-GEMV events, all other packets are clean, reset-segment DATA are merged exactly in signed64, and the result is serialized to signed32. The segment schedule comes from the existing mixed model and is applied analytically to max-8. The fault labels and policies below distinguish the clean-entry readout model from earlier computation faults, shared paths and persistence. [Mixed execution and serialization](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

**Reproduced proof boundary.** All 1,891 pairs of the 62 logical columns of H=[K|−I₂] have nonzero determinants, with absolute values from 1 to 80. A single DATA error has two nonzero syndrome components. An error confined to a single logical CHECK can give an axis or cancel within its limbs, leaving DATA exact. Any two nonzero errors in distinct logical symbols give a nonzero syndrome before decoding. The two Explore worlds both receive DATA (1,1,1,0,…) and physical CHECK (1,0,2,0), with S=(2,0). One needs a CHECK bit flip from its gold, the other two DATA flips. The same W supports both worlds under different legal x. Knowing the packet and W leaves the ambiguity. A trusted evaluation using the actual x supplies additional information. These codewords give DATA-prefix distance three in both logical symbols and physical words for this admitted family. Roth's data-prefix guarantee requires d>2τ+σ to correct through τ and detect through τ+σ. Applying it here explains why exact nonzero-syndrome detection and safe joint SEC plus detection of all double errors are different claims. [Roth, §II and Appendix A](https://arxiv.org/pdf/1708.06892v1)

## Two-bit miscorrection that bypasses the hold

**Exact witness.** Take a 4096×4096 signed INT8 GEMV with x₀=1 and only W₂,₀=1, so gold DATA is e₂ and gold CHECK is (1,2), high limbs zero. Flip DATA0 bit 1 and DATA1 bit 0 at the same packet readout. Here eᵢ is a unit vector at DATA index i.

- Raw DATA is 2e₀+e₁+e₂ and S=(3,1)=K₈.
- The decoder reports CORRECTED and subtracts 1 from clean DATA8, setting it to −1. The published packet satisfies H with unchanged CHECK.
- Active residual is 2e₀+e₁−e₈. SSE=6 and relative L2 is √6. All values fit signed32. The witness fits the full group and tail, and any named L with only this segment affected. Both CHECK_CANDIDATE and DUE are absent.

**Input-independent family.** Use the mirrored pair DATA0/1 with K₀=(1,1), K₁=(1,−1). For k=0…30, flip bit k in one word and k+1 in the other, with both assignments. The two changes are independently signed by the clean bits, with magnitudes u=2ᵏ and 2u. The syndrome divided by u has absolute components (3,1) or (1,3). It equals one of the columns at DATA6–9 up to sign, so the unique error amount at that previously clean third word is ±u. Every legal clean segment coordinate is bounded by 2²⁶. Thus the false patch fits signed32 even at k=30. The two corrupted words and all four possible patch targets are active in the tail. Verified all 248 combinations of k, assignment and signs. There are 62 masks on any one packet because the original bits determine the signs.

After healthy exact merge with the other clean segments, the three residual magnitudes are 2u,u,u. The full clean coordinate bound is also 2²⁶, so changes of at most 2³⁰ stay within signed32 at serialization. A change of magnitude 2³¹ can wrap at publication and still has signed absolute residual 2³¹. Thus final SSE=6u², including k=30. For any nonzero gold y, ||y||₂≤2³². Consequently k≥25 suffices to fail the 1% cut, and k≥26 suffices to fail each of the 2% and 3% cuts.

| L | Reset segments J | Checks | Logical capture | Wrong CORRECTED masks | Masks failing 1% | Masks failing 2% or 3% |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 64 | 4,416 | 1,130,496 B | 273,792 | 52,992 | 44,160 |
| 512 | 8 | 552 | 141,312 B | 34,224 | 6,624 | 5,520 |
| 4096 | 1 | 69 | 17,664 B | 4,278 | 828 | 690 |

Under the stated IID law, multiply each count by q²(1−q)^(141312J−2). These are disjoint isolated whole-attempt events under a policy that accepts CORRECTED, withholds axis and DUE, and otherwise delivers normally. They give lower bounds under that law. The cut columns require nonzero gold. At q=10⁻⁶, the three wrong-CORRECTED subset masses in table order are 3.23×10⁻¹¹, 1.11×10⁻⁸, and 3.71×10⁻⁹. Requiring all other bits to be clean drives the ordering at that q. Total wrong-return probability can include events outside the subset, so these values cannot select L.

**Padding and CHECK can also spoil active DATA.** At the tail with the same gold e₂, flip bit 0 of padding DATA28 and DATA56. Their columns (4,3) and (8,3) sum to (12,6)=6K₄. With CHECK healthy, the decoder reports CORRECTED and writes −6 to active DATA4. Publication drops both padding words but keeps the false patch. Final active SSE=36 and E₂=6. Both padding words are in Bank 4 of the suggested factored placement. Their co-location is documented. A physical fault jointly targeting those two words and its probability remain open. Separately, with gold e₀ and CHECK=(1,1), two CHECK-low bit-0 clears give observed CHECK=(0,0). S=K₀ and the decoder zeros healthy DATA0, giving E₂=1. Both controls pass a postpatch syndrome check at the same observation boundary. [Anchor and bank mapping](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

**Zero-syndrome escape.** In Explore's second world, flip both DATA LSBs and also C0lo bit 1 (1→3). The packet is the other world's clean codeword, S=0, and the decoder returns wrong DATA as PASS with SSE=2. This uses three distinct logical symbols and is outside the exactly-two terminal class. A DUE-only retry or an axis-only hold cannot trigger on it.

## Independent enumeration and probability checks

Reconstructed K from the literal 30 anchors and enumerated all 2,096,128 unordered pairs of 2,048 physical sites per control. Each numeric bit delta uses its original sign, with signed weight −2³¹ at bit 31. CHECK high limbs contribute −256 times their signed delta on the associated axis. Each candidate DATA patch required exact cross-product equality, integral error, and signed32 fit. Then compared active DATA against gold, applying the patch only on CORRECTED. All relevant integer products and sums in the enumeration are exactly representable. Counts below are mask counts and hold even when the stated raw-DUE diagnostic is separated from delivery.

| Fixed packet | PASS exact / wrong | CHECK_CANDIDATE exact / wrong | CORRECTED exact / wrong | DUE raw exact / wrong |
|---|---:|---:|---:|---:|
| Zero full | 2 / 0 | 4,030 / 15,968 | 29,760 / 105,699 | 3,391 / 1,937,278 |
| Zero tail | 2 / 0 | 12,322 / 7,676 | 56,850 / 78,609 | 1,093,873 / 846,796 |
| Explore first input, full | 2 / 0 | 4,030 / 15,970 | 29,760 / 105,659 | 3,391 / 1,937,316 |
| Explore second input, full | 2 / 0 | 4,030 / 15,968 | 29,760 / 105,681 | 3,391 / 1,937,296 |

The Explore wrong-axis DATA+DATA / DATA+CHECK splits reproduce as 12,944/3,024, 6,684/992, 12,982/2,988 and 12,958/3,010. All 128 single-flip axis masks per packet preserve exact DATA. Both two-flip PASS masks cancel a CHECK low-limb sign-bit flip against a high-limb bit 23 flip of the same CHECK. At the zero tail, 16,952 wrong CORRECTED masks come from two padding DATA bit flips followed by a patch to active DATA. CORRECTED describes the decoder action. The truth columns score active DATA only, so a patch to padding can coexist with exact active DATA.

For all-zero whole-GEMV packets under the isolated-two law, rejecting axis as well as DUE removes 1,093,500J wrong-DATA axis masks and still returns 7,266,141J wrong-DATA CORRECTED masks if CORRECTED is accepted. That is 86.92% of the wrong-return masks that would be accepted under DUE-only rejection in this control. Two isolated flips spread across distinct packets leave exact active DATA. Zero gold supports exactness counts. Relative L2 needs a nonzero reference.

**Explore's IID bounds survive.** With a and b the exact- and wrong-DATA axis counts at two flips, set B=bq²(1−q)^2046, G=128q(1−q)^2047+aq²(1−q)^2046, and T=P(F≥3). For P(axis)>0, the ratio lies in [B/(B+G+T), (B+T)/(B+G+T)]. For 0<q<1 the single CHECK flips ensure positive axis mass. At q=1 all bits invert, d′=−d−1 and c′=−c−257. Since the K row sums are 214 and 0, S′=(43,257) and P(axis)=0. At q=10⁻⁶, using T≤1.429559296×10⁻⁹, the zero full and tail conditional intervals reproduce as [1.24729,1.35919]×10⁻⁴ and [5.99588,7.11482]×10⁻⁵. For fixed J as q→0, an any-axis hold on top of DUE rejection removes exact-return mass 8,832J q+O(q²) through single CHECK flips. Its reduction of wrong-return mass starts at order q². These model statements carry no sampling-confidence interpretation.

**Marginal bit rates cannot justify that scaling.** Couple the same bit of one active mirrored pair to a single Bernoulli(q), leaving the other 2,046 sites independent Bernoulli(q). Every bit keeps marginal q, but the isolated wrong-axis event has mass q(1−q)^2046. The only first-order axis events are this pair and the 128 single CHECK flips, so P(wrong DATA|axis)→1/129. This is an explicit correlated law with the same marginals. The bank placement motivates checking the actual joint fault law, which remains OPEN.

## Merged output, exact thresholds, and consumer disposition

**Local telemetry can hide a policy reversal.** Fix W,x so segment A has gold e₀+e₁+e₂ and CHECK=(3,2), while B is zero. This uses legal unit terms in distinct segments at L64 or L512. In both trials flip A's DATA0/1 bit 0, producing −e₀−e₁, S=(−2,0), and local SSE=2. In B, flip either DATA0/1 or DATA2/3 bit 0. Both options give S=(2,0), local SSE=2, and wrong local active DATA. With raw publication and healthy merge:

| B residual | Final active residual | Final SSE | E₂ |
|---|---|---:|---:|
| e₀+e₁ | 0 | 0 | 0 |
| e₂+e₃ | −e₀−e₁+e₂+e₃ | 4 | 2/√3 |

The local statuses, syndromes, active masks and SSE are identical, even with the same clean input. Any-axis withholding discards both attempts. The wrong final residual in the second trial lies in ker K, so checking the sum against the unchanged summed CHECK also gives zero. Four terminal flips are used. Each named isolated mask has mass q⁴(1−q)^(141312J−4). These controls support Explore's requirement for final truth, and exclude substituting per-check truth or per-check SSE.

If R is the baseline return event, A* the presence of at least one axis result, and G a good final output under the chosen exactness or threshold rule, the extra hold removes H=R∩A*. Return mass drops by P(H), good-return mass by P(H∩G), and bad-return mass by P(H∩Gᶜ). The conditional bad fraction among remaining returns decreases only when the removed attempts have a higher bad fraction than the original returns, with equality leaving it unchanged. This calculation uses one disposition per attempt and excludes cases already rejected under the original policy.

**One exact 1% rounding control.** For x=(−128,1,1,0,…), use the following first three W terms in DATA0–4, all other entries zero.

~~~text
[-100,  -2,  0]
[-100,   0,  0]
[   0,  11,  0]
[   0, 127, 16]
[   0, 127, 48]
~~~

The clean DATA prefix is (12798,12800,11,143,175). The four physical CHECK accumulators are (−7178,130,−91,0). Flip bit 7 of DATA0 and DATA1, giving deltas −128,+128 and S=(0,−256). In the raw branch, SSE=32768 and gold Q=327679999. The exact inclusive 1% predicate fails since 10000·SSE=327680000>Q. E₂≈0.01000000001525879. Rounding the ratio and cut to binary32 makes both 0.009999999776482582, falsely passing an inclusive floating comparison in this fixture. This is a reporting-path sensitivity check. The decoder itself uses exact integer T=0. For Q>0, exact wide-integer comparisons 10000·SSE≤c²Q for percentage cuts c∈{1,2,3} preserve ties and near ties. Q=0 needs its own exact-output/metric rule. There is no evidence here that an existing scorer uses the illustrated binary32 operation.

## Persistent and shared-path boundaries

**One confined persistent lane.** If a permanent DATA MAC or ACC defect affects only one logical DATA symbol per snapshot and the clean gold is representable, exact SEC repairs that symbol at each independent reset segment. A persistent fault confined to one CHECK limb can leave correct DATA with an axis status on every attempt. For example, legal W₂,₀=2, x₀=1 produces even CHECK0lo updates. With bit 0 forced high after reset and after every update of that limb, its final value is clean+1 and S=(−1,0). DATA is exact. An any-axis hold loses an exact result whenever the faulty owner executes this fixture. Rereading it or repeating on the same owner leaves the status. These are localized fault controls, with the specific hardware fault site and incidence OPEN.

**One hypothetical shared DATA-bank input path.** In the suggested mapping, DATA0–3 are in Bank 9, or Bank 0 in the sequential mapping. Suppose an x bit-0 distribution path feeding that DATA bank is stuck low while CHECK Bank 15 and the other banks receive the intended x. Put one x=1 term in each reset segment, all other x terms zero, and use the indicated W entries for that term. The gold CHECK is generated normally from W. The affected DATA rows compute zero in every segment.

| Nonzero W entries in the affected bank | Healthy CHECK per segment | S | Decoder action and returned error after merge |
|---|---|---|---|
| W₀=W₁=1 | (2,0) | (−2,0) | CHECK_CANDIDATE, zeros if released, E₂=1 |
| W₀=W₂=1 | (2,3) | (−2,−3) | CORRECTED sets healthy DATA12 to 1 per segment, E₂=√(3/2) |
| (W₀,W₁,W₂)=(3,−1,−2) | (0,0) | (0,0) | PASS, zeros, E₂=1 |

All numbers are legal INT8, the CHECKs fit the low limbs, and the involved DATA indices are active even in the tail. Healthy merge scales the gold and residual by J with no overflow. The CORRECTED row satisfies H after the patch. The PASS row is a three-DATA kernel error with healthy CHECK. Both escape axis and DUE policies. The lane placement comes from the VSC. The bank-local fanout fault is a declared hypothesis, and its physical route is unbound. The arithmetic uses one shared cause with multiple affected logical symbols and zero terminal flips. The t=1 guarantee continues to apply to the confined-lane case. The design document already identifies the global shared-x case y=W x′, c=K W x′, giving a consistent wrong codeword. This bank-local fixture reaches similar failure even when CHECK sees correct x. [Mapping](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [Integer SEC fault scope](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md)

**Shared CHECK fetch and distinct publication paths.** The LOCAL2 plan uses successive C0 and C1 limb phases. If their low-limb bit-0 fetch uses the same wire and that wire is stuck low, the two-CHECK clear witness above recurs on every observation of the same legal input. The corrector sees zero CHECK and erases DATA0. Its zero postpatch syndrome refers to the observed CHECK, while the original stored CHECK may remain intact. The proposed phases do not establish this wire reuse in a native implementation. Conversely, a transient capture-only DATA fault can generate axis telemetry while the independently drained original DATA stays exact. A fault confined to the later publication path can leave PASS telemetry and corrupt returned DATA. The confirmed core boundary and held-tuple ownership make these different experiments. [On-die fetch and output contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [MC data and protocol](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)

**Mixed-stage control.** With gold e₀ and CHECK=(1,1), clear the only nonzero DATA W bit after healthy R precomputation and clear CHECK1lo bit 0 by a final ACC XOR. Raw DATA is zero and CHECK=(1,0), giving S=(−1,0) and E₂=1 if released. This follows the documented W/ACC injection order and uses zero terminal flips. It has two initiating events. Its existence does not transfer the max-7 campaign rate to max-8. The current max-8 and PuD baselines use no retry. A hypothetical DUE-only retry misses CHECK_CANDIDATE, wrong CORRECTED, and wrong PASS. A same-snapshot reread or same-domain recomputation can repeat the persistent witnesses. Fresh independent transient draws are a different experiment. [Mixed fault order](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md) · [PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md)

## What the evidence supports for g,L

- For PIM SEC60, the service comparison retains the counts and logical 256 B/check in the table. Increasing L changes the earlier accumulation interval, the isolated-event mass, and the residuals that may cancel across segments. Axis incidence alone cannot rank whole-attempt quality or yield. The completed max-7 mixed run uses a different K and rejects DUE for returned statistics. Its 2,000 independent root clusters, 160,000 conditional nodes and 3,360,000 weighted leaves are distinct quantities. The results and execution specification describe saved residuals and replay information, but do not establish that per-check axis labels are already present for a max-8 paired return audit. [Execution and metrics](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md) · [Completed summary](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md)
- PuD keeps its separate, exact T=0 DEC g4/all-node graphs, healthy separate corrector and raw whole-tuple DUE/no-retry policy. L4/L8/L12 have 2,096,128/1,047,552/699,392 checks and 83,845,120/41,902,080/27,975,680 B logical capture at 40 B/check. The distinct L12 graph and the DATA28/CHECK30–31 root widths remain part of that baseline. These PIM counterexamples neither select a PuD L nor measure its shared-corrector service, actual feedback or final residuals. [PuD focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) · [PuD graph and capture](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md)

**Smallest follow-up, PROPOSED.** Extend the suggested outcome audit to all four raw statuses and join the records by whole-attempt ID to original return disposition, real-index mask, applied patch and final serialized signed residual. Use the two-bit CORRECTED bypass and the equal-telemetry merge pair as fixed controls. Compare exact return, 1%/2%/3% good return, wrong return and yield under the same DUE rule, with and without the axis hold. If the required statuses or final values are absent, leave those counts OPEN. The controls and counts here are deterministic. Physical site binding, joint weights, matched max-8 OPT returns and native cost remain unmeasured by this pass.

## Provenance

Baseline and CURRENT were fetched from the pinned main snapshot and matched the previously reviewed blob identities. Additional repository reads were limited to the workflow named by RESEARCH_CONTEXT and direct CURRENT references. No simulation, hardware experiment, native timing run or fault Monte Carlo was launched. Reproduction used the literal VSC anchors, exact syndrome and patch checks, signed XOR deltas and wide integer threshold checks.

| Input | Git blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | d97f871322ce84b0eb138f169c021181174aea17 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 2026-11-14 Explore | b9cf452c0b1e5b11a084ec57f1c6b45bcdb2ea37 |
| 2026-11-12 Roth comparison | 093b6a99fff737c072e134eef501744e17022f3c |
| Max-8 on-die VSC | bb666325c4cc8be72e131d34211d7238f00f1220 |
| Integer 60+4 design | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| SEC60 MC 1GHz README | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| Mixed campaign EXECUTION | 05fef89c091298175ac866c7dd7698799291578c |
| Mixed campaign README | c297ac247aec78840880de862187cec17346ba76 |
| Mixed campaign RESULTS | e77a8a7ddf630ccab97e47aed7a4d351bb19c47a |
| PuD VSC | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| PuD external-corrector focus | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| PuD baseline | eec82d958a24e8657cc14808471ab1b536754822 |
