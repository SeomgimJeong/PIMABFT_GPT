# PIEC nightly Stress/Falsify — partial acceptance and the final merge

- **Date:** 2026-10-23, Asia/Seoul.
- **Pass:** 02 Stress/Falsify; **COMPLETE for this analytical review**. Tonight’s Explore is present and fully read.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `e47f73b2882ef6e9c8ee2ed37e6d3d431e4f2cb5`.
- **Target:** [lane-shifted partial checks](2026-10-23_01_explore_lane_shifted_partial_checks.md), blob `cf62d3d5f6818c4bb3df24d24dc8e0205325b8cd`.
- **Performed:** exact proof review, small deterministic scalar operation proxies, structural-rank/count checks and primary-source inspection. No repository engine, native device, server/GPU job, FP8 codec, calibration or benchmark ran.
- **Write scope:** this report only; no canonical/CURRENT/queue/status/schedule change and no promotion to CONFIRMED.

## 1. Verdict

**No counterexample was found to the fully stated exact shifted-check construction.** With complete per-plane ownership, matching R/x residues, retained partials, correction before reduction and a healthy exact final combine, one fixed physical lane remains correctable across repeated output groups and K chunks.

The stress pass falsifies three shortcuts around that claim:

1. **Correct partials do not stay correct if they are reduced through the same bad accumulator.** A permanent accumulator LSB-stuck-one proxy first causes two partial errors that the proposed decoder fixes correctly. Reusing that lane for final data/P reductions then introduces a new two-coordinate error. Even a naive final r2 correction and H recheck can publish a wrong valid codeword.
2. **The same local tolerance does not imply the same final acceptance envelope.** One fixed LSB-stuck-zero proxy can generate (-1,-1) in every disjoint chunk. At local tolerance tau=1 every chunk passes unchanged, while four chunks produce aggregate residual (-4,-4) and output0 instead of4. No local recovery trigger occurs.
3. **Reduction before decoding destroys the extra observations.** Explore’s product-zero witness reproduces: final SEC deletes healthy output2 and passes the wrong all-zero tuple.

The first and third violate explicit Explore premises; the second is an unsafe transfer into its explicitly OPEN numerical-profile boundary. None is an inside-premise failure of the exact T=0 theorem, an observed native implementation bug, or evidence of task-quality harm at an adopted T. The largest surviving uncertainty is a real execution graph that preserves the required observations through joint operand permutation, every wide-check limb, capture/reset/retention and final reduction.

## 2. Governing scope and the claim being attacked

The October22 priority is **one permanent physical MAC lane among all P=N/2 participating PUs**, fixed over all data/check work, output groups, chunks and retries. Whole-PU failure is not the primary target. The separate post-encoding raw W/R sole-cell model remains intact. These computational witnesses use pristine sources and healthy x; no simultaneous cell+MAC fault, bad selector/control, RowHammer or second bad lane is introduced.

The arithmetic modes below are **analytical computation proxies**, not a selected gate-defect catalogue or measured physical rates. For an accumulator-bit mode the same raw bit is forced after reset and every actual scalar MAC update on the chosen physical lane; resetting does not heal it. This is not the stored weak/retention-cell recurrence model.

Use P=G=8, A=16 and pi(a)=(a+1) mod16. Data coordinate i=p+1 has owner(p,a), P-check owner(pP,pi(a)), Q-check owner(pQ,pi(a)), with pP!=pQ. In each completed chunk t and semantic residue a,

```text
U_i,a,t = sum_(k in S_a,t) W_i,k * x_k
Q_j,a,t = sum_(k in S_a,t) R_j,k * x_k
R = C W,  C rows = (1,...,1), (1,...,G)
s_a,t = C U_received - Q_received
H = [ C | -I_2 ]
```

For a fixed faulty physical lane d=(p,b), data damage is confined to coordinate p+1 in plane b; possible check damage is in plane pi^-1(b). Distinct check PUs prevent both checks from belonging to d, and no fixed point prevents its data/check errors from occupying the same semantic codeword. Complete ownership must include limbs, partial state and transfers, not just the first multiply.

Thus every H block has at most one error. Two alternative single-lane histories have at most two distinct columns in each block. Columns (1,i),(-1,0),(0,-1) are pairwise independent over exact Q, so the direct-sum operator is injective on every such competing union. This remains true for data-dependent masking, arbitrary magnitudes and repeated visits of the same physical lane. Persistence is not an independence assumption.

## 3. Corrected partials can be corrupted again at final reduction

**Classification:** one permanent accumulator computation proxy within the current single-lane analysis; the unsafe final route violates Explore’s explicit trusted-combine premise.

Set G8,A16,pP=0,pQ=1,pi=a+1. Let all W, R and x values be0, K16. Fix d=(0,0), with accumulator bit0 forced1 after reset and every update. Other lanes and ordinary control are healthy. The literal model schedule executes the resets, zero-valued MACs and later merge updates; it does not optimize them away. If a deployment skips those operations, this particular trace is not reached there.

The proposed partial phase reaches:

| Plane | Received nonzero coordinate | Syndrome | Correct per-plane action |
|---:|---|---|---|
| 0 | U1=1 | (1,1) | Restore U1=0 |
| 15 | P=1 | (-1,0) | Restore P=0 |

P in semantic plane15 executes on physical lane0, explaining the second observation. All corrected partials are now exactly0. A healthy verifier combine returns the correct all-zero output.

Now consider a shortcut that sends these corrected partials back to the same physical accumulator for the final y1 and P reductions. Reset plus every addition of0 still returns1. With Q reduced on its healthy path, the final tuple becomes

```text
(y1,...,y8;P,Q) = (1,0,0,0,0,0,0,0;1,0)
s = (0,1)
```

A final generic singleton decoder interprets this as Q-only damage, sets healthy Q to1, and publishes

```text
(1,0,0,0,0,0,0,0;1,1),   H v = (0,0).
```

The intended data is all0. The wrong codeword passes an exact full H recheck. There is still only one initiating physical fault: the same d used in the partial phases and both final reductions. The final ownership footprint grew to {y1,P}; the per-plane theorem supplies no final singleton contract for that new graph.

This shows more than “an unchecked merge may fail.” A final r2 recheck followed by unqualified SEC does not automatically repair the lost ownership guarantee. A correctly qualified implementation must keep the declared healthy combine or establish the actual later graph’s applicable recovery contract. No new mechanism is selected here.

Source audits remain clean, because W/R never changed. Resetting/retrying the same bad reduction reproduces the error; it is not an independent observation or physical repair.

## 4. Local acceptance does not compose with an unchanged tolerance

**Classification:** an exact arithmetic counterexample to a proposed acceptance-policy shortcut, using one persistent accumulator computation proxy. It is not an FP calibration run or a refutation of T=0 correction.

Distinguish B, the number of disjoint chunks, from the user’s acceptance tolerance tau. Keep G8/A16,pP0,pQ1,pi=a+1 and fix d=(0,1). Force accumulator bit0 low after reset and every MAC update.

Let K=16B. For each t=0,...,B-1 set only

```text
x[16*t+1] = 1
W[row1,16*t+1] = 1
```

and all other x/W values to0. Each chunk has exactly one nonzero term in semantic plane1. The correct data partial is U1=1, and correctly pre-encoded P/Q partials are both1. The bad data accumulator returns0. Those two check partials execute on shifted physical lane2, so they remain1.

The same faulty lane’s P-check visit belongs to semantic plane0, whose operands are all0; the bit-low fault is masked there. No input, check storage or second lane is faulty. Every active chunk therefore presents

```text
received plane1 = (0,0,...;1,1)
syndrome = (-1,-1).
```

Apply the concrete local rule max(|s0|,|s1|)<=tau => accept unchanged, with tau=1. Every chunk passes. A healthy exact combine then returns y1=0 while the correct y1=B; summed P=Q=B.

| B / K | Every active local syndrome | Local tau=1 outcome | Combined y1 / intended | Aggregate syndrome |
|---|---|---|---|---|
| 1 / 16 | (-1,-1) | Accept unchanged | 0 / 1 | (-1,-1) |
| 2 / 32 | (-1,-1) | Accept unchanged | 0 / 2 | (-2,-2) |
| 4 / 64 | (-1,-1) | Accept unchanged | 0 / 4 | (-4,-4) |
| 16 / 256 | (-1,-1) | Accept unchanged | 0 / 16 | (-16,-16) |

The T=0 controls correct every active partial and produce y1=B with zero aggregate syndrome. Thus this is not an encoding, ownership or exact-decoder failure.

In common residual units, local acceptance only gives

```text
norm(sum_t s_t) <= sum_t norm(s_t) <= B*tau,
```

not an aggregate bound of tau. Same-direction errors from a permanent lane are allowed; cancellation or independent retry probabilities cannot be assumed. An explicit final aggregate comparison at the same tau would catch the B>1 cases. A local-only implementation, with no applicable aggregate gate, has no recovery trigger.

Explore already leaves stage scaling/profile and numerical acceptance OPEN, and the daytime handoff explicitly warns against copying the same number to every raw intermediate residual. This witness gives that boundary an actual fixed-lane trace. It rejects unchanged local acceptance as a drop-in policy transfer, without claiming that a supplied native FP implementation has this bug.

The original one static metadata threshold/checksum-correction direction is preserved. No second runtime tolerance, runtime statistics, new T value, calibration or quality guarantee is adopted. The missing obligation is a documented composition of the chosen intermediate acceptance semantics with final publication semantics.

## 5. Reduction before correction: reached miscorrection reproduced

**Classification:** one fixed product-zero computation proxy; pristine W/R/x and ordinary control. This is Explore §5’s deliberate ineligible ordering, not a new theorem counterexample.

Use pP0,pQ1,pi=a+1 and d=(0,1). Let x0=x1=1, other inputs0, with

```text
W1,1=-2
W2,1= 2
W2,0=-1
```

and other weights0.

| Plane | Received data ; P,Q | Syndrome | Qualified partial correction |
|---:|---|---|---|
| 1 | (0,2,0,...);0,2 | (2,2) | Restore data1=-2 |
| 0 | (0,-1,0,...);0,-2 | (-1,0) | Restore P=-1 |

Combining corrected planes gives (-2,1,0,...;-1,0), as intended. Reducing received planes first instead gives (0,1,0,...;0,0), s=(1,2). Generic final SEC removes healthy y2=1 and returns the wrong all-zero tuple with zero post-syndrome.

This failure explains why the proposal’s 2A observations cannot be replaced by two reduced scalars. Same-R coefficient reuse does not mean unchanged final-z reuse or preserved correction capacity after throwing away the partials.

Other invalid shortcuts remain boundaries, not adopted fault targets: rotate R without x, compare mismatched progress sets, sum cumulative prefixes as if disjoint chunks, overwrite retained data when preparing checks, or parallelize check limbs onto owners that create multiple coordinates in one plane. Their feasibility must be assessed against the actual schedule; no arbitrary selector/control fault is needed to identify an invalid implementation mapping.

## 6. What was stress-tested and survived

### 6.1 Structural proof checks

A fresh scalar support enumerator constructed all 128 physical owners for P8/A16. For each of 8,256 owner pairs including self it formed the union per plane and checked the actual H-column independence.

| Mapping | Pair unions | Rank failures |
|---|---:|---:|
| Shift+1, distinct check PUs | 8256 | **0** |
| No lane shift, otherwise unchanged | 8256 | 208 |
| Shift+1, both checks on PU0 | 8256 | 128 |

These are finite structural checks of the stated map, not physical fault trials. The failed controls confirm that the test notices violations of the premise.

### 6.2 Small persistent operation proxies

A separate isolated JavaScript integer model exercised every one of128 fixed physical lanes over **two groups** and each complete chosen chunk schedule. The defect remains fixed through all data/check MAC calls and resets. Check PUs are pP(g)=g mod8 and pQ(g)=(g+1) mod8.

The matrix has:
- G8,A16,M16,K32.
- Six computation modes: product0, product sign inversion, accumulator bits0 and7 each forced low/high after reset and every update.
- Three fixtures: all0; dense W[g,i,k]=((17i+13k+11g) mod17)-8, x[k]=((5k+3) mod7)-3; sparse W=((i+k+g) mod5==0 ? ((i+2k) mod7)-3 : 0), x=(k mod3==1 ? 1 : 0). Here g/i/k are zero-based; the dense fixture has repeated rows under this formula, so it is not an exhaustive value test.
- Three disjoint chunk partitions: [0,32); [0,16),[16,32); [0,7),[7,19),[19,32). Residues always use global k mod16, including nonaligned boundaries.

**6,912 deterministic initiating model episodes** ran: 128 owners ×6 modes ×3 fixtures ×3 partitions, each spanning both groups. **Zero final-output mismatches** occurred with exact per-plane correction and healthy exact combine. There were 15,876 corrected plane blocks and 2,763 episodes with no manifested numerical error. Masked episodes are included, not called diagnosed faults.

The decoder receives only the actual partial tuple and H; it does not use the injected owner/mode or pristine expected values as recovery authority. Pristine calculations are used only to validate the model’s final output. Products, resets and accumulator updates are faulted before readout; final outputs/syndromes are not directly overwritten.

For reproducibility, the scalar invocation and decoding rules are:

```text
encode original R_P[k]=sum_i W_i,k, R_Q[k]=sum_i(i+1)*W_i,k
for each group g and disjoint chunk [start,end):
  for semantic plane a in 0..15:
    ks={k in [start,end): k mod16=a}
    for coordinate j in data1..8,P,Q:
      owner=(j-1,a) for data
            (g mod8,(a+1) mod16) for P
            ((g+1) mod8,(a+1) mod16) for Q
      reset accumulator to0; apply selected bit force if owner=d
      for k in ks:
        product=coefficient[j,k]*x[k]
        apply product0/sign mode only if owner=d
        accumulator += product
        apply selected accumulator bit force only if owner=d
      retain returned coordinate in ordinary independent storage
    compute exact s=C*data-checks
    if s=0 retain; P/Q axis restores that check
    otherwise exact legal i=s1/s0 restores data_i by subtracting s0
    invalid evidence -> DUE
    combine corrected disjoint values in ordinary exact arithmetic
```

All selected model values fit signed32 and JavaScript exact integer range; bit operations use signed32 two’s-complement semantics. Immediately retained outputs and the verifier/combine are ideal healthy boundaries. The model does **not** implement actual GRF reset/retention, bank commands, binary FP, limb widening, native transfer protection or publication hardware. It is corroboration of the conditional proof, not evidence that the required interfaces exist.

The literal unsafe-reduction, faulty-post-correction-merge and eight B/tau controls in §§3–5 were separate small scalar checks. Their failures are intentionally ineligible routes/policies, not failures counted against the 6,912 supported episodes. No uncertainty interval, physical failure rate or universal sampled-zero guarantee follows from these deterministic receipts.

### 6.3 Confirmed sole-cell controls

Four separate storage-only controls used correctly prepared G8/K16 coefficients, W1,1=1, x1=1, and no MAC fault. Exactly one stored bit0 was cleared1->0 after encoding:

| Sole source site | Syndrome in affected plane | Numerical result |
|---|---|---|
| W1,1 | (-1,-1) | Correctly restores data1=1 |
| R_P,1 | (1,0) | Correctly restores P=1 |
| R_Q,1 | (0,1) | Correctly restores Q=1 |
| W1,1 with all x=0 | (0,0) | Current data is correctly0; changed source is latent |

Independent equality to the original raw source detects the changed bit in all four controls. R is never regenerated from faulty W. Numerical correction does not restore the changed storage, and zero residual in the last row is not current-output SDC. These are equality/scalar controls, not execution of the existing native/raw repair engine. No weak-cell recurrence or compound source+MAC episode was simulated.

For this candidate, R is actually consumed by the numerical check phase: a qualified R repair invalidates its retained check consumers. Preserve fresh replacement computations, original-reference authority and the bounded repair/readback/final-validation contract; do not import the earlier D2 zero-R-replay shortcut.

## 7. Arithmetic, total cost and evidence limits

The reported storage reduction survives independent recalculation. At M4096,K4096,P8,A16:

| Quantity | Conventional G6/r2 | Shifted G8/r2 |
|---|---:|---:|
| Independent groups | 683 | 512 |
| Stored R rows | 1366 | 1024 |
| Useful W+R coefficient terms | 22372352 | 20971520 |
| One complete partial-return set | 87392 scalars | 81920 scalars |
| R16 coefficient payload | 10.671875MiB | 8MiB |
| R32 coefficient payload | 21.34375MiB | 16MiB |

R rows decrease 25.036603%; useful coefficient terms decrease 6.261443%. There is no A-fold duplication of stored R in the construction, but there are A-fold partial observations. Shifted32-bit partial payload is 320KiB per boundary set. Against conventional **final-only** 5462-scalar return, shifted readout is 14.99817 times as many scalars. The source report already discloses this cost; it is not an arithmetic error.

The simple synchronous equal-job-time schedule takes 1024 versus 683 phase-row slots, ratio1.49927. Rotating check PUs can balance logical jobs but does not establish native overlap or bypass all-bank lockstep. No speed/energy/area/available OD-ECC capacity benefit is proved.

Width claims also survive:
- G8 signed W8 clean P/Q coefficients fit 11/14 bits, each byte-rounded 16.
- R16/X8 with256 terms per residue needs the report’s conservative 32-bit partial capacity. Full K4096 combine needs36 bits under full physical-source corners.
- R32/X8 requires 48-bit partial/52-bit full capacity under that same formula.
- Even clean G8 weighted Q may reach 128*128*36*4096=**2,415,919,104**, beyond signed INT32.

A four-byte partial container is therefore not evidence for a four-byte aggregate/check accumulator. All intermediate residuals, correction candidates and wide reconstruction must also be representable. No overflow or rank error was found in Explore’s stated checked-wide/BigInt reference.

The comparison still distinguishes conventional inner-product D=P=8 from the separate output-per-SIMD D=AP=128 candidate. The shifted construction obtains new pre-reduction observations; it does not falsify the final-only checksum bound or turn one bad lane into a whole-PU failure. Larger G cannot keep r2 under the same map when a PU owns multiple data coordinates in one semantic plane. G4 remains a reference, not a selected low-cost design.

## 8. Primary literature and native feasibility

These external facts were checked in primary sources; the reliability consequences are our inferences.

| Source inspected | Evidence | What it does not establish |
|---|---|---|
| [Samsung PIMKernel.cpp at3703d1f19c8f027360cc33a3243eb271e3bb6898](https://raw.githubusercontent.com/SAITPublic/PIMSimulator/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/PIMKernel.cpp), preloadGemv/computeGemv and return/control passages | The reference loads input bursts, issues GEMV MAC work and handles result/control state | It is not a concrete shifted R/x checker schedule, a permanent-fault campaign or proof of protected retained partials |
| [KernelTestCases.h, same revision](https://raw.githubusercontent.com/SAITPublic/PIMSimulator/3703d1f19c8f027360cc33a3243eb271e3bb6898/src/tests/KernelTestCases.h), expectAccuracy | The host test calls fp16ReduceSum on each returned GEMV burst before comparison | That call does not make deployment reduction exact-wide, independent/protected, or safe after a PIM route change |
| [AME-PIM, arXiv2604.27808v1](https://arxiv.org/html/2604.27808v1), §§2.1–2.3,3.1,3.2.5 | The described HBM substrate is16-lane FP16, uses lockstep all-bank execution, lacks native widening/reduction/comparison support in the discussed ISA, and its outer-product MAC path pays a two-instruction operand broadcast | These facts do not prove shifted-check lane packing, the required high-precision execution, free permutation, overlap or PIEC reliability |

No simulator or paper supplies the proposed checker’s native whole-path ownership receipt merely by exposing a burst. A valid receipt must show the actual semantic residue for each coefficient/input/capture, every wide-check limb and reconstruction owner, protected data survival across reset/check reuse, and the entire later combine path.

The FP direction is unchanged. Exact H rank is not FP conditioning; native FP8/FP16 products/checks, rounding, saturation, scale, nonfinite handling and correction ambiguity still require a declared implementation/profile. No unsafe NaN comparison is alleged in an implementation that was not supplied. Tensor/profile/quality/GPU validation remains user-DEFERRED. §4 is a small integer policy counterexample, not a substitute for those studies.

## 9. Disposition and evidence still missing

**Retain:** the exact shifted-check ownership/rank result, its conditional 1024-row reference, faultable-check treatment and correction-before-trusted-reduction requirement.

**Reject as unsupported shortcuts:** reduce-before-decode; reuse of the bad accumulator for an unqualified later merge even after partial correction; and copying one unchanged raw tolerance to every partial while claiming the same aggregate acceptance envelope.

Before a native safety or practical-benefit claim, the missing evidence is:

1. An actual small G8/A16 command/capture/retention/permutation/limb/return/reduction graph preserving at most one coordinate per observed plane over the **whole** execution.
2. A finite numerical/publication contract explaining intermediate acceptance composition, checked widths, final combining and supported versus bounded-DUE routes.
3. An implementation/cost receipt for those interfaces, including raw source gates, original-reference protection, movement, state, comparisons and real recovery. An assumed injected fault label cannot supply diagnosis authority.

These are falsification targets for the next synthesis, not feature adoption, a new EXP ID or authorization to execute a server/native campaign. First test the declared graph against the reached countermodels; adding checks without identifying their actual owners does not close the gap.

Identical retries cannot create discarded partial observations, fix an unchanged tolerance composition, or heal a permanent accumulator. Conversely, the exact supported correction can produce correct current outputs while the same lane stays defective; no physical repair is needed for the mathematical forward-correction claim. Keep this distinction rather than asserting that all permanent faults require rerouting.

No inside-premise serious counterexample was found. The evidence gap is concrete and should remain OPEN rather than be filled with an invented theorem weakness.

## 10. Source/read ledger

All required source bodies were read at the pinned main snapshot: context, CURRENT, tonight’s Explore and all three files in the 00_core directory. The optional full-body reads below are explicitly CURRENT-linked; its single-lane note delegates its calculator/CSV. AGENT_WORKFLOW is named by CURRENT. No unlinked meeting/history or whole-repository sweep was used.

| File | Git blob SHA |
|---|---|
| RESEARCH_CONTEXT.md v0.8 | `79f926aaae31be691022e9362921df1bd0ceb633` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `d2d0df3c55fd157319e4077a09a18f5a6c3c4fef` |
| 00_core/ROADMAP.md | `79a6bbaeaa66b7ac23f359ceff3992826ca67351` |
| 10_workspace/CURRENT.md | `67393849cd80a6bfabe4a236da8ced7a77661a73` |
| 10_workspace/nightly/2026-10-23_01_explore_lane_shifted_partial_checks.md | `cf62d3d5f6818c4bb3df24d24dc8e0205325b8cd` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse.md | `f243951f46fc3e5c1086c38c64171e80a7d6be5c` |
| 10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md | `01e7b48026b26195fd7e475be78742367e6220a6` |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse/calculate_bounds.py | `9bf79e9e7f343d26663ba6868d84a85f0cd2b6b8` |
| 10_workspace/active/2026-10-22_single_lane_gemv_reuse/bounds_N16.csv | `0a71b27e079553dddf265ae9951ee45a6c6fdd83` |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | `f76965787673eabe286072f415fd53c2c9497490` |

The calculator/CSV were read, not executed. Independent fresh JavaScript checks, described above, supplied this pass’s scalar receipts. Parallel reviewers independently rechecked the rank proof, proxy witnesses, counts and width/cost arithmetic.

One reviewer also fetched CURRENT-linked QUEUE at blob `d86b58a8883b12bde9db1c0433884f091eba790c`, reviewing all status headings and the complete EXP22 body selectively, not all 289KB. EXP22 stays PROPOSED; no EXP23 entry/result was found. Historical DONE08-01/02 and11-01/02 remain preserved, with11-02 Stage0/K32 only. This pass did not rerun or independently revalidate those completed artifacts, and did not relabel their results or the historical PARTIAL reports.

**Handoff:** exact shifted partial correction survives; local acceptance and later reduction need their own complete publication/ownership contract.
