# Stress/Falsify — SEC60 serial CHECK reset and miscorrection

2026-11-15 Asia/Seoul. Read snapshot on main **695e86f8e2c8d0225e3d1f151bd06bba64d4d605**, reconciled with **a1e08bb6398aeb19e4b521eebadb9a61371216be** before publication. Analytical evaluation of the proposed third exact CHECK. [Tonight's Explore](2026-11-15_01_explore_sec60_third_checksum.md)

## Decision

**Disjoint MAC ownership alone cannot establish the physical SECDED claim.** A shared inter-phase accumulator clear can make one persistent fault alter all three logical CHECKs in the proposed 64-owner schedule. In the exact control below, DATA0 is initially correct at 1. The full signed-integer decoder reports CORRECTED and writes 257, leaving zero syndrome. The shared clear fanout is a conditional topology. The proposed schedule still needs evidence that its physical reset and capture paths keep the declared fault support within the logical radius.

**The exact logical result survives.** The three-component row detects two erroneous logical symbols with a healthy checker and correctly bound fields. It also preserves DATA under a single logical CHECK error. The two-component row removes two-symbol CHECK-axis aliases while retaining its demonstrated DATA miscorrection. On the full row, three terminal DATA bit flips already suffice for wrong CORRECTED, and four suffice for wrong PASS, even in the tail. A separate control within the two-error-per-packet radius shows that stronger detection plus raw DUE can worsen final merged L2. Whole-attempt yield, native reset fanout, and the choice of g,L remain OPEN.

## Exact baseline and scope of the passing proof

The existing max-8 model checks 60 signed32 DATA outputs and two logical CHECKs from four signed32 limbs. The third-check proposal adds two or three signed INT8 source digits, each producing a signed32 raw accumulator word. The new column for DATA i is hᵢ=(aᵢ,bᵢ,cᵢ), with three negative CHECK axes. For raw DATA d and reconstructed logical CHECK z, the syndrome is K₃d−z. A single DATA candidate must give that full syndrome as an exact integer multiple of hᵢ and yield a signed32 patch. CHECK_CANDIDATE preserves DATA. The on-die baseline proposal returns raw DATA on DUE, with the final consumer policy TBD. The existing MC RTL uses the old two-equation core and returns metadata against a leased tuple. [Max-8 VSC](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [MC interface](../../source_code/pim_sec60_mc_1ghz_rtl/README.md)

**Reproduction.** Read the ordered anchors from VSC and the two c rows from Explore. Independently evaluated all 39,711 three-column determinants of each extended matrix and the centered field construction for the full row.

| Proposed row | Dependent triples | Abs. nonzero det. | R₃ extrema | Highest signed digit | Safe raw S₃ magnitude bound |
|---|---:|---:|---:|---:|---:|
| AXIS, two components | 262, all DATA-only | 1…1,482 | −32,381…32,389 | −126…127 | 1,097,364,144,128 |
| SECDED, three components | 0, also 0 mod 83 | 1…5,232 | −145,950…146,025 | −2…2 | 143,748,260,429,824 |

All 64,771 and 291,976 integers in the respective R₃ intervals round-trip with the given signed radix. Clean z₃ magnitude bounds at L4096 are 16,981,164,032 and 76,559,155,200. The raw bounds require signed41 and signed49, respectively. The AXIS example 16h₀+4h₇=4h₂₀=(20,4,−16) reproduces. With clean zero DATA, those two flips increase SSE from 272 to 288 through a false patch.

For the full row, the difference between an error on at most two symbols and any matching single-symbol candidate would be a kernel vector on at most three columns. Independence forces that difference to zero. Thus a true two-symbol error has nonzero syndrome and no single-symbol explanation. The argument uses logical CHECK values. Multiple physical changes within one CHECK can add or cancel, and the original physical limb tuple requires a stronger recovery contract than DATA-prefix correctness. Roth's §II and Appendix A express the same distance requirement in terms of distinct DATA prefixes. The physical witnesses below use explicit signed word values and the repository's limb definition. [Roth, Fault-Tolerant Dot-Product Engines](https://arxiv.org/pdf/1708.06892v1) · [Roth comparison in CURRENT](../active/2026-11-12_roth_pimtegrity_comparison.md)

**Bit-level replay.** With sole gold DATA2=1 and physical CHECK words (1,0,2,0,15,0,0), enumerated all 2,144 single flips and 2,297,296 unordered two-flip masks across the 67 words. Applied signed bit deltas, radix factors, exact direction/integrality and patch fit. The result for the full group is:

| Flips | PASS | CHECK_CANDIDATE | CORRECTED | DUE | Wrong raw DATA among DUE |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 224 | 1,920 | 0 | 0 |
| 2 | 5 | 8,587 | 29,760 | 2,258,944 | 2,242,560 |

Every non-DUE output was exact in this control. Each DUE pair has flips in distinct logical symbols. The five PASS pairs cancel within a logical CHECK. These counts are mask counts for one fixed packet. For IID terminal flips at rate q, each isolated two-bit mask has packet probability q²(1−q)^2142. Earlier faults, shared sites, input mix, and downstream delivery require their own evidence.

The two-byte search can tighten one necessary budget in Explore. If A+B=257 in its endpoint test, 127A+128B≤32639 forces A=257 and B=0. The fixed-anchor all-positive lower bound is already 314. Thus any feasible two-byte full-distance row on these anchors has A+B≤256, and A≥129 at equality. This constraint leaves mixed-sign existence OPEN.

## One shared clear can defeat the 64-owner schedule

**Conditional mechanism.** Keep the 60 DATA owners and four CHECK owners, with disjoint logical assignments (1,1,2). Give owners A and B the low then high dots of the old CHECK0 and CHECK1. Give owner C the low then middle dots of the new CHECK2. Owner D computes its top dot in phase 1 and is idle in phase 2. C and D serve CHECK2 only. Assume phase-1 reset, operand identity, earlier writes, capture of phase-1 words, field association, and final correction are healthy. A single shared intra-packet clear for the phase-2 accumulators fails to clear A, B and C. This fanout is a hypothesized implementation domain. VSC places the original CHECKs in one bank, which supports asking about clear fanout but provides no physical binding for this new serial schedule. [Bank layout and existing VSC scope](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

Use x₀=1 and only W₀,₀=1 in a segment, with every other term zero. For the SECDED row h₀=(1,1,−8), all three R values use only their low digits. A, B, C, D finish phase 1 with (1,1,−8,0). Every phase-2 product is zero.

| Clear that fails | Observed logical CHECKs | Full S | Exact decoder and active DATA |
|---|---|---|---|
| None | (1,1,−8) | (0,0,0) | PASS, DATA0=1 |
| A only | (257,1,−8) | (−256,0,0) | CHECK_CANDIDATE, DATA0=1 |
| A and B | (257,257,−8) | (−256,−256,0) | DUE, raw DATA0=1 |
| Shared A, B and C | (257,257,−2056) | (−256,−256,2048)=−256h₀ | CORRECTED, DATA0=257 |

The three-field case has SSE=65,536 and E₂=256, or 25,600%, with zero terminal flips and no saturation. Zero postpatch syndrome follows from z=257h₀. Exact bounds and signed32 fit permit the edit. The control works in the tail as well. A later check against the same three observed CHECK values accepts the bad result. DUE-only retry or withholding axis and DUE misses CORRECTED. Repeating with healthy packet-start reset and the same persistent phase-clear fault repeats the error. This is an explicit failure of deriving symbol support from owner IDs alone, with all three errors outside the logical two-symbol radius.

**Cross-CHECK reuse.** In Explore's cheaper schedule, let a fixed physical owner serve CHECK0lo and CHECK2lo in separate phases. Use gold DATA=e₀+e₁ with W₀,₀=W₁,₀=x₀=1 and CHECKs (2,0,−28). A persistent missing nonzero update on DATA0 and another on the reused owner give raw DATA=e₁ and three zero CHECKs. S=h₁, so the exact decoder deletes the surviving DATA1. Raw E₂=1/√2 becomes E₂=1 after the patch, and S becomes zero. With disjoint owners and either one of the CHECK updates lost along with DATA0, the support is two and the decoder gives DUE. The two-owner witness gives concrete consequences for the relaxed mapping, whose larger logical support Explore already flags.

**Lease and upstream controls.** The original operand snapshot includes term and segment identity as well as the raw DATA values. To isolate a version-binding failure, let the same W have first columns e₁ and e₃₂, with successive inputs selecting each. For the first input, two DATA LSB flips add e₀+e₂. With the correct CHECKs (1,−1,−20), S=(2,3,7) gives DUE. If the late CHECK2 computation uses the second input instead, it obtains 14. The old DATA and old CHECK0/1 then yield S=(2,3,−27)=h₁₂. Exact validation miscorrects DATA12 to −1, E₂=√3. Two readout flips and one wrong-version logical CHECK are involved. With correct operand retention the control is DUE. Likewise, if all DATA and CHECK owners consume the same corrupted x, the resulting (Wx′,K₃Wx′) passes even with exact arithmetic. The design notes identify this shared-operand class. [Integer SEC fault boundary](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md)

In a genuinely private DATA MAC/ACC lane fault, the error is confined to one logical value in the packet. A reset-only repeat on the same failing lane can reproduce the fault, while exact SEC can still repair its observed value. A private CHECK owner can damage several limbs of the same logical CHECK and preserve DATA, including when those limb errors cancel in reconstruction. The controls show why fault injection needs the actual site-to-fields mapping for reset, enables, operand fanout, capture and accumulator state retention. Logical distance alone supplies no rate for those domains.

## Sharp terminal failure boundary beyond two logical errors

Let eᵢ denote a unit DATA vector. The full row contains a tail-safe relation:

$$
h_0+h_{14}=h_2+h_8=(4,3,0).
$$

Take one legal W with first columns A=e₁+e₂+e₈ and B=e₀+e₁+e₁₄, all other entries zero. Two one-hot x inputs select these columns. The clean CHECKs for both are (5,2,−20), with all high fields zero. Both gold norms are √3.

- From A, flip the LSBs of DATA0, DATA14 and DATA2. That produces raw DATA B+e₈. From B, flipping only the LSB of DATA8 produces the identical complete packet. Syndrome h₈ yields the fitted patch DATA8→0. It is correct from B and wrong from A, where the resulting SSE=4 and E₂=2/√3. A decoder seeing the entire packet and W still needs information about the actual input to resolve this ambiguity while preserving arbitrary single-DATA correction.
- From A, flip the same three bits plus the LSB of DATA8. The received packet is clean B and has zero syndrome. PASS releases the same bad result. No nonzero error on at most three logical symbols can give a zero syndrome for this matrix. These three- and four-bit thresholds are therefore attained for wrong non-DUE DATA and wrong PASS, respectively, under the exact clean-entry terminal model.
- A three-bit CHECK-only fault can also degrade intact DATA. Gold DATA=e₀+2e₁ has CHECK lows (3,−1,−48). Flip CHECK0lo bit0, CHECK1lo bit0, CHECK2lo bit3, producing (2,−2,−40). S=h₀. The decoder erases DATA0, leaving E₂=1/√5 and a zero syndrome. This fits all fields and shows why CHECK-only physical paths belong in the support audit.

Under an IID readout model these isolated masks carry weights of order q³ or q⁴. A shared physical site can produce comparable logical support through a single event, so those powers cannot be used for the shared-clear or persistent cases.

**Selective third computation.** Explore's statement that universal SECDED requires CHECK2 even on the old PASS path is stronger than the DATA-prefix guarantee needs. Under the assumption of at most two total logical errors, old S=(0,0) implies no old-coordinate errors by old pair independence. A CHECK2-only error can be hidden, but DATA is exact. An exact old DUE from direction, integrality or fit failure also safely rejects as no full candidate can project to such a result. Full syndrome and complete CHECK-status semantics still require CHECK2. Both old candidate classes are unsafe to release without its information. For example, gold e₂ plus +1 on DATA0 and CHECK0lo gives old S=(0,1) and full S=(0,1,−8), so old CHECK_CANDIDATE releases wrong DATA where the full decoder gives DUE. The tail A/B example shows why computing CHECK2 only on axis alarms leaves DATA candidates exposed. This is a scope correction, with any selective scheduling and the necessary lease costs still OPEN.

## Why detection does not order final quality

**Matched two-segment raw-return control.** At L64 (or L512), use one full g60 group. Put a healthy spectator DATA1=1720 in segment A by W₁,₀=20 and x₀=86. All other W/x entries can be zero, so A's touched outputs and all of B start at zero. Keep all untouched packets and the signed64 merge and final signed32 serialization healthy. Apply exactly two DATA readout flips per affected packet, the same sites on old, AXIS and full SECDED. All CHECKs are healthy.

| Segment | Raw active residual | Old S and action | AXIS action | Full S and action |
|---|---|---|---|---|
| A | 16e₀+4e₇ | (20,4), wrong patch −4 at DATA20 | Same wrong patch | (20,4,−292), DUE/raw |
| B | 4e₂₀+4e₂₁ | (40,0), CHECK_CANDIDATE/raw | DUE/raw | (40,0,−84), DUE/raw |

In A the full candidate at DATA20 would predict S₃=48. The full row refuses it as required. In B, CHECK_CANDIDATE or DUE leaves the same raw DATA. The old false edit therefore cancels B's +4 at DATA20, while the full decoder returns that residual under raw DUE. Relative to the same gold Q=1720²=2,958,400:

- Old and AXIS raw return have final SSE=288 and E₂≈0.98666%, passing the exact 1% predicate.
- Full SECDED raw return has SSE=304 and E₂≈1.01370%, failing the exact 1% predicate. With DUE rejection, the full decoder instead withholds the attempt. AXIS also has a DUE in B.

This is a per-instance counterexample to monotone final numerical quality under raw DUE. It uses the same DATA flips on all three designs and stays within the full row's two-logical-error radius at every check. Both designs have wrong DATA by the exactness criterion. For a nonzero gold and percentage cut c, use wide-integer 10000·SSE≤c²Q after final serialization, including equality. A zero gold needs its own metric rule. Exact T=0 remains the checker model. No FP tolerance is needed for this reversal.

A new CHECK exposure can also alter the result within one checkpoint. With gold e₀ and unchanged CHECK0/1, clear DATA0 bit0. The old decoder repairs it. If the expanded packet also flips CHECK2lo bit3, the clean −8 becomes −16 and full S=(−1,−1,16). Full DUE correctly rejects the two-symbol explanation as a single edit. With raw DUE it returns zero. Equal input workloads therefore still need matched accounting for different exposures and return rules. [Mixed execution and return metrics](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

## Width, exposure and service limits

**Finite-width negative control.** In a clean zero packet, flip DATA0 and DATA6 at bit28, u=2²⁸. The old pair (2u,4u) suggests DATA2 with error 2u. Full S₃=−18u=−4,831,838,208, while the candidate needs 30u=8,053,063,680. Their difference is −3·2³². Comparing their low 32 bits falsely validates the patch DATA2→−2u, which fits signed32. Full-width comparison rejects it. An exact old candidate and signed32 fit allow bound |error|≤2³²−1, so the full row's cᵢ·error fits signed39. Compare it sign-extended to the full raw S₃; preserve enough width in any subtraction. This fixture stresses an implementation that narrows the comparison. Explore's signed49 requirement already covers the raw syndrome. No third-check RTL result establishes such a truncation in hardware.

**Service lower bounds.** The full-format PIM schedule has 69 groups per reset segment, including the tail, with 264/268 B logical capture. The extra compute is 565,248/847,872 MACs per GEMV for the two new profiles, 3.125%/4.6875% of baseline ideal total MAC work. Four dedicated CHECK owners must issue 6 or 7 dots per packet. With τ=8 issue cycles per dot at L64, even perfectly flexible CHECK scheduling has mean II≥12/14 cycles by work conservation. The fixed disjoint schedules have a lane with two dots per packet, giving II≥16 cycles. At eight products/lane/cycle and full-format traffic, even a globally pooled 64-lane workload has mean II≥8.25/8.375. Computing all three CHECKs on every packet exceeds the old II≤8 target under those issue assumptions. Added storage, replay residence, resets, fetch/drain, and port stalls may further affect observed throughput. [VSC issue assumptions](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

| L | Checks/GEMV | AXIS capture | SECDED capture |
|---:|---:|---:|---:|
| 64 | 4,416 | 1,165,824 B | 1,183,488 B |
| 512 | 552 | 145,728 B | 147,936 B |
| 4096 | 69 | 18,216 B | 18,492 B |

For the existing PuD DEC g4 T=0, separate corrector and whole raw DUE/no-retry baseline, L4/L8/L12 use distinct specified graphs with 2,096,128/1,047,552/699,392 checks and 40 B logical capture per check. This gives 83,845,120/41,902,080/27,975,680 B before physical transport and feedback overhead. The PIM rows add a different set of exposures and no evidence of PuD service or final quality. The completed max-7 mixed PIM campaign uses its own K and excludes DUE from return statistics. Neither it nor the original two-row MC timing measures these candidates. [PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) · [PuD focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) · [PuD transport and graph](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) · [PIM mixed model](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

**New CURRENT scale boundary.** The signed INT8 analysis above uses unscaled weights. The latest handoff specifies block-varying UINT8 S within one output, with no additional PIM compute pass or replay in the primary scaled path. The third-check serial schedule is an unscaled analytical comparison and does not satisfy that scaled-path constraint by itself. Folding full-range UINT8 S into W changes the two original R rows to three signed digits each. Scaling the attainable third-row extrema by 255 gives [−8,257,155,8,259,195] for AXIS and [−37,217,250,37,236,375] for SECDED. Those need three and four signed digits, yielding component counts (3,3,3) and (3,3,4). With four dedicated CHECK lanes, the best fixed disjoint assignment has an isolated compute bound of 3τ for either profile. The ideal steady work lower bounds with flexible assignments are 9τ/4 and 10τ/4. A full-range scaled DATA sum can reach 2,151,628,800 at L515, beyond signed32. L514 fits the full-range bound, and the scale-change alignment may force shorter segments. Power-of-two L4096 belongs to the unscaled table.

For the separate quotient/remainder scale proposal, the third-check proof on quotients alone misses remainder-only DATA errors. With S=2 on two lanes and clean zero DATA, LSB flips make both raw values 1, both quotients 0 and both remainders 1. Every quotient syndrome is zero. A composition must include the remainder support and its lane identities in its logical decision. The scale note already uses remainders in its single-error proof. This fixture concerns extending that proposal to a third-row SECDED composition. System interface, timing, and implementation remain OPEN. The updated scale discussion reports synthetic packing certificates for separate exact-plus-modular four-lane and exact five-lane SEC candidates at L8/16. The heuristic failures at L32/64 do not prove infeasibility. Those single-output certificates, and their published arithmetic revalidation, supply no third-row or native timing result. [CURRENT scale research](../active/checksum_lane_research/README.md) · [Scale arithmetic](../active/checksum_lane_research/2026-11-15_modulo_uint8_scale_4_5_lanes.md) · [Block-varying scale](../active/checksum_lane_research/2026-11-15_block_varying_scales_4_5_lanes.md) · [Scale source handoff](../../source_code/pim_sec60_scale_research/README.md) · [Certificate revalidation](../active/checksum_lane_research/results/heterogeneous_scale_revalidation.json)

## One follow-up

**PROPOSED.** Audit one L64 (1,1,2) schedule against a per-phase record of operand version, raw field destination, accumulator clear/enable domain, retirement and publication. Use the single-, double- and shared-clear controls above to score effective logical support and actual final disposition, including the 1→257 CORRECTED witness. Bind a shared cause only where a concrete reset, operand or capture route supplies the fanout. The exact two-symbol result establishes the stated logical correction and detection radius. Physical site binding and matched return weights remain the evidence needed to judge the schedule.

## Provenance

Read from pinned main. The authority blobs match the prior full review. CURRENT adds the directly linked UINT8 scale discussion. The two intervening main commits updated the scale material and CURRENT while the other analyzed input blobs, including Explore, were unchanged. The new CURRENT prefix and its direct scale links were reviewed before publishing. The additional repository reads stayed within CURRENT links and the workflow referenced by RESEARCH_CONTEXT. Matrix enumeration, digit round-trips, signed readout enumeration, exact aliases, fit and numerical predicates were checked in memory. Hardware implementation, fault Monte Carlo and native timing remain unmeasured for the third row.

| Input | Git blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md, initial | 024e91053c77360a326221964697536a01c780d5 |
| 10_workspace/CURRENT.md, reconciled | b497e4af0ee8c46f5df2b9beef7d60ffaf353005 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 2026-11-15 Explore | b4b67b96815158fe0f0418b1a02344feca37176d |
| Scale research README, reconciled | 3db3fcbdbc35b7846b6613c305304b6467935e86 |
| Block-varying scale detail | 57c09326b51ef500f49ba4159b979573b202a3ba |
| Scale source handoff | 0eb2dd332e1e204ae4563b28c0083a48e131f31c |
| Scale certificate revalidation | cd26027262cfa0cb90d5858d6a5661f29ff7634d |
| New scale research detail | e9edbb769ae2b74f7b3986c12f2d6a29b816370d |
| 2026-11-12 Roth comparison | 093b6a99fff737c072e134eef501744e17022f3c |
| Max-8 VSC | bb666325c4cc8be72e131d34211d7238f00f1220 |
| Integer 60+4 design | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| SEC60 MC 1 GHz README | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| Max-7 mixed EXECUTION | 05fef89c091298175ac866c7dd7698799291578c |
| PuD VSC | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| PuD external-corrector focus | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| PuD baseline | eec82d958a24e8657cc14808471ab1b536754822 |
